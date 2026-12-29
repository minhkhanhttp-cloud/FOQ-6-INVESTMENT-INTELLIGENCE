"""Synthetic-only tests for in-memory checksum manifest verification."""
import copy
import hashlib
import json
import unittest

from tools.hpr02_checksum_manifest_validator import validate_checksum_manifest


MANIFEST_PATH = "evidence/checksum-manifest.json"
ARTIFACT_PATH = "evidence/event-0001.json"
RUN_ID = "checksum-synthetic-run-01"
RAW = b'{"record_type":"event","synthetic":true}\n'


def make_case():
    manifest = {
        "record_type": "checksum_manifest",
        "schema_version": "0.1.0",
        "run_id": RUN_ID,
        "artifacts": [{
            "artifact_id": "artifact-synthetic-001",
            "relative_path": ARTIFACT_PATH,
            "byte_length": len(RAW),
            "digest": {
                "algorithm": "sha256",
                "encoding": "hex_lower",
                "value": hashlib.sha256(RAW).hexdigest(),
                "scope": "raw_file_bytes",
            },
        }],
    }
    return manifest, {ARTIFACT_PATH: RAW}


def run_manifest(manifest, artifacts, *, path=MANIFEST_PATH, expected_digest=None, run_id=RUN_ID):
    raw = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")
    digest = expected_digest or hashlib.sha256(raw).hexdigest()
    return validate_checksum_manifest(
        raw,
        manifest_path=path,
        expected_manifest_digest=digest,
        artifacts=artifacts,
        expected_run_id=run_id,
    )


