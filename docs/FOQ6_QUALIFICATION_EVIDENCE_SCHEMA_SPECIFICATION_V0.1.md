# FOQ-6 Qualification Evidence Schema Specification v0.1

## 1. Status and scope

**Status:** documentation-only specification; proposed schema contract.

This specification defines the machine-readable evidence records required by the Qualification Harness Design and Update Lifecycle Qualification Plan. It does not add executable JSON Schema files, a validator, a runner, an updater, an installer, or production behavior. It does not authorize destructive testing, testing on the owner's daily-use computer, deletion of user data, workflow changes, production-lock changes, or a qualification PASS.

The schemas described here are normative design requirements for a future separately reviewed implementation. Until executable schemas and validators are implemented and independently tested, this document itself is not machine-enforced evidence.

Related documents:
- `FOQ6_UPDATE_LIFECYCLE_QUALIFICATION_PLAN_V0.1.md`
- `FOQ6_UPDATE_QUALIFICATION_HARNESS_DESIGN_V0.1.md`
- `FOQ6_UPDATE_ROLLBACK_LIFECYCLE_CONTRACT_V0.1.md`
- `FOQ6_INSTALL_UPGRADE_UNINSTALL_DATA_SAFETY_CONTRACT_V0.1.md`

## 2. Schema governance

### 2.1 Format and dialect

- Serialization: UTF-8 JSON.
- Schema dialect: JSON Schema Draft 2020-12.
- Every schema declares `$schema`, a stable `$id`, `title`, and `type`.
- Unknown properties are rejected by default using `additionalProperties: false` or an equivalent closed-object policy.
- Schema versions use `major.minor.patch`; this document defines the initial conceptual contract as `0.1.0`.
- A record declares its own `schema_version`; the harness must not infer a schema version from a filename.
- Incompatible field meaning, required-field removal, or changed canonicalization requires a major version. Additive optional fields require a minor version. Clarifications that do not alter validation or meaning require a patch version.

### 2.2 Stable identifiers and enumerations

- Run IDs, fixture IDs, event IDs, artifact IDs, and test IDs are opaque identifiers; consumers must not parse meaning from their internal characters.
- Test IDs must map to stable IDs in the qualification plan. Renaming a test ID requires an explicit migration map.
- Enum values are case-sensitive ASCII strings.
- Timestamps use RFC 3339 UTC form with `Z`; local timestamps may be recorded only as supplemental environment metadata.
- Durations and sequence numbers are non-negative integers with documented units.
- Paths in evidence are fixture-relative logical paths wherever possible. Absolute host paths are prohibited unless required for diagnosis, and then must be redacted or replaced by a stable environment-local alias.

## 3. Common validation rules

All records must satisfy these cross-record rules:

1. `schema_version` is present and supported.
2. `run_id` is identical across all records belonging to a run.
3. `test_id` is present for test-scoped records and resolves to the immutable test-plan snapshot.
4. The source commit, harness version, plan digest, subject digest, tier, and profile are consistent across the run manifest and final result.
5. All referenced artifact IDs resolve to exactly one artifact record in the same run.
6. Event sequence numbers are strictly increasing and unique within the run.
7. A timestamp alone is not an ordering primitive; sequence numbers provide event order.
8. Hashes identify exact bytes and declare the algorithm and encoding.
9. Missing evidence is not equivalent to an empty successful result.
10. A record that fails validation cannot be used to establish PASS.

## 4. Record A — Run Manifest

The run manifest is created before fixture creation. It is immutable after the first test action except for a separately appended lifecycle event; do not rewrite it to reflect later results.

Required fields:

| Field | Type | Requirement |
|---|---|---|
| `record_type` | string | Constant `run_manifest` |
| `schema_version` | string | Schema version |
| `run_id` | string | Unique, create-new identity |
| `created_at_utc` | string | RFC 3339 UTC |
| `repository` | object | Repository full name and immutable source commit |
| `harness` | object | Harness version and source digest |
| `plan` | object | Plan version, path, and content digest |
| `subject` | object | Product/build identity and package digest, or explicit `not_applicable` for schema-only T0 tests |
| `execution` | object | Tier, profile, event type, runner identity |
| `fixture_ids` | array | Empty before allocation or exact declared fixture IDs |
| `evidence_policy` | object | Append-only, retention, redaction and durability policy IDs |

