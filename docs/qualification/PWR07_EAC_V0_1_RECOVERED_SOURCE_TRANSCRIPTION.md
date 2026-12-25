# PWR-07 — Evidence Acceptance Criteria v0.1
**Recovered source transcription — PROVISIONAL / DESIGN ONLY**

- Source title: `PWR-07 — Evidence Acceptance Criteria v0.1 (PROVISIONAL) (DESIGN ONLY) (58 EVIDENCE IDs)`
- Recovery record date: 2026-12-25
- Recovery basis: conversation content pasted by the project owner into ChatGPT on 2026-12-25.
- Authentication boundary: this is a faithful structured transcription of the supplied conversation excerpt. The original conversation export/message metadata, author identity metadata, and original attachment bytes have not been independently authenticated.
- Normative/approval effect: NONE. This record does not approve EAC, accept evidence, close NCRs, approve supersession, freeze a baseline, authorize implementation, or change HPR-02.

> Recovery status: the 58 identifiers, module allocation, per-item acceptance/rejection criteria, common EAC-01–EAC-10 rules, lifecycle states, decision-record schema, and historical processing order are now recovered from owner-supplied conversation content. Do not continue to classify those contents as NOT RECOVERED. Their original-source metadata and independent authentication remain unverified.

## 1. Evidence Gap processing order (recovered)

The source explicitly says not to process M01, M02, M03 independently in numerical order because the modules depend on one another. The collection order is:

1. **M01:** Authority Registry, capability mapping, delegation and approval.
2. **M05:** Event history, replay journal and migration records.
3. **M03:** Evidence Registry, snapshot, custody and revocation.
4. **M04:** State transition matrix and negative test results.
5. **M02:** Closure survival and reconfirmation.
6. **M06:** Scope mapping and qualification limitations.
7. **M07:** Emergency override policy and post-event review.
8. **M08:** Case/Closure lineage and supersession approval.

Rationale: safe replay cannot be confirmed without complete event history; valid Closure cannot be confirmed until authority and evidence snapshots are verified.

## 2. Historical round-01 decision (recovered)

| Item | Historical status |
|---|---|
| PWR-07 Evidence Gap Ledger 01 | `PROVISIONAL — BUILT` |
| Evidence ID inventory | `58 IDENTIFIED` |
| NCR-M01–M08 | `OPEN` |
| Evidence execution | `NOT VERIFIED` |
| Independent verification | `NOT VERIFIED` |
| Supersession | `NOT APPROVED` |
| Baseline freeze | `NOT AUTHORIZED` |
| GitHub modification | `NONE` |

The next stated step was to build EAC for all 58 IDs. Each ID must have validity criteria, provenance, version, creator, authority, integrity checks, acceptance/rejection conditions, and independent verifier. Finding a file must not automatically qualify it as evidence.

The owner explicitly stated that no Evidence ID was considered satisfied merely because a design document had been found.

## 3. Common EAC acceptance rules

Each Evidence ID is evaluated against ten common criteria:

| Criterion | Requirement |
|---|---|
| EAC-01 — Identity | Unique Evidence ID; no duplicate or ambiguous identity. |
| EAC-02 — Provenance | Identifiable creation source, path, or originating system. |
| EAC-03 — Version | Version, creation time, and effectivity status recorded. |
| EAC-04 — Integrity | Appropriate integrity check and verification result. |
| EAC-05 — Authenticity | Originating source and responsible subject established; hash alone is insufficient. |
| EAC-06 — Content | Content is suitable for the Evidence ID's intended purpose. |
| EAC-07 — Authority | Creator, performer, and approver hold the corresponding authority. |
| EAC-08 — Temporal validity | Evidence was valid at the time of the action it is intended to prove. |
| EAC-09 — Traceability | Linkage to relevant invariant, case, decision, transition, or artifact. |
| EAC-10 — Independent verification | Independent check with a reproducible conclusion. |

**Fail-closed rule:** if a mandatory criterion lacks evidence, the Evidence ID must not be treated as `ACCEPTED`.

## 4. EAC lifecycle states

| State | Meaning |
|---|---|
| `NOT_SUBMITTED` | No evidence submitted. |
| `SUBMITTED` | Evidence submitted but not assessed. |
| `UNDER_REVIEW` | Under assessment. |
| `ACCEPTED` | All mandatory criteria satisfied. |
| `ACCEPTED_WITH_LIMITATION` | Accepted only within an explicitly recorded limitation. |
| `REJECTED` | Criteria not satisfied. |
| `UNKNOWN` | Insufficient information to conclude. |
| `REVOKED` | Evidence validity has been revoked. |
| `SUPERSEDED` | Validly replaced by newer evidence while preserving history. |

