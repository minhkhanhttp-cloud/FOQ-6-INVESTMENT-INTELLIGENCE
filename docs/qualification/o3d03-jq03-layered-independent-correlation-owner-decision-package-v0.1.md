# O3D-03 JQ-03 — AO/IOJ Reconciliation Owner Decision Package v0.1

**Decision ID:** O3D-03 / JQ-03  
**Status:** OWNER-ACCEPTED — OPTION C (Layered Independent Correlation) as a design direction; detailed reconciliation semantics remain proposed and non-normative pending review.  
**Owner decision date:** 2026-12-29 (Asia/Ho_Chi_Minh)  
**Decision source:** Explicit Owner approval in the FOQ-6 project conversation.  
**Parent architecture:** ODR-03 / O3D-03 Option B — typed Action Observation (AO) plus independently collected Independent Operation Journal (IOJ).  
**Related accepted decisions:** JQ-01 Option C; JQ-02 Option C.  
**Parent design specification:** `docs/qualification/o3d03-independent-journal-qualification-spec-v0.1.md`.  
**Scope:** Documentation and decision analysis only. This package is not normative and does not authorize implementation or qualification.

## 1. Owner decision

The Owner explicitly approved:

**Option C — Layered Independent Correlation.**

The accepted direction is to reconcile AO and IOJ without requiring both independent sources to share an operation identifier or to derive their records from one another. Reconciliation is a bounded, evidence-based process using:

1. shared boundary identifiers to establish the declared comparison context;
2. source-local record identities and source-specific sequence/provenance;
3. independently supportable operation attributes and causal evidence;
4. explicit multiplicity, ordering, duplicate/replay, and scope analysis;
5. conservative disposition where correlation is ambiguous, incomplete, or conflicting.

The Owner's condition is controlling: preserve all existing governance limits. This approval grants **no implementation, qualification, schema/validator/runtime/test change, or merge authority**.

This selection accepts the layered correlation design direction only. It does not approve a concrete correlation algorithm, event schema, canonicalization/normalization rule, source technology, clock mechanism, diagnostic code, or final normative classification table.

## 2. Decision question and objectives

How should independently collected AO and IOJ evidence be compared so that the system can identify omitted, extra, duplicated, reordered, misbound, or conflicting operation evidence without creating false matches or false absence conclusions?

JQ-03 must support the JQ-02 Option C evidence model while preserving the O3D-03 Option B independence requirement.

The design must:
- detect an operation positively recorded by one source but not reconciled with the other;
- avoid making IOJ dependent on AO-generated identifiers or AO emission;
- avoid treating similar timestamps or matching payload fragments as sufficient identity;
- preserve distinct real operations even when their attributes are identical;
- distinguish source-local duplication/replay from repeated real operations;
- represent partial ordering and concurrency without inventing causal order;
- prevent records from one run, plan, platform, tier/capability, or interval from satisfying another;
- preserve raw evidence and make every reconciliation decision traceable;
- keep missing or uncertain evidence BLOCKED, while retaining FAIL for positively established prohibited, unauthorized, unbound, or out-of-scope activity under the existing governing rules.

## 3. Governing constraints inherited from prior decisions

### 3.1 O3D-03 Option B

- AO and IOJ remain separate evidence sources.
- IOJ must be independently collected; copying AO output to another file, stream, process, or storage destination does not by itself establish independence.
- Neither source is presumed to be a universal truth oracle.
- Source identity, provenance, trust boundary, integrity, coverage, health, continuity, and failure modes remain independently qualified requirements.

### 3.2 JQ-01 Option C

- The governed baseline operation catalogue and versioned platform discovery profiles define the approved operation vocabulary and platform mapping direction.
- A frozen plan references exact catalogue/profile versions and declares tier/capability applicability.
- AO and IOJ coverage claims remain separately attested and bound to the same declared boundary and interval.
- Unknown, alternate, indirect, delegated, unsupported, or newly discovered paths are not silently treated as covered.
- Operational usability remains required: simple guided workflow, versioned reuse, no duplicate manual declarations, deterministic checks where feasible, actionable diagnostics, progressive disclosure, and fail-closed handling.

### 3.3 JQ-02 Option C

