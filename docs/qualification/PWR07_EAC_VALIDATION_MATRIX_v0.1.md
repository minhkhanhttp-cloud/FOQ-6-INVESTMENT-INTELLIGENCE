# PWR-07 — EAC Validation Matrix v0.1
**Status:** PROVISIONAL / DESIGN-ONLY / VALIDATION-IN-PROGRESS  
**Qualification effect:** NONE  
**Approval effect:** NONE  
**Source:** recovered EAC v0.1 transcription in `PWR07_EAC_V0_1_RECOVERED_SOURCE_TRANSCRIPTION.md`  
**Repository comparison:** HPR-02 v4.0–v4.9 reconstruction PR heads #114–#124

## 1. Purpose and decision boundary

This matrix compares the recovered EAC v0.1 design with the actual repository files on the HPR-02 v4.0–v4.9 PR heads. It is a semantic/documentary comparison only. It does not establish that any reconstructed HPR-02 document is an approved normative baseline, and it does not accept evidence or close an NCR.

The matrix uses these distinct dimensions:

- **Semantic compatibility:** whether the EAC requirement is aligned with the cited source meaning.
- **Authority verification:** whether an approved authority/approval record exists. A Draft PR is not approval.
- **Temporal verification:** whether the rule requires and binds the relevant time/version; actual historical validity remains evidence-dependent.
- **Independent verification:** whether independent review/reconstruction has actually been performed, not merely designed.
- **Supersession:** whether an authorized, scope-specific supersession relationship exists.
- **Final disposition:** a design-validation disposition only; not an Evidence Acceptance Decision.

### Status vocabulary

| Value | Meaning |
|---|---|
| `COMPATIBLE — DESIGN` | The design criterion aligns with the cited source at the semantic level; authority and execution remain separate. |
| `PARTIAL` | Related source control exists, but coverage, exact mapping, or detail is incomplete. |
| `CONFLICT CANDIDATE` | Potential type, scope, or decision-semantics mismatch requires resolution. |
| `UNKNOWN` | The source or applicability is insufficient to conclude. |
| `OPEN` | Supersession/approval/authority disposition remains unresolved. |
| `PENDING` | No final EAC validation disposition is issued. |

## 2. Repository source inventory and synchronization status

The following source files were fetched from the exact head branches of the indicated PRs. All are open Draft reconstruction artifacts, not merged/approved baselines.

| Version | PR | Repository artifact / source family | Observed status | Matrix use |
|---|---:|---|---|---|
| v4.0 | #114 | End-to-end traceability; AC-01–05, APC-01–05, EPC-01–03, ES-01–05, closure proof | OPEN / DRAFT | Traceability, sufficiency, authority/approval, bounded closure |
| v4.1 | #115 | Canonical Traceability Ledger; RI-01–16, VR-01–07, GI-01–08 | OPEN / DRAFT | Identity, relationships, version, scope, temporal and bidirectional traceability |
| v4.2 | #116 | Adversarial ledger consistency; snapshot, validator independence, reproducibility, anti-forgery | OPEN / DRAFT | Integrity/authenticity/completeness separation and independent reproduction |
| v4.3 | #117 | Normative Audit Oracle; PASS/FAIL/BLOCKED/UNKNOWN, conflicts and migration | OPEN / DRAFT | Verdict semantics, normative conflict handling and version migration |
| v4.4 | #118 | Evidence provenance, custody, transformation, test binding, verdict provenance | OPEN / DRAFT | Source identity, custody, authenticity, immutable history and reconstruction |
| v4.5 | #119 | Evidence admissibility, authority, approval scope, temporal validity, exclusions, reliance | OPEN / DRAFT | Authority/delegation, approval scope, time validity, admissibility and impact |
| v4.6 | #121 | Change events, RSI, CSI, ATI, state machine and transition authority | OPEN / DRAFT | State transitions, Closure lifecycle, authority and scope |
| v4.7 | #122 | Historical consistency HC-01–10; recovery RI-01–24 | OPEN / DRAFT | Event history, replay, journal, authority-at-action-time and fail-closed controls |
| v4.8 | #123 | VI-01–10 migration; CSA-01–10 Closure survival; RAI-01–20 resilience | OPEN / DRAFT | Migration, Closure survival, independent review and resilience |
| v4.9 | #124 | NBI, IRC, SR-01–10, QEL/QE-01–10, conflicts and baseline lifecycle | OPEN / DRAFT | Normative reconciliation, supersession, QEL and approval boundary |
| v4.0–v4.9 master | #120 | Master lineage and namespace/collision audit | OPEN / DRAFT | Source lineage, identifier collisions and approval status |

**Repository synchronization finding:** the cited artifacts exist on their respective PR heads, but none is an approved normative baseline on the evidence inspected. The PR #120 master register also records that formal approval and implementation authorization are not established. Therefore, a design-level semantic match must not be reported as normative approval or implementation verification.

## 3. Cross-version semantic checks

### 3.1 EAC-01 — Unique identity

- v4.0 requires unique Evidence identity and rejects filename/path as sufficient identity (EPC-01).
- v4.1 defines canonical object identity and first-class relationship identity.
- v4.4 requires unique provenance and custody event identities.
- v4.9 QEL binds evidence references to baseline, requirement, invariant, test and execution.

**Finding:** COMPATIBLE — DESIGN. The EAC identity requirement is aligned. Each matrix mapping must still bind the exact source version and object namespace; identifier string alone is insufficient.

### 3.2 EAC-02 — Provenance/source identity

- v4.0 requires source, provenance and authority continuity.
- v4.1 requires relationship provenance and exact references.
- v4.4 defines source-to-Evidence provenance, acquisition actor/time/method and custody chain.
- v4.7 HC-08 requires provenance continuity for restored artifacts.

