# CIE — CHART INTELLIGENCE ENGINE
**Version:** 1.0-draft  
**Status:** Draft — pending user review  
**Primary frequency:** Daily (D1)  
**Dependencies:** PM-03, PM-05, PM-06, PM-09, ESI, BFI and MRD

## 1. Purpose
Provide a reproducible daily technical and market-structure assessment combining early warning with confirmation. CIE describes trend, momentum, relative strength, breadth, volume participation and volume-profile structure. It does not determine intrinsic value or independently authorize trades.

## 2. Required data and alignment
- D1 OHLCV and trading calendar for the security.
- VN-Index and relevant sector benchmark D1 series.
- Corporate-action factors and explicit RAW/ADJUSTED/TOTAL_RETURN basis.
- Matched and negotiated volume separately where available.
- Effective-dated constituents/weights for breadth.
- Session, weekly and user-defined fixed-range volume-profile inputs where available.
- Source, retrieval timestamp, units, missingness and quality flags.

Comparison series must use aligned sessions and consistent price basis. Do not fill missing OHLCV with zero or fabricate candles.

## 3. Trend and moving-average engine
Calculate MA9, MA21, MA50 and MA200 on the declared close series. Record close relative to each MA; MA slope/direction over a declared lookback; MA ordering; crossovers/reclaims/losses; percentage distance and volatility-normalized distance where valid.

Breadth extension: percentage/count of eligible constituents above MA9/21/50/200. Disclose universe, weighting, exchange and effective date. Do not unintentionally mix HOSE, HNX and UPCoM.

## 4. Relative strength
For 5/10/20 completed trading sessions calculate security cumulative return, benchmark cumulative return, excess return in percentage points and optional relative-strength ratio with declared base. Required benchmarks: VN-Index and, when available, relevant sector index or reproducible sector basket. State identity and aligned session count. Relative strength is not a forecast by itself.

## 5. Volume and accumulation/distribution
### 5.1 Volume
Record daily matched and negotiated volume separately; volume ratio versus declared rolling baseline (candidate default 20 sessions, versioned); up/down-day volume and price response; turnover and liquidity warnings.

### 5.2 A/D
Money-flow multiplier = ((Close - Low) - (High - Close)) / (High - Low); multiply by volume and cumulatively sum. If High = Low, use zero contribution only with a quality flag. State volume basis; default is matched volume if available.

### 5.3 CMF20
CMF20 = sum(money-flow volume over 20 sessions) / sum(volume over 20 sessions). If denominator is zero or data incomplete, return null with reason, not zero.

### 5.4 OBV
Add volume when close rises, subtract when close falls, unchanged when close is unchanged. Define seed value and volume basis. Interpret direction/divergence, not absolute level across unrelated securities.

A/D, CMF20 and OBV are correlated price/volume transforms, not three independent confirmations. Pair them with price structure, liquidity and verified flow evidence.

## 6. Volume profile and market structure
Where sufficiently granular price-volume data exists, calculate:
- POC: price level with maximum traded volume in selected range.
- VAH/VAL: boundaries containing declared value-area fraction (candidate default 70%, configurable/versioned).
- Session profile, weekly profile with holiday handling, and user-defined fixed-range profile.

Record bin size, rounding, volume source, negotiated-volume treatment, session calendar and value-area algorithm. If intraday/tick data is unavailable, D1 OHLCV cannot produce an exact traded-at-price profile; any approximation must be labeled with limitations.

Track POC level/slope, price relative to POC/VAH/VAL, acceptance/rejection, break/retest and gaps/low-volume areas only when data supports them.

## 7. Early warning versus confirmation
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

No single signal is sufficient. Define observation window and invalidation for every technical hypothesis.

## 8. Descriptive decision states
- **BEARISH_STRUCTURE:** trend/market structure deteriorating.
- **NEUTRAL_TRANSITION:** mixed signals or no confirmed direction.
- **EARLY_IMPROVEMENT:** early evidence improves but confirmation incomplete.
- **BULLISH_CONFIRMATION:** multiple non-duplicative conditions confirm improvement.
- **DATA_BLOCKED:** critical price-basis, calendar, liquidity or data-quality defect.

These are descriptive states, not recommendations or calibrated probabilities.

## 9. Standard CIE report
Security/exchange/date/source/price basis; data QA and missing sessions; OHLCV and matched/negotiated split; MA9/21/50/200 levels/slopes/order/distances; breadth and universe; RS versus VN-Index/sector over 5/10/20 sessions; A/D, CMF20, OBV and limitations; session/weekly/fixed-range POC/VAH/VAL and method; early warnings; confirmation/invalidation; CIE state; MRD regime and ESI/BFI handoff.

## 10. Acceptance criteria
Price basis/calendar/units/source are explicit; MA warm-up and missing-session handling are documented; RS uses aligned completed sessions; breadth universe is effective-dated; A/D/CMF20/OBV formulas and volume basis are documented; volume-profile granularity/method is disclosed; approximate profiles are never called exact; warning is not confirmation; correlated indicators are not double-counted; invalid inputs yield DATA_BLOCKED or warnings, never fabricated values.
