#!/usr/bin/env python3
"""Read-only structural validator for synthetic HPR-02 evidence schema vectors.

This tool reads repository-controlled schemas and JSON vectors only. It never
creates fixtures, modifies files, performs cleanup, or executes test actions.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.metadata
import json
import sys
from pathlib import Path
from typing import Any

import jsonschema
import rfc8785


SCHEMA_DIR = Path("schemas/hpr02/evidence/v0.1")
VECTOR_DIR = Path("tests/fixtures/hpr02_schema_v0_1")
ADVERSARIAL_VECTORS_PATH = VECTOR_DIR / "negative-vectors.json"
SCHEMA_TO_VECTOR = {
    "run-manifest.schema.json": "run-manifest.json",
    "test-case.schema.json": "test-case.json",
    "event.schema.json": "event.json",
    "sentinel-manifest.schema.json": "sentinel-manifest.json",
    "assertion-result.schema.json": "assertion-result.json",
    "final-result.schema.json": "final-result.json",
    "checksum-manifest.schema.json": "checksum-manifest.json",
}


class DuplicateKeyError(ValueError):
    pass


def _pairs_no_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateKeyError(f"duplicate JSON object member: {key!r}")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise ValueError(f"non-finite JSON number is forbidden: {value}")


def _check_unicode_scalars(value: Any, location: str = "$") -> None:
    if isinstance(value, str):
        if any(0xD800 <= ord(char) <= 0xDFFF for char in value):
            raise ValueError(f"unpaired surrogate code point at {location}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _check_unicode_scalars(item, f"{location}[{index}]")
    elif isinstance(value, dict):
        for key, item in value.items():
            _check_unicode_scalars(key, f"{location}.<key>")
            _check_unicode_scalars(item, f"{location}.{key}")


def _check_safe_numbers(value: Any, location: str = "$") -> None:
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return
    if isinstance(value, int):
        if abs(value) > 9007199254740991:
            raise ValueError(f"integer outside interoperable JCS range at {location}")
    elif isinstance(value, float):
        if not (float("-inf") < value < float("inf")):
            raise ValueError(f"non-finite number at {location}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _check_safe_numbers(item, f"{location}[{index}]")
    elif isinstance(value, dict):
        for key, item in value.items():
            _check_safe_numbers(item, f"{location}.{key}")



def _apply_mutation(instance: dict[str, Any], mutation: dict[str, Any]) -> None:
    if set(mutation) != {"operation", "path", "value"}:
        raise ValueError("mutation must contain exactly operation, path, and value")
    if mutation["operation"] != "set":
        raise ValueError("only the allow-listed set mutation is supported")
    path = mutation["path"]
    if not isinstance(path, list) or not path or len(path) > 8:
        raise ValueError("mutation path must be a non-empty list of at most 8 segments")
    current: Any = instance
    for segment in path[:-1]:
        if isinstance(current, dict) and isinstance(segment, str) and segment in current:
            current = current[segment]
        elif isinstance(current, list) and isinstance(segment, int) and not isinstance(segment, bool) and 0 <= segment < len(current):
            current = current[segment]
        else:
            raise ValueError(f"mutation path does not resolve safely: {path!r}")
    final = path[-1]
    if isinstance(current, dict) and isinstance(final, str):
        current[final] = mutation["value"]
    elif isinstance(current, list) and isinstance(final, int) and not isinstance(final, bool) and 0 <= final < len(current):
        current[final] = mutation["value"]
    else:
        raise ValueError(f"mutation target is not an existing object/list location: {path!r}")


def _safe_read_path(root: Path, relative: Path) -> Path:
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"unsafe repository-relative path: {relative}")
    candidate = root / relative
    current = root
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError(f"symlink path component is not allowed: {relative}")
    resolved = candidate.resolve(strict=True)
    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise ValueError(f"path escapes repository root: {relative}") from exc
    if not resolved.is_file():
        raise ValueError(f"expected regular file: {relative}")
    return resolved


def _parse_json_bytes(raw: bytes) -> Any:
    text = raw.decode("utf-8", errors="strict")
    value = json.loads(
        text,
        object_pairs_hook=_pairs_no_duplicates,
        parse_constant=_reject_constant,
    )
    _check_unicode_scalars(value)
    _check_safe_numbers(value)
    return value


def _load_json(path: Path) -> Any:
    value = _parse_json_bytes(path.read_bytes())
    if not isinstance(value, dict):
        raise ValueError("evidence record must be a JSON object")
    return value


def parse_event_jsonl(data: bytes) -> list[dict[str, Any]]:
    """Parse a complete LF-terminated JSONL event stream in memory only."""
    if not isinstance(data, bytes) or not data:
        raise ValueError("event JSONL stream must be non-empty bytes")
    if not data.endswith(b"\n"):
        raise ValueError("partial final event line: stream lacks terminal LF")
    lines = data.splitlines()
    if not lines:
        raise ValueError("event JSONL stream contains no records")
    events: list[dict[str, Any]] = []
    for line_number, line in enumerate(lines, start=1):
        if not line:
            raise ValueError(f"blank event JSONL line at {line_number}")
        value = _parse_json_bytes(line)
        if not isinstance(value, dict) or value.get("record_type") != "event":
            raise ValueError(f"line {line_number} is not an event object")
        events.append(value)
    return events


def _validate_instance(schema: dict[str, Any], instance: dict[str, Any]) -> list[str]:
    jsonschema.Draft202012Validator.check_schema(schema)
    validator = jsonschema.Draft202012Validator(
        schema, format_checker=jsonschema.FormatChecker()
    )
    errors = sorted(validator.iter_errors(instance), key=lambda error: list(error.absolute_path))
    return [
        f"{'/'.join(str(part) for part in error.absolute_path) or '$'}: {error.message}"
        for error in errors
    ]


def run(root: Path) -> dict[str, Any]:
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("repository root must be a directory")

    expected_versions = {
        "attrs": "25.4.0",
        "jsonschema": "4.26.0",
        "jsonschema-specifications": "2025.9.1",
        "referencing": "0.37.0",
        "rpds-py": "0.30.0",
        "rfc8785": "0.1.4",
        "typing-extensions": "4.15.0",
    }
    actual_versions = {
        package: importlib.metadata.version(package)
        for package in expected_versions
    }
    if actual_versions != expected_versions:
        raise RuntimeError(
            f"dependency pin mismatch: expected {expected_versions}, got {actual_versions}"
        )

    rows: list[dict[str, Any]] = []
    schema_cache: dict[str, dict[str, Any]] = {}
    for schema_name, vector_name in SCHEMA_TO_VECTOR.items():
        schema_path = _safe_read_path(root, SCHEMA_DIR / schema_name)
        schema = _load_json(schema_path)
        schema_cache[schema_name] = schema
        for category in ("valid", "invalid"):
            filename = vector_name if category == "valid" else f"missing-schema-version-{vector_name}"
            record_path = _safe_read_path(root, VECTOR_DIR / category / filename)
            record = _load_json(record_path)
            errors = _validate_instance(schema, record)
            expected_valid = category == "valid"
            actual_valid = not errors
            canonical = rfc8785.dumps(record)
            digest = hashlib.sha256(canonical).hexdigest()
            rows.append({
                "schema": str(SCHEMA_DIR / schema_name),
                "vector": str(VECTOR_DIR / category / filename),
                "expected_valid": expected_valid,
                "actual_valid": actual_valid,
                "vector_test_passed": expected_valid == actual_valid,
                "validation_errors": errors,
                "canonical_json_bytes": len(canonical),
                "canonical_sha256": digest,
            })


    adversarial_path = _safe_read_path(root, ADVERSARIAL_VECTORS_PATH)
    adversarial = _load_json(adversarial_path)
    if adversarial.get("vector_set") != "hpr02-schema-negative-vectors-v0.1":
        raise ValueError("unsupported adversarial vector-set identifier")
    if adversarial.get("synthetic_only") is not True:
        raise ValueError("adversarial vectors must declare synthetic_only=true")
    adversarial_vectors = adversarial.get("vectors")
    if not isinstance(adversarial_vectors, list):
        raise ValueError("adversarial vectors must be an array")
    seen_case_ids: set[str] = set()
    for vector in adversarial_vectors:
        if not isinstance(vector, dict) or set(vector) != {"case_id", "schema", "source", "mutations"}:
            raise ValueError("each adversarial vector must contain exactly case_id, schema, source, mutations")
        case_id = vector["case_id"]
        schema_name = vector["schema"]
        if not isinstance(case_id, str) or not case_id or case_id in seen_case_ids:
            raise ValueError("adversarial case_id must be non-empty and unique")
        seen_case_ids.add(case_id)
        if schema_name not in SCHEMA_TO_VECTOR or vector["source"] != SCHEMA_TO_VECTOR[schema_name]:
            raise ValueError(f"adversarial vector references an unapproved schema/source: {case_id}")
        mutations = vector["mutations"]
        if not isinstance(mutations, list) or not mutations or len(mutations) > 4:
            raise ValueError(f"adversarial vector must contain 1 to 4 mutations: {case_id}")
        source_path = _safe_read_path(root, VECTOR_DIR / "valid" / vector["source"])
        instance = copy.deepcopy(_load_json(source_path))
        for mutation in mutations:
            if not isinstance(mutation, dict):
                raise ValueError(f"mutation must be an object: {case_id}")
            _apply_mutation(instance, mutation)
        errors = _validate_instance(schema_cache[schema_name], instance)
        canonical = rfc8785.dumps(instance)
        digest = hashlib.sha256(canonical).hexdigest()
        rows.append({
            "schema": str(SCHEMA_DIR / schema_name),
            "vector": str(ADVERSARIAL_VECTORS_PATH) + "#" + case_id,
            "expected_valid": False,
            "actual_valid": not errors,
            "vector_test_passed": bool(errors),
            "validation_errors": errors,
            "canonical_json_bytes": len(canonical),
            "canonical_sha256": digest,
        })

    passed = sum(row["vector_test_passed"] for row in rows)
    return {
        "validator": "hpr02-read-only-schema-validator",
        "validator_version": "0.1.0",
        "scope": "schema-structure-and-canonicalization-only",
        "side_effects": "read-only",
        "dependency_versions": actual_versions,
        "vectors_total": len(rows),
        "vectors_passed": passed,
        "vectors_failed": len(rows) - passed,
        "classification": "PASS" if passed == len(rows) else "FAIL",
        "limitations": [
            "cross-record consistency is not validated",
            "artifact closure and evidence authenticity are not validated",
            "no fixture creation or test execution is performed",
            "this result is not an HPR-02 qualification result",
        ],
        "vectors": rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        report = run(args.repo_root)
    except Exception as exc:  # fail closed; report exception type and reason only
        print(json.dumps({
            "validator": "hpr02-read-only-schema-validator",
            "classification": "BLOCKED",
            "error_type": type(exc).__name__,
            "error": str(exc),
        }, sort_keys=True))
        return 2
    print(json.dumps(report, ensure_ascii=False, sort_keys=True, separators=(",", ":")))
    return 0 if report["classification"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
