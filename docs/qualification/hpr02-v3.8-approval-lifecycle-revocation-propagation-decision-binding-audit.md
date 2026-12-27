# HPR-02 v3.8 — Approval Lifecycle, Revocation Propagation & Decision Binding Audit

- **Document status:** DRAFT — NON-NORMATIVE; proposed audit contract only.
- **Assessment status:** HPR-02 remains **FAIL / BLOCKED**.
- **Gate status:** QG-00 through QG-12 remain **BLOCKED**.
- **Implementation authorization:** NOT GRANTED.
- **Scope:** Document-only approval lifecycle and decision-binding analysis. This document creates no approval or authority.

## 1. Purpose

HPR-02 v3.7 proposed boundaries for principal authority, approval scope, and delegation. Those controls establish who may approve an action. They do not, by themselves, establish whether an approval remains applicable after the approved object changes, a condition is unmet, an approver withdraws, authority is revoked, or downstream decisions have already relied on the approval.

This v3.8 proposal examines the lifecycle of an approval from request through decision, activation, reliance, amendment, expiry, withdrawal, revocation, supersession, and archival.

The central question is:

**Can every approval be reconstructed as a time-bounded, scope-bounded decision over an exact object version, with explicit conditions and an auditable lifecycle, and can every downstream reliance be identified when that approval changes status?**

An approval is not a timeless boolean property. It is a decision event with defined subject, scope, authority, conditions, validity, and reliance boundaries.

## 2. Scope and non-goals

This is a document-only proposal. It does not:
- grant, withdraw, revoke, or modify any real approval or authority;
- approve this document, any PR, evidence, gate, exception, risk, implementation, test, migration, or deployment;
- change HPR-02, QG, ODR, NDP, or historical Run #2–#5 status;
- implement approval workflows, schemas, validators, state machines, notifications, or runtime enforcement;
- change repository permissions, branch protection, secrets, deployments, or external systems;
- run tests, probes, permission checks, fault injection, workflow dispatches, or evidence collection;
- assert that an existing approval registry or revocation mechanism is operational.

All states and controls below are conceptual proposals for owner review.

## 3. Approval object model

A future approval record SHOULD distinguish the following objects:

- **Approval request:** a request for a named decision on a defined object and scope.
- **Approval subject:** the artifact, claim, evidence package, exception, risk, gate, release, or action being considered.
- **Subject version:** an immutable identifier or content digest for the exact version reviewed.
- **Approval decision:** an attributable approve, reject, abstain, defer, or request-changes event.
- **Approval condition:** a prerequisite or constraint that must be met before the approval becomes effective or may be relied upon.
- **Approval instance:** the lifecycle record linking request, decision, conditions, changes, and closure.
- **Approval snapshot:** the exact evidence, policy, authority, and subject versions considered.
- **Reliance event:** a downstream action or decision that explicitly uses an approval.
- **Lifecycle event:** a recorded transition such as activation, suspension, withdrawal, revocation, expiry, or supersession.

These objects must not be collapsed into a single mutable status field. A status view may be derived, but the underlying events and their causal relationships must remain reconstructable.

## 4. Approval lifecycle model

The following is a conceptual lifecycle, not an implemented state machine:

1. **DRAFT_REQUEST** — request is being prepared and is not available for reliance.
2. **SUBMITTED** — request is formally submitted with a defined subject, version, scope, and requested action.
3. **IN_REVIEW** — authorized reviewers are assessing the request.
4. **DECIDED** — a decision event has been recorded, but any required conditions may remain unmet.
5. **CONDITION_PENDING** — approval is conditional and cannot be relied upon beyond explicitly permitted provisional uses.
6. **ACTIVE** — required conditions are met and the approval is within its validity interval.
7. **SUSPENDED** — reliance is temporarily prohibited pending a defined review or event.
8. **WITHDRAWN** — the request or decision has been withdrawn by an actor with the relevant authority, subject to policy.
9. **REVOKED** — an authorized revocation event terminates prospective reliance.
10. **EXPIRED** — the approval's validity interval has ended.
11. **SUPERSEDED** — a later approval explicitly replaces this approval for a defined scope.
12. **CLOSED** — lifecycle administration is complete; this does not imply approval or successful outcome.

