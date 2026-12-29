# HPR-02 Owner Decision Register v0.1

**Status:** decision register for owner review; all decisions below remain OPEN until explicitly accepted.  
**Scope:** design decisions required to approve the HPR-02 evidence contract v0.2.0.  
**Related proposals:** PR #69–#75, especially #71–#75.

## 1. Purpose and decision control

This register converts unresolved normative choices into individually reviewable decisions. It is not itself approval. No option becomes binding merely because it is listed first or described as recommended.

Each decision MUST be recorded with:
- stable decision ID and revision;
- selected option (or explicit defer/reject);
- rationale and known trade-offs;
- affected contract sections, schema records, validator rules, and acceptance tests;
- approver and approval date;
- compatibility/migration impact;
- status: OPEN, ACCEPTED, REJECTED, or DEFERRED.

A decision that changes after acceptance MUST receive a new revision and impact assessment. It MUST NOT silently rewrite historical evidence or v0.1.0 semantics.

## 2. Decision summary

| ID | Decision | Status | Blocks |
|---|---|---|---|
| ODR-01 | Preservation event versus proof record | OPEN | Event schema, preservation validator |
| ODR-02 | Durability tiers and failure models | OPEN | Flush schema, PASS criteria |
| ODR-03 | Action vocabulary and action discovery | PARTIALLY ACCEPTED — O3D-03 Option B; vocabulary/coverage details OPEN | Action schema, refusal/scope enforcement |
| ODR-04 | Canonical JSON and canonicalization library | OPEN | All content digests and deterministic validation |
| ODR-05 | Scope digest serialization | OPEN | Authorization binding and scope comparison |
| ODR-06 | Zero-obligation / zero-required-test representation | PARTIALLY ACCEPTED — O6D-01; zero-required-test semantics OPEN | Plan completeness and aggregation |
| ODR-07 | Post-finalization telemetry policy | OPEN | Terminality and evidence closure |
| ODR-08 | Decision supersession policy | OPEN | Exactly-one-effective-decision invariant |
| ODR-09 | Mutable fixture expected-change semantics | OPEN | Sentinel comparison and preservation result |

## 3. Decision records

### ODR-01 — Is a distinct `fixture_preserved` event mandatory?

**Question:** Must each required preservation claim include a distinct event, in addition to a structured Preservation Proof that binds the before/after captures?

**Options**
- **A — Event and proof both mandatory.** The event is a lifecycle assertion and MUST reference the exact proof ID. The proof contains the substantive evidence.
- **B — Proof mandatory; event optional.** The proof is authoritative; an event may be emitted for chronology but cannot substitute for proof.
- **C — Sentinel comparison alone.** A valid before/after comparison may establish preservation without a separate proof record or event.

**Trade-offs**
- A improves explicit event traceability but duplicates a claim and creates a consistency invariant.
- B separates chronology from evidence and minimizes redundant assertion semantics.
- C is the smallest record model but makes decision/action linkage and audit narrative harder to inspect.

**Recommended for review:** A, provided the event is only a reference-bearing assertion and never treated as proof by itself.

**Acceptance criteria**
1. Every required preservation obligation resolves to exact before/after capture IDs.
2. A missing proof or invalid capture linkage cannot PASS.
3. If A is selected, missing event or event/proof mismatch cannot PASS.
4. An event without a valid proof cannot PASS.
5. HLV preservation-linkage cases and CLAV preservation cases have unambiguous expected outcomes.

**Blocks:** Event vocabulary, Preservation Proof schema, validator linkage rules.

### ODR-02 — What durability tiers may evidence claim?

**Question:** Which storage failure models must be supported, and what observations are sufficient for each tier?