**Finding:** COMPATIBLE — DESIGN. A path, filename or digest alone is insufficient. Source authentication and custody must remain separate.

### 3.3 EAC-03 — Version/time/effectivity

- v4.0 binds approval to exact object/version and relevant time.
- v4.1 defines versioning and warns that a higher version does not imply validity or authority (VR-07).
- v4.5 defines valid-time, transaction-time, observation-time, decision-time, clock source and uncertainty.
- v4.7 preserves historical version and event boundaries; v4.8 VI-01–VI-08 preserve identity/version through migration.

**Finding:** COMPATIBLE — DESIGN, with required clarification. EAC-03 must cover exact version/effectivity and version binding. It must not absorb or replace EAC-08 temporal validity.

### 3.4 EAC-04 — Integrity

- v4.2 separates integrity from authenticity and completeness; a hash proves only integrity of content actually included.
- v4.4 defines content digest, custody event integrity and append-only history.
- v4.7 RI-01/RI-11 preserve committed history.

**Finding:** COMPATIBLE — DESIGN. Integrity PASS cannot imply source authenticity, completeness, or truth.

### 3.5 EAC-05 — Authenticity beyond hash

- v4.2 SAI-04 requires source authenticity; the source must be identifiable.
- v4.4 EPI-07 prohibits false authentication and distinguishes declared, corroborated and independently authenticated provenance.
- v4.7 RI-08 explicitly states that hash does not prove authenticity.

**Finding:** COMPATIBLE — DESIGN. The EAC distinction between integrity and authenticity is required and consistent.

### 3.6 EAC-06 — Content-to-purpose suitability

- v4.0 ES-02 requires exact claim support; ES-04 bounds conclusions to evidence scope.
- v4.5 evaluates admissibility by purpose and claim, and distinguishes admissibility from sufficiency.
- v4.9 QEL links evidence to requirement, invariant, test, execution and qualification scope.

**Finding:** COMPATIBLE — DESIGN. The item-specific purpose and accepted scope must be explicit; existence of a file is not substantive sufficiency.

### 3.7 EAC-07 — Authority

- v4.0 AC-01–05 and APC-01–05 bind actor, action, scope, delegation, object/version and time.
- v4.5 ACI-01–10 and ASI-01–12 require traceable capability, delegation, approval dimensions and revocation.
- v4.6 ATI-01–10 require authorized actors, capability matching, scope, delegation, separation of duties, no self-approval, revocation propagation and authority snapshot.
- v4.7 RI-02/RI-17/RI-18 prohibit recovery from granting authority and require authority valid at action time and separation of duties.

**Finding:** COMPATIBLE — DESIGN. A missing authority link is not proof that authority was valid; it remains UNKNOWN/BLOCKED unless positively disproven.

### 3.8 EAC-08 — Temporal validity

- v4.0 AC-03 and APC-04 require authority/approval valid at action time.
- v4.1 RI-08 requires relationship validity in the relevant interval.
- v4.5 TVI-01–12 define timezone, valid-time, transaction-time, observation-time, decision-time, clock source/uncertainty, ordering and expiry.
- v4.7 HC-07 requires retroactive timestamp change to have a correction record.

**Finding:** COMPATIBLE — DESIGN. EAC-08 needs an explicit event-time predicate and clock-uncertainty handling; the criterion cannot be satisfied by a current status lookup alone.

### 3.9 EAC-09 — Traceability

- v4.0 requires forward/reverse traversal from authority through approval, evidence, claim, dependency, reliance, decision and closure.
- v4.1 requires first-class relationship records and bidirectional validation.
- v4.4 binds Evidence to Test Execution and Verdict.
- v4.9 QEL requires resolvable edges from governance authority to independent verdict and qualification decision.

**Finding:** COMPATIBLE — DESIGN. Exact source-version and namespace binding is mandatory. A textual reference alone is not a verified relationship.

### 3.10 EAC-10 — Independent/reproducible verification

- v4.0 requires distinguishable creator, supporting evidence, independent checker and result.
- v4.2 defines independence levels L0–L3 and requires independent reproduction.
- v4.4 requires reconstruction from Verdict back to original source.
- v4.8 defines independence dimensions and I0–I3; I3 means reconstruction from controlled evidence sources.
- v4.9 QE-09 and QEL require independent review and approval/qualification references.

**Finding:** PARTIAL. The EAC principle is aligned, but EAC v0.1 does not specify the minimum independence level, risk-based selection rule, or how to handle common-mode source/tooling dependence. This requires an explicit EAC design clarification and competent approval.

## 4. Per-Evidence-ID Validation Matrix — 58 rows

**Important:** The source EAC provides module-level invariant references, not a fully explicit invariant mapping for each individual ID. The mappings below are proposed traceability candidates derived from the item's stated purpose and the exact repository source definitions. They are not asserted as approved `IDENTICAL`, `REFINES`, `EXTENDS`, or `SUPERSEDES` relationships.

All rows retain:
- Authority verification: UNKNOWN (all cited HPR-02 source PRs are Draft/unapproved).
- Independent verification: UNKNOWN (no independent execution/reconstruction is evidenced).
- Supersession: OPEN where a supersession claim is relevant; otherwise UNKNOWN.
- Final disposition: PENDING; no Evidence Acceptance Decision is made.

### M01 — Authority validity and delegation

