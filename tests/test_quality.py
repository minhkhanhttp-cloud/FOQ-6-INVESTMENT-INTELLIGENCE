"""Focused regression tests for PM-09 market-observation quality validation."""
import unittest

from foq6.quality import validate_observation, require_valid_observations


def observation(**overrides):
    record = {
        "observation_id": "OBS-1",
        "metric": "close",
        "value": 12500,
        "unit": "VND/share",
        "frequency": "1D",
        "source_name": "Synthetic test source",
        "source_type": "MARKET_DATA",
        "retrieved_at": "2026-12-17T16:00:00+07:00",
        "verification_status": "VERIFIED",
        "quality_flags": [],
        "lineage": ["raw_capture:synthetic-1"],
        "market": "VN",
        "observed_at": "2026-12-17T15:00:00+07:00",
        "trading_date": "2026-12-17",
    }
    record.update(overrides)
    return record


class ObservationQualityTests(unittest.TestCase):
    def test_valid_observation_passes_without_mutation(self):
        row = observation()
        original = dict(row)
        self.assertEqual(validate_observation(row), [])
        self.assertEqual(row, original)

    def test_duplicate_quality_flags_are_rejected(self):
        defects = validate_observation(observation(quality_flags=["STALE", "STALE"]))
        self.assertTrue(any("quality_flags must contain unique values" in item for item in defects))

    def test_non_string_or_blank_quality_flags_are_rejected_without_crashing(self):
        defects = validate_observation(observation(quality_flags=["OK", {"bad": "shape"}, " "]))
        self.assertTrue(any("quality_flags[1]" in item for item in defects))
        self.assertTrue(any("quality_flags[2]" in item for item in defects))

    def test_non_string_or_blank_lineage_entries_are_rejected(self):
        defects = validate_observation(observation(lineage=["raw:1", "", 42]))
        self.assertTrue(any("lineage[1]" in item for item in defects))
        self.assertTrue(any("lineage[2]" in item for item in defects))

    def test_invalid_trading_date_is_rejected(self):
        defects = validate_observation(observation(trading_date="17-12-2026"))
        self.assertTrue(any("trading_date must be an ISO-8601 date" in item for item in defects))

    def test_effective_date_range_cannot_run_backwards(self):
        defects = validate_observation(observation(
            effective_from="2026-12-18", effective_to="2026-12-17"
        ))
        self.assertTrue(any("effective_to must not precede effective_from" in item for item in defects))

    def test_non_iso_effective_date_is_rejected(self):
        defects = validate_observation(observation(effective_from="2026/12/17"))
        self.assertTrue(any("effective_from must be an ISO-8601 date" in item for item in defects))

    def test_blank_string_value_is_rejected(self):
        defects = validate_observation(observation(value="   "))
        self.assertTrue(any("string value must be non-empty" in item for item in defects))

    def test_naive_source_timestamp_is_rejected(self):
        defects = validate_observation(observation(source_timestamp="2026-12-17T15:00:00"))
        self.assertTrue(any("source_timestamp must include a UTC offset" in item for item in defects))

    def test_null_observation_time_requires_flag_and_alternate_basis(self):
        defects = validate_observation(observation(
            observed_at=None, trading_date=None, quality_flags=[]
        ))
        self.assertTrue(any("alternate time basis" in item for item in defects))
        self.assertTrue(any("TIME_BASIS_NON_EVENT" in item for item in defects))

    def test_null_value_requires_missing_reason_and_flag(self):
        defects = validate_observation(observation(value=None, quality_flags=[]))
        self.assertTrue(any("missing_reason" in item for item in defects))
        self.assertTrue(any("MISSING quality flag" in item for item in defects))

    def test_batch_rejects_duplicate_observation_ids(self):
        with self.assertRaisesRegex(ValueError, "duplicate observation_id"):
            require_valid_observations([observation(), observation()])


if __name__ == "__main__":
    unittest.main(verbosity=2)
