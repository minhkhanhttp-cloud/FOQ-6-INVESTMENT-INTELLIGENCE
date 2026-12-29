# O3D-03 JQ-01 / JQ-02 / JQ-03 — Cross-Decision Consistency Baseline v0.1

**Status:** Documentation-only consistency baseline for review; non-normative.  
**Parent architecture:** ODR-03 / O3D-03 Option B — typed Action Observation (AO) plus independently collected Independent Operation Journal (IOJ).  
**Decision scope:** Reconcile the accepted design directions and explicit limits recorded in the three JQ Owner decision records/packages.  
**This artifact does not:** amend PR #64, adopt normative semantics, close any JQ/ODR decision, authorize implementation, qualification, tests, merge, cleanup, or release.

## 1. Purpose and evidence basis

This baseline records the common principles, dependencies, and unresolved seams across:

1. `jq01-owner-decision-record-option-c-v0.1.md` and `o3d03-jq01-operation-discovery-authority-owner-decision-package-v0.1.md`;
2. `jq02-owner-decision-record-option-c-v0.1.md` and `o3d03-jq02-negative-evidence-coverage-completeness-owner-decision-package-v0.1.md`;
3. `o3d03-jq03-layered-independent-correlation-owner-decision-package-v0.1.md`.

The decision records are the direct records of Owner selections. The packages contain the associated option analysis and proposed detail. This baseline is a cross-document editorial analysis; it does not create a new Owner decision or silently promote proposed package detail into a normative rule.

The decision identifiers above are used only where the source artifacts explicitly identify them. No additional formal crosswalk is inferred from similar wording or subject matter.

## 2. Current decision and project status snapshot

| Item | Status recorded in source artifacts | Boundary |
|---|---|---|
| O3D-03 Option B | ACCEPTED architecture direction | AO + independently collected IOJ; not a complete normative contract |
| JQ-01 Option C | ACCEPTED design direction, with operational-usability conditions | Does not prove catalogue/profile/discovery/coverage completeness or qualification |
| JQ-02 Option C | ACCEPTED design direction | Interim prohibition on negative conclusions remains controlling |
| JQ-03 Option C | ACCEPTED design direction | Detailed correlation semantics remain proposed/non-normative |
| JQ-04 | OPEN | Closure, late evidence, post-closure records, and finalization unresolved |
| ODR-03 | PARTIALLY ACCEPTED | Not closed by acceptance of JQ-01/02/03 |
| HPR-02 | FAIL / BLOCKED | No PASS inferred from these decisions |
| Phase A | NOT APPROVED | No approval inferred |
| Phase B | NOT AUTHORIZED | No authorization inferred |
| Runs #2–#5 | Preserved / unchanged | No change authorized |

This is a status reconciliation of the cited artifacts, not a new gate decision.

## 3. Consistent architecture and separation of claims

The three decisions are consistent on the following architecture:

- AO and IOJ remain distinct evidence sources; IOJ must be independently collected rather than copied or derived from AO.
- The operation universe, platform discovery, plan applicability, source coverage, source health/continuity, record reconciliation, and interval closure are separate claims.
- A declaration, catalogue entry, platform mapping, source heartbeat, empty output, or correlation result cannot substitute for evidence belonging to another claim.
- Every claim is bounded by the exact plan/run/platform/tier/capability/interval and relevant version references.
- Unknown, unsupported, alternate, indirect, delegated, newly discovered, or unqualified paths cannot be silently treated as covered.
- Missing or uncertain evidence remains BLOCKED. FAIL remains reserved for positive evidence establishing prohibited, unauthorized, unbound, or out-of-scope activity under the existing governing rule.
- A successful intermediate evidence result does not independently establish HPR-02 PASS or any phase/release gate.

The conceptual evidence chain is:

1. governed operation semantics and discovery boundary (JQ-01);
2. frozen-plan applicability and source-specific coverage/health/continuity evidence (JQ-01/JQ-02);
3. independent AO/IOJ record reconciliation (JQ-03);
4. bounded interval closure and late/post-closure evidence disposition (JQ-04);
5. only then, any eligible bounded negative-evidence conclusion may be considered under the still-required qualification and higher-level gates.