The lifecycle must distinguish a request withdrawal from an approver's withdrawal of a prior decision, and both from revocation by an authorized governance actor.

A state label alone cannot establish a valid transition. Each transition requires an attributable event, valid authority, defined preconditions, and a record of its effect on downstream reliance.

## 5. Request completeness and review entry

A request SHOULD identify:
- unique request and approval-instance identifiers;
- requester principal and authority to request;
- exact subject identifier and immutable version reference;
- requested action and bounded scope;
- decision class and applicable policy version;
- evidence snapshot and claim references;
- required approvers, quorum, and independence constraints;
- conditions proposed or required;
- requested effective time and validity duration;
- known dependencies and downstream consumers;
- conflicts of interest and required recusals.

An incomplete request may be returned, held, or rejected. Submission must not be interpreted as review completion or approval.

If the subject changes while review is in progress, the request must either remain bound to the original version or be explicitly amended and re-reviewed. A moving branch, mutable URL, or unpinned document name is not sufficient version binding by itself.

## 6. Decision semantics and multi-party approval

A decision event SHOULD capture:
- decision-maker principal and authentication context;
- authority grant and delegation chain;
- decision action and scope;
- exact subject version and approval snapshot;
- decision outcome and rationale;
- conditions, limitations, exclusions, and validity interval;
- event time, record time, and authoritative sequence;
- required co-approvals, quorum, recusals, and independence evidence;
- any dissent, abstention, or unresolved issue.

Multi-party approval must define whether the decision rule is unanimity, majority, quorum, designated-role concurrence, or another owner-approved rule. A partial set of approvals must not be represented as complete unless the rule explicitly permits it.

Approvals must be counted against distinct eligible principals and valid authority grants. Shared accounts, duplicate identities, dependent approvers, or conflicted reviewers must not silently satisfy independence requirements.

A rejection, abstention, or request for changes must remain visible. It must not be overwritten by a later positive decision. A later decision is a new event with explicit relationship to prior decisions.

## 7. Conditions and activation

Approval decision and approval activation are separate concepts.

A conditional approval must enumerate:
- each condition and its acceptance criteria;
- the party authorized to verify completion;
- required evidence and evidence version;
- deadline or expiry;
- whether any narrowly defined provisional reliance is allowed;
- consequences of non-fulfilment or late fulfilment.

Conditions are not satisfied by assertion, silence, a successful downstream action, or a changed status label. Their fulfilment requires the prescribed evidence and authorized verification.

If a condition is not met by its deadline, the approval must remain inactive, expire, or be escalated under an explicit policy. A condition must not be silently waived. Any waiver is a separate decision requiring its own authority and rationale.

## 8. Exact subject and version binding

Every approval must bind to a stable subject identity and version. Depending on the object, this may include:
- repository commit and file path;
- document revision and content digest;
- evidence item and derivative identifiers;
- claim or gate definition version;
- policy and control version;
- release or deployment artifact digest;
- data migration plan and target scope.

The record must also state whether the approval covers:
- the exact version only;
- a narrowly defined set of subsequent non-material changes;
- a version family under an explicit change-control rule.

No general presumption of approval inheritance is permitted. A new version must not inherit approval merely because its title, path, branch, or author is unchanged.

## 9. Change impact and reapproval

A change after approval must be assessed against the approval's stated scope and materiality rules.

Potentially material changes include:
- altered claims, requirements, conclusions, or acceptance criteria;
- changed evidence, provenance, completeness, or review snapshot;
- changed risk, threat, data scope, or operational impact;
- changed code, schema, configuration, or deployment artifact;
- changed policy, authority, or required control;
- changed conditions, dependencies, or intended use.

