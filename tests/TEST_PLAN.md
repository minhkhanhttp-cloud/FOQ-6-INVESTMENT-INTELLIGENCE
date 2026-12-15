# FOQ-6 Test Plan

**Version:** 0.1-draft  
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
8. **Regression tests:** previously fixed issues remain fixed after prompt/schema/module updates.

## 2. Severity and release gates

- **P0 / Critical:** identity, price/date basis, leakage, missing critical risk gate, fabricated data or unsupported trade attribution. Any P0 failure blocks release.
- **P1 / Major:** unresolved source conflict, invalid scenario probability, unit/time mismatch, missing mandatory evidence. Blocks a decision-grade report; may allow research-only output with warning.
- **P2 / Minor:** non-critical formatting or metadata omission. Record and fix without necessarily blocking research.

Release gate: all P0 tests pass; all P1 tests pass or have documented, user-visible limitations; schema validation succeeds; test fixtures and expected results are versioned.

## 3. Test execution record

For each run record: run_id, date/time, commit SHA, schema version, test IDs, pass/fail/blocked, actual result, expected result, severity, defect link, reviewer and notes.

## 4. Non-goals

- These tests do not validate current market prices.
- These tests do not establish that a signal has predictive power.
- These tests do not certify a trading strategy or guarantee returns.
- Statistical thresholds require sector/regime-aware calibration under PM-04.

## 5. GitHub Actions automation

Workflow: `.github/workflows/foq6-ci.yml`

Triggers:
- Push to `main` when relevant modules, docs, schemas, tests, prompts, test requirements or workflow files change.
- Pull request targeting `main`.
- Manual `workflow_dispatch` from the GitHub Actions interface.

Automated job:
1. Checkout source.
2. Set up Python 3.12.
3. Install `requirements-test.txt`.
4. Parse the canonical schema and synthetic fixture as JSON.
5. Run JSON Schema Draft 2020-12 validation and unittest regression checks.

Required branch-protection configuration (repository owner action):
- Require the **Schema and regression tests** check before merging pull requests.
- Require pull requests for protected-branch changes if desired.
- Do not enable bypass for routine contributors unless intentionally approved.

The workflow file being committed does not itself prove a run passed. Record the actual GitHub Actions run URL, commit SHA, conclusion and timestamp in the test execution record after GitHub reports a completed run.
