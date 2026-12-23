# FOQ-6 Provider Qualification Matrix
Version: 0.1
Review date: 2026-12-18
Status: Research evidence only — no provider is approved for production ingestion.

## 1. Qualification rules

A provider is not qualified merely because its documentation advertises a "real-time" feed. Qualification is scoped to:
- provider legal entity and contracted product;
- interface, endpoint, WebSocket channel/topic and market segment;
- data family and fields;
- intended use (monitoring, analysis, backtest, storage, redistribution);
- entitlement, permitted users, retention and derived-data rights;
- measured pilot latency, completeness, sequence integrity and recovery behavior.

Evidence classes:
- DOCUMENTED: stated in current public provider documentation;
- MEASURED: verified from an authorized pilot with raw timestamps and repeatable measurements;
- CONTRACTUAL: explicitly confirmed in signed terms, order form or written provider approval;
- UNKNOWN: not established by available evidence.

Only the combination of DOCUMENTED + MEASURED + CONTRACTUAL can pass a production qualification gate. Unknowns remain BLOCKED or UNKNOWN according to whether access/permission is absent or evidence is merely incomplete.

## 2. Provider comparison

| Provider | Publicly documented capability | Important cadence / technical caveat | Access / entitlement evidence | Data rights and retention | Current FOQ-6 status |
|---|---|---|---|---|---|
| SSI FastConnect v3 | REST Market Data; WebSocket DATA topics include matched trades, index trade, index summary, quotes, foreign room, negotiated put-through, odd-lot and market/session flags. | WebSocket is push-based; client must maintain heartbeat and re-subscribe after reconnect. Different topics are distinct feeds; measure each separately. | SSI account, FastConnect registration and approval, and acceptance of service terms are required. API token scopes matter; do not request trading scope for a market-data-only pilot. | Public pages reviewed do not establish FOQ-6 rights to persist raw data, long-term archive, backtest, or redistribute. Obtain written confirmation. | Preferred candidate; access not yet confirmed; rights UNKNOWN; pilot BLOCKED. |
| DNSE OpenAPI | WebSocket Trade, Trade Extra, Quotes, OHLC, OHLC Closed, Expected Price, Market Index, Foreign Investor, Estimated VN30, session and security-definition channels. | Market Index updates periodically at about 5-second intervals; most trade/quote channels are event-driven. WebSocket connection max 8 hours and server PING interval 3 minutes per docs. Security Definition is batch BOD/EOD. Board IDs distinguish regular matched and negotiated/odd-lot boards. | SDK documentation requires API Key and API Secret. Exact user entitlement and account requirements need provider confirmation. | Public technical docs reviewed do not settle storage, historical reuse, backtesting or derived-data rights. Obtain written confirmation. | Strong secondary pilot candidate; entitlement and contractual rights UNKNOWN. |
| TCBS iFlash OpenAPI | Developer portal advertises REST/WebSocket, realtime price, market board, trades and history; supports HOSE/HNX/UPCoM and derivatives. | Public landing page does not provide enough field-by-field update cadence, sequence, heartbeat/recovery and event timestamp detail to set freshness policies. | API Key from TCInvest and OTP/JWT flow are documented at overview level. Need confirm eligibility and market-data-only scopes. | Public overview does not establish persistent storage, backtesting or redistribution rights. | Candidate for technical due diligence only; BLOCKED pending detailed specs and rights. |
| Vietstock DataFeed | Previously identified product materials describe streaming market-data channels; current contractual and API documentation not independently established in this review. | Do not rely on historic marketing/spec material for current field cadence or service guarantees. | Current access route and entitlement need confirmation. | Storage/backtest/redistribution rights UNKNOWN. | Not qualified; research pending. |
| FiinGroup / FiinTrade DataFeed | Potential institutional source for market, ownership, financial and macro datasets; product scope must be confirmed against current technical documentation. | Do not assume every data family is tick-level or has identical update cadence. | Current product/API scope and customer eligibility need confirmation. | Contractual usage, storage, derived analytics and redistribution rights UNKNOWN. | Not qualified; research pending. |
| Exchange / issuer official disclosures | Primary evidence for listed-company filings, corporate actions and official exchange notices/index publications. | Often publication-based or end-of-day, not a substitute for intraday order/trade streaming. | Public access depends on the specific endpoint/document. | Follow source-specific terms and applicable law; public availability is not blanket permission for bulk storage or redistribution. | Required cross-check/reference layer; not a universal realtime provider. |

## 3. Current evidence references

