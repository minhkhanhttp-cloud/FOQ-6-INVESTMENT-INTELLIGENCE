# FOQ-6 — Provider Commercial & Technical Qualification Findings

**Version:** 0.1-proposal  
**Research date:** 2026-12-17  
**Status:** Draft — findings from public documentation only; provider-specific rights and commercial terms remain unconfirmed  
**Scope:** SSI FastConnect, Vietstock DataFeed, FiinGroup API DataFeed, official disclosures  
**Implementation status:** No provider connection, API credentials, live data acquisition, persistent provider-data storage, parser or adapter authorized

## 1. Executive findings

The first review supports the following conclusions:

1. **SSI FastConnect is the lowest-friction technical candidate to investigate first** if the user has an active SSI securities account. SSI's current developer FAQ states that FastConnect API registration/use is currently free, requires an SSI trading account and registration/approval through its Developer Portal, and supports a separate Market Data scope. Its market-data documentation describes daily OHLC from a security's first trading date, more limited intraday history, WebSocket streaming and bulk historical downloads. However, free API access does not establish permission for FOQ-6 to retain raw data, build a durable historical database, backtest, or redistribute derived datasets. The terms and exact market-data scope still need a careful read and, where unclear, written SSI confirmation.

2. **Vietstock DataFeed is the most clearly documented commercial alternative for broad Vietnamese market-data endpoints.** Its public documentation currently lists 68 APIs across 9 categories, including historical trading, stock/index time series, foreign trading, proprietary trading, order-book-related data, company information, ownership, financial statements, news and events. The public site directs prospective customers to request a data package and access authorization; no public API price was identified in this review. Demo endpoints and sample payloads are documentation examples, not production access or proof of license.

3. **FiinGroup API DataFeed is a strong broad-data candidate, especially for fundamentals, ownership, institutional activity and macro.** Its official product materials describe API distribution and coverage including market transactions, proprietary/foreign trading, company financials, ownership, industry/index and macro data. The detailed public PDF located during this review is dated and should be treated as an initial product brochure, not a current technical contract. No current API DataFeed price, schema SLA, rate limit or FOQ-6 retention/backtest permission was verified.

4. **Do not confuse FiinPro-X platform pricing with FiinGroup API DataFeed pricing.** The FiinPro-X page currently advertises 9,000,000 VND per ID/month excluding VAT for the FiinPro-X platform. That is not a published quote for API DataFeed and must not be used as an estimate for API integration.

5. **Official exchange and issuer disclosures remain the reconciliation authority** for exchange notices, corporate actions and issuer-reported facts. They are not presumed to provide a single convenient bulk API or automatic rights for systematic collection.

## 2. Evidence-based comparison

| Criterion | SSI FastConnect | Vietstock DataFeed | FiinGroup API DataFeed |
|---|---|---|---|
| Public technical documentation | Yes; REST, WebSocket, Market Data, Authentication and other API groups | Yes; endpoint catalogue and per-API parameters/response fields/examples | Product overview and older API DataFeed brochure; detailed current technical schema needs request |
| Market-data coverage described | Securities list, trading summary, OHLCV, indices, corporate actions, market-data files | Historical trading, time series, market indices, foreign trading, proprietary trading, order-book-related endpoints | Stock/derivative/CW transactions, foreign/proprietary/insider trading, price/index and industry statistics |
| Fundamentals / ownership | Some financial/fundamental capabilities may be available via separate SSI MCP tools; confirm exact FastConnect API scope | Company profile, major shareholders, ownership, financial ratios, cash flow and disclosures in catalogue | Broad company profile, ownership, financial statements including notes, free float, financial metrics |
| Macro | Not established as broad macro source in FastConnect market-data overview | Macro category exists in Vietstock DataFeed product overview | Product materials describe 1,000+ macro series and rates/FX/commodities |
| Historical daily OHLC | Daily candles described from listing inception | Time-series/history endpoints documented; exact licensed coverage and adjustment treatment need confirmation | Historical data offered in product materials; exact history depth and endpoint schema need confirmation |
| Intraday | WebSocket/REST; intraday history is a more recent window; bulk download option documented | Multiple intraday resolutions appear in time-series API docs; licensed depth and entitlement need confirmation | Real-time market feed described; exact intraday history and delivery terms need confirmation |
| Public price | FastConnect FAQ says currently no API service fee | No public API price found; quote/package inquiry required | No public API DataFeed quote found |
| Access prerequisite | Active SSI trading account; developer registration and terms acceptance; API keys and scopes | Commercial product inquiry and provider authorization | Commercial product inquiry and provider authorization |
| Rights to persist/backtest | Not confirmed by the material reviewed; must review terms and obtain clarification | Not confirmed by public API catalogue; must be included in contract/quote | Not confirmed by public product material; must be included in contract/quote |
| Preliminary fit | First low-cost technical pilot candidate, subject to rights | Best documented Vietnamese API alternative for market-data field breadth | Strong candidate for broader fundamental/institutional/macro datasets |

