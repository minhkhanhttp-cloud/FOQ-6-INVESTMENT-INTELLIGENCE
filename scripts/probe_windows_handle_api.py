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
FILE_DIRECTORY_FILE = 0x00000001
FILE_OPEN_REPARSE_POINT = 0x00200000
FILE_NON_DIRECTORY_FILE = 0x00000040
FILE_SYNCHRONOUS_IO_NONALERT = 0x00000020
FILE_RENAME_INFO_CLASS = 3
FILE_RENAME_INFO_EX_CLASS = 22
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
    ntdll.NtSetInformationFile.argtypes = [
        wintypes.HANDLE, ctypes.POINTER(IO_STATUS_BLOCK), ctypes.c_void_p,
        wintypes.ULONG, wintypes.ULONG,
    ]
    ntdll.NtSetInformationFile.restype = ctypes.c_long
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


def open_directory_minimal(kernel32: ctypes.WinDLL, path: Path) -> wintypes.HANDLE:
    # The WDK rename guidance recommends only TRAVERSE | READ_ATTRIBUTES
    # on RootDirectory to avoid a sharing conflict with the internal target open.
    handle = kernel32.CreateFileW(
        str(path),
        FILE_TRAVERSE | FILE_READ_ATTRIBUTES,
        FILE_SHARE_ALL, None, OPEN_EXISTING,
        FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT, None,
    )
    if handle == INVALID_HANDLE_VALUE:
        raise win_error("CreateFileW(minimal target directory)")
    return handle


def open_directory_native_minimal(
    ntdll: ctypes.WinDLL, path: Path
) -> tuple[wintypes.HANDLE, str]:
    nt_path = "\\??\\" + str(path)
    encoded = nt_path.encode("utf-16-le")
    name_buffer = ctypes.create_unicode_buffer(nt_path)
    name = UNICODE_STRING(
        Length=len(encoded),
        MaximumLength=len(encoded),
        Buffer=ctypes.cast(name_buffer, wintypes.LPWSTR),
    )
    attributes = OBJECT_ATTRIBUTES(
        Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
        RootDirectory=None,
        ObjectName=ctypes.pointer(name),
        Attributes=0,
        SecurityDescriptor=None,
        SecurityQualityOfService=None,
    )
    io_status = IO_STATUS_BLOCK()
    handle = wintypes.HANDLE()
    status = ntdll.NtCreateFile(
        ctypes.byref(handle),
        FILE_TRAVERSE | FILE_READ_ATTRIBUTES,
        ctypes.byref(attributes),
        ctypes.byref(io_status),
        None,
        0,
        FILE_SHARE_ALL,
        FILE_OPEN,
        FILE_DIRECTORY_FILE | FILE_OPEN_REPARSE_POINT,
        None,
        0,
    )
    status_hex = f"0x{status & 0xFFFFFFFF:08X}"
    if status < 0:
        raise OSError(f"NtCreateFile(minimal target directory) NTSTATUS={status_hex}")
    return handle, status_hex


def open_directory_native(ntdll: ctypes.WinDLL, path: Path) -> tuple[wintypes.HANDLE, str]:
    # Open the disposable directory by its absolute NT path, then retain the
    # returned handle for a separate Win32 RootDirectory-relative rename test.
    nt_path = "\\??\\" + str(path)
    encoded = nt_path.encode("utf-16-le")
    name_buffer = ctypes.create_unicode_buffer(nt_path)
    name = UNICODE_STRING(
        Length=len(encoded),
        MaximumLength=len(encoded),
        Buffer=ctypes.cast(name_buffer, wintypes.LPWSTR),
    )
    attributes = OBJECT_ATTRIBUTES(
        Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
        RootDirectory=None,
        ObjectName=ctypes.pointer(name),
        Attributes=0,
        SecurityDescriptor=None,
        SecurityQualityOfService=None,
    )
    io_status = IO_STATUS_BLOCK()
    handle = wintypes.HANDLE()
    desired_access = (
        FILE_LIST_DIRECTORY | FILE_ADD_FILE | FILE_TRAVERSE
        | FILE_READ_ATTRIBUTES | SYNCHRONIZE
    )
    status = ntdll.NtCreateFile(
        ctypes.byref(handle),
        desired_access,
        ctypes.byref(attributes),
        ctypes.byref(io_status),
        None,
        0,
        FILE_SHARE_ALL,
        FILE_OPEN,
        FILE_DIRECTORY_FILE | FILE_OPEN_REPARSE_POINT | FILE_SYNCHRONOUS_IO_NONALERT,
        None,
        0,
    )
    status_hex = f"0x{status & 0xFFFFFFFF:08X}"
    if status < 0:
        raise OSError(f"NtCreateFile(directory) NTSTATUS={status_hex}")
    return handle, status_hex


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


