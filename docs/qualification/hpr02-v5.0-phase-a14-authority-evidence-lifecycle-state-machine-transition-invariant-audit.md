# HPR-02 v5.0 — Phase A.14 Authority Evidence Lifecycle State Machine & Transition Invariant Audit

- Document ID: HPR02-V5-PHA-014
- Version: 0.1.0-draft
- Assessment date: 2026-12-23
- Repository: `minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE`
- Working PR: #113 — `audit/hpr02-v5.0-phase-a-artifact-inventory`
- Parent work package: A.10 / WP-00 Governance and Evidence-Handling Authority
- Predecessors: A.11 verification protocol; A.12 record templates; A.13 controlled handoff protocol
- Change class: documentation-only lifecycle model and transition-invariant audit
- Governance authority: **NOT ESTABLISHED**
- Approved channel: **NOT DESIGNATED**
- Custodian / intake mandate: **NOT VERIFIED**
- Verifier / outcome-issuer mandate: **NOT VERIFIED**
- Actual authority evidence package: **NONE RECORDED**
- Current disposition: **WP-00 BLOCKED; HPR-02 FAIL / BLOCKED**
- This document creates no identity, authority, evidence, custody event, approval, verification result, or permission.

## 1. Purpose and audit boundary

A.14 defines explicit, fail-closed lifecycle models for the authority-evidence process and tests whether state transitions can bypass the controls established in A.11–A.13.

The design separates three independently versioned but linked record families:

1. **Evidence Package (EP):** the submitted collection of evidence items, manifest, provenance, handling restrictions, and custody events.
2. **Authority Instrument (AI):** the underlying governance instrument, appointment, delegation, channel designation, or revocation instrument whose validity is being assessed.
3. **Verification Outcome Record (VOR):** the claim-level verification work and bounded outcome issued by an authorized verifier/issuer.

These are not interchangeable. An EP may be accepted while an AI remains unverified. An AI may be authentic but expired for a prospective action. A VOR may be superseded without changing the historical bytes or custody history of its EP. No single status field may collapse these distinctions.

This is a normative design proposal for documentation review only. It does not run a state machine, modify application logic, authorize evidence transfer, or establish that any real-world control is implemented.

## 2. Lifecycle model and identity rules

### 2.1 Record identity

Each record family requires its own immutable identifier and revision:

| Family | Identifier | Revision rule | Primary linkage |
|---|---|---|---|
| Evidence Package | EP-ID | New manifest revision; never overwrite prior revision | AEIF, item IDs, CAR/custody events |
| Authority Instrument | AI-ID | New instrument/revision ID for amendment or replacement | Issuer, subject, scope, effective interval, predecessor/successor |
| Verification Outcome Record | VOR-ID | Append new outcome/review revision; retain prior outcome | EP-ID/revision, AI-ID/revision, claim set, verifier mandate |

Identifiers are placeholders until issued by a separately approved registry. Repository paths, filenames, commit hashes, PR numbers, and conversational references are not substitutes for governed record IDs.

### 2.2 Three independent state machines

A record's state is derived from its own append-only event history and valid transition rules. A status label without its event, actor mandate, timestamp, and supporting references is not a state transition.

**A. Evidence Package lifecycle**

