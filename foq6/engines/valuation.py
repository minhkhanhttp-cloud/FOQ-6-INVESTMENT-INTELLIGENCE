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


def forward_pe_value(forward_eps, forward_pe):
    """Calculate value/share = positive forward EPS × positive forward P/E."""
    eps = _finite_number(forward_eps, "forward_eps")
    multiple = _finite_number(forward_pe, "forward_pe")
    if eps <= 0:
        raise ValueError("forward_eps must be positive")
    if multiple <= 0:
        raise ValueError("forward_pe must be positive")
    return eps * multiple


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
    multiple = (roe - growth) / (coe - growth)
    if not math.isfinite(multiple) or multiple <= 0:
        raise ValueError("justified P/B must be positive; economic result unavailable")
    return {"justified_pb": multiple, "value_per_share": book * multiple,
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
    return (value - price) / value


def buy_zone_ceiling(fair_value, required_mos):
    """Calculate fair-value ceiling at a supplied MoS hurdle, not an entry signal."""
    value = _finite_number(fair_value, "fair_value")
    mos = _finite_number(required_mos, "required_mos")
    if value <= 0:
        raise ValueError("fair_value must be positive")
    if not 0 <= mos < 1:
        raise ValueError("required_mos must be in [0, 1)")
    return value * (1 - mos)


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
    if abs(sum(probs.values()) - 1.0) > tol:
        raise ValueError("Bear/Base/Bull probabilities must sum to 1.0")
    weighted = sum(values[key] * probs[key] for key in SCENARIO_KEYS)
    return {"weighted_value_per_share": weighted,
            "scenario_values": values, "probabilities": probs,
            "probability_sum": sum(probs.values()),
            "probability_status": "SUBJECTIVE_UNCALIBRATED",
            "calibration_source": None,
            "interpretation": "ARITHMETIC_ONLY_NOT_A_FORECAST_OR_TRADE_SIGNAL"}
