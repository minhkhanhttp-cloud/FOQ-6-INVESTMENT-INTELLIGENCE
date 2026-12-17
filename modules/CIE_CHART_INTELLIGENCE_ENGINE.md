# CIE — CHART INTELLIGENCE ENGINE
**Version:** 1.0-draft  
**Status:** Draft — pending user review  
**Primary frequency:** Daily (D1)  
**Direct dependencies:** PM-03 (technical definitions), PM-05 (benchmark/universe definitions), PM-06 (separately identified flow records), PM-09 (validated completed-session market data).

## 1. Purpose
Provide a reproducible daily technical and market-structure assessment combining early warning with confirmation. CIE describes trend, momentum, relative strength, **Technical Breadth**, volume participation and volume-profile structure. It does not determine intrinsic value or independently authorize trades.

## 2. Required data and alignment
- D1 OHLCV and trading calendar for the security.
- VN-Index and relevant sector benchmark D1 series.
- Corporate-action factors and explicit RAW/ADJUSTED/TOTAL_RETURN basis.
- Matched and negotiated volume separately where available.
- Effective-dated constituents/weights for breadth.
- Session, weekly and user-defined fixed-range volume-profile inputs where available.
- Source, retrieval timestamp, units, missingness and quality flags.

Comparison series must use aligned sessions and consistent price basis. Do not fill missing OHLCV with zero or fabricate candles. A session is complete only after its official close and final source publication; intraday/incomplete bars must not enter completed-session indicators.

## 3. Trend and moving-average engine
For each MA-N where N is 9, 21, 50 or 200:
- Simple moving average (SMA) is the arithmetic mean of the latest N valid completed daily closes on the declared price basis. If the project later chooses EMA or another variant, it must be separately named/versioned; never silently switch.
- Require N valid observations. Missing sessions are not zero and must not be silently backfilled. **Canonical default:** calculate the N-period SMA over the N most recent consecutive exchange sessions; if any expected session has a missing/invalid close, return unavailable with `MISSING_SESSION`/`INVALID_CLOSE` and the missing session list. Do not skip missing sessions or shorten the window in the default series. A separately named `SMA_N_VALID_OBSERVATIONS` sensitivity may skip missing sessions only when explicitly requested and must disclose observation count and calendar span.
- Record close-minus-MA, percentage distance (Close / MA - 1) × 100, and direction.
- Default slope descriptor: (MA_t / MA_(t-k) - 1) × 100, with k=5 completed sessions as a descriptive default. Record k and both endpoint dates; this is not an annualized rate. Alternative regression slope must have a distinct name.
- Record ordering (e.g. MA9 > MA21 > MA50 > MA200), crossovers, reclaim/loss events and volatility-normalized distance only when the volatility denominator is valid and versioned.

**Technical Breadth (CIE-owned):** percentage/count of eligible constituents above MA9/21/50/200. Disclose universe, weighting method (equal-weight count or declared capitalization weighting), exchange and effective date. Use point-in-time membership and security master. Do not unintentionally mix HOSE, HNX and UPCoM or apply current constituents retrospectively. If constituents lack sufficient history, report eligible count and coverage; do not treat missing constituents as below their MA. This is distinct from **Market Breadth** (advancing/declining/unchanged counts and sector-level breadth/rotation), which MRD owns from validated market observations. MRD may consume/display CIE Technical Breadth but must not recalculate it.

## 4. Relative strength
For N = 5/10/20 completed common trading sessions, calculate security and benchmark cumulative returns on aligned endpoints:
- R_N = (Close_t / Close_(t-N) - 1) × 100.
- ExcessReturn_N = R_security_N - R_benchmark_N in percentage points.
- Optional relative-strength ratio: RS_t = 100 × (SecurityIndex_t / BenchmarkIndex_t) after both series are rebased to the same declared base date/value. Do not confuse ratio level with excess return.

Required benchmarks: VN-Index and, when available, relevant sector index or reproducible sector basket. State benchmark identity, price/return basis, endpoint dates and aligned session count. If N common completed intervals are unavailable, return null with reason. Relative strength is descriptive, not a forecast by itself.

## 5. Volume and accumulation/distribution
### 5.1 Volume
Record daily matched and negotiated volume separately; volume ratio versus declared rolling baseline (candidate default 20 valid sessions, versioned); up/down/unchanged-day volume and price response; turnover and liquidity warnings. State whether indicator calculations use matched volume, total reported volume or another source. Do not interpret large negotiated volume as directional accumulation without verified counterparty/ownership evidence.

**Canonical default:** A/D, CMF20 and OBV use matched on-exchange volume only. Negotiated transactions remain separate and are excluded from these default indicators. A total-reported-volume variant must be separately named/versioned and expose both components. Volume-profile calculations use matched executions with price/volume timestamps; negotiated trades are excluded by default. Any alternative policy must be separately named/versioned. If source granularity is inadequate, return unavailable or an explicitly labeled approximation; never imply daily OHLCV reconstructs exact traded-at-price volume.

