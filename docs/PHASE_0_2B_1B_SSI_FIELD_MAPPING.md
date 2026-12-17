# FOQ-6 Phase 0.2B-1B-SSI — SSI Field Mapping and Offline Integration Contract

**Version:** 0.1-proposal  
**Status:** Draft — pending user review  
**Dependency:** PR #10 (SSI provider qualification dossier) must be merged before implementation begins  
**Scope:** Documented-tool mapping, canonical contract rules and synthetic/offline validation only  
**Implementation status:** No SSI network adapter, live request, credential flow, raw-data retention or production integration authorized

## 1. Purpose and boundary

Translate the public SSI MCP tool catalogue into a controlled FOQ-6 field-mapping plan. This document distinguishes:
- fields/functions the SSI documentation explicitly describes;
- candidate canonical FOQ-6 metrics;
- field semantics that remain unverified until an actual response schema/sample is available;
- data families excluded from the first pilot.

The public tool guide documents tool names and high-level functions but does not provide the complete JSON response field names/types for every tool. Therefore, this document is not a frozen provider parser contract. Exact source-field mappings must remain PENDING until an authorized, non-sensitive sample response or provider schema is available.

This proposal does not override the SSI qualification dossier, provider terms, FOQ-6 data governance, or the repository's external-adapter approval gates.

## 2. Relevant SSI tools and candidate FOQ-6 mapping

| Data family | SSI tool(s) documented | Candidate FOQ-6 output | Mapping status / constraint |
|---|---|---|---|
| Daily equity trading data | `marketdata_list_daily_stock_infor`; `marketdata_list_stock_daily_data` | Daily price observations; separate matched/negotiated volume; foreign buy/sell/net only where explicitly returned | Tool purpose is documented. Exact response fields, OHLC availability, units, field nullability, price basis, and foreign-flow definitions remain PENDING sample/schema validation. |
| Intraday equity data | `marketdata_list_stock_infor`; `marketdata_list_intraday_stock_infor` | Intraday price/volume observations, only in a later separately approved slice | The full tool documents raw/unadjusted price and `sysToken` continuation. Exact event granularity, execution-vs-aggregate semantics and fields still require validation. Excluded from the first EOD pilot. |
| Market index daily series | `marketdata_list_index_daily_data` | VNINDEX daily index-level observations | Tool and supported index family are documented. Exact OHLC/close field names, units, timestamp semantics and correction policy remain PENDING. |
| Corporate-action adjustment factors | `marketdata_list_adjusted_rate` | Corporate-action reference/adjustment inputs | Tool purpose is documented; do not calculate an adjusted price series until factor definitions, direction, effective dates and adjustment formula are validated. |
| Corporate actions and share issues | `marketdata_list_corporate_actions`; `marketdata_list_share_issue` | Event/reference records | Use event-specific schemas only after event code, announcement/effective/ex-date/payment-date meanings and correction/cancellation states are confirmed. |
| Financial statements | `marketdata_list_finance_balance_sheet`; `marketdata_list_finance_income_statement`; `marketdata_list_finance_cash_flow`; `fundamental_list_balance_sheet_summary`; `fundamental_list_income_summary`; `fundamental_list_cash_flow_summary` | Quarterly/annual fundamental observations | Tool coverage is documented. The detailed finance tools use tool-specific date parameter semantics (the resource guide documents `to` for these statement tools); summary tools are separate. Exact line-item identifiers, units, sign conventions, cumulative-vs-quarter values, audit status and fiscal-period dates require response/resource validation. |
| Financial ratios / valuation | `marketdata_list_finance_indicator`; `marketdata_list_corp_finance_finance_indicator`; `fundamental_list_financial_ratios`; `fundamental_list_valuation_snapshot`; `fundamental_list_valuation_history` | P/E, P/B, EPS, ROE, ROA and other explicitly defined ratios | These exact tool names appear in the current SSI guide. The snapshot tool has filter/result caveats: the current guide says industry (`industryCode`) and exchange (`exchange`) filters return empty, so query per symbol; a symbol may return multiple rows without a definitive current-row marker. Validate denominator/TTM/period semantics, null/zero meaning, and duplicate/current-row selection. Never assume every similarly named field has the FOQ-6 definition. |
| Ownership / shareholders | `fundamental_list_shareholder_structure`; `marketdata_list_share_holder_detail` | Ownership snapshots and major-holder reference observations | Group ownership and major-shareholder listings are documented. SSI states that the shareholder-structure result includes a publication date; validate its exact field path and date meaning, along with holdings vs voting rights, beneficial-owner identity and change-vs-snapshot semantics. Not a substitute for transaction attribution. |
| Leadership | `marketdata_list_company_leaderships` | Leadership reference/event records | Current/listed leadership coverage is documented; historical effective dates and change-event completeness remain unverified. |
| News / issuer events | `marketdata_list_company_news`; `marketdata_get_company_news_detail` | Source-linked news/claim candidates | Store source and publication timestamps, but do not infer claim truth or investment impact. SI claim verification remains governed by the separate SI schema. |