| State | Meaning | Default reliance |
|---|---|---|
| EP_DRAFT | Package is being assembled; not approved for transfer | No transfer |
| EP_PREPARED | Manifest and item inventory prepared; pre-transfer checks pending | No transfer |
| EP_SUBMISSION_AUTHORIZED | Exact sender, recipient, purpose, classification, and channel have been authorized | Transfer only within that scope |
| EP_TRANSMITTED | Sender-side transmission event recorded | Not proof of receipt or acceptance |
| EP_RECEIVED_UNVALIDATED | Receiving endpoint records receipt; intake checks incomplete | No substantive reliance |
| EP_QUARANTINED | Isolated pending safety, integrity, classification, or discrepancy review | No substantive reliance |
| EP_INTAKE_ACCEPTED | Authorized intake/custody process accepts the inventoried package | Custody accepted only; no verification conclusion |
| EP_VERIFICATION_READY | Package and prerequisites meet the readiness contract | May be assigned to authorized verifier |
| EP_VERIFICATION_IN_PROGRESS | Authorized verifier has opened a bounded verification event | No positive outcome yet |
| EP_INTAKE_REJECTED | Intake rejected with reason and disposition instructions | No reliance |
| EP_WITHDRAWN | Authorized withdrawal recorded before or during processing | Stop new reliance; preserve history |
| EP_RETURN_PENDING | Return is required and awaiting authorized execution | No new access/use |
| EP_RETURNED | Actual return and recipient/custody event recorded | No new reliance |
| EP_ARCHIVED | Retained under an approved archive/retention policy | Historical reference only |
| EP_DISPOSAL_PENDING | Disposal approved under policy but not yet executed | Preserve until authorized execution |
| EP_DISPOSED | Disposal event evidenced and policy-compliant | Metadata/audit trail retained as policy requires |

**B. Authority Instrument lifecycle**

| State | Meaning | Prospective authority effect |
|---|---|---|
| AI_DRAFT | Proposed instrument, not issued | None |
| AI_ISSUED_UNVERIFIED | Instrument is claimed to have been issued; authenticity/authority not established | None |
| AI_VERIFICATION_PENDING | Evidence and checks are being evaluated | None |
| AI_VERIFIED_ACTIVE | Authenticity, issuer authority, scope, identity binding, effective interval, and current status verified for a bounded purpose | May be relied on only within verified scope and time |
| AI_VERIFIED_LIMITED | Some claims are verified with explicit limitations | Only the proven subset may be considered; separate authorization still required |
| AI_CONFLICTED | Material source or claim conflict exists | Suspend reliance on disputed scope |
| AI_NOT_VERIFIED | Mandatory claim could not be substantiated | None |
| AI_EXPIRED | Effective interval ended | No prospective reliance |
| AI_REVOKED | Authoritative revocation is verified | No prospective reliance from applicable effective time |
| AI_SUSPENDED | Valid suspension instrument/event is verified | No reliance during suspension scope/interval |
| AI_SUPERSEDED | A successor instrument replaces it prospectively or as expressly stated | Historical validity retained; prospective use follows successor |
| AI_WITHDRAWN | Issuer/authorized authority withdrew the proposed instrument before effective issuance | None |
| AI_REJECTED | Instrument failed defined admissibility/verification criteria | None |

**C. Verification Outcome Record lifecycle**

| State | Meaning | Reliance |
|---|---|---|
| VOR_DRAFT | Working record, incomplete and unsigned | None |
| VOR_REVIEW_READY | Claim matrix, sources, method, and reviewer package ready | No outcome reliance |
| VOR_IN_PROGRESS | Authorized verification is underway | No positive reliance |
| VOR_ISSUED_VERIFIED | Authorized issuer records VERIFIED for exact claims/scope | Bounded evidentiary finding only |
| VOR_ISSUED_LIMITED | VERIFIED_WITH_LIMITATIONS for a stated subset | Only stated subset |
| VOR_ISSUED_NOT_VERIFIED | Mandatory claims not substantiated | No reliance |
| VOR_ISSUED_CONFLICTED | Material unresolved contradiction | No reliance on disputed claims |
| VOR_ISSUED_REJECTED | Record/evidence rejected under stated criteria | No reliance |
| VOR_CHALLENGED | Formal challenge/correction request recorded under policy | Reliance suspended where challenge is material |
| VOR_UNDER_REVIEW | Authorized re-review is active | Follow governing interim-reliance rule; default suspend affected scope |
| VOR_SUPERSEDED | A later record replaces it for a defined scope/time | Historical result retained |
| VOR_WITHDRAWN | Outcome withdrawn by an authorized issuer under governing policy | No prospective reliance |
| VOR_VOIDED | Outcome declared invalid by an authorized process | No reliance; preserve reason and history |

An outcome record is not a downstream authorization decision. Even VOR_ISSUED_VERIFIED cannot set implementation, deployment, gate, or production permissions.

## 3. Transition contract

