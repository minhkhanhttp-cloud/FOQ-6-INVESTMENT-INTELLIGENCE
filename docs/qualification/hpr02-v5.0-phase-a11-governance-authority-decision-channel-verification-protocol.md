# HPR-02 v5.0 — Phase A.11 Governance Authority & Decision-Channel Verification Protocol

- Assessment date: 2026-12-23
- Repository: `minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE`
- Working PR: #113 — `audit/hpr02-v5.0-phase-a-artifact-inventory`
- Parent work package: A.10 / WP-00 Governance and Evidence-Handling Authority
- Change class: documentation-only verification protocol.
- Current authority finding: **NOT ESTABLISHED**.
- Current decision channel finding: **NOT VERIFIED**.
- This document neither identifies an actual decision-maker nor requests/records approval.

## 1. Purpose

Phase A.11 defines how WP-00 can be verified without inferring authority from repository activity, PR authorship, account ownership, commit history, reviewer labels, workflow permissions, or conversation statements alone.

The protocol establishes:
1. what evidence is required to identify a legitimate decision-maker;
2. how scope, delegation, revocation, and effective dates are checked;
3. how the approved durable decision channel is verified;
4. how evidence custody and independent review roles are separated;
5. what fail-closed conditions prevent owner decisions or Phase A exit.

It is a verification specification, not an execution or approval record.

## 2. Core authority model

Authority must be verified separately for each action class. A person may be authorized to make one decision and not another.

| Authority class | Example scope | Must not be inferred from |
|---|---|---|
| Governance owner | Set governance policy and designate decision authority | Repository owner or PR author alone |
| Normative decision-maker | Accept/reject/defer specified ODR/NDP decisions | Technical recommendation or code contribution |
| Implementation authorizer | Authorize a defined implementation scope | Normative decision acceptance |
| Evidence custodian | Retrieve, preserve, access, and attest to evidence | GitHub write access or artifact visibility |
| Independent assessor | Review evidence/decisions outside implementation trust domain | Reviewer assignment or CI green status |
| Gate authority | Approve a named qualification gate disposition | Test result or automated workflow |
| Production release authority | Approve production qualification/release | Phase A exit or Phase B planning |

The same individual may hold multiple roles only if the governing authority permits it and separation-of-duties risks are explicitly assessed. A role combination that makes a person the sole author, executor, evidence custodian, and independent verifier is not independent verification.

## 3. Required authority evidence

### 3.1 Identity evidence

The verification package must contain:
- legal/organizational or otherwise authoritative identity reference appropriate to the governance regime;
- stable identity identifier in the approved record system;
- authentication/attestation method;
- identity validity at the decision timestamp;
- identity-to-role binding.

Do not copy sensitive personal identifiers into a public repository. Store only the minimum non-sensitive reference needed to locate the controlled authority record.

### 3.2 Authority basis

Acceptable authority basis must be a source that explicitly grants the relevant decision power, such as:
- approved governance charter or policy;
- board/management delegation;
- signed project mandate;
- controlled responsibility assignment with explicit scope;
- formal delegation record.

A PR description, code comment, commit message, chat statement, issue assignment, or account permission is not sufficient by itself unless the governing policy explicitly defines it as an authority instrument.

### 3.3 Scope and boundaries

For each role, record:
- actions permitted;
- artifacts/decision IDs covered;
- environment and lifecycle scope;
- exclusions;
- monetary/technical/risk thresholds if applicable;
- effective-from and effective-until;
- whether sub-delegation is permitted;
- whether the authority can approve exceptions or only recommend them.

### 3.4 Delegation and revocation

Require:
- delegator identity and authority;
- delegate identity;
- exact scope and permitted action;
- effective date/time and expiry;
- sub-delegation rule;
- revocation mechanism;
- revocation timestamp and propagation obligations;
- list of decisions/artifacts/actions relying on the delegation.

A later revocation must trigger a reliance-impact assessment; it does not silently rewrite historical decisions made while a valid delegation was in force. If the validity at the historical decision time cannot be established, that decision's authority status remains NOT VERIFIED.

## 4. Decision-channel verification

The decision channel must be designated by governance, not selected ad hoc by an operator.

