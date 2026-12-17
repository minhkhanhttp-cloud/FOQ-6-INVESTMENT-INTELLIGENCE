"""Regression tests for the provider-neutral Ex-Vingroup MRD calculation."""
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from foq6.engines.mrd import calculate_ex_vingroup_return


class ExVingroupReturnTests(unittest.TestCase):
    def rows(self):
        return [
            {"ticker": "AAA", "prior_weight": 0.50, "is_vingroup": False, "return": 0.02},
            {"ticker": "VIC", "prior_weight": 0.30, "is_vingroup": True, "return": 0.10},
            {"ticker": "BBB", "prior_weight": 0.20, "is_vingroup": False, "return": -0.01},
        ]

    def test_excludes_group_and_renormalizes_remaining_weights(self):
        result = calculate_ex_vingroup_return(
            self.rows(), "OFFICIAL_WEIGHT_RECONSTRUCTION", "PRICE_RETURN"
        )
        self.assertEqual(result["status"], "PASS")
        self.assertAlmostEqual(result["daily_return"], 0.50 * 0.02 / 0.70 + 0.20 * -0.01 / 0.70)
        self.assertAlmostEqual(result["remaining_non_vingroup_weight"], 0.70)
        self.assertAlmostEqual(result["excluded_vingroup_weight"], 0.30)
        self.assertAlmostEqual(result["excluded_vingroup_weight_share"], 0.30)
        self.assertAlmostEqual(result["coverage_ratio"], 1.0)
        self.assertIn("NOT_OFFICIAL_INDEX", result["series_label"])

    def test_missing_non_group_return_is_unavailable_not_zero_filled(self):
        rows = self.rows()
        rows[2]["return"] = None
        result = calculate_ex_vingroup_return(rows, "FREE_FLOAT_PROXY", "PRICE_RETURN")
        self.assertEqual(result["status"], "UNAVAILABLE")
        self.assertIsNone(result["daily_return"])
        self.assertAlmostEqual(result["coverage_ratio"], 0.50 / 0.70)
        self.assertIn("MISSING_NON_VINGROUP_RETURN", result["quality_flags"])

    def test_missing_vingroup_return_does_not_block_excluded_series(self):
        rows = self.rows()
        rows[1]["return"] = None
        result = calculate_ex_vingroup_return(rows, "OFFICIAL_WEIGHT_RECONSTRUCTION", "PRICE_RETURN")
        self.assertEqual(result["status"], "PASS")
        self.assertAlmostEqual(result["daily_return"], 0.50 * 0.02 / 0.70 + 0.20 * -0.01 / 0.70)

    def test_all_constituents_in_group_has_no_remaining_denominator(self):
        rows = [{"ticker": "VIC", "prior_weight": 1.0, "is_vingroup": True, "return": 0.1}]
        result = calculate_ex_vingroup_return(rows, "OFFICIAL_WEIGHT_RECONSTRUCTION", "PRICE_RETURN")
        self.assertEqual(result["status"], "UNAVAILABLE")
        self.assertIsNone(result["daily_return"])
        self.assertIn("ZERO_REMAINING_NON_VINGROUP_WEIGHT", result["quality_flags"])

    def test_empty_universe_is_unavailable(self):
        result = calculate_ex_vingroup_return([], "FREE_FLOAT_PROXY", "PRICE_RETURN")
        self.assertEqual(result["status"], "UNAVAILABLE")
        self.assertIsNone(result["daily_return"])
        self.assertIn("NO_CONSTITUENTS", result["quality_flags"])

    def test_duplicate_ticker_is_rejected(self):
        rows = self.rows()
        rows.append(dict(rows[0]))
        with self.assertRaisesRegex(ValueError, "duplicate ticker"):
            calculate_ex_vingroup_return(rows, "OFFICIAL_WEIGHT_RECONSTRUCTION", "PRICE_RETURN")

    def test_invalid_group_flag_is_rejected(self):
        rows = self.rows()
        rows[0]["is_vingroup"] = None
        with self.assertRaisesRegex(ValueError, "effective-dated boolean"):
            calculate_ex_vingroup_return(rows, "OFFICIAL_WEIGHT_RECONSTRUCTION", "PRICE_RETURN")

    def test_boolean_weight_and_nonfinite_return_are_rejected(self):
        rows = self.rows()
        rows[0]["prior_weight"] = True
        with self.assertRaisesRegex(ValueError, "prior_weight"):
            calculate_ex_vingroup_return(rows, "OFFICIAL_WEIGHT_RECONSTRUCTION", "PRICE_RETURN")
        rows = self.rows()
        rows[0]["return"] = float("nan")
        with self.assertRaisesRegex(ValueError, "return"):
            calculate_ex_vingroup_return(rows, "OFFICIAL_WEIGHT_RECONSTRUCTION", "PRICE_RETURN")

    def test_method_and_return_basis_must_be_explicit_supported_values(self):
        with self.assertRaisesRegex(ValueError, "methodology_type"):
            calculate_ex_vingroup_return(self.rows(), "WEIGHT_GUESS", "PRICE_RETURN")
        with self.assertRaisesRegex(ValueError, "return_basis"):
            calculate_ex_vingroup_return(self.rows(), "FREE_FLOAT_PROXY", "MIXED_BASIS")

    def test_return_basis_argument_is_mandatory(self):
        with self.assertRaises(TypeError):
            calculate_ex_vingroup_return(self.rows(), "OFFICIAL_WEIGHT_RECONSTRUCTION")

    def test_zero_total_weight_is_unavailable(self):
        rows = [{"ticker": "AAA", "prior_weight": 0.0, "is_vingroup": False, "return": 0.01}]
        result = calculate_ex_vingroup_return(rows, "FREE_FLOAT_PROXY", "PRICE_RETURN")
        self.assertEqual(result["status"], "UNAVAILABLE")
        self.assertIsNone(result["daily_return"])
        self.assertIn("ZERO_TOTAL_WEIGHT", result["quality_flags"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
