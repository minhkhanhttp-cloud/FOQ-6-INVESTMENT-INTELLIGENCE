"""Test-only Windows handle lifecycle probes on disposable NTFS fixtures.

These tests do not import RuntimeProcessLock or touch production storage. They
exercise only OS handle closure after partial acquisition and process death.
A PASS is evidence about this test harness on this runner, not production
lease qualification or proof of power-loss behavior.
"""
from __future__ import annotations

import ctypes
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from ctypes import wintypes
from pathlib import Path

GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_SHARE_ALL = 0x00000007
OPEN_ALWAYS = 4
OPEN_EXISTING = 3
FILE_ATTRIBUTE_NORMAL = 0x00000080
FILE_FLAG_BACKUP_SEMANTICS = 0x02000000
FILE_FLAG_OPEN_REPARSE_POINT = 0x00200000
ERROR_SHARING_VIOLATION = 32
INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value

_CHILD = r"""
import ctypes, os, sys, time
from ctypes import wintypes
path, ready = sys.argv[1], sys.argv[2]
k = ctypes.WinDLL("kernel32", use_last_error=True)
k.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
    ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
k.CreateFileW.restype = wintypes.HANDLE
k.CloseHandle.argtypes = [wintypes.HANDLE]
k.CloseHandle.restype = wintypes.BOOL
h = k.CreateFileW(path, 0xC0000000, 0, None, 4, 0x80, None)
if h == ctypes.c_void_p(-1).value:
    raise OSError(ctypes.get_last_error(), "child exclusive lease acquisition failed")
with open(ready, "w", encoding="ascii") as f:
    f.write(str(os.getpid()))
# Parent forcibly terminates this process while the OS handle is still open.
while True:
    time.sleep(1)
"""


def _kernel32():
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateFileW.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    ]
    k.CreateFileW.restype = wintypes.HANDLE
    k.CloseHandle.argtypes = [wintypes.HANDLE]
    k.CloseHandle.restype = wintypes.BOOL
    k.GetHandleInformation.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    k.GetHandleInformation.restype = wintypes.BOOL
    return k


def _open_directory(k, path: Path):
    h = k.CreateFileW(
        str(path), 0x0020 | 0x0080, FILE_SHARE_ALL, None, OPEN_EXISTING,
        FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT, None,
    )
    if h == INVALID_HANDLE_VALUE:
        raise ctypes.WinError(ctypes.get_last_error())
    return h


def _open_exclusive_lease(k, path: Path):
    h = k.CreateFileW(
        str(path), GENERIC_READ | GENERIC_WRITE, 0, None, OPEN_ALWAYS,
        FILE_ATTRIBUTE_NORMAL, None,
    )
    if h == INVALID_HANDLE_VALUE:
        return None, ctypes.get_last_error()
    return h, 0


def _close(k, handle):
    if handle:
        if not k.CloseHandle(handle):
            raise ctypes.WinError(ctypes.get_last_error())


