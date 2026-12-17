# Approval Register

| Date | Item | Version | Status | Notes |
|---|---|---:|---|---|
| 2026-12-15 | Repository bootstrap and initial structure | 0.1.0 | Created | Repository initialized; detailed specifications require review and approval. |
| 2026-12-15 | PROMPT MASTER – INVESTMENT INTELLIGENCE LIBRARY | V1.0 | Imported as Markdown reference | Transcribed from user's DOCX source; original DOCX remains in ChatGPT Library. |
| 2026-12-15 | PM-00 — Master Control | 1.0-draft | Pending user review | Governance, evidence standards, data confirmation, risk controls, workflow and approval protocol. |
| 2026-12-15 | PM-01 — FOQ-6 Intelligence | 1.0-draft | Pending user review | Six analytical layers and cross-cutting intelligence integration. |
| 2026-12-15 | PM-02 — Valuation Engine | 1.0-draft | Pending user review | Method selection, fair-value range, decision zones, margin of safety and sensitivity. |
| 2026-12-15 | PM-03 — Technical Intelligence | 1.0-draft | Pending user review | D1 trend, moving averages, relative strength, volume/flow and volume profile. |
| 2026-12-15 | PM-04 — Quant Intelligence | 1.0-draft | Pending user review | Research design, bias controls, chronological/OOS validation and backtest realism. |
| 2026-12-15 | PM-05 — Market Intelligence | 1.0-draft | Pending user review | Market regime, breadth, liquidity, sector rotation and ex-Vingroup reference rules. |
| 2026-12-15 | PM-06 — Institutional Flow | 1.0-draft | Pending user review | Matched/negotiated distinction, foreign/fund/insider/major-holder activity. |
| 2026-12-15 | PM-07 — Portfolio Intelligence | 1.0-draft | Pending user review | Portfolio snapshot, risk budget, core/tactical separation, deployment and exit discipline. |
| 2026-12-15 | PM-08 — Contrarian Intelligence | 1.0-draft | Pending user review | Sentiment diagnosis, mispricing hypothesis, counter-thesis and falsification. |
| 2026-12-15 | PM-09 — Quality Assurance | 1.0-draft | Pending user review | Data QA, source reconciliation, calculation QA and severity controls. |
| 2026-12-15 | ESI — Early Signal Intelligence | 1.0-draft | Pending user review | Signal families, evidence quality, confirmation/invalidation and BFI integration. |
| 2026-12-15 | BFI — Bottom Fishing Intelligence | 1.0-draft | Pending user review | Mandatory business, selling-pressure, valuation/MoS, risk/reward and capital-plan gates. |
| 2026-12-15 | SI — Sentiment & Rumor Intelligence | 1.0-draft | Pending user review | HOSE-wide source classes, verification lifecycle, rumor velocity, materiality and market reaction. |
| 2026-12-15 | MRD — Macro Risk Dashboard | 1.0-draft | Pending user review | DXY, USD/VND, US 10Y, Brent, interbank/SBV/OMO, HOSE liquidity/breadth/foreign flows and ex-Vingroup proxy. |
| 2026-12-15 | CIE — Chart Intelligence Engine | 1.0-draft | Pending user review | D1 MA9/21/50/200, breadth, RS 5/10/20, A/D, CMF20, OBV and volume profile. |
| 2026-12-15 | FOQ-6 consistency audit | 0.1-draft | Pending user review | Records cross-module findings and severity; HNX effective date remains subject to official verification. |
| 2026-12-15 | Canonical data dictionary and JSON Schema | 0.1-draft | Pending user review | Common identity, timestamp, unit, adjustment, provenance, quality and lineage fields. |
| 2026-12-15 | Module interface registry | 0.1-draft | Pending user review | Module inputs/outputs, dependencies, status propagation and decision-safety invariants. |
| 2026-12-15 | FOQ-6 regression test suite | 0.2-draft | Pending user review | 119 documented acceptance cases; SI/MRD/CIE output schemas and deterministic contract tests, synthetic fixtures, schema checks and deterministic guardrail tests. |
| 2026-12-15 | Phase 0.2B approved read-only source adapter specification | 0.1 | Approved | User explicitly approved and authorized merge via PR #6; only Phase 0.2B-0 is authorized for implementation. Phase 0.2B-1 requires separate source-specific approval. |
| 2026-12-15 | Phase 0.2B-0 offline user-supplied CSV/JSON adapter | 0.1.0 | Merged to main; post-merge CI PASS | PR #7 merged at `fd64ca8`; offline only; exact-byte hash, explicit mapping, quarantine and row lineage. Durability limitations recorded in the post-merge audit. |
| 2026-12-15 | Phase 0.2B-0 post-merge acceptance audit | 0.1-draft | Draft — pending user review | Confirms PR #7 and CI; records raw-capture durability, future-dated observation and documentation-drift findings. |
| 2026-12-15 | Phase 0.2B-1 external provider onboarding specification | 0.1-proposal | Draft — pending user review and source-specific approval | Vietstock qualification is tracked separately in PR #9; no access method, retention policy or live adapter approved. |
| 2026-12-17 | SSI MCP source-priority decision | 0.1 | User preference recorded; technical qualification pending | User selected SSI MCP as FOQ-6's preferred primary market-data provider based on trust in its data. This is not approval for persistent retention, adapter implementation or production acquisition. |
| 2026-12-17 | Phase 0.2B-1A-SSI — SSI MCP provider qualification dossier | 0.1-proposal | Draft — pending user review and provider-specific approval | Records official MCP scope, documented tools and limits, ChatGPT connection caveats, VIB/DPM/PVT/VNINDEX pilot scope, field semantics, reconciliation, retention questions and no-adapter boundary. |
| 2026-12-17 | Phase 0.2B-1A — Multi-provider data qualification | 0.1 | Approved and merged to main | PR #14 squash-merged after explicit user approval and passing Schema and regression tests. Provider-neutral qualification only; no provider access or adapter authorized. |
| 2026-12-17 | MRD Ex-Vingroup deterministic calculation slice | 0.1-proposal | Draft — pending user review and CI | Provider-neutral one-session calculation; explicit weight re-normalization, strict missing-return handling, coverage reporting, method/return-basis labels and synthetic regression tests. No source ingestion, historical chaining or production data use. |
| 2026-12-17 | PM-02 deterministic valuation calculation contract | 0.1-proposal | Draft — pending explicit user review and approval | PR #16 proposes forward P/E, stable-state justified P/B, MoS, buy-zone ceiling and three-scenario arithmetic. No calculation code or provider access authorized. |

**Approval rule:** A draft becomes approved only after the user explicitly confirms that version. Repository commits record implementation, not user approval.
