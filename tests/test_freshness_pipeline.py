"""Integration regressions: freshness quality must gate SI/MRD/CIE outputs."""
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas"
OUTPUT_FIXTURES = json.loads((ROOT / "tests/fixtures/module_outputs.sample.json").read_text())
from foq6.ingestion.pipeline import run_synthetic_module

NOW = "2026-12-15T16:00:00+07:00"
POLICY_REGISTRY = {"SYNTHETIC_FIXTURE_POLICY": {
    "status": "ACTIVE", "version": "1.0.0",
    "scopes": ["SYNTHETIC_FIXTURES_ONLY"],
}}


def observation():
    return {
        "observation_id": "FRESHNESS-OBS-01", "instrument_id": "SYN-INST-1",
        "ticker": "VIB", "exchange": "HOSE", "market": "VN",
        "observed_at": "2026-12-15T15:00:00+07:00", "trading_date": "2026-12-15",
        "metric": "close", "value": 12500, "unit": "VND/share", "frequency": "1D",
        "source_name": "Synthetic", "source_type": "MARKET_DATA", "retrieved_at": NOW,
        "verification_status": "VERIFIED",
        "verification_evidence_ref": "fixture://verification/synthetic-only",
        "verification_policy_id": "SYNTHETIC_FIXTURE_POLICY",
        "verification_policy_version": "1.0.0",
        "verification_scope": "SYNTHETIC_FIXTURES_ONLY",
        "verification_evaluated_at": NOW,
        "quality_flags": [], "lineage": []
    }


class FreshnessPipelineIntegrationTests(unittest.TestCase):
    def run_case(self, sample, freshness, module_status="PASS"):
        # Deliberately request PASS for every module to prove freshness cannot be overridden.
        return run_synthetic_module(
            observation(), b'{"close":12500}', module=sample["module"], status=module_status,
            as_of=sample["as_of"], started_at=NOW, completed_at=NOW,
            output_version=sample["output_version"],
            calculation_version=sample["calculation_version"],
            output_payload=sample["payload"], field_status=sample["field_status"],
            quality_flags=[], source_name="Synthetic", source_type="MARKET_DATA",
            retrieved_at=NOW, retrieval_method="fixture", adapter_version="synthetic-test",
            payload_reference="fixture://freshness/integration",
            payload_reference_reader=lambda ref: b'{"close":12500}',
            freshness_evaluation=freshness, verification_policy_registry=POLICY_REGISTRY,
            schema_dir=SCHEMA_DIR
        )

    def assert_all_modules(self, freshness, expected_status, expect_output):
        self.assertEqual({item["module"] for item in OUTPUT_FIXTURES}, {"SI", "MRD", "CIE"})
        for sample in OUTPUT_FIXTURES:
            with self.subTest(module=sample["module"], freshness=freshness["status"]):
                result = self.run_case(sample, freshness)
                self.assertEqual(result["run_manifest"]["status"], expected_status)
                if expect_output:
                    self.assertIsNotNone(result["module_output"])
                    self.assertEqual(result["module_output"]["status"], expected_status)
                else:
                    self.assertIsNone(result["module_output"])
                    self.assertIsNone(result["run_manifest"]["output_sha256"])

    def test_blocked_freshness_cannot_be_overridden_by_requested_pass_for_all_modules(self):
        self.assert_all_modules(
            {"status": "BLOCKED", "quality_flags": ["OBSERVATION_STALE"]},
            "BLOCKED", False
        )

    def test_unknown_freshness_suppresses_all_module_outputs(self):
        self.assert_all_modules(
            {"status": "UNKNOWN", "quality_flags": ["FRESHNESS_TIME_MISSING"]},
            "UNKNOWN", False
        )

    def test_warning_propagates_to_all_module_outputs_and_manifests(self):
        freshness = {"status": "PASS_WITH_WARNING", "quality_flags": ["CACHE_FALLBACK_DISCLOSED"]}
        self.assert_all_modules(freshness, "PASS_WITH_WARNING", True)
        for sample in OUTPUT_FIXTURES:
            result = self.run_case(sample, freshness)
            self.assertIn("CACHE_FALLBACK_DISCLOSED", result["module_output"]["quality_flags"])


    def test_freshness_pass_does_not_promote_module_warning(self):
        freshness = {"status": "PASS", "quality_flags": []}
        for sample in OUTPUT_FIXTURES:
            with self.subTest(module=sample["module"]):
                result = self.run_case(sample, freshness, module_status=sample["status"])
                self.assertEqual(result["run_manifest"]["status"], sample["status"])
                self.assertEqual(result["module_output"]["status"], sample["status"])


    def test_non_pass_freshness_requires_explicit_diagnostic_flags(self):
        for status in ("BLOCKED", "UNKNOWN", "PASS_WITH_WARNING"):
            with self.subTest(status=status):
                with self.assertRaisesRegex(ValueError, "requires explicit quality_flags"):
                    self.run_case(OUTPUT_FIXTURES[0], {"status": status, "quality_flags": []})

    def test_missing_freshness_status_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "supported status"):
            self.run_case(OUTPUT_FIXTURES[0], {"quality_flags": []})


if __name__ == "__main__":
    unittest.main(verbosity=2)
