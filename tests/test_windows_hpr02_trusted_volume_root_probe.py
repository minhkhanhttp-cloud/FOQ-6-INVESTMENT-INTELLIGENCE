"""Test-only trusted Volume GUID root mechanism probe.

The configured Volume GUID and expected serial must be supplied independently
through CI configuration. This module never discovers a candidate root and
never promotes SystemDrive, TEMP, a drive-letter mapping, or a mount point.
Missing configuration is recorded as BLOCKED; negative parser tests still run.
"""
from __future__ import annotations

import ctypes
import json
import os
import re
import unittest
from ctypes import wintypes
from pathlib import Path

GUID_RE = re.compile(
    r"^\\\\\?\\Volume\{[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-"
    r"[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}\}\\$"
)
SERIAL_RE = re.compile(r"^[0-9A-Fa-f]{16}$")
FILE_ID_RE = re.compile(r"^[0-9A-Fa-f]{32}$")

FILE_READ_ATTRIBUTES = 0x0080
FILE_TRAVERSE = 0x0020
FILE_SHARE_READ = 0x00000001
OPEN_EXISTING = 3
FILE_FLAG_BACKUP_SEMANTICS = 0x02000000
FILE_FLAG_OPEN_REPARSE_POINT = 0x00200000
FILE_ATTRIBUTE_DIRECTORY = 0x10
FILE_ATTRIBUTE_REPARSE_POINT = 0x400
FILE_ID_INFO_CLASS = 18
FILE_ATTRIBUTE_TAG_INFO_CLASS = 9
INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value


class FILE_ID_INFO(ctypes.Structure):
    _fields_ = [("VolumeSerialNumber", ctypes.c_ulonglong),
                ("FileId", ctypes.c_ubyte * 16)]


class FILE_ATTRIBUTE_TAG_INFO(ctypes.Structure):
    _fields_ = [("FileAttributes", wintypes.DWORD),
                ("ReparseTag", wintypes.DWORD)]


def validate_inputs(guid: str, serial: str, root_file_id: str = "") -> tuple[str, str, str]:
    if not GUID_RE.fullmatch(guid or ""):
        raise ValueError("INVALID_VOLUME_GUID")
    if not SERIAL_RE.fullmatch(serial or ""):
        raise ValueError("INVALID_EXPECTED_VOLUME_SERIAL")
    if root_file_id and not FILE_ID_RE.fullmatch(root_file_id):
        raise ValueError("INVALID_EXPECTED_ROOT_FILE_ID")
    return guid, serial.upper(), root_file_id.upper()


def _artifact_path() -> Path:
    base = Path(os.environ.get("RUNNER_TEMP") or os.environ.get("TEMP") or ".")
    target = base / "hpr02-trusted-volume-root"
    target.mkdir(parents=True, exist_ok=True)
    return target / "HPR02_TRUSTED_VOLUME_ROOT_PROBE.json"


def _write_evidence(evidence: dict) -> None:
    path = _artifact_path()
    suffix = "NEGATIVE" if "negative" in str(evidence.get("test", "")).lower() else "MECHANISM"
    path = path.with_name(f"HPR02_TRUSTED_VOLUME_ROOT_{suffix}.json")
    path.write_text(json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8")
    print("HPR02_TRUSTED_VOLUME_ROOT_EVIDENCE=" +
          json.dumps(evidence, sort_keys=True))


def _open_and_inspect(guid: str) -> tuple[int, str, int]:
    """Open the configured Volume GUID directly and inspect that exact handle."""
    if os.name != "nt":
        raise RuntimeError("WINDOWS_ONLY")
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateFileW.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    ]
    kernel32.CreateFileW.restype = wintypes.HANDLE
    kernel32.GetFileInformationByHandleEx.argtypes = [
        wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
    ]
    kernel32.GetFileInformationByHandleEx.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL

    handle = kernel32.CreateFileW(
        guid, FILE_READ_ATTRIBUTES | FILE_TRAVERSE, FILE_SHARE_READ,
        None, OPEN_EXISTING,
        FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT, None,
    )
    if handle == INVALID_HANDLE_VALUE:
        err = ctypes.get_last_error()
        raise OSError(err, ctypes.FormatError(err), guid)
    try:
        identity = FILE_ID_INFO()
        if not kernel32.GetFileInformationByHandleEx(
            handle, FILE_ID_INFO_CLASS, ctypes.byref(identity), ctypes.sizeof(identity)
        ):
            err = ctypes.get_last_error()
            raise OSError(err, ctypes.FormatError(err), "FileIdInfo")
        tag = FILE_ATTRIBUTE_TAG_INFO()
        if not kernel32.GetFileInformationByHandleEx(
            handle, FILE_ATTRIBUTE_TAG_INFO_CLASS, ctypes.byref(tag), ctypes.sizeof(tag)
        ):
            err = ctypes.get_last_error()
            raise OSError(err, ctypes.FormatError(err), "FileAttributeTagInfo")
        return (
            int(identity.VolumeSerialNumber),
            bytes(identity.FileId).hex().upper(),
            int(tag.FileAttributes),
        )
    finally:
        if not kernel32.CloseHandle(handle):
            err = ctypes.get_last_error()
            raise OSError(err, ctypes.FormatError(err), "CloseHandle")


