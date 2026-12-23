# HPR-02 v3.7 — Decision Authority, Approval Scope & Delegation Boundary Audit

- **Document status:** DRAFT — NON-NORMATIVE; proposed audit contract only.
- **Assessment status:** HPR-02 remains **FAIL / BLOCKED**.
- **Gate status:** QG-00 through QG-12 remain **BLOCKED**.
- **Implementation authorization:** NOT GRANTED.
- **Scope:** Document-only authority and approval-boundary analysis. No authority is granted or exercised by this document.

## 1. Purpose

HPR-02 v3.6 proposed controls for evidence conflict adjudication, uncertainty, dissent, and decision rationale. A reasoned decision can still be invalid if the principal making it lacks authority, exceeds the scope of a delegation, relies on an expired grant, or treats approval of one artifact as approval of a different action.

This v3.7 proposal examines the authority lifecycle behind decisions, approvals, attestations, exceptions, risk acceptance, gate closure, and implementation authorization.

The central question is:

**Can every consequential decision be traced to an authenticated principal whose authority was valid at the relevant time, explicitly covered the action and scope, satisfied required separation-of-duties constraints, and did not exceed any delegation or approval boundary?**

The governing principle is that authority must be demonstrated, not inferred from role labels, seniority, access, prior participation, or silence.

## 2. Scope and non-goals

This document proposes a conceptual model for authority subjects, grants, scope, delegation, approval, revocation, expiry, conflicts, and decision binding.

It does not:
- identify or appoint actual HPR-02 decision-makers or approvers;
- grant, revoke, or modify any user's or service's permissions;
- approve any evidence, gate, exception, risk acceptance, release, or implementation;
- reinterpret historical Runs #2–#5;
- change existing HPR-02, QG, ODR, or NDP statuses;
- implement identity, access control, policy engines, schemas, validators, workflows, or runtime enforcement;
- change repository settings, branch protection, secrets, deployments, or external systems;
- run tests, probes, permission checks, fault injection, workflow dispatches, or evidence collection;
- establish a legal delegation framework or replace organizational policy;
- grant implementation authorization.

All constructs are proposed for owner review. No current operational authority model is asserted.

## 3. Authority vocabulary

The following concepts must remain distinct:

- **Identity:** the principal claimed to be acting.
- **Authentication:** evidence that the actor controls an accepted identity credential or session.
- **Role:** a named organizational or functional position.
- **Entitlement:** a permission or capability assigned by a system or policy.
- **Authority grant:** an explicit authorization to perform defined actions within a defined scope.
- **Delegation:** a grant by an authorized principal to another principal, where delegation is permitted.
- **Approval:** an affirmative decision by an authorized principal for a specified object and action.
- **Attestation:** a statement accepting responsibility for the truth or integrity of a defined assertion.
- **Acceptance:** a formal acknowledgement or adoption of an object or result under a defined process.
- **Execution permission:** permission to carry out an approved action.
- **Implementation authorization:** explicit permission to make specified implementation changes.
- **Revocation:** termination of an authority grant or delegation.
- **Suspension:** temporary disabling of a grant pending review or defined conditions.

Authentication proves neither authority nor approval. Repository write access proves neither decision authority nor implementation authorization. An approval is not necessarily an execution permission.

## 4. Authority subject and principal model

An authority record SHOULD distinguish:
- principal identifier and principal type (human, service, organizational body, or other approved class);
- identity provider or trust source;
- authentication context relevant to the decision;
- organizational affiliation or accountable owner where applicable;
- role and role validity interval;
- authority grant identifier and version;
- grant issuer and issuer authority reference;
- permitted actions and bounded scope;
- constraints, exclusions, and required co-approvals;
- effective time, expiry, suspension, and revocation history.

A display name or email address alone is not a durable authority identity. Shared accounts and unattributed service credentials weaken accountability and should not be treated as individual approval evidence.

Service principals must have an accountable owner, defined purpose, constrained permissions, and a documented lifecycle. A service action must not be attributed to a human unless the evidence establishes that human's direct action and authority.

## 5. Action and scope binding

Authority must be checked against the exact action and object, not merely a broad project role.

