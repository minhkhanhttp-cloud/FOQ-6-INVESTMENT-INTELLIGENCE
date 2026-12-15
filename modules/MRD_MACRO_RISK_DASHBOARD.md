# MRD — MACRO RISK DASHBOARD
**Version:** 1.0-draft  
**Status:** Draft — pending user review  
**Primary market:** Vietnam equities / HOSE  
**Direct dependencies:** PM-09 (validated macro/market observations), PM-06 (separately identified flow records), SI (claim-verification metadata only).

## 1. Purpose and principles
Provide a time-aligned view of global/domestic macro, monetary, currency, commodity, liquidity and equity-market conditions that may change risk for Vietnamese equities. MRD is a context and risk-transmission dashboard, not a directional trading system.

Every metric displays latest value, prior value, change, unit, frequency, observation/retrieval timestamps, source and freshness. Distinguish observed data, official releases, market estimates and derived indicators. Align observations to Vietnam trading dates and disclose asynchronous markets. Show level, direction, rate of change and surprise versus consensus only when consensus provenance exists. Regime labels require documented, versioned rules.

## 2. Minimum dashboard domains
### 2.1 Global financial conditions
- DXY: level and 1D/1W/1M changes.
- US 10Y Treasury yield: level and basis-point changes.
- Optional global risk-appetite proxies with explicit methodology.
- Material geopolitical/policy events linked to SI verification state.

### 2.2 FX and commodities
- USD/VND: official/reference and relevant market quotes remain distinct; show daily/weekly change.
- Brent: USD/barrel, spot or explicitly named futures contract, expiry/roll methodology.
- Add other commodities only when sector exposure warrants; specify benchmark and unit.

### 2.3 Domestic monetary/liquidity conditions
- VND interbank overnight and relevant tenors; distinguish quoted from transaction rates.
- SBV policy rates and effective dates.
- OMO injection, withdrawal, tenor, maturity, net liquidity and outstanding balance where available.
- Government bond yields and issuance/redemption context when material.
- Label liquidity proxies; one rate is not proof of total system liquidity.

### 2.4 Equity-market internals
- VN-Index close, return, turnover/value, volume, advancing/declining/unchanged counts.
- HOSE matched value/volume separately from negotiated transactions.
- Foreign buy, sell and net flow; declare universe and sign convention.
- Sector performance, sector breadth and rotation.
- Market concentration and contribution/weight of major constituents; monitor Vin group concentration explicitly.
- Actual VN-Index and parallel ex-Vingroup influence proxy.
- Optional margin/derivatives measures only with reliable source coverage and definitions.

## 3. Metric data contract and freshness
Each metric record includes metric_id, value, unit, currency, frequency, observed_at, retrieved_at, source_name/type/URL, verification_status, instrument/contract basis, transformation and quality flags.

Freshness is metric-specific:
- Intraday quote: stale outside declared feed interval.
- Daily close/flow: latest completed session; never silently substitute intraday data.
- Macro release: retain publication date and reference period; monthly data is not stale merely because a daily quote is newer.
- Policy/OMO: separate announcement, effective, maturity and settlement dates.

Missing/stale/conflicted metrics display UNKNOWN/STALE/CONFLICTED; never carry forward as current without labeling.

### 3.1 OMO net-liquidity accounting (canonical)
For settlement date t, define `OMO_injection_t` as gross cash principal actually settled by SBV OMO purchases/lending, and `OMO_withdrawal_t` as gross cash principal actually settled through OMO sales/absorption. Define `OMO_maturity_t` as principal repayments/expiries settled on t that return cash to SBV. The daily net OMO liquidity impulse is:

`OMO_net_impulse_t = OMO_injection_t - OMO_withdrawal_t - OMO_maturity_t - OMO_early_repayment_t`. Scheduled maturity and early principal repayment are separate settled-flow fields and must not overlap.

Use signed VND amounts and one settlement-date convention. Do not subtract maturities twice: a matured amount is recorded in the maturity field and is not also included in gross withdrawal. Announced, awarded, settled and matured amounts are separate lifecycle states; only settled cash flows enter the realized daily impulse. Outstanding OMO balance is a stock, not a flow, and is reconciled separately: `closing_outstanding_t = opening_outstanding_t + settled_new_injections_t - settled_maturity_principal_t - settled_early_repayments_t`, with instrument-specific accounting where OMO purchases/sales have different balance-sheet treatment. Report gross injection, gross withdrawal, maturity, net impulse and closing outstanding separately; never sum stocks into daily flows. If settlement/maturity data are incomplete or inconsistent with balance reconciliation, mark the net impulse `UNKNOWN/CONFLICTED`, disclose the gap and do not impute zero. This metric is an OMO-only liquidity impulse, not total banking-system liquidity.