Required properties:
1. **Identity binding:** the record can be attributed to an authenticated decision-maker.
2. **Integrity:** the record is tamper-evident and revisions are traceable.
3. **Durability:** the record remains retrievable under a defined retention policy.
4. **Time evidence:** decision time and effective time are distinct and recorded.
5. **Scope binding:** decision ID, revision, affected artifacts, and decision authority are explicit.
6. **Non-repudiation appropriate to policy:** approval evidence cannot be casually attributed to another actor.
7. **Access control:** only authorized actors can create, amend, or supersede decisions.
8. **Auditability:** reads, changes, exports, and revocations are logged as required.
9. **Exportability:** a reviewer can obtain a stable, complete decision package.
10. **Recovery:** the record can be restored and its integrity rechecked after service failure.

A GitHub PR review or merge event may be one component of a decision record only if the approved governance policy explicitly establishes its meaning, authorized reviewer population, required review state, scope, and durable retention. In the absence of that policy, PR state is project workflow metadata, not normative owner approval.

## 5. Separation-of-duties and independence tests

For each proposed decision and qualification review, map the actors across:
- requirement author;
- decision proposer;
- decision approver;
- implementation author;
- implementation executor;
- evidence producer;
- evidence custodian;
- evidence verifier;
- gate assessor;
- production release approver.

For every role pair, record whether separation is:
- REQUIRED;
- PERMITTED WITH MITIGATION;
- PROHIBITED;
- NOT APPLICABLE.

At minimum:
- a person cannot independently verify their own evidence production;
- an implementation author cannot self-certify independent readiness;
- an automated workflow cannot be the sole authority for normative acceptance;
- a platform artifact digest cannot serve as the only evidence of independent custody;
- gate approval must be attributable to a role authorized for that gate.

If a combined role is unavoidable, document the governing exception, compensating control, independent witness, and residual risk. Do not label the result independent if the control boundary remains shared.

## 6. Verification procedure

The verifier performs the following sequence using read-only access unless a separately authorized action is required:

1. Obtain the governance instrument and confirm its issuer, revision, approval status, and effective period.
2. Validate the identity of the authority holder through the designated authoritative identity mechanism.
3. Match the identity to the exact role and scope.
4. Check delegation chain, sub-delegation, expiry, and revocation status at the relevant time.
5. Confirm that the action being proposed falls within the granted scope.
6. Verify the approved decision channel and its integrity, retention, and audit properties.
7. Confirm separation-of-duties and conflicts of interest.
8. Trace any prior decisions and downstream reliance that may be affected by a role change or revocation.
9. Record evidence references, verifier identity, method, timestamp, and limitations.
10. Issue one of the permitted verification outcomes.

No step may be skipped because a PR is open, a reviewer is assigned, a workflow passed, or the requester appears to control the repository.

## 7. Verification outcomes

| Outcome | Meaning | Downstream effect |
|---|---|---|
| VERIFIED | Identity, authority, scope, channel, and controls are supported by sufficient authoritative evidence | Only the specifically verified action class may proceed to its next authorized step |
| VERIFIED WITH LIMITATIONS | Authority is valid but bounded; limitations are explicit and do not undermine the proposed action | Only actions within the verified boundary may proceed |
| NOT VERIFIED | Evidence is missing, conflicting, inaccessible, stale, or insufficient | Fail closed; no owner decision is promoted |
| REJECTED | Evidence establishes that the claimed authority does not exist or does not cover the action | Claimed authority cannot be used |
| EXPIRED / REVOKED | Authority was valid earlier but not at the relevant time, or has been revoked | Assess historical reliance; block new actions |
| CONFLICTED | Multiple authoritative records disagree | Escalate to the governing authority; do not choose by recency |

VERIFIED WITH LIMITATIONS is not a waiver of mandatory evidence. It can only authorize actions clearly within the verified scope.

## 8. Required verification record

The durable record should include:

- verification record ID and revision;
- subject role and identity reference;
- authority instrument ID, revision, issuer, and effective dates;
- exact scope verified;
- delegation chain and revocation check;
- decision-channel identity and policy reference;
- separation-of-duties matrix;
- evidence references and integrity metadata;
- verifier identity and independence declaration;
- method, timestamp, and limitations;
- outcome and rationale;
- revalidation triggers;
- downstream decisions/actions permitted or blocked;
- supersession link if the record is later replaced.

Sensitive identity material belongs in the controlled authority system, not in an unrestricted repository document.

## 9. Revalidation triggers

Reverify authority and channel when:
- governance instrument or role assignment changes;
- a delegation is created, modified, expires, or is revoked;
- a decision-maker's identity binding changes;
- the decision channel, authentication, retention, or access controls change;
- a conflict of interest is disclosed;
- a decision is superseded or reopened;
- a downstream artifact or gate materially changes;
- a security incident affects identity or record integrity;
- the effective date or scope of the proposed action changes.

