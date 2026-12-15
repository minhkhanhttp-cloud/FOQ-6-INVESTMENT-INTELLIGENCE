"""Offline synthetic ingestion pipeline; no HTTP clients or provider adapters."""
from .normalization import normalize_observation
from .raw_capture import create_raw_capture
from .run_manifest import build_input_snapshot, build_run_manifest


def ingest_synthetic_record(source_record, payload_bytes, *, source_name,
                            source_type, retrieved_at, retrieval_method,
                            adapter_version, payload_media_type="application/json",
                            payload_encoding="JSON", payload_reference="synthetic://fixture",
                            payload_storage_status="REFERENCE_ONLY",
                            module="MRD", as_of=None, schema_dir=None):
    capture = create_raw_capture(
        payload_bytes, source_name=source_name, source_type=source_type,
        retrieved_at=retrieved_at, retrieval_method=retrieval_method,
        adapter_version=adapter_version, payload_media_type=payload_media_type,
        payload_encoding=payload_encoding, payload_reference=payload_reference,
        payload_storage_status=payload_storage_status,
        retention_restriction_reason=("Phase 0.2A fixture reference only; no persistent production payload store." if payload_storage_status == "REFERENCE_ONLY" else None),
        schema_dir=schema_dir,
    )
    observation = normalize_observation(source_record, capture, schema_dir=schema_dir)
    snapshot = build_input_snapshot([observation["observation_id"]])
    manifest = build_run_manifest(
        module=module, output_schema_version="0.1",
        calculation_version="ingestion-normalization-0.2A", software_build="synthetic-0.2A",
        as_of=as_of or retrieved_at, started_at=retrieved_at, completed_at=retrieved_at,
        parameters={"normalization": "identity-copy-no-unit-conversion"},
        input_snapshot=snapshot, output_reference=f"urn:foq6:observation:{observation['observation_id']}",
        output=observation, status="PASS", schema_dir=schema_dir,
    )
    return {"raw_capture": capture.to_dict(), "observation": observation,
            "input_snapshot": snapshot, "run_manifest": manifest}
