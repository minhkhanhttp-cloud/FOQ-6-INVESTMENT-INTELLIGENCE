# HPR-02 v1.1 — Owner Decision Consolidation & Normative Conflict Resolution

**Status:** Non-normative owner-review package. No owner decision is accepted by this document.
**Overall disposition:** HPR-02 remains FAIL / BLOCKED. Implementation authorization: NOT GRANTED.
**Mode:** Documentation-only consolidation; no schema, validator, runtime, workflow, test, migration, filesystem, fixture, updater, installer, uninstaller, cleanup or qualification activity.
**Preservation:** Do not modify main, PR #64–#83, Runs #2–#5 or any existing evidence.

## 1. Purpose and authority boundary

This document consolidates the nine ODR decisions in PR #76 and reconciles them with NDP-01..08, the v0.2 contract draft in PR #75, the lifecycle blueprint in PR #72, the validator gap audit in PR #73, and the NDP consistency review in PR #82.

It is a decision-support artifact, not an approval record. Recommendations below are not selections. Every ODR remains OPEN until the repository owner records an explicit decision, revision, rationale, approver, date, affected scope and compatibility impact in the authoritative register.

No silence, merge, draft completion, test catalogue, or recommendation shall be interpreted as consent.

## 2. Consolidated disposition

| ID | Decision | Recommended option for owner review | Blocking dependency | Status |
|---|---|---|---|---|
| ODR-01 | Preservation event vs proof | A — proof mandatory; event mandatory as a reference-only assertion | Preservation proof identity and ODR-09 fixture semantics | OPEN |
| ODR-02 | Durability tiers/failure models | D — multiple declared tiers; default only to proven process-visible read-back | Platform/failure-model qualification | OPEN |
| ODR-03 | Action vocabulary/discovery | B — typed Action Observation plus independent operation journal | Trusted journal source and completeness model | OPEN |
| ODR-04 | Canonical JSON | A — RFC 8785 JCS with pinned conforming implementation after conformance review | Runtime/library compatibility and test vectors | OPEN |
| ODR-05 | Scope serialization/digest | C — structured scope plus recomputed, domain-separated digest | ODR-04 | OPEN |
| ODR-06 | Zero obligations/zero required tests | C — complete empty inventory plus explicit no-obligation declaration and rationale | Plan completeness semantics | OPEN |
| ODR-07 | Post-finalization telemetry | B — separate out-of-band, non-dispositive telemetry package | ODR-02/03/04/05/06/08 and receipt boundary | OPEN |
| ODR-08 | Decision supersession | A — immutable decision; no supersession in v0.2.0 | Operator workflow; obligation cardinality | OPEN |
| ODR-09 | Mutable fixture expected changes | C — separate immutable/preservation and mutable/expected-transition classes | Fixture policy and comparison semantics | OPEN |

The recommended options are conservative design proposals. They do not become normative until owner acceptance.

## 3. Normative conflict resolution proposals

### CR-01 — NDP-01: test requiredness is contract alignment only

PR #67 v0.1 already contains required Test Case field `test_requirement` with `required` / `optional` values, and the inspected validator consumes it. PR #73 and PR #82 confirm this.

**Proposed resolution:** align the normative contract with the existing field and validator semantics. Do not add a duplicate field, alter the v0.1 schema, or reinterpret historical v0.1 records.

Owner decision: ACCEPT / REJECT / DEFER — OPEN.

### CR-02 — NDP-02 and NDP-03: separate obligation, decision, operation and scope

The terms must not be conflated:
- `obligation_id`: one obligation declared in the frozen approved plan;
- `decision_id`: one decision record made for that obligation;
- `operation_id`: one planned typed operation;
- `scope`: exact approved target set and allowed effects, represented structurally and bound to a digest;
- `action_observation_id`: one observed operation record;
- `journal_entry_id`: corresponding independent execution-journal record, where ODR-03 B is adopted.

**Proposed cardinality for v0.2.0:** each obligation has exactly one immutable decision; each decision binds one obligation, one planned operation and one exact scope. An obligation may have zero or more observed action records only where the operation contract permits it; every observed action must bind the same obligation, decision, operation and scope. The contract must define whether one operation may contain multiple low-level observations without weakening attribution.

**Proposed supersession resolution:** ODR-08 A — no supersession in v0.2.0. A mistaken decision blocks/cancels the affected run through an explicitly specified safe path; it is not overwritten. A later run/obligation receives a new identity. Do not implement cancellation semantics until separately specified and approved.

