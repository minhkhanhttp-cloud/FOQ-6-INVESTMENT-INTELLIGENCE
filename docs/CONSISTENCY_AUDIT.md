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
