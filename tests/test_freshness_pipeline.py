"""Integration regressions: freshness quality must gate SI/MRD/CIE outputs."""
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas"
OUTPUT_FIXTURES = json.loads((ROOT / "tests/fixtures/module_outputs.sample.json").read_text())
from foq6.ingestion.pipeline import run_synthetic_module

NOW = "2026-12-15T16:00:00+07:00"


def observation():
    return {
        "observation_id":"FRESHNESS-OBS-01","instrument_id":"SYN-INST-1",
        "ticker":"VIB","exchange":"HOSE","market":"VN",
        "observed_at":"2026-12-15T15:00:00+07:00","trading_date":"2026-12-15",
        "metric":"close","value":12500,"unit":"VND/share","frequency":"1D",
        "source_name":"Synthetic","source_type":"MARKET_DATA","retrieved_at":NOW,
        "verification_status":"VERIFIED","quality_flags":[],"lineage":[]
    }


class FreshnessPipelineIntegrationTests(unittest.TestCase):
    def run_case(self, freshness):
        sample = OUTPUT_FIXTURES[0]
        return run_synthetic_module(
            observation(), b'{"close":12500}', module="SI", status="PASS",
            as_of=sample["as_of"], started_at=NOW, completed_at=NOW,
            output_version=sample["output_version"],
            calculation_version=sample["calculation_version"],
            output_payload=sample["payload"], field_status=sample["field_status"],
            quality_flags=[], source_name="Synthetic", source_type="MARKET_DATA",
            retrieved_at=NOW, retrieval_method="fixture", adapter_version="synthetic-test",
            payload_reference="fixture://freshness/integration",
            payload_reference_reader=lambda ref: b'{"close":12500}',
            freshness_evaluation=freshness, schema_dir=SCHEMA_DIR
        )

    def test_blocked_freshness_cannot_be_overridden_by_requested_pass(self):
        result = self.run_case({"status":"BLOCKED","quality_flags":["OBSERVATION_STALE"]})
        self.assertIsNone(result["module_output"])
        self.assertEqual(result["run_manifest"]["status"],"BLOCKED")
        self.assertIsNone(result["run_manifest"]["output_sha256"])
        self.assertIn("OBSERVATION_STALE",result["run_manifest"]["quality_flags"])

    def test_unknown_freshness_suppresses_module_output(self):
        result = self.run_case({"status":"UNKNOWN","quality_flags":["FRESHNESS_TIME_MISSING"]})
        self.assertIsNone(result["module_output"])
        self.assertEqual(result["run_manifest"]["status"],"UNKNOWN")

    def test_warning_propagates_to_module_output_and_manifest(self):
        result = self.run_case({"status":"PASS_WITH_WARNING","quality_flags":["CACHE_FALLBACK_DISCLOSED"]})
        self.assertEqual(result["module_output"]["status"],"PASS_WITH_WARNING")
        self.assertEqual(result["run_manifest"]["status"],"PASS_WITH_WARNING")
        self.assertIn("CACHE_FALLBACK_DISCLOSED",result["module_output"]["quality_flags"])

    def test_missing_freshness_status_is_rejected(self):
        with self.assertRaisesRegex(ValueError,"supported status"):
            self.run_case({"quality_flags":[]})


if __name__ == "__main__":
    unittest.main(verbosity=2)
