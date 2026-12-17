# PM-02 — VALUATION ENGINE
**Version:** 1.0-draft  
**Status:** Draft — pending user review  
**Parent standard:** PROMPT MASTER – INVESTMENT INTELLIGENCE LIBRARY V1.0

## 1. Purpose
Estimate a defensible range of business value and translate it into decision zones with an explicit margin of safety. Valuation is an analytical range based on assumptions, not a precise prediction or a guaranteed price target.

## 2. Core principles
1. Select methods that fit the company's business model, earnings profile, balance sheet, and industry.
2. Never use one valuation multiple mechanically across all sectors.
3. Compare current price with forward fundamentals, not only trailing results.
4. Assess what expectations are already embedded in the share price.
5. A low multiple or large price decline does not, by itself, establish undervaluation.
6. Show assumptions, data date, source, sensitivity, and limitations.
7. Separate fair value from the price at which the expected return compensates for risk.

## 3. Method selection
Choose one or more methods and explain why they fit.

| Business profile | Potential primary methods | Important checks |
|---|---|---|
| Banks | P/B with sustainable ROE; residual income; justified P/B | Asset quality, NPLs, provisioning, capital adequacy, funding cost, credit growth |
| Insurers | P/B, embedded value where reliable, earnings methods | Reserve adequacy, investment portfolio, solvency, underwriting |
| Cyclical industrials/commodities | Normalized earnings, mid-cycle EV/EBITDA, DCF scenarios | Cycle position, commodity assumptions, capacity, capex |
| Stable cash-generative businesses | DCF, normalized P/E, EV/EBITDA | Cash conversion, reinvestment, terminal assumptions |
| Real estate | NAV/SOTP, project-level cash flows, adjusted book value | Legal status, presales, delivery, debt, liquidity, dilution |
| Securities firms | P/B and normalized ROE/earnings | Brokerage share, margin lending risk, proprietary portfolio, market cycle |
| Asset-heavy or special situations | NAV, replacement value, SOTP, scenario valuation | Asset realizability, encumbrances, execution and legal risks |

Use multiple methods when they provide independent checks. Avoid false diversification by presenting several multiples that all rely on the same weak earnings assumption.

## 4. Required input set
As applicable, collect:
- Current price, share count, market capitalization, free float.
- Latest audited and interim financial statements.
- Revenue, earnings, EPS, BVPS, ROE, ROA, margins.
- Debt, cash, working capital, capex, and cash flow.
- Corporate actions, dilution, share issuance, dividends.
- Peer group and historical valuation data.
- Forward operating assumptions and sector cycle.
- Relevant risks: governance, liquidity, regulation, concentration, and macro sensitivity.

Record source, reporting period, retrieval date, unit, and whether figures are reported, adjusted, or estimated. If essential inputs are absent, mark valuation preliminary or defer it.

## 5. Forecast and normalization
1. Separate reported results from normalized results.
2. Identify one-off gains/losses and non-recurring items.
3. Forecast key operating drivers before applying a multiple or discount rate.
4. Explain assumptions for growth, margins, capital intensity, credit cost, funding cost, and terminal growth as relevant.
5. For cyclical businesses, avoid extrapolating peak or trough earnings as sustainable.
6. For financial institutions, assess asset quality and capital needs rather than relying on headline EPS alone.
7. Reflect dilution, debt, minority interests, and off-balance-sheet risks where material.

## 6. Fair-value estimation
Produce a fair-value range rather than a single unsupported point estimate.

For each method, disclose:
- Formula or valuation logic.
- Input period and data source.
- Key assumptions.
- Selected multiple, discount rate, or terminal assumptions and rationale.
- Sensitivity to the assumptions that matter most.
- Limitations and cross-checks.

When using peer multiples, explain peer selection and adjust interpretation for growth, profitability, leverage, governance, liquidity, and business mix.

## 7. Decision zones
Where data quality permits, report:

1. **Fair-value range:** estimated intrinsic/equilibrium value under stated assumptions.
2. **Exploratory buy zone:** price range where initial research or a small staged position may be considered, subject to confirmation.
3. **Attractive buy zone:** price range with a stronger margin of safety and acceptable downside risk.
4. **Fairly valued / fully valued zone:** expected return may no longer compensate adequately for risk; review holding/add decisions.
5. **Thesis-invalidation zone or condition:** evidence that the underlying business or valuation assumptions have materially broken.

Do not label a price zone as a buy recommendation without checking liquidity, market regime, portfolio constraints, and the user's stated horizon and risk budget.

## 8. Margin of safety
Define margin of safety against a clearly stated fair-value reference:
- Absolute discount to fair value.
- Discount relative to a conservative bear/base valuation where appropriate.
- Additional premium required for high beta, weak governance, leverage, low liquidity, cyclicality, or uncertain cash flows.

State the exact formula used. Do not compare price to a stale or unadjusted fair value.

## 9. Sensitivity and scenario analysis
At minimum, identify the variables with the greatest impact on value. Depending on the company, these may include:
- Revenue/volume growth and selling prices.
- Gross and operating margins.
- Credit cost, NPLs, and provisioning.
- Interest rates and funding cost.
- Commodity prices and foreign exchange.
- Discount rate, terminal growth, and exit multiple.
- Debt, dilution, and capex.

When a probability-based outlook is requested, connect valuation to three scenarios (bear/base/bull) whose probabilities total 100%. Explain scenario triggers and the valuation/action implication. Do not imply mathematical precision where inputs are subjective.

## 10. Valuation-to-action bridge
Translate valuation into a conditional plan:
- Compare current price with fair value and decision zones.
- Check whether the market is pricing in optimistic, neutral, or pessimistic assumptions.
- Identify catalysts that could close or widen the valuation gap.
- Combine with PM-01 flow/ownership and PM-03 technical evidence.
- Set staged-entry conditions, review points, and thesis invalidation.
- Define expected upside, downside, and reward/risk using the same price basis and date.

Valuation alone does not time an entry. A cheap stock can remain cheap or become cheaper if fundamentals deteriorate.

## 11. QA checklist
Before publishing:
- Confirm price date/time and corporate-action basis.
- Reconcile shares outstanding, market cap, EPS, and BVPS.
- Check reporting period and consolidated versus parent-only figures.
- Verify units and currency.
- Explain peer selection and method fit.
- Check normalized versus reported earnings.
- Include debt, dilution, cash flow, and asset-quality risks.
- Recalculate sensitivity and margin-of-safety arithmetic.
- Mark missing inputs and confidence level.
- Ensure the action zone is conditional, not presented as certainty.

## 12. Standard output template
| Item | Result |
|---|---|
| Ticker / valuation date | |
| Current price / source / timestamp | |
| Method(s) and rationale | |
| Key operating assumptions | |
| Fair-value range | |
| Exploratory buy zone | |
| Attractive buy zone | |
| Fully valued / review zone | |
| Margin of safety | |
| Bear/base/bull assumptions | |
| Key sensitivities | |
| Thesis invalidation | |
| Confidence / data gaps | |

---
**Change note:** This draft formalizes the valuation rules in PROMPT MASTER V1.0 and the agreed FOQ-6 process. Pending explicit user review and approval.
