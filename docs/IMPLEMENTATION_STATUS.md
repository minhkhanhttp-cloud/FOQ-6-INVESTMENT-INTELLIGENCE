# FOQ-6 Calculation Engine Implementation Status

**Implementation slice:** 0.1.0  
**Branch:** feat/si-mrd-cie-calculation-engines-v0.1  
**Scope:** deterministic SI, MRD and CIE calculation primitives.

## Implemented

### Shared data quality
- Runtime checks for canonical observation required fields, source and verification enums, timezone-aware timestamps, null/missing reason consistency, finite numeric values, currency notation and duplicate observation IDs.
- Validation is non-mutating. It does not infer units, repair timestamps, resolve conflicting sources or fill missing values.

### SI
- Validates annotation polarity, q(j) factor product, rubric version, target/topic aggregation boundary and publication chronology.
- Calculates q(j) × recency half-life × author/source-family independence weighted sentiment in the specified -100 to +100 range.
- Returns weighted polarity shares, eligible count, lineage, coverage and explicit unknown state when no eligible denominator exists.
- Coverage remains UNKNOWN unless explicit versioned thresholds are supplied.

### MRD
- Calculates settled OMO daily impulse using gross injection minus gross withdrawal, maturity and early repayment.
- Separately reconciles outstanding stock using opening balance plus settled injections minus maturity and early repayment. Gross withdrawal is not subtracted a second time in this stock formula.
- A reconciliation residual makes the net impulse unavailable and marks the result CONFLICTED.
- Calculates advancing/declining/unchanged counts and sector splits from supplied point-in-time constituent rows; invalid rows are excluded and surfaced as quality defects.

### CIE
- Calculates consecutive-session SMA, aligned rebased relative-strength ratio, cumulative A/D, CMF and OBV using matched on-exchange volume.
- Invalid OHLCV blocks calculations; missing SMA sessions are not skipped; CMF requires a complete window.
- Calculates exact fixed-width value area from trade-level matched executions using deterministic POC and adjacent-bin tie breaks.
- Does not manufacture exact Volume Profile from daily OHLCV.

## Explicitly not implemented in this slice

- Live or broker/provider data ingestion, authentication, scheduling, caching and corporate-action normalization.
- Security master, point-in-time index membership/weights and full constituent Technical Breadth.
- MRD macro regime scoring, Ex-Vingroup reconstruction, FX/rates/commodity freshness adapters and complete market data reconciliation.
- SI claim verification workflow, source acquisition, event reaction/confounder analysis and automated language annotation.
- CIE breakout/retest state machine, POC slope history, benchmark calendar alignment adapter and chart-state classification.
- Module output-envelope assembly against the complete SI/MRD/CIE schemas.
- Predictive calibration, regime thresholds, trading recommendations or automated order execution.

## Execution and validation

Run the full suite from the repository root:

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
```

The CI workflow validates all JSON schemas and synthetic fixtures, then runs the complete unittest suite. Passing tests establish deterministic code behavior for tested cases only; they do not establish live-data accuracy, predictive power, strategy profitability or production readiness.

## Release discipline

This implementation is delivered on a feature branch and must pass PR checks before review/merge. Any parameter or formula change requires versioning, tests and documented rationale. Do not silently change price basis, volume basis, exchange calendar, missing-data behavior or weighting policy.