- Zero matching records is a raw observation, not proof that no protected operation occurred.
- A bounded negative conclusion requires independently supported boundary, coverage, health, continuity, integrity, provenance, reconciliation, and closure evidence.
- Until JQ-01, JQ-03, and JQ-04 are sufficiently specified, reviewed, and qualified for the claimed scope, no “no protected operation occurred” conclusion may be drawn from empty/silent AO or IOJ evidence.
- Unresolved reconciliation, coverage, health, continuity, loss, overflow, integrity, provenance, interval, or late-evidence issues remain BLOCKED.
- Positive evidence of a prohibited, unauthorized, unbound, or out-of-scope operation is FAIL. Missing or uncertain evidence is not converted to FAIL unless prohibited activity is positively established.
- A future bounded negative conclusion is not HPR-02 PASS by itself.

### 3.4 Existing project boundaries

ODR-03 remains PARTIALLY ACCEPTED. HPR-02 remains FAIL / BLOCKED. Phase A remains NOT APPROVED. Phase B remains NOT AUTHORIZED. Runs #2–#5 remain preserved and outside this work's scope.

## 4. Terminology

- **AO record:** a typed, versioned Action Observation emitted by the AO observation path.
- **IOJ record:** a record independently collected by the operation journal/trusted execution trace.
- **Source-local record ID:** an identifier unique within the issuing source's declared identity/epoch; it is not assumed to be shared across AO and IOJ.
- **Boundary key:** the exact shared frozen comparison context to which AO and IOJ evidence must both bind, including plan snapshot, catalogue/profile versions, platform/build, application/runtime, tier/capability, run/test/fixture as applicable, and observation interval. Source identity and source epoch are source-specific provenance attributes, not shared boundary-key values.
- **Operation identity:** the evidence-supported identity of a real protected operation, distinct from either source's record identity.
- **Correlation:** an evidence-backed determination that one AO record and one IOJ record refer to the same real operation.
- **Correlation candidate:** a possible cross-source pairing that has not yet met the required evidence threshold.
- **Multiplicity:** the number of distinct operation occurrences represented by records; it must not be collapsed merely because attributes are equal.
- **Causal relation:** evidence that one operation happened before, caused, enabled, or depended on another, as distinct from wall-clock proximity.
- **Source-local order:** ordering asserted within one source using its own supported sequence/ordering evidence.
- **Duplicate/replay:** repeated delivery or reuse of the same source record/evidence identity, distinguishable from a second real operation.
- **Unmatched record:** a record for which no sufficiently supported counterpart has been established in the other source within the same boundary.
- **Scope mismatch:** a difference in a boundary-defining attribute or a record that cannot be validly bound to the same frozen comparison scope.
- **Unresolved reconciliation:** any candidate pairing, multiplicity, ordering, integrity, or scope question that lacks sufficient evidence for a deterministic disposition.

## 5. Option analysis

### Option A — Shared Operation ID

Both sources use a common operation identifier.

**Strengths**
- Straightforward lookup and pairing when the identifier is trustworthy.
- Simple presentation of apparent one-to-one matches.

**Weaknesses**
- May make the independent source dependent on AO instrumentation or an AO-originated identifier.
- A shared ID can be missing, misbound, duplicated, forged, or propagated incorrectly.
- Does not solve multiplicity, scope, ordering, source integrity, or completeness by itself.
- Risks turning a correlation convenience into a hidden common failure dependency.

**Disposition:** Not selected as the primary architecture. A common externally governed correlation reference may be considered only if its provenance and independence are separately justified; no such mechanism is selected here.

### Option B — Independent Fingerprint Matching

Each source creates its own record ID and records are paired through a fingerprint of operation attributes.

**Strengths**
- Preserves source-local identity.
- Does not require a shared operation ID.

**Weaknesses**
- Identical or repeated real operations can produce identical fingerprints.
- Partial attributes, normalization differences, and timestamp uncertainty can create false matches.
- Fingerprints alone do not establish multiplicity, causality, or source completeness.
- A deterministic hash of insufficient attributes remains insufficient evidence.

**Disposition:** Not selected as a standalone architecture. Attribute comparison may contribute evidence within Option C but cannot be treated as proof by itself.

### Option C — Layered Independent Correlation

