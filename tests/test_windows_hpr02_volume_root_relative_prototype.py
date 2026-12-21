"""HPR-02 disposable volume-root -> parent-relative traversal prototype.

Test-only: production process_lock.py is deliberately not imported or modified.
Every child is opened relative to the immediately preceding retained handle.
"""
from __future__ import annotations

import ctypes
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from ctypes import wintypes
from pathlib import Path

FILE_LIST_DIRECTORY = 0x0001
FILE_TRAVERSE = 0x0020
FILE_READ_ATTRIBUTES = 0x0080
SYNCHRONIZE = 0x00100000
FILE_SHARE_READ = 0x1
FILE_SHARE_WRITE = 0x2
FILE_SHARE_DELETE = 0x4
FILE_SHARE_ALL = FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE
FILE_OPEN = 1
FILE_DIRECTORY_FILE = 0x1
FILE_SYNCHRONOUS_IO_NONALERT = 0x20
FILE_ATTRIBUTE_NORMAL = 0x80
OBJ_CASE_INSENSITIVE = 0x40
OBJ_DONT_REPARSE = 0x1000
OPEN_EXISTING = 3
FILE_FLAG_BACKUP_SEMANTICS = 0x02000000
FILE_FLAG_OPEN_REPARSE_POINT = 0x00200000
INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value
FILE_ATTRIBUTE_REPARSE_POINT = 0x400

class UNICODE_STRING(ctypes.Structure):
    _fields_ = [("Length", wintypes.USHORT), ("MaximumLength", wintypes.USHORT), ("Buffer", wintypes.LPWSTR)]

class OBJECT_ATTRIBUTES(ctypes.Structure):
    _fields_ = [
        ("Length", wintypes.ULONG), ("RootDirectory", wintypes.HANDLE),
        ("ObjectName", ctypes.POINTER(UNICODE_STRING)), ("Attributes", wintypes.ULONG),
        ("SecurityDescriptor", ctypes.c_void_p), ("SecurityQualityOfService", ctypes.c_void_p),
    ]

class IO_STATUS_BLOCK(ctypes.Structure):
    _fields_ = [("Status", ctypes.c_void_p), ("Information", ctypes.c_size_t)]

class BY_HANDLE_FILE_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("dwFileAttributes", wintypes.DWORD), ("ftCreationTime", wintypes.FILETIME),
        ("ftLastAccessTime", wintypes.FILETIME), ("ftLastWriteTime", wintypes.FILETIME),
        ("dwVolumeSerialNumber", wintypes.DWORD), ("nFileSizeHigh", wintypes.DWORD),
        ("nFileSizeLow", wintypes.DWORD), ("nNumberOfLinks", wintypes.DWORD),
        ("nFileIndexHigh", wintypes.DWORD), ("nFileIndexLow", wintypes.DWORD),
    ]

class FILE_ATTRIBUTE_TAG_INFO(ctypes.Structure):
    _fields_ = [("FileAttributes", wintypes.DWORD), ("ReparseTag", wintypes.DWORD)]

class FILE_ID_INFO(ctypes.Structure):
    _fields_ = [
        ("VolumeSerialNumber", ctypes.c_ulonglong),
        ("FileId", ctypes.c_ubyte * 16),
    ]

FILE_ID_INFO_CLASS = 18
FILE_ATTRIBUTE_TAG_INFO_CLASS = 9

_ACTOR = r"""
import json, os, subprocess, sys, time
from pathlib import Path
child, parked, target, ready, done, error = map(Path, sys.argv[1:])
try:
    deadline = time.monotonic() + 20
    while not ready.exists():
        if time.monotonic() > deadline: raise RuntimeError("parent handle not ready")
        time.sleep(.005)
    os.replace(child, parked)
    env = os.environ.copy()
    env["HPR02_LINK_PATH"] = str(child)
    env["HPR02_TARGET_PATH"] = str(target)
    p = subprocess.run(["pwsh", "-NoProfile", "-Command",
        "New-Item -ItemType Junction -Path $env:HPR02_LINK_PATH -Target $env:HPR02_TARGET_PATH | Out-Null"],
        capture_output=True, text=True, timeout=12, env=env)
    if p.returncode: raise RuntimeError("junction creation failed: " + p.stderr)
    if not os.path.samefile(child, target): raise RuntimeError("junction target mismatch")
    done.write_text(json.dumps({"junction_installed": True}), encoding="utf-8")
except BaseException as e:
    error.write_text(type(e).__name__ + ": " + str(e), encoding="utf-8")
    raise
"""

def _unicode(value: str):
    buf = ctypes.create_unicode_buffer(value)
    n = len(value.encode("utf-16-le"))
    return UNICODE_STRING(n, n + 2, ctypes.cast(buf, wintypes.LPWSTR)), buf

def _configure(kernel32, ntdll):
    kernel32.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    kernel32.CreateFileW.restype = wintypes.HANDLE
    kernel32.GetFileInformationByHandle.argtypes = [wintypes.HANDLE, ctypes.POINTER(BY_HANDLE_FILE_INFORMATION)]
    kernel32.GetFileInformationByHandle.restype = wintypes.BOOL
    kernel32.GetFileInformationByHandleEx.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    kernel32.GetFileInformationByHandleEx.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL
    kernel32.GetHandleInformation.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    kernel32.GetHandleInformation.restype = wintypes.BOOL
    kernel32.GetVolumePathNameW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD]
    kernel32.GetVolumePathNameW.restype = wintypes.BOOL
    kernel32.GetVolumeNameForVolumeMountPointW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD]
    kernel32.GetVolumeNameForVolumeMountPointW.restype = wintypes.BOOL
    kernel32.GetDriveTypeW.argtypes = [wintypes.LPCWSTR]
    kernel32.GetDriveTypeW.restype = wintypes.UINT
    kernel32.GetVolumeInformationW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), ctypes.POINTER(wintypes.DWORD), ctypes.POINTER(wintypes.DWORD), wintypes.LPWSTR, wintypes.DWORD]
    kernel32.GetVolumeInformationW.restype = wintypes.BOOL
    ntdll.NtCreateFile.argtypes = [ctypes.POINTER(wintypes.HANDLE), wintypes.ULONG, ctypes.POINTER(OBJECT_ATTRIBUTES), ctypes.POINTER(IO_STATUS_BLOCK), ctypes.c_void_p, wintypes.ULONG, wintypes.ULONG, wintypes.ULONG, wintypes.ULONG, ctypes.c_void_p, wintypes.ULONG]
    ntdll.NtCreateFile.restype = ctypes.c_long

def _win32_open_dir(kernel32, path: str):
    h = kernel32.CreateFileW(path, FILE_READ_ATTRIBUTES | FILE_TRAVERSE,
        FILE_SHARE_ALL, None, OPEN_EXISTING,
        FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT, None)
    if h == INVALID_HANDLE_VALUE: raise ctypes.WinError(ctypes.get_last_error())
    return h

