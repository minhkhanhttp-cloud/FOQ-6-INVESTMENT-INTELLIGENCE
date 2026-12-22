"""Independent HPR-02 red-control probe.

This test intentionally targets the historical vulnerable RuntimeProcessLock
implementation on a disposable fixture. A passing test means the probe detected
the known redirect; it is NOT an HPR-02 security PASS and must never be used as
release evidence.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from foq6 import process_lock as process_lock_module
from foq6.process_lock import RuntimeProcessLock


_ACTOR = r"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

root = Path(sys.argv[1])
ready = root / "victim-validation-complete"
done = root / "actor-complete"
data = root / "data"
parked = root / "data-original-parked"
target = root / "external-target"
error_path = root / "actor-error"

try:
    deadline = time.monotonic() + 15
    while not ready.exists():
        if time.monotonic() >= deadline:
            raise TimeoutError("RED_CONTROL_WAIT_FOR_VICTIM_TIMEOUT")
        time.sleep(0.005)

    original_id = [os.stat(data).st_dev, os.stat(data).st_ino]
    os.replace(data, parked)

    env = os.environ.copy()
    env["HPR02_RED_LINK"] = str(data)
    env["HPR02_RED_TARGET"] = str(target)
    result = subprocess.run(
        [
            "pwsh", "-NoProfile", "-Command",
            "New-Item -ItemType Junction -Path $env:HPR02_RED_LINK "
            "-Target $env:HPR02_RED_TARGET | Out-Null",
        ],
        env=env, capture_output=True, text=True, timeout=10,
    )
    if result.returncode:
        raise RuntimeError(
            "RED_CONTROL_JUNCTION_CREATE_FAILED: "
            + result.stdout + " " + result.stderr
        )
    if not os.path.samefile(data, target):
        raise RuntimeError("RED_CONTROL_JUNCTION_TARGET_MISMATCH")

    payload = {
        "status": "JUNCTION_INSTALLED",
        "original_directory_id": original_id,
        "parked_directory_id": [os.stat(parked).st_dev, os.stat(parked).st_ino],
        "external_target_id": [os.stat(target).st_dev, os.stat(target).st_ino],
        "visible_data_path_is_external_target": os.path.samefile(data, target),
    }
    done.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
    print("HPR02_RED_CONTROL_ACTOR_DONE", flush=True)
except BaseException as exc:
    error_path.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
    raise
"""


