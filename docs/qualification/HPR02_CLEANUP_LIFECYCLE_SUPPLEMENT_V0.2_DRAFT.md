# HPR-02 Cleanup Lifecycle Evidence Supplement v0.2.0 — DRAFT

**Document ID:** HPR02-CLEANUP-LIFECYCLE-SUPPLEMENT  
**Version:** 0.2.0-draft  
**Status:** REDLINE CANDIDATE; NO CLAUSE NORMATIVELY APPROVED  
**Authority architecture:** O3D-02 Option B — selected by owner  
**Scope:** Cleanup-decision, protected-operation, fixture-preservation, evidence-closure and finalization semantics for runs that explicitly declare this supplement version.  
**Not authorized:** schema/validator/runtime implementation, real cleanup, fixture mutation, T1/T2/T3/T4 execution, production deployment, HPR-02 PASS, release, or PR merge.

> v0.2.0 is a clause-level redline candidate prepared after review of v0.1.0. The owner's acceptance of Option B selected the document architecture only. It did not approve CLS-01..12, CLI-INV-01..10, or CLAV-01..25. This draft MUST NOT be treated as an implementation or PASS authority.

## 1. Purpose and governing boundaries

This supplement proposes cross-record evidence semantics for cleanup lifecycle qualification. It is additive and subordinate to stricter applicable source requirements.

It does not define or authorize:
- HPR-02 parent-directory replacement race mechanics, trusted-anchor policy, native API requirements, production lock behavior or release gates;
- the complete product install/update/upgrade/rollback/uninstall lifecycle or cleanup executor;
- a complete action vocabulary or proof of operation-observation completeness;
- canonical JSON, cryptographic authenticity, durability tiers, Windows platform support or a trusted machine root;
- schemas, validators, harnesses, runtime adapters, workflows, filesystem operations or production behavior.

PR #64 retains its own declared subject matter and status. No clause in this supplement may relax a stricter applicable PR #64 source requirement. PR #69 is proposal/rationale, PR #67 is subordinate implementation evidence, and CLAV-01..25 are candidate test vectors only.

## 2. Source baseline and revision control

This redline was prepared against the source revisions recorded in v0.1.0 and rechecked against the available PR metadata on 2026-12-27:

| Source | Revision | Use |
|---|---|---|
| PR #64 contract set | commit e29653930b2f9740bdf746e7f38db4ff33fe8f08 | Existing HPR-02, data-safety, schema, lifecycle, harness and trust boundaries |
| PR #69 adversarial validation | commit 91b11b898ac0ef202d4f8d9c9f1b9ee780366fbd | CLI-INV and CLAV proposal source only |
| PR #76 owner decision register | commit 16cadf223a2759039277b673c711dc13dd4961c1 | ODR-01..09 status/dependencies |
| PR #142 O3D-01 decision | commit 0670fdb44c07e5a8d42a88329b288a1a051b3335 | Option C accepted constraint |
| PR #143 O3D-02 package | commit 9895693a0403551b0414bb2e9b668b8e8058cf08 | Option B architecture selection |
| PR #144 v0.1.0 draft | commit 88cb1430a885446bb2690165917076444d0148e3 | Redline source |

Any source-head change requires re-fetching the changed source and recording a compatibility disposition before this draft is relied upon. Branch names are not source identity.

## 3. Authority, precedence and applicability

### 3.1 Source roles

1. Applicable approved or owner-accepted product safety/lifecycle sources retain their declared scope.
2. PR #64 controls its declared HPR-02 race/probe, evidence and release-gate subjects. This supplement does not amend PR #64.
3. This supplement, if separately approved, controls only the cleanup lifecycle evidence clauses expressly adopted and only for runs declaring its exact approved version.
4. PR #69 remains proposal/rationale and traceability; its normative-looking language is not independently binding.
5. CLAV-01..25 remain candidate adversarial vectors. A vector is mandatory only when an approved test matrix explicitly maps it to an approved clause and applicability condition.
6. PR #67 schemas, validator behavior, tests and CI results are subordinate implementation artifacts; they cannot create or amend normative requirements.
7. PR #76 and O3D decision packages record governance decisions/dependencies; they are not runtime specifications.

### 3.2 Precedence rules

- **No displacement:** this supplement does not displace an explicit stricter requirement in an applicable approved/owner-accepted source.
- **Narrow authority:** this supplement governs only the cleanup lifecycle evidence subjects expressly adopted. PR #64 remains controlling for its HPR-02 race/probe and release-gate subjects.
- **Additive safety only:** no supplement clause authorizes broader mutation, weaker preservation, weaker ownership checks, broader cleanup, or a lower release gate.
- **Conflict handling:** direct contradiction, incompatible obligation, ambiguous overlap, unknown source status or unresolved authority MUST be entered in the conflict register. The affected claim is BLOCKED; no precedence is inferred from recency, branch order, code, tests or CI.
- **No accidental normativity:** PR #69 text, schema fields, validator implementation, test names, CI logs and review comments do not become normative by appearing in a repository.
- **Version compatibility:** a run that omits the required supplement version, declares an unsupported version or uses an incompatible source combination is BLOCKED for claims depending on this supplement.
- **Prospective application:** an approved revision applies only to runs declaring that revision under its approved compatibility policy. It does not retroactively reinterpret v0.1 evidence or Runs #2–#5.
- **No release implication:** supplement eligibility cannot establish HPR-02 production PASS, Phase A approval, Phase B authorization or release authorization.

