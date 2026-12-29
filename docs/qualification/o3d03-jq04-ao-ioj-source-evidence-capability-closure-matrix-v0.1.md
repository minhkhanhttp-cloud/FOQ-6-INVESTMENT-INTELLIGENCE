# O3D-03 JQ-04 — AO/IOJ Source-Evidence Capability and Closure Matrix v0.1

**Record date:** 2026-12-29 (Asia/Ho_Chi_Minh)  
**Record type:** Documentation-only source-evidence capability and gap matrix; non-normative.  
**Parent review:** PR #163 — Consolidated JQ-04 Open-Question Register and Owner-Decision Readiness Review.  
**Architecture authority:** O3D-03 Owner Decision Record — Option B, typed Action Observation plus independently collected operation journal.  
**Related accepted directions:** JQ-01 Option C, JQ-02 Option C, JQ-03 Option C, and JQ-04 Option C, each within its recorded scope and limits.  
**Purpose:** Distinguish what an AO record, an independently collected IOJ record, and their combined evidence could support from what the currently inspected repository artifacts actually demonstrate. Map the source-closure evidence questions from PR #156 to source-specific claims without inferring undocumented source capabilities.

## 1. Executive disposition

O3D-03 Option B defines two distinct evidence sources:

- **Action Observation (AO):** a typed, versioned record emitted by the application/instrumentation observation path.
- **Independent Operation Journal (IOJ):** a second source, independently collected from the AO emitter, or a trusted execution trace that satisfies the same independence requirement.

The architecture is Owner-accepted. It is not evidence that a concrete AO emitter or IOJ collector has been implemented, that either source is complete, or that a negative-evidence claim has been qualified.

The Owner Decision Record explicitly says the IOJ is **not automatically authoritative truth**. Its provenance, trust boundary, coverage, integrity, retention, and failure modes must be established. A second file, stream, process, or storage destination that merely duplicates AO output does not establish independence.

**Current evidence finding:** In the reviewed O3D-03 and JQ-01/JQ-02/JQ-03/JQ-04 repository artifacts and the inspected O3D-03 specification branch, I found architecture/design documents, proposed evidence requirements, and candidate qualification matrices. I did not find a concrete AO emitter build/version, a concrete IOJ collector build/version, source-specific runtime attestations, raw operational AO/IOJ records, health/continuity logs, source-closure artifacts, or completed qualification evidence. The O3D-03 specification branch tree inspected for this review did not contain an AO/IOJ runtime collector implementation or related AO/IOJ test suite.

That is a bounded repository-inspection observation, not proof that no external implementation or operational records exist elsewhere. No external source system or host environment was inspected.

**Disposition:** All source-specific operational capability and closure claims remain **NOT DEMONSTRATED / BLOCKED** for a project-level completeness or negative-evidence claim. The matrix below identifies what must be produced before those claims can be evaluated.

## 2. Evidence-status vocabulary

The labels below distinguish accepted architecture from proposed requirements and actual evidence:

| Label | Meaning |
|---|---|
| **ARCH-ACCEPTED** | An Owner-selected architectural direction exists. It does not prove a source capability. |
| **DOC-REQUIREMENT** | A repository design/decision document states an expected claim or minimum evidence. Where the source record calls it proposed or non-normative, it remains so. |
| **NO-SOURCE-EVIDENCE** | No concrete source-specific operational artifact was located in the reviewed repository scope. |
| **NOT-QUALIFIED** | No completed qualification evidence was located for the claim. |
| **BLOCKED** | The claim cannot support a bounded negative-evidence/completeness conclusion while the relevant evidence gap remains unresolved. |

A statement in an Owner Decision Record that a source *must* provide an attestation is an architecture/governance requirement. It is not the attestation itself.

## 3. Source roles and their evidentiary limits

### 3.1 Action Observation

The accepted O3D-03 architecture describes AO as a typed, versioned record emitted by the application/instrumentation path that claims a protected operation occurred.

If a concrete AO record is available and its source identity, emitter/version, provenance, integrity, run binding, and semantics are independently supportable, it may support the bounded statement:

> The identified AO observation path emitted this particular operation assertion under the recorded source/run context.

