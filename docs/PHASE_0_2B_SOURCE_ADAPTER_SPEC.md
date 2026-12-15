# FOQ-6 Phase 0.2B — Approved Read-Only Source Adapters

**Version:** 0.1-proposal  
**Status:** Approved specification — Phase 0.2B-0 implementation authorized; Phase 0.2B-1 remains separately gated  
**Base:** Phase 0.2A merged to `main`  
**Target:** A separately reviewed, manually triggered, read-only source acquisition layer  
**Safety boundary:** No unattended collection, broker trading, private account data, credential storage, scraping, or access-control bypass.

## 1. Purpose

Phase 0.2A established deterministic ingestion, normalization, lineage, run manifests and output envelopes using synthetic/user-supplied fixtures. Phase 0.2B defines how approved external data enters that pipeline through independently versioned adapters.

The adapter layer must remain separate from calculation engines. Provider-specific payloads are captured first, then parsed into canonical observations under the existing schemas and quality rules.

## 2. Governing principles

1. **Explicit source approval:** No provider or acquisition method is enabled merely because a public webpage or endpoint exists.
2. **Read-only and user-triggered:** Initial operation is manually initiated by the user; no scheduled polling or background refresh.
3. **Evidence preservation:** Preserve exact retrieved bytes, retrieval metadata and SHA-256 before parsing, subject to source terms.
4. **No silent inference:** Do not infer units, currency, timezone, ticker identity, exchange, price basis, volume basis, missing values or corporate actions.
5. **Provider isolation:** Adapter output is a raw capture plus parse result; downstream engines consume canonical observations only.
6. **Fail visibly:** Authentication, rate-limit, timeout, schema drift, stale data and partial retrieval produce explicit acquisition states. No quiet fallback to cached data.
7. **Reproducibility:** Record adapter name/version, source reference, request parameters excluding secrets, retrieval time, payload hash, parser version and source coverage.
8. **No trading authority:** An adapter cannot generate orders, execute transactions or autonomously recommend a trade.

## 3. Proposed staged delivery

### Phase 0.2B-0 — Adapter framework and user-supplied file adapter

First implementation slice proposed for approval:

- Define a common adapter interface and acquisition result contract.
- Implement a deterministic local-file adapter for explicitly supplied CSV/JSON files.
- Support explicit encoding, delimiter, header mapping and timestamp/number parsing configuration; do not guess ambiguous formats.
- Capture original file bytes through the Phase 0.2A raw-capture contract.
- Parse into canonical observations only when the user-supplied mapping fully specifies required fields.
- Quarantine malformed/ambiguous rows with row-level errors and preserve the source file/capture lineage.
- Add synthetic fixtures for valid, malformed, partial, duplicate, stale and conflicting rows.
- No external network access is required for this slice.

### Phase 0.2B-1 — First external provider adapter (separate approval)

A provider adapter may be implemented only after a source-specific approval record defines:

- provider and exact product/service;
- documented access method (official API, licensed feed, user export, or another expressly permitted method);
- terms/licensing and any redistribution/storage restrictions;
- endpoints or file formats and permitted fields;
- authentication mechanism and secret-handling boundary, if any;
- rate limits, pagination, retries and failure behavior;
- timestamp/timezone semantics, update cadence and historical depth;
- mapping to canonical metrics, units, currencies, market and price/volume basis;
- representative reconciliation cases against official disclosures or user-confirmed data.

**Vietstock policy:** Vietstock Finance remains the preferred Vietnamese-equity market-data source where available, with official exchange/company disclosures used for cross-checking. This preference is not authorization to scrape, reverse-engineer undocumented endpoints, bypass controls, or assume that an API/export is available. The exact permitted access method and terms must be confirmed before a Vietstock network adapter is specified for implementation.

**Broker data:** No VNDIRECT or other broker connector is included in this proposal. Any future broker integration requires a separate decision and must initially be strictly read-only, with the exact accessible data scope documented. No broker credentials or account identifiers may be committed to the repository.

## 4. Common adapter contract

Every adapter must expose:

- `adapter_id`, `adapter_version`, `source_name`, `source_type`;
- acquisition mode (`USER_FILE` or explicitly approved read-only provider mode);
- source reference and non-secret request parameters;
- `started_at`, `retrieved_at`, completion state and coverage interval;
- raw capture identifier and SHA-256 digest;
- parser version and canonical mapping version;
- records received, accepted, quarantined and rejected;
- structured warnings/errors and explicit retryability;
- data-family and instrument/metric coverage.

Suggested acquisition states: `SUCCESS`, `PARTIAL`, `FAILED`, `BLOCKED`, `UNSUPPORTED`. These describe acquisition, not module calculation status. They must not be conflated with observation verification or SI claim-verification states.

An adapter must be deterministic for a fixed byte payload and fixed explicit configuration. Network responses are not assumed deterministic; each retrieval is a distinct raw-capture event.

## 5. Parsing and normalization rules

