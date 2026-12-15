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
