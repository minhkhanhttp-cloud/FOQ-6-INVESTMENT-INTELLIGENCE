# HPR-02 v2.0 — Normative Evidence Verification Contract

**Status:** Draft / proposed normative contract; owner approval required  
**Disposition:** HPR-02 FAIL / BLOCKED  
**ODR-01..ODR-09:** OPEN unless separately accepted and evidenced  
**Implementation authorization:** NOT GRANTED  
**Scope:** Documentation only. This document does not authorize schema, validator, runtime, workflow, test, fixture, dependency, filesystem, installer, updater, uninstaller, cleanup, signing, key, archival, or user-machine changes.

## 1. Purpose

This contract defines how a requirement is proven, which sources may prove it, how a reviewer accepts evidence, how missing or contradictory evidence is handled, and how conclusions are bounded.

An artifact's existence is not proof of its authenticity, authority, completeness, or semantic truth. A digest match proves byte identity relative to the compared digest; it does not by itself prove provenance, truth, completeness, or correct scope.

This document is a proposal. It does not silently accept ODR/NDP decisions or supersede earlier owner-approved normative text. Where a conflict exists, the conflict remains OPEN until explicitly resolved by the owner.

## 2. Normative terms

The terms MUST, MUST NOT, REQUIRED, SHOULD, and MAY express contract requirements.

- **Claim:** A falsifiable statement about an event, state, action, object, or result.
- **Requirement:** An obligation that must be satisfied for a defined conclusion.
- **Evidence item:** An identifiable artifact or observation offered to support a claim.
- **Evidence source:** The actor, system, instrument, or record that produced or observed an evidence item.
- **Authoritative source:** A source explicitly qualified for the specific claim; authority is claim-specific, not universal.
- **Independent observation:** An observation whose trust boundary and data path are sufficiently separate from the subject under review to avoid merely repeating its self-report.
- **Reviewer:** A person or process evaluating evidence against this contract and recording a bounded disposition.
- **Evidence bundle:** The closed, traceable set of evidence items and metadata used for a particular verification decision.

## 3. Evidence dimensions

Each required evidence item MUST be assessed on all applicable dimensions. These dimensions are not interchangeable and MUST NOT be collapsed into a single generic “valid” flag.

1. **Existence:** the referenced item is retrievable and its identity is unambiguous.
2. **Integrity:** the bytes examined match the declared digest or other applicable integrity control.
3. **Authenticity / provenance:** the producer and origin are attributable to the extent required by the claim.
4. **Authority:** the source is qualified to establish this specific fact.
5. **Independence:** where required, the observer is outside the relevant subject's trust domain and does not merely consume the subject's assertion.
6. **Semantic validity:** the content actually supports the claim and is not merely structurally well-formed.
7. **Completeness:** all required cases, records, fields, periods, actors, and obligations are covered.
8. **Consistency:** the item does not conflict with other applicable evidence or authoritative records.
9. **Freshness / temporal validity:** the evidence applies to the revision, run, environment, and time window under review.
10. **Retention / retrievability:** the item remains available for the required review and audit period.

A dimension may be marked NOT APPLICABLE only with a claim-specific rationale. UNKNOWN is not equivalent to PASS.

## 4. Requirement Verification Record (RVR)

Every requirement presented for closure MUST have a reviewable Requirement Verification Record containing:

| Field | Required meaning |
|---|---|
| requirement_id | Stable requirement identifier and version |
| claim | One falsifiable claim; split compound claims |
| scope | Product, component, platform, revision, run, environment, time window and exclusions |
| evidence_class | Required evidence class or classes |
| evidence_refs | Exact immutable or versioned evidence identifiers |
| source_identity | Producer/observer identity and trust domain |
| authority_basis | Why each source is authoritative for this claim |
| acceptance_predicates | Observable conditions the reviewer must verify |
| completeness_rule | Expected population, denominator, coverage and reconciliation method |
| conflict_rule | Applicable precedence and unresolved-conflict behavior |
| claim_boundary | Strongest conclusion the evidence can support |
| reviewer_record | Reviewer identity, independence basis, decision, rationale and timestamp |
| disposition | PASS, FAIL, BLOCKED, or NOT APPLICABLE with rationale |

The record MUST distinguish required evidence from supplementary evidence. Supplementary evidence MUST NOT compensate for a missing mandatory item unless the requirement explicitly permits an alternative.

## 5. Evidence classes and source authority

Evidence classes are claim-oriented. The same artifact may support one claim and be insufficient for another.

