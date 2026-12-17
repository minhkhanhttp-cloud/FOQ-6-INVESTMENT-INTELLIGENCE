# Changelog

All notable framework and repository changes are recorded here.

## [Unreleased]
- Added Phase 0.2B-1C-SSI access and data-rights qualification: current ChatGPT custom-MCP eligibility, access-path matrix, raw/derived/retention/backtesting/bulk-use clarification matrix, questions for SSI and an unsent support-request draft.
- Updated implementation status and approval register to keep PR #12 as a mapping proposal and track PR #13 as a separate access/data-rights gate. No response-schema freeze or parser implementation is authorized.
- Recorded that public read-only/free MCP availability does not by itself establish durable retention, systematic historical use, derived-data or redistribution rights.
- Recorded that the current ChatGPT Free route is not supported by OpenAI's published custom-MCP availability; no SSI MCP tool is connected and no live SSI request or payload capture was made.
- Recorded the user's preference for SSI MCP as FOQ-6's primary market-data provider, conditional on field-level qualification and freshness.
- Added the Phase 0.2B-1A-SSI qualification dossier covering official capabilities, documented limits, ChatGPT connection feasibility, VIB/DPM/PVT/VNINDEX pilot scope, data semantics, reconciliation and unresolved retention rights.
- Updated README and data-governance source hierarchy. No SSI adapter, network acquisition, persistent raw-data retention or production integration is authorized.

## [0.11.0] - 2026-12-15
- Approved and merged the Phase 0.2B read-only source-adapter specification via PR #6.
- Implemented Phase 0.2B-0 offline user-supplied CSV/JSON ingestion with explicit field mapping, immutable raw capture/hash, source-row lineage, quarantine, acquisition states, deterministic replay and optional explicit staleness threshold.
- No external provider, broker, credentials, network access, scheduled refresh, production persistence or trading automation is included.

## [0.10.0] - 2026-12-15
- Hardened SI claim/event timezone validation with IANA identifier syntax plus runtime zone database and offset-consistency regression checks.
- Extended MRD OMO accounting with a separately recorded early principal repayment field, net impulse arithmetic and closing-stock reconciliation.
- Tightened CIE output schema to require explicit canonical MA, RS, A/D, CMF20, OBV and Volume Profile keys; unavailable indicators use explicit nulls and field-level status.
- Added synthetic SI claim/event fixture and acceptance cases T-114–T-119. SI, MRD and CIE v1.0 were formally accepted by the user on 2026-12-15 and merged via PR #2. The first deterministic calculation-engine implementation is tracked separately; no live-data integration or production-readiness claim is implied.

## [0.9.0] - 2026-12-15
- Added a dedicated SI per-item annotation schema and synthetic q(j) fixture with deterministic product validation.
- Extended MRD output contract with explicit OMO settled-flow fields and outstanding-stock reconciliation.
- Tightened SI chronology and sentiment inclusion weights; added a reproducible q(j) rubric and required timezone field.
- Formalized settled OMO net-liquidity arithmetic and stock/flow reconciliation; defined CIE missing-session SMA behavior and deterministic volume-profile tie/overshoot rules.
- Added machine-readable SI/MRD/CIE output schemas with shared execution envelope and field-level missing/blocked reasons.
- Expanded documented acceptance cases to T-111 and updated CI to validate every JSON Schema plus synthetic module-output fixtures. Changes remain draft pending user review; no approval or production calculation claim implied.

## [0.8.0] - 2026-12-15
- Added draft v1.0 specifications for SI (Sentiment & Rumor Intelligence), MRD (Macro Risk Dashboard) and CIE (Chart Intelligence Engine).
- SI defines HOSE-wide source classes, verification states, rumor lifecycle, materiality, narrative velocity and event-relative market-reaction measurement.
- MRD defines global/domestic macro, FX, commodities, SBV/OMO, interbank liquidity, HOSE internals and actual versus ex-Vingroup analytical benchmark requirements.
- CIE defines D1 MA9/21/50/200, breadth, RS 5/10/20, matched/negotiated volume, A/D, CMF20, OBV and transparent POC/VAH/VAL methodology.
- Updated roadmap, approval register and regression catalogue. All new specifications remain drafts pending user review; no approval implied.

## [0.7.0] - 2026-12-15
- Added deterministic FOQ-6 guardrail helpers for scenario probabilities, margin-of-safety arithmetic, BFI mandatory gates, ESI calibration permission, negotiated-flow attribution, temporal feature availability, chronological splits and backtest realism.
- Added focused regression tests and expanded the documented test catalogue from 30 to 38 cases.
- Updated README, test plan and approval register. All specifications and tests remain drafts pending user review.

## [0.6.0] - 2026-12-15
- Added cross-module consistency audit, canonical data dictionary, JSON Schema observation contract, module interface registry, regression test plan/cases, synthetic fixtures and runnable Python smoke tests.
- Recorded key unresolved issues: HNX transition effective date requires official verification; ESI confidence must not be presented as calibrated probability without PM-04 validation; scenario labels/order standardized as Bear/Base/Bull.
- All new artifacts remain drafts pending user review.

## [0.5.0] - 2026-12-15
- Added draft v1.0 specifications for ESI (Early Signal Intelligence) and BFI (Bottom Fishing Intelligence).
- Formalized ESI as an early-warning workflow with signal lifecycle, evidence quality, confirmation and invalidation rules.
- Formalized BFI as a multi-gate decision filter requiring business-value integrity, weakening selling pressure, valuation margin of safety, acceptable risk/reward, and a disciplined capital plan.
- Updated roadmap and approval register. Both specifications remain drafts pending user review.

## [0.4.0] - 2026-12-15
- Added draft v1.0 specifications for PM-03 Technical Intelligence, PM-04 Quant Intelligence, PM-05 Market Intelligence, PM-06 Institutional Flow, PM-07 Portfolio Intelligence, PM-08 Contrarian Intelligence, and PM-09 Quality Assurance.
- Updated the module roadmap and approval register.
- All PM-03 to PM-09 specifications are drafts pending user review.

## [0.3.0] - 2026-12-15
- Added draft v1.0 specifications for PM-00 Master Control, PM-01 FOQ-6 Intelligence, and PM-02 Valuation Engine.
- Updated the module roadmap to distinguish drafted modules from modules still awaiting specification.
- Recorded all three specifications as pending user review.

## [0.2.0] - 2026-12-15
- Added the user-approved PROMPT MASTER V1.0 as a Markdown reference under \`prompts/\`.
- Registered the import and documented that the original DOCX remains in the ChatGPT Library.
 
## [0.1.0] - 2026-12-15
- Initialized repository structure and project overview.