It does not, by itself, establish:
- that every protected operation was emitted by the AO path;
- that an operation lacking an AO record did not occur;
- that the underlying effect necessarily occurred merely because an application emitted an assertion;
- that IOJ independently observed the same operation;
- that IOJ coverage, health, or continuity was complete;
- that the entire operation universe or all platform execution paths were covered;
- that the observation interval was closed; or
- that a later evidence set or assessment may replace the original finalized snapshot.

AO is a positive observation/assertion source within its demonstrated path. Its silence is not an absence proof.

### 3.2 Independent Operation Journal

The accepted O3D-03 architecture requires IOJ to be independently collected from the AO emitter. The IOJ may be a separate operation journal or a trusted execution trace, but no concrete technology, API, provider, trust root, collector, or adapter has been selected.

If a concrete IOJ record is available and its source/collector identity, independence, provenance, integrity, scope, and run binding are supportable, it may provide independent positive evidence that the operation represented by that record was observed by that journal/trace path.

It does not, by itself, establish:
- that the journal is authoritative truth;
- that every in-scope operation or execution surface is observable;
- that absence of an IOJ record proves absence of an operation;
- that the IOJ has no shared emitter, callback, privilege, service, storage, or other failure dependency with AO;
- that AO coverage or health is complete;
- that the IOJ's source-local position is a global time boundary; or
- that a separate storage destination or copied AO stream makes the journal independent.

Independence and coverage are separate claims. The architecture explicitly rejects treating mere duplication of AO output as an independent journal.

### 3.3 Combined AO/IOJ evidence

The two sources may be reconciled only after each record is bound to the same declared frozen comparison boundary while retaining separate source identity, source epoch, provenance, and source-local ordering/position.

A supported positive observation in one source with no counterpart in the other may expose an omission, mismatch, blind spot, or unresolved correlation. It does not automatically prove which source is wrong or complete. The existing positive-evidence FAIL rule applies only when prohibited, unauthorized, unbound, or out-of-scope activity is affirmatively established. Otherwise, unresolved mismatches remain BLOCKED.

A bounded negative conclusion requires independently supported discovery, coverage, health, continuity, integrity, provenance, reconciliation, interval, and closure evidence for the claimed scope. Empty or silent output from both sources is not sufficient.

## 4. AO/IOJ source-evidence capability and closure matrix

The table distinguishes the source-specific claim, required evidence, and current repository status. “Potentially supports” describes a bounded claim only if the named evidence is produced and qualified; it is not a claim that the repository currently has that evidence.

