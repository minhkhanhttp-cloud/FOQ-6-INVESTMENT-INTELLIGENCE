# HPR-02 XW-01–XW-07 Remediation Design v0.1

**Status:** proposal for review; documentation only.  
**Parent implementation:** PR #67, branch `test/hpr02-schema-implementation-v0.1-clean`.  
**Normative reference:** PR #64, `FOQ6_QUALIFICATION_EVIDENCE_SCHEMA_SPECIFICATION_V0.1.md`.  
**Design branch:** `docs/hpr02-xw-remediation-design-v0.1`.

## 1. Purpose and non-goals

This document proposes a bounded remediation design for crosswalk items XW-01 through XW-07. It is not an implementation, does not amend PR #64, and does not authorize filesystem fixtures, installer/updater/uninstaller execution, cleanup, fault injection, T1–T4 testing, or production behavior.

All proposed tests are synthetic and in-memory. The validators must remain pure/read-only. No user data, personal computer state, broker data, secrets, or real application database may be read or modified.

The existing PR #67 implementation remains a first executable translation, not a qualified evidence system. The current HPR-02 disposition remains **FAIL / BLOCKED**.

## 2. Compatibility and governance rules

1. PR #64 remains the normative source. This proposal must not silently change its requirements.
2. The top-level Test Case field `test_requirement` is an unresolved contract extension. This design neither accepts nor relies on it. Required/optional test-count reconciliation remains gated on an explicit owner decision and a corresponding normative contract revision.
3. Do not change schema version `0.1.0` incompatibly. If a proposed schema change changes accepted/rejected records or field meaning, stop and prepare a versioning decision rather than silently changing v0.1.
4. No schema or validator change is authorized by this design document alone. Implementation should occur in a separate reviewable branch after the design is accepted.
5. Unknown fields remain rejected by default. Any deliberately extensible field must have a closed, versioned sub-schema.

## 3. XW-01 — Resolve Test IDs against an immutable plan snapshot

### Current gap

The Test Case contains `plan_digest` and `plan_section`; the cross-record validator checks the digest against the Run Manifest but does not resolve `test_id` against the immutable qualification-plan test registry. A matching digest alone does not prove that a test ID exists in the plan.

### Proposed input contract

Extend the *validator call context*, not the evidence record, with an already-loaded immutable plan snapshot:

- `plan_snapshot.source_plan_digest`: exact digest envelope matching `run_manifest.plan.content_digest`;
- `plan_snapshot.plan_version`: exact version matching `run_manifest.plan.version`;
- `plan_snapshot.tests`: unique registry entries containing stable `test_id` and canonical `plan_section`;
- `plan_snapshot.snapshot_digest`: digest of the canonical snapshot bytes;
- `plan_snapshot.artifact_id`: exact artifact ID for the snapshot in the already-verified run artifact inventory.

The snapshot must be produced from an owner-reviewed mapping of the qualification plan. It must not be inferred from a mutable branch name, an unreviewed regex over arbitrary prose, or a Test Case's own claims. The exact snapshot bytes must be included in the run's checksum-manifest inventory; the caller must verify those bytes and the detached manifest before supplying the parsed snapshot to this in-memory validator. The validator must require `artifact_id` to resolve in the supplied verified artifact-ID set and must recompute/compare the canonical snapshot digest from the supplied in-memory snapshot representation. The source plan digest/version and snapshot digest therefore have separate, explicit roles. The evidence-acquisition layer that reads and verifies bytes remains out of scope here.

### Validator behavior

- Add a keyword-only `plan_snapshot` input to the pure in-memory cross-record validator.
- Reject duplicate registry IDs and malformed digest/version metadata.
- Require every Test Case `test_id` to resolve exactly once.
- Require its `plan_section` to match the registry entry.
- Require the snapshot's source plan digest and version to match the Run Manifest.
- A missing or unverifiable snapshot is **BLOCKED**, not PASS.
- A Test Case ID absent from a verified snapshot is **FAIL** as a contract violation.

### Required synthetic vectors

Valid exact mapping; unknown Test ID; duplicate registry ID; wrong plan digest; wrong plan version; mismatched plan section; missing snapshot; malformed snapshot digest; renamed ID without migration mapping. No filesystem reads are permitted.

## 4. XW-03 — Close Event details by event type

### Current gap

The Event schema uses one shared `details` object. It rejects unknown keys at that object level, but permits the union of known keys for every event type. A field valid for `fixture_created` can therefore appear on an unrelated event.

