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
import sys
import tempfile
import time
import unittest
from pathlib import Path
from ctypes import wintypes

from test_windows_hpr02_handle_anchored import (
    FILE_LIST_DIRECTORY, FILE_TRAVERSE, FILE_READ_ATTRIBUTES, SYNCHRONIZE,
    FILE_SHARE_ALL, FILE_OPEN, FILE_DIRECTORY_FILE,
    FILE_SYNCHRONOUS_IO_NONALERT, FILE_ATTRIBUTE_NORMAL,
    OBJ_CASE_INSENSITIVE, OBJ_DONT_REPARSE, OBJECT_ATTRIBUTES, IO_STATUS_BLOCK,
    _nt_open_directory, _nt_unicode,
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
        FILE_SHARE_ALL, FILE_OPEN,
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

        cases = [
            ("anchor", []),
            ("tenant", ["anchor"]),
            ("data", ["anchor", "tenant"]),
        ]
        evidence = {
            "test": "reparse substitution after parent pin and before each child open",
            "cases": [],
        }
        succeeded = False
        preserved = []
        try:
            for component, ancestors in cases:
                # Each injection point gets a clean fixture; earlier cases
                # cannot contaminate the parent chain for later cases.
                fixture = Path(tempfile.mkdtemp(
                    prefix="foq6-hpr02-boundary-",
                    dir=Path(tempfile.gettempdir()).anchor,
                ))
                preserved.append(fixture)
                anchor = fixture / "anchor"
                tenant = anchor / "tenant"
                data = tenant / "data"
                data.mkdir(parents=True)
                external = fixture / "external"
                external.mkdir()
                sentinel = external / "sentinel.bin"
                sentinel_bytes = b"HPR02_TRAVERSAL_BOUNDARY_SENTINEL\x00" * 8
                sentinel.write_bytes(sentinel_bytes)
                sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()

                child_path = {"anchor": anchor, "tenant": tenant, "data": data}[component]
                parked_path = fixture / f"{component}.parked"
                ready = fixture / f"{component}.ready"
                done = fixture / f"{component}.done"
                error = fixture / f"{component}.error"
                handles = []
                actor = None
                case_ok = False
                try:
                    parent = _nt_open_directory(
                        ntdll, fixture
                    )
                    handles.append(parent)
                    for ancestor in ancestors:
                        status, ancestor_handle = _open_child_relative(ntdll, parent, ancestor)
                        self.assertEqual(
                            status, 0,
                            f"could not pin ancestor {ancestor}: 0x{status:08X}",
                        )
                        handles.append(ancestor_handle)
                        parent = ancestor_handle

                    # Actor waits until parent is pinned, then replaces the
                    # unopened child directory entry with a junction.
                    actor = subprocess.Popen(
                        [sys.executable, "-c", _BOUNDARY_ACTOR,
                         str(child_path), str(parked_path), str(external),
                         str(ready), str(done), str(error)],
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                    )
                    ready.write_text("PARENT_PINNED_CHILD_NOT_OPENED", encoding="ascii")
                    deadline = time.monotonic() + 20
                    while not done.exists() and not error.exists():
                        if actor.poll() is not None or time.monotonic() > deadline:
                            out, err = actor.communicate(timeout=3)
                            raise AssertionError(
                                f"actor failed for {component}: "
                                f"{error.read_text() if error.exists() else ''} {out}{err}"
                            )
                        time.sleep(0.005)
                    actor_out, actor_err = actor.communicate(timeout=5)
                    self.assertEqual(actor.returncode, 0, actor_out + actor_err)
                    actor_result = json.loads(done.read_text(encoding="utf-8"))
                    self.assertEqual(actor_result["status"], "JUNCTION_INSTALLED")
                    self.assertEqual(
                        actor_result["original_identity"], actor_result["parked_identity"]
                    )

                    status, substituted_child = _open_child_relative(ntdll, parent, component)
                    if status == 0 and substituted_child:
                        kernel32.CloseHandle(substituted_child)
                    case = {
                        "component": component,
                        "relative_open_status": f"0x{status:08X}",
                        "acceptable_fail_closed_statuses": [
                            "0xC0000280",  # STATUS_REPARSE_POINT_NOT_RESOLVED
                            "0xC000050B",  # STATUS_REPARSE_POINT_ENCOUNTERED
                            "0xC0000034",  # STATUS_OBJECT_NAME_NOT_FOUND
                        ],
                        "actor": actor_result,
                        "external_lock_exists": (external / ".foq6.runtime.lock").exists(),
                        "sentinel_sha256": hashlib.sha256(sentinel.read_bytes()).hexdigest(),
                    }
                    # The child is independently proven to be a junction
                    # to the external target. Accept only the observed,
                    # fail-closed NTSTATUS variants; reject unrelated errors.
                    self.assertIn(
                        case["relative_open_status"],
                        case["acceptable_fail_closed_statuses"],
                        json.dumps(case, sort_keys=True),
                    )
                    self.assertFalse(case["external_lock_exists"])
                    self.assertEqual(case["sentinel_sha256"], sentinel_hash)
                    evidence["cases"].append(case)
                    case_ok = True
                finally:
                    if actor is not None and actor.poll() is None:
                        actor.kill()
                        actor.wait(timeout=5)
                    for handle in reversed(handles):
                        kernel32.CloseHandle(handle)
                    if case_ok:
                        shutil.rmtree(fixture)
                        preserved.remove(fixture)
                    else:
                        (fixture / "HPR02_TRAVERSAL_BOUNDARY_EVIDENCE.json").write_text(
                            json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                        )
                        print("HPR02_TRAVERSAL_BOUNDARY_FIXTURE_PRESERVED=" + str(fixture))

            evidence["result"] = "PASS_ALL_PARENT_CHILD_REPARSE_BOUNDARIES_FAIL_CLOSED"
            print("HPR02_TRAVERSAL_BOUNDARY_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            if not succeeded:
                for fixture in preserved:
                    if fixture.exists():
                        try:
                            (fixture / "HPR02_TRAVERSAL_BOUNDARY_EVIDENCE.json").write_text(
                                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                            )
                        except OSError:
                            pass
                runner_temp = os.environ.get("RUNNER_TEMP")
                if runner_temp:
                    artifact_dir = Path(runner_temp) / "hpr02-traversal-boundary"
                    artifact_dir.mkdir(parents=True, exist_ok=True)
                    (artifact_dir / "HPR02_TRAVERSAL_BOUNDARY_EVIDENCE.json").write_text(
                        json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                    )


    def test_reparse_substitution_at_disposable_root_from_temp_parent_fails_closed(self):
        """Exercise the first attacker-controlled edge below the runner temp root."""
        if os.name != "nt":
            self.skipTest("Windows handle-relative traversal race requires Windows")

        ntdll = ctypes.WinDLL("ntdll")
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL

        temp_root = Path(tempfile.gettempdir())
        fixture = Path(tempfile.mkdtemp(prefix="foq6-hpr02-root-edge-", dir=temp_root))
        external = Path(tempfile.mkdtemp(prefix="foq6-hpr02-root-external-", dir=temp_root))
        parked = temp_root / (fixture.name + ".parked")
        # Keep actor coordination files outside the child being renamed;
        # otherwise the actor's done/error write would traverse the new junction.
        ready = temp_root / (fixture.name + ".ready")
        done = temp_root / (fixture.name + ".done")
        error = temp_root / (fixture.name + ".error")
        sentinel = external / "sentinel.bin"
        sentinel_bytes = b"HPR02_TEMP_ROOT_EDGE_SENTINEL\\x00" * 8
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash = hashlib.sha256(sentinel_bytes).hexdigest()
        evidence_path = temp_root / (fixture.name + ".evidence.json")
        parent = None
        actor = None
        succeeded = False
        evidence = {
            "test": "reparse substitution at disposable root from retained temp-root parent handle",
            "component": fixture.name,
            "sentinel_sha256_before": sentinel_hash,
        }
        try:
            parent = _nt_open_directory(ntdll, temp_root)
            actor = subprocess.Popen(
                [sys.executable, "-c", _BOUNDARY_ACTOR,
                 str(fixture), str(parked), str(external),
                 str(ready), str(done), str(error)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            ready.write_text("TEMP_PARENT_PINNED_CHILD_NOT_OPENED", encoding="ascii")
            deadline = time.monotonic() + 20
            while not done.exists() and not error.exists():
                if actor.poll() is not None or time.monotonic() > deadline:
                    out, err = actor.communicate(timeout=3)
                    raise AssertionError(
                        "root-edge actor failed: "
                        + (error.read_text(encoding="utf-8") if error.exists() else "")
                        + out + err
                    )
                time.sleep(0.005)

            actor_out, actor_err = actor.communicate(timeout=5)
            self.assertEqual(actor.returncode, 0, actor_out + actor_err)
            actor_result = json.loads(done.read_text(encoding="utf-8"))
            evidence["actor"] = actor_result
            self.assertEqual(actor_result["status"], "JUNCTION_INSTALLED")
            self.assertEqual(actor_result["original_identity"], actor_result["parked_identity"])

            status, substituted_root = _open_child_relative(ntdll, parent, fixture.name)
            if status == 0 and substituted_root:
                kernel32.CloseHandle(substituted_root)
            evidence["relative_open_status"] = f"0x{status:08X}"
            evidence["external_lock_exists"] = (external / ".foq6.runtime.lock").exists()
            evidence["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            self.assertIn(
                evidence["relative_open_status"],
                ["0xC0000280", "0xC000050B", "0xC0000034"],
                json.dumps(evidence, sort_keys=True),
            )
            self.assertFalse(evidence["external_lock_exists"])
            self.assertEqual(evidence["sentinel_sha256_after"], sentinel_hash)
            evidence["result"] = "PASS_TEMP_ROOT_CHILD_REPARSE_FAILS_CLOSED"
            evidence_path.write_text(json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8")
            print("HPR02_ROOT_EDGE_EVIDENCE_JSON=" + json.dumps(evidence, sort_keys=True))
            succeeded = True
        finally:
            if actor is not None and actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            if parent is not None:
                kernel32.CloseHandle(parent)
            if not succeeded:
                evidence_path.write_text(json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8")
                print("HPR02_ROOT_EDGE_EVIDENCE_PRESERVED=" + str(evidence_path))
            else:
                # Remove only the junction entry, never recurse through it.
                if fixture.exists() and os.path.samefile(fixture, external):
                    os.rmdir(fixture)
                if parked.exists():
                    shutil.rmtree(parked)
                if external.exists():
                    shutil.rmtree(external)
                for marker in (ready, done, error):
                    if marker.exists():
                        marker.unlink()
                if evidence_path.exists():
                    evidence_path.unlink()


if __name__ == "__main__":
    unittest.main()
