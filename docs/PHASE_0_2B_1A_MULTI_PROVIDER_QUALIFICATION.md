# FOQ-6 Phase 0.2B-1A — Multi-Provider Data Qualification

**Version:** 0.1-proposal  
**Status:** Draft — pending user review and provider-specific approval  
**Scope:** Provider-neutral qualification for Vietnamese equities and macro/geopolitical inputs  
**Implementation status:** Documentation only; no external connection, credentials, live acquisition, parser, adapter, or durable provider-data retention authorized

## 1. Purpose and governing decision

FOQ-6 must not depend on a single market-data vendor. SSI remains the user's preferred Vietnamese market-data provider when its data is available, fresh, semantically qualified, and legally usable. It is not a technical or contractual prerequisite for the project to progress.

This proposal creates a provider-neutral qualification process. It does not replace the existing SSI-specific dossiers or authorize any source integration. Each provider and data family must pass separate technical, commercial, data-rights, security, and reconciliation gates.

The architecture remains:

1. Provider-specific acquisition boundary.
2. Raw evidence/provenance boundary, subject to provider retention terms.
3. Canonical FOQ-6 observations and explicit normalization.
4. Existing calculation engines consume canonical observations, never vendor-specific payloads.

## 2. Candidate-provider landscape

The following findings are based on publicly available provider documentation reviewed on 2026-12-17. "Documented" means a public product/API page describes the capability; it does not mean FOQ-6 has access, a license, or validated field semantics.

| Candidate | Publicly documented capabilities | Potential FOQ-6 role | Qualification status / gaps |
|---|---|---|---|
| SSI FastConnect API / SSI MCP | SSI FastConnect API documents securities lists, daily summaries, OHLCV, indices, corporate actions, file exports and WebSocket market data. Daily OHLC is documented from listing inception; intraday OHLC is documented for the latest year. SSI MCP has a separate tool inventory and its own documented limits. | Preferred first candidate, subject to user preference and access; price/index/corporate-action pilot. | Technical documentation exists. API credentials/product entitlement, fees, data rights, durable retention, bulk historical use and actual response semantics must be confirmed. Do not conflate FastConnect API and MCP contracts. |
| Vietstock DataFeed | Public documentation exposes 68 APIs across 9 categories, including market data, historical trading, index time series, foreign trading, proprietary trading, order data, company/fundamental data and events. Product page describes API, streaming and sync-data delivery. | Strong alternative candidate for Vietnamese equity EOD/history and selected flow/fundamental fields; possible comparison source. | Production API access is a commercial product; public demo examples are not production entitlement. Need quote, contract, field dictionary, coverage, adjustment rules, retention/backtest and redistribution terms. |
| FiinGroup API DataFeed | Official product material describes standardized API delivery covering trading, company financials, ownership, proprietary/foreign activity, indices, macro data, rates, FX and commodities. | Potential broad institutional source, especially fundamentals, ownership, macro and market-flow cross-checks. | Commercial inquiry required. Public materials reviewed do not settle exact API schema, pricing, rate limits, historical depth, permitted retention or personal-use licensing. |
| FireAnt REST API | Public OpenAPI documentation describes OAuth2 and company/financial/community endpoints, including symbol and market social-statistics resources. | Exploratory supplementary source for company/community context; not currently selected as core OHLCV provider. | The public API material reviewed is insufficient to confirm complete market-data OHLCV/history coverage, entitlement, field definitions, service limits or data reuse rights. Do not infer these from the existence of REST/OAuth documentation. |
| Official exchange and issuer disclosures | HOSE/HNX/VNX and issuer channels publish official market, listing, corporate-action and company disclosures. | Primary authority for official notices, issuer-reported facts and reconciliation of material events. | Publication formats and access methods vary. Do not assume a bulk API or permission for automated extraction/retention. Prefer official downloadable files and documents where provided. |
| FRED / World Bank Indicators | Publicly documented APIs provide historical macroeconomic series; FRED requires an API key, and World Bank Indicators API provides broad historical series without an API key. | International macro inputs and long-cycle context; not a replacement for Vietnamese daily market feeds. | Qualify each series, source institution, revision/vintage behavior, frequency, publication lag and usage terms. Do not assume every FOQ-6 series (e.g. DXY or Brent) is available or licensed for every use. |

## 3. Preliminary prioritization

### Vietnamese equity price/history
1. SSI FastConnect API or SSI MCP — preferred by user, subject to exact product access and rights.
2. Vietstock DataFeed — strongest documented alternative for a broad Vietnamese market API catalogue.
3. FiinGroup API DataFeed — commercial alternative to assess where broad market/fundamental/macro coverage is valuable.
4. FireAnt — exploratory only until the required market-price endpoints and terms are evidenced.
5. Official exchange/issuer publications — authoritative reconciliation layer, not presumed to be a convenient full-history API.

### Fundamentals, corporate actions and ownership
- Official issuer filings and exchange disclosures are the reference authority for company-reported events and financial statements.
- Vietstock DataFeed and FiinGroup are candidate normalized aggregation feeds, subject to field-level validation and licensing.
- SSI may supply selected fundamental and corporate-action fields; verify coverage per ticker and period.

### Macro and global risk
- Prefer the original statistical/central-bank institution when a usable official series is available.
- FRED and World Bank can supplement international series. Record the underlying source institution and revision/vintage metadata.
- Vietnamese rates, liquidity, FX and SBV operations require separate qualification against NHNN and other official publications; do not substitute unrelated international series.

## 4. Minimum qualification scorecard