### 3.3 Result vocabulary

For this draft:
- **FAIL** means positive, sufficiently attributable evidence establishes a violation of an applicable approved invariant.
- **BLOCKED** means required evidence, authority, applicability, attribution, source compatibility or a dependency is absent, unknown, malformed, unresolved or unverifiable.
- **PASS eligible** means only that the specific modeled clause/test conditions are satisfied; it is not an overall suite PASS and never establishes HPR-02 or release PASS by itself.

A missing fact MUST NOT be upgraded to a positive violation without evidence. A positive violation MUST NOT be downgraded to BLOCKED merely because other evidence is missing.

## 4. Clause-level redline v0.2

All clauses below remain **non-normative** pending completion of the adoption gates. Owner dispositions are recorded separately; an owner-accepted clause is not automatically a fully adopted normative requirement.

### CLS-01 — Run identity and typed reference integrity

**Owner disposition:** ACCEPTED AS WRITTEN (Option A; 2026-12-27, project conversation). This accepts the semantic clause text only. ODR-03 and ODR-04 remain OPEN; normative adoption, identifier design and implementation remain pending.

Every lifecycle decision, protected-operation observation, fixture record, evidence-closure record and finalization record that participates in a claim MUST identify the same immutable run identity. Every applicable fixture, obligation, decision, operation, artifact and manifest reference MUST resolve to an identity of the declared type within that run and declared scope.

A positively established cross-run reference, type-confused reference or reference to a different existing object MUST be FAIL where the record is relied upon to satisfy an obligation. A missing, dangling, ambiguous or unverifiable reference MUST be BLOCKED unless independent evidence already establishes a violation.

The clause does not select a canonical serialization, identifier registry or causal event model; those remain design dependencies.

**Redline rationale:** separates positive identity contradiction (FAIL) from absent/unresolved evidence (BLOCKED), and avoids treating all dangling references as proven malicious or prohibited behavior.

### CLS-02 — Cleanup decision identity and effective disposition

Where the frozen plan declares a cleanup-disposition obligation, the evidence MUST identify the decision identity, operation class, applicable target scope, disposition and plan linkage. The evidence MUST permit a reviewer to determine which decision is claimed to govern the operation without inferring it from filenames or free text.

If the required decision is absent, ambiguous or cannot be resolved under an approved decision-state policy, the result MUST be BLOCKED. A positively established operation performed after an effective refusal MUST be FAIL when the operation is positively attributable to that refusal. Two outcomes (cleanup_authorized and cleanup_refused) both positively asserted as effective for exactly the same decision identity MUST be FAIL.

The same-identity conflict above is distinct from a second distinct decision identity bound to the same obligation. Under the Owner's ODR-08 Option A policy for v0.2.0, no second decision may replace or supersede the first within that obligation. Two distinct decision identities positively bound to the same decision-required obligation violate the one-decision policy and MUST be FAIL; where obligation binding or distinctness cannot be established, the affected claim MUST be BLOCKED. A decision belonging to a new obligation/run MUST NOT be imported into, or treated as superseding a decision for, the earlier obligation/run. Timestamp, record order or later appearance MUST NOT establish precedence.

This clause does not establish the completeness of action discovery or define an authoritative action vocabulary; ODR-03 remains OPEN. Decision identity is not, by itself, proof of obligation identity or proof that all relevant actions were observed. Actor authentication and complete decision-state semantics remain outside this clause.

**Redline rationale:** enforces the Owner-selected no-supersession policy: a second distinct decision for the same obligation is not a replacement; proven duplicate cardinality is FAIL, while unresolved identity/binding/replay is BLOCKED.

**Owner disposition:** ACCEPT WITH CLARIFICATION — semantic clause only (Option B; 2026-12-27). The original CLS-02 acceptance is supplemented by the later ODR-08 Option A policy selection: same-identity contradictory outcomes remain FAIL; two distinct decision identities positively bound to one obligation are a proposed FAIL under the one-decision rule; unresolved identity, binding or replay remains BLOCKED. No timestamp/order-based precedence or same-obligation supersession/cancellation is permitted in v0.2.0. ODR-03 and ODR-08 remain OPEN for action-observation and technical evidence details. No normative adoption or implementation authority is created.

### CLS-03 — Protected-operation attribution and scope

Each protected operation relied upon by a claim MUST be attributable to a declared obligation, a resolvable effective decision, an operation identity/class and a scope reference identifying the authorized object/effect boundary. CLS-03 governs the binding of the observed operation to its obligation, effective decision and scope reference; it does not independently define object identity, ownership or the permitted-effect boundary, which remain within CLS-09.

An observed operation with positive evidence that it violates an established attribution or scope requirement MUST be FAIL. This includes a positively established prohibited operation or an operation positively attributable to an effective refusal. An observed operation for which information required to establish attribution is missing or unverifiable MUST be BLOCKED, unless independent evidence already establishes a specific violation, in which case that violation remains FAIL.

Absence of an observed operation MUST NOT be treated as proof that no operation occurred, or as proof of observation completeness, unless a separately approved observation architecture establishes completeness for the declared boundary. No such completeness mechanism is selected by this clause.

This clause does not define the complete action vocabulary, executor, telemetry source, observation adapter or completeness mechanism. ODR-03 and ODR-05 remain dependencies.