- Preserve original source values and raw file/payload references.
- Require explicit column-to-field mapping for non-standard headers.
- Require explicit date/time format and timezone where relevant.
- Require explicit decimal/thousands separators when ambiguous.
- Require explicit unit, currency, market, ticker/instrument mapping and price basis when not unambiguously declared by the source.
- Keep matched volume and negotiated volume separate.
- Keep RAW and ADJUSTED price series separate.
- Never fill missing values with zero or forward-fill missing sessions.
- Do not deduplicate by deleting evidence; use documented idempotency keys and preserve all raw captures.
- Conflicting observations remain visible and flow through Phase 0.2A conflict handling.
- Corporate-action adjustments are not calculated by the adapter unless a separately versioned, tested transformation is approved.

## 6. Security, privacy and operational boundaries

- Secrets must never appear in source code, fixtures, logs, commit messages, test output or raw request snapshots.
- If an approved provider requires credentials, use a separately approved runtime secret mechanism; no secret-management implementation is authorized by this proposal.
- Do not collect personal data, broker account numbers, balances, order history or portfolio data in this phase.
- Do not store cookies, session tokens or browser profiles in the repository.
- Respect provider terms, robots/access restrictions and rate limits. No scraping or bypassing access controls.
- Initial adapters are manually invoked and read-only. No cron, scheduled Actions, daemon, persistent production database or automatic refresh.
- Any provider data-retention restriction must be represented explicitly; a reference-only capture is acceptable only when its retrieval and byte-verification contract is satisfied.

## 7. Error and status behavior

| Condition | Required behavior |
|---|---|
| User file missing/unreadable | `FAILED`; no observation emitted |
| Unsupported format or ambiguous mapping | `BLOCKED`; request explicit configuration |
| Some rows valid, some invalid | `PARTIAL`; retain row-level errors and accepted-row lineage |
| Provider authentication denied | `FAILED` or `BLOCKED`; never retry with guessed credentials |
| Rate limit / temporary outage | Explicit retryable failure; no unmarked stale substitution |
| Schema drift / unknown fields | Quarantine affected records; do not silently discard material fields |
| Stale source data | Preserve with freshness status; downstream metric policy decides whether calculation is blocked |
| Conflicting sources | Preserve all observations and conflict groups; no silent source winner |
| Missing required identity/unit/time basis | Quarantine or block dependent calculation |
| Payload cannot be retained or referenced lawfully | Mark capture unavailable; it cannot support a decision-grade result |

## 8. Test and validation requirements

- Contract tests for every adapter implementation.
- Deterministic replay tests: same bytes plus same mapping/version produce equivalent canonical observations.
- Negative tests for malformed bytes, ambiguous dates/numbers, missing required fields, unsupported schema versions and partial files.
- Security tests ensuring secrets are redacted from logs and serialized manifests.
- Regression tests for RAW/ADJUSTED separation, matched/negotiated separation, duplicate captures, conflict preservation, stale observations and point-in-time identity/calendar behavior.
- Provider adapters must have fixture-based tests that run offline; CI must never require provider credentials or network access.
- Reconciliation tests compare representative records to an independently identified source and record tolerance, price basis and timestamp alignment.

A passing test suite establishes adapter behavior for covered fixtures only; it does not establish provider-wide accuracy, uninterrupted availability, legal permission, investment performance or production readiness.

## 9. Acceptance criteria for Phase 0.2B-0

1. A common adapter contract is documented and enforced by tests.
2. A user-supplied CSV/JSON file can be captured immutably and parsed only with explicit mapping/configuration.
3. Every accepted observation traces to its exact raw capture and source row.
4. Malformed and ambiguous rows are quarantined with actionable reasons.
5. Acquisition state is distinct from observation and calculation status.
6. No field inference, silent conversion, synthetic default, or evidence deletion occurs.
7. Offline CI validates all fixtures and adapter contract tests.
8. No network, credentials, broker data, scheduled refresh, persistent production store or trading automation is introduced.

## 10. Decisions reserved for user approval

Before Phase 0.2B-1, the user must explicitly approve:

- the first external provider and exact data family;
- its permitted access method and terms;
- whether the initial source is Vietstock Finance, official exchange/company disclosures, or another source;
- whether any broker read-only connection is in scope (default: no);
- retention policy and any permitted raw-payload storage;
- reconciliation authority and acceptable tolerances per metric.

The first implementation slice should not be expanded to an external provider until these decisions are resolved.

## 11. Non-goals

This proposal does not implement provider access, credentials, secret management, scheduling, caching, production storage, historical market-universe reconstruction, macro scoring, prediction, investment recommendations or order execution.

## 12. Approval and change control

This specification was explicitly approved by the user and merged to main in PR #6. It authorizes only the Phase 0.2B-0 offline user-supplied CSV/JSON adapter. It does not approve any external provider, network access, broker connector or Phase 0.2B-1 work. Changes to the adapter contract, data semantics, source permissions or safety boundaries require versioned review.
