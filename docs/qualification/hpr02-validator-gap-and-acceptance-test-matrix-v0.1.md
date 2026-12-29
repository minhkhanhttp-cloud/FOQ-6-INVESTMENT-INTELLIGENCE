# HPR-02 Validator Gap Audit and Acceptance Test Matrix v0.1

**Status:** Read-only audit and proposed acceptance criteria. Not normative until owner approval.

**Reviewed artifacts:** PR #64 contract at `test/hpr02-independent-qualification-contract-v0.1`; PR #67 schemas and validator at `test/hpr02-schema-implementation-v0.1-clean`; PR #69 adversarial contract; PR #70 reconciliation matrix; PR #71 normative decisions; PR #72 lifecycle state-machine blueprint.

**Safety boundary:** Documentation only. No code/schema/workflow changes, no test execution, no filesystem access, no fixture creation or mutation, no cleanup, no T1, and no changes to existing evidence or Runs #2–#5.

## 1. Executive findings

1. **`test_requirement` already exists in PR #67 v0.1 schema as a required Test Case field** with values `required` / `optional`; the cross-record validator consumes it and recomputes required/optional counts. Therefore NDP-01 is a normative-contract alignment decision, not a new schema feature.
2. **Sentinel before/after validation exists**, including fixture identity, capture completeness, root identity, capture sequence, object inventory and immutable/observe-only object comparison.
3. **A `fixture_preserved` event is not currently linked to a particular before/after sentinel pair or cleanup decision.** The validator does not require such an event, nor does it validate its causal meaning.
4. **Cleanup decision/action state is not currently enforced.** The inspected validator does not pair authorization/refusal events, reject contradictory decisions, or prove that an action was or was not executed within the authorized scope.
5. **Finalization is existence-only at the event layer.** The validator requires at least one `run_finalized` event but does not enforce exactly one, terminal sequence position, or a closed pre-finalization evidence boundary.
6. **Flush durability is not established by the current cross-record validator.** It resolves event artifact references and checksum inventory references, but it does not verify flush/sync/read-back semantics or durability tier.
7. The Final Result schema has PASS conditionals for valid evidence, zero required assertion failures/inconclusives, complete sentinel summary, zero sentinel violations, and zero unproven required faults. The validator also downgrades a caller PASS if its own checks find blockers/failures. These controls do not replace the missing lifecycle linkages above.

## 2. Correction to the interpretation of NDP-01

The PR #67 Test Case schema includes `test_requirement` in its top-level `required` list and restricts it to `required` or `optional`. The cross-record validator:
- partitions test cases using that field;
- rejects an unrecognized/missing designation;
- recomputes required and optional test counts;
- checks the final result's counts and required test classifications.

The PR #64 normative text already defines required/optional result aggregation, but the inspected contract does not define the `test_requirement` field at the Test Case record level with the same explicit schema semantics.

**Recommended resolution:** accept NDP-01 as a documentation/contract harmonization decision. Do not add a second field or alter PR #67's existing v0.1 field. If the owner rejects the field, PR #64 and PR #67 must be reconciled explicitly; silent divergence is unacceptable.

## 3. Current control coverage

| Control | PR #67 schema | PR #67 validator | Remaining gap |
|---|---|---|---|
| Test requiredness | Required enum field | Counts and required-result aggregation | Normative PR #64 alignment |
| Event identity/order | Per-record fields | Unique IDs, ordered contiguous integer sequence | Event causal/state semantics |
| Sentinel pair | Before/after schema and fixture identity | Pair presence, completeness, root identity, sequence, object inventory and protected-field comparison | Event-to-capture and decision linkage; provenance strength |
| Cleanup authorization/refusal | Event vocabulary and minimal event-specific fields | No lifecycle state machine observed | Decision identity, mutual exclusion, exact scope, action correlation |
| Fixture preservation claim | Event vocabulary and fixture ID | No required proof linkage observed | Exact before/after references and comparison proof |
| Evidence flush | Event vocabulary and artifact ID | Artifact reference resolution only | Flush/read-back/sync evidence and tiered durability semantics |
| Finalization | Event vocabulary | At least one finalization event required | Exactly one, terminality, closure boundary, receipt, post-finalization rejection |
| Overall PASS | Conditional schema constraints | Recomputed failures/blockers and PASS downgrade | Lifecycle invariants must become required inputs to PASS eligibility |

