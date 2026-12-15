# FOQ-6 Phase 0.2B-1 — External Provider Onboarding and First Read-Only Adapter

**Version:** 0.1-proposal  
**Status:** Draft — pending explicit user review and source-specific approval  
**Prerequisite:** Phase 0.2B-0 merged to `main`; post-merge acceptance audit recorded  
**Implementation status:** Not authorized  
**Default operating boundary:** Manually triggered, read-only, no unattended collection

## 1. Purpose

Define a controlled process for selecting, qualifying and onboarding the first external market-data source into FOQ-6. The purpose is not to connect a provider immediately. It is to ensure that provider access, data semantics, retention rights and reconciliation rules are known before a network adapter is written.

The provider adapter must feed the existing Phase 0.2A raw-capture and normalization pipeline. It must not contain SI/MRD/CIE calculations, make investment decisions or execute transactions.

## 2. Candidate and recommended initial data family

### Candidate source

**Vietstock Finance** is the preferred candidate for Vietnamese equity price/history data under the repository's data-governance policy. Official exchange and company disclosures remain independent cross-check sources for material observations and corporate actions.

This is a candidate recommendation, not a finding that Vietstock offers a permitted or technically available API, export endpoint or license for the intended use. No undocumented endpoint, scraping, browser-session reuse, reverse engineering or access-control bypass is permitted.

### Narrow first data family

If the user selects Vietstock and a permitted access route is verified, the proposed first data family is:

- one explicitly selected HOSE-listed instrument for pilot testing;
- daily end-of-day OHLC and close price;
- daily matched/on-exchange volume only where the source explicitly defines it;
- source date/session, retrieval timestamp and timezone semantics;
- RAW and ADJUSTED price basis as separate series, never blended;
- currency and unit explicitly declared by the source.

Negotiated volume, foreign buy/sell flows, fundamentals, corporate actions, index constituents, macro series and intraday data are excluded from the first pilot unless separately specified and approved. The pilot instrument is selected by the user before fixtures or live retrieval are authorized.

## 3. Mandatory provider qualification record

No external adapter implementation may begin until the following record is complete and approved:

1. **Provider identity:** legal/provider name, exact product/service and documentation URL.
2. **Data scope:** exact instrument universe, metrics/fields, frequency, historical depth and coverage gaps.
3. **Permitted access method:** official documented API, licensed feed, user export/file, or another method expressly permitted by the provider.
4. **Terms and rights:** applicable terms, licensing, permitted internal use, storage/retention, redistribution restrictions and attribution requirements.
5. **Technical contract:** documented endpoint or export format, schema/version, pagination, rate limits, request quotas, retry rules and error codes.
6. **Time semantics:** exchange timezone, source timestamp meaning, session-close convention, publication/update cadence and correction policy.
7. **Price/volume semantics:** RAW/ADJUSTED, split/dividend treatment, OHLC definition, matched versus negotiated volume, currency, unit and rounding.
8. **Security boundary:** whether authentication is required; approved runtime secret mechanism if needed; no credentials in code, fixtures, logs, manifests or repository history.
9. **Retention design:** whether exact raw payloads may be stored, for how long, and the durable retrieval mechanism. If retention is restricted, define the lawful reference-only alternative.
10. **Reconciliation plan:** independent reference source, sample dates, price basis, timestamp alignment, tolerances per field and treatment of known differences.
11. **Operational limits:** manual invocation, maximum request volume, timeout behavior, user-visible failure state and explicit stop conditions.

An incomplete item blocks provider approval; it must not be filled by assumption.

## 4. Proposed staged implementation

### 0.2B-1A — Provider qualification and contract freeze

- Complete the provider qualification record.
- Review the access method and terms.
- Obtain user approval of provider, product, data family, pilot instrument and retention model.
- Freeze a versioned provider-specific field mapping and acquisition contract.
- No network code is written in this stage.

### 0.2B-1B — Offline parser and reconciliation fixtures

- Build parser/mapping code against permitted sample exports or provider-supplied fixtures.
- Store only fixtures that may lawfully be retained; otherwise use synthetic fixtures matching the documented schema.
- Add positive, partial, malformed, schema-drift, stale, duplicate, conflict and correction tests.
- Reconcile representative values against official exchange/company sources and user-confirmed observations.
- CI remains fully offline and requires no provider credentials.

### 0.2B-1C — Manually triggered read-only acquisition

This stage requires a separate explicit user approval after 0.2B-1A/1B review.