A future policy should define change classes such as non-material, material, scope-expanding, risk-increasing, and indeterminate. The classification itself must be attributable and reviewable.

When materiality is unknown, the safe default for consequential reliance is hold pending assessment. Reapproval may be required for the whole subject or only the affected scope, but partial validity must be explicit and technically understandable.

An approval must not be silently rebound to a new version. Reapproval creates a new decision event and preserves the previous approval history.

## 10. Withdrawal, suspension, revocation, expiry, and supersession

These events have different meanings:

- **Withdrawal:** an authorized party retracts a request or, where policy permits, withdraws their own prior approval.
- **Suspension:** temporary restriction of reliance while an issue is investigated or a condition is checked.
- **Revocation:** authorized termination of prospective validity because the approval is no longer acceptable or its basis has failed.
- **Expiry:** automatic end of validity at a defined time or event.
- **Supersession:** replacement by a new approval with explicit scope and lineage.

Every such event SHOULD state:
- event identifier and event type;
- actor and authority basis;
- target approval and version;
- effective time and recorded time;
- reason and supporting evidence;
- scope of effect;
- whether prospective reliance is prohibited;
- treatment of already completed downstream actions;
- notification and reassessment requirements;
- appeal or reconsideration path, if applicable.

A withdrawal or revocation must not erase the original approval. The audit history must retain both the original decision and the later lifecycle event.

## 11. Revocation propagation and downstream reliance

An approval may be relied upon by multiple downstream decisions, gates, evidence packages, implementation plans, or operational actions. A future design SHOULD maintain an explicit reliance relationship.

For each reliance event, record:
- downstream decision or action identifier;
- approval identifier and exact version relied upon;
- time of reliance;
- relying principal and authority;
- scope of reliance;
- downstream object/version;
- whether reliance was provisional or final;
- reversibility and remediation options.

When an approval is suspended, revoked, expired, or superseded, the impact assessment should identify all known dependent decisions and actions.

Propagation must distinguish:
1. **Notification:** relevant consumers are informed of the lifecycle event.
2. **Reliance restriction:** new reliance is blocked or constrained.
3. **Impact assessment:** existing dependent decisions are identified and classified.
4. **Revalidation:** an authorized reviewer determines whether a downstream decision remains valid.
5. **Remediation:** corrective, rollback, containment, or reapproval actions are considered.
6. **Closure:** the impact record is closed with rationale and residual uncertainty.

A revocation event does not automatically prove every historical downstream action was invalid. It does require a scoped impact analysis. Equally, absence of a known dependency link does not prove that no reliance occurred; dependency completeness is itself a review concern.

## 12. Temporal ordering, concurrency, and stale decisions

Approval events may be concurrent or arrive out of order. A future implementation design should preserve:
- occurred time;
- recorded time;
- effective time;
- authoritative ledger sequence;
- causal parent events;
- subject and policy versions;
- precondition or snapshot identifier.

A wall-clock timestamp alone is insufficient to resolve conflicting transitions. Causal relationships and authoritative event ordering must be used under an owner-approved rule.

Examples requiring explicit conflict handling:
- two approvers submit incompatible decisions concurrently;
- revocation and activation are processed at nearly the same time;
- an approval is withdrawn while a downstream action is being authorized;
- a subject version changes between review and decision commit;
- an expiry event is delayed;
- a stale client submits a decision against obsolete preconditions.

The design must reject or quarantine stale transitions rather than silently apply last-write-wins. A concurrent event must not bypass required quorum or authority checks.

## 13. Revocation propagation delays and uncertainty windows

A revocation may be recorded before every consumer learns of it. A future policy must define:
- authoritative source of approval lifecycle state;
- maximum acceptable propagation delay by risk class;
- whether consumers must check status at point of use;
- how cached or offline approvals are treated;
- what happens when status cannot be verified;
- whether a bounded grace period exists and who may authorize it;
- how actions taken during an uncertainty window are reviewed.