| Evidence ID | Item criterion (short) | Candidate repository mapping | Semantic | Temporal | Conflict / resolution | Final |
|---|---|---|---|---|---|---|
| M01-E01 | Authority Registry identity, owner, version, capability, scope, validity, status/history | v4.0 AC-01–05; v4.1 canonical object record; v4.5 ACI-01–10; v4.6 ATI-01/03/10 | COMPATIBLE — DESIGN | PARTIAL | Define canonical authority registry owner/schema; retain exact historical authority snapshot | PENDING |
| M01-E02 | Transition-to-capability mapping | v4.6 ATI-01/02/03; transition capability matrix | COMPATIBLE — DESIGN | PARTIAL | Map each actual transition to capability and scope; do not infer from role label | PENDING |
| M01-E03 | Complete delegation chain | v4.0 AC-04; v4.5 ACI-05/06/07; v4.6 ATI-04; v4.7 RI-17/18 | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Bind each delegation link to parent authority, scope and effective time | PENDING |
| M01-E04 | Approval actor, authority, object, time and scope | v4.0 APC-01/02/04; v4.5 ASI-01–12; v4.6 ATI-05/06 | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Approval scope must include subject/object/action/purpose/time/conditions | PENDING |
| M01-E05 | Revocation record and effective time | v4.4 PAI-02; v4.5 ACI-08; v4.6 ATI-08; v4.7 HC-09 | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Preserve event history and assess downstream impact; no retroactive rewriting | PENDING |
| M01-E06 | Revocation propagation to dependencies | v4.0 RT-02; v4.5 DRI-04/PAI-03; v4.6 ATI-08; v4.7 RI-20 | COMPATIBLE — DESIGN | PARTIAL | Prove each dependency applied the event, not merely received/published it | PENDING |
| M01-E07 | Runtime authority snapshot at transition | v4.6 ATI-10 and transition authorization record; v4.7 RI-17 | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Snapshot must be event-time bound and immutable; current authority cannot prove historical authority | PENDING |

### M02 — Closure replay and reactivation

| Evidence ID | Item criterion (short) | Candidate repository mapping | Semantic | Temporal | Conflict / resolution | Final |
|---|---|---|---|---|---|---|
| M02-E01 | Closure snapshot identity/state/time/event watermark | v4.2 SAI-01–08; v4.6 CSI-12; v4.7 HC-05 | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Bind snapshot to declared scope, event boundary and exact version | PENDING |
| M02-E02 | Suspension/revocation record | v4.6 CSI-02/03/08/11/12; v4.7 HC-09 | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Preserve prior Closure and effective-time history | PENDING |
| M02-E03 | Recovery operation journal | v4.7 RI-13; Recovery Journal/Proof Package; v4.8 recovery proof manifest | COMPATIBLE — DESIGN | PARTIAL | Require operation, actor, inputs, event range, output, result and version | PENDING |
| M02-E04 | Event ordering and no skipped later events | v4.2 CCI-05; v4.7 HC-01/04/05; RI-15/16 | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Distinguish committed sequence, event boundary and stale snapshot | PENDING |
| M02-E05 | Closure Survival Test for ACTIVE/SUSPENDED/REVOKED/UNDER_REVIEW | v4.8 CSA-01–10; v4.6 Closure lifecycle | PARTIAL | PARTIAL | **EAC-C03:** CSA scenarios do not explicitly demonstrate each of the four named states as a complete state-coverage set; add explicit tests/results for SUSPENDED and UNDER_REVIEW | PENDING |
| M02-E06 | Separate reconfirmation predicate, new snapshot, authority and approval | v4.6 CSI-05/06; v4.7 RI-21; v4.8 RAI-14/15 | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Recovery PASS must remain distinct from Closure PASS/reconfirmation | PENDING |

### M03 — Evidence and snapshot validity

| Evidence ID | Item criterion (short) | Candidate repository mapping | Semantic | Temporal | Conflict / resolution | Final |
|---|---|---|---|---|---|---|
| M03-E01 | Evidence Registry identity/type/owner/source/version/status/dependencies | v4.1 canonical object/relationship registry; v4.4 provenance record; v4.9 QEL | COMPATIBLE — DESIGN | PARTIAL | Define authoritative registry identity and exact version/scope links | PENDING |
| M03-E02 | Snapshot manifest completeness, version, time, event watermark and scope | v4.2 SAI-01–08; v4.7 HC-05; v4.8 recovery proof manifest | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Integrity, authenticity and completeness remain separate checks | PENDING |
| M03-E03 | Append-only custody from creation through access | v4.4 CCI-01–10 and Custody Event schema | COMPATIBLE — DESIGN | PARTIAL | Explicitly version-qualify CCI as v4.4; CCI-01–05 also exists in v4.2 with different meanings | PENDING |
| M03-E04 | Authenticity beyond hash | v4.2 SAI-04; v4.4 EPI-01/07 and P0/P1/P2; v4.7 RI-08 | COMPATIBLE — DESIGN | PARTIAL | Identify issuer/source and authentication method; digest alone is insufficient | PENDING |
| M03-E05 | Revoked/expired/stale/superseded status and effective time | v4.4 PAI-01/02/04/06; v4.5 TVI-10–12 and EXI; v4.6 CSI; v4.9 baseline lifecycle | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Define Evidence-state vocabulary separately from Verdict/Closure states | PENDING |
| M03-E06 | Impact assessment across decisions, Closures and dependencies | v4.0 RT-02; v4.5 DRI-01–10/PAI-03; v4.6 RSI; v4.7 RI-20 | COMPATIBLE — DESIGN | PARTIAL | Require forward/reverse dependency completeness; missing edge remains UNKNOWN | PENDING |
| M03-E07 | Revalidation with new snapshot, criteria, result and approver | v4.6 RSI-04/05 and CSI-05/06; v4.7 RI-21; v4.8 RAI-13/15 | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | New assessment record must not rewrite prior verdict | PENDING |
| M03-E08 | Independent reconstruction of source/version/custody/status | v4.2 RP-08/VI-06; v4.4 VPI-10/section 8; v4.8 I3 | PARTIAL | PARTIAL | Specify minimum independence level and controlled source access (EAC-C10) | PENDING |

