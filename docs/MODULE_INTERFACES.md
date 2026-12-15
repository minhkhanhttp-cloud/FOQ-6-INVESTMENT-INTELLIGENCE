# FOQ-6 Module Interfaces and Data Contracts

**Version:** 0.1-draft  
**Status:** Draft — pending user review

## 1. Shared contract

All modules consume normalized observations conforming to the canonical definitions in [DATA_DICTIONARY.md](DATA_DICTIONARY.md) and, where applicable, [market_observation.schema.json](../schemas/market_observation.schema.json).

No module may silently:
- change ticker/security identity or exchange classification;
- convert units without recording the conversion;
- mix RAW and ADJUSTED price series;
- replace missing values with zero;
- discard conflicting source observations;
- infer a beneficial owner or transaction intent without evidence.

## 2. Interface registry

| Module | Primary inputs | Required outputs | Blocking dependency |
|---|---|---|---|
| PM-00 | User mandate, approval register, system state | Governance state, workflow, approval status | Explicit approval controls |
| PM-09 | Raw observations, source metadata, calculations | QA status, defects, lineage, reconciliations | Critical identity/time/unit/source errors |
| PM-05 / MRD | Validated index, constituent, breadth, sector, macro data | Regime, breadth, liquidity, concentration context | Stale or unverified universe/effective dates |
| PM-01 | PM-05 context, PM-02 valuation, PM-03/06 evidence, earnings and macro inputs | Integrated six-layer assessment | Critical missing inputs must be disclosed |
| PM-02 | Financial statements, forecasts, capital structure, price | Fair-value range, buy zones, MoS, sensitivities | Material accounting/corporate-action gaps |
| PM-03 / CIE | OHLCV, benchmark series, trading calendar | Trend, momentum, relative strength, volume profile | Insufficient/misaligned observations |
| PM-06 | Matched/negotiated trades, disclosures, ownership records | Flow classification, ownership changes, confidence | Unknown ownership stays unknown |
| ESI | Validated price/volume/flow/fundamental observations | Signal hypothesis, qualitative confidence, confirmation/invalidation | No direct buy authorization |
| PM-08 | Market/sector/company sentiment and valuation evidence | Contrarian thesis, counter-thesis, falsification | No action without counter-evidence |
| BFI | PM-01/02/05/06/07/08/09 plus ESI | Gate status, BFI status, conditional plan | Any failed mandatory gate blocks Qualified Setup |
| PM-07 | User-confirmed positions, risk limits, qualified setup | Position sizing, capital plan, monitor/exit rules | No margin by default; no mechanical averaging |
| PM-04 | Versioned datasets, feature definitions, labels, execution assumptions | Validation metrics, model card, calibration evidence | Leakage or invalid OOS design blocks model claims |

## 3. Cross-module handoff rules

1. PM-09 validation precedes decision-grade consumption; research may proceed with explicit warnings when non-critical gaps remain.
2. PM-05/MRD context is time-aligned to the security observation date.
3. PM-02 valuation and PM-01 earnings assumptions must use consistent fiscal periods and share counts.
4. PM-03/CIE and ESI use the same trading calendar and comparable price basis.
5. PM-06 flow outputs distinguish matched, negotiated, disclosed, registered and executed events.
6. ESI creates a hypothesis; PM-01/02/05/06/08 investigate it; BFI applies independent mandatory gates.
7. BFI cannot mark Qualified Setup if any mandatory gate is UNKNOWN, FAILED or blocked by a critical QA defect.
8. PM-07 is the only module translating a qualified setup into a portfolio implementation plan; user constraints remain controlling.
9. PM-04 alone governs claims that a quantitative threshold or probability is statistically calibrated.
10. Final report inherits the most restrictive material data-quality status among its critical inputs.

## 4. Status propagation

- **PASS:** evidence and required checks satisfy the contract.
- **PASS_WITH_WARNING:** usable with disclosed non-critical limitations.
- **BLOCKED:** critical input or mandatory gate is missing, invalid or conflicting.
- **NOT_APPLICABLE:** module is not relevant to the requested task.
- **UNKNOWN:** evidence is insufficient; never silently convert to PASS.

## 5. Decision safety invariants

- ESI signal ≠ buy signal.
- BFI Qualified Setup requires all mandatory gates.
- Negotiated volume ≠ accumulation.
- Rumor ≠ fact.
- Low valuation multiple ≠ undervaluation.
- A falling price ≠ weakening business or opportunity by itself.
- Model confidence ≠ calibrated probability.
- Repository commit ≠ user approval.