No grace period is created by this document. For high-impact actions, inability to establish current approval validity should default to hold or deny unless an explicit owner-approved policy provides a narrow alternative.

A later-arriving revocation must preserve its original effective time where that time is authoritative and evidenced. It must not rewrite the event history or silently conceal actions taken during the propagation gap.

## 14. Approval and authority changes

Approval validity and approver authority are related but distinct.

If an approver's authority is later suspended, expired, or revoked:
- determine whether the authority was valid at the original decision time;
- determine whether the later event has prospective or explicitly retroactive effect under approved policy;
- identify possible credential compromise or misconduct;
- identify approvals and downstream decisions affected;
- assess whether reapproval by a currently authorized principal is required.

A current authority failure does not automatically invalidate a historically valid decision. However, evidence of compromise, misrepresentation, conflict, or invalid authority at decision time may require reassessment.

The approval record must preserve the grant and delegation chain used at the time, not merely link to the approver's current role.

## 15. Revalidation, appeal, and reconsideration

A revalidation process SHOULD define:
- who may request revalidation;
- events that trigger mandatory revalidation;
- eligible independent reviewers;
- scope of the revalidation;
- evidence and version snapshots to be reconsidered;
- interim reliance restrictions;
- decision outcomes and rationale;
- treatment of dissent and appeal;
- downstream impact and closure criteria.

Revalidation is not the same as silently editing the original approval. It creates a new review event linked to the earlier approval.

Appeal must not automatically restore a suspended or revoked approval. Interim status remains governed by the applicable policy and authorized decision.

## 16. Failure handling and recovery

Potential lifecycle failures include:
- missing approval request or decision record;
- incomplete co-approval set;
- invalid or expired authority at decision time;
- approval attached to the wrong subject version;
- unmet or unverifiable conditions;
- duplicate or contradictory lifecycle events;
- revocation not propagated to a consumer;
- downstream reliance not recorded;
- stale approval used during an outage;
- supersession without explicit lineage;
- corrupted or unavailable approval history.

Recovery should preserve original events, identify the affected scope, record corrective decisions, and avoid rewriting historical facts. A corrected approval is a new event. Recovery must not manufacture a missing approval or retroactively legitimize an unauthorized action.

## 17. Proposed approval lifecycle invariants

### Approval Binding Invariants (ABI)

- **ABI-01 — Unique instance:** each approval request and lifecycle instance has a stable identifier.
- **ABI-02 — Exact subject:** each decision binds to a stable subject identifier and version.
- **ABI-03 — Scope completeness:** action, scope, exclusions, and validity are explicit.
- **ABI-04 — Authority proof:** each decision links to valid decision-time authority evidence.
- **ABI-05 — Snapshot integrity:** evidence and policy snapshots used in review are identifiable.
- **ABI-06 — Decision immutability:** later decisions do not overwrite prior decision events.
- **ABI-07 — Outcome clarity:** approve, reject, abstain, defer, and request-changes remain distinct.
- **ABI-08 — Condition separation:** a conditional decision is not treated as active before required conditions are met.
- **ABI-09 — Version change review:** material subject changes trigger impact assessment.
- **ABI-10 — No implicit inheritance:** new versions do not inherit approval by default.

### Lifecycle and Revocation Invariants (LRI)

- **LRI-01 — Authorized transition:** every lifecycle transition has an attributable authorized actor or explicit policy basis.
- **LRI-02 — Transition preconditions:** transitions satisfy defined preconditions and current-state checks.
- **LRI-03 — Distinct event semantics:** withdrawal, suspension, revocation, expiry, and supersession are not conflated.
- **LRI-04 — Append-only history:** lifecycle events preserve original decisions and subsequent changes.
- **LRI-05 — Effective-time semantics:** occurred, recorded, and effective times are distinguishable.
- **LRI-06 — Revocation impact:** revocation initiates scoped downstream impact assessment.
- **LRI-07 — Expiry enforcement:** expired approval cannot authorize new reliance.
- **LRI-08 — Supersession lineage:** replacement approval explicitly identifies the predecessor and scope.
- **LRI-09 — Concurrency control:** stale or conflicting transitions are rejected or quarantined.
- **LRI-10 — Uncertainty hold:** unverifiable approval state does not create permission for consequential action.

