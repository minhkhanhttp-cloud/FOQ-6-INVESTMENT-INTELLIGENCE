# HPR-02 v3.3 — Event Provenance, Authority Chain & Audit Ledger Integrity Audit

- **Document status:** DRAFT — NON-NORMATIVE; proposed audit contract only.
- **Assessment status:** HPR-02 remains **FAIL / BLOCKED**.
- **Gate status:** QG-00 through QG-12 remain **BLOCKED**.
- **Implementation authorization:** NOT GRANTED.
- **Scope:** Document-only design and audit proposal. No production identity, authorization, signature, ledger, retention, or recovery mechanism is implemented or certified here.

## 1. Purpose

HPR-02 v3.2 proposed temporal, causal-ordering, and concurrent-decision safeguards. This v3.3 proposal addresses the trust chain beneath those safeguards: how an event's origin, actor, authority, approval, custody, integrity, and preservation can be demonstrated.

A well-ordered event history is not trustworthy merely because it is internally consistent. The record must also establish:
- who or what originated each event;
- which identity was authenticated at the relevant time;
- what authority that identity held for the specific action and scope;
- whether required approvals and separation-of-duty rules were satisfied;
- how the event entered the authoritative record;
- whether its content and audit history remained intact.

No identity label, username, role name, repository permission, or self-asserted claim is sufficient by itself to establish decision authority.

## 2. Scope and non-goals

This proposal:
- defines evidence categories and review questions for event provenance;
- separates authentication, authorization, approval, acceptance, and custody;
- proposes integrity and append-only audit requirements;
- examines delegation, revocation, key compromise, service identities, and recovery;
- defines adversarial review scenarios and unresolved owner decisions.

This proposal does not:
- implement identity federation, cryptographic signing, key management, access control, or a ledger;
- prescribe a specific vendor, protocol, cryptographic algorithm, storage platform, or retention period;
- change runtime code, schemas, validators, workflows, permissions, branch protection, or deployment configuration;
- execute tests, probes, penetration tests, fault injection, workflow dispatches, or evidence collection;
- retrieve, modify, or reinterpret historical Runs #2–#5;
- certify any actor, identity, event, approval, evidence item, gate, or prior HPR-02 proposal.

## 3. Trust-chain vocabulary

The following concepts MUST remain distinct during any future normative design:

| Concept | Meaning | What it does not prove by itself |
|---|---|---|
| Principal | Human, service, or system identity claimed to have acted | That the identity was authenticated |
| Authentication | Evidence that a presented identity was controlled by the claimed principal at a relevant time | Permission to perform a particular action |
| Role / attribute | A property assigned to a principal | Authority for every scope or decision |
| Authorization | Permission to perform a defined action on a defined object/scope under a policy | That the action was actually performed |
| Approval | A required affirmative decision by an authorized approver | That the approved event was correctly committed |
| Attestation | A signed or otherwise attributable assertion about an event or artifact | Truth of the assertion or authority beyond its scope |
| Acceptance / commit | Admission of an event into the authoritative record under the applicable process | Validity of the underlying decision if prior checks were defective |
| Custody | Traceable control and handling of evidence or records | Content correctness |
| Integrity | Evidence that content has not been altered undetectably under the adopted controls | Authentic origin or substantive truth |
| Provenance | Traceable origin, transformations, authority, and custody of an item | Automatic admissibility or sufficiency |

These concepts MUST NOT be collapsed into a single “trusted” flag.

## 4. Event provenance record

A material event SHOULD be associated with a provenance envelope containing, where applicable:

1. immutable event identifier;
2. event type and schema/version identifier;
3. principal identifier and principal type (human, service, system);
4. authentication method/reference and authentication time;
5. authorization policy/version and evaluated scope;
6. action requested and target object/gate/version;
7. approval references and approver identities, where required;
8. event payload digest or equivalent integrity reference;
9. source system and originating context;
10. occurrence, receipt, acceptance, and effective-time attributes as distinguished in v3.2;
11. causal parent identifiers and expected state version;
12. acceptance decision, accepting authority, and rationale;
13. custody or transfer references;
14. correction, revocation, supersession, or dispute links;
15. verification status and unresolved limitations.

The exact fields and encoding remain an owner decision. Missing fields MUST be represented as missing or not verified; they MUST NOT be fabricated or silently inferred.

## 5. Authority chain and scope

### 5.1 Authority must be action-specific

