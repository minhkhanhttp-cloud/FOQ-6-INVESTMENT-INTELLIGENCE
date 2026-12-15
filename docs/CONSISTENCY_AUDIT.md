# FOQ-6 System Consistency Audit

**Version:** 0.1-draft  
**Date:** 2026-12-15  
**Status:** Draft — pending user review  
**Scope:** Repository specifications available on the audit date; this is a documentary consistency review, not a live-data or investment-performance validation.

## 1. Executive result

The architecture is broadly coherent: PM-00 governs; PM-01 integrates the six analytical layers; PM-02 to PM-09 provide specialist capabilities; ESI detects early changes; BFI applies mandatory eligibility gates. The main gaps are interface formalization, common data contracts, explicit evidence-state handling, and executable regression coverage.

No module is promoted to approved by this audit.

## 2. Findings and required normalization

| ID | Severity | Finding | Resolution in this draft |
|---|---|---|---|
| AUD-01 | Major | HNX-to-HOSE transition date is inconsistent across the user's supplied context and the imported master prompt (24/12 vs 28/12/2026). | Treat the effective date as UNVERIFIED until an official exchange/regulator notice is checked. Store announcement date, effective date, source URL and verification timestamp separately. Never hard-code either date as fact. |
| AUD-02 | Major | The master prompt's ESI description mentions probability, while the ESI module correctly prohibits treating qualitative evidence scores as calibrated probabilities. | ESI emits qualitative confidence/evidence status by default. Numeric probabilities require a separately specified, calibrated and out-of-sample validated model under PM-04. |
| AUD-03 | Major | Scenario labels/order vary (positive/base/negative; bear/base/bull; base/upside/downside). | Canonical order: Bear, Base, Bull. Vietnamese labels: Tiêu cực, Cơ sở, Tích cực. When probabilities are defensible, they must sum to 100%. |
| AUD-04 | Major | Data fields are described in prose across modules but lack one shared observation contract. | Adopt the common data dictionary and JSON Schema in docs/DATA_DICTIONARY.md and schemas/market_observation.schema.json. |
| AUD-05 | Major | “Accumulation” can be inferred too readily from large volume or negotiated transactions unless evidence requirements are explicit. | Preserve matched/negotiated separation; require counterparty/ownership evidence before attributing accumulation or distribution. Unknown remains UNKNOWN, not neutral or accumulation. |
| AUD-06 | Major | Module dependencies are described but no common machine-readable test interface exists. | Add test IDs, expected outcomes, severity and traceability to modules in tests/TEST_PLAN.md and tests/TEST_CASES.md. |
| AUD-07 | Minor | Market universe and exchange classifications can become stale after regulatory/market-structure changes. | Use effective-dated security master records; never infer current exchange from an old ticker file. |
| AUD-08 | Minor | Ex-Vingroup VN-Index is a useful parallel reference but can be mistaken for an official index. | Label it “analytical reference / methodology-dependent”; publish formula, constituents, weights, corporate-action treatment and limitations. |

## 3. Canonical system interfaces

1. **PM-00** owns governance, approval state, evidence labels and user confirmation protocol.
2. **PM-09** validates raw and derived data before analytical consumption.
3. **PM-05/MRD** provide market regime, breadth, liquidity and sector context.
4. **PM-01** integrates six layers and cross-cutting intelligence.
5. **PM-02** produces valuation ranges and margin-of-safety outputs.
6. **PM-03/CIE** provide technical structure and price/volume evidence.
7. **PM-06** interprets ownership and institutional-flow evidence without unsupported attribution.
8. **ESI** raises early hypotheses and tracks confirmation/invalidation.
9. **PM-08** tests crowd/mispricing hypotheses and counter-evidence.
10. **BFI** evaluates mandatory eligibility gates; it cannot bypass critical failures.
11. **PM-07** translates an eligible decision into portfolio sizing and risk controls.
12. **PM-04** validates quantitative thresholds/models and any numeric probability claims.

## 4. Severity policy

- **Critical:** can reverse a decision, corrupt identity/date/price basis, create look-ahead leakage, or bypass a mandatory risk gate. Stop publication.
- **Major:** materially weakens confidence or prevents reproducibility. Qualify output and request data/verification.
- **Minor:** non-decision-critical documentation or presentation issue. Record and correct.

## 5. Exit criteria for system consistency

