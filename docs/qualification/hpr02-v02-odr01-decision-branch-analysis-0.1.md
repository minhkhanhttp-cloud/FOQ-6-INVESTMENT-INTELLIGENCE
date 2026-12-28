# HPR-02 v0.2 ODR-01 Decision Branch Analysis 0.1

- Status: **DESIGN ANALYSIS — NON-NORMATIVE**
- Related PR: #77 (documentation-only)
- Decision: ODR-01 — preservation event versus independently verifiable proof
- Owner decision: **OPEN — no branch selected**
- HPR-02: **FAIL / BLOCKED**
- Implementation, tests, filesystem access, fixture operations and cleanup: **NOT PERFORMED**

## 1. Purpose and boundary

This analysis isolates the two ODR-01 policy branches already identified in the decision-impact and validator-traceability matrices. It does not choose between them.

The distinction is narrow but important:

- **Event-plus-proof** makes a designated preservation event a required lifecycle receipt and also requires independently verifiable preservation proof.
- **Proof-only** does not require the designated `fixture_preserved` event. It does **not** waive proof of authorization, the operation, observation coverage, or the resulting state.

Under neither branch is an event, by itself, proof that a fixture was preserved. Under neither branch does absence of an event prove that no action occurred.

## 2. Baseline facts and limits

The reviewed v0.1 event schema includes `cleanup_authorized`, `cleanup_refused`, `fixture_preserved`, `evidence_flush_completed`, and `run_finalized`. The schema conditionally requires `details.fixture_id` for `fixture_preserved`, but the event shape does not by itself establish a decision identity, exact operation identity, complete target scope, observer coverage, or a proof chain.

The v0.1 sentinel model supplies before/after captures, fixture identity, object inventory, digests, and mutation-policy labels. The inspected cross-record validator checks sentinel pairing, root identity, object-set consistency, and immutable/observe-only changes. The reviewed validator traceability matrix records that it does not establish the complete authorization-to-operation-to-observation-to-proof chain.

Therefore neither ODR-01 branch can be treated as already satisfied by v0.1. This document proposes a v0.2 policy distinction only.

## 3. Common invariants — mandatory under both branches

Regardless of the owner decision, a preservation claim must be blocked unless all of the following are independently established:

1. **Decision authority:** an applicable, authorized decision exists and is bound to the same run and policy version.
2. **Operation identity:** each in-scope cleanup or preservation-affecting operation has a stable operation identity, actor/authority, target, and declared intent.
3. **Scope identity:** the proof binds the exact fixture, target/object inventory, and scope serialization/version. No proof may be reused across runs, fixtures, operations, or scopes.
4. **Observation completeness:** the declared observers and channels cover the relevant action classes and interval. An absent event is not evidence of no action.
5. **Before/after evidence:** required captures are complete and comparable; root identity and object identity are bound; digest algorithm, encoding, and digest scope are explicit.
6. **Outcome classification:** expected authorized mutation, proven preservation, prohibited mutation, and unknown/unobserved outcome are distinct states. An expected mutation must not be relabelled as preservation.
7. **Evidence integrity:** every referenced proof artifact is present, identity-bound, integrity-checked, and included in the applicable evidence closure.
8. **No ambiguity:** missing, partial, contradictory, or unbound evidence cannot produce PASS.

These are candidate invariants for owner review, not frozen normative requirements.

## 4. Branch A — event-plus-proof

### 4.1 Policy

The owner may decide that every applicable preservation outcome must have both:

- a designated lifecycle receipt event (candidate: `fixture_preserved`); and
- an independently verifiable proof object or proof bundle.

The event is a receipt/linkage record, not the preservation evidence itself. The proof must independently satisfy the common invariants in §3.

### 4.2 Candidate validation logic

```text
if decision/policy is unresolved:
    BLOCKED
if authorization, operation identity, scope, or observer coverage is incomplete:
    BLOCKED
if a prohibited or unauthorized action is proven:
    FAIL
if required fixture_preserved receipt is absent:
    BLOCKED
if receipt is duplicated, dangling, or bound to another run/fixture/operation/scope:
    FAIL
if proof is missing, incomplete, or cannot be independently verified:
    BLOCKED
if receipt claims preservation but proof shows prohibited mutation or identity mismatch:
    FAIL
if proof and receipt are complete, consistent, and all common invariants hold:
    eligible for PASS (subject to all other HPR-02 gates)
```

### 4.3 Classification notes

- **Missing receipt:** BLOCKED, because the required lifecycle evidence is incomplete; do not infer that the action did not occur.
- **Missing proof:** BLOCKED; the event cannot substitute for it.
- **Observed unauthorized action or contradictory proof:** FAIL.
- **Mismatched or cross-run receipt/proof linkage:** FAIL.
- **Complete matching receipt and proof:** only eligible for PASS after all independent HPR-02 gates pass.

### 4.4 Risks and trade-offs

- Stronger explicit lifecycle audit trail and easier human review of the intended state transition.
- Additional event-emission dependency; a lost receipt can block an otherwise independently evidenced preservation outcome.
- Event producers become part of the evidence completeness boundary and must themselves be covered by observation/integrity controls.
- A validator must not downgrade a contradictory proof merely because the receipt exists.

## 5. Branch B — proof-only

### 5.1 Policy

The owner may decide that a designated `fixture_preserved` event is not mandatory. The proof bundle itself must still bind authorization, operation, scope, observation coverage, and before/after state.

This branch removes only the requirement for that particular receipt event. It does not permit a missing operation record, incomplete observation, implicit authorization, or an unbound proof.

### 5.2 Candidate validation logic

