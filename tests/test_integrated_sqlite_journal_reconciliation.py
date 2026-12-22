"""Real SQLite/journal cross-store crash tests under one continuous lease.

All data is synthetic and isolated in TemporaryDirectory. The child owns one
RuntimeProcessLock from journal creation through the fault boundary. The oracle
is read-only and never repairs either store.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from foq6.process_lock import RuntimeProcessLock
from foq6.updater_journal_store import inspect_journal_recovery, write_journal_atomic


def base_record(state="LEASED", sequence=0):
    return {
        "schema_version": "0.1",
        "transaction_id": "cross-store-tx-001",
        "state": state,
        "source_version": "1.0.0",
        "target_version": "1.1.0",
        "previous_active_path": r"C:\FOQ-6\versions\1.0.0",
        "candidate_active_path": r"C:\FOQ-6\versions\1.1.0",
        "created_at": "2026-12-19T02:00:00Z",
        "updated_at": "2026-12-19T02:00:00Z" if sequence == 0 else "2026-12-19T02:01:00Z",
        "sequence": sequence,
    }


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def cross_store_oracle(journal, committed_marker, pending_count, integrity):
    """Pure observation classifier; no state mutation or recovery action."""
    if integrity != "ok" or journal.get("journal_valid") is not True:
        return "BLOCKED"
    if pending_count:
        return "RECOVERY_REQUIRED"
    state = journal["record_state"]
    marker = committed_marker
    if state == "LEASED" and marker is None:
        return "CONSISTENT"
    if state == "LEASED" and marker == "PREFLIGHT_OK":
        return "RECOVERY_REQUIRED"
    if state == "PREFLIGHT_OK" and marker == "PREFLIGHT_OK":
        return "CONSISTENT"
    if state == "PREFLIGHT_OK" and marker is None:
        return "CONFLICT"
    return "BLOCKED"


CHILD = r'''
import json, os, sqlite3, sys, time
from pathlib import Path
from foq6.process_lock import RuntimeProcessLock
from foq6.updater_journal_store import write_journal_atomic

root = Path(sys.argv[1])
mode = sys.argv[2]
journal_path = root / "transaction.json"
db_path = root / "state.sqlite3"
marker_path = root / "phase.json"

def pause(phase):
    marker_path.write_text(json.dumps({"phase": phase, "pid": os.getpid()}), encoding="utf-8")
    while True:
        time.sleep(0.05)

with RuntimeProcessLock(root) as lease:
    write_journal_atomic(journal_path, json.loads(sys.argv[3]),
                         data_directory=root, lifecycle_lease=lease)
    db = sqlite3.connect(db_path)
    try:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA synchronous=FULL")
        db.execute("CREATE TABLE IF NOT EXISTS updater_markers (transaction_id TEXT PRIMARY KEY, state TEXT NOT NULL)")
        db.commit()
        if mode == "sqlite_commit_before_journal":
            db.execute("BEGIN IMMEDIATE")
            db.execute("INSERT INTO updater_markers VALUES (?, ?)", ("cross-store-tx-001", "PREFLIGHT_OK"))
            db.commit()
            pause("SQLITE_COMMITTED_BEFORE_JOURNAL_TRANSITION")
        elif mode == "journal_before_sqlite_commit":
            next_record = json.loads(sys.argv[4])
            write_journal_atomic(journal_path, next_record,
                                 data_directory=root, lifecycle_lease=lease)
            db.execute("BEGIN IMMEDIATE")
            db.execute("INSERT INTO updater_markers VALUES (?, ?)", ("cross-store-tx-001", "PREFLIGHT_OK"))
            pause("JOURNAL_PUBLISHED_BEFORE_SQLITE_COMMIT")
    finally:
        db.close()
'''


class IntegratedSQLiteJournalReconciliationTests(unittest.TestCase):
    def _wait_for_phase(self, marker, child):
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if marker.is_file():
                return json.loads(marker.read_text(encoding="utf-8"))
            if child.poll() is not None:
                out, err = child.communicate()
                self.fail(f"child exited before phase marker ({child.returncode}): {out}\n{err}")
            time.sleep(0.02)
        self.fail("timed out waiting for child phase marker")

    def _run_scenario(self, mode, expected_phase, expected_journal_state, expected_marker, expected_classification):
        with tempfile.TemporaryDirectory(prefix="foq6-cross-store-") as folder:
            root = Path(folder)
            journal_path = root / "transaction.json"
            db_path = root / "state.sqlite3"
            initial = base_record()
            advanced = base_record("PREFLIGHT_OK", 1)
            child = subprocess.Popen(
                [sys.executable, "-c", CHILD, str(root), mode,
                 json.dumps(initial), json.dumps(advanced)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            try:
                phase = self._wait_for_phase(root / "phase.json", child)
                self.assertEqual(phase["phase"], expected_phase)
                child.terminate()
                out, err = child.communicate(timeout=15)
                self.assertNotEqual(child.returncode, 0, (out, err))

                # Snapshot store files before any SQLite reopen/recovery.
                snapshots = {}
                for p in (journal_path, db_path, Path(str(db_path) + "-wal"), Path(str(db_path) + "-shm")):
                    if p.exists():
                        snapshots[p.name] = (p.stat().st_size, digest(p))

                with RuntimeProcessLock(root) as lease:
                    inventory = inspect_journal_recovery(
                        journal_path, data_directory=root, lifecycle_lease=lease
                    )
                    self.assertIsNone(inventory["selected_candidate"])
                    self.assertEqual(inventory["status"], "READY")
                    record = json.loads(journal_path.read_text(encoding="utf-8"))
                    db = sqlite3.connect(db_path)
                    try:
                        integrity = db.execute("PRAGMA integrity_check").fetchone()[0]
                        rows = db.execute(
                            "SELECT state FROM updater_markers WHERE transaction_id=?",
                            ("cross-store-tx-001",),
                        ).fetchall()
                        marker = rows[0][0] if rows else None
                    finally:
                        db.close()

                    observed = dict(inventory)
                    observed["record_state"] = record["state"]
                    classification = cross_store_oracle(
                        observed, marker, len(inventory["pending_files"]), integrity
                    )
                    self.assertEqual(record["state"], expected_journal_state)
                    self.assertEqual(marker, expected_marker)
                    self.assertEqual(classification, expected_classification)

                    # Repeated inventory is observational only.
                    again = inspect_journal_recovery(
                        journal_path, data_directory=root, lifecycle_lease=lease
                    )
                    third = inspect_journal_recovery(
                        journal_path, data_directory=root, lifecycle_lease=lease
                    )
                    self.assertEqual(inventory, again)
                    self.assertEqual(again, third)

                # Journal bytes must remain unchanged by inventory. SQLite may
                # perform native WAL recovery on open; journal evidence must not.
                self.assertEqual(snapshots["transaction.json"], (
                    journal_path.stat().st_size, digest(journal_path)
                ))
            finally:
                if child.poll() is None:
                    child.kill()
                    child.communicate(timeout=10)

    def test_sqlite_commit_then_crash_before_journal_transition_is_recovery_required(self):
        self._run_scenario(
            "sqlite_commit_before_journal",
            "SQLITE_COMMITTED_BEFORE_JOURNAL_TRANSITION",
            "LEASED", "PREFLIGHT_OK", "RECOVERY_REQUIRED",
        )

    def test_journal_transition_then_crash_before_sqlite_commit_is_conflict(self):
        self._run_scenario(
            "journal_before_sqlite_commit",
            "JOURNAL_PUBLISHED_BEFORE_SQLITE_COMMIT",
            "PREFLIGHT_OK", None, "CONFLICT",
        )


    def test_corrupt_sqlite_database_is_blocked_and_preserved_without_recovery(self):
        with tempfile.TemporaryDirectory(prefix="foq6-corrupt-sqlite-") as folder:
            root = Path(folder)
            journal_path = root / "transaction.json"
            db_path = root / "state.sqlite3"
            with RuntimeProcessLock(root) as lease:
                write_journal_atomic(
                    journal_path, base_record(),
                    data_directory=root, lifecycle_lease=lease,
                )
                db_path.write_bytes(b"FOQ6-SYNTHETIC-CORRUPT-SQLITE-NOT-A-DATABASE\\x00\\xff")
                before = (db_path.stat().st_size, digest(db_path))
                inventory = inspect_journal_recovery(
                    journal_path, data_directory=root, lifecycle_lease=lease
                )
                self.assertEqual(inventory["status"], "READY")
                self.assertIsNone(inventory["selected_candidate"])

                integrity = "error"
                db = sqlite3.connect(db_path)
                try:
                    with self.assertRaises(sqlite3.DatabaseError):
                        db.execute("PRAGMA integrity_check").fetchone()
                except sqlite3.DatabaseError:
                    integrity = "error"
                finally:
                    db.close()

                observed = dict(inventory)
                observed["record_state"] = base_record()["state"]
                classification = cross_store_oracle(
                    observed, None, len(inventory["pending_files"]), integrity
                )
                self.assertEqual(classification, "BLOCKED")
                self.assertEqual(before, (db_path.stat().st_size, digest(db_path)))
                self.assertFalse(Path(str(db_path) + "-wal").exists())
                self.assertFalse(Path(str(db_path) + "-shm").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