## 4. Change and regime analytics
Where frequency supports it, calculate 1D/1W/1M/3M absolute and percentage changes; basis-point changes for rates; historical percentile/z-score with declared lookback, minimum sample and outlier treatment; surprise versus consensus only with captured consensus source/time/definition. Cross-asset co-movement is descriptive, not causal proof.

Qualitative v1 regimes:
- **SUPPORTIVE:** conditions broadly not tightening and domestic internals constructive.
- **MIXED:** indicators conflict or data quality is incomplete.
- **DEFENSIVE:** multiple independent indicators indicate tightening, FX/liquidity stress or deteriorating breadth.
- **STRESS:** acute dislocation or market-function/liquidity warning supported by reliable evidence.

Do not hardcode numeric thresholds before historical calibration and approval. Every regime call lists indicators and rationale.

## 5. Risk-transmission map
- DXY/USD-VND → imported inflation, FX funding, foreign flows, banks and importers/exporters.
- US 10Y → global discount rates, capital allocation, valuation multiples and FX pressure.
- Brent → energy producers, refiners, transport, chemicals/fertilizer and inflation.
- Interbank/OMO → funding costs, bank liquidity, credit and risk appetite.
- Foreign flows → marginal demand/liquidity, not standalone fundamental thesis.
- Breadth/concentration → index representativeness and hidden weakness/strength.
- Policy/geopolitics → sector cash flows, supply chains, trade, regulation and risk premium.

Transmission is issuer/sector-specific; state offsets and time horizon.

## 6. Actual VN-Index versus ex-Vingroup analytical reference

### 6.1 Purpose and naming
MRD must show the official VN-Index beside a reproducible **Ex-Vingroup analytical reference**. The latter estimates the performance of the VN-Index constituent portfolio excluding the defined Vingroup group, with the remaining constituent weights renormalized to 100%. It is an analytical comparison series, **not an official HOSE index** and must never be labeled or presented as one.

The comparison answers: “How did the VN-Index constituent market, excluding the defined Vingroup exposure, perform?” It is not a claim that capital actually traded in a separate index.

### 6.2 Effective-dated universe and Vingroup classification
Maintain two versioned, effective-dated registers:
1. VN-Index constituent membership and official/index-methodology weights, with valid-from/valid-to dates and source.
2. Vingroup-group issuer/security membership, with the evidence for group inclusion and valid-from/valid-to dates.

Do not rely on a permanently hardcoded ticker list. A security is excluded only while its group classification is effective for the session being calculated. Changes in corporate relationships, listing status, index membership or methodology must be recorded with source, announcement/effective date and reviewer. If classification or constituent data is uncertain, mark the affected session PROVISIONAL/UNAVAILABLE rather than guessing.

### 6.3 Daily return calculation
For session t, let:
- C(t) be the VN-Index constituent set valid for session t.
- G(t) be the subset of C(t) classified as Vingroup group for session t.
- w(i,t-1) be constituent i's official/index-methodology weight applicable at the previous close, before the return for session t is observed.
- r(i,t) be the constituent's return from the previous close to session t on the same index-methodology-consistent price-return basis as the official VN-Index series being compared.

The ex-Vingroup daily return is:

[
r_{exV,t} =
\frac{\sum_{i \in C(t) \setminus G(t)} w(i,t-1)\,r(i,t)}
{\sum_{i \in C(t) \setminus G(t)} w(i,t-1)}
]

The denominator is the remaining non-Vingroup weight. This is the explicit re-normalization step. The official VN-Index return is retained as published and is not reconstructed by this formula.

**Return-basis rule:** the primary Ex-Vingroup series uses the same price-return convention, session boundaries and corporate-action/index-adjustment treatment as the official VN-Index return being compared. Do not silently substitute a dividend-reinvested total-return series. If a total-return variant is required, publish it as a separately named/versioned series and compare it only with a benchmark on the same total-return basis. Include the return basis in every output.

Use only weights and classifications known/effective at the relevant prior close; never use future constituent or weight information. Weights must be sourced from the official index methodology/provider where available. If official weights are unavailable, a free-float-adjusted market-cap weighting proxy may be used only as a separately labeled **PROXY** series, with float factors, shares, prices, corporate-action treatment and timestamped inputs disclosed. Do not silently mix official weights and proxy weights.

### 6.4 Chaining and comparison outputs
Starting from a declared base value (for example, 1,000 on the selected base date), chain the daily ex-Vingroup returns:

[
I_{exV,t}=I_{exV,t-1}(1+r_{exV,t})
]

The base date, base value, return convention, currency, corporate-action treatment and series version must be stored. The rebased analytical level is for visual comparison only; daily and cumulative returns remain the primary reported statistics.

