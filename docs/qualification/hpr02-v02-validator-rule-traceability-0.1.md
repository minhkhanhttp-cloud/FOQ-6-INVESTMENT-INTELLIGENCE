# HPR-02 v0.2 Validator Rule Traceability Matrix v0.1

- Status: **DESIGN / REVIEW ONLY — NOT NORMATIVE**
- Related PR: #77 (documentation-only)
- Baseline validator: `tools/hpr02_cross_record_validator.py`
- Baseline ref inspected: `test/hpr02-schema-implementation-v0.1-clean`
- Baseline version: `hpr02-cross-record-validator 0.1.0`
- Owner decisions ODR-01..ODR-09: **OPEN**
- HPR-02 disposition: **FAIL / BLOCKED**
- Execution: no tests, qualification runs, migrations, fixture operations, or cleanup actions were performed for this document.

## 1. Purpose and interpretation

This matrix connects each open owner decision (ODR) to (a) the v0.1 schema/invariant surface, (b) behavior actually present in the v0.1 cross-record validator, (c) a proposed v0.2 validator gate, and (d) candidate evidence/test coverage.

It is not a claim that the proposed gates exist. Existing diagnostic codes below are copied from the inspected v0.1 implementation. Proposed rule IDs prefixed `V2-` are design identifiers only, not implemented diagnostic codes. HLV/MIG/CLAV references are candidate catalogue families from the HPR-02 review context; this document does not assert that their cases have been executed or that every case ID has been independently revalidated against the current catalogue.

## 2. Classification contract for this matrix

| Classification | Meaning for proposed v0.2 gates |
|---|---|
| FAIL | A proven invariant violation, contradictory record, unauthorized mutation, or invalid terminal claim exists. |
| BLOCKED | Required proof, observation, decision, inventory, or prerequisite is absent/incomplete/ambiguous; absence is not interpreted as proof of safety. |
| NOT RUN | A required test/qualification action has not been executed. This is not PASS and must remain visible in the result. |
| PASS | Every applicable required gate is satisfied with complete, bound, independently checkable evidence. |

A final PASS must not be inferred merely because the validator found no known failure. The validator must establish completeness of the obligation and observation domains before allowing PASS.

## 3. Existing v0.1 validator rule inventory (verified source)

The following diagnostic codes are present in `tools/hpr02_cross_record_validator.py` at the inspected baseline. “FAIL” and “BLOCKED” refer to the validator's current `fail()` and `block()` sets respectively.

