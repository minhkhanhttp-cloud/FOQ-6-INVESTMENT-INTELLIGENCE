"""Regression tests for deterministic FOQ-6 decision guardrails."""
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from foq6.decision_guards import (  # noqa: E402
    bfi_gate_status,
    calculate_margin_of_safety,
    chronological_split_valid,
    esi_probability_permitted,
    feature_available_at_decision,
    flow_attribution_status,
    price_basis_consistent,
    scenario_probability_errors,
)


class ScenarioGuardTests(unittest.TestCase):
    def test_three_scenarios_sum_to_one(self):
        self.assertEqual(
            scenario_probability_errors({"bear": 0.30, "base": 0.50, "bull": 0.20}),
            [],
        )

    def test_scenario_sum_above_one_is_rejected(self):
        self.assertTrue(
            scenario_probability_errors({"bear": 0.35, "base": 0.40, "bull": 0.30})
        )

    def test_missing_scenario_is_rejected(self):
        self.assertTrue(scenario_probability_errors({"bear": 0.4, "base": 0.6}))

    def test_boolean_is_not_accepted_as_probability(self):
        self.assertTrue(
            scenario_probability_errors({"bear": True, "base": 0.5, "bull": 0.2})
        )


class ValuationGuardTests(unittest.TestCase):
    def test_margin_of_safety_uses_fair_value_denominator(self):
        self.assertAlmostEqual(calculate_margin_of_safety(80, 100), 0.20)

    def test_zero_fair_value_is_rejected(self):
        with self.assertRaises(ValueError):
            calculate_margin_of_safety(80, 0)


class BfiAndEsiGuardTests(unittest.TestCase):
    def setUp(self):
        self.all_pass = {
            "business_integrity": "PASS",
            "selling_pressure_weakening": "PASS",
            "valuation_mos": "PASS",
            "risk_reward": "PASS",
            "capital_plan": "PASS",
            "qa_clear": "PASS",
        }

    def test_bfi_qualifies_only_when_every_gate_passes(self):
        self.assertEqual(bfi_gate_status(self.all_pass), "QUALIFIED")

    def test_unknown_bfi_gate_blocks_qualification(self):
        gates = dict(self.all_pass, qa_clear="UNKNOWN")
        self.assertEqual(bfi_gate_status(gates), "BLOCKED")

    def test_esi_probability_requires_validated_calibration(self):
        self.assertFalse(esi_probability_permitted())
        self.assertTrue(esi_probability_permitted(calibration_validated=True))


class FlowAndQuantGuardTests(unittest.TestCase):
    def test_negotiated_volume_alone_does_not_prove_accumulation(self):
        self.assertEqual(
            flow_attribution_status(18_000_000),
            "NEGOTIATED_ACTIVITY_UNATTRIBUTED",
        )

    def test_verified_attribution_is_not_automatically_called_accumulation(self):
        self.assertEqual(
            flow_attribution_status(18_000_000, True, True),
            "ATTRIBUTION_SUPPORTED",
        )

    def test_feature_published_after_decision_is_leakage(self):
        self.assertFalse(
            feature_available_at_decision(
                "2026-12-16T08:00:00+07:00",
                "2026-12-15T15:00:00+07:00",
            )
        )

    def test_feature_available_before_decision_is_valid(self):
        self.assertTrue(
            feature_available_at_decision(
                "2026-12-15T08:00:00+07:00",
                "2026-12-15T15:00:00+07:00",
            )
        )

    def test_chronological_split_rejects_overlap(self):
        self.assertFalse(
            chronological_split_valid(
                "2024-12-31", "2024-12-01", "2025-06-30", "2025-07-01"
            )
        )

    def test_chronological_split_accepts_ordered_periods(self):
        self.assertTrue(
            chronological_split_valid(
                "2023-12-31", "2024-01-01", "2024-06-30", "2024-07-01"
            )
        )

    def test_mixed_price_bases_are_rejected(self):
        self.assertFalse(price_basis_consistent(["RAW", "ADJUSTED"]))

    def test_uniform_explicit_price_basis_is_accepted(self):
        self.assertTrue(price_basis_consistent(["RAW", "RAW", "RAW"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
