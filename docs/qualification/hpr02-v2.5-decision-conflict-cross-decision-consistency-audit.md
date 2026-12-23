# HPR-02 v2.5 — Decision Conflict & Cross-Decision Consistency Audit

**Status:** Documentation-only analytical proposal; no owner decision is made or approved.  
**Baseline:** `main` at `54528cc62e63746c294f1ddd9631a57ecf3d7aae` when this branch was created.  
**Input:** HPR-02 v2.4 owner decision package, PR #97, and the previously documented ODR/NDP proposal set.  
**Scope:** Cross-decision logical consistency, conflict classification, and unresolved dependency gates.

## 1. Purpose

v2.4 enumerates owner decisions. v2.5 checks whether those decisions can be selected independently without creating contradictions, undefined lifecycle states, or circular dependencies.

This audit distinguishes:
- **Direct conflict:** two rules cannot both hold for the same scope and event.
- **Conditional conflict:** rules conflict only under a particular interpretation or lifecycle condition.
- **Semantic gap:** a term or boundary is not defined sufficiently to determine compatibility.
- **Coupling:** decisions can coexist, but must be specified together.
- **Dependency:** one decision requires another to be defined first.
- **Evidence gap:** the normative choice may be clear, but evidence is insufficient to establish that it is satisfied.

This document does not select among options, establish a certified DAG, close any gap, or authorize technical work. All proposed resolutions are non-binding.

## 2. Governance and baseline boundary

At audit time, PRs #93, #94, #95, #96, and #97 were verified as open, draft, and unmerged. The current `main` ref was `54528cc62e63746c294f1ddd9631a57ecf3d7aae`. This v2.5 branch is based on that main commit and does not depend on unmerged PR content being part of main; v2.4 was inspected directly from its own PR branch as a proposal input.

The five PRs remain independent proposals. Their presence, review, or draft status is not owner approval.

Unchanged disposition:
- ODR-01..09: OPEN.
- NDP-01..08: proposed and not owner-approved.
- Decision authority and approval channel: NOT ESTABLISHED.
- Dependency graph: proposed, not certified.
- Independent external observer/reviewer independence: NOT ESTABLISHED.
- HPR-02: FAIL / BLOCKED.
- Implementation authorization: absent.

Runs #2–#5 and their original artifacts remain immutable. Run #5 remains bounded to its synthetic hosted-Linux FUSE CALL-IN-FLIGHT correlation scope; it does not establish power-loss durability, production recovery, or independent external observation.

## 3. Audit method and limits

The audit compares the decision semantics described in v2.4 and the known ODR/NDP proposal boundaries. It does not assume that an option has been accepted. It does not treat a proposed relationship as a normative dependency until the owner accepts the relevant semantics.

Severity:
- **BLOCKER:** incompatible or missing semantics prevent a coherent qualification claim.
- **HIGH:** likely to create contradictory records or unsafe lifecycle interpretation.
- **MEDIUM:** can be isolated by explicit scope restriction, but must be resolved before dependent claims.
- **LOW:** editorial or operational refinement that does not presently change qualification semantics.

Confidence:
- **Explicit:** conflict is directly described in the proposal history.
- **Strong inference:** conflict follows from the described semantics but needs owner confirmation.
- **Open question:** insufficient normative detail to determine the outcome.

## 4. Consolidated conflict register

### C-01 — Post-finalization event admissibility

**Severity:** BLOCKER  
**Class:** Direct conflict  
**Confidence:** Explicit

**Competing positions:**
- PR #72: no same-run event after FINALIZED.
- PR #71: no later dispositive event.
- PR #75: non-dispositive telemetry may exist after finalization outside the finalized inventory.

**Why inconsistent:** If telemetry is a same-run event, the strict rule prohibits it. If it is not a same-run event, the identity boundary and lifecycle stream must be defined. If telemetry can invalidate, reinterpret, or trigger a disposition change, it is dispositive regardless of its label.

**Decisions coupled:** ODR-07, NDP-07, NDP-08, ODR-03, ODR-08.

**Owner must define:** event/run identity; FINALIZED boundary; dispositive classification; package membership; external stream semantics; late arrival; conflict/review trigger; retention.

