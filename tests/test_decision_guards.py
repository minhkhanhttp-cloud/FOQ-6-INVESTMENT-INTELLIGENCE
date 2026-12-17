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
    generate_walk_forward_splits,
    label_available_at_fit,
    price_basis_consistent,
    purge_overlapping_label_horizons,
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

    def test_label_outcome_after_fit_is_rejected_as_lookahead(self):
        self.assertFalse(
            label_available_at_fit(
                "2026-12-16T15:00:00+07:00",
                "2026-12-15T15:00:00+07:00",
            )
        )

    def test_label_outcome_resolved_at_fit_is_available(self):
        self.assertTrue(
            label_available_at_fit(
                "2026-12-15T15:00:00+07:00",
                "2026-12-15T15:00:00+07:00",
            )
        )

    def test_label_availability_compares_instants_across_offsets(self):
        self.assertTrue(
            label_available_at_fit(
                "2026-12-15T07:59:00Z",
                "2026-12-15T15:00:00+07:00",
            )
        )

    def test_label_availability_rejects_timezone_naive_timestamps(self):
        with self.assertRaises(ValueError):
            label_available_at_fit("2026-12-15T15:00:00", "2026-12-15T16:00:00+07:00")

    def test_malformed_label_timestamp_is_rejected(self):
        with self.assertRaises(ValueError):
            label_available_at_fit("not-a-date", "2026-12-15T16:00:00+07:00")


    def test_label_purge_removes_horizons_touching_or_crossing_evaluation(self):
        result = purge_overlapping_label_horizons(
            [
                "2026-12-14T15:00:00+07:00",
                "2026-12-15T08:00:00Z",
                "2026-12-15T15:00:00+07:00",
                "2026-12-16T15:00:00+07:00",
            ],
            "2026-12-15T15:00:00+07:00",
        )
        self.assertEqual(result["retained_indices"], [0, 1])
        self.assertEqual(result["purged_indices"], [2, 3])

    def test_label_purge_preserves_order_and_does_not_mutate_input(self):
        values = ["2026-12-14T15:00:00+07:00", "2026-12-16T15:00:00+07:00"]
        original = list(values)
        result = purge_overlapping_label_horizons(values, "2026-12-15T15:00:00+07:00")
        self.assertEqual(values, original)
        self.assertEqual(result, {"retained_indices": [0], "purged_indices": [1]})

    def test_label_purge_rejects_naive_or_malformed_timestamps(self):
        with self.assertRaises(ValueError):
            purge_overlapping_label_horizons(["2026-12-14T15:00:00"], "2026-12-15T15:00:00+07:00")
        with self.assertRaises(ValueError):
            purge_overlapping_label_horizons(["bad-date"], "2026-12-15T15:00:00+07:00")

    def test_label_purge_requires_list_input(self):
        with self.assertRaises(ValueError):
            purge_overlapping_label_horizons(("2026-12-14T15:00:00+07:00",), "2026-12-15T15:00:00+07:00")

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

    def test_chronological_split_rejects_mixed_timezone_boundaries(self):
        with self.assertRaises(ValueError):
            chronological_split_valid(
                "2024-12-31T15:00:00+07:00",
                "2025-01-01T00:00:00",
                "2025-06-30T00:00:00",
                "2025-07-01T00:00:00",
            )

    def test_mixed_price_bases_are_rejected(self):
        self.assertFalse(price_basis_consistent(["RAW", "ADJUSTED"]))

    def test_uniform_explicit_price_basis_is_accepted(self):
        self.assertTrue(price_basis_consistent(["RAW", "RAW", "RAW"]))

    def test_expanding_walk_forward_splits_are_chronological(self):
        dates = [f"2026-01-{day:02d}" for day in range(1, 21)]
        folds = generate_walk_forward_splits(
            dates, initial_train_size=6, validation_size=2, test_size=2,
            embargo=1, expanding=True
        )
        self.assertEqual(len(folds), 2)
        self.assertEqual(folds[0]["train"]["start_index"], 0)
        self.assertEqual(folds[1]["train"]["end_index"], 12)
        self.assertLess(folds[0]["train"]["end_index"], folds[0]["validation"]["start_index"])
        self.assertLess(folds[0]["validation"]["end_index"], folds[0]["test"]["start_index"])

    def test_rolling_walk_forward_keeps_fixed_train_window(self):
        dates = [f"2026-02-{day:02d}" for day in range(1, 21)]
        folds = generate_walk_forward_splits(
            dates, initial_train_size=5, validation_size=2, test_size=2,
            expanding=False
        )
        self.assertGreaterEqual(len(folds), 1)
        for fold in folds:
            self.assertEqual(fold["train"]["end_index"] - fold["train"]["start_index"], 5)

    def test_walk_forward_rejects_overlapping_evaluation_windows(self):
        dates = [f"2026-03-{day:02d}" for day in range(1, 20)]
        with self.assertRaises(ValueError):
            generate_walk_forward_splits(dates, 5, 3, 3, embargo=1, step_size=5)

    def test_walk_forward_rejects_unsorted_or_duplicate_dates(self):
        with self.assertRaises(ValueError):
            generate_walk_forward_splits(["2026-01-02", "2026-01-01"], 1, 1, 1)
        with self.assertRaises(ValueError):
            generate_walk_forward_splits(["2026-01-01", "2026-01-01"], 1, 1, 1)

    def test_walk_forward_returns_no_partial_fold_when_history_is_short(self):
        folds = generate_walk_forward_splits(["2026-01-01", "2026-01-02"], 2, 1, 1)
        self.assertEqual(folds, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