**Options**
- **A — Process-visible read-back only.** Evidence is readable and digest-matching after writer close/read-back in the same running environment. No crash or power-loss claim.
- **B — Host-crash durability.** A defined flush/sync protocol and read-back after a controlled process/host restart establish the stated host-crash model. The exact supported filesystem/platform matrix must be specified.
- **C — Power-loss durability.** Requires platform-specific guarantees and a test/failure model that justifies survival of power interruption. This MUST NOT be inferred from ordinary CI success or a generic fsync call.
- **D — Multiple declared tiers.** Each artifact declares the minimum tier required by its evidence class; validator checks the tier-specific proof.

**Trade-offs**
- A is portable and modest but supports only a narrow claim.
- B offers stronger guarantees with platform-specific qualification cost.
- C is strongest but difficult to establish and cannot be claimed generically.
- D is expressive but requires explicit tier policy and compatibility rules.

**Recommended for review:** D, with A as the default minimum tier until a specific stronger tier is approved and independently qualified. No power-loss claim without platform-specific evidence.

**Acceptance criteria**
1. Each tier has a named failure model, required operations, observable evidence, and limitations.
2. A declared tier above the evidence level produces BLOCKED, not PASS.
3. Read-back digest/length mismatch produces FAIL.
4. CI artifact upload and writer close are never equated with power-loss durability.
5. Platform support is explicit and versioned.

**Blocks:** Flush record, validator, platform acceptance matrix, PASS criteria.

### ODR-03 — How are cleanup actions represented and detected?

**Question:** What typed action vocabulary is authoritative, and how can the validator detect a cleanup action that lacks a decision binding?

**Options**
- **A — Closed typed event vocabulary.** Every protected operation is represented by a versioned allow-listed Action Observation. Instrumentation is responsible for observing all protected operations.
- **B — Typed event plus independent operation journal.** Action Observations are cross-checked against a separate operation journal or trusted execution trace.
- **C — Adapter-specific observation contracts.** Each executor/provider supplies a declared observation adapter and completeness statement; the validator checks its signed/identified output.

**Trade-offs**
- A is simplest but completeness depends on trustworthy instrumentation.
- B provides stronger cross-checking but adds a second evidence source.
- C is extensible but increases provider-specific qualification burden.

**Recommended for review:** B for high-assurance cleanup qualification; A may be acceptable for synthetic in-memory validator tests only.

**Acceptance criteria**
1. Every action type has stable ID, schema, scope semantics, and version.
2. Unknown action types cannot be treated as success.
3. An action without obligation/decision binding or outside authorized scope is FAIL when observed.
4. The contract states what establishes observation completeness; absence of an event alone cannot prove no action occurred.
5. Refusal plus attributed action is FAIL.

**Blocks:** Action Observation schema, observation provenance, negative tests.


#### ODR-03 linked subdecision O3D-01 — Applicability and complete-empty policy

**Status: ACCEPTED — OPTION C (TIERED + CAPABILITY-BASED DECLARATION).**

**Owner decision:** The project owner explicitly selected Option C in the ChatGPT project conversation on 2026-12-27 (Asia/Ho_Chi_Minh). The selection adopts the policy described in PR #141, subject to the boundaries below.

**Accepted policy**
1. Each test declares its environment tier and protected-operation capability/applicability separately in its frozen test plan.
2. Schema-only T0 may declare complete-empty only through an explicit, immutable, plan-bound declaration establishing that no protected operation is modeled or invoked.
3. Synthetic lifecycle T0 must enumerate the protected-operation obligations modeled by the test and provide the corresponding synthetic decision/action/observation evidence. Its claims remain limited to in-memory validator semantics.
4. T1/T2/T3 lifecycle-capable tests must enumerate applicable protected operations and provide evidence appropriate to the actual execution boundary; higher-tier claims require their own platform evidence.
5. T4 production activity remains subject to separate production authorization and evidence.
6. Missing, ambiguous, incomplete, or unbound applicability/inventory evidence is BLOCKED. A positively established prohibited or unauthorized operation is FAIL.
7. Complete-empty closes only the applicability/inventory question; it does not independently establish PASS or authorize any real operation.