class HPR02IndependentRedControl(unittest.TestCase):
    def test_historical_path_open_is_detected_through_parent_junction(self):
        if os.name != "nt":
            self.skipTest("HPR-02 red-control requires Windows junction semantics")

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr02-red-control-"))
        data = root / "data"
        target = root / "external-target"
        parked = root / "data-original-parked"
        data.mkdir()
        target.mkdir()

        sentinel = target / "sentinel.bin"
        sentinel_bytes = b"HPR02-RED-CONTROL-SENTINEL\x00" * 16
        sentinel.write_bytes(sentinel_bytes)
        sentinel_before = hashlib.sha256(sentinel_bytes).hexdigest()
        original_id = [os.stat(data).st_dev, os.stat(data).st_ino]

        ready = root / "victim-validation-complete"
        done = root / "actor-complete"
        actor = subprocess.Popen(
            [sys.executable, "-c", _ACTOR, str(root)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        lock = RuntimeProcessLock(data)
        original_guard = process_lock_module._reject_unsafe_lock_path
        calls = {"count": 0}
        evidence = {
            "contract": "HPR-02-independent-red-control-v0.1",
            "classification_semantics": (
                "PASS means the probe detected the historical vulnerable redirect; "
                "this is not an HPR-02 security PASS"
            ),
            "repository_fixture_only": True,
            "root": str(root),
            "victim_pid": os.getpid(),
            "original_directory_id_before_race": original_id,
            "sentinel_sha256_before": sentinel_before,
        }
        actor_out = ""
        actor_err = ""
        acquired = False

        def barrier_after_real_validation(path):
            result = original_guard(path)
            calls["count"] += 1
            if calls["count"] == 1:
                ready.write_text("VALIDATION_COMPLETE", encoding="ascii")
                deadline = time.monotonic() + 18
                while not done.exists():
                    if actor.poll() is not None:
                        out, err = actor.communicate(timeout=2)
                        raise AssertionError(
                            "RED_CONTROL_ACTOR_EXITED: "
                            + json.dumps({
                                "returncode": actor.returncode,
                                "stdout": out,
                                "stderr": err,
                            })
                        )
                    if time.monotonic() >= deadline:
                        raise TimeoutError("RED_CONTROL_ACTOR_BARRIER_TIMEOUT")
                    time.sleep(0.005)
            return result

        try:
            with patch.object(
                process_lock_module,
                "_reject_unsafe_lock_path",
                side_effect=barrier_after_real_validation,
            ):
                lock.acquire()
                acquired = True

            actor_out, actor_err = actor.communicate(timeout=12)
            self.assertEqual(actor.returncode, 0, actor_out + actor_err)
            self.assertIn("HPR02_RED_CONTROL_ACTOR_DONE", actor_out)
            actor_record = json.loads(done.read_text(encoding="utf-8"))
            evidence["actor"] = actor_record

            self.assertEqual(
                actor_record["original_directory_id"],
                actor_record["parked_directory_id"],
            )
            self.assertNotEqual(
                actor_record["original_directory_id"],
                actor_record["external_target_id"],
            )
            self.assertTrue(actor_record["visible_data_path_is_external_target"])

            external_lock = target / ".foq6.runtime.lock"
            evidence["production_acquire_returned"] = acquired
            evidence["external_lock_exists_before_release"] = external_lock.exists()
            evidence["external_lock_size_before_release"] = (
                external_lock.stat().st_size if external_lock.exists() else None
            )
            sentinel_after = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            evidence["sentinel_sha256_after"] = sentinel_after
            evidence["sentinel_unchanged"] = sentinel.read_bytes() == sentinel_bytes
            evidence["external_lock_exists_after_release"] = None

            # This is the expected red-control observation for the historical
            # path-based implementation: acquisition succeeds through junction.
            self.assertTrue(
                external_lock.exists(),
                "RED_CONTROL_NOT_DETECTED: production acquisition did not create "
                "the external lock leaf through the forced junction.",
            )
            self.assertEqual(sentinel_after, sentinel_before)
            self.assertTrue(evidence["sentinel_unchanged"])

            lock.release()
            evidence["external_lock_exists_after_release"] = external_lock.exists()
            self.assertTrue(evidence["external_lock_exists_after_release"])
            evidence["result"] = "RED_CONTROL_DETECTED_REDIRECT"
        except BaseException as exc:
            evidence["result"] = "RED_CONTROL_INCONCLUSIVE_OR_NOT_DETECTED"
            evidence["exception_type"] = type(exc).__name__
            evidence["exception"] = repr(exc)
            if actor.poll() is not None and not actor_out and not actor_err:
                try:
                    actor_out, actor_err = actor.communicate(timeout=2)
                except Exception:
                    pass
            evidence["actor_stdout"] = actor_out
            evidence["actor_stderr"] = actor_err
            raise
        finally:
            if lock.acquired:
                lock.release()
            if actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            if done.exists():
                try:
                    evidence["actor"] = json.loads(done.read_text(encoding="utf-8"))
                except Exception:
                    pass
            evidence["actor_returncode"] = actor.returncode
            evidence["actor_error"] = (
                (root / "actor-error").read_text(encoding="utf-8")
                if (root / "actor-error").exists() else None
            )
            evidence["sentinel_sha256_final"] = (
                hashlib.sha256(sentinel.read_bytes()).hexdigest()
                if sentinel.exists() else None
            )
            (root / "HPR02_INDEPENDENT_RED_CONTROL_EVIDENCE.json").write_text(
                json.dumps(evidence, indent=2, sort_keys=True),
                encoding="utf-8",
            )
            print("HPR02_RED_CONTROL_EVIDENCE=" + str(
                root / "HPR02_INDEPENDENT_RED_CONTROL_EVIDENCE.json"
            ))


if __name__ == "__main__":
    unittest.main(verbosity=2)
