"""Phase 0.2A offline ingestion, reference-data and output-envelope tests."""
import json
from copy import deepcopy
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas"
FIXTURE = json.loads((ROOT / "tests/fixtures/phase_0_2a_scenarios.synthetic.json").read_text())
OUTPUT_FIXTURES = json.loads((ROOT / "tests/fixtures/module_outputs.sample.json").read_text())

from foq6.ingestion.common import validate_schema
from foq6.ingestion.raw_capture import create_raw_capture
from foq6.ingestion.normalization import normalize_observation, identify_conflict_groups
from foq6.ingestion.reference_data import EffectiveDatedReferenceData
from foq6.ingestion.run_manifest import build_input_snapshot, build_run_manifest
from foq6.ingestion.output_envelope import (
    build_module_output, blocked_run_result, aggregate_status,
)
from foq6.ingestion.pipeline import ingest_synthetic_record, run_synthetic_module
from foq6.quality import validate_observation


NOW = "2026-12-15T16:00:00+07:00"
POLICY_REGISTRY = {"SYNTHETIC_FIXTURE_POLICY": {
    "status": "ACTIVE", "version": "1.0.0",
    "scopes": ["SYNTHETIC_FIXTURES_ONLY"],
}}


def make_capture(payload=b'{"synthetic":true}', status="REFERENCE_ONLY", reference="synthetic://raw/1"):
    return create_raw_capture(
        payload, source_name="Synthetic test source", source_type="MARKET_DATA",
        retrieved_at=NOW, retrieval_method="fixture", adapter_version="synthetic-0.2A",
        payload_media_type="application/json", payload_encoding="JSON",
        payload_storage_status=status, payload_reference=reference,
        payload_reference_reader=lambda ref: payload,
        retention_restriction_reason=("synthetic fixture reference only; no persistent store" if status == "REFERENCE_ONLY" else None),
        schema_dir=SCHEMA_DIR,
    )


def make_observation(**overrides):
    record = {
        "observation_id": "SYN-OBS-01", "instrument_id": "SYN-INST-1",
        "ticker": "NEW", "exchange": "HOSE", "market": "VN",
        "observed_at": "2026-12-15T15:00:00+07:00", "trading_date": "2026-12-15",
        "metric": "close", "value": 12500, "unit": "VND/share", "frequency": "1D",
        "source_name": "to-be-overridden", "source_type": "MARKET_DATA",
        "retrieved_at": NOW, "verification_status": "VERIFIED",
        "verification_evidence_ref": "fixture://verification/synthetic-only",
        "verification_policy_id": "SYNTHETIC_FIXTURE_POLICY",
        "verification_policy_version": "1.0.0",
        "verification_scope": "SYNTHETIC_FIXTURES_ONLY",
        "verification_evaluated_at": NOW,
        "quality_flags": [], "lineage": [],
    }
    record.update(overrides)
    return record


class RawCaptureTests(unittest.TestCase):
    def test_hash_is_over_exact_bytes_and_retrievals_have_distinct_ids(self):
        payload = b'{ "x" : 1 }\\n'
        first = make_capture(payload)
        second = make_capture(payload)
        self.assertEqual(first.payload_sha256, second.payload_sha256)
        self.assertNotEqual(first.raw_capture_id, second.raw_capture_id)
        self.assertEqual(first.payload_sha256, __import__("hashlib").sha256(payload).hexdigest())
        validate_schema(first.to_dict(), "raw_capture.schema.json", SCHEMA_DIR)
        with self.assertRaises(TypeError):
            first.retrieval_metadata["tamper"] = True

    def test_non_uuid_capture_id_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "UUID"):
            create_raw_capture(b"x", source_name="Synthetic", source_type="MARKET_DATA",
                retrieved_at=NOW, retrieval_method="fixture", adapter_version="v1",
                payload_media_type="application/octet-stream", payload_encoding="BINARY",
                payload_reference="synthetic://x", payload_reference_reader=lambda ref: b"x",
                payload_storage_status="STORED", raw_capture_id="not-a-uuid", schema_dir=SCHEMA_DIR)

    def test_reference_only_requires_reason_and_hashes_bytes(self):
        record = make_capture(b"payload", "REFERENCE_ONLY", "synthetic://permitted/ref")
        self.assertEqual(record.payload_storage_status, "REFERENCE_ONLY")
        self.assertIsNotNone(record.payload_sha256)

    def test_reference_only_requires_retrievable_exact_payload(self):
        with self.assertRaisesRegex(ValueError, "payload_reference_reader is required"):
            create_raw_capture(
                b"payload", source_name="Synthetic", source_type="MARKET_DATA",
                retrieved_at=NOW, retrieval_method="fixture", adapter_version="v1",
                payload_media_type="application/octet-stream", payload_encoding="BINARY",
                payload_storage_status="REFERENCE_ONLY", payload_reference="fixture://raw/1",
                retention_restriction_reason="test fixture", schema_dir=SCHEMA_DIR)
        with self.assertRaisesRegex(ValueError, "does not match"):
            create_raw_capture(
                b"payload", source_name="Synthetic", source_type="MARKET_DATA",
                retrieved_at=NOW, retrieval_method="fixture", adapter_version="v1",
                payload_media_type="application/octet-stream", payload_encoding="BINARY",
                payload_storage_status="REFERENCE_ONLY", payload_reference="fixture://raw/1",
                payload_reference_reader=lambda ref: b"different",
                retention_restriction_reason="test fixture", schema_dir=SCHEMA_DIR)

    def test_unavailable_capture_cannot_normalize(self):
        capture = create_raw_capture(
            None, source_name="Synthetic", source_type="MARKET_DATA", retrieved_at=NOW,
            retrieval_method="fixture", adapter_version="v1", payload_media_type="application/json",
            payload_encoding="JSON", payload_storage_status="UNAVAILABLE", schema_dir=SCHEMA_DIR)
        with self.assertRaisesRegex(ValueError, "UNAVAILABLE"):
            normalize_observation(make_observation(), capture, schema_dir=SCHEMA_DIR)