| Rule family | Existing diagnostics / behavior | Current outcome |
|---|---|---|
| Bundle shape and run identity | `MALFORMED_BUNDLE`, `RUN_ID_INVALID`, `RUN_ID_MISMATCH` | BLOCKED for malformed; FAIL for identity defects |
| Test identity and plan binding | `TEST_ID_INVALID`, `TEST_ID_DUPLICATE`, `TEST_ID_UNRESOLVED`, `EVENT_TEST_ID_UNRESOLVED`, `TEST_PLAN_DIGEST_MISMATCH`, `TEST_TIER_NOT_PERMITTED`, `TEST_PROFILE_NOT_PERMITTED` | FAIL |
| Run-level identity | `REPOSITORY_IDENTITY_MISMATCH`, `HARNESS_IDENTITY_MISMATCH`, `PLAN_IDENTITY_MISMATCH`, `SUBJECT_IDENTITY_MISMATCH`, `EXECUTION_PROFILE_MISMATCH` | FAIL |
| Fixture declaration | `FIXTURE_ID_DUPLICATE`, `FIXTURE_ID_SET_MISMATCH` | FAIL |
| Event identity/order | `EVENT_ID_DUPLICATE`, `EVENT_SEQUENCE_INVALID`, `EVENT_SEQUENCE_DUPLICATE`, `EVENT_SEQUENCE_REORDERED`, `EVENT_SEQUENCE_GAP`; missing opening/final event blocks | FAIL or BLOCKED |
| Artifact references/paths | `ARTIFACT_ID_DUPLICATE`, `ARTIFACT_PATH_DUPLICATE`, `ARTIFACT_PATH_UNSAFE`, `ARTIFACT_REFERENCE_MISSING`, `ASSERTION_EVIDENCE_REFERENCE_MISSING`, `CHECKSUM_MANIFEST_PATH_UNSAFE`, `CHECKSUM_MANIFEST_MISSING` | FAIL or BLOCKED |
| Sentinel identity/completeness | `SENTINEL_FIXTURE_UNDECLARED`, `SENTINEL_PHASE_INVALID`, `SENTINEL_CAPTURE_DUPLICATE`, `SENTINEL_CAPTURE_INCOMPLETE`, `SENTINEL_PATH_UNSAFE`, `SENTINEL_PATH_NOT_NORMALIZED`, `SENTINEL_PATH_NORMALIZATION_COLLISION`, `SENTINEL_OBJECT_ID_DUPLICATE`, `SENTINEL_PATH_DUPLICATE`, `SENTINEL_BEFORE_AFTER_PAIR_MISSING`, `SENTINEL_ROOT_IDENTITY_MISMATCH`, `SENTINEL_CAPTURE_SEQUENCE_INVALID`, `SENTINEL_OBJECT_SET_CHANGED`, `IMMUTABLE_SENTINEL_CHANGED`, `SENTINEL_VIOLATION_COUNT_MISMATCH`, `SENTINEL_COMPLETENESS_CLAIM_MISMATCH` | FAIL or BLOCKED |
| Assertion closure | `ASSERTION_DEFINITION_DUPLICATE`, `ASSERTION_RESULT_DUPLICATE`, `ASSERTION_DEFINITION_UNRESOLVED`, `ASSERTION_REQUIRED_FLAG_MISMATCH`, `ASSERTION_OPERATOR_MISMATCH`, `ASSERTION_EXPECTED_VALUE_MISMATCH`, `REQUIRED_ASSERTION_FAILED`, `REQUIRED_ASSERTION_INCONCLUSIVE`, `REQUIRED_ASSERTION_MISSING`, `ASSERTION_SUMMARY_MISMATCH` | FAIL or BLOCKED |
| Test result closure | `TEST_REQUIREMENT_INVALID`, `REQUIRED_TEST_COUNT_MISMATCH`, `OPTIONAL_TEST_COUNT_MISMATCH`, `TEST_RESULT_DUPLICATE`, `TEST_RESULT_SET_MISMATCH`, `TEST_RESULT_CLASSIFICATION_INVALID`, `REQUIRED_TEST_FAILED`, `REQUIRED_TEST_NOT_PASS`, `REQUIRED_TEST_CLASSIFICATION_INVALID` | FAIL or BLOCKED |
| Fault activation | `REQUIRED_FAULT_ACTIVATION_MISSING`, `REQUIRED_FAULT_ACTIVATION_UNPROVEN`, `FAULT_REQUIRED_COUNT_MISMATCH`, `FAULT_PROVEN_COUNT_MISMATCH`, `FAULT_UNPROVEN_COUNT_MISMATCH` | BLOCKED or FAIL |
| Evidence and PASS downgrade | `EVIDENCE_VALIDATION_NOT_TRUE`, `PASS_CLAIM_WITH_INCOMPLETE_EVIDENCE` | BLOCKED; earlier failures remain FAIL |

The implementation returns `scope=in-memory-cross-record-integrity-only`, `side_effects=none`, and explicitly states that artifact authenticity/durable storage are not established, it does not read files/create fixtures, and its result is not an HPR-02 qualification result.

## 4. ODR-to-validator traceability

