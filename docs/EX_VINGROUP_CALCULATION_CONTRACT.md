# MRD — Ex-Vingroup Calculation Contract
**Version:** 0.1-implementation proposal  
**Status:** Draft — pending user review  
**Code:** `foq6.engines.mrd.calculate_ex_vingroup_return`  
**Scope:** One-session, provider-neutral calculation. No provider acquisition or series persistence.

## Purpose
Calculate the daily return of the VN-Index constituent portfolio after excluding the effective-dated Vingroup group and re-normalizing remaining prior-close weights. This is an analytical reference, not an official HOSE index or an investable portfolio.

## Input row
Each constituent row contains:
- `ticker`: unique non-empty security identifier.
- `prior_weight`: finite non-negative weight applicable at the previous close.
- `is_vingroup`: boolean group classification effective for the calculation session.
- `return`: finite security return as a decimal fraction on the declared basis (2% = `0.02`), or null when unavailable.

The caller is responsible for ensuring membership, group classification, weights, returns, session, currency and corporate-action treatment are point-in-time aligned and sourced. The function cannot independently establish these facts.

## Formula
Let (N_t=C_t\setminus G_t) be non-Vingroup constituents:

`ex_v_return = sum(prior_weight_i * return_i for i in N_t) / sum(prior_weight_i for i in N_t)`

The denominator explicitly re-normalizes the remaining group to 100%.

## Strict missing-data policy
The first implementation deliberately uses an all-or-nothing daily return policy:
- Every non-Vingroup prior weight and group flag must be present and valid.
- Every non-Vingroup return must be present and finite.
- A missing non-Vingroup return makes the daily return UNAVAILABLE; it is never replaced by zero and is not silently dropped and re-normalized.
- Missing Vingroup returns do not affect the excluded portfolio calculation, but the caller must still retain them for official-index reconciliation outside this function.
- If the remaining non-Vingroup weight is zero, return UNAVAILABLE.
- Coverage is reported as observed non-Vingroup return weight divided by total non-Vingroup weight whenever the denominator is known.
- Duplicate tickers, invalid booleans, negative/non-finite weights, non-finite returns and unsupported methodology/return-basis labels are rejected.

This strict policy is intentionally conservative. A partial-coverage threshold must not be introduced until it is explicitly approved and supported by the authoritative index methodology/data quality evidence.

## Method and basis labels
- `OFFICIAL_WEIGHT_RECONSTRUCTION`: caller asserts official index-methodology prior-close weights.
- `FREE_FLOAT_PROXY`: caller asserts a separately documented free-float-adjusted proxy weight set.
- `PRICE_RETURN` and `TOTAL_RETURN` are distinct, mandatory caller inputs; do not mix them in one series.

## Output
Returns status, daily return or null, method, return basis, remaining and excluded weights, excluded weight share, coverage ratio, quality flags, constituent counts and an explicit non-official analytical-series label.

## Non-goals
No constituent/weight source ingestion, effective-date resolver, corporate-action engine, index divisor reconstruction, official VN-Index replication, daily chaining, historical storage, charting, or investment signal is implemented here.

## Acceptance
Synthetic regression tests cover normalized weighted arithmetic, group exclusion, missing-return blocking and coverage, all-group/zero-weight cases, duplicate IDs, invalid classifications, boolean/non-finite numeric rejection, and explicit method/basis labels. The existing full schema and regression suite must also pass.

## Approval boundary
This is a draft implementation PR. It does not approve the MRD v1.0 module, any real-world constituent/weight source, persistent data retention, or production use. User review and explicit approval are required before merge.
