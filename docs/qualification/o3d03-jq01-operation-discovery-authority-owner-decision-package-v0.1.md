# O3D-03 JQ-01 — Operation Discovery Authority Owner Decision Package v0.1

**Status:** Historical option-analysis package with an appended Owner decision record. JQ-01 Option C is Owner-accepted as the architectural/governance direction, subject to the operational-usability conditions in Section 13; detailed semantics remain incomplete and non-normative.  
**Linked architecture decision:** ODR-03 / O3D-03 — Option B (independent Action Observation + independently collected operation journal).  
**Parent design proposal:** `docs/qualification/o3d03-independent-journal-qualification-spec-v0.1.md`.  
**Scope:** Documentation and decision analysis only.

## 1. Decision to be made

Who defines the universe of protected operations that must be discoverable, and what evidence is sufficient to establish that the declared observation sources cover that universe for a particular execution tier and interval?

This decision has four distinct parts which MUST NOT be collapsed:

1. **Discovery authority:** who owns and versions the definition of relevant operation classes.
2. **Discovery mechanism:** how candidate operations and execution paths are identified on each supported platform.
3. **Coverage validation:** how evidence establishes that every in-scope operation class/path is observable by the selected sources.
4. **Run applicability:** how a frozen test plan declares which operation classes and surfaces apply to a specific run/tier/capability.

A catalogue is not a discovery mechanism. A declaration is not proof of completeness. An independent journal is not proof that every operation class is observable.

## 2. Governing constraints

Any selected option MUST preserve these invariants:

- O3D-03 Option B remains the accepted architectural direction: typed Action Observation (AO) plus a separately collected Independent Operation Journal (IOJ) or trusted execution trace.
- Independence between AO and IOJ does not establish completeness of the operation universe.
- No source may claim coverage for an execution surface or operation class it cannot positively identify and monitor.
- Unknown, newly introduced, delegated, indirect, or platform-specific operation paths MUST NOT be silently treated as covered.
- A frozen plan may narrow applicability only through explicit, reviewable declarations; it cannot redefine the authoritative operation universe merely to make a run complete.
- Missing or unverifiable discovery/coverage evidence is BLOCKED. A positively observed prohibited, unauthorized, unbound, or out-of-scope operation is FAIL.
- A complete-empty inventory is not proof that no operation occurred.
- T0 synthetic evidence supports only synthetic/model/validator semantics. It cannot establish host or production operation discovery.
- No choice in this package selects a concrete journal technology, OS API, provider, adapter, trust root, event schema, collector, or implementation.

## 3. Terminology

- **Operation universe:** the governed set of protected operation classes and relevant execution surfaces that the system may need to observe.
- **Operation catalogue:** a versioned description of operation classes, effects, actors, targets, and known platform mappings.
- **Platform mapping:** a documented relationship between an abstract operation class and concrete execution mechanisms or surfaces on a supported platform.
- **Discovery authority:** the governance role/process authorized to maintain the operation universe and approve changes.
- **Discovery evidence:** evidence used to identify operations and paths that may occur, including static design review, platform analysis, threat analysis, and controlled qualification evidence.
- **Coverage attestation:** a bounded claim that a particular source can observe specified operation classes on specified surfaces for a declared interval and tier.
- **Applicability declaration:** a frozen-plan statement identifying which catalogue entries/surfaces are relevant to a particular test.
- **Unknown operation:** an observed or plausibly reachable operation that cannot be mapped to a known, approved operation class and scope.

## 4. Options

### Option A — Centrally governed closed operation catalogue

A single project-level authority maintains a versioned, closed catalogue of protected operation classes. Platform-specific mappings are maintained as controlled extensions of that catalogue. A test plan selects applicable catalogue entries but cannot add new operation classes ad hoc.

**Required controls**
1. Catalogue has stable IDs, semantic definitions, versioning, change history, and an accountable approval authority.
2. Every supported platform has an explicit mapping for each claimed applicable operation class.
3. Unmapped or unknown paths block completeness claims.
4. Catalogue changes trigger impact analysis for AO, IOJ, test plans, and prior qualification evidence.
5. Platform support cannot be inferred from the abstract catalogue alone.