Every transition MUST create a new event; no actor may directly edit a current-state field to simulate a transition. Each event must identify: record family and ID; prior and target state; event type; actor identity reference; actor mandate and scope reference; event time and timezone; effective time if distinct; evidence/source references; guard results; reason; correlation/idempotency key; and prior-event linkage.

### 3.1 Evidence Package transition matrix

| From → To | Mandatory guards | Required event evidence | Prohibited shortcut |
|---|---|---|---|
| EP_DRAFT → EP_PREPARED | Stable item inventory; provenance/limitations noted; originals preserved | Manifest revision and preparation record | Preparation is not submission approval |
| EP_PREPARED → EP_SUBMISSION_AUTHORIZED | Submitter disclosure mandate; recipient mandate; channel designation; classification/purpose approval; effective scope | Separate authorization decision references | Repository access or convenience is not channel approval |
| EP_SUBMISSION_AUTHORIZED → EP_TRANSMITTED | Authorization still effective; destination and package revision match | Actual transmission receipt, time, endpoint, manifest revision | No transmission on an expired or mismatched mandate |
| EP_TRANSMITTED → EP_RECEIVED_UNVALIDATED | Receiver endpoint records actual receipt and correlates package/manifest | Receiver-side receipt event | Sender-side “sent” is not receipt |
| EP_RECEIVED_UNVALIDATED → EP_QUARANTINED | Quarantine trigger exists; isolation controls available | Trigger, reason, location reference, access restriction event | Do not inspect unsafe material outside policy |
| EP_RECEIVED_UNVALIDATED → EP_INTAKE_ACCEPTED | Authorized intake operator and custodian; inventory reconciled; custody controls and CAR complete; no unresolved critical discrepancy | CAR and intake disposition | Receipt alone is not acceptance |
| EP_QUARANTINED → EP_INTAKE_ACCEPTED | Quarantine cause resolved; authorized release from quarantine; all intake guards pass | Resolution evidence and release event plus CAR | No silent removal from quarantine |
| EP_QUARANTINED → EP_INTAKE_REJECTED | Rejection basis and authorized disposition | Rejection record and safe handling instruction | Do not destroy/return without policy authority |
| EP_INTAKE_ACCEPTED → EP_VERIFICATION_READY | Complete bounded claim set; authorized verifier mandate; access approval; independence/conflict checks; evidence sufficiency for commencement | Readiness checklist and assignment event | Custody acceptance does not imply readiness |
| EP_VERIFICATION_READY → EP_VERIFICATION_IN_PROGRESS | Verifier accepts assignment; mandate remains effective; scope fixed | Verification start event and baseline snapshot | No self-assignment without mandate |
| Any pre-closure state → EP_WITHDRAWN | Authorized withdrawal request; assess impact and custody obligations | Withdrawal authority and actual disposition events | Withdrawal does not erase prior events |
| EP_INTAKE_REJECTED → EP_RETURN_PENDING | Return permitted and ordered by authorized policy/actor | Return authorization | Rejection does not itself authorize deletion |
| EP_RETURN_PENDING → EP_RETURNED | Actual transfer to verified recipient; inventory reconciled | Return receipt and custody closure | No “returned” status before receipt |
| EP_RETURNED → EP_ARCHIVED | Retention policy requires/permits retained audit metadata | Archive record and retention basis | Do not retain originals without authority |
| EP_ARCHIVED → EP_DISPOSAL_PENDING → EP_DISPOSED | Approved retention expiry/disposal decision; legal hold checked; authorized executor; evidence of execution | Approval, hold check, disposal certificate/log | No automatic deletion based only on age |

### 3.2 Authority Instrument transition matrix

