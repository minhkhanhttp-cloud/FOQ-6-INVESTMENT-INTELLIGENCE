"""Macro Risk Dashboard deterministic calculations."""
import math


def _nonnegative(name, value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} must be finite and non-negative")
    return float(value)


def calculate_omo_impulse(gross_injection, gross_withdrawal, maturity,
                          early_repayment, opening_outstanding,
                          reported_closing_outstanding, tolerance=0.01):
    """Calculate settled OMO daily impulse and separately reconcile stock.

    The approved stock reconciliation does not subtract gross withdrawal a
    second time; instrument-specific accounting must be handled upstream.
    An unreconciled stock is a critical conflict: retain the diagnostic values,
    suppress the usable net impulse, and report execution status BLOCKED.
    """
    values = {
        "gross_injection": gross_injection, "gross_withdrawal": gross_withdrawal,
        "maturity": maturity, "early_repayment": early_repayment,
        "opening_outstanding": opening_outstanding,
        "reported_closing_outstanding": reported_closing_outstanding,
    }
    checked = {key: _nonnegative(key, value) for key, value in values.items()}
    if isinstance(tolerance, bool) or not isinstance(tolerance, (int, float)) or not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError("tolerance must be finite and non-negative")
    impulse = (checked["gross_injection"] - checked["gross_withdrawal"]
               - checked["maturity"] - checked["early_repayment"])
    calculated = (checked["opening_outstanding"] + checked["gross_injection"]
                  - checked["maturity"] - checked["early_repayment"])
    residual = checked["reported_closing_outstanding"] - calculated
    reconciled = abs(residual) <= tolerance
    return {
        "gross_injection": checked["gross_injection"],
        "gross_withdrawal": checked["gross_withdrawal"],
        "maturity": checked["maturity"],
        "early_repayment": checked["early_repayment"],
        "net_impulse": impulse if reconciled else None,
        "calculated_net_impulse": impulse,
        "opening_outstanding": checked["opening_outstanding"],
        "calculated_closing_outstanding": calculated,
        "reported_closing_outstanding": checked["reported_closing_outstanding"],
        "reconciliation_residual": residual,
        "reconciliation_status": "RECONCILED" if reconciled else "CONFLICTED",
        "status": "PASS" if reconciled else "BLOCKED",
        "quality_flags": [] if reconciled else ["OMO_STOCK_RECONCILIATION_RESIDUAL"],
    }


def calculate_market_breadth(constituents):
    """Count advances/declines/unchanged from validated point-in-time rows."""
    if not isinstance(constituents, list):
        raise ValueError("constituents must be a list")
    counts = {"advancing": 0, "declining": 0, "unchanged": 0}
    sectors, defects, seen = {}, [], set()
    for index, row in enumerate(constituents):
        if not isinstance(row, dict):
            defects.append(f"row_{index}_not_mapping")
            continue
        ticker = row.get("ticker")
        if not isinstance(ticker, str) or not ticker:
            defects.append(f"row_{index}_missing_ticker")
            continue
        if ticker in seen:
            defects.append(f"duplicate_ticker:{ticker}")
            continue
        seen.add(ticker)
        close, previous, sector = row.get("close"), row.get("previous_close"), row.get("sector")
        if (isinstance(close, bool) or not isinstance(close, (int, float))
                or isinstance(previous, bool) or not isinstance(previous, (int, float))
                or not math.isfinite(close) or not math.isfinite(previous)
                or close < 0 or previous <= 0):
            defects.append(f"invalid_price:{ticker}")
            continue
        if not isinstance(sector, str) or not sector:
            defects.append(f"missing_sector:{ticker}")
            sector = "UNKNOWN"
        key = "advancing" if close > previous else "declining" if close < previous else "unchanged"
        counts[key] += 1
        bucket = sectors.setdefault(sector, {"advancing": 0, "declining": 0,
                                              "unchanged": 0, "eligible_count": 0})
        bucket[key] += 1
        bucket["eligible_count"] += 1
    eligible, total = sum(counts.values()), len(constituents)
    return {
        **counts, "eligible_count": eligible, "input_count": total,
        "coverage_ratio": eligible / total if total else None,
        "sector_breadth": sectors,
        "status": "PASS" if eligible == total and total > 0 and not defects else "PASS_WITH_WARNING" if eligible else "UNKNOWN",
        "quality_flags": defects,
    }