**Redline rationale:** separates operation-to-obligation/decision/scope-reference attribution from CLS-09 object/effect identity; distinguishes positively established violations from missing attribution evidence; and prevents non-observation from being treated as proof of absence.

### CLS-04 — Fixture class, expected state and preservation evidence

Before execution, every fixture relevant to a claim MUST be bound to a plan-declared fixture identity, scope and policy class. At minimum, the plan MUST distinguish:
1. immutable/observe-only fixtures, for which the protected state is expected to remain unchanged;
2. mutable fixtures with an explicitly declared, verifiable expected post-operation state or transformation; and
3. fixtures outside the claim's applicability, which MUST NOT be counted as evidence for that claim.

For immutable/observe-only fixtures, a verified mismatch in protected bytes, length, identity or required inventory MUST be FAIL. Missing, unknown, incomplete or unverifiable baseline/after-operation evidence, fixture identity or required inventory MUST be BLOCKED unless independent evidence already establishes a specific prohibited mutation, in which case that violation remains FAIL.

For mutable fixtures, an operation MUST NOT be described as preservation merely because it was authorized or expected. The comparison target is the predeclared expected post-operation state or transformation, not automatic byte-for-byte equality with the baseline. A mutation positively established to exceed the declared policy or contradict the declared expected state MUST be FAIL. If the policy, expected state, fixture binding or comparison evidence is missing, ambiguous or unverifiable, any claim depending on that mutable-fixture interpretation MUST be BLOCKED. Until ODR-09 defines accepted expected-change semantics, mutable-fixture claims remain BLOCKED.

Fixtures outside the claim's applicability MUST NOT be counted as preservation evidence for that claim and MUST NOT be used to infer preservation or mutation outcomes within the claim's protected scope.

Missing, unknown, unbound, incomplete or unverifiable required before/after evidence MUST be BLOCKED. A refusal event, authorization decision or cleanup outcome alone MUST NOT prove preservation. A matching digest/length alone MUST NOT prove capture provenance, source identity, inventory completeness or durability. A matching baseline digest is not a valid expected-state proof for a mutable fixture unless the declared expected state itself is unchanged.

Whether a distinct preservation event is independently mandatory in addition to proof remains subject to ODR-01. Until that decision is resolved, this clause requires verifiable preservation evidence for a preservation claim but does not independently mandate a second event type.

This clause does not choose a fixture schema, expected-state representation, mutation-policy vocabulary, comparison algorithm or proof architecture. Those design decisions remain subject to ODR-09 and other applicable open decisions.

**Redline rationale:** clarifies fail-closed outcomes for immutable and mutable fixtures, prevents expected mutation from being mislabeled as preservation, and preserves ODR-01/ODR-09 as unresolved owner decisions.

### CLS-05 — Evidence closure and accurately stated durability

Before finalization, a run requiring evidence closure MUST identify the required evidence inventory and establish its completeness and internal consistency to the level claimed. The closure record MUST state only the operations actually performed and verified, such as write completion, flush/sync result, read-back, checksum verification and the applicable platform context.

A successful write call MUST NOT be described as flush completion. A flush or read-back MUST NOT be described as host-crash or power-loss durability unless the applicable failure model and test evidence establish that claim. The evidence tier and failure model MUST be explicit; unknown or untested properties remain UNKNOWN/BLOCKED.

Missing required closure evidence or an unresolved durability tier MUST be BLOCKED. A positively established ordering contradiction or integrity mismatch MUST be FAIL. ODR-02 and ODR-04 remain dependencies; no canonicalization or durability algorithm is selected here.

**Redline rationale:** narrows the claim to observed operations and forbids implied durability.

**Owner disposition:** ACCEPT WITH CLARIFICATION — semantic clause only (Option B; 2026-12-27).

The Owner accepts the distinction among five separate evidence states: (1) write completion; (2) flush/sync completion; (3) read-back verification; (4) checksum verification; and (5) durability verification under a declared failure model. An operation being invoked MUST NOT be represented as successfully completed or independently verified merely because it was attempted. Read-back in the same running environment MUST NOT be represented as read-back after restart or power interruption.

A checksum/integrity mismatch is FAIL only when the compared bytes, declared applicable algorithm, exact byte scope, valid reference data and comparison are independently established and the mismatch is positively verified. If any required basis is missing, ambiguous or unverifiable, the affected claim is BLOCKED rather than FAIL. Missing required closure evidence, an unresolved durability tier, or a claim exceeding the demonstrated tier remains BLOCKED.

ODR-02 and ODR-04 remain OPEN. This disposition selects no durability tier, failure model, canonicalization standard/library, digest implementation, schema, validator, protocol or platform guarantee. It creates no normative adoption, test, runtime, workflow, filesystem, cleanup, implementation or qualification authority.

### CLS-06 — Finalization boundary and closed evidence inventory

A finalization record, when required by the declared plan, MUST identify the run, result boundary and exact evidence inventory/result set it purports to close. It MUST NOT claim completeness if a required artifact, reference, assertion or applicable obligation is missing, unknown, inconsistent or outside the declared inventory.

A missing or incomplete finalization record MUST be BLOCKED. Positively contradictory terminal records or a finalization record that demonstrably precedes a required closure event MUST be FAIL. Duplicate records whose effective terminal status cannot be resolved under an approved policy are BLOCKED pending ODR-07 unless their contents positively contradict one another.

This clause does not select manifest canonicalization, a receipt schema, durable receipt proof or an acyclic closure protocol. Those remain subject to ODR-02, ODR-04 and ODR-07.