- Implement only the documented permitted access method.
- No scraping, undocumented API calls, cookie/session automation, CAPTCHA bypass, rate-limit evasion or browser-profile reuse.
- No scheduled polling, background refresh, cron, persistent production database or trading automation.
- Each retrieval is a distinct capture with retrieval metadata, payload hash and explicit acquisition status.
- Authentication failure, rate limit, timeout, schema drift or missing required fields must fail visibly; never substitute unmarked stale values.

## 5. Canonical data and adapter requirements

The provider adapter must:
- emit the common acquisition result contract from Phase 0.2B;
- preserve raw bytes before parsing, subject to provider terms;
- record adapter/parser/mapping versions and exact non-secret request parameters;
- map only fields explicitly declared by the provider contract;
- use PM-09 validation and existing canonical schemas;
- retain source value, source unit and source timestamp semantics;
- preserve RAW and ADJUSTED prices separately;
- preserve matched and negotiated volume separately;
- retain all source observations and conflict groups;
- report freshness, coverage and missing sessions explicitly;
- never infer instrument identity from ticker alone when identity is ambiguous.

### Raw-capture prerequisite

Before external provider ingestion, resolve audit finding AUD-0B0-01: the current file adapter verifies payload bytes through a process-local reader and does not implement durable retention. The provider adapter must not label a payload `STORED` unless the storage contract provides a durable retrievable reference and a restart/new-process retrieval test. If only a lawful reference is permitted, use the approved reference-only contract and document its limits.

## 6. Error and status behavior

| Condition | Required result |
|---|---|
| Provider access method/terms not approved | BLOCKED; no request made |
| Authentication denied | FAILED or BLOCKED; no guessed credentials |
| Rate limit / transient outage | FAILED with retryability; respect provider retry guidance |
| Schema drift / unknown material field | Quarantine or BLOCK affected records |
| Partial history / missing sessions | PARTIAL with explicit coverage gaps |
| Stale payload | Preserve with STALE; downstream metric policy decides usability |
| Conflicting value against independent source | Preserve both; mark conflict and apply no silent winner |
| Unsupported price or volume basis | BLOCKED for dependent metric |
| Payload retention not permitted | Apply approved reference-only/unavailable policy; never claim durable storage |

Acquisition status is not observation verification status and is not SI/MRD/CIE execution status.

## 7. Security, privacy and operations

- Read-only scope only.
- No broker account data, balances, orders, positions or personal account identifiers.
- No VNDIRECT or other broker connection in this phase.
- Secrets are not committed to GitHub. If authentication is unavoidable, runtime secret handling requires a separately reviewed mechanism and explicit approval.
- No cookies, browser session tokens, private browser profiles or captured authorization headers.
- No data redistribution or retention beyond provider permission.
- Manual invocation only. No schedule or unattended refresh.
- No trading recommendations or order execution inside the adapter.

## 8. Acceptance criteria

Phase 0.2B-1 is ready for implementation review only when:
1. Provider/product and permitted access method are explicitly approved.
2. Terms/licensing and internal-use/retention restrictions are recorded.
3. Data-family schema and canonical mapping are frozen and versioned.
4. Timezone, session, price basis, volume basis, units and currency are unambiguous.
5. Raw-capture durability semantics are resolved and tested.
6. Offline parser fixtures and negative tests pass without network or secrets.
7. Reconciliation examples, tolerances and timestamp alignment are documented.
8. Rate-limit, outage, partial, stale and schema-drift states are tested.
9. CI requires no provider credentials or external network.
10. The implementation remains read-only, manually invoked and isolated from calculation/trading logic.

## 9. Decisions reserved for the user

The following remain intentionally undecided:

- Whether to select Vietstock Finance as the first external provider, or use an official exchange/company source first.
- Exact permitted access method and applicable terms.
- Pilot ticker/instrument and historical date range.
- Whether only daily EOD OHLCV is in scope, with matched-volume definition confirmed.
- Permitted raw-payload retention and durable storage/reference model.
- Independent reconciliation authority and per-field tolerances.
- Whether authentication is required and, if so, which separately approved runtime secret mechanism is acceptable.

The repository's preference for Vietstock Finance does not itself constitute source approval.

## 10. Non-goals

This proposal does not authorize or implement:
- any live provider request or network adapter;
- scraping, undocumented endpoints or access-control bypass;
- VNDIRECT or other broker connectivity;
- credentials or secrets-management code;
- scheduled refresh, cache, production database or unattended jobs;
- intraday, macro, ownership, foreign-flow or fundamentals feeds;
- corporate-action adjustment calculations;
- investment recommendations, probability models or order execution.

## 11. Approval and change control

This document is a proposal only. User approval must identify the selected provider, exact product/data family, permitted access method and retention/reconciliation boundaries. Approval of this document's general onboarding process does not automatically authorize a live connector unless the provider-specific decision record is complete and explicitly accepted.