### M04 — UNKNOWN/FAILED/BLOCKED propagation

| Evidence ID | Item criterion (short) | Candidate repository mapping | Semantic | Temporal | Conflict / resolution | Final |
|---|---|---|---|---|---|---|
| M04-E01 | State Dictionary defines state, entry/exit and terminal conditions | v4.0 verdict definitions; v4.3 Oracle verdict contract; v4.6 state machine; v4.7 recovery output states | COMPATIBLE — DESIGN | PARTIAL | Separate Evidence lifecycle, audit verdict, recovery state and Closure lifecycle namespaces | PENDING |
| M04-E02 | Transition Matrix defines valid/invalid transitions, preconditions and authority | v4.6 RSI/CSI/ATI and transition authorization record; v4.7 transition journal | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Each transition must bind exact rule/version and actor authority | PENDING |
| M04-E03 | UNKNOWN cannot shortcut to PASS or NO IMPACT | v4.0 verdict rules; v4.3 NCI-05/AO-10; v4.7 RI-05/24; v4.8 coverage status | COMPATIBLE — DESIGN | PARTIAL | Define UNKNOWN propagation at every downstream interface | PENDING |
| M04-E04 | FAILED cannot become success through retry/replay/recovery | v4.0 FAIL definition; v4.2 test verdict rules; v4.7 RI-01/09/11/24; v4.8 VI-05 | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Preserve original failure; any new result requires a new event/test record | PENDING |
| M04-E05 | BLOCKED propagates to downstream modules | v4.0 BLOCKED definition; v4.3 AO-10; v4.7 authority/recovery gates; v4.8 coverage states | COMPATIBLE — DESIGN | PARTIAL | Define downstream state mapping and prohibit BLOCKED→COMPLETE/PASS shortcuts | PENDING |
| M04-E06 | Cross-module input/output reconciliation | v4.1 forward/reverse validators; v4.3 Oracle and conflict handling; v4.7 historical consistency | COMPATIBLE — DESIGN | PARTIAL | Compare exact snapshots, versions, scope and event sequence across modules | PENDING |
| M04-E07 | Independent reconstruction from event/evidence sources | v4.2 RP-08/VI-06; v4.4 section 8/VPI-10; v4.8 I3 | COMPATIBLE — DESIGN | PARTIAL | Define reviewer independence and source/tooling independence | PENDING |

### M05 — Historical integrity and replay journal

| Evidence ID | Item criterion (short) | Candidate repository mapping | Semantic | Temporal | Conflict / resolution | Final |
|---|---|---|---|---|---|---|
| M05-E01 | Preserve committed event log with identity/sequence/integrity | v4.4 append-only custody events; v4.7 HC-01/10 and RI-01/11 | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Corrections are new events; committed history is not overwritten | PENDING |
| M05-E02 | Unique event identity and sequence | v4.1 RI-01 (canonical identity concept); v4.7 HC-01/04 | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Explicitly bind RI to v4.7; v4.1 RI namespace has different meanings | PENDING |
| M05-E03 | Replay journal captures input/range/version/actor/operation/output | v4.7 RI-13 and replay/recovery journal; v4.8 Recovery Proof Package | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Journal must be append-only and reproducible | PENDING |
| M05-E04 | Idempotency tests prevent duplicate side effects | v4.7 RI-14; recovery test matrix | COMPATIBLE — DESIGN | PARTIAL | Actual run evidence and environment are not present | PENDING |
| M05-E05 | Compensation links to original event | v4.7 RI-12 and compensation rules | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Compensation must not overwrite the committed event | PENDING |
| M05-E06 | Migration manifest with source/target versions, mapping, exceptions and checks | v4.3 Migration Record; v4.8 §6.2 MigrationInvariant VI-01–10 | PARTIAL | COMPATIBLE — DESIGN | **EAC-C06:** cite v4.8 MigrationInvariant family; do not confuse with v4.2 ValidatorIndependence VI-01–06 | PENDING |
| M05-E07 | Before/after proof preserves identity/history/authority/verdict | v4.7 HC-03/10; v4.8 VI-01–08; v4.9 QEL | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Require itemized before/after reconciliation and exception disposition | PENDING |
| M05-E08 | Independent reconstruction of event history | v4.2 RP-08; v4.4 independent reconstruction; v4.7 RI-22; v4.8 I3 | COMPATIBLE — DESIGN | PARTIAL | Use a genuinely independent source and preserve reconstruction limitations | PENDING |

### M06 — Scope and qualification boundaries

| Evidence ID | Item criterion (short) | Candidate repository mapping | Semantic | Temporal | Conflict / resolution | Final |
|---|---|---|---|---|---|---|
| M06-E01 | Scope Registry with owner/version/containment | v4.0 ES-04; v4.1 object/relationship scope; v4.9 baseline registry/scope | COMPATIBLE — DESIGN | PARTIAL | Define canonical scope identity and effective interval | PENDING |
| M06-E02 | Scope mapping to Case/Closure/Evidence/dependencies | v4.0 forward/reverse traceability; v4.1 Relationship Registry; v4.9 IRC record schema | PARTIAL | PARTIAL | **EAC-C04:** IRC is a reconciliation case record, not an invariant; use it as a governance record only, not an invariant mapping | PENDING |
| M06-E03 | Suspension record with object/scope/reason/duration | v4.6 CSI-02/03/11/12; v4.7 Closure continuity | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Distinguish scope restriction from whole-system suspension | PENDING |
| M06-E04 | Revalidation scope and exact evidence snapshot | v4.6 RSI-04/CSI-05; v4.7 RI-21; v4.8 version compatibility | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Revalidation must bind the snapshot and applicable normative version | PENDING |
| M06-E05 | Qualification limitations and exclusions | v4.0 ES-04/bounded closure; v4.6 CSI-07; v4.9 baseline scope/QEL | COMPATIBLE — DESIGN | PARTIAL | Qualification claims cannot exceed declared scope or time | PENDING |
| M06-E06 | Tests for in-scope and out-of-scope objects | v4.0 ES-04; v4.2 SAI-03/VI scope; v4.8 coverage dimensions; v4.9 QEL scope | COMPATIBLE — DESIGN | PARTIAL | Require explicit negative/out-of-scope test results | PENDING |
| M06-E07 | Independent scope/dependency review | v4.1 bidirectional validation; v4.2 VI-06/RP-08; v4.8 ID-04/I3 | COMPATIBLE — DESIGN | PARTIAL | Reviewer must independently reconstruct scope and dependencies | PENDING |

