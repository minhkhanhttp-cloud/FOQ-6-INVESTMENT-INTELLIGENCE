# FOQ-6 – Investment Intelligence System

> A modular, forward-looking investment research and decision-support framework, initially focused on the Vietnamese equity market.

## Mission

FOQ-6 is designed to evaluate what the market may be pricing in, what could change over the next 4–8 quarters, and whether the current price offers an adequate margin of safety. It combines fundamental, valuation, technical, flow, macro, geopolitical, policy, sentiment, and risk analysis.

FOQ-6 is a decision-support framework, not an automated trading system or a guarantee of investment returns.

## Core principles

1. **Forward-looking:** price may anticipate reported financial results.
2. **Evidence before opinion:** distinguish verified facts, estimates, market interpretation, and unverified rumors.
3. **Valuation discipline:** estimate fair value, a buy zone, downside risk, and margin of safety.
4. **Risk first:** assess liquidity, volatility, concentration, drawdown, and invalidation conditions.
5. **Contrarian, but conditional:** investigate mispricing without assuming every decline is an opportunity.
6. **Traceability:** record sources, timestamps, assumptions, model versions, and changes.

## Intelligence architecture

| Module | Purpose |
|---|---|
| Macro, Geopolitics & Policy | Monitor global and domestic variables, policy shifts, and systemic risks. |
| Market Expectations & Growth Drivers | Identify expectations embedded in price and catalysts for change. |
| Earnings Forecasts | Assess the next 4–8 quarters and scenario assumptions. |
| Valuation & Margin of Safety | Estimate fair value, buy zones, and downside cases. |
| Cash Flow & Market Structure | Assess accumulation/distribution, liquidity, breadth, and participation. |
| Management & Ownership | Track leadership changes, insider activity, major shareholders, and funds. |
| Beta & Risk | Measure sensitivity to VN-Index and relevant sectors; connect risk to position sizing. |
| Early Signal Intelligence (ESI) | Detect emerging changes before full confirmation. |
| Bottom Fishing Intelligence (BFI) | Evaluate bottom-fishing setups using business value, selling pressure, valuation, and risk controls. |
| Chart Intelligence Engine | Analyze trend, moving averages, relative strength, volume, A/D, CMF, OBV, and POC/VAH/VAL. |
| Contrarian Intelligence | Test crowd sentiment, potential mispricing, and evidence against the contrarian thesis. |
| Sentiment & Rumor Intelligence | Classify official, market-reported, and unverified information; monitor reaction across HOSE sectors. |
| Macro Risk Dashboard | Track DXY, USD/VND, US 10Y, Brent, domestic rates/liquidity, foreign flows, market breadth, and VN-Index measures. |

## Vietnamese market benchmarks

- Track the actual VN-Index.
- Track a parallel VN-Index measure excluding the influence of Vin group constituents, with methodology and data limitations documented.
- Monitor HOSE breadth, liquidity, sector rotation, and foreign investor flows.
- Apply the exchange/universe rules that are valid on the analysis date; do not treat proposed or user-supplied market changes as official until verified.

## Standard analysis workflow

1. Define the ticker, investment horizon, position status, and decision to be made.
2. Collect current price, OHLCV, corporate actions, financial statements, and relevant indicators.
3. Record source and timestamp; flag missing, stale, or conflicting observations.
4. Present the input data for confirmation when material discrepancies may affect the result.
5. Run the relevant FOQ-6 modules and document assumptions.
6. Produce three probability-weighted scenarios totaling 100% when evidence supports defensible estimates; otherwise state that probabilities are not defensible.
7. State triggers, invalidation conditions, and action implications.

## Data-source policy

- Prefer SSI MCP as the primary provider for Vietnamese market data when the required field is available, fresh, and semantically qualified, reflecting the user's source preference. Cross-check material figures against official exchange disclosures and issuer filings; use Vietstock Finance as a supplementary comparison source and VNDirect/other qualified providers as secondary alternatives. Provider priority does not override official-source authority or field-level validation. See `docs/PHASE_0_2B_1A_SSI_PROVIDER_QUALIFICATION.md`.
- Use company financial statements and official disclosures for fundamentals and corporate actions.
- Clearly label user-provided observations, third-party estimates, model outputs, and unverified reports.
- Never fabricate prices, indicators, ownership figures, or source timestamps.

## Repository map

- `docs/` — framework specifications, governance, methodology, and operating procedures.
- `prompts/` — versioned master prompts and module prompts.
- `modules/` — module specifications and interfaces.
- `data/` — data dictionaries, schemas, and non-sensitive sample data only.
- `models/` — model designs, assumptions, validation, and test plans.
- `dashboards/` — dashboard specifications and metric definitions.
- `automation/` — automation designs and operational instructions.
- `schemas/` — canonical machine-readable data contracts.
- `foq6/` — deterministic data-quality checks, SI/MRD/CIE calculation engines, and the offline Phase 0.2B-0 user-file adapter; descriptive outputs, not trading signals.
- `tests/` — test plan, regression cases, synthetic fixtures and runnable tests.
- `docs/LOCAL_FIRST_RUNTIME_AND_STORAGE_BUDGET.md` — lightweight personal-computer deployment target, minimal dependencies, local storage tiers and disk/memory measurement gates.

## Governance and versioning

- Keep changes traceable through commits and the changelog.
- Give each prompt, module, and model an explicit version.
- Do not overwrite prior approved specifications without recording the change.
- Record approvals in `APPROVAL_REGISTER.md`.
- Do not commit broker credentials, API keys, account identifiers, personal data, or private trading records.

## Quality and data contracts

- Canonical observation definitions: `docs/DATA_DICTIONARY.md`.
- Module handoffs and blocking rules: `docs/MODULE_INTERFACES.md`.
- Machine-readable observation schema: `schemas/market_observation.schema.json`.
- Consistency findings: `docs/CONSISTENCY_AUDIT.md`.
- Regression plan and cases: `tests/TEST_PLAN.md` and `tests/TEST_CASES.md`.
- Runnable tests: `python -m unittest discover -s tests -p 'test_*.py' -v`.

For the Windows installation, update, backup, recovery and removal procedures, see `docs/WINDOWS_LOCAL_OPERATIONS.md`. The guide distinguishes repository code, the local Python environment, persistent user data and separately retained backups.

## Local deployment target

FOQ-6 is being kept local-first for single-user execution. The target is CPython 3.12 with a minimal dependency set (`requirements.txt`), standard-library calculations and no mandatory Docker/server/cloud service. Local databases, downloaded data and secrets are excluded from Git. See `docs/LOCAL_FIRST_RUNTIME_AND_STORAGE_BUDGET.md`; persistent provider-data storage remains disabled until the relevant rights are confirmed.

## Status

SI, MRD and CIE v1.0 specifications were accepted by the user and merged to `main` in PR #2. The deterministic SI/MRD/CIE calculation-engine slice and Phase 0.2A/0.2B-0 ingestion components are merged to `main`; see `docs/IMPLEMENTATION_STATUS.md` for implemented scope and limitations. External provider onboarding remains a separate proposal and is not yet approved. Other modules retain the approval state recorded in `APPROVAL_REGISTER.md`. Passing deterministic tests does not prove strategy profitability, predictive power, or live-market data accuracy.