A future authority policy SHOULD define:
- **action:** what the principal may do (review, recommend, approve, reject, waive, accept risk, close gate, authorize implementation, execute, revoke);
- **object:** which claim, evidence package, gate, release, repository path, or change is covered;
- **scope:** project, environment, component, decision class, data class, or bounded resource;
- **conditions:** required evidence, independent review, co-signature, quorum, or preconditions;
- **limits:** monetary, operational, temporal, technical, or risk boundaries where applicable;
- **validity:** start, expiry, suspension, and revocation conditions.

A grant for one action must not be widened by interpretation to cover a different action. Approval of a document does not approve its implementation. Approval of a design does not approve deployment. Approval of a test plan does not authorize executing tests if execution authority is separately controlled.

## 6. Authority lifecycle

The conceptual authority lifecycle includes:

1. **Requested:** a proposed grant or delegation is submitted.
2. **Reviewed:** identity, need, scope, conflicts, and issuer authority are assessed.
3. **Granted:** an authorized issuer creates a bounded grant.
4. **Active:** all conditions are met and the grant is within its validity interval.
5. **Modified:** scope, constraints, or validity are changed through an authorized process.
6. **Suspended:** use is temporarily prohibited pending review or a defined event.
7. **Expired:** the validity interval ends.
8. **Revoked:** an authorized action terminates the grant.
9. **Superseded:** a new grant replaces the prior grant under explicit linkage.
10. **Archived:** the historical record is retained for audit.

This is a conceptual model, not an existing system state machine. Expired, revoked, suspended, and superseded grants must not be treated as active merely because a stale role label or cached permission remains visible.

## 7. Issuer authority and delegation chain

A delegation is valid only if:
- the delegator's identity and authority are established;
- the delegator was authorized to delegate that action and scope;
- the delegation does not exceed the delegator's own scope or validity;
- the recipient is an eligible principal;
- required approvals and constraints are satisfied;
- the delegation is recorded and attributable;
- the grant has not expired, been suspended, or been revoked.

Delegated authority cannot exceed the authority of the delegator. If onward delegation is not explicitly permitted, it is prohibited. If permitted, every link in the chain must be independently valid and traceable.

A chain with a missing, expired, revoked, or out-of-scope link cannot establish downstream authority. A principal cannot create authority for itself by issuing a grant to itself unless an explicit owner-approved policy permits that arrangement and addresses conflict-of-interest risk.

## 8. Approval semantics and binding

An approval SHOULD bind to:
- approver identity and authentication context;
- authority grant and delegation chain used;
- exact object identifier and version;
- action and scope approved;
- evidence/review snapshot relied upon;
- conditions, exclusions, and required follow-up;
- decision time and recorded time;
- approval outcome and rationale;
- any required co-approvals or quorum evidence.

Approval must be affirmative and unambiguous. Silence, inactivity, a green status indicator, a merged document, a successful workflow, or possession of access rights must not be interpreted as approval unless a specific approved policy explicitly defines that event as an approval mechanism.

Approval of a mutable reference without version binding creates ambiguity. A later change to the approved object requires impact assessment and, where material, renewed approval.

## 9. Separation of duties and incompatible powers

The authority model should identify incompatible combinations, especially for high-impact decisions. Potentially incompatible functions include:
- authoring and independently approving the same change;
- producing evidence and adjudicating a challenge to that evidence;
- requesting and approving the same exception;
- accepting risk and independently validating that acceptance;
- granting authority and approving one's own grant;
- authorizing implementation and solely verifying its completion.

The exact separation requirements are owner decisions and may vary by risk tier. Any permitted exception must be explicit, justified, time-bounded where appropriate, independently approved, and auditable.

A quorum or multi-party approval rule must define eligible principals, independence requirements, counting rules, recusals, and treatment of unavailable approvers. Multiple approvals from dependent or shared identities must not be represented as independent approvals.

## 10. Emergency and break-glass authority

Emergency authority, if allowed, requires a separate policy. It should define:
- qualifying emergency conditions;
- eligible principals and authentication requirements;
- narrowly bounded actions and resources;
- maximum duration;
- prohibited actions;
- notification and retrospective review requirements;
- evidence and rationale to be retained;
- revocation and credential recovery procedures.

Emergency access is not a blanket waiver of decision authority. A break-glass action must not silently authorize unrelated changes, bypass historical evidence requirements, or convert a temporary exception into standing permission.