### 5.2 A/D line
Money-flow multiplier (MFM) = ((Close - Low) - (High - Close)) / (High - Low); money-flow volume = MFM × declared volume; A/D line is the cumulative sum of money-flow volume from a declared seed/reset date. If High = Low, set that bar's contribution to zero only with a ZERO_RANGE_BAR quality flag. Invalid OHLC (Low > High, Close outside range beyond declared tolerance) blocks that bar and may block the series. State volume basis and seed date.

### 5.3 CMF20
CMF20 = sum(MFM × volume over the latest 20 valid sessions) / sum(volume over the same 20 sessions). Require a complete 20-session window by default. If denominator is zero, any required input is invalid, or window is incomplete, return null with reason/quality flag, not zero. Any alternative partial-window mode must be explicitly named and disclose its observation count.

### 5.4 OBV
Seed OBV at zero on a declared start date. For each subsequent session, add volume when close rises, subtract volume when close falls, and add zero when close is unchanged. State volume basis and reset policy. Interpret direction/divergence, not absolute level across unrelated securities.

A/D, CMF20 and OBV are correlated price/volume transforms, not three independent confirmations. Pair them with price structure, liquidity and verified flow evidence.

## 6. Volume profile and market structure
Where sufficiently granular price-volume data exists, calculate:
- POC: price bin with maximum traded volume in selected range.
- Value area: contiguous price bins around POC selected by the declared algorithm until the configured fraction of total included volume is reached. Candidate default fraction is 70%, configurable/versioned. VAH/VAL are upper/lower boundaries of included bins. Define tie-breaking and overshoot behavior deterministically.
- Session profile, weekly profile with exchange holiday handling, and user-defined fixed-range profile. Fixed-range start/end timestamps and inclusion convention must be recorded.

**Canonical deterministic profile algorithm (v1.0-draft):** price bins are fixed-width, anchored at the lowest included eligible trade price rounded down to the bin grid; each trade is assigned to exactly one bin using half-open intervals `[lower, upper)`, except the final bin which includes its upper endpoint. POC is the bin with greatest matched volume; ties resolve to the lowest-price bin and set `POC_TIE`. For a 70% value area, start at POC and iteratively add the larger-volume adjacent bin (immediate upper vs immediate lower); on equal adjacent volume add the lower-price bin first. Stop when cumulative included volume is at least 70% of total profile volume; overshoot is permitted and reported. VAH/VAL are the upper boundary of the highest included bin and lower boundary of the lowest included bin. Empty bins may be traversed but do not add volume. Record bin width, anchor, interval convention, tie-break, overshoot, auction inclusion, timezone, session calendar and algorithm version. If trade-level granularity is absent, do not claim exact profile.

Record bin size, price rounding, volume source, negotiated-volume treatment, session calendar/timezone, auction inclusion, missing bars, value-area algorithm and version. Intraday/tick trades with price and volume are required for an exact traded-at-price profile. If only D1 OHLCV is available, any allocation of a daily candle's volume across price bins is an approximation; name the allocation method, label APPROXIMATE, and never describe the result as exact POC/VAH/VAL. If input granularity or coverage is inadequate, return unavailable rather than inventing a profile.

Track POC level/slope, price relative to POC/VAH/VAL, acceptance/rejection, break/retest and gaps/low-volume areas only when data supports them. POC slope must state lookback and endpoint dates; a rising/falling POC is descriptive and not independently bullish/bearish proof.

## 7. Event definitions and signal separation
All event rules require completed D1 bars and versioned parameters. Do not hard-code universal percentage/volume thresholds as validated predictive cutoffs; thresholds remain configurable research parameters until PM-04 validation.

- **Breakout:** close beyond a pre-declared resistance/range boundary or VAH by a configured buffer. Record boundary source, buffer, close, volume comparison and date.
- **Retest:** after a qualifying breakout, price revisits the broken boundary within a configured number of sessions and closes back on the breakout side. Record tolerance, window and outcome. A retest is not valid if the breakout itself was not recorded.
- **Reclaim/loss:** completed close crosses from below to above, or above to below, a named MA/POC/VAH/VAL boundary. Distinguish intraday touch from close-based reclaim/loss.
- **Acceptance/rejection:** require a configured number of completed closes or a documented intraday volume/time condition relative to the level. One touch alone is not acceptance.
- **Divergence:** define the compared price swing points, indicator swing points, tolerance and lookback. If swing points are not objectively identifiable, describe as visual observation, not a deterministic signal.

### Early-warning observations
- Price below POC or losing a rising POC.
- MA9 slope turns down or price loses MA9/MA21.
- RS deteriorates over 5/10/20 sessions.
- CMF20/OBV/A-D diverge from price.
- Breadth weakens despite index stability.
- Repeated rejection at VAH or failed POC reclaim.