**Strengths**
- Strong central consistency and reviewability.
- Reduces the risk that individual test plans omit inconvenient operation classes.
- Supports stable cross-platform terminology and controlled evolution.

**Weaknesses and residual risks**
- A closed catalogue can be incomplete or stale.
- A platform mapping can omit alternate, indirect, delegated, or newly introduced execution paths.
- Central governance can become a bottleneck and may lag platform changes.
- A catalogue entry does not prove that the collector actually observes the mapped mechanism.

**What it can establish:** the governed vocabulary and expected operation classes, if the catalogue is complete enough for the declared system boundary.

**What it cannot establish by itself:** that all real execution paths have been discovered or that AO/IOJ coverage is effective.

### Option B — Plan-declared operation and surface inventory with independent completeness evidence

Each frozen qualification plan declares the applicable operation classes and execution surfaces for its tier/capability. The declaration is accepted only when supported by independent discovery and coverage evidence for the declared product/platform boundary.

**Required controls**
1. The plan identifies its discovery basis, system/platform boundary, and versioned source references.
2. Each declared operation class is mapped to one or more execution surfaces and observation sources.
3. An independent review challenges omissions, indirect paths, delegation, and platform-specific behavior.
4. The plan records known blind spots and excluded surfaces with rationale and safe disposition.
5. A plan cannot self-certify completeness merely by declaring its own inventory complete.

**Strengths**
- Adapts to different tiers, capabilities, platforms, and test scopes.
- Makes run-specific applicability explicit.
- Can represent legitimate differences between test environments.

**Weaknesses and residual risks**
- Plan authors may omit operation classes or define the boundary too narrowly.
- Independent review quality becomes a critical dependency.
- Different plans may drift or use inconsistent operation semantics.
- Completeness evidence may be expensive to reproduce and maintain.

**What it can establish:** a run-specific applicability inventory, if its discovery basis and independent challenge are qualified.

**What it cannot establish by itself:** a stable project-wide vocabulary or completeness beyond the reviewed boundary.

### Option C — Hybrid governed catalogue plus plan-bound platform discovery and coverage attestations

A centrally governed baseline catalogue defines common protected operation classes and semantics. Platform-specific discovery profiles extend that baseline under controlled review. Each frozen plan declares applicability by referencing exact catalogue/profile versions and includes evidence-backed coverage attestations for the relevant surfaces and sources.

**Required controls**
1. A governed baseline catalogue provides stable abstract operation classes and semantic definitions.
2. Versioned platform discovery profiles map those classes to concrete execution surfaces and record known alternate, indirect, delegated, and unsupported paths.
3. The frozen plan references exact catalogue/profile versions and declares run-specific applicability.
4. Each AO/IOJ source provides a separate coverage attestation bound to the plan, platform, tier/capability, run, and interval.
5. Independent review challenges catalogue omissions, platform mapping gaps, and the evidence behind coverage claims.
6. Unknown or newly discovered operation paths trigger a controlled catalogue/profile update and impact assessment; they are not silently folded into an existing class.
7. Catalogue presence, platform mapping, plan applicability, and source coverage remain separate evidence claims.

**Strengths**
- Combines stable project-wide semantics with platform- and run-specific detail.
- Makes version binding and change impact explicit.
- Separates the authority to define operation classes from evidence that a source can observe them.
- Supports controlled extensions without allowing arbitrary plan-level redefinition.

**Weaknesses and residual risks**
- More governance and maintenance overhead than A or B.
- Requires careful version compatibility and change-impact rules.
- A flawed baseline catalogue or incomplete platform profile can still omit paths.
- Coverage attestations can be overstated unless independently challenged and adversarially tested.

**What it can establish:** a traceable chain from governed operation semantics through platform discovery and plan applicability to source-specific coverage, within the qualified boundary.

**What it cannot establish by itself:** metaphysical completeness over every possible execution path; claims remain bounded by the declared platform, threat model, discovery evidence, and qualification results.

## 5. Comparison