If no approved emergency policy exists, this document does not create one.

## 11. Revocation, expiry, and decision-time validity

Authority must be evaluated against the relevant decision time and the applicable policy semantics.

A future model SHOULD distinguish:
- grant issued time;
- grant effective time;
- decision action time;
- decision recorded/committed time;
- suspension or revocation effective time;
- time the revocation became known to relevant systems;
- time a downstream reviewer verified authority.

A later revocation does not automatically prove that a prior decision was unauthorized if the grant was valid at the decision time. Conversely, a grant revoked before the action cannot be treated as valid merely because the revocation was recorded later.

Owner policy must determine treatment of delayed revocation propagation, compromised credentials, retroactive corrections, and decisions made during an authority-state uncertainty window. The historical record must preserve both the original event and any later correction.

## 12. Approval scope and implementation boundary

The following action boundaries should be explicit and independently authorized where applicable:

1. Review a proposal.
2. Recommend a proposal.
3. Approve a document for publication or owner consideration.
4. Accept an evidence item or evidence package.
5. Approve an exception or residual risk.
6. Satisfy or close a qualification gate.
7. Approve a technical design.
8. Authorize code or schema implementation.
9. Authorize tests or operational probes.
10. Authorize deployment or production operation.
11. Authorize data migration, cleanup, or deletion.

No step automatically grants the next. In particular:
- a draft PR is not approval;
- a reviewed PR is not necessarily merged approval;
- a merged document is not implementation authorization;
- approval of implementation is not necessarily deployment authorization;
- test authorization is not permission to alter user data;
- an operational success result does not retrospectively create missing authority.

Any approval must state exactly which boundary it crosses.

## 13. Exceptions and residual-risk acceptance

An exception should be a distinct, versioned decision with:
- requirement or control being excepted;
- reason and business/operational necessity;
- affected scope and duration;
- risk assessment and residual risk;
- compensating controls;
- owner and accountable risk acceptor;
- authority grant and required independent approval;
- monitoring and expiry/review trigger;
- revocation or remediation plan.

An exception must not silently rewrite the underlying requirement or convert a failed control into a satisfied one. Expiry of an exception must not be treated as automatic renewal.

Risk acceptance requires explicit authority for the relevant risk class and scope. A reviewer or technical owner must not be presumed to have risk-acceptance authority.

## 14. Authority evidence and audit record

A decision's authority proof SHOULD include:
- principal and authentication evidence references;
- applicable role and grant version;
- issuer and complete delegation chain;
- action/object/scope match;
- validity and revocation check;
- conflict-of-interest and separation-of-duties assessment;
- required co-approvals/quorum;
- approval binding to exact object version;
- decision and ledger event references.

The record must permit an independent reviewer to reconstruct why the principal was authorized at that time. A current permission snapshot alone may be insufficient to prove historical authority.

Authority evidence must be protected against unauthorized alteration. Corrections, revocations, and grant supersession should be appended or otherwise preserve the historical decision context.

## 15. Denial, ambiguity, and fail-closed behavior

Where authority cannot be established, the default treatment for consequential actions should be deny, hold, or escalate—not infer permission.

Examples include:
- missing issuer authority;
- unknown principal identity;
- expired or revoked grant;
- ambiguous scope;
- missing delegation link;
- unresolved conflict of interest;
- absent required co-approval;
- stale approval bound to an earlier object version;
- unclear distinction between recommendation and approval;
- unclear permission to implement or deploy.

A denial or hold should itself be attributable and reasoned. It must not erase the underlying proposal or prevent a properly authorized resubmission.

## 16. Proposed authority invariants

### Principal and Grant Invariants (PGI)

- **PGI-01 — Principal identification:** every consequential action identifies a unique accountable principal or approved service identity.
- **PGI-02 — Authentication separation:** authentication is not treated as proof of decision authority.
- **PGI-03 — Explicit grant:** authority derives from a recorded grant or governing policy, not implication.
- **PGI-04 — Issuer validity:** the grant issuer is authorized for the grant action and scope.
- **PGI-05 — Scope binding:** each grant identifies actions, objects, scope, conditions, and validity.
- **PGI-06 — Temporal validity:** grant validity is assessed at the relevant action time.
- **PGI-07 — Lifecycle traceability:** modification, suspension, expiry, revocation, and supersession remain historically traceable.
- **PGI-08 — Service accountability:** service identities have accountable owners and bounded purpose.
- **PGI-09 — No shared attribution:** shared credentials do not establish an individual approver.
- **PGI-10 — Deny on ambiguity:** missing or ambiguous authority does not create permission.