class HPR02ChecksumManifestValidatorTests(unittest.TestCase):
    def test_valid_manifest_and_exact_bytes_pass(self):
        manifest, artifacts = make_case()
        result = run_manifest(manifest, artifacts)
        self.assertEqual(result["classification"], "PASS", result)
        self.assertEqual(result["artifact_ids"], ["artifact-synthetic-001"])
        self.assertIn(MANIFEST_PATH, result["artifact_paths"])

    def test_artifact_inputs_are_not_mutated(self):
        manifest, artifacts = make_case()
        original_manifest = copy.deepcopy(manifest)
        original_artifacts = dict(artifacts)
        run_manifest(manifest, artifacts)
        self.assertEqual(manifest, original_manifest)
        self.assertEqual(artifacts, original_artifacts)

    def test_missing_artifact_bytes_are_blocked(self):
        manifest, _ = make_case()
        result = run_manifest(manifest, {})
        self.assertEqual(result["classification"], "BLOCKED")
        self.assertIn("ARTIFACT_BYTES_MISSING", result["blocked_reasons"])

    def test_unlisted_artifact_bytes_fail(self):
        manifest, artifacts = make_case()
        artifacts["evidence/unlisted.json"] = b"extra"
        result = run_manifest(manifest, artifacts)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("UNLISTED_ARTIFACT_BYTES", result["failures"])

    def test_artifact_digest_mismatch_fails(self):
        manifest, artifacts = make_case()
        manifest["artifacts"][0]["digest"]["value"] = "1" * 64
        result = run_manifest(manifest, artifacts)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("ARTIFACT_DIGEST_MISMATCH", result["failures"])

    def test_artifact_byte_length_mismatch_fails(self):
        manifest, artifacts = make_case()
        manifest["artifacts"][0]["byte_length"] += 1
        result = run_manifest(manifest, artifacts)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("ARTIFACT_BYTE_LENGTH_MISMATCH", result["failures"])

    def test_duplicate_artifact_id_fails(self):
        manifest, artifacts = make_case()
        duplicate = copy.deepcopy(manifest["artifacts"][0])
        duplicate["relative_path"] = "evidence/event-0002.json"
        manifest["artifacts"].append(duplicate)
        artifacts[duplicate["relative_path"]] = RAW
        result = run_manifest(manifest, artifacts)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("ARTIFACT_ID_DUPLICATE", result["failures"])

    def test_duplicate_artifact_path_fails(self):
        manifest, artifacts = make_case()
        duplicate = copy.deepcopy(manifest["artifacts"][0])
        duplicate["artifact_id"] = "artifact-synthetic-002"
        manifest["artifacts"].append(duplicate)
        result = run_manifest(manifest, artifacts)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("ARTIFACT_PATH_DUPLICATE", result["failures"])

    def test_manifest_cannot_include_itself(self):
        manifest, artifacts = make_case()
        entry = copy.deepcopy(manifest["artifacts"][0])
        entry["relative_path"] = MANIFEST_PATH
        manifest["artifacts"] = [entry]
        artifacts[MANIFEST_PATH] = RAW
        result = run_manifest(manifest, artifacts)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("CHECKSUM_MANIFEST_SELF_INCLUDED", result["failures"])

    def test_parent_traversal_path_fails(self):
        manifest, artifacts = make_case()
        manifest["artifacts"][0]["relative_path"] = "../escape"
        result = run_manifest(manifest, artifacts)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("ARTIFACT_PATH_UNSAFE", result["failures"])

    def test_manifest_path_must_be_relative_and_normalized(self):
        manifest, artifacts = make_case()
        result = run_manifest(manifest, artifacts, path="../checksum.json")
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("CHECKSUM_MANIFEST_PATH_UNSAFE", result["failures"])

    def test_unsupported_digest_algorithm_fails(self):
        manifest, artifacts = make_case()
        manifest["artifacts"][0]["digest"]["algorithm"] = "md5"
        result = run_manifest(manifest, artifacts)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("ARTIFACT_DIGEST_ALGORITHM_UNSUPPORTED", result["failures"])

    def test_invalid_digest_hex_fails(self):
        manifest, artifacts = make_case()
        manifest["artifacts"][0]["digest"]["value"] = "not-hex"
        result = run_manifest(manifest, artifacts)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("ARTIFACT_DIGEST_FORMAT_INVALID", result["failures"])

    def test_digest_scope_must_be_raw_file_bytes(self):
        manifest, artifacts = make_case()
        manifest["artifacts"][0]["digest"]["scope"] = "canonical_json_bytes"
        result = run_manifest(manifest, artifacts)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("ARTIFACT_DIGEST_SCOPE_INVALID", result["failures"])

    def test_run_id_mismatch_fails(self):
        manifest, artifacts = make_case()
        result = run_manifest(manifest, artifacts, run_id="other-run")
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("CHECKSUM_MANIFEST_RUN_ID_MISMATCH", result["failures"])

    def test_empty_manifest_artifact_list_fails(self):
        manifest, _ = make_case()
        manifest["artifacts"] = []
        result = run_manifest(manifest, {})
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("CHECKSUM_MANIFEST_ARTIFACT_LIST_INVALID", result["failures"])

    def test_detached_manifest_digest_mismatch_fails(self):
        manifest, artifacts = make_case()
        result = run_manifest(manifest, artifacts, expected_digest="0" * 64)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("CHECKSUM_MANIFEST_DETACHED_DIGEST_MISMATCH", result["failures"])
        self.assertNotIn(MANIFEST_PATH, result["artifact_paths"])

    def test_duplicate_manifest_json_keys_fail(self):
        raw = b'{"record_type":"checksum_manifest","record_type":"checksum_manifest"}'
        result = validate_checksum_manifest(
            raw,
            manifest_path=MANIFEST_PATH,
            expected_manifest_digest=hashlib.sha256(raw).hexdigest(),
            artifacts={},
            expected_run_id=RUN_ID,
        )
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("CHECKSUM_MANIFEST_BYTES_INVALID", result["failures"])

    def test_invalid_utf8_manifest_bytes_fail(self):
        raw = b'{"record_type":"checksum_manifest","bad":"\xff"}'
        result = validate_checksum_manifest(
            raw,
            manifest_path=MANIFEST_PATH,
            expected_manifest_digest=hashlib.sha256(raw).hexdigest(),
            artifacts={},
            expected_run_id=RUN_ID,
        )
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("CHECKSUM_MANIFEST_BYTES_INVALID", result["failures"])

    def test_invalid_artifact_inventory_input_is_blocked(self):
        manifest, artifacts = make_case()
        raw = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")
        result = validate_checksum_manifest(
            raw,
            manifest_path=MANIFEST_PATH,
            expected_manifest_digest=hashlib.sha256(raw).hexdigest(),
            artifacts=None,
            expected_run_id=RUN_ID,
        )
        self.assertEqual(result["classification"], "BLOCKED")
        self.assertIn("ARTIFACT_BYTE_INVENTORY_INVALID", result["blocked_reasons"])

    def test_missing_manifest_bytes_are_blocked(self):
        result = validate_checksum_manifest(
            b"",
            manifest_path=MANIFEST_PATH,
            expected_manifest_digest="0" * 64,
            artifacts={},
            expected_run_id=RUN_ID,
        )
        self.assertEqual(result["classification"], "BLOCKED")
        self.assertIn("CHECKSUM_MANIFEST_BYTES_MISSING", result["blocked_reasons"])


if __name__ == "__main__":
    unittest.main()