**Rejected alternatives:** O3D-01 Option A (universal inventory declaration for every run) and Option B (lifecycle-only declaration without the tiered capability model) were not selected.

**Decision boundary and unresolved dependencies**
- This acceptance resolves O3D-01 only. ODR-03 remains OPEN because action vocabulary, protected-operation discovery/inventory authority, and observation-completeness architecture remain unresolved.
- ODR-06 remains OPEN. This decision establishes the applicability policy but does not settle the final field-level representation, rationale/approval fields, canonicalization, or zero-obligation schema.
- O3D-02..O3D-07 remain OPEN.
- No PR #64 normative contract, PR #67 schema/validator, tests, runtime, workflow, installer/updater/uninstaller, filesystem, fixture, cleanup, T1/T2/T3/T4 or qualification implementation is approved by this decision.
- No PR merge, Phase A/B transition, or HPR-02 gate transition is authorized.

**Required follow-through:** Reconcile the accepted applicability policy into the normative contract and decision crosswalk through a separate reviewed documentation change. Any schema/validator/test implementation requires its own explicit scope authorization after dependent decisions and normative authority are resolved.

**Provenance:** This record transcribes the project owner's explicit selection in the project conversation. It records the approval as communicated; it is not independent evidence of an external governance identity-verification process.



### ODR-03 linked subdecision O3D-03 — Action discovery and observation architecture

**Status: ACCEPTED — OPTION B (TYPED ACTION OBSERVATION + INDEPENDENT OPERATION JOURNAL).**

**Owner decision:** The project owner selected Option B in the FOQ-6 project conversation on 2026-12-29 (Asia/Ho_Chi_Minh). The stated rationale was: “Chọn B vì cần đối chiếu Action Observation với nguồn ghi nhận thao tác độc lập để phát hiện operation bị bỏ sót.”

**Accepted architectural direction**
1. Protected operations MUST be represented by typed, versioned Action Observation records.
2. Action Observations MUST be cross-checked against a separate operation journal or trusted execution trace that is independently collected from the Action Observation instrumentation.
3. The selected architecture is intended to detect operations present in the independent journal but missing from Action Observations, as well as unbound, mismatched, duplicated, reordered, or out-of-scope evidence.
4. The independent journal is a second evidence source, not an automatic truth oracle. Its provenance, trust boundary, coverage, integrity, retention, and failure modes MUST be established before it can support a completeness claim.
5. Absence of an Action Observation alone MUST NOT prove that no protected operation occurred. An empty or silent journal likewise cannot prove completeness unless its coverage and collection health are independently established.
6. Any synthetic/in-memory journal used at T0 MUST be explicitly identified as synthetic and can support only the corresponding validator/model semantics; it MUST NOT be represented as real OS/process observation or higher-tier evidence.
7. A positively observed prohibited, unauthorized, unbound, or out-of-scope protected operation is FAIL. Missing, lossy, unverifiable, unsupported, or incomplete observation evidence is BLOCKED unless a prohibited operation is positively established.

**Alternatives not selected**
- Option A — closed typed Action Observation vocabulary with completeness dependent on a single instrumentation path.
- Option C — adapter-specific observation contracts as the primary architecture. Adapter-specific evidence may be considered later as a transport/provider implementation detail only if it satisfies the accepted independent-source requirement; this decision does not select or approve that design.

**Required design constraints before normative adoption**
1. Define the action vocabulary: stable action type IDs, schema/version, actor class, target/effect semantics, and permitted/prohibited/conditional classification.
2. Define journal source identity and independence: collection mechanism, trust/privilege boundary, provenance, tamper resistance, and why it does not share the same failure mode as the Action Observation emitter.
3. Define correlation: stable run/test/fixture/operation/obligation/decision identifiers, causal ordering, duplicate handling, clock assumptions, and reconciliation rules.
4. Define completeness coverage: monitored boundary, start/stop interval, supported operation classes, blind spots, dropped records, overflow, buffering, shutdown, and collector failure.
5. Define deterministic outcomes for journal-only operations, event-only observations, mismatched identities/scopes, duplicate/reordered records, unknown operation types, and incomplete intervals.
6. Provide a threat model and adversarial acceptance catalogue covering suppressed, omitted, forged, altered, duplicated, reordered, truncated, and unavailable observations.
7. Demonstrate the independent source detects a protected operation lacking a matching decision; obtain independent review of that demonstration and its limits.

