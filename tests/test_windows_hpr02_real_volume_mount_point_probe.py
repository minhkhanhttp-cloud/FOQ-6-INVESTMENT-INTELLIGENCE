"""Test-only proof of a real Windows volume mount point.

A junction also uses IO_REPARSE_TAG_MOUNT_POINT. This probe therefore requires
both a Volume GUID substitute name in FSCTL_GET_REPARSE_POINT and successful
resolution to the selected *different* volume. No junction is accepted as proof.
"""
from __future__ import annotations

import ctypes
import json
import os
import tempfile
import unittest
from ctypes import wintypes
from pathlib import Path

FSCTL_GET_REPARSE_POINT = 0x000900A8
IO_REPARSE_TAG_MOUNT_POINT = 0xA0000003
MAX_REPARSE_SIZE = 16 * 1024
INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value
FILE_FLAG_BACKUP_SEMANTICS = 0x02000000
FILE_FLAG_OPEN_REPARSE_POINT = 0x00200000
OPEN_EXISTING = 3
FILE_SHARE_ALL = 0x7

def _guid_root(value: str) -> str:
    return value.rstrip("\\") + "\\"

def _enum_volumes(kernel32):
    buf = ctypes.create_unicode_buffer(1024)
    handle = kernel32.FindFirstVolumeW(buf, len(buf))
    if handle == INVALID_HANDLE_VALUE:
        raise ctypes.WinError(ctypes.get_last_error())
    values = [buf.value]
    try:
        while True:
            if kernel32.FindNextVolumeW(handle, buf, len(buf)):
                values.append(buf.value)
                continue
            err = ctypes.get_last_error()
            if err == 18:  # ERROR_NO_MORE_FILES
                break
            raise ctypes.WinError(err)
    finally:
        kernel32.FindVolumeClose(handle)
    return values

