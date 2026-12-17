"""Immutable input snapshots and reproducible calculation-run manifests."""
from uuid import uuid4

from .common import canonical_json_bytes, parse_aware_datetime, sha256_hex, validate_schema


def build_input_snapshot(observation_ids):
    if not isinstance(observation_ids, list) or any(not isinstance(x, str) or not x for x in observation_ids):
        raise ValueError("observation_ids must be a list of non-empty strings")
    if len(set(observation_ids)) != len(observation_ids):
        raise ValueError("input observation IDs must be unique")
    body = {"observation_ids": list(observation_ids)}
    digest = sha256_hex(canonical_json_bytes(body))
    return {"input_snapshot_id": f"snapshot:sha256:{digest}", **body,
            "snapshot_sha256": digest}


def build_run_manifest(*, module, output_schema_version, calculation_version,
                       software_build, as_of, started_at, completed_at,
                       parameters, input_snapshot, reference_versions=None,
                       output_reference=None, output=None, status="PASS",
                       quality_flags=None, errors=None, run_id=None, schema_dir=None):
    for key, value in (("as_of", as_of), ("started_at", started_at), ("completed_at", completed_at)):
        parse_aware_datetime(value, key)
    if parse_aware_datetime(completed_at, "completed_at") < parse_aware_datetime(started_at, "started_at"):
        raise ValueError("completed_at cannot precede started_at")
    if not isinstance(parameters, dict):
        raise ValueError("parameters must be a mapping")
    if not isinstance(input_snapshot, dict) or "input_snapshot_id" not in input_snapshot:
        raise ValueError("a valid input_snapshot is required")
    ids = input_snapshot.get("observation_ids")
    expected = build_input_snapshot(ids)
    if (expected["input_snapshot_id"] != input_snapshot["input_snapshot_id"]
            or input_snapshot.get("snapshot_sha256") != expected["snapshot_sha256"]):
        raise ValueError("input_snapshot digest does not reconcile")
    if output is None and status in {"PASS", "PASS_WITH_WARNING"}:
        raise ValueError("successful runs require a schema-validated output and output_reference")
    if output is not None and (not isinstance(output_reference, str) or not output_reference.strip()):
        raise ValueError("output_reference is required when an output is supplied")
    if output is not None:
        validate_schema(output, f"{module.lower()}_output.schema.json", schema_dir)
        if output.get("module") != module:
            raise ValueError("module output module does not match run manifest")
        if output.get("output_version") != output_schema_version:
            raise ValueError("module output schema version does not match run manifest")
        if output.get("calculation_version") != calculation_version:
            raise ValueError("module output calculation version does not match run manifest")
        if output.get("as_of") != as_of:
            raise ValueError("module output as_of does not match run manifest")
        if output.get("status") != status:
            raise ValueError("module output status does not match run manifest")
        required_lineage = f"input_snapshot:{input_snapshot['input_snapshot_id']}"
        if required_lineage not in output.get("data_lineage", []):
            raise ValueError("module output must reference the exact input snapshot in data_lineage")
    if output is None and output_reference is not None:
        raise ValueError("output_reference must be null when no output document exists")
    if quality_flags is not None and (not isinstance(quality_flags, list) or any(not isinstance(x, str) or not x for x in quality_flags)):
        raise ValueError("quality_flags must be a list of non-empty strings")
    if errors is not None and not isinstance(errors, list):
        raise ValueError("errors must be a list")
    params_hash = sha256_hex(canonical_json_bytes(parameters))
    output_hash = sha256_hex(canonical_json_bytes(output)) if output is not None else None
    manifest = {
        "run_id": run_id or str(uuid4()),
        "input_snapshot_id": input_snapshot["input_snapshot_id"],
        "module": module,
        "output_schema_version": output_schema_version,
        "calculation_version": calculation_version,
        "software_build": software_build,
        "as_of": as_of,
        "started_at": started_at,
        "completed_at": completed_at,
        "parameters": parameters,
        "parameters_sha256": params_hash,
        "input_observation_ids": list(ids),
        "reference_versions": reference_versions or {
            "calendar_version": None, "identity_version": None, "universe_version": None},
        "output_reference": output_reference,
        "output_sha256": output_hash,
        "status": status,
        "quality_flags": list(quality_flags or []),
        "errors": list(errors or []),
    }
    validate_schema(manifest, "calculation_run.schema.json", schema_dir)
    return manifest
