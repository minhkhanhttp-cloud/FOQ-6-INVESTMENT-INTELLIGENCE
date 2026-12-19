"""Disposable Windows native handle-relative open/rename capability probe.

The probe creates and owns its temporary root. It accepts no caller-supplied
path, never changes ACLs, and never touches FOQ-6 application data.
"""
from __future__ import annotations

import ctypes
import json
import os
import platform
import shutil
import tempfile
import uuid
from ctypes import wintypes
from pathlib import Path


FILE_LIST_DIRECTORY = 0x0001
FILE_ADD_FILE = 0x0002
FILE_TRAVERSE = 0x0020
FILE_READ_ATTRIBUTES = 0x0080
DELETE = 0x00010000
SYNCHRONIZE = 0x00100000
GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_SHARE_ALL = 0x00000007
OPEN_EXISTING = 3
FILE_FLAG_BACKUP_SEMANTICS = 0x02000000
FILE_FLAG_OPEN_REPARSE_POINT = 0x00200000
FILE_OPEN = 1
FILE_OPEN_REPARSE_POINT = 0x00200000
FILE_NON_DIRECTORY_FILE = 0x00000040
FILE_SYNCHRONOUS_IO_NONALERT = 0x00000020
FILE_RENAME_INFO_CLASS = 3
FILE_ID_INFO_CLASS = 18
INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value


class UNICODE_STRING(ctypes.Structure):
    _fields_ = [
        ("Length", wintypes.USHORT),
        ("MaximumLength", wintypes.USHORT),
        ("Buffer", wintypes.LPWSTR),
    ]


class OBJECT_ATTRIBUTES(ctypes.Structure):
    _fields_ = [
        ("Length", wintypes.ULONG),
        ("RootDirectory", wintypes.HANDLE),
        ("ObjectName", ctypes.POINTER(UNICODE_STRING)),
        ("Attributes", wintypes.ULONG),
        ("SecurityDescriptor", ctypes.c_void_p),
        ("SecurityQualityOfService", ctypes.c_void_p),
    ]


class IO_STATUS_BLOCK(ctypes.Structure):
    _fields_ = [("Status", ctypes.c_void_p), ("Information", ctypes.c_size_t)]


class FILE_ID_INFO(ctypes.Structure):
    _fields_ = [
        ("VolumeSerialNumber", ctypes.c_ulonglong),
        ("FileId", ctypes.c_ubyte * 16),
    ]


class FILE_RENAME_INFO(ctypes.Structure):
    _fields_ = [
        ("ReplaceIfExists", wintypes.BOOL),
        ("RootDirectory", wintypes.HANDLE),
        ("FileNameLength", wintypes.DWORD),
        ("FileName", wintypes.WCHAR * 1),
    ]


def win_error(api: str) -> OSError:
    code = ctypes.get_last_error()
    return OSError(code, f"{api} failed: {ctypes.FormatError(code)}")


def configure() -> tuple[ctypes.WinDLL, ctypes.WinDLL]:
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    ntdll = ctypes.WinDLL("ntdll")
    kernel32.CreateFileW.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    ]
    kernel32.CreateFileW.restype = wintypes.HANDLE
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL
    kernel32.GetFileInformationByHandleEx.argtypes = [
        wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
    ]
    kernel32.GetFileInformationByHandleEx.restype = wintypes.BOOL
    kernel32.SetFileInformationByHandle.argtypes = [
        wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
    ]
    kernel32.SetFileInformationByHandle.restype = wintypes.BOOL
    kernel32.FlushFileBuffers.argtypes = [wintypes.HANDLE]
    kernel32.FlushFileBuffers.restype = wintypes.BOOL

    ntdll.NtCreateFile.argtypes = [
        ctypes.POINTER(wintypes.HANDLE), wintypes.ULONG,
        ctypes.POINTER(OBJECT_ATTRIBUTES), ctypes.POINTER(IO_STATUS_BLOCK),
        ctypes.c_void_p, wintypes.ULONG, wintypes.ULONG, wintypes.ULONG,
        wintypes.ULONG, ctypes.c_void_p, wintypes.ULONG,
    ]
    ntdll.NtCreateFile.restype = ctypes.c_long
    return kernel32, ntdll


def open_directory(kernel32: ctypes.WinDLL, path: Path) -> wintypes.HANDLE:
    handle = kernel32.CreateFileW(
        str(path),
        FILE_LIST_DIRECTORY | FILE_ADD_FILE | FILE_TRAVERSE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
        FILE_SHARE_ALL, None, OPEN_EXISTING,
        FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT, None,
    )
    if handle == INVALID_HANDLE_VALUE:
        raise win_error("CreateFileW(directory)")
    return handle


def open_relative(ntdll: ctypes.WinDLL, parent: wintypes.HANDLE, leaf: str) -> wintypes.HANDLE:
    encoded = leaf.encode("utf-16-le")
    name_buffer = ctypes.create_unicode_buffer(leaf)
    name = UNICODE_STRING(
        Length=len(encoded),
        MaximumLength=len(encoded),
        Buffer=ctypes.cast(name_buffer, wintypes.LPWSTR),
    )
    attributes = OBJECT_ATTRIBUTES(
        Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
        RootDirectory=parent,
        ObjectName=ctypes.pointer(name),
        Attributes=0,
        SecurityDescriptor=None,
        SecurityQualityOfService=None,
    )
    io_status = IO_STATUS_BLOCK()
    handle = wintypes.HANDLE()
    status = ntdll.NtCreateFile(
        ctypes.byref(handle),
        GENERIC_READ | GENERIC_WRITE | DELETE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
        ctypes.byref(attributes),
        ctypes.byref(io_status),
        None,
        0,
        FILE_SHARE_ALL,
        FILE_OPEN,
        FILE_NON_DIRECTORY_FILE | FILE_OPEN_REPARSE_POINT | FILE_SYNCHRONOUS_IO_NONALERT,
        None,
        0,
    )
    if status < 0:
        raise OSError(f"NtCreateFile(relative={leaf!r}) NTSTATUS=0x{status & 0xFFFFFFFF:08X}")
    return handle


