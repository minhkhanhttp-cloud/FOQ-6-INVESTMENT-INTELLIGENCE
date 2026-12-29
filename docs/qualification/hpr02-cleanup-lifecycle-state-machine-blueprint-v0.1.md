# HPR-02 Cleanup Lifecycle State-Machine Blueprint v0.1

**Status:** Design blueprint only. Depends on explicit owner acceptance of the normative decisions in PR #71.

**Inputs reviewed:** PR #64 normative contract; PR #67 schema and in-memory cross-record validator; PR #69 cleanup lifecycle adversarial contract; PR #70 reconciliation matrix; PR #71 normative decision proposal.

**Safety:** Documentation only. No executable validator, schema, workflow, filesystem, fixture, updater, installer, uninstaller, or cleanup changes. No T1 or production qualification. Existing Runs #2–#5 and evidence artifacts must remain untouched.

## 1. Why a state machine is needed

The current v0.1 implementation validates event sequence ordering, sentinel before/after pairs, artifact references, test requiredness and result aggregation. However, the inspected implementation does not yet establish the causal lifecycle among cleanup decisions, actions, preservation claims, evidence flush, and finalization.

A list of individually schema-valid records is not sufficient: records must also form one coherent, identity-bound, causally ordered run.

This blueprint describes a pure in-memory validator extension. It does not perform filesystem operations.

## 2. Current v0.1 field coverage and gaps

| Record | Current fields relevant to lifecycle | Missing semantic binding |
|---|---|---|
| Test Case | `fixture_specification.fixture_ids`; `cleanup_policy: preserve`; `test_requirement` | No explicit cleanup-decision inventory, operation IDs, or required/optional preservation scope. |
| Event | `run_id`, `event_id`, `sequence`, `event_type`, optional `test_id`, `details.fixture_id`, `details.artifact_id`, `artifact_refs` | No `decision_id`, `operation_id`, explicit capture-pair refs, flush receipt, or finalization closure refs. |
| Sentinel Manifest | `run_id`, `test_id`, `fixture_id`, phase, sequence, root identities, objects, capture completeness | No explicit capture provenance record/version or binding to a cleanup decision. |
| Checksum Manifest | `run_id`, artifact ID/path, byte length, SHA-256 | No writer identity, flush/sync operation result, read-back result, or durability tier. |
| Final Result | `cleanup_disposition`, checksum ref, sentinel summary, evidence validation, classification | No per-decision closure map or independently verifiable finalization receipt. |

These are observations about the inspected v0.1 files, not claims that a proposed v0.2 schema has already been accepted.

## 3. Proposed logical identities

All IDs are opaque, non-empty strings unique within their declared scope.

- `decision_id`: one cleanup decision for one operation and exact target scope.
- `operation_id`: one planned typed operation from the immutable test plan.
- `fixture_id`: existing declared synthetic fixture identity.
- `before_capture_id` / `after_capture_id`: exact sentinel record identities.
- `artifact_id`: existing artifact inventory identity.
- `finalization_id`: one terminal closure identity.

Identity relationships MUST be checked, not inferred from event adjacency, timestamp proximity, filenames, or free-text messages.

## 4. Proposed event detail extensions

The following are candidate v0.2 contract fields; they are not valid additions to v0.1 until owner approval and schema versioning.

| Event type | Proposed required details | Required references |
|---|---|---|
| `cleanup_authorized` | `decision_id`, `operation_id`, `fixture_id`, exact `scope_digest`, approved policy/version | Test plan operation and fixture declaration |
| `cleanup_refused` | `decision_id`, `operation_id`, `fixture_id`, `reason_code` | Same planned operation and fixture |
| `fixture_preserved` | `decision_id`, `fixture_id`, `before_capture_id`, `after_capture_id`, comparison result | Exact sentinel records and their retained artifacts |
| `evidence_flush_completed` | `artifact_id`, `byte_length`, `digest`, `flush_method`, `flush_result`, `readback_result`, `durability_tier` | Artifact inventory and read-back evidence |
| `run_finalized` | `finalization_id`, `last_pre_finalization_sequence`, `pre_finalization_manifest_digest`, `closure_status` | All required decisions, artifacts, validations and manifest |

The scope digest must bind a canonical representation of the exact approved target set. It must not be a wildcard, shell command, or user-supplied path expression.

## 5. State machine per cleanup decision

States:

- `UNDECIDED`
- `AUTHORIZED`
- `REFUSED`
- `ACTION_OBSERVED`
- `PRESERVATION_PROVEN`
- `CLOSED_BLOCKED`
- `CLOSED_FAIL`

Allowed transitions:

| From | Input / guard | To |
|---|---|---|
| UNDECIDED | Exactly one valid authorization | AUTHORIZED |
| UNDECIDED | Exactly one valid refusal | REFUSED |
| UNDECIDED | Required decision absent at closure | CLOSED_BLOCKED |
| AUTHORIZED | Exact allow-listed operation is evidenced within scope | ACTION_OBSERVED |
| AUTHORIZED or ACTION_OBSERVED | Valid before/after proof confirms required protected state | PRESERVATION_PROVEN |
| REFUSED | No action is attributed; independent preservation proof exists | PRESERVATION_PROVEN |
| Any nonterminal state | Required evidence/provenance missing at closure | CLOSED_BLOCKED |
| Any state | Contradictory decisions, out-of-scope action, action after refusal, or observed prohibited mutation | CLOSED_FAIL |

Forbidden transitions:
- REFUSED -> ACTION_OBSERVED.
- AUTHORIZED -> ACTION_OBSERVED with an operation/scope mismatch.
- Any state -> PRESERVATION_PROVEN without validated before/after evidence.
- Any terminal state -> a new dispositive transition.