| Class | What it can establish | Typical authority constraints |
|---|---|---|
| E-EXIST | Artifact or record exists | Repository/artifact service metadata or independently retrieved object |
| E-INTEGRITY | Examined bytes match a declared digest | Recomputed digest over the exact retrieved bytes; digest provenance still required |
| E-PROVENANCE | Origin and production context | Authenticated source metadata, immutable revision/run identity, custody trail |
| E-ACTION | An action occurred or was refused | Direct observation or authoritative action record; self-reported intent is insufficient |
| E-PRESERVE | A protected object/state was preserved | Identity-bound before/after evidence and preservation proof appropriate to the threat model |
| E-CANON | Structured data has deterministic canonical bytes | Normative canonicalization definition and conformance vectors |
| E-SCOPE | A defined scope is serialized and bound to a digest | Complete scope definition plus canonicalization and independently recomputed digest |
| E-INVENTORY | All obligations in scope are enumerated | Reconciled authoritative source population, including zero-obligation cases |
| E-TEST | A defined test case executed with a defined result | Test identity, inputs, environment, raw output and acceptance oracle |
| E-REVIEW | A reviewer independently evaluated evidence | Reviewer identity, conflict-of-interest/separation basis and recorded predicates |

A source is authoritative only for facts it directly controls or observes. Examples:

- Git hosting metadata may establish that a workflow run or artifact record exists; it does not independently prove the semantic truth of a probe-reported event.
- A runner manifest may establish what the runner recorded; it does not become an independent witness merely because it is stored as an artifact.
- A checksum may establish byte equality against a supplied digest; it does not establish who produced the bytes or whether the content is true.
- A test report may establish the result reported by that test harness; it does not establish behavior outside the tested cases, platform, revision, and conditions.
- A canonicalization test vector may establish conformance for the tested vector; it does not prove every implementation or every input unless the full conformance basis is established.

## 6. Reviewer acceptance procedure

For every RVR, the reviewer MUST:

1. Resolve the requirement identifier and normative version; reject ambiguous or superseded references.
2. Confirm the claim is atomic, falsifiable, and bounded by explicit scope.
3. Retrieve the exact evidence references; do not rely solely on titles, summaries, screenshots of summaries, or assertions that an artifact exists.
4. Verify byte integrity where applicable, while separately checking provenance and source authority.
5. Identify each producer, observer, trust domain, and data path; determine whether independence is required and actually present.
6. Reconcile expected versus observed populations, including omitted, duplicate, out-of-scope, and zero-count records.
7. Recompute deterministic transformations and digests from the exact declared inputs where the contract requires it.
8. Check temporal/revision binding and whether the evidence is stale or refers to a different run, branch, commit, environment, or policy version.
9. Search for contradictory, superseding, or adverse evidence; do not select only favorable records.
10. Evaluate every mandatory acceptance predicate and record the result, rationale, evidence references, reviewer identity, and claim boundary.

The reviewer MUST NOT infer a missing fact from a successful workflow status, a green badge, a filename, an artifact count, a second execution in the same trust domain, or an unverified summary.

Where independent review is a requirement, the reviewer MUST NOT be the sole producer of the evidence being evaluated, nor rely exclusively on a review mechanism that simply repeats the producer's own assertions.

## 7. Missing, invalid, and contradictory evidence

The default behavior is fail-closed.

| Condition | Requirement disposition | Aggregate effect |
|---|---|---|
| Mandatory evidence absent | BLOCKED | Cannot PASS |
| Evidence reference cannot be retrieved | BLOCKED | Cannot PASS |
| Integrity check fails | FAIL or BLOCKED depending on whether falsity or unavailability is established | Cannot PASS |
| Source authority not established | BLOCKED | Cannot PASS |
| Required independent observer absent | BLOCKED | Cannot PASS |
| Coverage/denominator incomplete | BLOCKED | Cannot PASS |
| Material contradiction unresolved | BLOCKED | Cannot PASS |
| Evidence proves claim false | FAIL | Cannot PASS |
| Evidence stale or bound to wrong revision/run | BLOCKED | Cannot PASS |
| Optional evidence absent | No automatic failure; record omission | No effect unless another rule requires it |
| Zero tests, but obligations exist | BLOCKED or FAIL according to execution requirement | Cannot PASS |
| Zero obligations, independently inventoried and reconciled | May satisfy the inventory claim only | Does not prove test execution or system qualification |

A contradiction MUST NOT be resolved by silently preferring the newest, most convenient, or most favorable record. Precedence is allowed only where a normative source hierarchy explicitly defines it for the disputed fact. Otherwise the conflict remains BLOCKED pending adjudication.

Evidence may be rejected as irrelevant, out of scope, unauthenticated, incomplete, or non-authoritative. Rejection rationale MUST be recorded; rejected evidence MUST remain traceable and MUST NOT be silently deleted from the audit history.