**Gate:** No finalization, receipt, post-finalization telemetry, or lifecycle-closure claim may PASS while unresolved.

### C-02 — Manifest, receipt, and final result atomicity

**Severity:** BLOCKER  
**Class:** Semantic gap + coupling  
**Confidence:** Strong inference

**Potential inconsistency:** A staged manifest → receipt → final result sequence can expose partial states. A single atomic record has different retry, recovery, and observability semantics. The post-finalization policy may also prohibit the telemetry needed to report or reconcile a partial publication.

**Decisions coupled:** NDP-08, ODR-07, ODR-03, ODR-04, ODR-06, ODR-08, NDP-02, NDP-03.

**Owner must define:** state machine; atomicity boundary; authoritative receipt issuer; digest binding; retry/idempotency; crash recovery; partial publication; whether receipt creation itself is finalization or precedes it.

**Gate:** No finalization-completeness or receipt-validity claim may PASS.

### C-03 — Decision immutability versus supersession

**Severity:** BLOCKER  
**Class:** Conditional conflict  
**Confidence:** Strong inference

**Potential inconsistency:** “Immutable decisions” and “superseded decisions” coexist only if supersession appends a new immutable decision and defines how the effective decision is resolved. Replacing or editing the original decision would violate immutable history. Refusal followed by retry may accidentally resemble supersession unless operation identity and authorization semantics are distinct.

**Decisions coupled:** ODR-08, NDP-03, NDP-02, ODR-03, NDP-08.

**Owner must define:** append-only history; supersession link; authority; effective time/scope; refusal semantics; retries; how historical runs resolve the decision effective at their own time.

**Gate:** No decision immutability, authorization lineage, or effective-decision claim may PASS.

### C-04 — Refusal, retry, and operation identity

**Severity:** HIGH  
**Class:** Coupling + semantic gap  
**Confidence:** Strong inference

**Potential inconsistency:** If a refusal is terminal for an operation, a retry under the same operation ID may violate the refusal. If a retry gets a new ID, the identity model must specify whether it is a new operation, continuation, or replacement. If authorization is refreshed but scope changes, the original refusal cannot be silently overwritten.

**Decisions coupled:** NDP-03, ODR-08, ODR-03, NDP-02, NDP-08.

**Owner must define:** operation identity across retries; refusal terminality; fresh authorization requirements; idempotency key; scope equivalence; audit linkage.

**Gate:** No action-after-refusal or retry-safety claim may PASS.

### C-05 — Obligation inventory versus test inventory

**Severity:** BLOCKER  
**Class:** Semantic gap  
**Confidence:** Explicit distinction required by v2.4

**Potential inconsistency:** A test matrix can be complete relative to a partial list of tests while the normative obligation population remains incomplete. Treating test rows as the obligation population creates circular completeness: the inventory cannot prove its own completeness.

**Decisions coupled:** ODR-06, NDP-01, NDP-02, ODR-05.

**Owner must define:** normative population authority; mapping from obligation to one or more tests; untested obligation states; zero-obligation proof; zero-test semantics; source reconciliation and freeze boundary.

**Gate:** No “all obligations satisfied” or complete coverage claim may PASS.

### C-06 — Canonicalization versus scope and inventory identity

**Severity:** HIGH  
**Class:** Dependency + semantic gap  
**Confidence:** Strong inference

**Potential inconsistency:** A digest is reproducible only if canonicalization inputs and scope membership are stable. If ODR-04 defines serialization but ODR-05/06 leave scope membership or inventory identity ambiguous, identical bytes can represent different logical populations or different populations can be hashed under the same declared scope.

**Decisions coupled:** ODR-04, ODR-05, ODR-06, NDP-02, NDP-01.

**Owner must define:** canonical input domain; scope grammar; stable IDs; ordering; excluded fields; null/absent semantics; inventory revision binding.

**Gate:** No digest-based completeness, scope integrity, or reproducibility claim may PASS.

### C-07 — Preservation event versus preservation proof

**Severity:** BLOCKER  
**Class:** Semantic gap  
**Confidence:** Explicit

**Potential inconsistency:** An event saying `fixture_preserved` records a claim or occurrence; it does not independently establish that the fixture was unchanged. Treating the event itself as proof collapses the claim and its verifier into one source.

