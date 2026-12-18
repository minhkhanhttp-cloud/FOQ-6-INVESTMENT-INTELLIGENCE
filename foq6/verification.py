"""Fail-closed source verification gate for canonical observations.

This gate is deliberately separate from freshness and does not approve providers.
It consumes only the canonical observation's existing verification_status/source_type.
"""
from copy import deepcopy

_ALLOWED_VERIFICATION = {
    "VERIFIED", "CROSS_CHECKED", "USER_CONFIRMED",
    "UNVERIFIED", "CONFLICTED", "STALE", "REJECTED",
}


def evaluate_source_verification(observation):
    """Return a conservative source-verification decision and diagnostics."""
    if not isinstance(observation, dict):
        raise ValueError("observation must be a mapping")

    status = observation.get("verification_status")
    source_type = observation.get("source_type")
    source_name = observation.get("source_name")
    flags = []
    reasons = []

    if status is None:
        return {
            "status": "UNKNOWN",
            "verification_status": None,
            "quality_flags": ["SOURCE_VERIFICATION_STATUS_MISSING"],
            "reason_codes": ["VERIFICATION_STATUS_MISSING"],
        }
    if status not in _ALLOWED_VERIFICATION:
        raise ValueError("unsupported verification_status")

    if not isinstance(source_name, str) or not source_name.strip():
        return {
            "status": "UNKNOWN",
            "verification_status": status,
            "quality_flags": ["SOURCE_IDENTITY_MISSING"],
            "reason_codes": ["SOURCE_IDENTITY_MISSING"],
        }

    if source_type == "UNVERIFIED" and status in {"VERIFIED", "CROSS_CHECKED", "USER_CONFIRMED"}:
        return {
            "status": "BLOCKED",
            "verification_status": status,
            "quality_flags": ["SOURCE_TYPE_VERIFICATION_CONFLICT"],
            "reason_codes": ["CONTRADICTORY_SOURCE_CLASSIFICATION"],
        }

    if status in {"VERIFIED", "CROSS_CHECKED"}:
        decision = "PASS"
        reasons.append("SOURCE_VERIFICATION_ACCEPTED")
    elif status == "USER_CONFIRMED":
        decision = "PASS_WITH_WARNING"
        flags.append("USER_CONFIRMED_SOURCE_NOT_INDEPENDENTLY_VERIFIED")
        reasons.append("USER_CONFIRMATION_ONLY")
    elif status == "UNVERIFIED":
        decision = "UNKNOWN"
        flags.append("SOURCE_NOT_VERIFIED")
        reasons.append("SOURCE_VERIFICATION_PENDING")
    elif status in {"CONFLICTED", "REJECTED"}:
        decision = "BLOCKED"
        flags.append("SOURCE_VERIFICATION_BLOCKED")
        reasons.append("SOURCE_CONFLICTED" if status == "CONFLICTED" else "SOURCE_REJECTED")
    else:  # STALE is not an authenticity failure, but cannot be decision-grade.
        decision = "BLOCKED"
        flags.append("SOURCE_VERIFICATION_STALE")
        reasons.append("SOURCE_EVIDENCE_STALE")

    return {
        "status": decision,
        "verification_status": status,
        "quality_flags": flags,
        "reason_codes": reasons,
    }


def combine_quality_gates(*evaluations):
    """Aggregate verification/freshness/integrity/reconciliation without promotion."""
    from .ingestion.output_envelope import aggregate_status

    if not evaluations:
        raise ValueError("at least one quality gate evaluation is required")
    normalized = []
    for evaluation in evaluations:
        if not isinstance(evaluation, dict) or "status" not in evaluation:
            raise ValueError("each quality gate must be a mapping with status")
        normalized.append(evaluation["status"])
    status = aggregate_status(normalized)
    flags = []
    for evaluation in evaluations:
        values = evaluation.get("quality_flags", [])
        if not isinstance(values, list) or any(not isinstance(x, str) or not x.strip() for x in values):
            raise ValueError("quality gate flags must be non-empty strings")
        flags.extend(values)
    return {"status": status, "quality_flags": list(dict.fromkeys(flags))}
