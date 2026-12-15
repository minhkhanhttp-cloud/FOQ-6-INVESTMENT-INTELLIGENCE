# BFI — BOTTOM FISHING INTELLIGENCE
**Version:** 1.0-draft  
**Status:** Draft — pending user review  
**Governance:** PM-00.  
**Direct dependencies:** PM-02, PM-05, PM-06, PM-08, PM-09, ESI, CIE and MRD.  
**Downstream consumers:** PM-01 (integration) and PM-07 (portfolio implementation); neither is a BFI input.

## 1. Purpose
Identify selective bottom-fishing candidates after a substantial price decline when business value may remain intact, selling pressure may be weakening, valuation offers a margin of safety, and expected reward can justify the risk.

BFI seeks favorable risk/reward, not the exact lowest price. A large drawdown is a screening condition, not a buy thesis.

## 2. Mandatory eligibility gates
A candidate must pass all material gates below. If a critical gate fails or cannot be assessed, classify the case as watchlist / insufficient evidence rather than an actionable setup.

### Gate A — Business value remains sufficiently intact
Assess:
- Business model and competitive position.
- Revenue drivers, margins, cash generation, and earnings power.
- Balance-sheet strength, debt maturities, refinancing, and liquidity.
- Asset quality, governance, management, and dilution risk.
- Industry-cycle and regulatory changes.
- Whether the decline reflects temporary sentiment/flow pressure or permanent impairment.

A company need not be flawless, but the core value thesis must remain defensible. A structurally impaired business is not a bottom-fishing candidate merely because it is cheap.

### Gate B — Selling pressure is weakening
Use ESI and PM-03/PM-06 evidence:
- Reduced downside follow-through.
- Lower sell volume on retests, interpreted alongside liquidity.
- Price resilience despite selling activity.
- Repeated absorption or failed breakdown with subsequent recovery.
- Improving relative strength versus market/sector.
- Credible ownership/flow evidence where available.

Distinguish supply exhaustion from the disappearance of buyers. One session or one indicator is insufficient. Count evidence by underlying source lineage and evidence family—not by the number of modules reporting it. If ESI's hypothesis is derived from CIE price/volume observations, those observations remain one evidence family when BFI evaluates Gate B; do not count the ESI summary and its CIE inputs as two confirmations. Record source IDs, windows, overlap/correlation group and independent corroboration. A PM-06 ownership/transaction record or independently verified disclosure may be another evidence family only when it is not derived from the same observations.

### Gate C — Valuation and margin of safety
Use PM-02:
- Estimate fair-value range with sector-appropriate methods.
- Compare current price with conservative bear/base assumptions.
- Quantify margin of safety using a stated formula.
- Account for earnings uncertainty, leverage, governance, liquidity, cyclicality, and dilution.
- Identify what expectations are already priced in.

Do not label a stock attractive solely because P/E or P/B is low or price has fallen substantially.

### Gate D — Risk/reward is acceptable
Estimate upside, downside, time horizon, liquidity, and gap risk. Define the invalidation condition before entry. If plausible downside is not tolerable or the expected reward does not compensate for risk, do not proceed.

### Gate E — Capital plan is disciplined
Specify:
- Maximum capital allocated to the idea.
- Initial tranche and conditions for any later tranche.
- Maximum acceptable loss or risk budget supplied by the user.
- Portfolio concentration and correlation impact.
- Review cadence and exit/trim rules.

No margin by default. No automatic averaging down. Any additional tranche requires fresh evidence and a renewed thesis/valuation check.

## 3. Seven-step BFI workflow
1. **Screen the decline:** identify material drawdowns, but do not treat the drawdown itself as a signal to buy.
2. **Verify the business:** run FOQ-6 fundamentals and identify temporary versus structural damage.
3. **Value the security:** estimate fair value, conservative downside, and margin of safety.
4. **Assess supply/demand:** use ESI, technical structure, volume, relative strength, and verified ownership data.
5. **Test probabilities and counter-evidence:** construct bear/base/bull scenarios and actively seek evidence against the buy thesis.
6. **Design capital plan:** define entry conditions, staged deployment, total cap, risk budget, invalidation, and exit logic.
7. **Monitor and reclassify:** update on earnings, disclosures, macro/sector regime, flow, price behavior, and valuation. Upgrade, hold, downgrade, or close the setup as evidence changes.

## 4. BFI status classification
- **Screened:** price decline meets a screening rule; no investment conclusion.
- **Research candidate:** business and valuation research is underway.
- **Watchlist:** value thesis appears plausible, but one or more confirmation gates remain incomplete.
- **Setup developing:** fundamentals and valuation are acceptable; ESI indicates improving evidence but confirmation is incomplete.
- **Qualified setup:** all mandatory gates have sufficient evidence and a defined risk/capital plan.
- **Invalidated:** business thesis, valuation, supply/demand, or risk conditions fail.
- **Closed:** opportunity has played out, been rejected, or is no longer relevant.

