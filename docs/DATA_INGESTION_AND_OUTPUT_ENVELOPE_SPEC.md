# FOQ-6 Data Ingestion, Normalization and Output Envelope Specification

**Version:** 0.1-proposal  
**Status:** Accepted — Phase 0.2A implementation authorized  
**Target implementation:** Phase 0.2  
**Branch:** `feat/data-ingestion-envelope-spec-v0.1`

## 1. Purpose and scope

Define the boundary between external/user data sources, immutable raw capture, canonical normalized observations, data-quality decisions, and the SI/MRD/CIE output contracts.

This proposal is a design/contract change only. It does not add live provider access, credentials, scheduled jobs, scraping, or production data storage. Implementation is authorized only within the accepted phase scope. Live source adapters remain separately gated by the explicit decisions in section 9.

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


## 11. Contract clarifications and normative references (proposal amendment)

### 11.1 Data Dictionary and market-observation schema authority

The machine-readable `schemas/market_observation.schema.json` is the structural validation authority; `docs/DATA_DICTIONARY.md` is the semantic definition authority. They must agree on requiredness. In this contract version, `market` is required for every observation. `observed_at` is optional and nullable because some event/fundamental observations have no single event-time instant; when absent, the record must provide the applicable `trading_date`, `published_at`, or effective interval and a quality flag explaining the time basis. Market-observation records still require `retrieved_at`. Security observations retain conditional identity requirements (instrument_id/ticker/exchange) as semantic validation rules because macro observations are not security-specific.

### 11.2 Immutable raw-capture contract

Every retrieval event receives a new immutable `raw_capture_id` (UUID string). The raw-capture record is validated against `schemas/raw_capture.schema.json` and includes source identity, retrieval timestamp (RFC3339 with offset), retrieval method, adapter/version, media type, payload encoding, SHA-256 digest and a durable payload reference. SHA-256 is calculated over the exact stored payload bytes before parsing or newline/character normalization and encoded as 64 lowercase hexadecimal characters. If retention terms prohibit payload storage, `payload_storage_status=REFERENCE_ONLY` and a durable permitted reference plus the reason are mandatory; the digest is still calculated from the retrieved bytes where legally permitted. If neither bytes nor a permitted digest/reference can be retained, the capture is marked `UNAVAILABLE` and cannot support a decision-grade normalized observation.

Repeated retrievals always create distinct capture IDs, even if their payload digests match. Corrections never mutate a capture. Canonical observation `lineage` must include the namespaced identifier `raw_capture:<raw_capture_id>` and, when relevant, `source_event:<source_event_id>`. The observation's existing `lineage` array is the exact join path; consumers must not infer a capture from ticker, URL or timestamp.

### 11.3 Calculation-run and input-snapshot contracts

Each execution creates an immutable `run_id` and a separate `input_snapshot_id`. Run metadata is validated against `schemas/calculation_run.schema.json`; it is not embedded into SI/MRD/CIE output schemas in this proposal. The run manifest records module, output schema version, calculation/software version, offset-aware as-of/start/completion timestamps, canonical parameter object and its canonical JSON SHA-256, calendar/identity/universe versions (or explicit UNAVAILABLE state), exact input observation IDs, input snapshot ID, output reference/digest, run status, quality flags and structured errors.

The input snapshot is an immutable manifest of the exact observation IDs supplied to the run. An empty snapshot is valid and has its own ID; it is not a fabricated observation. For an output with no usable observations, `data_lineage` must contain the namespaced `input_snapshot:<input_snapshot_id>` reference to that empty or rejected-input snapshot. The run manifest links the output reference to `run_id`; this preserves the existing module output schema without pretending that run metadata is source data. Output `data_lineage` must never be empty and must never contain invented observation IDs.

### 11.4 Effective-dated reference-data minimum contract

Security identity, exchange calendar, index constituent/weight and sector-classification records must use the generic `schemas/reference_data_record.schema.json` contract. Each record requires `reference_record_id`, `reference_type`, `entity_key`, `valid_from`, `valid_to` (nullable for open-ended), `source_reference`, `source_type`, `retrieved_at`, `dataset_version` and `quality_status`. Valid-time intervals are half-open: [valid_from, valid_to). Records for the same reference type/entity key may not overlap. Gaps are not forward-filled unless the reference type's separately versioned policy explicitly permits it. Overlap, unexplained gap, unresolved identity, absent source lineage or missing dataset version makes the affected lookup UNKNOWN; a critical lookup needed by a calculation makes that calculation BLOCKED. Calendar sessions additionally require exchange, session date, open/close boundaries and session status. Constituent records additionally require index ID and effective weight; weights must reconcile to the declared universe policy before use.

Until populated and validated, the identity, calendar, universe and sector interfaces are stubs returning structured UNKNOWN/BLOCKED results. No current ticker list, current constituent set or inferred holiday schedule may be substituted for historical point-in-time reference data.

### 11.5 Output envelope, status and field-status behavior

The existing SI/MRD/CIE JSON Schemas remain authoritative for module outputs in this proposal version. `run_id`, `input_snapshot_id`, build metadata and execution timestamps belong in the separate calculation-run manifest. The module output retains its existing required envelope fields.

For BLOCKED/UNKNOWN outputs with no usable input rows, the builder must still emit the module's required payload shape using only schema-permitted nulls and explicit unavailable states. Every unavailable required payload field must have a matching `field_status` entry with status MISSING, INVALID, STALE or CONFLICTED and a non-empty reason; module-specific state/status fields must use their explicit DATA_BLOCKED/UNKNOWN/UNAVAILABLE enum where available. Do not use zero, empty string, placeholder ticker, invented source reference or synthetic observation ID as a substitute for missing evidence. For CIE, a ticker is supplied only when the requested instrument identity is known; otherwise the current schema's required ticker field makes a schema-valid generic UNKNOWN output impossible. Therefore CIE must return a run-level BLOCKED result with no module output document until a separately versioned CIE output schema permits nullable target identity. This limitation is explicit and must be resolved before generic no-target CIE output is implemented.

An empty input snapshot reference satisfies the output schema's non-empty `data_lineage` requirement without fabricating lineage. `field_status` describes each unavailable field; top-level status reflects the most restrictive critical dependency. UNKNOWN/BLOCKED may not be promoted to PASS by the report assembler.

### 11.6 Source precedence and adapter gate

No source precedence is implied by this amendment. Provider adapters remain disabled until the user approves metric-specific source precedence, allowed access method/terms, freshness windows, conflict reconciliation and retention rules. In particular, a Vietstock website preference is not permission to scrape or use an undocumented endpoint.

### 11.7 Contract files introduced by this amendment

- `schemas/raw_capture.schema.json`
- `schemas/calculation_run.schema.json`
- `schemas/reference_data_record.schema.json`

These are specification artifacts only. Their presence does not create runtime ingestion, persistence, network access or scheduled jobs.
