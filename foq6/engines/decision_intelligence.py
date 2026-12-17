"""Provider-neutral event, early-signal and bottom-fishing research helpers.

All outputs are descriptive research states, never orders or calibrated probabilities.
Inputs must already be validated and point-in-time aligned by the caller.
"""
from datetime import date
import math


def _number(value, name, *, positive=False, nonnegative=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be finite numeric")
    if positive and value <= 0:
        raise ValueError(f"{name} must be positive")
    if nonnegative and value < 0:
        raise ValueError(f"{name} must be non-negative")
    return float(value)


def _iso_date(value, name):
    if not isinstance(value, str):
        raise ValueError(f"{name} must be an ISO date")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{name} must be an ISO date") from exc


def classify_breakout_retest(bars, resistance, tolerance=0.01,
                             volume_ratio_min=1.2, max_retest_sessions=5):
    """Classify a close-confirmed breakout and subsequent retest/reclaim/loss.

    bars are ordered completed exchange sessions with date/high/low/close/
    matched_volume. No gap filling or negotiated-volume substitution occurs.
    """
    resistance = _number(resistance, "resistance", positive=True)
    tolerance = _number(tolerance, "tolerance", nonnegative=True)
    volume_ratio_min = _number(volume_ratio_min, "volume_ratio_min", positive=True)
    if not isinstance(bars, list) or len(bars) < 3:
        return {"status": "UNAVAILABLE", "state": "UNKNOWN",
                "quality_flags": ["INSUFFICIENT_HISTORY"]}
    if isinstance(max_retest_sessions, bool) or not isinstance(max_retest_sessions, int) or max_retest_sessions < 1:
        raise ValueError("max_retest_sessions must be a positive integer")
    dates, normalized = [], []
    for bar in bars:
        if not isinstance(bar, dict):
            raise ValueError("each bar must be a mapping")
        d = _iso_date(bar.get("date"), "date")
        high = _number(bar.get("high"), "high", nonnegative=True)
        low = _number(bar.get("low"), "low", nonnegative=True)
        close = _number(bar.get("close"), "close", nonnegative=True)
        volume = _number(bar.get("matched_volume"), "matched_volume", nonnegative=True)
        if not low <= close <= high:
            raise ValueError("bar close must lie within low/high")
        dates.append(d)
        normalized.append((high, low, close, volume))
    if dates != sorted(dates) or len(set(dates)) != len(dates):
        raise ValueError("bars must have unique ascending dates")
    # Caller certifies consecutive exchange sessions; this function cannot infer holidays.
    breakout_idx = None
    for i in range(1, len(normalized)):
        prior_close = normalized[i-1][2]
        prior_vols = [row[3] for row in normalized[max(0, i-20):i]]
        baseline = sum(prior_vols) / len(prior_vols) if prior_vols else 0
        close, volume = normalized[i][2], normalized[i][3]
        if prior_close <= resistance and close > resistance * (1 + tolerance):
            if baseline > 0 and volume / baseline >= volume_ratio_min:
                breakout_idx = i
    if breakout_idx is None:
        return {"status": "AVAILABLE", "state": "NO_CONFIRMED_BREAKOUT",
                "resistance": resistance, "breakout_date": None,
                "retest_date": None, "volume_ratio": None,
                "quality_flags": ["NO_CLOSE_AND_MATCHED_VOLUME_CONFIRMED_BREAKOUT"]}
    breakout_close, breakout_volume = normalized[breakout_idx][2], normalized[breakout_idx][3]
    prior_vols = [row[3] for row in normalized[max(0, breakout_idx-20):breakout_idx]]
    baseline = sum(prior_vols) / len(prior_vols)
    volume_ratio = breakout_volume / baseline if baseline else None
    later = normalized[breakout_idx+1:]
    if not later:
        state = "BREAKOUT_AWAITING_RETEST"
        retest_date = None
    else:
        retest_idx = next((j for j, row in enumerate(later, start=breakout_idx+1)
                           if row[1] <= resistance * (1 + tolerance)), None)
        if retest_idx is None:
            state, retest_date = "BREAKOUT_HOLDING_NO_RETEST", None
        else:
            age = len(normalized) - 1 - retest_idx
            low, close = normalized[retest_idx][1], normalized[retest_idx][2]
            if close < resistance * (1 - tolerance):
                state = "BREAKOUT_FAILED_LOST_LEVEL"
            elif age > max_retest_sessions:
                state = "RETEST_STALE"
            elif close >= resistance and low <= resistance * (1 + tolerance):
                state = "RETEST_RECLAIMED"
            else:
                state = "RETEST_IN_PROGRESS"
            retest_date = dates[retest_idx].isoformat()
    return {"status": "AVAILABLE", "state": state,
            "resistance": resistance, "breakout_date": dates[breakout_idx].isoformat(),
            "breakout_close": breakout_close, "retest_date": retest_date,
            "breakout_volume_ratio": volume_ratio,
            "interpretation": "DESCRIPTIVE_NOT_A_TRADE_SIGNAL",
            "quality_flags": ["SESSION_CONTINUITY_AND_CALENDAR_VALIDATION_CALLER_RESPONSIBILITY"]}


def calculate_event_reaction(event_date, security_bars, benchmark_bars,
                             window_sessions=5, event_windows=(1, 3, 5)):
    """Measure aligned event-session and +N-session security/benchmark returns.

    Event session 0 is the first common completed exchange session on/after
    event_date. This is a non-causal event-window association, not attribution.
    """
    event = _iso_date(event_date, "event_date")
    if isinstance(window_sessions, bool) or not isinstance(window_sessions, int) or window_sessions < 1:
        raise ValueError("window_sessions must be a positive integer")
    if (not isinstance(event_windows, (tuple, list)) or not event_windows
            or any(isinstance(x, bool) or not isinstance(x, int) or x < 1 for x in event_windows)
            or len(set(event_windows)) != len(event_windows)):
        raise ValueError("event_windows must contain unique positive integers")
    if not isinstance(security_bars, list) or not isinstance(benchmark_bars, list):
        raise ValueError("bars must be lists")
    def index(rows, name):
        result = {}
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError(f"{name} rows must be mappings")
            d = _iso_date(row.get("date"), f"{name}.date")
            close = _number(row.get("close"), f"{name}.close", positive=True)
            if d in result:
                raise ValueError(f"duplicate {name} date")
            result[d] = close
        return result
    sec, bench = index(security_bars, "security"), index(benchmark_bars, "benchmark")
    common = sorted(d for d in sec.keys() & bench.keys() if d >= event)
    if len(common) < window_sessions + 1:
        return {"status": "UNAVAILABLE", "reason": "INSUFFICIENT_ALIGNED_EVENT_WINDOW",
                "event_date": event.isoformat(), "event_session_0": None,
                "window_sessions": window_sessions, "window_results": {},
                "quality_flags": []}
    start = common[0]
    window_results = {}
    for horizon in sorted(event_windows):
        if len(common) <= horizon:
            window_results[f"+{horizon}"] = {"status": "UNAVAILABLE",
                                               "reason": "INSUFFICIENT_ALIGNED_EVENT_WINDOW"}
            continue
        end = common[horizon]
        security_return = sec[end] / sec[start] - 1
        benchmark_return = bench[end] / bench[start] - 1
        window_results[f"+{horizon}"] = {
            "status": "AVAILABLE", "window_end": end.isoformat(),
            "security_return": security_return, "benchmark_return": benchmark_return,
            "excess_return": security_return - benchmark_return,
        }
    primary_end = common[window_sessions]
    sec_return = sec[primary_end] / sec[start] - 1
    bench_return = bench[primary_end] / bench[start] - 1
    return {"status": "AVAILABLE", "event_date": event.isoformat(),
            "event_session_0": start.isoformat(),
            "window_start": start.isoformat(), "window_end": primary_end.isoformat(),
            "window_sessions": window_sessions, "security_return": sec_return,
            "benchmark_return": bench_return, "excess_return": sec_return-bench_return,
            "event_window_results": window_results,
            "attribution": "NON_CAUSAL_EVENT_WINDOW_ASSOCIATION",
            "confounders_review_required": True,
            "quality_flags": ["OTHER_NEWS_MARKET_SECTOR_AND_LIQUIDITY_CONFOUNDERS_NOT_MODELED",
                              "EVENT_SESSION_0_IS_FIRST_COMMON_COMPLETED_SESSION_ON_OR_AFTER_EVENT_DATE"]}


def evaluate_esi(evidence):
    """Create a qualitative ESI state from explicit, traceable evidence groups."""
    if not isinstance(evidence, dict):
        raise ValueError("evidence must be a mapping")
    required = ("price_structure", "relative_strength", "selling_pressure",
                "flow_quality", "fundamental_integrity")
    normalized, ids = {}, []
    for key in required:
        item = evidence.get(key)
        if not isinstance(item, dict) or item.get("state") not in ("IMPROVING", "NEUTRAL", "DETERIORATING", "UNKNOWN"):
            normalized[key] = "UNKNOWN"
            continue
        normalized[key] = item["state"]
        refs = item.get("evidence_ids", [])
        if not isinstance(refs, list) or any(not isinstance(x, str) or not x for x in refs):
            raise ValueError(f"{key}.evidence_ids must be non-empty strings")
        if normalized[key] != "UNKNOWN" and not refs:
            raise ValueError(f"{key} requires at least one evidence ID unless state is UNKNOWN")
        ids.extend(refs)
    if len(ids) != len(set(ids)):
        return {"status": "BLOCKED", "state": "UNKNOWN",
                "quality_flags": ["DUPLICATE_EVIDENCE_ID_ACROSS_GROUPS"]}
    if normalized["fundamental_integrity"] == "DETERIORATING":
        state = "INVALIDATED"
    elif normalized["fundamental_integrity"] == "UNKNOWN" or "UNKNOWN" in normalized.values():
        state = "INSUFFICIENT_EVIDENCE"
    elif normalized["price_structure"] == "DETERIORATING" and normalized["selling_pressure"] == "DETERIORATING":
        state = "NEGATIVE_EARLY_WARNING"
    elif (normalized["price_structure"] == "IMPROVING"
          and normalized["relative_strength"] == "IMPROVING"
          and normalized["selling_pressure"] == "IMPROVING"):
        state = "EARLY_SIGNAL_EMERGING"
        if normalized["flow_quality"] == "IMPROVING":
            state = "EARLY_SIGNAL_WITH_FLOW_SUPPORT"
    elif sum(value == "IMPROVING" for value in normalized.values()) >= 2:
        state = "WATCH_FOR_CONFIRMATION"
    else:
        state = "NO_CONVERGENT_EARLY_SIGNAL"
    return {"status": "PASS" if state not in ("INSUFFICIENT_EVIDENCE",) else "UNKNOWN",
            "state": state, "evidence_states": normalized,
            "evidence_lineage": ids, "numeric_probability": None,
            "interpretation": "QUALITATIVE_HYPOTHESIS_NOT_BUY_AUTHORIZATION",
            "quality_flags": []}


def evaluate_bfi_gates(gates):
    """Evaluate BFI Gates A-E plus the separate mandatory PM-09 QA guard.

    IMPROVING is permitted only for Gate B and means evidence is improving
    but not yet sufficient for qualification, matching SETUP_DEVELOPING.
    """
    required = ("business_integrity", "selling_pressure_weakening",
                "valuation_mos", "risk_reward", "capital_plan", "qa_clear")
    if not isinstance(gates, dict):
        raise ValueError("gates must be a mapping")
    normalized = {key: gates.get(key, "UNKNOWN") for key in required}
    for key, value in normalized.items():
        allowed = {"PASS", "FAIL", "UNKNOWN", "BLOCKED"}
        if key == "selling_pressure_weakening":
            allowed.add("IMPROVING")
        if value not in allowed:
            raise ValueError(f"invalid state for {key}: {value}")
    values = list(normalized.values())
    if "FAIL" in values:
        state = "REJECTED"
    elif "BLOCKED" in values:
        state = "BLOCKED"
    elif all(value == "PASS" for value in values):
        state = "QUALIFIED_SETUP"
    elif (normalized["business_integrity"] == "PASS"
          and normalized["valuation_mos"] == "PASS"
          and normalized["risk_reward"] == "PASS"
          and normalized["capital_plan"] == "PASS"
          and normalized["qa_clear"] == "PASS"
          and normalized["selling_pressure_weakening"] == "IMPROVING"):
        state = "SETUP_DEVELOPING"
    elif normalized["selling_pressure_weakening"] == "UNKNOWN":
        state = "WATCHLIST_INSUFFICIENT_CONFIRMATION"
    else:
        state = "INSUFFICIENT_EVIDENCE"
    return {"status": "PASS" if state in ("QUALIFIED_SETUP", "SETUP_DEVELOPING",
                                            "WATCHLIST_INSUFFICIENT_CONFIRMATION") else state,
            "state": state, "gates": normalized,
            "trade_authorization": False,
            "portfolio_sizing_owner": "PM-07",
            "quality_flags": [] if state == "QUALIFIED_SETUP" else ["MANDATORY_GATE_NOT_PASSED"]}


def integrate_research_state(cie_state, si_event_reaction, esi_result, bfi_result):
    """Cross-module handoff with conservative status propagation."""
    if not all(isinstance(x, dict) for x in (cie_state, si_event_reaction, esi_result, bfi_result)):
        raise ValueError("all module outputs must be mappings")
    bfi = bfi_result.get("state", "UNKNOWN")
    esi = esi_result.get("state", "UNKNOWN")
    cie = cie_state.get("state", "UNKNOWN")
    si = si_event_reaction.get("status", "UNKNOWN")
    if bfi == "QUALIFIED_SETUP":
        overall = "RESEARCH_ELIGIBLE_PENDING_PM07"
    elif bfi in ("REJECTED", "BLOCKED"):
        overall = "NOT_ELIGIBLE"
    elif esi in ("EARLY_SIGNAL_EMERGING", "EARLY_SIGNAL_WITH_FLOW_SUPPORT") or cie in ("RETEST_RECLAIMED", "BREAKOUT_HOLDING_NO_RETEST"):
        overall = "WATCHLIST"
    else:
        overall = "INSUFFICIENT_OR_NO_CONVERGENT_EVIDENCE"
    return {"status": "PASS" if overall in ("RESEARCH_ELIGIBLE_PENDING_PM07", "WATCHLIST", "NOT_ELIGIBLE") else "UNKNOWN",
            "research_state": overall, "cie_state": cie, "si_event_status": si,
            "esi_state": esi, "bfi_state": bfi,
            "decision_authority": "PM-07_AND_USER_CONSTRAINTS",
            "trade_authorization": False,
            "quality_flags": ["EVENT_REACTION_IS_NON_CAUSAL", "MODULE_OUTPUTS_MUST_BE_POINT_IN_TIME_ALIGNED"]}
