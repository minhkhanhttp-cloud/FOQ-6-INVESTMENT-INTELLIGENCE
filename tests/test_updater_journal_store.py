import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from foq6.process_lock import RuntimeProcessLock
from foq6.updater_journal_store import (
    JournalPersistenceError,
    inspect_journal_recovery as _inspect_journal_recovery,
    write_journal_atomic as _write_journal_atomic,
    _verify_checksum,
    _with_checksum,
)


def write_locked(path, record, **kwargs):
    data_directory = kwargs.pop("data_directory", Path(path).parent)
    with RuntimeProcessLock(data_directory) as lease:
        return _write_journal_atomic(
            path, record, data_directory=data_directory,
            lifecycle_lease=lease, **kwargs,
        )


def inspect_locked(path, **kwargs):
    data_directory = kwargs.pop("data_directory", Path(path).parent)
    with RuntimeProcessLock(data_directory) as lease:
        return _inspect_journal_recovery(
            path, data_directory=data_directory,
            lifecycle_lease=lease, **kwargs,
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

    def test_write_requires_an_acquired_lifecycle_lease(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            with self.assertRaisesRegex(JournalPersistenceError, "LIFECYCLE_LEASE_REQUIRED"):
                _write_journal_atomic(path, journal(), data_directory=folder, lifecycle_lease=None)
            with RuntimeProcessLock(folder) as lease:
                lease.release()
                with self.assertRaisesRegex(JournalPersistenceError, "LIFECYCLE_LEASE_NOT_HELD"):
                    _write_journal_atomic(path, journal(), data_directory=folder, lifecycle_lease=lease)
            self.assertFalse(path.exists())

    def test_inspection_requires_an_acquired_lifecycle_lease(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            with self.assertRaisesRegex(JournalPersistenceError, "LIFECYCLE_LEASE_REQUIRED"):
                _inspect_journal_recovery(path, data_directory=folder, lifecycle_lease=None)

    def test_journal_rejects_a_lease_for_a_different_data_directory(self):
        with tempfile.TemporaryDirectory() as folder, tempfile.TemporaryDirectory() as other:
            path = Path(folder) / "transaction.json"
            with RuntimeProcessLock(other) as lease:
                with self.assertRaisesRegex(JournalPersistenceError, "LIFECYCLE_LEASE_DIRECTORY_MISMATCH"):
                    _write_journal_atomic(path, journal(), data_directory=folder, lifecycle_lease=lease)
            self.assertFalse(path.exists())

    def test_inspection_and_transition_can_share_one_continuous_lease(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            with RuntimeProcessLock(folder) as lease:
                first = _write_journal_atomic(path, journal(), data_directory=folder, lifecycle_lease=lease)
                inspected = _inspect_journal_recovery(path, data_directory=folder, lifecycle_lease=lease)
                second = _write_journal_atomic(
                    path, journal(state="PREFLIGHT_OK", sequence=1, updated_at="2026-12-19T02:01:00Z"),
                    data_directory=folder, lifecycle_lease=lease,
                )
                self.assertTrue(lease.acquired)
                self.assertEqual(first["state"], "LEASED")
                self.assertEqual(inspected["status"], "READY")
                self.assertEqual(second["state"], "PREFLIGHT_OK")
            self.assertFalse(lease.acquired)


    def test_concurrent_journal_transitions_are_serialized_by_shared_lease(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "transaction.json"
            write_locked(path, journal())
            candidate = journal(
                state="PREFLIGHT_OK", sequence=1,
                updated_at="2026-12-19T02:01:00Z",
            )
            gate = root / "start.signal"
            code = """
import json
import sys
import time
from pathlib import Path
from foq6.process_lock import RuntimeAlreadyActive, RuntimeProcessLock
from foq6.updater_journal_store import write_journal_atomic
root = Path(sys.argv[1])
path = Path(sys.argv[2])
record = json.loads(sys.argv[3])
print("READY", flush=True)
while not (root / "start.signal").exists():
    time.sleep(0.001)
try:
    with RuntimeProcessLock(root) as lease:
        print("ACQUIRED", flush=True)
        time.sleep(0.4)
        write_journal_atomic(
            path, record, data_directory=root, lifecycle_lease=lease
        )
        print("WROTE", flush=True)
except RuntimeAlreadyActive:
    print("BLOCKED", flush=True)
"""
            args = [sys.executable, "-c", code, folder, str(path), json.dumps(candidate)]
            first = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            second = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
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
                self.assertEqual(sum("WROTE" in output.splitlines() for output in (first_out, second_out)), 1)
            finally:
                for child in (first, second):
                    if child.poll() is None:
                        child.kill()
                        child.wait(timeout=10)

            final = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(final["state"], "PREFLIGHT_OK")
            self.assertEqual(final["sequence"], 1)
            self.assertEqual(inspect_locked(path)["status"], "READY")

    def test_initial_journal_is_published_and_checksum_verified(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            result = write_locked(path, journal())
            on_disk = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(result, on_disk)
            self.assertEqual(len(on_disk["journal_checksum"]), 64)

    def test_transition_replaces_previous_generation_atomically(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            first = write_locked(path, journal())
            second = write_locked(path, journal(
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
                write_locked(path, journal())
            self.assertEqual(path.read_bytes(), before)

    def test_checksum_tampering_blocks_next_transition(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            write_locked(path, journal())
            value = json.loads(path.read_text())
            value["target_version"] = "9.9.9"
            path.write_text(json.dumps(value), encoding="utf-8")
            before = path.read_bytes()
            with self.assertRaisesRegex(JournalPersistenceError, "CHECKSUM_MISMATCH"):
                write_locked(path, journal(
                    state="PREFLIGHT_OK", sequence=1,
                    updated_at="2026-12-19T02:01:00Z",
                ))
            self.assertEqual(path.read_bytes(), before)

    def test_invalid_transition_does_not_replace_current_journal(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            write_locked(path, journal())
            before = path.read_bytes()
            with self.assertRaises(JournalPersistenceError):
                write_locked(path, journal(
                    state="BACKUP_VERIFIED", sequence=1,
                    updated_at="2026-12-19T02:01:00Z",
                ))
            self.assertEqual(path.read_bytes(), before)

    def test_replace_failure_preserves_old_journal_and_temp_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            write_locked(path, journal())
            before = path.read_bytes()
            with patch("foq6.updater_journal_store.os.replace",
                       side_effect=OSError("simulated replace failure")):
                with self.assertRaisesRegex(JournalPersistenceError, "ATOMIC_PUBLISH_FAILED"):
                    write_locked(path, journal(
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
                write_locked(link, journal())
            self.assertEqual(real.read_text(encoding="utf-8"), "preserve")


    def test_file_fsync_failure_preserves_old_journal_and_pending_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            write_locked(path, journal())
            before = path.read_bytes()
            with RuntimeProcessLock(folder) as lease:
                with patch("foq6.updater_journal_store.os.fsync",
                           side_effect=OSError("simulated flush failure")):
                    with self.assertRaisesRegex(JournalPersistenceError, "ATOMIC_PUBLISH_FAILED"):
                        _write_journal_atomic(
                            path, journal(
                                state="PREFLIGHT_OK", sequence=1,
                                updated_at="2026-12-19T02:01:00Z",
                            ), data_directory=folder, lifecycle_lease=lease,
                        )
            self.assertEqual(path.read_bytes(), before)
            pending = list(Path(folder).glob(".transaction.json.*.pending"))
            self.assertEqual(len(pending), 1)
            self.assertTrue(pending[0].exists())

    def test_post_replace_verification_failure_never_rolls_back_or_deletes_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            write_locked(path, journal())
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
                    write_locked(path, journal(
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
                write_locked(alias / "transaction.json", journal())
            self.assertFalse((actual / "transaction.json").exists())


    def test_truncated_orphan_pending_file_blocks_without_auto_promotion(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "transaction.json"
            orphan = root / ".transaction.json.crash.pending"
            orphan.write_bytes(b'{"schema_version":')
            before = orphan.read_bytes()
            with self.assertRaisesRegex(JournalPersistenceError, "PENDING_RECOVERY_REQUIRED"):
                write_locked(path, journal())
            self.assertFalse(path.exists())
            self.assertEqual(orphan.read_bytes(), before)

    def test_orphan_pending_file_blocks_advancing_existing_journal(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "transaction.json"
            write_locked(path, journal())
            before = path.read_bytes()
            orphan = root / ".transaction.json.older.pending"
            orphan.write_bytes(b"partial")
            with self.assertRaisesRegex(JournalPersistenceError, "PENDING_RECOVERY_REQUIRED"):
                write_locked(path, journal(
                    state="PREFLIGHT_OK", sequence=1,
                    updated_at="2026-12-19T02:01:00Z",
                ))
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(orphan.read_bytes(), b"partial")


    def test_recovery_inspection_reports_ready_without_mutating_valid_journal(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            write_locked(path, journal())
            before = path.read_bytes()
            result = inspect_locked(path)
            self.assertEqual(result["status"], "READY")
            self.assertTrue(result["journal_valid"])
            self.assertEqual(result["pending_files"], [])
            self.assertIsNone(result["selected_candidate"])
            self.assertEqual(path.read_bytes(), before)

    def test_recovery_inspection_reports_missing_journal(self):
        with tempfile.TemporaryDirectory() as folder:
            result = inspect_locked(Path(folder) / "transaction.json")
            self.assertEqual(result["status"], "JOURNAL_MISSING")
            self.assertFalse(result["journal_exists"])
            self.assertIsNone(result["selected_candidate"])

    def test_recovery_inspection_never_promotes_valid_pending_file(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "transaction.json"
            pending = root / ".transaction.json.crash.pending"
            # A valid-looking pending record remains evidence, not authority.
            from foq6.updater_journal_store import _canonical_bytes, _with_checksum
            pending.write_bytes(_canonical_bytes(_with_checksum(journal())))
            before = pending.read_bytes()
            result = inspect_locked(path)
            self.assertEqual(result["status"], "PENDING_RECOVERY_REQUIRED")
            self.assertFalse(result["journal_exists"])
            self.assertEqual(len(result["pending_files"]), 1)
            self.assertTrue(result["pending_files"][0]["valid_journal"])
            self.assertIsNone(result["selected_candidate"])
            self.assertEqual(pending.read_bytes(), before)
            self.assertFalse(path.exists())

    def test_recovery_inspection_reports_corrupt_target_and_pending_separately(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "transaction.json"
            pending = root / ".transaction.json.partial.pending"
            path.write_bytes(b'{"state":')
            pending.write_bytes(b'{"schema_version":')
            target_before = path.read_bytes()
            pending_before = pending.read_bytes()
            result = inspect_locked(path)
            self.assertEqual(result["status"], "PENDING_RECOVERY_REQUIRED")
            self.assertFalse(result["journal_valid"])
            self.assertIsNotNone(result["journal_error"])
            self.assertFalse(result["pending_files"][0]["valid_journal"])
            self.assertIsNone(result["selected_candidate"])
            self.assertEqual(path.read_bytes(), target_before)
            self.assertEqual(pending.read_bytes(), pending_before)

    def test_recovery_inspection_reports_invalid_journal_without_pending(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            path.write_bytes(b'{"state":')
            result = inspect_locked(path)
            self.assertEqual(result["status"], "JOURNAL_INVALID")
            self.assertFalse(result["journal_valid"])
            self.assertEqual(result["pending_files"], [])

    def test_non_initial_state_cannot_create_first_journal(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "transaction.json"
            with self.assertRaisesRegex(JournalPersistenceError, "INITIAL_STATE_INVALID"):
                write_locked(path, journal(
                    state="PREFLIGHT_OK", sequence=1,
                    updated_at="2026-12-19T02:01:00Z",
                ))
            self.assertFalse(path.exists())


    def test_recovery_inspection_blocks_valid_target_when_valid_pending_exists(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "transaction.json"
            write_locked(path, journal())
            target_before = path.read_bytes()

            from foq6.updater_journal_store import _canonical_bytes, _with_checksum
            pending = root / ".transaction.json.next-generation.pending"
            pending_record = journal(
                state="PREFLIGHT_OK", sequence=1,
                updated_at="2026-12-19T02:01:00Z",
            )
            pending.write_bytes(_canonical_bytes(_with_checksum(pending_record)))
            pending_before = pending.read_bytes()

            result = inspect_locked(path)

            self.assertEqual(result["status"], "PENDING_RECOVERY_REQUIRED")
            self.assertTrue(result["journal_valid"])
            self.assertEqual(len(result["pending_files"]), 1)
            self.assertTrue(result["pending_files"][0]["valid_journal"])
            self.assertIsNone(result["selected_candidate"])
            self.assertEqual(path.read_bytes(), target_before)
            self.assertEqual(pending.read_bytes(), pending_before)

    def test_recovery_inspection_does_not_promote_valid_pending_over_corrupt_target(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "transaction.json"
            path.write_bytes(b'{"state":')
            target_before = path.read_bytes()

            from foq6.updater_journal_store import _canonical_bytes, _with_checksum
            pending = root / ".transaction.json.recovered-looking.pending"
            pending.write_bytes(_canonical_bytes(_with_checksum(journal())))
            pending_before = pending.read_bytes()

            result = inspect_locked(path)

            self.assertEqual(result["status"], "PENDING_RECOVERY_REQUIRED")
            self.assertFalse(result["journal_valid"])
            self.assertTrue(result["pending_files"][0]["valid_journal"])
            self.assertIsNone(result["selected_candidate"])
            self.assertEqual(path.read_bytes(), target_before)
            self.assertEqual(pending.read_bytes(), pending_before)


    def test_checksum_detects_payload_change_without_checksum_recalculation(self):
        record = _with_checksum(journal())
        record["target_version"] = "9.9.9"
        with self.assertRaisesRegex(JournalPersistenceError, "CHECKSUM_MISMATCH"):
            _verify_checksum(record)

    def test_checksum_is_not_authentication_when_writer_can_recompute_it(self):
        # Unkeyed SHA-256 detects accidental changes, but cannot authenticate
        # a writer that can rewrite the record and recompute the checksum.
        record = _with_checksum(journal())
        record["target_version"] = "9.9.9"
        recomputed = _with_checksum(record)
        _verify_checksum(recomputed)
        self.assertEqual(recomputed["target_version"], "9.9.9")
    def test_conflicting_valid_pending_candidates_are_preserved_and_never_selected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "transaction.json"
            from foq6.updater_journal_store import _canonical_bytes, _with_checksum
            first = root / ".transaction.json.candidate-a.pending"
            second = root / ".transaction.json.candidate-b.pending"
            first_record = journal(state="PREFLIGHT_OK", sequence=1, updated_at="2026-12-19T02:01:00Z")
            second_record = journal(state="BLOCKED", sequence=1, updated_at="2026-12-19T02:01:00Z", failure_code="TEST_BLOCKED")
            first.write_bytes(_canonical_bytes(_with_checksum(first_record)))
            second.write_bytes(_canonical_bytes(_with_checksum(second_record)))
            first_before = first.read_bytes()
            second_before = second.read_bytes()

            result = inspect_locked(path)

            self.assertEqual(result["status"], "PENDING_RECOVERY_REQUIRED")
            self.assertEqual(len(result["pending_files"]), 2)
            self.assertTrue(all(item["valid_journal"] for item in result["pending_files"]))
            self.assertIsNone(result["selected_candidate"])
            self.assertFalse(path.exists())
            self.assertEqual(first.read_bytes(), first_before)
            self.assertEqual(second.read_bytes(), second_before)
    def test_stale_and_newer_foreign_transaction_pending_files_are_never_selected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "transaction.json"
            write_locked(path, journal())
            write_locked(path, journal(state="PREFLIGHT_OK", sequence=1, updated_at="2026-12-19T02:01:00Z"))
            write_locked(path, journal(state="BACKUP_VERIFIED", sequence=2, updated_at="2026-12-19T02:02:00Z"))
            target_before = path.read_bytes()
            from foq6.updater_journal_store import _canonical_bytes
            stale = root / ".transaction.json.stale-foreign.pending"
            newer = root / ".transaction.json.newer-foreign.pending"
            stale_record = _with_checksum(journal(
                state="PREFLIGHT_OK", sequence=1, transaction_id="tx-foreign-stale",
                updated_at="2026-12-19T02:01:00Z",
            ))
            newer_record = _with_checksum(journal(
                state="PREFLIGHT_OK", sequence=99, transaction_id="tx-foreign-newer",
                updated_at="2026-12-19T02:03:00Z",
            ))
            stale.write_bytes(_canonical_bytes(stale_record))
            newer.write_bytes(_canonical_bytes(newer_record))
            stale_before = stale.read_bytes()
            newer_before = newer.read_bytes()

            result = inspect_locked(path)

            self.assertEqual(result["status"], "PENDING_RECOVERY_REQUIRED")
            self.assertTrue(result["journal_valid"])
            self.assertEqual(len(result["pending_files"]), 2)
            self.assertTrue(all(item["valid_journal"] for item in result["pending_files"]))
            self.assertIsNone(result["selected_candidate"])
            self.assertEqual(path.read_bytes(), target_before)
            self.assertEqual(stale.read_bytes(), stale_before)
            self.assertEqual(newer.read_bytes(), newer_before)
    def test_recovery_rejects_journal_without_checksum(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "transaction.json"
            unsigned = journal()
            path.write_text(json.dumps(unsigned), encoding="utf-8")
            before = path.read_bytes()

            result = inspect_locked(path)

            self.assertEqual(result["status"], "JOURNAL_INVALID")
            self.assertFalse(result["journal_valid"])
            self.assertIn("SCHEMA_VALIDATION_FAILED", result["journal_error"])
            self.assertEqual(path.read_bytes(), before)

    def test_recovery_rejects_unsigned_pending_without_promoting_it(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "transaction.json"
            pending = root / ".transaction.json.unsigned.pending"
            pending.write_text(json.dumps(journal()), encoding="utf-8")
            before = pending.read_bytes()

            result = inspect_locked(path)

            self.assertEqual(result["status"], "PENDING_RECOVERY_REQUIRED")
            self.assertFalse(result["pending_files"][0]["valid_journal"])
            self.assertIsNone(result["selected_candidate"])
            self.assertEqual(pending.read_bytes(), before)
            self.assertFalse(path.exists())

    def test_persistence_schema_requires_checksum_field(self):
        schema_path = (
            Path(__file__).resolve().parents[1]
            / "schemas" / "windows_updater_journal.schema.json"
        )
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertIn("journal_checksum", schema["required"])
        self.assertEqual(
            schema["properties"]["journal_checksum"]["type"], "string"
        )

    def test_recovery_inspection_reports_missing_parent_without_creating_it(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            lease_directory = root / "lease"
            lease_directory.mkdir()
            missing_parent = root / "not-created"
            self.assertFalse(missing_parent.exists())

            with RuntimeProcessLock(lease_directory) as lease:
                result = _inspect_journal_recovery(
                    missing_parent / "transaction.json",
                    data_directory=lease_directory,
                    lifecycle_lease=lease,
                )

            self.assertEqual(result["status"], "JOURNAL_DIRECTORY_MISSING")
            self.assertFalse(missing_parent.exists())


    def test_recovery_inspection_rejects_pending_symlink_without_reading_target(self):
        with tempfile.TemporaryDirectory() as folder, tempfile.TemporaryDirectory() as external:
            root = Path(folder)
            path = root / "transaction.json"
            external_target = Path(external) / "outside.json"
            from foq6.updater_journal_store import _canonical_bytes
            external_bytes = _canonical_bytes(_with_checksum(journal()))
            external_target.write_bytes(external_bytes)
            pending_link = root / ".transaction.json.external.pending"
            try:
                pending_link.symlink_to(external_target)
            except (OSError, NotImplementedError):
                self.skipTest("File symlink creation is not available in this environment")

            link_metadata_before = pending_link.lstat()
            target_before = external_target.read_bytes()
            result = inspect_locked(path)

            self.assertEqual(result["status"], "PENDING_RECOVERY_REQUIRED")
            self.assertFalse(result["journal_exists"])
            self.assertEqual(len(result["pending_files"]), 1)
            self.assertFalse(result["pending_files"][0]["valid_journal"])
            self.assertIn("REPARSE_POINT", result["pending_files"][0]["validation_error"])
            self.assertIsNone(result["selected_candidate"])
            self.assertTrue(pending_link.is_symlink())
            self.assertEqual(pending_link.lstat().st_ino, link_metadata_before.st_ino)
            self.assertEqual(external_target.read_bytes(), target_before)
            self.assertFalse(path.exists())



if __name__ == "__main__":
    unittest.main()