### M07 — Emergency override governance

| Evidence ID | Item criterion (short) | Candidate repository mapping | Semantic | Temporal | Conflict / resolution | Final |
|---|---|---|---|---|---|---|
| M07-E01 | Override policy defines permitted cases, limits and prohibited behavior | v4.6 ATI-07; v4.6 authority transition contract; v4.8 containment controls | PARTIAL | PARTIAL | ATI-07 is traceability-focused; complete policy predicates/prohibited cases need explicit source mapping | PENDING |
| M07-E02 | Pre-assigned actor/capability/scope | v4.0 AC-01–05; v4.5 ACI; v4.6 ATI-01–06; v4.7 authority continuity gate | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | No retroactive or self-granted authority | PENDING |
| M07-E03 | Preconditions, trigger, time limit and containment | v4.6 transition preconditions; v4.7 recovery plan/stop conditions; v4.8 containment | PARTIAL | PARTIAL | Add explicit expiry/termination and scope-containment proof | PENDING |
| M07-E04 | Execution record with actor/authority/reason/scope/time/action/result | v4.6 transition authorization record; v4.7 recovery journal; v4.8 proof package | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Exact event-time authority snapshot and immutable result required | PENDING |
| M07-E05 | Immutable audit log and independent inspection | v4.4 append-only custody/event ledger; v4.7 RI-13; v4.8 I3/RAI-09 | COMPATIBLE — DESIGN | PARTIAL | Verify write protection, access independence and audit source | PENDING |
| M07-E06 | Independent post-event review | v4.2 VI-06/RP-08; v4.8 ID-01–08, I2/I3, RAI-07–09 | COMPATIBLE — DESIGN | PARTIAL | Specify minimum independence level and conflict-of-interest handling | PENDING |
| M07-E07 | Expiry/closure of temporary authority | v4.5 ACI-07/08 and TVI-10; v4.6 ATI-08; v4.7 RI-17 | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Prove effective expiry/revocation and downstream propagation | PENDING |

### M08 — Historical linkage across cases and closures

| Evidence ID | Item criterion (short) | Candidate repository mapping | Semantic | Temporal | Conflict / resolution | Final |
|---|---|---|---|---|---|---|
| M08-E01 | Case Registry identity/version/provenance | v4.1 canonical object identity; v4.6 RSI-11; v4.7 historical object/version continuity | COMPATIBLE — DESIGN | PARTIAL | Bind Case identity to immutable version and provenance | PENDING |
| M08-E02 | Link Registry predecessor/successor/relation/source | v4.0 forward/reverse traceability; v4.1 Relationship Registry/RI-11–15 | COMPATIBLE — DESIGN | PARTIAL | Require typed relationship, source and exact version; avoid ID-only links | PENDING |
| M08-E03 | Closure identity and status history | v4.6 CSI-01/02/08/09/12; v4.7 RI-23 | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Preserve old Closure and status history; no overwrite | PENDING |
| M08-E04 | Reopen links prior Case, reason and authority | v4.6 RSI-11/CSI-04; v4.7 RI-23 | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Reopen is a new authorized event; it does not erase prior history | PENDING |
| M08-E05 | Typed Case/Closure supersession record with prior-object reference, authority, scope and history | v4.6 CSI-01–12 (Closure lifecycle); v4.9 §5.3 SR-01–10 (Invariant Supersession only) | PARTIAL | PARTIAL | **EAC-C05:** SR-01–10 are invariant-specific; use a separately approved Closure Supersession Contract and keep Case succession distinct. No applicability bridge is established | PENDING |
| M08-E06 | Full dependency impact propagation | v4.0 RT-02/03; v4.5 DRI-01–10; v4.6 RSI; v4.7 RI-20 | COMPATIBLE — DESIGN | PARTIAL | Include indirect/transitive dependencies and UNKNOWN when graph incomplete | PENDING |
| M08-E07 | Migration preserves predecessor/successor links | v4.3 Migration Record; v4.8 VI-01/02/08 | COMPATIBLE — DESIGN | COMPATIBLE — DESIGN | Bind source/target versions and retain original links/history | PENDING |
| M08-E08 | Independent Case–Decision–Closure–Supersession reconstruction | v4.0 traceability/closure proof; v4.1 bidirectional validation; v4.4 section 8; v4.8 I3 | COMPATIBLE — DESIGN | PARTIAL | Reviewer must rebuild lineage from controlled source records, not summary reports | PENDING |

## 5. Cross-cutting conflict and gap register