The tool guide also documents a daily detailed trading tool with matched/negotiated activity and foreign-investor fields where available, but no domestic-investor data. No domestic-flow metric may be inferred from a residual or total. The current official guide also lists `marketdata_list_company_profile`, `marketdata_list_company_leaderships`, `fundamental_list_shareholder_structure`, `marketdata_list_share_holder_detail`, `fundamental_get_dividend_and_capital`, `marketdata_list_sub_companies`, `marketdata_list_company_news`, `marketdata_get_company_news_detail`, `marketdata_list_corporate_actions` and `marketdata_list_share_issue` for company reference, ownership, dividends and corporate events.

## 2.1 Pilot tool input contract — documented parameters

The current SSI tool guide identifies the following input parameters for the most relevant pilot tools. These are documented tool inputs, not response-field schemas. The client must still retrieve/inspect the exact registered tool schema before making any request.

| Pilot purpose | SSI tool | Required inputs in current guide | Optional inputs in current guide | Important constraint |
|---|---|---|---|---|
| Daily equity trading | `marketdata_list_daily_stock_infor` | `range` | `symbol`, `toDate`, `exchange`, `pageSize`, `pageIndex` | Full daily version; includes price, matching/negotiated activity and foreign-investor data when available; no domestic-investor fields. Valid ranges are tool-specific (documented: `1d`, `3m`, `6m`, `1y`, `max_range`). |
| Alternative daily equity data | `marketdata_list_stock_daily_data` | `range` | `symbol`, `toDate`, `exchange`, `pageSize`, `pageIndex` | Do not assume it has the same fields as the full detailed tool; qualify response schemas independently. |
| Daily market index | `marketdata_list_index_daily_data` | `indexCode`, `range` | `to`, `includeToday` | Date argument is `to`, not `toDate`; validate the accepted `indexCode` for VNINDEX from current tool metadata. |
| Balance sheet | `marketdata_list_finance_balance_sheet` | `symbol`, `range` | `yearReport`, `lengthReport`, `to`, `isAudit`, `pageSize`, `pageNumber` | Date argument is `to`; documented range choices are `1y` and `max_range`. |
| Income statement | `marketdata_list_finance_income_statement` | `symbol`, `range` | `yearReport`, `lengthReport`, `to`, `isAudit`, `pageSize`, `pageNumber` | Date argument is `to`; documented range choices are `1y` and `max_range`. |
| Cash flow statement | `marketdata_list_finance_cash_flow` | `symbol`, `range` | `yearReport`, `lengthReport`, `to`, `isAudit`, `pageSize`, `pageNumber` | Date argument is `to`; documented range choices are `1y` and `max_range`. |
| Financial indicators by reporting period | `marketdata_list_finance_indicator` | `symbol` | `yearReport`, `lengthReport`, `pageSize`, `pageIndex`, `orderBy`, `order` | Do not substitute its fields or period definitions with a similar condensed tool. |
| Condensed financial ratios | `fundamental_list_financial_ratios` | `symbol` | `yearReport`, `lengthReport`, `orderBy`, `order`, `pageSize`, `pageIndex` | Validate each ratio definition and reporting-period basis independently. |

A further input exception relevant to later news ingestion is `marketdata_list_company_news`: the current reference guide documents `to` (not `toDate`) and a shorter maximum history than most price time series. News is outside the first pilot.

For the first EOD pilot, the request planner should use one explicit symbol at a time for VIB/DPM/PVT even where `symbol` is technically optional, and should pass the exact requested index code for VNINDEX only after validating it against SSI's tool schema/resource. Do not guess parameter names, date aliases, accepted enum values, pagination cursors, or response shapes.

## 3. First pilot scope

The proposed qualification pilot remains limited to:
- VIB;
- DPM;
- PVT;
- VNINDEX.

First data family: daily end-of-day market observations. The pilot must establish whether the provider actually returns, for each instrument/date:
- trading date and instrument identity;
- price fields and their exact definitions;
- matched volume and negotiated volume as separate values, if supplied;
- foreign buy/sell/net fields only if supplied with explicit definitions;
- source update/publication timestamp, if supplied;
- unit, currency and price-adjustment basis.

OHLC availability is not assumed solely from the phrase “daily trading information”; it must be observed in the exact tool response and verified against the provider's field description.

Intraday, tick/trade-level volume profile, macro, news ingestion, research recommendations, ownership changes, and full fundamental history are outside the first data pilot. They require separate mapping and acceptance.

## 4. Canonical observation mapping rules