**Redline rationale:** avoids assuming a finalization/manifest construction before the dependent decisions are made.

**Owner disposition:** ACCEPT WITH CLARIFICATION — semantic clause only (Option B; 2026-12-27).

The finalization record MUST bind (1) the immutable run identity, (2) the declared result/closure boundary, and (3) the exact evidence inventory/result set it purports to close. Completeness MUST be assessed against the applicable approved, immutable plan and its required obligations, not solely against a self-declared inventory in the finalization record. A required artifact, reference, assertion or obligation that is missing, unknown, inconsistent, outside the declared boundary or not independently verifiable makes the affected closure claim BLOCKED.

A positive ordering contradiction or premature finalization is FAIL only where trusted ordering evidence and the applicable required closure event/obligation are both established. Duplicate terminal records whose effective status cannot be resolved under an approved policy remain BLOCKED; duplication alone is not automatically FAIL. Positive contradictory terminal content remains FAIL when the contradiction is independently established.

ODR-02, ODR-04 and ODR-07 remain OPEN. This disposition selects no receipt/manifest architecture, canonicalization, durable receipt proof, event-ordering mechanism or acyclic closure protocol. It is semantic acceptance only: no normative adoption, schema, validator, test, runtime, workflow, filesystem, fixture, cleanup, qualification, Phase A/B or release authority is created.

### CLS-07 — Post-finalization records and dispositive boundary

After finalization, no later record may silently change, replace, invalidate or improve the evidence/result set used for the finalized disposition. A positively established post-finalization mutation to a dispositive record or a lifecycle action that changes the finalized claim MUST be FAIL.

A later record whose dispositive or diagnostic status cannot be determined MUST NOT be incorporated into the finalized evidence set and MUST cause the affected closure claim to be BLOCKED pending classification. Diagnostic telemetry may be accepted only if an approved policy defines its separate stream, non-dispositive status and exclusion from the finalized evidence digest. ODR-07 remains OPEN; this clause does not decide whether all post-finalization records are prohibited.

**Redline rationale:** distinguishes proven dispositive mutation from unclassified telemetry and prevents telemetry from silently improving a result.

**Owner disposition:** ACCEPT WITH CLARIFICATION — semantic clause only (Option B; 2026-12-27).

The dispositive evidence/result set used for finalization MUST remain unchanged after the declared finalization boundary. A post-finalization change, replacement, invalidation or improvement to a dispositive record, or a lifecycle action positively established to change the finalized claim, MUST be FAIL. A later record whose dispositive/diagnostic classification or effect cannot be established MUST be excluded from the finalized evidence set and MUST cause the affected closure claim to be BLOCKED.

Diagnostic telemetry is not categorically prohibited after finalization, but may be treated as non-dispositive only under an approved policy that defines its separate stream/identity, classification, non-dispositive effect and exclusion from the finalized evidence digest. The mere label “diagnostic” or later timestamp is not sufficient proof of non-dispositive status. ODR-07 remains OPEN; no terminality option, event-stream architecture, receipt, digest or telemetry policy is selected by this semantic disposition. No normative adoption or implementation/test/validator/runtime/workflow/filesystem/fixture/cleanup/qualification/Phase A/B/release authority is granted.

### CLS-08 — Fail-closed treatment of unknown and omitted values

**Owner disposition:** ACCEPTED AS WRITTEN (semantic clause only; 2026-12-27, project conversation). The owner accepts this clause exactly as drafted at the semantic level. ODR-03, ODR-04 and ODR-06 remain OPEN; no enum, schema, validator, runtime or implementation authority is created.

Unknown, omitted, malformed, unsupported or unrecognized safety-critical values MUST NOT default to success or PASS. Missing or unverifiable required evidence MUST be BLOCKED. A value or record that positively contradicts an applicable approved invariant MUST be FAIL.

Null, empty, false, absent and unknown MUST remain distinguishable where the applicable contract assigns them different meanings. No validator is authorized by this clause; any future implementation must preserve the distinction rather than coerce values through truthiness or default success.

**Redline rationale:** retains the sound base clause and clarifies value distinctions without defining enums.

### CLS-09 — Per-object authorization and protected-fixture separation

**Owner disposition:** ACCEPT WITH CLARIFICATION — semantic clause only (Option B; 2026-12-27, project conversation). The owner accepts the object/effect boundary with the clarifications below; this does not make CLS-09 normatively adopted or authorize implementation.

Authorization for an operation on one declared temporary target MUST NOT imply authorization to mutate another fixture, protected object, recovery artifact, evidence artifact or user-owned data. The applicable plan and authorization must identify each in-scope object and permitted effect sufficiently to distinguish it from excluded objects.

A positively observed mutation of an excluded or out-of-scope object MUST be FAIL only when the affected object's identity, excluded status and observed effect are positively established. If object identity, ownership, target membership or permitted effect cannot be established, the operation MUST stop where the applicable safety contract requires and the affected claim MUST be BLOCKED with state preserved.

**Clarification:** The plan and authorization must distinguish in-scope from excluded objects using independently verifiable identity, ownership and scope evidence; a pathname, filename, prefix or path-string match alone is not sufficient proof of object identity or ownership. The permitted effect must be attributable to the identified object. This object/effect boundary is distinct from CLS-03's attribution of an operation to an obligation, decision and action.

