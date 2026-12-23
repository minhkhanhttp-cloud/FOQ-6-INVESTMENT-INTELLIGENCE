# HPR-02 Normative Decision Proposal v0.1

**Status:** Proposal only — not normative until explicitly accepted by the repository owner and reconciled into the governing specification.

**Scope:** Resolve the semantic decisions exposed by PR #64 (normative evidence contract), PR #67 (schema and in-memory validator), PR #69 (cleanup lifecycle adversarial contract), and PR #70 (reconciliation matrix).

**Safety boundary:** Documentation only. This proposal does not authorize code changes, validator implementation, filesystem operations, fixture creation/mutation/deletion, fault injection, T1 execution, updater/installer/uninstaller activity, or a qualification PASS. Existing evidence artifacts and Runs #2–#5 must remain untouched.

## 1. Recommended decisions

| ID | Decision | Recommendation | Reason |
|---|---|---|---|
| NDP-01 | Test requiredness | **Accept** the `test_requirement` field as a normative Test Case field with enum `required` / `optional`. | PR #64 already requires required/optional counts and aggregation; PR #67's validator cannot derive the designation without an explicit test-level field. Align the normative contract, schema, examples and tests. |
| NDP-02 | Cleanup decision identity | Require a stable `decision_id` for every cleanup decision, bound to `run_id`, `test_id`, fixture identity, operation identity and exact allow-listed target scope. | Prevents unrelated authorization/refusal events from being combined to manufacture a valid lifecycle. |
| NDP-03 | Authorization vs refusal | Exactly one effective decision per decision ID. Both authorization and refusal for one ID is **FAIL**; neither is **BLOCKED** when a decision is required. A refused decision MUST have no corresponding cleanup action. | A refusal is a decision not to act; it is not proof that the fixture was preserved. |
| NDP-04 | Preservation proof | A `fixture_preserved` event is a claim, not evidence by itself. It MUST reference the same-run, same-fixture before/after sentinel captures, their identities, inventory, digest and capture provenance. | Existing sentinel pair checks do not establish the event-to-fixture/decision linkage. Missing or unverifiable proof is BLOCKED; contradictory observed state is FAIL. |
| NDP-05 | Cleanup disposition | `preserved` requires complete proof for every required protected fixture. `not_applicable` is valid only when the approved test plan declares no cleanup/preservation obligation. `separately_authorized` requires a distinct authorization record with exact scope and must not silently convert protected user data into disposable data. | Prevents a caller from selecting a permissive disposition to bypass missing evidence. |
| NDP-06 | Evidence flush semantics | Define flush completion per qualification tier. At minimum, record artifact identity, byte length/digest, writer/tool/platform identity, flush operation/result, and read-back verification. Do not equate a successful write call, process close, or hosted-CI upload with power-loss durability. | The word “flush” otherwise overstates what the evidence proves. |
| NDP-07 | Finalization | Require one terminal `run_finalized` event after all required decisions, captures, validations and evidence flush checks. It must bind a closed event-sequence boundary and the complete pre-finalization inventory. No later dispositive event is permitted. | Existence-only checking of a finalization event does not establish closure or terminality. |
| NDP-08 | Acyclic final-result closure | Use a pre-finalization manifest for all prior evidence, then a separately verifiable finalization receipt that binds the pre-finalization manifest digest and finalization event. The final result references both. | Avoids a circular dependency where a manifest must hash a final result that itself contains the manifest hash. |

## 2. Required lifecycle model

For each required cleanup decision, the intended logical progression is:

1. Declare the fixture and protected-object scope from the approved synthetic test plan.
2. Capture and validate the baseline sentinel.
3. Record exactly one effective cleanup decision: authorized or refused.
4. If authorized, permit only the previously approved typed operation against the exact fixture scope. If refused, no cleanup action may be attributed to that decision.
5. Capture the after-sentinel and independently compare the required protected state.
6. Emit `fixture_preserved` only when the comparison and provenance checks establish preservation; otherwise record BLOCKED or FAIL according to the observed evidence.
7. Flush and read back all required evidence artifacts; validate the checksum manifest and inventory.
8. Emit one terminal `run_finalized` event referencing the closed evidence set.
9. Produce the finalization receipt and Final Result using the acyclic closure described above.

