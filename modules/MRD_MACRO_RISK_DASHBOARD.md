# MRD — MACRO RISK DASHBOARD
**Version:** 1.0-draft  
**Status:** Draft — pending user review  
**Primary market:** Vietnam equities / HOSE  
**Dependencies:** PM-05, PM-06, PM-09, SI, CIE and PM-01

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

## 6. Actual VN-Index versus ex-Vingroup proxy
Display actual VN-Index and a parallel ex-Vingroup influence measure, including daily/cumulative return and contribution difference where data supports. Document constituents, weights, weighting method, corporate-action treatment, rebalance/effective date and data gaps. It is an analytical proxy, not an official index. Do not fabricate a synthetic index level: if only contribution-adjusted return is available, label it as return-only.

## 7. Alerts
- INFO: notable movement or scheduled release.
- WATCH: unusual change requiring verification/context.
- WARNING: multiple independent indicators or one high-quality critical event indicate elevated risk.
- CRITICAL: reliable evidence of acute market-function, liquidity or systemic stress.

Each alert records metric/event, rule version, timestamp, source, confirmation, transmission, affected sectors, expiry and dismissal reason. Avoid alerting on routine noise.

## 8. Standard dashboard output
As-of timestamp and freshness; DXY/US10Y; USD/VND/Brent; interbank/SBV/OMO; VN-Index and HOSE matched liquidity; breadth/foreign flows/sector rotation; concentration and ex-Vingroup proxy; regime with evidence; top risk transmissions; alerts/data defects; implications for risk budget, discount rate, entry selectivity and monitoring—not automatic trade direction.

## 9. Acceptance criteria
Every value has unit/source/timestamp/freshness; frequencies are not conflated; FX quote type and Brent contract basis are explicit; OMO gross flows/maturities/net are distinct; matched/negotiated liquidity are separate; foreign-flow universe/sign convention are declared; ex-Vingroup proxy is reproducible and labeled; regime/alerts list evidence; data-quality defects propagate.