Mutable-fixture expected-state semantics remain subject to ODR-09; exact scope serialization/digest remains subject to ODR-05. This clause does not choose a scope encoding, digest, path-normalization rule or identity mechanism, and does not grant cleanup authority.

**Redline rationale:** reduces overlap with CLS-03 by making CLS-03 about action attribution and CLS-09 about object/effect boundaries.

### CLS-10 — Evidence and recovery-material preservation

**Owner disposition:** ACCEPT WITH CLARIFICATION — semantic clause only (Option B; 2026-12-27, project conversation). The owner accepts the preservation principle with the clarification below. This is a clause-level semantic disposition only; it does not make CLS-10 normative or authorize implementation.

Qualification evidence, prior run artifacts and recovery material MUST be preserved in accordance with the applicable source contract and declared retention policy. The applicable source contract and retention policy remain controlling for retention scope and duration; this clause creates no independent retention period, extension, indefinite-retention obligation or retention schedule. A cleanup decision, test teardown or lifecycle action MUST NOT delete, overwrite, truncate or relocate evidence required to substantiate the run or recover from an interrupted operation.

Where ownership, retention status, evidence completeness, applicable retention requirements or recovery relevance is ambiguous or cannot be verified, the safe interim disposition is to preserve and report rather than perform speculative cleanup. This clarification does not authorize deletion, garbage collection, shortening or extending a retention period, or any other change to the controlling retention policy.

**Redline rationale:** preserves non-destructive safety while making explicit that the controlling source contract and retention policy determine retention scope and duration; no independent retention obligation or deletion authority is created.

### CLS-11 — Tier and capability applicability

**Owner disposition:** ACCEPTED AS WRITTEN (Option A; 2026-12-27, project conversation). The owner accepts the semantic clause exactly as drafted. ODR-03 and ODR-06 remain OPEN; no field representation, schema, validator, runtime or implementation authority is created.

Each test MUST declare its environment tier separately from its protected-operation capability/applicability in the frozen plan, consistent with the owner-accepted O3D-01 Option C decision.

- Schema-only T0 may declare a plan-bound complete-empty protected-operation inventory only when the frozen plan establishes that no protected operation is modeled or invoked.
- Synthetic lifecycle T0 MUST enumerate the obligations modeled by the test and use synthetic decision/action/observation records; its claim is limited to the semantics actually exercised.
- T1/T2/T3 lifecycle-capable tests MUST enumerate applicable operations and provide evidence appropriate to the actual execution boundary.
- T4 production activity requires separate production authorization and evidence.

A missing, ambiguous, incomplete or unbound applicability/obligation inventory MUST be BLOCKED. Complete-empty resolves only applicability/inventory; it does not independently establish PASS, prove preservation or authorize a real operation. The field-level representation and zero-obligation proof remain subject to ODR-06.

**Redline rationale:** preserves O3D-01 Option C and makes explicit that complete-empty is not a result.

### CLS-12 — Independent result classification and test aggregation

A caller-supplied PASS, test label, CI status or summary MUST NOT override a required FAIL or BLOCKED condition established under the applicable approved contract. A suite may be PASS eligible only after every applicable required obligation and evidence condition has been evaluated against the declared source versions and complete evidence set. Optional tests or unrelated successful checks MUST NOT conceal a required failure or missing required evidence.

The required/optional classification MUST come from the applicable approved, immutable plan/schema contract. At the inspected v0.1 source revisions, PR #64 Section 5.1 defines `test_requirement` as a required test-level classification with the values `required` and `optional`, and PR #67's Test Case schema requires the same field and values. This supplement neither introduces nor amends that v0.1 field. The previously reported PR #64 / PR #67 field mismatch is not present at those revisions; the contrary statement in PR #67's gap-assessment document is stale and must be reconciled in that workstream.

A suite result whose requiredness cannot be established from the applicable immutable plan/schema, or whose zero-required-test applicability depends on unresolved ODR-06, is BLOCKED. A positively failed required test is FAIL; a missing/unverifiable required test or evidence item is BLOCKED. Optional-test outcomes cannot downgrade either result. PR #67 implementation behavior and test evidence still require independent review; source-field alignment alone does not establish validator correctness or qualification.

**Redline rationale:** retains fail-closed aggregation while distinguishing the aligned v0.1 source field from separate implementation qualification; it does not approve PR #67 as a whole.

## 5. Evidence relationship requirements (semantic only)

Any later machine-readable design must be able to represent, without filename inference or free-text-only linkage:
1. immutable run and frozen plan identity, including exact source/supplement versions;
2. tier separately from capability/applicability;
3. applicable obligation inventory, including plan-bound complete-empty where permitted;
4. decision identity, disposition and any explicitly authorized supersession relationship;
5. operation observation, attribution and exact object/effect scope;
6. fixture identity, policy class, protected-object inventory and expected-state rule;
7. before/after evidence identity, length, digest, provenance and comparison result;
8. evidence inventory, observed flush/read-back/checksum operations and actual durability tier;
9. finalization identity, evidence/result boundary and terminal classification;
10. explicit missing, unknown, malformed, contradictory and not-applicable outcomes.

This is a semantic review list only. It approves no field names, enum registry, JSON schema, canonicalization, signature format, validator behavior or storage implementation.

## 6. Result disposition matrix (proposed ceilings)