def _handle_metadata(kernel32, handle):
    basic = BY_HANDLE_FILE_INFORMATION()
    if not kernel32.GetFileInformationByHandle(handle, ctypes.byref(basic)):
        raise ctypes.WinError(ctypes.get_last_error())
    identity = FILE_ID_INFO()
    if not kernel32.GetFileInformationByHandleEx(
        handle, FILE_ID_INFO_CLASS, ctypes.byref(identity), ctypes.sizeof(identity)
    ):
        raise ctypes.WinError(ctypes.get_last_error())
    tag = FILE_ATTRIBUTE_TAG_INFO()
    if not kernel32.GetFileInformationByHandleEx(
        handle, FILE_ATTRIBUTE_TAG_INFO_CLASS, ctypes.byref(tag), ctypes.sizeof(tag)
    ):
        raise ctypes.WinError(ctypes.get_last_error())
    legacy_file_id = (int(basic.nFileIndexHigh) << 32) | int(basic.nFileIndexLow)
    return {
        # Prefer the modern 128-bit FileIdInfo identity for comparisons.
        "volume_serial": f"{int(identity.VolumeSerialNumber):016X}",
        "file_id": bytes(identity.FileId).hex().upper(),
        # Retain the legacy 64-bit index as a cross-check in the evidence.
        "legacy_volume_serial": f"{int(basic.dwVolumeSerialNumber):08X}",
        "legacy_file_id": f"{legacy_file_id:016X}",
        "file_attributes": int(tag.FileAttributes),
        "reparse_tag": f"0x{int(tag.ReparseTag):08X}",
        "is_reparse_point": bool(tag.FileAttributes & FILE_ATTRIBUTE_REPARSE_POINT),
    }

def _open_relative(ntdll, parent, component: str):
    name, keepalive = _unicode(component)
    oa = OBJECT_ATTRIBUTES(ctypes.sizeof(OBJECT_ATTRIBUTES), parent, ctypes.pointer(name),
                           OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE, None, None)
    iosb, child = IO_STATUS_BLOCK(), wintypes.HANDLE()
    status = ntdll.NtCreateFile(ctypes.byref(child),
        FILE_LIST_DIRECTORY | FILE_TRAVERSE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
        ctypes.byref(oa), ctypes.byref(iosb), None, FILE_ATTRIBUTE_NORMAL,
        FILE_SHARE_ALL, FILE_OPEN, FILE_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
        None, 0)
    _ = keepalive
    return status & 0xFFFFFFFF, child


def _open_relative_inspect_reparse(ntdll, parent, component: str, share_access=FILE_SHARE_ALL):
    """Open one relative component itself if it is a reparse point.

    Deliberately avoids OBJ_DONT_REPARSE and FILE_DIRECTORY_FILE. The caller
    must inspect the returned handle's attributes and reject reparse points
    before reusing a handle as RootDirectory.
    """
    name, keepalive = _unicode(component)
    oa = OBJECT_ATTRIBUTES(
        ctypes.sizeof(OBJECT_ATTRIBUTES), parent, ctypes.pointer(name),
        OBJ_CASE_INSENSITIVE, None, None,
    )
    iosb, child = IO_STATUS_BLOCK(), wintypes.HANDLE()
    status = ntdll.NtCreateFile(
        ctypes.byref(child), FILE_READ_ATTRIBUTES | SYNCHRONIZE,
        ctypes.byref(oa), ctypes.byref(iosb), None, FILE_ATTRIBUTE_NORMAL,
        share_access, FILE_OPEN,
        0x00200000 | FILE_SYNCHRONOUS_IO_NONALERT,  # FILE_OPEN_REPARSE_POINT
        None, 0,
    )
    _ = keepalive
    return status & 0xFFFFFFFF, child

def _require_ordinary_directory_root(kernel32, handle):
    """Test guard: reject non-directories and all reparse-point handles as RootDirectory."""
    metadata = _handle_metadata(kernel32, handle)
    if not (metadata["file_attributes"] & 0x10):
        raise ValueError("RootDirectory candidate is not a directory")
    if metadata["is_reparse_point"]:
        raise ValueError("RootDirectory candidate is a reparse point")
    return metadata


def _assert_handle(kernel32, h, label):
    if not h or h == INVALID_HANDLE_VALUE: raise AssertionError(label + ": invalid handle")
    return _handle_metadata(kernel32, h)

