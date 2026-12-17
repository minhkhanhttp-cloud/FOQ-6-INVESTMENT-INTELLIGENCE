# SI / MRD / CIE Status Propagation Contract

**Version:** 0.1-draft  
**Status:** Draft — pending user review  
**Scope:** Provider-neutral execution status semantics and regression evidence. No live provider integration.

## 1. Purpose

This contract prevents missing, unverified, stale or conflicting evidence from being interpreted as a passing result. It applies to SI, MRD and CIE engine results, their output envelopes, and downstream aggregation by ESI/BFI/report assembly.

Execution status is not a sentiment direction, market regime, technical state, rumor-verification state, observation-quality enum, or field-availability enum. Keep these namespaces separate.

## 2. Canonical execution status

| Status | Meaning | Permitted interpretation |
|---|---|---|
| `PASS` | All required inputs and checks for this output are satisfied; no material unresolved defect | Usable within declared scope |
| `PASS_WITH_WARNING` | A usable result exists, but one or more non-critical limitations are explicitly disclosed | Research/context only within the disclosed coverage |
| `UNKNOWN` | Available evidence cannot establish the result or its direction reliably | No inference of neutral, zero, absence, or pass |
| `BLOCKED` | A critical dependency is missing, invalid, stale beyond policy, or materially conflicted | Do not consume as a decision-grade result |
| `NOT_APPLICABLE` | The module is genuinely irrelevant to the requested task | Exclude from aggregation; never use to mask a missing required module |

Restrictiveness for material inputs is:

`BLOCKED > UNKNOWN > PASS_WITH_WARNING > PASS`

`NOT_APPLICABLE` is removed before aggregation. An empty status list is an error. Unknown/unrecognized statuses are errors, not ignored values.

## 3. Propagation rules

1. A downstream output must inherit the most restrictive status among its **critical** dependencies.
2. A critical dependency with `BLOCKED` forces downstream `BLOCKED`.
3. A critical dependency with `UNKNOWN` forces downstream `UNKNOWN`, unless another critical dependency is already `BLOCKED`.
4. A non-critical, explicitly disclosed limitation may yield `PASS_WITH_WARNING`; it cannot be silently discarded.
5. `PASS` requires all mandatory inputs to be present, valid, sufficiently verified, within the metric's freshness policy, and reconciled.
6. Missing optional fields may remain field-level unavailable without blocking unrelated calculations. Missing critical fields cannot.
7. Field-level `MISSING`, `STALE`, `CONFLICTED` or `INVALID` is not itself an execution status. The module must map it using a documented criticality policy.
8. Never replace missing or unavailable values with zero, an empty string, a neutral category, or a fabricated observation.
9. Keep diagnostic sub-statuses (e.g. OMO `reconciliation_status=CONFLICTED`) distinct from the canonical execution status. Map critical reconciliation conflict to execution `BLOCKED`.
10. Preserve quality flags, field status, as-of time and data lineage when assembling a cross-module report.

## 4. Module-specific rules

### SI — Sentiment Intelligence

- A numeric sentiment index with no explicit, versioned coverage thresholds is descriptive only and must be `PASS_WITH_WARNING`, with `coverage=UNKNOWN` and `SAMPLE_COVERAGE_UNVERIFIED`.
- Explicitly configured LOW coverage is `PASS_WITH_WARNING`, not `PASS`.
- MEDIUM/HIGH coverage may be `PASS` for the descriptive aggregation contract; this does not make sentiment a calibrated probability or a buy signal.
- No eligible weighted items yields `UNKNOWN`, null index and `NO_ELIGIBLE_WEIGHTED_ITEMS`; never output neutral zero.
- Claim verification remains separate from source/data verification.

### MRD — Macro Risk Dashboard

- Full valid breadth coverage may be `PASS`.
- Partial breadth with at least one valid constituent is `PASS_WITH_WARNING`; report exact eligible/input coverage and defects.
- Zero eligible constituents yields `UNKNOWN`; zero advancing/declining counts must not be interpreted as a flat market.
- An unreconciled OMO stock/flow residual suppresses usable `net_impulse`, retains diagnostic values and yields execution `BLOCKED`, with `reconciliation_status=CONFLICTED`.
- Missing or unverified index constituents/weights must not be replaced with current weights, zero returns or inferred values. Ex-Vingroup output remains unavailable/UNKNOWN or BLOCKED according to dependency criticality.

### CIE — Chart Intelligence Engine

- Indicator-level `UNAVAILABLE` with a reason is not a zero indicator.
- Insufficient consecutive sessions, invalid OHLCV, misaligned benchmark data or missing point-in-time calendar/universe inputs must remain explicitly unavailable.
- Exact volume profile requires trade-level matched executions. No trade-level data means null POC/VAH/VAL and `UNAVAILABLE`; candle-derived estimates must not be labeled exact.
- A CIE module envelope may be `PASS_WITH_WARNING` only when the missing indicator is non-critical for the requested analysis and its field status is disclosed. Missing a critical requested indicator or target identity blocks the run.
- Technical state values (e.g. `DATA_BLOCKED`, `EARLY_IMPROVEMENT`) are payload states, not execution statuses.

## 5. Downstream consumers

- ESI may form a hypothesis from warning-qualified inputs, but must retain their limitations and cannot upgrade them to PASS.
- BFI must block qualification if any mandatory gate is UNKNOWN, FAILED or BLOCKED. PASS_WITH_WARNING is not an automatic gate pass; the BFI gate's own evidence sufficiency must be assessed.
- Report assembly uses `aggregate_status` over required material module statuses. It may exclude only modules explicitly marked NOT_APPLICABLE by the task contract.
- No numeric probability is created from qualitative status or SI sentiment confidence.

## 6. Regression coverage

The implementation tests must prove:
- BLOCKED dominates UNKNOWN, warning and PASS.
- UNKNOWN dominates warning and PASS.
- Warning dominates PASS.
- NOT_APPLICABLE is ignored only when another applicable input exists.
- SI numeric sentiment with unverified/low coverage cannot be a full PASS.
- MRD partial/zero breadth and OMO reconciliation conflicts retain warning/unknown/blocked states.
- CIE missing history and missing trade-level data remain unavailable, not zero.
- Invalid status tokens and empty aggregate inputs fail closed.

## 7. Explicit exclusions

This contract does not certify provider licensing, source truth, data freshness windows, predictive performance, calibration, or investment profitability. SSI adapter and any other external adapter remain gated by provider access permissions, terms, storage/backtest rights and user approval. This draft does not authorize scraping, live acquisition, credential use or persistent retention.
