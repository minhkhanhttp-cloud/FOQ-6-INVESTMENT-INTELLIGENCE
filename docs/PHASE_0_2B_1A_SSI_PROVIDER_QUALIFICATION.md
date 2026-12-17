# FOQ-6 Phase 0.2B-1A-SSI — SSI MCP Provider Qualification

**Version:** 0.1-proposal  
**Status:** Qualification dossier — pending user review and provider-specific approval  
**Provider preference:** SSI MCP is the user's preferred primary source for market data, subject to qualification  
**Implementation status:** No adapter or live acquisition authorized  
**Scope:** Public market data, read-only, manually initiated during qualification

## 1. Purpose and decision boundary

Record the SSI MCP product, documented capabilities, unresolved semantics, legal/retention questions, and a controlled pilot plan before any connector or adapter implementation.

The user has stated that SSI data is more trusted and should be preferred when available. This is a source-priority preference, not proof that every SSI field is complete, correct for every use, licensed for durable storage, or available through this ChatGPT session.

This dossier is a qualification proposal. It does not authorize network code, automated polling, raw-payload retention, redistribution, broker-account access, or trading actions.

## 2. Provider and official product facts

Provider: SSI Securities Corporation (SSI).  
Product: SSI MCP.  
Official MCP endpoint: `https://mcp.ssi.com.vn/mcp`.  
Official documentation: `https://mcp.ssi.com.vn/docs/`.  
Connection guide: `https://mcp.ssi.com.vn/docs/ket-noi/`.  
Tool guide: `https://mcp.ssi.com.vn/docs/huong-dan-tool/`.  
Terms: `https://mcp.ssi.com.vn/docs/dieu-khoan-su-dung/`.

The SSI documentation reviewed for this dossier identifies version 2026-10-08 and states:
- A valid SSI account is used to authenticate through SSI's sign-in flow.
- Access granted to the MCP client is read-only access to public market data.
- SSI describes the MCP service as free for eligible SSI customers; any AI-platform subscription is separate.
- The service does not expose the user's balances, personal portfolio or account information and cannot place or modify orders.
- The documented MCP scope is public market data, not private brokerage-account integration.

These are provider-published statements and must be rechecked at implementation time because product scope and terms may change.

## 3. Documented tool coverage

The current official tool guide describes 56 active tools in Phase 1:
- 40 market-data tools (`marketdata_*`);
- 5 SSI Research tools (`research_*`);
- 9 condensed fundamental-analysis tools (`fundamental_*`);
- 2 basic technical-analysis tools (`technical_*`).

Documented areas include:
- Intraday and daily stock prices/trading information;
- daily price statistics and market indices, including VNINDEX, VN30 and HNX30;
- detailed daily trading information, including order matching/negotiated trades and foreign-investor fields where the source has data;
- corporate/financial statements, cash flow and valuation ratios such as P/E, P/B, ROE and ROA;
- news, corporate events, industry classifications and selected macro/market reference data;
- SSI Research content for the supported coverage universe;
- basic technical analysis.

### 3.1 Important documented constraints

- The tool guide states that most time-series tools support a maximum lookback of approximately 730 days (about two years). Exact limits vary by tool.
- Time-series parameters commonly use `range` and optional `toDate`; the documented date format is `DD/MM/YYYY`, with tool-specific exceptions.
- The tool guide states data timestamps use Vietnam time (UTC+7) and monetary values use VND unless the source market uses another unit.
- The detailed daily trading tool documents negotiated trades and foreign-investor data when available, but explicitly does not provide domestic-investor data.
- The documented technical tool set is basic (two tools); this does not establish that SSI MCP supplies every FOQ-6 indicator or raw input needed for MA9/21/50/200, RS, A/D, CMF20, OBV, trade-level POC/VAH/VAL, or full breadth calculations.
- The existence of a tool category does not establish complete ticker/date coverage, field semantics, update latency, or historical completeness.

No FOQ-6 metric may be inferred from a similarly named provider field without a field-level mapping and validation.

