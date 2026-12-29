# O3D-03 JQ-02 — Negative Evidence and Coverage Completeness Owner Decision Package v0.1

**Status:** OWNER-ACCEPTED — OPTION C as the JQ-02 design direction, subject to the boundaries and interim rule recorded in `jq02-owner-decision-record-option-c-v0.1.md`. Not yet normative or implementation-authorizing.  
**Parent architecture:** ODR-03 / O3D-03 Option B — typed Action Observation plus independently collected operation journal.  
**Related accepted decision:** JQ-01 Option C — governed baseline catalogue + versioned platform discovery profiles + frozen-plan-bound coverage attestations, subject to operational-usability conditions.  
**Parent design specification:** `docs/qualification/o3d03-independent-journal-qualification-spec-v0.1.md`.  
**Scope:** Documentation and decision analysis only.

## 1. Decision to be made

When, if ever, may the absence of AO and/or IOJ records support a bounded claim that no protected operation occurred within a declared execution scope and interval?

This package separates five claims that MUST NOT be collapsed:

1. **No record observed:** a source returned no matching record.
2. **Source active:** the collector was running and its health signals were available.
3. **Source coverage:** the source was capable of observing the declared operation classes and execution surfaces.
4. **Scope completeness:** the declared operation universe and execution paths are sufficiently discovered for the claimed boundary.
5. **Negative conclusion:** within that qualified boundary and interval, the evidence supports a bounded conclusion that no protected operation occurred.

A claim at an earlier level does not imply any later level. In particular, an empty journal is only an observation about returned records; it is not, by itself, evidence of source health, coverage, operation-universe completeness, or absence of operations.

## 2. Governing constraints

Any option MUST preserve the following:

- O3D-03 Option B remains controlling: typed AO plus an independently collected IOJ/trusted execution trace. Two streams that share the same sole emitter or silent failure domain are not independent merely because they are stored separately.
- JQ-01 Option C is the accepted discovery-authority direction. A frozen plan must bind exact governed catalogue and platform-profile versions and declare tier/capability applicability.
- The operation universe, platform execution paths, source coverage, collector health, and run interval are distinct evidence dimensions.
- A source may claim coverage only for the exact operation classes, surfaces, platform, version, tier/capability, run, and interval supported by its evidence.
- Unknown, delegated, indirect, alternate, newly introduced, or unsupported paths are not implicitly covered.
- Silence, empty output, absence of an AO event, a zero counter, or a successful synthetic test MUST NOT independently establish absence of a real operation.
- A coverage gap, health uncertainty, loss, overflow, restart gap, unbounded interval, unverifiable provenance, or unresolved mismatch is BLOCKED.
- Positive evidence of a prohibited, unauthorized, unbound, or out-of-scope operation is FAIL. Missing evidence is not converted to FAIL unless prohibited activity is positively established.
- A JQ-02 result can at most establish eligibility of a bounded negative-evidence claim for subsequent validation. It cannot independently establish HPR-02 PASS or any phase/release gate.
- T0 synthetic evidence is limited to the declared in-memory model/validator semantics; it cannot establish host/process discovery, real collector health, or production coverage.

## 3. Proposed evidence model

### 3.1 Frozen boundary

The claim must bind to one immutable, identified qualification-plan snapshot containing:

- exact catalogue and platform-discovery-profile identifiers and versions;
- supported platform/build and relevant application/runtime versions;
- execution tier and capability/applicability under O3D-01;
- applicable protected-operation classes and execution surfaces;
- explicit exclusions and their bounded rationale;
- source identities/versions and the coverage claims each source is expected to support;
- run/test identity and the declared observation interval.

A plan cannot make coverage complete by narrowing its boundary after the run or by omitting an inconvenient surface. A material boundary, catalogue, profile, application, platform, or collector change requires impact assessment and may invalidate prior evidence.

### 3.2 Separate source coverage attestations

AO and IOJ each require their own attestation. Each attestation should identify:

- source and collector identity/version, provenance, and run binding;
- operation classes and execution surfaces actually covered;
- known blind spots, unsupported paths, and excluded capabilities;
- coverage start and end boundaries, including startup/shutdown semantics;
- health/continuity evidence for the whole claimed interval;
- loss, overflow, drop, backpressure, buffering, restart, crash, and recovery indicators;
- integrity and completeness limitations;
- evidence tier: synthetic, host-observed, or production-observed.

The AO attestation cannot be used as proof of IOJ coverage, and vice versa. One source's health does not repair the other source's gap.

### 3.3 Health and continuity

A source is not considered continuously healthy merely because a process existed or a final status says “success”. Evidence must address, as applicable:

- collector started before the first in-scope operation could occur;
- collector remained active through the final in-scope operation and the defined closure boundary;
- health/heartbeat or equivalent continuity evidence is attributable to the collector and interval;
- sequence gaps, dropped records, overflow, queue saturation, truncation, and storage/write failures are detectable or explicitly bounded;
- restart, pause, suspend, crash, service interruption, clock discontinuity, and shutdown are recorded and dispositioned;
- a missing health signal is treated as unknown, not healthy;
- collector self-reports are not treated as independent proof of their own completeness without separate integrity and failure analysis.

If any interval segment cannot be shown to be covered, the negative claim cannot span that segment.

### 3.4 Independent coverage challenge

A coverage claim needs evidence beyond a declaration or static checklist. The future qualification design should challenge representative and adversarial paths, including alternate APIs, delegated processes/services, indirect effects, denied/refused operations, and known platform-specific routes.

The challenge set must be frozen before execution, tied to the claimed catalogue/profile boundary, and reviewed independently of the collector implementation path. Successful probes demonstrate only the exercised paths and stated conditions; they do not prove universal completeness by themselves.

### 3.5 Interval closure and late evidence

A negative claim requires a bounded interval with explicit start, end, and closure semantics. The collector must be active before the start boundary and remain valid through the end/closure boundary. Delayed, buffered, reordered, or post-closure records must be handled under a separately approved rule.

Until JQ-04 defines closure and late-evidence semantics, any unresolved possibility of delayed evidence prevents final negative-evidence closure and remains BLOCKED. No record may be silently backfilled into a finalized evidence package.

## 4. Options

### Option A — Silence/empty-output inference

Treat no AO or IOJ records, or a zero event count, as evidence that no protected operation occurred.

**Advantages**
- Minimal data and user workflow.
- Easy to explain and implement.

**Defects**
- Cannot distinguish no operation from unobserved operation.
- Cannot detect an inactive, late-starting, failed, lossy, or blind collector.
- Cannot address common-mode failure, unmonitored alternate paths, or plan omissions.
- Converts absence of evidence into evidence of absence.

**Disposition:** Not acceptable under O3D-03 Option B and JQ-01 Option C. It violates the governing constraints and must not be used for a completeness or PASS claim.

### Option B — Single-source qualified negative evidence

Permit a negative claim when one source has a qualified operation boundary, source coverage, health/continuity, integrity, and interval evidence.

**Advantages**
- Simpler than a two-source completeness model.
- Could provide bounded evidence for a narrowly scoped source-specific observation claim.

**Weaknesses**
- Does not satisfy the accepted O3D-03 architecture for cross-checking missed AO operations.
- A single source's blind spots or common failure modes remain decisive.
- Cannot establish AO/IOJ reconciliation or independent corroboration.

**Permissible scope:** At most, a source-local diagnostic statement such as “this qualified source emitted no matching records during its attested interval.” It cannot satisfy the project-level negative-evidence claim under O3D-03 or establish that no protected operation occurred.

### Option C — Layered, dual-source, bounded negative-evidence qualification

Require a frozen operation boundary, independent AO and IOJ coverage attestations, source-specific health/continuity and integrity evidence, independent coverage challenges, deterministic reconciliation, and a closed interval before allowing a bounded negative conclusion.