Authority must be evaluated against the specific action, target, scope, and time. A principal permitted to submit evidence is not thereby permitted to admit evidence, approve a review, close a gate, adjudicate a conflict, or authorize implementation.

An authority assertion SHOULD be bound to:
- principal identity;
- permitted action;
- object and scope;
- effective interval;
- policy or delegation version;
- constraints and required approvals;
- issuer or source of the authority grant;
- revocation or suspension status.

### 5.2 Authority must be time-aware

The audit must establish whether authority was valid at the relevant decision time. Current role membership alone cannot prove historical authority. Later grants MUST NOT silently legitimize an earlier unauthorized action.

Where event time is uncertain, authority validity at that time is uncertain too; the action must remain unresolved until the uncertainty is addressed under an approved policy.

### 5.3 Delegation

Delegation must be explicit, bounded, attributable, and traceable to an authority capable of granting it. The record should identify:
- delegator and delegate;
- delegated action and scope;
- effective start and end;
- restrictions and non-delegable actions;
- delegation event and policy basis;
- revocation or expiry event.

Sub-delegation MUST be prohibited unless explicitly authorized. A delegate cannot grant broader authority than the delegator possesses.

### 5.4 Separation of duties

Where policy requires independent review or approval, the same principal must not satisfy both sides merely by switching accounts, roles, tokens, or service identities under common control. The policy must define what constitutes independence and how conflicts of interest are disclosed and handled.

No universal separation-of-duty matrix is assumed by this proposal.

## 6. Authentication, credentials, and key lifecycle

A future normative contract should require that authentication evidence be appropriate to the risk of the action and that credentials or signing keys have governed lifecycles.

Audit questions include:
- how credentials are issued, bound to principals, rotated, suspended, and revoked;
- how service identities are uniquely attributed to an owner and operational purpose;
- how shared accounts and non-attributable credentials are prevented or treated as insufficient;
- how authentication freshness is assessed for high-impact actions;
- how key compromise is reported, scoped, and reflected in historical verification;
- how key replacement and historical signature verification are preserved;
- how emergency access is approved, logged, time-bounded, and reviewed.

A cryptographic signature, if later adopted, proves at most that a signing key produced or endorsed a particular representation under the applicable verification assumptions. It does not independently prove the human identity behind key custody, legal authority, policy compliance, or truth of the signed content.

Compromise or suspected compromise MUST trigger a scoped trust review. Events signed before the known compromise window MUST NOT automatically be assumed valid or invalid without an evidence-based assessment.

## 7. Event admission and acceptance authority

Submission, validation, approval, and authoritative acceptance are separate steps.

An event MUST NOT affect reconstructed gate state until the applicable admission conditions have been satisfied and its acceptance is attributable to the designated authority.

The admission record SHOULD establish:
- the submitted event and immutable payload identity;
- the submitter's authenticated principal;
- authorization for the requested action and scope;
- required review/approval outcomes;
- validation results and applicable policy version;
- state-version and dependency preconditions;
- accepting principal or service identity;
- acceptance timestamp/sequence and ledger reference;
- rejection or quarantine reason where not accepted.

A system service may perform mechanical validation or commit operations only under an explicitly approved service authority. Automation does not create independent decision authority merely by executing a workflow.

## 8. Audit ledger integrity and custody

A future authoritative ledger should provide demonstrable controls for:
- append-only or equivalently tamper-evident history;
- stable event identity and payload integrity;
- attributable acceptance and correction records;
- detection of deletion, alteration, reordering, replay, and unauthorized insertion;
- verifiable export and independent audit;
- controlled access to read, append, adjudicate, and administer;
- backup, recovery, and continuity without silent history loss.

The exact technical design is intentionally unspecified. A hash chain, signed manifest, immutable storage, transparency log, or other mechanism may be considered only after threat modeling and owner approval. Naming a mechanism does not prove that it is deployed, correctly configured, or sufficient.

### 8.1 Corrections and supersession

Corrections MUST be new events linked to the original. The original event, its original payload identity, and its prior acceptance/rejection status remain visible.

A correction record should identify:
- the event being corrected;
- the reason and supporting evidence;
- the correcting principal and authority;
- the correction time and any claimed effective time;
- whether the correction changes interpretation, current state, or neither;
- required independent review.

Deletion or silent replacement of a material event is prohibited by this proposed audit principle.

### 8.2 Export and verification

