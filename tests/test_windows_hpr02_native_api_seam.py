"""HPR-02 native Windows API seam qualification (test-only).

This module exercises the real Windows NtCreateFile / GetFileInformationByHandleEx /
CloseHandle boundary through injectable call seams. Failure injection is performed
at the adapter boundary; it is not kernel fault injection and does not qualify
RuntimeProcessLock or prove the absence of pathname fallback in production.
"""
from __future__ import annotations

import ctypes
import os
import re
import tempfile
import unittest
from ctypes import wintypes
from pathlib import Path

STATUS_OBJECT_NAME_NOT_FOUND = 0xC0000034
STATUS_SUCCESS = 0
FILE_LIST_DIRECTORY = 0x0001
FILE_ADD_FILE = 0x0002
FILE_READ_ATTRIBUTES = 0x0080
SYNCHRONIZE = 0x00100000
FILE_SHARE_ALL = 0x00000007
FILE_OPEN_IF = 3
FILE_NON_DIRECTORY_FILE = 0x00000040
FILE_OPEN_REPARSE_POINT = 0x00200000
FILE_SYNCHRONOUS_IO_NONALERT = 0x00000020
FILE_ATTRIBUTE_NORMAL = 0x00000080
OBJ_CASE_INSENSITIVE = 0x00000040
FILE_ID_INFO_CLASS = 18
FILE_ATTRIBUTE_TAG_INFO_CLASS = 9
FILE_ATTRIBUTE_REPARSE_POINT = 0x00000400
FILE_ATTRIBUTE_DIRECTORY = 0x00000010
OPEN_EXISTING = 3
FILE_FLAG_BACKUP_SEMANTICS = 0x02000000
INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value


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


class FILE_ATTRIBUTE_TAG_INFO(ctypes.Structure):
    _fields_ = [("FileAttributes", wintypes.DWORD), ("ReparseTag", wintypes.DWORD)]


def nt_success(status: int) -> bool:
    return (int(status) & 0x80000000) == 0


def _valid_handle(handle) -> bool:
    return handle is not None and int(handle) not in (0, -1)


class NativeWindowsApiSeam:
    """Thin injectable seam over the three native operations under qualification."""

    def __init__(self, nt_create_file=None, get_file_info_ex=None, close_handle=None):
        if os.name != "nt":
            raise OSError("native HPR-02 seam requires Windows")
        self.kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        self.ntdll = ctypes.WinDLL("ntdll")
        self._nt_create_file = nt_create_file or self.ntdll.NtCreateFile
        self._get_file_info_ex = get_file_info_ex or self.kernel32.GetFileInformationByHandleEx
        self._close_handle = close_handle or self.kernel32.CloseHandle

        self._set_signature(
            self._nt_create_file,
            [ctypes.POINTER(wintypes.HANDLE), wintypes.ULONG,
             ctypes.POINTER(OBJECT_ATTRIBUTES), ctypes.POINTER(IO_STATUS_BLOCK),
             ctypes.c_void_p, wintypes.ULONG, wintypes.ULONG, wintypes.ULONG,
             wintypes.ULONG, ctypes.c_void_p, wintypes.ULONG],
            ctypes.c_long,
        )
        self._set_signature(
            self._get_file_info_ex,
            [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD],
            wintypes.BOOL,
        )
        self._set_signature(self._close_handle, [wintypes.HANDLE], wintypes.BOOL)

    @staticmethod
    def _set_signature(function, argtypes, restype):
        # Python test doubles do not expose ctypes' argtypes/restype attributes.
        try:
            function.argtypes = argtypes
            function.restype = restype
        except AttributeError:
            pass

    def create_relative(self, parent_handle, leaf_name: str):
        if (
            not leaf_name or leaf_name in (".", "..")
            or any(ch in leaf_name for ch in ("\\", "/", ":", "\x00"))
        ):
            raise ValueError("leaf_name must be one ordinary path component")

        name_buffer = ctypes.create_unicode_buffer(leaf_name)
        byte_length = len(leaf_name.encode("utf-16-le"))
        name = UNICODE_STRING(
            byte_length, byte_length + 2,
            ctypes.cast(name_buffer, wintypes.LPWSTR),
        )
        oa = OBJECT_ATTRIBUTES(
            ctypes.sizeof(OBJECT_ATTRIBUTES), wintypes.HANDLE(parent_handle),
            ctypes.pointer(name), OBJ_CASE_INSENSITIVE, None, None,
        )
        iosb = IO_STATUS_BLOCK()
        out_handle = wintypes.HANDLE()
        status = self._nt_create_file(
            ctypes.byref(out_handle),
            FILE_ADD_FILE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
            ctypes.byref(oa), ctypes.byref(iosb), None,
            FILE_ATTRIBUTE_NORMAL, FILE_SHARE_ALL, FILE_OPEN_IF,
            FILE_NON_DIRECTORY_FILE | FILE_OPEN_REPARSE_POINT | FILE_SYNCHRONOUS_IO_NONALERT,
            None, 0,
        )
        # Keep the backing string alive until NtCreateFile has returned.
        _ = name_buffer
        return int(status) & 0xFFFFFFFF, out_handle.value

    def query_file_identity(self, handle):
        info = FILE_ID_INFO()
        ok = self._get_file_info_ex(
            wintypes.HANDLE(handle), FILE_ID_INFO_CLASS,
            ctypes.byref(info), ctypes.sizeof(info),
        )
        if not ok:
            raise ctypes.WinError(ctypes.get_last_error())

        # OPEN_REPARSE_POINT opens the leaf object itself. Query its attributes
        # on that exact handle and reject reparse points/directories before use.
        tag_info = FILE_ATTRIBUTE_TAG_INFO()
        tag_ok = self._get_file_info_ex(
            wintypes.HANDLE(handle), FILE_ATTRIBUTE_TAG_INFO_CLASS,
            ctypes.byref(tag_info), ctypes.sizeof(tag_info),
        )
        if not tag_ok:
            raise ctypes.WinError(ctypes.get_last_error())
        if tag_info.FileAttributes & FILE_ATTRIBUTE_REPARSE_POINT:
            raise OSError("leaf handle identifies a reparse point")
        if tag_info.FileAttributes & FILE_ATTRIBUTE_DIRECTORY:
            raise OSError("leaf handle identifies a directory")

        return {
            "volume_serial": f"{int(info.VolumeSerialNumber):016X}",
            "file_id": bytes(info.FileId).hex().upper(),
        }

    def close(self, handle):
        if not self._close_handle(wintypes.HANDLE(handle)):
            raise ctypes.WinError(ctypes.get_last_error())


