"""Test-only NTFS publication probe using duplicated source and retained target handles.

This module never imports or changes RuntimeProcessLock. It creates disposable
fixtures below the runner temp directory and records native status plus the
IO_STATUS_BLOCK completion status. Empirical PASS is not a production API
supportability or linearizability guarantee.
"""
from __future__ import annotations

import ctypes
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from ctypes import wintypes
from pathlib import Path

DELETE = 0x00010000
FILE_READ_ATTRIBUTES = 0x0080
FILE_TRAVERSE = 0x0020
SYNCHRONIZE = 0x00100000
GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_SHARE_ALL = 0x00000007
OPEN_EXISTING = 3
FILE_FLAG_BACKUP_SEMANTICS = 0x02000000
FILE_FLAG_OPEN_REPARSE_POINT = 0x00200000
FILE_OPEN = 1
FILE_NON_DIRECTORY_FILE = 0x00000040
FILE_OPEN_REPARSE_POINT = 0x00200000
FILE_SYNCHRONOUS_IO_NONALERT = 0x00000020
FILE_ATTRIBUTE_NORMAL = 0x00000080
OBJ_CASE_INSENSITIVE = 0x00000040
OBJ_DONT_REPARSE = 0x00001000
DUPLICATE_SAME_ACCESS = 0x00000002
FILE_ID_INFO_CLASS = 18
FILE_RENAME_INFORMATION_CLASS = 10
STATUS_SUCCESS = 0x00000000
STATUS_OBJECT_NAME_COLLISION = 0xC0000035
STATUS_OBJECT_NAME_EXISTS = 0x40000000
COLLISION_STATUSES = {STATUS_OBJECT_NAME_COLLISION, STATUS_OBJECT_NAME_EXISTS}
IO_STATUS_SENTINEL = 0xBAADF00D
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
    _fields_ = [
        ("Status", ctypes.c_void_p),
        ("Information", ctypes.c_size_t),
    ]


class FILE_ID_INFO(ctypes.Structure):
    _fields_ = [
        ("VolumeSerialNumber", ctypes.c_ulonglong),
        ("FileId", ctypes.c_ubyte * 16),
    ]


class FILE_RENAME_INFORMATION(ctypes.Structure):
    # BOOLEAN is one byte; native structure alignment places RootDirectory
    # at the pointer-aligned offset on 64-bit Windows.
    _fields_ = [
        ("ReplaceIfExists", wintypes.BOOLEAN),
        ("RootDirectory", wintypes.HANDLE),
        ("FileNameLength", wintypes.ULONG),
        ("FileName", wintypes.WCHAR * 1),
    ]


_ACTOR = r"""
import json, os, subprocess, sys, time
from pathlib import Path
root = Path(sys.argv[1])
ready, done, error = root / "actor.ready", root / "actor.done", root / "actor.error"
publish, parked, external = root / "publish", root / "publish.parked", root / "external"
stage = root / "stage"
source, source_parked = stage / "staged.bin", stage / "staged.original.parked"
decoy_payload = b"SOURCE_PATH_DECOY_MUST_NOT_BE_PUBLISHED"
try:
    deadline = time.monotonic() + 15
    while not ready.exists():
        if time.monotonic() > deadline:
            raise RuntimeError("PUBLICATION_ACTOR_READY_TIMEOUT")
        time.sleep(0.005)
    os.replace(source, source_parked)
    source.write_bytes(decoy_payload)
    os.replace(publish, parked)
    env = os.environ.copy()
    env["HPR02_LINK_PATH"] = str(publish)
    env["HPR02_TARGET_PATH"] = str(external)
    result = subprocess.run(
        [
            "pwsh", "-NoProfile", "-Command",
            "New-Item -ItemType Junction -Path $env:HPR02_LINK_PATH "
            "-Target $env:HPR02_TARGET_PATH | Out-Null",
        ],
        capture_output=True, text=True, timeout=12, env=env,
    )
    if result.returncode:
        raise RuntimeError("PUBLICATION_JUNCTION_CREATE_FAILED: " + result.stderr)
    if not os.path.samefile(publish, external):
        raise RuntimeError("PUBLICATION_JUNCTION_TARGET_MISMATCH")
    done.write_text(json.dumps({
        "parked_exists": parked.is_dir(),
        "junction_resolves_to_external": os.path.samefile(publish, external),
        "source_original_parked": source_parked.is_file(),
        "source_path_replaced_by_decoy": source.is_file() and source.read_bytes() == decoy_payload,
    }, sort_keys=True), encoding="utf-8")
except BaseException as exc:
    error.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
    raise
"""