This is a logical evidence contract, not an authorization to execute these steps against any real filesystem.

## 3. Preservation semantics

A fixture is proven preserved only when all applicable conditions hold:

- The before and after captures identify the same run, test, fixture root and volume context.
- The required object inventory is complete and stable; object identities and fixture-relative paths are unambiguous.
- Every protected immutable/observe-only object matches the approved preservation fields, including content length, digest and required metadata.
- Any declared mutable object is compared against its explicitly approved expected post-state; “mutable” is not a blanket exemption.
- Capture provenance, method/version, sequence, timestamps and artifact references are present and independently verifiable.
- The preservation event references the exact capture pair and decision scope.

Classification:
- **BLOCKED:** required capture absent/incomplete; provenance unavailable; identity cannot be verified; required read-back/digest evidence missing.
- **FAIL:** observed unauthorized deletion, mutation, identity substitution, contradictory digest, scope escape, or an action after a refusal.
- **PASS eligible:** all required preservation proofs are complete and valid, and every other required invariant passes.

A matching digest without trustworthy capture provenance is not sufficient. A refusal event without after-state evidence is not sufficient.

## 4. Evidence durability by tier

The evidence record must state what was actually established, not a stronger guarantee:

- **T0 / schema-only:** validate record structure and in-memory relationships. No filesystem durability claim is implied.
- **T0 / local synthetic evidence (if separately authorized):** file write completion, close, read-back and digest verification may establish byte-level read-back at the time of verification. This does not prove survival of power loss or storage-device failure.
- **Higher tiers:** any stronger durability claim must specify the exact sync operations, directory-entry handling where relevant, storage medium/provider semantics, read-back method, and the failure model actually tested. Hosted CI artifact retention alone is not proof of power-loss durability.

If the required tier-specific property cannot be demonstrated, classify it BLOCKED; do not infer it.

## 5. Finalization and aggregation rules

- Event sequence is the ordering authority; timestamps are descriptive only.
- There must be exactly one effective terminal finalization event per run.
- All required lifecycle events and referenced artifacts must precede the finalization boundary.
- A post-finalization dispositive event or evidence mutation is FAIL.
- Missing finalization, missing receipt, incomplete inventory, or unverifiable closure is BLOCKED.
- Required FAIL makes the suite FAIL.
- Otherwise, any required BLOCKED or NOT RUN makes the suite BLOCKED.
- PASS is permitted only when every required test passes and every required evidence/lifecycle invariant is complete and valid.
- Optional test outcomes cannot mask required failures or blockers.
- A caller-supplied Final Result classification never overrides validator findings.

## 6. Consequences for PR #64 / #67 / #69 / #70

If the owner accepts this proposal:

1. Amend the normative specification on the PR #64 workstream to define `test_requirement`, decision identity, preservation proof, flush semantics and finalization closure.
2. Reconcile PR #67 schemas, examples and cross-record validator with the accepted normative contract.
3. Turn PR #69 adversarial cases into executable synthetic tests only after a separate implementation authorization.
4. Update PR #70's matrix to mark each accepted decision and its implementation/test evidence.
5. Keep HPR-02 FAIL / BLOCKED until all applicable acceptance gates are independently satisfied.

If a recommendation is rejected, record the alternative explicitly and update all dependent artifacts consistently. Do not silently diverge the schema from the normative contract.

## 7. Acceptance checklist

- [ ] Owner explicitly accepts or rejects NDP-01 through NDP-08.
- [ ] Normative specification and schema agree on every required field and semantic invariant.
- [ ] Test vectors cover missing, duplicate, contradictory, dangling and post-finalization records.
- [ ] Tests prove that missing required fixture preservation can never produce PASS.
- [ ] Tests prove refusal cannot be treated as proof of preservation and cannot be followed by an attributed cleanup action.
- [ ] Tests prove incomplete flush/read-back or finalization closure cannot produce PASS.
- [ ] All validation is performed on synthetic in-memory evidence before any separately authorized filesystem qualification.
- [ ] Existing evidence artifacts and Runs #2–#5 remain unchanged.

**Current disposition remains HPR-02: FAIL / BLOCKED.** This proposal is not approval to merge PRs, implement a state machine, run T1, or perform any destructive or filesystem qualification.
