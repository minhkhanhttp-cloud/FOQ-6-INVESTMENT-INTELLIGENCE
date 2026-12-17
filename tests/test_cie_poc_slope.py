"""Regression tests for CIE POC slope and price-vs-POC warning state."""
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from foq6.engines.cie import calculate_poc_slope


class PocSlopeTests(unittest.TestCase):
    def observations(self):
        return [
            {"session_date": "2026-12-10", "poc": 10.0, "close": 10.2},
            {"session_date": "2026-12-11", "poc": 10.2, "close": 10.3},
            {"session_date": "2026-12-14", "poc": 10.4, "close": 10.1},
            {"session_date": "2026-12-15", "poc": 10.6, "close": 10.5},
        ]

    def test_rising_poc_and_close_below_poc_are_separate_descriptive_fields(self):
        result = calculate_poc_slope(self.observations(), 4)
        self.assertEqual(result["status"], "AVAILABLE")
        self.assertEqual(result["poc_slope_direction"], "RISING")
        self.assertAlmostEqual(result["poc_slope_per_session"], 0.2)
        self.assertTrue(result["price_below_poc"] is True)
        self.assertTrue(result["below_poc_while_poc_rising"] is True)
        self.assertIn("PRICE_BELOW_RISING_POC", result["quality_flags"])
        self.assertEqual(result["start_session"], "2026-12-10")
        self.assertEqual(result["end_session"], "2026-12-15")
        self.assertEqual(result["interpretation"], "DESCRIPTIVE_ONLY_NOT_A_TRADE_SIGNAL")

    def test_falling_poc_does_not_claim_rising_poc_warning(self):
        rows = self.observations()
        for row, poc in zip(rows, [10.6, 10.4, 10.2, 10.0]):
            row["poc"] = poc
        rows[-1]["close"] = 9.9
        result = calculate_poc_slope(rows, 4)
        self.assertEqual(result["poc_slope_direction"], "FALLING")
        self.assertTrue(result["price_below_poc"])
        self.assertFalse(result["below_poc_while_poc_rising"])
        self.assertNotIn("PRICE_BELOW_RISING_POC", result["quality_flags"])

    def test_insufficient_history_is_unavailable(self):
        result = calculate_poc_slope(self.observations()[:1], 2)
        self.assertEqual(result["status"], "UNAVAILABLE")
        self.assertIsNone(result["poc_slope_per_session"])

    def test_duplicate_or_out_of_order_sessions_are_rejected(self):
        rows = self.observations()
        rows[2]["session_date"] = rows[1]["session_date"]
        with self.assertRaisesRegex(ValueError, "strictly increasing"):
            calculate_poc_slope(rows, 4)

    def test_invalid_poc_or_close_is_rejected(self):
        rows = self.observations()
        rows[-1]["poc"] = float("nan")
        with self.assertRaisesRegex(ValueError, "poc must be finite"):
            calculate_poc_slope(rows, 4)
        rows = self.observations()
        rows[-1]["close"] = True
        with self.assertRaisesRegex(ValueError, "close must be finite"):
            calculate_poc_slope(rows, 4)

    def test_lookback_requires_at_least_two_sessions(self):
        with self.assertRaisesRegex(ValueError, "lookback_sessions"):
            calculate_poc_slope(self.observations(), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
