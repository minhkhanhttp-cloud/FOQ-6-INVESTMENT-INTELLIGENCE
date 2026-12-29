# O3D-03 JQ-04 — Closure, Late Evidence, and Finalization Owner Decision Package v0.1

**Status:** Historical option-analysis package; Owner selected Option C as the JQ-04 design direction on 2026-12-29; the decision record is authoritative for the selection. This package remains non-normative.  
**Parent architecture:** ODR-03 / O3D-03 Option B — typed Action Observation (AO) plus independently collected Independent Operation Journal (IOJ).  
**Related accepted design directions:** JQ-01 Option C; JQ-02 Option C; JQ-03 Option C.  
**Scope:** Documentation and decision analysis only.  
**Current interim restriction:** Under the accepted JQ-02 decision, zero/silent AO or IOJ records MUST NOT support a “no protected operation occurred” conclusion until JQ-01, JQ-03, and JQ-04 are sufficiently specified, reviewed, and qualified for the claimed scope.

## 1. Decision question

What evidence and governance conditions are required to declare an AO/IOJ observation interval closed, handle records that are delayed, buffered, reordered, discovered after apparent closure, or received after finalization, and preserve the integrity of any already-issued result?

JQ-04 must prevent two opposite errors:

1. **Premature closure:** treating a quiet source, successful process exit, empty queue indication, elapsed wall-clock period, or final status flag as proof that all in-scope evidence has arrived.
2. **Silent retroactive change:** allowing later evidence to alter a previously finalized evidence set or result without preserving the original state, provenance, and decision history.

The decision must define a bounded and auditable claim. It must not promise that evidence can never arrive late, nor let unresolved lateness be silently ignored.

## 2. Evidence basis and source boundaries

This package was prepared against the following repository artifacts and current statuses:

1. JQ-01 Owner Decision Record — Option C and its package: accepted discovery-authority design direction; detailed catalogue/profile/discovery/coverage semantics remain incomplete.
2. JQ-02 Owner Decision Record — Option C and its package: accepted layered dual-source negative-evidence design direction; the interim no-negative-conclusion rule remains controlling.
3. JQ-03 package — Option C: accepted layered independent-correlation design direction; detailed correlation semantics remain proposed and non-normative.
4. O3D-03 Independent Operation Journal Qualification Specification v0.1: proposed, non-normative architecture specification. Its proposed disposition for a record arriving after the declared closure boundary is BLOCKED pending an approved closure/late-evidence rule; it prohibits silently backfilling a finalized package.
5. HPR-02 Cleanup Lifecycle Evidence Supplement v0.1.0-draft: a separate cleanup-lifecycle supplement proposal. Its CLS-05/06/07 clauses discuss evidence closure, finalization, and post-finalization mutation, but explicitly defer durability and terminality details.
6. HPR-02 Owner Decision Register v0.1 in PR #76: a separate register listing ODR-02 (durability tiers), ODR-04 (canonical JSON), and ODR-07 (post-finalization telemetry policy) as OPEN in that register's source revision.

**Important scope distinction:** JQ-04 concerns closure and late evidence for the O3D-03 AO/IOJ observation/reconciliation evidence. ODR-07 concerns post-finalization telemetry in the separate cleanup-lifecycle decision register. Their subject matter intersects, but this package does not assert a formal ID crosswalk or treat ODR-07 as the JQ-04 decision. Likewise, the cleanup supplement is a related design reference, not automatically normative authority for JQ-04.

## 3. Governing constraints inherited from JQ-01/JQ-02/JQ-03

Any JQ-04 option must preserve:

- The frozen plan, catalogue/profile versions, platform/build, application/runtime, tier/capability, run/test/fixture context where applicable, and declared observation interval define the shared comparison boundary.
- AO and IOJ remain independent sources with distinct source identities, source epochs, provenance, health, continuity, integrity, and coverage attestations.
- Shared boundary equality does not require AO and IOJ source identities or source epochs to be equal.
- JQ-03 correlation outcomes, including MATCHED, do not establish authorization, coverage completeness, interval closure, or PASS.
- Unmatched, conflicting, duplicate/replay, unknown, reordered, misbound, or otherwise unresolved records cannot be silently discarded or coerced into a complete result.
- Zero records observed remains a raw source observation; it is not proof of no operation.
- Unknown, missing, delayed, unverifiable, or incomplete evidence remains BLOCKED unless positive evidence independently establishes prohibited, unauthorized, unbound, or out-of-scope activity, which remains FAIL under the governing rule.
- A bounded negative conclusion cannot be finalized while a material coverage, health, continuity, integrity, reconciliation, or closure question remains unresolved.
- No result from JQ-04 alone establishes HPR-02 PASS, Phase A approval, Phase B authorization, or release.

