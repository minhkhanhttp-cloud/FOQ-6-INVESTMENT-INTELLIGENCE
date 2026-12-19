import hashlib
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from foq6.updater_journal import (
    JournalValidationError,
    STATES,
    TRANSITIONS,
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
        "previous_active_path": r"C:\\FOQ-6\\versions\\1.0.0",
        "candidate_active_path": r"C:\\FOQ-6\\versions\\1.1.0",
        "created_at": "2026-12-19T02:00:00Z",
        "updated_at": "2026-12-19T02:00:00Z",
        "sequence": sequence,
    }
    value.update(extra)
    if "journal_checksum" not in value:
        canonical = json.dumps(
            value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        value["journal_checksum"] = hashlib.sha256(canonical).hexdigest()
    return value


def next_record(state, sequence, **extra):
    value = record(state=state, sequence=sequence)
    value["updated_at"] = "2026-12-19T02:01:00Z"
    value.update(extra)
    return value


class UpdaterJournalContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        schema_path = Path(__file__).resolve().parents[1] / "schemas" / "windows_updater_journal.schema.json"
        cls.schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.schema_validator = Draft202012Validator(
            cls.schema, format_checker=FormatChecker()
        )

    def assert_schema_valid(self, value):
        self.assertEqual(list(self.schema_validator.iter_errors(value)), [])

    def assert_schema_invalid(self, value):
        self.assertNotEqual(list(self.schema_validator.iter_errors(value)), [])

    def test_schema_is_valid_draft_2020_12(self):
        Draft202012Validator.check_schema(self.schema)

    def test_json_schema_accepts_valid_record_for_every_state(self):
        for state in sorted(STATES):
            with self.subTest(state=state):
                value = record(state=state, failure_code="TEST_BLOCKED" if state == "BLOCKED" else None)
                self.assert_schema_valid(value)
                self.assertEqual(validate_journal(value)["state"], state)

    def test_json_schema_rejects_unknown_field(self):
        self.assert_schema_invalid(record(unreviewed_flag=True))

    def test_json_schema_rejects_missing_required_field(self):
        value = record()
        del value["candidate_active_path"]
        self.assert_schema_invalid(value)

    def test_json_schema_rejects_missing_checksum(self):
        value = record()
        del value["journal_checksum"]
        self.assert_schema_invalid(value)

    def test_json_schema_rejects_unknown_schema_version(self):
        self.assert_schema_invalid(record(schema_version="9.9"))

    def test_json_schema_rejects_naive_timestamp(self):
        self.assert_schema_invalid(record(created_at="2026-12-19T02:00:00"))

    def test_json_schema_rejects_malformed_timestamp(self):
        self.assert_schema_invalid(record(created_at="not-a-timestamp"))

    def test_json_schema_rejects_boolean_sequence(self):
        self.assert_schema_invalid(record(sequence=True))

    def test_json_schema_rejects_whitespace_only_identity(self):
        self.assert_schema_invalid(record(transaction_id="   "))

    def test_json_schema_requires_failure_code_only_for_blocked(self):
        self.assert_schema_invalid(record(state="BLOCKED"))
        self.assert_schema_invalid(record(state="BLOCKED", failure_code="   "))
        self.assert_schema_invalid(record(state="LEASED", failure_code="unexpected"))
        self.assert_schema_valid(record(state="BLOCKED", failure_code="PREFLIGHT_FAILED"))

    def test_json_schema_rejects_invalid_checksum(self):
        self.assert_schema_invalid(record(package_sha256="not-a-sha256"))
        self.assert_schema_invalid(record(journal_checksum="not-a-sha256"))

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
        new = next_record("PREFLIGHT_OK", 1)
        self.assertEqual(validate_transition(old, new)["state"], "PREFLIGHT_OK")

    def test_every_declared_transition_is_accepted(self):
        for old_state, allowed_states in TRANSITIONS.items():
            for new_state in allowed_states:
                with self.subTest(old=old_state, new=new_state):
                    old = record(state=old_state, sequence=4,
                                 failure_code="PREVIOUS_FAILURE" if old_state == "BLOCKED" else None)
                    # BLOCKED is terminal, so it has no outgoing edges; all other
                    # source states are valid without a failure code.
                    new = next_record(new_state, 5,
                                      failure_code="TEST_FAILURE" if new_state == "BLOCKED" else None)
                    self.assertEqual(validate_transition(old, new)["state"], new_state)

    def test_every_undeclared_transition_is_rejected(self):
        for old_state in sorted(STATES):
            for new_state in sorted(STATES - TRANSITIONS[old_state]):
                with self.subTest(old=old_state, new=new_state):
                    old = record(state=old_state, sequence=4,
                                 failure_code="PREVIOUS_FAILURE" if old_state == "BLOCKED" else None)
                    new = next_record(new_state, 5,
                                     failure_code="TEST_FAILURE" if new_state == "BLOCKED" else None)
                    with self.assertRaisesRegex(JournalValidationError, "TRANSITION_NOT_ALLOWED"):
                        validate_transition(old, new)

    def test_skipping_required_state_is_rejected(self):
        with self.assertRaisesRegex(JournalValidationError, "TRANSITION_NOT_ALLOWED"):
            validate_transition(record(), next_record("BACKUP_VERIFIED", 1))

    def test_terminal_state_cannot_advance(self):
        old = record(state="COMMITTED", sequence=7)
        new = next_record("BLOCKED", 8, failure_code="unexpected")
        with self.assertRaisesRegex(JournalValidationError, "TRANSITION_NOT_ALLOWED"):
            validate_transition(old, new)

    def test_updated_timestamp_cannot_move_backward(self):
        old = record(state="PREFLIGHT_OK", sequence=1, updated_at="2026-12-19T02:02:00Z")
        new = next_record("BACKUP_VERIFIED", 2, updated_at="2026-12-19T02:01:00Z")
        with self.assertRaisesRegex(JournalValidationError, "UPDATED_AT_MOVED_BACKWARD"):
            validate_transition(old, new)

    def test_transaction_identity_cannot_change(self):
        new = next_record("PREFLIGHT_OK", 1, transaction_id="other")
        with self.assertRaisesRegex(JournalValidationError, "TRANSACTION_ID_CHANGED"):
            validate_transition(record(), new)

    def test_sequence_must_increment_by_one(self):
        with self.assertRaisesRegex(JournalValidationError, "SEQUENCE_NOT_INCREMENTED"):
            validate_transition(record(), next_record("PREFLIGHT_OK", 3))

    def test_version_and_path_identity_cannot_change(self):
        old = record()
        with self.assertRaisesRegex(JournalValidationError, "VERSION_IDENTITY_CHANGED"):
            validate_transition(old, next_record("PREFLIGHT_OK", 1, target_version="1.2.0"))
        with self.assertRaisesRegex(JournalValidationError, "PATH_IDENTITY_CHANGED"):
            validate_transition(old, next_record("PREFLIGHT_OK", 1, candidate_active_path=r"C:\\FOQ-6\\other"))


if __name__ == "__main__":
    unittest.main()
