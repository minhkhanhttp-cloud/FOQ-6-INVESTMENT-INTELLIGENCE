# PM-02 Valuation Engine — implementation slice 0.1

**Status:** Draft implementation; pending CI and technical review.  
**Specification:** `PM_02_VALUATION_CALCULATION_CONTRACT.md` v0.1-proposal.

## Implemented pure functions

- `forward_pe_value`: positive forward EPS × positive forward P/E.
- `justified_pb_value`: stable-state justified P/B with explicit caller-supplied sustainable ROE, cost of equity, terminal growth and BVPS.
- `margin_of_safety`: canonical (fair value − current price) / fair value; negative MoS is preserved.
- `buy_zone_ceiling`: fair value × (1 − required MoS), arithmetic ceiling only.
- `weighted_scenario_value`: exactly Bear/Base/Bull values and probabilities, with sum-to-one validation and an explicit `SUBJECTIVE_UNCALIBRATED` label.

## Controls

- Rejects booleans, non-numeric and non-finite inputs; also rejects non-finite arithmetic outputs caused by overflow in multiplication, division or aggregation.
- Rejects invalid denominators and non-positive justified P/B economic results.
- Does not infer missing inputs, round intermediate values, mutate caller input or perform external I/O.
- Does not estimate EPS, ROE, cost of equity, terminal growth, multiples or scenario probabilities.
- Does not perform currency/corporate-action conversion, peer selection, DCF, reverse valuation, forecasts or portfolio sizing.
- Scenario arithmetic is not a forecast; probabilities remain uncalibrated unless PM-04 separately validates calibration.
- No SSI, Vietstock or other provider integration is included.

## Validation

Deterministic unit tests cover normal arithmetic, boundaries, invalid types, non-finite values, denominator constraints, incomplete scenarios and probability-sum validation. Test fixtures are software inputs, not market observations.
