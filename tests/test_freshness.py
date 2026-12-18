"""Synthetic regressions for deterministic freshness and integrity gates."""
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from foq6.freshness import evaluate_freshness


class FreshnessEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.now = "2026-12-18T10:00:00+07:00"
        self.policy = {
            "policy_id":"TEST-INTRADAY-01","policy_version":"0.1",
            "provider":"SYNTHETIC","product":"TEST","channel":"trades",
            "data_family":"TRADE","intended_use":"INTRADAY_ANALYSIS",
            "freshness_basis":"EVENT_TIME","max_age_seconds":5,
            "max_transport_latency_seconds":2,"max_heartbeat_gap_seconds":10,
            "max_clock_skew_seconds":1,"required_fields":["price","volume","event_id"],
            "minimum_completeness_ratio":1.0,"allow_delayed":False,
            "allow_cache":False,"require_final":False,"require_sequence_integrity":False
        }
        self.observation = {
            "event_time":"2026-12-18T09:59:58+07:00",
            "source_publish_time":"2026-12-18T09:59:59+07:00",
            "received_at":"2026-12-18T10:00:00+07:00",
            "heartbeat_at":"2026-12-18T09:59:59+07:00",
            "present_fields":["price","volume","event_id"],
            "is_delayed":False,"is_cached":False,"is_final":True,"sequence_gap":False
        }

    def test_fresh_complete_observation_passes(self):
        result = evaluate_freshness(self.observation,self.policy,self.now)
        self.assertEqual(result["status"],"PASS")
        self.assertEqual(result["metrics"]["age_seconds"],2)
        self.assertEqual(result["metrics"]["transport_latency_seconds"],1)

    def test_stale_event_blocked_even_when_heartbeat_fresh(self):
        item = dict(self.observation,event_time="2026-12-18T09:59:00+07:00")
        result = evaluate_freshness(item,self.policy,self.now)
        self.assertEqual(result["status"],"BLOCKED")
        self.assertIn("OBSERVATION_STALE",result["quality_flags"])

    def test_missing_event_time_is_unknown(self):
        item = dict(self.observation)
        item.pop("event_time")
        result = evaluate_freshness(item,self.policy,self.now)
        self.assertEqual(result["status"],"UNKNOWN")
        self.assertIn("FRESHNESS_TIME_MISSING",result["quality_flags"])

    def test_future_event_time_beyond_clock_skew_blocked(self):
        item = dict(self.observation,event_time="2026-12-18T10:00:05+07:00")
        result = evaluate_freshness(item,self.policy,self.now)
        self.assertEqual(result["status"],"BLOCKED")
        self.assertIn("SOURCE_TIMESTAMP_IN_FUTURE",result["quality_flags"])

    def test_heartbeat_does_not_mask_sequence_gap(self):
        item = dict(self.observation,sequence_gap=True)
        result = evaluate_freshness(item,self.policy,self.now)
        self.assertEqual(result["status"],"BLOCKED")
        self.assertIn("SEQUENCE_GAP_DETECTED",result["quality_flags"])

    def test_incomplete_required_payload_blocked(self):
        item = dict(self.observation,present_fields=["price","volume"])
        result = evaluate_freshness(item,self.policy,self.now)
        self.assertEqual(result["status"],"BLOCKED")
        self.assertEqual(result["metrics"]["missing_fields"],["event_id"])

    def test_delayed_payload_blocked_when_disallowed(self):
        item = dict(self.observation,is_delayed=True)
        result = evaluate_freshness(item,self.policy,self.now)
        self.assertEqual(result["status"],"BLOCKED")
        self.assertIn("DELAYED_DATA_NOT_ALLOWED",result["quality_flags"])

    def test_allowed_cache_is_warning(self):
        policy = dict(self.policy,allow_cache=True)
        item = dict(self.observation,is_cached=True)
        result = evaluate_freshness(item,policy,self.now)
        self.assertEqual(result["status"],"PASS_WITH_WARNING")
        self.assertIn("CACHE_FALLBACK_DISCLOSED",result["quality_flags"])

    def test_finality_requirement_blocks_provisional_snapshot(self):
        policy = dict(self.policy,require_final=True)
        item = dict(self.observation,is_final=False)
        result = evaluate_freshness(item,policy,self.now)
        self.assertEqual(result["status"],"BLOCKED")
        self.assertIn("FINALITY_REQUIRED_BUT_UNCONFIRMED",result["quality_flags"])

    def test_noncritical_missing_field_is_warning_when_coverage_allows(self):
        policy = dict(self.policy,minimum_completeness_ratio=0.66)
        item = dict(self.observation,present_fields=["price","volume"])
        result = evaluate_freshness(item,policy,self.now)
        self.assertEqual(result["status"],"PASS_WITH_WARNING")
        self.assertIn("NONCRITICAL_FIELDS_MISSING",result["quality_flags"])

    def test_required_sequence_integrity_without_gap_metadata_is_unknown(self):
        policy = dict(self.policy, require_sequence_integrity=True)
        item = dict(self.observation)
        item.pop("sequence_gap")
        result = evaluate_freshness(item, policy, self.now)
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertIn("SEQUENCE_INTEGRITY_UNAVAILABLE", result["quality_flags"])

    def test_malformed_observation_boolean_is_rejected(self):
        for key, value in (("is_delayed", "false"), ("is_cached", 0),
                           ("is_final", None), ("sequence_gap", "no")):
            with self.subTest(observation_field=key):
                item = dict(self.observation, **{key: value})
                with self.assertRaisesRegex(ValueError, f"{key} must be boolean"):
                    evaluate_freshness(item, self.policy, self.now)

    def test_identical_inputs_are_deterministic(self):
        self.assertEqual(
            evaluate_freshness(self.observation,self.policy,self.now),
            evaluate_freshness(self.observation,self.policy,self.now))


    def test_non_finite_or_invalid_optional_thresholds_are_rejected(self):
        for key, value in (
            ("max_age_seconds", float("nan")),
            ("max_clock_skew_seconds", float("inf")),
            ("max_transport_latency_seconds", -1),
            ("max_heartbeat_gap_seconds", True),
        ):
            with self.subTest(policy_field=key):
                policy = dict(self.policy, **{key: value})
                with self.assertRaisesRegex(ValueError, "policy thresholds are invalid"):
                    evaluate_freshness(self.observation, policy, self.now)

    def test_required_field_names_must_be_valid_and_unique(self):
        for required in (["price", ""], ["price", "price"], ["price", None]):
            with self.subTest(required_fields=required):
                policy = dict(self.policy, required_fields=required)
                with self.assertRaises(ValueError):
                    evaluate_freshness(self.observation, policy, self.now)

    def test_naive_timestamp_is_rejected(self):
        item = dict(self.observation,event_time="2026-12-18T09:59:58")
        with self.assertRaises(ValueError):
            evaluate_freshness(item,self.policy,self.now)


if __name__ == "__main__":
    unittest.main(verbosity=2)
