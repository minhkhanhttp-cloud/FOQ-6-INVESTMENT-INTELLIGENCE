"""Fail-closed validation for the future Windows updater journal.

This module validates journal records and legal state transitions only. It does
not perform filesystem operations, acquire leases, or implement an updater.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping


JOURNAL_SCHEMA_VERSION = "0.1"
STATES = frozenset({
    "LEASED", "PREFLIGHT_OK", "BACKUP_VERIFIED", "STAGED",
    "STAGE_VERIFIED", "SWITCH_PENDING", "SWITCHED",
    "HEALTHCHECK_OK", "COMMITTED", "ROLLED_BACK", "BLOCKED",
})
TRANSITIONS = {
    "LEASED": frozenset({"PREFLIGHT_OK", "BLOCKED"}),
    "PREFLIGHT_OK": frozenset({"BACKUP_VERIFIED", "BLOCKED"}),
    "BACKUP_VERIFIED": frozenset({"STAGED", "BLOCKED"}),
    "STAGED": frozenset({"STAGE_VERIFIED", "BLOCKED"}),
    "STAGE_VERIFIED": frozenset({"SWITCH_PENDING", "BLOCKED"}),
    "SWITCH_PENDING": frozenset({"SWITCHED", "ROLLED_BACK", "BLOCKED"}),
    "SWITCHED": frozenset({"HEALTHCHECK_OK", "ROLLED_BACK", "BLOCKED"}),
    "HEALTHCHECK_OK": frozenset({"COMMITTED", "ROLLED_BACK", "BLOCKED"}),
    "COMMITTED": frozenset(),
    "ROLLED_BACK": frozenset(),
    "BLOCKED": frozenset(),
}
REQUIRED_FIELDS = frozenset({
    "schema_version", "transaction_id", "state", "source_version",
    "target_version", "previous_active_path", "candidate_active_path",
    "created_at", "updated_at", "sequence",
})
OPTIONAL_FIELDS = frozenset({
    "package_sha256", "journal_checksum", "failure_code", "notes",
})
_ALLOWED_FIELDS = REQUIRED_FIELDS | OPTIONAL_FIELDS


class JournalValidationError(ValueError):
    """Raised when a journal is malformed, unsupported, or unsafe to advance."""


def _is_nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _valid_timestamp(value: Any) -> bool:
    if not _is_nonempty_string(value):
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None and parsed.utcoffset() is not None


def validate_journal(record: Mapping[str, Any]) -> dict[str, Any]:
    """Return a shallow copy of a valid record; reject unknown schema/fields."""
    if not isinstance(record, Mapping):
        raise JournalValidationError("JOURNAL_NOT_OBJECT")
    keys = set(record)
    if keys - _ALLOWED_FIELDS:
        raise JournalValidationError("JOURNAL_UNKNOWN_FIELDS")
    if REQUIRED_FIELDS - keys:
        raise JournalValidationError("JOURNAL_MISSING_FIELDS")
    if record.get("schema_version") != JOURNAL_SCHEMA_VERSION:
        raise JournalValidationError("JOURNAL_SCHEMA_UNSUPPORTED")
    state = record.get("state")
    if not isinstance(state, str) or state not in STATES:
        raise JournalValidationError("JOURNAL_STATE_UNKNOWN")
    for field in (
        "transaction_id", "source_version", "target_version",
        "previous_active_path", "candidate_active_path",
    ):
        if not _is_nonempty_string(record.get(field)):
            raise JournalValidationError(f"JOURNAL_INVALID_{field.upper()}")
    for field in ("created_at", "updated_at"):
        if not _valid_timestamp(record.get(field)):
            raise JournalValidationError(f"JOURNAL_INVALID_{field.upper()}")
    sequence = record.get("sequence")
    if isinstance(sequence, bool) or not isinstance(sequence, int) or sequence < 0:
        raise JournalValidationError("JOURNAL_INVALID_SEQUENCE")
    for field in ("package_sha256", "journal_checksum"):
        value = record.get(field)
        if value is not None and (
            not isinstance(value, str) or len(value) != 64
            or any(ch not in "0123456789abcdefABCDEF" for ch in value)
        ):
            raise JournalValidationError(f"JOURNAL_INVALID_{field.upper()}")
    notes = record.get("notes", [])
    if not isinstance(notes, list) or any(not isinstance(note, str) for note in notes):
        raise JournalValidationError("JOURNAL_INVALID_NOTES")
    failure_code = record.get("failure_code")
    if failure_code is not None and not _is_nonempty_string(failure_code):
        raise JournalValidationError("JOURNAL_INVALID_FAILURE_CODE")
    if record["state"] == "BLOCKED" and not _is_nonempty_string(failure_code):
        raise JournalValidationError("JOURNAL_BLOCKED_REQUIRES_FAILURE_CODE")
    if record["state"] != "BLOCKED" and failure_code is not None:
        raise JournalValidationError("JOURNAL_FAILURE_CODE_ONLY_ALLOWED_WHEN_BLOCKED")
    return dict(record)


def validate_transition(current: Mapping[str, Any], next_record: Mapping[str, Any]) -> dict[str, Any]:
    """Validate a single monotonic state transition for one transaction."""
    old = validate_journal(current)
    new = validate_journal(next_record)
    if old["transaction_id"] != new["transaction_id"]:
        raise JournalValidationError("JOURNAL_TRANSACTION_ID_CHANGED")
    if old["source_version"] != new["source_version"] or old["target_version"] != new["target_version"]:
        raise JournalValidationError("JOURNAL_VERSION_IDENTITY_CHANGED")
    if old["previous_active_path"] != new["previous_active_path"] or old["candidate_active_path"] != new["candidate_active_path"]:
        raise JournalValidationError("JOURNAL_PATH_IDENTITY_CHANGED")
    if new["sequence"] != old["sequence"] + 1:
        raise JournalValidationError("JOURNAL_SEQUENCE_NOT_INCREMENTED")
    if new["state"] not in TRANSITIONS[old["state"]]:
        raise JournalValidationError("JOURNAL_TRANSITION_NOT_ALLOWED")
    if new["created_at"] != old["created_at"]:
        raise JournalValidationError("JOURNAL_CREATED_AT_CHANGED")
    old_updated = datetime.fromisoformat(old["updated_at"].replace("Z", "+00:00"))
    new_updated = datetime.fromisoformat(new["updated_at"].replace("Z", "+00:00"))
    if new_updated < old_updated:
        raise JournalValidationError("JOURNAL_UPDATED_AT_MOVED_BACKWARD")
    return new
