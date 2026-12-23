"""Unit tests for the first deterministic SI, MRD and CIE engines."""
import math
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from foq6.quality import require_valid_observations, validate_observation
from foq6.engines.si import calculate_sentiment
from foq6.engines.mrd import calculate_market_breadth, calculate_omo_impulse
from foq6.engines.cie import (
    calculate_relative_strength, calculate_sma, calculate_volume_indicators,
    calculate_volume_profile,
)


class ObservationQualityTests(unittest.TestCase):
    def sample(self):
        return {
            "observation_id": "obs-1", "metric": "close", "value": 12.5,
            "unit": "VND/share", "frequency": "1D", "market": "VN", "source_name": "synthetic",
            "source_type": "MARKET_DATA", "retrieved_at": "2026-12-15T16:00:00+07:00",
            "observed_at": "2026-12-15T15:00:00+07:00",
            "verification_status": "VERIFIED", "quality_flags": [], "lineage": [],
        }

    def test_valid_observation_passes(self):
        self.assertEqual(validate_observation(self.sample()), [])

    def test_naive_timestamp_is_rejected(self):
        row = self.sample()
        row["retrieved_at"] = "2026-12-15T16:00:00"
        self.assertTrue(any("UTC offset" in defect for defect in validate_observation(row)))

    def test_null_requires_reason_and_missing_flag(self):
        row = self.sample()
        row["value"] = None
        self.assertTrue(validate_observation(row))

    def test_duplicate_ids_are_rejected(self):
        row = self.sample()
        with self.assertRaisesRegex(ValueError, "duplicate observation_id"):
            require_valid_observations([row, dict(row)])


class SentimentEngineTests(unittest.TestCase):
    def item(self, item_id, polarity, author="a1", family="f1"):
        return {
            "item_id": item_id, "target": "VNINDEX", "topic": "market",
            "polarity": polarity, "relevance": 1.0,
            "annotation_confidence": 1.0, "content_integrity": 1.0,
            "q_weight": 1.0, "rubric_version": "q-v1", "eligible": True,
            "author_cluster_id": author, "source_family_cluster_id": family,
        }

    def test_single_positive_item_is_warning_without_coverage_thresholds(self):
        result = calculate_sentiment(
            [self.item("i1", 2)], {"i1": "2026-12-15T10:00:00+07:00"},
            "2026-12-15T10:00:00+07:00", 7, "q-v1")
        self.assertAlmostEqual(result["sentiment_index"], 100.0)
        self.assertEqual(result["eligible_item_count"], 1)
        self.assertEqual(result["coverage"], "UNKNOWN")
        self.assertEqual(result["status"], "PASS_WITH_WARNING")
        self.assertIn("SAMPLE_COVERAGE_UNVERIFIED", result["quality_flags"])

    def test_medium_coverage_can_pass_with_explicit_thresholds(self):
        result = calculate_sentiment(
            [self.item("i1", 2)], {"i1": "2026-12-15T10:00:00+07:00"},
            "2026-12-15T10:00:00+07:00", 7, "q-v1",
            coverage_thresholds={"high": 10, "medium": 1})
        self.assertEqual(result["coverage"], "MEDIUM")
        self.assertEqual(result["status"], "PASS")

    def test_low_coverage_is_warning_even_with_numeric_index(self):
        result = calculate_sentiment(
            [self.item("i1", 2)], {"i1": "2026-12-15T10:00:00+07:00"},
            "2026-12-15T10:00:00+07:00", 7, "q-v1",
            coverage_thresholds={"high": 10, "medium": 5})
        self.assertEqual(result["coverage"], "LOW")
        self.assertEqual(result["status"], "PASS_WITH_WARNING")

    def test_author_cluster_prevents_repost_dominance(self):
        items = [self.item("i1", 2), self.item("i2", -2)]
        dates = {key: "2026-12-15T10:00:00+07:00" for key in ("i1", "i2")}
        result = calculate_sentiment(items, dates, "2026-12-15T10:00:00+07:00", 7, "q-v1")
        self.assertAlmostEqual(result["sentiment_index"], 0.0)
        self.assertAlmostEqual(result["positive_share"], 0.5)

    def test_recency_halving_reduces_weight(self):
        items = [self.item("recent", 2, "a", "f"),
                 self.item("old", -2, "b", "g")]
        dates = {"recent": "2026-12-15T10:00:00+07:00",
                 "old": "2026-12-08T10:00:00+07:00"}
        result = calculate_sentiment(items, dates, "2026-12-15T10:00:00+07:00", 7, "q-v1")
        self.assertGreater(result["sentiment_index"], 0)

    def test_q_weight_mismatch_is_rejected(self):
        item = self.item("i1", 1)
        item["q_weight"] = 0.5
        with self.assertRaisesRegex(ValueError, "q_weight"):
            calculate_sentiment([item], {"i1": "2026-12-15T10:00:00+07:00"},
                                "2026-12-15T10:00:00+07:00", 7, "q-v1")

    def test_mixed_target_topic_aggregate_is_rejected(self):
        items = [self.item("i1", 1), self.item("i2", -1)]
        items[1]["target"] = "OTHER"
        dates = {key: "2026-12-15T10:00:00+07:00" for key in ("i1", "i2")}
        with self.assertRaisesRegex(ValueError, "one target/topic"):
            calculate_sentiment(items, dates, "2026-12-15T10:00:00+07:00", 7, "q-v1")

    def test_future_publication_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "future publication"):
            calculate_sentiment([self.item("i1", 1)],
                                {"i1": "2026-12-16T10:00:00+07:00"},
                                "2026-12-15T10:00:00+07:00", 7, "q-v1")

    def test_no_eligible_items_is_unknown_not_neutral_zero(self):
        item = self.item("i1", "UNSCORABLE")
        result = calculate_sentiment([item], {}, "2026-12-15T10:00:00+07:00", 7, "q-v1")
        self.assertIsNone(result["sentiment_index"])
        self.assertEqual(result["status"], "UNKNOWN")