| ID | Type | Finding | Repository source basis | Required resolution | Status |
|---|---|---|---|---|---|
| EAC-C01 | Decision semantics | EAC decision flow uses a binary NO branch for identity/authority and maps provenance/integrity NO to UNKNOWN. It does not distinguish positively invalid evidence from unavailable/insufficient evidence. | v4.0 PASS/FAIL/BLOCKED/UNKNOWN; v4.3 Oracle verdict contract; v4.5 missing authority → UNKNOWN/BLOCKED; v4.7 RI-05/24 | Split outcomes into demonstrated FAIL/REJECTED, missing prerequisite BLOCKED, insufficient information UNKNOWN; clarify each branch with examples | OPEN |
| EAC-C02 | Decision-flow completeness | The flow does not explicitly show separate gates for EAC-03 version/effectivity, EAC-05 authenticity, EAC-08 temporal validity, and EAC-09 traceability. | v4.2 SAI; v4.4 EPI/VPI; v4.5 TVI; v4.7 HC | Add an explicit criterion-to-decision-node mapping for all ten EAC criteria | OPEN |
| EAC-C03 | Test coverage | M02-E05 names ACTIVE, SUSPENDED, REVOKED and UNDER_REVIEW, but v4.8 CSA-01–10 does not explicitly provide a complete test for each of those four Closure states. | v4.6 Closure lifecycle; v4.8 CSA-01–10 | Add explicit test cases and actual results for each required state; keep NOT EXECUTED until evidence exists | OPEN |
| EAC-C04 | Object-type mismatch | M06 source references classify IRC as an invariant reference, but v4.9 defines IRC as an Invariant Reconciliation Case record/schema. | v4.9 §5.1 IRC record | Reclassify IRC as a reconciliation/governance record; do not map it as an invariant | OPEN |
| EAC-C05 | Scope mismatch | M08-E05 maps invariant-specific SR-01–10 gates to Case/Closure supersession without an approved applicability bridge; CSI-09 separately requires prior-Closure reference. | v4.6 §7 CSI-01–12; v4.9 §5.3–5.4 SR-01–10 | Keep INVARIANT_SUPERSESSION, CLOSURE_SUPERSESSION and CASE_SUCCESSION typed separately; approve a Closure-specific contract or explicit applicability bridge before use | OPEN |
| EAC-C06 | Namespace collision risk | v4.2 §5.2 VI-01–06 are Validator Independence invariants; v4.8 §6.2 VI-01–10 are Migration Invariants. Bare VI identifiers are ambiguous across versions/families. | v4.2 §5.1–5.3; v4.8 §5.1–5.2 and §6.2 | Require source baseline + version + registry/section family + identifier; preserve distinct predicates and references | OPEN |
| EAC-C07 | Mapping granularity / provenance | EAC v0.1 supplies module-level source-reference lists; the 58-row per-ID crosswalk is analytical candidate mapping, not a source-provided or approved per-ID registry. PR #120 confirms approved CIR/registry ownership and normative approval are not established. | Recovered EAC transcription §4; PR #120 §4.3, §5.1, §6–7, §9–10 | Require typed per-ID mapping records with exact source/version/family/predicate/scope/time/authority and independent review; separate source verification, semantic review and approval | OPEN |
| EAC-C08 | State-domain separation | EAC `ACCEPTED_WITH_LIMITATION` is an Evidence acceptance state; v4.6 uses `QUALIFIED` in Closure lifecycle. They are not interchangeable. | v4.0 bounded closure verdicts; v4.6 CSI/lifecycle; v4.9 baseline lifecycle | Define typed state domains and prohibit automatic mapping from Evidence acceptance to Closure qualification | OPEN |
| EAC-C09 | Temporal criterion separation | EAC-03 version/effectivity and EAC-08 temporal validity may overlap but must remain distinct; v4.5 TVI distinguishes valid, transaction, observation and decision times. | v4.1 VR; v4.5 TVI-01–12; v4.7 HC-07 | Add explicit predicates/fields and avoid collapsing the criteria | OPEN |
| EAC-C10 | Independence threshold | EAC-10 requires independent reproducibility but does not specify a minimum independence level or risk-based rule. | v4.2 L0–L3; v4.8 I0–I3 and independence dimensions | Define minimum level by risk/scope, source/tool independence, reviewer authority and conflict-of-interest rules; seek approval | OPEN |

## 6. Identifier and namespace controls

The repository's own master lineage register identifies source-verified namespace collisions. The EAC matrix must therefore bind every reference by **version + family + object type + exact ID**.

| Collision | Exact source meaning | EAC handling |
|---|---|---|
| v4.1 RI-01–16 vs v4.7 RI-01–24 | Referential Integrity vs Global Recovery Invariants | All EAC references to RI must include version; never compare by string alone |
| v4.2 CCI-01–05 vs v4.4 CCI-01–10 | Concurrent Consistency vs Custody Continuity | M03-E03 must explicitly identify v4.4 CCI |
| v4.2 VI-01–06 vs v4.8 VI-01–10 | Validator Independence vs Migration Invariants | Use source baseline + version + family + ID; M05-E06 references v4.8 MigrationInvariant only |
| v4.2 CC-01–07 vs v4.4 CC-01–05 | Concurrent Consistency tests vs Custody tests | Do not use unqualified CC identifiers |
| v4.6 CE-01–14 event categories vs CE-01–05 test slots | Event object vs test object | Not directly used by the EAC module mapping; retain typed namespaces |
| v4.0 AC-01–05 vs v4.1 AC-01–08 | Authority Continuity vs proposed Acceptance Criteria | Do not use unqualified AC identifiers |

No collision is resolved, renamed, merged, re-keyed, or superseded by this matrix.

## 7. Consolidated validation disposition