| Evidence dimension | AO — source-specific claim | IOJ — source-specific claim | Evidence required from each source | Current status |
|---|---|---|---|---|
| Source role / origin | Typed record emitted by the application/instrumentation observation path | Record independently collected by an operation journal or qualifying trusted trace | Architecture/data-flow description; emitter/collector identity and version; exact collection path | ARCH-ACCEPTED; concrete source implementations not located |
| Independence / failure domain | AO is the reference emitter path; its own records do not independently validate themselves | Must be independent of AO emitter/event-generation path | Shared/separate dependency map; callback, process, privilege, service, storage, and failure-domain analysis; adversarial suppression/failure evidence | DOC-REQUIREMENT; no source-specific independence map or qualification located |
| Source identity and version | Identifies AO source/emitter and its version | Identifies IOJ source/collector/trace and its version | Stable source identity, component/version provenance, identity lifecycle and substitution controls | DOC-REQUIREMENT; no concrete identity/version attestations located |
| Source epoch / restart identity | Own source session/epoch and restart lineage | Own independent source session/epoch and restart lineage | Explicit epoch/session/restart identity; source-specific reset and recovery semantics | DOC-REQUIREMENT; no actual epoch records or continuity proof located |
| Record identity / multiplicity | AO source-local record identifier; repeated emission/delivery distinguished from distinct operations | IOJ source-local record identifier; replay/delivery distinguished from distinct journaled operations | Stable local record IDs, duplicate/replay semantics, raw-record preservation, identity integrity | DOC-REQUIREMENT; no concrete record schema or observed records located |
| Run / frozen-boundary binding | AO record tied to exact plan snapshot, catalogue/profile versions, platform/build, application/runtime, tier/capability, run/test/fixture as applicable, and declared interval | IOJ record tied to the same shared boundary while preserving its own source provenance | Exact boundary key; source-specific run/plan binding; mismatch and cross-run substitution detection | DOC-REQUIREMENT; no executed run-bound AO/IOJ artifacts located |
| Operation universe / coverage | Attests only to operation classes and execution surfaces that the AO path can positively observe | Attests only to operation classes and execution surfaces that the independent journal/trace can positively observe | Governed catalogue and platform profile versions; operation-class × execution-surface matrix; explicit exclusions/blind spots; plan applicability | JQ-01 ARCH-ACCEPTED; actual source coverage not demonstrated |
| Coverage interval / start-stop | Must establish AO path was active before first in-scope operation and valid through the relevant end/closure boundary | Must independently establish IOJ collector/trace was active across the same claimed boundary and interval | Source-specific start/end semantics; attributable activity/health evidence; early/late start and stop detection | DOC-REQUIREMENT; no actual interval attestations located |
| Health / continuity | AO emitter/collection path must account for inactivity, disabled periods, process failure, gaps, and signal loss | IOJ collector/trace must account for its own health and continuity independently | Attributable health/heartbeat or equivalent signals; coverage over the entire claimed interval; missing signal = unknown; independent failure analysis | DOC-REQUIREMENT; no health logs or qualification results located |
| Loss / overflow / truncation | Evidence of AO record drops, write failures, queue saturation, overflow, backpressure, truncation, or loss | Evidence of IOJ record drops, write failures, queue saturation, overflow, backpressure, truncation, or loss | Source-specific counters/events or other qualified evidence; failure injection; loss bounds; no unsupported “zero loss” assertion | DOC-REQUIREMENT; no loss/overflow telemetry or tests located |
| Pause / restart / crash / recovery | AO path must identify pause, suspend, crash, restart, source epoch change, and recovery gaps | IOJ path must identify its own pause, suspend, crash, restart, source epoch change, and recovery gaps | Lifecycle/failure records; epoch transition; continuity evidence before and after recovery; unresolved gap handling | DOC-REQUIREMENT; no failure-mode evidence located |
| Buffered / queued / delayed / in-flight records | Must state what is known about AO buffers, queues, delayed emissions, and pending writes | Must state what is known about IOJ buffers, queues, delayed journal entries, and in-transit records | Source-specific disposition evidence; distinguish empty from unknown pending state; identify records not yet emitted/received | DOC-REQUIREMENT; no drain/flush/acknowledgement or pending-state semantics selected |
| Source-local final covered position / extent | Must define and evidence AO's own final covered position/extent | Must define and evidence IOJ's own independent final covered position/extent | Qualified source-local semantics; integrity of position; relation to source epoch and known pending records | OPEN; no qualified source-specific final-position semantics located |
| Source-closure assertion | AO closure artifact can support only AO's bounded source-local closure claim | IOJ closure artifact can support only IOJ's bounded source-local closure claim | Attributable issuer; exact source/epoch/plan/interval binding; provenance, integrity, health, continuity, final position, pending-record disposition | DOC-REQUIREMENT; no actual AO or IOJ closure artifact located |
| Time / ordering | AO may support source-local ordering only within its own qualified semantics and epoch | IOJ may support its own source-local ordering only within its own qualified semantics and epoch | Local sequence/order evidence if available; timestamp meaning and uncertainty; restart/rollback; no assumed clock synchronization | OPEN; no clock, watermark, shared sequence, or total-order model selected |
| Occurrence vs observation | AO emission/observation time is not automatically operation-occurrence time | IOJ observation/capture time is not automatically operation-occurrence time | Explicit event vocabulary, temporal provenance, claim-specific interval basis, source-specific uncertainty | OPEN under JQ-04; no authoritative interval-membership temporal fact selected |
| Integrity / authenticity / replay | Must support origin/integrity of AO assertion and detect or bound alteration, injection, deletion, truncation, and replay | Must independently support origin/integrity of IOJ record and detect or bound alteration, injection, deletion, truncation, and replay | Trust/privilege boundary; custody/provenance; integrity verification scope; replay/deletion/tamper failure analysis | DOC-REQUIREMENT; no digest, signature, trust root, or integrity implementation selected |
| Independent coverage challenge | AO capture claims must be challenged on alternate, indirect, delegated, and omitted operation paths | IOJ coverage claims must be challenged independently of IOJ implementation path | Predeclared probes tied to catalogue/profile; reviewer independent of collector implementation; adversarial paths and known blind spots | DOC-REQUIREMENT; no executed challenge evidence located |
| Evidence tier | Must distinguish synthetic AO from host-observed or production-observed evidence | Must distinguish synthetic IOJ records from host-observed or production-observed journal/trace evidence | Explicit tier labels and provenance; T0 synthetic evidence cannot establish host/production coverage | DOC-REQUIREMENT; no host/production qualification artifact located |
| Snapshot inventory / late evidence | AO records and AO closure evidence included or explicitly referenced as actually present at original finalization; later items remain separately versioned | IOJ records and IOJ closure evidence treated the same way, preserving independent provenance and later arrival | Immutable original evidence-set inventory; later-evidence identity and linkage; separately versioned reassessment | JQ-04 Option C ARCH-ACCEPTED; detailed inventory and reassessment semantics OPEN |
| Retention / retrievability | AO evidence must remain retrievable to the extent required by a separately approved claim | IOJ evidence must remain retrievable to the extent required by a separately approved claim | Declared failure model, retention/availability evidence, recovery tests, exact scope and limitations | OPEN; durability/retention tier and mechanism not selected |
| Independent review / qualification | AO observation and coverage claim independently challenged | IOJ independence, observation, and coverage claim independently challenged | Reviewer outside implementation path; adversarial results, limits, findings, and qualification decision | NOT QUALIFIED; no completed AO/IOJ qualification evidence located |