def _configure():
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    ntdll = ctypes.WinDLL("ntdll")
    kernel32.CreateFileW.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    ]
    kernel32.CreateFileW.restype = wintypes.HANDLE
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL
    kernel32.GetCurrentProcess.argtypes = []
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    kernel32.DuplicateHandle.argtypes = [
        wintypes.HANDLE, wintypes.HANDLE, wintypes.HANDLE,
        ctypes.POINTER(wintypes.HANDLE), wintypes.DWORD, wintypes.BOOL,
        wintypes.DWORD,
    ]
    kernel32.DuplicateHandle.restype = wintypes.BOOL
    kernel32.GetFileInformationByHandleEx.argtypes = [
        wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
    ]
    kernel32.GetFileInformationByHandleEx.restype = wintypes.BOOL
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


def _unicode(value: str):
    buf = ctypes.create_unicode_buffer(value)
    raw = value.encode("utf-16-le")
    name = UNICODE_STRING(
        Length=len(raw),
        MaximumLength=len(raw) + 2,
        Buffer=ctypes.cast(buf, wintypes.LPWSTR),
    )
    return name, buf


def _open_directory(kernel32, path: Path):
    handle = kernel32.CreateFileW(
        str(path), FILE_TRAVERSE | FILE_READ_ATTRIBUTES,
        FILE_SHARE_ALL, None, OPEN_EXISTING,
        FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT, None,
    )
    if handle == INVALID_HANDLE_VALUE:
        raise ctypes.WinError(ctypes.get_last_error())
    return handle


def _open_relative_file(ntdll, parent, leaf: str):
    name, keepalive = _unicode(leaf)
    attributes = OBJECT_ATTRIBUTES(
        ctypes.sizeof(OBJECT_ATTRIBUTES), parent, ctypes.pointer(name),
        OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE, None, None,
    )
    iosb, handle = IO_STATUS_BLOCK(), wintypes.HANDLE()
    status = ntdll.NtCreateFile(
        ctypes.byref(handle),
        GENERIC_READ | GENERIC_WRITE | DELETE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
        ctypes.byref(attributes), ctypes.byref(iosb), None,
        FILE_ATTRIBUTE_NORMAL, FILE_SHARE_ALL, FILE_OPEN,
        FILE_NON_DIRECTORY_FILE | FILE_OPEN_REPARSE_POINT | FILE_SYNCHRONOUS_IO_NONALERT,
        None, 0,
    )
    _ = keepalive
    code = int(status) & 0xFFFFFFFF
    if code != STATUS_SUCCESS:
        raise OSError(f"NtCreateFile({leaf!r}) NTSTATUS=0x{code:08X}")
    return handle


def _duplicate(kernel32, handle):
    duplicate = wintypes.HANDLE()
    process = kernel32.GetCurrentProcess()
    if not kernel32.DuplicateHandle(
        process, handle, process, ctypes.byref(duplicate),
        0, False, DUPLICATE_SAME_ACCESS,
    ):
        raise ctypes.WinError(ctypes.get_last_error())
    return duplicate


def _close(kernel32, handle):
    if handle:
        if not kernel32.CloseHandle(handle):
            raise ctypes.WinError(ctypes.get_last_error())


def _identity(kernel32, handle):
    info = FILE_ID_INFO()
    if not kernel32.GetFileInformationByHandleEx(
        handle, FILE_ID_INFO_CLASS, ctypes.byref(info), ctypes.sizeof(info)
    ):
        raise ctypes.WinError(ctypes.get_last_error())
    return {
        "volume_serial": f"{int(info.VolumeSerialNumber):016X}",
        "file_id": bytes(info.FileId).hex().upper(),
    }


def _rename_buffer(parent, leaf: str, replace: bool):
    encoded = leaf.encode("utf-16-le")
    offset = FILE_RENAME_INFORMATION.FileName.offset
    buffer = ctypes.create_string_buffer(offset + len(encoded) + 2)
    info = ctypes.cast(buffer, ctypes.POINTER(FILE_RENAME_INFORMATION)).contents
    info.ReplaceIfExists = bool(replace)
    info.RootDirectory = parent
    info.FileNameLength = len(encoded)
    ctypes.memmove(ctypes.addressof(buffer) + offset, encoded, len(encoded))
    return buffer


