# FOQ-6 Module Interfaces and Data Contracts

**Version:** 0.1-draft  
**Status:** Draft — pending user review

## 1. Shared contract

All modules consume normalized observations conforming to the canonical definitions in [DATA_DICTIONARY.md](DATA_DICTIONARY.md). Market observations use [market_observation.schema.json](../schemas/market_observation.schema.json); SI claim/event records use [si_claim_event.schema.json](../schemas/si_claim_event.schema.json). These are separate record contracts: observation `verification_status` describes source/data quality, while SI `claim_verification_status` describes claim verification.

Machine-readable SI item annotations use [si_sentiment_item.schema.json](../schemas/si_sentiment_item.schema.json), including separately retained q(j) component weights and rubric version. Machine-readable derived-output contracts: SI uses [si_output.schema.json](../schemas/si_output.schema.json), MRD uses [mrd_output.schema.json](../schemas/mrd_output.schema.json), and CIE uses [cie_output.schema.json](../schemas/cie_output.schema.json). All three share the execution envelope fields `module`, `status`, `as_of`, `output_version`, `calculation_version`, `data_lineage` and `quality_flags`; each payload schema is module-specific. `PASS`, `PASS_WITH_WARNING`, `BLOCKED`, `UNKNOWN` and `NOT_APPLICABLE` are execution statuses, not signal or claim-verification states.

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
| PM-05 | Validated index, constituent, breadth and sector definitions/data | Market/sector universe, benchmark and regime context | Stale or unverified universe/effective dates |
| MRD | PM-09 validated macro/market observations; PM-06 flow records; SI claim-verification metadata only | Macro/liquidity regime, **Market Breadth** / concentration context, official VN-Index and Ex-Vingroup analytical reference | Stale inputs, missing effective dates or unreproducible methodology |
| PM-01 | PM-05 context, PM-02 valuation, PM-03/06 evidence, earnings and macro inputs | Integrated six-layer assessment | Critical missing inputs must be disclosed |
| PM-02 | Financial statements, forecasts, capital structure, price | Fair-value range, buy zones, MoS, sensitivities | Material accounting/corporate-action gaps |
| PM-03 | Technical definitions and interpretation requirements | Technical requirements and interpretation guidance | Conflicting or undefined indicator semantics |
| CIE | PM-09 validated completed D1 OHLCV/calendar; PM-03 definitions; PM-05 benchmark/universe definitions; PM-06 separately identified flow records | MA, RS, **Technical Breadth**, A/D, CMF20, OBV, POC/VAH/VAL and descriptive chart states | Insufficient/misaligned observations or invalid OHLCV |
| PM-06 | Matched/negotiated trades, disclosures, ownership records | Flow classification, ownership changes, confidence | Unknown ownership stays unknown |
| ESI | PM-09 validated observations; PM-02 valuation/fundamental outputs; PM-03/05/06/08 evidence; SI/MRD/CIE outputs | Signal hypothesis, evidence lineage, qualitative confidence, confirmation/invalidation | PM-09, PM-02, PM-03, PM-05, PM-06, PM-08, SI, MRD, CIE | No direct buy authorization; no PM-01 or BFI dependency |
| PM-08 | Market/sector/company sentiment and valuation evidence | Contrarian thesis, counter-thesis, falsification | No action without counter-evidence |
| BFI | PM-02/05/06/08/09; ESI/CIE/MRD outputs; independently defined capital/risk plan | Gate-by-gate status, setup lifecycle state, conditional eligibility result | Any failed/unknown mandatory gate blocks QUALIFIED_SETUP; no PM-01/PM-07 input dependency |
| PM-07 | PM-01 integrated assessment, BFI eligibility, user-confirmed positions and risk limits | Position sizing, capital plan, monitor/exit rules | No margin by default; no mechanical averaging |
| PM-04 | Versioned datasets, feature definitions, labels, execution assumptions | Validation metrics, model card, calibration evidence | Leakage or invalid OOS design blocks model claims |

## 3. Cross-module handoff rules

1. PM-09 validation precedes decision-grade consumption; research may proceed with explicit warnings when non-critical gaps remain.
2. PM-05/MRD context is time-aligned to the security observation date.
3. PM-02 valuation and PM-01 earnings assumptions must use consistent fiscal periods and share counts.
4. PM-03/CIE and ESI use the same trading calendar and comparable price basis.
5. PM-06 flow outputs distinguish matched, negotiated, disclosed, registered and executed events.
6. ESI creates a hypothesis; PM-02/03/05/06/08 and specialist evidence investigate it; BFI applies independent mandatory gates. PM-01 consumes specialist outputs downstream.
7. BFI cannot mark QUALIFIED_SETUP if any mandatory gate is UNKNOWN, FAILED or blocked by a critical QA defect. PM-07 consumes BFI eligibility for portfolio implementation; it is not a BFI input.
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