`ACCEPTED_WITH_LIMITATION` must not be used to satisfy an NCR mandatory requirement if the limitation removes the ability to prove the closure condition.

## 5. Per-ID acceptance and rejection criteria — all 58 IDs

### M01 — Authority validity and delegation (7 IDs)

| Evidence ID | Acceptance criteria | Rejection criteria |
|---|---|---|
| M01-E01 | Authority Registry has authority ID, owner, version, capability, scope, validity period, status, and change history. | Registry lacks owner, scope, or version; current authority cannot be determined. |
| M01-E02 | Mapping links each transition to its required capability and corresponding validation rule. | Only a generic capability list exists; no specific transition mapping. |
| M01-E03 | Delegation records principal, delegate, source authority, scope, validity period, and an unbroken delegation chain. | Delegation chain has a gap or delegate self-grants authority. |
| M01-E04 | Approval records approver, authority reference, approved subject, time, and scope. | Approver lacks authority or approval does not identify the approved object. |
| M01-E05 | Revocation records authority ID, reason, effective time, actor, and revocation scope. | Effective time or revoked subject cannot be determined. |
| M01-E06 | Propagation proof shows all relevant dependencies received and applied the revocation event. | Only event publication is shown; application by dependencies is not proven. |
| M01-E07 | Runtime log records the authority snapshot at transition time, validation result, and final state. | Current authority snapshot is used to infer authority for a historical action. |

Source invariant references: v4.6 ATI-01–ATI-10; v4.7 RI-02/RI-17/RI-18.

### M02 — Closure replay and reactivation (6 IDs)

| Evidence ID | Acceptance criteria | Rejection criteria |
|---|---|---|
| M02-E01 | Snapshot identifies Closure ID, version, state, timestamp, and event watermark. | Snapshot cannot establish state at capture time. |
| M02-E02 | Suspension/revocation record links Closure ID, actor, reason, scope, and effective time. | Only current state exists; transition history is absent. |
| M02-E03 | Recovery log records operation, actor, input snapshot, event range, output, and result. | Recovery actions cannot be reconstructed. |
| M02-E04 | Event-ordering proof shows replay processes events in correct order and does not skip newer events. | Event sequence is incomplete or has unexplained gaps. |
| M02-E05 | Closure Survival Test covers restore/replay for ACTIVE, SUSPENDED, REVOKED, and UNDER_REVIEW. | Only test descriptions exist without run results, or negative tests are absent. |
| M02-E06 | Reconfirmation has its own predicate, new evidence snapshot, authority, and approval. | Recovery PASS is used to automatically restore Closure PASS. |

Source invariant references: v4.6 CSI-01–CSI-12; v4.7 RI-04/RI-15/RI-21/RI-24; v4.8 CSA.

### M03 — Evidence and snapshot validity (8 IDs)

| Evidence ID | Acceptance criteria | Rejection criteria |
|---|---|---|
| M03-E01 | Registry contains Evidence ID, type, owner, source, version, status, and dependencies. | Evidence has no identity or its source cannot be traced. |
| M03-E02 | Snapshot manifest records all components, versions, timestamp, event watermark, and scope. | Snapshot omits components or cannot establish its time. |
| M03-E03 | Custody record covers creation, storage, transfer, and access. | Unexplained custody gap exists. |
| M03-E04 | Authenticity verification validates issuer/source, signature, or suitable authentication mechanism. | Only a hash exists; issuer identity is not authenticated. |
| M03-E05 | Registry records revoked, expired, stale, and superseded status with effective time. | Status at the time evidence was used cannot be established. |
| M03-E06 | Impact assessment links changed evidence to affected decisions, Closures, and dependencies. | No dependency analysis; conclusion is only a general assertion. |
| M03-E07 | Revalidation uses a new evidence snapshot and records criteria, result, and approver. | Old snapshot is reused without rechecking validity. |
| M03-E08 | Independent reconstruction can reproduce source, version, custody, and evidence status. | Reviewer only reads the producer's conclusion without checking the source. |

Source invariant references: v4.4–v4.9; v4.7 RI-07/08/15/22.

### M04 — UNKNOWN/FAILED/BLOCKED propagation (7 IDs)

| Evidence ID | Acceptance criteria | Rejection criteria |
|---|---|---|
| M04-E01 | State Dictionary defines each state, meaning, entry/exit conditions, and terminal states. | A state has multiple uncontrolled interpretations. |
| M04-E02 | Transition Matrix lists valid/invalid transitions, preconditions, and authority. | A transition has an unidentified actor or undefined condition. |
| M04-E03 | UNKNOWN tests prove no shortcut to PASS or NO IMPACT. | Tests cover only favorable cases. |
| M04-E04 | FAILED tests prove failure cannot become success through retry, replay, or recovery. | FAILED is overwritten without a new valid event. |
| M04-E05 | BLOCKED tests prove restrictions propagate to downstream modules. | Downstream module treats BLOCKED as COMPLETE or PASS. |
| M04-E06 | Cross-module report compares input/output states and demonstrates no contradiction. | Only isolated module reports exist. |
| M04-E07 | Independent reconstruction derives state from events and evidence, not the final displayed state. | State origin cannot be reconstructed. |