The existing `schemas/market_observation.schema.json` and `docs/DATA_DICTIONARY.md` remain authoritative. Candidate rules:

| Canonical field | SSI mapping rule |
|---|---|
| `source_name` | `SSI MCP` |
| `source_type` | `MARKET_DATA` for market series; use the appropriate existing enum for issuer disclosures/events only when justified |
| `source_url` | Official SSI MCP documentation/product reference, not an invented per-row URL |
| `retrieval_method` | Exact tool identifier, e.g. `SSI_MCP:marketdata_list_daily_stock_infor` |
| `source_timestamp` | Populate only if the response exposes a timestamp with a known meaning; otherwise null |
| `retrieved_at` | Local retrieval time captured by the client, ISO-8601 with explicit UTC offset |
| `trading_date` | Exchange trading date from the provider response; never substitute retrieval date |
| `observed_at` | Use a precise event/observation timestamp only if the provider defines it; otherwise null with `trading_date` and a non-event time-basis quality flag |
| `ticker` / `instrument_id` | Map only from an explicit provider identifier and validated security master; ticker alone is not a stable identity |
| `exchange` | Map only from an explicit provider field and effective-dated identity reference; unresolved venue is UNKNOWN/null, not inferred |
| `market` | `VN` for a validated Vietnam-market instrument/index record |
| `metric` / `value` | One canonical metric per observation. No source field is mapped until its response path, type and meaning are verified. |
| `unit` / `currency` | Explicit source unit/currency; VND and shares may be used only where provider documentation or response metadata confirms them |
| `price_basis` | RAW only when explicitly documented/returned for that tool/series; ADJUSTED only when its formula and corporate-action treatment are validated; otherwise UNKNOWN |
| `frequency` | `1D` for completed daily sessions; do not label intraday observations as daily |
| `verification_status` | Initially UNVERIFIED; promote to CROSS_CHECKED only after aligned independent reconciliation |
| `quality_flags` | Explicit flags for missing fields, stale data, unknown price basis, incomplete coverage, unresolved identity or source conflict |
| `missing_reason` | Required for null values; never encode missing volume/price/foreign data as zero |
| `lineage` | Must identify the raw-capture reference and source event/row where available; no fabricated source ID |

The source uses Vietnam time (UTC+7) and VND for monetary amounts unless the underlying market is denominated otherwise. The client must still validate the actual response field and unit. Index levels use index points, not VND. Tool arguments are not globally uniform: most stock time-series tools use `range` plus optional `toDate`, while the index daily tool, financial-statement tools and company-news tool document `to`; argument names and date formats must be frozen per tool from its live schema/resource, not normalized by guesswork.

## 5. Universe and market-structure controls

- The FOQ-6 eligible equity universe excludes UPCOM. If an SSI response includes UPCOM securities, the adapter must reject/exclude them from the eligible pilot rather than silently changing the universe rule.
- Exchange membership must be effective-dated for the observation's trading date. A current exchange label must not be backfilled into historical observations.
- HNX-to-HOSE transfers must be applied only from the verified effective trading date and official exchange evidence.
- Matched and negotiated volume remain separate. The CIE default A/D, CMF20 and OBV inputs use matched volume under the canonical data dictionary.
- Foreign-investor fields are optional and must retain the provider's sign convention and definition. No domestic-investor flow is inferred.
- POC/VAH/VAL exact volume profile requires validated trade-level matched price/quantity observations. The existence of an intraday tool alone does not prove that SSI exposes this granularity. Otherwise, exact volume profile remains BLOCKED; D1 OHLCV-based profile is explicitly APPROXIMATE only.
- VNINDEX is included in the pilot. An ex-Vingroup index cannot be reconstructed without effective-dated constituent/weight history and a separately approved methodology; no proxy is silently substituted.

## 6. SSI-specific request semantics to preserve

The public tool guide documents:
- time-series requests commonly use `range` and optional `toDate` (not `fromDate`), with tool-specific exceptions;
- dates commonly use `DD/MM/YYYY`, with index-performance and intraday exceptions;
- most time-series tools have a maximum lookback of about 730 days, while news, price-statistic and intraday tools have shorter/special limits;
- pagination can use `pageSize`, `pageIndex`/`pageNumber`, and some intraday responses use `sysToken`;
- the tool catalogue includes tools for HOSE, HNX and UPCOM, so FOQ-6's own eligible-universe filter must be applied independently.

The client must not silently convert date formats, assume every tool supports every `range`, truncate a paginated response, or claim full-history coverage after a capped request. Exact per-tool request schemas and retry/rate-limit behavior remain subject to actual tool metadata.

## 7. Retention, raw capture and the existing pipeline

The provider's public terms describe public, read-only data and technical logging, but do not explicitly resolve FOQ-6's durable raw-payload retention, derived-data retention, systematic backtesting, bulk extraction or redistribution rights.