| ODR / decision question | v0.1 schema and invariant surface | Existing v0.1 validator coverage | Proposed v0.2 gate (not implemented) | Candidate test coverage / expected disposition |
|---|---|---|---|---|
| ODR-01 Preservation event vs proof | Event types include `cleanup_authorized`, `cleanup_refused`, `fixture_preserved`; sentinel before/after records and object digests | Sentinel pair, root identity, object-set and immutable-object checks exist. No verified binding from authorization event to exact operation, target, scope, actor, or resulting preservation proof. | **V2-CLN-01** Require a complete authorization-to-operation-to-observation-to-proof chain. **V2-CLN-02** Require proof to bind the same run, fixture, target set, operation ID and scope. An event alone is not proof. | HLV cleanup/preservation cases; missing link => BLOCKED; contradictory/unauthorized mutation => FAIL. |
| ODR-02 Durability tiers | Checksum manifest records SHA-256, byte length and artifact paths; event includes `evidence_flush_completed` | Cross-record validator only checks supplied artifact IDs/paths and checksum-manifest reference. Separate checksum validator is called by tests. Cross-record code explicitly disclaims durable storage. | **V2-DUR-01** Enforce selected durability tier's required write/flush/read-back/crash-survival evidence. **V2-DUR-02** Bind each durability proof to artifact identity, storage boundary and tier. Digest equality alone cannot satisfy durability. | HLV evidence persistence / crash matrix; missing tier proof => BLOCKED; proven durability contradiction => FAIL. |
| ODR-03 Action vocabulary, discovery and observation completeness | Event stream has event type, sequence, test ID, details and artifact refs | Sequence/order and some references are checked. No general action vocabulary registry, observer coverage declaration, or completeness proof for actions that may have occurred without an event. | **V2-OBS-01** Validate approved action vocabulary and version. **V2-OBS-02** Require declared observation channels and coverage interval for each in-scope action class. **V2-OBS-03** Treat unobserved/unknown action as BLOCKED, never as “no action”. | HLV adversarial observation cases; missing observer coverage => BLOCKED; prohibited action observed => FAIL. |
| ODR-04 Canonical JSON / library | Run/final records and digest fields; canonicalization is pinned in existing manifest/contract artifacts, but owner decision remains open | Cross-record validator compares plan digest values; it does not canonicalize arbitrary decision payloads or independently establish the approved canonicalization library/version. | **V2-CAN-01** Once ODR-04 is approved, validate exact canonicalization profile, library/version and test vectors. **V2-CAN-02** Reject unapproved profile drift. Do not silently treat the current draft pin as owner approval. | Canonicalization vectors and cross-implementation cases; profile mismatch => FAIL; unresolved approval/profile => BLOCKED. |
| ODR-05 Scope serialization / digest | Digest object has algorithm, encoding, value and scope; artifact refs identify records | Existing validator does not calculate/verify a decision-scope digest or enforce canonical scope serialization. | **V2-SCP-01** Require deterministic scope serialization under approved ODR-04 profile. **V2-SCP-02** Bind digest to exact included/excluded object inventory and version. **V2-SCP-03** Reject omitted/extra/ambiguous scope members. | HLV scope-boundary and mutation cases; absent scope inventory => BLOCKED; digest/inventory mismatch => FAIL. |
| ODR-06 Zero obligations / zero required tests | Test Case has `test_requirement=required|optional`; Final Result has required/optional counts; schema forces T0/SCHEMA_ONLY when required count is zero | Validator blocks empty `test_cases` with `TEST_CASES_MISSING`, checks counts and result closure. It has no separate explicit, complete cleanup-obligation inventory and no rule proving that an empty obligation set is intentional and complete. | **V2-INV-01** Require explicit inventory-complete marker and inventory digest, including an explicit empty inventory when zero obligations are claimed. **V2-INV-02** Keep zero required tests distinct from zero cleanup obligations. Never PASS on absent inventory. | HLV zero-test/zero-obligation and MIG empty-inventory cases; missing inventory => BLOCKED; inconsistent declared-empty inventory => FAIL. |
| ODR-07 Post-finalization telemetry / terminality | Event stream contains `run_finalized`; event sequence is ordered; Final Result has terminal classification | Current validator only checks that at least one `run_finalized` event exists. It does not require exactly one finalization event, enforce no dispositive events after it, or distinguish permitted post-finalization telemetry. | **V2-TERM-01** Require exactly one terminal receipt. **V2-TERM-02** Reject dispositive events after terminal receipt. **V2-TERM-03** Permit only explicitly typed non-dispositive telemetry after finalization, separately bound and excluded from decision evidence. | HLV terminality and post-finalization injection cases; missing/duplicate terminal receipt => BLOCKED/FAIL as specified; post-terminal dispositive event => FAIL. |
| ODR-08 Decision supersession | v0.1 run/final identities and event stream; no dedicated decision lineage record in the inspected validator input contract | No decision identity, supersession edge, predecessor digest, authority, or conflict-resolution check is implemented. | **V2-DEC-01** Require immutable decision IDs and explicit predecessor/supersedes links. **V2-DEC-02** Validate authority, chronology and acyclic lineage. **V2-DEC-03** Never silently choose between conflicting active decisions. | MIG decision-lineage/conflict cases; unresolved conflict => BLOCKED; invalid/cyclic/unauthorized supersession => FAIL. |
| ODR-09 Mutable fixture expected-change semantics | Sentinel object has `mutation_policy` including immutable/declared_mutable/observe_only and digest/metadata; Test Case has fixture specification | Validator compares immutable/observe_only fields. For `declared_mutable`, the inspected comparison loop imposes no expected-value/allowed-delta check. | **V2-MUT-01** Require an explicit expected-state vector or bounded allowed-delta specification for every declared-mutable object. **V2-MUT-02** Compare actual post-state to that specification. **V2-MUT-03** Do not label an expected mutation as “preserved”. | CLAV mutable-fixture cases; missing expected state => BLOCKED; out-of-contract delta => FAIL; compliant declared delta => PASS only after other gates. |

## 5. Critical anti-false-PASS findings