Source invariant references: v4.6 RSI-03/07/08; v4.7 RI-05/06/24.

### M05 — Historical integrity and replay journal (8 IDs)

| Evidence ID | Acceptance criteria | Rejection criteria |
|---|---|---|
| M05-E01 | Event log preserves committed events with identity, sequence, and integrity verification. | Historical event is modified/deleted without a new corrective event. |
| M05-E02 | Registry proves event identity and sequence are unique and unambiguous. | Event order cannot be determined. |
| M05-E03 | Replay journal records input, event range, version, actor, operation, and output. | Replay operation cannot be reconstructed. |
| M05-E04 | Idempotency tests prove retry does not create duplicate side effects. | Retry result is unstable or creates duplicate records. |
| M05-E05 | Compensation references the original event and records the compensating effect. | Compensation overwrites the original event or lacks linkage. |
| M05-E06 | Migration manifest contains source version, target version, mapping, exceptions, and verification results. | Mapping between pre- and post-migration data cannot be traced. |
| M05-E07 | Before/after report proves identity, history, authority, and verdict were not lost. | An unexplained change exists. |
| M05-E08 | Independent reconstruction rebuilds history from an independent source and compares it with the system. | Report is generated only from the same source under test. |

Source invariant references: v4.7 RI-01/09/11–14/19/22; v4.8 migration controls.

### M06 — Scope and qualification boundaries (7 IDs)

| Evidence ID | Acceptance criteria | Rejection criteria |
|---|---|---|
| M06-E01 | Scope Registry defines scope, owner, version, and containment relationships among scopes. | Scope boundary cannot be established. |
| M06-E02 | Mapping links scope to Case, Closure, Evidence, and dependencies. | An object is unmapped or ambiguously mapped. |
| M06-E03 | Suspension record specifies object, scope, reason, and duration. | Suspension scope exceeds the approved scope. |
| M06-E04 | Revalidation record identifies exact scope and evidence snapshot reassessed. | Revalidation scope cannot be distinguished from the entire system. |
| M06-E05 | Qualification limitation states limits, conditions, and excluded objects. | Qualification result is interpreted more broadly than its actual scope. |
| M06-E06 | Partial-scope tests cover both in-scope and out-of-scope cases. | A local PASS automatically creates global PASS. |
| M06-E07 | Independent review reconstructs scope and checks affected dependencies. | Reviewer cannot establish the scope boundary. |

Source invariant references: v4.6 CSI-03/07, RSI-04; v4.7 RI-20/21; v4.9 IRC.

### M07 — Emergency override governance (7 IDs)

| Evidence ID | Acceptance criteria | Rejection criteria |
|---|---|---|
| M07-E01 | Policy defines permitted override cases, conditions, limits, and prohibited behavior. | Only a generic statement that emergency override is permitted exists. |
| M07-E02 | Authority assignment predefines actor, capability, and permission scope. | Authority is granted retroactively or actor self-grants during override. |
| M07-E03 | Preconditions define trigger, time limit, and containment measures. | No end condition or controlled scope exists. |
| M07-E04 | Execution record contains actor, authority, reason, scope, timestamp, action, and result. | Actor, reason, or authority reference is missing. |
| M07-E05 | Audit log is immutable and independently inspectable. | Override actor can modify/delete the log without trace. |
| M07-E06 | Post-event review is performed independently and records conclusions and deviations. | Override performer approves their own post-event review. |
| M07-E07 | Expiry/closure record proves temporary authority ended or was revoked. | Override remains indefinite or has no terminal state. |

Source invariant references: v4.6 ATI-07; v4.8 RAI-07/08/09/17.

### M08 — Historical linkage across cases and closures (8 IDs)

| Evidence ID | Acceptance criteria | Rejection criteria |
|---|---|---|
| M08-E01 | Case Registry has unique Case ID, version, and provenance. | Case ID is reused or changed without traceability. |
| M08-E02 | Link Registry identifies predecessor, successor, relation type, and source reference. | Link is inferred rather than supported by evidence. |
| M08-E03 | Closure Registry preserves Closure identity and status history. | New Closure overwrites old Closure identity or history. |
| M08-E04 | Reopen record references prior Case, reason, and authority. | Reopen is not linked to the original Case. |
| M08-E05 | Supersession record satisfies SR-01–SR-10, with approval and effective scope. | Any mandatory condition is missing but item is still marked SUPERSEDED. |
| M08-E06 | Dependency report proves change impact propagates to all dependent objects. | Only direct objects are checked; indirect dependencies are omitted. |
| M08-E07 | Migration linkage verification proves links survive migration/replay. | A predecessor/successor link is lost or changed without explanation. |
| M08-E08 | Independent lineage reconstruction rebuilds Case–Decision–Closure–Supersession chain. | Historical chain cannot be independently reconstructed. |