### Delegation and Approval Invariants (DAI)

- **DAI-01 — Delegation ceiling:** delegated authority cannot exceed the delegator's valid authority.
- **DAI-02 — Chain completeness:** every delegation link is valid, traceable, and in scope.
- **DAI-03 — Onward delegation control:** onward delegation is prohibited unless explicitly permitted.
- **DAI-04 — Recipient eligibility:** delegated principals meet defined eligibility and identity requirements.
- **DAI-05 — Approval binding:** approval binds to an exact object version, action, and scope.
- **DAI-06 — Affirmative approval:** silence, access, or status labels do not imply approval.
- **DAI-07 — Co-approval integrity:** required independent approvals and quorum are demonstrable.
- **DAI-08 — Separation of duties:** incompatible powers are identified and controlled.
- **DAI-09 — Conflict disclosure:** conflicts of interest and recusals are recorded.
- **DAI-10 — Emergency bounds:** emergency authority, if approved, is narrow, time-limited, and reviewable.

### Decision Boundary Invariants (DBI)

- **DBI-01 — Action separation:** review, recommendation, approval, acceptance, implementation, testing, and deployment are distinct actions.
- **DBI-02 — No implied escalation:** approval of one action does not authorize the next action.
- **DBI-03 — Exception specificity:** exceptions identify requirement, scope, duration, risk, and authority.
- **DBI-04 — Risk acceptance authority:** residual risk is accepted only by an authorized principal.
- **DBI-05 — Revocation semantics:** authority is evaluated using explicit effective-time rules.
- **DBI-06 — Historical reconstruction:** authority evidence supports reconstruction of the decision-time grant state.
- **DBI-07 — Version change invalidation:** material changes to an approved object trigger approval impact assessment.
- **DBI-08 — Fail-closed:** unresolved authority results in hold, denial, or escalation.
- **DBI-09 — No status laundering:** a merged or completed artifact cannot retrospectively create missing approval.
- **DBI-10 — Implementation boundary:** implementation authorization must be explicit, scoped, and separately evidenced.

## 17. Adversarial review scenarios

These are proposed design-time review cases only; they have not been executed.

| ID | Scenario | Required safe treatment |
|---|---|---|
| AUTH-01 | User is authenticated but has no grant for the action | Deny or hold; authentication is not authority |
| AUTH-02 | Senior role holder approves outside assigned scope | Reject scope overreach |
| AUTH-03 | Delegator's grant expired before delegation | Delegation invalid |
| AUTH-04 | Delegation chain contains a missing link | Cannot establish downstream authority |
| AUTH-05 | Delegate grants onward authority without permission | Reject onward delegation |
| AUTH-06 | Grant covers review but actor approves implementation | Reject action mismatch |
| AUTH-07 | Approval references a mutable branch rather than exact artifact version | Require version binding and impact assessment |
| AUTH-08 | PR merge is interpreted as implementation authorization | Preserve approval boundary |
| AUTH-09 | Reviewer approves their own authored high-risk change | Apply separation-of-duties policy |
| AUTH-10 | Two approvals originate from one shared account | Do not count as independent principals |
| AUTH-11 | Service identity acts after owner departure | Require valid accountable owner and lifecycle |
| AUTH-12 | Revocation occurs before action but propagates late | Apply approved effective-time and uncertainty policy |
| AUTH-13 | Revocation occurs after a previously valid decision | Preserve decision-time validity and later event |
| AUTH-14 | Emergency permission is used for unrelated work | Reject out-of-scope emergency action |
| AUTH-15 | Emergency grant remains active after expiry | Deny and trigger review |
| AUTH-16 | Exception is renewed by silence | No implied renewal |
| AUTH-17 | Risk accepted by a technical reviewer without risk authority | Acceptance invalid or pending authorized decision |
| AUTH-18 | Approver has an undisclosed conflict of interest | Escalate and assess decision validity |
| AUTH-19 | Required co-approver is unavailable | Hold or use an explicitly approved alternative |
| AUTH-20 | Quorum counts dependent or duplicated identities | Recalculate under independence rules |
| AUTH-21 | Approval is applied to a materially changed document | Require new approval or documented impact decision |
| AUTH-22 | Grant issuer lacks authority to issue the grant | Grant cannot confer valid authority |
| AUTH-23 | Current role is used to infer historical authority | Reconstruct decision-time grant and validity |
| AUTH-24 | Authority record is silently overwritten after revocation | Preserve append-only history/correction lineage |
| AUTH-25 | Recommendation is represented as approval | Preserve decision semantics |
| AUTH-26 | Gate closure authority is assumed from implementation role | Require explicit gate-decision authority |
| AUTH-27 | Test permission is treated as permission to mutate production data | Enforce separate scope and action boundary |
| AUTH-28 | Deployment approval is inferred from code review | Require explicit deployment authorization |
| AUTH-29 | A merged policy document is treated as proof every owner decision is complete | Verify each decision independently |
| AUTH-30 | Missing authority is retroactively asserted after successful execution | Preserve unauthorized-action finding; no retrospective laundering |