Each provider-data-family combination must be scored independently. A provider can pass for daily OHLCV but fail for negotiated trades, foreign flows, or financial statements.

| Dimension | Evidence required | Gate |
|---|---|---|
| Access legitimacy | Official API/product, user entitlement, authentication flow and permitted access method | Mandatory |
| Data rights | Contract/terms covering internal analysis, storage, caching, derived data, backtesting, retention/deletion, attribution and redistribution | Mandatory |
| Market coverage | HOSE/HNX instrument universe, delisted/suspended symbols, indices and historical coverage | Mandatory for price feed |
| Field semantics | Exact field dictionary, units, timezone, session, adjusted/raw basis, matched/negotiated and foreign-flow definitions | Mandatory |
| Historical quality | Date depth, corporate-action history, correction policy, missing sessions and point-in-time availability | Mandatory |
| Freshness | EOD finalization time, intraday latency, correction/update cadence and stale-data behavior | Mandatory for intended frequency |
| Reconciliation | Representative comparison against official disclosures or an independently licensed source | Mandatory |
| Reliability | Rate limits, pagination, uptime/support, versioning and schema-change notices | Required before production |
| Cost | Subscription, API calls, symbol limits, historical download, overage and renewal terms | Required before selection |
| Security | Least-privilege access, token handling, no account/trading scopes, secret redaction and incident process | Mandatory |

No composite score can override a failed mandatory gate. Unknown data-rights or field semantics remain **BLOCKED**, not assumed to be acceptable.

## 5. Proposed pilot — provider-neutral and deliberately small

Use the existing FOQ-6 pilot instruments:
- VIB
- DPM
- PVT
- VNINDEX

Initial data families:
1. Daily OHLC and close.
2. Daily total matched volume and value; keep negotiated volume/value separate when explicitly supplied.
3. Foreign buy/sell/net only when the source explicitly defines those fields.
4. Corporate actions affecting the pilot instruments.
5. Trading date, source timestamp, retrieval timestamp, exchange, currency, unit and raw/adjusted basis.

Suggested comparison windows:
- A short recent contiguous period to check current freshness and session completeness.
- A historical period to check depth and backfill behavior.
- At least one corporate-action interval, if available for a pilot symbol.
- At least one session where negotiated trades or foreign activity are material, if available.

Exact dates, numeric tolerances and final field mappings must be set only after lawful sample access and inspection. Do not use demo payloads or synthetic fixtures as evidence of provider accuracy.

## 6. Canonical mapping and conflict policy

All providers map to the existing canonical FOQ-6 observation contract. Preserve:
- Provider name and exact product/interface (e.g. SSI MCP versus SSI FastConnect).
- Source endpoint/tool and non-secret request parameters.
- Source timestamp separately from retrieval timestamp.
- Exchange, ticker/instrument identity and trading date.
- Unit, currency, timezone and frequency.
- RAW versus ADJUSTED price basis and adjustment method.
- Matched versus negotiated volume/value.
- Foreign-flow definition and scope.
- Provider/documentation/schema version.
- Coverage, missing-value reason, quality flags and lineage.

Do not silently overwrite one provider's observation with another. Preserve both values and mark a material disagreement as CONFLICTED until explained. A "primary provider" preference is an operational preference, not permission to ignore a conflict.

## 7. Data rights and storage rules

Until a provider-specific license or official terms clearly permit the intended use:
- Do not persist real raw provider payloads, cache them durably, bulk-download history, or commit them to Git.
- Do not assume that a free account, public market-data label, demo endpoint, or read-only OAuth scope grants storage/backtesting rights.
- Synthetic fixtures may be used for offline CI, clearly labelled as synthetic and never represented as real market observations.
- User-provided exports may continue through the already approved offline file adapter only within the rights attached to that file and its source.
- Derived data, analytics, model outputs, backtests, attribution and deletion obligations must be explicitly addressed in the provider qualification record.

## 8. Recommended work sequence

1. Keep SSI as preferred candidate; separately qualify FastConnect API versus MCP because their authentication, tools, data depth and terms may differ.
2. Request Vietstock DataFeed commercial/API information as the first non-SSI alternative, focusing on EOD history, negotiated/foreign fields, corporate actions, field dictionary, cost and storage/backtest rights.
3. Request FiinGroup API DataFeed details as a broader commercial benchmark for fundamentals, ownership, market flows and macro.
4. Keep FireAnt exploratory until its documented endpoints can be mapped to the required core fields and its data-use terms are confirmed.
5. Qualify official issuer/exchange publication sources for reconciliation and event verification.
6. Qualify FRED/World Bank series only for the specific MRD macro variables needed.
7. Present a provider-by-provider decision record for explicit user approval before any external adapter or network acquisition.

## 9. Explicit non-authorization

This proposal does not authorize:
- OAuth/API-key setup, credentials, live calls or MCP connections;
- scraping, reverse engineering, undocumented endpoints or access-control bypass;
- persistent storage, bulk history downloads, scheduled acquisition or cache;
- parser/adapter implementation for any external provider;
- broker-account, balance, position, order or trading access;
- trading actions or automatic investment recommendations.

The existing offline CSV/JSON adapter remains the only implemented acquisition path until a provider-specific Phase 0.2B-1 decision is explicitly approved.

## 10. Decision requested

Review this multi-provider qualification approach and the preliminary prioritization. After approval, the next provider-facing step is to obtain product/price/terms information for Vietstock DataFeed and FiinGroup, while retaining SSI's separate qualification. No external connection or adapter is included in this draft.