### SSI
- Terms and environments: https://developers.ssi.com.vn/docs/getting-started/terms-and-environments
- FastConnect service overview: https://developers.ssi.com.vn/docs/faq/service-overview
- WebSocket FAQ: https://developers.ssi.com.vn/docs/faq/websocket
- Market Data FAQ: https://developers.ssi.com.vn/docs/faq/market-data
- DATA topic subscription reference: https://developers.ssi.com.vn/en/docs/api-reference/subscribeUnsubscribeMarketData
- WebSocket connection reference: https://developers.ssi.com.vn/en/docs/api-reference/connectWebSocket

### DNSE
- Market Data WebSocket guide: https://developers.dnse.com.vn/docs/guide/market-data/connect/
- Market Data FAQ: https://developers.dnse.com.vn/docs/guide/faq/
- Market Data SDKs: https://developers.dnse.com.vn/docs/sdk/market_data/

### TCBS
- Developer portal: https://developers.tcbs.com.vn/

## 4. Required written questions before any pilot

Send these questions to the provider and preserve the written response in the qualification record:

1. Does the entitlement include market-data-only API access, without any trading permission?
2. Which HOSE/HNX products, channels and fields are included, and which are delayed, periodic, aggregated, indicative or end-of-day?
3. What timestamp does each field carry: exchange/event time, provider publish time, or server generation time? Are sequence numbers/event IDs available?
4. What are the documented service levels, rate limits, connection limits, heartbeat, reconnect, replay and gap-recovery mechanisms?
5. May the customer retain raw payloads and normalized data? If yes, for how long and in which storage environments?
6. May the customer use the data for internal investment research, indicators, derived analytics and historical backtesting?
7. May data be shared with the customer's own private software or cloud infrastructure? Are subcontractors/cloud processors subject to additional approval?
8. Are screenshots, reports, alerts or derived metrics containing source data considered redistribution?
9. What are the fees, renewal/cancellation conditions and any additional charges for historical downloads?
10. What is the procedure for correcting, restating or identifying erroneous historical data?

No credentials, API keys, secrets, OTPs or private keys may be committed to the repository or pasted into issue/PR comments.

## 5. Pilot design — after entitlement and rights are confirmed

Run a time-boxed, read-only market-data pilot. Do not enable order placement or trading scopes.

Suggested sample coverage:
- Securities: VIB, DPM, PVT and a small liquid cross-section from HOSE/HNX.
- Market indices: VN-Index and HNX Index; preserve a separate ex-Vin benchmark only if its constituents and calculation method are explicitly defined by FOQ-6.
- Channels: trade/tick, quote, index, foreign investor, negotiated/put-through, odd-lot, session status and EOD final/corrected snapshot where available.
- Market states: pre-open, continuous trading, lunch break, ATC, post-close and non-trading day.

For every received message preserve, when supplied:
- provider, product, endpoint/channel/topic and subscription parameters;
- event time, source publish time, source-as-of, received-at and retrieved-at;
- exchange/security identifiers, board/market segment, event ID/sequence;
- raw payload hash and storage-rights reference;
- cache/delay/provisional/final/correction flags.

Measure p50/p95/p99 transport latency, event age, heartbeat gaps, reconnect recovery time, sequence gaps, field completeness and cross-source divergence. Do not interpret a quiet/no-trade instrument as a dead feed; use heartbeat and control instruments separately.

Keep matched, negotiated and odd-lot trades distinct. Never silently combine them into one volume or money-flow metric.

## 6. Decision gate

| Gate | Required evidence | If absent |
|---|---|---|
| G0 — Legal / entitlement | Approved account, market-data-only scope, current terms | BLOCKED |
| G1 — Rights | Written storage, retention, internal analytics and backtest permission | BLOCKED |
| G2 — Technical contract | Channel/field map, timestamp semantics, cadence, rate limits, heartbeat/reconnect and recovery spec | UNKNOWN |
| G3 — Pilot measurement | Raw sample, reproducible latency/completeness/sequence/recovery measurements | UNKNOWN |
| G4 — Reconciliation | Comparison against official exchange/issuer evidence and independent provider where available | UNKNOWN |
| G5 — Production approval | G0–G4 pass, risk sign-off, versioned policy and user acceptance | BLOCKED until explicit approval |

## 7. Current conclusion

SSI remains the preferred first candidate because the current developer portal documents a clear FastConnect v3 route and separate DATA topics, including negotiated trades and foreign-room information. This is a candidate selection, not a provider qualification.

DNSE is the best documented secondary technical candidate in the public evidence reviewed because its documentation distinguishes event-driven channels from periodic Market Index updates and explicitly describes board identifiers and WebSocket lifecycle. That does not establish data rights or prove lower latency.

TCBS remains a discovery candidate until detailed channel-level specifications and contractual rights are obtained.

No live adapter, credential handling, persistent provider-data store, or production freshness threshold is authorized by this document.
