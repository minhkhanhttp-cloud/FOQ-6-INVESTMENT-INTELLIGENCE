"""Crash-conscious persistence for the future Windows updater journal.

This module is deliberately separate from the updater and Runtime Host. It only
publishes validated journal records. It never deletes recovery artifacts.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import stat
import tempfile
from pathlib import Path
from typing import Any, Mapping

from jsonschema import Draft202012Validator, FormatChecker

from foq6.process_lock import RuntimeLeaseRequired, RuntimeProcessLock, require_runtime_lease

from foq6.updater_journal import (
    JournalValidationError,
    validate_journal,
    validate_transition,
)


class JournalPersistenceError(RuntimeError):
    """A journal could not be safely published or verified."""


def _canonical_bytes(record: Mapping[str, Any]) -> bytes:
    return json.dumps(
        record, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def _with_checksum(record: Mapping[str, Any]) -> dict[str, Any]:
    value = dict(record)
    value.pop("journal_checksum", None)
    value["journal_checksum"] = hashlib.sha256(_canonical_bytes(value)).hexdigest()
    return value


def _verify_checksum(record: Mapping[str, Any]) -> None:
    checksum = record.get("journal_checksum")
    if not isinstance(checksum, str) or len(checksum) != 64:
        raise JournalPersistenceError("JOURNAL_CHECKSUM_MISSING_OR_INVALID")
    payload = dict(record)
    payload.pop("journal_checksum", None)
    actual = hashlib.sha256(_canonical_bytes(payload)).hexdigest()
    if not isinstance(checksum, str) or not hmac.compare_digest(checksum, actual):
        raise JournalPersistenceError("JOURNAL_CHECKSUM_MISMATCH")


def _load_and_validate(raw: bytes, schema_validator: Draft202012Validator) -> dict[str, Any]:
    try:
        decoded = raw.decode("utf-8")
        value = json.loads(decoded)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise JournalPersistenceError("JOURNAL_TEMP_OR_TARGET_INVALID_JSON") from exc
    errors = list(schema_validator.iter_errors(value))
    if errors:
        raise JournalPersistenceError("JOURNAL_SCHEMA_VALIDATION_FAILED")
    try:
        validated = validate_journal(value)
    except JournalValidationError as exc:
        raise JournalPersistenceError(str(exc)) from exc
    _verify_checksum(validated)
    return validated


def _reject_reparse_components(path: Path) -> None:
    """Reject symlink/junction/reparse components in the journal path.

    This is a fail-closed guard against a configured journal path escaping its
    intended tree. It is not a substitute for ACLs or a held lifecycle lock.
    """
    absolute = Path(os.path.abspath(path))
    current = Path(absolute.anchor)
    for part in absolute.parts[1:]:
        current = current / part
        try:
            info = current.lstat()
        except FileNotFoundError:
            continue
        attrs = getattr(info, "st_file_attributes", 0)
        reparse = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
        if stat.S_ISLNK(info.st_mode) or (attrs & reparse):
            raise JournalPersistenceError("JOURNAL_PATH_CONTAINS_REPARSE_POINT")


def _fsync_directory(directory: Path) -> None:
    """Persist directory-entry changes where directory fsync is supported."""
    if os.name == "nt":
        # Python does not expose a portable directory FlushFileBuffers handle.
        # The file itself is flushed before replace; Windows CI tests the
        # replacement semantics, but physical power-loss durability remains a
        # platform/filesystem qualification gate.
        return
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    fd = os.open(directory, flags)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)



def inspect_journal_recovery(
    path: str | os.PathLike[str],
    *,
    data_directory: str | os.PathLike[str],
    lifecycle_lease: RuntimeProcessLock,
    schema_path: str | os.PathLike[str] | None = None,
) -> dict[str, Any]:
    """Read-only recovery inventory; never promotes, rewrites, or deletes files.

    The caller must hold the updater lifecycle lease to prevent concurrent
    writers. A valid pending file is evidence only, never an auto-selected
    recovery source.
    """
    try:
        require_runtime_lease(lifecycle_lease, data_directory)
    except RuntimeLeaseRequired as exc:
        raise JournalPersistenceError(str(exc)) from exc

    target = Path(path).expanduser()
    parent = target.parent
    _reject_reparse_components(parent)
    _reject_reparse_components(target)
    if not parent.is_dir():
        return {
            "status": "JOURNAL_DIRECTORY_MISSING",
            "journal_exists": False,
            "journal_valid": None,
            "pending_files": [],
            "selected_candidate": None,
        }

    if schema_path is None:
        schema_file = Path(__file__).resolve().parents[1] / "schemas" / "windows_updater_journal.schema.json"
    else:
        schema_file = Path(schema_path)
    try:
        schema = json.loads(schema_file.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        raise JournalPersistenceError("JOURNAL_SCHEMA_UNAVAILABLE_OR_INVALID") from exc
    validator = Draft202012Validator(schema, format_checker=FormatChecker())

    journal_exists = target.exists()
    journal_valid = None
    journal_error = None
    if journal_exists:
        try:
            if not target.is_file():
                raise JournalPersistenceError("JOURNAL_TARGET_NOT_REGULAR_FILE")
            _load_and_validate(target.read_bytes(), validator)
            journal_valid = True
        except (OSError, JournalPersistenceError) as exc:
            journal_valid = False
            journal_error = str(exc) or type(exc).__name__

    pending_files = []
    for pending in sorted(parent.glob(f".{target.name}.*.pending"), key=lambda item: item.name.casefold()):
        item = {
            "name": pending.name,
            "size_bytes": None,
            "valid_journal": None,
            "validation_error": None,
        }
        try:
            _reject_reparse_components(pending)
            info = pending.stat()
            if not pending.is_file():
                raise JournalPersistenceError("PENDING_NOT_REGULAR_FILE")
            item["size_bytes"] = info.st_size
            _load_and_validate(pending.read_bytes(), validator)
            item["valid_journal"] = True
        except (OSError, JournalPersistenceError) as exc:
            item["valid_journal"] = False
            item["validation_error"] = str(exc) or type(exc).__name__
        pending_files.append(item)

    if pending_files:
        status = "PENDING_RECOVERY_REQUIRED"
    elif journal_exists and not journal_valid:
        status = "JOURNAL_INVALID"
    elif journal_valid:
        status = "READY"
    else:
        status = "JOURNAL_MISSING"

    return {
        "status": status,
        "journal_exists": journal_exists,
        "journal_valid": journal_valid,
        "journal_error": journal_error,
        "pending_files": pending_files,
        "selected_candidate": None,
    }


def write_journal_atomic(
    path: str | os.PathLike[str],
    record: Mapping[str, Any],
    *,
    data_directory: str | os.PathLike[str],
    lifecycle_lease: RuntimeProcessLock,
    schema_path: str | os.PathLike[str] | None = None,
) -> dict[str, Any]:
    """Validate and atomically publish one journal generation.

    A failed write intentionally leaves its temporary file for inspection.
    The caller must hold the updater lifecycle lease across this entire call.
    """
    try:
        require_runtime_lease(lifecycle_lease, data_directory)
    except RuntimeLeaseRequired as exc:
        raise JournalPersistenceError(str(exc)) from exc

    target = Path(path).expanduser()
    parent = target.parent
    _reject_reparse_components(parent)
    _reject_reparse_components(target)
    if not parent.is_dir():
        raise JournalPersistenceError("JOURNAL_PARENT_DIRECTORY_MISSING")
    # An orphaned/partial temp file is recovery evidence, not a candidate to
    # promote automatically. Stop until an explicit recovery procedure reviews it.
    if any(parent.glob(f".{target.name}.*.pending")):
        raise JournalPersistenceError("JOURNAL_PENDING_RECOVERY_REQUIRED")
    if schema_path is None:
        schema_file = Path(__file__).resolve().parents[1] / "schemas" / "windows_updater_journal.schema.json"
    else:
        schema_file = Path(schema_path)
    try:
        schema = json.loads(schema_file.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        raise JournalPersistenceError("JOURNAL_SCHEMA_UNAVAILABLE_OR_INVALID") from exc
    validator = Draft202012Validator(schema, format_checker=FormatChecker())

    candidate = _with_checksum(validate_journal(record))
    errors = list(validator.iter_errors(candidate))
    if errors:
        raise JournalPersistenceError("JOURNAL_SCHEMA_VALIDATION_FAILED")

    if target.exists():
        if not target.is_file():
            raise JournalPersistenceError("JOURNAL_TARGET_NOT_REGULAR_FILE")
        current = _load_and_validate(target.read_bytes(), validator)
        try:
            candidate = validate_transition(current, candidate)
        except JournalValidationError as exc:
            raise JournalPersistenceError(str(exc)) from exc
    elif candidate["state"] != "LEASED" or candidate["sequence"] != 0:
        raise JournalPersistenceError("JOURNAL_INITIAL_STATE_INVALID")

    payload = _canonical_bytes(candidate)
    fd = None
    temp_path: Path | None = None
    try:
        fd, temp_name = tempfile.mkstemp(
            prefix=f".{target.name}.", suffix=".pending", dir=parent
        )
        temp_path = Path(temp_name)
        with os.fdopen(fd, "wb", closefd=True) as stream:
            fd = None
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())

        # Read back the exact bytes from disk; do not trust the in-memory value.
        written = temp_path.read_bytes()
        if written != payload:
            raise JournalPersistenceError("JOURNAL_TEMP_READBACK_MISMATCH")
        verified = _load_and_validate(written, validator)
        if verified != candidate:
            raise JournalPersistenceError("JOURNAL_TEMP_CONTENT_MISMATCH")

        # Same-directory replace avoids cross-volume copy semantics.
        os.replace(temp_path, target)
        _fsync_directory(parent)

        # A post-publication verification failure is reported, never repaired
        # destructively. Preserve whatever evidence remains on disk.
        published = _load_and_validate(target.read_bytes(), validator)
        if published != candidate:
            raise JournalPersistenceError("JOURNAL_PUBLISHED_CONTENT_MISMATCH")
        return published
    except JournalPersistenceError:
        raise
    except OSError as exc:
        raise JournalPersistenceError("JOURNAL_ATOMIC_PUBLISH_FAILED") from exc
    finally:
        if fd is not None:
            os.close(fd)
        # Deliberately do not unlink temp_path on failure: retain evidence.
