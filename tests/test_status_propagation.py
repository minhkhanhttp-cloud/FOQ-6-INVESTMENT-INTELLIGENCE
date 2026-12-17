"""Cross-module execution-status propagation regressions for SI/MRD/CIE."""
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from foq6.ingestion.output_envelope import aggregate_status
from foq6.engines.si import calculate_sentiment
from foq6.engines.mrd import calculate_market_breadth
from foq6.engines.cie import calculate_sma, calculate_volume_profile


class StatusAggregationTests(unittest.TestCase):
    def test_blocked_dominates_every_other_status(self):
        for other in ("PASS", "PASS_WITH_WARNING", "UNKNOWN", "NOT_APPLICABLE"):
            self.assertEqual(aggregate_status([other, "BLOCKED"]), "BLOCKED")

    def test_unknown_dominates_warning_and_pass(self):
        self.assertEqual(aggregate_status(["PASS", "PASS_WITH_WARNING", "UNKNOWN"]), "UNKNOWN")

    def test_warning_dominates_pass(self):
        self.assertEqual(aggregate_status(["PASS", "PASS_WITH_WARNING"]), "PASS_WITH_WARNING")

    def test_not_applicable_is_ignored_unless_all_inputs_are_irrelevant(self):
        self.assertEqual(aggregate_status(["NOT_APPLICABLE", "PASS"]), "PASS")
        self.assertEqual(aggregate_status(["NOT_APPLICABLE", "NOT_APPLICABLE"]), "NOT_APPLICABLE")

    def test_empty_or_unknown_status_is_rejected(self):
        with self.assertRaises(ValueError):
            aggregate_status([])
        with self.assertRaises(ValueError):
            aggregate_status(["CONFLICTED"])


class SIStatusTests(unittest.TestCase):
    def item(self):
        return {
            "item_id": "i1", "target": "VNINDEX", "topic": "market",
            "polarity": 1, "relevance": 1.0, "annotation_confidence": 1.0,
            "content_integrity": 1.0, "q_weight": 1.0, "rubric_version": "q-v1",
            "eligible": True, "author_cluster_id": "a1", "source_family_cluster_id": "f1",
        }

    def test_numeric_sentiment_without_coverage_policy_is_not_full_pass(self):
        result = calculate_sentiment(
            [self.item()], {"i1": "2026-12-17T10:00:00+07:00"},
            "2026-12-17T10:00:00+07:00", 7, "q-v1")
        self.assertIsNotNone(result["sentiment_index"])
        self.assertEqual(result["coverage"], "UNKNOWN")
        self.assertEqual(result["status"], "PASS_WITH_WARNING")


class MRDStatusTests(unittest.TestCase):
    def test_partial_breadth_is_warning_not_pass(self):
        result = calculate_market_breadth([
            {"ticker": "AAA", "sector": "BANK", "close": 11, "previous_close": 10},
            {"ticker": "BBB", "sector": "BANK", "close": None, "previous_close": 10},
        ])
        self.assertEqual(result["status"], "PASS_WITH_WARNING")
        self.assertEqual(result["eligible_count"], 1)
        self.assertLess(result["coverage_ratio"], 1.0)

    def test_zero_eligible_breadth_is_unknown_not_zero_breadth(self):
        result = calculate_market_breadth([
            {"ticker": "AAA", "sector": "BANK", "close": None, "previous_close": 10},
        ])
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertIsNone(result["coverage_ratio"] if result["input_count"] == 0 else None)
        self.assertEqual(result["advancing"], 0)
        self.assertEqual(result["declining"], 0)


class CIEStatusTests(unittest.TestCase):
    def test_missing_history_is_unavailable_not_zero_indicator(self):
        result = calculate_sma([{"close": 10}], 2)
        self.assertIsNone(result["value"])
        self.assertEqual(result["status"], "UNAVAILABLE")

    def test_missing_trade_level_volume_profile_is_unavailable_not_neutral(self):
        result = calculate_volume_profile([], 1)
        self.assertEqual(result["status"], "UNAVAILABLE")
        self.assertIsNone(result["poc"])
        self.assertIsNone(result["vah"])
        self.assertIsNone(result["val"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