## 5. What the two sources can and cannot jointly establish

### 5.1 Potentially supportable, if independently evidenced and qualified

- A particular AO assertion was emitted by the identified AO source under a bounded run/plan context.
- A particular operation record was independently captured by the identified IOJ source under its own bounded run/plan context.
- A positive discrepancy exists between source records, if the records' identities, integrity, boundaries, and operation semantics are supportable.
- Source-local order within AO or within IOJ, if each source's epoch and ordering semantics are qualified.
- A bounded source-coverage or interval claim, but only within the exact operation classes, execution surfaces, platform/profile, tier/capability, run, and interval independently demonstrated for each source.

### 5.2 Not established by source silence or by one source attesting for the other

- No AO record does not prove no operation occurred.
- No IOJ record does not prove no operation occurred.
- Both sources empty does not prove complete coverage or absence.
- AO health does not repair IOJ health/continuity, and IOJ health does not repair AO health/continuity.
- AO coverage attestation cannot establish IOJ coverage; IOJ coverage attestation cannot establish AO coverage.
- Matching timestamps do not prove common occurrence time, causal order, or source completeness.
- A source-local final position does not establish the global interval boundary.
- A source-closure assertion does not by itself prove no pending, buffered, delayed, or in-transit record remains.
- A finalized immutable snapshot does not prove that the sources covered the entire interval.
- A digest, signature, receipt, or separate storage location does not prove source truth, coverage, or independence by itself.

## 6. Minimum source-specific evidence package needed before any closure decision

This is a documentation/evidence request outline, not an implementation specification or authorization.

For **each source separately**, a future candidate package would need to identify:

1. **Candidate identity:** source type, implementation/build/version, emitter or collector identity, relevant privilege/trust boundary, and supported platform/runtime.
2. **Independence and dependency map:** for IOJ, explicit components shared with AO and evidence that AO's emitter/event-generation failure cannot silently suppress IOJ; identify common process, callback, library, service, privilege, queue, transport, and storage dependencies.
3. **Frozen scope:** exact catalogue/profile versions, operation classes, execution surfaces, exclusions, tier/capability, run/test/fixture, and interval.
4. **Source identity and epoch:** source-local identity, version, record IDs, epoch/session/restart identity, and provenance/attribution.
5. **Coverage claim:** what the candidate can observe, what it cannot observe, and evidence for every claimed operation class/surface.
6. **Health and continuity:** attributable evidence from before the first in-scope operation through the last in-scope operation and declared closure; missing signals, restarts, pauses, crashes, and unobserved segments must be explicit.
7. **Loss and pending-state accounting:** dropped/truncated/overflowed/backpressured records, storage/write failures, buffers/queues, delayed delivery, and in-flight disposition; distinguish known empty from unknown.
8. **Ordering and final extent:** source-local ordering model, epoch transitions, uncertainty, final covered position/extent, and limitations; no cross-source total order without an explicitly qualified basis.
9. **Closure provenance and integrity:** issuer/source attribution, exact plan/interval/epoch binding, integrity scope, tamper/replay/deletion controls, and retrievability.
10. **Independent challenge:** predeclared representative and adversarial probes, independent review, results, blind spots, and unresolved limitations.
11. **Evidence tier:** synthetic, host-observed, or production-observed, with no promotion beyond the evidence actually obtained.
12. **Snapshot/reassessment linkage:** what artifacts existed at original finalization, how later closure evidence is separately inventoried, and how reassessment links to the original without mutation.

