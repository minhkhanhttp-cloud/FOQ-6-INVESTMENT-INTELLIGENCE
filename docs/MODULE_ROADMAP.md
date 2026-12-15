# Module Roadmap

| ID | Module | Initial scope | Status |
|---|---|---|---|
| PM-00 | Master Control | Governance, evidence rules, data protocol, workflow, approval control | Draft v1.0 — pending user review |
| PM-01 | FOQ-6 Intelligence | Six-layer integrated forward-looking analysis and cross-cutting intelligence | Draft v1.0 — pending user review |
| PM-02 | Valuation Engine | Method selection, fair value, decision zones, margin of safety | Draft v1.0 — pending user review |
| PM-03 | Technical Intelligence | Trend, momentum, volume, POC and market structure | Draft v1.0 — pending user review |
| PM-04 | Quant Intelligence | Model design, validation, bias control and backtesting | Draft v1.0 — pending user review |
| PM-05 | Market Intelligence | VN-Index, breadth, sector rotation and index concentration | Draft v1.0 — pending user review |
| PM-06 | Institutional Flow | Foreign, fund, insider, major-holder and negotiated-flow analysis | Draft v1.0 — pending user review |
| PM-07 | Portfolio Intelligence | Position sizing, concentration, risk budgets and implementation | Draft v1.0 — pending user review |
| PM-08 | Contrarian Intelligence | Crowd positioning, mispricing and thesis falsification | Draft v1.0 — pending user review |
| PM-09 | Quality Assurance | Data QA, source reconciliation and analytical validation | Draft v1.0 — pending user review |
| ESI | Early Signal Intelligence | Emerging price, supply/demand, relative-strength and flow changes | Draft v1.0 — pending user review |
| BFI | Bottom Fishing Intelligence | Conditional bottom-fishing filter combining business value, ESI and margin of safety | Draft v1.0 — pending user review |
| SI | Sentiment & Rumor Intelligence | HOSE-wide source classification, verification, narrative velocity and market reaction | Draft v1.0 — pending user review |
| MRD | Macro Risk Dashboard | Global/domestic macro, liquidity, flows, breadth and actual/ex-Vingroup index context | Draft v1.0 — pending user review |
| CIE | Chart Intelligence Engine | D1 trend, breadth, RS, volume, A/D, CMF20, OBV and volume profile | Draft v1.0 — pending user review |
| QL | Quantum Lite | Lightweight probabilistic research experiments | Validation pending |
| GOV-QA | Consistency Audit | Cross-module conflicts, severity and release criteria | Draft v0.1 — pending user review |
| DATA | Canonical Data Dictionary & Schema | Common observation fields, units, provenance and lineage | Draft v0.1 — pending user review |
| IFACE | Module Interfaces | Inputs/outputs, dependencies and status propagation | Draft v0.1 — pending user review |
| TEST | FOQ-6 Regression Suite | Test plan, cases, synthetic fixtures and runnable tests | Draft v0.2 — pending user review |

## Build sequence
1. Review and approve the PM-00 through PM-09 core module drafts and ESI/BFI drafts.
2. Complete Final Acceptance Review for SI, MRD and CIE v1.0 specifications; after explicit user approval, implement deterministic contracts and calculations.
3. Keep Quantum Lite and the VN-Index Cycle Prediction Model as separate research tracks unless integration is explicitly approved.
4. Run cross-module consistency and QA review before freezing a release.
5. Adopt the canonical data contract and module interface registry after review.
6. Execute P0/P1 regression tests before any decision-grade release.
7. Do not mark any draft as approved without explicit user confirmation.
