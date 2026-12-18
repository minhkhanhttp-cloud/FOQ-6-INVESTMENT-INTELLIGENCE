"""Offline synthetic ingestion and module-run orchestration; no network adapters."""
from .common import canonical_json_bytes, sha256_hex
from .normalization import normalize_observation
from .output_envelope import build_module_output
from .raw_capture import create_raw_capture
from .run_manifest import build_input_snapshot, build_run_manifest
from ..verification import evaluate_source_verification, combine_quality_gates

_ALLOWED_FRESHNESS = {"PASS", "PASS_WITH_WARNING", "UNKNOWN", "BLOCKED", "NOT_APPLICABLE"}


def _validate_freshness_result(result):
    if result is None:
        return None
    if not isinstance(result, dict) or result.get("status") not in _ALLOWED_FRESHNESS:
        raise ValueError("freshness_evaluation must contain a supported status")
    flags = result.get("quality_flags", [])
    if not isinstance(flags, list) or any(not isinstance(x, str) or not x.strip() for x in flags):
        raise ValueError("freshness_evaluation quality_flags must be non-empty strings")
    if result["status"] in {"BLOCKED", "UNKNOWN", "PASS_WITH_WARNING"} and not flags:
        raise ValueError("non-PASS freshness status requires explicit quality_flags")
    return result


def ingest_synthetic_record(source_record, payload_bytes, *, source_name,
                            source_type, retrieved_at, retrieval_method,
                            adapter_version, payload_reference_reader,
                            payload_media_type="application/json", payload_encoding="JSON",
                            payload_reference, payload_storage_status="REFERENCE_ONLY",
                            freshness_evaluation=None, schema_dir=None):
    """Capture and normalize one synthetic/user-supplied record, without claiming a calculation."""
    freshness = _validate_freshness_result(freshness_evaluation)
    capture = create_raw_capture(
        payload_bytes, source_name=source_name, source_type=source_type,
        retrieved_at=retrieved_at, retrieval_method=retrieval_method,
        adapter_version=adapter_version, payload_media_type=payload_media_type,
        payload_encoding=payload_encoding, payload_reference=payload_reference,
        payload_reference_reader=payload_reference_reader,
        payload_storage_status=payload_storage_status,
        retention_restriction_reason=("Phase 0.2A fixture reference only; no persistent production payload store."
                                      if payload_storage_status == "REFERENCE_ONLY" else None),
        schema_dir=schema_dir,
    )
    observation = normalize_observation(source_record, capture, schema_dir=schema_dir)
    snapshot = build_input_snapshot([observation["observation_id"]])
    return {"raw_capture": capture.to_dict(), "observation": observation,
            "input_snapshot": snapshot, "freshness_evaluation": freshness}


def run_synthetic_module(source_record, payload_bytes, *, module, status,
                         as_of, started_at, completed_at, output_version,
                         calculation_version, output_payload=None, field_status=None,
                         quality_flags=None, parameters=None, source_name,
                         source_type, retrieved_at, retrieval_method,
                         adapter_version, payload_reference_reader, payload_reference,
                         freshness_evaluation=None, verification_policy_registry=None, schema_dir=None):
    """Run an offline module-envelope test and apply the freshness gate before output.

    BLOCKED/UNKNOWN freshness prevents a module output even if the caller requested
    PASS. PASS_WITH_WARNING remains visible in both module output and run manifest.
    """
    if status not in _ALLOWED_FRESHNESS:
        raise ValueError("status is not a supported module execution status")
    if quality_flags is not None and (not isinstance(quality_flags, list)
            or any(not isinstance(x, str) or not x.strip() for x in quality_flags)):
        raise ValueError("quality_flags must be a list of non-empty strings")
    if field_status is not None and not isinstance(field_status, list):
        raise ValueError("field_status must be a list")
    if parameters is not None and not isinstance(parameters, dict):
        raise ValueError("parameters must be a mapping")

    freshness = _validate_freshness_result(freshness_evaluation)
    ingested = ingest_synthetic_record(
        source_record, payload_bytes, source_name=source_name, source_type=source_type,
        retrieved_at=retrieved_at, retrieval_method=retrieval_method,
        adapter_version=adapter_version, payload_reference_reader=payload_reference_reader,
        payload_reference=payload_reference, freshness_evaluation=freshness, schema_dir=schema_dir,
    )
    verification = evaluate_source_verification(ingested["observation"], policy_registry=verification_policy_registry)
    gate_inputs = [{"status": status, "quality_flags": list(quality_flags or [])},
                   verification]
    if freshness is not None:
        gate_inputs.append(freshness)
    combined_gate = combine_quality_gates(*gate_inputs)
    effective_status = combined_gate["status"]
    combined_flags = combined_gate["quality_flags"]

    snapshot = ingested["input_snapshot"]
    lineage = [f"input_snapshot:{snapshot['input_snapshot_id']}"]
    module_output = None
    output_reference = None
    # Fail closed: never emit a successful-looking output if freshness is blocked/unknown.
    if output_payload is not None and effective_status not in {"BLOCKED", "UNKNOWN", "NOT_APPLICABLE"}:
        module_output = build_module_output(
            module, status=effective_status, as_of=as_of, output_version=output_version,
            calculation_version=calculation_version, data_lineage=lineage,
            quality_flags=combined_flags, payload=output_payload,
            field_status=field_status if field_status is not None else [], schema_dir=schema_dir,
        )
        output_digest = sha256_hex(canonical_json_bytes(module_output))
        output_reference = f"urn:foq6:module-output:sha256:{output_digest}"
    elif output_payload is None and effective_status in {"PASS", "PASS_WITH_WARNING"}:
        raise ValueError("a module output is required for PASS/PASS_WITH_WARNING runs")

    manifest = build_run_manifest(
        module=module, output_schema_version=output_version,
        calculation_version=calculation_version, software_build="synthetic-0.2A",
        as_of=as_of, started_at=started_at, completed_at=completed_at,
        parameters=parameters if parameters is not None else {}, input_snapshot=snapshot,
        output_reference=output_reference, output=module_output, status=effective_status,
        quality_flags=combined_flags, schema_dir=schema_dir,
    )
    return {**ingested, "module_output": module_output, "run_manifest": manifest}