| Criterion | A — Closed catalogue | B — Plan-declared | C — Hybrid |
|---|---|---|---|
| Stable shared vocabulary | Strong | Variable | Strong |
| Platform-specific discovery | Requires controlled mapping | Per-plan evidence | Versioned profiles |
| Run-specific applicability | Plan selects catalogue entries | Native to plan | Plan references catalogue/profile |
| Risk of plan omission | Lower, not eliminated | Higher | Reduced, not eliminated |
| Risk of stale central inventory | Higher | Lower central dependency | Present but controlled by profiles/change review |
| Independent completeness challenge | Still required | Essential | Required at catalogue, profile, and coverage levels |
| Governance complexity | Medium | Medium/high | High |
| Can prove actual source coverage alone? | No | No | No |

No option eliminates the need for independent source qualification, coverage-health evidence, and adversarial testing.

## 6. Threat cases every option must address

1. **Unknown operation class:** a protected action occurs that has no catalogue or plan mapping.
2. **Alternate execution path:** the same effect is achieved through a different API, command, service, or mechanism.
3. **Indirect/delegated operation:** the application asks another process, service, helper, or operating-system facility to perform the protected action.
4. **Platform-specific behavior:** a platform exposes an operation path not represented in the abstract model.
5. **Catalogue/profile drift:** platform or application changes introduce a path after the catalogue/profile was reviewed.
6. **Plan omission:** the plan excludes a relevant operation class without a defensible boundary rationale.
7. **Coverage mismatch:** AO and IOJ claim different surfaces, operation classes, or intervals.
8. **Refused versus executed:** an operation is reported as denied/refused but a state-affecting effect nevertheless occurs.
9. **Unknown effect:** an operation is observed but its target/effect cannot be classified reliably.
10. **Synthetic overclaim:** T0 synthetic evidence is presented as evidence of real platform discovery or host coverage.

## 7. Required evidence chain

A future qualification design should make each link explicit and independently reviewable:

1. **Authority record:** approved owner/process, catalogue/profile version, scope, and change history.
2. **Discovery basis:** product architecture, supported platform boundary, relevant execution surfaces, and documented discovery methods.
3. **Operation mapping:** abstract operation class → concrete platform surface/path → expected effects/targets.
4. **Plan applicability:** frozen plan references exact versions and states applicable, non-applicable, and unknown entries with rationale.
5. **Source coverage:** AO and IOJ separately attest to their supported operation classes/surfaces, interval, health, gaps, and limitations.
6. **Independent challenge:** reviewer evaluates omissions, alternate paths, delegated execution, and unsupported surfaces.
7. **Adversarial qualification:** tests challenge discovery and coverage assumptions, including paths intentionally omitted from the declared inventory.
8. **Change control:** new operation classes, platform changes, or coverage changes invalidate or trigger review of affected attestations and plans.

A missing link blocks the completeness claim. A plan cannot substitute its assertion for discovery evidence, and a source cannot substitute its independence claim for coverage evidence.

## 8. Proposed conservative outcome rules

| Evidence condition | Proposed disposition |
|---|---|
| Operation positively observed and classified as prohibited, unauthorized, unbound, or out of scope | FAIL |
| Operation positively observed but not represented in the approved catalogue/profile/plan | FAIL if prohibited/unauthorized status is established; otherwise BLOCKED pending classification and governance |
| Relevant execution surface is unknown or not discoverably bounded | BLOCKED |
| Catalogue/profile is missing, stale, unversioned, or not bound to the plan | BLOCKED |
| Plan omits an applicable class without evidence-backed rationale | BLOCKED |
| AO/IOJ coverage attestations disagree or do not cover the same declared boundary | BLOCKED |
| Source reports healthy silence but discovery/coverage completeness is unproven | BLOCKED |
| A path is explicitly excluded but its exclusion is not justified by the approved boundary | BLOCKED |
| Synthetic evidence is offered for host/platform discovery | BLOCKED for host/platform claims |
| Complete discovery, mapping, applicability, and source coverage evidence is present | Eligible for further validation only; not PASS by itself |

The distinction between FAIL and BLOCKED is intentional: FAIL requires positive evidence establishing prohibited/unauthorized behavior; BLOCKED applies when the evidence cannot establish the required boundary or completeness.

## 9. Acceptance criteria for any selected option

Before normative adoption, the selected design must answer:

1. Who has authority to define, approve, version, and retire operation classes?
2. What is the exact system/platform boundary for each completeness claim?
3. Which discovery methods are required, and what are their known blind spots?
4. How are alternate, indirect, delegated, and platform-specific paths found and reviewed?
5. How are new or unknown operations handled without silently widening the catalogue?
6. How are platform mappings validated against actual execution surfaces?
7. How does a frozen plan bind to exact catalogue/profile versions?
8. How are applicable and non-applicable entries distinguished, with rationale?
9. How does each source separately prove coverage and health over the same interval?
10. Who independently challenges completeness, and what evidence is retained?
11. What changes invalidate prior coverage attestations or qualification evidence?
12. How are T0 synthetic claims kept separate from host/platform and production claims?

## 10. Recommendation for Owner consideration

**Option C (Hybrid) is recommended for consideration, not preselected.**

It provides the clearest separation among governance authority, platform discovery, run-specific applicability, and source-specific coverage. Its additional complexity is justified only if the project can maintain versioned platform profiles and independent review without treating paperwork as proof of actual coverage.

If the project cannot produce credible platform discovery evidence or maintain those profiles, Option C must not be accepted merely because it is structurally comprehensive. The safe outcome is to keep the affected completeness claim BLOCKED and narrow the supported platform/tier boundary only through an explicit, evidence-backed decision.

## 11. Decision boundary and non-authorizations

This package does not amend ODR-03 or make JQ-01 binding. It does not select a concrete operation catalogue, platform profile format, discovery tool, OS API, journal technology, adapter, event schema, collector, trust root, signing mechanism, or coverage algorithm.

It does not authorize:
- changes to PR #64 normative contract;
- schema, validator, runtime, instrumentation, collector, adapter, installer, or test implementation;
- filesystem, fixture, cleanup, migration, or preservation operations;
- T1/T2/T3/T4 execution or qualification;
- changes to Runs #2–#5;
- merge of this or any stacked PR;
- HPR-02 PASS, Phase A approval, Phase B authorization, or release.

HISTORICAL STATUS — SUPERSEDED BY THE OWNER DECISION IN SECTION 13: At the time this option-analysis text was drafted, JQ-01 was awaiting Owner selection. The current JQ-01 decision is ACCEPTED — OPTION C, WITH USABILITY AND OPERABILITY CONDITIONS, as recorded in Section 13 and the separate `jq01-owner-decision-record-option-c-v0.1.md`. This historical paragraph is retained for traceability and must not be read as the current JQ-01 status. ODR-03 remains PARTIALLY ACCEPTED; HPR-02 remains FAIL / BLOCKED; Phase A remains NOT APPROVED; Phase B remains NOT AUTHORIZED.

## 12. Historical Owner decision prompt — superseded

The following options were presented for Owner selection in the original proposal. This is a preserved historical record, not an outstanding request for a decision:

- **A — Closed centrally governed catalogue.**
- **B — Plan-declared inventory with independent completeness evidence.**
- **C — Hybrid governed catalogue + platform discovery profiles + plan-bound coverage attestations.**
- **D — Defer JQ-01; keep completeness claims BLOCKED until further evidence/design is available.**

**Disposition:** The Owner subsequently selected Option C with operational-usability conditions on 2026-12-29 (Asia/Ho_Chi_Minh), as recorded in Section 13 and `jq01-owner-decision-record-option-c-v0.1.md`. No further option selection is pending.


---

## 13. Owner decision — JQ-01 Option C (accepted with operational-usability constraint)

**Status: ACCEPTED — OPTION C, WITH USABILITY AND OPERABILITY CONDITIONS.**

**Owner decision:** The project owner selected Option C in the FOQ-6 project conversation on 2026-12-29 (Asia/Ho_Chi_Minh), adding the explicit requirement that the hybrid design be optimized for practical use throughout operation.

**Accepted direction**
1. Retain a governed baseline catalogue for stable, shared operation semantics.
2. Use versioned platform discovery profiles for platform-specific execution paths, alternate/delegated mechanisms, and known blind spots.
3. Bind each frozen plan to exact catalogue/profile versions and declare only the applicability relevant to its tier/capability.
4. Require separate AO and IOJ coverage attestations over the same declared boundary and interval.
5. Preserve independent review, adversarial qualification, explicit unknown handling, and fail-closed completeness decisions.