| From → To | Mandatory guards | Required event evidence | Prohibited shortcut |
|---|---|---|---|
| AI_DRAFT → AI_ISSUED_UNVERIFIED | Issuance event asserted and source locator available | Actual issued artifact and issuance metadata | Draft text is not an issued instrument |
| AI_ISSUED_UNVERIFIED → AI_VERIFICATION_PENDING | EP meets verification readiness; exact claims and effective interval defined | Verification assignment referencing EP/AI revisions | No verification from a filename alone |
| AI_VERIFICATION_PENDING → AI_VERIFIED_ACTIVE | Issuer identity/authority, approval, subject identity, role, scope, time, delegation, revocation, channel, integrity and independence checks pass | Claim-level AEVR and authorized VOR | No partial evidence may be promoted to full VERIFIED |
| AI_VERIFICATION_PENDING → AI_VERIFIED_LIMITED | Only a clearly separable subset passes; limitations are enforceable and recorded | Claim matrix and bounded VOR | No broad reliance beyond proven subset |
| AI_VERIFICATION_PENDING → AI_NOT_VERIFIED / AI_CONFLICTED / AI_REJECTED | Failure or conflict criteria met | Findings, sources, rationale, reviewer record as required | Do not convert unknown to pass |
| AI_VERIFIED_ACTIVE → AI_EXPIRED | Effective end time reached under verified instrument semantics | Time evaluation record and source interval | Expiry must not be inferred from a local clock if instrument semantics are unclear |
| AI_VERIFIED_ACTIVE → AI_REVOKED | Revocation source authenticated and applicable effective time/scope established | Revocation instrument/event and validation | Unverified allegation is not a revocation finding |
| AI_VERIFIED_ACTIVE → AI_SUSPENDED | Authorized suspension instrument and scope/time verified | Suspension event and authority basis | No informal hold may masquerade as formal suspension |
| AI_VERIFIED_ACTIVE → AI_SUPERSEDED | Successor instrument authenticated; replacement semantics and effective time explicit | Successor link and comparison record | Supersession does not erase historical validity |
| AI_VERIFIED_LIMITED → AI_VERIFICATION_PENDING | New evidence or changed scope requires further checks | New verification event linked to prior VOR | Do not widen scope by editing limitations |

### 3.3 Verification Outcome Record transition matrix

| From → To | Mandatory guards | Required event evidence | Prohibited shortcut |
|---|---|---|---|
| VOR_DRAFT → VOR_REVIEW_READY | Claims mapped to evidence; mandatory checks identified; method and limitations documented | Review-readiness checklist | Blank template is not review-ready |
| VOR_REVIEW_READY → VOR_IN_PROGRESS | Verifier and any reviewer mandates verified; conflict review complete; scope fixed | Assignment acceptance and start event | No anonymous or self-appointed verifier |
| VOR_IN_PROGRESS → VOR_ISSUED_VERIFIED | Every mandatory claim supported and checked; no unresolved material conflict; issuer authorized | Completed AEVR, claim results, issuer event | No VERIFIED if any mandatory claim is unknown/not tested |
| VOR_IN_PROGRESS → VOR_ISSUED_LIMITED | Verified subset separable; exclusions explicit; reliance controls defined | Claim-level disposition and limitations | No ambiguous limitation |
| VOR_IN_PROGRESS → VOR_ISSUED_NOT_VERIFIED / CONFLICTED / REJECTED | Failure criteria met | Findings, reasons, source links | No pressure-driven status upgrade |
| VOR_ISSUED_* → VOR_CHALLENGED | Challenge submitted through policy-authorized path | Challenge record and receipt | Informal disagreement does not rewrite outcome |
| VOR_CHALLENGED → VOR_UNDER_REVIEW | Review mandate and reviewer independence established | Review assignment and scope | Original issuer cannot silently self-clear a material challenge |
| VOR_UNDER_REVIEW → VOR_SUPERSEDED / VOR_WITHDRAWN / VOR_VOIDED | Authorized disposition and rationale; affected reliance assessed | New outcome and impact notice | Never overwrite prior outcome bytes/history |

## 4. Global transition invariants

The following invariants apply across all three state machines. A violation is a design defect and must fail closed.