| Dimension | Current result |
|---|---|
| EAC v0.1 content recovery | RECOVERED FROM OWNER-SUPPLIED CONVERSATION CONTENT |
| 58 IDs and per-ID criteria | RECOVERED |
| Repository source presence v4.0–v4.9 | VERIFIED ON OPEN DRAFT PR HEADS |
| Semantic compatibility | DESIGN-LEVEL REVIEW COMPLETED; CANDIDATES/OPEN GAPS RECORDED |
| Normative authority of v4.0–v4.9 | NOT ESTABLISHED |
| Per-ID canonical mapping approval | NOT ESTABLISHED |
| Authority verification for Evidence items | UNKNOWN |
| Temporal validity of actual Evidence items | UNKNOWN |
| Independent verification execution | NOT PERFORMED / NOT VERIFIED |
| Supersession approval | NOT APPROVED |
| EAC approval | NOT GRANTED |
| Evidence IDs ACCEPTED | 0 CONFIRMED |
| NCR-M01–M08 | OPEN |
| HPR-02 | FAIL / BLOCKED — UNCHANGED |
| Implementation authorization | NOT GRANTED |

## 8. Next controlled steps

1. Review EAC-C01–C10 and decide whether to amend the design; do not silently rewrite the recovered transcription.
2. Resolve the object-type/scope mismatches EAC-C04 and EAC-C05 before using IRC/SR as normative mappings.
3. Add explicit test coverage for all M02-E05 Closure states.
4. Build a typed canonical crosswalk with exact version, family, ID, subject, predicate, scope, time, authority, consequence, and relation type.
5. Obtain the required owner/authority decisions before treating any mapping or criterion as normative.
6. Only after design conflicts are resolved, proceed to evidence submission and independent verification.

No Evidence Acceptance Decision is made by this matrix. No Evidence ID is ACCEPTED, no NCR is closed, no baseline is frozen, no supersession is approved, and HPR-02 status is unchanged.


## 9. C01/C02 resolution proposal link — 2026-12-25

A separate, non-normative proposal is maintained at:

`docs/qualification/PWR07_EAC_C01_C02_CONFLICT_RESOLUTION_PROPOSAL.md`

It proposes:
- separating EAC evidence lifecycle states from the four-valued assessment verdict (`PASS`, `FAIL`, `BLOCKED`, `UNKNOWN`);
- defining verdict meanings, examples, aggregation precedence and lifecycle mapping;
- adding an explicit decision gate and one recorded result for each EAC-01 through EAC-10.

C01 and C02 remain OPEN pending authorized review and approval. The original recovered EAC transcription and this matrix's original findings are not silently rewritten.


## 10. EAC-C03 Closure Survival coverage resolution proposal — 2026-12-25

A separate design-only proposal is maintained at:

`docs/qualification/PWR07_EAC_C03_CONFLICT_RESOLUTION_PROPOSAL.md`

