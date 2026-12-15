# Phase 0.2B-1A — Vietstock Provider Qualification Dossier

**Version:** 0.1-draft  
**Date:** 2026-12-15  
**Status:** Qualification in progress — NOT APPROVED  
**Candidate provider:** Vietstock / CTCP Tài Việt  
**Implementation authorization:** NONE  
**Repository baseline:** `main` at `2fea132fc7f4a177c232f0e1f5067b293ac026a2`

## 1. Executive determination

Vietstock is a technically plausible candidate with a documented commercial data product. Public documentation establishes that Vietstock DataFeed advertises REST APIs, Streaming and Sync Data; its API documentation lists 68 APIs across nine categories and directs customers who need data for a product to request a package and access authorization from Vietstock.

This does **not** establish that this FOQ-6 project, its individual user, or its intended storage/processing use is licensed. Public material reviewed does not establish the applicable price-history entitlement, permitted individual/internal research use, historical depth, retention rights, redistribution restrictions, rate limits, or exact contract terms.

The general Vietstock community terms are not a sufficient substitute: the page identifies itself as the agreement for the community/social portal. It includes copyright ownership and restrictions on reproduction/copying/resale/commercial use, but it does not resolve the separate DataFeed or VietstockFinance data license.

**Qualification result:**
- Technical route: **DOCUMENTED AT PRODUCT LEVEL; account entitlement and specific endpoints remain unverified.**
- Legal permission: **NOT ESTABLISHED for FOQ-6 automated acquisition or reuse.**
- Storage/retention rights: **NOT ESTABLISHED.**
- Pilot data contract: **PROPOSED, not frozen.**
- Provider approval: **BLOCKED pending written provider confirmation and user acceptance.**

No requests have been made to Vietstock. No credentials, endpoints, cookies or browser sessions have been used. No adapter or external connection is authorized.

## 2. Evidence reviewed