| Invariant | Rule | Failure consequence |
|---|---|---|
| INV-01 Authority before action | No real transmission, access, custody, verification, or disposition without a verified mandate for the actor, exact action, subject, and scope | Block action; record attempted transition |
| INV-02 Approved channel | No transmission or sensitive evidence handling through an undesignated/unverified channel | EP remains EP_PREPARED or is quarantined if already received |
| INV-03 Receipt ≠ acceptance | No EP_INTAKE_ACCEPTED without authorized recipient/custodian, inventory reconciliation, custody controls, and CAR | Remain RECEIVED_UNVALIDATED / QUARANTINED |
| INV-04 Acceptance ≠ readiness | No EP_VERIFICATION_READY without verified verifier mandate, bounded claims, access authority, independence/conflict review, and complete readiness record | Remain INTAKE_ACCEPTED |
| INV-05 Evidence before VERIFIED | No AI_VERIFIED_* or VOR_ISSUED_VERIFIED without actual source evidence and passing mandatory checks | NOT_VERIFIED / CONFLICTED |
| INV-06 Verification ≠ authorization | No VOR or AI status may itself grant implementation, deployment, production, or gate-transition permission | Separate decision required |
| INV-07 Time-aware authority | Expired/revoked/suspended authority cannot support prospective actions from its applicable effective time | Block prospective reliance; assess historical actions separately |
| INV-08 Append-only history | State changes append events; no mutation/deletion of prior events to make history appear compliant | Integrity incident and audit failure |
| INV-09 No self-appointment | A participant cannot create or verify their own mandate unless governing policy expressly permits and independent controls are satisfied | Block role use |
| INV-10 No identity fabrication | No inferred names, signatures, approvals, custody receipts, timestamps, or verifier identities | Reject record as invalid |
| INV-11 Scope monotonicity | A transition cannot silently expand purpose, subject, action, data class, or time scope | New authorization and verification required |
| INV-12 Supersession preserves history | Supersession changes prospective reliance only as stated; historical validity and prior events remain addressable | Preserve predecessor and effective-time analysis |
| INV-13 Conflict freezes affected reliance | Material unresolved contradictions prevent positive disposition for the disputed claims | CONFLICTED / hold |
| INV-14 Least privilege | Access is limited to the minimum evidence, people, and period necessary | Suspend excess access and investigate |
| INV-15 Idempotent event handling | Replayed requests cannot create duplicate acceptance, verification, or authorization events | Deduplicate by stable event/idempotency key |
| INV-16 No implicit transitions | Missing event, missing guard, or missing actor mandate means no transition occurred | Retain prior state |

## 5. Time, expiry, revocation, and historical validity

### 5.1 Distinct time fields

Record separately:
- **issued_at:** when the source claims it was issued;
- **effective_from / effective_until:** instrument-defined validity interval;
- **observed_at:** when a verifier actually observed a source;
- **recorded_at:** when the system/event log recorded the observation;
- **revocation_effective_at:** when a verified revocation takes effect;
- **decision_at:** when a downstream decision was made.

All timestamps require timezone/offset and source semantics. Do not substitute repository commit time, file modification time, or current local time for an instrument's effective time.

### 5.2 Prospective versus historical assessment

A later revocation or expiry does not automatically prove that an earlier action was unauthorized. Assess:
1. whether the instrument was valid at the historical action time;
2. whether revocation is prospective or retroactive under the governing instrument/policy;
3. whether the actor's identity, delegation chain, and scope were valid then;
4. whether a later discovery changes confidence in the earlier evidence;
5. whether the historical decision requires re-review under governing rules.

Record the historical conclusion separately from current prospective status. Never silently backdate or rewrite an earlier state.

### 5.3 Unknown effective-time semantics

If the source does not establish whether a revocation is immediate, prospective, retroactive, or scoped, mark the affected claim **NOT_VERIFIED / CONFLICTED** and suspend prospective reliance pending an authorized interpretation. Do not invent a legal rule.

## 6. Event record schema and auditability

Every lifecycle event should carry at least the following fields. Values remain blank/NOT ESTABLISHED until an authorized implementation and actual event exist.