## 6. Canonical interface contracts for SI, MRD and CIE (supersedes conflicting dependency rows above)

| Module | Required inputs | Canonical outputs | Direct dependencies | Must not depend on |
|---|---|---|---|---|
| SI | PM-09 validated source/time metadata; PM-05 security/sector taxonomy; PM-06 disclosed ownership-event records where relevant; attributable public/user-provided claims | Claim/event records validated by `si_claim_event.schema.json`, with separate data and claim verification states; target/topic sentiment; sample/coverage metadata; event reaction and confounder flags | PM-09, PM-05, PM-06 | MRD, CIE, ESI, BFI |
| MRD | PM-09 validated macro/FX/rates/commodity/index/constituent data; PM-06 flow records; SI verified/qualified event metadata | Metric freshness; macro/liquidity regime; **Market Breadth** and concentration context; official VN-Index comparison; Ex-Vingroup analytical reference with method/coverage/quality | PM-09, PM-06, SI (claim metadata only) | CIE, PM-05 derived regime, ESI, BFI |
| CIE | PM-09 validated completed D1 OHLCV and calendar; PM-03 technical definitions; PM-05 benchmark/universe definitions; PM-06 separately identified flow/ownership observations | MA, RS, A/D, CMF20, OBV, **Technical Breadth**, POC/VAH/VAL, event observations, early-warning/confirmation fields and descriptive chart state | PM-09, PM-03, PM-05, PM-06 | MRD, SI, ESI, BFI |
| ESI | PM-09 validated observations; PM-02 valuation/fundamental outputs; PM-03/05/06/08 evidence; SI/MRD/CIE outputs | Signal hypothesis, evidence lineage, qualitative evidence confidence, confirmation/invalidation | PM-09, PM-02, PM-03, PM-05, PM-06, PM-08, SI, MRD, CIE | PM-01 and BFI are downstream consumers; no feedback from BFI decision state |
| BFI | PM-02/05/06/08/09; ESI/CIE/MRD evidence; independently defined risk/capital plan | Gate-by-gate PASS/FAIL/UNKNOWN, setup lifecycle state, conditional eligibility result | PM-02, PM-05, PM-06, PM-08, PM-09, ESI, CIE, MRD | PM-01 and PM-07 are downstream consumers/portfolio integrators, not BFI inputs; no feedback into SI/MRD/CIE/ESI |

### 6.1 Canonical status model

Use the following common processing status for module/interface execution:
- `PASS`: required inputs and checks satisfy the contract.
- `PASS_WITH_WARNING`: usable with disclosed non-critical limitations.
- `BLOCKED`: critical input is missing, invalid, stale beyond its metric policy, or materially conflicted.
- `UNKNOWN`: evidence is insufficient to determine status; never coerce to PASS.
- `NOT_APPLICABLE`: module is not relevant to the task.

These execution statuses are distinct from SI's `claim_verification_status`, observation `verification_status`, and CIE/ESI descriptive signal states. Do not place all status types in one enum.

### 6.2 BFI state-transition contract

- `SETUP_DEVELOPING`: business-integrity and valuation/MoS gates are PASS; risk/capital plan is defined; supply-pressure evidence is improving but confirmation is incomplete. This state is a research/watch state, not trade authorization.
- `QUALIFIED_SETUP`: every mandatory BFI gate A–E is PASS with sufficient, traceable evidence and no critical PM-09 defect. Any mandatory gate `UNKNOWN`, `FAIL` or `BLOCKED` prevents qualification.
- CIE `BULLISH_CONFIRMATION` is not a universal hard prerequisite. BFI may qualify only when its Gate B is independently supported by sufficient non-duplicative evidence and a documented risk/invalidation plan; a CIE early-warning state alone is insufficient.
- Neither `SETUP_DEVELOPING` nor `QUALIFIED_SETUP` is a buy order. PM-07 applies portfolio sizing/risk controls; user approval remains controlling.


### 6.3 Dependency graph is authoritative

`docs/module_dependency_graph.json` is the machine-readable source of truth for direct module dependencies. Where the initial registry table above conflicts with the canonical contracts in section 6 or the graph, sections 6 and the graph prevail. In particular:
- ESI does not depend on PM-01; PM-01 is a downstream integrator.
- BFI does not depend on PM-01 or PM-07. BFI evaluates its own capital/risk-plan gate; PM-07 consumes the BFI eligibility result to implement portfolio sizing.
- PM-01 consumes specialist outputs after they are produced and does not feed its integrated decision back into ESI/BFI.
