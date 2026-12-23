"""Guardrails for the synthetic provider qualification pilot fixture."""
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIXTURE = json.loads((ROOT / "tests/fixtures/market_data_pilot.synthetic.json").read_text())


class SyntheticPilotFixtureTests(unittest.TestCase):
    def test_fixture_is_explicitly_synthetic(self):
        self.assertEqual(FIXTURE["dataset_type"], "SYNTHETIC_ONLY")
        self.assertEqual(FIXTURE["provider"], "SYNTHETIC")
        self.assertIn("not market observations", FIXTURE["generated_for"])

    def test_matched_and_negotiated_trades_are_separate(self):
        trade_types = {row.get("trade_type") for row in FIXTURE["records"] if row["channel"] == "TRADE"}
        self.assertEqual(trade_types, {"MATCHED", "NEGOTIATED"})
        self.assertTrue(any(row.get("trade_type") == "MATCHED" for row in FIXTURE["records"]))
        self.assertTrue(any(row.get("trade_type") == "NEGOTIATED" for row in FIXTURE["records"]))

    def test_sequence_gap_is_preserved_not_interpolated(self):
        row = next(row for row in FIXTURE["records"] if row["event_id"] == "SYN-PVT-002")
        self.assertEqual(row["sequence"], 3)
        self.assertEqual(row["expected_sequence_gap"], 2)

    def test_delayed_cached_record_is_explicitly_flagged(self):
        row = next(row for row in FIXTURE["records"] if row["event_id"] == "SYN-HNX-INDEX-001")
        self.assertTrue(row["delayed"])
        self.assertTrue(row["cached"])
        self.assertIsNone(row["source_publish_time"])
        self.assertIn("SOURCE_PUBLISH_TIME_MISSING", row["quality_flags"])

    def test_fixture_never_claims_measured_provider_performance(self):
        self.assertTrue(any("do not represent provider performance" in item
                            for item in FIXTURE["assertions"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