Establish the common comparison boundary first, preserve each source's local identity, then evaluate candidate pairings through multiple independently supported operation attributes and causal/multiplicity evidence. Keep ordering as a partial order where that is all the evidence supports. Unresolved cases remain explicit.

**Strengths**
- Preserves source independence and avoids mandatory shared operation IDs.
- Separates boundary binding, record identity, operation identity, and correlation.
- Can represent repeated operations and concurrent activity without collapsing or inventing order.
- Makes ambiguity and evidence limitations visible.
- Supports deterministic review without presuming a particular technology or algorithm.

**Residual risks**
- Attribute quality and platform mapping may be incomplete.
- Correlation may remain ambiguous where two real operations are observationally indistinguishable.
- Shared hidden dependencies or source blind spots may affect both streams.
- A correct correlation result cannot independently establish source coverage or authorization.

**Disposition:** ACCEPTED by the Owner as the JQ-03 design direction, subject to the boundaries in this package.

## 6. Proposed layered reconciliation model

The following layers define the proposed design structure. They are not a concrete implementation sequence or an approved algorithm.

### 6.1 Layer 1 — Boundary validation

Before pairing records, establish whether each record belongs to the same frozen comparison boundary.

The comparison context should bind, as applicable, to:
- immutable frozen plan snapshot and plan revision;
- exact governed catalogue and platform discovery profile versions;
- platform/build and relevant application/runtime versions;
- tier and capability/applicability;
- run, test, fixture, and obligation context where applicable;
- declared observation interval and closure state.

Each record must additionally retain its own source identity and source epoch as source-specific provenance. Those values distinguish AO from IOJ and must not be incorrectly required to be equal as part of the shared boundary key.

A boundary mismatch must not be repaired by matching timestamps, operation attributes, or identifiers. Evidence from another run or plan cannot fill a gap in the current run.

**Proposed disposition:** a material mismatch or unverifiable boundary binding is UNRESOLVED/BLOCKED unless the evidence positively establishes a prohibited, unauthorized, unbound, or out-of-scope operation, in which case the existing FAIL rule applies.

### 6.2 Layer 2 — Source-local identity and provenance

Each source retains its own record identity and provenance. At minimum, a future contract must address:
- source identity and version;
- collector/emitter identity and version;
- source-local record identifier;
- source epoch/session/restart identity;
- source-local sequence or equivalent ordering evidence, if available;
- run and boundary binding;
- integrity and provenance evidence.

AO must not be the authority that assigns or repairs IOJ identity. IOJ must not be required to copy AO record IDs. Any future shared reference must be independently justified and must not collapse the two sources into one failure domain.

### 6.3 Layer 3 — Candidate correlation evidence

A candidate pairing may be evaluated using multiple attributes, where supported by the frozen catalogue/profile and source evidence:

| Attribute family | Correlation purpose | Limitation |
|---|---|---|
| Boundary/run binding | Same comparison scope | Does not identify an individual operation |
| Actor/initiator | Distinguish executing principal | Identity may be represented differently or be incomplete |
| Operation class/type | Compare semantic action | Type mapping/version must be supported |
| Target/resource | Compare affected object | Normalization must be governed, not improvised |
| Effect/result | Compare observed consequence | Attempted action and realized effect may differ |
| Causal/context reference | Establish relationship to parent/request/obligation | Must have independent provenance |
| Source-local sequence | Support within-source order and multiplicity | Not directly comparable across sources without a justified mapping |
| Time interval/uncertainty | Constrain plausible pairing | Timestamp proximity alone is never sufficient |

A future design must define which attributes are required, optional, unavailable, or non-comparable for each operation class and platform profile. It must not invent missing values or silently normalize materially different targets/effects.

**Proposed rule:** correlation requires affirmative, reviewable evidence that the records represent the same operation. A score, nearest timestamp, matching hash, or partial fingerprint alone is not sufficient unless a separately approved rule establishes its validity and limits.

### 6.4 Layer 4 — Multiplicity and one-to-one pairing

Where a one-to-one relationship is supported, one AO operation occurrence may be paired with one IOJ operation occurrence. A record must not be reused to satisfy multiple distinct operation occurrences.

The design must distinguish:
- one real operation represented once by each source;
- one source record delivered more than once;
- two or more real operations with identical attributes;
- one aggregate record representing multiple operations;
- one operation represented by multiple lower-level records;
- partial or split observations whose relationship is not yet established.