**Required controls**
1. Bind the claim to the exact frozen plan, catalogue/profile versions, platform, tier/capability, run, and interval.
2. Establish the discovery boundary under JQ-01; unknown or unsupported paths remain explicit gaps.
3. Obtain separate AO and IOJ coverage attestations for the same claimed boundary and interval.
4. Establish source-specific health, continuity, loss/overflow, startup/shutdown, provenance, and integrity evidence.
5. Challenge coverage with predeclared representative/adversarial probes and independent review.
6. Reconcile both sources and resolve all unmatched, conflicting, duplicate, unknown, or late records.
7. Require closure semantics and late-evidence handling under JQ-04 before finalizing a negative claim.
8. State the exact bounded conclusion and residual blind spots; never generalize beyond the qualified scope.

**Advantages**
- Preserves the accepted independent-source architecture.
- Separates universe completeness, source capability, source health, and absence of records.
- Makes gaps visible and deterministically fail-closed.
- Allows reuse of compatible, versioned evidence without repeating the entire review for every run.

**Residual risks**
- The operation universe and discovery profiles may still be incomplete.
- Both sources may share an unrecognized failure dependency or blind spot.
- Coverage probes can be insufficient or stale.
- Platform/application/collector changes can invalidate evidence.
- No finite test set proves metaphysical completeness over every possible execution path.

**What it can establish:** only a bounded, evidence-qualified negative conclusion within the exact declared and independently challenged boundary, subject to all required evidence and closure rules.

**What it cannot establish:** universal absence outside the declared boundary, unsupported platforms, unmonitored paths, unqualified tiers, or intervals with missing evidence.

### Option D — Defer negative-evidence claims

Do not permit any no-operation/absence conclusion for HPR-02 until operation discovery, source coverage, health, reconciliation, and closure contracts are fully specified and qualified. Continue to classify empty or silent evidence as BLOCKED.

**Advantages**
- Strongest protection against false absence claims while key semantics remain unresolved.
- Avoids prematurely turning a proposed evidence model into a normative contract.

**Weaknesses**
- Prevents even bounded negative conclusions until further work is completed.
- May delay qualification design and increase repeated manual review if not paired with reusable evidence.

**Permissible scope:** Continue recording “zero records observed” as a raw fact, but do not promote it to a no-operation conclusion.

## 5. Comparison

| Criterion | A — Silence inference | B — Single source | C — Layered dual source | D — Defer |
|---|---|---|---|---|
| Distinguishes no operation from not observed | No | Partially, source-local | Yes, within qualified boundary | Avoids the claim |
| Preserves O3D-03 Option B | No | No, not as completeness proof | Yes | Yes, by withholding claim |
| Requires JQ-01 boundary | No | Yes | Yes | Yes before future use |
| Independent AO/IOJ cross-check | No | No | Yes | Not yet |
| Health/continuity proof | No | Yes, one source | Yes, each source | Required before future use |
| Handles common-mode/blind-spot risk | No | Limited | Explicitly challenged, not eliminated | Avoids overclaim |
| Supports bounded negative conclusion | Invalid | Source-local only | Yes, after qualification | No |
| Current disposition | Reject | Insufficient for project claim | Recommended design direction | Safe interim rule |

## 6. Proposed disposition matrix

The following is a design proposal, not an approved normative classification table.

| Evidence condition | Proposed disposition |
|---|---|
| No AO/IOJ records; boundary, both source attestations, health/continuity, integrity, coverage challenge, reconciliation, and closure all qualified | Eligible for a bounded negative-evidence conclusion; not HPR-02 PASS by itself |
| No records, but operation universe/profile has unknown or unsupported paths | BLOCKED |
| No records, but one source has no valid coverage attestation | BLOCKED |
| No records, but collector start/end, health, continuity, loss, overflow, or restart status is unknown | BLOCKED |
| No records, but source identity, run binding, integrity, or interval binding is unverifiable | BLOCKED |
| No records, but AO and IOJ cover different surfaces/classes or intervals | BLOCKED |
| No records, but a predeclared coverage probe fails to appear in the expected source | BLOCKED; FAIL only if the probe positively establishes prohibited/unauthorized behavior under an approved rule |
| AO has a record and IOJ has none, or vice versa | BLOCKED pending coverage-qualified reconciliation; do not infer absence |
| Any source records a prohibited, unauthorized, unbound, or out-of-scope operation | FAIL |
| Record loss, overflow, truncation, collector crash, late start, early stop, or interval gap | BLOCKED unless positive prohibited-operation evidence independently establishes FAIL |
| Late or post-closure record remains unresolved | BLOCKED under current open JQ-04 semantics |
| Only T0 synthetic records/health are available | Eligible only for synthetic model/validator claims; no host/production negative claim |
| Inventory is complete-empty under O6D-01 | Establishes a declared zero-obligation plan condition only; it does not prove that no operation occurred |