**Decision boundary and unresolved items**
- This decision selects the architecture direction only. It does not define or approve a concrete journal technology, OS API, provider, adapter, trust root, signing scheme, event schema, correlation algorithm, coverage guarantee, diagnostic code, or durability tier.
- ODR-03 is PARTIALLY ACCEPTED. Exact action vocabulary, discovery authority, independent-source qualification, observation coverage/completeness, and final classification details remain OPEN until the above design constraints are specified and reconciled.
- O3D-01 Option C remains accepted for tier/capability applicability; O6D-01 Option C remains accepted for zero-obligation representation. Neither substitutes for independent operation observation.
- O3D-02, O3D-04, O3D-05, O3D-06 and the ODR-01/02/04/05/07/08/09 dependencies remain OPEN.
- No PR #64 normative amendment, PR #67 schema/validator/test change, runtime, workflow, instrumentation, journal collector, adapter, filesystem, fixture, cleanup, T1/T2/T3/T4, or qualification implementation is authorized.
- No PR merge or HPR-02 / Phase A / Phase B gate transition is authorized.

**Provenance:** This record transcribes the project owner's explicit Option B selection and rationale in the FOQ-6 project conversation. It records the decision as communicated and is not independent evidence of an external governance identity-verification process.

### ODR-04 — Which canonical JSON algorithm and library are pinned?

**Question:** Which formal canonicalization specification and implementation version define the exact bytes used for record and manifest digests?

**Options**
- **A — RFC 8785 JSON Canonicalization Scheme (JCS), with a pinned conforming implementation.**
- **B — A repository-defined canonical JSON profile, fully specified and versioned.**
- **C — Another formally specified canonicalization standard, selected with documented interoperability evidence.**

**Trade-offs**
- A benefits from a published standard but requires checking its number/Unicode constraints and library conformance.
- B allows tailored constraints but creates long-term maintenance and cross-language compatibility responsibility.
- C may fit a specific implementation ecosystem but requires explicit justification and independent test vectors.

**Recommended for review:** A, subject to a compatibility spike demonstrating library conformance, duplicate-key rejection, Unicode behavior, numeric handling, and stable test vectors. This is a proposal, not a selection.

**Acceptance criteria**
1. Standard and exact version are named.
2. Library, version, supported runtime, and dependency integrity are pinned.
3. Duplicate JSON object keys are rejected before canonicalization.
4. Test vectors cover key ordering, Unicode, escaping, numeric edge cases, null/absent distinctions, and malformed inputs.
5. Independent implementations produce identical canonical bytes and digests for the approved vectors.

**Blocks:** Every digest-bearing schema and deterministic validator implementation.

### ODR-05 — How is authorization scope serialized and hashed?

**Question:** Which exact fields define operation scope, and how is scope digest calculated so authorization cannot be widened or ambiguously interpreted?

**Options**
- **A — Canonical structured scope object.** A versioned object includes operation type, fixture identity, root identity, target object set, allowed effects, exclusions, and policy reference; canonicalized using ODR-04.
- **B — Explicit normalized scope string.** A rigorously specified grammar represents scope and is hashed as UTF-8 bytes.
- **C — Both structured scope and canonical digest.** Store the structured object for inspection and its digest for compact binding; validator recomputes the digest.

**Trade-offs**
- A is readable and machine-checkable.
- B is compact but grammar evolution and parser ambiguity need careful control.
- C provides inspectability plus integrity, at the cost of duplicated representation and consistency checks.

