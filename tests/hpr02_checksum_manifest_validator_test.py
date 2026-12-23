"""Synthetic-only tests for in-memory checksum manifest verification."""
import copy
import hashlib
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


class HPR02ChecksumManifestValidatorTests(unittest.TestCase):
    def test_valid_manifest_and_exact_bytes_pass(self):
        manifest, artifacts = make_case()
        result = validate_checksum_manifest(
            manifest, manifest_path=MANIFEST_PATH, artifacts=artifacts, expected_run_id=RUN_ID
        )
        self.assertEqual(result["classification"], "PASS", result)
        self.assertEqual(result["artifact_ids"], ["artifact-synthetic-001"])
        self.assertIn(MANIFEST_PATH, result["artifact_paths"])

    def test_manifest_and_artifact_inputs_are_not_mutated(self):
        manifest, artifacts = make_case()
        original_manifest = copy.deepcopy(manifest)
        original_artifacts = dict(artifacts)
        validate_checksum_manifest(
            manifest, manifest_path=MANIFEST_PATH, artifacts=artifacts, expected_run_id=RUN_ID
        )
        self.assertEqual(manifest, original_manifest)
        self.assertEqual(artifacts, original_artifacts)

    def test_missing_artifact_bytes_are_blocked(self):
        manifest, _ = make_case()
        result = validate_checksum_manifest(
            manifest, manifest_path=MANIFEST_PATH, artifacts={}, expected_run_id=RUN_ID
        )
        self.assertEqual(result["classification"], "BLOCKED")
        self.assertIn("ARTIFACT_BYTES_MISSING", result["blocked_reasons"])

    def test_unlisted_artifact_bytes_fail(self):
        manifest, artifacts = make_case()
        artifacts["evidence/unlisted.json"] = b"extra"
        result = validate_checksum_manifest(
            manifest, manifest_path=MANIFEST_PATH, artifacts=artifacts, expected_run_id=RUN_ID
        )
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("UNLISTED_ARTIFACT_BYTES", result["failures"])

    def test_digest_mismatch_fails(self):
        manifest, artifacts = make_case()
        manifest["artifacts"][0]["digest"]["value"] = "1" * 64
        result = validate_checksum_manifest(
            manifest, manifest_path=MANIFEST_PATH, artifacts=artifacts, expected_run_id=RUN_ID
        )
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("ARTIFACT_DIGEST_MISMATCH", result["failures"])

    def test_byte_length_mismatch_fails(self):
        manifest, artifacts = make_case()
        manifest["artifacts"][0]["byte_length"] += 1
        result = validate_checksum_manifest(
            manifest, manifest_path=MANIFEST_PATH, artifacts=artifacts, expected_run_id=RUN_ID
        )
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("ARTIFACT_BYTE_LENGTH_MISMATCH", result["failures"])

    def test_duplicate_artifact_id_fails(self):
        manifest, artifacts = make_case()
        duplicate = copy.deepcopy(manifest["artifacts"][0])
        duplicate["relative_path"] = "evidence/event-0002.json"
        manifest["artifacts"].append(duplicate)
        artifacts[duplicate["relative_path"]] = RAW
        result = validate_checksum_manifest(
            manifest, manifest_path=MANIFEST_PATH, artifacts=artifacts, expected_run_id=RUN_ID
        )
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("ARTIFACT_ID_DUPLICATE", result["failures"])

    def test_duplicate_artifact_path_fails(self):
        manifest, artifacts = make_case()
        duplicate = copy.deepcopy(manifest["artifacts"][0])
        duplicate["artifact_id"] = "artifact-synthetic-002"
        manifest["artifacts"].append(duplicate)
        result = validate_checksum_manifest(
            manifest, manifest_path=MANIFEST_PATH, artifacts=artifacts, expected_run_id=RUN_ID
        )
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("ARTIFACT_PATH_DUPLICATE", result["failures"])

    def test_manifest_cannot_include_itself(self):
        manifest, artifacts = make_case()
        entry = copy.deepcopy(manifest["artifacts"][0])
        entry["relative_path"] = MANIFEST_PATH
        manifest["artifacts"] = [entry]
        artifacts[MANIFEST_PATH] = RAW
        result = validate_checksum_manifest(
            manifest, manifest_path=MANIFEST_PATH, artifacts=artifacts, expected_run_id=RUN_ID
        )
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("CHECKSUM_MANIFEST_SELF_INCLUDED", result["failures"])

    def test_parent_traversal_path_fails(self):
        manifest, artifacts = make_case()
        manifest["artifacts"][0]["relative_path"] = "../escape"
        result = validate_checksum_manifest(
            manifest, manifest_path=MANIFEST_PATH, artifacts=artifacts, expected_run_id=RUN_ID
        )
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("ARTIFACT_PATH_UNSAFE", result["failures"])

    def test_manifest_path_must_be_relative_and_normalized(self):
        manifest, artifacts = make_case()
        result = validate_checksum_manifest(
            manifest, manifest_path="../checksum.json", artifacts=artifacts, expected_run_id=RUN_ID
        )
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("CHECKSUM_MANIFEST_PATH_UNSAFE", result["failures"])

    def test_unsupported_digest_algorithm_fails(self):
        manifest, artifacts = make_case()
        manifest["artifacts"][0]["digest"]["algorithm"] = "md5"
        result = validate_checksum_manifest(
            manifest, manifest_path=MANIFEST_PATH, artifacts=artifacts, expected_run_id=RUN_ID
        )
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("ARTIFACT_DIGEST_ALGORITHM_UNSUPPORTED", result["failures"])

    def test_invalid_digest_hex_fails(self):
        manifest, artifacts = make_case()
        manifest["artifacts"][0]["digest"]["value"] = "not-hex"
        result = validate_checksum_manifest(
            manifest, manifest_path=MANIFEST_PATH, artifacts=artifacts, expected_run_id=RUN_ID
        )
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("ARTIFACT_DIGEST_FORMAT_INVALID", result["failures"])

    def test_digest_scope_must_be_raw_file_bytes(self):
        manifest, artifacts = make_case()
        manifest["artifacts"][0]["digest"]["scope"] = "canonical_json_bytes"
        result = validate_checksum_manifest(
            manifest, manifest_path=MANIFEST_PATH, artifacts=artifacts, expected_run_id=RUN_ID
        )
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("ARTIFACT_DIGEST_SCOPE_INVALID", result["failures"])

    def test_run_id_mismatch_fails(self):
        manifest, artifacts = make_case()
        result = validate_checksum_manifest(
            manifest, manifest_path=MANIFEST_PATH, artifacts=artifacts, expected_run_id="other-run"
        )
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("CHECKSUM_MANIFEST_RUN_ID_MISMATCH", result["failures"])

    def test_empty_manifest_artifact_list_fails(self):
        manifest, artifacts = make_case()
        manifest["artifacts"] = []
        result = validate_checksum_manifest(
            manifest, manifest_path=MANIFEST_PATH, artifacts={}, expected_run_id=RUN_ID
        )
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("CHECKSUM_MANIFEST_ARTIFACT_LIST_INVALID", result["failures"])


if __name__ == "__main__":
    unittest.main()
