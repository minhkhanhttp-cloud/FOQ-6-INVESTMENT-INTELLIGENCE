"""SI/MRD/CIE output envelope assembly and JSON-Schema validation."""
from copy import deepcopy

from .common import validate_schema

SCHEMAS = {"SI": "si_output.schema.json", "MRD": "mrd_output.schema.json",
           "CIE": "cie_output.schema.json"}


def build_module_output(module, *, status, as_of, output_version,
                        calculation_version, data_lineage, quality_flags,
                        payload, field_status, schema_dir=None):
    if module not in SCHEMAS:
        raise ValueError("module must be SI, MRD or CIE")
    if not isinstance(data_lineage, list) or not data_lineage:
        raise ValueError("data_lineage must contain at least one real source or input-snapshot reference")
    output = {
        "module": module, "status": status, "as_of": as_of,
        "output_version": output_version, "calculation_version": calculation_version,
        "data_lineage": list(data_lineage), "quality_flags": list(quality_flags),
        "payload": deepcopy(payload), "field_status": deepcopy(field_status),
    }
    validate_schema(output, SCHEMAS[module], schema_dir)
    if status in {"BLOCKED", "UNKNOWN"} and not quality_flags:
        raise ValueError("BLOCKED/UNKNOWN outputs require explicit quality_flags")
    return output


def build_si_output(**kwargs):
    return build_module_output("SI", **kwargs)


def build_mrd_output(**kwargs):
    return build_module_output("MRD", **kwargs)


def build_cie_output(**kwargs):
    return build_module_output("CIE", **kwargs)


def blocked_run_result(module, *, reason, quality_flag="CRITICAL_INPUT_UNAVAILABLE"):
    """Represent blocked execution where a module schema cannot express missing inputs safely."""
    if module not in SCHEMAS:
        raise ValueError("module must be SI, MRD or CIE")
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("reason is required")
    return {"module": module, "run_status": "BLOCKED", "module_output": None,
            "quality_flags": [quality_flag], "reason": reason}