**Recommended for review:** C, with the digest always recomputed from the structured scope. Scope MUST be exact; wildcards or implicit recursive expansion are prohibited unless an approved typed policy defines their bounded semantics.

**Acceptance criteria**
1. Scope fields and normalization rules are versioned.
2. The digest includes the scope schema/version and domain separation.
3. Authorization and Action Observation reference the same recomputed scope digest.
4. Missing, extra, or altered scope fields cannot be silently ignored.
5. Any path-like scope representation is normalized and constrained without performing filesystem operations during pure validator tests.

**Blocks:** Decision schema, Action Observation schema, authorization enforcement.

### ODR-06 — How is a valid zero-obligation plan represented?

**Question:** How can a run prove that no cleanup obligations exist, rather than simply omitting the obligation inventory?

**Options**
- **A — Explicit complete empty inventory.** Plan includes inventory state `complete` and an empty obligations array, plus a plan identity/digest.
- **B — Explicit no-obligation declaration.** Plan carries a typed `no_cleanup_obligations` declaration, rationale, and approval reference.
- **C — Both.** A complete empty inventory plus explicit declaration and rationale.

**Trade-offs**
- A is machine-simple but may not capture why no obligations apply.
- B records intent but needs a completeness proof for the plan inventory.
- C is strongest but duplicates related assertions.

**Recommended for review:** C for high-assurance runs; A may be sufficient for lower-risk synthetic tests if the approved plan schema proves inventory completeness.

**Acceptance criteria**
1. Missing inventory is BLOCKED.
2. Empty inventory without explicit completeness is BLOCKED.
3. A valid zero-obligation plan is distinguishable from an omitted inventory.
4. A zero-required-test run is not automatically PASS; plan validity and test intent must still be established.
5. Any obligation discovered during execution but absent from the frozen plan is classified according to a deterministic invariant, not silently appended.

**Blocks:** Plan schema, obligation completeness validator, aggregate result rules.

### ODR-06 linked subdecision O6D-01 — Zero-obligation representation

**Status: ACCEPTED — OPTION C (COMPLETE-EMPTY INVENTORY + EXPLICIT DECLARATION).**

**Owner decision:** The project owner selected Option C in the FOQ-6 project conversation on 2026-12-29 (Asia/Ho_Chi_Minh), with the following refinements: approval reference = frozen test plan; rationale = required.

**Accepted semantics**
1. A valid zero-obligation plan MUST carry an explicitly complete inventory with an empty `obligations` array.
2. It MUST also carry a typed `no_cleanup_obligations` declaration.
3. A non-empty, substantive rationale is mandatory and MUST explain why no protected cleanup operation is modeled or applicable for the declared test tier/capability.
4. The declaration's approval reference MUST resolve to the approved frozen qualification test plan, using a stable plan identity/version/section locator. It does not require a separate Owner approval for each run.
5. The declaration and inventory MUST bind to the same frozen plan snapshot and must not contradict the plan's tier, capability/applicability, or operation scope.
6. Plan identity/digest binding is supplied by the immutable plan snapshot and its run-manifest reference. The approval locator MUST NOT create a self-referential digest if the declaration is embedded in that plan.
7. An omitted inventory, an empty inventory without explicit completeness, a missing declaration, missing rationale, unresolved approval reference, or inconsistent plan binding is BLOCKED.
8. A positively established prohibited or unauthorized operation is FAIL. Complete-empty does not itself establish PASS or authorize any operation.
9. An operation discovered during execution but absent from the frozen plan MUST NOT be silently appended or ignored. Its classification remains subject to the ODR-03 observation/discovery contract and the accepted O3D-01 failure boundary.

**Alternatives not selected**
- Option A — complete-empty inventory without an explicit declaration.
- Option B — explicit declaration without a complete-empty inventory.