No aggregate/split mapping is approved by this package. If the evidence cannot establish multiplicity or mapping, retain the records and mark reconciliation unresolved rather than collapsing them.

### 6.5 Layer 5 — Ordering and concurrency

The design must not assume synchronized wall clocks or total ordering across independent sources.

Ordering evidence should be considered in this order of evidentiary strength, subject to future qualification:
1. explicit causal/dependency evidence with attributable provenance;
2. source-local sequence/order evidence within a qualified source epoch;
3. independently supported monotonic or interval ordering with declared uncertainty;
4. wall-clock timestamps as bounded supporting evidence only.

The final model should support a partial order:
- BEFORE only where supported;
- AFTER only where supported;
- CONCURRENT/UNORDERED where no causal order is established;
- ORDER-UNCERTAIN where evidence conflicts or uncertainty intervals overlap.

No total order may be synthesized merely to make records sortable. A source restart or sequence reset must be represented as a new source epoch unless a qualified continuity rule proves otherwise. Clock drift, clock rollback, timestamp resolution, buffering, and delayed delivery remain explicit limitations.

### 6.6 Layer 6 — Duplicate, replay, and idempotency

Duplicate handling must preserve raw evidence and distinguish record delivery from real-world operation multiplicity.

The future contract must separately address:
- repeated delivery of the same source-local record identity;
- replay of an earlier record or evidence package;
- duplicate identifiers with different payloads;
- distinct source-local IDs carrying identical payloads;
- repeated real operations with identical actor/target/effect attributes;
- source restart and sequence reuse;
- cross-run replay or misbinding.

A duplicate classification requires evidence grounded in source identity, source epoch, record identity, integrity/provenance, and the applicable delivery semantics. Payload equality alone is not enough to delete, merge, or suppress records.

Raw records remain immutable. A derived duplicate/replay disposition must retain references to every involved raw record and its rationale.

### 6.7 Layer 7 — Reconciliation result and authorization separation

Reconciliation reports evidence relationships; it does not decide authorization by itself.

A MATCHED pair is eligible for subsequent obligation/decision/authorization and scope validation. It is not PASS and does not prove that the operation was permitted.

An unmatched or conflicting record must be evaluated under the existing positive-evidence FAIL versus missing/uncertain-evidence BLOCKED distinction. No reconciliation result may be used to infer a negative conclusion from silence before JQ-04 and the required qualification are complete.

## 7. Proposed reconciliation outcome vocabulary

These labels describe the technical relationship between evidence records. They are not replacements for project-level FAIL/BLOCKED/PASS gates.

| Reconciliation label | Meaning | Required caution |
|---|---|---|
| MATCHED | One AO record and one IOJ record are affirmatively correlated within the same boundary | Eligible for further validation only; never PASS by itself |
| AO_ONLY | AO record has no sufficiently supported IOJ counterpart | Unmatched evidence; BLOCKED unless positive prohibited/unauthorized/unbound/out-of-scope activity is established |
| IOJ_ONLY | IOJ record has no sufficiently supported AO counterpart | Potentially exposes omitted AO observation; FAIL only under existing positive-evidence rule, otherwise BLOCKED pending classification |
| MULTIPLICITY_UNRESOLVED | Number of real operations or record-to-operation mapping cannot be established | BLOCKED |
| DUPLICATE_OR_REPLAY_CANDIDATE | Repeated/replayed evidence is suspected but not established | Preserve all raw records; BLOCKED pending disposition |
| ORDER_UNRESOLVED | Ordering or causal relationship cannot be established | Do not invent total order; BLOCKED if ordering is material |
| SCOPE_MISMATCH | Records or source attestations do not bind to the same required boundary | Do not cross-match or borrow evidence; BLOCKED unless positive out-of-scope activity establishes FAIL |
| CONFLICT | Material attributes or evidence claims disagree | Preserve both claims; BLOCKED while unresolved, subject to existing positive-evidence FAIL rule |
| UNKNOWN_OPERATION | Operation type/version/path cannot be mapped to the governed catalogue/profile | BLOCKED; never silently ignore or coerce |
| SOURCE_INTEGRITY_UNRESOLVED | Provenance, integrity, source epoch, or replay status cannot be established | BLOCKED |
| COVERAGE_OR_CONTINUITY_GAP | Source coverage/health/continuity is insufficient for the claimed interval | BLOCKED |
| NO_RECORD_OBSERVED | No matching record was returned by a source | Raw observation only; never proof of no operation |