class MacroRiskEngineTests(unittest.TestCase):
    def test_omo_impulse_and_stock_reconciliation(self):
        result = calculate_omo_impulse(100, 20, 30, 5, 200, 265)
        self.assertEqual(result["net_impulse"], 45)
        self.assertEqual(result["calculated_net_impulse"], 45)
        self.assertEqual(result["calculated_closing_outstanding"], 265)
        self.assertEqual(result["reconciliation_status"], "RECONCILED")
        self.assertEqual(result["status"], "PASS")

    def test_omo_residual_is_blocked_not_reconciled(self):
        result = calculate_omo_impulse(100, 20, 30, 5, 200, 266)
        self.assertEqual(result["reconciliation_status"], "CONFLICTED")
        self.assertIsNone(result["net_impulse"])
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("OMO_STOCK_RECONCILIATION_RESIDUAL", result["quality_flags"])

    def test_negative_omo_flow_is_rejected(self):
        with self.assertRaises(ValueError):
            calculate_omo_impulse(-1, 0, 0, 0, 0, 0)

    def test_market_breadth_counts_and_sector_split(self):
        result = calculate_market_breadth([
            {"ticker": "AAA", "sector": "BANK", "close": 11, "previous_close": 10},
            {"ticker": "BBB", "sector": "BANK", "close": 9, "previous_close": 10},
            {"ticker": "CCC", "sector": "ENERGY", "close": 10, "previous_close": 10},
        ])
        self.assertEqual((result["advancing"], result["declining"], result["unchanged"]), (1, 1, 1))
        self.assertEqual(result["sector_breadth"]["BANK"]["eligible_count"], 2)
        self.assertEqual(result["coverage_ratio"], 1.0)
        self.assertEqual(result["status"], "PASS")

    def test_invalid_constituent_is_not_counted_as_decliner(self):
        result = calculate_market_breadth([
            {"ticker": "AAA", "sector": "BANK", "close": None, "previous_close": 10}
        ])
        self.assertEqual(result["declining"], 0)
        self.assertEqual(result["eligible_count"], 0)
        self.assertEqual(result["status"], "UNKNOWN")


class ChartEngineTests(unittest.TestCase):
    def bars(self):
        return [
            {"open": 9, "high": 10, "low": 8, "close": 9, "matched_volume": 100},
            {"open": 10, "high": 12, "low": 9, "close": 12, "matched_volume": 200},
        ]

    def test_sma_uses_consecutive_sessions(self):
        self.assertEqual(calculate_sma(self.bars(), 2)["value"], 10.5)

    def test_sma_does_not_skip_missing_session(self):
        bars = self.bars()
        bars[-1] = {"close": None}
        result = calculate_sma(bars, 2)
        self.assertIsNone(result["value"])
        self.assertEqual(result["reason"], "MISSING_OR_INVALID_SESSION")

    def test_relative_strength_uses_rebased_aligned_series(self):
        result = calculate_relative_strength([10, 12], [100, 105])
        self.assertAlmostEqual(result["value"], 100 * 1.2 / 1.05)

    def test_matched_volume_indicators(self):
        result = calculate_volume_indicators(self.bars(), 2)
        self.assertAlmostEqual(result["ad"], 200)
        self.assertAlmostEqual(result["cmf20"], 2 / 3)
        self.assertAlmostEqual(result["obv"], 200)
        self.assertEqual(result["volume_basis"], "MATCHED_ON_EXCHANGE")
        self.assertEqual(result["status"], "PASS")

    def test_matched_volume_indicators_warn_when_cmf_unavailable(self):
        result = calculate_volume_indicators(self.bars(), 20)
        self.assertIsNotNone(result["ad"])
        self.assertIsNotNone(result["obv"])
        self.assertIsNone(result["cmf20"])
        self.assertEqual(result["status"], "PASS_WITH_WARNING")

    def test_volume_profile_poc_tie_chooses_lower_price_bin(self):
        trades = [
            {"price": 10.1, "matched_volume": 20},
            {"price": 11.1, "matched_volume": 20},
        ]
        result = calculate_volume_profile(trades, 1, 0.70)
        self.assertAlmostEqual(result["poc"], 10.5)
        self.assertIn("POC_TIE", result["quality_flags"])

    def test_exact_volume_profile_requires_trade_level_records(self):
        result = calculate_volume_profile([], 1)
        self.assertEqual(result["status"], "UNAVAILABLE")
        self.assertIsNone(result["poc"])

    def test_volume_profile_uses_deterministic_value_area(self):
        trades = [
            {"price": 10.1, "matched_volume": 10},
            {"price": 10.2, "matched_volume": 5},
            {"price": 11.1, "matched_volume": 20},
            {"price": 11.2, "matched_volume": 10},
        ]
        result = calculate_volume_profile(trades, 1, 0.70)
        self.assertEqual(result["status"], "AVAILABLE")
        self.assertAlmostEqual(result["poc"], 11.5)
        self.assertAlmostEqual(result["val"], 10)
        self.assertAlmostEqual(result["vah"], 12)
        self.assertGreaterEqual(result["included_volume_fraction"], 0.70)


if __name__ == "__main__":
    unittest.main(verbosity=2)