## 4. Terms used for option analysis

These are working descriptions for this decision package, not a normative event vocabulary:

- **Observation interval:** the declared bounded period during which AO and IOJ coverage is claimed.
- **Closure boundary:** the declared point or condition after which the evidence set for that interval is proposed to be treated as closed.
- **Closure request:** an indication that in-scope activity is intended to stop and the sources should enter their closure procedures.
- **Source closure evidence:** source-specific evidence about its final covered position, health, continuity, loss state, and handling of buffered records.
- **Late evidence:** a record or evidence item pertaining to the declared interval that becomes available after the expected or declared closure point.
- **Post-closure operation:** an operation occurring after the declared interval boundary; it is not automatically late evidence for the earlier interval.
- **Finalization:** the act of freezing a defined evidence set and its associated assessment/result as a separately identifiable version.
- **Reassessment:** a separately recorded evaluation prompted by newly discovered evidence or a corrected evidence interpretation. It must not silently overwrite the original finalized record.

The distinction between late evidence and a post-closure operation is essential: event occurrence time, source observation time, record creation time, and record receipt/ingestion time may differ. No single timestamp is presumed authoritative by this package.

## 5. Option A — Strict source-terminal closure

### Description

A run may be closed only after each required source provides an independently verifiable terminal closure statement for the exact frozen boundary and interval. Finalization is permitted only after both source closure states, all required evidence, and reconciliation are complete. No record is accepted into the finalized evidence set after that terminal boundary.

Any subsequently discovered record is retained separately and causes the affected claim to be treated as unresolved pending a separately governed reassessment; it is never silently inserted into the original finalized set.

### Advantages

- Strong and simple mental model: one evidence set, one terminal boundary.
- Reduces ambiguity about which records belong to the finalized result.
- Makes missing source closure evidence fail closed.

### Weaknesses and risks

- Requires a defensible definition of “terminal” for independently operating sources.
- A source may be unable to prove that no buffered or delayed record remains.
- Strict terminality can be difficult to reconcile with asynchronous collection and eventual delivery.
- A terminal statement can itself be incomplete or untrustworthy unless its provenance, integrity, and failure model are qualified.

### Questions left open

- What source evidence is sufficient to establish terminality without assuming a specific API or technology?
- How are buffered records, pending writes, source restart, clock discontinuity, and transport delay handled?
- How is a later-discovered record classified without rewriting the original result?

### Not implied

This option does not select a particular sequence number, watermark, clock, queue-drain API, acknowledgement protocol, or durability tier.

## 6. Option B — Bounded close-and-drain protocol

### Description

Closure is a multi-stage, bounded protocol. The run first declares the end of in-scope operations, then obtains source-specific closure/health evidence and resolves evidence known to be pending within a separately declared close-and-drain boundary. Finalization is allowed only when both sources establish the required state for the same declared boundary and all reconciliation obligations are resolved.

A record that arrives after the approved drain/closure boundary is not silently added. It is handled as late evidence under a separate reassessment policy.

### Advantages

- Acknowledges that independent sources may buffer or deliver records asynchronously.
- Makes the closure process explicit rather than equating process exit with evidence completion.
- Can support bounded operational workflows if source capabilities and limits are qualified.

### Weaknesses and risks

- The bounded drain condition may be mistaken for proof that no later record can exist.
- Choosing a timeout or waiting period without source-specific evidence would create arbitrary assurance.
- Different sources may have different buffering and delivery guarantees.
- The protocol can become technology-specific if the evidence contract prescribes mechanisms prematurely.

### Questions left open

- What makes the drain boundary defensible for each source and failure model?
- Can each source prove its final covered position and disclose loss/overflow/restart gaps?
- How are disagreements between AO and IOJ closure positions handled?
- What happens if one source closes successfully while the other remains unknown?

### Not implied

No duration, retry count, watermark algorithm, clock source, queue API, source acknowledgement format, or platform-specific behavior is selected.

## 7. Option C — Immutable finalization plus separately versioned late-evidence reassessment

### Description

The evidence package is finalized as an immutable, explicitly bounded snapshot once all required closure conditions for that snapshot are met. Evidence discovered later is preserved in a distinct, linked late-evidence/reassessment record or package. It does not mutate the original snapshot. A new assessment determines whether the late evidence:

- is irrelevant to the original interval/boundary;
- is relevant but does not change the original disposition;
- invalidates the original completeness/negative-evidence claim;
- establishes a positive prohibited/unauthorized/out-of-scope operation;
- remains unresolved and therefore requires BLOCKED status for the affected claim.

