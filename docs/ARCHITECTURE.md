# FOQ-6 Architecture

## Design

FOQ-6 is a modular research and decision-support system. Each module should expose:
- purpose and scope;
- required inputs and acceptable sources;
- calculations, assumptions, and thresholds;
- outputs and confidence/limitations;
- dependencies on other modules;
- validation tests and version history.

## Analysis pipeline

1. Data intake and quality checks.
2. Macro, policy, geopolitical, and market regime assessment.
3. Business quality, growth, earnings, and ownership analysis.
4. Valuation and margin-of-safety assessment.
5. Price, volume, liquidity, and flow analysis.
6. Early signals, sentiment, and conditional bottom-fishing assessment.
7. Scenario probabilities, risk controls, and action plan.
8. Audit trail and post-analysis review.

## Decision output

Every full investment decision should conclude with exactly three scenarios whose probabilities sum to 100%:
- Base case;
- Upside case;
- Downside case.

Each scenario should include catalysts, observable triggers, invalidation conditions, and an action implication. Avoid false precision; probabilities must be justified by evidence and assumptions.

## Data integrity

Store data dictionaries and schemas separately from private datasets. Every observation should carry a source, observation time, retrieval time where available, units, and quality status. Never silently reconcile conflicting data.

## Shared interfaces and testing

All modules use the canonical data contract in `DATA_DICTIONARY.md` and the interface registry in `MODULE_INTERFACES.md`. Regression requirements are defined in `tests/TEST_PLAN.md` and `tests/TEST_CASES.md`; synthetic smoke tests can be run with `python -m unittest discover -s tests -p 'test_*.py'`. Test success is not evidence of investment profitability.


## Cross-module dependency policy (v0.2)

The dependency graph is a directed acyclic graph (DAG). A module may consume an upstream output, but an upstream module must never consume the downstream module's derived decision state.

Canonical dependency order:

1. Raw/normalized data and security master.
2. PM-09 validates identity, timestamps, units, source provenance, price basis and lineage.
3. PM-05 defines market/sector context; PM-06 defines ownership and institutional-flow evidence.
4. SI, MRD and CIE independently produce their bounded outputs:
   - SI: claim verification, sentiment and event-reaction observations.
   - MRD: macro/liquidity/concentration regime, **Market Breadth** (advancing/declining/unchanged counts and sector-level breadth/rotation) and Ex-Vingroup analytical reference.
   - CIE: technical indicators, **Technical Breadth** (constituent percentages/counts above MA9/21/50/200), volume profile and descriptive chart state.
5. ESI consumes validated observations and SI/MRD/CIE/PM-06 outputs to form early hypotheses.
6. BFI consumes ESI and the fundamental, valuation, technical, market, flow, portfolio-risk and QA evidence to assess bottom-fishing eligibility.
7. PM-01 integrates specialist outputs and the eligible BFI assessment into the final cross-layer investment view.
8. PM-07 consumes the integrated assessment and BFI eligibility result to translate it into portfolio implementation; PM-04 validates quantitative models, thresholds and calibration claims.

Hard dependency rules:
- SI MUST NOT depend on MRD or CIE.
- MRD MUST NOT depend on CIE or PM-05 derived regime outputs. It owns Market Breadth from PM-09 validated market observations; it may display CIE Technical Breadth as a downstream consumer without recalculation. It may also consume PM-06 flow records and SI claim-verification metadata.
- CIE MUST NOT depend on MRD, ESI or BFI. It owns Technical Breadth (constituent percentages/counts above moving averages) and may consume PM-03 definitions, PM-05 benchmark/universe definitions, PM-06 separately labeled flow observations and PM-09 validated market data. It does not own MRD's Market Breadth.
- ESI may consume SI, MRD and CIE outputs; those modules do not consume ESI.
- BFI may consume ESI/CIE/MRD outputs; none of those modules consumes BFI.
- PM-01 is an integration consumer and must not feed derived PM-01 decisions back into specialist modules.

The machine-readable graph is `docs/module_dependency_graph.json`. A cycle is a release-blocking architecture defect.