**Decision boundary and unresolved items**
- This acceptance resolves the zero-obligation representation choice only.
- ODR-06's separate zero-required-test authorization and suite-aggregation semantics remain OPEN; this decision does not authorize a zero-required-test PASS.
- ODR-03 remains OPEN for action vocabulary, independent discovery/inventory authority, and observation completeness.
- ODR-04 and ODR-05 remain OPEN; exact canonicalization and scope-digest semantics are not selected here.
- ODR-07 remains OPEN for finalization and evidence-closure semantics.
- No PR #64 normative amendment, PR #67 schema/validator/test change, runtime, workflow, filesystem, fixture, cleanup, T1/T2/T3/T4, or qualification implementation is authorized.
- No PR merge or HPR-02 / Phase A / Phase B gate transition is authorized.

**Required follow-through**
1. Reconcile the accepted semantics into the normative contract only after normative authority and dependent decision conflicts are resolved.
2. Define the plan locator and digest-binding rules without circularity.
3. Produce positive and negative semantic examples for complete-empty, omitted inventory, missing rationale, invalid plan reference, contradictory capability, and unexpected operation.
4. Keep schema/validator implementation separately gated and unauthorized.

**Provenance:** This record transcribes the project owner's explicit selection in the project conversation. It records the approval as communicated and is not independent evidence of an external governance identity-verification process.

### ODR-07 — What may be recorded after finalization?

**Question:** Does finalization prohibit all subsequent events, or only dispositive evidence mutations?

**Options**
- **A — Strict terminality.** No record may follow the finalization receipt in the run's evidence stream.
- **B — Dispositive terminality.** No later record may change or supplement evidence used for classification; separately stored operational telemetry may exist outside the finalized evidence package.
- **C — Explicit non-dispositive trailer.** A narrowly defined, signed/identified telemetry trailer may follow, with strict type allow-list and exclusion from the evidence inventory and result calculation.

**Trade-offs**
- A is easiest to reason about and validate.
- B preserves operational observability without weakening evidence closure.
- C is flexible but creates a second stream and possible ambiguity if boundaries are unclear.

**Recommended for review:** B. Keep post-finalization telemetry outside the finalized package, with separate identity and storage, rather than permitting in-package trailing records.

**Acceptance criteria**
1. Finalization receipt binds the pre-finalization manifest digest and closure boundary.
2. No later record can alter decisions, captures, flush results, assertions, fault evidence, or aggregate result.
3. Any separate telemetry has a distinct stream/package identity and cannot be referenced as dispositive evidence.
4. Validator can distinguish an invalid post-finalization mutation from out-of-band telemetry.

**Blocks:** Event ordering, closure manifest, finalization validator.

### ODR-08 — Can a cleanup decision be superseded?

**Question:** Can an authorization/refusal be replaced before the protected action, and if so, how is there still exactly one effective decision?

**Options**
- **A — Immutable decision; no supersession.** A mistaken decision requires a new obligation/run or an explicit cancellation model defined separately.
- **B — Explicit supersession chain.** New decision references the prior decision, reason, actor, sequence, and scope; only the final valid decision is effective, and supersession is forbidden after action begins.
- **C — Revoke then re-decide.** A separate revocation record invalidates a decision before a new decision is accepted.

**Trade-offs**
- A is simplest and safest but may require restarting a run after operator error.
- B is auditable but adds chain validation and effective-decision resolution.
- C makes revocation explicit but adds another state transition and event type.

**Recommended for review:** A for v0.2.0 initial release. Avoid supersession complexity until a concrete workflow requires it.

**Acceptance criteria**
1. There is exactly one effective decision per obligation.
2. No decision can be changed retroactively after action observation.
3. If supersession is later supported, all prior decisions remain immutable and the chain is acyclic, complete, and scope-consistent.
4. Duplicate/conflicting decisions have deterministic FAIL/BLOCKED outcomes.

**Blocks:** Decision lifecycle, event vocabulary, state-machine validator.

### ODR-09 — How are expected mutations to mutable fixtures handled?

