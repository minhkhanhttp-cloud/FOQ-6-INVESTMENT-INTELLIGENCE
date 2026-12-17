import unittest

from foq6.engines.valuation import (
    buy_zone_ceiling, forward_pe_value, justified_pb_value,
    margin_of_safety, weighted_scenario_value,
)


class ForwardPETests(unittest.TestCase):
    def test_valid_calculation(self):
        self.assertAlmostEqual(forward_pe_value(2.5, 8), 20)

    def test_rejects_non_positive_inputs(self):
        for eps, multiple in ((0, 8), (-1, 8), (2, 0), (2, -1)):
            with self.subTest(eps=eps, multiple=multiple):
                with self.assertRaises(ValueError):
                    forward_pe_value(eps, multiple)

    def test_rejects_bool_nan_infinity_and_strings(self):
        for value in (True, float("nan"), float("inf"), "2"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    forward_pe_value(value, 8)


class JustifiedPBTests(unittest.TestCase):
    def test_valid_stable_state_calculation(self):
        result = justified_pb_value(14_000, 0.15, 0.12, 0.04)
        self.assertAlmostEqual(result["justified_pb"], 1.375)
        self.assertAlmostEqual(result["value_per_share"], 19_250)
        self.assertEqual(result["assumptions_status"], "CALLER_SUPPLIED_NOT_ESTIMATED")

    def test_cost_of_equity_must_exceed_growth(self):
        for coe, growth in ((0.04, 0.04), (0.03, 0.04)):
            with self.subTest(coe=coe, growth=growth):
                with self.assertRaises(ValueError):
                    justified_pb_value(10, 0.1, coe, growth)

    def test_rejects_non_positive_bvps_and_non_positive_result(self):
        with self.assertRaises(ValueError):
            justified_pb_value(0, 0.1, 0.12, 0.04)
        with self.assertRaises(ValueError):
            justified_pb_value(10, 0.02, 0.12, 0.04)


class MarginOfSafetyTests(unittest.TestCase):
    def test_positive_zero_and_negative(self):
        self.assertAlmostEqual(margin_of_safety(80, 100), 0.2)
        self.assertEqual(margin_of_safety(100, 100), 0)
        self.assertAlmostEqual(margin_of_safety(120, 100), -0.2)

    def test_rejects_zero_fair_value_and_negative_price(self):
        with self.assertRaises(ValueError):
            margin_of_safety(10, 0)
        with self.assertRaises(ValueError):
            margin_of_safety(-1, 10)


class BuyZoneTests(unittest.TestCase):
    def test_boundary_and_regular_values(self):
        self.assertEqual(buy_zone_ceiling(100, 0), 100)
        self.assertAlmostEqual(buy_zone_ceiling(100, 0.25), 75)
        self.assertGreater(buy_zone_ceiling(100, 0.999999), 0)

    def test_rejects_invalid_mos(self):
        for mos in (-0.01, 1, 1.2):
            with self.subTest(mos=mos):
                with self.assertRaises(ValueError):
                    buy_zone_ceiling(100, mos)


class ScenarioTests(unittest.TestCase):
    def setUp(self):
        self.values = {"bear": 10, "base": 20, "bull": 30}
        self.probabilities = {"bear": 0.2, "base": 0.5, "bull": 0.3}

    def test_weighted_value_and_uncalibrated_label(self):
        result = weighted_scenario_value(self.values, self.probabilities)
        self.assertAlmostEqual(result["weighted_value_per_share"], 21)
        self.assertEqual(result["probability_status"], "SUBJECTIVE_UNCALIBRATED")
        self.assertIsNone(result["calibration_source"])

    def test_requires_exact_scenario_keys(self):
        with self.assertRaises(ValueError):
            weighted_scenario_value({"base": 20}, self.probabilities)

    def test_rejects_negative_value_or_probability(self):
        bad_values = dict(self.values, bear=-1)
        bad_probs = dict(self.probabilities, bear=-0.1, bull=0.4)
        with self.assertRaises(ValueError):
            weighted_scenario_value(bad_values, self.probabilities)
        with self.assertRaises(ValueError):
            weighted_scenario_value(self.values, bad_probs)

    def test_rejects_probability_sum_mismatch(self):
        with self.assertRaises(ValueError):
            weighted_scenario_value(self.values, {"bear": 0.2, "base": 0.4, "bull": 0.3})

    def test_rejects_bool_and_non_finite_probability(self):
        for bad in (True, float("nan"), float("inf")):
            probs = dict(self.probabilities, bear=bad)
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    weighted_scenario_value(self.values, probs)



class ArithmeticOverflowTests(unittest.TestCase):
    def test_forward_pe_rejects_overflowing_product(self):
        with self.assertRaises(ValueError):
            forward_pe_value(1e308, 1e308)

    def test_justified_pb_rejects_overflowing_numerator(self):
        with self.assertRaises(ValueError):
            justified_pb_value(100, 1e308, 1.0, -1e308)

    def test_justified_pb_rejects_overflowing_per_share_value(self):
        with self.assertRaises(ValueError):
            justified_pb_value(1e308, 0.2, 0.1, 0.0)

    def test_margin_of_safety_rejects_overflowing_ratio(self):
        with self.assertRaises(ValueError):
            margin_of_safety(1e308, 1e-308)

    def test_scenario_weighted_sum_rejects_overflow(self):
        values = {"bear": 1.7976931348623157e308, "base": 1.7976931348623157e308, "bull": 1.7976931348623157e308}
        probabilities = {"bear": 0.3333335, "base": 0.3333335, "bull": 0.3333335}
        with self.assertRaises(ValueError):
            weighted_scenario_value(values, probabilities, tolerance=1e-6)


if __name__ == "__main__":
    unittest.main(verbosity=2)