- Every module references the common data contract.
- All market observations carry identity, time, unit, source and adjustment basis.
- Unknown/missing/conflicting data remain explicit states.
- No numeric probability is emitted without a defensible basis.
- ESI cannot directly authorize a buy; BFI gates cannot be bypassed.
- No single unexplained negotiated trade is labeled accumulation.
- All critical test cases pass before a release is called regression-clean.
- Draft status remains pending until the user explicitly approves it.

## 6. Limitations

This audit checks documented specifications, not the truth of market events, the quality of external data feeds, or the profitability of strategies. The HNX transition date, current exchange universe, and any quantitative thresholds require authoritative verification and/or empirical validation.


## 7. Cross-module consistency audit — PR #2 revision

**Audit scope:** SI, MRD and CIE against PM-03, PM-05, PM-06, PM-09, ESI and BFI.  
**Disposition:** findings normalized in the PR branch; still Draft — pending user review.

| ID | Severity | Finding | Normalized rule / evidence |
|---|---|---|---|
| AUD-09 | P0 | Cyclic dependencies among SI/MRD/CIE/ESI/BFI | Introduce DAG in `docs/module_dependency_graph.json`; SI, MRD and CIE are independent producers; ESI then BFI consume their outputs. |
| AUD-10 | P0 | One verification enum was being used for both data quality and rumor truth | Keep observation `verification_status`; add separate SI `claim_verification_status`. |
| AUD-11 | P0 | SI/MRD/CIE interface contracts were incomplete | Add canonical inputs, outputs, direct dependencies and forbidden dependencies to Interface Registry. |
| AUD-12 | P0 | Ex-Vingroup formula notation was ambiguous/malformed | Correct normalized weighted-return formula; specify effective-dated weights, renormalization, return basis and missing-data behavior. |
| AUD-13 | P0 | Acceptance cases were documented but not all executable | Add architecture/schema contract tests now; indicator numerical engine tests remain a pre-production implementation gate. |
| AUD-14 | P1 | PM-03 and CIE both appeared to own technical calculations | CIE is sole calculation owner; PM-03 owns analytical requirements/interpretation. |
| AUD-15 | P1 | MRD/PM-05 overlapped in regime and market context | MRD owns macro/liquidity/concentration calculations; PM-05 consumes MRD context for market interpretation. |
| AUD-16 | P1 | PM-06/CIE could double-count negotiated volume | PM-06 owns ownership/transaction attribution; CIE default A/D, CMF20 and OBV use matched volume only. Negotiated volume remains separate. |
| AUD-17 | P1 | SI event reactions lacked a consistent abnormal-return contract | SI uses same-session aligned security and benchmark returns; `AR = R_security - R_benchmark` in percentage points. Sector-adjusted AR is separately reported when a valid sector benchmark exists. This is market-adjusted descriptive AR, not a beta-adjusted market model. |
| AUD-18 | P1 | BFI developing/qualified transition was ambiguous | SETUP_DEVELOPING is non-actionable while confirmation is incomplete; QUALIFIED_SETUP requires all mandatory gates PASS. CIE BULLISH_CONFIRMATION is not mandatory by itself, but CIE early warning alone cannot pass Gate B. |

### 7.1 Ex-Vingroup canonical formula

For session (t), with point-in-time constituent set (C_t), Vingroup subset (G_t), previous-close effective weights (w_{i,t-1}), and consistent constituent returns (r_{i,t}):

[
r_{exV,t} =
\frac{\sum_{i\in C_t\setminus G_t} w_{i,t-1}r_{i,t}}
{\sum_{i\in C_t\setminus G_t} w_{i,t-1}}
]

The denominator is the remaining non-Vingroup weight; the included weights are thereby re-normalized to 1.0. If the denominator is zero, or required material weights/returns/classifications are unavailable beyond the approved coverage policy, return unavailable and report the missing/excluded weight. Never substitute zero. Keep the official VN-Index return as published. Call the difference a performance gap unless exact index contribution can be reproduced.

### 7.2 SI event-reaction contract

For each event, align the security return and benchmark return to the same exchange sessions and price/return basis. `AR_N = R_security,N - R_benchmark,N` for event session and post-event windows +1/+3/+5 sessions. If publication is after close, on a holiday or during a halt, event session 0 is the next eligible session. Flag overlapping events and confounders. Do not claim causality; do not use beta-adjusted abnormal return unless separately validated by PM-04.

### 7.3 Release boundary

This revision does not claim that production calculations or predictive performance have been validated. Numerical unit/integration tests for actual SI sentiment aggregation, MRD weighted-return reconstruction, CIE indicators/profile, and SI event study remain mandatory when those calculation services are implemented. Current tests verify architecture, schema semantics and documented contracts only.