The vocabulary is proposed for review. Final names, required fields, precedence, aggregation, and mapping to normative diagnostics remain OPEN.

## 8. Proposed disposition matrix

| AO evidence | IOJ evidence | Proposed JQ-03 treatment |
|---|---|---|
| Affirmatively correlated, same boundary | Affirmatively correlated, same boundary | MATCHED; continue to authorization and scope validation |
| Record present | No supported counterpart | AO_ONLY or IOJ_ONLY; BLOCKED unless positive prohibited/unauthorized/unbound/out-of-scope activity is established |
| Neither source returns a record | Neither source returns a record | NO_RECORD_OBSERVED only; JQ-02 interim rule prohibits a negative conclusion |
| Similar timestamps/attributes only | Similar timestamps/attributes only | No automatic match; unresolved correlation is BLOCKED |
| Multiple candidate counterparts | Multiple candidate counterparts | MULTIPLICITY_UNRESOLVED; BLOCKED |
| Duplicate/replay suspected | Duplicate/replay suspected | Preserve raw records; unresolved until evidence supports a specific disposition |
| Source-local order conflicts or causal evidence absent | Cross-source timestamps differ | ORDER_UNRESOLVED or unordered; do not invent order |
| Different run/plan/platform/tier/interval | Any apparent matching operation | SCOPE_MISMATCH; no cross-boundary matching |
| Target/effect/actor/operation type differs materially | Counterpart appears similar | CONFLICT; BLOCKED pending resolution |
| Unknown operation class/version/path | Any | UNKNOWN_OPERATION; BLOCKED |
| Source health, continuity, integrity, or provenance incomplete | Any | SOURCE_INTEGRITY_UNRESOLVED or COVERAGE_OR_CONTINUITY_GAP; BLOCKED |
| Positive evidence establishes prohibited, unauthorized, unbound, or out-of-scope activity | Any | FAIL under the existing governing rule |

This matrix does not authorize a new FAIL condition based solely on absence, mismatch, or uncertainty. It preserves the existing rule: positive evidence of prohibited/unauthorized/unbound/out-of-scope activity is FAIL; unresolved or missing evidence is BLOCKED.

## 9. Minimum adversarial design catalogue

A future qualification proposal should predeclare and independently review cases including:

1. AO suppression while IOJ records a protected operation.
2. IOJ suppression/drop while AO records a protected operation.
3. Both sources silent or unavailable; expected treatment remains BLOCKED, not a negative conclusion.
4. Same operation attributes repeated for two distinct real operations; ensure they are not collapsed.
5. Duplicate delivery of one source-local record.
6. Replay of a valid prior-run record into a different run.
7. Duplicate source-local record ID with different payload.
8. Source restart with sequence reset or reused identifier.
9. Two operations with overlapping timestamps and no causal relation.
10. Clock drift/rollback or timestamp disagreement between sources.
11. Causal evidence contradicts apparent timestamp order.
12. Multiple AO candidates for one IOJ record and vice versa.
13. One-to-many or many-to-one record representation without an approved mapping.
14. Target normalization collision or materially different target representation.
15. Same operation class but different actor, target, or effect.
16. Mismatched plan, catalogue/profile version, platform, tier/capability, run, or interval.
17. Unknown operation class or newly introduced platform path.
18. Operation appears outside the claimed interval or after closure.
19. One source reports denial/refusal while independent evidence indicates an effect occurred.
20. Forged, altered, truncated, reordered, or provenance-misbinding evidence.
21. A record from a different source epoch is incorrectly treated as continuous.
22. Synthetic records are incorrectly presented as host/process or production evidence.

Expected outcomes must be fixed before any future execution. This catalogue is a design requirement only; no tests or qualification were run or authorized by this decision.

## 10. Evidence preservation and auditability

