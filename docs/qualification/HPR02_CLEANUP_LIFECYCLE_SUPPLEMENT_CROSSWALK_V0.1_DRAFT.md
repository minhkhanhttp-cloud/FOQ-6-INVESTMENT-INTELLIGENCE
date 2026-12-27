# HPR-02 Cleanup Lifecycle Supplement — Source, Conflict and Compatibility Crosswalk v0.1 DRAFT

**Status:** DRAFT / NON-NORMATIVE / OWNER REVIEW REQUIRED  
**Companion draft:** \`HPR02_CLEANUP_LIFECYCLE_SUPPLEMENT_V0.1_DRAFT.md\`  
**Authority architecture:** O3D-02 Option B selected by owner; clause text is not yet approved.  
**Purpose:** trace PR #69 proposals to candidate supplement clauses, identify PR #64 source intersections, map CLAV tests, and prevent accidental normative adoption.

## 1. Pinned revisions

This crosswalk is based on the exact source set listed below. Any source-head change requires re-fetching and compatibility review before this crosswalk is relied upon.

| ID | Source | Revision |
|---|---|---|
| S64-HPR | PR #64 HPR-02 Independent Qualification Contract v0.1 | commit \`e29653930b2f9740bdf746e7f38db4ff33fe8f08\`; blob \`ba116c3d0ba8434a98e8bbafb1fdbf41397de0f7\` |
| S64-DATA | PR #64 Install/Upgrade/Uninstall Data Safety Contract v0.1 | blob \`d96ef8766cbb492e501d0a628b6672615b21f4ce\` |
| S64-SCHEMA | PR #64 Qualification Evidence Schema Specification v0.1 | blob \`7de1c293125001f684e19b932fa06339d8169df0\` |
| S64-PLAN | PR #64 Update Lifecycle Qualification Plan v0.1 | blob \`292ead8374b54ad3af8b17f0f515af49d9d921df\` |
| S64-HARNESS | PR #64 Update Qualification Harness Design v0.1 | blob \`e80e3e9eea8b957cba44b5ef3687d87732edd205\` |
| S64-ROLLBACK | PR #64 Update/Rollback Lifecycle Contract v0.1 | blob \`60a7311a51ca8709068f6744f73511a1bf7340b5\` |
| S64-PROFILE | PR #64 Dual Security Profile Architecture Decision v0.1 | blob \`9b811e46bbac314758ffea73dee5d476ecd5dfee\` |
| S64-TRUST | PR #64 Machine Trust Root and Anti-Rollback Decision Memo v0.1 | blob \`34b2ed161eea6a8f97ed19476c1610ae7724a37f\` |
| S64-PROVISION | PR #64 Provisioning Trust Model and Windows Support Matrix v0.1 | blob \`991190fd45e3a4bc6d947a199a25994a8e6d251b\` |
| S69-CLAV | PR #69 Cleanup Lifecycle Adversarial Validation v0.1 | commit \`91b11b898ac0ef202d4f8d9c9f1b9ee780366fbd\`; blob \`c2954a7bab5d14c6961a63ac41f730fc82296d3a\` |
| ODR-REG | PR #76 Owner Decision Register v0.1 | commit \`16cadf223a2759039277b673c711dc13dd4961c1\`; blob \`0a598cd91526776318bca8faae3a77c409b5bb2f\` |
| O3D-01 | PR #142 O3D-01 Option C owner decision record | commit \`0670fdb44c07e5a8d42a88329b288a1a051b3335\` |
| O3D-02 | PR #143 O3D-02 authority/precedence package | commit \`9895693a0403551b0414bb2e9b668b8e8058cf08\` |

The PR #64 contract-set source branch is a contract-freeze candidate. Several documents in that set describe themselves as design proposals/specifications and explicitly withhold implementation or qualification authorization. This crosswalk does not upgrade their individual status.

## 2. Authority boundary summary

| Source | What it controls or contributes | What it does not establish |
|---|---|---|
| S64-HPR | HPR-02 parent-directory replacement race, deterministic sequence, focused PASS/FAIL/BLOCKED, fixture constraints, required evidence and release gates | General cleanup lifecycle semantics beyond its stated focus; HPR-03/04/05/07 etc. |
| S64-DATA | Data/host preservation priority; stop and preserve when ownership/scope/safety uncertain; no broad or guessed cleanup | Executable cleanup mechanism or permission to delete data |
| S64-SCHEMA | Proposed evidence record/schema semantics, immutable plan references, test requirement classification, cleanup policy default preserve | Executable schema/validator, proof of durable storage, or implementation authorization |
| S64-PLAN | Lifecycle qualification phases, disposable fixture requirements, test tiers, preserve evidence and block unsafe continuation | Actual platform behavior absent execution at the declared tier |
| S64-HARNESS | Isolation, least privilege, fixture ownership verification, evidence before cleanup, fail-closed classification | Runtime or cleanup implementation; T0/T1 proof of T2/T3 properties |
| S64-ROLLBACK | Update/rollback safety and explicit lifecycle states; cleanup is separate and conservative | Permission to remove user data, recovery material or evidence |
| S64-PROFILE / S64-TRUST / S64-PROVISION | Trust, freshness, provisioning/recovery authority and profile boundaries | A general cleanup action registry or proof of operation-observation completeness |
| S69-CLAV | Proposed CLI-INV cross-record invariants and synthetic CLAV adversarial cases | Normative authority over PR #64; proof PR #67 enforces the rules |
| PR #67 | Machine-readable implementation/validator/test artifacts | Source of normative requirements |
| ODR register / decision packages | Open choices, trade-offs, owner decisions | Runtime contract clauses unless separately adopted |

## 3. CLI-INV to candidate supplement clause mapping

All candidate mappings below are **PROPOSED**. They are not adoption of CLI-INV by reference. The exact normative text, applicability and result disposition must be approved clause by clause.

| PR #69 invariant | Proposal meaning in PR #69 | Candidate clause(s) | PR #64 intersection | Open dependency / qualification |
|---|---|---|---|---|
| CLI-INV-01 | One effective authorized/refused decision per decision ID; both is FAIL, neither is BLOCKED | CLS-02 | S64-SCHEMA run/test plan and event records; S64-HARNESS fail-closed classification | Scope only to declared cleanup-decision obligations. O3D-01 complete-empty means no fabricated decision is required when no obligation applies. ODR-03 and ODR-08 remain open. |
| CLI-INV-02 | A refused decision has no attributed cleanup action; violation FAIL | CLS-03 | S64-DATA uncertain ownership/safety stops operation; S64-HARNESS ownership verifier | Needs complete operation discovery and trustworthy attribution under ODR-03. |
| CLI-INV-03 | Authorized action is within exact declared scope; out-of-scope action FAIL | CLS-03, CLS-09 | S64-DATA positively established ownership/scope; S64-HARNESS rejects broad patterns and ambiguous identities | ODR-05 scope serialization/digest is open. No pathname or scope normalization behavior may be inferred here. |
| CLI-INV-04 | Every required fixture has valid before/after evidence; missing/unknown BLOCKED, mismatch FAIL | CLS-04, CLS-10 | S64-HPR requires sentinel unchanged and independent identity; S64-PLAN fixture/sentinel design; S64-SCHEMA fixture IDs | ODR-01 preservation event/proof and ODR-09 mutable fixture expected changes are open. |
| CLI-INV-05 | Preservation claim needs provenance and digest verification; unverifiable BLOCKED, contradictory FAIL | CLS-04 | S64-HPR requires independently reviewable structured evidence and sentinel hash; S64-SCHEMA artifact/run identity | Digest does not prove provenance, authenticity, completeness or durability. ODR-01/02 remain open. |
| CLI-INV-06 | Evidence flush and manifest verification complete before finalization; incomplete BLOCKED, ordering violation FAIL | CLS-05, CLS-06 | S64-HARNESS says evidence is flushed/validated before teardown; S64-SCHEMA run manifest/evidence records | ODR-02 durability tiers, ODR-04 canonicalization and ODR-07 terminality remain open. |
| CLI-INV-07 | Finalization references complete, internally consistent evidence set; absent/incomplete BLOCKED, conflicting FAIL | CLS-06, CLS-12 | S64-SCHEMA immutable plan/manifest and required-test aggregation | ODR-04/06/07 unresolved; no finalization receipt schema is selected. |
| CLI-INV-08 | No dispositive lifecycle mutation follows finalization; violation FAIL | CLS-07 | S64-SCHEMA manifest immutable after first test action except separately appended lifecycle event | Potential semantic boundary must be reconciled: append-only lifecycle events vs terminal finalization. ODR-07 must decide which records may follow. |
| CLI-INV-09 | All records share run identity and valid causal references; cross-run/dangling references FAIL | CLS-01 | S64-SCHEMA opaque IDs, same-run references and immutable plan digest | Exact causal sequence/cardinality and typed reference registry need design review; ODR-03/04. |
| CLI-INV-10 | Unknown/omitted/malformed/unrecognized safety-critical values never default PASS; BLOCKED/FAIL based on evidence | CLS-08, CLS-12 | S64-HPR distinguishes FAIL from BLOCKED; S64-HARNESS fail-closed; S64-SCHEMA explicit required fields | Per-field missing vs contradictory outcomes and enum registry need approved schemas; ODR-03/04/06. |

## 4. CLAV-01..25 candidate acceptance mapping

The CLAV catalogue remains test design, not normative prose. A CLAV test is required only if an approved acceptance matrix says so. Expected dispositions below preserve PR #69's proposed values; any difference must be explicitly reconciled before adoption.

| CLAV | PR #69 adversarial case (condensed) | Proposed clause mapping | PR #69 expected | Review note |
|---|---|---|---|---|
| 01 | Authorized decision; matching before/after fixture evidence; complete closure | CLS-02/04/05/06 | PASS eligible | PASS eligibility only; all other required tests/clauses still apply. |
| 02 | Refused decision; no action; valid fixture evidence; cleanup optional | CLS-02/03/04 | PASS eligible | Must be scoped to an applicable declared decision; refusal is not preservation proof. |
| 03 | Both authorized and refused for same decision ID | CLS-02 | FAIL | Effective-decision semantics depend on ODR-08. |
| 04 | Neither decision when cleanup disposition is required | CLS-02 | BLOCKED | Not applicable to O3D-01 complete-empty plans with no cleanup obligation. |
| 05 | Refused decision followed by attributed cleanup action | CLS-03 | FAIL | Depends on operation attribution/completeness (ODR-03). |
| 06 | Authorized action targets undeclared protected fixture | CLS-03/09 | FAIL | Depends on inventory and exact scope model (ODR-05). |
| 07 | Preservation event but after-sentinel capture absent | CLS-04 | BLOCKED | Whether event is mandatory depends on ODR-01; missing required proof remains BLOCKED. |
| 08 | Before/after digest differs | CLS-04 | FAIL | For immutable/observe-only fixture; mutable expected-change semantics remain ODR-09. |
| 09 | Before/after byte length differs | CLS-04 | FAIL | Same fixture-class qualification as CLAV-08. |
| 10 | Digest matches but capture provenance absent/unverifiable | CLS-04 | BLOCKED | Digest alone is not provenance. |
| 11 | Fixture evidence references another run ID | CLS-01/04 | FAIL | Cross-run evidence cannot satisfy the run's obligation. |
| 12 | Evidence write but no flush completion | CLS-05 | BLOCKED | Actual flush semantics depend on ODR-02. |
| 13 | Flush complete but manifest checksum fails | CLS-05/06 | FAIL | Canonicalization/manifest algorithm depends on ODR-04. |
| 14 | Finalization precedes required evidence flush | CLS-05/06 | FAIL | Requires an unambiguous event ordering model. |
| 15 | Finalization record absent | CLS-06 | BLOCKED | Finalization receipt structure and durability depend on ODR-02/04/07. |
| 16 | Dispositive event follows finalization | CLS-07 | FAIL | ODR-07 must define dispositive boundary and out-of-band telemetry. |
| 17 | Finalization references incomplete evidence inventory | CLS-06/11 | BLOCKED | Inventory completeness depends on O3D-01 accepted model and ODR-06 representation. |
| 18 | Duplicate/conflicting terminal finalization records | CLS-06/07 | FAIL | Terminality and receipt identity depend on ODR-07. |
| 19 | Unknown safety-critical enum | CLS-08 | BLOCKED | Requires closed, versioned enum policy; ODR-03/04. |
| 20 | Empty/null preservation evidence coerced true | CLS-04/08 | FAIL | Positive invalid coercion is FAIL; absent required evidence is BLOCKED. |
| 21 | Caller supplies PASS while fixture evidence missing | CLS-08/12 | BLOCKED | Caller-supplied result cannot override validator-derived outcome. |
| 22 | One valid fixture but another required fixture omitted | CLS-04/11 | BLOCKED | O3D-01 applicability inventory and ODR-06 zero-obligation model apply. |
| 23 | Authorized cleanup of temporary target plus mutation of protected fixture | CLS-03/09/10 | FAIL | Authorized temporary target does not authorize protected fixture mutation. If fixture is mutable by plan, ODR-09 expected-state policy must first define outcome. |
| 24 | Refusal incorrectly treated as proof of preservation | CLS-02/04 | BLOCKED | Decision disposition and preservation proof are distinct evidence classes. |
| 25 | Finalization receipt lacks independently verifiable durable closure | CLS-05/06 | BLOCKED | No stronger durability claim until ODR-02 selects and qualifies the failure model. |

## 5. PR #64 conflict and compatibility register

This register identifies known intersections. “No direct conflict identified” is not a claim that every possible interaction has been exhaustively proved. Every item remains subject to review against exact source clauses before the supplement is approved.

| ID | Source intersection | Type | Current analysis | Required resolution / safe interim |
|---|---|---|---|---|
| X-01 | S64-HPR preservation of complete fixture on unexpected state/timeout/exception/FAIL vs CLS-04/10 | Compatible reinforcement | Supplement must not permit teardown to override PR #64 preservation | Preserve full fixture and evidence; no cleanup until independently authorized and ownership verified. |
| X-02 | S64-HPR external sentinel unchanged and handle-derived identity vs CLI-INV-04/05 | Complementary, not equivalent | CLI-INV evidence cannot weaken handle/identity/sentinel assertions | Keep all PR #64 focused HPR-02 assertions unchanged. |
| X-03 | S64-DATA ownership/scope uncertainty means stop, preserve, report vs CLS-03/09 | Compatible reinforcement | Supplement adds evidence linkage; it does not grant authority to mutate | Ambiguity remains BLOCKED and state preserved. |
| X-04 | S64-SCHEMA run manifest immutable after first test action except separately appended lifecycle event vs CLI-INV-08 terminal finalization | Potential boundary ambiguity | “Append-only lifecycle event” and “no dispositive event after finalization” may coexist only with a clear finalization boundary and event classification | ODR-07 must decide; do not implement post-finalization event rules yet. |
| X-05 | S64-SCHEMA cleanup policy defaults to preserve vs PR #69 authorized/refused cleanup decision | Compatible with applicability model | Default preserve is not a blanket authorization to clean or a proof of fixture preservation | Keep preserve default; explicit authorization remains operation/scope-specific. |
| X-06 | S64-SCHEMA required Test Case field \`test_requirement\` and required-test aggregation vs CLI-INV/CLAV suite result | Schema alignment required | PR #67 introduced a top-level extension that must be checked against PR #64's exact schema spec; supplement must not silently normalize it | Resolve schema extension and aggregation mapping before validator work; no implementation authorized. |
| X-07 | S64-HARNESS evidence flushed/validated before cleanup vs CLI-INV-06/07/CLAV-25 | Complementary but durability level unresolved | “Flush” must not imply host-crash or power-loss durability without a selected tier | ODR-02 required; only actual demonstrated tier may be claimed. |
| X-08 | S64-PLAN tiers T0–T4 vs O3D-01 accepted Option C/CLS-11 | Compatible after capability distinction | Tier alone does not establish protected-operation applicability | Every plan declares tier and capability separately; no tier inference. |
| X-09 | S64-ROLLBACK cleanup of old versions separate/conservative vs supplement protected-operation model | Scope overlap | Product cleanup lifecycle and qualification evidence cleanup are related but not identical | Keep product operation authority in source contract; supplement governs evidence semantics only. |
| X-10 | S64-PROFILE/TRUST/PROVISION recovery and provisioning authority vs generic cleanup decision | Authority overlap risk | A cleanup authorization must not be mistaken for provisioning, trust reset, recovery or migration authority | Those operations remain under their separate explicit authority models and approvals. |
| X-11 | PR #69 CLI-INV-06/07/08/25 vs ODR-02/04/07 | Unresolved normative dependency | Flush, digest, terminality and durable closure cannot be fully specified while these decisions are OPEN | Keep corresponding clauses provisional; BLOCK unsupported durability/finalization claims. |
| X-12 | PR #69 CLI-INV-01/02/03 vs ODR-03/05/08 | Unresolved normative dependency | Decision identity, action discovery, exact scope and supersession are not fully defined | No action completeness or authorization enforcement implementation until decisions and source authority are resolved. |
| X-13 | PR #69 preservation vectors vs ODR-01/09 | Unresolved semantic dependency | Event/proof distinction and expected mutable fixture state are not decided | Separate immutable preservation from expected mutation; do not coerce expected changes into “preserved.” |
| X-14 | Supplement v0.1.0-draft vs PR #64 v0.1 and historical Runs #2–#5 | Version/history boundary | New supplement cannot retroactively rewrite old results | Prospective applicability only after approval; pin exact versions per run. |

## 6. Proposed normative source-to-implementation traceability template

After clause approval, each accepted clause must have a trace row containing:

| Field | Requirement |
|---|---|
| Normative clause ID/version | Exact accepted CLS identifier and supplement version |
| Source lineage | Exact PR #64 / PR #69 source clause and revision |
| Requirement applicability | Tier and capability condition; include explicit not-applicable rule |
| Evidence records | Exact record types/identities/causal links needed |
| Schema location | Exact schema file, definition and version (only after approval) |
| Validator rule | Exact rule identifier and FAIL/BLOCKED semantics (only after authorization) |
| Positive test | At least one valid evidence case |
| Negative test | Contradictory/prohibited evidence case |
| Incomplete test | Missing/unknown/ambiguous evidence case |
| Tier claim | What the test proves and what it does not prove |
| Owner decision | Approval record, date and exact commit |

No implementation may use a row with missing normative clause approval as a mandatory PASS criterion.

## 7. Required review gates

Before this draft can be approved:

1. Owner reviews each CLS-01..12 clause, accepts/rejects/revises individually or through an explicit bounded clause set.
2. ODR-01..09 dependencies are resolved or explicitly deferred with safe BLOCKED behavior.
3. Exact PR #64 source intersections and the PR #67 \`test_requirement\` discrepancy are resolved.
4. O3D-01 Option C applicability/complete-empty semantics are preserved.
5. The authority/precedence and version compatibility text is approved.
6. A final crosswalk maps every accepted clause to schema/validator/tests without treating PR #69 identifiers as automatically normative.
7. A separate implementation scope is authorized only after the normative supplement is approved.

## 8. Current disposition

- O3D-02 Option B: **SELECTED by owner as the document architecture**.
- Supplement v0.1.0: **DRAFT; clauses not yet approved**.
- CLI-INV-01..10: **proposal source; adoption pending clause-level approval**.
- CLAV-01..25: **test catalogue; not automatically mandatory tests**.
- O3D-01 Option C: **ACCEPTED**.
- ODR-01..09: remain OPEN unless separately accepted; ODR-03 and ODR-06 remain OPEN.
- PR #64, PR #67 and PR #69 source files: unchanged.
- No tests, schema/validator/runtime/workflow changes, filesystem/fixture/cleanup operations or qualification runs performed.
- HPR-02 remains FAIL / BLOCKED; Phase A NOT APPROVED; Phase B NOT AUTHORIZED; Runs #2–#5 preserved.

**Conclusion:** this crosswalk makes the proposed supplement auditable against the exact reviewed source revisions. It does not silently adopt PR #69, settle open owner decisions, or authorize implementation.