The repository commit and plan digest must be immutable references. Branch names are informative only and never substitute for a commit SHA. Subject identity must not be represented by a mutable download URL alone.

The manifest must not contain credentials, private keys, access tokens, personal file paths, real user data, or raw TPM secrets.

## 5. Record B — Test Case

A test-case record is an immutable snapshot of the case definition used by a run. It must include:

- `record_type = test_case`;
- `schema_version`, `run_id`, `test_id`, and `case_version`;
- source qualification-plan digest and mapped plan section;
- permitted tier(s), profile(s), and environment constraints;
- fixture specification with generated fixture IDs and synthetic-data declaration;
- explicit preconditions;
- ordered steps with stable step IDs and bounded timeouts;
- explicit fault declarations, including an empty array when none are required;
- machine-checkable assertions and expected state transitions;
- expected result and enumerated BLOCKED conditions;
- cleanup policy, defaulting to `preserve`.

- `test_requirement`, a required test-level classification with exactly one of the case-sensitive values `required` or `optional`.

### 5.1 Test-level requiredness

Every Test Case MUST explicitly declare `test_requirement`. The field has no implicit default and MUST NOT be inferred from test names, assertion-level requiredness, execution outcome, or missing data.

- `required`: the test is included in the Final Result's required-test count and participates in required-test suite aggregation. A required test classified `FAIL` makes the suite `FAIL`; a required test classified `BLOCKED` or `NOT RUN` prevents suite `PASS` and makes it `BLOCKED`; only a required test classified `PASS` satisfies that test's required-result condition.
- `optional`: the test is included in the optional-test count and reported separately. Its outcome MUST NOT conceal or override a required-test failure or missing required evidence, and optional outcomes do not change the required-test aggregation.

The `test_requirement` field classifies the Test Case as a whole. It is distinct from the required/optional designation of individual assertions within an Assertion Result. Final Result required/optional test counts MUST be recomputed from the Test Case records and MUST match the declared counts; a mismatch invalidates the claimed result. No default, coercion, or retroactive interpretation of historical v0.1 records is permitted.

A destructive action must never be expressed as an arbitrary shell string or wildcard path. Future implementations must use typed, allow-listed operations whose target is a previously verified fixture object. The schema cannot make an unsafe operation safe by itself; execution policy and ownership checks remain mandatory.

## 6. Record C — Event

Events are newline-delimited JSON records in append-only order. Each event contains:

- `record_type = event`;
- `schema_version`, `run_id`, `event_id`;
- strictly increasing `sequence`;
- `occurred_at_utc`;
- `component`, `event_type`, and severity;
- optional `test_id`, `step_id`, and `fault_id`;
- structured `details` restricted to the declared event-type schema;
- optional `artifact_refs`.

Event types should include at minimum:
- `run_created`, `environment_verified`, `fixture_created`;
- `precondition_passed`, `precondition_failed`;
- `step_started`, `step_completed`, `step_failed`;
- `fault_declared`, `fault_activated`, `fault_activation_unproven`;
- `sentinel_captured`, `sentinel_compared`;
- `evidence_flush_completed`, `evidence_validation_failed`;
- `cleanup_authorized`, `cleanup_refused`, `fixture_preserved`;
- `test_classified`, `run_finalized`.

Events must not contain arbitrary unbounded output. Large logs belong in artifacts and are referenced by digest. Secrets and sensitive values must be redacted before event serialization; a later redaction pass is not sufficient.

## 7. Record D — Sentinel Manifest

The sentinel manifest records the exact synthetic fixture state before and after a test. It contains:

- `record_type = sentinel_manifest`;
- `schema_version`, `run_id`, `test_id`, `fixture_id`;
- capture phase: `before` or `after`;
- capture timestamp and sequence;
- verified volume and fixture-root identity tokens;
- enumerated objects with stable object IDs, fixture-relative paths, object type, logical role, expected owner class, content length and digest;
- metadata required by the specific assertion;
- mutation policy: `immutable`, `declared_mutable`, or `observe_only`;
- capture completeness and any unsupported metadata fields.