A future reconciliation record should be reproducible and reviewable without modifying source evidence. It should retain:
- references to immutable AO and IOJ raw records;
- exact boundary and version references;
- source identities, epochs, provenance, and integrity evidence;
- correlation candidates considered and the evidence supporting acceptance/rejection;
- multiplicity and ordering rationale;
- duplicate/replay rationale;
- unresolved gaps and known blind spots;
- reconciliation rule/package version;
- reviewer/disposition provenance and timestamps;
- explicit statement that reconciliation is not authorization or HPR-02 PASS.

No retention format, digest algorithm, canonicalization method, signature mechanism, or storage technology is selected here; those remain governed by their own open decisions.

## 11. Open questions retained for later resolution

This package does not settle:
1. Exact AO/IOJ event vocabulary and version semantics.
2. Required versus optional correlation attributes for each operation class.
3. Governed normalization/equivalence rules for actors, targets, effects, and operation types.
4. Any external correlation reference and its trust/independence requirements.
5. Concrete source-local ID, epoch, sequence, and replay semantics.
6. Clock source, monotonicity, uncertainty bounds, and cross-source time model.
7. Exact multiplicity and aggregate/split-event mapping semantics.
8. Formal correlation algorithm, thresholds, tie handling, and deterministic precedence.
9. Final diagnostic codes, schema fields, validator rules, and normative FAIL/BLOCKED mapping.
10. JQ-04 closure, late evidence, post-closure records, and finalization semantics.
11. Qualification evidence, independent reviewer criteria, platform support, and adversarial execution criteria.

These questions must not be silently resolved by implementation defaults or inferred from semantic similarity.

## 12. Operational usability

The JQ-01 usability conditions apply to JQ-03:
- present a small guided workflow rather than exposing internal governance complexity in routine use;
- reuse compatible, versioned catalogues, profiles, plan templates, and qualified evidence;
- avoid repeated manual declaration of the same boundary facts;
- automate deterministic boundary/reference/version consistency checks where feasible;
- surface only actionable exceptions first, with detailed provenance available on inspection;
- explain what failed to correlate, why it matters, and the smallest safe next step;
- never let convenience, auto-normalization, or silent fallback turn ambiguity into MATCHED or PASS.

The user-facing workflow must remain simple while the evidence and governance model remains rigorous.

## 13. Dependencies and decision status

- **O3D-03 Option B:** ACCEPTED architecture direction.
- **JQ-01 Option C:** ACCEPTED discovery-authority direction with operational-usability conditions; detailed discovery and coverage qualification remain open.
- **JQ-02 Option C:** ACCEPTED negative-evidence direction; its interim no-negative-conclusion rule remains controlling until JQ-01/JQ-03/JQ-04 are sufficiently specified, reviewed, and qualified.
- **JQ-03 Option C:** ACCEPTED by Owner as the layered independent-correlation design direction; detailed semantics in this package remain proposed pending review and normative governance.
- **JQ-04:** OPEN; closure, late evidence, and finalization semantics remain unresolved.
- **ODR-03:** PARTIALLY ACCEPTED; completion of JQ-03 alone does not close ODR-03.
- **HPR-02:** FAIL / BLOCKED.
- **Phase A:** NOT APPROVED.
- **Phase B:** NOT AUTHORIZED.
- **Runs #2–#5:** preserved; no change authorized.

## 14. Governance and authorization boundary

This package records the Owner's design-direction decision and proposes detailed semantics for review. It does **not** authorize:
- normative adoption or amendment of PR #64;
- schema, validator, runtime, instrumentation, collector, adapter, workflow, installer, or test implementation;
- any filesystem, fixture, cleanup, migration, preservation, or user-data operation;
- T0/T1/T2/T3/T4 execution or qualification;
- changes to Runs #2–#5;
- closure of JQ-01, JQ-02, JQ-03, JQ-04, or ODR-03;
- merge of this or any stacked PR;
- HPR-02 PASS, Phase A approval, Phase B authorization, or release.

The only work represented by this package is documentation and design analysis. Any further action beyond that scope requires separate explicit authorization.

## 15. Provenance

This record reflects the Owner's explicit approval of JQ-03 Option C in the FOQ-6 project conversation on 2026-12-29 (Asia/Ho_Chi_Minh), with the express condition that governance limits remain unchanged and no implementation, qualification, or merge authority is granted. It records the decision as communicated; it is not independent evidence of an external governance identity-verification process.