### Reliance and Recovery Invariants (RRI)

- **RRI-01 — Explicit reliance:** consequential downstream use identifies the approval relied upon.
- **RRI-02 — Dependency traceability:** approval-to-reliance relationships are reconstructable.
- **RRI-03 — Propagation accountability:** lifecycle changes have attributable notification and handling records.
- **RRI-04 — Impact classification:** downstream effects are assessed by scope and materiality.
- **RRI-05 — No automatic historical invalidation:** revocation triggers assessment, not unsupported blanket conclusions.
- **RRI-06 — No retrospective laundering:** later approval cannot erase an earlier unauthorized action.
- **RRI-07 — Revalidation separation:** revalidation is a new event, not mutation of the original decision.
- **RRI-08 — Recovery traceability:** corrective action preserves the original event and records its relationship.
- **RRI-09 — Offline/cached control:** cached approval use follows explicit freshness and risk rules.
- **RRI-10 — Closure evidence:** impact closure records rationale, unresolved dependencies, and residual uncertainty.

## 18. Adversarial review scenarios

These are proposed design-time review cases only; they have not been executed.

| ID | Scenario | Required safe treatment |
|---|---|---|
| APR-01 | Approval request lacks exact subject version | Hold or return as incomplete |
| APR-02 | Approval is granted by a principal with invalid authority | Decision cannot establish valid approval |
| APR-03 | One of several required approvers is missing | Do not mark quorum complete |
| APR-04 | Same person uses two accounts to satisfy quorum | Count as one principal or reject under policy |
| APR-05 | Approval is conditional but treated as active | Block reliance until conditions are verified |
| APR-06 | Condition is waived without separate authority | Reject waiver |
| APR-07 | Subject changes during review | Rebind only through explicit amendment and review |
| APR-08 | Material change occurs after approval | Suspend reliance pending impact assessment/reapproval |
| APR-09 | Cosmetic change is classified as non-material without rationale | Require attributable classification |
| APR-10 | Approval points to a moving branch | Require immutable version binding |
| APR-11 | Approver withdraws while another approval is pending | Recompute decision under the approved rule |
| APR-12 | Revocation and activation race | Resolve using causal order and authoritative sequence |
| APR-13 | Revocation is recorded but not propagated to a consumer | Restrict new reliance and assess propagation gap |
| APR-14 | Consumer uses cached approval beyond permitted freshness | Hold or deny under risk policy |
| APR-15 | Approval expires before downstream action | Do not authorize new reliance |
| APR-16 | Approval is superseded but predecessor remains in use | Identify and assess stale reliance |
| APR-17 | Revocation is interpreted as automatic invalidation of all historical actions | Require scoped impact assessment |
| APR-18 | Revocation is ignored because downstream action already succeeded | Preserve event and assess remediation |
| APR-19 | No dependency record exists for a known downstream action | Record traceability gap and investigate scope |
| APR-20 | Downstream decision relies on wrong approval version | Treat reliance as unsupported pending review |
| APR-21 | Approver authority is revoked after a historically valid decision | Apply decision-time validity and compromise assessment |
| APR-22 | Evidence snapshot changes after approval | Determine materiality and revalidation need |
| APR-23 | Policy version changes but old approval is assumed valid indefinitely | Apply explicit transition policy |
| APR-24 | Duplicate lifecycle events arrive out of order | Deduplicate by identity and reconcile causality |
| APR-25 | Stale client commits approval against old preconditions | Reject or quarantine stale transition |
| APR-26 | Appeal is filed and treated as automatic reinstatement | Maintain policy-defined interim state |
| APR-27 | Corrective approval overwrites original decision | Preserve original and append correction |
| APR-28 | Approval status service is unavailable | Apply fail-closed or explicit bounded contingency |
| APR-29 | Approval is withdrawn but no downstream consumer is notified | Record propagation failure and assess reliance |
| APR-30 | A later approval is used to legitimize an earlier unauthorized action | Reject retrospective authorization laundering |

