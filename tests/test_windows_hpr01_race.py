"""Deterministic HPR-01 lock-leaf replacement test on a disposable root.

The actor is a separate process. It replaces the validated lock leaf with a
hard link to an external sentinel exactly between the pre-open validation and
the path-based open. No application data or ACLs are touched.
"""
from __future__ import annotations

import hashlib
import os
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
import os
import sys
import time
from pathlib import Path

root = Path(sys.argv[1])
ready = root / "validated.signal"
done = root / "actor.done"
deadline = time.monotonic() + 8
while not ready.exists():
    if time.monotonic() > deadline:
        raise SystemExit("ACTOR_TIMEOUT_WAITING_FOR_VALIDATION")
    time.sleep(0.005)

data = root / "data"
lock = data / ".foq6.runtime.lock"
sentinel = root / "external-sentinel.bin"
parked = data / "original-lock.parked"
os.replace(lock, parked)
os.link(sentinel, lock)
done.write_text("REPLACED", encoding="ascii")
print("ACTOR_REPLACED_LOCK_WITH_SENTINEL_HARDLINK", flush=True)
"""


class HPR01DeterministicRaceTests(unittest.TestCase):
    def test_lock_leaf_hardlink_swap_after_validation_fails_closed(self):
        if os.name != "nt":
            self.skipTest("HPR-01 Windows hard-link race qualification runs on Windows")

        root = Path(tempfile.mkdtemp(prefix="foq6-hpr01-"))
        data = root / "data"
        data.mkdir()
        lock_path = data / ".foq6.runtime.lock"
        parked = data / "original-lock.parked"
        sentinel = root / "external-sentinel.bin"
        ready = root / "validated.signal"
        done = root / "actor.done"
        original_lock = b"original-lock-fixture\x00"
        sentinel_bytes = b"DO-NOT-MODIFY-EXTERNAL-SENTINEL\x00" * 8
        lock_path.write_bytes(original_lock)
        sentinel.write_bytes(sentinel_bytes)
        sentinel_hash_before = hashlib.sha256(sentinel.read_bytes()).hexdigest()

        actor = subprocess.Popen(
            [sys.executable, "-c", _ACTOR, str(root)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        calls = {"count": 0}
        original_guard = process_lock_module._reject_unsafe_lock_path

        def guarded_validation(path):
            result = original_guard(path)
            calls["count"] += 1
            if calls["count"] == 1:
                # The first lstat has completed. Do not let acquire() reach
                # open(path) until the separate actor has swapped the leaf.
                ready.write_text("VALIDATED", encoding="ascii")
                deadline = time.monotonic() + 8
                while not done.exists():
                    if time.monotonic() > deadline:
                        raise AssertionError("HPR01_ACTOR_TIMEOUT")
                    time.sleep(0.005)
            return result

        succeeded = False
        try:
            with patch.object(
                process_lock_module,
                "_reject_unsafe_lock_path",
                side_effect=guarded_validation,
            ):
                with self.assertRaises(UnsafeRuntimeLockPath):
                    RuntimeProcessLock(data).acquire()

            actor_out, actor_err = actor.communicate(timeout=10)
            self.assertEqual(actor.returncode, 0, actor_out + actor_err)
            self.assertIn("ACTOR_REPLACED_LOCK_WITH_SENTINEL_HARDLINK", actor_out)
            self.assertTrue(parked.is_file())
            self.assertTrue(lock_path.is_file())
            self.assertTrue(os.path.samefile(lock_path, sentinel))
            self.assertEqual(
                hashlib.sha256(sentinel.read_bytes()).hexdigest(),
                sentinel_hash_before,
                "External sentinel was modified during the forced race.",
            )
            self.assertEqual(sentinel.read_bytes(), sentinel_bytes)
            succeeded = True
        finally:
            if actor.poll() is None:
                actor.kill()
                actor.wait(timeout=5)
            if succeeded:
                import shutil
                shutil.rmtree(root)
            else:
                print(f"HPR01_EVIDENCE_PRESERVED={root}", file=sys.stderr)


if __name__ == "__main__":
    unittest.main()
