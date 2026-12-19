"""Process-crash tests for updater-journal publication and recovery inventory.

These tests terminate a child process at journal write/publish boundaries. They
verify process-level recovery semantics only; they do not simulate power loss or
prove NTFS/device-cache durability.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from foq6.process_lock import RuntimeProcessLock
from foq6.updater_journal_store import (
    inspect_journal_recovery,
    write_journal_atomic,
)


def _record(state: str, sequence: int, updated_at: str) -> dict:
    return {
        "schema_version": "0.1",
        "transaction_id": "tx-crash-001",
        "state": state,
        "source_version": "1.0.0",
        "target_version": "1.1.0",
        "previous_active_path": r"C:\\FOQ-6\\versions\\1.0.0",
        "candidate_active_path": r"C:\\FOQ-6\\versions\\1.1.0",
        "created_at": "2026-12-19T02:00:00Z",
        "updated_at": updated_at,
        "sequence": sequence,
    }


_CHILD = r"""
import json
import os
import sys
from pathlib import Path

from foq6.process_lock import RuntimeProcessLock
import foq6.updater_journal_store as store

root = Path(sys.argv[1])
target = Path(sys.argv[2])
phase = sys.argv[3]
candidate = json.loads(sys.argv[4])

with RuntimeProcessLock(root) as lease:
    # Install the fault only after the lifecycle lease is acquired, so the
    # injection cannot terminate during lock setup rather than journal I/O.
    if phase == "partial_write":
        real_fdopen = os.fdopen

        class CrashAfterPartialWrite:
            def __init__(self, stream):
                self.stream = stream

            def __enter__(self):
                self.stream.__enter__()
                return self

            def __exit__(self, exc_type, exc, tb):
                return self.stream.__exit__(exc_type, exc, tb)

            def write(self, payload):
                self.stream.write(payload[:max(1, len(payload) // 2)])
                self.stream.flush()
                os._exit(71)

            def flush(self):
                return self.stream.flush()

            def fileno(self):
                return self.stream.fileno()

        def crash_fdopen(fd, mode, closefd=True):
            return CrashAfterPartialWrite(real_fdopen(fd, mode, closefd=closefd))

        os.fdopen = crash_fdopen
    elif phase == "before_file_fsync":
        os.fsync = lambda _fd: os._exit(72)
    elif phase == "before_replace":
        os.replace = lambda _source, _target: os._exit(73)
    elif phase == "after_replace":
        real_replace = os.replace

        def replace_then_crash(source, destination):
            real_replace(source, destination)
            os._exit(74)

        os.replace = replace_then_crash
    else:
        raise SystemExit("unknown crash phase")

    store.write_journal_atomic(
        target,
        candidate,
        data_directory=root,
        lifecycle_lease=lease,
    )
"""


class UpdaterJournalProcessCrashTests(unittest.TestCase):
    def _start_from_leased_generation(self, root: Path, target: Path) -> bytes:
        with RuntimeProcessLock(root) as lease:
            write_journal_atomic(
                target,
                _record("LEASED", 0, "2026-12-19T02:00:00Z"),
                data_directory=root,
                lifecycle_lease=lease,
            )
        return target.read_bytes()

    def _crash_writer(self, root: Path, target: Path, phase: str, exit_code: int) -> None:
        candidate = _record("PREFLIGHT_OK", 1, "2026-12-19T02:01:00Z")
        completed = subprocess.run(
            [
                sys.executable,
                "-c",
                _CHILD,
                str(root),
                str(target),
                phase,
                json.dumps(candidate),
            ],
            cwd=Path(__file__).resolve().parents[1],
            check=False,
            timeout=20,
        )
        self.assertEqual(completed.returncode, exit_code)

    def _inspect(self, root: Path, target: Path) -> dict:
        with RuntimeProcessLock(root) as lease:
            return inspect_journal_recovery(
                target,
                data_directory=root,
                lifecycle_lease=lease,
            )

    def test_process_crash_during_partial_temp_write_preserves_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            target = root / "transaction.json"
            original = self._start_from_leased_generation(root, target)

            self._crash_writer(root, target, "partial_write", 71)

            pending = list(root.glob(".transaction.json.*.pending"))
            self.assertEqual(len(pending), 1)
            pending_before = pending[0].read_bytes()
            self.assertLess(len(pending_before), 500)
            result = self._inspect(root, target)

            self.assertEqual(result["status"], "PENDING_RECOVERY_REQUIRED")
            self.assertTrue(result["journal_valid"])
            self.assertFalse(result["pending_files"][0]["valid_journal"])
            self.assertIsNone(result["selected_candidate"])
            self.assertEqual(target.read_bytes(), original)
            self.assertEqual(pending[0].read_bytes(), pending_before)

    def test_process_crash_before_file_fsync_keeps_complete_pending_unselected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            target = root / "transaction.json"
            original = self._start_from_leased_generation(root, target)

            self._crash_writer(root, target, "before_file_fsync", 72)

            pending = list(root.glob(".transaction.json.*.pending"))
            self.assertEqual(len(pending), 1)
            pending_before = pending[0].read_bytes()
            result = self._inspect(root, target)

            self.assertEqual(result["status"], "PENDING_RECOVERY_REQUIRED")
            self.assertTrue(result["pending_files"][0]["valid_journal"])
            self.assertIsNone(result["selected_candidate"])
            self.assertEqual(target.read_bytes(), original)
            self.assertEqual(pending[0].read_bytes(), pending_before)

    def test_process_crash_before_replace_keeps_old_target_and_valid_pending(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            target = root / "transaction.json"
            original = self._start_from_leased_generation(root, target)

            self._crash_writer(root, target, "before_replace", 73)

            pending = list(root.glob(".transaction.json.*.pending"))
            self.assertEqual(len(pending), 1)
            pending_before = pending[0].read_bytes()
            result = self._inspect(root, target)

            self.assertEqual(result["status"], "PENDING_RECOVERY_REQUIRED")
            self.assertTrue(result["journal_valid"])
            self.assertTrue(result["pending_files"][0]["valid_journal"])
            self.assertIsNone(result["selected_candidate"])
            self.assertEqual(target.read_bytes(), original)
            self.assertEqual(pending[0].read_bytes(), pending_before)

    def test_process_crash_immediately_after_replace_leaves_new_valid_generation(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            target = root / "transaction.json"
            self._start_from_leased_generation(root, target)

            self._crash_writer(root, target, "after_replace", 74)

            self.assertEqual(list(root.glob(".transaction.json.*.pending")), [])
            result = self._inspect(root, target)
            published = json.loads(target.read_text(encoding="utf-8"))

            self.assertEqual(result["status"], "READY")
            self.assertTrue(result["journal_valid"])
            self.assertIsNone(result["selected_candidate"])
            self.assertEqual(published["state"], "PREFLIGHT_OK")
            self.assertEqual(published["sequence"], 1)


if __name__ == "__main__":
    unittest.main()
