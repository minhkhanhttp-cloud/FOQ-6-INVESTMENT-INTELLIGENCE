"""Read-only in-memory checksum-manifest verifier for HPR-02 evidence.

The caller supplies already-read artifact bytes. This module performs no file,
network, process, fixture, cleanup, or updater operations.
"""
from __future__ import annotations

import hashlib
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


def validate_checksum_manifest(
    manifest: dict[str, Any],
    *,
    manifest_path: str,
    artifacts: Mapping[str, bytes],
    expected_run_id: str,
) -> dict[str, Any]:
    """Verify exact path inventory, byte lengths and SHA-256 digests in memory."""
    failures: set[str] = set()
    blocked: set[str] = set()

    def fail(code: str) -> None:
        failures.add(code)

    def block(code: str) -> None:
        blocked.add(code)

    if not isinstance(manifest, dict) or not isinstance(artifacts, Mapping):
        return _malformed()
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

    return {
        "validator": "hpr02-checksum-manifest-validator",
        "validator_version": "0.1.0",
        "scope": "in-memory-artifact-byte-integrity-only",
        "side_effects": "none",
        "classification": classification,
        "failures": sorted(failures),
        "blocked_reasons": sorted(blocked),
        "artifact_ids": sorted(artifact_ids),
        "artifact_paths": sorted([*paths, manifest_path]) if _safe_relative_path(manifest_path) else sorted(paths),
        "artifacts_checked": len(paths),
        "limitations": [
            "artifact provenance and durable storage are not established",
            "manifest bytes require a detached provenance check by the caller",
            "no filesystem reads or writes are performed",
            "this result is not an HPR-02 qualification result",
        ],
    }


def _malformed() -> dict[str, Any]:
    return {
        "validator": "hpr02-checksum-manifest-validator",
        "validator_version": "0.1.0",
        "scope": "in-memory-artifact-byte-integrity-only",
        "side_effects": "none",
        "classification": "BLOCKED",
        "failures": [],
        "blocked_reasons": ["MALFORMED_CHECKSUM_MANIFEST_INPUT"],
        "artifact_ids": [],
        "artifact_paths": [],
        "artifacts_checked": 0,
        "limitations": ["input could not be safely evaluated"],
    }