class HPR02VolumeRootRelativePrototype(unittest.TestCase):
    def test_volume_root_provenance_inventory_records_fixed_ntfs_guid_and_identity(self):
        """Inventory the runner volume; this is not authenticated provisioning."""
        if os.name != "nt": self.skipTest("Windows-only volume provenance inventory")
        kernel32, ntdll = ctypes.WinDLL("kernel32", use_last_error=True), ctypes.WinDLL("ntdll")
        _configure(kernel32, ntdll)
        temp = Path(tempfile.gettempdir())
        volume_path_buf = ctypes.create_unicode_buffer(32768)
        self.assertTrue(kernel32.GetVolumePathNameW(str(temp), volume_path_buf, len(volume_path_buf)),
                        ctypes.WinError(ctypes.get_last_error()))
        volume_mount_path = volume_path_buf.value
        volume_guid_buf = ctypes.create_unicode_buffer(32768)
        self.assertTrue(kernel32.GetVolumeNameForVolumeMountPointW(
            volume_mount_path, volume_guid_buf, len(volume_guid_buf)),
            ctypes.WinError(ctypes.get_last_error()))
        drive_type = int(kernel32.GetDriveTypeW(volume_mount_path))
        volume_serial = wintypes.DWORD()
        max_component = wintypes.DWORD()
        fs_flags = wintypes.DWORD()
        fs_name_buf = ctypes.create_unicode_buffer(256)
        self.assertTrue(kernel32.GetVolumeInformationW(
            volume_mount_path, None, 0, ctypes.byref(volume_serial),
            ctypes.byref(max_component), ctypes.byref(fs_flags),
            fs_name_buf, len(fs_name_buf)), ctypes.WinError(ctypes.get_last_error()))
        root_h = _win32_open_dir(kernel32, volume_mount_path)
        try:
            root_meta = _assert_handle(kernel32, root_h, "provenance volume root")
            evidence = {
                "test": "read-only volume root provenance inventory",
                "temp_path": str(temp),
                "volume_mount_path": volume_mount_path,
                "volume_guid_path": volume_guid_buf.value,
                "drive_type": drive_type,
                "drive_type_fixed": drive_type == 3,
                "filesystem": fs_name_buf.value,
                "filesystem_serial_32": f"{int(volume_serial.value):08X}",
                "filesystem_max_component_length": int(max_component.value),
                "filesystem_flags": f"0x{int(fs_flags.value):08X}",
                "root_handle_identity": root_meta,
                "legacy_handle_serial_matches_volume_information":
                    root_meta["legacy_volume_serial"] == f"{int(volume_serial.value):08X}",
                "scope": "Runner-volume observation only; does not authenticate provisioning or establish production trust.",
            }
            self.assertTrue(volume_guid_buf.value.startswith(chr(92) * 2 + "?" + chr(92) + "Volume{"),
                            json.dumps(evidence, sort_keys=True))
            self.assertTrue(evidence["drive_type_fixed"], json.dumps(evidence, sort_keys=True))
            self.assertEqual(fs_name_buf.value.upper(), "NTFS", json.dumps(evidence, sort_keys=True))
            self.assertTrue(evidence["legacy_handle_serial_matches_volume_information"],
                            json.dumps(evidence, sort_keys=True))
            artifact_dir = Path(os.environ.get("RUNNER_TEMP", tempfile.gettempdir())) / "hpr02-traversal-boundary"
            artifact_dir.mkdir(parents=True, exist_ok=True)
            (artifact_dir / "HPR02_VOLUME_PROVENANCE_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8")
            print("HPR02_VOLUME_PROVENANCE_EVIDENCE=" + json.dumps(evidence, sort_keys=True))
        finally:
            kernel32.CloseHandle(root_h)

    def test_volume_root_to_data_is_parent_relative_and_records_each_handle(self):
        if os.name != "nt": self.skipTest("Windows-only handle traversal prototype")
        kernel32, ntdll = ctypes.WinDLL("kernel32", use_last_error=True), ctypes.WinDLL("ntdll")
        _configure(kernel32, ntdll)
        temp = Path(tempfile.gettempdir())
        volume_root = temp.drive + "\\"
        fixture_name = "foq6-hpr02-volroot-" + os.urandom(5).hex()
        fixture = temp / fixture_name
        (fixture / "anchor" / "tenant" / "data").mkdir(parents=True)
        handles, evidence = [], {"test": "volume-root-to-data-parent-relative-open", "components": []}
        try:
            root_h = _win32_open_dir(kernel32, volume_root); handles.append(root_h)
            root_meta = _assert_handle(kernel32, root_h, "volume root")
            parent, parent_meta = root_h, root_meta
            # Walk every component from the actual volume root to %TEMP%,
            # then into the disposable fixture; no absolute child reopen.
            components = list(temp.parts[1:]) + [fixture_name, "anchor", "tenant", "data"]
            for component in components:
                status, child = _open_relative(ntdll, parent, component)
                self.assertEqual(status, 0, f"{component}: NTSTATUS=0x{status:08X}")
                handles.append(child)
                child_meta = _assert_handle(kernel32, child, component)
                self.assertEqual(child_meta["volume_serial"], root_meta["volume_serial"])
                self.assertFalse(child_meta["is_reparse_point"], f"{component} is a reparse point")
                evidence["components"].append({
                    "name": component, "parent_file_id": parent_meta["file_id"],
                    "child_file_id": child_meta["file_id"], **child_meta,
                    "relative_open_status": f"0x{status:08X}",
                })
                parent, parent_meta = child, child_meta
            evidence["result"] = "PASS_VOLUME_ROOT_PARENT_RELATIVE_CHAIN"
            artifact_dir = Path(os.environ.get("RUNNER_TEMP", tempfile.gettempdir())) / "hpr02-traversal-boundary"
            artifact_dir.mkdir(parents=True, exist_ok=True)
            (artifact_dir / "HPR02_VOLUME_ROOT_CHAIN_EVIDENCE.json").write_text(json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8")
            print("HPR02_VOLUME_ROOT_CHAIN_EVIDENCE=" + json.dumps(evidence, sort_keys=True))
        finally:
            for h in reversed(handles): kernel32.CloseHandle(h)
            shutil.rmtree(fixture, ignore_errors=True)

    def test_race_at_each_child_boundary_records_all_handle_identities(self):
        if os.name != "nt": self.skipTest("Windows-only parent-relative race prototype")
        kernel32, ntdll = ctypes.WinDLL("kernel32", use_last_error=True), ctypes.WinDLL("ntdll")
        _configure(kernel32, ntdll)
        temp = Path(tempfile.gettempdir())
        root_path = temp.drive + "\\"
        root_h = _win32_open_dir(kernel32, root_path)
        root_meta = _assert_handle(kernel32, root_h, "volume root")
        all_evidence = {"test": "volume-root parent-relative race at every fixture boundary", "cases": []}
        try:
            for component, ancestors in [("anchor", []), ("tenant", ["anchor"]), ("data", ["anchor", "tenant"])]:
                fixture = Path(tempfile.mkdtemp(prefix="foq6-hpr02-race-", dir=temp))
                anchor, tenant, data = fixture / "anchor", fixture / "anchor" / "tenant", fixture / "anchor" / "tenant" / "data"
                data.mkdir(parents=True)
                target = fixture / "external"; target.mkdir()
                sentinel = target / "sentinel.bin"; sentinel_bytes = b"HPR02_VOLROOT_SENTINEL\x00" * 8
                sentinel.write_bytes(sentinel_bytes); sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()
                child_path = {"anchor": anchor, "tenant": tenant, "data": data}[component]
                parked = fixture / (component + ".parked")
                ready, done, error = fixture / "actor.ready", fixture / "actor.done", fixture / "actor.error"
                parent_handles, actor = [], None
                case = {"component": component, "volume_root": root_meta}
                ok = False
                try:
                    # Open fixture relative to the retained volume root; then
                    # open each ancestor relative to its immediately prior handle.
                    parent = root_h
                    # Pin the complete %TEMP% path component-by-component
                    # from the volume root before entering the fixture.
                    for temp_component in temp.parts[1:]:
                        st, h = _open_relative(ntdll, parent, temp_component)
                        self.assertEqual(st, 0, f"temp component {temp_component}: 0x{st:08X}")
                        parent_handles.append(h); parent = h
                    fixture_h_status, fixture_h = _open_relative(ntdll, parent, fixture.name)
                    self.assertEqual(fixture_h_status, 0, f"fixture open 0x{fixture_h_status:08X}")
                    parent_handles.append(fixture_h); parent = fixture_h
                    for ancestor in ancestors:
                        st, h = _open_relative(ntdll, parent, ancestor)
                        self.assertEqual(st, 0, f"ancestor {ancestor}: 0x{st:08X}")
                        parent_handles.append(h); parent = h
                    case["parent"] = _assert_handle(kernel32, parent, "race parent")
                    original_h = _win32_open_dir(kernel32, str(child_path))
                    try: case["original_child"] = _assert_handle(kernel32, original_h, "original child")
                    finally: kernel32.CloseHandle(original_h)
                    actor = subprocess.Popen([sys.executable, "-c", _ACTOR, str(child_path), str(parked), str(target), str(ready), str(done), str(error)],
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                    ready.write_text("parent handle pinned", encoding="ascii")
                    deadline = time.monotonic() + 25
                    while not done.exists() and not error.exists():
                        if actor.poll() is not None or time.monotonic() > deadline:
                            out, err = actor.communicate(timeout=3)
                            raise AssertionError("race actor failed: " + (error.read_text() if error.exists() else "") + out + err)
                        time.sleep(.005)
                    out, err = actor.communicate(timeout=5)
                    self.assertEqual(actor.returncode, 0, out + err)
                    parked_h = _win32_open_dir(kernel32, str(parked))
                    target_h = _win32_open_dir(kernel32, str(target))
                    try:
                        case["parked"] = _assert_handle(kernel32, parked_h, "parked original")
                        case["target"] = _assert_handle(kernel32, target_h, "external target")
                    finally:
                        kernel32.CloseHandle(parked_h); kernel32.CloseHandle(target_h)
                    self.assertEqual(case["original_child"]["file_id"], case["parked"]["file_id"])
                    self.assertEqual(case["original_child"]["volume_serial"], case["parked"]["volume_serial"])
                    self.assertNotEqual(case["parked"]["file_id"], case["target"]["file_id"], "parked original and external target unexpectedly share a file ID")
                    status, substituted = _open_relative(ntdll, parent, component)
                    case["relative_open_status"] = f"0x{status:08X}"
                    if status == 0:
                        case["relative_opened_handle"] = _assert_handle(kernel32, substituted, "substituted child")
                        kernel32.CloseHandle(substituted)
                    case["external_lock_exists"] = (target / ".foq6.runtime.lock").exists()
                    case["sentinel_sha256_before"] = sentinel_hash
                    case["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
                    self.assertIn(case["relative_open_status"], ["0xC000050B", "0xC0000280", "0xC0000034"], json.dumps(case, sort_keys=True))
                    self.assertFalse(case["external_lock_exists"])
                    self.assertEqual(case["sentinel_sha256_after"], sentinel_hash)
                    case["result"] = "PASS_FAIL_CLOSED"
                    all_evidence["cases"].append(case); ok = True
                finally:
                    if actor is not None and actor.poll() is None: actor.kill(); actor.wait(timeout=5)
                    for h in reversed(parent_handles): kernel32.CloseHandle(h)
                    if ok:
                        # Remove the junction itself without following it.
                        if child_path.exists() and os.path.samefile(child_path, target): os.rmdir(child_path)
                        shutil.rmtree(fixture, ignore_errors=True)
                    else:
                        (fixture / "HPR02_VOLUME_ROOT_RACE_EVIDENCE.json").write_text(json.dumps(case, indent=2, sort_keys=True), encoding="utf-8")
                        print("HPR02_VOLUME_ROOT_RACE_FIXTURE_PRESERVED=" + str(fixture))
            all_evidence["result"] = "PASS_ALL_PARENT_RELATIVE_RACE_BOUNDARIES"
            print("HPR02_VOLUME_ROOT_RACE_EVIDENCE=" + json.dumps(all_evidence, sort_keys=True))
        finally:
            artifact_dir = Path(os.environ.get("RUNNER_TEMP", tempfile.gettempdir())) / "hpr02-traversal-boundary"
            artifact_dir.mkdir(parents=True, exist_ok=True)
            (artifact_dir / "HPR02_VOLUME_ROOT_RACE_EVIDENCE.json").write_text(json.dumps(all_evidence, indent=2, sort_keys=True), encoding="utf-8")
            kernel32.CloseHandle(root_h)


    def test_race_at_fixture_root_boundary_from_retained_temp_handle(self):
        """Race the first disposable fixture child from its retained temp parent."""
        if os.name != "nt": self.skipTest("Windows-only parent-relative fixture-root race")
        kernel32, ntdll = ctypes.WinDLL("kernel32", use_last_error=True), ctypes.WinDLL("ntdll")
        _configure(kernel32, ntdll)
        temp = Path(tempfile.gettempdir())
        volume_root = temp.drive + "\\"
        root_h = _win32_open_dir(kernel32, volume_root)
        root_meta = _assert_handle(kernel32, root_h, "volume root")
        fixture_name = "foq6-hpr02-fixture-root-race-" + os.urandom(5).hex()
        fixture = temp / fixture_name
        parked = temp / (fixture_name + ".parked")
        target = temp / (fixture_name + ".external")
        fixture.mkdir()
        target.mkdir()
        sentinel = target / "sentinel.bin"
        sentinel_bytes = b"HPR02_FIXTURE_ROOT_SENTINEL\\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()
        control = temp / (fixture_name + ".control")
        control.mkdir()
        ready, done, error = control / "actor.ready", control / "actor.done", control / "actor.error"
        parent_handles, actor = [], None
        evidence = {"test": "fixture-root boundary parent-relative junction race",
                    "component": fixture_name, "volume_root": root_meta}
        try:
            parent = root_h
            for component in temp.parts[1:]:
                status, h = _open_relative(ntdll, parent, component)
                self.assertEqual(status, 0, f"temp component {component}: 0x{status:08X}")
                parent_handles.append(h)
                parent = h
            evidence["parent"] = _assert_handle(kernel32, parent, "retained temp parent")
            original_status, original_h = _open_relative(ntdll, parent, fixture_name)
            self.assertEqual(original_status, 0, f"fixture original open: 0x{original_status:08X}")
            try:
                evidence["original_child"] = _assert_handle(kernel32, original_h, "fixture original child")
            finally:
                kernel32.CloseHandle(original_h)

            actor = subprocess.Popen(
                [sys.executable, "-c", _ACTOR, str(fixture), str(parked), str(target),
                 str(ready), str(done), str(error)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            ready.write_text("temp parent handle pinned", encoding="ascii")
            deadline = time.monotonic() + 25
            while not done.exists() and not error.exists():
                if actor.poll() is not None or time.monotonic() > deadline:
                    out, err = actor.communicate(timeout=3)
                    raise AssertionError("fixture-root actor failed: " +
                        (error.read_text() if error.exists() else "") + out + err)
                time.sleep(.005)
            out, err = actor.communicate(timeout=5)
            self.assertEqual(actor.returncode, 0, out + err)

            parked_h = _win32_open_dir(kernel32, str(parked))
            target_h = _win32_open_dir(kernel32, str(target))
            try:
                evidence["parked"] = _assert_handle(kernel32, parked_h, "parked fixture root")
                evidence["target"] = _assert_handle(kernel32, target_h, "external fixture target")
            finally:
                kernel32.CloseHandle(parked_h)
                kernel32.CloseHandle(target_h)
            self.assertEqual(evidence["original_child"]["file_id"], evidence["parked"]["file_id"])
            self.assertEqual(evidence["original_child"]["volume_serial"], evidence["parked"]["volume_serial"])
            self.assertNotEqual(evidence["parked"]["file_id"], evidence["target"]["file_id"])

            status, opened = _open_relative(ntdll, parent, fixture_name)
            evidence["relative_open_status"] = f"0x{status:08X}"
            if status == 0:
                evidence["relative_opened_handle"] = _assert_handle(kernel32, opened, "unexpected fixture-root open")
                kernel32.CloseHandle(opened)
            evidence["external_lock_exists"] = (target / ".foq6.runtime.lock").exists()
            evidence["sentinel_sha256_before"] = sentinel_hash
            evidence["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            self.assertEqual(evidence["relative_open_status"], "0xC000050B", json.dumps(evidence, sort_keys=True))
            self.assertFalse(evidence["external_lock_exists"])
            self.assertEqual(evidence["sentinel_sha256_after"], sentinel_hash)
            evidence["result"] = "PASS_FIXTURE_ROOT_FAIL_CLOSED"
            artifact_dir = Path(os.environ.get("RUNNER_TEMP", tempfile.gettempdir())) / "hpr02-traversal-boundary"
            artifact_dir.mkdir(parents=True, exist_ok=True)
            (artifact_dir / "HPR02_FIXTURE_ROOT_RACE_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8")
            print("HPR02_FIXTURE_ROOT_RACE_EVIDENCE=" + json.dumps(evidence, sort_keys=True))
        except BaseException:
            evidence["result"] = "FAIL_FIXTURE_ROOT_RACE"
            (temp / (fixture_name + ".failure.json")).write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8")
            raise
        finally:
            if actor is not None and actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            for h in reversed(parent_handles):
                kernel32.CloseHandle(h)
            kernel32.CloseHandle(root_h)
            # Remove only the junction itself; never recurse through it.
            if fixture.exists() and os.path.samefile(fixture, target):
                os.rmdir(fixture)
            shutil.rmtree(parked, ignore_errors=True)
            if fixture.exists() and os.path.samefile(fixture, target):
                os.rmdir(fixture)
            shutil.rmtree(fixture, ignore_errors=True)
            shutil.rmtree(target, ignore_errors=True)
            shutil.rmtree(control, ignore_errors=True)


    def test_mid_chain_open_failure_closes_every_previously_acquired_handle(self):
        """A failed child open must not leak any earlier parent handles."""
        if os.name != "nt":
            self.skipTest("Windows-only handle-lifecycle failure-path test")
        kernel32, ntdll = ctypes.WinDLL("kernel32", use_last_error=True), ctypes.WinDLL("ntdll")
        _configure(kernel32, ntdll)
        temp = Path(tempfile.gettempdir())
        root_handle = _win32_open_dir(kernel32, temp.drive + "\\\\")
        acquired = []
        failure_status = None
        try:
            parent = root_handle
            for component in temp.parts[1:]:
                status, child = _open_relative(ntdll, parent, component)
                self.assertEqual(status, 0, f"precondition component {component}: 0x{status:08X}")
                self.assertTrue(child and child != INVALID_HANDLE_VALUE)
                acquired.append(child)
                parent = child

            # A cryptographically unpredictable, non-created name makes this
            # a deterministic negative lookup without touching external paths.
            missing = "foq6-hpr02-must-not-exist-" + os.urandom(16).hex()
            failure_status, failed_handle = _open_relative(ntdll, parent, missing)
            self.assertNotEqual(failure_status, 0, "missing child unexpectedly opened")
            self.assertFalse(failed_handle and failed_handle != INVALID_HANDLE_VALUE)
        finally:
            for handle in reversed(acquired):
                self.assertTrue(kernel32.CloseHandle(handle), ctypes.WinError(ctypes.get_last_error()))
            self.assertTrue(kernel32.CloseHandle(root_handle), ctypes.WinError(ctypes.get_last_error()))

        # Validate closure after cleanup; a still-valid handle is a hard failure.
        for index, handle in enumerate(acquired):
            flags = wintypes.DWORD()
            self.assertFalse(
                kernel32.GetHandleInformation(handle, ctypes.byref(flags)),
                f"parent handle {index} remained valid after failed traversal cleanup",
            )
        flags = wintypes.DWORD()
        self.assertFalse(
            kernel32.GetHandleInformation(root_handle, ctypes.byref(flags)),
            "volume-root handle remained valid after failed traversal cleanup",
        )
        print("HPR02_MID_CHAIN_FAILURE_CLEANUP=PASS")
        print("HPR02_MID_CHAIN_FAILURE_NTSTATUS=0x%08X" % failure_status)

    def test_integrated_volume_root_chain_creates_lock_from_retained_final_data_handle(self):
        """Join the test-only root-to-data chain to relative lock creation.

        The runner volume root is only a test anchor, not authenticated
        production provisioning. The actor replaces the data pathname after
        the final directory handle is retained; the lock must be created in
        that retained directory, never through the substituted junction.
        """
        if os.name != "nt":
            self.skipTest("Windows-only integrated handle-chain prototype")
        import msvcrt

        kernel32, ntdll = ctypes.WinDLL("kernel32", use_last_error=True), ctypes.WinDLL("ntdll")
        _configure(kernel32, ntdll)
        temp = Path(tempfile.gettempdir())
        trusted_guid = os.environ.get("FOQ6_HPR02_TRUSTED_VOLUME_GUID", "")
        expected_serial = os.environ.get("FOQ6_HPR02_EXPECTED_VOLUME_SERIAL", "").upper()
        expected_root_file_id = os.environ.get("FOQ6_HPR02_EXPECTED_ROOT_FILE_ID", "").upper()
        artifact_dir = Path(os.environ.get("RUNNER_TEMP", tempfile.gettempdir())) / "hpr02-traversal-boundary"
        artifact_dir.mkdir(parents=True, exist_ok=True)
        if not trusted_guid or not expected_serial:
            blocked = {
                "test": "configured-trusted-volume-guid-integrated-chain-lock-leaf",
                "result": "BLOCKED",
                "reason": "INDEPENDENT_TRUSTED_VOLUME_CONFIGURATION_MISSING",
                "required": ["FOQ6_HPR02_TRUSTED_VOLUME_GUID", "FOQ6_HPR02_EXPECTED_VOLUME_SERIAL"],
                "discovery_used": False,
                "fallback_used": False,
            }
            (artifact_dir / "HPR02_CONFIGURED_TRUSTED_ROOT_INTEGRATED_EVIDENCE.json").write_text(
                json.dumps(blocked, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_CONFIGURED_TRUSTED_ROOT_INTEGRATED_EVIDENCE=" + json.dumps(blocked, sort_keys=True))
            self.skipTest("BLOCKED: independently provisioned trusted Volume GUID and serial are absent")
        guid_pattern = r"^\\\\\?\\Volume\{[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}\}\\$"
        if (not re.fullmatch(guid_pattern, trusted_guid)
                or len(expected_serial) != 16 or any(ch not in "0123456789ABCDEF" for ch in expected_serial)
                or (expected_root_file_id and (len(expected_root_file_id) != 32 or any(ch not in "0123456789ABCDEF" for ch in expected_root_file_id)))):
            self.fail("INVALID_INDEPENDENT_TRUSTED_VOLUME_CONFIGURATION")
        fixture_name = "foq6-hpr02-integrated-" + os.urandom(5).hex()
        fixture = temp / fixture_name
        anchor, tenant, data = fixture / "anchor", fixture / "anchor" / "tenant", fixture / "anchor" / "tenant" / "data"
        target = fixture / "external-target"
        data.mkdir(parents=True)
        target.mkdir()
        parked = tenant / "data.original.parked"
        sentinel = target / "external-sentinel.bin"
        sentinel_bytes = b"HPR02_INTEGRATED_EXTERNAL_SENTINEL\\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()
        ready, done, error = fixture / "actor.ready", fixture / "actor.done", fixture / "actor.error"
        actor_source = r"""
import json, os, subprocess, sys, time
from pathlib import Path
child, parked, target, ready, done, error = map(Path, sys.argv[1:])
try:
    deadline = time.monotonic() + 20
    while not ready.exists():
        if time.monotonic() > deadline:
            raise RuntimeError("integrated actor timed out waiting for retained data handle")
        time.sleep(.005)
    original = [os.stat(child).st_dev, os.stat(child).st_ino]
    os.replace(child, parked)
    env = os.environ.copy()
    env["HPR02_LINK_PATH"] = str(child)
    env["HPR02_TARGET_PATH"] = str(target)
    result = subprocess.run(
        ["pwsh", "-NoProfile", "-Command",
         "New-Item -ItemType Junction -Path $env:HPR02_LINK_PATH -Target $env:HPR02_TARGET_PATH | Out-Null"],
        capture_output=True, text=True, timeout=12, env=env,
    )
    if result.returncode:
        raise RuntimeError("junction creation failed: " + result.stderr)
    if not os.path.samefile(child, target):
        raise RuntimeError("junction does not resolve to external target")
    done.write_text(json.dumps({
        "original_identity": original,
        "parked_identity": [os.stat(parked).st_dev, os.stat(parked).st_ino],
        "target_identity": [os.stat(target).st_dev, os.stat(target).st_ino],
        "junction_resolves_to_target": os.path.samefile(child, target),
    }), encoding="utf-8")
except BaseException as exc:
    error.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
    raise
"""
        root_handle = None
        handles = []
        actor = None
        lock_handle = None
        success = False
        evidence = {
            "test": "integrated volume-root -> data handle -> relative lock leaf",
            "scope": "Test-only independently configured Volume GUID anchor; provisioning authority itself remains a separate qualification gate.",
            "configured_volume_guid": trusted_guid,
            "expected_volume_serial": expected_serial,
            "expected_root_file_id_configured": bool(expected_root_file_id),
            "discovery_used": False,
            "fallback_used": False,
            "fixture": str(fixture),
            "sentinel_sha256_before": sentinel_hash,
            "components": [],
        }
        try:
            root_handle = _win32_open_dir(kernel32, trusted_guid)
            root_meta = _assert_handle(kernel32, root_handle, "configured trusted Volume GUID root")
            self.assertTrue(root_meta["file_attributes"] & 0x10, "configured Volume GUID handle is not a directory")
            self.assertFalse(root_meta["is_reparse_point"], "configured Volume GUID handle is a reparse point")
            self.assertEqual(root_meta["volume_serial"], expected_serial, "configured Volume GUID handle serial mismatch")
            if expected_root_file_id:
                self.assertEqual(root_meta["file_id"], expected_root_file_id, "configured Volume GUID root File ID mismatch")
            evidence["volume_root"] = root_meta
            parent = root_handle
            parent_meta = root_meta
            components = list(temp.parts[1:]) + [fixture_name, "anchor", "tenant", "data"]
            for component in components:
                status, child_handle = _open_relative(ntdll, parent, component)
                self.assertEqual(status, 0, f"{component}: NTSTATUS=0x{status:08X}")
                handles.append(child_handle)
                child_meta = _assert_handle(kernel32, child_handle, component)
                self.assertEqual(child_meta["volume_serial"], root_meta["volume_serial"])
                self.assertFalse(child_meta["is_reparse_point"], f"{component} is a reparse point")
                evidence["components"].append({
                    "name": component,
                    "parent_file_id": parent_meta["file_id"],
                    "child": child_meta,
                    "relative_open_status": f"0x{status:08X}",
                })
                parent, parent_meta = child_handle, child_meta

            final_data_handle = handles[-1]
            evidence["final_data_handle"] = parent_meta
            actor = subprocess.Popen(
                [sys.executable, "-c", actor_source, str(data), str(parked), str(target),
                 str(ready), str(done), str(error)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            ready.write_text("FINAL_DATA_HANDLE_RETAINED", encoding="ascii")
            deadline = time.monotonic() + 25
            while not done.exists() and not error.exists():
                if actor.poll() is not None or time.monotonic() > deadline:
                    out, err = actor.communicate(timeout=3)
                    raise AssertionError(
                        "integrated actor failed: "
                        + (error.read_text(encoding="utf-8") if error.exists() else "")
                        + out + err
                    )
                time.sleep(.005)
            actor_out, actor_err = actor.communicate(timeout=5)
            self.assertEqual(actor.returncode, 0, actor_out + actor_err)
            actor_evidence = json.loads(done.read_text(encoding="utf-8"))
            evidence["actor"] = actor_evidence
            self.assertEqual(actor_evidence["original_identity"], actor_evidence["parked_identity"])
            self.assertNotEqual(actor_evidence["parked_identity"], actor_evidence["target_identity"])
            self.assertTrue(actor_evidence["junction_resolves_to_target"])
            self.assertTrue(os.path.samefile(data, target))

            # Create the leaf relative to the exact final handle from the chain.
            # OBJ_DONT_REPARSE is retained; the leaf handle is inspected before
            # any byte write and then used for the byte-range lock.
            leaf_name, leaf_keepalive = _unicode(".foq6.runtime.lock")
            leaf_attributes = OBJECT_ATTRIBUTES(
                ctypes.sizeof(OBJECT_ATTRIBUTES), final_data_handle,
                ctypes.pointer(leaf_name), OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
                None, None,
            )
            io_status, lock_handle = IO_STATUS_BLOCK(), wintypes.HANDLE()
            generic_read, generic_write = 0x80000000, 0x40000000
            file_open_if, file_non_directory = 3, 0x40
            status = ntdll.NtCreateFile(
                ctypes.byref(lock_handle),
                generic_read | generic_write | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                ctypes.byref(leaf_attributes), ctypes.byref(io_status), None,
                FILE_ATTRIBUTE_NORMAL, FILE_SHARE_READ | FILE_SHARE_WRITE,
                file_open_if, file_non_directory | FILE_SYNCHRONOUS_IO_NONALERT,
                None, 0,
            )
            evidence["relative_lock_open_status"] = f"0x{status & 0xFFFFFFFF:08X}"
            self.assertGreaterEqual(status, 0, evidence["relative_lock_open_status"])
            _ = leaf_keepalive

            lock_meta = _assert_handle(kernel32, lock_handle, "relative lock leaf")
            evidence["lock_leaf_handle"] = lock_meta
            self.assertEqual(lock_meta["volume_serial"], root_meta["volume_serial"])
            self.assertFalse(lock_meta["is_reparse_point"])

            class FILE_STANDARD_INFO(ctypes.Structure):
                _fields_ = [
                    ("AllocationSize", ctypes.c_longlong),
                    ("EndOfFile", ctypes.c_longlong),
                    ("NumberOfLinks", wintypes.DWORD),
                    ("DeletePending", wintypes.BOOLEAN),
                    ("Directory", wintypes.BOOLEAN),
                ]

            standard = FILE_STANDARD_INFO()
            self.assertTrue(kernel32.GetFileInformationByHandleEx(
                lock_handle, 1, ctypes.byref(standard), ctypes.sizeof(standard)
            ), ctypes.WinError(ctypes.get_last_error()))
            evidence["lock_leaf_standard_info"] = {
                "number_of_links": int(standard.NumberOfLinks),
                "delete_pending": bool(standard.DeletePending),
                "directory": bool(standard.Directory),
            }
            self.assertEqual(int(standard.NumberOfLinks), 1)
            self.assertFalse(bool(standard.DeletePending))
            self.assertFalse(bool(standard.Directory))

            fd = msvcrt.open_osfhandle(lock_handle.value, os.O_RDWR | os.O_BINARY)
            lock_handle = None  # CRT descriptor now owns the native handle.
            with os.fdopen(fd, "r+b", buffering=0) as lock_file:
                lock_file.seek(0, os.SEEK_END)
                if lock_file.tell() == 0:
                    lock_file.write(b"\x00")
                    lock_file.flush()
                lock_file.seek(0)
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                evidence["byte_range_lock"] = "PASS"
                # Match RuntimeProcessLock metadata semantics while retaining
                # the exact CRT/native handle used for the byte-range lock.
                lock_identity_before_metadata = _assert_handle(
                    kernel32, msvcrt.get_osfhandle(fd), "lock leaf before PID metadata"
                )
                pid_record = f"pid={os.getpid()}\n".encode("ascii")
                lock_file.seek(1)
                lock_file.truncate()
                lock_file.write(pid_record)
                lock_file.flush()
                os.fsync(fd)
                lock_identity_after_metadata = _assert_handle(
                    kernel32, msvcrt.get_osfhandle(fd), "lock leaf after PID metadata"
                )
                evidence["lock_identity_before_metadata"] = lock_identity_before_metadata
                evidence["lock_identity_after_metadata"] = lock_identity_after_metadata
                self.assertEqual(lock_identity_after_metadata, lock_identity_before_metadata)
                evidence["pid_metadata_same_handle"] = True
                # msvcrt.locking unlocks from the current file position; the
                # metadata write moved it past byte zero, so return to the
                # exact byte range acquired above before releasing the lock.
                lock_file.seek(0)
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)

            parked_lock = parked / ".foq6.runtime.lock"
            external_lock = target / ".foq6.runtime.lock"
            evidence["parked_lock_exists"] = parked_lock.exists()
            evidence["external_lock_exists"] = external_lock.exists()
            evidence["pid_metadata_bytes_match"] = parked_lock.read_bytes() == (b"\x00" + pid_record)
            self.assertTrue(evidence["pid_metadata_bytes_match"])
            evidence["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            evidence["sentinel_bytes_unchanged"] = sentinel.read_bytes() == sentinel_bytes
            self.assertTrue(parked_lock.exists())
            self.assertFalse(external_lock.exists())
            self.assertTrue(evidence["sentinel_bytes_unchanged"])
            self.assertEqual(evidence["sentinel_sha256_after"], sentinel_hash)
            evidence["result"] = "PASS_CONFIGURED_TRUSTED_ROOT_INTEGRATED_CHAIN_LOCK_LEAF_ANCHORED"
            evidence["provisioning_status"] = "NOT_QUALIFIED"
            evidence["trusted_root_handle_serial_matched"] = True
            evidence["trusted_root_handle_file_id_matched"] = bool(expected_root_file_id)
            artifact_dir = Path(os.environ.get("RUNNER_TEMP", tempfile.gettempdir())) / "hpr02-traversal-boundary"
            artifact_dir.mkdir(parents=True, exist_ok=True)
            (artifact_dir / "HPR02_CONFIGURED_TRUSTED_ROOT_INTEGRATED_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_CONFIGURED_TRUSTED_ROOT_INTEGRATED_EVIDENCE=" + json.dumps(evidence, sort_keys=True))
            success = True
        except BaseException:
            evidence["result"] = "FAIL_INTEGRATED_CHAIN_LOCK_LEAF"
            try:
                (fixture / "HPR02_INTEGRATED_CHAIN_LOCK_FAILURE.json").write_text(
                    json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                )
            except OSError:
                pass
            raise
        finally:
            if actor is not None and actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            if lock_handle:
                kernel32.CloseHandle(lock_handle)
            for handle in reversed(handles):
                kernel32.CloseHandle(handle)
            if root_handle:
                kernel32.CloseHandle(root_handle)
            if success:
                # Remove the junction itself, never recurse through it.
                if data.exists() and os.path.samefile(data, target):
                    os.rmdir(data)
                shutil.rmtree(fixture, ignore_errors=True)
            else:
                print("HPR02_INTEGRATED_CHAIN_LOCK_FIXTURE_PRESERVED=" + str(fixture), file=sys.stderr)


class HPR02FileOpenReparsePointRelativePrototype(unittest.TestCase):
    def test_relative_file_open_reparse_point_opens_link_itself_for_handle_inspection(self):
        """Compare a documented final-component reparse-open route.

        This is test-only evidence. It omits OBJ_DONT_REPARSE and both
        DIRECTORY_FILE create options, then decides from the returned handle
        whether the component is an ordinary directory or a reparse point.
        """
        if os.name != "nt":
            self.skipTest("Windows-only FILE_OPEN_REPARSE_POINT relative-open probe")
        kernel32, ntdll = ctypes.WinDLL("kernel32", use_last_error=True), ctypes.WinDLL("ntdll")
        _configure(kernel32, ntdll)
        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-open-reparse-relative-"))
        data = root / "data"
        nested = data / "nested"
        target = root / "external-target"
        parked = root / "data.original.parked"
        data.mkdir(parents=True)
        nested.mkdir()
        target.mkdir()
        sentinel = target / "sentinel.bin"
        sentinel_bytes = b"HPR02_FILE_OPEN_REPARSE_POINT_SENTINEL\\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()
        ready, done, error = root / "actor.ready", root / "actor.done", root / "actor.error"
        parent_handle = None
        ordinary_handle = None
        nested_handle = None
        reparse_handle = None
        actor = None
        succeeded = False
        evidence = {
            "test": "relative NtCreateFile FILE_OPEN_REPARSE_POINT without OBJ_DONT_REPARSE or DIRECTORY_FILE",
            "scope": "Disposable fixture only; no production backend integration.",
            "sentinel_sha256_before": sentinel_hash,
        }
        try:
            parent_handle = _win32_open_dir(kernel32, str(root))
            normal_status, ordinary_handle = _open_relative_inspect_reparse(
                ntdll, parent_handle, "data"
            )
            evidence["ordinary_open_status"] = "0x%08X" % normal_status
            self.assertEqual(normal_status, 0, json.dumps(evidence, sort_keys=True))
            ordinary_meta = _assert_handle(kernel32, ordinary_handle, "ordinary data directory")
            evidence["ordinary_component"] = ordinary_meta
            self.assertTrue(ordinary_meta["file_attributes"] & 0x10, json.dumps(ordinary_meta))
            self.assertFalse(ordinary_meta["is_reparse_point"], json.dumps(ordinary_meta))

            nested_status, nested_handle = _open_relative_inspect_reparse(
                ntdll, ordinary_handle, "nested"
            )
            evidence["nested_open_status"] = "0x%08X" % nested_status
            self.assertEqual(nested_status, 0, json.dumps(evidence, sort_keys=True))
            nested_meta = _assert_handle(kernel32, nested_handle, "nested directory")
            self.assertTrue(nested_meta["file_attributes"] & 0x10, json.dumps(nested_meta))
            self.assertFalse(nested_meta["is_reparse_point"], json.dumps(nested_meta))
            kernel32.CloseHandle(nested_handle)
            nested_handle = None
            kernel32.CloseHandle(ordinary_handle)
            ordinary_handle = None

            actor = subprocess.Popen(
                [sys.executable, "-c", _ACTOR, str(data), str(parked), str(target), str(ready), str(done), str(error)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            ready.write_text("PARENT_HANDLE_RETAINED", encoding="ascii")
            deadline = time.monotonic() + 25
            while not done.exists() and not error.exists():
                if actor.poll() is not None or time.monotonic() > deadline:
                    out, err = actor.communicate(timeout=5)
                    raise AssertionError("FILE_OPEN_REPARSE_POINT actor failed: " + (error.read_text(encoding="utf-8") if error.exists() else "") + out + err)
                time.sleep(0.005)
            actor_out, actor_err = actor.communicate(timeout=5)
            self.assertEqual(actor.returncode, 0, actor_out + actor_err)
            actor_evidence = json.loads(done.read_text(encoding="utf-8"))
            evidence["actor"] = actor_evidence
            self.assertTrue(actor_evidence["junction_installed"])

            reparse_status, reparse_handle = _open_relative_inspect_reparse(
                ntdll, parent_handle, "data"
            )
            evidence["reparse_open_status"] = "0x%08X" % reparse_status
            self.assertEqual(reparse_status, 0, json.dumps(evidence, sort_keys=True))
            reparse_meta = _assert_handle(kernel32, reparse_handle, "junction object itself")
            evidence["opened_component"] = reparse_meta
            self.assertTrue(reparse_meta["is_reparse_point"], json.dumps(reparse_meta))
            self.assertEqual(reparse_meta["reparse_tag"], "0xA0000003", json.dumps(reparse_meta))
            evidence["external_lock_exists"] = (target / ".foq6.runtime.lock").exists()
            evidence["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            self.assertFalse(evidence["external_lock_exists"])
            self.assertEqual(evidence["sentinel_sha256_after"], sentinel_hash)
            evidence["result"] = "PASS_OPENED_REPARSE_OBJECT_AND_DETECTED_TAG"
            succeeded = True
        finally:
            if actor is not None and actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            for handle in (reparse_handle, nested_handle, ordinary_handle, parent_handle):
                if handle and handle != INVALID_HANDLE_VALUE:
                    kernel32.CloseHandle(handle)
            evidence["fixture"] = str(root)
            evidence["sentinel_sha256_after_cleanup_check"] = hashlib.sha256(sentinel.read_bytes()).hexdigest() if sentinel.exists() else None
            if succeeded:
                artifact_dir = Path(os.environ.get("RUNNER_TEMP", tempfile.gettempdir())) / "hpr02-traversal-boundary"
                artifact_dir.mkdir(parents=True, exist_ok=True)
                evidence_path = artifact_dir / "HPR02_FILE_OPEN_REPARSE_POINT_EVIDENCE.json"
                evidence_path.write_text(
                    json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                )
                print("HPR02_FILE_OPEN_REPARSE_POINT_EVIDENCE=" + json.dumps(evidence, sort_keys=True))
                if data.exists() and os.path.samefile(data, target):
                    os.rmdir(data)
                shutil.rmtree(root, ignore_errors=True)
            else:
                (root / "HPR02_FILE_OPEN_REPARSE_POINT_EVIDENCE.json").write_text(
                    json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                )
                print("HPR02_FILE_OPEN_REPARSE_POINT_FIXTURE_PRESERVED=" + str(root), file=sys.stderr)
                print("HPR02_FILE_OPEN_REPARSE_POINT_EVIDENCE=" + json.dumps(evidence, sort_keys=True), file=sys.stderr)


    def test_symlink_and_dangling_symlink_are_opened_as_reparse_objects_not_targets(self):
        """Test-only: inspect directory symlink and dangling symlink by retained parent handle."""
        if os.name != "nt":
            self.skipTest("Windows-only symbolic-link reparse inspection")
        kernel32, ntdll = ctypes.WinDLL("kernel32", use_last_error=True), ctypes.WinDLL("ntdll")
        _configure(kernel32, ntdll)
        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-symlink-inspect-"))
        target = root / "external-target"
        target.mkdir()
        sentinel = target / "sentinel.bin"
        sentinel_bytes = b"HPR02_SYMLINK_SENTINEL\\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()
        live_link = root / "live-directory-link"
        dangling_link = root / "dangling-directory-link"
        missing_target = root / "target-does-not-exist"
        parent_handle = None
        handles = []
        succeeded = False
        evidence = {
            "test": "relative FILE_OPEN_REPARSE_POINT inspection for directory and dangling symlinks",
            "scope": "Disposable NTFS fixture; test-only; no production integration.",
            "expected_symlink_tag": "0xA000000C",
            "sentinel_sha256_before": sentinel_hash,
        }
        try:
            os.symlink(str(target), str(live_link), target_is_directory=True)
            os.symlink(str(missing_target), str(dangling_link), target_is_directory=True)
            self.assertTrue(os.path.islink(live_link))
            self.assertTrue(os.path.islink(dangling_link))
            self.assertFalse(missing_target.exists())

            parent_handle = _win32_open_dir(kernel32, str(root))
            for label, link in (("live", live_link), ("dangling", dangling_link)):
                status, handle = _open_relative_inspect_reparse(ntdll, parent_handle, link.name)
                evidence[label + "_open_status"] = "0x%08X" % status
                self.assertEqual(status, 0, json.dumps(evidence, sort_keys=True))
                handles.append(handle)
                metadata = _assert_handle(kernel32, handle, label + " symbolic link object")
                evidence[label + "_handle"] = metadata
                self.assertTrue(metadata["is_reparse_point"], json.dumps(metadata, sort_keys=True))
                self.assertEqual(metadata["reparse_tag"], "0xA000000C", json.dumps(metadata, sort_keys=True))
                self.assertFalse(metadata["file_attributes"] & 0x10 == 0,
                                 "Expected directory symbolic-link object attributes")
                # Critical invariant: a reparse-point handle is inspected and rejected;
                # it is never supplied as RootDirectory for another open.
                with self.assertRaisesRegex(ValueError, "reparse point"):
                    _require_ordinary_directory_root(kernel32, handle)
                evidence[label + "_root_directory_reuse_guard_rejected"] = True
                evidence[label + "_reparse_handle_reused_as_root_directory"] = False

            evidence["external_lock_exists"] = (target / ".foq6.runtime.lock").exists()
            evidence["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            self.assertFalse(evidence["external_lock_exists"])
            self.assertEqual(evidence["sentinel_sha256_after"], sentinel_hash)
            evidence["result"] = "PASS_LIVE_AND_DANGLING_SYMLINK_OBJECTS_OPENED_AND_TAGGED"
            succeeded = True
        finally:
            for handle in reversed(handles):
                if handle and handle != INVALID_HANDLE_VALUE:
                    kernel32.CloseHandle(handle)
            if parent_handle:
                kernel32.CloseHandle(parent_handle)
            evidence["fixture"] = str(root)
            evidence["sentinel_sha256_after_cleanup_check"] = (
                hashlib.sha256(sentinel.read_bytes()).hexdigest() if sentinel.exists() else None
            )
            artifact_dir = Path(os.environ.get("RUNNER_TEMP", tempfile.gettempdir())) / "hpr02-traversal-boundary"
            artifact_dir.mkdir(parents=True, exist_ok=True)
            evidence_path = artifact_dir / "HPR02_SYMLINK_REPARSE_EVIDENCE.json"
            evidence_path.write_text(json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8")
            print("HPR02_SYMLINK_REPARSE_EVIDENCE=" + json.dumps(evidence, sort_keys=True))
            if succeeded:
                shutil.rmtree(root, ignore_errors=True)
            else:
                print("HPR02_SYMLINK_REPARSE_FIXTURE_PRESERVED=" + str(root), file=sys.stderr)


if __name__ == "__main__":
    unittest.main()