| Condition | Proposed disposition ceiling |
|---|---|
| Required applicability or obligation inventory absent/incomplete | BLOCKED |
| Valid complete-empty inventory but another required assertion absent | BLOCKED |
| Required decision absent or supersession unresolved | BLOCKED |
| Proven prohibited operation after effective refusal | FAIL |
| Proven out-of-scope object/effect mutation | FAIL |
| Operation observation completeness or attribution unproven | BLOCKED |
| Immutable fixture mismatch | FAIL |
| Mutable fixture expected-state policy unresolved | BLOCKED |
| Required preservation evidence/provenance absent | BLOCKED |
| Proven contradiction in required evidence integrity | FAIL |
| Required evidence closure/durability tier unverified | BLOCKED |
| Proven finalization ordering violation | FAIL |
| Finalization record/inventory absent or incomplete | BLOCKED |
| Dispositive post-finalization mutation proven | FAIL |
| Post-finalization record classification unresolved | BLOCKED |
| Caller-supplied PASS conflicts with missing required evidence | BLOCKED |
| All adopted clauses satisfied | Eligible for broader evaluation only; not automatic PASS |

These are proposed ceilings subordinate to stricter applicable sources. They do not resolve ODR-01..09.

## 7. Open owner-decision dependencies

| ODR | Current status in PR #76 register | Clause impact | Safe interim boundary |
|---|---|---|---|
| ODR-01 | OPEN | CLS-04 | Require verifiable preservation evidence; do not mandate a separate event type yet. |
| ODR-02 | OPEN | CLS-05/06 | State only observed flush/read-back operations; no stronger durability claim. |
| ODR-03 | OPEN | CLS-02/03/08 | No claim of complete action discovery or attribution. |
| ODR-04 | OPEN | CLS-05/06/08 | No canonicalization or digest algorithm selected here. |
| ODR-05 | OPEN | CLS-03/09 | No scope digest or normalization rule selected. |
| ODR-06 | OPEN | CLS-11/12 | Complete-empty remains plan-bound and non-PASS; no field encoding selected. |
| ODR-07 | OPEN | CLS-06/07 | Unclassified post-finalization records excluded; affected closure BLOCKED. |
| ODR-08 | OPEN (Owner selected Option A for v0.2.0; technical specification remains unresolved) | CLS-02 | No supersession within an obligation; changed/mistaken decision requires a new obligation/run or separately approved cancellation; unresolved binding remains BLOCKED. |
| ODR-09 | OPEN | CLS-04/09 | Mutable-fixture claims BLOCKED until expected-state semantics are approved. |

ODR-04 MUST be decided before ODR-05 is finalized. ODR-01, ODR-02, ODR-03, ODR-06, ODR-07, ODR-08 and ODR-09 remain dependencies before the relevant v0.2 normative clauses can be frozen. A recommendation is not an owner decision.

## 8. Adoption gates

Before this supplement becomes normative:
1. Owner approves, rejects or revises each exact clause or an explicitly bounded clause set.
2. Each blocking ODR is ACCEPTED or explicitly DEFERRED with an owner-approved safe behavior.
3. PR #64 source intersections and PR #67 implementation behavior are revalidated against exact pinned revisions. The `test_requirement` field is source-aligned at the inspected v0.1 revisions; any remaining PR #67 validator or evidence gaps are assessed separately.
4. O3D-01 Option C applicability and complete-empty semantics are preserved.
5. Authority, precedence, version compatibility and historical-evidence protections are approved.
6. A final traceability matrix maps each accepted clause to source requirements, applicability, schema, validator and positive/negative/incomplete tests; PR #69 identifiers are not automatically mandatory.
7. Separate implementation-scope authorization is obtained after normative approval.

## 9. Current disposition

- O3D-02 Option B: SELECTED as document architecture only.
- O3D-01 Option C: ACCEPTED and retained as a constraint.
- CLS-01, CLS-08 and CLS-11: OWNER ACCEPTED AS WRITTEN at the semantic level only, subject to their recorded limits; no clause is normatively adopted.
- CLS-09: OWNER ACCEPTED WITH CLARIFICATION (Option B; 2026-12-27) at the semantic level only; independently verifiable object identity/ownership/scope is required, pathname-only identification is insufficient, and positive excluded-object mutation is distinguished from unresolved identity/scope; ODR-05/09 remain OPEN; no path-normalization, scope-encoding, cleanup or implementation authority is created.
- CLS-10: OWNER ACCEPTED WITH CLARIFICATION (Option B; 2026-12-27) at the semantic level only; the applicable source contract and declared retention policy control scope and duration; no independent retention period, indefinite retention, deletion authority or implementation authority is created.
- CLS-02 and CLS-03: OWNER ACCEPTED WITH CLARIFICATION (Option B; 2026-12-27) at the semantic level only; CLS-02 retains ODR-03/08 OPEN and CLS-03 retains ODR-03/05 OPEN; neither clause is normatively adopted.
- CLS-04: OWNER ACCEPTED WITH CLARIFICATION (Option B; 2026-12-27) at the semantic level only; ODR-01/09 remain OPEN; no event/proof model or mutable expected-state design is selected.
- CLS-05..07: REDLINE PROPOSALS; remain unapproved.
- CLS-12: OWNER ACCEPTED WITH CLARIFICATION (Option B; 2026-12-27) at the semantic level only; ODR-06 remains OPEN; no validator qualification or implementation authority.
- CLI-INV-01..10: proposal source only; no automatic adoption.
- CLAV-01..25: candidate test vectors; mandatory status requires an approved test matrix.
- ODR-01..09: OPEN in the inspected PR #76 register.
- PR #64, #67, #69, #76, #142 and #143 source artifacts: unchanged by this redline.
- No schema, validator, runtime, workflow, filesystem, fixture, cleanup or qualification operation authorized or performed.
- PR #144 remains Draft; no merge requested.
- HPR-02 remains FAIL / BLOCKED; Phase A NOT APPROVED; Phase B NOT AUTHORIZED; Runs #2–#5 remain protected from retroactive reinterpretation.