class HPR02RealVolumeMountPointProbe(unittest.TestCase):
    def test_real_volume_guid_mount_point_not_junction(self):
        if os.name != "nt":
            self.skipTest("Windows-only real Volume GUID mount-point qualification")
        evidence = {
            "test": "real volume mount point via SetVolumeMountPointW",
            "scope": "Disposable runner fixture only; no production integration.",
            "status": "UNKNOWN",
            "mount_point_created": False,
            "junction_substitution_accepted": False,
        }
        fixture = Path(tempfile.mkdtemp(prefix="foq6-hpr02-volume-mount-"))
        mount_dir = fixture / "volume-mount"
        mount_dir.mkdir()
        mount_path = str(mount_dir) + "\\"
        artifact_dir = Path(os.environ.get("RUNNER_TEMP", tempfile.gettempdir())) / "hpr02-traversal-boundary"
        artifact_dir.mkdir(parents=True, exist_ok=True)
        evidence_path = artifact_dir / "HPR02_REAL_VOLUME_MOUNT_POINT_EVIDENCE.json"
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.FindFirstVolumeW.argtypes = [wintypes.LPWSTR, wintypes.DWORD]
        kernel32.FindFirstVolumeW.restype = wintypes.HANDLE
        kernel32.FindNextVolumeW.argtypes = [wintypes.HANDLE, wintypes.LPWSTR, wintypes.DWORD]
        kernel32.FindNextVolumeW.restype = wintypes.BOOL
        kernel32.FindVolumeClose.argtypes = [wintypes.HANDLE]
        kernel32.FindVolumeClose.restype = wintypes.BOOL
        kernel32.GetVolumeNameForVolumeMountPointW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD]
        kernel32.GetVolumeNameForVolumeMountPointW.restype = wintypes.BOOL
        kernel32.GetVolumeInformationW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD,
            ctypes.POINTER(wintypes.DWORD), ctypes.POINTER(wintypes.DWORD), ctypes.POINTER(wintypes.DWORD),
            wintypes.LPWSTR, wintypes.DWORD]
        kernel32.GetVolumeInformationW.restype = wintypes.BOOL
        kernel32.SetVolumeMountPointW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
        kernel32.SetVolumeMountPointW.restype = wintypes.BOOL
        kernel32.DeleteVolumeMountPointW.argtypes = [wintypes.LPCWSTR]
        kernel32.DeleteVolumeMountPointW.restype = wintypes.BOOL
        kernel32.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
            wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
        kernel32.CreateFileW.restype = wintypes.HANDLE
        kernel32.DeviceIoControl.argtypes = [wintypes.HANDLE, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD,
            ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p]
        kernel32.DeviceIoControl.restype = wintypes.BOOL
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL

        mounted = False
        handle = None
        try:
            system_drive = os.environ.get("SystemDrive", "C:") + "\\"
            current_guid_buf = ctypes.create_unicode_buffer(1024)
            if not kernel32.GetVolumeNameForVolumeMountPointW(system_drive, current_guid_buf, len(current_guid_buf)):
                raise ctypes.WinError(ctypes.get_last_error())
            current_guid = _guid_root(current_guid_buf.value)
            current_serial = wintypes.DWORD()
            if not kernel32.GetVolumeInformationW(current_guid, None, 0, ctypes.byref(current_serial), None, None, None, 0):
                raise ctypes.WinError(ctypes.get_last_error())
            volumes = _enum_volumes(kernel32)
            candidates = []
            for guid in volumes:
                guid = _guid_root(guid)
                serial = wintypes.DWORD()
                if kernel32.GetVolumeInformationW(guid, None, 0, ctypes.byref(serial), None, None, None, 0):
                    candidates.append({"volume_guid": guid, "serial": f"{serial.value:08X}"})
            evidence["enumerated_volumes"] = candidates
            evidence["current_volume_guid"] = current_guid
            evidence["current_volume_serial"] = f"{current_serial.value:08X}"
            other = [v for v in candidates if v["volume_guid"].casefold() != current_guid.casefold()
                     and v["serial"] != f"{current_serial.value:08X}"]
            if not other:
                evidence["status"] = "BLOCKED_NO_DISTINCT_SECOND_VOLUME"
                evidence["reason"] = "Runner exposed no distinct second volume GUID/serial; no junction fallback was attempted."
                self.skipTest(evidence["reason"])
            target = other[0]
            evidence["selected_target_volume"] = target
            if not kernel32.SetVolumeMountPointW(mount_path, target["volume_guid"]):
                err = ctypes.get_last_error()
                evidence["status"] = "BLOCKED_SET_VOLUME_MOUNT_POINT_FAILED"
                evidence["win32_error"] = err
                evidence["reason"] = ctypes.FormatError(err).strip()
                self.skipTest("SetVolumeMountPointW unavailable/denied: " + evidence["reason"])
            mounted = True
            evidence["mount_point_created"] = True
            resolved = ctypes.create_unicode_buffer(1024)
            if not kernel32.GetVolumeNameForVolumeMountPointW(mount_path, resolved, len(resolved)):
                raise ctypes.WinError(ctypes.get_last_error())
            evidence["resolved_volume_guid"] = _guid_root(resolved.value)
            self.assertEqual(evidence["resolved_volume_guid"].casefold(), target["volume_guid"].casefold())

            handle = kernel32.CreateFileW(mount_path, 0, FILE_SHARE_ALL, None, OPEN_EXISTING,
                FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT, None)
            if handle == INVALID_HANDLE_VALUE:
                handle = None
                raise ctypes.WinError(ctypes.get_last_error())
            output = ctypes.create_string_buffer(MAX_REPARSE_SIZE)
            returned = wintypes.DWORD()
            if not kernel32.DeviceIoControl(handle, FSCTL_GET_REPARSE_POINT, None, 0, output,
                                             MAX_REPARSE_SIZE, ctypes.byref(returned), None):
                raise ctypes.WinError(ctypes.get_last_error())
            raw = output.raw[:returned.value]
            tag = int.from_bytes(raw[0:4], "little")
            self.assertEqual(tag, IO_REPARSE_TAG_MOUNT_POINT)
            substitute_offset = int.from_bytes(raw[8:10], "little")
            substitute_length = int.from_bytes(raw[10:12], "little")
            path_buffer_offset = 16
            substitute = raw[path_buffer_offset + substitute_offset:
                             path_buffer_offset + substitute_offset + substitute_length].decode("utf-16-le")
            evidence["reparse_tag"] = f"0x{tag:08X}"
            evidence["substitute_name"] = substitute
            evidence["substitute_is_volume_guid"] = substitute.rstrip("\\").casefold() == (
                "\\??\\" + target["volume_guid"][4:].rstrip("\\")
            ).casefold()
            self.assertTrue(evidence["substitute_is_volume_guid"],
                "Mount-point tag alone is insufficient; substitute name must be the selected Volume GUID.")
            mounted_serial = wintypes.DWORD()
            if not kernel32.GetVolumeInformationW(mount_path, None, 0, ctypes.byref(mounted_serial), None, None, None, 0):
                raise ctypes.WinError(ctypes.get_last_error())
            evidence["mounted_volume_serial"] = f"{mounted_serial.value:08X}"
            self.assertEqual(evidence["mounted_volume_serial"], target["serial"])
            evidence["status"] = "PASS_REAL_VOLUME_GUID_MOUNT_POINT"
            evidence["proof"] = [
                "SetVolumeMountPointW succeeded",
                "GetVolumeNameForVolumeMountPointW resolved to a distinct Volume GUID",
                "FSCTL_GET_REPARSE_POINT substitute name equals the selected Volume GUID",
                "mounted volume serial matches the selected target volume",
            ]
        finally:
            if handle is not None:
                kernel32.CloseHandle(handle)
            if mounted:
                if not kernel32.DeleteVolumeMountPointW(mount_path):
                    evidence["cleanup_error"] = ctypes.get_last_error()
            evidence["fixture_path"] = str(fixture)
            evidence_path.write_text(json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8")
            print("HPR02_REAL_VOLUME_MOUNT_POINT_EVIDENCE=" + json.dumps(evidence, sort_keys=True))
            if mounted and not evidence.get("cleanup_error"):
                try:
                    mount_dir.rmdir()
                    fixture.rmdir()
                except OSError:
                    pass

if __name__ == "__main__":
    unittest.main(verbosity=2)