class NormalizationTests(unittest.TestCase):
    def test_normalization_adds_exact_capture_lineage_and_does_not_convert_units(self):
        capture = make_capture()
        source = make_observation(value=12500, unit="VND/share")
        normalized = normalize_observation(source, capture, source_event_id="EV-1", schema_dir=SCHEMA_DIR)
        self.assertEqual(normalized["value"], 12500)
        self.assertEqual(normalized["unit"], "VND/share")
        self.assertIn(f"raw_capture:{capture.raw_capture_id}", normalized["lineage"])
        self.assertIn("source_event:EV-1", normalized["lineage"])
        self.assertEqual(normalized["retrieved_at"], capture.retrieved_at)

    def test_market_and_unit_are_never_inferred(self):
        capture = make_capture()
        with self.assertRaisesRegex(ValueError, "market is required"):
            normalize_observation(make_observation(market=""), capture, schema_dir=SCHEMA_DIR)
        with self.assertRaisesRegex(ValueError, "unit must be a non-empty string"):
            normalize_observation(make_observation(unit=""), capture, schema_dir=SCHEMA_DIR)

    def test_non_event_observation_requires_explicit_alternate_time_basis(self):
        capture = make_capture()
        source = make_observation(observed_at=None, trading_date="2026-12-15")
        normalized = normalize_observation(source, capture, schema_dir=SCHEMA_DIR)
        self.assertIn("TIME_BASIS_NON_EVENT", normalized["quality_flags"])
        invalid = make_observation(observed_at=None, trading_date=None)
        with self.assertRaisesRegex(ValueError, "alternate time basis"):
            normalize_observation(invalid, capture, schema_dir=SCHEMA_DIR)

    def test_stale_and_conflicted_observations_are_preserved_not_repaired(self):
        capture = make_capture()
        stale = normalize_observation(FIXTURE["observation_scenarios"]["stale_observation"], capture, schema_dir=SCHEMA_DIR)
        self.assertEqual(stale["verification_status"], "STALE")
        self.assertIn("STALE", stale["quality_flags"])
        conflict_rows = [normalize_observation(row, capture, schema_dir=SCHEMA_DIR)
                         for row in FIXTURE["observation_scenarios"]["conflict_group"]]
        self.assertEqual(len(conflict_rows), 2)
        self.assertEqual({row["conflict_group_id"] for row in conflict_rows}, {"CG-SYN-01"})
        self.assertEqual({row["value"] for row in conflict_rows}, {12500, 12600})

    def test_conflict_detection_marks_both_sources_without_collapsing(self):
        rows = [make_observation(observation_id="A", value=10), make_observation(observation_id="B", value=11)]
        result = identify_conflict_groups(rows)
        self.assertEqual(len(result["observations"]), 2)
        self.assertEqual(len(result["conflict_groups"]), 1)
        self.assertEqual({row["verification_status"] for row in result["observations"]}, {"CONFLICTED"})
        self.assertEqual({row["conflict_group_id"] for row in result["observations"]},
                         {result["conflict_groups"][0]["conflict_group_id"]})
        self.assertEqual([row["observation_id"] for row in result["observations"]], ["A", "B"])

    def test_different_frequencies_are_not_grouped_as_conflicts(self):
        rows = [
            make_observation(observation_id="DAILY", value=12500, frequency="1D"),
            make_observation(observation_id="WEEKLY", value=12600, frequency="1W"),
        ]
        result = identify_conflict_groups(rows)
        self.assertEqual(result["conflict_groups"], [])
        self.assertEqual(
            [row["verification_status"] for row in result["observations"]],
            ["VERIFIED", "VERIFIED"],
        )
        self.assertTrue(all("conflict_group_id" not in row for row in result["observations"]))

    def test_raw_and_adjusted_prices_remain_distinct(self):
        capture = make_capture()
        scenarios = FIXTURE["observation_scenarios"]
        raw = normalize_observation(scenarios["raw_close"], capture, schema_dir=SCHEMA_DIR)
        adjusted = normalize_observation(scenarios["adjusted_close"], capture, schema_dir=SCHEMA_DIR)
        self.assertEqual(raw["price_basis"], "RAW")
        self.assertEqual(adjusted["price_basis"], "ADJUSTED")
        self.assertNotEqual(raw["value"], adjusted["value"])

    def test_quality_gate_requires_market_and_alternate_time_flag(self):
        row = make_observation(market="")
        self.assertTrue(validate_observation(row))
        row = make_observation(observed_at=None, trading_date="2026-12-15")
        self.assertTrue(any("TIME_BASIS_NON_EVENT" in x for x in validate_observation(row)))