The original finalized snapshot and its original result remain inspectable. Any later assessment is a new version with explicit lineage and impact, not an overwrite.

### Advantages

- Preserves audit history and avoids silent retroactive mutation.
- Allows late evidence to be handled without pretending that delayed delivery is impossible.
- Separates the original closure claim from a later reassessment and its evidence.
- Supports explicit impact analysis for downstream decisions.

### Weaknesses and risks

- Requires careful version/lineage and result-supersession semantics.
- May leave an earlier result visible even after later evidence undermines it; user-facing status must clearly identify the current effective assessment.
- Could create confusion if “finalized” is incorrectly interpreted as “immune to later challenge.”
- Requires a rule for whether and how dependent gate decisions are reopened or re-evaluated.

### Questions left open

- Which later evidence is material to the original interval?
- Who or what may initiate reassessment, and under what authority?
- How is the currently effective assessment identified without deleting the historical one?
- What happens to downstream PASS/approval decisions that relied on an earlier assessment?
- How are duplicate, replayed, conflicting, or unverifiable late records treated?

### Not implied

This option does not authorize automatic reopening, automatic gate changes, or automatic PASS/FAIL recomputation. Those require explicit governance and qualification rules.

## 8. Option D — Defer final negative-evidence closure

### Description

Until closure, late-evidence, and finalization semantics are fully specified and qualified, no JQ-02 bounded negative-evidence conclusion is permitted. The system may preserve raw observations and intermediate reconciliation, but the absence of records cannot be elevated to a final no-operation claim.

### Advantages

- Safest interim position while source closure guarantees and late-evidence semantics are unknown.
- Avoids premature normative commitment.
- Aligns with the accepted JQ-02 interim restriction.

### Weaknesses

- Does not provide a long-term closure architecture.
- Prevents final negative-evidence conclusions until a later decision and qualification.
- Can leave runs in BLOCKED status even when no positive prohibited activity is observed.

### Permissible scope

Record raw source observations and explicit unresolved closure conditions. Do not declare the evidence interval complete or issue a bounded no-operation conclusion.

## 9. Comparison matrix

| Criterion | A — Strict terminal | B — Bounded close-and-drain | C — Immutable snapshot + reassessment | D — Defer |
|---|---|---|---|---|
| Explicit source closure evidence | Required | Required | Required for each snapshot | Not yet sufficient for final claim |
| Accommodates asynchronous delivery | Limited; must prove terminality | Explicitly addressed within bounded protocol | Addressed through later reassessment | Avoids final claim |
| Prevents silent mutation | Yes | Yes, if separately governed | Yes, by immutable versioning | Yes, by withholding finalization |
| Handles later-discovered evidence | Separate unresolved reassessment | Separate late-evidence handling | Explicit linked reassessment model | Remains unresolved/BLOCKED |
| Supports bounded negative conclusion | Only after qualified terminality | Only after qualified drain/closure | Only after qualified snapshot closure; later challenge remains possible | No |
| Main risk | Unprovable terminality | Arbitrary/unsupported drain boundary | Complex effective-version semantics | No final conclusion |
| Current safe interim fit | No selection | No selection | No selection | Consistent with current JQ-02 interim rule |

## 10. Proposed conservative disposition principles for review

The following are proposed principles for Owner review, not an approved normative table:

| Evidence condition | Proposed disposition |
|---|---|
| Required source closure evidence absent, unknown, or unverifiable | BLOCKED |
| AO and IOJ assert incompatible closure boundaries or source positions | BLOCKED pending resolution |
| Source reports loss, overflow, restart gap, incomplete drain, or unresolved pending records | BLOCKED for any claim spanning the affected interval |
| Record arrives after the declared closure point and its relationship to the interval is unresolved | BLOCKED; preserve it and do not silently backfill |
| Record is positively established as belonging to the closed interval and changes the evidence interpretation | Require separately versioned reassessment; do not mutate the original snapshot |
| Late record positively establishes prohibited, unauthorized, unbound, or out-of-scope activity | FAIL under the existing positive-evidence rule; preserve original and reassessment lineage |
| Record is positively established as a post-closure operation outside the earlier interval | Assess under the applicable subsequent run/obligation; do not misclassify it as evidence for the earlier interval |
| Duplicate/replayed or conflicting late records remain unresolved | BLOCKED |
| Only zero records or quiet sources are available | Raw observation only; no no-operation conclusion |
| Closure is complete but JQ-01 coverage or JQ-03 reconciliation remains unresolved | BLOCKED; closure cannot repair upstream evidence gaps |
| Finalization receipt or evidence-set identity is missing/incomplete | BLOCKED |
| A later record silently overwrites or alters a finalized evidence set | Treat as a finalization-integrity violation under a separately approved rule; do not accept the mutated package |

