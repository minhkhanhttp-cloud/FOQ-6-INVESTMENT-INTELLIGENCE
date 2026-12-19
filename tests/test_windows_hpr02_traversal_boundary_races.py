"""Deterministic HPR-02 traversal-boundary race probes (test-only).

For each child component, pin its parent handle, let an independent actor
replace the child with a junction, then attempt the child open relative to the
pinned parent with OBJ_DONT_REPARSE. Production code is not imported or changed.
"""
from __future__ import annotations

import ctypes
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from ctypes import wintypes

from test_windows_hpr02_handle_anchored import (
    FILE_LIST_DIRECTORY,
    FILE_TRAVERSE,
    FILE_READ_ATTRIBUTES,
    SYNCHRONIZE,
    FILE_SHARE_READ,
    FILE_OPEN,
    FILE_DIRECTORY_FILE,
    FILE_SYNCHRONOUS_IO_NONALERT,
    FILE_ATTRIBUTE_NORMAL,
    OBJ_CASE_INSENSITIVE,
    OBJ_DONT_REPARSE,
    OBJECT_ATTRIBUTES,
    IO_STATUS_BLOCK,
    _nt_open_directory,
    _nt_unicode,
)

_BOUNDARY_ACTOR = r"""
import json, os, subprocess, sys, time
from pathlib import Path
child, parked, target, ready, done, error = map(Path, sys.argv[1:])
try:
    deadline = time.monotonic() + 15
    while not ready.exists():
        if time.monotonic() > deadline:
            raise RuntimeError("boundary actor timed out waiting for parent pin")
        time.sleep(0.005)
    original = [os.stat(child).st_dev, os.stat(child).st_ino]
    os.replace(child, parked)
    env = os.environ.copy()
    env["HPR02_LINK_PATH"] = str(child)
    env["HPR02_TARGET_PATH"] = str(target)
    result = subprocess.run(
        ["pwsh", "-NoProfile", "-Command",
         "New-Item -ItemType Junction -Path $env:HPR02_LINK_PATH "
         "-Target $env:HPR02_TARGET_PATH | Out-Null"],
        capture_output=True, text=True, timeout=10, env=env,
    )
    if result.returncode:
        raise RuntimeError("junction creation failed: " + result.stderr)
    if not os.path.samefile(child, target):
        raise RuntimeError("junction does not resolve to external target")
    done.write_text(json.dumps({
        "status": "JUNCTION_INSTALLED",
        "original_identity": original,
        "parked_identity": [os.stat(parked).st_dev, os.stat(parked).st_ino],
        "target_identity": [os.stat(target).st_dev, os.stat(target).st_ino],
    }, sort_keys=True), encoding="utf-8")
except BaseException as exc:
    error.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
    raise
"""


def _open_child_relative(ntdll, parent, component):
    name, name_buffer = _nt_unicode(component)
    attrs = OBJECT_ATTRIBUTES(
        Length=ctypes.sizeof(OBJECT_ATTRIBUTES),
        RootDirectory=parent,
        ObjectName=ctypes.pointer(name),
        Attributes=OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE,
        SecurityDescriptor=None,
        SecurityQualityOfService=None,
    )
    io = IO_STATUS_BLOCK()
    child = wintypes.HANDLE()
    ntdll.NtCreateFile.argtypes = [
        ctypes.POINTER(wintypes.HANDLE), wintypes.ULONG,
        ctypes.POINTER(OBJECT_ATTRIBUTES), ctypes.POINTER(IO_STATUS_BLOCK),
        ctypes.c_void_p, wintypes.ULONG, wintypes.ULONG, wintypes.ULONG,
        wintypes.ULONG, ctypes.c_void_p, wintypes.ULONG,
    ]
    ntdll.NtCreateFile.restype = ctypes.c_long
    status = ntdll.NtCreateFile(
        ctypes.byref(child),
        FILE_LIST_DIRECTORY | FILE_TRAVERSE | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
        ctypes.byref(attrs), ctypes.byref(io), None, FILE_ATTRIBUTE_NORMAL,
        FILE_SHARE_READ, FILE_OPEN,
        FILE_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT, None, 0,
    )
    _ = name_buffer
    return status & 0xFFFFFFFF, child