**Decisions coupled:** ODR-01, ODR-09, NDP-04, ODR-03, ODR-02.

**Owner must define:** protected-object population; baseline authority; before/after observation; independent verifier; proof applicability; missing-proof behavior; proof retention.

**Gate:** No preservation or safe-cleanup claim may PASS solely on an event record.

### C-08 — Immutable fixtures versus mutable expected transitions

**Severity:** HIGH  
**Class:** Conditional conflict + coupling  
**Confidence:** Strong inference

**Potential inconsistency:** A test may legitimately expect state transition, while preservation rules prohibit changing the original fixture. Without a pre-action classification and separate output identity, a transition could be misclassified as fixture corruption or an intended mutation could erase evidence.

**Decisions coupled:** ODR-09, ODR-01, NDP-04, NDP-05, NDP-03.

**Owner must define:** fixture immutability class; classification time/authority; immutable input versus generated output; transition evidence; restoration policy; authorization and cleanup semantics.

**Gate:** No mutating fixture or cleanup action may proceed based on inferred mutability.

### C-09 — Cleanup disposition versus preservation and authorization

**Severity:** BLOCKER  
**Class:** Semantic gap + dependency  
**Confidence:** Strong inference

**Potential inconsistency:** `preserved`, `not_applicable`, and `separately_authorized` are not interchangeable outcomes. A cleanup operation that is separately authorized may still require preservation proof for unrelated objects. “Not applicable” requires a justified applicability decision, not merely absent evidence.

**Decisions coupled:** NDP-05, ODR-01, ODR-09, NDP-03, ODR-08.

**Owner must define:** disposition preconditions; protected-object boundary; authorization scope; proof obligations; recovery/rollback; who can classify not-applicable.

**Gate:** No cleanup, deletion, or mutation is authorized by this audit; cleanup-related qualification remains BLOCKED.

### C-10 — Durability tier versus preservation guarantee

**Severity:** HIGH  
**Class:** Coupling  
**Confidence:** Strong inference

**Potential inconsistency:** A preservation claim across process termination does not imply preservation across host crash or power loss. Conversely, a durability tier may define persistence without proving that unrelated protected data was not changed. A single “durable/preserved” label would conflate distinct properties.

**Decisions coupled:** ODR-02, ODR-01, ODR-09, NDP-06, ODR-03.

**Owner must define:** failure model; persistence boundary; protected-object scope; expected recovery; observation point; guarantees and exclusions per tier.

**Gate:** No claim may exceed the exact accepted failure model and evidence scope.

### C-11 — Independent observer versus source authority

**Severity:** BLOCKER  
**Class:** Semantic gap  
**Confidence:** Explicit

**Potential inconsistency:** A source may be authoritative for a narrow fact (e.g., platform-reported run metadata) without being independent for the semantic claim under review. Conversely, an independent observer may lack authority to define normative obligations. Authority and independence are separate dimensions and cannot substitute for one another.

**Decisions coupled:** ODR-03, ODR-01, ODR-06, evidence source registry, reviewer independence.

**Owner must define:** claim-specific authority; trust-domain boundaries; observer independence criteria; evidence chain; reviewer independence; conflict handling.

**Gate:** No independent-observation claim may PASS using only runner/probe outputs from the same hosted runner trust domain.

### C-12 — Evidence completeness versus evidence availability/retention

**Severity:** HIGH  
**Class:** Semantic gap + dependency  
**Confidence:** Strong inference

**Potential inconsistency:** A complete inventory at finalization can become unverifiable if evidence references expire or cannot be retrieved. A digest proves integrity only for bytes actually available; it cannot prove completeness of missing or inaccessible evidence.

**Decisions coupled:** ODR-06, ODR-01, ODR-02, evidence retention gap, NDP-08.

**Owner must define:** retention duration; durable retrieval; missing artifact handling; evidence closure point; archive integrity; reviewer access; claim expiration/revalidation policy.

**Gate:** Evidence that cannot be retrieved and verified cannot silently count as present.

### C-13 — Test requirement field versus obligation identity

**Severity:** MEDIUM  
**Class:** Dependency + semantic gap  
**Confidence:** Open question