## 19. Relationship to HPR-02 v3.0–v3.7

This proposal complements:
- v3.0 — Qualification Gate State Machine & Transition Invariant Audit;
- v3.1 — Cross-State Consistency & Transition Reachability Audit;
- v3.2 — Temporal Consistency, Event Ordering & Concurrent Decision Audit;
- v3.3 — Event Provenance, Authority Chain & Audit Ledger Integrity Audit;
- v3.4 — Evidence Custody, Transformation & Completeness Verification Audit;
- v3.5 — Evidence Claim Mapping, Relevance & Sufficiency Boundary Audit;
- v3.6 — Evidence Conflict Adjudication, Uncertainty & Decision Rationale Audit;
- v3.7 — Decision Authority, Approval Scope & Delegation Boundary Audit.

The conceptual division is:
- v3.7 asks whether the principal had authority to make the decision;
- v3.8 asks whether the approval is bound to the right object, remains valid through its lifecycle, and is correctly handled by downstream consumers;
- v3.2 contributes temporal ordering and concurrency principles;
- v3.3 contributes provenance and ledger integrity;
- v3.0–v3.1 govern qualification state validity and dependency consistency.

A valid approval does not establish evidentiary sufficiency. A valid authority grant does not prove an approval remains current. A revocation event does not, without impact analysis, settle every downstream decision's validity.

## 20. Open owner decisions

Before normative adoption, owners must decide:
1. Which approval lifecycle states and transitions are permitted for each decision class?
2. Which event is authoritative for approval activation?
3. What exact version identifiers and digest mechanisms are acceptable for each object type?
4. What quorum, independence, and withdrawal rules apply?
5. Which conditions can be used and who may verify or waive them?
6. What change classes trigger impact assessment, suspension, or reapproval?
7. Who may suspend, withdraw, revoke, expire early, or supersede an approval?
8. What are the effective-time semantics for delayed or retroactive revocation?
9. What propagation delay and cache freshness are acceptable by risk class?
10. Which downstream reliance relationships must be recorded?
11. Who owns revalidation and remediation decisions?
12. What outage and offline-use policy applies?
13. What retention and audit requirements apply to approval and reliance events?
14. How are appeals, disputes, and emergency overrides handled?

No lifecycle policy, propagation service, approver set, quorum, or approval state is established by this document.

## 21. Current status and closure boundary

At the time of this draft:
- HPR-02 remains **FAIL / BLOCKED**.
- QG-00 through QG-12 remain **BLOCKED**.
- ODR-01 through ODR-09 remain **OPEN**.
- NDP-01 through NDP-08 remain unapproved proposals.
- Implementation authorization remains **NOT GRANTED**.
- No approval, withdrawal, suspension, revocation, exception, risk acceptance, gate closure, or implementation authorization is created by this document.

No tests, probes, permission checks, fault injection, workflow runs, runtime operations, artifact retrieval, evidence collection, or historical artifact mutation were performed as part of this document-only change. All scenarios are proposed review cases only.

## 22. Suggested next step

A possible next document-only step is **HPR-02 v3.9 — Approval Dependency Graph, Reliance Closure & Revocation Impact Completeness Audit**, examining whether all approval consumers and transitive dependencies can be identified, whether revocation impact analysis reaches every affected decision, and what evidence is required to establish that the impact review is complete. This is a proposal only and does not authorize implementation.