A refusal is not itself a preservation proof. Authorization is not proof that the operation occurred safely.

## 6. Run-level lifecycle state machine

Run states:

1. `OPEN`: records may be appended and validated.
2. `EVIDENCE_CLOSING`: all planned test/fixture decisions are resolved; evidence artifacts are being flushed and checked.
3. `READY_TO_FINALIZE`: required decisions and preservation checks are resolved; required artifact inventory and manifest validate.
4. `FINALIZED`: exactly one terminal event and receipt bind the closed evidence set.
5. `BLOCKED`: required proof or closure is missing/unverifiable.
6. `FAILED`: an observed invariant violation or contradictory record exists.

The validator must derive state from validated records in event-sequence order. It must not sort malformed input into a valid order. A missing sequence, duplicate ID, dangling reference, or invalid state transition is diagnosed explicitly.

No event after `FINALIZED` is permitted to change the disposition. A later event in the same run is FAIL; an absent terminal receipt is BLOCKED.

## 7. Evidence closure and acyclic finalization

Proposed two-stage closure:

**Stage A — pre-finalization evidence**
- Freeze the complete inventory of test cases, events up to the closure boundary, sentinel records, assertion results, and evidence artifacts.
- Validate every artifact's byte length and digest.
- Persist a pre-finalization manifest and record its digest.

**Stage B — finalization receipt**
- Emit the single terminal finalization event referencing the Stage A manifest digest and final sequence boundary.
- Persist a separately verifiable receipt binding the finalization event and Stage A manifest.
- Final Result references both Stage A manifest and Stage B receipt.

This avoids requiring a manifest to hash a Final Result that itself embeds that manifest's digest. The receipt's own retention and durability guarantee must be stated at the qualification tier actually achieved.

## 8. Pure in-memory validator algorithm

Recommended deterministic pass order:

1. Validate individual records against the versioned schemas.
2. Validate run/test/fixture/artifact identity uniqueness and same-run linkage.
3. Validate event IDs and contiguous sequence order without reordering input.
4. Resolve every cleanup decision against the immutable test-plan scope.
5. Build one decision state machine per `decision_id`; reject duplicate/conflicting decisions and forbidden transitions.
6. Resolve each preservation event to exact before/after sentinel records; verify capture completeness, identity, object inventory, protected-field comparison and provenance.
7. Resolve every flush event to an artifact inventory entry and read-back proof appropriate to the declared tier.
8. Validate the pre-finalization manifest, terminal event, receipt and no-post-finalization condition.
9. Recompute required/optional test counts and test classifications from the test-case definitions and assertion results.
10. Derive suite classification from observed evidence; never trust caller-supplied PASS over a failure or blocker.

The validator must be a pure function over already-loaded records: no path traversal, file opening, directory enumeration, writes, deletes, subprocesses, network access, or environment mutation.

## 9. Minimum synthetic adversarial test groups

| Group | Cases | Expected disposition |
|---|---|---|
| Decision identity | Missing, duplicate, conflicting authorization/refusal; decision references unknown fixture | BLOCKED for absent required decision; FAIL for contradiction or identity violation |
| Refusal semantics | Refusal followed by attributed action; refusal without after-capture | FAIL for action; BLOCKED for missing proof |
| Scope binding | Authorized action with different operation or scope digest | FAIL |
| Preservation | Missing before/after, incomplete capture, mismatched root identity, missing provenance, changed immutable object | BLOCKED for missing/unverifiable proof; FAIL for observed contradiction |
| Mutable objects | Declared mutable object differs from approved expected post-state | FAIL; mutable label cannot waive comparison |
| Flush | Unknown artifact, wrong byte length/digest, no read-back, unsupported durability claim | BLOCKED for missing proof; FAIL for mismatch/contradiction |
| Finalization | Missing event/receipt, duplicate terminal event, flush after finalization, post-finalization mutation | BLOCKED for missing closure; FAIL for duplicate or post-finalization mutation |
| Aggregation | Caller claims PASS while any required proof is missing or any required test is BLOCKED/FAIL | BLOCKED or FAIL; never PASS |
| Input robustness | Null/unknown enum, boolean sequence, dangling reference, duplicate IDs, malformed manifest | BLOCKED or FAIL according to absence vs contradiction |

All test inputs are synthetic in-memory objects. No test may create, modify, or delete a filesystem fixture.

## 10. Versioning and compatibility

- Do not silently change v0.1 semantics or mutate historical evidence.
- If owner accepts the proposed new required fields, publish a versioned schema/contract update (recommended v0.2.0) with explicit migration rules.
- Keep v0.1 parsing read-only and preserve its original meaning.
- A v0.1 bundle lacking v0.2 lifecycle fields cannot be retroactively upgraded to prove those facts; classify unsupported required claims as BLOCKED.
- Any migration must be additive and produce new artifacts; never overwrite original evidence.

## 11. Implementation gates

- [ ] Owner accepts/rejects PR #71 decisions NDP-01 through NDP-08.
- [ ] Normative contract version and schema version are agreed.
- [ ] Field mapping and state transition table are approved.
- [ ] Synthetic test vectors and expected dispositions are reviewed.
- [ ] Separate explicit authorization is granted for pure in-memory validator implementation.
- [ ] Separate explicit authorization is required before any filesystem qualification or fixture operation.
- [ ] Existing evidence and Runs #2–#5 are verified unchanged.

**Current disposition: HPR-02 remains FAIL / BLOCKED.** This blueprint is not an implementation, qualification result, cleanup authorization, or approval to merge any related PR.