**Potential inconsistency:** The existing `test_requirement` field may identify a test, an obligation, or a relation between them. If it is treated as both without a cardinality contract, a single test may appear to discharge multiple obligations without explicit coverage rationale.

**Decisions coupled:** NDP-01, ODR-06, NDP-02, ODR-05.

**Owner must define:** field semantics; cardinality; nullability; mapping table; validation rules; migration compatibility.

**Gate:** May be deferred only if no downstream claim or implementation relies on its unresolved semantics.

### C-14 — Finalization telemetry versus decision supersession

**Severity:** BLOCKER  
**Class:** Conditional conflict  
**Confidence:** Strong inference

**Potential inconsistency:** A later telemetry event that indicates an earlier decision was invalid may be labelled non-dispositive, while its operational effect is to trigger requalification or replace the effective decision. If it changes a qualification conclusion, it is dispositive in substance. If it cannot change the conclusion, the required response to adverse telemetry remains undefined.

**Decisions coupled:** ODR-07, ODR-08, NDP-07, NDP-08, ODR-03.

**Owner must define:** adverse telemetry taxonomy; review trigger; re-open/new-run policy; no-retroactive-edit rule; relationship to supersession and effective decision.

**Gate:** No post-finalization telemetry exception may be accepted without explicit adverse-event handling.

### C-15 — Decision package readiness versus actual approval authority

**Severity:** HIGH  
**Class:** Governance dependency  
**Confidence:** Explicit

**Potential inconsistency:** A complete decision template does not identify who has authority to make the decision. A PR author, reviewer, repository administrator, or workflow actor must not be assumed to possess project-level normative authority merely because of technical access.

**Decisions coupled:** all ODR/NDP items; v2.4 decision status model.

**Owner must define:** decision-maker identity; authority basis; scope of authority; approved channel; durable record; independent attestation.

**Gate:** No decision may be marked ACCEPTED until authority and approval channel are verified.

## 5. Cross-decision compatibility matrix

Legend:
- **X** = direct/conditional conflict or blocking semantic inconsistency.
- **D** = prerequisite/dependency.
- **C** = decisions must be co-specified.
- **E** = evidence-only relationship; does not by itself create a normative conflict.
- Blank = no material relationship identified in this bounded audit.

| Decision pair / cluster | Relationship | Finding |
|---|---|---|
| ODR-04 ↔ ODR-05 | D/C | Canonicalization requires exact scope grammar and digest inputs. |
| ODR-04 ↔ ODR-06 | D/C | Inventory revision and population must be bound into digest semantics. |
| ODR-06 ↔ NDP-01 | D/C | Test field cannot define normative obligation completeness by itself. |
| ODR-06 ↔ NDP-02 | D/C | Stable obligation identity and cardinality required. |
| ODR-07 ↔ NDP-07 | X/C | Post-finalization event policy must be identical across both contracts. |
| ODR-07 ↔ NDP-08 | X/C | Receipt/final-result protocol must respect finalization boundary. |
| ODR-07 ↔ ODR-08 | X/C | Adverse telemetry must not silently supersede a finalized decision. |
| ODR-03 ↔ ODR-07 | D/C | Event identity, ordering, and trust boundary determine telemetry admissibility. |
| ODR-03 ↔ ODR-08 | D/C | Journal must preserve decision/refusal/supersession lineage. |
| ODR-08 ↔ NDP-03 | D/C | Refusal and retry behavior must preserve immutable decision history. |
| ODR-08 ↔ NDP-02 | D/C | Supersession and retry require stable identity/cardinality. |
| ODR-01 ↔ ODR-09 | D/C | Preservation proof depends on immutable/mutable object classification. |
| ODR-01 ↔ NDP-04 | C | Preservation event and proof must remain distinct. |
| ODR-09 ↔ NDP-05 | D/C | Cleanup state requires artifact classification and authorization. |
| ODR-02 ↔ ODR-01 | C | Failure model bounds preservation guarantee. |
| ODR-02 ↔ NDP-06 | D/C | NDP durability terms must match ODR failure tiers. |
| ODR-03 ↔ ODR-01 | E/C | Observer independence affects proof strength, not just event schema. |
| ODR-06 ↔ NDP-08 | D/C | Finalization must bind a complete, frozen obligation/evidence population. |
| NDP-02 ↔ NDP-03 | D/C | Retry and refusal semantics need operation identity. |
| NDP-03 ↔ NDP-05 | D/C | Cleanup requires valid authorization and refusal semantics. |