**Question:** How does the contract distinguish prohibited mutation of immutable/observe-only fixtures from expected mutation of explicitly mutable test fixtures?

**Options**
- **A — Preservation only.** Any required-preservation fixture must remain byte-identical; mutable fixtures are outside preservation claims.
- **B — Policy-aware expected-state comparison.** Plan defines allowed mutation policy and expected post-state; validator compares actual after-state to the approved expected state.
- **C — Separate fixture classes.** Immutable fixtures require preservation proof; mutable fixtures require mutation authorization and expected-outcome proof, each with separate result semantics.

**Trade-offs**
- A is simple but limits the contract's ability to test legitimate cleanup behavior.
- B is flexible but demands a deterministic expected-state model.
- C gives clearer semantics but introduces additional fixture/result classes.

**Recommended for review:** C. Never label an expected mutation as "preserved"; report it as an authorized expected transition with its own proof.

**Acceptance criteria**
1. Fixture policy is declared before execution and bound to fixture identity.
2. Immutable/observe-only objects cannot change without FAIL.
3. Mutable objects have exact allowed operation and expected post-state.
4. An authorized mutation is not mislabeled as preservation.
5. Missing policy or expected-state evidence is BLOCKED; observed out-of-policy mutation is FAIL.

**Blocks:** Sentinel object schema, mutation policy, comparison engine, acceptance tests.

## 4. Cross-decision dependency map

| Decision | Depends on | Must be settled before |
|---|---|---|
| ODR-01 | Preservation model, event vocabulary | Preservation schema and validator |
| ODR-02 | Platform support and failure model | Flush schema and PASS claims |
| ODR-03 | Executor observation capability | Action schema and refusal invariant |
| ODR-04 | Runtime/language support | Any digest-bearing implementation |
| ODR-05 | ODR-04, scope policy | Authorization and action linkage |
| ODR-06 | Plan model and completeness | Obligation inventory validator |
| ODR-07 | Manifest/finalization design | Terminal event validation |
| ODR-08 | Operator workflow and decision state machine | Effective-decision resolution |
| ODR-09 | Fixture classes and mutation policy | Sentinel comparison semantics |

ODR-04 MUST be decided before ODR-05 is finalized. ODR-01, ODR-02, ODR-03, ODR-06, ODR-07, ODR-08, and ODR-09 MUST be resolved before the v0.2 normative contract is frozen. Any deferred decision MUST have an explicit safe default that prevents PASS where the unresolved behavior matters.

## 5. Decision record template

For each decision, the owner should record:

- Decision ID/revision:
- Selected option:
- Status:
- Rationale:
- Rejected alternatives and reason:
- Required contract/schema changes:
- Required validator and acceptance tests:
- Migration/compatibility impact:
- Approver:
- Approval date:

An unanswered decision remains OPEN. A recommendation is not approval.

## 6. Implementation gate

No v0.2 schema, validator, runtime adapter, or qualification implementation is authorized by this register. Implementation may begin only after:
1. all blocking owner decisions are ACCEPTED or explicitly DEFERRED with safe behavior;
2. the normative contract is revised to reflect those decisions and approved;
3. the implementation scope and test boundary are separately authorized;
4. v0.1.0 and Runs #2–#5 are protected by immutable/read-only handling and verified backups for any future operation that could affect data.

Documentation and synthetic in-memory design work do not authorize filesystem or fixture tests.

## 7. Current disposition

All ODR items remain OPEN unless a linked subdecision is explicitly marked accepted above. O3D-01 is ACCEPTED — Option C. ODR-03 is PARTIALLY ACCEPTED through O3D-03 Option B; detailed vocabulary, source-independence qualification and observation-completeness semantics remain OPEN. ODR-06 is PARTIALLY ACCEPTED through O6D-01 for zero-obligation representation only; zero-required-test authorization and aggregation semantics remain OPEN. HPR-02 remains **FAIL / BLOCKED**. This register does not establish durability, preservation, action-observation completeness, or qualification PASS.