The manifest must not encode an unbounded directory glob as the inventory. It must record the enumerated objects and the identity evidence used to establish that the objects belong to the disposable fixture.

For SQLite, the sentinel record must distinguish:
- quiescent database logical verification;
- schema/version and deterministic row/content checks;
- WAL and rollback-journal presence and inventory;
- raw byte hashes, where meaningful, as supplemental evidence only.

A live database raw file hash is not a substitute for logical integrity checks. If the process cannot be quiesced safely, the test records the limitation and cannot claim a clean baseline.

## 8. Record E — Assertions

An assertion record contains:

- `record_type = assertion_result`;
- `schema_version`, `run_id`, `test_id`, and unique `assertion_id`;
- assertion definition reference and version;
- observed value, expected value, and comparison operator from a closed allow-list;
- status: `passed`, `failed`, or `inconclusive`;
- evidence references and explanation;
- whether the assertion is required for the test result.

Assertions must be independently evaluable from retained evidence. Free-text explanation is supplementary and cannot override a failed machine assertion. Inconclusive required assertions prevent PASS and normally classify the test as BLOCKED unless an observed invariant violation establishes FAIL.

## 9. Record F — Final Result

The final result is emitted once, after event closure and evidence validation. It includes:

- `record_type = result`;
- `schema_version`, `run_id`, `finalized_at_utc`;
- immutable repository, harness, plan, and subject identities;
- tier and profile;
- required and optional test counts;
- test-level results and assertion summaries;
- sentinel comparison summary;
- fault activation proof summary;
- evidence validation result and checksum-manifest reference;
- cleanup disposition;
- overall classification: `PASS`, `FAIL`, `BLOCKED`, or `NOT RUN`;
- machine-readable reason codes and concise explanation.

The result is not valid until all referenced evidence exists and validates. A result file that claims PASS while any required evidence reference is absent, mismatched, or invalid must itself be classified as invalid and the run cannot PASS.

### 9.1 Result aggregation

For required tests:
- any `FAIL` makes the suite `FAIL`;
- otherwise any `BLOCKED` or required `NOT RUN` makes the suite `BLOCKED`;
- only all required tests `PASS`, with valid complete evidence, makes the suite `PASS`.

Optional tests are reported separately and cannot mask required failures. A suite with zero required tests is invalid unless the plan explicitly defines a schema-only validation run.

## 10. Cross-record integrity and digest rules

### 10.1 Digest envelope

Every digest is an object with:
- `algorithm`: allow-listed algorithm identifier, initially `sha256`;
- `encoding`: `hex_lower`;
- `value`: exactly 64 lowercase hexadecimal characters for SHA-256;
- `scope`: declared byte scope, such as `raw_file_bytes`, `canonical_json_bytes`, or `package_bytes`.

### 10.2 Canonical JSON

Before hashing JSON records, a future implementation must use one pinned canonicalization algorithm and version. The selected algorithm and implementation version must be recorded in the harness manifest. Key order, whitespace, Unicode normalization, numeric representation, and escaping must be deterministic. Hashing arbitrary pretty-printed JSON is prohibited.

This specification does not select or implement a canonicalization library. The choice must be reviewed and frozen before executable evidence schemas are adopted.

### 10.3 Evidence checksum manifest

The checksum manifest lists every finalized evidence artifact by relative path, byte length, digest algorithm, and digest. Paths must be unique, normalized, relative, and contain no parent traversal. The checksum manifest must not include itself in its own digest list. A detached digest may be produced by the CI artifact service.

A checksum proves byte identity, not authenticity, completeness, origin, or durable storage. Those properties require separate provenance, validation, and environment evidence.

## 11. Cross-record consistency checks

The future validator must reject a run when:
- run IDs differ across records;
- repository or subject identity differs from the run manifest;
- event sequences are duplicated, missing within a declared contiguous sequence, or reordered;
- a test ID is absent from the plan snapshot;
- fixture IDs or object IDs are duplicated unexpectedly;
- an artifact reference is missing or points outside the run evidence root;
- a path contains absolute traversal, parent traversal, or an unapproved reparse traversal;
- a required assertion is absent or inconclusive while the result claims PASS;
- a required fault is declared but activation is unproven;
- sentinel changes violate immutable or observe-only policy;
- the final result predates required evidence closure;
- a PASS omits the evidence checksum manifest or environment identity.

