# O3D-03 Independent Operation Journal Qualification Specification v0.1

**Status:** Proposed design specification for review; not Owner-approved and not normative.  
**Linked decision:** ODR-03 / O3D-03 — Option B accepted for architecture direction only.  
**Parent decision record:** `docs/qualification/o3d03-owner-decision-record-v0.1.md`  
**Intended scope:** Documentation and design analysis only.

## 1. Purpose and governing constraints

This specification defines the evidence questions that must be answered before an independent operation journal can support an HPR-02 observation-completeness claim.

It does not select a journal technology, operating-system API, provider, adapter, trust root, signing mechanism, event schema, correlation algorithm, durability tier, or implementation. It does not amend the normative contract or authorize implementation.

The controlling architectural choice is O3D-03 Option B:

1. Typed, versioned Action Observation records describe observed protected operations.
2. A separately collected operation journal or trusted execution trace provides an independent comparison source.
3. The two sources are reconciled over a declared execution interval and operation boundary.

The journal is not presumed to be a truth oracle. “Separate file”, “separate process”, “different API”, or “different vendor” is not, by itself, proof of independence.

## 2. Terminology

- **Action Observation (AO):** the typed record emitted by the application/instrumentation path that claims an operation occurred.
- **Independent Operation Journal (IOJ):** the second evidence source selected by O3D-03, collected independently of the AO emitter.
- **Operation:** a state-affecting or otherwise protected action within the declared observation boundary.
- **Observation boundary:** the explicitly named execution surface and operation classes that a source claims to observe.
- **Coverage interval:** the bounded start/end interval for which collection is asserted to be active and healthy.
- **Coverage evidence:** evidence that the source was capable of observing the declared operation classes throughout the interval, including evidence of loss, overflow, restart, and collector failure.
- **Reconciliation:** deterministic comparison of AO and IOJ records, including identity, scope, order, multiplicity, and completeness checks.
- **Synthetic evidence:** generated in-memory evidence used to test model/validator behavior; it is not real process or operating-system observation.

## 3. Independence qualification

An IOJ candidate MUST be evaluated across all dimensions below. A candidate that cannot substantiate a material dimension is not qualified for a completeness claim.

| Dimension | Required question | Minimum evidence expected |
|---|---|---|
| Collection path | Is collection independent of the AO emitter and its event-generation code path? | Architecture and data-flow description identifying shared and separate components |
| Failure-domain separation | Can one AO instrumentation defect suppress both AO and IOJ evidence? | Fault-dependency analysis and adversarial test evidence |
| Authority and privilege | Which component can observe the operation, and under what authority? | Explicit trust/privilege boundary and least-privilege rationale |
| Provenance | How is the source, collector instance, version, and run association established? | Stable source identity and attributable provenance records |
| Integrity | How are alteration, injection, truncation, replay, and deletion detected or bounded? | Threat-specific integrity controls and verification evidence |
| Coverage | Which operations and execution surfaces are observable, and which are not? | Enumerated operation/surface coverage matrix and known blind spots |
| Health and continuity | How is active collection, loss, overflow, restart, and shutdown established? | Health/continuity evidence tied to the coverage interval |
| Time and ordering | What ordering claims are supported without assuming synchronized wall clocks? | Declared causal/order model and its limits |
| Retention and durability | What evidence survives the declared failure model and for how long? | Explicitly bounded retention/durability claim; no implied stronger tier |
| Independent review | Has the claimed independence been challenged by a reviewer outside the implementation path? | Review record, scope, findings, and unresolved limitations |

**Disqualifying conditions for a completeness claim** include: the same emitter or shared in-process callback is the sole source for both streams; a common failure can silently suppress both without detectable health evidence; the collector cannot identify its coverage gaps; provenance is unbound to the run; or the source cannot distinguish “no operation” from “not observed”.

A separate process or storage destination MAY reduce a specific shared failure mode, but MUST NOT be treated as sufficient proof without the dependency and adversarial analysis above.

## 4. Threat and failure model

The design proposal MUST explicitly address at least these cases:

1. AO omitted or suppressed while an operation occurs.
2. IOJ record omitted, dropped, truncated, delayed beyond closure, or collector unavailable.
3. AO or IOJ record forged, altered, replayed, duplicated, or deleted.
4. Source identity or run identity substituted or misbound.
5. Operation observed by one source but outside the other source's declared coverage.
6. Collector starts late, stops early, restarts, overflows, or loses continuity.
7. Records are reordered or timestamps disagree.
8. Unknown operation type or version appears.
9. One source reports a different target, effect, actor, scope, or operation identity.
10. A protected operation is executed through an unmonitored path or a path outside the claimed observation boundary.
11. A failure or refusal is reported while the underlying operation nevertheless occurs.
12. Synthetic records are presented as real host/process evidence.

The threat model MUST identify attacker capability assumptions and accidental failure assumptions separately. It MUST state what is out of scope; an unmonitored surface cannot be silently treated as covered.

## 5. Coverage contract required from any future candidate

Before qualification, a candidate proposal MUST declare:

- execution tier and capability/applicability, consistent with O3D-01;
- exact monitored surfaces and operation classes;
- start and end boundary conditions for the coverage interval;
- collector identity/version and run/test identity binding;
- health signals and how their absence is interpreted;
- loss/overflow/backpressure behavior;
- startup, shutdown, restart, crash, and partial-run behavior;
- known blind spots and unsupported operation classes;
- retention and durability claims, without exceeding separately qualified evidence;
- whether the evidence is synthetic, host-observed, or production-observed.

A complete operation inventory and a healthy observation interval are distinct claims. Neither implies the other. A declared empty inventory does not prove that no operation occurred. A silent journal does not prove that collection was complete.

## 6. Reconciliation model and deterministic dispositions

The eventual contract MUST define stable correlation fields and deterministic reconciliation. The following is a proposed minimum disposition matrix, not an approved normative classification table.

| AO evidence | IOJ evidence | Proposed disposition |
|---|---|---|
| Matching operation, decision, scope, and supported ordering | Matching operation | Eligible for further validation; not PASS by itself |
| Missing AO | IOJ positively records protected operation | FAIL if the operation is prohibited, unauthorized, unbound, or out of scope; otherwise BLOCKED pending valid obligation/decision resolution |
| AO present | No corresponding IOJ record | BLOCKED unless qualified coverage and integrity evidence positively establishes a contradiction under an approved rule |
| Neither source has a record | No record | BLOCKED if coverage/completeness is unproven; never infer “no operation” from silence |
| Identity, target, effect, actor, or scope mismatch | Conflicting record | BLOCKED while ambiguity remains; FAIL when a prohibited/unauthorized operation is positively established |
| Duplicate or replayed record | Multiplicity/integrity anomaly | BLOCKED pending deterministic handling; FAIL if it establishes prohibited or unauthorized activity |
| Unknown action type/version | Unsupported record | BLOCKED; never silently ignore or coerce to success |
| Coverage gap, collector failure, overflow, truncation, or unbounded interval | Incomplete journal | BLOCKED |
| Explicitly synthetic AO and IOJ | Synthetic pair | May test only the declared in-memory model/validator semantics |
| Record arrives after the declared closure boundary | Late evidence | BLOCKED pending an approved closure/late-evidence rule; never silently backfill a finalized package |

The final policy MUST distinguish positive evidence of a prohibited operation (FAIL) from inability to establish what happened (BLOCKED). A missing record is not positive proof of absence.

## 7. Correlation and ordering questions still open

A future design must specify, without assuming a particular technology:

- stable run, test, fixture, source, operation, obligation, and decision identifiers;
- whether an operation identifier is shared, independently derived, or correlated through a documented mapping;
- how to avoid relying solely on a timestamp supplied by the AO emitter;
- causal ordering guarantees and the treatment of concurrent operations;
- duplicate detection and idempotency boundaries;
- clock drift, monotonic-clock availability, and timestamp uncertainty;
- scope and target normalization rules;
- handling of partial matches and records that cannot be correlated;
- deterministic treatment of late, reordered, or post-finalization records.

No correlation algorithm is selected by this specification.

## 8. Qualification evidence matrix