**Conclusion:** v0.2.0 narrows clause semantics and records safe interim boundaries. It is not an approved normative contract and cannot authorize implementation or PASS.


## CLS-12 owner-disposition addendum — 2026-12-27

The project owner selected **Option B — ACCEPT WITH CLARIFICATION, semantic clause only** for CLS-12. The decision is recorded in `docs/qualification/decisions/CLS-12_OWNER_DISPOSITION_V0.1.md`.

The accepted clarification establishes that:
- `test_requirement` is mandatory under the aligned PR #64 Section 5.1 / PR #67 Test Case schema source contract, with exactly `required` or `optional`; no default or inference is allowed.
- A positively failed required test is FAIL; a missing, NOT RUN, BLOCKED or unverifiable required test/evidence item is BLOCKED.
- Optional outcomes are reported separately and cannot conceal or override required outcomes; caller-supplied PASS, labels, CI status and summary counts are not authoritative over record-derived results.
- Required/optional counts and aggregation are recomputed from Test Case records and checked against the final result.
- Zero-required-test is schema-only only where the immutable plan explicitly declares that intent. The schema's T0 / SCHEMA_ONLY constraint alone does not establish plan intent. If declaration or applicability is ambiguous or unverifiable, the result remains BLOCKED pending ODR-06.

PR #64 Sections 5.1 and 9 and PR #67 schema/validator were inspected at the pinned revisions recorded in the decision record. Source-field alignment does not qualify the validator. Existing test evidence did not specifically establish optional-FAIL neutrality or the zero-required/schema-only plan-intent case; no tests were rerun for this disposition.

ODR-06 and ODR-01..09 remain OPEN. CLS-12 is accepted at semantic level only and is not normatively adopted. No schema, validator, test, runtime, workflow, filesystem, fixture, cleanup, production, Phase A/B, release or qualification authority is granted. PR #144 remains OPEN · DRAFT and unmerged; HPR-02 remains FAIL / BLOCKED; Phase A NOT APPROVED; Phase B NOT AUTHORIZED.


### CLS-03 owner-disposition follow-up — 2026-12-27

The owner selected **Option B — ACCEPT WITH CLARIFICATION, semantic clause only** for CLS-03.

The accepted clarification is limited to the following:
- An observed operation with positive evidence of violating an established attribution or scope requirement is FAIL.
- An observed operation with missing or unverifiable information needed for attribution is BLOCKED, unless independent evidence already establishes a specific violation.
- No observed operation does not prove that no operation occurred and does not establish observation completeness.
- CLS-03 binds an operation to its obligation, effective decision and scope reference. CLS-09 retains responsibility for independently verifiable object identity, ownership, in-scope/excluded boundary and permitted effect.
- CLS-03 selects no complete action vocabulary, observation adapter, telemetry source or completeness mechanism.

ODR-03 (action vocabulary/discovery/observation completeness) and ODR-05 (scope representation/verification) remain OPEN. This disposition does not close, accept or defer either ODR and does not make CLS-03 normative. No schema, validator, harness, test, runtime, workflow, filesystem, fixture, cleanup, production, HPR-02 PASS, Phase A/B, release or implementation authority is granted.


### CLS-04 owner-disposition follow-up — 2026-12-27

The owner selected **Option B — ACCEPT WITH CLARIFICATION, semantic clause only** for CLS-04. Immutable/observe-only fixtures require unchanged protected state; a positively verified prohibited mismatch is FAIL. Missing or unverifiable required evidence is BLOCKED unless independent evidence establishes a specific violation. Mutable-fixture evaluation is against a predeclared expected post-state/transformation, not automatically against baseline equality; a positively established out-of-policy or expected-state contradiction is FAIL, while missing/ambiguous/unverifiable policy, expected state, binding or comparison evidence is BLOCKED. Expected mutation is not labeled preservation. Out-of-applicability fixtures do not contribute to the claim. ODR-01 and ODR-09 remain OPEN; no event/proof model, schema, policy vocabulary, expected-state representation, comparison algorithm or proof architecture is selected. This semantic disposition grants no implementation or qualification authority.


### CLS-06 owner-disposition follow-up — 2026-12-27

The Owner selected **Option B — ACCEPT WITH CLARIFICATION, semantic clause only**. Finalization binds immutable run identity, the declared result/closure boundary and the exact evidence set; completeness is checked against the approved immutable plan, not merely a self-declared list. Missing or unverifiable required evidence is BLOCKED. Ordering contradiction/premature finalization is FAIL only with trusted ordering evidence and an established closure obligation. Duplicate terminal records unresolved under an approved policy are BLOCKED unless their contents positively contradict.

ODR-02, ODR-04 and ODR-07 remain OPEN. No receipt/manifest architecture, canonicalization, durability proof or closure protocol is selected. No normative adoption or implementation, test, validator, runtime, workflow, filesystem, fixture, cleanup or qualification authority is granted.


### CLS-07 owner-disposition follow-up — 2026-12-27

