import os
from unittest.mock import patch
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from foq6 import process_lock
from foq6.process_lock import RuntimeAlreadyActive, RuntimeProcessLock, UnsafeRuntimeLockPath


class RuntimeProcessLockTests(unittest.TestCase):
    def test_lock_can_be_acquired_and_released(self):
        with tempfile.TemporaryDirectory() as folder:
            lock = RuntimeProcessLock(folder)
            with lock:
                self.assertTrue(lock.acquired)
                self.assertTrue(lock.path.is_file())
            self.assertFalse(lock.acquired)
            with RuntimeProcessLock(folder):
                pass

    def test_lock_file_presence_alone_does_not_mean_active_process(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / ".foq6.runtime.lock"
            path.write_text("pid=99999999\n", encoding="ascii")
            with RuntimeProcessLock(folder):
                self.assertTrue(path.exists())

    def test_second_process_cannot_acquire_while_first_process_holds_lock(self):
        with tempfile.TemporaryDirectory() as folder:
            parent = RuntimeProcessLock(folder).acquire()
            code = """
import sys
from foq6.process_lock import RuntimeProcessLock, RuntimeAlreadyActive
lock = RuntimeProcessLock(sys.argv[1])
try:
    lock.acquire()
except RuntimeAlreadyActive:
    print("LOCK_HELD")
    sys.exit(3)
sys.exit(0)
"""
            child = subprocess.run(
                [sys.executable, "-c", code, folder],
                capture_output=True, text=True, check=False,
            )
            try:
                self.assertEqual(child.returncode, 3, child.stdout + child.stderr)
                self.assertIn("LOCK_HELD", child.stdout)
            finally:
                parent.release()

    def test_lock_is_released_by_operating_system_after_process_exit(self):
        with tempfile.TemporaryDirectory() as folder:
            code = (
                "import sys; from foq6.process_lock import RuntimeProcessLock; "
                "RuntimeProcessLock(sys.argv[1]).acquire()"
            )
            child = subprocess.run([sys.executable, "-c", code, folder], check=False)
            self.assertEqual(child.returncode, 0)
            with RuntimeProcessLock(folder):
                pass


    def test_symlink_lock_path_is_rejected_without_modifying_target(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            data = root / "data"
            data.mkdir()
            external = root / "external.txt"
            external.write_text("preserve-external-content", encoding="utf-8")
            lock_path = data / ".foq6.runtime.lock"
            try:
                lock_path.symlink_to(external)
            except (OSError, NotImplementedError):
                self.skipTest("Symlink creation is not available in this environment")
            with self.assertRaises(UnsafeRuntimeLockPath):
                RuntimeProcessLock(data).acquire()
            self.assertEqual(external.read_text(encoding="utf-8"), "preserve-external-content")

    def test_non_regular_lock_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            lock_path = Path(folder) / ".foq6.runtime.lock"
            lock_path.mkdir()
            with self.assertRaises(UnsafeRuntimeLockPath):
                RuntimeProcessLock(folder).acquire()
            self.assertTrue(lock_path.is_dir())


    def test_hard_link_lock_path_is_rejected_without_modifying_target(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            data = root / "data"
            data.mkdir()
            external = root / "external.txt"
            external.write_text("preserve-hardlink-target", encoding="utf-8")
            lock_path = data / ".foq6.runtime.lock"
            try:
                os.link(external, lock_path)
            except (OSError, NotImplementedError):
                self.skipTest("Hard links are not available in this environment")
            with self.assertRaises(UnsafeRuntimeLockPath):
                RuntimeProcessLock(data).acquire()
            self.assertEqual(external.read_text(encoding="utf-8"), "preserve-hardlink-target")


    def test_two_processes_racing_for_lease_have_exactly_one_winner(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            gate = root / "start.signal"
            code = """
import sys
import time
from pathlib import Path
from foq6.process_lock import RuntimeAlreadyActive, RuntimeProcessLock
root = Path(sys.argv[1])
gate = root / "start.signal"
print("READY", flush=True)
while not gate.exists():
    time.sleep(0.001)
try:
    with RuntimeProcessLock(root):
        print("ACQUIRED", flush=True)
        time.sleep(0.4)
except RuntimeAlreadyActive:
    print("BLOCKED", flush=True)
"""
            first = subprocess.Popen(
                [sys.executable, "-c", code, folder],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            second = subprocess.Popen(
                [sys.executable, "-c", code, folder],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            try:
                self.assertEqual(first.stdout.readline().strip(), "READY")
                self.assertEqual(second.stdout.readline().strip(), "READY")
                gate.write_text("go", encoding="ascii")
                first_out, first_err = first.communicate(timeout=10)
                second_out, second_err = second.communicate(timeout=10)
                self.assertEqual(first.returncode, 0, first_err)
                self.assertEqual(second.returncode, 0, second_err)
                outcomes = [line for output in (first_out, second_out) for line in output.splitlines()
                            if line in {"ACQUIRED", "BLOCKED"}]
                self.assertCountEqual(outcomes, ["ACQUIRED", "BLOCKED"])
            finally:
                for child in (first, second):
                    if child.poll() is None:
                        child.kill()
                        child.wait(timeout=10)

    def test_lock_leaf_replacement_between_check_and_open_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            data = root / "data"
            data.mkdir()
            external = root / "external.txt"
            external.write_text("preserve-race-target", encoding="utf-8")
            probe = root / "hardlink-probe.txt"
            try:
                os.link(external, probe)
                probe.unlink()
            except (OSError, NotImplementedError):
                self.skipTest("Hard links are not available in this environment")

            lock_path = data / ".foq6.runtime.lock"
            original_open = process_lock._open_lock_file
            injected = {"value": False}

            def replace_before_open(file):
                if Path(file) == lock_path and not injected["value"]:
                    os.link(external, lock_path)
                    injected["value"] = True
                return original_open(file)

            with patch("foq6.process_lock._open_lock_file", side_effect=replace_before_open):
                with self.assertRaises(UnsafeRuntimeLockPath):
                    RuntimeProcessLock(data).acquire()
            self.assertTrue(injected["value"])
            self.assertEqual(external.read_text(encoding="utf-8"), "preserve-race-target")

    def test_same_object_acquire_is_idempotent(self):
        with tempfile.TemporaryDirectory() as folder:
            lock = RuntimeProcessLock(folder)
            lock.acquire()
            lock.acquire()
            self.assertTrue(lock.acquired)
            lock.release()
            lock.release()


    def test_release_keeps_persistent_lock_file_and_diagnostic_metadata(self):
        with tempfile.TemporaryDirectory() as folder:
            lock = RuntimeProcessLock(folder)
            lock.acquire()
            path = lock.path
            self.assertTrue(lock.acquired)
            lock.release()
            self.assertFalse(lock.acquired)
            self.assertTrue(path.is_file())
            self.assertIn("pid=", path.read_text(encoding="ascii"))

    def test_another_process_can_acquire_after_owner_releases(self):
        with tempfile.TemporaryDirectory() as folder:
            parent = RuntimeProcessLock(folder).acquire()
            parent.release()
            code = """
import sys
from foq6.process_lock import RuntimeProcessLock
with RuntimeProcessLock(sys.argv[1]):
    print("LOCK_ACQUIRED")
"""
            child = subprocess.run(
                [sys.executable, "-c", code, folder],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(child.returncode, 0, child.stdout + child.stderr)
            self.assertIn("LOCK_ACQUIRED", child.stdout)
            self.assertTrue((Path(folder) / ".foq6.runtime.lock").is_file())



if __name__ == "__main__":
    unittest.main()