def build_rename_buffer(parent: wintypes.HANDLE | None, target_leaf: str, replace: bool):
    name_bytes = target_leaf.encode("utf-16-le")
    offset = FILE_RENAME_INFO.FileName.offset
    buffer = ctypes.create_string_buffer(offset + len(name_bytes) + ctypes.sizeof(wintypes.WCHAR))
    info = ctypes.cast(buffer, ctypes.POINTER(FILE_RENAME_INFO)).contents
    info.ReplaceIfExists = bool(replace)
    info.RootDirectory = parent
    info.FileNameLength = len(name_bytes)
    ctypes.memmove(ctypes.addressof(buffer) + offset, name_bytes, len(name_bytes))
    return buffer


def rename_relative_win32(
    kernel32: ctypes.WinDLL,
    source: wintypes.HANDLE,
    parent: wintypes.HANDLE | None,
    target_leaf: str,
    replace: bool,
) -> None:
    buffer = build_rename_buffer(parent, target_leaf, replace)
    if not kernel32.SetFileInformationByHandle(
        source, FILE_RENAME_INFO_CLASS, ctypes.cast(buffer, ctypes.c_void_p), len(buffer)
    ):
        code = ctypes.get_last_error()
        parent_value = getattr(parent, "value", parent) or 0
        evidence = {
            "replace_if_exists": bool(replace),
            "root_directory_handle": int(parent_value),
            "file_name": target_leaf,
            "file_name_utf16_hex": target_leaf.encode("utf-16-le").hex(),
            "file_name_length_bytes": len(target_leaf.encode("utf-16-le")),
            "file_name_offset": FILE_RENAME_INFO.FileName.offset,
            "root_directory_offset": FILE_RENAME_INFO.RootDirectory.offset,
            "file_name_length_offset": FILE_RENAME_INFO.FileNameLength.offset,
            "structure_size": ctypes.sizeof(FILE_RENAME_INFO),
            "buffer_size": len(buffer),
            "buffer_hex": bytes(buffer).hex(),
        }
        raise OSError(
            code,
            "SetFileInformationByHandle(FileRenameInfo) failed: "
            + ctypes.FormatError(code)
            + "; evidence="
            + json.dumps(evidence, sort_keys=True),
        )


def rename_relative_native(
    ntdll: ctypes.WinDLL,
    source: wintypes.HANDLE,
    parent: wintypes.HANDLE,
    target_leaf: str,
    replace: bool,
) -> str:
    buffer = build_rename_buffer(parent, target_leaf, replace)
    io_status = IO_STATUS_BLOCK()
    # Native FILE_INFORMATION_CLASS.FileRenameInformation is 10;
    # Win32 FILE_INFO_BY_HANDLE_CLASS.FileRenameInfo is 3.
    status = ntdll.NtSetInformationFile(
        source, ctypes.byref(io_status), ctypes.cast(buffer, ctypes.c_void_p),
        len(buffer), 10,
    )
    return f"0x{status & 0xFFFFFFFF:08X}"