A later normative contract must define exact classification rules and precedence. This proposal does not create new FAIL conditions solely from missing or uncertain evidence.

## 11. Dependencies and interfaces

JQ-04 cannot be finalized independently of:

1. **JQ-01 — Operation Discovery Authority:** exact catalogue/profile and frozen-plan boundary, applicability, and coverage semantics.
2. **JQ-02 — Negative Evidence and Coverage Completeness:** the accepted rule that no bounded negative conclusion is permitted before JQ-01/JQ-03/JQ-04 are sufficiently specified, reviewed, and qualified.
3. **JQ-03 — AO/IOJ Reconciliation:** source-local identities, multiplicity, ordering, duplicate/replay, mismatch, and unresolved correlation semantics.
4. **ODR-03 / O3D-03 architecture:** independent AO/IOJ source model; JQ-04 cannot turn one source into the other's closure authority.
5. **Related but distinct ODR decisions in the cleanup-lifecycle register:** ODR-02 durability tiers may constrain what persistence/flush claim can be made; ODR-04 canonical JSON may constrain future digest/manifest semantics; ODR-07 addresses post-finalization telemetry in that separate register. These are relevant interfaces, not a formal JQ-04 crosswalk, and remain OPEN in the inspected PR #76 register revision.
6. **Higher-level HPR-02 evidence/gate rules:** JQ-04 closure cannot independently establish HPR-02 PASS or phase/release approval.

Any future reuse of cleanup-lifecycle clauses (including CLS-05/06/07) requires explicit source/authority and compatibility review. No automatic normative incorporation is proposed.

## 12. Questions that must remain open until explicitly decided

This package intentionally does not select:

- the authoritative time/ordering model or whether any source watermark exists;
- the exact meaning of source “end”, “closed”, “drained”, “complete”, or “terminal”;
- a grace period, timeout, retry count, polling frequency, or maximum delivery delay;
- source acknowledgement, queue-drain, flush, read-back, or persistence mechanisms;
- whether closure is one-phase or multi-phase;
- whether and how a finalized assessment can be superseded or reopened;
- the exact late-evidence classification and precedence table;
- the finalization receipt, manifest, digest, signature, or canonicalization format;
- the identity and authorization of actors permitted to request closure or reassessment;
- schema fields, event types, diagnostic codes, validator rules, runtime behavior, or qualification acceptance thresholds.

No implementation default may silently resolve these questions.

## 13. Owner decision — recorded separately

The Owner selected **Option C — Immutable finalization plus separately versioned late-evidence reassessment** on 2026-12-29 (Asia/Ho_Chi_Minh). The selection is recorded in the separate JQ-04 Owner Decision Record, which is the direct record of the Owner's selection and governs over this historical option prompt.

The accepted scope is design direction only. It does not make this package normative, close JQ-04, authorize qualification, or grant implementation or merge authority. Detailed specification, consistency review, qualification, and any future governance approvals remain separate and outstanding.

## 14. Governance and authorization boundary

This package is proposed documentation and decision analysis only. It does not:

- amend or normatively adopt PR #64, the O3D-03 specification, or the cleanup-lifecycle supplement;
- create a formal crosswalk between JQ-04 and ODR-02/04/07;
- select a closure algorithm, clock, watermark, timeout, schema, digest, source technology, or diagnostic code;
- authorize schema, validator, runtime, instrumentation, collector, adapter, workflow, installer, or test implementation;
- authorize filesystem, fixture, cleanup, migration, preservation, or user-data operations;
- authorize T0/T1/T2/T3/T4 execution or qualification;
- authorize changes to Runs #2–#5;
- authorize merge of this or any stacked PR;
- close JQ-01, JQ-02, JQ-03, JQ-04, or ODR-03;
- establish HPR-02 PASS, Phase A approval, Phase B authorization, or release.

**Current status remains:** JQ-01/02/03 ACCEPTED as design directions only; JQ-04 Option C ACCEPTED as design direction only (JQ-04 is not closed); ODR-03 PARTIALLY ACCEPTED; HPR-02 FAIL / BLOCKED; Phase A NOT APPROVED; Phase B NOT AUTHORIZED; Runs #2–#5 unchanged.

## 15. Provenance

Prepared by reviewing the exact JQ-01/JQ-02/JQ-03 decision artifacts, O3D-03 specification v0.1, HPR-02 Cleanup Lifecycle Evidence Supplement v0.1.0-draft, and the ODR register revision in PR #76. The source records have different scopes and authority; this package identifies their interfaces without asserting undocumented formal equivalence. This document is not independent evidence of an external identity-verification process and does not supersede its source artifacts.
