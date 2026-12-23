"""Read-only in-memory checksum-manifest verifier for HPR-02 evidence.

The caller supplies raw manifest bytes and already-read artifact bytes. This
module performs no file, network, process, fixture, cleanup, or updater I/O.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import PurePosixPath
from typing import Any, Mapping


def _safe_relative_path(value: Any) -> bool:
    if not isinstance(value, str) or not value or "\\" in value or "\x00" in value:
        return False
    path = PurePosixPath(value)
    return (
        not path.is_absolute()
        and ".." not in path.parts
        and "." not in path.parts
        and ":" not in value
        and path.as_posix() == value
    )


def _pairs_no_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON member: {key!r}")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise ValueError(f"non-finite JSON constant is forbidden: {value}")


def validate_checksum_manifest(
    manifest_bytes: bytes,
    *,
    manifest_path: str,
    expected_manifest_digest: str,
    artifacts: Mapping[str, bytes],
    expected_run_id: str,
) -> dict[str, Any]:
    """Verify detached manifest bytes and exact artifact paths, lengths and SHA-256."""
    failures: set[str] = set()
    blocked: set[str] = set()

    def fail(code: str) -> None:
        failures.add(code)

    def block(code: str) -> None:
        blocked.add(code)

    if not isinstance(artifacts, Mapping):
        return _result("BLOCKED", failures, {"ARTIFACT_BYTE_INVENTORY_INVALID"}, [], [], 0)
    if not isinstance(manifest_bytes, bytes) or not manifest_bytes:
        block("CHECKSUM_MANIFEST_BYTES_MISSING")
        return _result("BLOCKED", failures, blocked, [], [], 0)

    manifest_digest_valid = (
        isinstance(expected_manifest_digest, str)
        and re.fullmatch(r"[0-9a-f]{64}", expected_manifest_digest) is not None
        and hashlib.sha256(manifest_bytes).hexdigest() == expected_manifest_digest
    )
    if not manifest_digest_valid:
        fail("CHECKSUM_MANIFEST_DETACHED_DIGEST_MISMATCH")

    try:
        manifest = json.loads(
            manifest_bytes.decode("utf-8", errors="strict"),
            object_pairs_hook=_pairs_no_duplicates,
            parse_constant=_reject_constant,
        )
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
        fail("CHECKSUM_MANIFEST_BYTES_INVALID")
        manifest = None

    if not isinstance(manifest, dict):
        fail("CHECKSUM_MANIFEST_OBJECT_INVALID")
        manifest = {}

    if not _safe_relative_path(manifest_path):
        fail("CHECKSUM_MANIFEST_PATH_UNSAFE")
    if set(manifest) != {"record_type", "schema_version", "run_id", "artifacts"}:
        fail("CHECKSUM_MANIFEST_FIELDS_INVALID")
    if manifest.get("record_type") != "checksum_manifest":
        fail("CHECKSUM_MANIFEST_RECORD_TYPE_INVALID")
    if manifest.get("schema_version") != "0.1.0":
        fail("CHECKSUM_MANIFEST_VERSION_UNSUPPORTED")
    if manifest.get("run_id") != expected_run_id:
        fail("CHECKSUM_MANIFEST_RUN_ID_MISMATCH")

    entries = manifest.get("artifacts")
    if not isinstance(entries, list) or not entries:
        fail("CHECKSUM_MANIFEST_ARTIFACT_LIST_INVALID")
        entries = []

    artifact_ids: list[str] = []
    paths: list[str] = []
    seen_ids: set[str] = set()
    seen_paths: set[str] = set()

    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {
            "artifact_id", "relative_path", "byte_length", "digest"
        }:
            fail("CHECKSUM_MANIFEST_ENTRY_FIELDS_INVALID")
            continue

        artifact_id = entry.get("artifact_id")
        relative_path = entry.get("relative_path")
        byte_length = entry.get("byte_length")
        digest = entry.get("digest")

        if not isinstance(artifact_id, str) or not artifact_id:
            fail("ARTIFACT_ID_INVALID")
        elif artifact_id in seen_ids:
            fail("ARTIFACT_ID_DUPLICATE")
        else:
            seen_ids.add(artifact_id)
            artifact_ids.append(artifact_id)

        if not _safe_relative_path(relative_path):
            fail("ARTIFACT_PATH_UNSAFE")
            continue
        if relative_path == manifest_path:
            fail("CHECKSUM_MANIFEST_SELF_INCLUDED")
        if relative_path in seen_paths:
            fail("ARTIFACT_PATH_DUPLICATE")
        else:
            seen_paths.add(relative_path)
            paths.append(relative_path)

        if not isinstance(byte_length, int) or isinstance(byte_length, bool) or byte_length < 0:
            fail("ARTIFACT_BYTE_LENGTH_INVALID")

        if not isinstance(digest, dict) or set(digest) != {"algorithm", "encoding", "value", "scope"}:
            fail("ARTIFACT_DIGEST_ENVELOPE_INVALID")
            continue
        if digest.get("algorithm") != "sha256":
            fail("ARTIFACT_DIGEST_ALGORITHM_UNSUPPORTED")
        if digest.get("encoding") != "hex_lower":
            fail("ARTIFACT_DIGEST_ENCODING_UNSUPPORTED")
        value = digest.get("value")
        if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{64}", value) is None:
            fail("ARTIFACT_DIGEST_FORMAT_INVALID")
        if digest.get("scope") != "raw_file_bytes":
            fail("ARTIFACT_DIGEST_SCOPE_INVALID")

        if relative_path not in artifacts:
            block("ARTIFACT_BYTES_MISSING")
            continue
        raw = artifacts[relative_path]
        if not isinstance(raw, bytes):
            fail("ARTIFACT_BYTES_TYPE_INVALID")
            continue
        if isinstance(byte_length, int) and not isinstance(byte_length, bool) and len(raw) != byte_length:
            fail("ARTIFACT_BYTE_LENGTH_MISMATCH")
        if isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value):
            if hashlib.sha256(raw).hexdigest() != value:
                fail("ARTIFACT_DIGEST_MISMATCH")

    supplied_paths = set(artifacts.keys())
    if supplied_paths - seen_paths:
        fail("UNLISTED_ARTIFACT_BYTES")
    if seen_paths - supplied_paths:
        block("ARTIFACT_BYTES_MISSING")

    if failures:
        classification = "FAIL"
    elif blocked:
        classification = "BLOCKED"
    else:
        classification = "PASS"

    verified_paths = sorted(paths)
    if manifest_digest_valid and _safe_relative_path(manifest_path):
        verified_paths.append(manifest_path)

    return _result(classification, failures, blocked, artifact_ids, verified_paths, len(paths))


def _result(
    classification: str,
    failures: set[str],
    blocked: set[str],
    artifact_ids: list[str],
    artifact_paths: list[str],
    artifacts_checked: int,
) -> dict[str, Any]:
    return {
        "validator": "hpr02-checksum-manifest-validator",
        "validator_version": "0.1.0",
        "scope": "in-memory-artifact-byte-integrity-only",
        "side_effects": "none",
        "classification": classification,
        "failures": sorted(failures),
        "blocked_reasons": sorted(blocked),
        "artifact_ids": sorted(artifact_ids),
        "artifact_paths": sorted(artifact_paths),
        "artifacts_checked": artifacts_checked,
        "limitations": [
            "detached digest establishes byte identity, not artifact provenance",
            "durable storage and retention are not established",
            "no filesystem reads or writes are performed",
            "this result is not an HPR-02 qualification result",
        ],
    }