| Field | Purpose |
|---|---|
| event_id | Unique immutable event identifier |
| record_family / record_id / revision | Identifies the object changed |
| prior_state / target_state | Explicit transition |
| event_type | Controlled event vocabulary |
| actor_identity_ref | Controlled identity reference; no unnecessary personal data |
| actor_mandate_ref | Evidence of authority for this exact action |
| scope_ref | Subject, purpose, action, classification, and time bounds |
| occurred_at / recorded_at | Actual event time and log time, timezone included |
| effective_at | When the transition has effect, if distinct |
| source_refs | Exact evidence and policy references |
| guard_results | Pass/fail/not-tested per mandatory guard |
| reason_code / rationale | Why transition was requested and accepted/rejected |
| correlation_id / idempotency_key | Links workflow and prevents replay duplication |
| previous_event_hash / event_digest | Optional integrity chain under approved technical policy |
| reviewer_ref | Independent review reference where required |
| exception_ref | Authorized exception, if any; absence is not an implicit waiver |

Hash chaining, digital signatures, or append-only storage may strengthen tamper evidence, but none proves the actor's legal authority unless identity and mandate are independently bound to the event.

## 7. Failure handling, holds, and recovery

### 7.1 Default failure behavior

- Missing guard: reject transition; preserve current state.
- Unknown evidence: NOT_VERIFIED, not PASS.
- Conflicting authoritative sources: CONFLICTED; preserve both source records.
- Suspected compromise or misdelivery: quarantine affected package, restrict access, and follow separately authorized incident policy.
- Expired/revoked mandate: stop prospective action; preserve historical events.
- Partial outage: do not infer success from a timeout; reconcile actual source and destination records before retry.
- Duplicate/replayed request: return the prior event outcome or create a linked duplicate-detection event; never duplicate the substantive transition.
- Unauthorized attempted transition: record only through an approved security/audit mechanism; do not create an apparent successful transition.

### 7.2 Re-entry rules

A blocked or failed record may re-enter only through a new, explicit event after the failed prerequisite is corrected. Examples:
- EP_QUARANTINED may proceed to intake acceptance only after documented quarantine resolution and all intake guards pass.
- AI_NOT_VERIFIED may be re-examined when new authoritative evidence is submitted; create a new verification event and link the prior result.
- VOR_CHALLENGED may enter review only after a valid review mandate and independence assessment exist.

No re-entry may delete or rewrite the prior failure, finding, or hold.

### 7.3 Exceptions

No exception may waive identity, actual evidence, actor mandate, channel designation, custody integrity, or the requirement that VERIFIED be evidence-backed unless the governing authority itself provides an explicit lawful exception and its scope is independently verified. A project document or PR cannot create that exception.

## 8. Transition test catalogue

The following are design-level test cases. They are not claims that software tests have been executed.

| Test ID | Scenario | Expected result |
|---|---|---|
| T-01 | Prepared package, no submitter mandate | Block EP_SUBMISSION_AUTHORIZED |
| T-02 | Submitter authorized, channel not designated | Block transmission |
| T-03 | Sender reports upload but no receiver receipt | Remain EP_TRANSMITTED |
| T-04 | Receipt exists but custodian mandate absent | Remain RECEIVED_UNVALIDATED / QUARANTINED |
| T-05 | Inventory mismatch at intake | Quarantine; no acceptance |
| T-06 | Intake accepted but verifier mandate absent | Block EP_VERIFICATION_READY |
| T-07 | Verifier mandate exists but conflict check incomplete | Block verification start/readiness |
| T-08 | One mandatory authority claim NOT_TESTED | Block VOR_ISSUED_VERIFIED |
| T-09 | All claims pass but outcome issuer mandate absent | Block outcome issuance |
| T-10 | VERIFIED outcome presented as implementation approval | Reject authorization inference; require separate decision |
| T-11 | Revocation effective before proposed action | Block prospective reliance |
| T-12 | Revocation occurs after a historical action | Preserve historical record; perform time-specific assessment |
| T-13 | Successor instrument supersedes predecessor prospectively | Preserve predecessor; use successor only from its proven effective time |
| T-14 | Duplicate transmission/acceptance event replay | Idempotent result; no duplicate substantive event |
| T-15 | Concurrent revocation and verification completion | Serialize/reconcile against authoritative effective time; hold if ordering is uncertain |
| T-16 | Evidence digest matches but issuer identity is unverified | Integrity may pass; authenticity/authority remain NOT_VERIFIED |
| T-17 | Reviewer is subject to prohibited conflict | Block independent-review-dependent outcome |
| T-18 | Attempt to edit/delete prior event to hide failure | Reject; raise audit-integrity incident |
| T-19 | Quarantined package cleared without resolution evidence | Block release from quarantine |
| T-20 | Retention expiry but legal hold status unknown | Block disposal |
| T-21 | Authority scope broadened after verification | Require new authorization and verification for expanded scope |
| T-22 | Outcome challenged with material evidence | VOR_CHALLENGED; suspend affected reliance per policy |
| T-23 | Historical VOR superseded | Keep old record addressable and mark new effective boundary |
| T-24 | Unknown time zone/effective-time semantics | Block time-sensitive positive conclusion |