| Evidence | What it establishes | What it does not establish |
|---|---|---|
| [Vietstock DataFeed home](https://datafeed.vietstock.vn/) | DataFeed is presented as a financial-data integration service for customer applications/products, with API, Streaming and Sync Data offerings. | FOQ-6-specific license, package, price or storage permissions. |
| [DataFeed API documentation](https://datafeed.vietstock.vn/Home/ApiDocumentation) and [Historical trading data API](https://datafeed.vietstock.vn/Home/ApiDocumentation?selectedApiId=13) | Public API catalogue; 68 APIs in nine categories. The historical-trading entry shows a demo URL with symbol/date/page parameters. | A public anonymous production endpoint or unrestricted right to call, store or reuse those APIs. Exact production endpoint, account authorization, plan, rate limits and historical coverage. |
| [Timeframe trading API](https://datafeed.vietstock.vn/Home/ApiDocumentation?selectedApiId=10) | Public documentation shows a demo daily-resolution history request and fields for time, OHLC, volume and status. | Does not establish whether the volume is matched-only or includes negotiated trades, price adjustment basis, production entitlement or retention rights. |
| [DataFeed Streaming documentation](https://datafeed.vietstock.vn/Streaming) | A documented authenticated streaming architecture is described, using API key/secret, access token and SignalR/WebSocket. | That streaming is needed or licensed for this daily EOD pilot; no credentials or access granted by documentation alone. |
| [Vietstock community terms](https://community.vietstock.vn/terms) | The community portal terms state Vietstock's copyright claims and restrict reproduction, copying, resale and commercial exploitation of services. | The terms page is expressly for the community portal; it is not a complete DataFeed/VietstockFinance license for this use case. |
| [Vietstock Finance user guide (2025)](https://static1.vietstock.vn/vietstock/2025/VSTF_Huong_dan_su_dung_2025.pdf) | Describes user-account registration, membership upgrades and user-facing Finance service. | Permission for automated extraction, long-term dataset storage or use as an application data source. |

### Evidence interpretation

The public product documentation supports contacting Vietstock about an official licensed feed. It does not support treating public website pages, visible chart data, demo examples or undocumented network calls as an authorized acquisition method.

The provider must confirm in writing which contract and product govern the proposed use. The legal terms for community content must not be conflated with a DataFeed agreement.

## 3. Access-method qualification

| Candidate method | Current finding | Decision |
|---|---|---|
| Official Vietstock DataFeed REST API | Public API catalogue exists; the provider says customers can request data and API access. No FOQ-6 account/package or authorization verified. | **Preferred route, pending written offer/authorization.** |
| Official Vietstock DataFeed Streaming | Public documentation describes authenticated real-time SignalR/WebSocket. Not needed for initial daily pilot. | Out of pilot scope. |
| VietstockFinance website/manual export | A user-facing Finance service and account/membership workflow are documented. No explicit automated export or storage permission established. | Manual user export may be considered only after applicable terms and export permissions are confirmed. |
| Website scraping, private endpoints, reverse-engineered calls, reuse of browser cookies/session | No permission established. | **Prohibited for this project.** |
| Public demo endpoints/examples | Documentation examples are not evidence of production access rights or a license to collect/retain data. | Not approved for ingestion. |

**Additional technical finding:** The public API catalogue exposes two potentially relevant demo examples: (a) historical trading data with code/date/page parameters and (b) a timeframe-history API whose documented daily resolution returns time/OHLC/volume/status arrays. These are useful to ask Vietstock about, but the URLs shown are explicitly demo examples and do not authorize production requests. The data semantics needed by FOQ-6—especially adjusted versus raw prices and matched versus negotiated volume—remain unconfirmed.

**Access gate:** Only a documented, provider-authorized product and method, issued for the user's account and the stated FOQ-6 purpose, may proceed. Any change in product, account, method or purpose requires requalification.

## 4. Provider questions requiring written answers

The following must be answered by Vietstock's authorized sales/licensing or technical representative. A marketing page or generic account subscription is not a substitute.

### A. Product and permitted use
1. Which exact product/package provides daily historical OHLC and trading volume for HOSE shares (e.g. VIB), and what is the exact product name/version?
2. Is an individual subscriber allowed to use the feed solely for personal investment research and analysis in a private FOQ-6 workspace/repository?
3. Does permission cover programmatic API access from the user's own computer and a manually triggered, read-only process?
4. Is use limited to the named individual, devices, IP addresses, or a particular application? Is any separate developer/integration license required?
5. Are derived indicators, charts, model inputs and internal research outputs permitted if raw source data is not redistributed?

### B. Data scope and semantics
6. Does the package include historical daily OHLC, close, matched/on-exchange volume and negotiated volume as separately defined fields?
7. What is the available historical depth, update schedule, correction/revision policy and expected publication time after market close?
8. Are prices raw/unadjusted, adjusted, or both? If adjusted, what corporate actions and methodology/version are applied?
9. What are the exact units, currency, precision, exchange timezone, trading-date and session-close conventions?
10. Are suspended sessions, no-trade sessions, ticker changes and delisted instruments represented explicitly?

### C. Storage, retention and derived data
11. May the user persist exact raw API responses locally for replay, audit and regression testing? If yes, for how long?
12. May normalized OHLCV records be retained after subscription expiry? What about derived indicators and analysis outputs?
13. Are local backups, encrypted backups and storage in a private GitHub repository permitted? (The project will not commit credentials or bulk raw data to Git.)
14. Must data be deleted at expiry/termination? Are there archival or audit exceptions?
15. What attribution is required in internal reports and screenshots?
16. What are the restrictions on disclosure, redistribution, sharing with another person, public posting, model training or use in an application?

### D. Technical and commercial conditions
17. What are the official API base URL, versioned endpoint documentation, authentication method and sandbox/test procedure?
18. What are request quotas, burst limits, pagination limits, concurrency limits, timeout/retry guidance and service hours?
19. Is there a read-only daily-history endpoint and a CSV/Excel export option for a small pilot?
20. What are the fees, trial terms, minimum subscription period, renewal/cancellation conditions and support contact?

**Required evidence:** written response, applicable contract/order form/license, exact product documentation and any account-specific usage policy. Record document date/version and the provider representative or department. Do not store passwords, API secrets or personal identity documents in this repository.

## 5. Proposed pilot data contract (not yet approved)

The smallest useful pilot is one instrument and one data family. This avoids prematurely qualifying the full breadth of Vietstock's catalogue.

| Dimension | Proposed pilot | Approval state |
|---|---|---|
| Instrument | VIB (HOSE) | Proposed; user confirmation required |
| Frequency | Daily end-of-day | Proposed |
| History | 60 completed trading sessions | Proposed; subject to entitlement |
| Fields | Trading date, ticker/security identity, exchange, open, high, low, close, volume | Proposed |
| Volume | Matched/on-exchange volume as one explicit field; negotiated volume excluded unless supplied separately and defined | Definition must be confirmed |
| Price basis | RAW and ADJUSTED as separate series; no mixing | Provider methodology required |
| Units | VND/share and shares, subject to provider's documented output units | Provider confirmation required |
| Time | Asia/Ho_Chi_Minh display; preserve source timestamp and source timezone semantics | Provider confirmation required |
| Acquisition | Manual, user-triggered, read-only | Required boundary |
| Storage | Local raw payload only if written retention permission is granted; otherwise no raw persistence and a permitted reference-only design must be approved | BLOCKED |
| Use | Private internal research and QA only; no public redistribution | Provider confirmation required |

The 60-session window is intended for a parser and reconciliation pilot, not statistical validation or a claim of full historical coverage. If the provider's minimum package, historical depth or field definitions differ, return to the user for approval before changing scope.

## 6. Reconciliation and acceptance standard

Vietstock must not be used as its own independent validation source. Reconciliation will compare the pilot output with an independent authoritative exchange data source or an independently licensed dataset. User-supplied screenshots/files may be retained as supplementary evidence, but not silently treated as the authoritative comparator.

### Required matching keys
- Stable instrument identity plus ticker and exchange effective on the trading date.
- Exact trading date and session.
- Same currency, unit, price basis and volume basis.
- Explicit source publication/retrieval timestamp and data revision/correction status.

### Field-by-field checks
1. **Identity/session:** exact match; unresolved symbol mapping or session mismatch blocks the row.
2. **OHLC:** compare only like-for-like raw or adjusted series. Confirm tick size and source precision before setting a numeric tolerance. No tolerance is to be invented in advance.
3. **Volume:** compare matched volume only with matched volume. Negotiated volume must remain separate; do not compare a total that includes negotiated trades against matched volume.
4. **Coverage:** reconcile the full expected trading-session calendar; report missing, duplicate, stale and out-of-range sessions. Never forward-fill a missing daily bar.
5. **Corporate actions:** inspect split, dividend and other adjustment events; keep raw and adjusted records distinct and document the adjustment factor/source.
6. **Corrections:** preserve original and corrected observations, source timestamps and capture hashes; do not overwrite history.
7. **Outcome:** each field/session is PASS, CONFLICTED, MISSING, STALE or BLOCKED with a reason and source lineage.

### Proposed pilot acceptance thresholds
- 100% of pilot rows have resolvable instrument identity, trading date, exchange, unit, currency/price basis and source provenance.
- 100% of expected sessions in the agreed sample window are accounted for as present or explicitly missing/non-trading with evidence.
- Zero silent unit, price-basis or matched/negotiated-volume substitutions.
- Zero unresolved material OHLC/volume conflicts at sign-off. Any conflict is retained and escalated, not averaged.
- Exact reproducibility from a permitted retained payload, or an explicitly approved reference-only alternative with its replay limitation documented.
- All parser, schema, malformed-input, partial-history, duplicate, stale, future-dated, schema-drift and conflict tests pass offline without provider credentials.

Numeric tolerances for prices and volumes remain **TBD** until the provider's tick/precision/rounding rules and independent comparator's conventions are documented.

## 7. Storage and retention decision matrix

| Provider permission | FOQ-6 handling |
|---|---|
| Raw and normalized storage expressly permitted, with retention period | Store exact payload and normalized records only within the approved scope/retention; add expiry/deletion controls. |
| Normalized storage permitted, raw payload storage prohibited | Do not mark raw payload as STORED; use a non-payload capture reference only if the provider permits it, and document that exact replay is unavailable. |
| Temporary processing only; no persistence | Process in memory only; do not create durable raw or normalized records. |
| Rights unclear, silent or contradictory | BLOCK ingestion and seek written clarification. |
| Rights revoked or contract expires | Stop acquisition; apply contractually required deletion/retention policy; preserve only non-restricted audit metadata if allowed. |

AUD-0B0-01 remains a hard prerequisite: the current raw-capture implementation uses a process-local reader and does not prove durable, cross-process retention. No provider capture may be labelled STORED until a durable storage contract and restart/new-process retrieval test exist.

## 8. Provider approval register

| Qualification item | Status | Evidence required to close |
|---|---|---|
| Provider identity | PARTIAL | Confirm contracting entity and named DataFeed product |
| Official access method | PARTIAL | Account-specific API authorization and documentation |
| FOQ-6 permitted purpose | OPEN | Written license/terms response |
| Automated/manual access scope | OPEN | Explicit permission for manually triggered API/file retrieval |
| Data field coverage | OPEN | Product schema/sample payload and field definitions |
| History and update cadence | OPEN | Written coverage/update/correction specification |
| Raw/normalized retention | OPEN | Written storage, backup, expiry and deletion rights |
| Derived research output | OPEN | Written permission and attribution requirements |
| Technical limits | OPEN | Rate limits, pagination, retry and sandbox details |
| Independent reconciliation source | OPEN | Selected official/independently licensed comparator |
| Pilot instrument/date window | PROPOSED | User approval and provider entitlement confirmation |
| AUD-0B0-01 storage durability | OPEN | Versioned storage semantics and cross-process test |
| User source approval | NOT GRANTED | Explicit user approval after all material terms are documented |

**Current provider decision: BLOCKED — NOT QUALIFIED.**

## 9. Immediate next actions (no adapter work)

1. Send the questions in Section 4 to Vietstock through its official DataFeed contact/request channel.
2. Obtain the proposed product, price/terms, API documentation, sample schema and written usage/retention response.
3. Compare the response against the pilot contract and storage decision matrix.
4. Present a completed provider qualification record and unresolved exceptions to the user.
5. Only after user approval, freeze the provider-specific data contract and begin offline parser/fixture work. A live adapter requires a separate explicit authorization.

Official DataFeed contact route: [Request data / API access](https://datafeed.vietstock.vn/) (the official DataFeed page provides a data request form). The published VietstockFinance user guide also lists **data@vietstock.vn** and **0908 16 98 98** for technical/data support. No request has been submitted by this repository change.

## 10. Explicit prohibitions

Until the provider-specific approval record is complete:
- no Vietstock scraping or undocumented endpoints;
- no use of public demo endpoints for production ingestion;
- no reuse of website cookies, browser sessions or personal credentials;
- no API keys/secrets committed to GitHub or written into tests/logs;
- no external network adapter, scheduled polling, cache or unattended job;
- no raw data retention or redistribution beyond a written license;
- no VNDIRECT/broker integration or trading capability.

---
This dossier is a qualification work product, not legal advice, a provider license, or authorization to access data. Publicly available web documentation was reviewed on 2026-12-15; provider-specific contract terms remain to be obtained.