A candidate source's own self-report is not automatically independent proof of its completeness. The package must expose the source's limits and the failure modes that could make it silent or incomplete.

## 7. Conservative disposition while evidence is missing

| Observed condition | Safe disposition under the current documented posture |
|---|---|
| No source candidate identity/version or no attributable source provenance | BLOCKED |
| IOJ is only a copy/forward of AO output, or a shared failure domain can silently suppress both | IOJ independence not established; BLOCKED |
| AO and IOJ source identities/epochs are missing or misbound | BLOCKED |
| One source has no coverage attestation for the claimed boundary/interval | BLOCKED for any claim requiring that source |
| Source is silent but health/continuity is unknown | BLOCKED; zero records observed only |
| Loss, overflow, truncation, gap, restart, or recovery state is unknown | BLOCKED for the affected interval claim |
| Pending/buffered/queued/in-transit state is unknown | BLOCKED for any claim requiring closure across that state |
| Final covered position is asserted without qualified source-specific semantics/evidence | BLOCKED |
| AO and IOJ positions differ | Not automatically a contradiction; preserve each local position and use only approved reconciliation semantics |
| Timestamp conflicts with source-local order or occurrence/observation relationship is unknown | Preserve conflict; BLOCKED for the affected temporal claim |
| Closure artifact is absent, stale, unbound, unverifiable, or late with unresolved interval relationship | Preserve evidence separately; BLOCKED pending classification |
| Only T0 synthetic evidence exists | Eligible only for declared synthetic/model/validator claims; no host or production coverage claim |
| Positive evidence establishes prohibited, unauthorized, unbound, or out-of-scope activity | FAIL under the existing positive-evidence rule |
| No records are observed in both sources | Does not establish absence; BLOCKED until every required upstream and source-closure claim is qualified |

No new FAIL condition is created solely by silence, uncertainty, missing evidence, or source disagreement.

## 8. Evidence gaps confirmed in the reviewed repository scope

The following is a bounded record of what was and was not located during this review:

| Evidence artifact | Repository finding in the inspected PR #147–#163 / O3D-03 scope |
|---|---|
| O3D-03 architecture decision | Present: Owner Decision Record accepts typed AO plus independently collected IOJ |
| AO emitter implementation/build/version | Not located |
| IOJ collector or trusted-trace candidate implementation/build/version | Not located |
| AO/IOJ data-flow and shared-failure-domain map | Required by O3D-03 specification; not located as a completed candidate-specific map |
| AO and IOJ raw operational records | Not located |
| Per-source identity/epoch/sequence attestations | Requirements documented; actual source attestations not located |
| Per-source health/heartbeat/continuity logs | Requirements documented; actual logs/attestations not located |
| Loss/overflow/backpressure/truncation/restart evidence | Requirements documented; actual source evidence not located |
| Per-source pending/in-flight disposition | Open design question; no qualified evidence or source-specific semantics located |
| Per-source final covered position/closure assertion | Required by PR #156 analysis; actual source closure artifacts not located |
| Catalogue/profile × execution-surface coverage attestations | JQ-01 requires them; no AO/IOJ candidate-specific attestations located |
| Independent coverage challenge/adversarial results | Required as future qualification evidence; no completed AO/IOJ result set located |
| Host/production source qualification | Not located; synthetic T0 evidence, if any, cannot substitute |
| Approved normative source-closure contract or qualification threshold | Not located; the inspected records explicitly leave these open |