def _save_evidence(name: str, evidence: dict):
    directory = Path(os.environ.get("RUNNER_TEMP", tempfile.gettempdir())) / "hpr02-handle-lifecycle"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / name).write_text(json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8")


def _assert_closed(t, k, handle):
    flags = wintypes.DWORD()
    t.assertFalse(k.GetHandleInformation(handle, ctypes.byref(flags)))
    t.assertEqual(ctypes.get_last_error(), 6)  # ERROR_INVALID_HANDLE


class HPR02HandleLifecycleProbe(unittest.TestCase):
    def setUp(self):
        if os.name != "nt":
            self.skipTest("Windows-only handle lifecycle probe")

    def test_partial_chain_failure_closes_every_acquired_handle(self):
        """Inject failure after each acquisition boundary; verify reverse cleanup."""
        k = _kernel32()
        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-partial-chain-"))
        first, second = root / "parent", root / "parent" / "data"
        first.mkdir()
        second.mkdir()
        lock_path = second / "runtime.lock"
        lock_path.write_bytes(b"")
        failures = []
        try:
            # Four boundaries: root, parent, data directory, then lock leaf.
            for fail_after in range(1, 5):
                acquired = []
                try:
                    acquired.append(_open_directory(k, root))
                    if fail_after == 1:
                        raise RuntimeError("INJECTED_AFTER_ROOT")
                    acquired.append(_open_directory(k, first))
                    if fail_after == 2:
                        raise RuntimeError("INJECTED_AFTER_PARENT")
                    acquired.append(_open_directory(k, second))
                    if fail_after == 3:
                        raise RuntimeError("INJECTED_AFTER_DATA_DIRECTORY")
                    lease, error = _open_exclusive_lease(k, lock_path)
                    if lease is None:
                        raise ctypes.WinError(error)
                    acquired.append(lease)
                    raise RuntimeError("INJECTED_AFTER_LOCK_LEAF")
                except RuntimeError as exc:
                    self.assertTrue(str(exc).startswith("INJECTED_AFTER_"))
                finally:
                    closed = list(reversed(acquired))
                    for handle in closed:
                        _close(k, handle)
                for handle in acquired:
                    _assert_closed(self, k, handle)
                # If the lock leaf had been acquired, it must be available again.
                probe, error = _open_exclusive_lease(k, lock_path)
                self.assertIsNotNone(probe, f"lease remained held after fail_after={fail_after}; winerror={error}")
                _close(k, probe)
                failures.append({"fail_after": fail_after, "handles_closed": len(acquired)})
        finally:
            import shutil
            shutil.rmtree(root, ignore_errors=True)
        self.assertEqual([item["fail_after"] for item in failures], [1, 2, 3, 4])
        evidence = {"failures": failures, "result": "PASS_PARTIAL_ACQUISITION_CLEANUP"}
        _save_evidence("HPR02_PARTIAL_CHAIN_EVIDENCE.json", evidence)
        print("HPR02_PARTIAL_CHAIN_EVIDENCE=" + json.dumps(evidence, sort_keys=True))

    def test_process_termination_releases_exclusive_lease_handle(self):
        """Kill a lease-owning child between acquire and release; OS must close it."""
        k = _kernel32()
        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-process-death-"))
        lock_path, ready = root / "runtime.lock", root / "child.ready"
        lock_path.write_bytes(b"")
        child = None
        evidence = {"scope": "Disposable test directory; child terminated while lease handle remained open."}
        try:
            child = subprocess.Popen(
                [sys.executable, "-c", _CHILD, str(lock_path), str(ready)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            deadline = time.monotonic() + 15
            while not ready.exists():
                if child.poll() is not None:
                    out, err = child.communicate(timeout=3)
                    self.fail(f"lease child exited before acquisition handshake: {out}\n{err}")
                if time.monotonic() > deadline:
                    self.fail("lease child acquisition handshake timed out")
                time.sleep(0.01)

            blocked, blocked_error = _open_exclusive_lease(k, lock_path)
            evidence["competing_open_while_child_alive"] = (
                "UNEXPECTED_SUCCESS" if blocked is not None else f"WINERROR_{blocked_error}"
            )
            if blocked is not None:
                _close(k, blocked)
            self.assertIsNone(blocked, f"competing exclusive open unexpectedly succeeded: {evidence}")
            self.assertEqual(blocked_error, ERROR_SHARING_VIOLATION, evidence)

            child.terminate()
            child.wait(timeout=10)
            evidence["child_exit_code"] = child.returncode
            reopened, reopen_error = _open_exclusive_lease(k, lock_path)
            evidence["reopen_after_child_termination"] = (
                "SUCCESS" if reopened is not None else f"WINERROR_{reopen_error}"
            )
            self.assertIsNotNone(reopened, evidence)
            _close(k, reopened)
            evidence["result"] = "PASS_OS_RELEASED_CHILD_LEASE_AFTER_PROCESS_TERMINATION"
            _save_evidence("HPR02_PROCESS_DEATH_EVIDENCE.json", evidence)
            print("HPR02_PROCESS_DEATH_EVIDENCE=" + json.dumps(evidence, sort_keys=True))
        finally:
            if child is not None and child.poll() is None:
                child.kill()
                child.wait(timeout=5)
            import shutil
            shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