class HPR02TrustedVolumeRootProbe(unittest.TestCase):
    def test_negative_configuration_cases_fail_closed(self):
        valid_guid = "\\\\?\\Volume{01234567-89ab-cdef-0123-456789abcdef}\\"
        valid_serial = "0123456789ABCDEF"
        cases = [
            ("missing-guid", "", valid_serial, "", "INVALID_VOLUME_GUID"),
            ("malformed-guid", "C:\\", valid_serial, "", "INVALID_VOLUME_GUID"),
            ("missing-serial", valid_guid, "", "", "INVALID_EXPECTED_VOLUME_SERIAL"),
            ("malformed-serial", valid_guid, "1234", "", "INVALID_EXPECTED_VOLUME_SERIAL"),
            ("malformed-root-id", valid_guid, valid_serial, "1234", "INVALID_EXPECTED_ROOT_FILE_ID"),
        ]
        observed = []
        for name, guid, serial, file_id, expected in cases:
            with self.subTest(case=name):
                with self.assertRaisesRegex(ValueError, expected):
                    validate_inputs(guid, serial, file_id)
                observed.append({"case": name, "result": "REJECTED", "reason": expected})
        _write_evidence({
            "test": "trusted-volume-root-negative-inputs",
            "status": "PASS_NEGATIVE_CASES",
            "cases": observed,
            "scope": "Pure input validation; no volume discovery, open, or filesystem write.",
        })

    def test_configured_volume_guid_root_matches_handle_identity(self):
        if os.name != "nt":
            self.skipTest("Windows-only trusted Volume GUID root mechanism probe")
        guid = os.environ.get("FOQ6_HPR02_TRUSTED_VOLUME_GUID", "")
        serial = os.environ.get("FOQ6_HPR02_EXPECTED_VOLUME_SERIAL", "")
        root_file_id = os.environ.get("FOQ6_HPR02_EXPECTED_ROOT_FILE_ID", "")

        if not guid or not serial:
            evidence = {
                "test": "configured-volume-guid-root-direct-open",
                "status": "BLOCKED",
                "reason": "INDEPENDENT_TRUSTED_VOLUME_CONFIGURATION_MISSING",
                "required": [
                    "FOQ6_HPR02_TRUSTED_VOLUME_GUID",
                    "FOQ6_HPR02_EXPECTED_VOLUME_SERIAL",
                ],
                "optional": ["FOQ6_HPR02_EXPECTED_ROOT_FILE_ID"],
                "discovery_used": False,
                "fallback_used": False,
                "scope": "No candidate was inferred from SystemDrive, TEMP, drive mappings, or volume enumeration.",
            }
            _write_evidence(evidence)
            self.skipTest("BLOCKED: independently provisioned Volume GUID/serial CI variables are absent")

        try:
            guid, serial, root_file_id = validate_inputs(guid, serial, root_file_id)
        except ValueError as exc:
            evidence = {
                "test": "configured-volume-guid-root-direct-open",
                "status": "FAIL",
                "reason": str(exc),
                "discovery_used": False,
                "fallback_used": False,
            }
            _write_evidence(evidence)
            self.fail(json.dumps(evidence, sort_keys=True))

        evidence = {
            "test": "configured-volume-guid-root-direct-open",
            "configured_volume_guid": guid,
            "expected_volume_serial": serial,
            "expected_root_file_id_configured": bool(root_file_id),
            "discovery_used": False,
            "fallback_used": False,
        }
        try:
            actual_serial_int, actual_file_id, attributes = _open_and_inspect(guid)
            actual_serial = f"{actual_serial_int:016X}"
            evidence.update({
                "actual_handle_volume_serial": actual_serial,
                "actual_handle_root_file_id": actual_file_id,
                "handle_file_attributes": f"0x{attributes:08X}",
                "handle_is_directory": bool(attributes & FILE_ATTRIBUTE_DIRECTORY),
                "handle_is_reparse_point": bool(attributes & FILE_ATTRIBUTE_REPARSE_POINT),
            })
            if not (attributes & FILE_ATTRIBUTE_DIRECTORY):
                raise AssertionError("CONFIGURED_ROOT_HANDLE_NOT_DIRECTORY")
            if attributes & FILE_ATTRIBUTE_REPARSE_POINT:
                raise AssertionError("CONFIGURED_ROOT_HANDLE_IS_REPARSE_POINT")
            if actual_serial != serial:
                raise AssertionError("HANDLE_VOLUME_SERIAL_MISMATCH")
            if root_file_id and actual_file_id != root_file_id:
                raise AssertionError("HANDLE_ROOT_FILE_ID_MISMATCH")
            evidence["status"] = "PASS_MECHANISM_ONLY"
            evidence["provisioning_status"] = "NOT_QUALIFIED"
            evidence["scope"] = (
                "Direct configured GUID open and handle-bound identity comparison only; "
                "does not authenticate who provisioned the CI variables."
            )
            _write_evidence(evidence)
        except Exception as exc:
            evidence["status"] = "FAIL"
            evidence["error_type"] = type(exc).__name__
            evidence["error"] = str(exc)
            _write_evidence(evidence)
            raise


if __name__ == "__main__":
    unittest.main(verbosity=2)