## 4. ChatGPT connection feasibility

SSI's connection guide lists ChatGPT among supported AI clients and describes a custom MCP connector flow using the endpoint above and SSI authentication.

OpenAI's current Help Center article, "Connecting custom MCP servers in ChatGPT" (https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt), states that custom MCP server connections are available on ChatGPT Business and Enterprise/Edu on ChatGPT web. Free and Plus personal plans are not listed as eligible for this custom-server connection feature. Therefore, the user's currently identified Free plan cannot directly add this SSI custom MCP server in ChatGPT under the published eligibility rules. SSI's statement that ChatGPT is a supported client does not override OpenAI's plan-level availability restrictions.

This does not prevent using SSI MCP through another MCP-compatible AI client that SSI supports, or reassessing ChatGPT connectivity if the user's plan/workspace eligibility changes. A connector must not be described as connected until it is actually configured and authorized in the user's environment.

Do not ask the user to disclose an SSI password, OTP, API secret, browser cookie, or authorization token in chat or GitHub. Authentication must occur only through SSI's official authorization page and a supported client flow.

## 5. User-selected source policy

Proposed FOQ-6 source hierarchy for Vietnamese market data:
1. **SSI MCP — preferred primary provider** when the required field is available, fresh, and semantically qualified.
2. **Official exchange and issuer disclosures — authoritative cross-checks** for exchange publications, corporate actions and company-reported facts.
3. **Vietstock Finance — supplementary comparison source** and candidate licensed data feed, subject to its separate Phase 0.2B-1A qualification.
4. **VNDirect MCP and other qualified providers — secondary alternatives** when SSI coverage is missing or an independent comparison is needed.

This is an operational acquisition priority, not a legal-authority ranking. A material conflict must preserve both observations and be marked CONFLICTED until reconciled. Do not silently overwrite an SSI observation with another source or vice versa.

## 6. Proposed pilot dataset

Pilot instruments requested for qualification:
- VIB;
- DPM;
- PVT;
- VNINDEX.

Proposed first-pass scope:
- daily end-of-day OHLC and close;
- daily volume, with matched and negotiated components kept separate where explicitly supplied;
- foreign buy/sell/net fields only where explicitly supplied and their definitions are documented;
- source trading date/session and retrieval timestamp;
- raw versus adjusted price basis kept separate;
- currency, unit, exchange and instrument identity;
- source response/tool name, query parameters, provider/documentation version and coverage status.

The pilot should use a small representative date sample across each symbol, including ordinary sessions and (if available) sessions with corporate actions, missing data, negotiated volume, or unusual market conditions. Exact dates and numeric tolerances are to be frozen only after inspecting actual SSI responses and official comparison records.

Intraday data, full fundamental history, ownership, proprietary flow inference, macro series and research reports are outside the first pilot unless separately approved.

## 7. Mandatory field-level qualification

Before mapping any SSI response into the canonical FOQ-6 schema, record for each field:
1. Exact SSI tool and response field name.
2. Provider description and units.
3. Instrument/exchange coverage.
4. Trading-date versus publication-time semantics.
5. Update cadence, session-finalization and correction policy.
6. RAW/ADJUSTED price basis and corporate-action treatment.
7. Volume basis: matched, negotiated, total, or another explicitly defined quantity.
8. Foreign buy/sell/net definition, if present.
9. Null, zero, unavailable and not-applicable semantics.
10. Historical depth, pagination and rate/request limits.
11. Mapping to the canonical field, or explicit exclusion.
12. Validation sample and reconciliation outcome.

Unknown semantics are blockers, not implementation assumptions.

## 8. Terms, storage and retention — unresolved

The SSI MCP public terms reviewed describe scope, eligibility, read-only access and fees. The reviewed public pages do not provide a sufficiently explicit answer for FOQ-6 to assume:
- whether raw MCP responses may be retained in a persistent local/repository-backed data store;
- permitted retention duration and deletion requirements;
- whether transformed/derived datasets may be retained;
- whether data may be used for long-term backtesting or internal research;
- attribution requirements;
- restrictions on bulk extraction, caching, redistribution or sharing with third parties;
- whether separate written permission or a commercial data license is required for systematic historical storage.