## 3. Provider-specific findings and open questions

### 3.1 SSI FastConnect

Public documentation reviewed:
- Overview: https://developers.ssi.com.vn/en/docs/getting-started
- Service overview / registration and fee FAQ: https://developers.ssi.com.vn/docs/faq/service-overview
- Market data FAQ: https://developers.ssi.com.vn/docs/faq/market-data
- Terms and environments: https://developers.ssi.com.vn/docs/getting-started/terms-and-environments
- Terms and conditions: https://developers.ssi.com.vn/en/term-condition

Documented facts:
- FastConnect exposes REST and WebSocket services and has a distinct Market Data group.
- The API supports securities lists by exchange, daily trading summaries, OHLCV candles, market indices, corporate actions and CSV historical downloads.
- SSI's FAQ says daily OHLC is available from the first trading date of the instrument; intraday candles are retained for a more recent period. Bulk history can be downloaded using file/ZIP.
- SSI's FAQ currently states no fee for FastConnect API service use.
- Registration requires an SSI trading account, Developer Portal registration, acceptance of terms and API-key setup. API keys can have separate scopes, including a Market Data-only key and a separate Trading-enabled key.
- Rate limits are per API key/endpoint and exposed in response headers.

Important separation:
- SSI FastConnect and SSI MCP are different interfaces/products with distinct tools, authentication and field contracts. Do not reuse the SSI MCP field mapping for FastConnect without evidence.
- Trading capability exists in the overall FastConnect product. FOQ-6 qualification must request/enable only the read-only Market Data scope. No Trading scope, OTP, order API, account balance or position access is needed.

Unresolved before use:
1. Exact Market Data-only scope and least-privilege configuration for the user.
2. Whether personal internal research, persistent local storage, derived indicators and historical backtesting are permitted.
3. Whether downloaded historical CSV/ZIP data may be retained and for how long.
4. Whether any redistribution, sharing, multi-user, or commercial-product restriction applies.
5. OHLC adjustment basis, corporate-action adjustment history, correction policy, data timestamps and finalization.
6. Availability/semantics of matched versus negotiated volume, foreign buy/sell/net, market breadth and delisted instruments.

### 3.2 Vietstock DataFeed

Public documentation reviewed:
- Product page: https://datafeed.vietstock.vn/
- API catalogue: https://datafeed.vietstock.vn/Home/ApiDocumentation
- Historical trading example: https://datafeed.vietstock.vn/Home/ApiDocumentation?selectedApiId=13
- Time-series example: https://datafeed.vietstock.vn/Home/ApiDocumentation?selectedApiId=10
- Company information example: https://datafeed.vietstock.vn/Home/ApiDocumentation?selectedApiId=39

Documented facts:
- Current catalogue page lists 68 APIs across 9 categories.
- Market endpoints include market indices, lot matching, order data, historical trading, foreign trading, proprietary trading, security search/details, events and three-price order-book details.
- Time-series documentation describes daily, weekly, monthly and multiple intraday resolutions with timestamp/OHLC/volume arrays.
- Historical trading documentation describes date filters and pagination; one endpoint example caps page size at 20 records. This is a specific endpoint limit, not a universal provider limit.
- Company/fundamental categories include company information, major shareholders, ownership, financial indicators, cash flow, financial-statement notes and disclosures/news.
- Product page describes API, streaming and sync-data delivery and invites customers to request a package/access.