class NativeLeafAcquirer:
    """Test harness: return a leaf handle only after native identity query succeeds."""

    def __init__(self, api: NativeWindowsApiSeam):
        self.api = api

    def acquire(self, parent_handle, leaf_name):
        status, handle = self.api.create_relative(parent_handle, leaf_name)
        if not nt_success(status):
            if _valid_handle(handle):
                self.api.close(handle)
            raise OSError(f"NtCreateFile failed: NTSTATUS=0x{status:08X}")
        if not _valid_handle(handle):
            raise OSError("NtCreateFile succeeded with an invalid handle")
        try:
            identity = self.api.query_file_identity(handle)
            if (
                not isinstance(identity, dict)
                or not re.fullmatch(r"[0-9A-F]{16}", str(identity.get("volume_serial", "")))
                or not re.fullmatch(r"[0-9A-F]{32}", str(identity.get("file_id", "")))
            ):
                raise OSError("GetFileInformationByHandleEx returned invalid file identity")
        except BaseException:
            self.api.close(handle)
            raise
        return handle, identity


class HPR02NativeApiSeamTests(unittest.TestCase):
    def setUp(self):
        if os.name != "nt":
            self.skipTest("native Windows API seam qualification")
        self.temp = tempfile.TemporaryDirectory(prefix="foq6-hpr02-native-seam-")
        self.root = Path(self.temp.name)
        self.parent = self.root / "data"
        self.parent.mkdir()
        self.kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        self.kernel32.CreateFileW.argtypes = [
            wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
            wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
        ]
        self.kernel32.CreateFileW.restype = wintypes.HANDLE
        self.kernel32.GetHandleInformation.argtypes = [
            wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)
        ]
        self.kernel32.GetHandleInformation.restype = wintypes.BOOL
        self.parent_handle = self.kernel32.CreateFileW(
            str(self.parent), FILE_ADD_FILE | FILE_READ_ATTRIBUTES | FILE_LIST_DIRECTORY,
            FILE_SHARE_ALL, None, OPEN_EXISTING, FILE_FLAG_BACKUP_SEMANTICS, None,
        )
        self.assertNotEqual(self.parent_handle, INVALID_HANDLE_VALUE)
        self.api = NativeWindowsApiSeam()
        self.addCleanup(self._cleanup)

    def _cleanup(self):
        if _valid_handle(self.parent_handle):
            self.kernel32.CloseHandle(wintypes.HANDLE(self.parent_handle))
        self.temp.cleanup()

    def test_relative_leaf_open_uses_parent_handle_and_does_not_follow_reparse(self):
        observed = {}
        real_create = self.api._nt_create_file

        def inspect_create(out_handle, *args):
            object_attributes = ctypes.cast(
                args[1], ctypes.POINTER(OBJECT_ATTRIBUTES)
            ).contents
            observed["parent_handle"] = object_attributes.RootDirectory
            observed["create_options"] = int(args[7])
            return real_create(out_handle, *args)

        api = NativeWindowsApiSeam(nt_create_file=inspect_create)
        handle, _identity = NativeLeafAcquirer(api).acquire(
            self.parent_handle, "reparse-safe-leaf.lock"
        )
        try:
            self.assertEqual(
                int(observed["parent_handle"]),
                int(self.parent_handle),
                "NtCreateFile must be relative to the retained parent handle.",
            )
            self.assertTrue(
                observed["create_options"] & FILE_OPEN_REPARSE_POINT,
                "Leaf open must request the reparse point itself, not follow it.",
            )
            self.assertTrue(
                observed["create_options"] & FILE_NON_DIRECTORY_FILE,
                "Leaf open must reject a directory object.",
            )
        finally:
            api.close(handle)

    def test_reparse_leaf_is_rejected_and_exact_handle_is_closed(self):
        real_query = self.api._get_file_info_ex
        events = []

        def report_reparse(handle, info_class, buffer, size):
            if info_class == FILE_ATTRIBUTE_TAG_INFO_CLASS:
                info = ctypes.cast(
                    buffer, ctypes.POINTER(FILE_ATTRIBUTE_TAG_INFO)
                ).contents
                info.FileAttributes = FILE_ATTRIBUTE_REPARSE_POINT
                info.ReparseTag = 0xA000000C
                return 1
            return real_query(handle, info_class, buffer, size)

        def tracked_close(handle):
            events.append("CloseHandle")
            return self.api._close_handle(handle)

        api = NativeWindowsApiSeam(
            get_file_info_ex=report_reparse, close_handle=tracked_close
        )
        with self.assertRaisesRegex(OSError, "reparse point"):
            NativeLeafAcquirer(api).acquire(
                self.parent_handle, "reparse-leaf-must-not-be-used.lock"
            )
        self.assertEqual(events, ["CloseHandle"])

    def test_directory_leaf_is_rejected_and_exact_handle_is_closed(self):
        real_query = self.api._get_file_info_ex
        events = []

        def report_directory(handle, info_class, buffer, size):
            if info_class == FILE_ATTRIBUTE_TAG_INFO_CLASS:
                info = ctypes.cast(
                    buffer, ctypes.POINTER(FILE_ATTRIBUTE_TAG_INFO)
                ).contents
                info.FileAttributes = FILE_ATTRIBUTE_DIRECTORY
                info.ReparseTag = 0
                return 1
            return real_query(handle, info_class, buffer, size)

        def tracked_close(handle):
            events.append("CloseHandle")
            return self.api._close_handle(handle)

        api = NativeWindowsApiSeam(
            get_file_info_ex=report_directory, close_handle=tracked_close
        )
        with self.assertRaisesRegex(OSError, "directory"):
            NativeLeafAcquirer(api).acquire(
                self.parent_handle, "directory-leaf-must-not-be-used.lock"
            )
        self.assertEqual(events, ["CloseHandle"])

    def test_existing_symlink_leaf_is_opened_as_reparse_and_never_follows_target(self):
        target = self.root / "external-target.bin"
        sentinel = b"FOQ6-HPR02-EXTERNAL-SENTINEL"
        target.write_bytes(sentinel)
        leaf = self.parent / "existing-reparse-leaf.lock"
        try:
            os.symlink(str(target), str(leaf))
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"Windows symlink creation unavailable: {exc}")

        with self.assertRaisesRegex(OSError, "reparse point"):
            NativeLeafAcquirer(self.api).acquire(
                self.parent_handle, leaf.name
            )

        self.assertTrue(leaf.is_symlink(), "The original reparse leaf must remain.")
        self.assertEqual(target.read_bytes(), sentinel)
        self.assertTrue(target.exists())

    def test_real_relative_create_and_file_identity_query(self):
        handle, identity = NativeLeafAcquirer(self.api).acquire(
            self.parent_handle, "runtime.lock"
        )
        try:
            self.assertEqual(len(identity["file_id"]), 32)
            self.assertTrue(identity["volume_serial"])
            self.assertTrue((self.parent / "runtime.lock").exists())
        finally:
            self.api.close(handle)

    def test_injected_ntcreate_failure_prevents_metadata_query(self):
        events = []
        api = NativeWindowsApiSeam(
            nt_create_file=lambda *_args: (
                events.append("NtCreateFile") or -1073741772
            )
        )
        api.query_file_identity = lambda _h: (
            events.append("metadata") or self.fail("metadata must not run")
        )
        with self.assertRaisesRegex(OSError, "0xC0000034"):
            NativeLeafAcquirer(api).acquire(self.parent_handle, "missing.lock")
        self.assertEqual(events, ["NtCreateFile"])

    def test_native_metadata_failure_closes_the_real_created_handle(self):
        events = []
        real_close = self.api._close_handle

        def fail_metadata(*_args):
            events.append("metadata")
            raise OSError("injected GetFileInformationByHandleEx failure")

        def tracked_close(handle):
            events.append("CloseHandle")
            return real_close(handle)

        api = NativeWindowsApiSeam(
            get_file_info_ex=fail_metadata, close_handle=tracked_close
        )
        with self.assertRaisesRegex(OSError, "injected GetFileInformationByHandleEx"):
            NativeLeafAcquirer(api).acquire(self.parent_handle, "metadata-fail.lock")
        self.assertEqual(events, ["metadata", "CloseHandle"])

    def test_failed_create_with_unexpected_real_handle_closes_it(self):
        real_create = self.api._nt_create_file
        created = {}

        def create_then_fail(out_handle, *args):
            status = real_create(out_handle, *args)
            created["handle"] = ctypes.cast(
                out_handle, ctypes.POINTER(wintypes.HANDLE)
            ).contents.value
            return -1073741772

        events = []
        api = NativeWindowsApiSeam(
            nt_create_file=create_then_fail,
            close_handle=lambda handle: (
                events.append("CloseHandle") or self.api._close_handle(handle)
            ),
        )
        with self.assertRaisesRegex(OSError, "0xC0000034"):
            NativeLeafAcquirer(api).acquire(self.parent_handle, "unexpected.lock")
        self.assertTrue(_valid_handle(created.get("handle")))
        self.assertEqual(events, ["CloseHandle"])
        flags = wintypes.DWORD()
        self.assertFalse(self.kernel32.GetHandleInformation(
            wintypes.HANDLE(created["handle"]), ctypes.byref(flags)
        ))

    def test_metadata_query_is_bound_to_the_exact_handle_returned_by_create(self):
        real_create = self.api._nt_create_file
        real_query = self.api._get_file_info_ex
        created = {}
        queried = {}

        def tracked_create(out_handle, *args):
            status = real_create(out_handle, *args)
            created["handle"] = ctypes.cast(
                out_handle, ctypes.POINTER(wintypes.HANDLE)
            ).contents.value
            return status

        def handle_value(handle):
            if isinstance(handle, ctypes.c_void_p):
                return handle.value
            if isinstance(handle, (bytes, bytearray)):
                return int.from_bytes(handle, byteorder="little", signed=False)
            return int(handle)

        def tracked_query(handle, *args):
            queried["handle"] = handle_value(handle)
            return real_query(handle, *args)

        api = NativeWindowsApiSeam(
            nt_create_file=tracked_create, get_file_info_ex=tracked_query
        )
        handle, identity = NativeLeafAcquirer(api).acquire(
            self.parent_handle, "same-handle-identity.lock"
        )
        try:
            self.assertEqual(handle_value(handle), int(created["handle"]))
            self.assertEqual(queried["handle"], int(created["handle"]))
            self.assertEqual(len(identity["file_id"]), 32)
        finally:
            api.close(handle)

    def test_malformed_identity_fails_closed_and_closes_created_handle(self):
        events = []
        real_close = self.api._close_handle

        def tracked_close(handle):
            events.append("CloseHandle")
            return real_close(handle)

        api = NativeWindowsApiSeam(close_handle=tracked_close)
        api.query_file_identity = lambda _handle: {
            "volume_serial": "",
            "file_id": "not-a-file-id",
        }
        with self.assertRaisesRegex(OSError, "invalid file identity"):
            NativeLeafAcquirer(api).acquire(self.parent_handle, "bad-identity.lock")
        self.assertEqual(events, ["CloseHandle"])

    def test_closehandle_failure_is_not_silently_ignored(self):
        real_close = self.api._close_handle

        def close_then_report_failure(handle):
            real_close(handle)
            return 0

        api = NativeWindowsApiSeam(close_handle=close_then_report_failure)
        api.query_file_identity = lambda _h: (_ for _ in ()).throw(
            OSError("injected metadata failure")
        )
        with self.assertRaises(OSError):
            NativeLeafAcquirer(api).acquire(self.parent_handle, "close-fail.lock")

    def test_success_status_with_invalid_handle_fails_before_metadata(self):
        api = NativeWindowsApiSeam(nt_create_file=lambda *_args: 0)
        api.create_relative = lambda _parent, _leaf: (0, None)
        api.query_file_identity = lambda _h: self.fail("metadata must not run")
        with self.assertRaisesRegex(OSError, "invalid handle"):
            NativeLeafAcquirer(api).acquire(self.parent_handle, "invalid.lock")

    def test_path_components_are_rejected_before_native_call(self):
        calls = []
        api = NativeWindowsApiSeam(
            nt_create_file=lambda *_args: (calls.append("native") or 0)
        )
        for name in ("", ".", "..", "sub\\leaf", "sub/leaf", "stream:name"):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    api.create_relative(self.parent_handle, name)
        self.assertEqual(calls, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