## 7. Operational-usability requirements inherited from JQ-01

The evidence model should remain rigorous without creating unnecessary manual work:

- Reuse compatible, approved catalogue/profile versions, plan templates, source qualifications, and evidence bundles.
- Declare the boundary once in the frozen plan; generate source-specific evidence requests from that declaration rather than asking users to repeat it.
- Automate deterministic checks for version compatibility, boundary equality, interval overlap, missing health segments, sequence gaps, and unresolved records where the evidence format supports those checks.
- Surface only actionable exceptions first: missing source coverage, interval gap, stale profile, unknown path, failed probe, or unresolved late record.
- Explain the consequence and smallest safe next action in plain language.
- Retain detailed provenance and raw evidence for inspection.
- Reuse prior qualification only while exact scope, platform, application, collector, profile, and threat assumptions remain compatible.
- Never let automation generate its own proof of coverage or turn unavailable evidence into PASS.

## 8. Dependencies and open decisions

JQ-02 cannot close independently of the following:

1. **JQ-01 — Operation Discovery Authority:** accepted Option C direction, but catalogue/profile structure, discovery evidence, coverage semantics, and invalidation rules remain to be specified.
2. **JQ-03 — AO/IOJ Reconciliation:** exact identity, matching, multiplicity, ordering, and mismatch semantics remain open.
3. **JQ-04 — Closure and Late Evidence:** closure boundary, delayed records, finalization, and post-closure evidence treatment remain open.
4. **ODR-03 normative adoption:** O3D-03 Option B is architecture direction only; the detailed contract remains incomplete.
5. **O3D-01 tier/capability applicability:** source claims must not exceed the evidence tier or declared capability.
6. **O6D-01 complete-empty inventory:** zero obligations and zero observed operations are distinct concepts and must remain separate.

JQ-02 may define the evidence questions and conservative interim classification now, but must not claim that the dependent contracts are already resolved.

## 9. Owner decision

The Owner selected **Option C — Layered, dual-source, bounded negative-evidence qualification** on 2026-12-29 (Asia/Ho_Chi_Minh). The accepted scope, rationale, interim rule, residual open dependencies, and authorization limits are recorded in `jq02-owner-decision-record-option-c-v0.1.md`.

The selection adopts Option C as the design direction only. Until JQ-01, JQ-03, and JQ-04 are sufficiently specified and qualified, no “no operation occurred” conclusion is permitted. Empty/silent AO or IOJ evidence remains only “zero records observed”; unresolved coverage, health, continuity, integrity, reconciliation, or closure remains BLOCKED.

## 10. Governance and authorization boundary

This package records an Owner-accepted design direction, but is not normative or implementation-ready.

It does not authorize:
- amendment or merge of PR #64;
- schema, validator, runtime, instrumentation, collector, adapter, or test implementation;
- filesystem, fixture, cleanup, migration, or preservation operations;
- T1/T2/T3/T4 execution or qualification;
- changes to Runs #2–#5;
- closure of JQ-01/JQ-02/JQ-03/JQ-04 or ODR-03;
- merge of this or any stacked PR;
- HPR-02 PASS, Phase A approval, Phase B authorization, or release.

ODR-03 remains PARTIALLY ACCEPTED. HPR-02 remains FAIL / BLOCKED; Phase A remains NOT APPROVED; Phase B remains NOT AUTHORIZED.

**Required follow-through:** Complete JQ-03 and JQ-04 specifications, then reconcile all accepted JQ decisions into the normative contract through a separately reviewed documentation change. No implementation authority is granted.
