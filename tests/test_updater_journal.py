import unittest

from foq6.updater_journal import (
    JournalValidationError,
    validate_journal,
    validate_transition,
)


def record(state="LEASED", sequence=0, **extra):
    value = {
        "schema_version": "0.1",
        "transaction_id": "tx-001",
        "state": state,
        "source_version": "1.0.0",
        "target_version": "1.1.0",
        "previous_active_path": r"C:\FOQ-6\versions\1.0.0",
        "candidate_active_path": r"C:\FOQ-6\versions\1.1.0",
        "created_at": "2026-12-19T02:00:00Z",
        "updated_at": "2026-12-19T02:00:00Z",
        "sequence": sequence,
    }
    value.update(extra)
    return value


class UpdaterJournalContractTests(unittest.TestCase):
    def test_valid_initial_journal_is_accepted(self):
        self.assertEqual(validate_journal(record())["state"], "LEASED")

    def test_unknown_schema_version_fails_closed(self):
        with self.assertRaisesRegex(JournalValidationError, "SCHEMA_UNSUPPORTED"):
            validate_journal(record(schema_version="9.9"))

    def test_unknown_fields_fail_closed(self):
        with self.assertRaisesRegex(JournalValidationError, "UNKNOWN_FIELDS"):
            validate_journal(record(unreviewed_flag=True))

    def test_unhashable_state_value_fails_closed_without_type_error(self):
        with self.assertRaisesRegex(JournalValidationError, "STATE_UNKNOWN"):
            validate_journal(record(state=["LEASED"]))

    def test_missing_required_field_fails_closed(self):
        value = record()
        del value["candidate_active_path"]
        with self.assertRaisesRegex(JournalValidationError, "MISSING_FIELDS"):
            validate_journal(value)

    def test_naive_timestamp_is_rejected(self):
        with self.assertRaisesRegex(JournalValidationError, "INVALID_CREATED_AT"):
            validate_journal(record(created_at="2026-12-19T02:00:00"))

    def test_boolean_sequence_is_rejected(self):
        with self.assertRaisesRegex(JournalValidationError, "INVALID_SEQUENCE"):
            validate_journal(record(sequence=True))

    def test_blocked_state_requires_failure_code(self):
        with self.assertRaisesRegex(JournalValidationError, "BLOCKED_REQUIRES_FAILURE_CODE"):
            validate_journal(record(state="BLOCKED"))

    def test_valid_transition_advances_exactly_one_sequence(self):
        old = record()
        new = record(state="PREFLIGHT_OK", sequence=1, updated_at="2026-12-19T02:01:00Z")
        self.assertEqual(validate_transition(old, new)["state"], "PREFLIGHT_OK")

    def test_skipping_required_state_is_rejected(self):
        old = record()
        new = record(state="BACKUP_VERIFIED", sequence=1)
        with self.assertRaisesRegex(JournalValidationError, "TRANSITION_NOT_ALLOWED"):
            validate_transition(old, new)

    def test_terminal_state_cannot_advance(self):
        old = record(state="COMMITTED", sequence=7)
        new = record(state="BLOCKED", sequence=8, failure_code="unexpected")
        with self.assertRaisesRegex(JournalValidationError, "TRANSITION_NOT_ALLOWED"):
            validate_transition(old, new)

    def test_updated_timestamp_cannot_move_backward(self):
        old = record(state="PREFLIGHT_OK", sequence=1, updated_at="2026-12-19T02:02:00Z")
        new = record(state="BACKUP_VERIFIED", sequence=2, updated_at="2026-12-19T02:01:00Z")
        with self.assertRaisesRegex(JournalValidationError, "UPDATED_AT_MOVED_BACKWARD"):
            validate_transition(old, new)

    def test_transaction_identity_cannot_change(self):
        old = record()
        new = record(state="PREFLIGHT_OK", sequence=1, transaction_id="other")
        with self.assertRaisesRegex(JournalValidationError, "TRANSACTION_ID_CHANGED"):
            validate_transition(old, new)

    def test_sequence_must_increment_by_one(self):
        old = record()
        new = record(state="PREFLIGHT_OK", sequence=3)
        with self.assertRaisesRegex(JournalValidationError, "SEQUENCE_NOT_INCREMENTED"):
            validate_transition(old, new)


if __name__ == "__main__":
    unittest.main()