### Confirmation observations
- Close reclaims/holds MA21 or MA50 with improving slope and participation.
- Breakout above defined range/VAH followed by valid retest.
- Rising POC and acceptance above value area.
- Improving RS versus VN-Index and sector benchmark.
- Broadening constituent breadth with matched-volume confirmation.

No single signal is sufficient. Early warning and confirmation must be separate fields/states. Define observation window and invalidation for every technical hypothesis. Conflicting signals remain mixed; do not force a bullish/bearish conclusion.

## 8. Descriptive decision states
- **BEARISH_STRUCTURE:** trend/market structure deteriorating.
- **NEUTRAL_TRANSITION:** mixed signals or no confirmed direction.
- **EARLY_IMPROVEMENT:** early evidence improves but confirmation incomplete.
- **BULLISH_CONFIRMATION:** multiple non-duplicative conditions confirm improvement.
- **DATA_BLOCKED:** critical price-basis, calendar, liquidity or data-quality defect.

These are descriptive states, not recommendations or calibrated probabilities. State assignment must cite the rules/observations that triggered it; no opaque weighted score is implied by these labels.

## 9. Standard CIE report
Security/exchange/date/source/price basis; data QA and missing sessions; OHLCV and matched/negotiated split; MA9/21/50/200 levels/slopes/order/distances and warm-up coverage; breadth and point-in-time universe; RS versus VN-Index/sector over 5/10/20 sessions with aligned dates; A/D, CMF20, OBV and limitations; session/weekly/fixed-range POC/VAH/VAL and granularity/method; breakout/retest/reclaim events and parameters; early warnings; confirmation/invalidation; conflicting evidence; CIE state and triggering rules; MRD regime and ESI/BFI handoff.

## 10. Default calculation parameters and missing-data policy

| Parameter | Canonical default | Missing/invalid behavior |
|---|---|---|
| SMA9/21/50/200 | Simple arithmetic mean over N consecutive completed exchange sessions | Any missing/invalid expected close blocks that MA observation; no zero-fill or silent skip |
| MA slope | 5 completed-session endpoints; `(MA_t / MA_(t-5) - 1) × 100` | Null unless both endpoint MAs valid; report dates |
| RS | 5/10/20 common completed sessions; same return basis | Null for insufficient/misaligned endpoints |
| A/D, CMF20, OBV | Matched on-exchange volume | Null/block on invalid OHLC/volume; CMF20 requires 20 valid sessions |
| Volume profile | Trade-level matched executions; fixed-width bins; 70% value area | Unavailable if trade-level price/volume or coverage insufficient; D1 allocation only as labeled approximation |
| Breakout buffer | Required explicit configured value; no universal default | No breakout event if parameter absent |
| Retest tolerance/window | Required explicit configured values linked to breakout ID | No retest event if parameter absent or breakout absent |

Parameters are stored in a versioned `calculation_config` with effective timestamp, author/reviewer, units and rationale. A configuration change creates a new version and does not rewrite historical outputs. Missing-session policy is identical across the canonical MA series; any alternate sensitivity is separately named and cannot overwrite it.

## 11. Acceptance criteria
Price basis/calendar/units/source are explicit; only completed sessions are used; MA warm-up and missing-session handling are documented; slopes state lookback/endpoints; RS uses aligned completed sessions and consistent basis; breadth universe is effective-dated with coverage; A/D/CMF20/OBV formulas, seed and volume basis are documented; invalid OHLC and zero denominators are handled; volume-profile granularity, binning and value-area algorithm are disclosed; approximate profiles are never called exact; event thresholds and windows are versioned; warning is not confirmation; correlated indicators are not double-counted; conflicting signals are preserved; invalid inputs yield DATA_BLOCKED or warnings, never fabricated values.


## 12. Canonical calculation ownership and volume basis

CIE is the sole calculation owner for MA9/21/50/200, RS 5/10/20, A/D, CMF20, OBV, **Technical Breadth** (constituent percentages/counts above MA9/21/50/200) and POC/VAH/VAL. MRD is the sole calculation owner for **Market Breadth** (advancing/declining/unchanged counts and sector-level breadth/rotation). PM-03 owns technical requirements and interpretation; ESI and BFI consume CIE outputs. MRD may consume/display CIE Technical Breadth without recalculating it. CIE must not depend on MRD, SI, ESI or BFI, preventing feedback cycles.

Default volume basis for CIE A/D, CMF20 and OBV is **matched volume**. Negotiated volume is retained as a separate activity/flow field and is not silently included in those default indicators. A total-reported-volume alternative must be separately named/versioned and disclose matched/negotiated components, source coverage and calculation basis. PM-06 owns transaction/beneficial-owner attribution; neither matched nor negotiated volume alone proves accumulation.