This chain is a dependency explanation, not an implementation sequence or authorization.

## 4. JQ-01 ↔ JQ-02 consistency

### 4.1 Shared boundary

JQ-01 Option C establishes the design direction for a governed baseline catalogue, versioned platform discovery profiles, and frozen-plan-bound applicability/coverage attestations. JQ-02 Option C relies on that discovery boundary before any bounded negative claim can be considered.

Therefore:

- JQ-02 cannot independently define or narrow the operation universe to make an empty result appear complete.
- A frozen plan must bind exact catalogue/profile versions and explicit applicability.
- AO and IOJ coverage attestations remain separate and must address the same claimed boundary and interval.
- Unknown or unsupported paths, stale profiles, missing mappings, or unjustified exclusions prevent a completeness claim and remain BLOCKED.

### 4.2 Operational usability

JQ-02 inherits JQ-01's usability constraint: reuse compatible versioned evidence, avoid duplicate declarations, automate deterministic consistency checks where feasible, and surface actionable exceptions. Usability does not permit silent fallback, self-certification, or conversion of missing evidence into PASS.

## 5. JQ-02 ↔ JQ-03 consistency

JQ-02 requires AO/IOJ reconciliation as one prerequisite to any bounded negative conclusion. JQ-03 supplies an accepted design direction for how independent records may be compared without requiring shared operation IDs.

The decisions align on these constraints:

- A shared comparison boundary is distinct from source-local record identity and source-specific provenance.
- AO and IOJ retain independent identities/epochs; one source must not assign, repair, or dictate the other's identity.
- Similar timestamps, payload fragments, or partial fingerprints alone do not establish a match.
- Multiplicity, duplicates/replay, ordering/concurrency, scope mismatch, conflicts, and unknown operations must remain explicit.
- Raw records are preserved; unresolved correlation is not silently collapsed into a match.
- MATCHED means only that a record pair is affirmatively correlated within the same boundary. It is eligible for further authorization/scope validation, not PASS.
- NO_RECORD_OBSERVED is a raw observation only. It cannot support a negative conclusion under the JQ-02 interim rule.

JQ-03's proposed outcome labels are descriptive design vocabulary only. They are not adopted here as normative diagnostics, schemas, validator outcomes, or new FAIL conditions.

## 6. JQ-01 ↔ JQ-03 consistency

JQ-03's shared boundary references the frozen plan, catalogue/profile versions, platform/build, application/runtime, tier/capability, run/test/fixture context where applicable, and observation interval. It separately retains source identity and source epoch as source-specific provenance.

This is consistent with JQ-01's separate source coverage attestations: common boundary facts must align, while AO and IOJ source identities must remain distinct. Source identity/source epoch must not be forced to equal across the two sources merely to create a shared boundary key.

JQ-03 correlation cannot repair an incomplete JQ-01 discovery profile or prove that a source covers an operation class/path. A MATCHED pair does not establish operation-universe completeness or source health.

## 7. JQ-04 dependency — unresolved hard stop

All three decision tracks leave JQ-04 OPEN or explicitly depend on its closure semantics. The unresolved topics include:

- exact interval start/end and closure boundaries;
- collector shutdown and final drain semantics;
- delayed, buffered, reordered, or late-arriving evidence;
- records discovered after an apparent closure;
- post-closure operations/evidence;
- finalization, immutability, reopening, and treatment of evidence arriving after finalization.

Until JQ-04 is sufficiently specified, reviewed, and qualified for the claimed scope, unresolved late evidence or closure state prevents final negative-evidence closure and remains BLOCKED. Neither JQ-02 nor JQ-03 may invent a closure rule or infer that an interval is final.

## 8. Outcome and terminology guardrails

The following distinctions must remain intact in any future consolidation:

| Term / observation | What it may establish | What it does not establish |
|---|---|---|
| Zero records / NO_RECORD_OBSERVED | A source returned no matching record | Source health, coverage, universe completeness, or no operation |
| Source active / heartbeat present | A bounded health observation, if attributable and qualified | Complete coverage or absence of operations |
| Coverage attestation | A source-specific bounded coverage claim | The other source's coverage or universal discovery completeness |
| Catalogue/profile entry | Governed semantics or documented platform mapping | Actual source observation capability |
| MATCHED | Supported AO/IOJ correlation within the same boundary | Authorization, coverage completeness, or PASS |
| AO_ONLY / IOJ_ONLY | An unmatched record relationship | Automatic FAIL solely from mismatch/absence |
| BLOCKED | Required evidence is missing, uncertain, incomplete, or unresolved | Positive proof of prohibited activity |
| FAIL | Positive evidence establishes prohibited, unauthorized, unbound, or out-of-scope activity | A disposition based only on silence or uncertainty |
| Bounded negative conclusion | Only a conclusion within a fully specified, reviewed, qualified, closed boundary | HPR-02 PASS or release approval by itself |

Any future normative table must preserve the source decisions' distinction between raw observation, technical reconciliation, evidence qualification, authorization, and project-level gate disposition.

## 9. Editorial seam identified for later cleanup

The JQ-01 option-analysis package retains historical language in Section 11 stating that the package “does not amend ODR-03 or make JQ-01 binding,” while its header, Section 13, and separate Owner Decision Record state that JQ-01 Option C is Owner-accepted. The safest reading is that the accepted Owner design direction is recorded, while normative contract adoption and implementation remain unauthorized. However, the phrase “make JQ-01 binding” is ambiguous when read without that context.

This is an editorial ambiguity, not grounds to negate the separately recorded Owner decision. A later documentation-only revision should clarify the distinction explicitly:
- Owner acceptance of the Option C design direction is recorded;
- the detailed proposal is not thereby normative or qualified;
- no implementation, qualification, test, merge, or release authority is granted.

No edit to the JQ-01 package is made by this baseline.

## 10. Open items not resolved by this baseline

The following remain open and must not be supplied by inference or implementation defaults:

- JQ-01: catalogue ownership and change authority; operation vocabulary; platform discovery methods and blind spots; profile structure/version compatibility; source coverage attestation semantics; invalidation/impact rules; independent review and adversarial qualification; platform-specific support boundaries.
- JQ-02: detailed health/continuity/loss/overflow evidence; exact coverage challenge requirements; qualified negative-evidence acceptance criteria; compatibility and reuse/invalidation semantics.
- JQ-03: event vocabulary/versioning; required/optional correlation attributes; governed actor/target/effect equivalence; source-local ID/epoch/sequence/replay semantics; clock uncertainty; multiplicity and aggregate/split mapping; correlation algorithm/thresholds/tie handling; final diagnostics/schema/validator mapping.
- JQ-04: closure, late/post-closure evidence, finalization, and reopening semantics.
- Cross-cutting: normative adoption path, exact PR #64 impact, and the evidence required for any future qualification or gate transition.

No algorithm, threshold, normalization/canonicalization, clock mechanism, schema, diagnostic code, collector, runtime, test, or qualification criterion is selected by this document.

## 11. Authorization and non-effect

This baseline is a documentation-only consistency aid. It does not:

- amend, replace, or normatively adopt PR #64 or any existing contract;
- alter any Owner decision or create a new decision;
- close JQ-01, JQ-02, JQ-03, JQ-04, or ODR-03;
- authorize schema, validator, runtime, instrumentation, collector, adapter, workflow, installer, or test implementation;
- authorize filesystem, fixture, cleanup, migration, preservation, or user-data operations;
- authorize T0/T1/T2/T3/T4 execution or qualification;
- authorize changes to Runs #2–#5;
- authorize merge of this or any stacked PR;
- establish HPR-02 PASS, Phase A approval, Phase B authorization, or release.

**Status remains:** JQ-01/02/03 ACCEPTED as design directions only; JQ-04 OPEN; ODR-03 PARTIALLY ACCEPTED; HPR-02 FAIL / BLOCKED; Phase A NOT APPROVED; Phase B NOT AUTHORIZED; Runs #2–#5 unchanged.

## 12. Provenance

Prepared by cross-reading the exact JQ-01, JQ-02, and JQ-03 package/decision-record artifacts identified in Section 1 on 2026-12-29 (Asia/Ho_Chi_Minh). This is an editorial consistency analysis of those repository records and the Owner decisions they transcribe. It is not independent evidence of an external identity-verification process and does not supersede the source artifacts.