### Proposed schema structure

Define one closed details schema per event type and bind it to the event discriminator. Use explicit conditional branches (or an equivalent Draft 2020-12 discriminator-safe construction) so that each `event_type` admits exactly one corresponding details shape.

Illustrative mapping (final fields must be reconciled against actual event producers and PR #64):

| Event family | Permitted detail concepts |
|---|---|
| `run_created` | run/plan identity references |
| `environment_verified` | environment identity reference and verification result |
| `fixture_created` | fixture ID and synthetic fixture declaration |
| `precondition_passed` / `precondition_failed` | precondition ID and reason code |
| `step_started` / `step_completed` / `step_failed` | step ID, bounded status, reason code |
| `fault_declared` / `fault_activated` / `fault_activation_unproven` | fault ID and activation evidence reference/status |
| `sentinel_captured` / `sentinel_compared` | fixture ID, capture phase or comparison summary reference |
| `evidence_flush_completed` / `evidence_validation_failed` | artifact reference or stable validation reason |
| `cleanup_authorized` / `cleanup_refused` / `fixture_preserved` | fixture ID and explicit disposition/reason |
| `test_classified` | test ID and classification |
| `run_finalized` | final-result reference and final classification |

Do not carry a generic free-text `message` or arbitrary `count` into every event merely for convenience. If a message is retained, cap its length and allow it only on event types where it is needed. Large diagnostic output belongs in separately referenced artifacts.

### Required synthetic vectors

For every event type: one valid minimal details object; one missing required detail; one foreign detail key copied from another event type; one unknown key; wrong event discriminator/details pairing. Also test malformed details and all supported optional fields. Unknown event types must reject.

## 5. XW-04 — Version and close Sentinel metadata

### Current gap

Sentinel object `metadata` is an unconstrained object. This permits undeclared metadata keys despite the surrounding object being closed.

### Proposed metadata model

Use a discriminated, versioned metadata schema selected by `object_type` (and, only if necessary, `logical_role`). No free-form map is permitted.

- Ordinary file/directory objects: omit `metadata` unless a named assertion requires a small, closed metadata profile.
- SQLite database objects: require a `sqlite_logical_v1` metadata profile when the associated assertion claims logical database integrity.
- SQLite WAL and rollback-journal objects: use separate closed profiles that identify their relationship to the database object and record their own inventory/digest information.
- Any unsupported metadata must be listed explicitly in `unsupported_metadata_fields`; its presence prevents a claim that the relevant assertion is complete and must result in BLOCKED where required evidence depends on it.

A metadata profile must include an explicit profile/schema identifier and version. A generic object with arbitrary keys is not an accepted profile.

### Required synthetic vectors

Known valid profile; unknown metadata key; missing profile version; profile/object-type mismatch; unsupported metadata declaration; duplicate profile identifiers; metadata silently omitted where the assertion requires it. No real database is opened.

## 6. XW-05 — Make Step parameters operation-specific

### Current gap

The `operation` enum is already allow-listed to six non-shell operations, which is a useful safety boundary. However, `parameters` is an unconstrained object. The schema therefore does not constrain the argument shape or prevent an unsafe payload from being placed inside it.

### Proposed parameter schemas

Keep the existing operation allow-list and define a closed parameter schema for each operation. Initial design candidates:

| Operation | Parameter shape (illustrative) |
|---|---|
| `validate_schema` | schema reference, record reference |
| `validate_record` | schema reference, record reference |
| `compare_digest` | left/right evidence references, declared digest scope |
| `verify_inventory` | checksum-manifest reference, already-verified inventory reference |
| `aggregate_result` | bounded list of test-result references |
| `assert_value` | assertion ID, observed-value reference, expected value, allow-listed comparison operator |

References must resolve to declared in-memory evidence objects. The parameter schemas must not accept shell commands, arbitrary executable strings, wildcard paths, absolute host paths, environment-variable expansion, or arbitrary filesystem destinations. Where a logical path is unavoidable, it must be fixture-relative, normalized, and separately validated; no operation in this T0 validator design may open that path.

### Required synthetic vectors

Each operation has one valid minimal parameter set and tests for missing fields, unknown fields, wrong parameter type, cross-operation parameter injection, shell-like strings, wildcard paths, absolute paths, parent traversal, and unresolved references.

## 7. XW-06 — Require subject identity when status is identified

### Current gap

Run Manifest and Final Result require only `subject.status`. The current conditional handles `not_applicable` as T0/SCHEMA_ONLY but does not require product, build and package digest when status is `identified`.

### Proposed conditional rule

Apply the same conditional in both Run Manifest and Final Result:

- If `subject.status = identified`, require non-empty `product`, non-empty `build`, and a valid SHA-256 digest envelope with `scope = package_bytes`.
- If `subject.status = not_applicable`, retain the existing T0 + SCHEMA_ONLY restriction and reject product/build/package digest fields unless the normative contract explicitly permits them.
- Cross-record validation must require the complete subject object to match exactly between Run Manifest and Final Result.
- No mutable download URL may substitute for immutable package identity.

This condition does not authorize downloading, opening, executing, or installing a package.

### Required synthetic vectors

Identified with all fields; identified missing each field in turn; malformed digest; digest with wrong scope; not_applicable in T1/T2/T3; not_applicable with package identity fields; manifest/result subject mismatch.

## 8. XW-07 — Add typed SQLite logical-verification evidence

### Current gap

SQLite object types are enumerated, but the metadata model does not require logical integrity evidence. Raw file hashes alone cannot establish database integrity, especially when WAL or rollback-journal state exists.

### Proposed logical verification profile

For a quiescent synthetic SQLite database, define a closed profile that records, at minimum:

- profile identifier and version;
- explicit quiescence status and method (or a fail-closed unavailable status);
- SQLite engine/version identity;
- integrity-check result and bounded returned status;
- schema/version identity and deterministic schema inventory digest;
- deterministic logical-content verification method and digest;
- bounded table inventory and row-count summary, with deterministic ordering;
- references to separately inventoried WAL and rollback-journal objects, including explicit absence/presence state.

Raw database/WAL/journal byte hashes remain supplemental identity evidence. They do not replace logical verification. If the database cannot be safely quiesced or the logical checks cannot be completed, the assertion is inconclusive/BLOCKED; do not infer integrity from a raw hash.

This profile is a data contract only. No SQLite file is opened or modified by the proposed T0 validators.

### Required synthetic vectors

Complete logical profile; raw-hash-only claim; failed integrity result; unavailable quiescence; missing schema inventory; inconsistent WAL reference; unlisted journal; duplicate table names; negative/unbounded counts; wrong profile version; unknown metadata key.

## 9. Implementation sequence and acceptance gates

Implementation must be isolated from PR #64 and should be performed in a dedicated remediation branch after this design is reviewed.

1. Freeze the plan-snapshot representation and owner-reviewed test-ID registry source.
2. Implement XW-01 in the pure in-memory validator; add synthetic vectors.
3. Implement XW-03 event-type details schemas and discriminator tests.
4. Implement XW-04 and XW-07 closed, versioned Sentinel metadata profiles.
5. Implement XW-05 operation-specific parameter schemas.
6. Implement XW-06 identical subject conditionals in both record schemas and cross-record tests.
7. Run existing HPR schema/parser/checksum/cross-record tests plus all new synthetic tests with bytecode disabled.
8. Verify the working tree is unchanged by test execution and that no filesystem/network/process APIs were introduced into the validators.
9. Independently review all diffs and test vectors before proposing any schema adoption.

### Acceptance criteria

- Every required negative vector rejects or yields the specified BLOCKED classification.
- No invalid or incomplete synthetic bundle can reach PASS.
- All existing valid v0.1 fixtures either remain valid or trigger an explicit version/contract decision; never silently rewrite them.
- The normative PR #64 file remains unchanged.
- The `test_requirement` extension remains unresolved until explicitly approved.
- No T1+ test, real fixture, personal data access, cleanup, updater, installer, uninstaller, or fault injection occurs.

## 10. Deferred items

XW-08 through XW-12 (PASS aggregation completeness, event lifecycle state machine, explicit schema-only plan authorization, and exact record/field diagnostics) remain separate follow-up work. This document does not claim to resolve them.

## 11. Current disposition

- PR #64: normative Draft; untouched by this proposal.
- PR #67: implementation Draft; no code or schema changes are made by this proposal.
- HPR-02: **FAIL / BLOCKED**.
- T1 and production-path qualification: not authorized.

**Safety invariant:** evidence validation work must never create, mutate, delete, or overwrite user data. All proposed test inputs are synthetic in-memory objects only.