The Owner selected **Option B — ACCEPT WITH CLARIFICATION, semantic clause only**. Dispositive evidence/result used for finalization remains unchanged after the finalization boundary. A positively established dispositive mutation or lifecycle action changing the finalized claim is FAIL. Unclassified later records are excluded from the finalized set and make the affected closure claim BLOCKED. Diagnostic telemetry may be accepted only under an approved policy defining a separate stream/identity, non-dispositive status/effect and exclusion from the finalized digest; its label alone is insufficient.

ODR-07 remains OPEN. No terminality option, event-stream architecture, receipt, digest or telemetry policy is selected. No normative adoption or implementation, test, validator, runtime, workflow, filesystem, fixture, cleanup or qualification authority is granted.

### ODR-07 Owner decision — Option B: Dispositive terminality (2026-12-27)

The Owner selected **Option B — Dispositive terminality** as the governing semantic policy choice for ODR-07.

- Finalization establishes a boundary after which the dispositive evidence set, dispositive results and closure claim used for that finalization must remain unchanged.
- A later record or lifecycle action that is positively established to mutate dispositive evidence or alter the finalized claim is a **FAIL**.
- A post-finalization record that is not classified under an approved policy is not presumed to be harmless telemetry or a dispositive mutation. It is excluded from the finalized evidence set; where its classification or effect is material and unresolved, the affected closure claim is **BLOCKED**.
- Diagnostic telemetry may be treated as non-dispositive only when an approved policy independently defines its separate stream/identity, classification, non-dispositive status and effect, and exclusion from the finalized dispositive evidence set/digest. A label, timestamp or later arrival alone is insufficient.
- This choice does not authorize post-finalization mutation of dispositive state, nor does it specify the technical stream, receipt, manifest, digest, ordering, storage or validator mechanism.

**ODR-07 remains OPEN for technical specification and evidence requirements.** The Owner has selected the semantic policy option, but no telemetry schema, event-stream architecture, closure protocol, receipt/manifest format, canonicalization, digest, validator or test matrix is selected or approved. No normative adoption of CLS clauses or implementation, test, runtime, workflow, filesystem, fixture, cleanup, qualification, Phase A/B or release authority is granted. PR #144 remains Draft and unmerged; HPR-02 remains FAIL / BLOCKED.



## ODR-08 Owner decision follow-up — Option A: Immutable decision; no supersession (2026-12-27)

The Owner selected **Option A — Immutable decision; no supersession for v0.2.0**.

For v0.2.0, each obligation's recorded decision is immutable. A later decision MUST NOT replace, supersede or silently revise that decision within the same obligation. A mistaken or changed decision requires a new obligation/run, or a separately specified and approved cancellation mechanism; this selection does not define that cancellation mechanism.

Decision history MUST NOT be rewritten. Timestamp, record order or later appearance MUST NOT be used to infer replacement. Two contradictory outcomes positively asserted as effective for the same decision identity remain FAIL under the CLS-02 same-identity rule. Where obligation-to-decision binding, uniqueness, or the applicable decision cannot be independently resolved, the affected claim remains BLOCKED. An action after an effective refusal remains FAIL when positively attributable to that refusal.

This is an Owner semantic policy selection for v0.2.0 only. ODR-08 remains OPEN for technical specification, obligation/decision identity, cardinality, refusal/cancellation handling, evidence requirements and adversarial cases. No schema, state machine, event vocabulary, validator, test matrix or runtime behavior is selected or approved. No normative adoption or implementation/qualification authority is created.


### ODR-08 v0.2.0 scope clarification — Owner confirmation (2026-12-27)

The Owner confirms the following limitation for v0.2.0:

- A recorded decision is immutable within its obligation; no replacement, supersession, silent revision, revocation or cancellation within that same obligation is supported by this version.
- If a decision is mistaken or must change, the only permitted v0.2.0 path is to preserve the original obligation and decision unchanged and create a **new obligation/run with new identities**, then record a new decision against that new obligation/run.
- A new obligation/run does not rewrite, repair, supersede or retroactively validate the earlier obligation or its decision. The relationship between runs must not be inferred from timestamps or record order.
- No protected action may proceed on a disputed, stale, refused or otherwise unverified decision. If the required binding or authorization cannot be established, the affected claim is BLOCKED and the safe stop boundary applies.
- Any same-obligation cancellation/revocation mechanism is OUT OF SCOPE for v0.2.0 and requires a separately specified, reviewed and Owner-approved future change.

This is a semantic scope clarification to the Owner's Option A policy selection, not closure of ODR-08. ODR-08 remains OPEN for technical specification and evidence requirements, including identity, cardinality, immutability proof, duplicate/replay/conflict handling, refusal handling and cross-run binding. No normative adoption, schema, state machine, validator, test matrix/execution, runtime, workflow, filesystem, fixture, cleanup, production, Phase A/B, release or implementation authority is created. HPR-02 remains FAIL / BLOCKED.


### ODR-08 technical specification proposal — review reference

The non-normative candidate contract is recorded in `docs/qualification/decisions/ODR-08_TECHNICAL_SPECIFICATION_PROPOSAL_V0.1.md`. It proposes identity binding, exactly-one decision cardinality, duplicate/replay classification, refusal handling, new-obligation/new-run isolation, stale/mismatch outcomes and immutability evidence requirements. It does not close ODR-08 or select a schema, validator, event vocabulary, digest, durability tier or implementation. Owner review and source/dependency reconciliation remain required.
