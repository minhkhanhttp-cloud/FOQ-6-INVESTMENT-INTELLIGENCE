import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from foq6.updater_journal_store import (
    JournalPersistenceError,
    write_journal_atomic,
)


def journal(state="LEASED", sequence=0, **extra):
    value = {
        "schema_version": "0.1",
        "transaction_id": "tx-store-001",
        "state": state,
        "source_version": "1.0.0",
        "target_version": "1.1.0",
        "previous_active_path": r"C:\\FOQ-6\\versions\\1.0.0",
        "candidate_active_path": r"C:\\FOQ-6\\versions\\1.1.0",
        "created_at": "2026-12-19T02:00:00Z",
        "updated_at": "2026-12-19T02:00:00Z",
        "sequence": sequence,
    }
    value.update(extra)
    return value


class JournalPersistenceTests(unittest.TestCase):
    def test_initial_journal_is_published_and_checksum_verified(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            result = write_journal_atomic(path, journal())
            on_disk = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(result, on_disk)
            self.assertEqual(len(on_disk["journal_checksum"]), 64)

    def test_transition_replaces_previous_generation_atomically(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            first = write_journal_atomic(path, journal())
            second = write_journal_atomic(path, journal(
                state="PREFLIGHT_OK", sequence=1,
                updated_at="2026-12-19T02:01:00Z",
            ))
            self.assertEqual(first["state"], "LEASED")
            self.assertEqual(second["state"], "PREFLIGHT_OK")
            self.assertEqual(json.loads(path.read_text())["sequence"], 1)

    def test_corrupt_existing_journal_blocks_without_replacement(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            path.write_bytes(b'{"state":')
            before = path.read_bytes()
            with self.assertRaises(JournalPersistenceError):
                write_journal_atomic(path, journal())
            self.assertEqual(path.read_bytes(), before)

    def test_checksum_tampering_blocks_next_transition(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            write_journal_atomic(path, journal())
            value = json.loads(path.read_text())
            value["target_version"] = "9.9.9"
            path.write_text(json.dumps(value), encoding="utf-8")
            before = path.read_bytes()
            with self.assertRaisesRegex(JournalPersistenceError, "CHECKSUM_MISMATCH"):
                write_journal_atomic(path, journal(
                    state="PREFLIGHT_OK", sequence=1,
                    updated_at="2026-12-19T02:01:00Z",
                ))
            self.assertEqual(path.read_bytes(), before)

    def test_invalid_transition_does_not_replace_current_journal(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            write_journal_atomic(path, journal())
            before = path.read_bytes()
            with self.assertRaises(JournalPersistenceError):
                write_journal_atomic(path, journal(
                    state="BACKUP_VERIFIED", sequence=1,
                    updated_at="2026-12-19T02:01:00Z",
                ))
            self.assertEqual(path.read_bytes(), before)

    def test_replace_failure_preserves_old_journal_and_temp_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            write_journal_atomic(path, journal())
            before = path.read_bytes()
            with patch("foq6.updater_journal_store.os.replace",
                       side_effect=OSError("simulated replace failure")):
                with self.assertRaisesRegex(JournalPersistenceError, "ATOMIC_PUBLISH_FAILED"):
                    write_journal_atomic(path, journal(
                        state="PREFLIGHT_OK", sequence=1,
                        updated_at="2026-12-19T02:01:00Z",
                    ))
            self.assertEqual(path.read_bytes(), before)
            evidence = list(Path(folder).glob(".transaction.json.*.pending"))
            self.assertEqual(len(evidence), 1)
            self.assertTrue(evidence[0].is_file())

    def test_symlink_target_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            real = root / "real.json"
            real.write_text("preserve", encoding="utf-8")
            link = root / "transaction.json"
            try:
                link.symlink_to(real)
            except (OSError, NotImplementedError):
                self.skipTest("Symlink creation is not available in this environment")
            with self.assertRaisesRegex(JournalPersistenceError, "REPARSE_POINT"):
                write_journal_atomic(link, journal())
            self.assertEqual(real.read_text(encoding="utf-8"), "preserve")


    def test_file_fsync_failure_preserves_old_journal_and_pending_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            write_journal_atomic(path, journal())
            before = path.read_bytes()
            with patch("foq6.updater_journal_store.os.fsync",
                       side_effect=OSError("simulated flush failure")):
                with self.assertRaisesRegex(JournalPersistenceError, "ATOMIC_PUBLISH_FAILED"):
                    write_journal_atomic(path, journal(
                        state="PREFLIGHT_OK", sequence=1,
                        updated_at="2026-12-19T02:01:00Z",
                    ))
            self.assertEqual(path.read_bytes(), before)
            pending = list(Path(folder).glob(".transaction.json.*.pending"))
            self.assertEqual(len(pending), 1)
            self.assertTrue(pending[0].exists())

    def test_post_replace_verification_failure_never_rolls_back_or_deletes_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            write_journal_atomic(path, journal())
            from foq6 import updater_journal_store
            original = updater_journal_store._load_and_validate
            calls = {"count": 0}

            def fail_after_temp_verification(raw, validator):
                calls["count"] += 1
                if calls["count"] == 3:
                    raise JournalPersistenceError("SIMULATED_POST_REPLACE_READ_FAILURE")
                return original(raw, validator)

            with patch("foq6.updater_journal_store._load_and_validate",
                       side_effect=fail_after_temp_verification):
                with self.assertRaisesRegex(JournalPersistenceError, "POST_REPLACE"):
                    write_journal_atomic(path, journal(
                        state="PREFLIGHT_OK", sequence=1,
                        updated_at="2026-12-19T02:01:00Z",
                    ))
            self.assertEqual(json.loads(path.read_text())["state"], "PREFLIGHT_OK")
            self.assertEqual(list(Path(folder).glob(".transaction.json.*.pending")), [])

    def test_reparse_point_in_parent_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            actual = root / "actual"
            actual.mkdir()
            alias = root / "alias"
            try:
                alias.symlink_to(actual, target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest("Directory symlink creation is not available")
            with self.assertRaisesRegex(JournalPersistenceError, "REPARSE_POINT"):
                write_journal_atomic(alias / "transaction.json", journal())
            self.assertFalse((actual / "transaction.json").exists())


    def test_truncated_orphan_pending_file_blocks_without_auto_promotion(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "transaction.json"
            orphan = root / ".transaction.json.crash.pending"
            orphan.write_bytes(b'{"schema_version":')
            before = orphan.read_bytes()
            with self.assertRaisesRegex(JournalPersistenceError, "PENDING_RECOVERY_REQUIRED"):
                write_journal_atomic(path, journal())
            self.assertFalse(path.exists())
            self.assertEqual(orphan.read_bytes(), before)

    def test_orphan_pending_file_blocks_advancing_existing_journal(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "transaction.json"
            write_journal_atomic(path, journal())
            before = path.read_bytes()
            orphan = root / ".transaction.json.older.pending"
            orphan.write_bytes(b"partial")
            with self.assertRaisesRegex(JournalPersistenceError, "PENDING_RECOVERY_REQUIRED"):
                write_journal_atomic(path, journal(
                    state="PREFLIGHT_OK", sequence=1,
                    updated_at="2026-12-19T02:01:00Z",
                ))
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(orphan.read_bytes(), b"partial")

    def test_non_initial_state_cannot_create_first_journal(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            with self.assertRaisesRegex(JournalPersistenceError, "INITIAL_STATE_INVALID"):
                write_journal_atomic(path, journal(
                    state="PREFLIGHT_OK", sequence=1,
                    updated_at="2026-12-19T02:01:00Z",
                ))
            self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
