import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from foq6.process_lock import RuntimeAlreadyActive, RuntimeProcessLock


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
            code = (
                "import sys; from foq6.process_lock import RuntimeProcessLock, RuntimeAlreadyActive; "
                "lock=RuntimeProcessLock(sys.argv[1]); "
                "try_acquire=True; "
                "exec('try:\\n lock.acquire()\\nexcept RuntimeAlreadyActive:\\n print(\'LOCK_HELD\')\\n sys.exit(3)')"
            )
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

    def test_same_object_acquire_is_idempotent(self):
        with tempfile.TemporaryDirectory() as folder:
            lock = RuntimeProcessLock(folder)
            lock.acquire()
            lock.acquire()
            self.assertTrue(lock.acquired)
            lock.release()
            lock.release()


if __name__ == "__main__":
    unittest.main()
