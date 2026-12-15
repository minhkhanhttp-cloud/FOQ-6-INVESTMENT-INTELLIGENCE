# FOQ-6 Data Ingestion, Normalization and Output Envelope Specification

**Version:** 0.1-proposal  
**Status:** Proposed — pending user acceptance  
**Target implementation:** Phase 0.2  
**Branch:** `feat/data-ingestion-envelope-spec-v0.1`

## 1. Purpose and scope

Define the boundary between external/user data sources, immutable raw capture, canonical normalized observations, data-quality decisions, and the SI/MRD/CIE output contracts.

This proposal is a design/contract change only. It does not add live provider access, credentials, scheduled jobs, scraping, or production data storage. Implementation must not begin until this specification and any required amendments are explicitly accepted.

## 2. Design principles

1. **Evidence before normalization:** preserve the source representation before parsing or conversion.
2. **Append-only history:** corrections create a new version/observation; never silently overwrite source history.
3. **No inference by convenience:** do not guess units, currencies, timezone, instrument identity, exchange, price basis, ownership, or missing values.
4. **Point-in-time correctness:** resolve security identity, ticker, exchange, index membership and corporate actions as effective on the observation date.
5. **Reproducibility:** every derived value records formula/version, input lineage, calculation time and relevant parameters.
6. **Provider independence:** calculation engines consume canonical records, not provider-specific payloads.
7. **Fail visibly:** stale, missing, malformed and conflicting data remain explicit; critical defects block dependent calculations.
8. **No trading automation:** ingestion and descriptive calculations do not place orders or create autonomous buy/sell instructions.

## 3. Logical pipeline

`Source Adapter → Raw Capture → Parse/Normalize → Identity & Calendar Resolution → Quality Gate → Canonical Observation Store → Calculation Run → Output Envelope`

### 3.1 Source adapters

An adapter is a separately versioned component for one approved source and data family. It must declare:

- source name, source type, exact endpoint/page/file reference and retrieval method;
- permitted use and any known licensing/access constraints;
- supported instruments/metrics, exchange coverage and historical depth;
- source timestamp semantics, timezone and publication/update cadence;
- pagination, rate-limit, retry and error behavior;
- raw payload format and adapter version.

Preferred Vietnamese equity source policy remains Vietstock Finance where available, cross-checked against official exchange/company disclosures and other reliable sources. This preference does not authorize scraping, bypassing access controls, or assuming an undocumented API. A provider adapter is not approved until its access method and terms are reviewed.

User-provided files, screenshots and manually confirmed values are represented as their own source type and must retain the original artifact/reference where available.

### 3.2 Raw capture

- Store the original payload or a durable reference to it without editing.
- Record `source_name`, `source_url`/artifact reference, `retrieved_at`, adapter version, payload hash and retrieval metadata.
- A repeated retrieval is a new capture event, even when the payload hash is unchanged.
- Never put credentials, API keys, broker account identifiers or private account data into the repository.
- If raw payload retention is restricted, retain only the permitted metadata and a reference; document the limitation.

### 3.3 Parsing and normalization

Normalize into the existing `market_observation.schema.json` and the canonical definitions in `docs/DATA_DICTIONARY.md`.

- Preserve source value and source unit alongside normalized value/unit whenever a conversion occurs.
- Record conversion rule/version and do not round away source precision unnecessarily.
- Keep RAW and ADJUSTED price series distinct; corporate-action adjustment is a separately versioned transformation.
- Keep matched volume and negotiated volume separate. Never silently combine them.
- Keep foreign buy, sell and net fields separate and document sign conventions.
- Distinguish event time, publication time, effective time and retrieval time.
- Timestamps without an explicit/authoritative timezone remain unresolved; do not assume the machine timezone.
- Null values require a specific missing reason; zero is a valid numeric value, not a missing-value substitute.

### 3.4 Security master and effective-dated identity

Introduce an effective-dated security identity mapping before multi-source production ingestion. At minimum it must distinguish:

- stable internal `instrument_id`;
- ticker and ticker validity interval;
- issuer/legal entity;
- exchange and listing/delisting validity interval;
- security type and market/country;
- corporate-action and symbol-change references where applicable.

Ticker alone is not a stable primary key. Ambiguous or overlapping mappings are quarantined and block dependent calculations.

### 3.5 Trading calendar and point-in-time universe

A calendar adapter must identify completed sessions, holidays, exceptional closures and session boundaries for the relevant exchange. CIE consecutive-session calculations must use this calendar; they must not infer a missing session from gaps in the input alone.

Index constituents, weights and sector classifications must be effective-dated. Historical calculations must use membership/weights applicable at the historical as-of date, not today's universe. Until this data is available and validated, full constituent Technical Breadth and Ex-Vingroup reconstruction remain unavailable rather than approximated silently.

## 4. Quality gate and conflict handling

The existing shared quality checks remain non-mutating. The ingestion pipeline adds orchestration around them:

