# ESI / BFI / CIE / SI cross-module implementation contract

**Version:** 0.1-draft  
**Status:** Implementation proposal; provider-neutral and non-production until approved.

## Five implementation workstreams

1. **CIE breakout/retest lifecycle:** close-confirmed breakout, matched-volume expansion, retest, reclaim, stale retest and failed-level states. Resistance is supplied by a separately validated caller; no automatic pivot selection.
2. **SI event reaction:** aligned security and benchmark returns from event session 0 through configurable +N windows, defaulting to +1/+3/+5. Event session 0 is the first common completed session on/after the event date. This measures association only; confounders and competing news must be reviewed. It does not infer causality or validate a rumor.
3. **ESI early-signal synthesis:** qualitative states across price structure, relative strength, selling pressure, flow quality and fundamental integrity. Evidence IDs are retained and duplicate IDs are blocked. No numeric probability is emitted.
4. **BFI bottom-fishing gates:** the five canonical gates A–E (business integrity, selling pressure, valuation/MoS, risk/reward, capital plan) plus a separate mandatory PM-09 QA guard. All six PASS states yield QUALIFIED_SETUP. Gate B may be IMPROVING (with A, C, D, E and QA PASS) for SETUP_DEVELOPING; an UNKNOWN Gate B remains watchlist only. UNKNOWN in other mandatory gates is insufficient evidence, never automatic SETUP_DEVELOPING.
5. **Cross-module integration:** conservative handoff from CIE/SI/ESI/BFI. A qualified BFI setup routes to PM-07 for sizing and user constraints; no function emits an order or authorizes a trade.

## Data and governance rules

- Inputs must be validated, point-in-time aligned and use consistent price/volume bases upstream.
- The caller must certify consecutive exchange sessions and corporate-action treatment. Date sorting alone cannot establish exchange-calendar completeness.
- CIE uses matched on-exchange volume only; negotiated volume is not treated as accumulation.
- Event windows require common dates and positive closes. Event-session 0 is the first common completed session on/after the supplied event date; caller must normalize after-close publication, holidays and trading halts. Each +1/+3/+5 window is independently marked AVAILABLE or UNAVAILABLE; missing aligned history is never zero-filled.
- Event reaction is explicitly non-causal and requires confounder review.
- ESI confidence is qualitative. Every non-UNKNOWN evidence family requires at least one traceable evidence ID; IDs establish lineage, not statistical independence. BFI must assess source-family overlap before treating evidence as independent. Numeric probabilities require a separately validated PM-04 calibration.
- BFI QUALIFIED_SETUP is research eligibility only, not a buy order. PM-07 owns portfolio sizing and implementation.
- No SSI/Vietstock/other provider access, API keys, network calls, data ingestion or persistent market-data storage is introduced.
- Tests use synthetic fixtures solely for deterministic software regression, never as market evidence.

## Known limitations

- Breakout resistance is an explicit caller input; this contract does not define swing-high detection.
- Retest tolerance and volume ratio thresholds are caller-supplied parameters, not calibrated trading thresholds.
- Event reaction does not model dividends, corporate actions, sector beta, volatility adjustment, overlapping-event isolation or confounder regressions; upstream normalized series and a separate confounder review are required.
- These helpers are descriptive primitives and require broader out-of-sample validation before production use.