This matrix is a review aid, not a certified graph. It does not claim that omitted pairs are independent in every implementation.

## 6. Circularity and hidden-default audit

The following circular reasoning patterns must be prohibited:

1. **Inventory self-validation:** deriving the complete obligation set from the test list, then using that test list to prove all obligations are covered.
2. **Proof self-attestation:** treating a preservation event emitted by the acting process as independent proof that the action preserved the object.
3. **Digest-as-authority:** treating a valid digest as proof that the underlying source was authoritative or complete.
4. **Telemetry relabelling:** declaring a later event non-dispositive by name while allowing it to change the effective qualification result.
5. **Supersession by overwrite:** editing the previous decision and then claiming immutable decision history.
6. **Implicit retry authorization:** treating a retry as permitted because it reuses a previous operation identity or because a refusal was not separately persisted.
7. **Not-applicable by absence:** inferring a proof obligation does not apply because no proof was produced.
8. **Readiness-by-PR:** treating PR creation, review, merge, or workflow success as owner approval of normative semantics.
9. **Retention-by-reference:** treating an evidence reference or digest as proof that the referenced bytes remain available.
10. **Tier inflation:** extrapolating from bounded synthetic filesystem correlation to stronger durability or production guarantees.

Each pattern is a fail-closed review condition until an explicit normative rule and qualified evidence address it.

## 7. Proposed consistency invariants for owner consideration

These are non-binding candidate invariants. They must not be treated as accepted requirements until the owner approves them.

- **I-01 — No implicit semantics:** every lifecycle, identity, authority, and failure-model term used in an acceptance claim has an explicit versioned definition.
- **I-02 — Immutable history:** accepted decisions and historical evidence are append-only; correction or supersession creates a linked new record under approved ODR-08 semantics.
- **I-03 — Complete population first:** obligation completeness is established from an authoritative population independent of the test inventory.
- **I-04 — Proof distinct from assertion:** an event asserting preservation is not itself sufficient proof of preservation.
- **I-05 — Scope-bound digest:** every digest claim binds a versioned canonicalization profile and exact scope/population.
- **I-06 — Finalization boundary:** no post-finalization item can change the finalized package unless an explicitly approved new lifecycle/requalification path is invoked.
- **I-07 — Authorization lineage:** every mutating action is traceable to valid authorization for the exact action, scope, and operation identity.
- **I-08 — Failure-model boundedness:** every durability/preservation claim states its failure model and excludes unsupported stronger conditions.
- **I-09 — Independent claim verification:** evidence authority, observer independence, and reviewer independence are assessed separately.
- **I-10 — Explicit deferral:** deferred decisions keep all dependent claims/gates blocked and cannot be replaced by legacy defaults.

## 8. Dependency cycle review

No certified dependency graph is available. The following potential cycles require resolution before a DAG can be asserted:

| Potential cycle | Why it may cycle | Required break condition |
|---|---|---|
| ODR-06 inventory ↔ NDP-01 test mapping | Inventory completeness may depend on tests while test coverage is derived from inventory. | Normative obligation population must be authoritative independently of test list. |
| ODR-07 finalization ↔ NDP-08 receipt | Receipt may be required to finalize, while finalization may be required to issue receipt. | Owner must define exact state transition and atomicity/commit boundary. |
| ODR-08 supersession ↔ ODR-07 telemetry | Telemetry may change effective decision, while decision policy determines whether telemetry is dispositive. | Define adverse telemetry and supersession semantics together. |
| ODR-01 preservation ↔ ODR-09 classification | Proof obligations depend on object class, while classification itself may require observing mutation outcomes. | Classification must be pre-action, authorized, and independently reviewable. |
| ODR-03 observer ↔ evidence authority | Observer trust may be judged by evidence registry, while registry qualification may rely on observer evidence. | Separate authority, independence, and reviewer assessment criteria. |

These are **potential logical cycles**, not proof that the underlying implementation contains a graph cycle. The owner must define the normative break conditions.