## 4. Missing planning primitive: decision obligations

The current Test Case schema declares fixture IDs and `cleanup_policy: preserve`, but the inspected record does not define an explicit list of cleanup decision obligations.

Without an immutable obligation inventory, a validator cannot distinguish:
- a fixture for which no cleanup decision was required;
- a required decision that is missing;
- a test plan that omitted a required decision declaration.

**Recommendation for a versioned contract:** define a plan-bound `cleanup_obligations` array. Each entry should identify `decision_id`, `test_id`, `fixture_id`, `operation_id`, exact typed operation, scope digest, and whether the decision is required. Explicit no-cleanup cases should be represented as a plan decision, not inferred from absence of events.

The validator must compare observed decisions against the complete obligation inventory. An undeclared extra action is not legitimized by the absence of a decision record.

## 5. Missing action-observation primitive

The current event vocabulary has generic step events and cleanup decision events, but the inspected schema does not define a typed, machine-checkable cleanup action event bound to `decision_id`, `operation_id` and scope.

**Recommendation for a versioned contract:** add a typed action-observation record/event that reports the planned operation identity, exact scope digest, outcome and evidence references. Correlate all observed actions against the plan, not merely against events that happen to carry a decision ID. This closes the evasion where an action is omitted from the decision's own event chain.

This is an evidence correlation requirement, not a request to execute cleanup.

## 6. Acceptance test matrix for a future pure in-memory validator

All tests below should operate on synthetic Python/JSON objects only. They must not open, create, alter or delete files.

