"""HPR-02 disposable Windows share-mode compatibility probes.

These tests do not import or modify production process-lock code. They test
(1) that compatible opens can coexist while LockFileEx provides contention,
and (2) that SQLite WAL/journal workflows operate while a directory handle
is retained without FILE_SHARE_DELETE. They do not prove handle-relative
SQLite I/O or production integration.
"""
from __future__ import annotations

import ctypes
import json
import os
import sqlite3
import subprocess
import shutil
import sys
import tempfile
import unittest
from ctypes import wintypes
from pathlib import Path

GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_SHARE_READ = 0x1
FILE_SHARE_WRITE = 0x2
OPEN_ALWAYS = 4
OPEN_EXISTING = 3
FILE_ATTRIBUTE_NORMAL = 0x80
FILE_FLAG_BACKUP_SEMANTICS = 0x02000000
LOCKFILE_FAIL_IMMEDIATELY = 0x1
LOCKFILE_EXCLUSIVE_LOCK = 0x2
INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value

class OVERLAPPED(ctypes.Structure):
    _fields_ = [
        ("Internal", ctypes.c_size_t),
        ("InternalHigh", ctypes.c_size_t),
        ("Offset", wintypes.DWORD),
        ("OffsetHigh", wintypes.DWORD),
        ("hEvent", wintypes.HANDLE),
    ]

_CHILD = r"""
import ctypes, json, sys, time
from ctypes import wintypes

GENERIC_READ=0x80000000
GENERIC_WRITE=0x40000000
FILE_SHARE_READ=0x1
FILE_SHARE_WRITE=0x2
OPEN_EXISTING=3
LOCKFILE_FAIL_IMMEDIATELY=0x1
LOCKFILE_EXCLUSIVE_LOCK=0x2
INVALID_HANDLE_VALUE=wintypes.HANDLE(-1).value

class OVERLAPPED(ctypes.Structure):
    _fields_=[("Internal",ctypes.c_size_t),("InternalHigh",ctypes.c_size_t),
              ("Offset",wintypes.DWORD),("OffsetHigh",wintypes.DWORD),
              ("hEvent",wintypes.HANDLE)]

k=ctypes.WinDLL("kernel32",use_last_error=True)
k.CreateFileW.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,
    ctypes.c_void_p,wintypes.DWORD,wintypes.DWORD,wintypes.HANDLE]
k.CreateFileW.restype=wintypes.HANDLE
k.LockFileEx.argtypes=[wintypes.HANDLE,wintypes.DWORD,wintypes.DWORD,
    wintypes.DWORD,wintypes.DWORD,ctypes.POINTER(OVERLAPPED)]
k.LockFileEx.restype=wintypes.BOOL
k.UnlockFileEx.argtypes=[wintypes.HANDLE,wintypes.DWORD,wintypes.DWORD,
    wintypes.DWORD,ctypes.POINTER(OVERLAPPED)]
k.UnlockFileEx.restype=wintypes.BOOL
k.CloseHandle.argtypes=[wintypes.HANDLE]
k.CloseHandle.restype=wintypes.BOOL

path=sys.argv[1]
h=k.CreateFileW(path,GENERIC_READ|GENERIC_WRITE,
    FILE_SHARE_READ|FILE_SHARE_WRITE,None,OPEN_EXISTING,0,None)
if h==INVALID_HANDLE_VALUE:
    raise OSError(ctypes.get_last_error(),"second compatible CreateFileW failed")
ov=OVERLAPPED()
first=k.LockFileEx(h,LOCKFILE_EXCLUSIVE_LOCK|LOCKFILE_FAIL_IMMEDIATELY,
    0,1,0,ctypes.byref(ov))
first_error=ctypes.get_last_error() if not first else 0
if first:
    k.UnlockFileEx(h,0,1,0,ctypes.byref(ov))
# Parent releases its lock after this process reports the first attempt.
print(json.dumps({"opened":True,"first_lock":bool(first),
                  "first_error":first_error}),flush=True)
if not first:
    deadline=time.monotonic()+10
    acquired=False
    last_error=first_error
    while time.monotonic()<deadline:
        retry=OVERLAPPED()
        if k.LockFileEx(h,LOCKFILE_EXCLUSIVE_LOCK|LOCKFILE_FAIL_IMMEDIATELY,
            0,1,0,ctypes.byref(retry)):
            acquired=True
            k.UnlockFileEx(h,0,1,0,ctypes.byref(retry))
            break
        last_error=ctypes.get_last_error()
        time.sleep(0.05)
    print(json.dumps({"acquired_after_parent_release":acquired,
                      "retry_error":last_error}),flush=True)
    k.CloseHandle(h)
    if not acquired: sys.exit(4)
else:
    k.CloseHandle(h)
    sys.exit(5)
"""