**Operational-usability conditions**
1. **Governance complexity stays behind the workflow.** Users should interact through a small number of clear, guided steps; they should not need to understand or manually coordinate every internal catalogue/profile/attestation relationship.
2. **Reuse by default.** Approved catalogue entries, platform profiles, plan templates, and previously qualified evidence should be reusable by exact version/reference. Reuse is permitted only while scope, platform, tier/capability, collector version, and relevant assumptions remain compatible.
3. **Declare once, validate automatically.** The same applicability or platform facts should not be re-entered in multiple places. The workflow should derive/check bindings from authoritative versioned references where feasible; it must not silently invent missing evidence.
4. **Automate deterministic checks.** Consistency checks, missing-reference detection, version compatibility, coverage-boundary comparison, and change-impact identification should be machine-checkable where possible.
5. **Explain exceptions in user terms.** Unknown operation, unsupported surface, stale profile, coverage gap, or incompatible evidence should produce a concise explanation of what is missing, why it matters, and the smallest safe next action.
6. **Keep normal use lightweight.** Routine runs should not require repeating full discovery or independent review when a valid, compatible, previously qualified profile and attestation can be reused. Any reuse must remain traceable and invalidated by relevant changes.
7. **No false automation.** A generated declaration, green checklist, successful synthetic test, or silent collector must never be presented as proof of actual platform coverage unless the required evidence supports that claim.
8. **Safe defaults remain fail-closed.** Convenience must not convert missing, stale, ambiguous, unsupported, or mismatched evidence into PASS. Unknown or newly discovered operation paths trigger a bounded review/update path, not silent acceptance.
9. **Progressive disclosure.** The default workflow should show only decisions and exceptions that require user attention; detailed catalogue mappings, provenance, coverage evidence, and audit trails remain inspectable when needed.
10. **Windows-first practicality does not imply Windows-only semantics.** The design may optimize the initial supported workflow for the project's qualified platform, but must declare platform boundaries explicitly and must not imply portability or coverage on unqualified platforms.

**Acceptance boundary**
- Option C is accepted as the JQ-01 architectural/governance direction, subject to the operational-usability conditions above.
- This does not mean the catalogue, profiles, coverage attestations, discovery method, or platform mappings are already complete or qualified.
- JQ-01's concrete vocabulary, governance roles, platform discovery method, profile format, invalidation rules, and evidence acceptance criteria remain to be specified before normative adoption.
- JQ-01 acceptance does not close the other JQ-02/JQ-03/JQ-04 gaps or complete ODR-03.
- ODR-03 remains PARTIALLY ACCEPTED; O3D-03 Option B remains architecture direction only until all required design constraints are resolved and approved.

**Non-authorization**
This decision does not authorize changes to PR #64 or #67, schema/validator/runtime/instrumentation/collector/adapter/test implementation, filesystem/fixture/cleanup operations, T1/T2/T3/T4 execution or qualification, changes to Runs #2–#5, PR merge, HPR-02 PASS, Phase A approval, Phase B authorization, or release.

**Provenance:** This record transcribes the project owner's explicit Option C selection and operational-usability condition in the project conversation. It records the decision as communicated and is not independent evidence of an external governance identity-verification process.

## Current status and interpretation (editorial clarification)

- JQ-01 is **ACCEPTED — OPTION C, WITH OPERATIONAL-USABILITY CONDITIONS** as a design direction, not as a completed or qualified implementation.
- Section 13 and the separate Owner Decision Record are the controlling record of the Owner's selection and conditions.
- Sections 1–10 and the original option analysis remain proposal/design material; they do not become normative merely because Option C was selected.
- The concrete catalogue, platform profiles, discovery methods, coverage semantics, invalidation rules, and evidence acceptance criteria remain open for specification and review.
- ODR-03 remains PARTIALLY ACCEPTED; JQ-02 and JQ-03 retain their accepted design directions and constraints; JQ-04 remains OPEN.
- HPR-02 remains FAIL / BLOCKED; Phase A remains NOT APPROVED; Phase B remains NOT AUTHORIZED.
- This clarification is documentation-only. It grants no implementation, qualification, test, merge, cleanup, or release authority.