class ReferenceDataTests(unittest.TestCase):
    def setUp(self):
        self.store = EffectiveDatedReferenceData(FIXTURE["reference_data"], schema_dir=SCHEMA_DIR)

    def test_effective_dated_symbol_change(self):
        old = self.store.resolve_security_identity("OLD", "HOSE", "2024-12-31")
        new = self.store.resolve_security_identity("NEW", "HOSE", "2025-01-01")
        expired = self.store.resolve_security_identity("OLD", "HOSE", "2025-01-01")
        self.assertEqual(old["status"], "PASS")
        self.assertEqual(new["status"], "PASS")
        self.assertEqual(expired["status"], "UNKNOWN")

    def test_invalid_calendar_time_without_offset_is_rejected(self):
        records = deepcopy(FIXTURE["reference_data"])
        calendar = next(row for row in records if row["reference_type"] == "EXCHANGE_CALENDAR_SESSION")
        calendar["attributes"]["session_open"] = "09:00:00"
        with self.assertRaisesRegex(ValueError, "session boundaries need offsets"):
            EffectiveDatedReferenceData(records, schema_dir=SCHEMA_DIR)

    def test_overlap_stale_and_calendar_gap_are_not_forward_filled(self):
        overlap = self.store.lookup("SECURITY_IDENTITY", "SYN-OVERLAP", "2025-08-01")
        stale = self.store.lookup("SECURITY_IDENTITY", "SYN-STALE", "2026-12-15")
        session = self.store.resolve_calendar_session("HOSE", "2026-12-15")
        gap = self.store.resolve_calendar_session("HOSE", "2026-12-16")
        self.assertEqual(overlap["status"], "UNKNOWN")
        self.assertEqual(stale["status"], "STALE")
        self.assertEqual(session["status"], "PASS")
        self.assertEqual(gap["status"], "UNKNOWN")


