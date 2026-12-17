# FOQ-6 Test Plan

**Version:** 0.2-draft  
**Status:** Draft — pending user review  
**Test philosophy:** Test deterministic data rules and decision guardrails before evaluating strategy performance. Passing these tests does not prove profitability.

## 1. Test layers

1. **Schema tests:** required fields, types, enums, date/time formats, null handling.
2. **Normalization tests:** units, timezone, price basis, duplicate handling, security identity and effective dates.
3. **Source/provenance tests:** source class, retrieval timestamp, verification status, lineage and conflict preservation.
4. **Calculation tests:** OHLCV sanity, returns, corporate-action adjustments, indicator windows and probability sums.
5. **Module contract tests:** inputs/outputs and mandatory dependencies across PM-00 to PM-09, ESI and BFI.
6. **Decision-safety tests:** no buy signal from ESI alone; BFI mandatory gates; no unsupported accumulation inference; no margin default.
7. **Quant research tests:** chronological split, no look-ahead leakage, no survivorship leakage, walk-forward/OOS separation and realistic costs.
8. **SI tests:** source-tier classification, verification lifecycle, duplicate syndication handling, chronology, evidence independence and event-reaction alignment.
9. **MRD tests:** metric freshness, frequency alignment, FX/commodity basis, OMO net-flow arithmetic, matched/negotiated separation and ex-Vingroup proxy labeling.
10. **CIE tests:** MA warm-up, aligned RS windows, indicator null handling, volume-profile granularity, price-basis consistency and warning/confirmation separation.
11. **Regression tests:** previously fixed issues remain fixed after prompt/schema/module updates.

## 2. Severity and release gates

- **P0 / Critical:** identity, price/date basis, leakage, missing critical risk gate, fabricated data or unsupported trade attribution. Any P0 failure blocks release.
- **P1 / Major:** unresolved source conflict, invalid scenario probability, unit/time mismatch, missing mandatory evidence. Blocks a decision-grade report; may allow research-only output with warning.
- **P2 / Minor:** non-critical formatting or metadata omission. Record and fix without necessarily blocking research.

Release gate: all P0 tests pass; all P1 tests pass or have documented, user-visible limitations; schema validation succeeds; test fixtures and expected results are versioned.

## 3. Deterministic guardrail implementation

The standard-library helper module `foq6/decision_guards.py` implements narrow, deterministic checks:

- Bear/Base/Bull probability keys, numeric bounds and sum-to-one validation.
- Margin-of-safety arithmetic using (fair value − current price) / fair value.
- BFI qualification only when every mandatory gate explicitly equals PASS.
- ESI numeric probability permission only when a calibration-validation flag is explicitly true.
- Negotiated activity remains unattributed unless counterparty and ownership-change evidence are both verified.
- Feature availability timestamps must be no later than the decision timestamp.
- Train, validation and test boundaries must be strictly chronological and non-overlapping.
- Price series must use one explicit, consistent price basis.

These functions validate supplied metadata and report structure; they do not infer business quality, verify source documents, calibrate a model, or authorize a trade.

## 4. Test execution record

For each run record: run_id, date/time, commit SHA, schema version, test IDs, pass/fail/blocked, actual result, expected result, severity, defect link, reviewer and notes.

The CI workflow executes schema validation plus the unittest suite. Record the GitHub Actions run URL, commit SHA, conclusion and timestamp only after GitHub reports a completed run.

## 5. SI/MRD/CIE contract tests

The current documented acceptance catalogue extends through **T-119**. T-106–T-119 cover timezone enforcement, q(j) component arithmetic, OMO settlement/maturity accounting and output completeness, SMA missing-session behavior and deterministic Volume Profile tie-breaking. These are documented acceptance cases; only checks implemented in the automated suite and CI are counted as executed. The SI q(j) fixture is validated both structurally and by explicit product arithmetic in CI. SI claim/event fixtures are additionally checked against the IANA timezone database and timestamp-offset consistency. MRD OMO flow arithmetic and closing-stock reconciliation are checked by deterministic regression tests. CIE output schemas require all canonical indicator keys, using explicit nulls for unavailable values.

The v1 specifications introduce deterministic acceptance checks before live data integration:
- SI must retain source class, verification state and timezone-aware chronology; repeated copies do not count as independent sources; sentiment polarity is separate from claim verification; aggregate scores disclose formula/target/window/half-life/sample/coverage; ambiguous content abstains; model annotations are versioned and audited; event returns use aligned sessions and explicit benchmarks.
- MRD must preserve metric units, frequency, freshness, quote/contract basis, gross versus net OMO flows, matched versus negotiated liquidity, and reproducible ex-Vingroup methodology. Ex-Vingroup tests must verify effective-dated membership/weights, prior-close weights, re-normalization to 100%, no look-ahead, corporate-action consistency, missing-weight coverage, chained returns and proxy labeling.
- CIE must disclose SMA/MA variant, warm-up and missing-session policy, slope lookback/endpoints, point-in-time breadth universe/coverage, aligned RS dates and price basis, A/D/CMF20/OBV formulas/seeds/volume basis, invalid-OHLC and zero-denominator handling, profile binning/value-area tie-breaks, and versioned breakout/retest/acceptance rules. D1-only volume profiles are approximate; early warning and confirmation remain separate; correlated indicators cannot be counted as independent confirmation. Thresholds are research parameters until PM-04 validation.
- Any unverified or materially stale input must propagate a warning or block decision-grade output.

## 6. Non-goals

- These tests do not validate current market prices.
- These tests do not establish that a signal has predictive power.
- These tests do not certify a trading strategy or guarantee returns.
- Statistical thresholds require sector/regime-aware calibration under PM-04.

## 7. GitHub Actions automation

Workflow: `.github/workflows/foq6-ci.yml`

Triggers:
- Push to `main` when relevant modules, docs, schemas, tests, prompts, test requirements or workflow files change.
- Pull request targeting `main`.
- Manual `workflow_dispatch` from the GitHub Actions interface.

Automated job:
1. Checkout source.
2. Set up Python 3.12.
3. Install `requirements-test.txt`.
4. Parse every `schemas/*.schema.json`, check each against JSON Schema Draft 2020-12, validate market-observation fixtures, and validate SI/MRD/CIE derived-output fixtures against their respective output schemas.
5. Run JSON Schema Draft 2020-12 validation and unittest regression checks.

Required branch-protection configuration (repository owner action):
- Require the **Schema and regression tests** check before merging pull requests.
- Require pull requests for protected-branch changes if desired.
- Do not enable bypass for routine contributors unless intentionally approved.