## 9. Decision order constraints

The audit identifies partial ordering constraints, not a total sequence:

1. Decision authority and approval channel must be verified before any normative decision can be accepted.
2. The obligation population and identity model must be defined independently of test coverage.
3. Canonicalization and scope/digest semantics must be aligned before digest-based claims.
4. Refusal, retry, and supersession semantics must be aligned before action-lifecycle claims.
5. Fixture classification, preservation proof, and cleanup authorization must be aligned before any mutation-related qualification.
6. Durability tiers and failure models must be accepted before making durability claims.
7. Event journal, independent observer, finalization, and receipt semantics must be reconciled before lifecycle closure claims.
8. A reviewed dependency graph must be produced only after the owner decisions it represents are recorded.

No technical work should be initiated merely to make one of these decisions easier to choose unless that evidence-gathering activity is separately authorized.

## 10. Decision disposition and gate table

| Area | Current state | Gate |
|---|---|---|
| ODR-01 preservation proof | OPEN | BLOCKED |
| ODR-02 durability tiers | OPEN | BLOCKED |
| ODR-03 journal/observer | OPEN | BLOCKED |
| ODR-04 canonicalization | OPEN | BLOCKED |
| ODR-05 scope/digest | OPEN | BLOCKED |
| ODR-06 obligation inventory | OPEN | BLOCKED |
| ODR-07 finalization/telemetry | OPEN; explicit proposal conflict | BLOCKED |
| ODR-08 decision immutability/supersession | OPEN | BLOCKED |
| ODR-09 fixture/preservation classification | OPEN | BLOCKED |
| NDP-01 test requirement consistency | unapproved | BLOCKED where relied upon |
| NDP-02 identity/cardinality | unapproved | BLOCKED |
| NDP-03 authorization/refusal | unapproved | BLOCKED |
| NDP-04 preservation proof/event | unapproved | BLOCKED |
| NDP-05 cleanup disposition | unapproved | BLOCKED |
| NDP-06 durability | unapproved | BLOCKED |
| NDP-07 telemetry/finalization | unapproved | BLOCKED |
| NDP-08 manifest/receipt/result | unapproved | BLOCKED |

No item is marked ACCEPTED, REJECTED, DEFERRED, or CLOSED by this audit.

## 11. Required owner review outputs

Before a consistency graph can be certified, the authorized owner/review process must produce:

1. Verified decision authority and approval channel.
2. One complete decision record per ODR/NDP item, including explicit rejection or deferral where applicable.
3. A conflict-resolution record for C-01 through C-15, including accepted scope and residual risks.
4. An explicit decision on candidate invariants I-01 through I-10.
5. A versioned dependency graph with edge types, rationale, and cycle analysis.
6. A traceability map from each accepted decision to affected contracts, schemas, validators, runtime claims, and evidence requirements—without changing those artifacts until separately authorized.
7. Independent review attesting that no unresolved contradiction is hidden by terminology or scope narrowing.

## 12. Stop conditions

Retain FAIL / BLOCKED and stop further qualification progression if:
- a direct conflict remains unresolved for the claimed scope;
- a semantic term can be interpreted in two materially different ways;
- a dependency cycle has no owner-approved break condition;
- evidence authority is confused with observer or reviewer independence;
- a deferred decision is needed by a downstream claim;
- a proposed resolution would mutate or reinterpret historical artifacts;
- a decision is inferred from a draft, code behavior, PR status, or workflow output rather than recorded owner authority.

## 13. Explicit non-authorization

This document authorizes no implementation, schema, validator, runtime, workflow, test, fixture, installer/updater/uninstaller, filesystem, cleanup, or data mutation. It authorizes no tests, probes, workflow dispatch, fault injection, external observer procurement, evidence collection, historical artifact retrieval/mutation, or merge.

PRs #93–#97 remain independent draft proposals. Runs #2–#5 and their artifacts remain unchanged.

**Final disposition:** This audit identifies blocking cross-decision conflicts and semantic gaps; it closes none of them. ODR-01..09 remain OPEN; NDP-01..08 remain unapproved; dependency graph remains uncertified; HPR-02 remains FAIL / BLOCKED.