The current FOQ-6 raw-capture contract supports STORED, REFERENCE_ONLY and UNAVAILABLE:
- STORED/REFERENCE_ONLY require exact-byte SHA-256 and a reader that can retrieve the referenced bytes for verification.
- REFERENCE_ONLY requires an explicit retention restriction reason.
- UNAVAILABLE captures cannot support normalized decision-grade observations in the current normalization path.

AUD-0B0-01 separately records that the existing offline adapter's process-local reader is not a durable storage backend. A provider adapter must not label a payload STORED unless a durable retrieval contract and restart/new-process test exist.

Until SSI clarifies the permitted retention model:
- no durable SSI payload storage, bulk historical collection or repository fixtures containing real SSI data;
- CI uses synthetic fixtures only;
- no claim of replayability or decision-grade normalized provenance from an UNAVAILABLE payload;
- any transient in-memory analysis path, if proposed, requires a separate contract specifying lawful processing, provenance, expiry and non-persistence semantics before implementation.

## 8. ChatGPT and live-access gate

OpenAI's current custom-MCP documentation states that custom MCP server connections/full MCP support are available on ChatGPT Business and Enterprise/Edu on web. The currently identified ChatGPT Free plan is not eligible under that published availability statement. SSI's listing of ChatGPT as a supported client does not override OpenAI's account/workspace eligibility.

No SSI MCP tool is connected to this assistant session. This phase must not pretend to have tested a live SSI payload. A permitted MCP-compatible client may be used for qualification only after the user authenticates on SSI's official OAuth page; credentials, OTPs, cookies and tokens must never be shared in chat or GitHub.

No adapter, network call, polling, or secret storage is implemented by this document.

## 9. Offline validation plan

Use synthetic fixtures only until real sample retention is explicitly permitted. Tests must cover:
1. daily equity rows with separate price, matched-volume and negotiated-volume metrics;
2. missing foreign fields represented as null with reason, not zero;
3. unknown/ambiguous price basis blocks adjusted/raw dependent calculations;
4. duplicate dates and duplicate provider event IDs;
5. pagination truncation and missing-page detection;
6. stale/future timestamps, invalid timezone and date-format errors;
7. HNX/HOSE effective-date transitions and UPCOM exclusion;
8. conflicting SSI and independent-source observations retained under one conflict group;
9. incomplete daily session coverage;
10. schema drift, unknown fields and null/zero semantics;
11. no secret values in logs, manifests or fixtures;
12. raw-capture durability/REFERENCE_ONLY/UNAVAILABLE behavior.

CI must remain offline and must not contain SSI credentials or require an SSI account.

## 10. Acceptance gates before any adapter code

All gates are mandatory:
1. PR #10 merged and its provider qualification dossier available on main.
2. Actual tool names, input schemas and response schemas captured from an authorized MCP client without secrets.
3. Exact source field names, types, units, null semantics and timestamp meanings mapped.
4. Price basis and matched/negotiated/foreign definitions validated per tool.
5. Pilot coverage for VIB, DPM, PVT and VNINDEX documented.
6. UPCOM exclusion and effective-dated exchange identity enforced.
7. Raw payload/derived-data rights and retention/expiry model clarified in writing or explicitly limited by an approved transient contract.
8. AUD-0B0-01 resolved for the intended capture mode, including restart/retrieval test where applicable.
9. Independent reconciliation sample dates, basis alignment and per-field tolerances approved.
10. Offline positive/negative fixtures and contract tests pass.
11. User explicitly approves the provider-specific mapping and access method.

Failure of any material gate leaves the provider in PREFERRED / QUALIFICATION BLOCKED status. Do not create an SSI network adapter or promote observations to decision-grade.

## 11. Proposed next implementation slice — not authorized here

After the gates above, submit a separate implementation PR for:
- a deterministic SSI response parser over a frozen response schema;
- explicit request/response pagination handling;
- mapping into the existing Phase 0.2B acquisition result and canonical observation contracts;
- offline synthetic fixture tests only, or provider samples only where retention is permitted;
- manual, read-only, user-triggered requests only, if separately authorized.

Production storage, scheduled refresh, historical bulk extraction, broker-account access and order execution remain out of scope.

## 12. Official references

- SSI MCP overview: https://mcp.ssi.com.vn/docs/
- SSI tool guide: https://mcp.ssi.com.vn/docs/huong-dan-tool/
- SSI terms of use: https://mcp.ssi.com.vn/docs/dieu-khoan-su-dung/
- OpenAI — Connecting custom MCP servers in ChatGPT: https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt
- FOQ-6 provider qualification: PR #10 — https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/10

All external facts must be rechecked at implementation time because provider capabilities, terms and platform availability can change.