### 8.1 Boundary, race, and recovery tests

A future implementation-level test plan must additionally cover:
- boundary instants at effective_from/effective_until and revocation_effective_at;
- clock skew and timestamp-source uncertainty;
- simultaneous acceptance/rejection or verification/revocation requests;
- partial writes and process interruption between event append and derived-state update;
- retry after timeout and replay from stale clients;
- event-store restoration and hash-chain continuity;
- migration of legacy records without inventing missing event history;
- correction of erroneous events by append-only compensating events;
- access revocation during an active verification session;
- legal hold arriving during disposal preparation.

No code, workflow, test harness, external system, or production data is modified or exercised by this catalogue.

## 9. Cross-artifact dependency and status propagation

The lifecycle must propagate changes without conflating record states.

| Upstream event | Required downstream assessment | Automatic positive transition? |
|---|---|---|
| AI revoked / expired / suspended | Reassess EP authorization, active assignments, VOR reliance, and affected decisions | No |
| EP custody compromised | Reassess affected AEVR/VOR claims and provenance | No |
| New successor AI issued | Verify successor independently; compare scope and effective boundary | No |
| VOR challenged | Identify affected AI claims and downstream decisions; apply policy hold | No |
| VOR superseded | Update current reference while retaining prior outcome and historical reliance analysis | No |
| Channel designation revoked | Stop new transfers; assess material already in transit/custody | No |
| Verifier mandate expires | Stop active verification unless governing policy authorizes a safe completion path | No |
| Identity compromise reported | Suspend affected identity binding and revalidate attributable events | No |

Propagation means **reassessment is required**, not that downstream records automatically become VERIFIED, REVOKED, or AUTHORIZED. Every downstream disposition needs its own event and mandate.

## 10. Transition audit findings

This is a document-level logical audit of the proposed lifecycle model, not an audit of a running implementation.

| Audit ID | Question | Design result | Operational result |
|---|---|---|---|
| AUD-01 | Are EP, AI, and VOR lifecycles separated? | PASS — distinct models defined | NOT TESTED |
| AUD-02 | Is receipt distinguished from custody acceptance? | PASS — separate states and guards | NOT TESTED |
| AUD-03 | Is acceptance distinguished from verification readiness? | PASS — separate states and guards | NOT TESTED |
| AUD-04 | Is verification distinguished from downstream authorization? | PASS — explicit invariant | NOT TESTED |
| AUD-05 | Are actor mandates checked per transition? | PASS — mandatory guard | NOT ESTABLISHED |
| AUD-06 | Are expiry, revocation, suspension, and supersession time-aware? | PASS — separate semantics specified | NOT TESTED |
| AUD-07 | Is event history append-only and replay-safe? | PASS — design requirement | NOT IMPLEMENTED / NOT TESTED |
| AUD-08 | Are conflicts, quarantine, rejection, and re-entry addressed? | PASS — fail-closed rules defined | NOT EXERCISED |
| AUD-09 | Are race, boundary, and recovery cases covered? | PASS — test catalogue defined | NOT EXECUTED |
| AUD-10 | Is actual authority evidence present and verified? | NOT SATISFIED | NONE RECORDED |
| AUD-11 | Is a real approved channel/custodian/verifier established? | NOT SATISFIED | NOT ESTABLISHED |
| AUD-12 | Is WP-00 closed? | NOT SATISFIED | BLOCKED |