## 8. PASS semantics and claim boundaries

A requirement may be marked PASS only if all of the following are true:

- Its normative definition and scope are unambiguous and applicable.
- Every mandatory evidence class is present and retrievable.
- Required integrity, provenance, authority, independence, semantic, completeness, consistency, and freshness checks pass.
- Every mandatory acceptance predicate passes.
- No material contradiction remains unresolved.
- The reviewer records a reproducible rationale and the exact evidence references.
- The conclusion does not exceed the tested or observed scope.

PASS means only: **the specified requirement has been demonstrated for the declared scope under the declared conditions using the accepted evidence.**

PASS MUST NOT be generalized to untested platforms, revisions, environments, threat models, event types, failure modes, or lifecycle phases. A requirement-level PASS does not imply ODR closure, HPR-02 PASS, release readiness, production safety, or implementation authorization.

Aggregate HPR-02 PASS requires every mandatory requirement and lifecycle gate to be PASS, every required ODR to be closed with accepted evidence, no unresolved blocking dependency or contradiction, and explicit owner authorization where required by the governing decision process. BLOCKED or UNKNOWN MUST NOT be coerced into PASS. Optional requirements MUST be explicitly designated optional by an accepted normative decision; absence of a test is not evidence that its requirement is optional.

## 9. Normative relationship among ODR-01, ODR-03, ODR-04, ODR-05 and ODR-06

This section defines verification boundaries and logical prerequisites; it does not close any ODR.

### ODR-01 — Preservation event and proof

Required verification must bind the preservation event to the identity of the protected object and to the corresponding preservation proof. The reviewer must establish what was protected, the relevant before/after state, the event's source, and the evidence's integrity and scope.

An event record alone proves at most that an event was recorded. It does not prove preservation succeeded. Preservation evidence does not authorize mutation or cleanup. Any authorized mutation remains a separate decision and evidence path under the applicable ODR-09 boundary.

**Dependency:** ODR-01 evidence is a prerequisite for any claim that relies on preservation having occurred. It MUST NOT be inferred from cleanup authorization, cleanup refusal, or a generic successful run result.

### ODR-03 — Independent action observation and journal completeness

The verification contract must distinguish actor intent, authorization, attempted action, observed action, disposition, and resulting state. These are separate facts and require explicit linkage.

The reviewer must verify identity, action vocabulary, authorization binding, observation source, journal sequence/completeness, and whether the observer is independent for the claim. A runner-local journal is not independent merely because it is separately formatted or uploaded.

**Dependency:** ODR-03 is required before claims about independently observed action/disposition can be accepted. It also supplies action/observation evidence needed by lifecycle and cleanup claims. Missing observation MUST remain BLOCKED; absence of a record is not proof that an action did not occur unless the observation system's completeness is established.

### ODR-04 — Canonical JSON

The canonicalization contract must identify the exact algorithm/specification and version, input domain, encoding, normalization and rejection behavior, numeric constraints, key ordering, and byte output. Conformance evidence must include authoritative vectors and independent recomputation.

A matching digest over non-canonical or ambiguously generated bytes is insufficient for a canonical representation claim.

**Dependency:** ODR-04 is a hard logical prerequisite to ODR-05's canonical scope serialization and digest. ODR-05 MUST remain BLOCKED until the canonical byte representation and conformance basis are accepted.

### ODR-05 — Scope serialization and digest

The reviewer must verify the scope definition, population, exclusions, ordering, canonical serialization, digest algorithm, exact bytes hashed, and independent recomputation. The digest must be bound to the exact scope and version under review.

A correct digest proves identity of the bytes hashed, not that the selected scope is complete or correct. Scope completeness requires independent reconciliation against the authoritative obligation population.

**Dependency:** ODR-05 depends on ODR-04. Its scope-completeness claim also depends on the relevant inventory evidence, including ODR-06 where the obligation inventory defines the population. No digest may cure an incomplete inventory.

### ODR-06 — Complete obligation inventory

The inventory must identify the authoritative source population, inclusion/exclusion rules, requirement/test relationship, version, denominator, and reconciliation evidence. It must account for every obligation, including obligations with no corresponding test.

Zero tests and zero obligations are distinct states. A zero-obligation conclusion requires a complete, independently reviewable inventory; it cannot be inferred from an empty test list, missing file, or zero execution count.

**Dependency:** ODR-06 is a prerequisite for claims that all obligations in scope have been enumerated and for interpreting required/optional counts. It does not establish that any required test was executed or passed.

### Cross-ODR dependency summary