def _native_rename(ntdll, source, target_directory, leaf: str, replace: bool):
    buffer = _rename_buffer(target_directory, leaf, replace)
    # A sentinel distinguishes a completion status written by the I/O path
    # from a synchronous failure that returns before updating the IOSB.
    iosb = IO_STATUS_BLOCK()
    iosb.Status = IO_STATUS_SENTINEL
    iosb.Information = IO_STATUS_SENTINEL
    status = ntdll.NtSetInformationFile(
        source, ctypes.byref(iosb), ctypes.cast(buffer, ctypes.c_void_p),
        len(buffer), FILE_RENAME_INFORMATION_CLASS,
    )
    iosb_status = int(iosb.Status or 0) & 0xFFFFFFFF
    information = int(iosb.Information)
    return (
        int(status) & 0xFFFFFFFF,
        iosb_status,
        information,
        iosb_status != IO_STATUS_SENTINEL,
        information != IO_STATUS_SENTINEL,
    )


def _wait_for_actor(actor, root: Path):
    done = root / "actor.done"
    deadline = time.monotonic() + 20
    while not done.exists():
        if actor.poll() is not None:
            out, err = actor.communicate(timeout=3)
            detail = (root / "actor.error").read_text(encoding="utf-8") if (root / "actor.error").exists() else None
            raise AssertionError(json.dumps({
                "actor_returncode": actor.returncode,
                "stdout": out, "stderr": err, "actor_error": detail,
            }, sort_keys=True))
        if time.monotonic() > deadline:
            raise AssertionError("PUBLICATION_ACTOR_TIMEOUT")
        time.sleep(0.005)
    out, err = actor.communicate(timeout=3)
    if actor.returncode:
        raise AssertionError(f"PUBLICATION_ACTOR_FAILED: {out}\n{err}")
    return json.loads(done.read_text(encoding="utf-8"))


