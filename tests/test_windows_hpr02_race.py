"""HPR-02: force parent-directory junction replacement before lock open.

Windows-only, disposable fixture. A separate actor renames the intended data
directory and installs a junction to an in-fixture external target after the
first lock-leaf validation. Any redirected acquisition is a hard failure and
the complete fixture is retained for inspection.
"""
from __future__ import annotations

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
from unittest.mock import patch

from foq6 import process_lock as process_lock_module
from foq6.process_lock import RuntimeProcessLock, UnsafeRuntimeLockPath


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
progress = root / "actor.progress"
error_file = root / "actor.error"
started.write_text("STARTED", encoding="ascii")
try:
    deadline = time.monotonic() + 10
    while not ready.exists():
        if time.monotonic() > deadline:
            raise RuntimeError("HPR02_ACTOR_TIMEOUT_WAITING_FOR_VALIDATION")
        time.sleep(0.005)

    progress.write_text("VALIDATION_SIGNAL_SEEN", encoding="ascii")
    original_identity = (os.stat(data).st_dev, os.stat(data).st_ino)
    os.replace(data, parked)
    progress.write_text("ORIGINAL_DIRECTORY_PARKED", encoding="ascii")
    # Use PowerShell's native Junction provider instead of cmd.exe /c;
    # nested quote parsing in cmd.exe is error-prone for absolute paths.
    junction_env = os.environ.copy()
    junction_env["HPR02_LINK_PATH"] = str(data)
    junction_env["HPR02_TARGET_PATH"] = str(target)
    result = subprocess.run(
        [
            "pwsh",
            "-NoProfile",
            "-Command",
            "New-Item -ItemType Junction -Path $env:HPR02_LINK_PATH "
            "-Target $env:HPR02_TARGET_PATH | Out-Null",
        ],
        capture_output=True,
        text=True,
        timeout=10,
        env=junction_env,
    )
    progress.write_text(
        "JUNCTION_CREATE_EXIT={} STDOUT={!r} STDERR={!r}".format(
            result.returncode, result.stdout, result.stderr
        ),
        encoding="utf-8",
    )
    if result.returncode != 0:
        raise RuntimeError("HPR02_JUNCTION_CREATION_FAILED")
    if not os.path.samefile(data, target):
        raise RuntimeError("HPR02_JUNCTION_IDENTITY_VERIFICATION_FAILED")
    payload = {
        "status": "JUNCTION_INSTALLED",
        "original_identity": list(original_identity),
        "parked_identity": [os.stat(parked).st_dev, os.stat(parked).st_ino],
        "target_identity": [os.stat(target).st_dev, os.stat(target).st_ino],
        "junction_resolves_to_target": os.path.samefile(data, target),
        "junction_create_stdout": result.stdout.strip(),
    }
    done.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
    print("HPR02_PARENT_DIRECTORY_JUNCTION_INSTALLED", flush=True)
except BaseException as exc:
    error_file.write_text(
        type(exc).__name__ + ": " + str(exc), encoding="utf-8"
    )
    raise