| Condition | Required behavior |
|---|---|
| Missing required field, invalid timestamp/unit or unresolved identity | Reject/quarantine record; dependent calculation BLOCKED |
| Duplicate observation ID or repeated source event | Preserve capture; deduplicate only by documented idempotency rule and retain audit trail |
| Same metric/time with conflicting sources | Retain all observations and conflict group; do not average or select silently |
| Stale observation | Retain with STALE flag; consumer decides whether its freshness contract blocks |
| Missing optional metric | Keep null with reason; only dependent output field becomes unavailable where possible |
| Invalid or unsupported corporate-action adjustment | Preserve raw series; adjusted series unavailable |
| Provider outage/rate limit | Return explicit acquisition failure; do not substitute stale data without flagging it |

Source precedence must be defined per metric and source family in a versioned policy. There is no universal rule that an official source is always fresher or that a market-data vendor is always correct.

## 5. Calculation-run contract

Each calculation run must be reproducible from an immutable input snapshot and explicit configuration.

Required run metadata:

- `run_id` (unique);
- `module` and module output schema version;
- `calculation_version` and software/build identifier;
- `as_of` (offset-aware timestamp);
- `started_at` and `completed_at`;
- exact input observation IDs or immutable snapshot reference;
- parameters, calendar version, identity/universe version and price/volume basis;
- run-level `status`, `quality_flags` and structured errors.

Re-running with identical inputs and identical versions/parameters must produce equivalent canonical outputs. Non-deterministic fields such as execution timestamps are excluded from the deterministic comparison.

## 6. SI/MRD/CIE output-envelope integration

The existing module-specific contracts remain authoritative:

- `schemas/si_output.schema.json`
- `schemas/mrd_output.schema.json`
- `schemas/cie_output.schema.json`

The integration layer must validate each result against its module schema and preserve the shared envelope fields already defined by the interface contract: `module`, `status`, `as_of`, `output_version`, `calculation_version`, `data_lineage` and `quality_flags`.

Rules:

1. Do not flatten or rename module-specific payload fields in the integration layer.
2. A module output is not emitted as PASS if a required input is missing, invalid or conflicted.
3. Use PASS_WITH_WARNING for usable outputs with disclosed non-critical defects; BLOCKED for critical dependency failures; UNKNOWN when evidence is insufficient; NOT_APPLICABLE only when the module is irrelevant.
4. Field-level unavailable values must retain the schema-defined status/reason representation; do not invent zero/default values.
5. The report assembler may combine SI, MRD and CIE outputs, but must preserve module ownership, as-of times, lineage and each module's status.
6. A report inherits the most restrictive material status among its critical inputs. It must not promote UNKNOWN/BLOCKED evidence to PASS.
7. SI claim verification remains separate from observation/data quality verification.

## 7. Proposed implementation slices

### Phase 0.2A — Contract and deterministic integration

- Confirm the data dictionary and module-interface contract needed by ingestion.
- Add raw-capture and normalized-record internal models without external network access.
- Add effective-dated identity/calendar interfaces and explicit unavailable states.
- Add SI/MRD/CIE output-envelope builders and schema validation.
- Add synthetic fixtures for conflicts, stale data, missing units, symbol changes, corporate actions, calendar gaps and mixed statuses.
- Demonstrate end-to-end deterministic runs using synthetic/user-supplied fixtures only.

### Phase 0.2B — Approved source adapters

Only after 0.2A is accepted and tested:
- implement one source adapter at a time;
- document access method, terms, coverage and limitations;
- begin with a read-only, manually triggered acquisition path;
- reconcile representative data against official/company sources and user-confirmed observations;
- keep scheduled refresh, credentials management and persistent production storage out of scope until separately approved.

### Phase 0.2C — Broader market coverage

Separately specify and implement:
- effective-dated security master and corporate-action history;
- exchange calendars and historical constituent/weight datasets;
- MRD macro/FX/rates/commodity adapters;
- full Technical Breadth and Ex-Vingroup analytical reference only after the required historical inputs and reproducible methodology exist.

## 8. Acceptance criteria

The phase is ready for implementation review only when:

1. Raw captures are immutable and traceable to source and retrieval time.
2. Normalization is deterministic and never silently infers missing units, timezone, identity or price basis.
3. Conflicts are preserved and block or qualify dependent calculations according to declared criticality.
4. Matched/negotiated volume and RAW/ADJUSTED prices remain separate.
5. Identity, calendar and universe mappings are effective-dated.
6. SI/MRD/CIE output builders validate against the existing JSON schemas.
7. Run metadata and input lineage are sufficient to reproduce a calculation.
8. Status propagation cannot promote a blocked/unknown critical dependency to PASS.
9. Automated tests cover both positive and negative paths, including provider failure simulation without network calls.
10. No live provider, broker credentials, private user data or automated trading is introduced by Phase 0.2A.

## 9. Decisions requiring explicit user acceptance before live adapters

The following are intentionally unresolved and must not be guessed:

- Which Vietstock access method is permitted and technically available (documented API, licensed feed, export/file, or manual/user-provided data).
- Whether any broker connector is to be considered, and its permitted read-only scope.
- Which source is authoritative per metric when Vietstock and official disclosures differ.
- Data retention and refresh frequency, subject to provider terms and actual use case.
- Whether historical raw provider payloads may be stored or only referenced.

## 10. Non-goals

This proposal does not define predictive thresholds, macro regime scores, trading signals, probability calibration, portfolio sizing, order execution, or a guarantee of production-grade market coverage. Those remain separately specified and validated.