This table is not a claim that no evidence exists outside the inspected repository branches, connected environments, or external source systems. It records only the evidence inspected for this documentation review.

## 9. Sequencing and decision boundary

The matrix suggests the following evidence-first order, without authorizing implementation:

1. Identify concrete AO and IOJ candidate sources, builds, platforms, and trust/privilege boundaries.
2. Produce the separate source and shared-dependency maps; resolve whether the proposed IOJ candidate is meaningfully independent.
3. Produce each source's operation-class × execution-surface coverage claim against the exact JQ-01 catalogue/profile and frozen-plan scope.
4. Establish what each source can evidence about health, continuity, loss, overflow, restart, pending/in-flight disposition, and source-local final covered position.
5. Only then assess whether any proposed source-closure assertion is supportable for a bounded interval.
6. Keep temporal membership, late-evidence materiality, immutable snapshot identity, and reassessment authority as separate JQ-04 questions; do not use a source-local closure signal to settle them by assumption.
7. Obtain independent review and only later define qualification scope/criteria under separate authorization.

The current repository documents do not justify asking the Owner to choose a technical closure mechanism before the underlying candidate sources and their actual capabilities/failure modes are evidenced.

## 10. Non-authorization and preserved governance

This matrix does not:
- change the accepted O3D-03 Option B architecture or accepted JQ-01/JQ-02/JQ-03/JQ-04 design directions;
- select a concrete AO emitter, IOJ collector, trusted trace, provider, OS API, platform, source technology, trust root, privilege model, or adapter;
- define normative source semantics, coverage attestations, interval membership, final covered position, health protocol, closure protocol, terminality, watermark, clock, sequence, timeout, grace period, drain/flush/acknowledgement mechanism, or pending-record rule;
- adopt PR #156 candidate invariants as normative requirements;
- select a digest, signature, canonicalization, manifest, storage, durability, retention, schema, algorithm, diagnostic code, or qualification threshold;
- create a formal crosswalk to ODR-02/04/07 or CLS-05/06/07;
- amend JQ-01, JQ-02, JQ-03, JQ-04, ODR, CLS, O3D-03, or PR #64;
- authorize collector, instrumentation, adapter, runtime, validator, workflow, installer, or test implementation;
- authorize test execution, T0/T1/T2/T3/T4 execution, qualification, filesystem, fixture, cleanup, migration, preservation, or user-data operations;
- change Runs #2–#5;
- authorize merge of PR #147–#164;
- close JQ-04 or ODR-03, establish HPR-02 PASS, approve Phase A, authorize Phase B, or release.

No tests or qualification were run. This is a documentation-only, non-normative evidence matrix.

## 11. Provenance

Prepared by inspecting the exact repository artifacts below on 2026-12-29 (Asia/Ho_Chi_Minh):

- O3D-03 Owner Decision Record — branch `docs/o3d03-independent-journal-qualification-spec-v0.1`, blob `7694d0e5dc262ace80384b16682a5c14f913e42f`.
- O3D-03 Independent Operation Journal Qualification Specification v0.1 — PR #147 branch, blob `864edad0aa219b73736359715025bdae66292a5f`.
- JQ-01 Owner Decision Record — PR #148 branch, blob `922198be15823676b83993d3153d59af669fb970`.
- JQ-02 Owner Decision Record — PR #149 branch, blob `bdf2b7671ea8d4d3766310fe3b80fa0dc1281542`.
- JQ-02 Negative Evidence/Coverage Completeness package — PR #149 branch, blob `7313185f577ccd26b7bd630d3e015d896906f50b`.
- JQ-03 Layered Independent Correlation package — PR #150 branch, blob `c5069c472cd8f6009829c8469ac04e0d47ca17a8`.
- JQ-04 snapshot/source-closure analysis — PR #156 branch, blob `017568143ae523fadd6db56b7e3a378ae96f4687`.
- JQ-04 open-question and decision-readiness register — PR #163 branch, blob `24e2c9bd2ea614613b40e22d0398bfd59c4eccf3`.

This matrix consolidates documentary requirements and evidence gaps. It is not an operational source attestation, raw AO/IOJ evidence, independent review result, Owner Decision Record, or qualification result.
