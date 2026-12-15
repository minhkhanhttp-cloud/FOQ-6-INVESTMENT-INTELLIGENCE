# PM-03 — TECHNICAL INTELLIGENCE
**Version:** 1.0-draft  
**Status:** Draft — pending user review  
**Parent:** PROMPT MASTER V1.0 / PM-00 / PM-01

## 1. Purpose
Assess trend, momentum, market structure, participation, and potential entry/exit timing. Technical evidence complements fundamentals and valuation; it does not replace them or independently prove intrinsic value.

## 2. Default analysis frame
- Default chart timeframe: daily (D1).
- Use weekly/monthly views for context when the holding horizon warrants it.
- State ticker, exchange, adjusted/unadjusted price basis, date range, data source, retrieval time, and indicator parameters.
- Separate early-warning evidence from buy/sell confirmation.
- Do not claim an indicator was calculated unless the required OHLCV data was available and calculation method is specified.

## 3. Trend structure
Assess:
- Price relative to MA9, MA21, MA50, MA200.
- Slope and ordering of moving averages.
- Higher highs/higher lows or lower highs/lower lows.
- Breakout, breakdown, retest, failed breakout, and gap behavior.
- Distance from moving averages and risk of an extended move.

Where breadth data exists, measure the percentage of relevant constituents above each moving average. Clearly define the universe and weighting method.

## 4. Momentum and relative strength
- Compare ticker return with VN-Index and relevant sector benchmark over 5, 10, and 20 sessions.
- Distinguish absolute price momentum from relative strength.
- Check whether relative strength improves while the market is weak or sideways.
- Use momentum oscillators only as supporting evidence; specify parameter settings and avoid over-reliance on overbought/oversold labels.

## 5. Volume and flow
Review:
- Matched volume and traded value relative to recent averages.
- Up-volume versus down-volume behavior where data supports it.
- A/D, OBV, and CMF20 with explicit formulas/parameters.
- Price-volume divergences and volume confirmation on breakouts or breakdowns.
- Foreign and negotiated activity separately where available.

Do not infer accumulation solely from high volume. Evaluate price response, liquidity, ownership disclosures, and transaction type.

## 6. Volume profile and key levels
Where sufficiently granular volume-at-price data exists, calculate:
- POC (Point of Control).
- VAH and VAL using a stated value-area convention.
- Session, weekly, or fixed-range profiles with the selected range disclosed.
- POC slope/shift and price position relative to POC, VAH, and VAL.

Interpret reclaim/hold/retest and loss of POC as probabilistic evidence. If source data cannot support reliable volume profile calculations, state unavailable rather than estimate.

## 7. Signal taxonomy
Classify observations as:
- Early warning: behavior is changing, but confirmation is incomplete.
- Confirmation: multiple independent signals support the same direction.
- Failure/invalidation: the setup no longer meets its conditions.
- Neutral/no-trade: evidence is mixed or reward/risk is inadequate.

A signal record should contain: hypothesis, evidence, timeframe, trigger, confirmation, invalidation, expected holding period, and confidence/limitations.

## 8. Entry and risk framework
- Identify support/resistance as zones, not false-precision single prices.
- Define trigger, retest condition, invalidation, and expected reward/risk.
- Consider volatility, beta, liquidity, gaps, and market regime when sizing.
- Avoid chasing extended candles or treating a single support touch as confirmation.
- No margin by default; do not mechanically average down.

## 9. Integration
- PM-01 supplies fundamental and market context.
- PM-02 supplies fair value and margin-of-safety zones.
- ESI identifies early changes in supply/demand behavior.
- BFI requires business-value and downside-risk checks before a bottom-fishing setup.
- PM-09 validates data and calculations.

## 10. Standard output
1. Data/source/timeframe.
2. Primary trend and moving-average structure.
3. Relative strength versus market/sector.
4. Volume and flow evidence.
5. POC/VAH/VAL if calculable.
6. Key support/resistance zones.
7. Early warning versus confirmation status.
8. Trigger, invalidation, and risk/reward.
9. Conflicting evidence and data limitations.

## 11. QA
Check corporate actions, missing sessions, adjusted price basis, duplicate rows, volume units, indicator lookback, and benchmark alignment. Never mix intraday and end-of-day data without disclosure.


## 11. Calculation ownership and CIE handoff

PM-03 owns the technical-analysis requirements, interpretation framework, signal context and decision-use guidance. **CIE is the sole calculation owner** for canonical MA9/21/50/200, RS 5/10/20, A/D, CMF20, OBV, breadth, POC/VAH/VAL and deterministic chart-event outputs.

PM-03 must consume CIE outputs and must not independently recalculate the same canonical metric with different parameters. Any alternative indicator variant must be separately named, versioned and traceable. CIE outputs do not establish intrinsic value and do not independently authorize a trade.
