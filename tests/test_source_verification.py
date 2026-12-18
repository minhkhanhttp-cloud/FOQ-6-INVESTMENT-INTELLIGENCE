"""Offline regressions for source verification and cross-gate fail-closed behavior."""
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUTPUT_FIXTURES = json.loads((ROOT / "tests/fixtures/module_outputs.sample.json").read_text())

from foq6.verification import evaluate_source_verification, combine_quality_gates
from foq6.ingestion.pipeline import run_synthetic_module

NOW = "2026-12-18T10:00:00+07:00"
POLICY_REGISTRY = {
    "SYNTHETIC_SOURCE_POLICY": {
        "status": "ACTIVE", "version": "1.0.0",
        "scopes": ["SYNTHETIC_TEST_ONLY"],
    }
}


def obs(verification_status="VERIFIED", source_type="MARKET_DATA"):
    return {
        "observation_id": "VERIFY-OBS-01", "instrument_id": "SYN-INST-1",
        "ticker": "VIB", "exchange": "HOSE", "market": "VN",
        "observed_at": NOW, "trading_date": "2026-12-18",
        "metric": "close", "value": 12500, "unit": "VND/share", "frequency": "1D",
        "source_name": "Synthetic", "source_type": source_type, "retrieved_at": NOW,
        "verification_status": verification_status, "quality_flags": [], "lineage": [],
        **({
            "verification_evidence_ref": "fixture://verification/evidence-01",
            "verification_policy_id": "SYNTHETIC_SOURCE_POLICY",
            "verification_policy_version": "1.0.0",
            "verification_scope": "SYNTHETIC_TEST_ONLY",
            "verification_evaluated_at": NOW,
        } if verification_status in {"VERIFIED", "CROSS_CHECKED"} else {})
    }


