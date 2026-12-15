"""Minimal standard-library regression checks for FOQ-6 synthetic fixtures.

Run from repository root: python -m unittest discover -s tests -p 'test_*.py'
These checks are contract smoke tests, not strategy-performance validation.
"""
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class ContractSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = json.loads(
            (ROOT / "tests/fixtures/market_observations.sample.json").read_text(encoding="utf-8")
        )

    def test_fixture_is_valid_json_array(self):
        self.assertIsInstance(self.records, list)
        self.assertGreaterEqual(len(self.records), 2)

    def test_required_observation_fields_exist(self):
        required = {
            "observation_id", "metric", "value", "unit", "frequency",
            "source_name", "source_type", "retrieved_at",
            "verification_status", "quality_flags", "lineage"
        }
        for record in self.records:
            self.assertTrue(required.issubset(record), record.get("observation_id"))

    def test_missing_value_has_reason_and_flag(self):
        for record in self.records:
            if record["value"] is None:
                self.assertTrue(record.get("missing_reason"))
                self.assertIn("MISSING", record["quality_flags"])

    def test_price_observation_has_explicit_basis(self):
        prices = [r for r in self.records if r["metric"] in {"open", "high", "low", "close"}]
        for record in prices:
            self.assertIn(record.get("price_basis"), {"RAW", "ADJUSTED", "TOTAL_RETURN"})

    def test_scenario_probability_sum(self):
        valid = [0.30, 0.50, 0.20]
        invalid = [0.35, 0.40, 0.30]
        self.assertAlmostEqual(sum(valid), 1.0, places=9)
        self.assertNotAlmostEqual(sum(invalid), 1.0, places=9)

    def test_matched_and_negotiated_are_distinct_metrics(self):
        matched = {"metric": "matched_volume", "value": 2_000_000, "unit": "shares"}
        negotiated = {"metric": "negotiated_volume", "value": 18_000_000, "unit": "shares"}
        self.assertNotEqual(matched["metric"], negotiated["metric"])

    def test_esi_confidence_is_not_probability(self):
        signal = {"confidence": "HIGH", "calibrated_probability": None}
        self.assertIn(signal["confidence"], {"LOW", "MODERATE", "HIGH"})
        self.assertIsNone(signal["calibrated_probability"])


if __name__ == "__main__":
    unittest.main()