def _kernel32():
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateFileW.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    ]
    k.CreateFileW.restype = wintypes.HANDLE
    k.LockFileEx.argtypes = [
        wintypes.HANDLE, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD,
        wintypes.DWORD, ctypes.POINTER(OVERLAPPED),
    ]
    k.LockFileEx.restype = wintypes.BOOL
    k.UnlockFileEx.argtypes = [
        wintypes.HANDLE, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD,
        ctypes.POINTER(OVERLAPPED),
    ]
    k.UnlockFileEx.restype = wintypes.BOOL
    k.CloseHandle.argtypes = [wintypes.HANDLE]
    k.CloseHandle.restype = wintypes.BOOL
    return k


class HPR02ShareModeCompatibilityTests(unittest.TestCase):
    def setUp(self):
        if os.name != "nt":
            self.skipTest("HPR-02 share-mode compatibility probes require Windows")

    def test_independent_process_lock_leaf_open_and_byte_range_contention(self):
        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-leaf-share-"))
        leaf = root / ".foq6.runtime.lock"
        leaf.write_bytes(b"\x00")
        k = _kernel32()
        parent = k.CreateFileW(
            str(leaf), GENERIC_READ | GENERIC_WRITE,
            FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING,
            FILE_ATTRIBUTE_NORMAL, None,
        )
        self.assertNotEqual(parent, INVALID_HANDLE_VALUE,
                           f"parent CreateFileW failed: {ctypes.get_last_error()}")
        parent_ov = OVERLAPPED()
        child = None
        try:
            self.assertTrue(
                k.LockFileEx(parent, LOCKFILE_EXCLUSIVE_LOCK | LOCKFILE_FAIL_IMMEDIATELY,
                             0, 1, 0, ctypes.byref(parent_ov)),
                f"parent LockFileEx failed: {ctypes.get_last_error()}",
            )
            child = subprocess.Popen(
                [sys.executable, "-c", _CHILD, str(leaf)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            first_line = child.stdout.readline()
            self.assertTrue(first_line, "child did not report its initial open/lock result")
            first = json.loads(first_line)
            self.assertTrue(first["opened"], "second process could not open lock leaf")
            self.assertFalse(first["first_lock"], "second process unexpectedly acquired held lock")
            self.assertEqual(first["first_error"], 33,
                             "expected ERROR_LOCK_VIOLATION, not a sharing failure")
            self.assertTrue(k.UnlockFileEx(parent, 0, 1, 0, ctypes.byref(parent_ov)),
                            f"parent UnlockFileEx failed: {ctypes.get_last_error()}")
            parent_ov = None
            second_line = child.stdout.readline()
            self.assertTrue(second_line, "child did not report retry after parent unlock")
            second = json.loads(second_line)
            self.assertTrue(second["acquired_after_parent_release"])
            self.assertEqual(child.wait(timeout=5), 0)
        finally:
            if child is not None and child.poll() is None:
                child.kill()
                child.wait(timeout=5)
            if parent_ov is not None:
                k.UnlockFileEx(parent, 0, 1, 0, ctypes.byref(parent_ov))
            if child is not None:
                if child.stdout is not None:
                    child.stdout.close()
                if child.stderr is not None:
                    child.stderr.close()
            k.CloseHandle(parent)
            shutil.rmtree(root, ignore_errors=True)

    def test_sqlite_wal_and_rollback_journal_while_directory_handle_retained(self):
        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-sqlite-share-"))
        k = _kernel32()
        directory = k.CreateFileW(
            str(root), 0x0001 | 0x0080,
            FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING,
            FILE_FLAG_BACKUP_SEMANTICS, None,
        )
        self.assertNotEqual(directory, INVALID_HANDLE_VALUE,
                            f"directory CreateFileW failed: {ctypes.get_last_error()}")
        db = root / "compat.sqlite3"
        try:
            connection = sqlite3.connect(db, timeout=5)
            try:
                mode = connection.execute("PRAGMA journal_mode=WAL").fetchone()[0]
                self.assertEqual(mode.lower(), "wal")
                connection.execute("PRAGMA wal_autocheckpoint=0")
                connection.execute("CREATE TABLE sample (id INTEGER PRIMARY KEY, value TEXT)")
                connection.executemany(
                    "INSERT INTO sample(value) VALUES (?)",
                    [(f"wal-row-{i}",) for i in range(200)],
                )
                connection.commit()
                self.assertTrue(Path(str(db) + "-wal").exists(),
                                "WAL sidecar was not created while directory handle held")
                self.assertTrue(Path(str(db) + "-shm").exists(),
                                "SHM sidecar was not created while directory handle held")
                reader = sqlite3.connect(db, timeout=5)
                try:
                    self.assertEqual(reader.execute("SELECT COUNT(*) FROM sample").fetchone()[0], 200)
                finally:
                    reader.close()
                checkpoint = connection.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
                self.assertEqual(checkpoint[0], 0, f"WAL checkpoint reported busy: {checkpoint}")
                self.assertEqual(connection.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            finally:
                connection.close()

            # Exercise rollback-journal creation and recovery with the same
            # retained directory handle; this remains a path-based SQLite probe.
            rollback = sqlite3.connect(db, timeout=5)
            try:
                self.assertEqual(rollback.execute("PRAGMA journal_mode=DELETE").fetchone()[0].lower(), "delete")
                rollback.execute("INSERT INTO sample(value) VALUES ('rollback-row')")
                rollback.commit()
                self.assertEqual(rollback.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            finally:
                rollback.close()

            verify = sqlite3.connect(db)
            try:
                self.assertEqual(verify.execute("SELECT COUNT(*) FROM sample").fetchone()[0], 201)
                self.assertEqual(verify.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            finally:
                verify.close()
        finally:
            k.CloseHandle(directory)
            shutil.rmtree(root, ignore_errors=True)


    def test_same_directory_atomic_publication_while_directory_handle_retained(self):
        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-publish-share-"))
        k = _kernel32()
        directory = k.CreateFileW(
            str(root), 0x0001 | 0x0080,
            FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING,
            FILE_FLAG_BACKUP_SEMANTICS, None,
        )
        self.assertNotEqual(directory, INVALID_HANDLE_VALUE,
                            f"directory CreateFileW failed: {ctypes.get_last_error()}")
        target = root / "published.json"
        staged = root / "published.json.new"
        try:
            target.write_bytes(b'{"generation":1}')
            staged.write_bytes(b'{"generation":2}')
            before = target.stat()
            os.replace(staged, target)
            after = target.stat()
            self.assertEqual(target.read_bytes(), b'{"generation":2}')
            self.assertFalse(staged.exists())
            self.assertNotEqual((before.st_dev, before.st_ino),
                                (after.st_dev, after.st_ino),
                                "replace should publish the staged file object")
        finally:
            k.CloseHandle(directory)
            shutil.rmtree(root, ignore_errors=True)

    def test_sqlite_backup_readonly_snapshot_and_restore_while_directory_handle_retained(self):
        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-backup-share-"))
        k = _kernel32()
        directory = k.CreateFileW(
            str(root), 0x0001 | 0x0080,
            FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING,
            FILE_FLAG_BACKUP_SEMANTICS, None,
        )
        self.assertNotEqual(directory, INVALID_HANDLE_VALUE,
                            f"directory CreateFileW failed: {ctypes.get_last_error()}")
        source = root / "source.sqlite3"
        backup = root / "snapshot.sqlite3"
        restored = root / "restored.sqlite3"
        try:
            writer = sqlite3.connect(source)
            try:
                writer.execute("CREATE TABLE records (id INTEGER PRIMARY KEY, value TEXT NOT NULL)")
                writer.executemany(
                    "INSERT INTO records(value) VALUES (?)",
                    [(f"record-{i}",) for i in range(75)],
                )
                writer.commit()
            finally:
                writer.close()

            # Open source read-only, then create a consistent backup using
            # SQLite's backup API while the directory handle remains held.
            readonly = sqlite3.connect(f"file:{source.as_posix()}?mode=ro", uri=True)
            try:
                snapshot = sqlite3.connect(backup)
                try:
                    readonly.backup(snapshot)
                    self.assertEqual(snapshot.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                    self.assertEqual(snapshot.execute("SELECT COUNT(*) FROM records").fetchone()[0], 75)
                finally:
                    snapshot.close()
            finally:
                readonly.close()

            # Restore from the snapshot into a separate disposable database.
            snapshot_reader = sqlite3.connect(f"file:{backup.as_posix()}?mode=ro", uri=True)
            try:
                destination = sqlite3.connect(restored)
                try:
                    snapshot_reader.backup(destination)
                    self.assertEqual(destination.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                    self.assertEqual(destination.execute("SELECT COUNT(*) FROM records").fetchone()[0], 75)
                finally:
                    destination.close()
            finally:
                snapshot_reader.close()

            check = sqlite3.connect(restored)
            try:
                self.assertEqual(check.execute("SELECT value FROM records WHERE id=75").fetchone()[0],
                                 "record-74")
            finally:
                check.close()
        finally:
            k.CloseHandle(directory)
            shutil.rmtree(root, ignore_errors=True)


    def test_lock_is_released_by_os_after_holder_process_terminates(self):
        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-crash-lock-"))
        leaf = root / ".foq6.runtime.lock"
        leaf.write_bytes(b"persistent-lock")
        holder_script = r"""
import ctypes, sys, time
from ctypes import wintypes
GENERIC_READ=0x80000000
GENERIC_WRITE=0x40000000
FILE_SHARE_READ=0x1
FILE_SHARE_WRITE=0x2
OPEN_EXISTING=3
LOCKFILE_EXCLUSIVE_LOCK=0x2
INVALID_HANDLE_VALUE=wintypes.HANDLE(-1).value
class OVERLAPPED(ctypes.Structure):
    _fields_=[("Internal",ctypes.c_size_t),("InternalHigh",ctypes.c_size_t),
              ("Offset",wintypes.DWORD),("OffsetHigh",wintypes.DWORD),
              ("hEvent",wintypes.HANDLE)]
k=ctypes.WinDLL("kernel32",use_last_error=True)
k.CreateFileW.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,
    ctypes.c_void_p,wintypes.DWORD,wintypes.DWORD,wintypes.HANDLE]
k.CreateFileW.restype=wintypes.HANDLE
k.LockFileEx.argtypes=[wintypes.HANDLE,wintypes.DWORD,wintypes.DWORD,
    wintypes.DWORD,wintypes.DWORD,ctypes.POINTER(OVERLAPPED)]
k.LockFileEx.restype=wintypes.BOOL
h=k.CreateFileW(sys.argv[1],GENERIC_READ|GENERIC_WRITE,
    FILE_SHARE_READ|FILE_SHARE_WRITE,None,OPEN_EXISTING,0,None)
if h==INVALID_HANDLE_VALUE: raise OSError(ctypes.get_last_error(),"CreateFileW")
ov=OVERLAPPED()
if not k.LockFileEx(h,LOCKFILE_EXCLUSIVE_LOCK,0,1,0,ctypes.byref(ov)):
    raise OSError(ctypes.get_last_error(),"LockFileEx")
print("LOCKED",flush=True)
time.sleep(60)
"""
        k = _kernel32()
        contender = k.CreateFileW(
            str(leaf), GENERIC_READ | GENERIC_WRITE,
            FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING,
            FILE_ATTRIBUTE_NORMAL, None,
        )
        self.assertNotEqual(contender, INVALID_HANDLE_VALUE,
                            f"contender open failed: {ctypes.get_last_error()}")
        child = None
        try:
            child = subprocess.Popen(
                [sys.executable, "-c", holder_script, str(leaf)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            self.assertEqual(child.stdout.readline().strip(), "LOCKED",
                             "holder process did not confirm lock acquisition")
            ov = OVERLAPPED()
            self.assertFalse(
                k.LockFileEx(contender, LOCKFILE_EXCLUSIVE_LOCK | LOCKFILE_FAIL_IMMEDIATELY,
                             0, 1, 0, ctypes.byref(ov)),
                "contender unexpectedly acquired lock before holder termination",
            )
            self.assertEqual(ctypes.get_last_error(), 33,
                             "expected ERROR_LOCK_VIOLATION while child holds lock")
            child.kill()
            self.assertIsNotNone(child.wait(timeout=5))
            deadline = __import__("time").monotonic() + 5
            acquired = False
            last_error = 0
            while __import__("time").monotonic() < deadline:
                retry = OVERLAPPED()
                if k.LockFileEx(contender, LOCKFILE_EXCLUSIVE_LOCK | LOCKFILE_FAIL_IMMEDIATELY,
                                0, 1, 0, ctypes.byref(retry)):
                    acquired = True
                    k.UnlockFileEx(contender, 0, 1, 0, ctypes.byref(retry))
                    break
                last_error = ctypes.get_last_error()
                __import__("time").sleep(0.05)
            self.assertTrue(acquired,
                            f"OS did not release byte-range lock after holder exit; error={last_error}")
            self.assertEqual(leaf.read_bytes(), b"persistent-lock",
                             "lock leaf must remain persistent after holder termination")
        finally:
            if child is not None and child.poll() is None:
                child.kill()
                child.wait(timeout=5)
            if child is not None:
                if child.stdout is not None:
                    child.stdout.close()
                if child.stderr is not None:
                    child.stderr.close()
            k.CloseHandle(contender)
            shutil.rmtree(root, ignore_errors=True)

    def test_open_lock_leaf_without_delete_sharing_blocks_replace_until_close(self):
        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-leaf-replace-"))
        leaf = root / ".foq6.runtime.lock"
        staged = root / ".foq6.runtime.lock.new"
        leaf.write_bytes(b"original")
        staged.write_bytes(b"replacement")
        k = _kernel32()
        handle = k.CreateFileW(
            str(leaf), GENERIC_READ | GENERIC_WRITE,
            FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING,
            FILE_ATTRIBUTE_NORMAL, None,
        )
        self.assertNotEqual(handle, INVALID_HANDLE_VALUE,
                            f"lock leaf open failed: {ctypes.get_last_error()}")
        try:
            with self.assertRaises(PermissionError):
                os.replace(staged, leaf)
            self.assertEqual(leaf.read_bytes(), b"original")
            self.assertTrue(staged.exists())
        finally:
            k.CloseHandle(handle)
        try:
            os.replace(staged, leaf)
            self.assertEqual(leaf.read_bytes(), b"replacement")
            self.assertFalse(staged.exists())
        finally:
            shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