Status labels are qualitative until quantitative thresholds have been validated. Do not use a numerical BFI score as a probability without calibration.

## 5. Three-scenario framework
When probabilities are requested, provide exactly three scenarios totaling 100%:
- **Bear:** further fundamental deterioration, renewed distribution, or market/macro shock.
- **Base:** stabilization and partial normalization consistent with conservative assumptions.
- **Bull:** stronger-than-expected recovery in fundamentals, sentiment, and/or flows.

For each, state triggers, valuation/price implication, time horizon, and action. Probabilities are estimates, not guarantees. If evidence is inadequate, state that probabilities are not yet defensible and retain watchlist status.

## 6. Entry and deployment rules
- Entry requires a defined price/condition zone, not a prediction of the exact low.
- Prefer staged deployment only when each tranche has a distinct confirmation condition.
- Do not increase size simply because price falls further.
- Reassess thesis, fair value, supply pressure, and portfolio risk before every add.
- Consider market-wide regime and sector weakness.
- Avoid thinly traded names where apparent stabilization may be caused by no liquidity.

## 7. Invalidation and exit
Invalidate or downgrade the setup when:
- Earnings power, cash flow, asset quality, or balance sheet deteriorates beyond assumptions.
- Governance, legal, or dilution risks materially increase.
- The assumed catalyst fails or the industry cycle changes structurally.
- Selling pressure resumes and the original absorption hypothesis fails.
- Price breaks the pre-defined risk threshold without recovery evidence.
- Margin of safety disappears or reward/risk becomes unattractive.

Exit or reduce according to the pre-agreed plan; do not move invalidation levels merely to defend the position.

## 8. Standard BFI report
| Section | Required output |
|---|---|
| Candidate / date | Ticker, exchange, observation date |
| Drawdown context | Peak/reference date, current price date, adjusted-price basis |
| Business integrity | What remains intact; what is impaired |
| Valuation | Fair-value range, conservative downside, margin of safety |
| ESI status | Early warning / strengthening / confirmed / invalidated |
| Supply-demand | Evidence and counter-evidence |
| Market regime | VN-Index, sector, liquidity and macro context |
| Scenarios | Bear/base/bull probabilities totaling 100% when defensible |
| Capital plan | Capital cap, tranches, risk budget, horizon |
| Invalidation / exit | Observable conditions |
| Status | Screened through qualified / invalidated / closed |
| Data gaps | Missing inputs and confidence |

## 9. Integration rules
- PM-01: downstream integration consumer of specialist outputs; not a BFI input.
- PM-02: fair value and margin of safety.
- PM-03: price structure, volume, relative strength, and technical confirmation.
- PM-04: validation of quantitative screening thresholds.
- PM-05: market regime, breadth, sector rotation, concentration.
- PM-06: ownership and institutional-flow evidence.
- PM-07: downstream portfolio implementation consumer of BFI eligibility; not a BFI input.
- PM-08: contrarian thesis and counter-thesis.
- PM-09: data and calculation quality.
- ESI: early detection of supply/demand or behavior change.

BFI is a decision filter, not an independent stock-picking engine. No single module can override a critical failure in another.

## 10. Validation roadmap
Before quantitative production use, define and test:
- Drawdown reference method and lookback.
- Selling-pressure/absorption measures.
- Liquidity and minimum tradability filters.
- Valuation/MoS thresholds by sector.
- Signal horizon and outcome labels.
- False-positive and false-negative rates.
- Walk-forward and out-of-sample performance.
- Fees, slippage, market impact, and realistic execution.

Thresholds must be tested across market regimes and sectors. Do not optimize them solely to fit historical examples.


## 11. Explicit SETUP_DEVELOPING → QUALIFIED_SETUP transition

- `SETUP_DEVELOPING`: Gate A (business integrity) and Gate C (valuation/MoS) are PASS; a documented risk/capital plan exists; evidence for Gate B (weakening selling pressure) is improving but not yet sufficient for confirmation. This is a research/watch state only, not trade authorization.
- `QUALIFIED_SETUP`: every mandatory Gate A–E is PASS with sufficient traceable evidence and no critical PM-09 defect. Any mandatory gate marked UNKNOWN, FAILED or BLOCKED prevents qualification.
- CIE `BULLISH_CONFIRMATION` is not a universal mandatory prerequisite. Gate B may pass using sufficient non-duplicative evidence from CIE, ESI and PM-06; however, a CIE early-warning state alone is never enough to pass Gate B.
- A qualified setup is an eligibility result, not an order. PM-07 applies portfolio sizing and risk controls; user approval remains controlling.

BFI consumes PM-02/05/06/08/09 and ESI/CIE/MRD outputs. PM-01 integrates the specialist assessment downstream; PM-07 applies portfolio implementation downstream. Neither PM-01 nor PM-07 is a BFI dependency. BFI must never be a dependency of SI/MRD/CIE/ESI.