Display at minimum:
- official VN-Index daily and cumulative return;
- ex-Vingroup analytical reference daily and cumulative return;
- return spread in percentage points (official VN-Index return minus ex-Vingroup return) over identical sessions;
- remaining non-Vingroup weight and excluded Vingroup weight;
- methodology type (OFFICIAL_WEIGHT_RECONSTRUCTION or FREE_FLOAT_PROXY);
- coverage/completeness and quality status.

Do not call the return spread the exact contribution of Vingroup unless the official index divisor, constituent weights and index calculation inputs support that attribution. Otherwise label it **performance gap**, not causal contribution.

### 6.5 Rebalance, corporate actions and missing data
- Apply effective-dated constituent/weight changes from their valid session; retain the prior-session weights for the daily return calculation as required by the methodology.
- Apply stock splits, dividends, rights issues, bonus shares, delistings and other corporate actions consistently with the selected index-return convention. Never mix raw price returns with adjusted/total-return returns.
- For securities suspended or without a valid price, follow the documented official index-provider treatment where available. If the treatment cannot be reproduced, flag the session and do not silently treat missing return as zero.
- If any material constituent return, weight or group classification is missing, calculate only if the coverage rule approved for the series is met; otherwise mark the daily return unavailable. Report coverage and excluded weight.
- Recompute historical observations when authoritative corrections arrive, preserving the previous series version and revision audit trail.

### 6.6 Validation and interpretation
The series must pass: non-Vingroup weights sum to 1 after re-normalization (within declared numeric tolerance); all inputs are effective-dated; no look-ahead; corporate actions and price basis are consistent; missing data is visible; and results are reproducible from stored inputs and methodology version.

This is a concentration diagnostic, not a substitute for VN-Index, an investable portfolio backtest, or a claim about the market's performance under an alternative real-world allocation. It must be interpreted alongside breadth, sector performance, matched liquidity and MRD regime.

## 7. Alerts
- INFO: notable movement or scheduled release.
- WATCH: unusual change requiring verification/context.
- WARNING: multiple independent indicators or one high-quality critical event indicate elevated risk.
- CRITICAL: reliable evidence of acute market-function, liquidity or systemic stress.

Each alert records metric/event, rule version, timestamp, source, confirmation, transmission, affected sectors, expiry and dismissal reason. Avoid alerting on routine noise.

## 8. Standard dashboard output
As-of timestamp and freshness; DXY/US10Y; USD/VND/Brent; interbank/SBV/OMO; VN-Index and HOSE matched liquidity; breadth/foreign flows/sector rotation; concentration and ex-Vingroup analytical reference (including method, excluded weight, coverage and performance gap); regime with evidence; top risk transmissions; alerts/data defects; implications for risk budget, discount rate, entry selectivity and monitoring—not automatic trade direction.

### 8.1 OMO reconciliation and output requirements
Every OMO record carries instrument/type, transaction ID where available, announcement/award/settlement/maturity dates, gross principal, currency, lifecycle status and source. Reconcile opening and closing outstanding by instrument and flag unexplained residuals. Never infer system-wide liquidity from OMO alone; display interbank rates and other available liquidity indicators separately.

## 9. Acceptance criteria
Every value has unit/source/timestamp/freshness; frequencies are not conflated; FX quote type and Brent contract basis are explicit; OMO gross flows/maturities/net are distinct; matched/negotiated liquidity are separate; foreign-flow universe/sign convention are declared; ex-Vingroup reference has effective-dated group membership and constituent weights, explicit re-normalization, no-look-ahead inputs, consistent corporate-action/return basis, visible missing-data coverage, reproducible chaining and an analytical-proxy disclaimer; regime/alerts list evidence; data-quality defects propagate.


## 10. Canonical dependency and calculation ownership

MRD is the calculation owner for macro/FX/rates/commodity change summaries, liquidity aggregates/regime, **Market Breadth** (advancing/declining/unchanged counts and sector-level breadth/rotation), concentration dashboard context and the Ex-Vingroup analytical reference. MRD may display CIE's **Technical Breadth** outputs but must not recalculate them. It consumes validated source observations from PM-09, disclosed flow records from PM-06, and SI claim-verification metadata for material events. It does not consume CIE or PM-05 derived regime outputs; PM-05 consumes MRD's published context.

### 10.1 Correct Ex-Vingroup daily return formula

[
r_{exV,t} =
\frac{\sum_{i\in C_t\setminus G_t} w_{i,t-1}r_{i,t}}
{\sum_{i\in C_t\setminus G_t} w_{i,t-1}}
]

Here (w_{i,t-1}) is the effective prior-close weight, and the denominator re-normalizes the remaining non-Vingroup constituents to 100%. Use a consistent index-return/corporate-action basis. The official VN-Index remains the published official series. Label the ex-Vingroup series as an analytical reference, not an official index. If the denominator is zero or material inputs are unavailable beyond the approved coverage rule, return unavailable and report coverage; never silently zero-fill.