**Classification:** missing required decision or evidence = BLOCKED; duplicate/conflicting decisions, mismatched identity, action after refusal, or out-of-scope action = FAIL.

Owner decisions: ODR-03 and ODR-08 — OPEN.

### CR-03 — NDP-04 and NDP-05: proof, event and disposition are distinct

Three different concepts must remain separate:
1. Sentinel Capture: observed before/after state plus provenance.
2. Preservation Proof: structured comparison binding exact capture IDs, fixture identity, obligation/decision and expected-state policy.
3. Lifecycle event: chronology/assertion that references a proof; never the proof itself.

**ODR-01 recommendation A:** require both proof and a reference-only `fixture_preserved` event for each required preservation obligation. The validator must independently validate the proof. Event without valid proof cannot pass.

**ODR-05 disposition alignment:** freeze explicit dispositions and preconditions:
- `preserved`: valid preservation proof for every required protected object;
- `not_applicable`: frozen plan has a complete inventory and explicitly declares no applicable preservation/cleanup obligation, with rationale/approval;
- `separately_authorized`: distinct authorization with exact scope and separately defined expected outcome; cannot reclassify protected user data as disposable.

A missing inventory is never `not_applicable`. Refusal is never preservation proof.

Owner decisions ODR-01 and disposition vocabulary under NDP-05 — OPEN.

### CR-04 — NDP-06: durability claims are bounded by observed failure model

**ODR-02 recommendation D:** allow multiple named evidence durability tiers, with the lowest tier only as the default where its evidence is actually present. Candidate tier A is process-visible read-back after writer close in the same running environment; it does not establish host-crash or power-loss durability.

For every tier, the normative contract must state:
- failure model and excluded failures;
- supported platform/filesystem/storage matrix;
- required write, flush/sync and directory-entry operations, where applicable;
- read-back procedure and independent verifier;
- artifact identity, byte length, digest, writer/tool/platform identity;
- limitations and test evidence.

Do not claim host-crash or power-loss guarantees from ordinary CI upload, close, checksum, or a generic sync call. A tier claim above the proven level is BLOCKED; contradictory bytes or digest is FAIL.

Owner decision ODR-02 — OPEN. No library or storage choice is implied.

### CR-05 — ODR-04 and ODR-05: canonicalization and scope digest

**ODR-04 recommendation A:** evaluate RFC 8785 JCS with a pinned, conforming implementation. Before selection, require duplicate-key rejection, Unicode and numeric edge-case review, null/absent handling, cross-implementation test vectors, dependency integrity and supported-runtime review.

**ODR-05 recommendation C:** retain a versioned structured scope object and its digest; recompute the digest from the structured object. Include schema version and domain separation. Authorization and Action Observation must bind the same recomputed digest. No wildcard, implicit recursive expansion, or ambiguous path expression.

Dependency: ODR-04 must be ACCEPTED and its compatibility criteria met before ODR-05 can be finalized. Neither decision is approved here.

Owner decisions ODR-04 and ODR-05 — OPEN.

### CR-06 — ODR-06: distinguish zero obligations from missing inventory

**Recommendation C:** require a complete, frozen plan inventory with an empty obligations array, plus explicit `no_cleanup_obligations` declaration, rationale and approval reference. Bind it to plan identity/digest.

A zero-required-test count is a separate fact and does not imply zero cleanup obligations. A zero-obligation plan does not automatically produce PASS. Any discovered unplanned obligation blocks or fails according to the approved rule; it must not be silently appended.

Missing inventory or empty inventory without completeness proof = BLOCKED.

Owner decision ODR-06 — OPEN.

### CR-07 — NDP-07: resolve finalization and telemetry conflict

There is a direct conflict among the current proposals:
- PR #72 says no event after FINALIZED in the same run.
- PR #71 prohibits later dispositive events.
- PR #75 contemplates separately identified non-dispositive telemetry outside the finalized inventory.

**Recommendation ODR-07 B:** the finalized evidence package is immutable and closed at its receipt boundary. No subsequent record may supplement or alter dispositive evidence, result classification, decision history, captures, action observations, flush results or assertions. Operational telemetry, if needed, must be stored outside the finalized package with its own stream/package identity and must never be referenced as dispositive evidence.

