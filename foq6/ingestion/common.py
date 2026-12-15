"""Shared deterministic serialization, timestamp and schema helpers."""
from datetime import datetime
import hashlib
import json
from pathlib import Path


def parse_aware_datetime(value, field):
    if not isinstance(value, str):
        raise ValueError(f"{field} must be an ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a UTC offset")
    return parsed


def canonical_json_bytes(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def sha256_hex(payload):
    return hashlib.sha256(payload).hexdigest()


def validate_schema(record, schema_name, schema_dir=None):
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError as exc:  # pragma: no cover - declared test dependency
        raise RuntimeError("jsonschema is required for FOQ-6 contract validation") from exc
    root = Path(schema_dir) if schema_dir else Path(__file__).resolve().parents[2] / "schemas"
    schema = json.loads((root / schema_name).read_text(encoding="utf-8"))
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(record)
    return record