Therefore:
- Do not treat “free”, “public market data”, or “read-only” as automatic permission for durable storage or bulk use.
- Do not commit real provider payloads, user account data, credentials or tokens to Git.
- Until SSI clarifies retention rights, use synthetic fixtures for CI and do not persist real raw responses beyond what the official connector/platform necessarily processes.
- Obtain written clarification from SSI or an applicable license before durable retention, systematic historical collection, redistribution, or production use.

## 9. Security and operational controls

- Read-only public data only; no balances, positions, orders or personal account information.
- No trading token, order API, OTP collection, credential sharing or account automation.
- No secrets, tokens, cookies, authorization headers or personal identifiers in source code, fixtures, logs, commits or issues.
- No scraping, undocumented endpoints, reverse engineering, access-control bypass or rate-limit evasion.
- Manual, user-initiated requests during qualification; no schedule, background polling or unattended refresh.
- Fail visibly on authentication errors, rate limits, stale data, incomplete pages, schema changes or missing required fields.
- Preserve provider/source timestamp separately from local retrieval timestamp.
- Keep raw and adjusted prices separate; matched and negotiated volume separate.
- Never represent a missing field as zero or infer domestic investor activity from residual volume.

## 10. Reconciliation and acceptance plan

### Comparison sources
- Official HOSE/VNX publications and issuer disclosures where applicable;
- Vietstock Finance as an independent secondary data source, subject to its own terms;
- user-confirmed broker/app observations where a public official comparison is unavailable.

### Comparison method
- Align the same ticker, exchange, trading session, timezone and price basis.
- Compare OHLC, close, volume components and foreign fields separately.
- Record exact SSI query/tool, provider timestamps, retrieval time, response pagination and any corrections.
- Establish field-specific tolerances only after observing source precision, rounding and official definitions.
- Investigate differences caused by RAW/ADJUSTED series, negotiated trades, session timing, corporate actions, delayed updates or source corrections.
- Retain both source values and a reasoned conflict record; do not silently select a winner.

### Qualification acceptance gates
1. Official SSI product and endpoint revalidated.
2. Actual ChatGPT custom-MCP availability confirmed for the user's account/workspace.
3. SSI authentication completed by the user only through the official SSI authorization flow.
4. Tool inventory and response schemas captured without exposing secrets.
5. Pilot coverage for VIB, DPM, PVT and VNINDEX documented.
6. Field semantics, timestamps, units, price basis and volume basis frozen.
7. Data retention and permitted internal use clarified in writing or explicitly constrained to non-persistent use.
8. Reconciliation samples and field-specific tolerances documented.
9. Security and failure behavior reviewed.
10. User explicitly approves the provider-specific decision record.

Failure of any material gate leaves SSI in **PREFERRED / QUALIFICATION BLOCKED** status. No adapter is authorized.

## 11. Subsequent phases (not authorized by this dossier)

- **Offline mapping/parser fixtures:** only after the schema and sample-data retention permissions are known. Use synthetic fixtures if provider samples cannot be retained.
- **Manual read-only connector/adapter:** requires separate explicit approval, documented supported access method, and a resolved storage/retention model.
- **Production or scheduled acquisition:** out of scope; requires a separate architecture, legal, security and operational review.

The existing generic Phase 0.2B-1 Vietstock qualification track remains separate and unchanged. SSI qualification is a parallel provider-specific dossier; it does not cancel or approve Vietstock.

## 12. Decision requested from the user

Review and approve or amend:
- SSI MCP as FOQ-6's preferred primary market-data provider;
- the proposed VIB, DPM, PVT and VNINDEX pilot scope;
- the field-level and reconciliation gates;
- the rule that no durable retention or adapter implementation begins until SSI terms and access rights are clarified.

**Current decision:** user preference for SSI priority is recorded; technical qualification, retention permission, pilot acceptance and adapter authorization remain pending.
