"""Synthetic-only tests for the pure in-memory HPR-02 cross-record validator."""
import copy
import json
import unittest
from pathlib import Path

from tools.hpr02_cross_record_validator import validate_bundle
from tools.hpr02_checksum_manifest_validator import validate_checksum_manifest


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "hpr02_schema_v0_1" / "valid"


def load_bundle():
    return {
        "run_manifest": json.loads((FIXTURES / "run-manifest.json").read_text(encoding="utf-8")),
        "test_cases": [json.loads((FIXTURES / "test-case.json").read_text(encoding="utf-8"))],
        "events": [json.loads((FIXTURES / "event.json").read_text(encoding="utf-8"))],
        "sentinel_manifests": [json.loads((FIXTURES / "sentinel-manifest.json").read_text(encoding="utf-8"))],
        "assertion_results": [json.loads((FIXTURES / "assertion-result.json").read_text(encoding="utf-8"))],
        "final_result": json.loads((FIXTURES / "final-result.json").read_text(encoding="utf-8")),
    }


class HPR02CrossRecordValidatorTests(unittest.TestCase):
    def test_synthetic_open_bundle_is_blocked_without_mutation(self):
        bundle = load_bundle()
        original = copy.deepcopy(bundle)
        result = validate_bundle(bundle)
        self.assertEqual(result["classification"], "BLOCKED")
        self.assertIn("SENTINEL_BEFORE_AFTER_PAIR_MISSING", result["blocked_reasons"])
        self.assertIn("CHECKSUM_MANIFEST_MISSING", result["blocked_reasons"])
        self.assertIn("RUN_FINALIZED_EVENT_MISSING", result["blocked_reasons"])
        self.assertIn("EVIDENCE_VALIDATION_NOT_TRUE", result["blocked_reasons"])
        self.assertEqual(bundle, original)
        self.assertEqual(result["side_effects"], "none")

    def test_complete_synthetic_bundle_can_pass(self):
        bundle = load_bundle()
        final = bundle["final_result"]
        final["classification"] = "PASS"
        final["reason_codes"] = []
        final["evidence_validation"] = {"valid": True, "errors": []}
        final["checksum_manifest_ref"] = "synthetic/checksum-manifest.json"
        final["sentinel_comparison_summary"] = {"complete": True, "violations": 0}
        final["test_results"][0]["classification"] = "PASS"
        final["test_results"][0]["reason_codes"] = []
        bundle["assertion_results"][0]["evidence_refs"] = ["artifact-synthetic-001"]
        after = copy.deepcopy(bundle["sentinel_manifests"][0])
        after["capture_phase"] = "after"
        after["sequence"] = 2
        after["captured_at_utc"] = "2026-12-23T02:00:04Z"
        bundle["sentinel_manifests"].append(after)
        finalized = {
            "record_type": "event",
            "schema_version": "0.1.0",
            "run_id": bundle["run_manifest"]["run_id"],
            "event_id": "event-finalized",
            "sequence": 1,
            "occurred_at_utc": "2026-12-23T02:00:05Z",
            "component": "cross-record-validator-test",
            "event_type": "run_finalized",
            "severity": "INFO",
            "details": {"reason_code": "SYNTHETIC_COMPLETE_BUNDLE"},
        }
        bundle["events"].append(finalized)
        import hashlib
        artifact_bytes = b'{"synthetic":true}\n'
        checksum_manifest = {
            "record_type": "checksum_manifest",
            "schema_version": "0.1.0",
            "run_id": bundle["run_manifest"]["run_id"],
            "artifacts": [{
                "artifact_id": "artifact-synthetic-001",
                "relative_path": "synthetic/assertion.json",
                "byte_length": len(artifact_bytes),
                "digest": {
                    "algorithm": "sha256",
                    "encoding": "hex_lower",
                    "value": hashlib.sha256(artifact_bytes).hexdigest(),
                    "scope": "raw_file_bytes",
                },
            }],
        }
        manifest_bytes = json.dumps(checksum_manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")
        checksum = validate_checksum_manifest(
            manifest_bytes,
            manifest_path="synthetic/checksum-manifest.json",
            expected_manifest_digest=hashlib.sha256(manifest_bytes).hexdigest(),
            artifacts={"synthetic/assertion.json": artifact_bytes},
            expected_run_id=bundle["run_manifest"]["run_id"],
        )
        self.assertEqual(checksum["classification"], "PASS", checksum)
        result = validate_bundle(
            bundle,
            artifact_ids=checksum["artifact_ids"],
            artifact_paths=checksum["artifact_paths"],
        )
        self.assertEqual(result["classification"], "PASS", result)
        self.assertEqual(result["failures"], [])
        self.assertEqual(result["blocked_reasons"], [])

    def test_repository_identity_mismatch_fails(self):
        bundle = load_bundle()
        bundle["final_result"]["repository"]["commit_sha"] = "a" * 40
        result = validate_bundle(bundle)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("REPOSITORY_IDENTITY_MISMATCH", result["failures"])

    def test_run_id_mismatch_fails(self):
        bundle = load_bundle()
        bundle["final_result"]["run_id"] = "different-run"
        result = validate_bundle(bundle)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("RUN_ID_MISMATCH", result["failures"])

    def test_test_plan_digest_mismatch_fails(self):
        bundle = load_bundle()
        bundle["test_cases"][0]["plan_digest"]["value"] = "1" * 64
        result = validate_bundle(bundle)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("TEST_PLAN_DIGEST_MISMATCH", result["failures"])

    def test_fixture_declaration_mismatch_fails(self):
        bundle = load_bundle()
        bundle["run_manifest"]["fixture_ids"] = []
        result = validate_bundle(bundle)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("FIXTURE_ID_SET_MISMATCH", result["failures"])

    def test_duplicate_event_sequence_fails(self):
        bundle = load_bundle()
        duplicate = copy.deepcopy(bundle["events"][0])
        duplicate["event_id"] = "event-duplicate-sequence"
        bundle["events"].append(duplicate)
        result = validate_bundle(bundle)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("EVENT_SEQUENCE_DUPLICATE", result["failures"])

    def test_event_sequence_gap_fails(self):
        bundle = load_bundle()
        later = copy.deepcopy(bundle["events"][0])
        later["event_id"] = "event-gap"
        later["sequence"] = 2
        bundle["events"].append(later)
        result = validate_bundle(bundle)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("EVENT_SEQUENCE_GAP", result["failures"])

    def test_duplicate_event_id_fails(self):
        bundle = load_bundle()
        duplicate = copy.deepcopy(bundle["events"][0])
        duplicate["sequence"] = 1
        bundle["events"].append(duplicate)
        result = validate_bundle(bundle)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("EVENT_ID_DUPLICATE", result["failures"])

    def test_required_assertion_missing_is_blocked(self):
        bundle = load_bundle()
        bundle["assertion_results"] = []
        bundle["final_result"]["assertion_summary"] = {
            "required_total": 1,
            "required_passed": 0,
            "required_failed": 0,
            "required_inconclusive": 0,
        }
        result = validate_bundle(bundle)
        self.assertEqual(result["classification"], "BLOCKED")
        self.assertIn("REQUIRED_ASSERTION_MISSING", result["blocked_reasons"])

    def test_required_assertion_failure_fails(self):
        bundle = load_bundle()
        bundle["assertion_results"][0]["status"] = "failed"
        bundle["final_result"]["assertion_summary"] = {
            "required_total": 1,
            "required_passed": 0,
            "required_failed": 1,
            "required_inconclusive": 0,
        }
        result = validate_bundle(bundle)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("REQUIRED_ASSERTION_FAILED", result["failures"])

    def test_missing_artifact_reference_is_blocked(self):
        bundle = load_bundle()
        bundle["events"][0]["artifact_refs"] = ["artifact-does-not-exist"]
        result = validate_bundle(bundle)
        self.assertEqual(result["classification"], "BLOCKED")
        self.assertIn("ARTIFACT_REFERENCE_MISSING", result["blocked_reasons"])

    def test_required_fault_without_activation_is_blocked(self):
        bundle = load_bundle()
        bundle["test_cases"][0]["faults"] = [
            {"fault_id": "fault-required-1", "fault_type": "synthetic", "required": True}
        ]
        bundle["final_result"]["fault_activation_summary"] = {
            "required_total": 1, "proven": 0, "unproven": 0
        }
        result = validate_bundle(bundle)
        self.assertEqual(result["classification"], "BLOCKED")
        self.assertIn("REQUIRED_FAULT_ACTIVATION_MISSING", result["blocked_reasons"])

    def test_duplicate_sentinel_object_id_fails(self):
        bundle = load_bundle()
        duplicate = copy.deepcopy(bundle["sentinel_manifests"][0]["objects"][0])
        bundle["sentinel_manifests"][0]["objects"].append(duplicate)
        result = validate_bundle(bundle)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("SENTINEL_OBJECT_ID_DUPLICATE", result["failures"])

    def test_immutable_sentinel_change_fails(self):
        bundle = load_bundle()
        after = copy.deepcopy(bundle["sentinel_manifests"][0])
        after["capture_phase"] = "after"
        after["sequence"] = 2
        after["captured_at_utc"] = "2026-12-23T02:00:04Z"
        after["objects"][0]["digest"]["value"] = "1" * 64
        bundle["sentinel_manifests"].append(after)
        bundle["final_result"]["sentinel_comparison_summary"] = {
            "complete": True, "violations": 1
        }
        result = validate_bundle(bundle)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("IMMUTABLE_SENTINEL_CHANGED", result["failures"])

    def test_sentinel_path_normalization_is_enforced(self):
        bundle = load_bundle()
        bundle["sentinel_manifests"][0]["objects"][0]["relative_path"] = "fixture/./object.bin"
        result = validate_bundle(bundle)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("SENTINEL_PATH_UNSAFE", result["failures"])

    def test_artifact_path_parent_traversal_fails(self):
        bundle = load_bundle()
        result = validate_bundle(bundle, artifact_paths=["../outside/checksum.json"])
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("ARTIFACT_PATH_UNSAFE", result["failures"])

    def test_incomplete_sentinel_capture_is_blocked(self):
        bundle = load_bundle()
        bundle["sentinel_manifests"][0]["capture_complete"] = False
        result = validate_bundle(bundle)
        self.assertEqual(result["classification"], "BLOCKED")
        self.assertIn("SENTINEL_CAPTURE_INCOMPLETE", result["blocked_reasons"])

    def test_sentinel_root_identity_change_fails(self):
        bundle = load_bundle()
        after = copy.deepcopy(bundle["sentinel_manifests"][0])
        after["capture_phase"] = "after"
        after["sequence"] = 2
        after["captured_at_utc"] = "2026-12-23T02:00:04Z"
        after["volume_identity"] = "DIFFERENT-SYNTHETIC-VOLUME"
        bundle["sentinel_manifests"].append(after)
        bundle["final_result"]["sentinel_comparison_summary"] = {"complete": True, "violations": 0}
        result = validate_bundle(bundle)
        self.assertEqual(result["classification"], "FAIL")
        self.assertIn("SENTINEL_ROOT_IDENTITY_MISMATCH", result["failures"])

    def test_pass_claim_with_incomplete_evidence_is_downgraded(self):
        bundle = load_bundle()
        bundle["final_result"]["classification"] = "PASS"
        result = validate_bundle(bundle)
        self.assertEqual(result["classification"], "BLOCKED")
        self.assertIn("PASS_CLAIM_WITH_INCOMPLETE_EVIDENCE", result["blocked_reasons"])

    def test_required_test_blocked_prevents_pass(self):
        bundle = load_bundle()
        bundle["final_result"]["classification"] = "PASS"
        result = validate_bundle(bundle)
        self.assertIn("REQUIRED_TEST_NOT_PASS", result["blocked_reasons"])


if __name__ == "__main__":
    unittest.main()