Direct source inspection of HPR-02 v4.6 (PR #121) and v4.8 (PR #123) refines the C03 finding:

- v4.6 §7 and CSI-01–12 define the Closure lifecycle and controls relevant to ACTIVE, UNDER_REVIEW, SUSPENDED, REVOKED and revalidation/reconfirmation.
- v4.8 §7.1 CSA-01–10 is a scenario catalogue, not a four-state coverage matrix. CSA-01 explicitly starts with ACTIVE; CSA-09 includes REOPENED or UNDER_REVIEW as an outcome. The catalogue does not provide one explicit test for each of the four M02-E05 states.
- v4.8 §7.2 defines a multi-dimensional Closure Survival Contract; §7.3 prohibits ACTIVE after recovery unless Closure Reconfirmation is proven.
- v4.8 §9 defines an execution protocol, while §10 expressly characterizes the catalogue as a design inventory and states that test execution is not claimed.

**Classification:** C03 is a test-coverage / execution-evidence gap. It is not proof of an implementation defect or semantic contradiction. The four-state proposal adds supplemental test definitions without renumbering or modifying CSA-01–CSA-10 or CSI-01–12.

Proposed tests: T01 ACTIVE, T02 SUSPENDED, T03 REVOKED, T04 UNDER_REVIEW. Each requires state-specific expected results, before/after state and event evidence, event-time authority, reliance/evidence revalidation, and independent verification. A test not executed remains NOT EXECUTED; it cannot be marked PASS.

- EAC-C03: RESOLUTION PROPOSED / OPEN — not approved or closed.
- M02-E05: PENDING; no test execution or independent verification is evidenced by this proposal.
- No Evidence ID accepted; NCR-M01–M08 remain OPEN.
- HPR-02 remains FAIL / BLOCKED; implementation authorization NOT GRANTED.


## 11. EAC-C04 IRC object-type resolution proposal — 2026-12-25

A separate design-only proposal is maintained at:

`docs/qualification/PWR07_EAC_C04_CONFLICT_RESOLUTION_PROPOSAL.md`

Direct source inspection of HPR-02 v4.9 §2.1, §5.1 and §7.2 (PR #124 head `2a41ef2d3ef6c4da55461046112a0e43721b87ea`) confirms that IRC is named **Invariant Reconciliation Case** and has a case-record schema keyed by `reconciliation_case_id`, with two invariant ID/version references and comparison, impact, review, approval and resolution fields. The source introduces IRC as a record, separately from its N3 Invariant layer.

**Classification:** EAC-C04 is an object-type / registry-placement / mapping-boundary issue. IRC is a reconciliation case record referencing invariants; it is not itself an invariant. An IRC record does not create or supersede an invariant, constitute an NCR entry automatically, or satisfy the general Case/Closure/Evidence/dependency Scope Registry requirement by itself.

M06-E02 candidate mapping should therefore read: v4.9 §5.1 IRC — reconciliation case record only; scope-mapping coverage not established. Semantic classification remains PARTIAL; Final remains PENDING.

- EAC-C04: RESOLUTION PROPOSED / OPEN — not approved or closed.
- M06-E02: PARTIAL / PENDING.
- HPR-02 v4.9 source and recovered EAC transcription remain unchanged.
- No Evidence ID accepted; NCR-M01–M08 remain OPEN.
- HPR-02 remains FAIL / BLOCKED; implementation authorization NOT GRANTED.


## 12. EAC-C05 Case/Closure Supersession scope resolution proposal — 2026-12-25

A separate design-only proposal is maintained at:

`docs/qualification/PWR07_EAC_C05_CONFLICT_RESOLUTION_PROPOSAL.md`

Direct source inspection:
- HPR-02 v4.6, PR #121 head `603881bfc77bb2498872533c295054e39f9256f0`, §7 and CSI-01–12: CSI-09 requires a superseding Closure to reference the previous Closure; related CSI rules preserve identity/history, require authority for reopening, new evidence for revalidation, complete proof for reconfirmation, explicit limitations and current reliance eligibility.
- HPR-02 v4.9, PR #124 head `2a41ef2d3ef6c4da55461046112a0e43721b87ea`, §5.3–5.4: SR-01–SR-10 are explicitly an **Invariant Supersession Audit**, with old/new invariant identity/version as the first two gates.

**Classification:** EAC-C05 is a scope mismatch in the M08-E05 candidate mapping. CSI-09 is Closure-specific but does not itself enumerate a complete supersession audit; SR-01–SR-10 are invariant-specific. Neither source establishes automatic SR applicability to Case/Closure objects.

The proposal separates `INVARIANT_SUPERSESSION`, `CLOSURE_SUPERSESSION` and `CASE_SUCCESSION`; it offers CSC-01–CSC-10 as a candidate Closure contract for competent review, not as approved invariants. Case reopening/succession is not treated as Closure supersession.

- EAC-C05: RESOLUTION PROPOSED / OPEN — not approved or closed.
- M08-E05: PARTIAL / PENDING.
- v4.6, v4.9 and recovered EAC transcription remain unchanged.
- No Evidence ID accepted; NCR-M01–M08 remain OPEN.
- HPR-02 remains FAIL / BLOCKED; implementation authorization NOT GRANTED.


## 13. EAC-C06 versioned identifier namespace resolution proposal — 2026-12-25

A separate design-only proposal is maintained at:

`docs/qualification/PWR07_EAC_C06_NAMESPACE_COLLISION_RESOLUTION_PROPOSAL.md`

Direct source inspection:
- HPR-02 v4.2, PR #116 head `517575d155b1bad730f1c6df329b4991e5d93834`, §5.1–5.3: VI-01–VI-06 are **Validator Independence invariants**.
- HPR-02 v4.8, PR #123 head `dfa1d4eb2db1f41fec079f599c1cef806314f2e9`, §6.2: VI-01–VI-10 are **Migration Invariants**. v4.8 separately uses ID-01–ID-08 for Recovery Independence dimensions.

**Classification:** EAC-C06 is a cross-version identifier namespace collision risk. It does not show that either source's local identifiers are invalid; a bare `VI-01` is ambiguous because the same short identifier names different predicates in different version/family contexts.

The proposal uses a typed key `(source_baseline, source_version, registry_or_section_family, identifier)`, gives distinct aliases for v4.2 ValidatorIndependence and v4.8 MigrationInvariant, and proposes checks against bare/unresolved references. It does not rename source IDs.

- EAC-C06: RESOLUTION PROPOSED / OPEN — not approved or closed.
- M05-E06: PENDING; its migration mapping now explicitly identifies v4.8 MigrationInvariant VI-01–VI-10.
- v4.2/v4.8 source artifacts and recovered EAC transcription remain unchanged.
- No Evidence ID accepted; NCR-M01–M08 remain OPEN.
- HPR-02 remains FAIL / BLOCKED; implementation authorization NOT GRANTED.


## 14. EAC-C07 per-Evidence-ID mapping granularity proposal — 2026-12-25

A separate design-only proposal is maintained at:

`docs/qualification/PWR07_EAC_C07_PER_ID_MAPPING_GRANULARITY_PROPOSAL.md`

Direct source verification:
- Recovered EAC v0.1 transcription, SHA `5850243d0cf626624a083143d4e7a291df50b6ca`: all 58 Evidence IDs and individual criteria are present, but source references are stated at module level (M01–M08), not as 58 individually approved invariant mappings.
- HPR-02 master lineage register, PR #120 head `5806fe026f7447a93fe50e164a4a41a6b979dab2`, file SHA `df047b4865b98e1bb2b126f37e70ec6c2870a34b`: §4.3 reports no formal approval/implementation authorization established for v4.0–v4.4; §5.1 says approved HPR-02 CIR not established; §6–7 require authoritative registry and source/approval references; §9–10 record bounded lineage and unresolved namespace/approval matters.

**Classification:** EAC-C07 is a mapping-granularity and provenance gap, not proof that every candidate per-ID mapping is semantically wrong. Module-level source references are discovery hints and must not be inherited mechanically by every Evidence ID.

The proposal defines a typed per-ID mapping record, distinct statuses (CANDIDATE, SOURCE_VERIFIED, SEMANTICALLY_REVIEWED, APPROVED, REJECTED, UNKNOWN, BLOCKED, SUPERSEDED), a review protocol and approval boundary. A source citation or semantic fit does not establish normative approval.

- EAC-C07: RESOLUTION PROPOSED / OPEN.
- All 58 per-ID mappings remain CANDIDATE / PENDING APPROVAL unless narrower evidence is separately recorded.
- EAC transcription and PR #120 source artifact remain unchanged.
- No Evidence ID accepted; NCR-M01–M08 remain OPEN.
- No CIR approval, baseline freeze, supersession, HPR-02 status change or implementation authorization is granted.