The inspected v0.1 implementation has meaningful integrity checks, but the following are not established by its current logic and must remain v0.2 blockers until resolved:

1. **Cleanup lifecycle is not closed.** The inspected cross-record validator does not consume a cleanup authorization record as a first-class object or require a matching operation/result/proof chain. Presence of an event cannot prove the operation was authorized or that preservation succeeded.
2. **No event is not proof of no action.** The validator has no observer coverage/completeness record. An absent cleanup event cannot establish that no cleanup occurred.
3. **Durability is outside scope.** The validator's own limitations explicitly exclude durable storage. SHA-256 integrity and byte length do not establish flush completion, read-back after a crash, or power-loss survival.
4. **Empty inventory ambiguity remains.** Empty `test_cases` is blocked, but there is no distinct cleanup-obligation inventory with an explicit complete-empty assertion. Test count zero is not proof that cleanup obligations are zero.
5. **Terminality is under-specified in code.** It checks for any `run_finalized` event, not exactly one; no post-finalization event policy is enforced.
6. **Supersession is not modeled.** There is no decision lineage or conflict-resolution validation in this validator.
7. **Declared-mutable objects are not checked against expected deltas.** The code's sentinel comparison branch checks immutable and observe-only policies; declared-mutable objects are not compared to a declared expected state.
8. **Input trust boundary matters.** The module's docstring says inputs must already have passed individual JSON Schemas. The function itself is not a substitute for schema validation, checksum verification, evidence authenticity, or qualification.

These are design gaps, not proof that a production cleanup or mutation occurred. No such operation was performed in this review.

## 6. Existing unit-test traceability (source-inspected)

The inspected `tests/hpr02_cross_record_validator_test.py` contains synthetic unit tests for:
- open bundle blocked without mutation;
- synthetic complete bundle accepted by the in-memory validator;
- repository/run identity mismatch;
- plan digest and fixture declaration mismatch;
- duplicate/gapped event sequence and duplicate event ID;
- missing/failed required assertion;
- missing artifact reference;
- required fault activation missing;
- duplicate sentinel object ID;
- immutable sentinel change;
- unsafe sentinel/artifact paths;
- incomplete sentinel capture;
- sentinel root identity change;
- PASS claim downgraded for incomplete evidence;
- required test not PASS.

These tests exercise the current v0.1 integrity logic only. They do not, based on the inspected test file, establish the ODR-01..ODR-09 v0.2 gates above. No unit tests were executed while preparing this document.

## 7. Required implementation order and gates

Recommended dependency order (subject to owner decisions):
1. ODR-04 canonicalization profile approval.
2. ODR-05 deterministic scope serialization/digest, dependent on ODR-04.
3. ODR-03 action vocabulary and observation-completeness model.
4. ODR-01 authorization/operation/proof lifecycle, dependent on ODR-03 and scope definition.
5. ODR-02 durability tier evidence.
6. ODR-06 explicit obligation inventory and zero-obligation semantics.
7. ODR-07 terminal receipt and post-finalization telemetry policy.
8. ODR-08 decision identity/supersession semantics.
9. ODR-09 expected-state/allowed-delta semantics for mutable fixtures.

This ordering is a proposed engineering dependency graph, not a decision register update. ODRs remain OPEN until the owner explicitly decides them. No schema, validator, runtime, workflow, or test changes are authorized by this document.

## 8. Exit criteria before implementation

- [ ] Owner has explicitly resolved ODR-01..ODR-09; no inferred approvals.
- [ ] Each approved decision has normative definitions, rejection semantics and versioning.
- [ ] Every proposed V2 rule has a schema field/invariant, validator diagnostic, positive test, negative test and adversarial test.
- [ ] Each test has explicit required/optional status and maps to a complete obligation inventory.
- [ ] PASS requires complete observation, complete evidence references, verified integrity and the selected durability tier.
- [ ] Terminality and post-finalization telemetry behavior are deterministic.
- [ ] Mutable expected changes are explicit and cannot be conflated with preservation.
- [ ] Independent review confirms no false-PASS path across the combined decision/schema/validator/test matrices.
- [ ] Only after the above gates: separate implementation proposal and explicit authorization.

## 9. Scope and safety statement

This is a documentation-only traceability artifact. It does not authorize cleanup, fixture mutation, filesystem access, migration, test execution, qualification, schema modification, validator modification, workflow modification, or deletion/rewriting of existing evidence. Historical artifacts and Runs #2–#5 must remain immutable. HPR-02 remains **FAIL / BLOCKED** pending owner decisions and qualifying evidence.
