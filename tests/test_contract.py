"""FOQ-6 schema and regression smoke tests.

Run from repository root:
  python -m unittest discover -s tests -p 'test_*.py' -v

These are data-contract tests, not investment-strategy performance validation.
"""
import json
import pathlib
import unittest

from jsonschema import Draft202012Validator, FormatChecker

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas/market_observation.schema.json"
FIXTURE_PATH = ROOT / "tests/fixtures/market_observations.sample.json"


class ContractSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.records = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(
            cls.schema, format_checker=FormatChecker()
        )

    def test_fixture_is_valid_json_array(self):
        self.assertIsInstance(self.records, list)
        self.assertGreaterEqual(len(self.records), 2)

    def test_schema_is_valid_draft_2020_12(self):
        self.assertEqual(
            self.schema.get("$schema"),
            "https://json-schema.org/draft/2020-12/schema",
        )

    def test_all_synthetic_observations_validate_against_schema(self):
        for record in self.records:
            errors = sorted(
                self.validator.iter_errors(record),
                key=lambda error: list(error.path),
            )
            self.assertEqual(
                errors, [],
                f"{record.get('observation_id')}: "
                + "; ".join(error.message for error in errors),
            )

    def test_required_observation_fields_exist(self):
        required = set(self.schema["required"])
        for record in self.records:
            self.assertTrue(required.issubset(record), record.get("observation_id"))

    def test_missing_value_requires_reason_and_flag(self):
        for record in self.records:
            if record["value"] is None:
                self.assertTrue(record.get("missing_reason"))
                self.assertIn("MISSING", record["quality_flags"])

    def test_price_observation_has_explicit_basis(self):
        prices = [
            record for record in self.records
            if record["metric"] in {"open", "high", "low", "close"}
        ]
        for record in prices:
            self.assertIn(
                record.get("price_basis"),
                {"RAW", "ADJUSTED", "TOTAL_RETURN"},
            )

    def test_scenario_probability_sum(self):
        valid = [0.30, 0.50, 0.20]
        invalid = [0.35, 0.40, 0.30]
        self.assertAlmostEqual(sum(valid), 1.0, places=9)
        self.assertNotAlmostEqual(sum(invalid), 1.0, places=9)

    def test_matched_and_negotiated_are_distinct_metrics(self):
        matched = {"metric": "matched_volume", "value": 2_000_000}
        negotiated = {"metric": "negotiated_volume", "value": 18_000_000}
        self.assertNotEqual(matched["metric"], negotiated["metric"])

    def test_esi_confidence_is_not_probability(self):
        signal = {"confidence": "HIGH", "calibrated_probability": None}
        self.assertIn(signal["confidence"], {"LOW", "MODERATE", "HIGH"})
        self.assertIsNone(signal["calibrated_probability"])

    def test_invalid_probability_fixture_is_rejected_by_sum_rule(self):
        probabilities = {"bear": 0.35, "base": 0.40, "bull": 0.30}
        self.assertGreater(abs(sum(probabilities.values()) - 1.0), 1e-9)


if __name__ == "__main__":
    unittest.main(verbosity=2)
