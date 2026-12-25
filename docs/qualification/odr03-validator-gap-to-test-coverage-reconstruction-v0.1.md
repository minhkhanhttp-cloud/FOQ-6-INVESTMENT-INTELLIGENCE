# ODR-03 Validator Gap-to-Test Coverage Reconstruction v0.1

**Status: READ-ONLY AUDIT / NON-NORMATIVE / NOT OWNER-APPROVED**

## 1. Purpose and decision boundary

This document reconstructs the gap between the existing HPR-02 v0.1 schema/cross-record validator implementation (PR #67) and the cleanup lifecycle adversarial contract catalogue (PR #69), with ODR-03's three distinct concerns kept separate:

1. **Action vocabulary** — which protected action classes exist, their stable identity/version, actor/effect/target semantics and unknown-action handling.
2. **Action discovery/inventory** — how the complete universe of in-scope operations/obligations/targets is established, including a verifiable complete-empty result.
3. **Action observation** — how actual operations are observed across the declared boundary and how coverage, loss, blind spots and observer failure are independently established.

This is a static source/document crosswalk. It does not select ODR-03 option A/B/C, amend PR #64's normative specification, authorize implementation, run tests, perform filesystem operations, or qualify HPR-02.

## 2. Exact source baseline

| Source | Revision / identity | What it establishes |
|---|---|---|
| PR #64 normative contract | `test/hpr02-independent-qualification-contract-v0.1` (inspect exact PR revision before adoption) | Normative evidence contract; owner-controlled. |
| PR #67 implementation | `a141e0643a67c76a8456101be2b4d1d6266ca073` | Six core schemas, supplementary checksum-manifest schema, read-only schema/checksum validators, pure in-memory cross-record validator and synthetic tests. |
| Cross-record validator | `tools/hpr02_cross_record_validator.py`, blob `af71b0da0772ccdde1c71ed9c778030e7240c5f6` | Scope string is `in-memory-cross-record-integrity-only`; no filesystem/process/network/fixture/cleanup/updater operations. |
| Cross-record tests | `tests/hpr02_cross_record_validator_test.py`, blob `c43b3c9cba9ba0868f6a63c5b89c1a696fa1d8e1` | Synthetic identity, ordering, artifact, assertion, fault and sentinel checks. |
| Gap assessment | `docs/HPR02_SCHEMA_V0.1_IMPLEMENTATION_GAP_ASSESSMENT.md` | Explicit known gaps XW-01..XW-12 and bounded T0 result. |
| CLAV catalogue | PR #69, `test/cleanup-lifecycle-adversarial-validation-v0.1`, blob `c2954a7bab5d14c6961a63ac41f730fc82296d3a` | Documentation-only proposed cleanup-lifecycle invariants CLAV-01..25; not executable tests and not proof PR #67 enforces them. |
| ODR-03 analysis | PR #77 | Proposed vocabulary/discovery/observation model; candidate design, not approved implementation. |

The exact PR #67 CI checks previously verified on its exact head were `Schema and regression tests` and `Read-only schema validation (synthetic data only)`. They prove only the tested bounded synthetic behaviors. This audit did not rerun CI.

## 3. What the existing cross-record validator actually checks

The implementation currently checks:

- run, test, repository, harness, plan digest, subject, tier/profile identity;
- test/fixture ID consistency and event ID/sequence uniqueness, order and gaps;
- first event is `run_created` and at least one `run_finalized` event exists;
- artifact references and safe relative paths;
- sentinel before/after pairs, capture-complete flags, root identity, object set and immutable/observe-only object fields;
- assertion definition/result closure, required-test aggregation and required fault activation;
- caller PASS downgrade when the modeled evidence is incomplete.

It does **not** currently check:

- a versioned action-class registry or stable action type identity;
- a complete protected-operation/obligation/target inventory independent of emitted events;
- a typed Action Observation record with decision, obligation, operation, actor and scope binding;
- one-to-one/valid cleanup authorization/refusal decision cardinality;
- actual operation correlation to the decision that authorized it;
- refusal followed by an operation;
- action target/effect against the authorized scope;
- observer/channel identity, coverage intervals, blind spots, dropped events, overflow, health or shutdown completeness;
- independent operation-journal reconciliation;
- evidence-flush completion ordering before finalization;
- exactly one terminal finalization and rejection of dispositive events after finalization.

A `run_finalized` presence check is not a complete lifecycle state machine. Sentinel before/after comparison can show modeled object-state differences; it cannot prove which actor/action caused them or prove that every protected operation was observed.

## 4. CLAV-01..25 gap-to-test matrix

Status meanings:
- **PRESENT** — directly implemented and a matching test exists in the inspected PR #67 test file.
- **PARTIAL** — a related primitive exists, but it does not prove the complete CLAV invariant.
- **GAP** — no corresponding validator rule/test was identified.
- **SCHEMA ONLY** — an enum/shape constraint exists, without cross-record semantic enforcement.

| CLAV | Required adversarial property | PR #67 source behavior | Existing exact test coverage | Audit status |
|---|---|---|---|---|
| 01 | Authorized decision plus valid matching before/after evidence | No cleanup decision/action model is consumed by `validate_bundle`. | None. | GAP |
| 02 | Refused decision, no action, valid fixture evidence | Refusal/action absence is not modeled. | None. | GAP |
| 03 | Both authorized and refused for one decision ID | No decision ID or mutually exclusive decision cardinality rule. | None. | GAP |
| 04 | Required cleanup disposition has neither decision | No cleanup-disposition obligation input. | None. | GAP |
| 05 | Refusal followed by attributed cleanup action | No Action Observation or action/decision join. | None. | GAP |
| 06 | Authorized action targets undeclared protected fixture | Sentinel fixture inventory exists, but actions have no target/scope binding. | `test_fixture_declaration_mismatch_fails` tests manifest-vs-test-case fixture set only. | PARTIAL |
| 07 | Preserved event without after-sentinel capture | Sentinel before/after pair is required for declared fixtures; no link from `fixture_preserved` event to that pair. | `test_incomplete_sentinel_capture_is_blocked`. | PARTIAL |
| 08 | Before/after digest differs | Immutable/observe-only sentinel digest comparison exists. | `test_immutable_sentinel_change_fails`. | PRESENT for modeled immutable objects only |
| 09 | Before/after byte length differs | `content_length` is included in immutable-field comparison. | No dedicated length-only test identified. | PARTIAL |
| 10 | Matching digest but absent/unverifiable capture provenance | Capture identity/completeness fields exist; no independent provenance/observer coverage proof. | `test_incomplete_sentinel_capture_is_blocked` only checks capture_complete false. | PARTIAL |
| 11 | Fixture evidence references another run | All records are checked against run_id. | `test_run_id_mismatch_fails` changes final result run ID; no dedicated cross-run sentinel case. | PARTIAL |
| 12 | Evidence write without flush completion | No flush-completion prerequisite is enforced. | None. | GAP |
| 13 | Flush complete but checksum verification fails | Separate checksum-manifest validator checks supplied bytes/inventory; it is not joined to a flush lifecycle event. | Checksum tests exist in separate suite; no CLAV-specific flush/event test. | PARTIAL |
| 14 | Finalization before evidence flush | No flush event ordering rule. | None. | GAP |
| 15 | Missing finalization | Validator blocks when no `run_finalized` event exists. | The open-bundle test exercises incomplete closure; no separately named missing-finalization test was identified. | PRESENT / limited |
| 16 | Dispositive event after finalization | Validator requires at least one finalization event but does not enforce terminality. | None. | GAP |
| 17 | Finalization references incomplete evidence inventory | No finalization receipt inventory binding. Some artifact/sentinel/assertion closure is checked independently. | Existing missing artifact/sentinel/assertion tests cover pieces, not finalization reference binding. | PARTIAL |
| 18 | Duplicate/conflicting terminal finalization | No exactly-one finalization rule; event IDs/sequences can be unique while multiple finalization events remain. | No dedicated test. | GAP |
| 19 | Unknown safety-critical enum | JSON Schema event_type enum rejects values outside its listed vocabulary. This is not a versioned protected-action vocabulary or runtime unknown-action policy. | Schema adversarial vectors, but no CLAV-specific test identified. | SCHEMA ONLY |
| 20 | Caller coerces empty/null preservation to true | No cleanup preservation decision/action semantics. | None. | GAP |
| 21 | Caller supplies PASS with missing fixture evidence | Validator downgrades a PASS claim when modeled evidence is incomplete. | `test_pass_claim_with_incomplete_evidence_is_downgraded`. | PRESENT for modeled evidence only |
| 22 | One required fixture omitted | Declared fixture IDs must equal test-case fixture IDs; sentinel pair required per declared fixture. This is not a complete cleanup-action inventory. | `test_fixture_declaration_mismatch_fails`; sentinel pair tests. | PARTIAL |
| 23 | Authorized temporary cleanup plus protected fixture mutation | Immutable sentinel comparison may detect modeled protected-object mutation; no action target/authorization relation. | `test_immutable_sentinel_change_fails`. | PARTIAL |
| 24 | Refusal incorrectly treated as proof of preservation | Sentinel evidence is required independently, but refusal is not joined to preservation evidence. | No refusal-specific test. | PARTIAL |
| 25 | Finalization receipt lacks independently verifiable durable closure | No receipt/durable closure contract in the inspected validator. | None. | GAP |

## 5. Existing test inventory and uncovered ODR-03 tests

### 5.1 Exact cross-record test methods found

- `test_synthetic_open_bundle_is_blocked_without_mutation`
- `test_complete_synthetic_bundle_can_pass`
- `test_repository_identity_mismatch_fails`
- `test_run_id_mismatch_fails`
- `test_test_plan_digest_mismatch_fails`
- `test_fixture_declaration_mismatch_fails`
- `test_duplicate_event_sequence_fails`
- `test_event_sequence_gap_fails`
- `test_duplicate_event_id_fails`
- `test_required_assertion_missing_is_blocked`
- `test_required_assertion_failure_fails`
- `test_missing_artifact_reference_is_blocked`
- `test_required_fault_without_activation_is_blocked`
- `test_duplicate_sentinel_object_id_fails`
- `test_immutable_sentinel_change_fails`
- `test_sentinel_path_normalization_is_enforced`
- `test_artifact_path_parent_traversal_fails`
- `test_incomplete_sentinel_capture_is_blocked`
- `test_sentinel_root_identity_change_fails`
- `test_pass_claim_with_incomplete_evidence_is_downgraded`
- `test_required_test_blocked_prevents_pass`

These 21 methods are general schema/cross-record tests. They must not be relabeled as CLAV or ODR-03 acceptance tests merely because some exercise adjacent sentinel, event or PASS-aggregation behavior.

### 5.2 Required ODR-03/CLAV test additions — proposed names only

The following are proposed coverage identifiers, not existing test IDs and not authorization to implement:

- **VOC-01..04:** stable action type ID/version; unknown action classification; actor/effect/target dimensions; unsupported action class fail-closed.
- **INV-01..04:** independent complete operation inventory; complete-empty inventory proof; declared target/scope coverage; inventory/event reconciliation without circular inference.
- **OBS-01..06:** observer identity/version and coverage interval; per-action-class coverage; dropped/overflow/loss reporting; observer startup/shutdown/failure; independent reconciliation; event/action ordering and attribution.
- **DEC-01..05:** required decision cardinality; mutually exclusive authorized/refused; operation-to-decision binding; refusal followed by action; action outside approved scope.
- **FIN-01..05:** evidence flush required before finalization; exactly one terminal finalization; reject post-finalization dispositive events; finalization inventory binding; durable receipt proof.

Each test must state its input fixture, expected diagnostic code, expected classification (FAIL vs BLOCKED), and whether it tests schema, pure in-memory cross-record logic, observer behavior or external durability. Do not collapse those evidence layers.

## 6. False-PASS finding: exact scope

The test `test_complete_synthetic_bundle_can_pass` starts from the valid synthetic bundle, adds an after-sentinel, adds a `run_finalized` event, provides the artifact inventory/checksum manifest, completes the modeled assertions and test result, then expects PASS.

The starting event fixture contains `run_created`; the test does not add `cleanup_authorized`, `cleanup_refused` or an Action Observation. The test-case fixture uses `cleanup_policy: "preserve"` and `test_requirement: "required"`.

This demonstrates a bounded contract gap: the PR #67 validator's PASS path does not require cleanup decision/action observation records. It does **not** demonstrate that cleanup actually happened or that a real protected object was modified. Whether cleanup-decision evidence is mandatory for every T0 case must be reconciled with PR #64's normative scope and the applicable test profile before changing the validator.

## 7. ID namespace and normative reconciliation

- **CLAV-01..25** are the IDs in PR #69's cleanup-lifecycle adversarial catalogue.
- **ODR-03** is the owner decision “Action vocabulary and action discovery”; observation completeness is one of its dimensions.
- **V2-OBS-01..03** are candidate rules in the ODR-03 analysis, not verified executable rule IDs.
- **HLV-01..30 / MIG / other test-family references** in prior analysis are not mapped to exact test cases by the sources fetched for this audit. No exact HLV crosswalk is asserted here.
- **Correction to the earlier audit wording:** the authoritative source for **CLI-INV-01..10** is PR #69, `docs/qualification/cleanup-lifecycle-adversarial-validation-v0.1.md`, section 3. These IDs are defined in that document as proposed cleanup-lifecycle cross-record invariants. They are not thereby normative clauses of PR #64; their authority is limited by PR #69's own status as a documentation-only proposal pending reconciliation and owner approval.
- PR #69 is a proposed documentation catalogue. PR #64 remains the normative contract. A CLAV expectation cannot silently override PR #64; conflicts must be registered and resolved by the owner.

## 8. Recommended disposition

1. Accept this as a **coverage reconstruction only**, not an implementation specification.
2. Reconcile each CLAV requirement with PR #64's exact normative clauses and profile applicability.
3. Resolve whether cleanup decision evidence is mandatory for T0, T1, or only cleanup-capable profiles.
4. Obtain owner decisions on the action vocabulary, complete inventory authority, observation architecture and independent reconciliation requirement (ODR-03 options A/B/C).
5. Only then write a narrowly scoped schema/validator change proposal and synthetic test plan. Do not implement an observer, filesystem probe, journal writer or cleanup behavior under this audit authorization.

## 9. Governance

- ODR-03: OPEN; no owner option selected.
- PR #64 normative contract: unchanged by this audit.
- PR #67 schema/T0 validator: existing implementation, bounded synthetic PASS only.
- PR #69 CLAV: proposed catalogue; not executable acceptance evidence.
- HPR-02: FAIL / BLOCKED.
- Phase A: NOT APPROVED.
- Phase B: NOT AUTHORIZED.
- No tests run in this audit; no filesystem/fixture/cleanup operations; Runs #2–#5 unchanged.