Validation failures must include stable reason codes and the exact record/field location. Do not silently coerce malformed values or unknown enum values.

## 12. Redaction and privacy

Evidence is restricted to synthetic test content and minimum diagnostic metadata. The future serializer must:
- redact tokens, passwords, private keys, authorization headers, cookies, and secret environment variables at source;
- avoid collecting unrelated process command lines or user profile contents;
- replace personal absolute paths with fixture-relative paths or stable aliases;
- prevent logs from capturing real portfolio data, broker exports, or personal documents;
- record that redaction policy/version was applied.

If a secret is detected in an artifact, evidence publication stops. The artifact must be quarantined under a separately reviewed procedure; the harness must not silently rewrite evidence and then claim the original run is intact.

## 13. Version compatibility and migration

- A run pins exact schema versions for every record type.
- A validator must not silently upgrade or reinterpret older evidence.
- Migration creates new derived records with explicit source references; original evidence remains immutable.
- Unsupported major versions produce BLOCKED.
- Minor-version compatibility must be explicitly declared by the validator; unknown fields are not accepted merely because the version appears newer.
- Schema migration tests must include malformed, truncated, duplicated, reordered, and cross-version records.

## 14. Minimum schema-validation test vectors

Before using these schemas in T0, the validator must have positive and negative test vectors covering:

1. valid minimal run manifest;
2. missing required field;
3. unknown field;
4. unsupported schema version;
5. malformed UTC timestamp;
6. malformed digest and wrong digest length;
7. duplicate run, fixture, event, object, or assertion ID;
8. event sequence duplicate, gap, or reordering;
9. artifact reference absent or outside the evidence root;
10. absolute path, parent traversal, and path normalization collision;
11. PASS with missing required assertion;
12. PASS with unproven required fault activation;
13. PASS with changed immutable sentinel;
14. SQLite raw-hash-only claim without logical checks;
15. Profile H result with an undeclared Profile L downgrade;
16. secret-like value in a protected field;
17. truncated JSON and partial final event line;
18. zero required tests without an explicitly declared schema-only run.

Negative test vectors must be expected to reject the record or downgrade the result to BLOCKED/FAIL as appropriate. The validator's own test suite is not qualification of the updater or filesystem crash behavior.

## 15. Implementation gates (not authorized by this document)

The recommended next steps, each requiring review:
1. Decide and pin canonical JSON algorithm/library and version.
2. Translate this specification into separate executable JSON Schema documents for each record type.
3. Define stable reason-code registry and event-type detail schemas.
4. Build positive/negative schema test vectors.
5. Implement a read-only T0 validator and aggregation tool using synthetic fixtures only.
6. Independently review schema closure, digest coverage, privacy controls, and result aggregation.
7. Only then consider enabling fixture creation or higher-tier harness components through separate authorization.

No updater, installer, cleanup, fault-injection, VM-control, TPM, or production operation is authorized by this sequence.

## 16. Acceptance checklist

- [ ] Six record contracts are defined: run manifest, test case, event, sentinel manifest, assertion result, final result.
- [ ] JSON Schema Draft 2020-12 and versioning policy are declared.
- [ ] Required fields, enums, identity relationships, and timestamp rules are defined.
- [ ] Digest scope and canonicalization requirements are explicit.
- [ ] Append-only event ordering and artifact references are specified.
- [ ] Sentinel rules cover unrelated-host state and SQLite logical integrity.
- [ ] PASS aggregation cannot ignore missing or inconclusive required evidence.
- [ ] Privacy and redaction requirements are explicit.
- [ ] Schema validation test vectors include negative and adversarial cases.
- [ ] Implementation remains separately gated and unauthorized.

**Current qualification status remains FAIL / BLOCKED.** This document is a design specification only; it is not executable schema validation and does not establish any runtime, updater, filesystem, or production qualification result.
