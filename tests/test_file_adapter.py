"""Phase 0.2B-0 offline user-file adapter contract and regression tests."""
import json
from pathlib import Path
import tempfile
import unittest

from foq6.ingestion.file_adapter import FileAdapterConfig, UserFileAdapter
from foq6.ingestion.normalization import identify_conflict_groups


NOW = "2026-12-15T16:00:00+07:00"
SCHEMA_DIR = Path(__file__).resolve().parents[1] / "schemas"
MAPPING = {
    "observation_id": "id", "ticker": "symbol", "exchange": "exchange",
    "market": "market", "observed_at": "timestamp", "metric": "metric",
    "value": "value", "unit": "unit", "frequency": "frequency",
    "currency": "currency", "price_basis": "price_basis",
}


def write_temp(suffix, content):
    temp = tempfile.NamedTemporaryFile("wb", suffix=suffix, delete=False)
    temp.write(content)
    temp.close()
    return Path(temp.name)


class UserFileAdapterTests(unittest.TestCase):
    def config(self, suffix, **overrides):
        args = {"mapping": dict(MAPPING), "encoding": "utf-8"}
        if suffix == ".csv":
            args["delimiter"] = ","
        args.update(overrides)
        return FileAdapterConfig(**args)

    def test_csv_capture_hash_mapping_and_source_row_lineage(self):
        payload = (
            b"id,symbol,exchange,market,timestamp,metric,value,unit,frequency,currency,price_basis\n"
            b"OBS-1,VIB,HOSE,VN,2026-12-15T15:00:00+07:00,close,12900,VND/share,1D,VND,RAW\n"
        )
        path = write_temp(".csv", payload)
        try:
            result = UserFileAdapter(self.config(".csv")).acquire(
                path, source_name="User CSV", started_at=NOW, retrieved_at=NOW, schema_dir=SCHEMA_DIR)
            self.assertEqual(result.status, "SUCCESS")
            self.assertEqual(result.records_received, 1)
            self.assertEqual(result.records_accepted, 1)
            observation = result.observations[0]
            self.assertEqual(observation["value"], "12900")
            self.assertEqual(observation["verification_status"], "UNVERIFIED")
            self.assertIn("source_event:source-row:2", observation["lineage"])
            self.assertIn(f"raw_capture:{result.raw_capture_id}", observation["lineage"])
            import hashlib
            self.assertEqual(result.payload_sha256, hashlib.sha256(payload).hexdigest())
            self.assertEqual(result.raw_capture["payload_storage_status"], "STORED")
        finally:
            path.unlink(missing_ok=True)

    def test_json_array_and_explicit_records_key(self):
        record = {
            "id": "OBS-2", "symbol": "DPM", "exchange": "HOSE", "market": "VN",
            "timestamp": "2026-12-15T15:00:00+07:00", "metric": "close",
            "value": 19300, "unit": "VND/share", "frequency": "1D",
            "currency": "VND", "price_basis": "RAW",
        }
        path = write_temp(".json", json.dumps({"items": [record]}).encode())
        try:
            config = self.config(".json", records_key="items")
            result = UserFileAdapter(config).acquire(
                path, source_name="User JSON", started_at=NOW, retrieved_at=NOW, schema_dir=SCHEMA_DIR)
            self.assertEqual(result.status, "SUCCESS")
            self.assertEqual(result.observations[0]["ticker"], "DPM")
            self.assertEqual(result.observations[0]["value"], 19300)
        finally:
            path.unlink(missing_ok=True)

    def test_partial_rows_are_quarantined_without_losing_valid_rows(self):
        payload = (
            b"id,symbol,exchange,market,timestamp,metric,value,unit,frequency,currency,price_basis\n"
            b"OBS-1,VIB,HOSE,VN,2026-12-15T15:00:00+07:00,close,12900,VND/share,1D,VND,RAW\n"
            b"OBS-2,DPM,HOSE,VN,not-a-date,close,19300,VND/share,1D,VND,RAW\n"
        )
        path = write_temp(".csv", payload)
        try:
            result = UserFileAdapter(self.config(".csv")).acquire(
                path, source_name="User CSV", started_at=NOW, retrieved_at=NOW, schema_dir=SCHEMA_DIR)
            self.assertEqual(result.status, "PARTIAL")
            self.assertEqual(result.records_accepted, 1)
            self.assertEqual(result.records_quarantined, 1)
            self.assertEqual(result.quarantined_rows[0].source_row_number, 3)
        finally:
            path.unlink(missing_ok=True)

    def test_duplicate_observation_id_is_quarantined_and_raw_capture_keeps_both_rows(self):
        row = "OBS-1,VIB,HOSE,VN,2026-12-15T15:00:00+07:00,close,12900,VND/share,1D,VND,RAW"
        payload = ("id,symbol,exchange,market,timestamp,metric,value,unit,frequency,currency,price_basis\n"
                   + row + "\n" + row.replace("12900", "13000") + "\n").encode()
        path = write_temp(".csv", payload)
        try:
            result = UserFileAdapter(self.config(".csv")).acquire(
                path, source_name="User CSV", started_at=NOW, retrieved_at=NOW, schema_dir=SCHEMA_DIR)
            self.assertEqual(result.status, "PARTIAL")
            self.assertEqual(result.records_accepted, 1)
            self.assertEqual(result.records_quarantined, 1)
            self.assertIn("duplicate observation_id", result.quarantined_rows[0].reasons[0])
            self.assertEqual(result.raw_capture["payload_sha256"], result.payload_sha256)
        finally:
            path.unlink(missing_ok=True)

    def test_ambiguous_config_is_blocked_and_no_file_read_is_attempted(self):
        path = Path("does-not-need-to-exist.csv")
        config = FileAdapterConfig(mapping={"value": "close"}, encoding="utf-8", delimiter=None)
        result = UserFileAdapter(config).acquire(
            path, source_name="User CSV", started_at=NOW, retrieved_at=NOW, schema_dir=SCHEMA_DIR)
        self.assertEqual(result.status, "BLOCKED")
        self.assertTrue(any("required canonical fields" in error for error in result.errors))

    def test_missing_file_fails_and_unsupported_format_is_explicit(self):
        missing = UserFileAdapter(self.config(".csv")).acquire(
            Path("missing-foq6.csv"), source_name="User CSV", started_at=NOW, retrieved_at=NOW)
        self.assertEqual(missing.status, "FAILED")
        unsupported = UserFileAdapter(self.config(".csv")).acquire(
            Path("market.xlsx"), source_name="User file", started_at=NOW, retrieved_at=NOW)
        self.assertEqual(unsupported.status, "UNSUPPORTED")

    def test_duplicate_csv_headers_and_malformed_json_fail_visibly(self):
        csv_path = write_temp(".csv", b"id,id\nA,B\n")
        json_path = write_temp(".json", b'{"items": [}')
        try:
            csv_result = UserFileAdapter(self.config(".csv")).acquire(
                csv_path, source_name="CSV", started_at=NOW, retrieved_at=NOW, schema_dir=SCHEMA_DIR)
            json_result = UserFileAdapter(self.config(".json", records_key="items")).acquire(
                json_path, source_name="JSON", started_at=NOW, retrieved_at=NOW, schema_dir=SCHEMA_DIR)
            self.assertEqual(csv_result.status, "FAILED")
            self.assertEqual(json_result.status, "FAILED")
            self.assertIsNotNone(json_result.raw_capture_id)
        finally:
            csv_path.unlink(missing_ok=True)
            json_path.unlink(missing_ok=True)

    def test_same_payload_and_config_replay_to_same_observations(self):
        payload = (
            b"id,symbol,exchange,market,timestamp,metric,value,unit,frequency,currency,price_basis\n"
            b"OBS-1,VIB,HOSE,VN,2026-12-15T15:00:00+07:00,close,12900,VND/share,1D,VND,RAW\n"
        )
        path = write_temp(".csv", payload)
        try:
            adapter = UserFileAdapter(self.config(".csv"))
            first = adapter.acquire(path, source_name="User CSV", started_at=NOW, retrieved_at=NOW, schema_dir=SCHEMA_DIR)
            second = adapter.acquire(path, source_name="User CSV", started_at=NOW, retrieved_at=NOW, schema_dir=SCHEMA_DIR)
            self.assertEqual(first.payload_sha256, second.payload_sha256)
            first_row = dict(first.observations[0])
            second_row = dict(second.observations[0])
            first_row["lineage"] = [item for item in first_row["lineage"] if not item.startswith("raw_capture:")]
            second_row["lineage"] = [item for item in second_row["lineage"] if not item.startswith("raw_capture:")]
            self.assertEqual(first_row, second_row)
            self.assertNotEqual(first.raw_capture_id, second.raw_capture_id)
        finally:
            path.unlink(missing_ok=True)

    def test_explicit_freshness_threshold_marks_stale_without_rewriting_value(self):
        payload = (
            b"id,symbol,exchange,market,timestamp,metric,value,unit,frequency,currency,price_basis\n"
            b"OBS-OLD,VIB,HOSE,VN,2026-12-14T15:00:00+07:00,close,12900,VND/share,1D,VND,RAW\n"
        )
        path = write_temp(".csv", payload)
        try:
            config = self.config(".csv", max_age_seconds=3600)
            result = UserFileAdapter(config).acquire(
                path, source_name="User CSV", started_at=NOW, retrieved_at=NOW, schema_dir=SCHEMA_DIR)
            self.assertEqual(result.status, "SUCCESS")
            self.assertEqual(result.observations[0]["verification_status"], "STALE")
            self.assertIn("STALE", result.observations[0]["quality_flags"])
            self.assertEqual(result.observations[0]["value"], "12900")
        finally:
            path.unlink(missing_ok=True)

    def test_conflicting_source_values_are_both_preserved_for_downstream_conflict_engine(self):
        header = "id,symbol,exchange,market,timestamp,metric,value,unit,frequency,currency,price_basis\n"
        row_a = "OBS-A,VIB,HOSE,VN,2026-12-15T15:00:00+07:00,close,12900,VND/share,1D,VND,RAW\n"
        row_b = "OBS-B,VIB,HOSE,VN,2026-12-15T15:00:00+07:00,close,13000,VND/share,1D,VND,RAW\n"
        path = write_temp(".csv", (header + row_a + row_b).encode())
        try:
            result = UserFileAdapter(self.config(".csv")).acquire(
                path, source_name="User CSV", started_at=NOW, retrieved_at=NOW, schema_dir=SCHEMA_DIR)
            self.assertEqual(result.records_accepted, 2)
            grouped = identify_conflict_groups(list(result.observations))
            self.assertEqual(len(grouped["conflict_groups"]), 1)
            self.assertEqual({row["value"] for row in grouped["observations"]}, {"12900", "13000"})
        finally:
            path.unlink(missing_ok=True)

    def test_unmapped_columns_are_quarantined_instead_of_silently_discarded(self):
        payload = (
            b"id,symbol,exchange,market,timestamp,metric,value,unit,frequency,currency,price_basis,extra\n"
            b"OBS-1,VIB,HOSE,VN,2026-12-15T15:00:00+07:00,close,12900,VND/share,1D,VND,RAW,unknown\n"
        )
        path = write_temp(".csv", payload)
        try:
            result = UserFileAdapter(self.config(".csv")).acquire(
                path, source_name="User CSV", started_at=NOW, retrieved_at=NOW, schema_dir=SCHEMA_DIR)
            self.assertEqual(result.status, "FAILED")
            self.assertEqual(result.records_quarantined, 1)
            self.assertIn("unmapped source columns", result.quarantined_rows[0].reasons[0])
        finally:
            path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