class HPR02PublicationHandleProbe(unittest.TestCase):
    def setUp(self):
        if os.name != "nt":
            self.skipTest("Windows-only HPR-02 publication handle probe")

    def test_duplicate_source_and_retained_target_handle_survive_parent_path_swap(self):
        kernel32, ntdll = _configure()
        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-publication-"))
        stage, publish, external = root / "stage", root / "publish", root / "external"
        parked = root / "publish.parked"
        stage.mkdir()
        publish.mkdir()
        external.mkdir()
        payload = b"HPR02_PUBLICATION_SOURCE_OBJECT\x00" * 16
        decoy_payload = b"SOURCE_PATH_DECOY_MUST_NOT_BE_PUBLISHED"
        (stage / "staged.bin").write_bytes(payload)
        sentinel = b"EXTERNAL_TARGET_MUST_REMAIN_UNCHANGED\x00" * 8
        (external / "sentinel.bin").write_bytes(sentinel)
        sentinel_hash = hashlib.sha256(sentinel).hexdigest()

        stage_handle = target_handle = source_original = source_duplicate = None
        parked_source_handle = decoy_handle = None
        actor = None
        evidence = {
            "test": "duplicate-source + retained-target-directory handle publication under parent path swap",
            "root": str(root),
            "scope": "Disposable NTFS runner fixture only; not production qualification.",
        }
        succeeded = False
        try:
            stage_handle = _open_directory(kernel32, stage)
            target_handle = _open_directory(kernel32, publish)
            source_original = _open_relative_file(ntdll, stage_handle, "staged.bin")
            source_identity = _identity(kernel32, source_original)
            source_duplicate = _duplicate(kernel32, source_original)
            _close(kernel32, source_original)
            source_original = None
            evidence["source_identity_before_close"] = source_identity
            evidence["duplicate_identity_after_original_close"] = _identity(kernel32, source_duplicate)
            self.assertEqual(evidence["duplicate_identity_after_original_close"], source_identity)

            actor = subprocess.Popen(
                [sys.executable, "-c", _ACTOR, str(root)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            (root / "actor.ready").write_text("PINNED", encoding="ascii")
            evidence["actor"] = _wait_for_actor(actor, root)
            self.assertTrue(evidence["actor"]["parked_exists"])
            self.assertTrue(evidence["actor"]["junction_resolves_to_external"])
            self.assertTrue(evidence["actor"]["source_original_parked"])
            self.assertTrue(evidence["actor"]["source_path_replaced_by_decoy"])

            # The original source pathname now names a decoy. Prove the
            # retained duplicate still denotes the original file object.
            parked_source_handle = _open_relative_file(
                ntdll, stage_handle, "staged.original.parked"
            )
            decoy_handle = _open_relative_file(ntdll, stage_handle, "staged.bin")
            parked_source_identity = _identity(kernel32, parked_source_handle)
            decoy_identity = _identity(kernel32, decoy_handle)
            _close(kernel32, parked_source_handle)
            parked_source_handle = None
            _close(kernel32, decoy_handle)
            decoy_handle = None
            evidence["source_path_swap"] = {
                "parked_original_identity": parked_source_identity,
                "decoy_identity": decoy_identity,
                "decoy_bytes_unchanged": (stage / "staged.bin").read_bytes() == decoy_payload,
            }
            self.assertEqual(parked_source_identity, source_identity)
            self.assertNotEqual(decoy_identity, source_identity)
            self.assertTrue(evidence["source_path_swap"]["decoy_bytes_unchanged"])

            status, iosb_status, information, iosb_status_written, iosb_information_written = _native_rename(
                ntdll, source_duplicate, target_handle, "published.bin", False
            )
            evidence["rename_ntstatus"] = f"0x{status:08X}"
            evidence["rename_iosb_status"] = f"0x{iosb_status:08X}"
            evidence["rename_iosb_information"] = information
            evidence["rename_iosb_status_written"] = iosb_status_written
            evidence["rename_iosb_information_written"] = iosb_information_written
            self.assertEqual(status, STATUS_SUCCESS, json.dumps(evidence, sort_keys=True))
            self.assertTrue(iosb_status_written, json.dumps(evidence, sort_keys=True))
            self.assertEqual(iosb_status, STATUS_SUCCESS, json.dumps(evidence, sort_keys=True))

            published_handle = _open_relative_file(ntdll, target_handle, "published.bin")
            try:
                published_identity = _identity(kernel32, published_handle)
            finally:
                _close(kernel32, published_handle)
            evidence["published_identity_via_retained_target_handle"] = published_identity
            self.assertEqual(published_identity, source_identity)

            parked_leaf = parked / "published.bin"
            external_leaf = external / "published.bin"
            evidence["parked_publication_exists"] = parked_leaf.is_file()
            evidence["external_publication_exists"] = external_leaf.exists()
            evidence["source_original_parked_entry_exists"] = (
                stage / "staged.original.parked"
            ).exists()
            evidence["source_decoy_entry_exists"] = (stage / "staged.bin").exists()
            evidence["source_decoy_bytes_unchanged"] = (
                (stage / "staged.bin").read_bytes() == decoy_payload
            )
            evidence["external_sentinel_unchanged"] = (
                hashlib.sha256((external / "sentinel.bin").read_bytes()).hexdigest() == sentinel_hash
            )
            self.assertTrue(evidence["parked_publication_exists"], json.dumps(evidence, sort_keys=True))
            self.assertFalse(evidence["external_publication_exists"], json.dumps(evidence, sort_keys=True))
            self.assertFalse(evidence["source_original_parked_entry_exists"], json.dumps(evidence, sort_keys=True))
            self.assertTrue(evidence["source_decoy_entry_exists"], json.dumps(evidence, sort_keys=True))
            self.assertTrue(evidence["source_decoy_bytes_unchanged"], json.dumps(evidence, sort_keys=True))
            self.assertTrue(evidence["external_sentinel_unchanged"], json.dumps(evidence, sort_keys=True))
            evidence["result"] = "PASS_DUPLICATED_SOURCE_AND_TARGET_DIRECTORY_HANDLES_RETAIN_OBJECT_IDENTITY"
            succeeded = True
        finally:
            artifact_dir = Path(os.environ.get("RUNNER_TEMP", tempfile.gettempdir())) / "hpr02-publication-handle"
            artifact_dir.mkdir(parents=True, exist_ok=True)
            evidence_path = artifact_dir / "HPR02_PUBLICATION_HANDLE_EVIDENCE.json"
            try:
                evidence_path.write_text(json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8")
                print("HPR02_PUBLICATION_HANDLE_EVIDENCE=" + json.dumps(evidence, sort_keys=True))
            except OSError:
                pass
            if actor is not None and actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            for handle in (
                source_original, source_duplicate, parked_source_handle, decoy_handle,
                target_handle, stage_handle,
            ):
                if handle:
                    _close(kernel32, handle)
            if succeeded:
                is_junction = getattr(os.path, "isjunction", lambda value: False)(publish)
                if os.path.islink(publish) or is_junction:
                    os.rmdir(publish)
                import shutil
                shutil.rmtree(root, ignore_errors=True)
            else:
                print(f"HPR02_PUBLICATION_HANDLE_EVIDENCE_PRESERVED={root}", file=sys.stderr)

    def test_hard_link_source_alias_identity_during_handle_publication(self):
        """Record NTFS hard-link behavior when one opened name is renamed by handle."""
        kernel32, ntdll = _configure()
        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-publication-hardlink-"))
        stage, target = root / "stage", root / "target"
        stage.mkdir()
        target.mkdir()
        source = stage / "source.bin"
        alias = stage / "source.alias.bin"
        payload = b"HPR02_HARDLINK_SOURCE_OBJECT\\x00" * 16
        source.write_bytes(payload)
        os.link(source, alias)
        stage_handle = target_handle = source_original = source_duplicate = published = None
        evidence = {
            "test": "hard-link source alias identity during handle-relative publication",
            "root": str(root),
            "scope": "Disposable NTFS runner fixture only; records observed hard-link semantics.",
        }
        succeeded = False
        try:
            stage_handle = _open_directory(kernel32, stage)
            target_handle = _open_directory(kernel32, target)
            source_original = _open_relative_file(ntdll, stage_handle, "source.bin")
            source_identity = _identity(kernel32, source_original)
            alias_handle_before = _open_relative_file(
                ntdll, stage_handle, "source.alias.bin"
            )
            try:
                alias_identity_before = _identity(kernel32, alias_handle_before)
            finally:
                _close(kernel32, alias_handle_before)
            evidence["source_identity_before"] = source_identity
            evidence["alias_identity_before"] = alias_identity_before
            self.assertEqual(source_identity, alias_identity_before)

            source_duplicate = _duplicate(kernel32, source_original)
            _close(kernel32, source_original)
            source_original = None
            evidence["duplicate_identity_after_original_close"] = _identity(
                kernel32, source_duplicate
            )
            self.assertEqual(evidence["duplicate_identity_after_original_close"], source_identity)

            status, iosb_status, information, status_written, information_written = _native_rename(
                ntdll, source_duplicate, target_handle, "published.bin", False
            )
            evidence["rename"] = {
                "ntstatus": f"0x{status:08X}",
                "iosb_status": f"0x{iosb_status:08X}",
                "iosb_information": information,
                "iosb_status_written": status_written,
                "iosb_information_written": information_written,
            }
            self.assertEqual(status, STATUS_SUCCESS, json.dumps(evidence, sort_keys=True))
            self.assertTrue(status_written, json.dumps(evidence, sort_keys=True))
            self.assertEqual(iosb_status, STATUS_SUCCESS, json.dumps(evidence, sort_keys=True))

            published = _open_relative_file(ntdll, target_handle, "published.bin")
            try:
                published_identity = _identity(kernel32, published)
            finally:
                _close(kernel32, published)
                published = None
            evidence["published_identity"] = published_identity
            self.assertEqual(published_identity, source_identity)

            alias_path = stage / "source.alias.bin"
            evidence["alias_after_publication"] = {
                "exists": alias_path.exists(),
                "identity": None,
                "bytes_match": alias_path.exists() and alias_path.read_bytes() == payload,
            }
            if alias_path.exists():
                alias_handle = _open_relative_file(ntdll, stage_handle, "source.alias.bin")
                try:
                    evidence["alias_after_publication"]["identity"] = _identity(
                        kernel32, alias_handle
                    )
                finally:
                    _close(kernel32, alias_handle)
            evidence["original_source_leaf_exists"] = source.exists()
            # The alias is the remaining directory entry for the same file ID;
            # read through it rather than reopening the published name while
            # the retained DELETE-capable source handle is still alive.
            evidence["published_bytes_verified_via_same_file_id_alias"] = (
                evidence["alias_after_publication"]["bytes_match"]
                and evidence["alias_after_publication"]["identity"] == published_identity
            )
            self.assertTrue(
                evidence["published_bytes_verified_via_same_file_id_alias"],
                json.dumps(evidence, sort_keys=True),
            )
            evidence["result"] = "PASS_HARDLINK_HANDLE_PUBLICATION_OBSERVED"
            succeeded = True
        finally:
            artifact_dir = Path(os.environ.get("RUNNER_TEMP", tempfile.gettempdir())) / "hpr02-publication-handle"
            artifact_dir.mkdir(parents=True, exist_ok=True)
            evidence_path = artifact_dir / "HPR02_PUBLICATION_HARDLINK_EVIDENCE.json"
            try:
                evidence_path.write_text(json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8")
                print("HPR02_PUBLICATION_HARDLINK_EVIDENCE=" + json.dumps(evidence, sort_keys=True))
            except OSError:
                pass
            for handle in (published, source_original, source_duplicate, target_handle, stage_handle):
                if handle:
                    _close(kernel32, handle)
            if succeeded:
                import shutil
                shutil.rmtree(root, ignore_errors=True)
            else:
                print(f"HPR02_PUBLICATION_HARDLINK_EVIDENCE_PRESERVED={root}", file=sys.stderr)

    def test_no_replace_collision_and_two_publisher_race(self):
        kernel32, ntdll = _configure()
        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-publication-collision-"))
        stage, target = root / "stage", root / "target"
        stage.mkdir()
        target.mkdir()
        (stage / "collision-source.bin").write_bytes(b"source-must-survive")
        (target / "claimed.bin").write_bytes(b"existing-destination-must-survive")
        (stage / "race-a.bin").write_bytes(b"publisher-A")
        (stage / "race-b.bin").write_bytes(b"publisher-B")
        stage_handle = target_handle = None
        handles = []
        evidence = {"test": "native no-replace collision and concurrent publisher probe", "root": str(root)}
        succeeded = False
        try:
            stage_handle = _open_directory(kernel32, stage)
            target_handle = _open_directory(kernel32, target)

            collision_original = _open_relative_file(ntdll, stage_handle, "collision-source.bin")
            collision_id = _identity(kernel32, collision_original)
            collision_duplicate = _duplicate(kernel32, collision_original)
            _close(kernel32, collision_original)
            handles.append(collision_duplicate)
            collision_attempts = []
            for attempt in range(8):
                status, iosb_status, information, iosb_status_written, iosb_information_written = _native_rename(
                    ntdll, collision_duplicate, target_handle, "claimed.bin", False
                )
                attempt_evidence = {
                    "attempt": attempt + 1,
                    "ntstatus": f"0x{status:08X}",
                    "iosb_status": f"0x{iosb_status:08X}",
                    "iosb_information": information,
                    "iosb_status_written": iosb_status_written,
                    "iosb_information_written": iosb_information_written,
                    "iosb_disposition": (
                        "COMPLETION_STATUS_WRITTEN"
                        if iosb_status_written else "IOSB_UNCHANGED_ON_SYNCHRONOUS_FAILURE"
                    ),
                }
                collision_attempts.append(attempt_evidence)
                self.assertIn(status, COLLISION_STATUSES, json.dumps(attempt_evidence, sort_keys=True))
                if iosb_status_written:
                    self.assertEqual(iosb_status, status, json.dumps(attempt_evidence, sort_keys=True))
                else:
                    self.assertEqual(iosb_status, IO_STATUS_SENTINEL, json.dumps(attempt_evidence, sort_keys=True))
                    self.assertFalse(iosb_information_written, json.dumps(attempt_evidence, sort_keys=True))
                self.assertTrue((target / "claimed.bin").read_bytes() == b"existing-destination-must-survive")
                self.assertEqual(_identity(kernel32, collision_duplicate), collision_id)
                self.assertTrue((stage / "collision-source.bin").exists())
            evidence["existing_destination"] = {
                "attempts": collision_attempts,
                "attempt_count": len(collision_attempts),
                "iosb_completion_written_count": sum(1 for item in collision_attempts if item["iosb_status_written"]),
                "iosb_untouched_count": sum(1 for item in collision_attempts if not item["iosb_status_written"]),
                "expected_collision_statuses": [f"0x{x:08X}" for x in sorted(COLLISION_STATUSES)],
                "destination_bytes_preserved": True,
                "source_identity_preserved": True,
                "source_leaf_still_exists": True,
            }

            publisher_handles = {}
            publisher_ids = {}
            for leaf in ("race-a.bin", "race-b.bin"):
                original = _open_relative_file(ntdll, stage_handle, leaf)
                publisher_ids[leaf] = _identity(kernel32, original)
                duplicate = _duplicate(kernel32, original)
                _close(kernel32, original)
                handles.append(duplicate)
                publisher_handles[leaf] = duplicate

            barrier = threading.Barrier(2)
            outcomes = {}
            outcome_lock = threading.Lock()

            def publish(leaf):
                barrier.wait(timeout=10)
                result = _native_rename(
                    ntdll, publisher_handles[leaf], target_handle, "race-winner.bin", False
                )
                with outcome_lock:
                    outcomes[leaf] = {
                        "ntstatus": f"0x{result[0]:08X}",
                        "iosb_status": f"0x{result[1]:08X}",
                        "iosb_information": result[2],
                        "iosb_status_written": result[3],
                        "iosb_information_written": result[4],
                    }

            threads = [
                threading.Thread(target=publish, args=("race-a.bin",)),
                threading.Thread(target=publish, args=("race-b.bin",)),
            ]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(timeout=15)
            self.assertTrue(all(not thread.is_alive() for thread in threads), "publisher race thread hung")
            self.assertEqual(len(outcomes), 2, json.dumps(outcomes, sort_keys=True))
            successes = [leaf for leaf, result in outcomes.items() if result["ntstatus"] == "0x00000000"]
            collisions = [leaf for leaf, result in outcomes.items() if int(result["ntstatus"], 16) in COLLISION_STATUSES]
            for leaf, result in outcomes.items():
                returned = int(result["ntstatus"], 16)
                iosb = int(result["iosb_status"], 16)
                if returned == STATUS_SUCCESS:
                    self.assertTrue(result["iosb_status_written"], json.dumps(outcomes, sort_keys=True))
                    self.assertEqual(iosb, STATUS_SUCCESS, json.dumps(outcomes, sort_keys=True))
                elif returned in COLLISION_STATUSES:
                    if result["iosb_status_written"]:
                        self.assertEqual(iosb, returned, json.dumps(outcomes, sort_keys=True))
                    else:
                        self.assertEqual(iosb, IO_STATUS_SENTINEL, json.dumps(outcomes, sort_keys=True))
                        self.assertFalse(result["iosb_information_written"], json.dumps(outcomes, sort_keys=True))
            evidence["concurrent_publishers"] = {
                "outcomes": outcomes,
                "successes": successes,
                "collisions": collisions,
            }
            self.assertEqual(len(successes), 1, json.dumps(evidence, sort_keys=True))
            self.assertEqual(len(collisions), 1, json.dumps(evidence, sort_keys=True))
            winner = successes[0]
            winner_handle = publisher_handles[winner]
            published = _open_relative_file(ntdll, target_handle, "race-winner.bin")
            try:
                published_id = _identity(kernel32, published)
            finally:
                _close(kernel32, published)
            evidence["concurrent_publishers"]["published_identity"] = published_id
            evidence["concurrent_publishers"]["winner_source_identity"] = publisher_ids[winner]
            self.assertEqual(published_id, publisher_ids[winner], json.dumps(evidence, sort_keys=True))
            evidence["result"] = "PASS_NO_REPLACE_COLLISION_AND_SINGLE_WINNER_EMPIRICALLY_OBSERVED"
            succeeded = True
        finally:
            artifact_dir = Path(os.environ.get("RUNNER_TEMP", tempfile.gettempdir())) / "hpr02-publication-handle"
            artifact_dir.mkdir(parents=True, exist_ok=True)
            evidence_path = artifact_dir / "HPR02_PUBLICATION_COLLISION_EVIDENCE.json"
            try:
                evidence_path.write_text(json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8")
                print("HPR02_PUBLICATION_COLLISION_EVIDENCE=" + json.dumps(evidence, sort_keys=True))
            except OSError:
                pass
            for handle in handles:
                _close(kernel32, handle)
            for handle in (target_handle, stage_handle):
                if handle:
                    _close(kernel32, handle)
            if succeeded:
                import shutil
                shutil.rmtree(root, ignore_errors=True)
            else:
                print(f"HPR02_PUBLICATION_COLLISION_EVIDENCE_PRESERVED={root}", file=sys.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
