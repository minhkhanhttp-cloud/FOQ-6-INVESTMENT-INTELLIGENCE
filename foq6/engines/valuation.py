"""Provider-neutral deterministic PM-02 valuation arithmetic.

Caller-supplied assumptions only. No forecasting, provider access, persistence,
portfolio sizing, investment recommendation or trade authorization.
"""
import math

SCENARIO_KEYS = ("bear", "base", "bull")
DEFAULT_PROBABILITY_TOLERANCE = 1e-6


def _finite_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric")
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    return float(value)


def _finite_result(value, name):
    """Reject arithmetic overflow/NaN even when every input was finite."""
    if not math.isfinite(value):
        raise ValueError(f"{name} is not finite; arithmetic result unavailable")
    return value


def forward_pe_value(forward_eps, forward_pe):
    """Calculate value/share = positive forward EPS × positive forward P/E."""
    eps = _finite_number(forward_eps, "forward_eps")
    multiple = _finite_number(forward_pe, "forward_pe")
    if eps <= 0:
        raise ValueError("forward_eps must be positive")
    if multiple <= 0:
        raise ValueError("forward_pe must be positive")
    return _finite_result(eps * multiple, "forward P/E value")


def justified_pb_value(bvps, sustainable_roe, cost_of_equity, terminal_growth):
    """Stable-state justified P/B; assumptions are supplied, never estimated here."""
    book = _finite_number(bvps, "bvps")
    roe = _finite_number(sustainable_roe, "sustainable_roe")
    coe = _finite_number(cost_of_equity, "cost_of_equity")
    growth = _finite_number(terminal_growth, "terminal_growth")
    if book <= 0:
        raise ValueError("bvps must be positive")
    if coe <= growth:
        raise ValueError("cost_of_equity must be greater than terminal_growth")
    numerator = _finite_result(roe - growth, "justified P/B numerator")
    denominator = _finite_result(coe - growth, "justified P/B denominator")
    if denominator <= 0:
        raise ValueError("cost_of_equity minus terminal_growth must be positive")
    multiple = _finite_result(numerator / denominator, "justified P/B")
    if multiple <= 0:
        raise ValueError("justified P/B must be positive; economic result unavailable")
    per_share = _finite_result(book * multiple, "justified P/B value per share")
    return {"justified_pb": multiple, "value_per_share": per_share,
            "method": "STABLE_STATE_JUSTIFIED_PB",
            "assumptions_status": "CALLER_SUPPLIED_NOT_ESTIMATED"}


def margin_of_safety(current_price, fair_value):
    """Canonical MoS = (fair value - current price) / fair value."""
    price = _finite_number(current_price, "current_price")
    value = _finite_number(fair_value, "fair_value")
    if price < 0:
        raise ValueError("current_price must be non-negative")
    if value <= 0:
        raise ValueError("fair_value must be positive")
    difference = _finite_result(value - price, "margin-of-safety numerator")
    return _finite_result(difference / value, "margin of safety")


def buy_zone_ceiling(fair_value, required_mos):
    """Calculate fair-value ceiling at a supplied MoS hurdle, not an entry signal."""
    value = _finite_number(fair_value, "fair_value")
    mos = _finite_number(required_mos, "required_mos")
    if value <= 0:
        raise ValueError("fair_value must be positive")
    if not 0 <= mos < 1:
        raise ValueError("required_mos must be in [0, 1)")
    return _finite_result(value * (1 - mos), "buy-zone ceiling")


def weighted_scenario_value(scenario_values, probabilities, tolerance=DEFAULT_PROBABILITY_TOLERANCE):
    """Return weighted per-share value with explicit subjective/un-calibrated label."""
    if not isinstance(scenario_values, dict) or set(scenario_values) != set(SCENARIO_KEYS):
        raise ValueError("scenario_values must contain exactly bear, base and bull")
    if not isinstance(probabilities, dict) or set(probabilities) != set(SCENARIO_KEYS):
        raise ValueError("probabilities must contain exactly bear, base and bull")
    tol = _finite_number(tolerance, "tolerance")
    if tol < 0:
        raise ValueError("tolerance must be non-negative")
    values = {key: _finite_number(scenario_values[key], f"{key}_value")
              for key in SCENARIO_KEYS}
    probs = {key: _finite_number(probabilities[key], f"{key}_probability")
             for key in SCENARIO_KEYS}
    if any(value < 0 for value in values.values()):
        raise ValueError("scenario values must be non-negative")
    if any(not 0 <= value <= 1 for value in probs.values()):
        raise ValueError("scenario probabilities must be in [0, 1]")
    probability_sum = _finite_result(sum(probs.values()), "probability sum")
    if abs(probability_sum - 1.0) > tol:
        raise ValueError("Bear/Base/Bull probabilities must sum to 1.0")
    weighted_components = [
        _finite_result(values[key] * probs[key], f"{key} weighted value")
        for key in SCENARIO_KEYS
    ]
    weighted = _finite_result(sum(weighted_components), "weighted scenario value")
    return {"weighted_value_per_share": weighted,
            "scenario_values": values, "probabilities": probs,
            "probability_sum": probability_sum,
            "probability_status": "SUBJECTIVE_UNCALIBRATED",
            "calibration_source": None,
            "interpretation": "ARITHMETIC_ONLY_NOT_A_FORECAST_OR_TRADE_SIGNAL"}
