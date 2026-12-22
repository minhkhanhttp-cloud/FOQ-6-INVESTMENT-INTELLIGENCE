"""Journal publication crash tests using real child-process termination.

Fault hooks are monkeypatched only inside the disposable child process. No
production module or public API is changed. All records are synthetic.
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

from foq6.process_lock import RuntimeProcessLock
from foq6.updater_journal_store import (
    JournalPersistenceError,
    inspect_journal_recovery,
    write_journal_atomic,
)


def record(state="LEASED", sequence=0):
    return {
        "schema_version": "0.1",
        "transaction_id": "integrated-crash-tx",
        "state": state,
        "source_version": "1.0.0",
        "target_version": "1.1.0",
        "previous_active_path": r"C:\FOQ-6\versions\1.0.0",
        "candidate_active_path": r"C:\FOQ-6\versions\1.1.0",
        "created_at": "2026-12-19T02:00:00Z",
        "updated_at": "2026-12-19T02:00:00Z" if sequence == 0 else "2026-12-19T02:01:00Z",
        "sequence": sequence,
    }


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def classify_cross_store(*, journal_state, journal_tx, sqlite_tx, sqlite_committed, pending_count, integrity):
    """Read-only test oracle. It returns a label, never a recovery action."""
    if integrity != "ok" or journal_state is None:
        return "BLOCKED"
    if pending_count:
        return "RECOVERY_REQUIRED"
    if sqlite_committed and journal_tx != sqlite_tx:
        return "CONFLICT"
    if journal_state == "COMMITTED" and not sqlite_committed:
        return "CONFLICT"
    if sqlite_committed and journal_state != "COMMITTED":
        return "RECOVERY_REQUIRED"
    if journal_tx != sqlite_tx:
        return "CONFLICT"
    return "CONSISTENT"


CHILD = r'''
import json, os, sys, time, tempfile
from pathlib import Path
from unittest.mock import patch
from foq6.process_lock import RuntimeProcessLock
from foq6 import updater_journal_store as store

root = Path(sys.argv[1])
target = root / "transaction.json"
mode = sys.argv[2]
marker = root / "phase.json"

def pause(phase, extra=None):
    data = {"phase": phase, "pid": os.getpid()}
    if extra:
        data.update(extra)
    marker.write_text(json.dumps(data), encoding="utf-8")
    while True:
        time.sleep(0.05)

with RuntimeProcessLock(root) as lease:
    if mode == "pending_created":
        original = tempfile.mkstemp
        def hooked_mkstemp(*args, **kwargs):
            result = original(*args, **kwargs)
            pause("PENDING_CREATED_BEFORE_WRITE", {"pending": result[1]})
            return result
        with patch("foq6.updater_journal_store.tempfile.mkstemp", side_effect=hooked_mkstemp):
            store.write_journal_atomic(target, json.loads(sys.argv[3]),
                data_directory=root, lifecycle_lease=lease)
    elif mode == "after_file_fsync":
        original = os.fsync
        def hooked_fsync(fd):
            result = original(fd)
            pause("FILE_FSYNC_COMPLETED_BEFORE_READBACK")
            return result
        with patch("foq6.updater_journal_store.os.fsync", side_effect=hooked_fsync):
            store.write_journal_atomic(target, json.loads(sys.argv[3]),
                data_directory=root, lifecycle_lease=lease)
    elif mode == "before_replace":
        original = os.replace
        def hooked_replace(src, dst):
            pause("FLUSHED_AND_READBACK_VALIDATED_BEFORE_REPLACE",
                  {"pending": str(src), "target": str(dst)})
            return original(src, dst)
        with patch("foq6.updater_journal_store.os.replace", side_effect=hooked_replace):
            store.write_journal_atomic(target, json.loads(sys.argv[3]),
                data_directory=root, lifecycle_lease=lease)
    elif mode == "after_replace":
        original = os.replace
        def hooked_replace(src, dst):
            result = original(src, dst)
            pause("AFTER_REPLACE_BEFORE_POST_VERIFY", {"target": str(dst)})
            return result
        with patch("foq6.updater_journal_store.os.replace", side_effect=hooked_replace):
            store.write_journal_atomic(target, json.loads(sys.argv[3]),
                data_directory=root, lifecycle_lease=lease)
'''


class IntegratedJournalCrashTests(unittest.TestCase):
    def _wait_marker(self, marker, child):
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if marker.is_file():
                return json.loads(marker.read_text(encoding="utf-8"))
            if child.poll() is not None:
                out, err = child.communicate()
                self.fail(f"child exited before fault marker: {child.returncode}\n{out}\n{err}")
            time.sleep(0.02)
        self.fail("timed out waiting for deterministic journal fault marker")

    def _run_crash(self, mode, expected_phase, expected_state, expect_pending):
        with tempfile.TemporaryDirectory(prefix="foq6-journal-crash-") as folder:
            root = Path(folder)
            target = root / "transaction.json"
            with RuntimeProcessLock(root) as lease:
                write_journal_atomic(target, record(), data_directory=root, lifecycle_lease=lease)

            child = subprocess.Popen(
                [sys.executable, "-c", CHILD, str(root), mode,
                 json.dumps(record("PREFLIGHT_OK", 1))],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            try:
                phase = self._wait_marker(root / "phase.json", child)
                self.assertEqual(phase["phase"], expected_phase)
                child.terminate()
                child.communicate(timeout=15)
                self.assertNotEqual(child.returncode, 0)

                # Capture all journal artifacts before read-only inventory.
                inventory = []
                for path in sorted(root.glob("transaction.json*")) + sorted(root.glob(".transaction.json.*.pending")):
                    if path.is_file():
                        inventory.append({"name": path.name, "size": path.stat().st_size, "sha256": sha256(path)})
                self.assertTrue(inventory)
                if expect_pending:
                    self.assertTrue(any(item["name"].endswith(".pending") for item in inventory))
                with RuntimeProcessLock(root) as lease:
                    first = inspect_journal_recovery(
                        target, data_directory=root, lifecycle_lease=lease
                    )
                    second = inspect_journal_recovery(
                        target, data_directory=root, lifecycle_lease=lease
                    )
                    third = inspect_journal_recovery(
                        target, data_directory=root, lifecycle_lease=lease
                    )
                self.assertEqual(first, second)
                self.assertEqual(second, third)
                self.assertEqual(first["selected_candidate"], None)
                self.assertEqual(first["status"], "PENDING_RECOVERY_REQUIRED" if expect_pending else "READY")
                current = json.loads(target.read_text(encoding="utf-8"))
                self.assertEqual(current["state"], expected_state)
                after = []
                for path in sorted(root.glob("transaction.json*")) + sorted(root.glob(".transaction.json.*.pending")):
                    if path.is_file():
                        after.append({"name": path.name, "size": path.stat().st_size, "sha256": sha256(path)})
                self.assertEqual(inventory, after, "read-only inventory changed journal evidence")
            finally:
                if child.poll() is None:
                    child.kill()
                    child.communicate(timeout=10)

    def test_termination_immediately_after_file_fsync_preserves_pending_evidence(self):
        self._run_crash(
            "after_file_fsync",
            "FILE_FSYNC_COMPLETED_BEFORE_READBACK",
            "LEASED",
            True,
        )

    def test_termination_after_pending_creation_preserves_partial_file(self):
        self._run_crash("pending_created", "PENDING_CREATED_BEFORE_WRITE", "LEASED", True)

    def test_termination_after_flush_and_readback_before_replace_preserves_valid_pending(self):
        self._run_crash("before_replace", "FLUSHED_AND_READBACK_VALIDATED_BEFORE_REPLACE", "LEASED", True)

    def test_termination_after_replace_keeps_published_generation_and_inventory_is_idempotent(self):
        self._run_crash("after_replace", "AFTER_REPLACE_BEFORE_POST_VERIFY", "PREFLIGHT_OK", False)

    def test_cross_store_oracle_is_fail_closed(self):
        self.assertEqual(classify_cross_store(
            journal_state="COMMITTED", journal_tx="tx1", sqlite_tx="tx1",
            sqlite_committed=True, pending_count=0, integrity="ok"), "CONSISTENT")
        self.assertEqual(classify_cross_store(
            journal_state="LEASED", journal_tx="tx1", sqlite_tx="tx1",
            sqlite_committed=True, pending_count=0, integrity="ok"), "RECOVERY_REQUIRED")
        self.assertEqual(classify_cross_store(
            journal_state="COMMITTED", journal_tx="tx1", sqlite_tx="tx2",
            sqlite_committed=True, pending_count=0, integrity="ok"), "CONFLICT")
        self.assertEqual(classify_cross_store(
            journal_state="LEASED", journal_tx="tx1", sqlite_tx="tx1",
            sqlite_committed=False, pending_count=1, integrity="ok"), "RECOVERY_REQUIRED")
        self.assertEqual(classify_cross_store(
            journal_state="LEASED", journal_tx="tx1", sqlite_tx="tx1",
            sqlite_committed=False, pending_count=0, integrity="corrupt"), "BLOCKED")


    def test_multiple_valid_pending_generations_are_inventory_only_and_block_writes(self):
        import hashlib
        from foq6.updater_journal_store import _canonical_bytes, _with_checksum

        with tempfile.TemporaryDirectory(prefix="foq6-multiple-pending-") as folder:
            root = Path(folder)
            target = root / "transaction.json"
            with RuntimeProcessLock(root) as lease:
                write_journal_atomic(target, record(), data_directory=root, lifecycle_lease=lease)

            pending_records = [
                record("PREFLIGHT_OK", 1),
                dict(record("PREFLIGHT_OK", 1), transaction_id="integrated-crash-tx-other"),
            ]
            pending_paths = [
                root / ".transaction.json.generation-a.pending",
                root / ".transaction.json.generation-b.pending",
            ]
            for pending_path, value in zip(pending_paths, pending_records):
                pending_path.write_bytes(_canonical_bytes(_with_checksum(value)))

            def snapshot(item):
                data = item.read_bytes()
                return (len(data), hashlib.sha256(data).hexdigest())

            before = {item.name: snapshot(item) for item in [target, *pending_paths]}
            with RuntimeProcessLock(root) as lease:
                first = inspect_journal_recovery(target, data_directory=root, lifecycle_lease=lease)
                second = inspect_journal_recovery(target, data_directory=root, lifecycle_lease=lease)
                self.assertEqual(first, second)
                self.assertEqual(first["status"], "PENDING_RECOVERY_REQUIRED")
                self.assertIsNone(first["selected_candidate"])
                self.assertEqual(
                    [item["name"] for item in first["pending_files"]],
                    [item.name for item in sorted(pending_paths, key=lambda item: item.name.casefold())],
                )
                self.assertTrue(all(item["valid_journal"] for item in first["pending_files"]))
                with self.assertRaisesRegex(JournalPersistenceError, "PENDING_RECOVERY_REQUIRED"):
                    write_journal_atomic(
                        target, record("PREFLIGHT_OK", 1),
                        data_directory=root, lifecycle_lease=lease,
                    )
            after = {item.name: snapshot(item) for item in [target, *pending_paths]}
            self.assertEqual(before, after, "inspection or blocked writer changed recovery evidence")


if __name__ == "__main__":
    unittest.main(verbosity=2)
