"""HPR-02 prototype: open the lock leaf relative to a pinned directory handle.

This test does not modify production code. It demonstrates whether a retained
Windows directory handle can anchor lock-file creation after the original
directory path has been replaced by a junction.
"""
from __future__ import annotations

import ctypes
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from ctypes import wintypes


FILE_LIST_DIRECTORY = 0x0001
FILE_ADD_FILE = 0x0002
FILE_TRAVERSE = 0x0020
FILE_READ_ATTRIBUTES = 0x0080
DELETE = 0x00010000
SYNCHRONIZE = 0x00100000
GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_SHARE_READ = 0x00000001
FILE_SHARE_WRITE = 0x00000002
FILE_SHARE_DELETE = 0x00000004
FILE_SHARE_ALL = FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE
FILE_OPEN = 1
FILE_OPEN_IF = 3
FILE_DIRECTORY_FILE = 0x00000001
FILE_NON_DIRECTORY_FILE = 0x00000040
FILE_OPEN_REPARSE_POINT = 0x00200000
FILE_SYNCHRONOUS_IO_NONALERT = 0x00000020
FILE_ATTRIBUTE_NORMAL = 0x00000080
OBJ_CASE_INSENSITIVE = 0x00000040
OBJ_DONT_REPARSE = 0x00001000
OPEN_EXISTING = 3
FILE_FLAG_BACKUP_SEMANTICS = 0x02000000
FILE_FLAG_OPEN_REPARSE_POINT = 0x00200000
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
    _fields_ = [
        ("Status", ctypes.c_void_p),
        ("Information", ctypes.c_size_t),
    ]


_ACTOR = r"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

root = Path(sys.argv[1])
ready = root / "validated.signal"
done = root / "actor.done"
data = root / "data"
parked = root / "data.original.parked"
target = root / "external-target"
started = root / "actor.started"
error_file = root / "actor.error"
started.write_text("STARTED", encoding="ascii")
try:
    deadline = time.monotonic() + 12
    while not ready.exists():
        if time.monotonic() > deadline:
            raise RuntimeError("HPR02_ANCHORED_ACTOR_TIMEOUT")
        time.sleep(0.005)
    original_identity = [os.stat(data).st_dev, os.stat(data).st_ino]
    os.replace(data, parked)
    env = os.environ.copy()
    env["HPR02_LINK_PATH"] = str(data)
    env["HPR02_TARGET_PATH"] = str(target)
    result = subprocess.run(
        [
            "pwsh", "-NoProfile", "-Command",
            "New-Item -ItemType Junction -Path $env:HPR02_LINK_PATH "
            "-Target $env:HPR02_TARGET_PATH | Out-Null",
        ],
        capture_output=True, text=True, timeout=10, env=env,
    )
    if result.returncode != 0:
        raise RuntimeError("HPR02_ANCHORED_JUNCTION_CREATE_FAILED: " + result.stderr)
    if not os.path.samefile(data, target):
        raise RuntimeError("HPR02_ANCHORED_JUNCTION_IDENTITY_FAILED")
    done.write_text(
        json.dumps({
            "original_identity": original_identity,
            "parked_identity": [os.stat(parked).st_dev, os.stat(parked).st_ino],
            "target_identity": [os.stat(target).st_dev, os.stat(target).st_ino],
            "junction_resolves_to_target": os.path.samefile(data, target),
        }, sort_keys=True),
        encoding="utf-8",
    )
except BaseException as exc:
    error_file.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
    raise
"""


def _nt_unicode(value: str):
    buffer = ctypes.create_unicode_buffer(value)
    encoded_length = len(value.encode("utf-16-le"))
    name = UNICODE_STRING(
        Length=encoded_length,
        MaximumLength=encoded_length + 2,
        Buffer=ctypes.cast(buffer, wintypes.LPWSTR),
    )
    return name, buffer


def _nt_open_directory(
    ntdll, path: Path, share_access: int = FILE_SHARE_ALL, desired_access: int | None = None
):
    nt_path = "\\??\\" + str(path)
    name, name_buffer = _nt_unicode(nt_path)
    attributes = OBJECT_ATTRIBUTES(
        Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
        RootDirectory=None,
        ObjectName=ctypes.pointer(name),
        Attributes=OBJ_CASE_INSENSITIVE,
        SecurityDescriptor=None,
        SecurityQualityOfService=None,
    )
    io_status = IO_STATUS_BLOCK()
    handle = wintypes.HANDLE()
    ntdll.NtCreateFile.argtypes = [
        ctypes.POINTER(wintypes.HANDLE),
        wintypes.ULONG,
        ctypes.POINTER(OBJECT_ATTRIBUTES),
        ctypes.POINTER(IO_STATUS_BLOCK),
        ctypes.c_void_p,
        wintypes.ULONG,
        wintypes.ULONG,
        wintypes.ULONG,
        wintypes.ULONG,
        ctypes.c_void_p,
        wintypes.ULONG,
    ]
    ntdll.NtCreateFile.restype = ctypes.c_long
    if desired_access is None:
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
        FILE_ATTRIBUTE_NORMAL,
        share_access,
        FILE_OPEN,
        FILE_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
        None,
        0,
    )
    if status < 0:
        raise OSError(f"NtCreateFile(directory) NTSTATUS=0x{status & 0xFFFFFFFF:08X}")
    _ = name_buffer
    return handle


def _nt_create_lock_relative(ntdll, directory_handle, leaf: str):
    name, name_buffer = _nt_unicode(leaf)
    attributes = OBJECT_ATTRIBUTES(
        Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
        RootDirectory=directory_handle,
        ObjectName=ctypes.pointer(name),
        Attributes=OBJ_CASE_INSENSITIVE,
        SecurityDescriptor=None,
        SecurityQualityOfService=None,
    )
    io_status = IO_STATUS_BLOCK()
    handle = wintypes.HANDLE()
    desired_access = GENERIC_READ | GENERIC_WRITE | DELETE | FILE_READ_ATTRIBUTES | SYNCHRONIZE
    status = ntdll.NtCreateFile(
        ctypes.byref(handle),
        desired_access,
        ctypes.byref(attributes),
        ctypes.byref(io_status),
        None,
        FILE_ATTRIBUTE_NORMAL,
        FILE_SHARE_ALL,
        FILE_OPEN_IF,
        FILE_NON_DIRECTORY_FILE | FILE_OPEN_REPARSE_POINT | FILE_SYNCHRONOUS_IO_NONALERT,
        None,
        0,
    )
    if status < 0:
        raise OSError(f"NtCreateFile(relative lock leaf) NTSTATUS=0x{status & 0xFFFFFFFF:08X}")
    _ = name_buffer
    return handle, int(io_status.Information)


class HPR02HandleAnchoredAcquisitionTests(unittest.TestCase):
    def test_pinned_directory_handle_keeps_lock_creation_out_of_replaced_junction(self):
        if os.name != "nt":
            self.skipTest("HPR-02 handle-anchored prototype requires Windows")
        import msvcrt

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-anchored-"))
        data = root / "data"
        parked = root / "data.original.parked"
        target = root / "external-target"
        data.mkdir()
        target.mkdir()
        sentinel = target / "external-sentinel.bin"
        sentinel_bytes = b"HPR02_ANCHORED_EXTERNAL_TARGET_MUST_NOT_BE_TOUCHED\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()
        original_identity = (os.stat(data).st_dev, os.stat(data).st_ino)

        ready = root / "validated.signal"
        done = root / "actor.done"
        actor = subprocess.Popen(
            [sys.executable, "-c", _ACTOR, str(root)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        directory_handle = None
        lock_handle = None
        succeeded = False
        evidence = {
            "test": "HPR-02 handle-anchored relative lock leaf prototype",
            "root": str(root),
            "original_data_identity": list(original_identity),
            "sentinel_sha256_before": sentinel_hash,
        }

        try:
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            ntdll = ctypes.WinDLL("ntdll")
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL

            # Pin the intended directory object before the actor changes its path.
            directory_handle = _nt_open_directory(ntdll, data)
            ready.write_text("PINNED_AND_READY", encoding="ascii")

            deadline = time.monotonic() + 15
            while not done.exists():
                if actor.poll() is not None:
                    out, err = actor.communicate(timeout=2)
                    raise AssertionError(
                        "HPR02_ANCHORED_ACTOR_EXITED: "
                        + json.dumps({
                            "returncode": actor.returncode,
                            "stdout": out,
                            "stderr": err,
                            "actor_error": (root / "actor.error").read_text(encoding="utf-8")
                            if (root / "actor.error").exists() else None,
                        })
                    )
                if time.monotonic() > deadline:
                    raise AssertionError("HPR02_ANCHORED_ACTOR_TIMEOUT")
                time.sleep(0.005)

            actor_out, actor_err = actor.communicate(timeout=12)
            self.assertEqual(actor.returncode, 0, actor_out + actor_err)
            actor_evidence = json.loads(done.read_text(encoding="utf-8"))
            evidence["actor"] = actor_evidence
            self.assertEqual(tuple(actor_evidence["original_identity"]), original_identity)
            self.assertEqual(
                actor_evidence["parked_identity"],
                actor_evidence["original_identity"],
            )
            self.assertTrue(actor_evidence["junction_resolves_to_target"])
            self.assertTrue(os.path.samefile(data, target))

            lock_handle, create_information = _nt_create_lock_relative(
                ntdll, directory_handle, ".foq6.runtime.lock"
            )
            evidence["nt_create_file_information"] = create_information
            evidence["relative_lock_open_status"] = "PASS"

            # Exercise the same Windows byte-range locking primitive used by
            # RuntimeProcessLock, but without modifying production code.
            fd = msvcrt.open_osfhandle(
                lock_handle.value, os.O_RDWR | os.O_BINARY
            )
            lock_handle = None  # ownership transferred to the CRT descriptor
            with os.fdopen(fd, "r+b", buffering=0) as lock_file:
                lock_file.seek(0, os.SEEK_END)
                if lock_file.tell() == 0:
                    lock_file.write(b"\x00")
                    lock_file.flush()
                lock_file.seek(0)
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                evidence["byte_range_lock"] = "PASS"
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)

            parked_lock = parked / ".foq6.runtime.lock"
            external_lock = target / ".foq6.runtime.lock"
            evidence["parked_lock_exists"] = parked_lock.exists()
            evidence["external_lock_exists"] = external_lock.exists()
            evidence["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            evidence["sentinel_bytes_unchanged"] = sentinel.read_bytes() == sentinel_bytes
            current_path_identity = (os.stat(data).st_dev, os.stat(data).st_ino)
            evidence["configured_path_identity_after_swap"] = list(current_path_identity)
            evidence["configured_path_matches_pinned_directory"] = (
                current_path_identity == original_identity
            )

            self.assertTrue(parked_lock.exists(), "Lock leaf was not created in the pinned original directory.")
            self.assertFalse(external_lock.exists(), "Lock leaf was redirected into the external target.")
            self.assertTrue(evidence["sentinel_bytes_unchanged"])
            self.assertEqual(evidence["sentinel_sha256_after"], sentinel_hash)
            self.assertNotEqual(
                current_path_identity, original_identity,
                "The configured path still unexpectedly identifies the pinned directory.",
            )
            evidence["result"] = "PASS_HANDLE_ANCHORED_PATH_SWAP_DETECTED"
            (root / "HPR02_ANCHORED_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_ANCHORED_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            if actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            if lock_handle:
                kernel32.CloseHandle(lock_handle)
            if directory_handle:
                kernel32.CloseHandle(directory_handle)
            if succeeded:
                if data.exists() and os.path.samefile(data, target):
                    os.rmdir(data)
                shutil.rmtree(root)
            else:
                try:
                    (root / "HPR02_ANCHORED_EVIDENCE.json").write_text(
                        json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                    )
                except OSError:
                    pass
                print("HPR02_ANCHORED_EVIDENCE_PRESERVED={}".format(root), file=sys.stderr)


_BLOCKED_ACTOR = r"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

root = Path(sys.argv[1])
data = root / "data"
parked = root / "data.original.parked"
target = root / "external-target"
ready = root / "validated.signal"
done = root / "actor.done"
started = root / "actor.started"
started.write_text("STARTED", encoding="ascii")
deadline = time.monotonic() + 12
while not ready.exists():
    if time.monotonic() > deadline:
        raise RuntimeError("HPR02_SHARE_DELETE_ACTOR_TIMEOUT")
    time.sleep(0.005)
try:
    os.replace(data, parked)
except OSError as exc:
    payload = {
        "status": "RENAME_BLOCKED",
        "exception_type": type(exc).__name__,
        "errno": getattr(exc, "errno", None),
        "winerror": getattr(exc, "winerror", None),
        "message": str(exc),
    }
else:
    env = os.environ.copy()
    env["HPR02_LINK_PATH"] = str(data)
    env["HPR02_TARGET_PATH"] = str(target)
    result = subprocess.run(
        [
            "pwsh", "-NoProfile", "-Command",
            "New-Item -ItemType Junction -Path $env:HPR02_LINK_PATH "
            "-Target $env:HPR02_TARGET_PATH | Out-Null",
        ],
        capture_output=True, text=True, timeout=10, env=env,
    )
    payload = {
        "status": "RENAMED_AND_JUNCTIONED" if result.returncode == 0 else "RENAMED_JUNCTION_FAILED",
        "returncode": result.returncode,
        "stderr": result.stderr,
    }
done.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
"""


