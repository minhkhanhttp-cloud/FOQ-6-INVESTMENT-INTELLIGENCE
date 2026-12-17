"""Chart Intelligence Engine deterministic indicators.

Canonical A/D, CMF20 and OBV use matched on-exchange volume. Exact Volume
Profile requires trade-level price/volume records; D1 candle allocation is
not represented as exact traded-at-price data.
"""
import math
from datetime import date


def _finite(value):
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value)


def _valid_bar(bar):
    if not isinstance(bar, dict):
        return False
    values = [bar.get(key) for key in ("open", "high", "low", "close", "matched_volume")]
    if not all(_finite(value) for value in values):
        return False
    opening, high, low, close, volume = values
    return low >= 0 and high >= low and low <= close <= high and low <= opening <= high and volume >= 0


def calculate_sma(bars, period):
    """SMA over the last N consecutive supplied exchange sessions."""
    if isinstance(period, bool) or not isinstance(period, int) or period <= 0:
        raise ValueError("period must be a positive integer")
    if not isinstance(bars, list):
        raise ValueError("bars must be a list")
    if len(bars) < period:
        return {"value": None, "status": "UNAVAILABLE", "reason": "INSUFFICIENT_HISTORY"}
    window = bars[-period:]
    if not all(_valid_bar(bar) for bar in window):
        return {"value": None, "status": "UNAVAILABLE", "reason": "MISSING_OR_INVALID_SESSION"}
    return {"value": sum(bar["close"] for bar in window) / period,
            "status": "AVAILABLE", "reason": None}


def calculate_relative_strength(security_closes, benchmark_closes):
    """RS = 100 * rebased security index / rebased benchmark index."""
    if not isinstance(security_closes, list) or not isinstance(benchmark_closes, list):
        raise ValueError("close series must be lists")
    if len(security_closes) != len(benchmark_closes) or len(security_closes) < 2:
        return {"value": None, "status": "UNAVAILABLE", "reason": "MISALIGNED_OR_INSUFFICIENT_HISTORY"}
    if not all(_finite(x) and x > 0 for x in security_closes + benchmark_closes):
        return {"value": None, "status": "UNAVAILABLE", "reason": "INVALID_OR_MISSING_CLOSE"}
    relative = (security_closes[-1] / security_closes[0]) / (
        benchmark_closes[-1] / benchmark_closes[0])
    return {"value": 100.0 * relative, "status": "AVAILABLE", "reason": None}


def calculate_volume_indicators(bars, cmf_period=20):
    """Calculate cumulative A/D, CMF and OBV with matched volume only."""
    if not isinstance(bars, list) or not bars:
        return {"ad": None, "cmf20": None, "obv": None, "status": "UNAVAILABLE",
                "quality_flags": ["NO_BARS"]}
    if isinstance(cmf_period, bool) or not isinstance(cmf_period, int) or cmf_period <= 0:
        raise ValueError("cmf_period must be a positive integer")
    if not all(_valid_bar(bar) for bar in bars):
        return {"ad": None, "cmf20": None, "obv": None, "status": "UNAVAILABLE",
                "quality_flags": ["INVALID_OHLC_OR_MATCHED_VOLUME"]}
    ad, obv, money_flow = 0.0, 0.0, []
    for index, bar in enumerate(bars):
        high, low, close, volume = bar["high"], bar["low"], bar["close"], bar["matched_volume"]
        mfm = 0.0 if high == low else ((close - low) - (high - close)) / (high - low)
        ad += mfm * volume
        money_flow.append((mfm, volume))
        if index:
            previous_close = bars[index - 1]["close"]
            if close > previous_close:
                obv += volume
            elif close < previous_close:
                obv -= volume
    flags = []
    if len(bars) < cmf_period:
        cmf = None
        flags.append("CMF_INSUFFICIENT_HISTORY")
    else:
        window = money_flow[-cmf_period:]
        denominator = sum(volume for _, volume in window)
        if denominator == 0:
            cmf = None
            flags.append("CMF_ZERO_VOLUME_DENOMINATOR")
        else:
            cmf = sum(mfm * volume for mfm, volume in window) / denominator
    if any(bar["high"] == bar["low"] for bar in bars):
        flags.append("ZERO_RANGE_BAR")
    return {"ad": ad, "cmf20": cmf, "obv": obv,
            "status": "PASS" if cmf is not None else "PASS_WITH_WARNING",
            "quality_flags": flags, "volume_basis": "MATCHED_ON_EXCHANGE",
            "obv_seed": 0, "ad_seed": 0}