Unresolved before use:
1. Exact production API endpoints and credentials, as distinct from demo endpoints.
2. Full licensed ticker universe and delisted/history coverage.
3. Exact EOD/intraday history depth, pagination caps, rate limits and streaming SLA.
4. Whether historical volume includes matched only or includes negotiated trades; exact field definitions.
5. Foreign and proprietary buy/sell/net definitions and whether they are complete by exchange/session.
6. Raw/adjusted prices, dividend/split adjustment method, and correction/revision policy.
7. One-time setup, subscription, endpoint/data-family pricing and historical bulk-download costs.
8. Internal use, persistent storage, derived datasets, backtesting, retention/deletion, attribution and redistribution rights.



### Additional public contact and streaming evidence

- Vietstock's public Streaming guide describes registration by form, after which Vietstock supplies an API key, API secret and base URL. The documented streaming transport uses SignalR over WebSocket with MessagePack and token refresh. This describes the provider's published connection flow only; it does not authorize FOQ-6 to connect or retain payloads: https://datafeed.vietstock.vn/Streaming
- VietstockFinance support material lists data@vietstock.vn and hotline 0908 16 98 98. Ask to be routed to DataFeed sales/licensing, because this support contact is not itself proof of DataFeed contract authority: https://static1.vietstock.vn/vietstock/2025/VSTF_Huong_dan_su_dung_2025.pdf
- FiinGroup's API DataFeed contact page lists (84-24) 3562 6962 (ext.103) and FiinPro@fiingroup.vn. Its KRX-related DataFeed notice repeats this support route: https://datafeed.fiingroup.vn/lien-he

### 3.3 FiinGroup API DataFeed

Public documentation reviewed:
- API DataFeed solution: https://fiingroup.vn/vi/giai-phap-du-lieu-chung-khoan-api-datafeed-microsite.html
- Product brochure PDF: https://fiingroup.vn/upload/docs/FiinGroup_API_Datafeed.pdf
- API DataFeed portal referenced in brochure: https://datafeed.fiingroup.vn/

Documented product coverage includes:
- Stock, derivatives and covered-warrant trading data.
- Proprietary, foreign-investor and insider transaction statistics.
- Company ownership, subsidiaries/associates, free float and corporate profile.
- Financial statements down to notes, audit opinions, segment revenue and financial ratios.
- Industry/index statistics, news, events and official disclosures.
- Macro series including fiscal/monetary policy, open-market operations, rates, FX and commodities.

The brochure also lists financial institutions and securities firms as API DataFeed customer categories/examples. This is provider marketing material, not an independent accuracy audit or a statement that the user's intended personal use is licensed.

Pricing caution:
- FiinPro-X is a separate platform product. Its public 9,000,000 VND/ID/month price is not the API DataFeed quote.
- Request a separate quote for the exact API data families and intended internal research use.

Unresolved before use:
1. Current API schema, authentication, sample response and field dictionary.
2. Exact market coverage and historical depth by data family.
3. Intraday delivery, correction latency, SLA, rate limits and pagination.
4. Corporate-action and adjusted-price methodology.
5. Data-family modular pricing, minimum contract, setup and support fees.
6. Personal internal research, persistent storage, backtesting, derived data and retention rights.
7. Whether a small four-instrument pilot is commercially available.

## 4. Recommended provider inquiry sequence

Priority A — SSI FastConnect:
- First determine whether the user already has an active SSI securities account and wants to activate a read-only Market Data API key.
- The user must complete registration/authentication personally through the official SSI Developer Portal. Never share API keys, API secrets, OTP or tokens in ChatGPT or GitHub.
- Before persistent data collection, request clear terms on internal retention and backtesting.

Priority B — Vietstock DataFeed:
- Request a quote for a small individual-research pilot, not a broad enterprise integration.
- Request exact API endpoints for daily OHLCV, historical EOD, VNINDEX, foreign/proprietary activity, corporate actions and fundamental statements.
- Request a field dictionary, production sample schemas, history depth, pricing and data-use rights.

Priority C — FiinGroup API DataFeed:
- Request an individual/research-scale package and a separate quote for API DataFeed (not FiinPro-X).
- Prioritize fundamentals, ownership, proprietary/foreign activity, macro and corporate actions.
- Ask whether a limited symbol/date pilot can be supplied before committing to a full contract.

## 5. Standard provider questionnaire

Send the same questions to each commercial provider so quotes are comparable:

1. Can an individual investor use the feed for private, non-commercial investment research and analysis?
2. Which exact product/API and data families are included?
3. Is historical daily OHLCV available for HOSE and HNX, including delisted instruments? How many years?
4. Are intraday data, foreign activity, proprietary activity, negotiated trades and corporate actions available? Please define every field.
5. Are prices raw or adjusted? What corporate-action methodology and correction policy are used?
6. What are the update latency, EOD finalization time, rate limits, pagination limits and service SLA?
7. What are the setup fee, monthly/annual fee, per-endpoint fee, historical download fee and minimum contract?
8. May the user persist raw data locally for personal research? For what duration?
9. May the user calculate and retain derived indicators, run private historical backtests and retain derived results?
10. Are attribution, deletion, no-redistribution or other conditions required?
11. Can the provider supply a small pilot for VIB, DPM, PVT and VNINDEX, with schema/field dictionary and representative dates?
12. Can the answers and applicable license be provided in writing?

## 6. Proposed pilot and decision gates

Do not compare vendors using screenshots or unrelated timestamps. Use the same symbol, session, trading date, timezone and price basis.

Pilot:
- Instruments: VIB, DPM, PVT and VNINDEX.
- Data: daily OHLCV, matched/negotiated split where supplied, foreign fields where defined, and corporate actions.
- Windows: recent contiguous EOD period, a historical period, and one corporate-action interval where available.
- Reconciliation: at least one independent official or licensed source; preserve both values and record the reason for every material conflict.

A provider can be selected for one data family without being selected for all FOQ-6. A source that passes OHLCV qualification may still fail foreign flow or fundamental qualification.

Mandatory gates:
- Legal/contractual access confirmed.
- Internal use and retention/backtest rights confirmed.
- Field schema and semantics documented.
- Coverage and freshness fit the intended calculation.
- Representative reconciliation passed.
- Cost and support are acceptable.
- User explicitly approves provider-specific implementation.

## 7. Decision recommendation

Preliminary recommendation, pending provider responses:
- **Technical pilot first:** SSI FastConnect Market Data-only scope, if the user has an SSI account and the terms support the intended personal research.
- **Commercial alternative first:** Vietstock DataFeed, because the public API catalogue gives the clearest endpoint-level evidence for the Vietnamese market-data fields FOQ-6 needs.
- **Broader-data alternative:** FiinGroup API DataFeed, especially if the user wants fundamentals, ownership, institutional activity and macro from one provider.
- **Official disclosures:** retain as the reference layer for reconciliation and company events.

No provider is yet approved for persistent data acquisition. No adapter is authorized by this report.

## 8. Source references

All sources below are official provider or product pages reviewed on 2026-12-17:

- SSI FastConnect overview: https://developers.ssi.com.vn/en/docs/getting-started
- SSI service overview, eligibility and fee FAQ: https://developers.ssi.com.vn/docs/faq/service-overview
- SSI Market Data history and latency FAQ: https://developers.ssi.com.vn/docs/faq/market-data
- SSI terms and environments: https://developers.ssi.com.vn/docs/getting-started/terms-and-environments
- SSI FastConnect terms and conditions: https://developers.ssi.com.vn/en/term-condition
- Vietstock DataFeed product page: https://datafeed.vietstock.vn/
- Vietstock API catalogue: https://datafeed.vietstock.vn/Home/ApiDocumentation
- Vietstock historical trading API: https://datafeed.vietstock.vn/Home/ApiDocumentation?selectedApiId=13
- Vietstock time-series API: https://datafeed.vietstock.vn/Home/ApiDocumentation?selectedApiId=10
- FiinGroup API DataFeed solution: https://fiingroup.vn/vi/giai-phap-du-lieu-chung-khoan-api-datafeed-microsite.html
- Vietstock Streaming guide: https://datafeed.vietstock.vn/Streaming
- VietstockFinance support contact guide: https://static1.vietstock.vn/vietstock/2025/VSTF_Huong_dan_su_dung_2025.pdf
- FiinGroup API DataFeed contact: https://datafeed.fiingroup.vn/lien-he
- FiinGroup API DataFeed KRX notice: https://fiingroup.vn/vi/news-fg/Fiingroup-Thong-Bao-Ve-Dich-Vu-API-Datafeed-Lien-Quan-Viec-Go-live-Cua-He-Thong-Giao-Dich-KRX-id2556882.html
- FiinGroup API DataFeed brochure: https://fiingroup.vn/upload/docs/FiinGroup_API_Datafeed.pdf
- FiinPro-X platform pricing (not API DataFeed pricing): https://fiinpro.com/pricing