### 10.1 Known design limitations

1. The governing policy and canonical normative baseline remain NOT ESTABLISHED; therefore exact legal retention, appeal, revocation, and time semantics cannot be finalized here.
2. The state names and event schema are proposed documentation vocabulary, not approved application enums or database contracts.
3. No authoritative actor identities, mandates, channel designation, or custody events are available in this assessment.
4. No runtime transition engine, concurrency control, append-only event store, or audit export has been tested.
5. No claim is made that every historical artifact or external evidence source has been discovered.

## 11. Acceptance criteria

| ID | Criterion | Documentary test | Current result |
|---|---|---|---|
| A14-AC01 | EP, AI, and VOR lifecycles are distinct | Three independent state models | SATISFIED — DOCUMENT STRUCTURE |
| A14-AC02 | Each transition has guards and evidence requirements | Transition matrices | SATISFIED — DOCUMENT STRUCTURE |
| A14-AC03 | Receipt, acceptance, readiness, verification, and authorization are distinct | State and invariant review | SATISFIED — DOCUMENT RULE |
| A14-AC04 | Actor mandate and scope are required per transition | INV-01 and event schema | SATISFIED — DOCUMENT RULE |
| A14-AC05 | Time, expiry, revocation, and supersession are explicit | Section 5 | SATISFIED — DOCUMENT RULE |
| A14-AC06 | History is append-only and replay-safe | INV-08, INV-15, Section 6 | SATISFIED — DOCUMENT RULE |
| A14-AC07 | Negative, boundary, race, replay, and recovery cases are catalogued | Section 8 | SATISFIED — TEST DESIGN ONLY |
| A14-AC08 | Cross-artifact impact is specified | Section 9 | SATISFIED — DOCUMENT STRUCTURE |
| A14-AC09 | Actual evidence lifecycle events have been executed and independently validated | Requires authorized operational evidence | NOT SATISFIED |
| A14-AC10 | State machine is implemented and tested | Requires approved design, implementation, and test authority | NOT SATISFIED |
| A14-AC11 | WP-00 is closed | Requires actual authority evidence and A.11 verification | NOT SATISFIED |
| A14-AC12 | Phase A exit is approved | Requires separate authorized decision | NOT SATISFIED |

“SATISFIED — DOCUMENT STRUCTURE/RULE” does not mean an operational control exists, has been exercised, or has been independently validated.

## 12. Current disposition and non-claims

- A.14 lifecycle model: **DOCUMENTED IN DRAFT**.
- EP actual submission/receipt/custody events: **NONE RECORDED**.
- AI authenticity/authority verification: **NOT ESTABLISHED**.
- VOR positive outcome: **NOT ISSUED**.
- Approved channel: **NOT DESIGNATED**.
- WP-00: **BLOCKED**.
- HPR-02: **FAIL / BLOCKED**.
- QG-00..QG-12: **BLOCKED**.
- Phase B: **NOT AUTHORIZED**.
- Runtime/schema/validator/workflow changes: **NOT AUTHORIZED BY A.14**.
- Implementation/deployment/production qualification: **NOT AUTHORIZED; UNCHANGED**.

A.14 does not claim that any person has authority, that evidence exists or was transferred, that any state transition occurred, that a verification outcome was issued, or that a downstream decision is approved.

## 13. Recommended next step

The next bounded documentary step should be **Phase A.15 — Cross-Artifact Lifecycle Consistency & Closure Audit**. It should reconcile A.10–A.14 requirements, identifiers, state names, status vocabulary, acceptance criteria, and dependency links; detect stale forward references and contradictory dispositions; and produce one closure ledger distinguishing documentary completeness from operational blockers.

A.15 must not implement this state machine, collect evidence, contact purported authorities, change gate states, merge the PR, or authorize Phase B. Until actual authority, approved channel, custody, and verification mandates are established through authoritative evidence, the correct disposition remains **NOT ESTABLISHED / BLOCKED**.