```text
if decision/policy is unresolved:
    BLOCKED
if authorization, operation identity, scope, or observer coverage is incomplete:
    BLOCKED
if a prohibited or unauthorized action is proven:
    FAIL
if fixture_preserved event is absent:
    continue; absence is not a failure and is not proof of no action
if a supplied fixture_preserved event is malformed, contradictory,
   or bound to another run/fixture/operation/scope:
    FAIL (or BLOCKED only where evidence is genuinely incomplete)
if proof is missing, incomplete, or cannot be independently verified:
    BLOCKED
if proof shows prohibited mutation or identity mismatch:
    FAIL
if proof is complete and all common invariants hold:
    eligible for PASS (subject to all other HPR-02 gates)
```

### 5.3 Classification notes

- **Missing receipt event:** not a blocker under this branch.
- **Missing proof:** BLOCKED.
- **Missing observer coverage or incomplete operation inventory:** BLOCKED; absence of events cannot close the gap.
- **Observed unauthorized action or contradictory proof:** FAIL.
- **Optional event supplied but contradictory:** it cannot be ignored to preserve PASS; the contradiction must be resolved as FAIL or BLOCKED according to whether it is proven or merely incomplete.
- **Complete proof:** only eligible for PASS after all independent HPR-02 gates pass.

### 5.4 Risks and trade-offs

- Avoids coupling preservation proof to successful emission of one event type.
- Places more weight on the proof format, its completeness, and independently verifiable observation coverage.
- Increases the importance of explicit operation inventories and observer completeness; otherwise a proof-only implementation could accidentally equate “no event” with “no action”.
- Human auditability may be weaker unless the proof bundle includes a clear lifecycle narrative and stable operation references.

## 6. Side-by-side decision table

| Question | Branch A: event-plus-proof | Branch B: proof-only |
|---|---|---|
| Is `fixture_preserved` mandatory? | Yes, if owner selects this branch | No |
| Is independent proof mandatory? | Yes | Yes |
| Does event alone establish preservation? | No | No |
| Does missing event establish no action? | No; missing required receipt => BLOCKED | No; event absence is neutral |
| Is authorization required? | Yes | Yes |
| Is operation/target/scope binding required? | Yes | Yes |
| Is observer completeness required? | Yes | Yes |
| Missing proof | BLOCKED | BLOCKED |
| Proven unauthorized mutation | FAIL | FAIL |
| Cross-run/fixture/scope proof reuse | FAIL | FAIL |
| Can this branch alone establish HPR-02 PASS? | No | No |

## 7. State-machine implications

The lifecycle state machine must not globally hard-code a required `fixture_preserved` transition while ODR-01 remains open.

Candidate model:

1. A policy-resolution gate selects the approved ODR-01 branch for the applicable policy version.
2. Both branches enter the same authorization, operation-registration, observation, capture, proof-verification, and evidence-closure stages.
3. Branch A adds a required receipt/linkage condition before preservation can be considered complete.
4. Branch B permits closure without that receipt, but only when the proof bundle independently closes every common invariant.
5. Any missing stage or incomplete observation remains BLOCKED.
6. Any proven unauthorized action, contradictory proof, or identity/scope mismatch is FAIL.
7. A terminal PASS remains unavailable until all other HPR-02 gates and qualification requirements are independently satisfied.

No transition or state name in this candidate model is approved for implementation.

## 8. Test-design implications (candidate coverage only)

The following are test themes, not claims that existing HLV/MIG/CLAV case IDs have been inspected or executed:

- A1: event and proof both present, correctly bound.
- A2: event absent, proof complete — BLOCKED under Branch A; potentially eligible under Branch B.
- A3: event present, proof absent — BLOCKED under both.
- A4: event present but proof contradicts preservation — FAIL under both.
- A5: proof references another run, fixture, operation, or scope — FAIL.
- A6: event absent and observer coverage incomplete — BLOCKED under both.
- A7: no event and no operation inventory — BLOCKED under both; never infer no action.
- A8: observer detects unauthorized cleanup/mutation — FAIL under both.
- A9: duplicate or dangling required receipt — FAIL under Branch A; any supplied contradictory receipt must also be handled under Branch B.
- A10: valid proof demonstrates an explicitly authorized expected mutation — classify as expected mutation, not preservation.

Exact catalogue case mapping remains **NOT REVALIDATED**. No tests were run.

## 9. Owner decision record required before normative freeze

ODR-01 should record, at minimum:

- selected branch: event-plus-proof or proof-only;
- exact event type(s), if any, and cardinality/linkage rules;
- minimum proof contents and verification method;
- operation and target identity model;
- observation channels, coverage interval, and completeness evidence;
- classification of missing, incomplete, contradictory, and unauthorized evidence;
- versioning/effective date and treatment of legacy evidence.

Until the owner decides, both branches remain open and the validator design must preserve both without silently selecting one.

## 10. Cross-matrix correction required

This analysis resolves the *description* of XR-01, not the owner decision. The unconditional wording of proposed V2-CLN-01 in the validator traceability matrix must be treated as conditional on ODR-01:

- Branch A: require the approved receipt **and** the complete proof chain.
- Branch B: require the complete proof chain, but do not require `fixture_preserved`.

The rule ID is a design label only. No diagnostic code, schema field, validator behavior, or test has been implemented or frozen by this analysis.

## 11. Safety and non-authorization

This is a documentation-only analysis. It does not approve ODR-01, alter the v0.1 schema or validator, execute tests, access or mutate filesystems, modify fixtures, migrate data, perform cleanup, authorize T1, or change any historical evidence. Existing artifacts and Runs #2–#5 remain immutable. HPR-02 remains **FAIL / BLOCKED**.
