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


## Phase 0.2A — deterministic ingestion and output integration

**Status:** Merged to `main` via PR #5; post-merge CI PASS.

- Added offline raw-capture, normalization, conflict-grouping, effective-dated reference-data, input-snapshot, run-manifest, module output-envelope and synthetic pipeline components under `foq6/ingestion/`.
- Raw payload hashes use SHA-256 over exact bytes; each retrieval has a UUID capture ID. STORED/REFERENCE_ONLY references require a caller-supplied reader to retrieve and byte-compare the referenced payload before acceptance. This verifies retrievability at capture time, not future retention. Normalization performs no unit/currency/timezone conversion or identity inference.
- Reference-data lookups are point-in-time and return explicit UNKNOWN/STALE/CONFLICTED states for missing, stale or overlapping records. Calendar gaps are not forward-filled.
- Added synthetic fixtures and regression tests for symbol changes, corporate-action RAW/ADJUSTED price separation, stale/conflicted observations, missing units/market, calendar gaps, immutable capture lineage, snapshots, manifests, output schemas and conservative status aggregation.
- Added schema-validated SI/MRD/CIE output builders. If an existing module schema cannot express unavailable required values without fabricated zeros or identities, the run is BLOCKED and no module output is emitted.
- No provider adapters, network access, broker credentials, scheduled refresh, persistent production store or order execution are included.

See [PHASE_0_2A_IMPLEMENTATION.md](PHASE_0_2A_IMPLEMENTATION.md) for details and known schema limitations.


## Phase 0.2B-0 — offline user-supplied file adapter

**Status:** Merged to `main` via PR #7; post-merge CI PASS. See [post-merge audit](PHASE_0_2B_0_POST_MERGE_AUDIT.md).

- Added a common acquisition result contract and explicit CSV/JSON parser configuration.
- Added `UserFileAdapter` with required canonical mapping, explicit encoding and CSV delimiter; JSON object input requires an explicit records key.
- Captures exact user file bytes through the Phase 0.2A raw-capture contract and records SHA-256, capture ID, parser/mapping versions and row lineage.
- CSV values remain strings; JSON values retain their supplied scalar types. No implicit numeric/date/unit/currency/timezone conversion.
- Malformed, ambiguous, unmapped and duplicate-ID rows are quarantined; all original bytes remain represented by the raw capture.
- An optional, explicitly configured age threshold marks observations STALE without changing source values.
- Acquisition states remain separate from observation verification and module calculation states.
- No network/provider, broker, credentials, schedule, cache, production database or trading path.

See [PHASE_0_2B_0_IMPLEMENTATION.md](PHASE_0_2B_0_IMPLEMENTATION.md).

## Phase 0.2B-1 — external provider onboarding

**Status:** Provider-specific qualification only; no provider access method, retention policy or live adapter is approved.

- Vietstock Finance qualification remains a separate proposal tracked in PR #9; no implementation is authorized.
- SSI MCP is the user's preferred primary provider. A separate qualification dossier records documented product capabilities, limitations, ChatGPT connection caveats, pilot instruments (VIB, DPM, PVT and VNINDEX), field-level qualification, reconciliation and unresolved retention rights.
- No SSI network adapter, persistent raw-data storage, scheduled acquisition or production integration is implemented or authorized.

See [PHASE_0_2B_1_PROVIDER_ONBOARDING_SPEC.md](PHASE_0_2B_1_PROVIDER_ONBOARDING_SPEC.md) and [PHASE_0_2B_1A_SSI_PROVIDER_QUALIFICATION.md](PHASE_0_2B_1A_SSI_PROVIDER_QUALIFICATION.md).