A revalidation event creates a new record; it does not overwrite the prior verification.

## 10. Fail-closed conditions

Keep WP-00 BLOCKED if:
- no authoritative governance instrument is supplied;
- issuer or approval status cannot be verified;
- identity cannot be bound to the role;
- delegation chain is incomplete;
- action scope is ambiguous or exceeded;
- authority is expired, revoked, or conflicted;
- the decision channel is not formally designated;
- records are mutable without traceable history;
- retention or recovery is undefined;
- separation-of-duties cannot be established;
- the proposed verifier is not independent where independence is required.

Do not infer a decision-maker or ask a repository contributor to self-appoint as owner.

## 11. WP-00 verification checklist

| Check ID | Verification item | Required result | Current status |
|---|---|---|---|
| GOV-01 | Governance instrument located | Exact controlled source identified | NOT PROVIDED / NOT VERIFIED |
| GOV-02 | Issuer and approval authority verified | Authoritative issuer and approval evidence | NOT VERIFIED |
| GOV-03 | Decision-maker identity verified | Identity-to-role binding | NOT VERIFIED |
| GOV-04 | Decision scope verified | Explicit permitted decision classes and IDs | NOT VERIFIED |
| GOV-05 | Delegation chain verified | Complete, time-valid chain | NOT VERIFIED |
| GOV-06 | Revocation/expiry checked | Valid at decision time | NOT VERIFIED |
| GOV-07 | Decision channel designated | Governance-backed channel | NOT VERIFIED |
| GOV-08 | Integrity and audit properties reviewed | Tamper evidence and audit history | NOT VERIFIED |
| GOV-09 | Retention and recovery verified | Defined policy and restore evidence | NOT VERIFIED |
| GOV-10 | Separation of duties assessed | Role matrix and conflict controls | NOT VERIFIED |
| GOV-11 | Independent verifier appointed | Mandate and independence declaration | NOT APPOINTED |
| GOV-12 | Verification record signed and stored | Durable record ID and outcome | NOT CREATED |

No checklist item is marked complete based solely on the existence of this protocol.

## 12. Relationship to existing decisions and gates

Until GOV-01..GOV-12 are resolved:
- G0 governance root remains unclosed;
- NDP-01..08 remain unapproved;
- ODR-01..09 remain OPEN;
- O7-D01..08 remain OPEN;
- QG-00..QG-12 remain BLOCKED;
- Phase A exit remains NOT APPROVED;
- Phase B canonical consolidation remains NOT AUTHORIZED;
- implementation authorization remains NOT GRANTED;
- production qualification remains unchanged.

If authority is later verified, only the actions within the verified scope may proceed. Normative decisions, implementation authorization, gate closure, and production release remain separate approvals.

## 13. Phase A.11 findings

- **A11-F01 — Authority must be action-class-specific.** Repository ownership does not automatically confer normative, implementation, evidence-custody, gate, or release authority.
- **A11-F02 — PR activity is not a substitute for a designated decision channel.** It can count only if governance explicitly says so and defines the semantics.
- **A11-F03 — Delegation and revocation require temporal and transitive reliance checks.**
- **A11-F04 — Independence is a role/control-boundary property, not a label.**
- **A11-F05 — Current governance evidence remains absent from the inspected audit package.** This is NOT VERIFIED, not a claim that no authority instrument exists elsewhere.
- **A11-F06 — WP-00 remains BLOCKED.** No owner identity, decision channel, or authority is inferred.

## 14. Current disposition and next step

| Item | Status |
|---|---|
| A.11 verification protocol | DOCUMENTED |
| Governance instrument | NOT PROVIDED / NOT VERIFIED |
| Authorized decision-maker | NOT VERIFIED |
| Decision channel | NOT VERIFIED |
| Delegation/revocation chain | NOT VERIFIED |
| Evidence custodian | NOT APPOINTED |
| Independent assessor | NOT APPOINTED |
| WP-00 | BLOCKED |
| Phase A exit | NOT APPROVED |
| Phase B canonical consolidation | NOT AUTHORIZED |
| ODR/NDP/QG states | UNCHANGED |

Next safe step: **Phase A.12 — Authority Evidence Intake & Verification Record Template**. It should provide a controlled, minimally sensitive intake template for any owner-supplied authority instrument and a verification record that can be completed only after authoritative evidence is actually provided.

No approval request has been sent; no authority has been inferred; no evidence has been retrieved or altered; no tests, probes, gate transitions, merges, implementation, or production qualification are authorized by this document.
