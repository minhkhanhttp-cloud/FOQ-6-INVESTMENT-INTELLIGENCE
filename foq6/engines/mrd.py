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
        "status": "PASS" if reconciled else "CONFLICTED",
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


def calculate_ex_vingroup_return(constituents, methodology_type, return_basis):
    """Calculate one Ex-Vingroup analytical daily return.

    Each row must represent a point-in-time VN-Index constituent and contain:
    ticker, prior_weight (effective at the previous close), is_vingroup
    (effective for this session), and return (previous close to current close).

    Missing non-Vingroup returns are never zero-filled. The calculation is
    all-or-nothing for the daily return; coverage is still reported when all
    prior weights and group classifications are known. This is a descriptive
    analytical reference, not an official or investable index.
    """
    allowed_methods = {"OFFICIAL_WEIGHT_RECONSTRUCTION", "FREE_FLOAT_PROXY"}
    if not isinstance(methodology_type, str) or methodology_type not in allowed_methods:
        raise ValueError("methodology_type must be an approved explicit method")
    if not isinstance(return_basis, str) or return_basis not in {"PRICE_RETURN", "TOTAL_RETURN"}:
        raise ValueError("return_basis must be PRICE_RETURN or TOTAL_RETURN")
    if not isinstance(constituents, list) or not constituents:
        return {
            "status": "UNAVAILABLE", "daily_return": None,
            "methodology_type": methodology_type, "return_basis": return_basis,
            "coverage_ratio": None, "remaining_non_vingroup_weight": None,
            "excluded_vingroup_weight": None, "quality_flags": ["NO_CONSTITUENTS"],
            "series_label": "EX_VINGROUP_ANALYTICAL_REFERENCE_NOT_OFFICIAL_INDEX",
        }

    seen = set()
    normalized = []
    for index, row in enumerate(constituents):
        if not isinstance(row, dict):
            raise ValueError(f"constituent row {index} must be a mapping")
        ticker = row.get("ticker")
        if not isinstance(ticker, str) or not ticker.strip():
            raise ValueError(f"constituent row {index} requires ticker")
        if ticker in seen:
            raise ValueError(f"duplicate ticker: {ticker}")
        seen.add(ticker)

        weight = row.get("prior_weight")
        if (isinstance(weight, bool) or not isinstance(weight, (int, float))
                or not math.isfinite(weight) or weight < 0):
            raise ValueError(f"prior_weight must be finite and non-negative for {ticker}")
        group_flag = row.get("is_vingroup")
        if not isinstance(group_flag, bool):
            raise ValueError(f"is_vingroup must be an effective-dated boolean for {ticker}")

        security_return = row.get("return")
        if security_return is not None and (
            isinstance(security_return, bool)
            or not isinstance(security_return, (int, float))
            or not math.isfinite(security_return)
        ):
            raise ValueError(f"return must be finite numeric or null for {ticker}")
        normalized.append((ticker, float(weight), group_flag,
                           None if security_return is None else float(security_return)))

    total_weight = sum(row[1] for row in normalized)
    if total_weight <= 0:
        return {
            "status": "UNAVAILABLE", "daily_return": None,
            "methodology_type": methodology_type, "return_basis": return_basis,
            "coverage_ratio": None, "remaining_non_vingroup_weight": 0.0,
            "excluded_vingroup_weight": 0.0, "quality_flags": ["ZERO_TOTAL_WEIGHT"],
            "series_label": "EX_VINGROUP_ANALYTICAL_REFERENCE_NOT_OFFICIAL_INDEX",
        }

    excluded_weight = sum(weight for _, weight, is_group, _ in normalized if is_group)
    remaining_weight = sum(weight for _, weight, is_group, _ in normalized if not is_group)
    known_return_weight = sum(
        weight for _, weight, is_group, security_return in normalized
        if not is_group and security_return is not None
    )
    coverage = known_return_weight / remaining_weight if remaining_weight > 0 else None

    flags = []
    if remaining_weight <= 0:
        flags.append("ZERO_REMAINING_NON_VINGROUP_WEIGHT")
        status = "UNAVAILABLE"
        daily_return = None
    elif known_return_weight < remaining_weight:
        flags.append("MISSING_NON_VINGROUP_RETURN")
        status = "UNAVAILABLE"
        daily_return = None
    else:
        weighted_return = sum(
            weight * security_return for _, weight, is_group, security_return in normalized
            if not is_group and security_return is not None
        )
        daily_return = weighted_return / remaining_weight
        status = "PASS"

    return {
        "status": status,
        "daily_return": daily_return,
        "methodology_type": methodology_type,
        "return_basis": return_basis,
        "remaining_non_vingroup_weight": remaining_weight,
        "excluded_vingroup_weight": excluded_weight,
        "excluded_vingroup_weight_share": excluded_weight / total_weight,
        "coverage_ratio": coverage,
        "quality_flags": flags,
        "series_label": "EX_VINGROUP_ANALYTICAL_REFERENCE_NOT_OFFICIAL_INDEX",
        "constituent_count": len(normalized),
        "non_vingroup_count": sum(1 for _, _, is_group, _ in normalized if not is_group),
    }