## 18. Relationship to HPR-02 v3.0–v3.6

This proposal complements, but does not certify or supersede:
- v3.0 — Qualification Gate State Machine & Transition Invariant Audit;
- v3.1 — Cross-State Consistency & Transition Reachability Audit;
- v3.2 — Temporal Consistency, Event Ordering & Concurrent Decision Audit;
- v3.3 — Event Provenance, Authority Chain & Audit Ledger Integrity Audit;
- v3.4 — Evidence Custody, Transformation & Completeness Verification Audit;
- v3.5 — Evidence Claim Mapping, Relevance & Sufficiency Boundary Audit;
- v3.6 — Evidence Conflict Adjudication, Uncertainty & Decision Rationale Audit.

Conceptual separation:
- v3.3 records authority and provenance attributes of events;
- v3.6 addresses adjudication authority and rationale in conflict decisions;
- v3.7 examines whether each principal's grant, scope, delegation, and approval semantics authorize the action actually taken;
- v3.0–v3.2 govern gate-state validity, reachability, temporal ordering, and consistency.

A valid identity, a well-reasoned decision, or a technically successful action does not cure missing authority. Conversely, a valid authority grant does not establish that the decision was evidentially correct.

## 19. Open owner decisions

Before normative adoption, owners must decide:
1. Which principal types and identity sources are acceptable for each decision class?
2. What is the authoritative registry for roles, grants, and delegation?
3. Who may issue, modify, suspend, revoke, and reinstate each class of grant?
4. Which actions require explicit delegation and which are non-delegable?
5. What are the rules for onward delegation and delegation depth?
6. Which separation-of-duties combinations are mandatory?
7. What quorum and independence requirements apply?
8. How are authority effective times, delayed revocation, and credential compromise handled?
9. What constitutes an emergency and which emergency actions are permitted?
10. Who may approve exceptions and accept residual risk by risk class?
11. Which actions require separate implementation, testing, data-migration, and deployment authorization?
12. What evidence is required to reconstruct historical authority?
13. What is the appeal or dispute process for authority decisions?

No person, role, service identity, approver list, quorum, or delegation policy is appointed by this document.

## 20. Current status and closure boundary

At the time of this draft:
- HPR-02 remains **FAIL / BLOCKED**.
- QG-00 through QG-12 remain **BLOCKED**.
- ODR-01 through ODR-09 remain **OPEN**.
- NDP-01 through NDP-08 remain unapproved proposals.
- Implementation authorization remains **NOT GRANTED**.
- No authority grant, delegation, approval, exception, risk acceptance, or implementation authorization is created by this document.

No tests, probes, permission checks, fault injection, workflow runs, runtime operations, artifact retrieval, evidence collection, or historical artifact mutation were performed as part of this document-only change. All scenarios are proposed review cases only.

## 21. Suggested next step

A possible next document-only step is **HPR-02 v3.8 — Approval Lifecycle, Revocation Propagation & Decision Binding Audit**, examining the full lifecycle of an approval after it is requested: object/version binding, multi-party approval, conditions, expiry, revocation propagation, stale approvals, and downstream reliance. This is a proposal only and does not authorize implementation.