class SourceVerificationGateTests(unittest.TestCase):
    def test_verified_and_cross_checked_can_pass_verification_gate(self):
        for value in ("VERIFIED", "CROSS_CHECKED"):
            with self.subTest(value=value):
                self.assertEqual(evaluate_source_verification(obs(value), policy_registry=POLICY_REGISTRY)["status"], "PASS")

    def test_verified_without_trusted_policy_registry_is_unknown(self):
        result = evaluate_source_verification(obs("VERIFIED"))
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertIn("VERIFICATION_POLICY_REGISTRY_UNAVAILABLE", result["quality_flags"])

    def test_policy_version_scope_and_revocation_are_enforced(self):
        record = obs("VERIFIED")
        wrong_version = {"SYNTHETIC_SOURCE_POLICY": {"status": "ACTIVE", "version": "0.9.0", "scopes": ["SYNTHETIC_TEST_ONLY"]}}
        wrong_scope = {"SYNTHETIC_SOURCE_POLICY": {"status": "ACTIVE", "version": "1.0.0", "scopes": ["LIVE_PROVIDER_DATA"]}}
        revoked = {"SYNTHETIC_SOURCE_POLICY": {"status": "REVOKED", "version": "1.0.0", "scopes": ["SYNTHETIC_TEST_ONLY"]}}
        self.assertEqual(evaluate_source_verification(record, policy_registry=wrong_version)["status"], "UNKNOWN")
        self.assertEqual(evaluate_source_verification(record, policy_registry=wrong_scope)["status"], "UNKNOWN")
        self.assertEqual(evaluate_source_verification(record, policy_registry=revoked)["status"], "BLOCKED")

    def test_verified_without_evidence_is_unknown(self):
        record = obs("VERIFIED")
        for key in ("verification_evidence_ref", "verification_policy_id",
                    "verification_policy_version", "verification_scope",
                    "verification_evaluated_at"):
            record.pop(key)
        result = evaluate_source_verification(record)
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertIn("VERIFICATION_EVIDENCE_INCOMPLETE", result["quality_flags"])

    def test_verification_evaluated_at_must_be_timezone_aware(self):
        record = obs("VERIFIED")
        record["verification_evaluated_at"] = "2026-12-18T10:00:00"
        self.assertEqual(evaluate_source_verification(record)["status"], "UNKNOWN")

    def test_reconciliation_conflict_blocks_even_verified_sources(self):
        from foq6.ingestion.normalization import identify_conflict_groups
        left = obs("VERIFIED")
        right = obs("VERIFIED")
        right["observation_id"] = "VERIFY-OBS-02"
        right["value"] = 12600
        grouped = identify_conflict_groups([left, right])
        self.assertEqual(len(grouped["conflict_groups"]), 1)
        for record in grouped["observations"]:
            gate = evaluate_source_verification(record, policy_registry=POLICY_REGISTRY)
            self.assertEqual(gate["status"], "BLOCKED")
            self.assertIn("SOURCE_VERIFICATION_BLOCKED", gate["quality_flags"])

    def test_user_confirmed_is_warning_not_independent_pass(self):
        result = evaluate_source_verification(obs("USER_CONFIRMED"))
        self.assertEqual(result["status"], "PASS_WITH_WARNING")
        self.assertIn("USER_CONFIRMED_SOURCE_NOT_INDEPENDENTLY_VERIFIED", result["quality_flags"])

    def test_unverified_source_is_unknown(self):
        result = evaluate_source_verification(obs("UNVERIFIED", "UNVERIFIED"))
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertIn("SOURCE_NOT_VERIFIED", result["quality_flags"])

    def test_conflicted_rejected_and_stale_are_blocked(self):
        for value in ("CONFLICTED", "REJECTED", "STALE"):
            with self.subTest(value=value):
                self.assertEqual(evaluate_source_verification(obs(value))["status"], "BLOCKED")

    def test_contradictory_unverified_source_classification_is_blocked(self):
        result = evaluate_source_verification(obs("VERIFIED", "UNVERIFIED"))
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("SOURCE_TYPE_VERIFICATION_CONFLICT", result["quality_flags"])

    def test_missing_status_or_identity_is_unknown(self):
        missing_status = obs()
        missing_status.pop("verification_status")
        self.assertEqual(evaluate_source_verification(missing_status)["status"], "UNKNOWN")
        missing_name = obs()
        missing_name["source_name"] = ""
        self.assertEqual(evaluate_source_verification(missing_name)["status"], "UNKNOWN")

    def test_freshness_pass_cannot_promote_unverified_source(self):
        result = combine_quality_gates(
            {"status": "PASS", "quality_flags": []},
            evaluate_source_verification(obs("UNVERIFIED", "UNVERIFIED")),
        )
        self.assertEqual(result["status"], "UNKNOWN")

    def test_verification_pass_cannot_promote_blocked_freshness_or_conflict(self):
        verified = evaluate_source_verification(obs("VERIFIED"), policy_registry=POLICY_REGISTRY)
        for gate in (
            {"status": "BLOCKED", "quality_flags": ["OBSERVATION_STALE"]},
            {"status": "UNKNOWN", "quality_flags": ["FRESHNESS_TIME_MISSING"]},
            {"status": "BLOCKED", "quality_flags": ["RECONCILIATION_CONFLICT"]},
        ):
            with self.subTest(gate=gate):
                self.assertEqual(combine_quality_gates(verified, gate)["status"], gate["status"])

    def test_empty_gate_list_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "at least one"):
            combine_quality_gates()

    def test_pipeline_suppresses_output_for_unverified_source_even_when_fresh(self):
        sample = OUTPUT_FIXTURES[0]
        result = run_synthetic_module(
            obs("UNVERIFIED", "UNVERIFIED"), b'{"close":12500}',
            module=sample["module"], status="PASS", as_of=sample["as_of"],
            started_at=NOW, completed_at=NOW, output_version=sample["output_version"],
            calculation_version=sample["calculation_version"], output_payload=sample["payload"],
            field_status=sample["field_status"], quality_flags=[],
            source_name="Synthetic", source_type="UNVERIFIED", retrieved_at=NOW,
            retrieval_method="fixture", adapter_version="synthetic-test",
            payload_reference="fixture://verification/unverified",
            payload_reference_reader=lambda ref: b'{"close":12500}',
            freshness_evaluation={"status": "PASS", "quality_flags": []},
            schema_dir=ROOT / "schemas",
        )
        self.assertEqual(result["run_manifest"]["status"], "UNKNOWN")
        self.assertIsNone(result["module_output"])
        self.assertIn("SOURCE_NOT_VERIFIED", result["run_manifest"]["quality_flags"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