def file_identity(kernel32: ctypes.WinDLL, handle: wintypes.HANDLE) -> tuple[str, str]:
    info = FILE_ID_INFO()
    if not kernel32.GetFileInformationByHandleEx(
        handle, FILE_ID_INFO_CLASS, ctypes.byref(info), ctypes.sizeof(info)
    ):
        raise win_error("GetFileInformationByHandleEx(FileIdInfo)")
    return (
        f"{info.VolumeSerialNumber:016X}",
        bytes(info.FileId).hex(),
    )


def rename_relative(
    kernel32: ctypes.WinDLL,
    source: wintypes.HANDLE,
    parent: wintypes.HANDLE,
    target_leaf: str,
    replace: bool,
) -> None:
    name_bytes = target_leaf.encode("utf-16-le")
    offset = FILE_RENAME_INFO.FileName.offset
    buffer = ctypes.create_string_buffer(offset + len(name_bytes) + ctypes.sizeof(wintypes.WCHAR))
    info = ctypes.cast(buffer, ctypes.POINTER(FILE_RENAME_INFO)).contents
    info.ReplaceIfExists = bool(replace)
    info.RootDirectory = parent
    info.FileNameLength = len(name_bytes)
    ctypes.memmove(ctypes.addressof(buffer) + offset, name_bytes, len(name_bytes))
    if not kernel32.SetFileInformationByHandle(
        source, FILE_RENAME_INFO_CLASS, ctypes.cast(buffer, ctypes.c_void_p), len(buffer)
    ):
        raise win_error("SetFileInformationByHandle(FileRenameInfo)")


def run_probe() -> dict:
    if os.name != "nt":
        return {"overall_status": "UNKNOWN", "reason": "WINDOWS_REQUIRED"}

    kernel32, ntdll = configure()
    root = Path(tempfile.mkdtemp(prefix=f"foq6-handle-probe-{uuid.uuid4().hex[:8]}-"))
    directory_handle = None
    opened_handles: list[wintypes.HANDLE] = []
    checks: list[dict] = []
    global _LAST_CHECKS
    _LAST_CHECKS = checks
    try:
        source = root / "source.bin"
        destination = root / "published.bin"
        source.write_bytes(b"FOQ6-HANDLE-PROBE-SOURCE-v1")
        destination.write_bytes(b"FOQ6-HANDLE-PROBE-OLD-TARGET")

        directory_handle = open_directory(kernel32, root)
        source_handle = open_relative(ntdll, directory_handle, source.name)
        opened_handles.append(source_handle)
        source_id_before = file_identity(kernel32, source_handle)
        if not kernel32.FlushFileBuffers(source_handle):
            raise win_error("FlushFileBuffers(source handle)")
        checks.append({
            "name": "relative_open_and_file_id",
            "status": "PASS",
            "detail": "NtCreateFile opened the child relative to the retained directory handle; FileIdInfo was readable and FlushFileBuffers succeeded.",
            "volume_serial": source_id_before[0],
            "file_id": source_id_before[1],
        })
        _LAST_CHECKS = list(checks)

        # Existing-target replacement is deliberately exercised only inside
        # this self-created disposable directory.
        rename_relative(kernel32, source_handle, directory_handle, destination.name, True)
        published_handle = open_relative(ntdll, directory_handle, destination.name)
        opened_handles.append(published_handle)
        published_id = file_identity(kernel32, published_handle)
        if published_id != source_id_before:
            raise RuntimeError("IDENTITY_MISMATCH_AFTER_RELATIVE_RENAME")
        checks.append({
            "name": "relative_rename_replace_existing",
            "status": "PASS",
            "detail": "Handle-based rename replaced the disposable target; reopened target identity matches the source handle.",
            "volume_serial": published_id[0],
            "file_id": published_id[1],
        })
        _LAST_CHECKS = list(checks)

        return {
            "overall_status": "PASS",
            "platform": platform.platform(),
            "python": platform.python_version(),
            "architecture": platform.architecture()[0],
            "filesystem_scope": "CI_TEMP_DISPOSABLE_DIRECTORY",
            "writes_performed": True,
            "production_data_touched": False,
            "acl_changes": False,
            "checks": checks,
        }
    finally:
        for handle in reversed(opened_handles):
            kernel32.CloseHandle(handle)
        if directory_handle:
            kernel32.CloseHandle(directory_handle)
        # Cleanup is restricted to the unique root created by this invocation.
        shutil.rmtree(root, ignore_errors=True)


def main() -> int:
    try:
        report = run_probe()
    except Exception as exc:  # preserve a machine-readable fail-closed result
        report = {
            "overall_status": "UNKNOWN",
            "reason": "NATIVE_API_PROBE_ERROR",
            "error_type": type(exc).__name__,
            "error": str(exc),
            "checks_completed_before_error": globals().get("_LAST_CHECKS", []),
            "platform": platform.platform(),
            "python": platform.python_version(),
            "architecture": platform.architecture()[0],
            "production_data_touched": False,
            "acl_changes": False,
        }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report.get("overall_status") == "PASS" else 3


if __name__ == "__main__":
    raise SystemExit(main())
