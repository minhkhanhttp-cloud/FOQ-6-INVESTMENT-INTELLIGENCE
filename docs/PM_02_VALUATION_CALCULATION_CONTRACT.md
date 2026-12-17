# PM-02 — Deterministic Valuation Calculation Contract
**Version:** 0.1-proposal  
**Status:** Draft — pending explicit user review and approval  
**Parent:** `modules/PM-02_VALUATION_ENGINE.md` v1.0-draft  
**Scope:** Pure, deterministic valuation arithmetic using caller-supplied inputs. No provider integration.

## 1. Purpose and boundary
This specification defines the first executable calculation slice for PM-02. It translates already-approved valuation assumptions into reproducible arithmetic; it does not generate forecasts, choose peer multiples, determine sustainable ROE, estimate cost of equity, or recommend trades.

The implementation is provider-neutral. It consumes explicit numeric inputs supplied by an upstream, separately validated workflow. Missing inputs remain unavailable; no values are inferred or silently defaulted.

## 2. Calculation conventions
- Rates are decimal fractions: 12% is `0.12`, not `12`.
- Per-share values must use one currency and one share-count/corporate-action basis.
- The caller must identify price date, reporting period, currency, unit, price basis, source and assumptions in its run manifest/output envelope.
- Booleans are not numeric inputs. Reject NaN, positive/negative infinity, and malformed values.
- Calculators are pure: no network, file, clock, database, broker, provider, or environment access.
- Calculations do not convert currencies, adjust corporate actions, forecast fundamentals, or select assumptions.

## 3. Initial supported methods

### 3.1 Forward P/E
For a caller-supplied positive forward EPS and positive justified/selected forward P/E multiple:

`value_per_share = forward_EPS × forward_PE`

The engine does not select the multiple or assert that the EPS forecast is reliable. EPS must be expressed per share in the same currency/basis as the output.

### 3.2 Stable-state justified P/B (financial-sector method)
For a stable-state company where justified P/B is appropriate:

`justified_PB = (sustainable_ROE - terminal_growth) / (cost_of_equity - terminal_growth)`

`value_per_share = BVPS × justified_PB`

Mandatory conditions:
- ROE, cost of equity and terminal growth are finite decimal rates.
- Cost of equity must be strictly greater than terminal growth.
- BVPS must be positive.
- Sustainable ROE, cost of equity and terminal growth are caller-supplied assumptions, not calculated by this slice.
- If the resulting justified P/B is zero or negative, the per-share valuation is unavailable for this method and must be surfaced as an invalid economic result; do not clamp it to zero.
- This is a stable-state justified P/B relationship, not a universal formula for all banks or all companies. It does not replace asset-quality, capital, dilution or earnings analysis.

### 3.3 Margin of safety
Use the canonical FOQ-6 convention:

`MoS = (fair_value - current_price) / fair_value`

Fair value must be positive; current price must be finite and non-negative. A negative MoS is allowed and means price is above the stated fair-value reference.

### 3.4 Buy-zone ceiling
For a user/model-supplied margin-of-safety requirement `m` where `0 ≤ m < 1`:

`buy_zone_ceiling = fair_value × (1 - m)`

This is an arithmetic ceiling only, not a buy signal or a complete entry zone. Liquidity, regime, technical confirmation, portfolio limits and thesis invalidation remain outside this calculation.

## 4. Scenario arithmetic
- Accept exactly three named cases: `bear`, `base`, `bull`.
- Each case contains a finite, non-negative per-share value on the same currency and corporate-action basis.
- Probabilities must be explicitly supplied, finite, in [0, 1], and sum to 1 within a documented numerical tolerance.
- The probability-weighted value is calculated only when all three values and all three probabilities are present and valid.
- User/model-supplied probabilities are labelled `SUBJECTIVE_UNCALIBRATED` unless PM-04 has separately established and approved calibration evidence. This arithmetic must never label itself statistically calibrated.
- The engine does not invent probabilities, triggers, scenario assumptions, or a forecast horizon.

## 5. Error and unavailable-value behavior
Reject invalid numeric types, booleans, non-finite values, invalid denominators, unsupported scenario keys, incomplete scenario sets and probabilities outside the allowed range. Do not replace missing values with zero. Do not silently round intermediate calculations; presentation rounding belongs to the report layer.

## 6. Out of scope for this slice
- DCF, residual-income valuation, NAV/SOTP, EV/EBITDA and sector-specific methods beyond the two initial formulas.
- Financial statement ingestion, normalization, forecast generation, peer selection or market-implied expectation/reverse valuation.
- Cost-of-equity estimation, terminal-growth estimation, sustainable-ROE estimation or probability calibration.
- Corporate-action adjustment, currency conversion, provider integration, persistence, dashboards, portfolio sizing or trading actions.

These methods may be specified and implemented in later reviewed slices.

## 7. Acceptance tests
The implementation PR must include deterministic unit tests covering:
1. Forward P/E arithmetic with valid inputs.
2. Rejection of zero/negative forward EPS and non-positive P/E.
3. Stable-state justified P/B arithmetic and per-share value.
4. Rejection when cost of equity is less than or equal to terminal growth.
5. Rejection of non-positive BVPS and non-positive resulting justified P/B.
6. Rejection of booleans, NaN, infinities and non-numeric inputs.
7. Margin-of-safety positive, zero and negative cases; rejection of zero fair value.
8. Buy-zone ceiling boundaries at 0% and near-100% MoS; reject MoS outside [0, 1).
9. Scenario key completeness, non-negative values and probability bounds/sum.
10. Weighted scenario value arithmetic and explicit uncalibrated status.
11. No hidden default assumptions, network access or mutation of caller inputs.
12. Full existing schema and regression suite remains passing.

## 8. Approval and implementation sequence
1. User reviews and explicitly approves this calculation contract.
2. Only then implement the pure calculation module and unit tests on a separate feature branch.
3. Open an implementation PR; run the required GitHub Actions check.
4. User reviews implementation and test results before merge.
5. Do not change the existing PM-02 v1.0-draft approval status by virtue of this proposal.

**No code implementation or provider access is authorized by this specification PR.**