- ODR-04 MUST precede ODR-05.
- ODR-06 supplies the obligation-population basis needed to assess ODR-05 scope completeness when that scope is defined by obligations.
- ODR-01 supplies preservation proof to any claim that depends on protected-state preservation.
- ODR-03 supplies independently observed action/disposition evidence to any claim that depends on actual lifecycle actions.
- ODR-01 and ODR-03 are not substitutes: preservation proof does not establish action-observation completeness, and an action journal does not prove preservation.
- ODR-04 and ODR-05 are not substitutes: canonicalization defines bytes; scope serialization binds a declared population; a digest alone establishes neither semantic completeness nor truth.
- ODR-06 is not a test result: it establishes the obligation population, not execution or success.

## 10. Reviewer independence and evidence closure

Where the claim requires independent verification, independence MUST be evaluated across identity, control, execution environment, data path, and ability to alter the evidence. Merely using a second process, job, file, or report on the same host and under the same controlling actor does not establish independence.

Evidence closure requires:
- all required evidence references enumerated;
- exact revision/run/scope bindings recorded;
- all evidence retrieved and integrity-checked as applicable;
- all acceptance predicates evaluated;
- missing and contradictory evidence dispositions recorded;
- reviewer decision and claim boundary recorded;
- no unresolved blocking dependency.

Closure of an evidence bundle is not equivalent to lifecycle finalization. Any receipt/finalization boundary and its relation to manifests must follow the separately accepted ODR-07/ODR-08 contract; this document does not resolve those decisions by implication.

## 11. Historical evidence interpretation

The known historical evidence remains bounded:

- Runs #2 and #3: workflow jobs reported SUCCESS, while evidence manifests were BLOCKED (0/9).
- Run #4: nine probe outputs reported CALL-IN-FLIGHT, but correlation checks failed due to stale pre-reply field names.
- Run #5: nine of nine trials passed the corrected, bounded CALL-IN-FLIGHT correlation contract.
- Run #5 does not establish power-loss durability, production recovery, kernel-internal interruption, independent external observation, or HPR-02 qualification.

These facts MUST NOT be widened beyond their stated scope. Existing Runs #2–#5 and their artifacts remain immutable.

## 12. Status model

Requirement-level dispositions are PASS, FAIL, BLOCKED, and NOT APPLICABLE. UNKNOWN is an evidence assessment state and MUST resolve to BLOCKED for a mandatory requirement until evidence is supplied or the normative requirement is explicitly changed by an authorized owner decision.

ODR status remains OPEN until its closure criteria are independently demonstrated and accepted. HPR-02 remains FAIL / BLOCKED while any mandatory ODR or aggregate gate remains open, blocked, failed, or unverified.

## 13. Explicit non-authorization and safety constraints

This contract does not authorize:
- changes to schemas, validators, runtime, workflows, tests, fixtures, dependencies, installers, updaters, uninstallers, or cleanup;
- execution of qualification workflows, probes, tests, fault injection, or destructive scenarios;
- retrieval, mutation, deletion, expiry, or replacement of historical evidence artifacts;
- signing, key generation/management, external witness services, archival services, or new trust infrastructure;
- access to or modification of the user's computer or data;
- merging this or any related draft PR.

Preservation and system safety take priority over convenience. Any future operation that may affect user data requires separate explicit authorization, a bounded plan, and appropriate reversible safeguards.

## 14. Acceptance checklist for this contract

Before this document can be frozen as normative:

- [ ] Owner explicitly accepts or rejects the contract's normative semantics.
- [ ] ODR-01..09 and NDP-01..08 are reconciled against this contract without silently changing prior decisions.
- [ ] ODR-01 preservation proof and mutation separation are unambiguous.
- [ ] ODR-03 independence and observation completeness are operationally decidable.
- [ ] ODR-04 canonicalization requirements are exact and testable.
- [ ] ODR-05 scope population, serialization, and digest inputs are exact.
- [ ] ODR-06 inventory completeness and zero-obligation semantics are exact.
- [ ] ODR-07/08 finalization, receipt, manifest, and telemetry boundaries are reconciled.
- [ ] Reviewer independence and conflict adjudication rules are accepted.
- [ ] Claim boundaries are explicit for all historical and future evidence.
- [ ] Separate implementation authorization is granted before any technical implementation.

Until all applicable items are accepted, this document remains a proposal and HPR-02 remains FAIL / BLOCKED.

## 15. Change control

Any change to a requirement, evidence class, authority rule, acceptance predicate, dependency, or PASS condition requires a versioned contract change and traceable owner decision. Evidence must be evaluated against the exact normative version applicable to the run. A later contract version MUST NOT retroactively upgrade historical evidence without an explicit, reviewable re-evaluation.

---
**End of proposed HPR-02 v2.0 contract.**