"""


class HPR02ParentDirectoryJunctionRaceTests(unittest.TestCase):
    def test_parent_junction_swap_before_path_open_fails_closed(self):
        if os.name != "nt":
            self.skipTest("HPR-02 junction qualification requires Windows")

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-"))
        data = root / "data"
        parked = root / "data.original.parked"
        target = root / "external-target"
        data.mkdir()
        target.mkdir()
        sentinel = target / "external-sentinel.bin"
        sentinel_bytes = b"HPR02_EXTERNAL_TARGET_MUST_NOT_BE_TOUCHED\x00" * 8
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
        calls = {"count": 0}
        original_guard = process_lock_module._reject_unsafe_lock_path
        lock = RuntimeProcessLock(data)
        acquired_through_junction = False
        succeeded = False
        evidence = {
            "test": "HPR-02 parent-directory junction race",
            "root": str(root),
            "original_data_identity": list(original_identity),
            "sentinel_sha256_before": sentinel_hash,
        }

        def guarded_validation(path):
            result = original_guard(path)
            calls["count"] += 1
            if calls["count"] == 1:
                # The initial leaf check has completed. The actor swaps the
                # parent directory before acquire() reaches open(path, "a+b").
                ready.write_text("VALIDATED", encoding="ascii")
                deadline = time.monotonic() + 12
                while not done.exists():
                    if actor.poll() is not None:
                        actor_out, actor_err = actor.communicate(timeout=2)
                        details = {
                            "returncode": actor.returncode,
                            "stdout": actor_out,
                            "stderr": actor_err,
                            "actor_error": (root / "actor.error").read_text(encoding="utf-8")
                            if (root / "actor.error").exists() else None,
                            "actor_progress": (root / "actor.progress").read_text(encoding="utf-8")
                            if (root / "actor.progress").exists() else None,
                        }
                        raise AssertionError("HPR02_ACTOR_EXITED_EARLY: " + json.dumps(details))
                    if time.monotonic() > deadline:
                        details = {
                            "actor_started": (root / "actor.started").exists(),
                            "actor_progress": (root / "actor.progress").read_text(encoding="utf-8")
                            if (root / "actor.progress").exists() else None,
                            "actor_error": (root / "actor.error").read_text(encoding="utf-8")
                            if (root / "actor.error").exists() else None,
                        }
                        raise AssertionError("HPR02_ACTOR_TIMEOUT: " + json.dumps(details))
                    time.sleep(0.005)
            return result

        try:
            with patch.object(
                process_lock_module,
                "_reject_unsafe_lock_path",
                side_effect=guarded_validation,
            ):
                try:
                    lock.acquire()
                    acquired_through_junction = True
                except UnsafeRuntimeLockPath:
                    evidence["acquisition"] = "REJECTED_UNSAFE_PATH"
                except Exception as exc:
                    evidence["acquisition"] = "UNEXPECTED_EXCEPTION"
                    evidence["exception_type"] = type(exc).__name__
                    evidence["exception"] = repr(exc)
                    raise

            actor_out, actor_err = actor.communicate(timeout=12)
            self.assertEqual(actor.returncode, 0, actor_out + actor_err)
            self.assertIn("HPR02_PARENT_DIRECTORY_JUNCTION_INSTALLED", actor_out)
            actor_evidence = json.loads(done.read_text(encoding="utf-8"))
            evidence["actor"] = actor_evidence
            self.assertEqual(tuple(actor_evidence["original_identity"]), original_identity)
            self.assertEqual(
                actor_evidence["parked_identity"],
                actor_evidence["original_identity"],
                "The parked directory is not the original intended directory.",
            )
            self.assertTrue(actor_evidence["junction_resolves_to_target"])
            self.assertTrue(os.path.samefile(data, target))
            self.assertNotEqual(
                (os.stat(data).st_dev, os.stat(data).st_ino),
                original_identity,
                "The intended data path still identifies the original directory.",
            )

            external_lock = target / ".foq6.runtime.lock"
            evidence["external_lock_exists"] = external_lock.exists()
            evidence["sentinel_sha256_after"] = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            evidence["sentinel_bytes_unchanged"] = sentinel.read_bytes() == sentinel_bytes

            if acquired_through_junction:
                evidence["result"] = "FAIL_REDIRECTED_ACQUISITION"
                lock.release()
                evidence["external_lock_exists_after_release"] = external_lock.exists()
                (root / "HPR02_EVIDENCE.json").write_text(
                    json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                )
                print(
                    "HPR02_EVIDENCE_JSON="
                    + json.dumps(evidence, indent=2, sort_keys=True),
                    file=sys.stderr,
                )
                self.fail(
                    "HPR-02 FAIL: RuntimeProcessLock acquired through the parent "
                    "junction. External target and fixture preserved at {}".format(root)
                )

            self.assertFalse(
                external_lock.exists(),
                "External target contains a lock file despite fail-closed rejection.",
            )
            self.assertEqual(evidence["sentinel_sha256_after"], sentinel_hash)
            self.assertTrue(evidence["sentinel_bytes_unchanged"])
            evidence["result"] = "PASS_FAIL_CLOSED"
            (root / "HPR02_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
            )
            succeeded = True
        finally:
            if actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            if lock.acquired:
                lock.release()
            if succeeded:
                # Remove the junction itself before deleting the disposable root;
                # never recurse through the junction into its target.
                if data.exists() and os.path.samefile(data, target):
                    os.rmdir(data)
                shutil.rmtree(root)
            else:
                try:
                    (root / "HPR02_EVIDENCE.json").write_text(
                        json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8"
                    )
                except OSError:
                    pass
                print("HPR02_EVIDENCE_PRESERVED={}".format(root), file=sys.stderr)


if __name__ == "__main__":
    unittest.main()