Any exported audit package SHOULD contain sufficient metadata to verify event identity, ordering, provenance links, authority references, integrity references, and completeness claims without depending solely on mutable display labels.

A successful integrity check does not prove the substantive correctness of the data. Verification reports must state their scope, assumptions, omissions, and limitations.

## 9. Revocation, expiry, and retrospective authority review

Revocation normally changes authority prospectively from its valid effective point. It does not automatically erase or invalidate all earlier actions.

A retrospective review is required when credible evidence indicates:
- authority was invalid at the time of action;
- a credential or key was compromised;
- an identity was misattributed;
- delegation exceeded its permitted scope;
- an approval was forged, coerced, or improperly obtained;
- the policy version used was not applicable.

The review must preserve original events and append its findings, authority, rationale, and affected decision references. The effect on prior decisions must follow an explicitly approved policy; no automatic retroactive rewrite is permitted.

## 10. Adversarial provenance and ledger scenarios

The following are proposed review scenarios, not executed tests.

| ID | Scenario | Required safe treatment |
|---|---|---|
| PROV-01 | Authenticated user lacks authority for gate closure | Reject or quarantine; no state change |
| PROV-02 | User has submit permission but claims approval authority | Keep submission distinct from approval |
| PROV-03 | Role was granted after the event's effective time | Do not infer retroactive authority |
| PROV-04 | Delegation is expired or revoked at decision time | Reject or hold pending authoritative review |
| PROV-05 | Delegate attempts action outside delegated scope | Reject; preserve attempted action record |
| PROV-06 | Service identity performs an approval without explicit service authority | Approval is not admissible |
| PROV-07 | Two accounts are controlled by the same principal where independence is required | Treat independence as unproven; apply conflict policy |
| PROV-08 | Shared credential prevents attribution to an individual | Mark provenance insufficient |
| PROV-09 | Signing key is reported compromised | Quarantine affected trust scope; conduct bounded review |
| PROV-10 | Signature verifies but signer had no decision authority | Integrity/authorship signal does not establish authorization |
| PROV-11 | Event payload changes while event ID remains constant | Integrity conflict; fail closed |
| PROV-12 | Material event is deleted from an exported history | Completeness/integrity failure |
| PROV-13 | Correction overwrites original event instead of appending | Reject correction process; preserve original if recoverable |
| PROV-14 | Unauthorized actor attempts ledger administration | Deny and retain attributable security event |
| PROV-15 | Automated workflow commits without required human approval | No valid approval; do not admit state transition |
| PROV-16 | Approver's authority evidence cannot be verified historically | Decision remains unresolved |
| PROV-17 | Event has a valid signature but missing causal parent | Apply v3.2 causal integrity rule; hold/reject |
| PROV-18 | Ledger restore omits accepted events | Reconstruction incomplete; affected gates remain blocked |
| PROV-19 | Export has valid hashes but omits rejected/conflicting events | Completeness claim fails |
| PROV-20 | Emergency access used without post-event review | Emergency action remains unresolved under policy |
| PROV-21 | Policy version changes during an approval workflow | Bind decision to explicit policy version; re-evaluate if stale |
| PROV-22 | Principal identity is disabled after an event | Preserve historical identity evidence; assess event-time authority |
| PROV-23 | An adjudicator resolves a conflict without a recorded mandate | Resolution is not admissible |
| PROV-24 | Audit administrator and decision-maker collude or share control | Require independent controls and escalation; do not assume ledger integrity alone prevents abuse |

## 11. Proposed provenance and integrity invariants

### Event Provenance Invariants (EPI)

- **EPI-01 — Attributable origin:** every material event identifies its originating principal or explicitly states that origin is unverified.
- **EPI-02 — Authentication distinction:** authentication evidence is not treated as authorization.
- **EPI-03 — Action-scoped authority:** authority is bound to action, target, scope, and relevant time.
- **EPI-04 — Historical authority:** event-time authority is evidenced; current role membership is insufficient.
- **EPI-05 — Bounded delegation:** delegation is explicit, time-bounded, scoped, and traceable.
- **EPI-06 — Separation of duties:** required independence is evidenced, not inferred from different account names.
- **EPI-07 — Approval traceability:** required approvals identify approver, authority, policy basis, and approved object/version.
- **EPI-08 — Automation boundary:** automated execution does not imply decision authority.
- **EPI-09 — Missing provenance visibility:** missing or unverifiable provenance cannot be silently completed.
- **EPI-10 — Revocation review:** credible compromise or authority defects trigger a scoped review without erasing history.

