"""Deterministic safety checks for FOQ-6 research outputs.

These helpers validate report structure and decision guardrails. They do not
generate investment signals, forecasts, or recommendations.
"""
from datetime import datetime
import math

SCENARIO_KEYS = ("bear", "base", "bull")
BFI_REQUIRED_GATES = (
    "business_integrity",
    "selling_pressure_weakening",
    "valuation_mos",
    "risk_reward",
    "capital_plan",
    "qa_clear",
)


def scenario_probability_errors(probabilities, tolerance=1e-6):
    """Return validation errors for Bear/Base/Bull probabilities."""
    if not isinstance(probabilities, dict):
        return ["probabilities must be a mapping"]
    errors = []
    if set(probabilities) != set(SCENARIO_KEYS):
        errors.append("probabilities must contain exactly bear, base, and bull")
        return errors
    values = []
    for key in SCENARIO_KEYS:
        value = probabilities[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            errors.append(f"{key} probability must be numeric")
            continue
        if not math.isfinite(value) or not 0 <= value <= 1:
            errors.append(f"{key} probability must be finite and between 0 and 1")
            continue
        values.append(value)
    if len(values) == len(SCENARIO_KEYS) and abs(sum(values) - 1.0) > tolerance:
        errors.append("Bear/Base/Bull probabilities must sum to 1.0")
    return errors


def calculate_margin_of_safety(current_price, fair_value):
    """Return (fair_value - current_price) / fair_value."""
    for name, value in (("current_price", current_price), ("fair_value", fair_value)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be numeric")
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{name} must be finite and non-negative")
    if fair_value <= 0:
        raise ValueError("fair_value must be greater than zero")
    return (fair_value - current_price) / fair_value


def bfi_gate_status(gates):
    """Return QUALIFIED only when every mandatory BFI gate explicitly passes."""
    if not isinstance(gates, dict):
        return "BLOCKED"
    if any(gates.get(gate) != "PASS" for gate in BFI_REQUIRED_GATES):
        return "BLOCKED"
    return "QUALIFIED"


def esi_probability_permitted(calibration_validated=False):
    """ESI qualitative confidence is not a numeric probability by default."""
    return calibration_validated is True


def flow_attribution_status(negotiated_volume, counterparty_verified=False,
                            ownership_change_verified=False):
    """Avoid treating negotiated volume alone as accumulation or ownership change."""
    if isinstance(negotiated_volume, bool) or not isinstance(negotiated_volume, (int, float)):
        raise ValueError("negotiated_volume must be numeric")
    if not math.isfinite(negotiated_volume) or negotiated_volume < 0:
        raise ValueError("negotiated_volume must be finite and non-negative")
    if negotiated_volume == 0:
        return "NO_NEGOTIATED_ACTIVITY"
    if counterparty_verified and ownership_change_verified:
        return "ATTRIBUTION_SUPPORTED"
    return "NEGOTIATED_ACTIVITY_UNATTRIBUTED"


def feature_available_at_decision(feature_available_at, decision_at):
    """A feature is usable only if it was public/available by decision time."""
    try:
        available = datetime.fromisoformat(feature_available_at.replace("Z", "+00:00"))
        decision = datetime.fromisoformat(decision_at.replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError) as exc:
        raise ValueError("timestamps must be ISO-8601 strings") from exc
    if available.tzinfo is None or decision.tzinfo is None:
        raise ValueError("timestamps must include timezone offsets")
    return available <= decision


def chronological_split_valid(train_end, validation_start, validation_end, test_start):
    """Require strictly ordered, non-overlapping train/validation/test periods."""
    try:
        dates = [datetime.fromisoformat(value) for value in
                 (train_end, validation_start, validation_end, test_start)]
    except (TypeError, ValueError) as exc:
        raise ValueError("split boundaries must be ISO-8601 dates/timestamps") from exc
    return dates[0] < dates[1] <= dates[2] < dates[3]


def price_basis_consistent(price_bases):
    """Return true only when all supplied price series use one explicit basis."""
    allowed = {"RAW", "ADJUSTED", "TOTAL_RETURN"}
    if not price_bases or any(value not in allowed for value in price_bases):
        return False
    return len(set(price_bases)) == 1