def run_probe() -> dict:
    if os.name != "nt":
        return {"overall_status": "UNKNOWN", "reason": "WINDOWS_REQUIRED"}

    kernel32, ntdll = configure()
    root = Path(tempfile.mkdtemp(prefix=f"foq6-handle-probe-{uuid.uuid4().hex[:8]}-"))
    directory_handle = None
    native_directory_handle = None
    target_directory_handle = None
    native_target_directory_handle = None
    minimal_target_directory_handle = None
    native_minimal_target_directory_handle = None
    opened_handles: list[wintypes.HANDLE] = []
    checks: list[dict] = []
    global _LAST_CHECKS
    _LAST_CHECKS = checks
    try:
        # Fixture creation is path-based only inside this self-created root.
        # All tested opens and rename operations below are handle-relative.
        fixtures = [
            ("win32-absolute-source.bin", "win32-absolute-target.bin"),
            ("win32-relative-source.bin", "win32-relative-target.bin"),
            ("native-source.bin", "native-target.bin"),
            ("win32-native-dirhandle-source.bin", "win32-native-dirhandle-target.bin"),
            ("win32-cwd-relative-source.bin", "win32-cwd-relative-target.bin"),
            ("win32-ex-source.bin", "win32-ex-target.bin"),
            ("win32-crossdir-source.bin", "win32-crossdir-target.bin"),
            ("win32-ex-crossdir-source.bin", "win32-ex-crossdir-target.bin"),
            ("native-crossdir-source.bin", "native-crossdir-target.bin"),
            ("win32-minimal-target-source.bin", "win32-minimal-target-leaf.bin"),
            ("win32-native-minimal-target-source.bin", "win32-native-minimal-target-leaf.bin"),
            ("win32-ex-minimal-target-source.bin", "win32-ex-minimal-target-leaf.bin"),
            ("native-minimal-target-source.bin", "native-minimal-target-leaf.bin"),
            ("win32-ex-absolute-source.bin", "win32-ex-absolute-target.bin"),
            ("win32-createfile-source.bin", "win32-createfile-target.bin"),
        ]
        for source_name, target_name in fixtures:
            (root / source_name).write_bytes((source_name + "-PAYLOAD").encode("ascii"))
            # Keep the Win32 relative-rename target absent to isolate the
            # RootDirectory case from replacement semantics.
            if source_name not in {
                "win32-relative-source.bin",
                "win32-native-dirhandle-source.bin",
                "win32-cwd-relative-source.bin",
                "win32-ex-source.bin",
                "win32-crossdir-source.bin",
                "win32-ex-crossdir-source.bin",
                "native-crossdir-source.bin",
                "win32-minimal-target-source.bin",
                "win32-native-minimal-target-source.bin",
                "win32-ex-minimal-target-source.bin",
                "native-minimal-target-source.bin",
                "win32-ex-absolute-source.bin",
                "win32-createfile-source.bin",
            }:
                (root / target_name).write_bytes((target_name + "-OLD").encode("ascii"))

        target_directory = root / "rename-target"
        target_directory.mkdir()
        directory_handle = open_directory(kernel32, root)
        target_directory_handle = open_directory(kernel32, target_directory)
        native_target_directory_handle, target_directory_open_status = open_directory_native(
            ntdll, target_directory
        )
        minimal_target_directory_handle = open_directory_minimal(
            kernel32, target_directory
        )
        native_minimal_target_directory_handle, minimal_target_open_status = (
            open_directory_native_minimal(ntdll, target_directory)
        )
        source_handle = open_relative(ntdll, directory_handle, fixtures[0][0])
        opened_handles.append(source_handle)
        source_id = file_identity(kernel32, source_handle)
        if not kernel32.FlushFileBuffers(source_handle):
            raise win_error("FlushFileBuffers(source handle)")
        checks.append({
            "name": "relative_open_file_id_and_flush",
            "status": "PASS",
            "detail": "NtCreateFile relative open, FileIdInfo and FlushFileBuffers succeeded.",
            "volume_serial": source_id[0],
            "file_id": source_id[1],
        })
        _LAST_CHECKS = list(checks)

        # Controlled Win32 A/B: absolute target with RootDirectory=NULL first,
        # then a separate relative target using the retained directory handle.
        try:
            rename_relative_win32(
                kernel32, source_handle, None, str(root / fixtures[0][1]), True
            )
            win32_absolute_target = open_relative(ntdll, directory_handle, fixtures[0][1])
            opened_handles.append(win32_absolute_target)
            if file_identity(kernel32, win32_absolute_target) != source_id:
                raise RuntimeError("WIN32_ABSOLUTE_RENAME_IDENTITY_MISMATCH")
            checks.append({
                "name": "win32_set_file_information_by_handle_absolute_rename_root_null",
                "status": "PASS",
                "detail": "Win32 FileRenameInfo class 3 succeeded with RootDirectory=NULL and an absolute disposable target path.",
            })
        except Exception as exc:
            checks.append({
                "name": "win32_set_file_information_by_handle_absolute_rename_root_null",
                "status": "UNKNOWN",
                "detail": str(exc),
            })
        _LAST_CHECKS = list(checks)

        relative_source = open_relative(ntdll, directory_handle, fixtures[1][0])
        opened_handles.append(relative_source)
        relative_source_id = file_identity(kernel32, relative_source)
        try:
            rename_relative_win32(
                kernel32, relative_source, directory_handle, fixtures[1][1], False
            )
            win32_relative_target = open_relative(ntdll, directory_handle, fixtures[1][1])
            opened_handles.append(win32_relative_target)
            if file_identity(kernel32, win32_relative_target) != relative_source_id:
                raise RuntimeError("WIN32_RELATIVE_RENAME_IDENTITY_MISMATCH")
            checks.append({
                "name": "win32_set_file_information_by_handle_relative_rename",
                "status": "PASS",
                "detail": "Win32 FileRenameInfo class 3 replaced the disposable target relative to the retained directory handle.",
            })
        except Exception as exc:
            checks.append({
                "name": "win32_set_file_information_by_handle_relative_rename",
                "status": "UNKNOWN",
                "detail": str(exc),
            })
        _LAST_CHECKS = list(checks)

        # Control: RootDirectory=NULL plus a simple relative leaf resolved
        # against this process's current directory (temporarily set to our
        # disposable root). This is diagnostic only, not a handle-anchored fix.
        cwd_source = open_relative(ntdll, directory_handle, fixtures[4][0])
        opened_handles.append(cwd_source)
        cwd_source_id = file_identity(kernel32, cwd_source)
        original_cwd = os.getcwd()
        try:
            os.chdir(root)
            rename_relative_win32(
                kernel32, cwd_source, None, fixtures[4][1], False
            )
        except Exception as exc:
            checks.append({
                "name": "win32_relative_rename_root_null_current_directory_control",
                "status": "UNKNOWN",
                "detail": str(exc),
            })
        else:
            cwd_target = open_relative(ntdll, directory_handle, fixtures[4][1])
            opened_handles.append(cwd_target)
            if file_identity(kernel32, cwd_target) != cwd_source_id:
                raise RuntimeError("WIN32_CWD_RELATIVE_RENAME_IDENTITY_MISMATCH")
            checks.append({
                "name": "win32_relative_rename_root_null_current_directory_control",
                "status": "PASS",
                "detail": "Win32 FileRenameInfo accepted a simple relative leaf with RootDirectory=NULL while CWD was the disposable directory.",
            })
        finally:
            os.chdir(original_cwd)
        _LAST_CHECKS = list(checks)

        # A/B: obtain the RootDirectory via NtCreateFile rather than CreateFileW.
        # Keep the target absent and ReplaceIfExists=False to isolate the handle
        # provenance from replacement semantics.
        native_directory_handle, directory_open_status = open_directory_native(ntdll, root)
        native_dir_source = open_relative(
            ntdll, native_directory_handle, fixtures[3][0]
        )
        opened_handles.append(native_dir_source)
        native_dir_source_id = file_identity(kernel32, native_dir_source)
        try:
            rename_relative_win32(
                kernel32, native_dir_source, native_directory_handle,
                fixtures[3][1], False
            )
            native_dir_target = open_relative(
                ntdll, native_directory_handle, fixtures[3][1]
            )
            opened_handles.append(native_dir_target)
            if file_identity(kernel32, native_dir_target) != native_dir_source_id:
                raise RuntimeError("WIN32_NTCREATEFILE_DIRECTORY_HANDLE_IDENTITY_MISMATCH")
            checks.append({
                "name": "win32_relative_rename_with_ntcreatefile_directory_handle",
                "status": "PASS",
                "detail": "Win32 FileRenameInfo succeeded with a directory handle returned by NtCreateFile; target identity matched.",
                "directory_open_ntstatus": directory_open_status,
            })
        except Exception as exc:
            checks.append({
                "name": "win32_relative_rename_with_ntcreatefile_directory_handle",
                "status": "UNKNOWN",
                "detail": str(exc),
                "directory_open_ntstatus": directory_open_status,
            })
        _LAST_CHECKS = list(checks)

        # Public Win32 FileRenameInfoEx (class 22) uses the Flags member
        # of FILE_RENAME_INFO. Test whether the Ex class accepts the same
        # directory-relative form that class 3 rejects.
        ex_source = open_relative(ntdll, directory_handle, fixtures[5][0])
        opened_handles.append(ex_source)
        ex_source_id = file_identity(kernel32, ex_source)
        ex_buffer = build_rename_buffer(directory_handle, fixtures[5][1], False)
        if kernel32.SetFileInformationByHandle(
            ex_source,
            FILE_RENAME_INFO_EX_CLASS,
            ctypes.cast(ex_buffer, ctypes.c_void_p),
            len(ex_buffer),
        ):
            ex_target = open_relative(ntdll, directory_handle, fixtures[5][1])
            opened_handles.append(ex_target)
            if file_identity(kernel32, ex_target) != ex_source_id:
                raise RuntimeError("WIN32_RENAME_INFO_EX_IDENTITY_MISMATCH")
            checks.append({
                "name": "win32_file_rename_info_ex_relative",
                "status": "PASS",
                "detail": "SetFileInformationByHandle(FileRenameInfoEx=22) succeeded with a non-null directory handle and relative leaf; target identity matched.",
                "flags": 0,
            })
        else:
            code = ctypes.get_last_error()
            parent_value = getattr(directory_handle, "value", directory_handle) or 0
            ex_evidence = {
                "flags": 0,
                "root_directory_handle": int(parent_value),
                "file_name": fixtures[5][1],
                "file_name_length_bytes": len(fixtures[5][1].encode("utf-16-le")),
                "file_name_offset": FILE_RENAME_INFO.FileName.offset,
                "root_directory_offset": FILE_RENAME_INFO.RootDirectory.offset,
                "file_name_length_offset": FILE_RENAME_INFO.FileNameLength.offset,
                "structure_size": ctypes.sizeof(FILE_RENAME_INFO),
                "buffer_size": len(ex_buffer),
                "buffer_hex": bytes(ex_buffer).hex(),
            }
            checks.append({
                "name": "win32_file_rename_info_ex_relative",
                "status": "UNKNOWN",
                "detail": f"[Errno {code}] FileRenameInfoEx failed: {ctypes.FormatError(code)}; evidence="
                + json.dumps(ex_evidence, sort_keys=True),
                "win32_error": code,
                "flags": 0,
            })
        _LAST_CHECKS = list(checks)

        native_source = open_relative(ntdll, directory_handle, fixtures[2][0])
        opened_handles.append(native_source)
        native_source_id = file_identity(kernel32, native_source)
        native_status = rename_relative_native(
            ntdll, native_source, directory_handle, fixtures[2][1], True
        )
        if native_status != "0x00000000":
            checks.append({
                "name": "native_nt_set_information_file_relative_rename",
                "status": "UNKNOWN",
                "detail": "NtSetInformationFile(FileRenameInformation=10) returned " + native_status,
                "ntstatus": native_status,
            })
        else:
            native_target = open_relative(ntdll, directory_handle, fixtures[2][1])
            opened_handles.append(native_target)
            native_target_id = file_identity(kernel32, native_target)
            if native_target_id != native_source_id:
                raise RuntimeError("NATIVE_RENAME_IDENTITY_MISMATCH")
            checks.append({
                "name": "native_nt_set_information_file_relative_rename",
                "status": "PASS",
                "detail": "NtSetInformationFile class 10 replaced the disposable target relative to the retained directory handle; file identity matched.",
                "ntstatus": native_status,
            })
        _LAST_CHECKS = list(checks)

        # Cross-directory controls: RootDirectory must identify the target
        # directory, distinct from the source's current parent. This matches
        # the native FILE_RENAME_INFORMATION contract for a directory move.
        cross_source = open_relative(ntdll, directory_handle, fixtures[6][0])
        opened_handles.append(cross_source)
        cross_source_id = file_identity(kernel32, cross_source)
        try:
            rename_relative_win32(
                kernel32, cross_source, target_directory_handle,
                fixtures[6][1], False
            )
            cross_target = open_relative(ntdll, target_directory_handle, fixtures[6][1])
            opened_handles.append(cross_target)
            if file_identity(kernel32, cross_target) != cross_source_id:
                raise RuntimeError("WIN32_CROSS_DIRECTORY_RENAME_IDENTITY_MISMATCH")
            checks.append({
                "name": "win32_file_rename_info_cross_directory",
                "status": "PASS",
                "detail": "Win32 FileRenameInfo class 3 succeeded with a distinct target-directory handle; target identity matched.",
            })
        except Exception as exc:
            checks.append({
                "name": "win32_file_rename_info_cross_directory",
                "status": "UNKNOWN",
                "detail": str(exc),
            })
        _LAST_CHECKS = list(checks)

        ex_cross_source = open_relative(ntdll, directory_handle, fixtures[7][0])
        opened_handles.append(ex_cross_source)
        ex_cross_source_id = file_identity(kernel32, ex_cross_source)
        ex_cross_buffer = build_rename_buffer(target_directory_handle, fixtures[7][1], False)
        if kernel32.SetFileInformationByHandle(
            ex_cross_source,
            FILE_RENAME_INFO_EX_CLASS,
            ctypes.cast(ex_cross_buffer, ctypes.c_void_p),
            len(ex_cross_buffer),
        ):
            ex_cross_target = open_relative(
                ntdll, target_directory_handle, fixtures[7][1]
            )
            opened_handles.append(ex_cross_target)
            if file_identity(kernel32, ex_cross_target) != ex_cross_source_id:
                raise RuntimeError("WIN32_RENAME_INFO_EX_CROSS_DIRECTORY_IDENTITY_MISMATCH")
            checks.append({
                "name": "win32_file_rename_info_ex_cross_directory",
                "status": "PASS",
                "detail": "Win32 FileRenameInfoEx class 22 succeeded with a distinct target-directory handle; target identity matched.",
                "flags": 0,
            })
        else:
            code = ctypes.get_last_error()
            ex_cross_evidence = {
                "flags": 0,
                "root_directory_handle": int(getattr(target_directory_handle, "value", target_directory_handle) or 0),
                "file_name": fixtures[7][1],
                "file_name_length_bytes": len(fixtures[7][1].encode("utf-16-le")),
                "file_name_offset": FILE_RENAME_INFO.FileName.offset,
                "root_directory_offset": FILE_RENAME_INFO.RootDirectory.offset,
                "file_name_length_offset": FILE_RENAME_INFO.FileNameLength.offset,
                "structure_size": ctypes.sizeof(FILE_RENAME_INFO),
                "buffer_size": len(ex_cross_buffer),
                "buffer_hex": bytes(ex_cross_buffer).hex(),
            }
            checks.append({
                "name": "win32_file_rename_info_ex_cross_directory",
                "status": "UNKNOWN",
                "detail": f"[Errno {code}] FileRenameInfoEx cross-directory failed: {ctypes.FormatError(code)}; evidence="
                + json.dumps(ex_cross_evidence, sort_keys=True),
                "win32_error": code,
                "flags": 0,
            })
        _LAST_CHECKS = list(checks)

        native_cross_source = open_relative(
            ntdll, directory_handle, fixtures[8][0]
        )
        opened_handles.append(native_cross_source)
        native_cross_source_id = file_identity(kernel32, native_cross_source)
        native_cross_status = rename_relative_native(
            ntdll, native_cross_source, native_target_directory_handle,
            fixtures[8][1], False
        )
        if native_cross_status != "0x00000000":
            checks.append({
                "name": "native_nt_set_information_file_cross_directory",
                "status": "UNKNOWN",
                "detail": "NtSetInformationFile cross-directory rename returned " + native_cross_status,
                "ntstatus": native_cross_status,
                "target_directory_open_ntstatus": target_directory_open_status,
            })
        else:
            native_cross_target = open_relative(
                ntdll, native_target_directory_handle, fixtures[8][1]
            )
            opened_handles.append(native_cross_target)
            if file_identity(kernel32, native_cross_target) != native_cross_source_id:
                raise RuntimeError("NATIVE_CROSS_DIRECTORY_RENAME_IDENTITY_MISMATCH")
            checks.append({
                "name": "native_nt_set_information_file_cross_directory",
                "status": "PASS",
                "detail": "NtSetInformationFile class 10 succeeded with a distinct target-directory handle; target identity matched.",
                "ntstatus": native_cross_status,
                "target_directory_open_ntstatus": target_directory_open_status,
            })
        _LAST_CHECKS = list(checks)

        # Minimal RootDirectory access-mask controls. The native rename
        # guidance recommends TRAVERSE | READ_ATTRIBUTES to avoid sharing
        # conflicts with the kernel's internal target-directory open.
        minimal_source = open_relative(ntdll, directory_handle, fixtures[9][0])
        opened_handles.append(minimal_source)
        minimal_source_id = file_identity(kernel32, minimal_source)
        try:
            rename_relative_win32(
                kernel32, minimal_source, minimal_target_directory_handle,
                fixtures[9][1], False
            )
            minimal_target = open_relative(
                ntdll, target_directory_handle, fixtures[9][1]
            )
            opened_handles.append(minimal_target)
            if file_identity(kernel32, minimal_target) != minimal_source_id:
                raise RuntimeError("WIN32_MINIMAL_TARGET_HANDLE_IDENTITY_MISMATCH")
            checks.append({
                "name": "win32_file_rename_info_cross_directory_minimal_createfile_handle",
                "status": "PASS",
                "detail": "Win32 FileRenameInfo succeeded with a distinct target directory opened with only TRAVERSE | READ_ATTRIBUTES.",
            })
        except Exception as exc:
            checks.append({
                "name": "win32_file_rename_info_cross_directory_minimal_createfile_handle",
                "status": "UNKNOWN",
                "detail": str(exc),
            })
        _LAST_CHECKS = list(checks)

        native_minimal_source = open_relative(
            ntdll, directory_handle, fixtures[10][0]
        )
        opened_handles.append(native_minimal_source)
        native_minimal_source_id = file_identity(kernel32, native_minimal_source)
        try:
            rename_relative_win32(
                kernel32, native_minimal_source,
                native_minimal_target_directory_handle, fixtures[10][1], False
            )
            native_minimal_target = open_relative(
                ntdll, target_directory_handle, fixtures[10][1]
            )
            opened_handles.append(native_minimal_target)
            if file_identity(kernel32, native_minimal_target) != native_minimal_source_id:
                raise RuntimeError("WIN32_NTCREATEFILE_MINIMAL_TARGET_HANDLE_IDENTITY_MISMATCH")
            checks.append({
                "name": "win32_file_rename_info_cross_directory_minimal_ntcreatefile_handle",
                "status": "PASS",
                "detail": "Win32 FileRenameInfo succeeded with a distinct target directory opened by NtCreateFile with only TRAVERSE | READ_ATTRIBUTES.",
                "target_directory_open_ntstatus": minimal_target_open_status,
            })
        except Exception as exc:
            checks.append({
                "name": "win32_file_rename_info_cross_directory_minimal_ntcreatefile_handle",
                "status": "UNKNOWN",
                "detail": str(exc),
                "target_directory_open_ntstatus": minimal_target_open_status,
            })
        _LAST_CHECKS = list(checks)

        ex_minimal_source = open_relative(
            ntdll, directory_handle, fixtures[11][0]
        )
        opened_handles.append(ex_minimal_source)
        ex_minimal_source_id = file_identity(kernel32, ex_minimal_source)
        ex_minimal_buffer = build_rename_buffer(
            minimal_target_directory_handle, fixtures[11][1], False
        )
        if kernel32.SetFileInformationByHandle(
            ex_minimal_source,
            FILE_RENAME_INFO_EX_CLASS,
            ctypes.cast(ex_minimal_buffer, ctypes.c_void_p),
            len(ex_minimal_buffer),
        ):
            ex_minimal_target = open_relative(
                ntdll, target_directory_handle, fixtures[11][1]
            )
            opened_handles.append(ex_minimal_target)
            if file_identity(kernel32, ex_minimal_target) != ex_minimal_source_id:
                raise RuntimeError("WIN32_RENAME_INFO_EX_MINIMAL_TARGET_IDENTITY_MISMATCH")
            checks.append({
                "name": "win32_file_rename_info_ex_cross_directory_minimal_handle",
                "status": "PASS",
                "detail": "Win32 FileRenameInfoEx succeeded with a distinct target directory opened with only TRAVERSE | READ_ATTRIBUTES.",
                "flags": 0,
            })
        else:
            code = ctypes.get_last_error()
            checks.append({
                "name": "win32_file_rename_info_ex_cross_directory_minimal_handle",
                "status": "UNKNOWN",
                "detail": f"[Errno {code}] FileRenameInfoEx minimal target handle failed: {ctypes.FormatError(code)}",
                "win32_error": code,
                "flags": 0,
            })
        _LAST_CHECKS = list(checks)

        native_minimal_source2 = open_relative(
            ntdll, directory_handle, fixtures[12][0]
        )
        opened_handles.append(native_minimal_source2)
        native_minimal_source2_id = file_identity(kernel32, native_minimal_source2)
        native_minimal_status = rename_relative_native(
            ntdll, native_minimal_source2, native_minimal_target_directory_handle,
            fixtures[12][1], False
        )
        if native_minimal_status == "0x00000000":
            native_minimal_target2 = open_relative(
                ntdll, target_directory_handle, fixtures[12][1]
            )
            opened_handles.append(native_minimal_target2)
            if file_identity(kernel32, native_minimal_target2) != native_minimal_source2_id:
                raise RuntimeError("NATIVE_MINIMAL_TARGET_HANDLE_IDENTITY_MISMATCH")
            checks.append({
                "name": "native_nt_set_information_file_cross_directory_minimal_handle",
                "status": "PASS",
                "detail": "Native FileRenameInformation succeeded with a distinct target directory opened with only TRAVERSE | READ_ATTRIBUTES.",
                "ntstatus": native_minimal_status,
            })
        else:
            checks.append({
                "name": "native_nt_set_information_file_cross_directory_minimal_handle",
                "status": "UNKNOWN",
                "detail": "NtSetInformationFile minimal target directory returned " + native_minimal_status,
                "ntstatus": native_minimal_status,
            })
        _LAST_CHECKS = list(checks)

        # Control for FileRenameInfoEx itself: RootDirectory=NULL and an
        # absolute target path. This separates class-22 availability from the
        # non-null RootDirectory behavior tested above.
        ex_absolute_source = open_relative(
            ntdll, directory_handle, fixtures[13][0]
        )
        opened_handles.append(ex_absolute_source)
        ex_absolute_source_id = file_identity(kernel32, ex_absolute_source)
        ex_absolute_buffer = build_rename_buffer(
            None, str(root / fixtures[13][1]), False
        )
        if kernel32.SetFileInformationByHandle(
            ex_absolute_source,
            FILE_RENAME_INFO_EX_CLASS,
            ctypes.cast(ex_absolute_buffer, ctypes.c_void_p),
            len(ex_absolute_buffer),
        ):
            ex_absolute_target = open_relative(
                ntdll, directory_handle, fixtures[13][1]
            )
            opened_handles.append(ex_absolute_target)
            if file_identity(kernel32, ex_absolute_target) != ex_absolute_source_id:
                raise RuntimeError("WIN32_RENAME_INFO_EX_ABSOLUTE_IDENTITY_MISMATCH")
            checks.append({
                "name": "win32_file_rename_info_ex_absolute_root_null",
                "status": "PASS",
                "detail": "Win32 FileRenameInfoEx class 22 succeeded with RootDirectory=NULL and an absolute disposable target.",
                "flags": 0,
            })
        else:
            code = ctypes.get_last_error()
            checks.append({
                "name": "win32_file_rename_info_ex_absolute_root_null",
                "status": "UNKNOWN",
                "detail": f"[Errno {code}] FileRenameInfoEx absolute control failed: {ctypes.FormatError(code)}",
                "win32_error": code,
                "flags": 0,
            })
        _LAST_CHECKS = list(checks)

        # Source-handle control: use a Win32 CreateFileW handle with only
        # DELETE | READ_ATTRIBUTES, then perform a cross-directory rename
        # against the minimal RootDirectory handle.
        createfile_source_path = root / fixtures[14][0]
        createfile_source_handle = kernel32.CreateFileW(
            str(createfile_source_path),
            DELETE | FILE_READ_ATTRIBUTES,
            FILE_SHARE_ALL, None, OPEN_EXISTING, 0, None,
        )
        if createfile_source_handle == INVALID_HANDLE_VALUE:
            raise win_error("CreateFileW(minimal DELETE source)")
        opened_handles.append(createfile_source_handle)
        createfile_source_id = file_identity(kernel32, createfile_source_handle)
        try:
            rename_relative_win32(
                kernel32, createfile_source_handle,
                minimal_target_directory_handle, fixtures[14][1], False
            )
            createfile_target = open_relative(
                ntdll, target_directory_handle, fixtures[14][1]
            )
            opened_handles.append(createfile_target)
            if file_identity(kernel32, createfile_target) != createfile_source_id:
                raise RuntimeError("WIN32_CREATEFILE_SOURCE_CROSS_DIRECTORY_IDENTITY_MISMATCH")
            checks.append({
                "name": "win32_file_rename_info_cross_directory_createfile_delete_source",
                "status": "PASS",
                "detail": "Win32 FileRenameInfo succeeded with a CreateFileW source handle opened with DELETE | READ_ATTRIBUTES and a minimal target-directory handle.",
            })
        except Exception as exc:
            checks.append({
                "name": "win32_file_rename_info_cross_directory_createfile_delete_source",
                "status": "UNKNOWN",
                "detail": str(exc),
            })
        _LAST_CHECKS = list(checks)

        native_pass = any(
            item["name"] in {
                "native_nt_set_information_file_relative_rename",
                "native_nt_set_information_file_cross_directory",
                "native_nt_set_information_file_cross_directory_minimal_handle",
            }
            and item["status"] == "PASS" for item in checks
        )
        win32_pass = any(
            item["name"] in {
                "win32_set_file_information_by_handle_relative_rename",
                "win32_relative_rename_with_ntcreatefile_directory_handle",
                "win32_file_rename_info_ex_relative",
                "win32_file_rename_info_cross_directory",
                "win32_file_rename_info_ex_cross_directory",
                "win32_file_rename_info_cross_directory_minimal_createfile_handle",
                "win32_file_rename_info_cross_directory_minimal_ntcreatefile_handle",
                "win32_file_rename_info_ex_cross_directory_minimal_handle",
                "win32_file_rename_info_ex_absolute_root_null",
                "win32_file_rename_info_cross_directory_createfile_delete_source",
            }
            and item["status"] == "PASS" for item in checks
        )
        overall = "PASS" if native_pass or win32_pass else "UNKNOWN"
        return {
            "overall_status": overall,
            "platform": platform.platform(),
            "python": platform.python_version(),
            "architecture": platform.architecture()[0],
            "filesystem_scope": "CI_TEMP_DISPOSABLE_DIRECTORY",
            "writes_performed": True,
            "production_data_touched": False,
            "acl_changes": False,
            "checks": checks,
            "qualification_note": "Capability probe only; no hostile race or production qualification.",
        }
    finally:
        for handle in reversed(opened_handles):
            kernel32.CloseHandle(handle)
        if native_minimal_target_directory_handle:
            kernel32.CloseHandle(native_minimal_target_directory_handle)
        if minimal_target_directory_handle:
            kernel32.CloseHandle(minimal_target_directory_handle)
        if native_target_directory_handle:
            kernel32.CloseHandle(native_target_directory_handle)
        if target_directory_handle:
            kernel32.CloseHandle(target_directory_handle)
        if native_directory_handle:
            kernel32.CloseHandle(native_directory_handle)
        if directory_handle:
            kernel32.CloseHandle(directory_handle)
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