class HPR02ShareDeleteProtectionTests(unittest.TestCase):
    def test_directory_handle_without_share_delete_blocks_parent_junction_swap(self):
        if os.name != "nt":
            self.skipTest("Windows directory share-mode test requires Windows")
        import msvcrt

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-anchored-share-"))
        data = root / "data"
        parked = root / "data.original.parked"
        target = root / "external-target"
        data.mkdir()
        target.mkdir()
        sentinel = target / "external-sentinel.bin"
        sentinel_bytes = b"HPR02_SHARE_DELETE_SENTINEL\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()
        original_identity = (os.stat(data).st_dev, os.stat(data).st_ino)

        ready = root / "validated.signal"
        done = root / "actor.done"
        actor = subprocess.Popen(
            [sys.executable, "-c", _BLOCKED_ACTOR, str(root)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        directory_handle = None
        lock_handle = None
        succeeded = False
        evidence = {
            "test": "HPR-02 no-share-delete directory pin prototype",
            "root": str(root),
            "original_data_identity": list(original_identity),
        }

        try:
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            ntdll = ctypes.WinDLL("ntdll")
            kernel32.CreateFileW.argtypes = [
                wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD,
                wintypes.HANDLE,
            ]
            kernel32.CreateFileW.restype = wintypes.HANDLE
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL
            ntdll.NtCreateFile.argtypes = [
                ctypes.POINTER(wintypes.HANDLE),
                wintypes.ULONG,
                ctypes.POINTER(OBJECT_ATTRIBUTES),
                ctypes.POINTER(IO_STATUS_BLOCK),
                ctypes.c_void_p,
                wintypes.ULONG,
                wintypes.ULONG,
                wintypes.ULONG,
                wintypes.ULONG,
                ctypes.c_void_p,
                wintypes.ULONG,
            ]
            ntdll.NtCreateFile.restype = ctypes.c_long

            # Do not grant FILE_SHARE_DELETE. The directory object remains
            # open while the actor attempts to rename it and install a junction.
            directory_handle = kernel32.CreateFileW(
                str(data),
                FILE_TRAVERSE | FILE_READ_ATTRIBUTES,
                FILE_SHARE_READ | FILE_SHARE_WRITE,
                None,
                OPEN_EXISTING,
                FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT,
                None,
            )
            if directory_handle == INVALID_HANDLE_VALUE:
                raise ctypes.WinError(ctypes.get_last_error())

            ready.write_text("PINNED_NO_SHARE_DELETE", encoding="ascii")
            deadline = time.monotonic() + 15
            while not done.exists():
                if actor.poll() is not None:
                    out, err = actor.communicate(timeout=2)
                    raise AssertionError(
                        "HPR02_SHARE_DELETE_ACTOR_EXITED: "
                        + json.dumps({"stdout": out, "stderr": err})
                    )
                if time.monotonic() > deadline:
                    raise AssertionError("HPR02_SHARE_DELETE_ACTOR_TIMEOUT")
                time.sleep(0.005)

            actor_out, actor_err = actor.communicate(timeout=12)
            self.assertEqual(actor.returncode, 0, actor_out + actor_err)
            actor_evidence = json.loads(done.read_text(encoding="utf-8"))
            evidence["actor"] = actor_evidence
            self.assertEqual(
                actor_evidence["status"], "RENAME_BLOCKED",
                "The actor renamed the directory despite the pinned handle omitting FILE_SHARE_DELETE.",
            )
            self.assertEqual(
                (os.stat(data).st_dev, os.stat(data).st_ino),
                original_identity,
                "The configured data path no longer identifies the pinned directory.",
            )
            self.assertFalse(parked.exists())
            self.assertFalse(os.path.samefile(data, target))

            lock_handle, create_information = _nt_create_lock_relative(
                ntdll, directory_handle, ".foq6.runtime.lock"
            )
            evidence["nt_create_file_information"] = create_information
            fd = msvcrt.open_osfhandle(lock_handle.value, os.O_RDWR | os.O_BINARY)
            lock_handle = None
            with os.fdopen(fd, "r+b", buffering=0) as lock_file:
                lock_file.seek(0, os.SEEK_END)
                if lock_file.tell() == 0:
                    lock_file.write(b"\x00")
                    lock_file.flush()
                lock_file.seek(0)
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                evidence["byte_range_lock"] = "PASS"
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)

            lock_path = data / ".foq6.runtime.lock"
            external_lock = target / ".foq6.runtime.lock"
            evidence["lock_exists_in_data"] = lock_path.exists()
            evidence["external_lock_exists"] = external_lock.exists()
            evidence["sentinel_bytes_unchanged"] = sentinel.read_bytes() == sentinel_bytes
            evidence["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            self.assertTrue(lock_path.exists())
            self.assertFalse(external_lock.exists())
            self.assertTrue(evidence["sentinel_bytes_unchanged"])
            self.assertEqual(evidence["sentinel_sha256_after"], sentinel_hash)
            evidence["result"] = "PASS_SHARE_DELETE_DENIED_BLOCKS_PARENT_SWAP"
            (root / "HPR02_SHARE_DELETE_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_SHARE_DELETE_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            if actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            if lock_handle:
                kernel32.CloseHandle(lock_handle)
            if directory_handle:
                kernel32.CloseHandle(directory_handle)
            if succeeded:
                shutil.rmtree(root)
            else:
                try:
                    (root / "HPR02_SHARE_DELETE_EVIDENCE.json").write_text(
                        json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                    )
                except OSError:
                    pass
                print("HPR02_SHARE_DELETE_EVIDENCE_PRESERVED={}".format(root), file=sys.stderr)


_ANCESTOR_ACTOR = r"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

root = Path(sys.argv[1])
ready = root / "ancestor-ready.signal"
done = root / "ancestor-actor.done"
external = root / "external-target"
started = root / "ancestor-actor.started"
started.write_text("STARTED", encoding="ascii")
deadline = time.monotonic() + 12
while not ready.exists():
    if time.monotonic() > deadline:
        raise RuntimeError("HPR02_ANCESTOR_ACTOR_TIMEOUT")
    time.sleep(0.005)

results = []
for label, path in (
    ("data", root / "anchor" / "tenant" / "data"),
    ("tenant", root / "anchor" / "tenant"),
    ("anchor", root / "anchor"),
):
    parked = path.with_name(path.name + ".parked")
    try:
        os.replace(path, parked)
    except OSError as exc:
        results.append({
            "component": label,
            "status": "RENAME_BLOCKED",
            "winerror": getattr(exc, "winerror", None),
            "errno": getattr(exc, "errno", None),
            "message": str(exc),
        })
    else:
        env = os.environ.copy()
        env["HPR02_LINK_PATH"] = str(path)
        env["HPR02_TARGET_PATH"] = str(external)
        link = subprocess.run(
            [
                "pwsh", "-NoProfile", "-Command",
                "New-Item -ItemType Junction -Path $env:HPR02_LINK_PATH "
                "-Target $env:HPR02_TARGET_PATH | Out-Null",
            ],
            capture_output=True, text=True, timeout=10, env=env,
        )
        results.append({
            "component": label,
            "status": "RENAMED_AND_JUNCTIONED" if link.returncode == 0 else "RENAMED_JUNCTION_FAILED",
            "returncode": link.returncode,
            "stderr": link.stderr,
        })
done.write_text(json.dumps(results, sort_keys=True), encoding="utf-8")
"""


class HPR02AncestorHandlePinningTests(unittest.TestCase):
    def test_each_pinned_path_component_rejects_rename_and_junction_replacement(self):
        if os.name != "nt":
            self.skipTest("Windows ancestor handle pinning requires Windows")
        import msvcrt

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-anchored-ancestor-pins-"))
        anchor = root / "anchor"
        tenant = anchor / "tenant"
        data = tenant / "data"
        external = root / "external-target"
        data.mkdir(parents=True)
        external.mkdir()
        sentinel = external / "external-sentinel.bin"
        sentinel_bytes = b"HPR02_ANCESTOR_PIN_SENTINEL\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()
        identities = {
            "anchor": (os.stat(anchor).st_dev, os.stat(anchor).st_ino),
            "tenant": (os.stat(tenant).st_dev, os.stat(tenant).st_ino),
            "data": (os.stat(data).st_dev, os.stat(data).st_ino),
        }

        ready = root / "ancestor-ready.signal"
        done = root / "ancestor-actor.done"
        # Build the same deterministic per-component rendezvous controls used
        # by the standalone volume-root traversal test. The actor waits on
        # these controls before attempting each ancestor rename.
        boundary_control_root = root / ".boundary-controls"
        boundary_control_root.mkdir()
        components = list(root.parts[1:]) + ["anchor", "tenant", "data"]
        boundary_components = {root.name, "anchor", "tenant", "data"}
        for boundary_index, boundary_component in enumerate(components):
            if boundary_component in boundary_components:
                (boundary_control_root / ("step-{}".format(boundary_index))).mkdir()
        actor = subprocess.Popen(
            [sys.executable, "-c", _ANCESTOR_ACTOR, str(root)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        handles = []
        lock_handle = None
        succeeded = False
        evidence = {
            "test": "HPR-02 component-by-component no-share-delete pinning",
            "root": str(root),
            "identities_before": {k: list(v) for k, v in identities.items()},
            "sentinel_sha256_before": sentinel_hash,
        }

        try:
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            ntdll = ctypes.WinDLL("ntdll")
            kernel32.CreateFileW.argtypes = [
                wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD,
                wintypes.HANDLE,
            ]
            kernel32.CreateFileW.restype = wintypes.HANDLE
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL

            # Keep a handle to every mutable component from the trusted
            # test anchor down to the data directory. Deliberately omit
            # FILE_SHARE_DELETE on each handle.
            class FILE_ATTRIBUTE_TAG_INFO(ctypes.Structure):
                _fields_ = [
                    ("FileAttributes", wintypes.DWORD),
                    ("ReparseTag", wintypes.DWORD),
                ]

            kernel32.GetFileInformationByHandleEx.argtypes = [
                wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
            ]
            kernel32.GetFileInformationByHandleEx.restype = wintypes.BOOL

            for label, path in (("anchor", anchor), ("tenant", tenant), ("data", data)):
                handle = kernel32.CreateFileW(
                    str(path),
                    FILE_TRAVERSE | FILE_READ_ATTRIBUTES,
                    FILE_SHARE_READ | FILE_SHARE_WRITE,
                    None,
                    OPEN_EXISTING,
                    FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT,
                    None,
                )
                if handle == INVALID_HANDLE_VALUE:
                    raise ctypes.WinError(ctypes.get_last_error())
                tag_info = FILE_ATTRIBUTE_TAG_INFO()
                if not kernel32.GetFileInformationByHandleEx(
                    handle, 9, ctypes.byref(tag_info), ctypes.sizeof(tag_info)
                ):
                    kernel32.CloseHandle(handle)
                    raise ctypes.WinError(ctypes.get_last_error())
                evidence.setdefault("pinned_component_attributes", {})[label] = {
                    "file_attributes": int(tag_info.FileAttributes),
                    "reparse_tag": int(tag_info.ReparseTag),
                }
                if tag_info.FileAttributes & 0x00000400:
                    kernel32.CloseHandle(handle)
                    raise AssertionError(
                        "HPR02_ANCESTOR_REPARSE_COMPONENT_REJECTED: " + label
                    )
                handles.append((label, handle))

            ready.write_text("ALL_COMPONENTS_PINNED", encoding="ascii")
            deadline = time.monotonic() + 15
            while not done.exists():
                if actor.poll() is not None:
                    out, err = actor.communicate(timeout=2)
                    raise AssertionError(
                        "HPR02_ANCESTOR_ACTOR_EXITED: "
                        + json.dumps({"stdout": out, "stderr": err})
                    )
                if time.monotonic() > deadline:
                    raise AssertionError("HPR02_ANCESTOR_ACTOR_TIMEOUT")
                time.sleep(0.005)

            actor_out, actor_err = actor.communicate(timeout=12)
            self.assertEqual(actor.returncode, 0, actor_out + actor_err)
            actor_results = json.loads(done.read_text(encoding="utf-8"))
            evidence["actor_results"] = actor_results
            self.assertEqual(
                [item["component"] for item in actor_results],
                ["data", "tenant", "anchor"],
            )
            for item in actor_results:
                self.assertEqual(
                    item["status"], "RENAME_BLOCKED",
                    "An opened path component was renamed/replaced: " + json.dumps(item),
                )
                self.assertEqual(item.get("winerror"), 32, json.dumps(item))

            current = {
                "anchor": (os.stat(anchor).st_dev, os.stat(anchor).st_ino),
                "tenant": (os.stat(tenant).st_dev, os.stat(tenant).st_ino),
                "data": (os.stat(data).st_dev, os.stat(data).st_ino),
            }
            evidence["identities_after"] = {k: list(v) for k, v in current.items()}
            self.assertEqual(current, identities)
            self.assertFalse((root / "anchor.parked").exists())
            self.assertFalse((anchor / "tenant.parked").exists())
            self.assertFalse((tenant / "data.parked").exists())
            self.assertFalse(os.path.samefile(data, external))

            # Use the already-pinned data-directory handle as RootDirectory.
            lock_handle, create_information = _nt_create_lock_relative(
                ntdll, handles[-1][1], ".foq6.runtime.lock"
            )
            evidence["nt_create_file_information"] = create_information
            fd = msvcrt.open_osfhandle(lock_handle.value, os.O_RDWR | os.O_BINARY)
            lock_handle = None
            with os.fdopen(fd, "r+b", buffering=0) as lock_file:
                lock_file.seek(0, os.SEEK_END)
                if lock_file.tell() == 0:
                    lock_file.write(b"\x00")
                    lock_file.flush()
                lock_file.seek(0)
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                evidence["byte_range_lock"] = "PASS"
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)

            evidence["lock_exists_in_original_data"] = (data / ".foq6.runtime.lock").exists()
            evidence["external_lock_exists"] = (external / ".foq6.runtime.lock").exists()
            evidence["sentinel_bytes_unchanged"] = sentinel.read_bytes() == sentinel_bytes
            evidence["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            self.assertTrue(evidence["lock_exists_in_original_data"])
            self.assertFalse(evidence["external_lock_exists"])
            self.assertTrue(evidence["sentinel_bytes_unchanged"])
            self.assertEqual(evidence["sentinel_sha256_after"], sentinel_hash)
            evidence["result"] = "PASS_ALL_PINNED_COMPONENTS_REJECT_RENAME"
            (root / "HPR02_ANCESTOR_PIN_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_ANCESTOR_PIN_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            if actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            if lock_handle:
                kernel32.CloseHandle(lock_handle)
            for _label, handle in reversed(handles):
                kernel32.CloseHandle(handle)
            if succeeded:
                shutil.rmtree(root)
            else:
                try:
                    (root / "HPR02_ANCESTOR_PIN_EVIDENCE.json").write_text(
                        json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                    )
                except OSError:
                    pass
                print("HPR02_ANCESTOR_PIN_EVIDENCE_PRESERVED={}".format(root), file=sys.stderr)


class HPR02ReparsePointInspectionTests(unittest.TestCase):
    def test_open_reparse_point_inspects_junction_without_following_it(self):
        if os.name != "nt":
            self.skipTest("Win32 reparse-point inspection requires Windows")

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-anchored-reparse-inspect-"))
        anchor = root / "anchor"
        external = root / "external-target"
        junction = anchor / "tenant"
        anchor.mkdir()
        external.mkdir()
        sentinel = external / "sentinel.bin"
        sentinel_bytes = b"HPR02_REPARSE_SENTINEL\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        evidence = {
            "test": "Win32 FILE_FLAG_OPEN_REPARSE_POINT junction inspection",
            "root": str(root),
        }
        handle = None
        succeeded = False
        try:
            env = os.environ.copy()
            env["HPR02_LINK_PATH"] = str(junction)
            env["HPR02_TARGET_PATH"] = str(external)
            result = subprocess.run(
                [
                    "pwsh", "-NoProfile", "-Command",
                    "New-Item -ItemType Junction -Path $env:HPR02_LINK_PATH "
                    "-Target $env:HPR02_TARGET_PATH | Out-Null",
                ],
                capture_output=True, text=True, timeout=10, env=env,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue(os.path.samefile(junction, external))

            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

            class FILE_ATTRIBUTE_TAG_INFO(ctypes.Structure):
                _fields_ = [
                    ("FileAttributes", wintypes.DWORD),
                    ("ReparseTag", wintypes.DWORD),
                ]

            kernel32.CreateFileW.argtypes = [
                wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD,
                wintypes.HANDLE,
            ]
            kernel32.CreateFileW.restype = wintypes.HANDLE
            kernel32.GetFileInformationByHandleEx.argtypes = [
                wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
            ]
            kernel32.GetFileInformationByHandleEx.restype = wintypes.BOOL
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL

            # Open the final path component itself, not its junction target.
            handle = kernel32.CreateFileW(
                str(junction),
                FILE_READ_ATTRIBUTES | FILE_TRAVERSE,
                FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
                None,
                OPEN_EXISTING,
                FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT,
                None,
            )
            if handle == INVALID_HANDLE_VALUE:
                raise ctypes.WinError(ctypes.get_last_error())

            tag_info = FILE_ATTRIBUTE_TAG_INFO()
            if not kernel32.GetFileInformationByHandleEx(
                handle, 9, ctypes.byref(tag_info), ctypes.sizeof(tag_info)
            ):
                raise ctypes.WinError(ctypes.get_last_error())

            evidence["file_attributes"] = int(tag_info.FileAttributes)
            evidence["reparse_tag"] = int(tag_info.ReparseTag)
            evidence["is_reparse_point"] = bool(tag_info.FileAttributes & 0x00000400)
            evidence["is_mount_point_junction"] = tag_info.ReparseTag == 0xA0000003
            self.assertTrue(evidence["is_reparse_point"])
            self.assertTrue(evidence["is_mount_point_junction"])
            self.assertEqual(sentinel.read_bytes(), sentinel_bytes)
            evidence["result"] = "PASS_OPEN_REPARSE_POINT_DETECTED_JUNCTION"
            (root / "HPR02_REPARSE_INSPECTION_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_REPARSE_INSPECTION_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            if handle:
                kernel32.CloseHandle(handle)
            if succeeded:
                os.rmdir(junction)
                shutil.rmtree(root)
            else:
                try:
                    (root / "HPR02_REPARSE_INSPECTION_EVIDENCE.json").write_text(
                        json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                    )
                except OSError:
                    pass
                print("HPR02_REPARSE_INSPECTION_EVIDENCE_PRESERVED={}".format(root), file=sys.stderr)


class HPR02VolumeRootTraversalTests(unittest.TestCase):
    def test_pin_every_absolute_path_component_from_volume_root_before_relative_lock_open(self):
        if os.name != "nt":
            self.skipTest("Windows volume-root traversal test requires Windows")
        import msvcrt

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-anchored-volume-root-"))
        anchor = root / "anchor"
        tenant = anchor / "tenant"
        data = tenant / "data"
        external = root / "external-target"
        data.mkdir(parents=True)
        external.mkdir()
        sentinel = external / "external-sentinel.bin"
        sentinel_bytes = b"HPR02_VOLUME_ROOT_SENTINEL\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()
        identities = {
            "anchor": (os.stat(anchor).st_dev, os.stat(anchor).st_ino),
            "tenant": (os.stat(tenant).st_dev, os.stat(tenant).st_ino),
            "data": (os.stat(data).st_dev, os.stat(data).st_ino),
        }

        ready = root / "ancestor-ready.signal"
        done = root / "ancestor-actor.done"
        boundary_control_root = root / ".boundary-controls"
        boundary_control_root.mkdir()
        components = list(root.parts[1:]) + ["anchor", "tenant", "data"]
        boundary_components = {root.name, "anchor", "tenant", "data"}
        for boundary_index, boundary_component in enumerate(components):
            if boundary_component in boundary_components:
                (boundary_control_root / ("step-{}".format(boundary_index))).mkdir()
        actor = subprocess.Popen(
            [sys.executable, "-c", _ANCESTOR_ACTOR, str(root)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        pinned_handles = []
        nt_data_handle = None
        lock_handle = None
        succeeded = False
        evidence = {
            "test": "HPR-02 absolute path component pinning from volume root",
            "root": str(root),
            "sentinel_sha256_before": sentinel_hash,
        }

        try:
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            ntdll = ctypes.WinDLL("ntdll")
            kernel32.CreateFileW.argtypes = [
                wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD,
                wintypes.HANDLE,
            ]
            kernel32.CreateFileW.restype = wintypes.HANDLE
            kernel32.GetFileInformationByHandleEx.argtypes = [
                wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
            ]
            kernel32.GetFileInformationByHandleEx.restype = wintypes.BOOL
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL

            class FILE_ATTRIBUTE_TAG_INFO(ctypes.Structure):
                _fields_ = [
                    ("FileAttributes", wintypes.DWORD),
                    ("ReparseTag", wintypes.DWORD),
                ]

            # Build every absolute prefix from the volume root to the
            # disposable data directory. The volume root is the trust anchor
            # for this runner-only experiment; no parent above it exists.
            parts = root.parts
            current = Path(parts[0])
            prefixes = [current]
            for part in parts[1:]:
                current = current / part
                prefixes.append(current)
            prefixes.extend([anchor, tenant, data])

            component_evidence = []
            for index, path in enumerate(prefixes):
                handle = kernel32.CreateFileW(
                    str(path),
                    FILE_TRAVERSE | FILE_READ_ATTRIBUTES,
                    FILE_SHARE_READ | FILE_SHARE_WRITE,
                    None,
                    OPEN_EXISTING,
                    FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT,
                    None,
                )
                if handle == INVALID_HANDLE_VALUE:
                    raise ctypes.WinError(ctypes.get_last_error())
                tag_info = FILE_ATTRIBUTE_TAG_INFO()
                if not kernel32.GetFileInformationByHandleEx(
                    handle, 9, ctypes.byref(tag_info), ctypes.sizeof(tag_info)
                ):
                    kernel32.CloseHandle(handle)
                    raise ctypes.WinError(ctypes.get_last_error())
                item = {
                    "index": index,
                    "path": str(path),
                    "file_attributes": int(tag_info.FileAttributes),
                    "reparse_tag": int(tag_info.ReparseTag),
                }
                component_evidence.append(item)
                if tag_info.FileAttributes & 0x00000400:
                    kernel32.CloseHandle(handle)
                    raise AssertionError(
                        "HPR02_VOLUME_ROOT_REPARSE_COMPONENT_REJECTED: "
                        + json.dumps(item, sort_keys=True)
                    )
                pinned_handles.append(handle)

            evidence["pinned_path_components"] = component_evidence
            evidence["pinned_component_count"] = len(pinned_handles)

            # Obtain the directory handle used as NtCreateFile.RootDirectory
            # through NtCreateFile itself, after every path prefix is pinned.
            nt_data_handle = _nt_open_directory(ntdll, data)
            ready.write_text("VOLUME_ROOT_TO_DATA_PINNED", encoding="ascii")

            deadline = time.monotonic() + 15
            while not done.exists():
                if actor.poll() is not None:
                    out, err = actor.communicate(timeout=2)
                    raise AssertionError(
                        "HPR02_VOLUME_ROOT_ACTOR_EXITED: "
                        + json.dumps({"stdout": out, "stderr": err})
                    )
                if time.monotonic() > deadline:
                    raise AssertionError("HPR02_VOLUME_ROOT_ACTOR_TIMEOUT")
                time.sleep(0.005)

            actor_out, actor_err = actor.communicate(timeout=12)
            self.assertEqual(actor.returncode, 0, actor_out + actor_err)
            actor_results = json.loads(done.read_text(encoding="utf-8"))
            evidence["actor_results"] = actor_results
            for item in actor_results:
                self.assertEqual(item["status"], "RENAME_BLOCKED", json.dumps(item))
                self.assertEqual(item.get("winerror"), 32, json.dumps(item))

            current_identities = {
                "anchor": (os.stat(anchor).st_dev, os.stat(anchor).st_ino),
                "tenant": (os.stat(tenant).st_dev, os.stat(tenant).st_ino),
                "data": (os.stat(data).st_dev, os.stat(data).st_ino),
            }
            evidence["identities_before"] = {k: list(v) for k, v in identities.items()}
            evidence["identities_after"] = {k: list(v) for k, v in current_identities.items()}
            self.assertEqual(current_identities, identities)

            lock_handle, create_information = _nt_create_lock_relative(
                ntdll, nt_data_handle, ".foq6.runtime.lock"
            )
            evidence["nt_create_file_information"] = create_information
            fd = msvcrt.open_osfhandle(lock_handle.value, os.O_RDWR | os.O_BINARY)
            lock_handle = None
            with os.fdopen(fd, "r+b", buffering=0) as lock_file:
                lock_file.seek(0, os.SEEK_END)
                if lock_file.tell() == 0:
                    lock_file.write(b"\x00")
                    lock_file.flush()
                lock_file.seek(0)
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                evidence["byte_range_lock"] = "PASS"
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)

            evidence["original_lock_exists"] = (data / ".foq6.runtime.lock").exists()
            evidence["external_lock_exists"] = (external / ".foq6.runtime.lock").exists()
            evidence["sentinel_bytes_unchanged"] = sentinel.read_bytes() == sentinel_bytes
            evidence["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            self.assertTrue(evidence["original_lock_exists"])
            self.assertFalse(evidence["external_lock_exists"])
            self.assertTrue(evidence["sentinel_bytes_unchanged"])
            self.assertEqual(evidence["sentinel_sha256_after"], sentinel_hash)
            evidence["result"] = "PASS_VOLUME_ROOT_TO_DATA_COMPONENT_PINNING"
            (root / "HPR02_VOLUME_ROOT_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_VOLUME_ROOT_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            if actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            if lock_handle:
                kernel32.CloseHandle(lock_handle)
            if nt_data_handle:
                kernel32.CloseHandle(nt_data_handle)
            for handle in reversed(pinned_handles):
                kernel32.CloseHandle(handle)
            if succeeded:
                shutil.rmtree(root)
            else:
                try:
                    (root / "HPR02_VOLUME_ROOT_EVIDENCE.json").write_text(
                        json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                    )
                except OSError:
                    pass
                print("HPR02_VOLUME_ROOT_EVIDENCE_PRESERVED={}".format(root), file=sys.stderr)


class HPR02ObjDontReparseTests(unittest.TestCase):
    def test_obj_dont_reparse_rejects_relative_junction_component(self):
        if os.name != "nt":
            self.skipTest("Windows OBJ_DONT_REPARSE prototype requires Windows")

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-anchored-obj-dont-reparse-"))
        parent = root / "parent"
        external = root / "external-target"
        junction = parent / "junction"
        normal = parent / "normal"
        parent.mkdir()
        external.mkdir()
        normal.mkdir()
        sentinel = external / "sentinel.bin"
        sentinel_bytes = b"HPR02_OBJ_DONT_REPARSE_SENTINEL\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()

        parent_handle = None
        normal_handle = None
        followed_handle = None
        rejected_handle = None
        succeeded = False
        evidence = {
            "test": "NtCreateFile relative OBJECT_ATTRIBUTES OBJ_DONT_REPARSE",
            "root": str(root),
            "expected_status": "0xC000050B",
        }

        try:
            env = os.environ.copy()
            env["HPR02_LINK_PATH"] = str(junction)
            env["HPR02_TARGET_PATH"] = str(external)
            result = subprocess.run(
                [
                    "pwsh", "-NoProfile", "-Command",
                    "New-Item -ItemType Junction -Path $env:HPR02_LINK_PATH "
                    "-Target $env:HPR02_TARGET_PATH | Out-Null",
                ],
                capture_output=True, text=True, timeout=10, env=env,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue(os.path.samefile(junction, external))

            ntdll = ctypes.WinDLL("ntdll")
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL
            kernel32.GetFileInformationByHandleEx.argtypes = [
                wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
            ]
            kernel32.GetFileInformationByHandleEx.restype = wintypes.BOOL

            class FILE_ATTRIBUTE_TAG_INFO(ctypes.Structure):
                _fields_ = [
                    ("FileAttributes", wintypes.DWORD),
                    ("ReparseTag", wintypes.DWORD),
                ]

            # RootDirectory is deliberately acquired through NtCreateFile,
            # as required by the documented relative-name contract.
            parent_handle = _nt_open_directory(ntdll, parent)

            def open_relative_directory(leaf: str, object_attributes_flags: int):
                name, name_buffer = _nt_unicode(leaf)
                object_attributes = OBJECT_ATTRIBUTES(
                    Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
                    RootDirectory=parent_handle,
                    ObjectName=ctypes.pointer(name),
                    Attributes=object_attributes_flags,
                    SecurityDescriptor=None,
                    SecurityQualityOfService=None,
                )
                io_status = IO_STATUS_BLOCK()
                handle = wintypes.HANDLE()
                status = ntdll.NtCreateFile(
                    ctypes.byref(handle),
                    FILE_LIST_DIRECTORY | FILE_TRAVERSE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                    ctypes.byref(object_attributes),
                    ctypes.byref(io_status),
                    None,
                    FILE_ATTRIBUTE_NORMAL,
                    FILE_SHARE_ALL,
                    FILE_OPEN,
                    FILE_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
                    None,
                    0,
                )
                _ = name_buffer
                return status & 0xFFFFFFFF, handle

            # Control: a normal directory should open with OBJ_DONT_REPARSE.
            normal_status, normal_handle = open_relative_directory(
                "normal", OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE
            )
            evidence["normal_directory_status"] = "0x{:08X}".format(normal_status)
            self.assertEqual(normal_status, 0, evidence["normal_directory_status"])

            # Security case: a relative junction component must be rejected.
            rejected_status, rejected_handle = open_relative_directory(
                "junction", OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE
            )
            evidence["junction_obj_dont_reparse_status"] = "0x{:08X}".format(rejected_status)
            self.assertEqual(
                rejected_status, 0xC000050B,
                "OBJ_DONT_REPARSE did not reject the relative junction component: "
                + evidence["junction_obj_dont_reparse_status"],
            )
            if rejected_status == 0 and rejected_handle:
                kernel32.CloseHandle(rejected_handle)
                rejected_handle = None

            # Control: omitting OBJ_DONT_REPARSE follows the junction to its
            # target. The returned handle should not itself carry the reparse tag.
            followed_status, followed_handle = open_relative_directory(
                "junction", OBJ_CASE_INSENSITIVE
            )
            evidence["junction_follow_control_status"] = "0x{:08X}".format(followed_status)
            self.assertEqual(followed_status, 0, evidence["junction_follow_control_status"])
            tag_info = FILE_ATTRIBUTE_TAG_INFO()
            if not kernel32.GetFileInformationByHandleEx(
                followed_handle, 9, ctypes.byref(tag_info), ctypes.sizeof(tag_info)
            ):
                raise ctypes.WinError(ctypes.get_last_error())
            evidence["follow_control_file_attributes"] = int(tag_info.FileAttributes)
            evidence["follow_control_reparse_tag"] = int(tag_info.ReparseTag)
            evidence["follow_control_resolved_to_reparse_point"] = bool(
                tag_info.FileAttributes & 0x00000400
            )
            self.assertFalse(evidence["follow_control_resolved_to_reparse_point"])
            self.assertEqual(sentinel.read_bytes(), sentinel_bytes)
            evidence["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            self.assertEqual(evidence["sentinel_sha256_after"], sentinel_hash)
            evidence["result"] = "PASS_OBJ_DONT_REPARSE_REJECTS_JUNCTION"
            (root / "HPR02_OBJ_DONT_REPARSE_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_OBJ_DONT_REPARSE_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            if rejected_handle:
                kernel32.CloseHandle(rejected_handle)
            if followed_handle:
                kernel32.CloseHandle(followed_handle)
            if normal_handle:
                kernel32.CloseHandle(normal_handle)
            if parent_handle:
                kernel32.CloseHandle(parent_handle)
            if succeeded:
                os.rmdir(junction)
                shutil.rmtree(root)
            else:
                try:
                    (root / "HPR02_OBJ_DONT_REPARSE_EVIDENCE.json").write_text(
                        json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                    )
                except OSError:
                    pass
                print("HPR02_OBJ_DONT_REPARSE_EVIDENCE_PRESERVED={}".format(root), file=sys.stderr)


_OBJ_DONT_REPARSE_RACE_ACTOR = r"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

root = Path(sys.argv[1])
tenant = root / "anchor" / "tenant"
parked = root / "anchor" / "tenant.parked"
external = root / "external-target"
ready = root / "obj-dont-reparse-race-ready.signal"
done = root / "obj-dont-reparse-race.done"
deadline = time.monotonic() + 12
while not ready.exists():
    if time.monotonic() > deadline:
        raise RuntimeError("HPR02_OBJ_DONT_REPARSE_RACE_TIMEOUT")
    time.sleep(0.005)

original_identity = [os.stat(tenant).st_dev, os.stat(tenant).st_ino]
os.replace(tenant, parked)
env = os.environ.copy()
env["HPR02_LINK_PATH"] = str(tenant)
env["HPR02_TARGET_PATH"] = str(external)
result = subprocess.run(
    [
        "pwsh", "-NoProfile", "-Command",
        "New-Item -ItemType Junction -Path $env:HPR02_LINK_PATH "
        "-Target $env:HPR02_TARGET_PATH | Out-Null",
    ],
    capture_output=True, text=True, timeout=10, env=env,
)
payload = {
    "status": "JUNCTION_INSTALLED" if result.returncode == 0 else "JUNCTION_CREATE_FAILED",
    "returncode": result.returncode,
    "original_identity": original_identity,
    "parked_identity": [os.stat(parked).st_dev, os.stat(parked).st_ino],
    "junction_resolves_to_external": os.path.samefile(tenant, external) if result.returncode == 0 else False,
    "stderr": result.stderr,
}
done.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
"""


class HPR02ObjDontReparseRaceTests(unittest.TestCase):
    def test_obj_dont_reparse_rejects_junction_installed_after_parent_handle_pin(self):
        if os.name != "nt":
            self.skipTest("Windows OBJ_DONT_REPARSE race prototype requires Windows")

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-anchored-obj-dont-reparse-race-"))
        anchor = root / "anchor"
        tenant = anchor / "tenant"
        data = tenant / "data"
        external = root / "external-target"
        data.mkdir(parents=True)
        external.mkdir()
        sentinel = external / "sentinel.bin"
        sentinel_bytes = b"HPR02_OBJ_DONT_REPARSE_RACE_SENTINEL\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()

        ready = root / "obj-dont-reparse-race-ready.signal"
        done = root / "obj-dont-reparse-race.done"
        actor = subprocess.Popen(
            [sys.executable, "-c", _OBJ_DONT_REPARSE_RACE_ACTOR, str(root)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        handles = []
        lock_handle = None
        succeeded = False
        evidence = {
            "test": "OBJ_DONT_REPARSE rejects a junction installed after parent pin",
            "root": str(root),
            "sentinel_sha256_before": sentinel_hash,
        }

        try:
            ntdll = ctypes.WinDLL("ntdll")
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL

            # The volume root is the explicit trust anchor for this
            # disposable local-runner experiment.
            parent_handle = _nt_open_directory(ntdll, Path(root.anchor))
            handles.append(parent_handle)

            def open_relative_directory(parent, leaf: str, object_attributes_flags: int):
                name, name_buffer = _nt_unicode(leaf)
                object_attributes = OBJECT_ATTRIBUTES(
                    Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
                    RootDirectory=parent,
                    ObjectName=ctypes.pointer(name),
                    Attributes=object_attributes_flags,
                    SecurityDescriptor=None,
                    SecurityQualityOfService=None,
                )
                io_status = IO_STATUS_BLOCK()
                handle = wintypes.HANDLE()
                status = ntdll.NtCreateFile(
                    ctypes.byref(handle),
                    FILE_LIST_DIRECTORY | FILE_TRAVERSE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                    ctypes.byref(object_attributes),
                    ctypes.byref(io_status),
                    None,
                    FILE_ATTRIBUTE_NORMAL,
                    FILE_SHARE_READ | FILE_SHARE_WRITE,
                    FILE_OPEN,
                    FILE_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
                    None,
                    0,
                )
                _ = name_buffer
                return status & 0xFFFFFFFF, handle

            # Traverse every existing prefix relative to its pinned parent.
            # Each child handle omits FILE_SHARE_DELETE and rejects reparses.
            parent = parent_handle
            prefix_statuses = []
            for component in list(root.parts[1:]) + ["anchor"]:
                status, child = open_relative_directory(
                    parent, component, OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE
                )
                prefix_statuses.append({
                    "component": component,
                    "status": "0x{:08X}".format(status),
                })
                self.assertEqual(status, 0, json.dumps(prefix_statuses))
                handles.append(child)
                parent = child
            evidence["trusted_prefix_open_statuses"] = prefix_statuses

            ready.write_text("PARENT_CHAIN_PINNED", encoding="ascii")
            deadline = time.monotonic() + 15
            while not done.exists():
                if actor.poll() is not None:
                    out, err = actor.communicate(timeout=2)
                    raise AssertionError(
                        "HPR02_OBJ_DONT_REPARSE_ACTOR_EXITED: "
                        + json.dumps({"stdout": out, "stderr": err})
                    )
                if time.monotonic() > deadline:
                    raise AssertionError("HPR02_OBJ_DONT_REPARSE_ACTOR_TIMEOUT")
                time.sleep(0.005)

            actor_out, actor_err = actor.communicate(timeout=12)
            self.assertEqual(actor.returncode, 0, actor_out + actor_err)
            actor_evidence = json.loads(done.read_text(encoding="utf-8"))
            evidence["actor"] = actor_evidence
            self.assertEqual(actor_evidence["status"], "JUNCTION_INSTALLED")
            self.assertTrue(actor_evidence["junction_resolves_to_external"])
            self.assertEqual(
                actor_evidence["original_identity"],
                actor_evidence["parked_identity"],
                "The actor's parked directory identity must match the original child.",
            )

            # The parent handle is pinned, but the child entry was still
            # replaceable before its own handle was acquired. OBJ_DONT_REPARSE
            # must fail rather than follow the newly installed junction.
            status, rejected = open_relative_directory(
                parent, "tenant", OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE
            )
            evidence["relative_junction_open_status"] = "0x{:08X}".format(status)
            self.assertEqual(
                status, 0xC000050B,
                "NtCreateFile followed or accepted the racing junction instead of rejecting it: "
                + evidence["relative_junction_open_status"],
            )
            if rejected:
                kernel32.CloseHandle(rejected)

            evidence["external_lock_exists"] = (external / ".foq6.runtime.lock").exists()
            evidence["sentinel_bytes_unchanged"] = sentinel.read_bytes() == sentinel_bytes
            evidence["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            self.assertFalse(evidence["external_lock_exists"])
            self.assertTrue(evidence["sentinel_bytes_unchanged"])
            self.assertEqual(evidence["sentinel_sha256_after"], sentinel_hash)
            evidence["result"] = "PASS_OBJ_DONT_REPARSE_BLOCKS_RACING_JUNCTION"
            (root / "HPR02_OBJ_DONT_REPARSE_RACE_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_OBJ_DONT_REPARSE_RACE_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            if actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            if lock_handle:
                kernel32.CloseHandle(lock_handle)
            for handle in reversed(handles):
                kernel32.CloseHandle(handle)
            if succeeded:
                if tenant.exists():
                    os.rmdir(tenant)
                shutil.rmtree(root)
            else:
                try:
                    (root / "HPR02_OBJ_DONT_REPARSE_RACE_EVIDENCE.json").write_text(
                        json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                    )
                except OSError:
                    pass
                print("HPR02_OBJ_DONT_REPARSE_RACE_EVIDENCE_PRESERVED={}".format(root), file=sys.stderr)


_ORDINARY_REPLACEMENT_ACTOR = r"""
import json
import os
import sys
import time
from pathlib import Path

root = Path(sys.argv[1])
tenant = root / "anchor" / "tenant"
parked = root / "anchor" / "tenant.parked"
ready = root / "ordinary-replacement-ready.signal"
done = root / "ordinary-replacement.done"
deadline = time.monotonic() + 12
while not ready.exists():
    if time.monotonic() > deadline:
        raise RuntimeError("HPR02_ORDINARY_REPLACEMENT_ACTOR_TIMEOUT")
    time.sleep(0.005)

original_identity = [os.stat(tenant).st_dev, os.stat(tenant).st_ino]
os.replace(tenant, parked)
tenant.mkdir()
replacement_identity = [os.stat(tenant).st_dev, os.stat(tenant).st_ino]
done.write_text(
    json.dumps({
        "status": "ORDINARY_DIRECTORY_REPLACED",
        "original_identity": original_identity,
        "parked_identity": [os.stat(parked).st_dev, os.stat(parked).st_ino],
        "replacement_identity": replacement_identity,
    }, sort_keys=True),
    encoding="utf-8",
)
"""


class HPR02OrdinaryReplacementBoundaryTests(unittest.TestCase):
    def test_obj_dont_reparse_does_not_reject_ordinary_child_directory_replacement(self):
        if os.name != "nt":
            self.skipTest("Windows ordinary replacement boundary test requires Windows")

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-anchored-ordinary-replacement-"))
        anchor = root / "anchor"
        tenant = anchor / "tenant"
        data = tenant / "data"
        external = root / "external-target"
        data.mkdir(parents=True)
        external.mkdir()
        sentinel = external / "sentinel.bin"
        sentinel_bytes = b"HPR02_ORDINARY_REPLACEMENT_SENTINEL\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()

        ready = root / "ordinary-replacement-ready.signal"
        done = root / "ordinary-replacement.done"
        actor = subprocess.Popen(
            [sys.executable, "-c", _ORDINARY_REPLACEMENT_ACTOR, str(root)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        handles = []
        replacement_handle = None
        succeeded = False
        evidence = {
            "test": "OBJ_DONT_REPARSE limitation: ordinary directory substitution",
            "root": str(root),
            "sentinel_sha256_before": sentinel_hash,
        }

        try:
            ntdll = ctypes.WinDLL("ntdll")
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL
            kernel32.GetFileInformationByHandleEx.argtypes = [
                wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
            ]
            kernel32.GetFileInformationByHandleEx.restype = wintypes.BOOL

            class FILE_ATTRIBUTE_TAG_INFO(ctypes.Structure):
                _fields_ = [
                    ("FileAttributes", wintypes.DWORD),
                    ("ReparseTag", wintypes.DWORD),
                ]

            parent = _nt_open_directory(ntdll, Path(root.anchor))
            handles.append(parent)

            def open_relative_directory(parent_handle, leaf: str):
                name, name_buffer = _nt_unicode(leaf)
                attributes = OBJECT_ATTRIBUTES(
                    Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
                    RootDirectory=parent_handle,
                    ObjectName=ctypes.pointer(name),
                    Attributes=OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
                    SecurityDescriptor=None,
                    SecurityQualityOfService=None,
                )
                io_status = IO_STATUS_BLOCK()
                handle = wintypes.HANDLE()
                status = ntdll.NtCreateFile(
                    ctypes.byref(handle),
                    FILE_LIST_DIRECTORY | FILE_TRAVERSE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                    ctypes.byref(attributes),
                    ctypes.byref(io_status),
                    None,
                    FILE_ATTRIBUTE_NORMAL,
                    FILE_SHARE_READ | FILE_SHARE_WRITE,
                    FILE_OPEN,
                    FILE_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
                    None,
                    0,
                )
                _ = name_buffer
                return status & 0xFFFFFFFF, handle

            for component in list(root.parts[1:]) + ["anchor"]:
                status, child = open_relative_directory(parent, component)
                self.assertEqual(status, 0, "Failed to pin trusted parent component: " + component)
                handles.append(child)
                parent = child

            ready.write_text("PARENT_PINNED", encoding="ascii")
            deadline = time.monotonic() + 15
            while not done.exists():
                if actor.poll() is not None:
                    out, err = actor.communicate(timeout=2)
                    raise AssertionError(
                        "HPR02_ORDINARY_REPLACEMENT_ACTOR_EXITED: "
                        + json.dumps({"stdout": out, "stderr": err})
                    )
                if time.monotonic() > deadline:
                    raise AssertionError("HPR02_ORDINARY_REPLACEMENT_ACTOR_TIMEOUT")
                time.sleep(0.005)

            actor_out, actor_err = actor.communicate(timeout=12)
            self.assertEqual(actor.returncode, 0, actor_out + actor_err)
            actor_evidence = json.loads(done.read_text(encoding="utf-8"))
            evidence["actor"] = actor_evidence
            self.assertEqual(actor_evidence["status"], "ORDINARY_DIRECTORY_REPLACED")
            self.assertEqual(actor_evidence["original_identity"], actor_evidence["parked_identity"])
            self.assertNotEqual(
                actor_evidence["original_identity"],
                actor_evidence["replacement_identity"],
                "The actor did not substitute a distinct ordinary directory.",
            )

            # This success is intentional: OBJ_DONT_REPARSE rejects reparse
            # points, not a normal directory created at the same child name.
            status, replacement_handle = open_relative_directory(parent, "tenant")
            evidence["replacement_open_status"] = "0x{:08X}".format(status)
            self.assertEqual(status, 0, evidence["replacement_open_status"])
            tag_info = FILE_ATTRIBUTE_TAG_INFO()
            if not kernel32.GetFileInformationByHandleEx(
                replacement_handle, 9, ctypes.byref(tag_info), ctypes.sizeof(tag_info)
            ):
                raise ctypes.WinError(ctypes.get_last_error())
            evidence["replacement_file_attributes"] = int(tag_info.FileAttributes)
            evidence["replacement_is_reparse_point"] = bool(
                tag_info.FileAttributes & 0x00000400
            )
            self.assertFalse(evidence["replacement_is_reparse_point"])
            evidence["external_lock_exists"] = (external / ".foq6.runtime.lock").exists()
            evidence["sentinel_bytes_unchanged"] = sentinel.read_bytes() == sentinel_bytes
            evidence["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            self.assertFalse(evidence["external_lock_exists"])
            self.assertTrue(evidence["sentinel_bytes_unchanged"])
            self.assertEqual(evidence["sentinel_sha256_after"], sentinel_hash)
            evidence["result"] = "PASS_EXPECTED_OBJ_DONT_REPARSE_NORMAL_DIRECTORY_LIMITATION"
            (root / "HPR02_ORDINARY_REPLACEMENT_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_ORDINARY_REPLACEMENT_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            if actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            if replacement_handle:
                kernel32.CloseHandle(replacement_handle)
            for handle in reversed(handles):
                kernel32.CloseHandle(handle)
            if succeeded:
                shutil.rmtree(root)
            else:
                try:
                    (root / "HPR02_ORDINARY_REPLACEMENT_EVIDENCE.json").write_text(
                        json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                    )
                except OSError:
                    pass
                print("HPR02_ORDINARY_REPLACEMENT_EVIDENCE_PRESERVED={}".format(root), file=sys.stderr)


class HPR02PinnedDirectoryReparseMutationTests(unittest.TestCase):
    def test_write_sharing_allows_reparse_mutation_but_relative_handle_does_not_escape(self):
        if os.name != "nt":
            self.skipTest("Windows reparse mutation probe requires Windows")
        import struct

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-anchored-reparse-mutation-"))
        victim = root / "victim"
        external = root / "external-target"
        victim.mkdir()
        external.mkdir()
        sentinel = external / "sentinel.bin"
        sentinel_bytes = b"HPR02_PINNED_REPARSE_MUTATION_SENTINEL\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()

        root_handle = None
        pinned_handle = None
        write_handle = None
        external_handle = None
        relative_handle = None
        relative_lock_handle = None
        succeeded = False
        evidence = {
            "test": "Pinned directory reparse mutation through a second write-capable handle",
            "root": str(root),
            "sentinel_sha256_before": sentinel_hash,
        }

        try:
            ntdll = ctypes.WinDLL("ntdll")
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.CreateFileW.argtypes = [
                wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD,
                wintypes.HANDLE,
            ]
            kernel32.CreateFileW.restype = wintypes.HANDLE
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL
            kernel32.DeviceIoControl.argtypes = [
                wintypes.HANDLE, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD,
                ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD),
                ctypes.c_void_p,
            ]
            kernel32.DeviceIoControl.restype = wintypes.BOOL
            kernel32.GetFileInformationByHandleEx.argtypes = [
                wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
            ]
            kernel32.GetFileInformationByHandleEx.restype = wintypes.BOOL

            class FILE_ATTRIBUTE_TAG_INFO(ctypes.Structure):
                _fields_ = [
                    ("FileAttributes", wintypes.DWORD),
                    ("ReparseTag", wintypes.DWORD),
                ]

            class FILE_ID_128(ctypes.Structure):
                _fields_ = [("Identifier", ctypes.c_ubyte * 16)]

            class FILE_ID_INFO(ctypes.Structure):
                _fields_ = [
                    ("VolumeSerialNumber", ctypes.c_ulonglong),
                    ("FileId", FILE_ID_128),
                ]

            root_handle = _nt_open_directory(ntdll, root)

            # Open the empty victim directory relative to its trusted parent,
            # retaining the handle while allowing FILE_SHARE_WRITE but not
            # FILE_SHARE_DELETE.
            leaf, leaf_buffer = _nt_unicode("victim")
            attrs = OBJECT_ATTRIBUTES(
                Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
                RootDirectory=root_handle,
                ObjectName=ctypes.pointer(leaf),
                Attributes=OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
                SecurityDescriptor=None,
                SecurityQualityOfService=None,
            )
            io_status = IO_STATUS_BLOCK()
            pinned_handle = wintypes.HANDLE()
            status = ntdll.NtCreateFile(
                ctypes.byref(pinned_handle),
                FILE_LIST_DIRECTORY | FILE_ADD_FILE | FILE_TRAVERSE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                ctypes.byref(attrs),
                ctypes.byref(io_status),
                None,
                FILE_ATTRIBUTE_NORMAL,
                FILE_SHARE_READ | FILE_SHARE_WRITE,
                FILE_OPEN,
                FILE_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
                None,
                0,
            )
            evidence["pinned_directory_open_status"] = "0x{:08X}".format(status & 0xFFFFFFFF)
            self.assertEqual(status, 0, evidence["pinned_directory_open_status"])
            _ = leaf_buffer

            # A second handle requests write access. This should be compatible
            # because the pinned directory explicitly shares write access.
            write_handle = kernel32.CreateFileW(
                str(victim),
                GENERIC_WRITE,
                FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
                None,
                OPEN_EXISTING,
                FILE_FLAG_BACKUP_SEMANTICS,
                None,
            )
            if write_handle == INVALID_HANDLE_VALUE:
                raise ctypes.WinError(ctypes.get_last_error())
            evidence["second_write_handle_opened"] = True

            substitute = ("\\??\\" + str(external)).encode("utf-16-le")
            printable = str(external).encode("utf-16-le")
            path_buffer = substitute + b"\x00\x00" + printable + b"\x00\x00"
            reparse_data_length = 8 + len(path_buffer)
            reparse_header = struct.pack(
                "<IHHHHHH",
                0xA0000003,  # IO_REPARSE_TAG_MOUNT_POINT
                reparse_data_length,
                0,
                0,
                len(substitute),
                len(substitute) + 2,
                len(printable),
            )
            reparse_buffer = ctypes.create_string_buffer(reparse_header + path_buffer)
            bytes_returned = wintypes.DWORD()
            set_reparse_ok = kernel32.DeviceIoControl(
                write_handle,
                0x000900A4,  # FSCTL_SET_REPARSE_POINT
                reparse_buffer,
                len(reparse_header) + len(path_buffer),
                None,
                0,
                ctypes.byref(bytes_returned),
                None,
            )
            evidence["fsctl_set_reparse_point_succeeded"] = bool(set_reparse_ok)
            evidence["fsctl_set_reparse_point_winerror"] = (
                0 if set_reparse_ok else ctypes.get_last_error()
            )
            if not set_reparse_ok:
                raise ctypes.WinError(ctypes.get_last_error())

            self.assertTrue(os.path.samefile(victim, external))
            tag_info = FILE_ATTRIBUTE_TAG_INFO()
            if not kernel32.GetFileInformationByHandleEx(
                pinned_handle, 9, ctypes.byref(tag_info), ctypes.sizeof(tag_info)
            ):
                raise ctypes.WinError(ctypes.get_last_error())
            evidence["pinned_handle_file_attributes_after_mutation"] = int(tag_info.FileAttributes)
            evidence["pinned_handle_reparse_tag_after_mutation"] = int(tag_info.ReparseTag)
            evidence["pinned_handle_now_reports_reparse_point"] = bool(
                tag_info.FileAttributes & 0x00000400
            )
            self.assertTrue(evidence["pinned_handle_now_reports_reparse_point"])
            self.assertEqual(tag_info.ReparseTag, 0xA0000003)

            # Try to open the external sentinel relative to the already-pinned
            # directory object. Success would indicate the RootDirectory-based
            # open escaped through the mutated reparse metadata.
            child_name, child_buffer = _nt_unicode("sentinel.bin")
            child_attrs = OBJECT_ATTRIBUTES(
                Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
                RootDirectory=pinned_handle,
                ObjectName=ctypes.pointer(child_name),
                Attributes=OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
                SecurityDescriptor=None,
                SecurityQualityOfService=None,
            )
            child_io = IO_STATUS_BLOCK()
            relative_handle = wintypes.HANDLE()
            relative_status = ntdll.NtCreateFile(
                ctypes.byref(relative_handle),
                GENERIC_READ | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                ctypes.byref(child_attrs),
                ctypes.byref(child_io),
                None,
                FILE_ATTRIBUTE_NORMAL,
                FILE_SHARE_ALL,
                FILE_OPEN,
                FILE_NON_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
                None,
                0,
            )
            evidence["relative_external_sentinel_open_status"] = (
                "0x{:08X}".format(relative_status & 0xFFFFFFFF)
            )
            _ = child_buffer
            self.assertEqual(
                relative_status & 0xFFFFFFFF,
                0xC0000280,  # STATUS_REPARSE_POINT_NOT_RESOLVED
                "Relative open through a mutated pinned directory did not fail with the expected reparse status.",
            )

            # The production lock leaf must also be created relative to the
            # pinned handle and fail closed if an actor wins before it exists.
            lock_name, lock_name_buffer = _nt_unicode(".foq6.runtime.lock")
            lock_attrs = OBJECT_ATTRIBUTES(
                Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
                RootDirectory=pinned_handle,
                ObjectName=ctypes.pointer(lock_name),
                Attributes=OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
                SecurityDescriptor=None,
                SecurityQualityOfService=None,
            )
            lock_io = IO_STATUS_BLOCK()
            relative_lock_handle = wintypes.HANDLE()
            lock_status = ntdll.NtCreateFile(
                ctypes.byref(relative_lock_handle),
                GENERIC_READ | GENERIC_WRITE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                ctypes.byref(lock_attrs),
                ctypes.byref(lock_io),
                None,
                FILE_ATTRIBUTE_NORMAL,
                FILE_SHARE_READ | FILE_SHARE_WRITE,
                FILE_OPEN_IF,
                FILE_NON_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
                None,
                0,
            )
            evidence["relative_lock_create_status"] = "0x{:08X}".format(
                lock_status & 0xFFFFFFFF
            )
            _ = lock_name_buffer
            self.assertEqual(
                lock_status & 0xFFFFFFFF,
                0xC0000280,
                "Lock creation through a mutated pinned data handle did not fail closed.",
            )
            evidence["external_lock_exists"] = (external / ".foq6.runtime.lock").exists()
            self.assertFalse(evidence["external_lock_exists"])

            if relative_status == 0:
                external_handle = kernel32.CreateFileW(
                    str(sentinel),
                    GENERIC_READ | FILE_READ_ATTRIBUTES,
                    FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
                    None,
                    OPEN_EXISTING,
                    0,
                    None,
                )
                if external_handle == INVALID_HANDLE_VALUE:
                    raise ctypes.WinError(ctypes.get_last_error())
                opened_id = FILE_ID_INFO()
                external_id = FILE_ID_INFO()
                if not kernel32.GetFileInformationByHandleEx(
                    relative_handle, 18, ctypes.byref(opened_id), ctypes.sizeof(opened_id)
                ):
                    raise ctypes.WinError(ctypes.get_last_error())
                if not kernel32.GetFileInformationByHandleEx(
                    external_handle, 18, ctypes.byref(external_id), ctypes.sizeof(external_id)
                ):
                    raise ctypes.WinError(ctypes.get_last_error())
                evidence["relative_open_matches_external_sentinel"] = (
                    opened_id.VolumeSerialNumber == external_id.VolumeSerialNumber
                    and bytes(opened_id.FileId.Identifier) == bytes(external_id.FileId.Identifier)
                )
                self.assertFalse(
                    evidence["relative_open_matches_external_sentinel"],
                    "Relative RootDirectory open escaped to the external target.",
                )
            else:
                evidence["relative_open_matches_external_sentinel"] = False

            evidence["sentinel_bytes_unchanged"] = sentinel.read_bytes() == sentinel_bytes
            evidence["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            self.assertTrue(evidence["sentinel_bytes_unchanged"])
            self.assertEqual(evidence["sentinel_sha256_after"], sentinel_hash)
            evidence["result"] = "PASS_PINNED_HANDLE_REPARSE_MUTATION_BOUNDARY"
            (root / "HPR02_REPARSE_MUTATION_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_REPARSE_MUTATION_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            if relative_lock_handle:
                kernel32.CloseHandle(relative_lock_handle)
            if relative_handle:
                kernel32.CloseHandle(relative_handle)
            if external_handle:
                kernel32.CloseHandle(external_handle)
            if write_handle:
                kernel32.CloseHandle(write_handle)
            if pinned_handle:
                kernel32.CloseHandle(pinned_handle)
            if root_handle:
                kernel32.CloseHandle(root_handle)
            if succeeded:
                if victim.exists():
                    os.rmdir(victim)
                shutil.rmtree(root)
            else:
                try:
                    (root / "HPR02_REPARSE_MUTATION_EVIDENCE.json").write_text(
                        json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                    )
                except OSError:
                    pass
                print("HPR02_REPARSE_MUTATION_EVIDENCE_PRESERVED={}".format(root), file=sys.stderr)


class HPR02NoWriteShareCompatibilityTests(unittest.TestCase):
    def test_no_share_write_blocks_reparse_writer_and_checks_child_create_compatibility(self):
        if os.name != "nt":
            self.skipTest("Windows no-share-write compatibility probe requires Windows")
        import msvcrt
        import sqlite3

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-anchored-no-share-write-"))
        victim = root / "victim"
        external = root / "external-target"
        victim.mkdir()
        external.mkdir()
        sentinel = external / "sentinel.bin"
        sentinel_bytes = b"HPR02_NO_SHARE_WRITE_SENTINEL\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()

        root_handle = None
        pinned_handle = None
        writer_handle = None
        relative_child_handle = None
        succeeded = False
        evidence = {
            "test": "No FILE_SHARE_WRITE blocks reparse writer and measures child create compatibility",
            "root": str(root),
        }

        try:
            ntdll = ctypes.WinDLL("ntdll")
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.CreateFileW.argtypes = [
                wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD,
                wintypes.HANDLE,
            ]
            kernel32.CreateFileW.restype = wintypes.HANDLE
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL

            root_handle = _nt_open_directory(ntdll, root)
            leaf, leaf_buffer = _nt_unicode("victim")
            attrs = OBJECT_ATTRIBUTES(
                Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
                RootDirectory=root_handle,
                ObjectName=ctypes.pointer(leaf),
                Attributes=OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
                SecurityDescriptor=None,
                SecurityQualityOfService=None,
            )
            io_status = IO_STATUS_BLOCK()
            pinned_handle = wintypes.HANDLE()
            status = ntdll.NtCreateFile(
                ctypes.byref(pinned_handle),
                FILE_LIST_DIRECTORY | FILE_ADD_FILE | FILE_TRAVERSE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                ctypes.byref(attrs),
                ctypes.byref(io_status),
                None,
                FILE_ATTRIBUTE_NORMAL,
                FILE_SHARE_READ,
                FILE_OPEN,
                FILE_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
                None,
                0,
            )
            evidence["pinned_directory_open_status"] = "0x{:08X}".format(status & 0xFFFFFFFF)
            self.assertEqual(status, 0, evidence["pinned_directory_open_status"])
            _ = leaf_buffer

            writer_handle = kernel32.CreateFileW(
                str(victim),
                GENERIC_WRITE,
                FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
                None,
                OPEN_EXISTING,
                FILE_FLAG_BACKUP_SEMANTICS,
                None,
            )
            evidence["second_write_handle_opened"] = writer_handle != INVALID_HANDLE_VALUE
            evidence["second_write_handle_winerror"] = (
                0 if writer_handle != INVALID_HANDLE_VALUE else ctypes.get_last_error()
            )
            if writer_handle != INVALID_HANDLE_VALUE:
                kernel32.CloseHandle(writer_handle)
                writer_handle = None
            self.assertFalse(evidence["second_write_handle_opened"])
            self.assertEqual(evidence["second_write_handle_winerror"], 32)

            # Measure whether ordinary path-based child creation is still
            # compatible with a directory handle that does not share write.
            path_child = victim / "path-based-child.txt"
            try:
                with path_child.open("xb") as stream:
                    stream.write(b"path-based-child")
                evidence["path_based_child_create"] = "PASS"
            except OSError as exc:
                evidence["path_based_child_create"] = "FAIL"
                evidence["path_based_child_create_winerror"] = getattr(exc, "winerror", None)
                evidence["path_based_child_create_errno"] = getattr(exc, "errno", None)

            # Exercise the actual SQLite path-based create/write/reopen flow
            # while the parent directory handle denies write/delete sharing.
            database_path = victim / "runtime-probe.sqlite3"
            with sqlite3.connect(str(database_path)) as connection:
                journal_mode = connection.execute("PRAGMA journal_mode=WAL").fetchone()[0]
                connection.execute("CREATE TABLE probe (value TEXT NOT NULL)")
                connection.execute("INSERT INTO probe(value) VALUES (?)", ("handle-pinned",))
                connection.commit()
                row_count = connection.execute("SELECT COUNT(*) FROM probe").fetchone()[0]
            connection.close()
            with sqlite3.connect(str(database_path)) as verify_connection:
                verified_value = verify_connection.execute(
                    "SELECT value FROM probe"
                ).fetchone()[0]
            verify_connection.close()
            evidence["sqlite_journal_mode"] = journal_mode
            evidence["sqlite_row_count"] = row_count
            evidence["sqlite_reopen_value"] = verified_value
            self.assertEqual(journal_mode.lower(), "wal")
            self.assertEqual(row_count, 1)
            self.assertEqual(verified_value, "handle-pinned")

            # Match the Windows lock-file behavior: create/open the lock leaf
            # by path and acquire the one-byte msvcrt range lock while the
            # parent directory handle omits FILE_SHARE_WRITE and DELETE.
            lock_path = victim / ".foq6.runtime.lock"
            with lock_path.open("a+b", buffering=0) as lock_file:
                lock_file.seek(0, os.SEEK_END)
                if lock_file.tell() == 0:
                    lock_file.write(b"\x00")
                    lock_file.flush()
                lock_file.seek(0)
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
                evidence["path_based_byte_range_lock"] = "PASS"
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)

            # Handle-relative child creation should use the retained directory
            # handle and its FILE_ADD_FILE access, without reopening the parent.
            relative_name, relative_buffer = _nt_unicode("relative-child.txt")
            relative_attrs = OBJECT_ATTRIBUTES(
                Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
                RootDirectory=pinned_handle,
                ObjectName=ctypes.pointer(relative_name),
                Attributes=OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
                SecurityDescriptor=None,
                SecurityQualityOfService=None,
            )
            relative_io = IO_STATUS_BLOCK()
            relative_child_handle = wintypes.HANDLE()
            relative_status = ntdll.NtCreateFile(
                ctypes.byref(relative_child_handle),
                GENERIC_WRITE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                ctypes.byref(relative_attrs),
                ctypes.byref(relative_io),
                None,
                FILE_ATTRIBUTE_NORMAL,
                FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
                2,  # FILE_CREATE
                FILE_NON_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
                None,
                0,
            )
            evidence["relative_child_create_status"] = "0x{:08X}".format(
                relative_status & 0xFFFFFFFF
            )
            _ = relative_buffer
            self.assertEqual(relative_status, 0, evidence["relative_child_create_status"])
            self.assertTrue((victim / "relative-child.txt").exists())
            self.assertEqual(sentinel.read_bytes(), sentinel_bytes)
            evidence["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            self.assertEqual(evidence["sentinel_sha256_after"], sentinel_hash)
            evidence["result"] = "PASS_NO_SHARE_WRITE_BLOCKS_WRITER"
            (root / "HPR02_NO_SHARE_WRITE_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_NO_SHARE_WRITE_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            if relative_child_handle:
                kernel32.CloseHandle(relative_child_handle)
            if writer_handle:
                kernel32.CloseHandle(writer_handle)
            if pinned_handle:
                kernel32.CloseHandle(pinned_handle)
            if root_handle:
                kernel32.CloseHandle(root_handle)
            if succeeded:
                shutil.rmtree(root)
            else:
                try:
                    (root / "HPR02_NO_SHARE_WRITE_EVIDENCE.json").write_text(
                        json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                    )
                except OSError:
                    pass
                print("HPR02_NO_SHARE_WRITE_EVIDENCE_PRESERVED={}".format(root), file=sys.stderr)


_NO_WRITE_SHARE_CHILD_ACTOR = r"""
import json
import os
import sys
import time
from pathlib import Path

root = Path(sys.argv[1])
tenant = root / "anchor" / "tenant"
parked = root / "anchor" / "tenant.parked"
ready = root / "no-write-share-child-ready.signal"
done = root / "no-write-share-child.done"
deadline = time.monotonic() + 12
while not ready.exists():
    if time.monotonic() > deadline:
        raise RuntimeError("HPR02_NO_WRITE_SHARE_CHILD_ACTOR_TIMEOUT")
    time.sleep(0.005)

original_identity = [os.stat(tenant).st_dev, os.stat(tenant).st_ino]
try:
    os.replace(tenant, parked)
except OSError as exc:
    payload = {
        "status": "RENAME_BLOCKED",
        "winerror": getattr(exc, "winerror", None),
        "errno": getattr(exc, "errno", None),
        "message": str(exc),
        "original_identity": original_identity,
        "current_identity": [os.stat(tenant).st_dev, os.stat(tenant).st_ino],
    }
else:
    tenant.mkdir()
    payload = {
        "status": "ORDINARY_DIRECTORY_REPLACED",
        "original_identity": original_identity,
        "parked_identity": [os.stat(parked).st_dev, os.stat(parked).st_ino],
        "replacement_identity": [os.stat(tenant).st_dev, os.stat(tenant).st_ino],
    }
done.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
"""


class HPR02NoWriteShareChildReplacementTests(unittest.TestCase):
    def test_parent_handle_without_write_share_blocks_child_directory_replacement(self):
        if os.name != "nt":
            self.skipTest("Windows no-share-write child replacement test requires Windows")
        import msvcrt

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-anchored-no-write-child-race-"))
        anchor = root / "anchor"
        tenant = anchor / "tenant"
        data = tenant / "data"
        external = root / "external-target"
        data.mkdir(parents=True)
        external.mkdir()
        sentinel = external / "sentinel.bin"
        sentinel_bytes = b"HPR02_NO_WRITE_CHILD_RACE_SENTINEL\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()
        original_tenant_identity = (os.stat(tenant).st_dev, os.stat(tenant).st_ino)

        ready = root / "no-write-share-child-ready.signal"
        done = root / "no-write-share-child.done"
        actor = subprocess.Popen(
            [sys.executable, "-c", _NO_WRITE_SHARE_CHILD_ACTOR, str(root)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        handles = []
        succeeded = False
        evidence = {
            "test": "Parent directory FILE_SHARE_READ only blocks child replacement",
            "root": str(root),
            "original_tenant_identity": list(original_tenant_identity),
        }

        try:
            ntdll = ctypes.WinDLL("ntdll")
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL

            parent = _nt_open_directory(ntdll, root)
            handles.append(parent)

            def open_relative_directory(parent_handle, leaf: str, share_access: int):
                name, name_buffer = _nt_unicode(leaf)
                attrs = OBJECT_ATTRIBUTES(
                    Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
                    RootDirectory=parent_handle,
                    ObjectName=ctypes.pointer(name),
                    Attributes=OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
                    SecurityDescriptor=None,
                    SecurityQualityOfService=None,
                )
                io_status = IO_STATUS_BLOCK()
                handle = wintypes.HANDLE()
                status = ntdll.NtCreateFile(
                    ctypes.byref(handle),
                    FILE_LIST_DIRECTORY | FILE_ADD_FILE | FILE_TRAVERSE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                    ctypes.byref(attrs),
                    ctypes.byref(io_status),
                    None,
                    FILE_ATTRIBUTE_NORMAL,
                    share_access,
                    FILE_OPEN,
                    FILE_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
                    None,
                    0,
                )
                _ = name_buffer
                return status & 0xFFFFFFFF, handle

            # Pin the parent but deliberately do not share write or delete.
            anchor_status, anchor_handle = open_relative_directory(parent, "anchor", FILE_SHARE_READ)
            evidence["anchor_open_status"] = "0x{:08X}".format(anchor_status)
            self.assertEqual(anchor_status, 0, evidence["anchor_open_status"])
            handles.append(anchor_handle)

            ready.write_text("ANCHOR_PINNED_READ_SHARE_ONLY", encoding="ascii")
            deadline = time.monotonic() + 15
            while not done.exists():
                if actor.poll() is not None:
                    out, err = actor.communicate(timeout=2)
                    raise AssertionError(
                        "HPR02_NO_WRITE_SHARE_CHILD_ACTOR_EXITED: "
                        + json.dumps({"stdout": out, "stderr": err})
                    )
                if time.monotonic() > deadline:
                    raise AssertionError("HPR02_NO_WRITE_SHARE_CHILD_ACTOR_TIMEOUT")
                time.sleep(0.005)

            actor_out, actor_err = actor.communicate(timeout=12)
            self.assertEqual(actor.returncode, 0, actor_out + actor_err)
            actor_evidence = json.loads(done.read_text(encoding="utf-8"))
            evidence["actor"] = actor_evidence
            self.assertEqual(actor_evidence["status"], "RENAME_BLOCKED")
            self.assertEqual(actor_evidence.get("winerror"), 32)
            self.assertEqual(
                actor_evidence["original_identity"],
                actor_evidence["current_identity"],
            )
            self.assertEqual(
                (os.stat(tenant).st_dev, os.stat(tenant).st_ino),
                original_tenant_identity,
            )

            tenant_status, tenant_handle = open_relative_directory(
                anchor_handle, "tenant", FILE_SHARE_READ
            )
            evidence["tenant_open_status"] = "0x{:08X}".format(tenant_status)
            self.assertEqual(tenant_status, 0, evidence["tenant_open_status"])
            handles.append(tenant_handle)

            data_status, data_handle = open_relative_directory(
                tenant_handle, "data", FILE_SHARE_READ
            )
            evidence["data_open_status"] = "0x{:08X}".format(data_status)
            self.assertEqual(data_status, 0, evidence["data_open_status"])
            handles.append(data_handle)

            # The normal lock-file path open and byte-range lock must still
            # work with every directory handle denying write/delete sharing.
            lock_path = data / ".foq6.runtime.lock"
            with lock_path.open("a+b", buffering=0) as lock_file:
                lock_file.seek(0, os.SEEK_END)
                if lock_file.tell() == 0:
                    lock_file.write(b"\x00")
                    lock_file.flush()
                lock_file.seek(0)
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
                evidence["runtime_style_lock"] = "PASS"
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)

            evidence["external_lock_exists"] = (external / ".foq6.runtime.lock").exists()
            evidence["sentinel_bytes_unchanged"] = sentinel.read_bytes() == sentinel_bytes
            evidence["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            self.assertFalse(evidence["external_lock_exists"])
            self.assertTrue(evidence["sentinel_bytes_unchanged"])
            self.assertEqual(evidence["sentinel_sha256_after"], sentinel_hash)
            evidence["result"] = "PASS_NO_WRITE_SHARE_BLOCKS_CHILD_RENAME"
            (root / "HPR02_NO_WRITE_CHILD_RACE_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_NO_WRITE_CHILD_RACE_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            if actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            for handle in reversed(handles):
                kernel32.CloseHandle(handle)
            if succeeded:
                shutil.rmtree(root)
            else:
                try:
                    (root / "HPR02_NO_WRITE_CHILD_RACE_EVIDENCE.json").write_text(
                        json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                    )
                except OSError:
                    pass
                print("HPR02_NO_WRITE_CHILD_RACE_EVIDENCE_PRESERVED={}".format(root), file=sys.stderr)


_BOUNDARY_RENAME_ACTOR = r"""
import json
import os
import sys
import time
from pathlib import Path

child = Path(sys.argv[1])
parked = Path(sys.argv[2])
control = Path(sys.argv[3])
ready = control / "try-rename.signal"
done = control / "rename-result.json"
deadline = time.monotonic() + 12
while not ready.exists():
    if time.monotonic() > deadline:
        raise RuntimeError("HPR02_BOUNDARY_ACTOR_TIMEOUT")
    time.sleep(0.005)
try:
    os.replace(child, parked)
except OSError as exc:
    payload = {
        "status": "RENAME_BLOCKED",
        "winerror": getattr(exc, "winerror", None),
        "errno": getattr(exc, "errno", None),
    }
else:
    payload = {"status": "RENAMED"}
done.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
"""


class HPR02IntegratedVolumeRootChainTests(unittest.TestCase):
    def test_volume_root_to_data_relative_chain_uses_read_only_ancestors_and_write_shared_data(self):
        if os.name != "nt":
            self.skipTest("Windows integrated volume-root handle chain requires Windows")
        import msvcrt
        import sqlite3
        if str(Path(__file__).resolve().parents[1]) not in sys.path:
            sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from foq6.process_lock import RuntimeProcessLock
        from foq6.updater_journal_store import (
            inspect_journal_recovery,
            write_journal_atomic,
        )
        from foq6.storage import SQLiteObservationStore

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-anchored-integrated-chain-"))
        anchor = root / "anchor"
        tenant = anchor / "tenant"
        data = tenant / "data"
        external = root / "external-target"
        data.mkdir(parents=True)
        external.mkdir()
        sentinel = external / "sentinel.bin"
        sentinel_bytes = b"HPR02_INTEGRATED_CHAIN_SENTINEL\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()
        original_ids = {
            "anchor": (os.stat(anchor).st_dev, os.stat(anchor).st_ino),
            "tenant": (os.stat(tenant).st_dev, os.stat(tenant).st_ino),
            "data": (os.stat(data).st_dev, os.stat(data).st_ino),
        }

        ready = root / "ancestor-ready.signal"
        done = root / "ancestor-actor.done"
        boundary_control_root = root / ".boundary-controls"
        boundary_control_root.mkdir()
        components = list(root.parts[1:]) + ["anchor", "tenant", "data"]
        boundary_components = {root.name, "anchor", "tenant", "data"}
        for boundary_index, boundary_component in enumerate(components):
            if boundary_component in boundary_components:
                (boundary_control_root / ("step-{}".format(boundary_index))).mkdir()
        actor = subprocess.Popen(
            [sys.executable, "-c", _ANCESTOR_ACTOR, str(root)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        handles = []
        lock_file_open = False
        succeeded = False
        evidence = {
            "test": "Volume-root and ancestors read-share-only; data leaf write-shared",
            "root": str(root),
            "sentinel_sha256_before": sentinel_hash,
        }

        try:
            ntdll = ctypes.WinDLL("ntdll")
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL
            kernel32.GetFileInformationByHandleEx.argtypes = [
                wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
            ]
            kernel32.GetFileInformationByHandleEx.restype = wintypes.BOOL

            class FILE_ATTRIBUTE_TAG_INFO(ctypes.Structure):
                _fields_ = [
                    ("FileAttributes", wintypes.DWORD),
                    ("ReparseTag", wintypes.DWORD),
                ]

            class FILE_ID_128(ctypes.Structure):
                _fields_ = [("Identifier", ctypes.c_ubyte * 16)]

            class FILE_ID_INFO(ctypes.Structure):
                _fields_ = [
                    ("VolumeSerialNumber", ctypes.c_ulonglong),
                    ("FileId", FILE_ID_128),
                ]

            def file_identity(handle):
                info = FILE_ID_INFO()
                if not kernel32.GetFileInformationByHandleEx(
                    handle, 18, ctypes.byref(info), ctypes.sizeof(info)
                ):
                    raise ctypes.WinError(ctypes.get_last_error())
                return (
                    int(info.VolumeSerialNumber),
                    bytes(info.FileId.Identifier).hex(),
                )

            # Capture a baseline identity from independently opened handles
            # to the controlled fixture objects. The traversal result below
            # must match these exact volume+128-bit file IDs.
            expected_handle_ids = {}
            for label, fixture_path in (
                ("anchor", anchor), ("tenant", tenant), ("data", data)
            ):
                baseline = kernel32.CreateFileW(
                    str(fixture_path), 0x0080,
                    FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
                    None, OPEN_EXISTING, FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT,
                    None,
                )
                if baseline == INVALID_HANDLE_VALUE:
                    raise ctypes.WinError(ctypes.get_last_error())
                try:
                    expected_handle_ids[label] = file_identity(baseline)
                finally:
                    kernel32.CloseHandle(baseline)

            # Start at the volume root (the explicit trust anchor), then
            # traverse every remaining path component relative to its parent.
            parent = _nt_open_directory(
                ntdll,
                Path(root.anchor),
                share_access=FILE_SHARE_READ,
                desired_access=FILE_LIST_DIRECTORY | FILE_TRAVERSE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
            )
            handles.append(parent)
            volume_root_identity = file_identity(parent)
            volume_root_path = str(Path(root.anchor))
            volume_name_buffer = ctypes.create_unicode_buffer(1024)
            volume_serial = wintypes.DWORD()
            max_component_length = wintypes.DWORD()
            filesystem_flags = wintypes.DWORD()
            filesystem_name_buffer = ctypes.create_unicode_buffer(256)
            kernel32.GetVolumeNameForVolumeMountPointW.argtypes = [
                wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD,
            ]
            kernel32.GetVolumeNameForVolumeMountPointW.restype = wintypes.BOOL
            kernel32.GetVolumeInformationW.argtypes = [
                wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD,
                ctypes.POINTER(wintypes.DWORD), ctypes.POINTER(wintypes.DWORD),
                ctypes.POINTER(wintypes.DWORD), wintypes.LPWSTR, wintypes.DWORD,
            ]
            kernel32.GetVolumeInformationW.restype = wintypes.BOOL
            if not kernel32.GetVolumeNameForVolumeMountPointW(
                volume_root_path, volume_name_buffer, len(volume_name_buffer)
            ):
                raise ctypes.WinError(ctypes.get_last_error())
            if not kernel32.GetVolumeInformationW(
                volume_root_path, None, 0, ctypes.byref(volume_serial),
                ctypes.byref(max_component_length), ctypes.byref(filesystem_flags),
                filesystem_name_buffer, len(filesystem_name_buffer),
            ):
                raise ctypes.WinError(ctypes.get_last_error())
            volume_provenance = {
                "mount_root": volume_root_path,
                "volume_guid_path": volume_name_buffer.value,
                "volume_serial_from_handle": volume_root_identity[0],
                "volume_serial_from_win32": int(volume_serial.value),
                "filesystem": filesystem_name_buffer.value,
                "max_component_length": int(max_component_length.value),
                "filesystem_flags": int(filesystem_flags.value),
            }
            # FILE_ID_INFO.VolumeSerialNumber is 64-bit; Win32
            # GetVolumeInformationW exposes the legacy 32-bit serial.
            # Compare the low 32 bits while preserving both raw values in
            # the evidence record above.
            self.assertEqual(
                volume_root_identity[0] & 0xFFFFFFFF, int(volume_serial.value),
                "Low 32 bits of FILE_ID_INFO volume serial do not match Win32 volume metadata",
            )
            opened_components = []
            boundary_results = []
            current_path = Path(root.anchor)

            for index, component in enumerate(components):
                child_path = current_path / component
                if component in boundary_components:
                    control = boundary_control_root / ("step-{}".format(index))
                    parked_path = child_path.with_name(child_path.name + ".parked")
                    boundary_actor = subprocess.Popen(
                        [
                            sys.executable, "-c", _BOUNDARY_RENAME_ACTOR,
                            str(child_path), str(parked_path), str(control),
                        ],
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        text=True,
                    )
                    (control / "try-rename.signal").write_text("TRY", encoding="ascii")
                    boundary_done = control / "rename-result.json"
                    boundary_deadline = time.monotonic() + 15
                    while not boundary_done.exists():
                        if boundary_actor.poll() is not None:
                            out, err = boundary_actor.communicate(timeout=2)
                            raise AssertionError(
                                "HPR02_BOUNDARY_ACTOR_EXITED: " + out + err
                            )
                        if time.monotonic() > boundary_deadline:
                            raise AssertionError(
                                "HPR02_BOUNDARY_ACTOR_TIMEOUT: " + str(child_path)
                            )
                        time.sleep(0.005)
                    boundary_out, boundary_err = boundary_actor.communicate(timeout=12)
                    self.assertEqual(
                        boundary_actor.returncode, 0, boundary_out + boundary_err
                    )
                    boundary_result = json.loads(
                        boundary_done.read_text(encoding="utf-8")
                    )
                    boundary_result["component"] = component
                    boundary_results.append(boundary_result)
                    self.assertEqual(
                        boundary_result["status"], "RENAME_BLOCKED",
                        json.dumps(boundary_result),
                    )
                    self.assertEqual(boundary_result.get("winerror"), 32)

                name, name_buffer = _nt_unicode(component)
                attrs = OBJECT_ATTRIBUTES(
                    Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
                    RootDirectory=parent,
                    ObjectName=ctypes.pointer(name),
                    Attributes=OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
                    SecurityDescriptor=None,
                    SecurityQualityOfService=None,
                )
                io_status = IO_STATUS_BLOCK()
                child = wintypes.HANDLE()
                status = ntdll.NtCreateFile(
                    ctypes.byref(child),
                    FILE_LIST_DIRECTORY | FILE_ADD_FILE | FILE_TRAVERSE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                    ctypes.byref(attrs),
                    ctypes.byref(io_status),
                    None,
                    FILE_ATTRIBUTE_NORMAL,
                    (FILE_SHARE_READ | FILE_SHARE_WRITE) if component == "data" else FILE_SHARE_READ,
                    FILE_OPEN,
                    FILE_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
                    None,
                    0,
                )
                evidence_status = "0x{:08X}".format(status & 0xFFFFFFFF)
                self.assertEqual(
                    status, 0,
                    "Failed to open relative component {}: {}".format(component, evidence_status),
                )
                tag_info = FILE_ATTRIBUTE_TAG_INFO()
                if not kernel32.GetFileInformationByHandleEx(
                    child, 9, ctypes.byref(tag_info), ctypes.sizeof(tag_info)
                ):
                    kernel32.CloseHandle(child)
                    raise ctypes.WinError(ctypes.get_last_error())
                component_info = {
                    "index": index,
                    "component": component,
                    "open_status": evidence_status,
                    "file_attributes": int(tag_info.FileAttributes),
                    "reparse_tag": int(tag_info.ReparseTag),
                    "share_access": (
                        "FILE_SHARE_READ|FILE_SHARE_WRITE"
                        if component == "data" else "FILE_SHARE_READ"
                    ),
                }
                component_identity = file_identity(child)
                component_info["handle_identity"] = list(component_identity)
                self.assertEqual(
                    component_identity[0], volume_root_identity[0],
                    "Component {} crossed volume boundary: {}".format(
                        component, json.dumps(component_info, sort_keys=True)
                    ),
                )
                opened_components.append(component_info)
                if component in expected_handle_ids:
                    self.assertEqual(
                        file_identity(child), expected_handle_ids[component],
                        "Handle identity mismatch for {}: {}".format(
                            component, json.dumps(component_info, sort_keys=True)
                        ),
                    )
                self.assertFalse(
                    tag_info.FileAttributes & 0x00000400,
                    "Unexpected reparse component: " + json.dumps(component_info),
                )
                handles.append(child)
                parent = child
                current_path = child_path
                _ = name_buffer

            evidence["volume_root_identity"] = list(volume_root_identity)
            evidence["volume_provenance"] = volume_provenance
            evidence["expected_handle_ids"] = {
                key: list(value) for key, value in expected_handle_ids.items()
            }
            evidence["boundary_rename_results"] = boundary_results
            evidence["opened_components"] = opened_components
            evidence["pinned_component_count"] = len(opened_components)
            ready.write_text("FULL_CHAIN_PINNED", encoding="ascii")

            deadline = time.monotonic() + 15
            while not done.exists():
                if actor.poll() is not None:
                    out, err = actor.communicate(timeout=2)
                    raise AssertionError(
                        "HPR02_INTEGRATED_CHAIN_ACTOR_EXITED: "
                        + json.dumps({"stdout": out, "stderr": err})
                    )
                if time.monotonic() > deadline:
                    raise AssertionError("HPR02_INTEGRATED_CHAIN_ACTOR_TIMEOUT")
                time.sleep(0.005)

            actor_out, actor_err = actor.communicate(timeout=12)
            self.assertEqual(actor.returncode, 0, actor_out + actor_err)
            actor_results = json.loads(done.read_text(encoding="utf-8"))
            evidence["actor_results"] = actor_results
            for item in actor_results:
                self.assertEqual(item["status"], "RENAME_BLOCKED", json.dumps(item))
                self.assertEqual(item.get("winerror"), 32, json.dumps(item))

            current_ids = {
                "anchor": (os.stat(anchor).st_dev, os.stat(anchor).st_ino),
                "tenant": (os.stat(tenant).st_dev, os.stat(tenant).st_ino),
                "data": (os.stat(data).st_dev, os.stat(data).st_ino),
            }
            evidence["original_ids"] = {k: list(v) for k, v in original_ids.items()}
            evidence["current_ids"] = {k: list(v) for k, v in current_ids.items()}
            self.assertEqual(current_ids, original_ids)

            # Open/create the persistent lock leaf relative to the retained
            # data-directory handle. No pathname-based lock acquisition or
            # fallback is permitted in this integrated prototype.
            lock_name, lock_name_buffer = _nt_unicode(".foq6.runtime.lock")
            lock_attrs = OBJECT_ATTRIBUTES(
                Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
                RootDirectory=parent,
                ObjectName=ctypes.pointer(lock_name),
                Attributes=OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
                SecurityDescriptor=None,
                SecurityQualityOfService=None,
            )
            lock_io = IO_STATUS_BLOCK()
            lock_handle = wintypes.HANDLE()
            lock_status = ntdll.NtCreateFile(
                ctypes.byref(lock_handle),
                GENERIC_READ | GENERIC_WRITE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                ctypes.byref(lock_attrs),
                ctypes.byref(lock_io),
                None,
                FILE_ATTRIBUTE_NORMAL,
                FILE_SHARE_READ | FILE_SHARE_WRITE,
                FILE_OPEN_IF,
                FILE_NON_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
                None,
                0,
            )
            evidence["relative_lock_open_status"] = "0x{:08X}".format(lock_status & 0xFFFFFFFF)
            self.assertEqual(lock_status, 0, evidence["relative_lock_open_status"])
            _ = lock_name_buffer

            class FILE_ID_INFO_INTEGRATED(ctypes.Structure):
                _fields_ = [
                    ("VolumeSerialNumber", ctypes.c_ulonglong),
                    ("FileId", ctypes.c_ubyte * 16),
                ]

            def integrated_lock_identity(native_handle):
                identity = FILE_ID_INFO_INTEGRATED()
                if not kernel32.GetFileInformationByHandleEx(
                    native_handle, 18, ctypes.byref(identity), ctypes.sizeof(identity)
                ):
                    raise ctypes.WinError(ctypes.get_last_error())
                return (
                    int(identity.VolumeSerialNumber),
                    bytes(identity.FileId).hex().upper(),
                )

            lock_identity_before = integrated_lock_identity(lock_handle)
            lock_fd = msvcrt.open_osfhandle(
                lock_handle.value, os.O_RDWR | os.O_BINARY
            )
            lock_handle = None
            lock_file = os.fdopen(lock_fd, "r+b", buffering=0)
            lock_fd = None
            lock_acquired = False
            lease = None
            try:
                lock_file.seek(0, os.SEEK_END)
                if lock_file.tell() == 0:
                    lock_file.write(b"\x00")
                    lock_file.flush()
                lock_file.seek(0)
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
                lock_acquired = True
                lease = RuntimeProcessLock(data)
                lease._file = lock_file

                # PID metadata is written and re-identified through the same
                # native file handle that owns the byte-range lock.
                lock_file.seek(1)
                lock_file.truncate()
                pid_record = f"pid={os.getpid()}\n".encode("ascii")
                lock_file.write(pid_record)
                lock_file.flush()
                os.fsync(lock_file.fileno())
                lock_identity_after = integrated_lock_identity(
                    msvcrt.get_osfhandle(lock_file.fileno())
                )
                evidence["runtime_style_byte_range_lock"] = "PASS"
                evidence["pid_metadata_same_handle"] = lock_identity_after == lock_identity_before
                evidence["lock_identity_before_metadata"] = list(lock_identity_before)
                evidence["lock_identity_after_metadata"] = list(lock_identity_after)
                self.assertEqual(lock_identity_after, lock_identity_before)
                lock_file.seek(0)
                evidence["pid_metadata_bytes_match"] = lock_file.read() == b"\x00" + pid_record
                self.assertTrue(evidence["pid_metadata_bytes_match"])

                # Exercise the updater journal contract with this exact lease.
                # Only RuntimeProcessLock.acquire() is bypassed: the candidate
                # native handle-relative acquisition was performed above.
                journal_path = data / "windows-updater-journal.json"
                initial_journal = {
                    "schema_version": "0.1",
                    "transaction_id": "tx-integrated-volume-root-001",
                    "state": "LEASED",
                    "source_version": "1.0.0",
                    "target_version": "1.1.0",
                    "previous_active_path": r"C:\\FOQ-6\\versions\\1.0.0",
                    "candidate_active_path": r"C:\\FOQ-6\\versions\\1.1.0",
                    "created_at": "2026-12-19T02:00:00Z",
                    "updated_at": "2026-12-19T02:00:00Z",
                    "sequence": 0,
                }
                first_journal = write_journal_atomic(
                    journal_path, initial_journal,
                    data_directory=data, lifecycle_lease=lease,
                )
                second_journal = write_journal_atomic(
                    journal_path,
                    {
                        **initial_journal,
                        "state": "PREFLIGHT_OK",
                        "sequence": 1,
                        "updated_at": "2026-12-19T02:01:00Z",
                    },
                    data_directory=data, lifecycle_lease=lease,
                )
                journal_inspection = inspect_journal_recovery(
                    journal_path, data_directory=data, lifecycle_lease=lease,
                )
                evidence["updater_journal_initial_state"] = first_journal["state"]
                evidence["updater_journal_next_state"] = second_journal["state"]
                evidence["updater_journal_inspection"] = journal_inspection["status"]
                self.assertEqual(first_journal["state"], "LEASED")
                self.assertEqual(second_journal["state"], "PREFLIGHT_OK")
                self.assertEqual(journal_inspection["status"], "READY")

                observation_store = SQLiteObservationStore(data / "observations.sqlite3")
                backup_result = observation_store.backup(data / "observations-backup.sqlite3")
                evidence["sqlite_backup_integrity"] = backup_result["integrity"]
                self.assertEqual(backup_result["integrity"], "ok")
                self.assertTrue((data / "observations-backup.sqlite3").exists())

                # Retain an independent SQLite WAL/reopen check under the
                # same root-to-data share policy and active lifecycle lease.
                database_path = data / "integrated-probe.sqlite3"
                connection = sqlite3.connect(str(database_path))
                try:
                    journal_mode = connection.execute("PRAGMA journal_mode=WAL").fetchone()[0]
                    connection.execute("CREATE TABLE probe (value TEXT NOT NULL)")
                    connection.execute("INSERT INTO probe(value) VALUES (?)", ("integrated-chain",))
                    connection.commit()
                    row_count = connection.execute("SELECT COUNT(*) FROM probe").fetchone()[0]
                finally:
                    connection.close()
                verify_connection = sqlite3.connect(str(database_path))
                try:
                    verified_value = verify_connection.execute(
                        "SELECT value FROM probe"
                    ).fetchone()[0]
                finally:
                    verify_connection.close()

                evidence["sqlite_journal_mode"] = journal_mode
                evidence["sqlite_row_count"] = row_count
                evidence["sqlite_reopen_value"] = verified_value
                self.assertEqual(journal_mode.lower(), "wal")
                self.assertEqual(row_count, 1)
                self.assertEqual(verified_value, "integrated-chain")
            finally:
                if lease is not None and lease.acquired:
                    lease.release()
                else:
                    if lock_acquired:
                        try:
                            lock_file.seek(0)
                            msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
                        except OSError:
                            pass
                    lock_file.close()
            evidence["external_lock_exists"] = (external / ".foq6.runtime.lock").exists()
            evidence["sentinel_bytes_unchanged"] = sentinel.read_bytes() == sentinel_bytes
            evidence["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            self.assertFalse(evidence["external_lock_exists"])
            self.assertTrue(evidence["sentinel_bytes_unchanged"])
            self.assertEqual(evidence["sentinel_sha256_after"], sentinel_hash)
            evidence["result"] = "PASS_INTEGRATED_VOLUME_ROOT_TO_DATA_READ_SHARE_CHAIN"
            (root / "HPR02_INTEGRATED_CHAIN_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_INTEGRATED_CHAIN_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            if actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            for handle in reversed(handles):
                kernel32.CloseHandle(handle)
            if succeeded:
                shutil.rmtree(root)
            else:
                try:
                    (root / "HPR02_INTEGRATED_CHAIN_EVIDENCE.json").write_text(
                        json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                    )
                except OSError:
                    pass
                print("HPR02_INTEGRATED_CHAIN_EVIDENCE_PRESERVED={}".format(root), file=sys.stderr)


class HPR02AtomicPublishShareModeTests(unittest.TestCase):
    def test_atomic_replace_and_hardlink_publish_under_read_only_vs_write_shared_leaf(self):
        if os.name != "nt":
            self.skipTest("Windows atomic publish share-mode probe requires Windows")

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-anchored-atomic-publish-"))
        data = root / "data"
        data.mkdir()
        root_handle = None
        data_handle = None
        succeeded = False
        evidence = {"test": "Atomic journal/backup publication under directory share modes", "root": str(root)}

        try:
            ntdll = ctypes.WinDLL("ntdll")
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL
            root_handle = _nt_open_directory(ntdll, root)

            def open_data_directory(share_access: int):
                name, name_buffer = _nt_unicode("data")
                attrs = OBJECT_ATTRIBUTES(
                    Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
                    RootDirectory=root_handle,
                    ObjectName=ctypes.pointer(name),
                    Attributes=OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
                    SecurityDescriptor=None,
                    SecurityQualityOfService=None,
                )
                io_status = IO_STATUS_BLOCK()
                handle = wintypes.HANDLE()
                status = ntdll.NtCreateFile(
                    ctypes.byref(handle),
                    FILE_LIST_DIRECTORY | FILE_ADD_FILE | FILE_TRAVERSE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                    ctypes.byref(attrs),
                    ctypes.byref(io_status),
                    None,
                    FILE_ATTRIBUTE_NORMAL,
                    share_access,
                    FILE_OPEN,
                    FILE_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
                    None,
                    0,
                )
                _ = name_buffer
                return status & 0xFFFFFFFF, handle

            def exercise_publication(label: str):
                result = {}
                target = data / (label + "-journal.json")
                pending_fd, pending_name = tempfile.mkstemp(
                    prefix="." + label + ".", suffix=".pending", dir=data
                )
                pending = Path(pending_name)
                with os.fdopen(pending_fd, "wb") as stream:
                    stream.write(b'{"generation":1}')
                    stream.flush()
                    os.fsync(stream.fileno())
                target.write_bytes(b'{"generation":0}')
                try:
                    os.replace(pending, target)
                    result["os_replace"] = "PASS"
                except OSError as exc:
                    result["os_replace"] = "BLOCKED"
                    result["os_replace_winerror"] = getattr(exc, "winerror", None)
                    result["os_replace_errno"] = getattr(exc, "errno", None)

                link_source = data / (label + "-backup.tmp")
                link_target = data / (label + "-backup.db")
                link_source.write_bytes(b"backup-generation")
                try:
                    os.link(link_source, link_target)
                    result["os_link"] = "PASS"
                except OSError as exc:
                    result["os_link"] = "BLOCKED"
                    result["os_link_winerror"] = getattr(exc, "winerror", None)
                    result["os_link_errno"] = getattr(exc, "errno", None)
                try:
                    link_source.unlink()
                    result["temp_unlink"] = "PASS"
                except OSError as exc:
                    result["temp_unlink"] = "BLOCKED"
                    result["temp_unlink_winerror"] = getattr(exc, "winerror", None)
                    result["temp_unlink_errno"] = getattr(exc, "errno", None)
                result["target_bytes"] = target.read_bytes().decode("ascii", errors="replace")
                result["backup_bytes"] = (
                    link_target.read_bytes().decode("ascii", errors="replace")
                    if link_target.exists() else None
                )
                return result

            # First: strict FILE_SHARE_READ-only directory pin.
            status, data_handle = open_data_directory(FILE_SHARE_READ)
            evidence["read_only_open_status"] = "0x{:08X}".format(status)
            self.assertEqual(status, 0, evidence["read_only_open_status"])
            evidence["read_only_share"] = exercise_publication("readonly")
            kernel32.CloseHandle(data_handle)
            data_handle = None

            # Second: permit write sharing but continue to deny delete sharing.
            status, data_handle = open_data_directory(FILE_SHARE_READ | FILE_SHARE_WRITE)
            evidence["write_shared_open_status"] = "0x{:08X}".format(status)
            self.assertEqual(status, 0, evidence["write_shared_open_status"])
            evidence["write_shared"] = exercise_publication("writeshare")

            evidence["result"] = "PASS_ATOMIC_PUBLISH_SHARE_MODE_CHARACTERIZATION"
            (root / "HPR02_ATOMIC_PUBLISH_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_ATOMIC_PUBLISH_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            if data_handle:
                kernel32.CloseHandle(data_handle)
            if root_handle:
                kernel32.CloseHandle(root_handle)
            if succeeded:
                shutil.rmtree(root)
            else:
                try:
                    (root / "HPR02_ATOMIC_PUBLISH_EVIDENCE.json").write_text(
                        json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                    )
                except OSError:
                    pass
                print("HPR02_ATOMIC_PUBLISH_EVIDENCE_PRESERVED={}".format(root), file=sys.stderr)


class HPR02LeafWriteSharePersistentLockTests(unittest.TestCase):
    def test_read_only_ancestors_write_shared_leaf_persistent_lock_preserves_atomic_publish(self):
        if os.name != "nt":
            self.skipTest("Windows leaf write-share/persistent-lock test requires Windows")
        import msvcrt
        import sqlite3
        import struct
        if str(Path(__file__).resolve().parents[1]) not in sys.path:
            sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from foq6.process_lock import RuntimeProcessLock
        from foq6.updater_journal_store import (
            inspect_journal_recovery,
            write_journal_atomic,
        )
        from foq6.storage import SQLiteObservationStore

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-anchored-leaf-write-share-"))
        anchor = root / "anchor"
        tenant = anchor / "tenant"
        data = tenant / "data"
        external = root / "external-target"
        data.mkdir(parents=True)
        external.mkdir()
        sentinel = external / "sentinel.bin"
        sentinel_bytes = b"HPR02_LEAF_WRITE_SHARE_SENTINEL\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()

        ready = root / "ancestor-ready.signal"
        done = root / "ancestor-actor.done"
        actor = subprocess.Popen(
            [sys.executable, "-c", _ANCESTOR_ACTOR, str(root)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        handles = []
        write_handle = None
        lock_fd = None
        succeeded = False
        evidence = {
            "test": "Read-only ancestors, write-shared data leaf, persistent no-delete lock handle",
            "root": str(root),
            "sentinel_sha256_before": sentinel_hash,
        }

        try:
            ntdll = ctypes.WinDLL("ntdll")
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.CreateFileW.argtypes = [
                wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD,
                wintypes.HANDLE,
            ]
            kernel32.CreateFileW.restype = wintypes.HANDLE
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL
            kernel32.DeviceIoControl.argtypes = [
                wintypes.HANDLE, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD,
                ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD),
                ctypes.c_void_p,
            ]
            kernel32.DeviceIoControl.restype = wintypes.BOOL
            kernel32.GetFileInformationByHandleEx.argtypes = [
                wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
            ]
            kernel32.GetFileInformationByHandleEx.restype = wintypes.BOOL

            class FILE_ATTRIBUTE_TAG_INFO(ctypes.Structure):
                _fields_ = [
                    ("FileAttributes", wintypes.DWORD),
                    ("ReparseTag", wintypes.DWORD),
                ]

            # The volume root is the trusted anchor. Every mutable ancestor
            # is pinned with FILE_SHARE_READ only; the data leaf retains write
            # sharing for same-directory atomic journal/backup operations.
            parent = _nt_open_directory(ntdll, Path(root.anchor))
            handles.append(parent)

            def open_relative_directory(parent_handle, leaf: str, share_access: int):
                name, name_buffer = _nt_unicode(leaf)
                attrs = OBJECT_ATTRIBUTES(
                    Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
                    RootDirectory=parent_handle,
                    ObjectName=ctypes.pointer(name),
                    Attributes=OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
                    SecurityDescriptor=None,
                    SecurityQualityOfService=None,
                )
                io_status = IO_STATUS_BLOCK()
                handle = wintypes.HANDLE()
                status = ntdll.NtCreateFile(
                    ctypes.byref(handle),
                    FILE_LIST_DIRECTORY | FILE_ADD_FILE | FILE_TRAVERSE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                    ctypes.byref(attrs),
                    ctypes.byref(io_status),
                    None,
                    FILE_ATTRIBUTE_NORMAL,
                    share_access,
                    FILE_OPEN,
                    FILE_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
                    None,
                    0,
                )
                _ = name_buffer
                return status & 0xFFFFFFFF, handle

            components = list(root.parts[1:]) + ["anchor", "tenant"]
            for component in components:
                status, child = open_relative_directory(parent, component, FILE_SHARE_READ)
                self.assertEqual(
                    status, 0,
                    "Failed to pin read-only ancestor {}: 0x{:08X}".format(component, status),
                )
                handles.append(child)
                parent = child

            data_status, data_handle = open_relative_directory(
                parent, "data", FILE_SHARE_READ | FILE_SHARE_WRITE
            )
            evidence["data_leaf_open_status"] = "0x{:08X}".format(data_status)
            self.assertEqual(data_status, 0, evidence["data_leaf_open_status"])
            handles.append(data_handle)

            # Open/create the persistent lock file relative to the pinned data
            # handle. It denies delete sharing and keeps the data directory
            # non-empty for the entire protected lifetime.
            lock_name, lock_name_buffer = _nt_unicode(".foq6.runtime.lock")
            lock_attrs = OBJECT_ATTRIBUTES(
                Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
                RootDirectory=data_handle,
                ObjectName=ctypes.pointer(lock_name),
                Attributes=OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
                SecurityDescriptor=None,
                SecurityQualityOfService=None,
            )
            lock_io = IO_STATUS_BLOCK()
            lock_handle = wintypes.HANDLE()
            lock_status = ntdll.NtCreateFile(
                ctypes.byref(lock_handle),
                GENERIC_READ | GENERIC_WRITE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                ctypes.byref(lock_attrs),
                ctypes.byref(lock_io),
                None,
                FILE_ATTRIBUTE_NORMAL,
                FILE_SHARE_READ | FILE_SHARE_WRITE,
                FILE_OPEN_IF,
                FILE_NON_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
                None,
                0,
            )
            evidence["relative_lock_open_status"] = "0x{:08X}".format(lock_status & 0xFFFFFFFF)
            self.assertEqual(lock_status, 0, evidence["relative_lock_open_status"])
            _ = lock_name_buffer

            class FILE_STANDARD_INFO(ctypes.Structure):
                _fields_ = [
                    ("AllocationSize", ctypes.c_longlong),
                    ("EndOfFile", ctypes.c_longlong),
                    ("NumberOfLinks", wintypes.DWORD),
                    ("DeletePending", wintypes.BOOLEAN),
                    ("Directory", wintypes.BOOLEAN),
                ]

            standard_info = FILE_STANDARD_INFO()
            if not kernel32.GetFileInformationByHandleEx(
                lock_handle, 1, ctypes.byref(standard_info), ctypes.sizeof(standard_info)
            ):
                raise ctypes.WinError(ctypes.get_last_error())
            evidence["lock_file_number_of_links"] = int(standard_info.NumberOfLinks)
            evidence["lock_file_delete_pending"] = bool(standard_info.DeletePending)
            evidence["lock_file_is_directory"] = bool(standard_info.Directory)
            self.assertEqual(evidence["lock_file_number_of_links"], 1)
            self.assertFalse(evidence["lock_file_delete_pending"])
            self.assertFalse(evidence["lock_file_is_directory"])

            lock_tag_info = FILE_ATTRIBUTE_TAG_INFO()
            if not kernel32.GetFileInformationByHandleEx(
                lock_handle, 9, ctypes.byref(lock_tag_info), ctypes.sizeof(lock_tag_info)
            ):
                raise ctypes.WinError(ctypes.get_last_error())
            evidence["lock_file_is_reparse_point"] = bool(
                lock_tag_info.FileAttributes & 0x00000400
            )
            self.assertFalse(evidence["lock_file_is_reparse_point"])

            class FILE_ID_INFO(ctypes.Structure):
                _fields_ = [
                    ("VolumeSerialNumber", ctypes.c_ulonglong),
                    ("FileId", ctypes.c_ubyte * 16),
                ]

            def lock_handle_identity(native_handle):
                identity = FILE_ID_INFO()
                if not kernel32.GetFileInformationByHandleEx(
                    native_handle, 18, ctypes.byref(identity), ctypes.sizeof(identity)
                ):
                    raise ctypes.WinError(ctypes.get_last_error())
                return (
                    int(identity.VolumeSerialNumber),
                    bytes(identity.FileId).hex().upper(),
                )

            lock_identity_before_metadata = lock_handle_identity(lock_handle)

            lock_fd = msvcrt.open_osfhandle(
                lock_handle.value, os.O_RDWR | os.O_BINARY
            )
            lock_handle = None  # ownership transferred to the CRT descriptor
            lock_file = os.fdopen(lock_fd, "r+b", buffering=0)
            lock_fd = None

            try:
                lock_file.seek(0, os.SEEK_END)
                if lock_file.tell() == 0:
                    lock_file.write(b"\x00")
                    lock_file.flush()
                lock_file.seek(0)
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
                evidence["runtime_byte_range_lock"] = "PASS"

                # Qualify diagnostic metadata under this exact restrictive
                # ancestor/data/leaf share policy, without changing handles.
                lock_file.seek(1)
                lock_file.truncate()
                pid_record = f"pid={os.getpid()}\n".encode("ascii")
                lock_file.write(pid_record)
                lock_file.flush()
                os.fsync(lock_file.fileno())
                lock_identity_after_metadata = lock_handle_identity(
                    msvcrt.get_osfhandle(lock_file.fileno())
                )
                evidence["lock_identity_before_metadata"] = [
                    lock_identity_before_metadata[0], lock_identity_before_metadata[1]
                ]
                evidence["lock_identity_after_metadata"] = [
                    lock_identity_after_metadata[0], lock_identity_after_metadata[1]
                ]
                evidence["pid_metadata_same_handle"] = (
                    lock_identity_after_metadata == lock_identity_before_metadata
                )
                self.assertEqual(
                    lock_identity_after_metadata, lock_identity_before_metadata,
                    "Lock leaf identity changed during same-handle PID metadata write",
                )
                lock_file.seek(0)
                evidence["pid_metadata_bytes_match"] = (
                    lock_file.read() == b"\x00" + pid_record
                )
                self.assertTrue(evidence["pid_metadata_bytes_match"])
                lock_file.seek(0)

                # Reuse the actual RuntimeProcessLock lease contract with the
                # already-open, handle-relative lock file. This deliberately
                # bypasses only acquire(); the native handle and byte lock
                # above are the candidate acquisition path under test.
                lease = RuntimeProcessLock(data)
                lease._file = lock_file

                journal_path = data / "windows-updater-journal.json"
                initial_journal = {
                    "schema_version": "0.1",
                    "transaction_id": "tx-handle-anchored-001",
                    "state": "LEASED",
                    "source_version": "1.0.0",
                    "target_version": "1.1.0",
                    "previous_active_path": r"C:\\FOQ-6\\versions\\1.0.0",
                    "candidate_active_path": r"C:\\FOQ-6\\versions\\1.1.0",
                    "created_at": "2026-12-19T02:00:00Z",
                    "updated_at": "2026-12-19T02:00:00Z",
                    "sequence": 0,
                }
                first_journal = write_journal_atomic(
                    journal_path, initial_journal,
                    data_directory=data, lifecycle_lease=lease,
                )
                second_journal = write_journal_atomic(
                    journal_path,
                    {
                        **initial_journal,
                        "state": "PREFLIGHT_OK",
                        "sequence": 1,
                        "updated_at": "2026-12-19T02:01:00Z",
                    },
                    data_directory=data, lifecycle_lease=lease,
                )
                journal_inspection = inspect_journal_recovery(
                    journal_path, data_directory=data, lifecycle_lease=lease,
                )
                evidence["actual_updater_journal_initial_state"] = first_journal["state"]
                evidence["actual_updater_journal_next_state"] = second_journal["state"]
                evidence["actual_updater_journal_inspection"] = journal_inspection["status"]
                self.assertEqual(first_journal["state"], "LEASED")
                self.assertEqual(second_journal["state"], "PREFLIGHT_OK")
                self.assertEqual(journal_inspection["status"], "READY")

                observation_store = SQLiteObservationStore(data / "observations.sqlite3")
                backup_result = observation_store.backup(data / "observations-backup.sqlite3")
                evidence["actual_sqlite_backup_integrity"] = backup_result["integrity"]
                self.assertEqual(backup_result["integrity"], "ok")
                self.assertTrue((data / "observations-backup.sqlite3").exists())

                # Actor tries to rename data, tenant, and anchor while the
                # corresponding parent handles deny write/delete sharing.
                ready.write_text("LEAF_LOCK_OPEN_AND_ANCESTORS_PINNED", encoding="ascii")
                deadline = time.monotonic() + 15
                while not done.exists():
                    if actor.poll() is not None:
                        out, err = actor.communicate(timeout=2)
                        raise AssertionError(
                            "HPR02_LEAF_WRITE_SHARE_ACTOR_EXITED: "
                            + json.dumps({"stdout": out, "stderr": err})
                        )
                    if time.monotonic() > deadline:
                        raise AssertionError("HPR02_LEAF_WRITE_SHARE_ACTOR_TIMEOUT")
                    time.sleep(0.005)
                actor_out, actor_err = actor.communicate(timeout=12)
                self.assertEqual(actor.returncode, 0, actor_out + actor_err)
                actor_results = json.loads(done.read_text(encoding="utf-8"))
                evidence["actor_results"] = actor_results
                for item in actor_results:
                    self.assertEqual(item["status"], "RENAME_BLOCKED", json.dumps(item))
                    self.assertEqual(item.get("winerror"), 32, json.dumps(item))

                # The persistent lock file itself cannot be removed while its
                # handle omits FILE_SHARE_DELETE.
                try:
                    (data / ".foq6.runtime.lock").unlink()
                    evidence["lock_file_delete"] = "UNEXPECTEDLY_SUCCEEDED"
                except OSError as exc:
                    evidence["lock_file_delete"] = "BLOCKED"
                    evidence["lock_file_delete_winerror"] = getattr(exc, "winerror", None)
                self.assertEqual(evidence["lock_file_delete"], "BLOCKED")
                self.assertEqual(evidence["lock_file_delete_winerror"], 32)

                # A write-capable second directory handle is allowed by the
                # data-leaf share mask, but FSCTL_SET_REPARSE_POINT must fail
                # because the persistent lock file keeps the directory non-empty.
                write_handle = kernel32.CreateFileW(
                    str(data),
                    GENERIC_WRITE,
                    FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
                    None,
                    OPEN_EXISTING,
                    FILE_FLAG_BACKUP_SEMANTICS,
                    None,
                )
                if write_handle == INVALID_HANDLE_VALUE:
                    raise ctypes.WinError(ctypes.get_last_error())
                substitute = ("\\??\\" + str(external)).encode("utf-16-le")
                printable = str(external).encode("utf-16-le")
                path_buffer = substitute + b"\x00\x00" + printable + b"\x00\x00"
                reparse_data_length = 8 + len(path_buffer)
                reparse_header = struct.pack(
                    "<IHHHHHH", 0xA0000003, reparse_data_length, 0,
                    0, len(substitute), len(substitute) + 2, len(printable),
                )
                reparse_buffer = ctypes.create_string_buffer(reparse_header + path_buffer)
                bytes_returned = wintypes.DWORD()
                set_ok = kernel32.DeviceIoControl(
                    write_handle, 0x000900A4,
                    reparse_buffer, len(reparse_header) + len(path_buffer),
                    None, 0, ctypes.byref(bytes_returned), None,
                )
                evidence["fsctl_set_reparse_point_succeeded"] = bool(set_ok)
                evidence["fsctl_set_reparse_point_winerror"] = (
                    0 if set_ok else ctypes.get_last_error()
                )
                self.assertFalse(set_ok)
                self.assertEqual(evidence["fsctl_set_reparse_point_winerror"], 145)
                tag_info = FILE_ATTRIBUTE_TAG_INFO()
                if not kernel32.GetFileInformationByHandleEx(
                    data_handle, 9, ctypes.byref(tag_info), ctypes.sizeof(tag_info)
                ):
                    raise ctypes.WinError(ctypes.get_last_error())
                evidence["data_leaf_is_reparse_after_attempt"] = bool(
                    tag_info.FileAttributes & 0x00000400
                )
                self.assertFalse(evidence["data_leaf_is_reparse_after_attempt"])
                kernel32.CloseHandle(write_handle)
                write_handle = None

                # The data leaf permits the current updater's atomic replace
                # and backup hard-link publication while ancestors stay pinned.
                pending_fd, pending_name = tempfile.mkstemp(
                    prefix=".journal.", suffix=".pending", dir=data
                )
                pending = Path(pending_name)
                with os.fdopen(pending_fd, "wb") as stream:
                    stream.write(b'{"generation":1}')
                    stream.flush()
                    os.fsync(stream.fileno())
                journal = data / "journal.json"
                journal.write_bytes(b'{"generation":0}')
                os.replace(pending, journal)
                evidence["journal_atomic_replace"] = "PASS"
                self.assertEqual(journal.read_bytes(), b'{"generation":1}')

                backup_temp = data / "backup.tmp"
                backup_target = data / "backup.db"
                backup_temp.write_bytes(b"backup-generation")
                os.link(backup_temp, backup_target)
                backup_temp.unlink()
                evidence["backup_hardlink_publish"] = "PASS"
                self.assertEqual(backup_target.read_bytes(), b"backup-generation")

                database_path = data / "probe.sqlite3"
                connection = sqlite3.connect(str(database_path))
                try:
                    journal_mode = connection.execute("PRAGMA journal_mode=WAL").fetchone()[0]
                    connection.execute("CREATE TABLE probe (value TEXT NOT NULL)")
                    connection.execute("INSERT INTO probe(value) VALUES (?)", ("leaf-write-share",))
                    connection.commit()
                    row_count = connection.execute("SELECT COUNT(*) FROM probe").fetchone()[0]
                finally:
                    connection.close()
                verify_connection = sqlite3.connect(str(database_path))
                try:
                    verified_value = verify_connection.execute(
                        "SELECT value FROM probe"
                    ).fetchone()[0]
                finally:
                    verify_connection.close()
                evidence["sqlite_journal_mode"] = journal_mode
                evidence["sqlite_row_count"] = row_count
                evidence["sqlite_reopen_value"] = verified_value
                self.assertEqual(journal_mode.lower(), "wal")
                self.assertEqual(row_count, 1)
                self.assertEqual(verified_value, "leaf-write-share")

                evidence["external_lock_exists"] = (external / ".foq6.runtime.lock").exists()
                evidence["sentinel_bytes_unchanged"] = sentinel.read_bytes() == sentinel_bytes
                evidence["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
                self.assertFalse(evidence["external_lock_exists"])
                self.assertTrue(evidence["sentinel_bytes_unchanged"])
                self.assertEqual(evidence["sentinel_sha256_after"], sentinel_hash)
                evidence["result"] = "PASS_LEAF_WRITE_SHARE_PERSISTENT_LOCK"
                (root / "HPR02_LEAF_WRITE_SHARE_EVIDENCE.json").write_text(
                    json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                )
                print("HPR02_LEAF_WRITE_SHARE_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
                succeeded = True
            finally:
                if "lease" in locals() and lease.acquired:
                    lease.release()
                else:
                    try:
                        msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
                    except OSError:
                        pass
                    lock_file.close()
        finally:
            if actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            if write_handle:
                kernel32.CloseHandle(write_handle)
            if lock_fd is not None:
                os.close(lock_fd)
            for handle in reversed(handles):
                kernel32.CloseHandle(handle)
            if succeeded:
                shutil.rmtree(root)
            else:
                try:
                    (root / "HPR02_LEAF_WRITE_SHARE_EVIDENCE.json").write_text(
                        json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                    )
                except OSError:
                    pass
                print("HPR02_LEAF_WRITE_SHARE_EVIDENCE_PRESERVED={}".format(root), file=sys.stderr)


_HARDLINK_AFTER_OPEN_ACTOR = r"""
import json
import os
import sys
import time
from pathlib import Path

root = Path(sys.argv[1])
data = root / "data"
lock = data / ".foq6.runtime.lock"
parked = data / "original-lock.parked"
sentinel = root / "external-sentinel.bin"
ready = root / "hardlink-swap-ready.signal"
done = root / "hardlink-swap.done"
deadline = time.monotonic() + 12
while not ready.exists():
    if time.monotonic() > deadline:
        raise RuntimeError("HPR02_HARDLINK_AFTER_OPEN_ACTOR_TIMEOUT")
    time.sleep(0.005)

try:
    os.replace(lock, parked)
except OSError as exc:
    payload = {
        "status": "RENAME_BLOCKED",
        "winerror": getattr(exc, "winerror", None),
        "errno": getattr(exc, "errno", None),
        "message": str(exc),
    }
else:
    os.link(sentinel, lock)
    payload = {
        "status": "HARDLINK_INSTALLED",
        "lock_is_sentinel": os.path.samefile(lock, sentinel),
    }
done.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
"""


class HPR02HandleAnchoredHardlinkTests(unittest.TestCase):
    def _open_data_and_lock(self, root: Path):
        ntdll = ctypes.WinDLL("ntdll")
        root_handle = _nt_open_directory(ntdll, root)
        name, name_buffer = _nt_unicode("data")
        attrs = OBJECT_ATTRIBUTES(
            Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
            RootDirectory=root_handle,
            ObjectName=ctypes.pointer(name),
            Attributes=OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
            SecurityDescriptor=None,
            SecurityQualityOfService=None,
        )
        io_status = IO_STATUS_BLOCK()
        data_handle = wintypes.HANDLE()
        status = ntdll.NtCreateFile(
            ctypes.byref(data_handle),
            FILE_LIST_DIRECTORY | FILE_ADD_FILE | FILE_TRAVERSE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
            ctypes.byref(attrs),
            ctypes.byref(io_status),
            None,
            FILE_ATTRIBUTE_NORMAL,
            FILE_SHARE_READ | FILE_SHARE_WRITE,
            FILE_OPEN,
            FILE_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
            None,
            0,
        )
        _ = name_buffer
        if status != 0:
            ctypes.WinDLL("kernel32", use_last_error=True).CloseHandle(root_handle)
            raise OSError("NtCreateFile(data) NTSTATUS=0x{:08X}".format(status & 0xFFFFFFFF))
        return ntdll, root_handle, data_handle

    def test_existing_hardlink_leaf_is_detected_by_open_handle_link_count(self):
        if os.name != "nt":
            self.skipTest("Windows hard-link leaf test requires Windows")

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-anchored-hardlink-existing-"))
        data = root / "data"
        external = root / "external-sentinel.bin"
        data.mkdir()
        sentinel_bytes = b"HPR02_EXISTING_HARDLINK_SENTINEL\x00" * 8
        external.write_bytes(sentinel_bytes)
        lock_path = data / ".foq6.runtime.lock"
        os.link(external, lock_path)

        root_handle = data_handle = lock_handle = None
        succeeded = False
        evidence = {"test": "Existing hardlink at lock leaf is rejected by handle link count", "root": str(root)}
        try:
            ntdll, root_handle, data_handle = self._open_data_and_lock(root)
            name, name_buffer = _nt_unicode(".foq6.runtime.lock")
            attrs = OBJECT_ATTRIBUTES(
                Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
                RootDirectory=data_handle,
                ObjectName=ctypes.pointer(name),
                Attributes=OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
                SecurityDescriptor=None,
                SecurityQualityOfService=None,
            )
            io_status = IO_STATUS_BLOCK()
            lock_handle = wintypes.HANDLE()
            status = ntdll.NtCreateFile(
                ctypes.byref(lock_handle),
                GENERIC_READ | GENERIC_WRITE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                ctypes.byref(attrs),
                ctypes.byref(io_status),
                None,
                FILE_ATTRIBUTE_NORMAL,
                FILE_SHARE_READ | FILE_SHARE_WRITE,
                FILE_OPEN_IF,
                FILE_NON_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
                None,
                0,
            )
            evidence["relative_lock_open_status"] = "0x{:08X}".format(status & 0xFFFFFFFF)
            self.assertEqual(status, 0, evidence["relative_lock_open_status"])
            _ = name_buffer

            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.GetFileInformationByHandleEx.argtypes = [
                wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
            ]
            kernel32.GetFileInformationByHandleEx.restype = wintypes.BOOL

            class FILE_STANDARD_INFO(ctypes.Structure):
                _fields_ = [
                    ("AllocationSize", ctypes.c_longlong),
                    ("EndOfFile", ctypes.c_longlong),
                    ("NumberOfLinks", wintypes.DWORD),
                    ("DeletePending", wintypes.BOOLEAN),
                    ("Directory", wintypes.BOOLEAN),
                ]

            standard = FILE_STANDARD_INFO()
            if not kernel32.GetFileInformationByHandleEx(
                lock_handle, 1, ctypes.byref(standard), ctypes.sizeof(standard)
            ):
                raise ctypes.WinError(ctypes.get_last_error())
            evidence["opened_lock_number_of_links"] = int(standard.NumberOfLinks)
            evidence["opened_lock_is_directory"] = bool(standard.Directory)
            evidence["lock_path_is_external_sentinel"] = os.path.samefile(lock_path, external)
            self.assertEqual(evidence["opened_lock_number_of_links"], 2)
            self.assertFalse(evidence["opened_lock_is_directory"])
            self.assertTrue(evidence["lock_path_is_external_sentinel"])
            # The caller must reject before writing PID metadata or lock bytes.
            self.assertEqual(external.read_bytes(), sentinel_bytes)
            evidence["sentinel_bytes_unchanged"] = True
            evidence["result"] = "PASS_EXISTING_HARDLINK_DETECTED"
            (root / "HPR02_HARDLINK_EXISTING_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_HARDLINK_EXISTING_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL
            if lock_handle:
                kernel32.CloseHandle(lock_handle)
            if data_handle:
                kernel32.CloseHandle(data_handle)
            if root_handle:
                kernel32.CloseHandle(root_handle)
            if succeeded:
                shutil.rmtree(root)
            else:
                print("HPR02_HARDLINK_EXISTING_EVIDENCE_PRESERVED={}".format(root), file=sys.stderr)

    def test_open_lock_handle_without_delete_share_blocks_post_open_hardlink_swap(self):
        if os.name != "nt":
            self.skipTest("Windows hard-link leaf race test requires Windows")

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-anchored-hardlink-after-open-"))
        data = root / "data"
        external = root / "external-sentinel.bin"
        data.mkdir()
        sentinel_bytes = b"HPR02_POST_OPEN_HARDLINK_SENTINEL\x00" * 8
        external.write_bytes(sentinel_bytes)
        lock_path = data / ".foq6.runtime.lock"
        ready = root / "hardlink-swap-ready.signal"
        done = root / "hardlink-swap.done"
        actor = subprocess.Popen(
            [sys.executable, "-c", _HARDLINK_AFTER_OPEN_ACTOR, str(root)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        root_handle = data_handle = lock_handle = None
        succeeded = False
        evidence = {"test": "No-delete-share lock handle blocks post-open hardlink replacement", "root": str(root)}
        try:
            ntdll, root_handle, data_handle = self._open_data_and_lock(root)
            name, name_buffer = _nt_unicode(".foq6.runtime.lock")
            attrs = OBJECT_ATTRIBUTES(
                Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
                RootDirectory=data_handle,
                ObjectName=ctypes.pointer(name),
                Attributes=OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
                SecurityDescriptor=None,
                SecurityQualityOfService=None,
            )
            io_status = IO_STATUS_BLOCK()
            lock_handle = wintypes.HANDLE()
            status = ntdll.NtCreateFile(
                ctypes.byref(lock_handle),
                GENERIC_READ | GENERIC_WRITE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                ctypes.byref(attrs),
                ctypes.byref(io_status),
                None,
                FILE_ATTRIBUTE_NORMAL,
                FILE_SHARE_READ | FILE_SHARE_WRITE,
                FILE_OPEN_IF,
                FILE_NON_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
                None,
                0,
            )
            evidence["relative_lock_open_status"] = "0x{:08X}".format(status & 0xFFFFFFFF)
            self.assertEqual(status, 0, evidence["relative_lock_open_status"])
            _ = name_buffer

            ready.write_text("LOCK_HANDLE_OPENED", encoding="ascii")
            deadline = time.monotonic() + 15
            while not done.exists():
                if actor.poll() is not None:
                    out, err = actor.communicate(timeout=2)
                    raise AssertionError(
                        "HPR02_HARDLINK_AFTER_OPEN_ACTOR_EXITED: "
                        + json.dumps({"stdout": out, "stderr": err})
                    )
                if time.monotonic() > deadline:
                    raise AssertionError("HPR02_HARDLINK_AFTER_OPEN_TIMEOUT")
                time.sleep(0.005)
            actor_out, actor_err = actor.communicate(timeout=12)
            self.assertEqual(actor.returncode, 0, actor_out + actor_err)
            actor_evidence = json.loads(done.read_text(encoding="utf-8"))
            evidence["actor"] = actor_evidence
            self.assertEqual(actor_evidence["status"], "RENAME_BLOCKED")
            self.assertEqual(actor_evidence.get("winerror"), 32)
            self.assertFalse(lock_path.samefile(external))
            self.assertEqual(external.read_bytes(), sentinel_bytes)
            evidence["sentinel_bytes_unchanged"] = True
            evidence["result"] = "PASS_POST_OPEN_HARDLINK_SWAP_BLOCKED"
            (root / "HPR02_HARDLINK_AFTER_OPEN_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_HARDLINK_AFTER_OPEN_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            if actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL
            if lock_handle:
                kernel32.CloseHandle(lock_handle)
            if data_handle:
                kernel32.CloseHandle(data_handle)
            if root_handle:
                kernel32.CloseHandle(root_handle)
            if succeeded:
                shutil.rmtree(root)
            else:
                print("HPR02_HARDLINK_AFTER_OPEN_EVIDENCE_PRESERVED={}".format(root), file=sys.stderr)


_NATIVE_LOCK_CONTENTION_ACTOR = r"""
import json
import msvcrt
import os
import sys
import time
from pathlib import Path

root = Path(sys.argv[1])
lock_path = root / "data" / ".foq6.runtime.lock"
ready = root / "native-lock-actor.ready"
phase1 = root / "native-lock-phase1.signal"
phase1_done = root / "native-lock-phase1.done"
release = root / "native-lock-release.signal"
phase2_done = root / "native-lock-phase2.done"

deadline = time.monotonic() + 15
with lock_path.open("a+b", buffering=0) as lock_file:
    lock_file.seek(0, os.SEEK_END)
    if lock_file.tell() == 0:
        lock_file.write(b"\x00")
        lock_file.flush()
    lock_file.seek(0)
    ready.write_text("READY", encoding="ascii")

    while not phase1.exists():
        if time.monotonic() > deadline:
            raise RuntimeError("HPR02_NATIVE_LOCK_PHASE1_TIMEOUT")
        time.sleep(0.005)
    try:
        msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError as exc:
        first = {
            "status": "BLOCKED_WHILE_PARENT_HELD",
            "winerror": getattr(exc, "winerror", None),
            "errno": getattr(exc, "errno", None),
        }
    else:
        msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
        first = {"status": "UNEXPECTEDLY_ACQUIRED_WHILE_PARENT_HELD"}
    phase1_done.write_text(json.dumps(first, sort_keys=True), encoding="utf-8")

    while not release.exists():
        if time.monotonic() > deadline:
            raise RuntimeError("HPR02_NATIVE_LOCK_PHASE2_TIMEOUT")
        time.sleep(0.005)
    lock_file.seek(0)
    try:
        msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError as exc:
        second = {
            "status": "STILL_BLOCKED_AFTER_PARENT_RELEASE",
            "winerror": getattr(exc, "winerror", None),
            "errno": getattr(exc, "errno", None),
        }
    else:
        second = {"status": "ACQUIRED_AFTER_PARENT_RELEASE"}
        msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
    phase2_done.write_text(json.dumps(second, sort_keys=True), encoding="utf-8")
"""


class HPR02NativeLockContentionTests(unittest.TestCase):
    def test_relative_native_lock_handle_interoperates_with_second_process(self):
        if os.name != "nt":
            self.skipTest("Windows native lock contention test requires Windows")
        import msvcrt

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-anchored-native-lock-contention-"))
        data = root / "data"
        data.mkdir()
        lock_path = data / ".foq6.runtime.lock"
        actor = subprocess.Popen(
            [sys.executable, "-c", _NATIVE_LOCK_CONTENTION_ACTOR, str(root)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        root_handle = data_handle = lock_handle = None
        lock_file = None
        succeeded = False
        evidence = {"test": "Native relative lock handle contends with a second process", "root": str(root)}

        try:
            ntdll = ctypes.WinDLL("ntdll")
            root_handle = _nt_open_directory(ntdll, root)
            name, name_buffer = _nt_unicode("data")
            attrs = OBJECT_ATTRIBUTES(
                Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
                RootDirectory=root_handle,
                ObjectName=ctypes.pointer(name),
                Attributes=OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
                SecurityDescriptor=None,
                SecurityQualityOfService=None,
            )
            io_status = IO_STATUS_BLOCK()
            data_handle = wintypes.HANDLE()
            status = ntdll.NtCreateFile(
                ctypes.byref(data_handle),
                FILE_LIST_DIRECTORY | FILE_ADD_FILE | FILE_TRAVERSE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                ctypes.byref(attrs),
                ctypes.byref(io_status),
                None,
                FILE_ATTRIBUTE_NORMAL,
                FILE_SHARE_READ | FILE_SHARE_WRITE,
                FILE_OPEN,
                FILE_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
                None,
                0,
            )
            evidence["data_open_status"] = "0x{:08X}".format(status & 0xFFFFFFFF)
            self.assertEqual(status, 0, evidence["data_open_status"])
            _ = name_buffer

            lock_name, lock_name_buffer = _nt_unicode(".foq6.runtime.lock")
            lock_attrs = OBJECT_ATTRIBUTES(
                Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
                RootDirectory=data_handle,
                ObjectName=ctypes.pointer(lock_name),
                Attributes=OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
                SecurityDescriptor=None,
                SecurityQualityOfService=None,
            )
            lock_io = IO_STATUS_BLOCK()
            lock_handle = wintypes.HANDLE()
            lock_status = ntdll.NtCreateFile(
                ctypes.byref(lock_handle),
                GENERIC_READ | GENERIC_WRITE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
                ctypes.byref(lock_attrs),
                ctypes.byref(lock_io),
                None,
                FILE_ATTRIBUTE_NORMAL,
                FILE_SHARE_READ | FILE_SHARE_WRITE,
                FILE_OPEN_IF,
                FILE_NON_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT,
                None,
                0,
            )
            evidence["relative_lock_open_status"] = "0x{:08X}".format(lock_status & 0xFFFFFFFF)
            self.assertEqual(lock_status, 0, evidence["relative_lock_open_status"])
            _ = lock_name_buffer
            fd = msvcrt.open_osfhandle(lock_handle.value, os.O_RDWR | os.O_BINARY)
            lock_handle = None
            lock_file = os.fdopen(fd, "r+b", buffering=0)
            lock_file.seek(0, os.SEEK_END)
            if lock_file.tell() == 0:
                lock_file.write(b"\x00")
                lock_file.flush()
            lock_file.seek(0)
            msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
            evidence["parent_lock_acquired"] = True

            deadline = time.monotonic() + 12
            while not (root / "native-lock-actor.ready").exists():
                if actor.poll() is not None:
                    out, err = actor.communicate(timeout=2)
                    raise AssertionError("NATIVE_LOCK_ACTOR_EXITED: " + out + err)
                if time.monotonic() > deadline:
                    raise AssertionError("NATIVE_LOCK_ACTOR_READY_TIMEOUT")
                time.sleep(0.005)

            (root / "native-lock-phase1.signal").write_text("TRY", encoding="ascii")
            while not (root / "native-lock-phase1.done").exists():
                if actor.poll() is not None:
                    out, err = actor.communicate(timeout=2)
                    raise AssertionError("NATIVE_LOCK_ACTOR_PHASE1_EXITED: " + out + err)
                if time.monotonic() > deadline:
                    raise AssertionError("NATIVE_LOCK_ACTOR_PHASE1_TIMEOUT")
                time.sleep(0.005)
            phase1 = json.loads((root / "native-lock-phase1.done").read_text(encoding="utf-8"))
            evidence["second_process_while_locked"] = phase1
            self.assertEqual(phase1["status"], "BLOCKED_WHILE_PARENT_HELD")

            msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
            lock_file.close()
            lock_file = None
            (root / "native-lock-release.signal").write_text("RELEASED", encoding="ascii")

            while not (root / "native-lock-phase2.done").exists():
                if actor.poll() is not None:
                    out, err = actor.communicate(timeout=2)
                    raise AssertionError("NATIVE_LOCK_ACTOR_PHASE2_EXITED: " + out + err)
                if time.monotonic() > deadline:
                    raise AssertionError("NATIVE_LOCK_ACTOR_PHASE2_TIMEOUT")
                time.sleep(0.005)
            phase2 = json.loads((root / "native-lock-phase2.done").read_text(encoding="utf-8"))
            evidence["second_process_after_release"] = phase2
            self.assertEqual(phase2["status"], "ACQUIRED_AFTER_PARENT_RELEASE")
            actor_out, actor_err = actor.communicate(timeout=5)
            self.assertEqual(actor.returncode, 0, actor_out + actor_err)
            evidence["result"] = "PASS_NATIVE_LOCK_CROSS_PROCESS_CONTENTION"
            (root / "HPR02_NATIVE_LOCK_CONTENTION_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_NATIVE_LOCK_CONTENTION_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            if actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            if lock_file:
                try:
                    msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
                except OSError:
                    pass
                lock_file.close()
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL
            if lock_handle:
                kernel32.CloseHandle(lock_handle)
            if data_handle:
                kernel32.CloseHandle(data_handle)
            if root_handle:
                kernel32.CloseHandle(root_handle)
            if succeeded:
                shutil.rmtree(root)
            else:
                print("HPR02_NATIVE_LOCK_CONTENTION_EVIDENCE_PRESERVED={}".format(root), file=sys.stderr)


_VOLUME_ROOT_CHILD_RENAME_ACTOR = r"""
import json
import os
import sys
import time
from pathlib import Path

fixture = Path(sys.argv[1])
parked = Path(sys.argv[2])
control = Path(sys.argv[3])
ready = control / "volume-root-rename-ready.signal"
done = control / "volume-root-rename.done"
deadline = time.monotonic() + 12
while not ready.exists():
    if time.monotonic() > deadline:
        raise RuntimeError("HPR02_VOLUME_ROOT_ACTOR_TIMEOUT")
    time.sleep(0.005)

try:
    os.replace(fixture, parked)
except OSError as exc:
    payload = {
        "status": "RENAME_BLOCKED",
        "winerror": getattr(exc, "winerror", None),
        "errno": getattr(exc, "errno", None),
        "message": str(exc),
    }
else:
    payload = {"status": "VOLUME_ROOT_CHILD_RENAMED"}
done.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
"""


class HPR02VolumeRootSharePinTests(unittest.TestCase):
    def test_volume_root_read_share_only_blocks_first_component_rename(self):
        if os.name != "nt":
            self.skipTest("Windows volume-root share pin test requires Windows")

        volume_root = Path(tempfile.gettempdir()).anchor
        try:
            fixture_name = tempfile.mkdtemp(
                prefix="foq6-hpr02-volume-root-child-", dir=volume_root
            )
        except OSError as exc:
            self.skipTest(
                "Runner does not permit a disposable fixture directly under volume root: "
                + str(exc)
            )
        fixture = Path(fixture_name)
        parked = fixture.with_name(fixture.name + ".parked")
        control = Path(tempfile.mkdtemp(prefix="foq6-hpr02-volume-root-control-"))
        actor = subprocess.Popen(
            [
                sys.executable, "-c", _VOLUME_ROOT_CHILD_RENAME_ACTOR,
                str(fixture), str(parked), str(control),
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        root_handle = None
        succeeded = False
        evidence = {
            "test": "Volume-root FILE_SHARE_READ-only handle blocks first child rename",
            "volume_root": volume_root,
            "fixture": str(fixture),
        }

        try:
            ntdll = ctypes.WinDLL("ntdll")
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL
            root_handle = _nt_open_directory(
                ntdll,
                Path(volume_root),
                share_access=FILE_SHARE_READ,
                desired_access=FILE_LIST_DIRECTORY | FILE_TRAVERSE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
            )
            evidence["volume_root_handle"] = "PASS_FILE_SHARE_READ_ONLY"

            (control / "volume-root-rename-ready.signal").write_text("PINNED", encoding="ascii")
            done = control / "volume-root-rename.done"
            deadline = time.monotonic() + 15
            while not done.exists():
                if actor.poll() is not None:
                    out, err = actor.communicate(timeout=2)
                    raise AssertionError("HPR02_VOLUME_ROOT_ACTOR_EXITED: " + out + err)
                if time.monotonic() > deadline:
                    raise AssertionError("HPR02_VOLUME_ROOT_ACTOR_TIMEOUT")
                time.sleep(0.005)
            actor_out, actor_err = actor.communicate(timeout=12)
            self.assertEqual(actor.returncode, 0, actor_out + actor_err)
            actor_evidence = json.loads(done.read_text(encoding="utf-8"))
            evidence["actor"] = actor_evidence
            self.assertEqual(actor_evidence["status"], "RENAME_BLOCKED")
            self.assertEqual(actor_evidence.get("winerror"), 32)
            self.assertTrue(fixture.exists())
            self.assertFalse(parked.exists())
            evidence["result"] = "PASS_VOLUME_ROOT_CHILD_RENAME_BLOCKED"
            (control / "HPR02_VOLUME_ROOT_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            print("HPR02_VOLUME_ROOT_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            if actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            if root_handle:
                kernel32.CloseHandle(root_handle)
            if fixture.exists():
                shutil.rmtree(fixture, ignore_errors=True)
            if parked.exists():
                shutil.rmtree(parked, ignore_errors=True)
            if succeeded:
                shutil.rmtree(control, ignore_errors=True)
            else:
                print("HPR02_VOLUME_ROOT_EVIDENCE_PRESERVED={}".format(control), file=sys.stderr)


if __name__ == "__main__":
    unittest.main()