### Ledger Integrity Invariants (LII)

- **LII-01 — Stable identity:** material event identity and payload identity remain distinguishable and verifiable.
- **LII-02 — Append-only correction:** corrections and supersessions are new linked records.
- **LII-03 — Tamper evidence:** unauthorized alteration, deletion, insertion, replay, or reordering is detectable under the adopted control.
- **LII-04 — Acceptance attribution:** each state-affecting acceptance identifies its accepting authority and basis.
- **LII-05 — Complete history:** audit exports disclose scope and completeness limitations.
- **LII-06 — Recovery integrity:** restored history is reconciled against verifiable checkpoints or equivalent evidence.
- **LII-07 — Access separation:** read, append, adjudicate, and administer privileges are explicitly governed.
- **LII-08 — Independent verification:** integrity claims can be checked independently of the mutable user interface.
- **LII-09 — Evidence custody:** material evidence transfers and transformations retain provenance links.
- **LII-10 — No trust by label:** names, badges, signatures, hashes, and role labels are not individually sufficient to prove the whole trust chain.

## 12. Evidence admission implications

For a future evidence item to be considered for admission, its provenance review should answer:
1. What exactly is the item, and what immutable identity or digest identifies it?
2. Who or what created it, and what evidence supports that attribution?
3. Through which systems and custodians did it pass?
4. Were material transformations, redactions, or conversions recorded?
5. Who submitted it, and were they authorized to submit it?
6. Who reviewed and admitted it, and were they authorized for those actions?
7. Which policy and schema versions governed the process?
8. Is the item complete for the claim it is offered to support?
9. Are integrity, authenticity, authority, and custody claims separately evidenced?
10. What limitations, conflicts, or unresolved trust assumptions remain?

Passing provenance checks is necessary where required by policy, but it does not by itself prove relevance, sufficiency, truth, or gate satisfaction.

## 13. Open owner decisions

The following must be explicitly decided before normative adoption or implementation:

1. Which identity sources are authoritative for human, service, and system principals?
2. What authentication assurance is required for each class of state-affecting action?
3. Which roles or principals may grant, delegate, revoke, and adjudicate authority?
4. Which actions require separation of duties, and how is independence assessed?
5. Are cryptographic attestations required, and what threat model and verification policy govern them?
6. What is the approved event-acceptance authority and how is its authority evidenced?
7. What ledger integrity, immutability, independent verification, and export guarantees are required?
8. What retention, privacy, confidentiality, and legal-hold rules apply?
9. How are key compromise, identity compromise, and emergency access handled?
10. What is the approved recovery and completeness-verification process?
11. Which provenance deficiencies are disqualifying, remediable, or acceptable with explicit limitation?
12. Who owns periodic audit of authority grants, service identities, and privileged access?

No defaults, role assignments, cryptographic choices, or retention periods are assumed.

## 14. Relationship to v3.0–v3.2

This proposal complements, but does not certify:
- v3.0 — Qualification Gate State Machine & Transition Invariant Audit;
- v3.1 — Cross-State Consistency & Transition Reachability Audit;
- v3.2 — Temporal Consistency, Event Ordering & Concurrent Decision Audit.

In particular:
- v3.2 ordering and concurrency claims depend on trustworthy event identity and acceptance provenance;
- v3.1 state reconstruction depends on a complete and authoritative event history;
- v3.0 transitions depend on proof that the transition was authorized and validly accepted.

Any missing authority, provenance, or integrity evidence leaves the affected claim unresolved.

## 15. Current status and closure boundary

At the time of this draft:
- HPR-02 remains **FAIL / BLOCKED**.
- QG-00 through QG-12 remain **BLOCKED**.
- ODR-01 through ODR-09 remain **OPEN**.
- NDP-01 through NDP-08 remain unapproved proposals.
- Implementation authorization remains **NOT GRANTED**.
- No evidence is admitted and no qualification gate is closed by this document.

No tests, probes, penetration tests, fault injection, workflow runs, runtime operations, or evidence collection were performed as part of this document-only change. The scenarios above are design-time review cases only.

## 16. Suggested next step

After owner review, a possible next document-only step is **HPR-02 v3.4 — Evidence Custody, Transformation & Completeness Verification Audit**, examining whether evidence remains traceable and complete from origin through capture, transformation, storage, review, export, and eventual retention or disposal. This is a proposal only and does not authorize implementation.