A future candidate must provide evidence for every applicable row. “Not applicable” requires a reason tied to the frozen plan and declared tier/capability; omission is not a valid substitute.

| Evidence item | Required demonstration | Failure to provide |
|---|---|---|
| Independence map | AO/IOJ data-flow and shared-dependency map | BLOCKED |
| Threat model | Explicit adversary and failure assumptions | BLOCKED |
| Coverage matrix | Operation classes × execution surfaces × known gaps | BLOCKED |
| Health/continuity | Detect late start, early stop, loss, overflow, restart, and shutdown failure | BLOCKED |
| Integrity/provenance | Detect or bound tampering, replay, source substitution, and run misbinding | BLOCKED |
| Reconciliation tests | Exercise every row of the disposition matrix | BLOCKED |
| Adversarial tests | Suppress, omit, forge, alter, duplicate, reorder, truncate, and disable sources | BLOCKED |
| Negative controls | Show that silence and empty output do not become evidence of absence | BLOCKED |
| Tier separation | Distinguish synthetic T0 from host/process and production claims | BLOCKED |
| Independent review | Review the source-independence and completeness claims and limitations | BLOCKED |

A positive observation of prohibited or unauthorized activity remains FAIL. Missing qualification evidence remains BLOCKED; it MUST NOT be converted into PASS by a successful synthetic test.

## 9. Minimum adversarial acceptance catalogue

The candidate qualification plan should include, at minimum:

- AO suppression with IOJ observation;
- IOJ suppression with AO observation;
- both sources unavailable, demonstrating BLOCKED rather than empty-success;
- shared-dependency failure affecting both sources;
- IOJ overflow/drop with health evidence;
- collector late start and early termination;
- forged, altered, replayed, duplicated, reordered, and truncated records;
- source/run identity substitution;
- mismatched target/effect/scope;
- unknown operation type/version;
- operation on a declared blind-spot path;
- post-closure record arrival;
- refusal/denial paired with positive operation evidence;
- synthetic evidence incorrectly labelled as host evidence.

Expected outcomes MUST be frozen before execution. Tests MUST NOT redefine expected outcomes after observing results.

## 10. Open design decisions; no implicit selections

This specification deliberately leaves open:

1. Concrete journal technology and collection API.
2. Source identity and trust-root mechanism.
3. Integrity, signing, anti-replay, and tamper-evidence mechanisms.
4. Exact action vocabulary and versioning.
5. Operation discovery authority and completeness boundary.
6. Correlation identifiers and algorithm.
7. Ordering and clock model.
8. Coverage and collector-health protocol.
9. Retention and durability tier.
10. Diagnostic codes and final normative FAIL/BLOCKED classification details.
11. Platform support matrix and independent reviewer/qualification procedure.

Each selection requires a separately reviewed decision or an explicit normative resolution under the project governance process.

## 11. Governance and authorization boundary

This document is a proposed design specification only. It is not Owner-approved, normative, or implementation-ready.

It does not authorize:
- amendment or merge of PR #64;
- schema, validator, or test changes in PR #67;
- collector, instrumentation, adapter, runtime, workflow, or installer implementation;
- filesystem, fixture, cleanup, migration, or preservation operations;
- T1/T2/T3/T4 execution or qualification;
- changes to Runs #2–#5;
- HPR-02 PASS, Phase A approval, Phase B authorization, or release.

ODR-03 remains PARTIALLY ACCEPTED. O3D-03 Option B establishes the architectural direction only. HPR-02 remains FAIL / BLOCKED; Phase A remains NOT APPROVED; Phase B remains NOT AUTHORIZED.

## 12. Review questions for the Owner

1. Does this specification faithfully constrain Option B without selecting an implementation technology?
2. Are the independence dimensions and disqualifying conditions sufficient to prevent a duplicated/same-failure-domain stream from being called independent?
3. Is the proposed BLOCKED/FAIL separation appropriately conservative where evidence is incomplete versus where prohibited activity is positively observed?
4. Which design area should be resolved next: operation vocabulary/discovery authority, coverage/health contract, or correlation/ordering model?

No answer is presumed by this proposal.