Required contract details:
- exact package and stream identities;
- boundary and sequence namespace;
- explicit non-dispositive classification;
- separate storage and retention identity;
- no references from telemetry into dispositive result calculation;
- validator behavior for attempted post-finalization evidence mutation.

Do not allow an in-package telemetry trailer in v0.2.0 under this recommendation. Reconcile PR #71, #72, #75, #78, #79 and #80 after owner choice.

Owner decision ODR-07 — OPEN.

### CR-08 — NDP-08: acyclic closure and receipt protocol

The design direction may remain a two-stage closure, but protocol details are not yet approved:

1. Freeze the complete pre-finalization evidence inventory and exact boundary.
2. Validate and persist the pre-finalization manifest.
3. Create one finalization receipt binding run identity, manifest digest, boundary and approved digest profile.
4. Derive Final Result from validated evidence and reference the manifest and receipt.

This avoids a circular dependency. It does not resolve atomic commit/recovery, receipt identity, retry identity, idempotency, crash windows or canonical byte representation. These depend on ODR-02, ODR-04, ODR-05, ODR-06, ODR-07 and ODR-08. Do not silently fill these gaps.

Owner decision on NDP-08 and ODR-07 dependencies — OPEN.

### CR-09 — ODR-09: separate preservation from expected mutation

**Recommendation C:** immutable/observe-only fixtures require preservation proof; mutable fixtures require a distinct mutation authorization and expected-outcome proof. A successful expected mutation must never be labelled `preserved`.

Every mutable object requires a plan-declared exact allowed operation and expected post-state, bound to fixture identity and authorization scope. Missing expected-state proof = BLOCKED; observed out-of-policy mutation = FAIL.

Owner decision ODR-09 — OPEN.

## 4. Dependency closure order

The minimum decision dependency graph is:

`ODR-04 → ODR-05`

`ODR-03 + ODR-08 + ODR-06 → decision/action/obligation contract`

`ODR-01 + ODR-09 → preservation and fixture outcome contract`

`ODR-02 + ODR-03 + ODR-04 + ODR-05 + ODR-06 + ODR-08 → ODR-07 receipt/finalization policy`

`ODR-01..09 accepted or safely deferred → normative v0.2 contract freeze`

This is a proposed partial order, not a certified DAG. A machine-readable typed graph and cycle/dangling-edge audit are still required. Any deferred decision must specify a safe behavior that cannot yield PASS where the unresolved behavior matters.

## 5. Decision acceptance protocol

For each ODR and NDP decision, the authoritative register must record:
- ID and decision revision;
- exact selected option or explicit REJECTED/DEFERRED status;
- rationale and rejected alternatives;
- affected contract clauses, schema records, validator rules, evidence artifacts and adversarial test IDs;
- compatibility/migration impact;
- approver identity and approval date;
- source document revision/hash;
- status and effective scope.

A decision is ACCEPTED only when the owner explicitly records it. A recommendation in this document, a PR merge, or a review comment is not automatically acceptance unless the owner expressly identifies it as the decision record.

## 6. Implementation and approval gates

The following remain separate, conjunctive gates:

1. **Owner decision gate:** all blocking ODR/NDP choices explicitly accepted or safely deferred.
2. **Normative contract gate:** one reconciled contract; no unresolved semantic conflict.
3. **Dependency gate:** typed graph checked for cycles, missing edges, dangling nodes and false approval dependencies.
4. **Traceability gate:** every normative clause maps to schema/rule, evidence and adversarial tests.
5. **Implementation authorization gate:** separate explicit scope, data-preservation plan, backup/restore plan and least-privilege authorization.
6. **Qualification gate:** tests are actually executed against identified revisions with retained evidence.
7. **Production gate:** production path independently qualifies against the threat model.

No gate is passed by document completion alone. No implementation, migration, filesystem/fixture activity, cleanup or production qualification is authorized by this document.

## 7. Current disposition

- ODR-01..ODR-09: **OPEN**.
- NDP-01..NDP-08: **not owner-approved**.
- Normative v0.2 contract: **NOT FROZEN**.
- Dependency graph: **NOT CERTIFIED**.
- Implementation: **NOT AUTHORIZED**.
- Qualification: **NOT RUN / NOT PASSED**.
- HPR-02: **FAIL / BLOCKED**.

Next safe step is owner review of this consolidated decision package. After explicit decisions are recorded, produce a single normative conflict-resolution revision and rerun the cross-document closure audit. Do not start implementation before those gates close.