class HPR02TraversalBoundaryRaceTests(unittest.TestCase):
    def test_reparse_substitution_at_each_parent_child_boundary_fails_closed(self):
        if os.name != "nt":
            self.skipTest("Windows handle-relative traversal race requires Windows")

        ntdll = ctypes.WinDLL("ntdll")
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL

        # A disposable root directly below the volume root keeps the tested
        # chain short and makes each injection point explicit.
        fixture = Path(tempfile.mkdtemp(
            prefix="foq6-hpr02-boundary-", dir=Path(tempfile.gettempdir()).anchor
        ))
        anchor = fixture / "anchor"
        tenant = anchor / "tenant"
        data = tenant / "data"
        external = fixture / "external"
        data.mkdir(parents=True)
        external.mkdir()
        sentinel = external / "sentinel.bin"
        sentinel_bytes = b"HPR02_TRAVERSAL_BOUNDARY_SENTINEL\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()

        components = [
            ("anchor", anchor, fixture / "anchor.parked", []),
            ("tenant", tenant, fixture / "tenant.parked", ["anchor"]),
            ("data", data, fixture / "data.parked", ["anchor", "tenant"]),
        ]
        evidence = {"test": "reparse substitution at every parent-child traversal boundary",
                    "fixture": str(fixture), "cases": []}
        all_handles = []
        actors = []
        succeeded = False
        try:
            for component, child_path, parked_path, ancestors in components:
                # Fresh fixture for each injection point so each case starts
                # from an uncontested directory tree.
                if child_path.is_symlink():
                    raise AssertionError("unexpected symlink in fresh fixture")
                parent = _nt_open_directory(
                    ntdll, Path(fixture.anchor), share_access=FILE_SHARE_READ
                )
                case_handles = [parent]
                all_handles.extend(case_handles)
                for ancestor in ancestors:
                    status, ancestor_handle = _open_child_relative(ntdll, parent, ancestor)
                    self.assertEqual(status, 0, f"could not pin ancestor {ancestor}: 0x{status:08X}")
                    case_handles.append(ancestor_handle)
                    all_handles.append(ancestor_handle)
                    parent = ancestor_handle

                target = external
                ready = fixture / f"{component}.ready"
                done = fixture / f"{component}.done"
                error = fixture / f"{component}.error"
                actor = subprocess.Popen(
                    [os.environ.get("COMSPEC", "cmd.exe"), "/c", "echo", "unused"],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
                )
                actor.terminate()
                actor.wait(timeout=5)
                actor = subprocess.Popen(
                    [__import__("sys").executable, "-c", _BOUNDARY_ACTOR,
                     str(child_path), str(parked_path), str(target),
                     str(ready), str(done), str(error)],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                )
                actors.append(actor)
                # The signal is emitted only after the parent handle has been
                # acquired and all earlier ancestors are pinned.
                ready.write_text("PARENT_PINNED_CHILD_NOT_OPENED", encoding="ascii")
                deadline = time.monotonic() + 20
                while not done.exists() and not error.exists():
                    if actor.poll() is not None or time.monotonic() > deadline:
                        out, err = actor.communicate(timeout=3)
                        raise AssertionError(
                            f"actor failed for {component}: {error.read_text() if error.exists() else ''} "
                            + out + err
                        )
                    time.sleep(0.005)
                actor_out, actor_err = actor.communicate(timeout=5)
                self.assertEqual(actor.returncode, 0, actor_out + actor_err)
                actor_result = json.loads(done.read_text(encoding="utf-8"))
                self.assertEqual(actor_result["status"], "JUNCTION_INSTALLED")
                self.assertEqual(actor_result["original_identity"], actor_result["parked_identity"])

                status, substituted_child = _open_child_relative(ntdll, parent, component)
                if status == 0 and substituted_child:
                    kernel32.CloseHandle(substituted_child)
                self.assertNotEqual(
                    status, 0,
                    f"OBJ_DONT_REPARSE unexpectedly opened substituted component {component}",
                )
                # STATUS_REPARSE_POINT_NOT_RESOLVED is the observed expected
                # status in existing Windows probes; preserve other failures
                # as diagnostic evidence rather than silently treating them
                # as a successful reparse-specific result.
                case = {
                    "component": component,
                    "relative_open_status": f"0x{status:08X}",
                    "expected_reparse_status": "0xC0000280",
                    "exact_expected_status": status == 0xC0000280,
                    "actor": actor_result,
                    "external_lock_exists": (external / ".foq6.runtime.lock").exists(),
                    "sentinel_sha256": hashlib.sha256(sentinel.read_bytes()).hexdigest(),
                }
                self.assertEqual(status, 0xC0000280, json.dumps(case, sort_keys=True))
                self.assertFalse(case["external_lock_exists"])
                self.assertEqual(case["sentinel_sha256"], sentinel_hash)
                evidence["cases"].append(case)

                for handle in reversed(case_handles):
                    kernel32.CloseHandle(handle)
                    if handle in all_handles:
                        all_handles.remove(handle)

            evidence["sentinel_unchanged"] = sentinel.read_bytes() == sentinel_bytes
            evidence["result"] = "PASS_ALL_PARENT_CHILD_REPARSE_BOUNDARIES_FAIL_CLOSED"
            self.assertTrue(evidence["sentinel_unchanged"])
            succeeded = True
        finally:
            for actor in actors:
                if actor.poll() is None:
                    actor.kill()
                    actor.wait(timeout=5)
            for handle in reversed(all_handles):
                kernel32.CloseHandle(handle)
            if succeeded:
                shutil.rmtree(fixture)
            else:
                try:
                    (fixture / "HPR02_TRAVERSAL_BOUNDARY_EVIDENCE.json").write_text(
                        json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                    )
                except OSError:
                    pass
                print("HPR02_TRAVERSAL_BOUNDARY_FIXTURE_PRESERVED=" + str(fixture))


if __name__ == "__main__":
    unittest.main()
