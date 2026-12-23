# CIE — POC Slope and Price-vs-POC Calculation Contract
**Version:** 0.1-proposal  
**Status:** Draft — pending user review  
**Implementation:** `foq6.engines.cie.calculate_poc_slope`

## Purpose
Provide a deterministic descriptive measure of Point of Control (POC) direction and the completed close's position relative to the current POC. This supports CIE early-warning observations; it is not a trading signal.

## Inputs
An ordered list of completed-session observations, each containing:
- `session_date`: canonical ISO `YYYY-MM-DD` exchange session date.
- `poc`: positive finite POC price.
- `close`: positive finite completed-session close on the same price basis.

The caller must supply one row per consecutive completed exchange session and ensure the POC series uses a consistent profile method, price range, volume basis and price adjustment basis. The calculator validates chronological order but cannot independently verify the exchange calendar or source lineage.

## Method
For the last N observations, where N is an explicit integer of at least 2:
- Fit an ordinary least-squares line to POC values against the ordered session index 0...(N-1).
- Report slope in price units per exchange session, direction (RISING/FALLING/FLAT), first/last session dates and percentage change from first to last POC.
- Compare the latest completed close with the latest POC.
- Emit `PRICE_BELOW_POC` when close < POC.
- Emit `PRICE_BELOW_RISING_POC` only when close < POC and the OLS POC slope is positive.

No universal slope threshold is implied. The output is descriptive and must not be interpreted as proof of accumulation, distribution, support, resistance or a buy/sell signal.

## Missing/invalid behavior
- Insufficient history returns UNAVAILABLE.
- Duplicate or out-of-order session dates are rejected.
- Invalid dates, non-positive/non-finite POC or close values are rejected.
- No missing session or POC is silently skipped or interpolated.

## Output
Includes status, lookback, endpoint dates, current POC/close, POC slope/direction, POC percentage change, close-below-POC booleans, descriptive quality flags and an explicit non-trading-signal interpretation label.

## Acceptance
Synthetic tests cover rising and falling POC, below-POC warning separation, insufficient history, date order, invalid numeric values and lookback boundaries. Full schema and regression suite must pass.

## Approval boundary
This is a provider-neutral calculation proposal. It does not implement breakout/retest lifecycle, POC generation, historical data ingestion or a live-data signal. User review and explicit approval are required before merge.