| ID | Synthetic input mutation | Expected result | Required diagnostic |
|---|---|---|---|
| HLV-01 | One required decision obligation has no decision event | BLOCKED | REQUIRED_CLEANUP_DECISION_MISSING |
| HLV-02 | Same decision ID has both authorized and refused events | FAIL | CLEANUP_DECISION_CONFLICT |
| HLV-03 | Duplicate authorization for one decision ID | FAIL | CLEANUP_DECISION_DUPLICATE |
| HLV-04 | Refusal followed by a correlated action | FAIL | ACTION_AFTER_CLEANUP_REFUSAL |
| HLV-05 | Action has no decision ID but matches a protected fixture/operation scope | FAIL | UNAUTHORIZED_OR_UNBOUND_CLEANUP_ACTION |
| HLV-06 | Authorized action's operation ID differs from plan | FAIL | CLEANUP_OPERATION_SCOPE_MISMATCH |
| HLV-07 | Authorized action scope digest differs from approved plan digest | FAIL | CLEANUP_SCOPE_DIGEST_MISMATCH |
| HLV-08 | Preservation event references unknown before/after captures | BLOCKED | PRESERVATION_CAPTURE_REFERENCE_MISSING |
| HLV-09 | Preservation event points to a capture from another run/test/fixture | FAIL | PRESERVATION_CAPTURE_IDENTITY_MISMATCH |
| HLV-10 | Preservation event omitted although required proof exists | BLOCKED or derived proof-only policy | PRESERVATION_EVENT_MISSING |
| HLV-11 | Required before or after capture missing | BLOCKED | SENTINEL_BEFORE_AFTER_PAIR_MISSING |
| HLV-12 | Immutable object digest or identity changes | FAIL | IMMUTABLE_SENTINEL_CHANGED |
| HLV-13 | Capture provenance/method is absent where required | BLOCKED | SENTINEL_PROVENANCE_MISSING |
| HLV-14 | Flush event points to unknown artifact | BLOCKED | FLUSH_ARTIFACT_REFERENCE_MISSING |
| HLV-15 | Read-back digest differs from artifact digest | FAIL | EVIDENCE_READBACK_DIGEST_MISMATCH |
| HLV-16 | Required durability tier is not demonstrated | BLOCKED | EVIDENCE_DURABILITY_UNPROVEN |
| HLV-17 | No finalization event | BLOCKED | RUN_FINALIZED_EVENT_MISSING |
| HLV-18 | Two finalization events exist | FAIL | RUN_FINALIZATION_DUPLICATE |
| HLV-19 | Evidence flush event occurs after finalization | FAIL | EVENT_AFTER_FINALIZATION |
| HLV-20 | Finalization receipt references wrong manifest digest | FAIL | FINALIZATION_RECEIPT_MISMATCH |
| HLV-21 | Finalization closure omits a required artifact/decision | BLOCKED | FINALIZATION_CLOSURE_INCOMPLETE |
| HLV-22 | Caller supplies PASS while required preservation proof is absent | BLOCKED | PASS_CLAIM_WITH_INCOMPLETE_EVIDENCE |
| HLV-23 | Caller supplies PASS while observed protected mutation exists | FAIL | IMMUTABLE_SENTINEL_CHANGED |
| HLV-24 | Caller supplies `not_applicable` despite plan-declared cleanup obligation | FAIL | CLEANUP_DISPOSITION_CONTRADICTS_PLAN |
| HLV-25 | Caller supplies `preserved` but no valid preservation proof exists | BLOCKED | CLEANUP_PRESERVATION_UNPROVEN |
| HLV-26 | A plan declares no cleanup obligation and no cleanup action exists | PASS-eligible only if every other required invariant passes | NO_CLEANUP_OBLIGATION_VALIDATED |
| HLV-27 | Extra cleanup action exists outside every declared obligation | FAIL | UNDECLARED_CLEANUP_ACTION |
| HLV-28 | Event sequence is valid but timestamps are non-monotonic | No failure based on timestamps alone | SEQUENCE_IS_ORDERING_AUTHORITY |
| HLV-29 | Event sequence has duplicate, gap or reordering | FAIL | EVENT_SEQUENCE_INVALID |
| HLV-30 | Optional test is BLOCKED while all required tests and evidence pass | PASS-eligible with optional blocker reported separately | OPTIONAL_TEST_NOT_PASS |

The expected disposition for HLV-10 depends on the normative decision whether preservation is established by validated sentinel comparison alone or whether a `fixture_preserved` event is itself mandatory. The recommended approach is to require both the event and its exact proof references for auditable lifecycle closure; the event alone never proves preservation.

## 7. Classification rules

- **FAIL:** contradictory decision records; action after refusal; unbound or out-of-scope action; observed protected-object mutation; mismatched read-back digest; duplicate finalization; post-finalization dispositive event; or disposition contradicting the immutable plan.
- **BLOCKED:** required decision/proof/receipt absent; provenance or read-back cannot be verified; required durability property is unsupported; or closure is incomplete without observed contradiction.
- **PASS-eligible:** every required test and lifecycle obligation is valid and complete; no required failure/blocker exists; optional outcomes are separately reported; caller-supplied classification is not trusted.

A missing record and a contradictory record must not be collapsed into the same category: absence normally means BLOCKED, while an observed invariant violation means FAIL.

## 8. Implementation sequence after approval

1. Owner accepts/rejects NDP-01 through NDP-08.
2. Approve the obligation inventory and typed action-observation semantics.
3. Publish a versioned normative contract and schema (do not silently reinterpret v0.1).
4. Implement a pure in-memory state machine with deterministic diagnostics.
5. Add HLV-01 through HLV-30 as synthetic tests and verify no side effects.
6. Run the existing regression suite and schema gates.
7. Independently review results before any separate authorization for filesystem qualification.

**Current disposition remains HPR-02: FAIL / BLOCKED.** This report is not a code change, test result, cleanup authorization, T1 approval, or merge approval.