Source invariant references: v4.6 CSI-01/08/09; v4.7 RI-11/12/23; v4.9 SR-01–SR-10.

## 6. Evidence Acceptance Decision Record schema

Each assessment must create a separate decision record. The schema below was proposed, not approved:

```yaml
evidence_acceptance_record:
  evidence_id: "M01-E01"
  ncr_id: "NCR-M01"

  source:
    artifact_name: null
    repository_or_library: null
    path_or_reference: null
    source_version: null
    content_digest: null

  provenance:
    created_by: null
    created_at: null
    source_system: null
    custody_reference: null

  authority:
    actor_id: null
    capability_ref: null
    authority_ref: null
    approval_ref: null

  validation:
    eac_01_identity: UNKNOWN
    eac_02_provenance: UNKNOWN
    eac_03_version: UNKNOWN
    eac_04_integrity: UNKNOWN
    eac_05_authenticity: UNKNOWN
    eac_06_content: UNKNOWN
    eac_07_authority: UNKNOWN
    eac_08_temporal_validity: UNKNOWN
    eac_09_traceability: UNKNOWN
    eac_10_independent_verification: UNKNOWN

  decision:
    status: NOT_SUBMITTED
    accepted_scope: null
    limitations: []
    rejection_reasons: []
    reviewer_id: null
    review_authority_ref: null
    decision_timestamp: null
    decision_reference: null
```

Do not enter PASS merely because a file exists. Every result must reference specific evidence.

## 7. Acceptance decision mechanism

The supplied decision flow is:

1. Submit evidence.
2. Verify identity. If NO → REJECTED.
3. Verify provenance and integrity. If NO → UNKNOWN.
4. Verify authority. If NO → REJECTED.
5. Verify content and scope. If NO → REJECTED.
6. Perform independent review. If FAIL → REJECTED; if PASS → ACCEPTED.

Additional rules:

- A valid hash does not prove content authenticity.
- Valid approval does not prove execution was correct.
- A PASS test does not prove the runner had authority.
- A complete snapshot does not prove it remains valid.
- New evidence does not automatically replace old evidence.
- Evidence accepted for one scope is not automatically accepted for another.

## 8. EAC v0.1 summary and approval boundary

| Measure | Source value |
|---|---:|
| Evidence IDs with individual criteria | 58 |
| Common criteria | 10 |
| NCRs covered | 8 |
| Decision record schema | 1 |
| EAC status | PROVISIONAL |
| Approval | NOT GRANTED |
| Execution | NOT STARTED |
| GitHub publication at original drafting time | NOT PERFORMED |

Three matters were expressly left for decision and not self-determined by the author:

1. **EAC approver:** identify authority and approval record; author is not presumed to have approval authority.
2. **Independence standard:** determine whether reviewer is independent in authority, data source, and execution process.
3. **HPR-02 relationship:** EAC evaluates evidence; it is not a new invariant set replacing RI/RSI/CSI/ATI/RAI.

Conclusion in the source: EAC v0.1 was designed for all 58 Evidence IDs; no evidence was assessed ACCEPTED, no NCR was closed, and no GitHub change was made at the time of original drafting.

## 9. Next step stated in the recovered conversation

Build the **EAC Validation Matrix** and check every criterion against v4.0–v4.9, particularly authority, temporal validity, independent verification, and supersession. Complete this check before using EAC as an official acceptance standard.

---

## 10. Recovery integrity and use restrictions

- The 58 IDs and their per-ID criteria above are transcribed from the owner-supplied conversation excerpt; they are no longer missing from the working record.
- The source excerpt itself does not provide the original platform message ID, export metadata, signed author attestation, or original attachment digest. Those source-authentication fields remain unverified.
- Keep the historical status of NCR-M01–M08 as OPEN, execution and independent verification NOT VERIFIED, supersession NOT APPROVED, baseline freeze NOT AUTHORIZED, and original-time GitHub modification NONE.
- Do not change historical Gap Ledger counts (FOUND 0 / PARTIAL 15 / NOT FOUND 43) based only on recovering the EAC design criteria. Those counts describe whether evidence artifacts were found, not whether the EAC criteria themselves were recovered.
- Do not mark any Evidence ID ACCEPTED, do not close any NCR, do not approve EAC, and do not change HPR-02 state through this transcription.