class SnapshotAndPipelineTests(unittest.TestCase):
    def test_snapshot_is_deterministic_and_rejects_duplicate_ids(self):
        first = build_input_snapshot(["A", "B"])
        second = build_input_snapshot(["A", "B"])
        self.assertEqual(first["input_snapshot_id"], second["input_snapshot_id"])
        self.assertEqual(build_input_snapshot([])["observation_ids"], [])
        with self.assertRaisesRegex(ValueError, "unique"):
            build_input_snapshot(["A", "A"])

    def test_run_manifest_hashes_parameters_and_output(self):
        snapshot = build_input_snapshot(["OBS-1"])
        sample = OUTPUT_FIXTURES[0]
        module_output = build_module_output(
            sample["module"], status=sample["status"], as_of=sample["as_of"],
            output_version=sample["output_version"], calculation_version=sample["calculation_version"],
            data_lineage=[f"input_snapshot:{snapshot['input_snapshot_id']}"], quality_flags=sample["quality_flags"],
            payload=sample["payload"], field_status=sample["field_status"], schema_dir=SCHEMA_DIR)
        manifest = build_run_manifest(
            module="SI", output_schema_version=sample["output_version"], calculation_version=sample["calculation_version"],
            software_build="synthetic-build", as_of=sample["as_of"], started_at=NOW, completed_at=NOW,
            parameters={"method": "identity"}, input_snapshot=snapshot,
            output_reference="synthetic://output/1", output=module_output, schema_dir=SCHEMA_DIR)
        validate_schema(manifest, "calculation_run.schema.json", SCHEMA_DIR)
        self.assertEqual(len(manifest["parameters_sha256"]), 64)
        self.assertEqual(len(manifest["output_sha256"]), 64)

    def test_end_to_end_synthetic_pipeline_and_module_run(self):
        result = ingest_synthetic_record(
            make_observation(), b'{"close":12500}', source_name="Synthetic",
            source_type="MARKET_DATA", retrieved_at=NOW, retrieval_method="fixture",
            adapter_version="synthetic-0.2A", payload_reference="fixture://raw/ingest-1",
            payload_reference_reader=lambda ref: b'{"close":12500}', schema_dir=SCHEMA_DIR)
        self.assertIn(f"raw_capture:{result['raw_capture']['raw_capture_id']}", result["observation"]["lineage"])
        self.assertEqual(result["raw_capture"]["payload_storage_status"], "REFERENCE_ONLY")
        self.assertEqual(result["input_snapshot"]["observation_ids"], ["SYN-OBS-01"])
        sample = OUTPUT_FIXTURES[0]
        module_run = run_synthetic_module(
            make_observation(), b'{"close":12500}', module="SI", status="PASS",
            as_of=sample["as_of"], started_at=NOW, completed_at=NOW,
            output_version=sample["output_version"], calculation_version=sample["calculation_version"],
            output_payload=sample["payload"], field_status=sample["field_status"],
            quality_flags=sample["quality_flags"], source_name="Synthetic",
            source_type="MARKET_DATA", retrieved_at=NOW, retrieval_method="fixture",
            adapter_version="synthetic-0.2A", payload_reference="fixture://raw/module-1",
            payload_reference_reader=lambda ref: b'{"close":12500}',
            verification_policy_registry=POLICY_REGISTRY, schema_dir=SCHEMA_DIR)
        self.assertEqual(module_run["run_manifest"]["status"], "PASS")
        self.assertEqual(module_run["run_manifest"]["input_observation_ids"], ["SYN-OBS-01"])
        self.assertEqual(module_run["module_output"]["data_lineage"],
                         [f"input_snapshot:{module_run['input_snapshot']['input_snapshot_id']}"])
        self.assertEqual(module_run["run_manifest"]["output_sha256"],
                         __import__("hashlib").sha256(
                             __import__("json").dumps(module_run["module_output"], ensure_ascii=False,
                                 sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
                         ).hexdigest())

    def test_blocked_cie_run_does_not_invent_target_or_module_output(self):
        result = run_synthetic_module(
            make_observation(ticker=None, instrument_id=None), b'{"close":12500}',
            module="CIE", status="BLOCKED", as_of=NOW, started_at=NOW, completed_at=NOW,
            output_version="0.1", calculation_version="cie-0.2A",
            output_payload=None, quality_flags=["TARGET_IDENTITY_UNKNOWN"],
            source_name="Synthetic", source_type="MARKET_DATA", retrieved_at=NOW,
            retrieval_method="fixture", adapter_version="synthetic-0.2A",
            payload_reference="fixture://raw/blocked-cie",
            payload_reference_reader=lambda ref: b'{"close":12500}',
            verification_policy_registry=POLICY_REGISTRY, schema_dir=SCHEMA_DIR)
        self.assertIsNone(result["module_output"])
        self.assertEqual(result["run_manifest"]["status"], "BLOCKED")
        self.assertIsNone(result["run_manifest"]["output_sha256"])


class OutputEnvelopeTests(unittest.TestCase):
    def test_all_three_module_output_builders_validate_existing_contracts(self):
        for sample in OUTPUT_FIXTURES:
            result = build_module_output(
                sample["module"], status=sample["status"], as_of=sample["as_of"],
                output_version=sample["output_version"], calculation_version=sample["calculation_version"],
                data_lineage=sample["data_lineage"], quality_flags=sample["quality_flags"],
                payload=sample["payload"], field_status=sample["field_status"], schema_dir=SCHEMA_DIR)
            self.assertEqual(result["module"], sample["module"])

    def test_no_fake_ticker_for_blocked_cie_and_status_never_promotes(self):
        blocked = blocked_run_result("CIE", reason="Target identity is unresolved")
        self.assertIsNone(blocked["module_output"])
        self.assertEqual(blocked["run_status"], "BLOCKED")
        self.assertEqual(aggregate_status(["PASS", "UNKNOWN"]), "UNKNOWN")
        self.assertEqual(aggregate_status(["PASS", "BLOCKED"]), "BLOCKED")
        self.assertEqual(aggregate_status(["NOT_APPLICABLE", "PASS"]), "PASS")
        with self.assertRaisesRegex(ValueError, "lineage"):
            build_module_output("SI", status="PASS", as_of=OUTPUT_FIXTURES[0]["as_of"],
                output_version="0.1", calculation_version="test", data_lineage=[],
                quality_flags=[], payload=OUTPUT_FIXTURES[0]["payload"], field_status=[], schema_dir=SCHEMA_DIR)


if __name__ == "__main__":
    unittest.main(verbosity=2)
