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


def _parse_aware_timestamp(value, name):
    """Parse an ISO-8601 timestamp and require an explicit UTC offset."""
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{name} must include a timezone offset")
    return parsed


def feature_available_at_decision(feature_available_at, decision_at):
    """A feature is usable only if it was public/available by decision time."""
    available = _parse_aware_timestamp(feature_available_at, "feature_available_at")
    decision = _parse_aware_timestamp(decision_at, "decision_at")
    return available <= decision


def label_available_at_fit(label_end_at, model_fit_at):
    """A training label is usable only after its full outcome window has ended.

    Both timestamps must be timezone-aware ISO-8601 values. Equality is allowed:
    the label is fully resolved at the model-fit instant. This is a guard only;
    callers must still purge overlapping label intervals across data splits.
    """
    label_end = _parse_aware_timestamp(label_end_at, "label_end_at")
    fit_at = _parse_aware_timestamp(model_fit_at, "model_fit_at")
    return label_end <= fit_at


def chronological_split_valid(train_end, validation_start, validation_end, test_start):
    """Require strictly ordered, non-overlapping train/validation/test periods."""
    try:
        dates = [datetime.fromisoformat(value) for value in
                 (train_end, validation_start, validation_end, test_start)]
    except (TypeError, ValueError) as exc:
        raise ValueError("split boundaries must be ISO-8601 dates/timestamps") from exc
    if any(value.tzinfo is None for value in dates) and any(value.tzinfo is not None for value in dates):
        raise ValueError("split boundaries must use a consistent timezone convention")
    return dates[0] < dates[1] <= dates[2] < dates[3]


def price_basis_consistent(price_bases):
    """Return true only when all supplied price series use one explicit basis."""
    allowed = {"RAW", "ADJUSTED", "TOTAL_RETURN"}
    if not price_bases or any(value not in allowed for value in price_bases):
        return False
    return len(set(price_bases)) == 1


def generate_walk_forward_splits(observation_dates, initial_train_size,
                                  validation_size, test_size, embargo=0,
                                  step_size=None, expanding=True):
    """Generate non-overlapping chronological walk-forward index windows.

    Dates must be unique, ascending ISO calendar dates, one per observation.
    Index ranges are half-open [start, end). Embargo observations are excluded
    between train/validation and validation/test. No random shuffling occurs.
    """
    from datetime import date

    if not isinstance(observation_dates, list):
        raise ValueError("observation_dates must be a list")
    parsed = []
    for value in observation_dates:
        if not isinstance(value, str):
            raise ValueError("each observation date must be an ISO calendar date")
        try:
            parsed.append(date.fromisoformat(value))
        except ValueError as exc:
            raise ValueError("each observation date must be an ISO calendar date") from exc
    if parsed != sorted(parsed) or len(parsed) != len(set(parsed)):
        raise ValueError("observation_dates must be unique and strictly ascending")

    def positive_int(value, name):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{name} must be a positive integer")
        return value

    initial_train_size = positive_int(initial_train_size, "initial_train_size")
    validation_size = positive_int(validation_size, "validation_size")
    test_size = positive_int(test_size, "test_size")
    if isinstance(embargo, bool) or not isinstance(embargo, int) or embargo < 0:
        raise ValueError("embargo must be a non-negative integer")
    minimum_step = validation_size + test_size + 2 * embargo
    if step_size is None:
        step_size = minimum_step
    else:
        step_size = positive_int(step_size, "step_size")
        if step_size < minimum_step:
            raise ValueError("step_size would create overlapping validation/test windows")
    if not isinstance(expanding, bool):
        raise ValueError("expanding must be boolean")

    folds = []
    train_end = initial_train_size
    fold_number = 1
    while True:
        validation_start = train_end + embargo
        validation_end = validation_start + validation_size
        test_start = validation_end + embargo
        test_end = test_start + test_size
        if test_end > len(parsed):
            break
        train_start = 0 if expanding else train_end - initial_train_size
        folds.append({
            "fold": fold_number,
            "train": {"start_index": train_start, "end_index": train_end,
                      "start_date": parsed[train_start].isoformat(),
                      "end_date": parsed[train_end - 1].isoformat()},
            "validation": {"start_index": validation_start, "end_index": validation_end,
                           "start_date": parsed[validation_start].isoformat(),
                           "end_date": parsed[validation_end - 1].isoformat()},
            "test": {"start_index": test_start, "end_index": test_end,
                     "start_date": parsed[test_start].isoformat(),
                     "end_date": parsed[test_end - 1].isoformat()},
            "embargo_observations": embargo,
            "mode": "EXPANDING" if expanding else "ROLLING",
        })
        train_end += step_size
        fold_number += 1
    return folds


def purge_overlapping_label_horizons(label_end_times, evaluation_start):
    """Return retained and purged indices before an evaluation boundary.

    A training row is retained only when its complete label/outcome horizon
    ends strictly before evaluation_start. Equality is purged to avoid
    boundary-touching leakage. Timestamps must be ISO-8601 with UTC offsets.
    The function preserves input order and does not mutate the supplied list.
    """
    boundary = _parse_aware_timestamp(evaluation_start, "evaluation_start")
    if not isinstance(label_end_times, list):
        raise ValueError("label_end_times must be a list")
    retained = []
    purged = []
    for index, value in enumerate(label_end_times):
        label_end = _parse_aware_timestamp(value, f"label_end_times[{index}]")
        if label_end < boundary:
            retained.append(index)
        else:
            purged.append(index)
    return {"retained_indices": retained, "purged_indices": purged}