def calculate_volume_profile(trades, bin_width, value_area_fraction=0.70):
    """Exact fixed-width profile from trade-level matched executions."""
    if not isinstance(trades, list) or not trades:
        return {"status": "UNAVAILABLE", "method": "TRADE_LEVEL_MATCHED_EXECUTIONS",
                "poc": None, "vah": None, "val": None, "bin_width": None,
                "reason": "NO_TRADE_LEVEL_DATA"}
    if not _finite(bin_width) or bin_width <= 0:
        raise ValueError("bin_width must be finite and positive")
    if not _finite(value_area_fraction) or not 0 < value_area_fraction <= 1:
        raise ValueError("value_area_fraction must be in (0,1]")
    normalized = []
    for trade in trades:
        if not isinstance(trade, dict):
            raise ValueError("each trade must be a mapping")
        price, volume = trade.get("price"), trade.get("matched_volume")
        if not _finite(price) or price < 0 or not _finite(volume) or volume <= 0:
            raise ValueError("each trade requires finite non-negative price and positive matched_volume")
        normalized.append((float(price), float(volume)))
    anchor = math.floor(min(price for price, _ in normalized) / bin_width) * bin_width
    bins = {}
    for price, volume in normalized:
        idx = math.floor((price - anchor) / bin_width)
        bins[idx] = bins.get(idx, 0.0) + volume
    low_idx, high_idx = min(bins), max(bins)
    maximum_volume = max(bins.values())
    poc_candidates = [idx for idx, volume in bins.items() if volume == maximum_volume]
    poc_idx = min(poc_candidates)
    poc_tie = len(poc_candidates) > 1
    total, included_volume = sum(bins.values()), bins[poc_idx]
    included, lower, upper = {poc_idx}, poc_idx, poc_idx
    adjacent_tie = False
    while included_volume / total < value_area_fraction and (lower > low_idx or upper < high_idx):
        lower_volume = bins.get(lower - 1, 0.0) if lower > low_idx else -1.0
        upper_volume = bins.get(upper + 1, 0.0) if upper < high_idx else -1.0
        if lower_volume == upper_volume:
            adjacent_tie = True
            if lower > low_idx:
                lower -= 1
                included.add(lower)
                included_volume += max(0.0, lower_volume)
            else:
                upper += 1
                included.add(upper)
                included_volume += max(0.0, upper_volume)
        elif lower_volume > upper_volume:
            lower -= 1
            included.add(lower)
            included_volume += max(0.0, lower_volume)
        else:
            upper += 1
            included.add(upper)
            included_volume += max(0.0, upper_volume)
    return {
        "status": "AVAILABLE",
        "method": "TRADE_LEVEL_MATCHED_EXECUTIONS_FIXED_WIDTH_VALUE_AREA_V1",
        "poc": anchor + (poc_idx + 0.5) * bin_width,
        "vah": anchor + (max(included) + 1) * bin_width,
        "val": anchor + min(included) * bin_width,
        "bin_width": float(bin_width),
        "anchor": anchor,
        "included_volume_fraction": included_volume / total,
        "quality_flags": (["POC_TIE"] if poc_tie else []) + (["VALUE_AREA_ADJACENT_TIE_LOWER_FIRST"] if adjacent_tie else []),
    }


def calculate_poc_slope(observations, lookback_sessions):
    """Describe POC slope and current close-vs-POC state over completed sessions.

    Each row contains ISO session_date, positive POC and positive completed
    close. Rows must be ordered by exchange session, oldest first. The caller
    must provide one row per consecutive completed exchange session and ensure
    POC values use the same profile method, range and price basis.
    """
    if (isinstance(lookback_sessions, bool)
            or not isinstance(lookback_sessions, int)
            or lookback_sessions < 2):
        raise ValueError("lookback_sessions must be an integer >= 2")
    if not isinstance(observations, list):
        raise ValueError("observations must be a list")
    if len(observations) < lookback_sessions:
        return {
            "status": "UNAVAILABLE", "reason": "INSUFFICIENT_HISTORY",
            "lookback_sessions": lookback_sessions,
            "poc_slope_per_session": None, "poc_slope_direction": None,
            "price_below_poc": None, "below_poc_while_poc_rising": None,
            "quality_flags": ["INSUFFICIENT_HISTORY"],
        }

    window = observations[-lookback_sessions:]
    normalized = []
    previous_date = None
    for index, row in enumerate(window):
        if not isinstance(row, dict):
            raise ValueError(f"observation {index} must be a mapping")
        session_date = row.get("session_date")
        if not isinstance(session_date, str):
            raise ValueError("session_date must be ISO YYYY-MM-DD")
        try:
            parsed_date = date.fromisoformat(session_date)
        except ValueError as exc:
            raise ValueError("session_date must be ISO YYYY-MM-DD") from exc
        if parsed_date.isoformat() != session_date:
            raise ValueError("session_date must use canonical YYYY-MM-DD format")
        if previous_date is not None and parsed_date <= previous_date:
            raise ValueError("session_date values must be strictly increasing")
        previous_date = parsed_date

        poc, close = row.get("poc"), row.get("close")
        if not _finite(poc) or poc <= 0:
            raise ValueError(f"poc must be finite and positive for {session_date}")
        if not _finite(close) or close <= 0:
            raise ValueError(f"close must be finite and positive for {session_date}")
        normalized.append((session_date, float(poc), float(close)))

    # Ordinary least-squares slope against the ordered exchange-session index.
    n = len(normalized)
    x_mean = (n - 1) / 2.0
    y_mean = sum(item[1] for item in normalized) / n
    denominator = sum((x - x_mean) ** 2 for x in range(n))
    slope = sum((x - x_mean) * (item[1] - y_mean)
                for x, item in enumerate(normalized)) / denominator

    current_date, current_poc, current_close = normalized[-1]
    below = current_close < current_poc
    rising = slope > 0
    flags = []
    if below:
        flags.append("PRICE_BELOW_POC")
    if below and rising:
        flags.append("PRICE_BELOW_RISING_POC")

    direction = "RISING" if slope > 0 else "FALLING" if slope < 0 else "FLAT"
    return {
        "status": "AVAILABLE",
        "lookback_sessions": lookback_sessions,
        "start_session": normalized[0][0],
        "end_session": current_date,
        "current_poc": current_poc,
        "current_close": current_close,
        "poc_slope_per_session": slope,
        "poc_slope_direction": direction,
        "poc_change_pct": (current_poc / normalized[0][1] - 1.0),
        "price_below_poc": below,
        "below_poc_while_poc_rising": below and rising,
        "quality_flags": flags,
        "interpretation": "DESCRIPTIVE_ONLY_NOT_A_TRADE_SIGNAL",
    }
