# PWR-07 — EAC v0.1 Source Recovery & Validation Matrix Reconciliation

**Record ID:** PWR07-EAC-SR-01  
**Version:** 0.1  
**Status:** PROVISIONAL / DESIGN-ONLY / SOURCE-RECOVERY-INCOMPLETE  
**Qualification effect:** NONE  
**Approval effect:** NONE  
**Branch:** `audit/pwr07-eac-source-recovery-validation-matrix`

## 1. Purpose and scope

This record establishes an auditable checkpoint for recovering and reconciling the source artifact:

- `PWR-07 — Evidence Acceptance Criteria v0.1 (PROVISIONAL) (DESIGN ONLY) (58 EVIDENCE IDs)`
- Companion: `PWR-07 Evidence Gap Ledger 01`

It records only details that could be recovered from prior project context and repository inspection. It does **not** recreate missing Evidence IDs, descriptions, individual acceptance/rejection criteria, or source references. No synthetic ID or guessed module name is introduced.

## 2. Recovered source-level facts

| Field | Recovered value | Recovery confidence |
|---|---|---|
| EAC source version | v0.1 | Recovered |
| Source status | PROVISIONAL / DESIGN ONLY | Recovered |
| Evidence item count | 58 | Recovered |
| Module count | 8 (M01–M08) | Recovered |
| Per-module counts | M01=7; M02=6; M03=8; M04=7; M05=8; M06=7; M07=7; M08=8 | Recovered |
| Companion ledger | PWR-07 Evidence Gap Ledger 01 | Recovered |
| Ledger summary | 15 PARTIAL; 43 NOT FOUND; 0 FOUND | Recovered |
| ACCEPTED Evidence IDs | 0 | Recovered |
| NCR closure | None confirmed | Recovered |
| EAC approval/publication | Not confirmed; approval not granted in source checkpoint | Recovered |

The module labels and item counts reconcile arithmetically to 58. The exact 58 Evidence IDs and their per-item descriptions are not present in the recovered source excerpts available for this audit. Therefore, no per-ID matrix rows are populated in this checkpoint.

## 3. EAC lifecycle states recovered

The source-level state vocabulary is:

- `NOT_SUBMITTED`
- `SUBMITTED`
- `UNDER_REVIEW`
- `ACCEPTED`
- `ACCEPTED_WITH_LIMITATION`
- `REJECTED`
- `UNKNOWN`
- `REVOKED`
- `SUPERSEDED`

These are lifecycle states, not interchangeable audit verdicts. In particular:

- `ACCEPTED` requires an admissible evidence item and the required authority/review record.
- `ACCEPTED_WITH_LIMITATION` must preserve the limitation and its scope; it must not be normalized to unconditional acceptance.
- `UNKNOWN` must remain unresolved where provenance, authority, temporal validity, or source identity is missing.
- `REVOKED` and `SUPERSEDED` must preserve historical references and their effective-time boundaries.

No Evidence ID is marked ACCEPTED by this checkpoint.

## 4. Common EAC criteria

The source defines ten common criteria, identified as `EAC-01` through `EAC-10`. The exact criterion titles and normative wording have **not** yet been recovered. They are intentionally not reconstructed from assumptions.

Required source-recovery action: recover the original ten criterion definitions verbatim before treating the common-criteria set as complete or using it to score individual Evidence IDs.

## 5. Validation Matrix — canonical fields recovered

The following columns were recovered from the prior Validation Matrix design:

| Column | Required evaluation |
|---|---|
| Evidence ID | Exact source identifier; must match original EAC v0.1 |
| EAC criterion | Criterion(s) applicable to the item |
| Source version | Exact source artifact/version and applicable revision |
| Invariant mapping | Normative invariant(s) supported or implicated |
| Semantic compatibility | `COMPATIBLE` / `CONFLICT` / `UNKNOWN` |
| Authority verification | `PASS` / `FAIL` / `UNKNOWN` |
| Temporal verification | `PASS` / `FAIL` / `UNKNOWN` |
| Independent verification | `PASS` / `FAIL` / `UNKNOWN` |
| Supersession status | `VERIFIED` / `OPEN` / `UNKNOWN` |
| Conflict reference | Exact conflict ID(s), if applicable |
| Required resolution | Specific evidence, decision, or review required |
| Final disposition | `ACCEPT` / `REJECT` / `BLOCKED` / `PENDING` |

The matrix must keep technical compatibility separate from authority, temporal validity, independent review, and final disposition. A technically compatible artifact is not automatically admissible or accepted.

## 6. Separation of roles and approval boundaries

The source design requires distinct identities/records for:

1. Document author.
2. Evidence producer.
3. Reviewer.
4. EAC approver.
5. Normative-baseline approver.
6. Implementation authorizer.

A single person or role must not be presumed to satisfy all these functions. Missing approval evidence leaves the relevant authority/supersession question `UNKNOWN` or `BLOCKED`, not PASS.

**EAC acceptance is not HPR-02 qualification.** Even a fully accepted EAC item cannot independently establish HPR-02 PASS, baseline approval, implementation authorization, or production qualification.

## 7. Conflict candidates recovered

The following six conflict candidates were identified in the source discussion. They are carried forward as candidates, not as formally adjudicated or closed conflicts.

| Conflict ID | Candidate conflict | Required treatment |
|---|---|---|
| EAC-C01 | Authority self-validation | Require an authority chain and independent verification; authority cannot validate its own legitimacy solely by assertion. |
| EAC-C02 | Acceptance without temporal validity | Verify validity at the relevant evidence/decision time; missing time evidence remains UNKNOWN/BLOCKED. |
| EAC-C03 | Creator self-review | Separate evidence creation from review where independence is required. |
| EAC-C04 | Operator-only review | Operator-generated evidence/verdict is not automatically independent review. |
| EAC-C05 | Automatic version replacement | Newer version does not silently supersede an older item; require explicit scope and supersession lineage. |
| EAC-C06 | EAC acceptance used as HPR-02 qualification | Keep EAC item disposition separate from HPR-02 gate/qualification disposition. |

No conflict is declared resolved by this document.

## 8. Evidence Gap Ledger reconciliation

| Status | Count | Treatment |
|---|---:|---|
| FOUND | 0 | No item may be promoted to FOUND without locating and verifying its exact artifact. |
| PARTIAL | 15 | Preserve PARTIAL; identify missing fields/proof per item after source IDs are restored. |
| NOT FOUND | 43 | Preserve NOT FOUND; do not infer absence from a failed single search. |
| **Total** | **58** | Reconciles to the source inventory count. |

The ledger summary is a historical source statement. This checkpoint has not independently re-performed all 58 item-level searches and does not claim to have done so.

## 9. Cross-document reconciliation leads

Repository inspection located the following HPR-02 documents/PRs relevant to evidence, acceptance, and governance semantics:

| PR | Artifact | Relevance | Current observed state |
|---:|---|---|---|
| #64 | Independent Qualification Contract v0.1 | Baseline qualification contract | OPEN / DRAFT |
| #67 | Schema and validator v0.1 | Existing schema/validator semantics | OPEN / DRAFT |
| #70 | Contract/schema reconciliation matrix v0.1 | Cross-artifact reconciliation | OPEN / DRAFT |
| #71 | Normative lifecycle decision proposal v0.1 | Owner decision candidates | OPEN / DRAFT |
| #73 | Validator gap and acceptance test matrix v0.1 | Acceptance gaps and synthetic test catalogue | OPEN / DRAFT |
| #74 | Evidence v0.2 migration specification | Migration semantics | OPEN / DRAFT |
| #75 | Evidence v0.2 normative contract draft | Evidence contract proposal | OPEN / DRAFT |
| #76 | Owner decision register v0.1 | Decision authority/status | OPEN / DRAFT |
| #77 | Decision impact matrix v0.2 | ODR dependencies and conflict analysis | OPEN / DRAFT |
| #82 | NDP resolution and contract consistency review | Cross-document consistency | OPEN / DRAFT |

These are HPR-02 repository artifacts, not substitutes for the missing 58-item EAC source table. They are useful semantic dependencies only.

## 10. Cross-document constraints to preserve

The repository review supports the following constraints for the EAC reconciliation:

- A design statement or acceptance criterion is not execution evidence.
- A validator/schema check is not proof of evidence authenticity, admissibility, or sufficiency.
- Authority, approval, reviewer independence, and temporal validity must be evaluated separately.
- Missing records normally remain `UNKNOWN` or `BLOCKED`; observed contradiction may be `FAIL`.
- Version replacement/supersession must be explicit and preserve historical applicability.
- No EAC disposition may be used to imply HPR-02 qualification or implementation authorization.
- Existing Runs #2–#5 and historical evidence must not be rewritten or reinterpreted.

## 11. Open source-recovery gaps

| Gap ID | Missing source content | Consequence |
|---|---|---|
| SR-01 | Exact 58 Evidence IDs | Cannot instantiate item-level matrix rows. |
| SR-02 | Original module names and item-to-module mapping | Only module counts can currently be reconciled. |
| SR-03 | Per-item evidence purpose/description | Cannot assess relevance or sufficiency. |
| SR-04 | Per-item acceptance and rejection criteria | Cannot issue a defensible disposition. |
| SR-05 | Exact wording of EAC-01–EAC-10 | Common criteria cannot be considered fully reconstructed. |
| SR-06 | Original item-level Gap Ledger references and rationale | 15/43 summary cannot be independently recalculated. |
| SR-07 | Original source approval/author/reviewer metadata | Authority and independence remain unverified. |

## 12. Next controlled work sequence

1. Recover the original source table containing all 58 IDs and item-level criteria from the source conversation/artifact.
2. Populate the Validation Matrix without changing source identifiers or wording.
3. Reconcile each of the 58 items against the Gap Ledger and retain the historical PARTIAL/NOT FOUND states until new admissible evidence is found.
4. Map each item to EAC-01–EAC-10 and the applicable PWR-01, PWR-02, PWR-05, PWR-06, PWR-07, PWR-08, and PWR-09 source artifacts.
5. Record semantic conflicts, supersession lineage, authority, temporal validity, and independent-review status separately.
6. Request owner approval only for actual normative/authority decisions; do not infer acceptance from technical convergence.
7. Run no production qualification and make no HPR-02 gate transition as part of this EAC documentation work.

## 13. Current disposition

- EAC v0.1: `PROVISIONAL / DESIGN ONLY`.
- Source recovery: `INCOMPLETE`.
- Item-level Validation Matrix: `NOT POPULATED — SOURCE IDS/CRITERIA REQUIRED`.
- Gap Ledger: historical summary recovered; item-level reconciliation pending.
- EAC accepted items: `0 CONFIRMED`.
- NCR closure: `NONE CONFIRMED`.
- HPR-02: `FAIL / BLOCKED` (unchanged).
- Normative baseline approval: `NOT ESTABLISHED`.
- Implementation authorization: `NOT GRANTED`.
- Production qualification: `UNCHANGED`.

This document is a traceable recovery checkpoint, not an EAC approval, normative baseline, test execution report, or HPR-02 qualification result.


## 14. Cross-version PWR work-package leads recovered from the prior reconciliation

The following is a **provisional crosswalk from prior reconciliation notes**, not a fresh verification of owner-approved normative lineage. The referenced v4.6–v4.8 documents were reconstructed Draft artifacts in PRs #121–#123; they must not be treated as approved historical baselines or as proof of supersession.

| Work package | Source/version mapping recovered | Provisional relationship | Unresolved condition |
|---|---|---|---|
| PWR-01 — Authority continuity | v4.0 `AC-01–05` ↔ v4.5 `ACI-01–10` | High semantic overlap | No per-ID `REFINES`/`SUPERSEDES` proof or approval. |
| PWR-02 — Approval continuity | v4.0 `APC-01–05` ↔ v4.5 `ASI-01–12` | Broader design scope / possible extension | No approved mapping or replacement authority. |
| PWR-05 — Evidence admissibility | v4.4 `EPI/CCI/TI/VPI/PAI` ↔ v4.5 `EAI/ACI/ASI/TVI/EXI/CEI/DRI` | Related but distinct controls | Custody/provenance does not establish admissibility. Historical example `XMC-01`: custody PASS but provenance insufficient, therefore not ADMISSIBLE. |
| PWR-06 — Decision reliance | v4.5 `DRI-01–10` ↔ v4.6 `RGI-01–12`, `CE-01–14`, `RSI-01–12`, `CSI-01–12`, `ATI-01–18` | Proposed EXTENDS/REFINES | No complete per-ID mapping, supersession approval, or verdict-migration mapping. Preserve historical verdicts; revalidation must create new records. |
| PWR-07 — Recovery / consistency | v4.6 `RSI/CSI/ATI` ↔ v4.7 `RI-01–24` | Dependency / complementary coverage | Per-state and per-transition mapping remains open. Recovery is not revalidation, Closure, or approval. |
| PWR-08 — Resilience / independent recovery | v4.7 `HC-01–10` ↔ v4.8 `CI-01–08`, `VI-01–10`, `RAI-01–20` | Proposed EXTENDS / complementary | Not supersession. `RAI-14`: recovery does not trigger Closure; `RAI-15`: Recovery PASS is not Closure PASS; unclear `VI-04` mapping remains UNKNOWN. |
| PWR-09 — Normative baseline governance | v4.8 `RAI-01–20` ↔ v4.9 `NBI/QE/SR/FZ` | GOVERNANCE DEPENDENCY (architectural) | Qualification remains unproven; no approved baseline or supersession. |

### 14.1. v4.9 sub-register leads

The following exact ranges were recovered from the prior reconciliation notes:

- `NBI-10–12`: semantic, scope, and temporal equivalence checks.
- `NBI-13–14`: supersession requires authority and explicit replacement scope.
- `NBI-17–19`: material conflicts require handling, impact assessment, and approval.
- `QE-01–10`: evidence classes.
- `SR-01–10`: supersession checks.

These are mapping leads, not proof that the relevant source documents are approved or that each control has been implemented/executed.

### 14.2. PWR-07 conflict reconstruction lead

A prior PWR-07 reconstruction recorded four OPEN possible-conflict NCR groups between v4.6 CSI and v4.7 RI:

| Candidate | Pair(s) | Historical status |
|---|---|---|
| CSI-RI-C01 | CSI-10/11 ↔ RI-04/15 | OPEN possible conflict |
| CSI-RI-C02 | CSI-04 ↔ RI-17 | OPEN possible conflict |
| CSI-RI-C03 | CSI-05/06 ↔ RI-07/22 | OPEN possible conflict |
| CSI-RI-C04 | CSI-10/12 ↔ RI-15/19 | OPEN possible conflict |

Historical summary: 0 confirmed conflicts, 0 supersessions, 6 unresolved obligations at that checkpoint. These counts are not re-certified by this PR. No candidate is resolved or promoted here.

### 14.3. Repository evidence boundary

The repository contains Draft PRs for the reconstructed v4.6, v4.7, and v4.8 artifacts (#121–#123). They are not merged/approved baselines. This crosswalk must therefore retain `PROVISIONAL` and `UNKNOWN` where source authority, per-ID lineage, or approval is absent. No relationship above is asserted as normative supersession.



## 15. Repository-source verification of the v4.0–v4.9 crosswalk

This section records a second-pass inspection of the actual files on PR heads #114, #119, and #121–#124. It strengthens the crosswalk above with source-verified identifier ranges and also records namespace collisions that must affect any EAC/PWR mapping.

### 15.1 v4.0 and v4.5 source identifiers

The v4.0 file on PR #114 explicitly defines:

- `AC-01–AC-05`: Authority Continuity (identity, scope, validity, delegation integrity, continuity).
- `APC-01–APC-05`: Approval Continuity (object binding, scope, version, temporal validity, revocation handling).

The v4.5 file on PR #119 explicitly defines:

- `EAI-01–EAI-12`: Evidence Admissibility.
- `ACI-01–ACI-10`: Authority-to-Evidence continuity.
- `ASI-01–ASI-12`: Approval scope matching.
- `TVI-01–TVI-12`: Temporal validity.
- `EXI-01–EXI-10`: Evidence rejection/exclusion.
- `CEI-01–CEI-08`: Conditional admissibility enforcement.
- `DRI-01–DRI-10`: Decision reliance reassessment.

The v4.5 cross-version document explicitly includes `XMC-01`: a v4.4 custody PASS with insufficient v4.5 provenance must not be inferred ADMISSIBLE. This is a direct control against collapsing custody, provenance, admissibility, and sufficiency into one status.

### 15.2 v4.6 source identifiers

The v4.6 file on PR #121 explicitly defines:

- `CE-01–CE-14`: Change Event categories.
- `RGI-01–RGI-12`: Reliance Graph invariants.
- `RSI-01–RSI-12`: Revalidation State invariants.
- `CSI-01–CSI-12`: Closure State invariants.
- `ATI-01–ATI-10`: Authority-transition invariants.
- `ATI-11–ATI-18`: Atomicity/concurrency invariants.
- `GSM-01–GSM-28`: Global State Machine invariants.

Important source note: `CE-01–CE-14` are event-category IDs, while `CE-01–CE-05` are also used for Change Event test slots. The source explicitly flags this namespace collision; do not rename or merge the IDs silently.

### 15.3 v4.7 source identifiers and collision

The v4.7 file on PR #122 explicitly defines `HC-01–HC-10` and `RI-01–RI-24` as Global Recovery Invariants.

The v4.9 reconstruction on PR #124 independently records a source-verified identifier collision:

- v4.1: `RI-01–RI-16` = Referential Integrity.
- v4.7: `RI-01–RI-24` = Global Recovery Invariants.

The identifiers overlap but the meanings differ. Canonical namespace ownership and disposition remain OPEN / UNKNOWN. No renaming, re-keying, merging, or supersession is authorized by this report.

### 15.4 v4.8 source identifiers

The v4.8 file on PR #123 explicitly defines:

- `CI-01–CI-08`: Failure Containment invariants.
- `VI-01–VI-10`: Migration invariants.
- `RAI-01–RAI-20`: Global Resilience invariants.

The source explicitly distinguishes:
- `RAI-02`: coverage by design is not execution verification;
- `RAI-14`: Closure does not automatically become ACTIVE after recovery;
- `RAI-15`: Recovery PASS does not imply Closure PASS;
- `VI-04`: unclear mapping is UNKNOWN.

### 15.5 v4.9 source identifiers

The v4.9 file on PR #124 explicitly defines:

- `NBI-01–NBI-24`: Global Normative Invariants.
- `QE-01–QE-10`: Qualification Evidence classes.
- `SR-01–SR-10`: Invariant Supersession Audit checks.

Key source-verified controls include:
- `NBI-10–NBI-12`: semantic, scope, and temporal equivalence must be demonstrated.
- `NBI-13–NBI-14`: supersession requires competent authority and exact partial-supersession scope.
- `NBI-17–NBI-19`: unresolved material conflicts block affected scope; resolution requires impact assessment and appropriate approval.
- `SR-01–SR-10`: identity/version, semantic difference, replacement scope, effective time, authority, approval, migration impact, dependency review, and preservation of supersession history.

### 15.6 Additional source-verified namespace collisions

PR #124's reconstruction audit records these further collisions:

| Collision | Source versions | Meaning collision | Current disposition |
|---|---|---|---|
| RI identifiers | v4.1 `RI-01–RI-16` vs v4.7 `RI-01–RI-24` | Referential Integrity vs Global Recovery Invariants | SOURCE-VERIFIED collision; canonical resolution OPEN / UNKNOWN |
| CC test identifiers | v4.2 `CC-01–CC-07` vs v4.4 `CC-01–CC-05` | Concurrent Consistency tests vs Evidence Custody tests | SOURCE-VERIFIED overlap with different scenarios |
| CCI invariant identifiers | v4.2 `CCI-01–CCI-05` vs v4.4 `CCI-01–CCI-10` | Concurrent Consistency vs Custody Continuity | SOURCE-VERIFIED overlap with different meanings |
| CE identifiers | v4.6 event categories `CE-01–CE-14` vs v4.6 test slots `CE-01–CE-05` | Event object IDs vs test IDs | Intra-version namespace reuse; no source disambiguation |

These collisions must be explicitly handled in the EAC Validation Matrix and the PWR-07 conflict register. A string-equal ID is not proof of object identity, semantic equivalence, or supersession.

### 15.7 Source and governance boundary

The inspected v4.0, v4.5, v4.6, v4.7, v4.8, and v4.9 artifacts are currently present in Draft/Open PRs #114, #119, and #121–#124. They are repository-visible reconstruction artifacts, not merged or owner-approved normative baselines. This PR therefore records source presence and content, not normative authority.



## 16. Repository-source verification: v4.1–v4.3 and expanded namespace collision register

A further inspection of the actual PR-head files #115–#117 confirms the following source-level content. These remain reconstructed Draft artifacts; source presence is not approval, normative registration, or implementation evidence.

### 16.1 v4.1 — Canonical Traceability Ledger

The v4.1 file on PR #115 defines:
- `RI-01–RI-16`: Referential Integrity invariants.
- `VR-01–VR-07`: Versioning invariants.
- `GI-01–GI-08`: Graph Integrity invariants.
- `CT-01–CT-15`: proposed adversarial test cases.
- `AC-01–AC-08`: proposed acceptance criteria.

The document expressly distinguishes structural ledger integrity from substantive Evidence sufficiency and prohibits the ledger from self-validating Closure.

### 16.2 v4.2 — Adversarial Ledger Consistency & Independent Verification

The v4.2 file on PR #116 defines, among other controls:
- `CC-01–CC-07`: Concurrent Consistency test cases.
- `CCI-01–CCI-05`: Concurrent Consistency invariants.
- `VI-01–VI-06`: Validator Independence invariants.
- `SAI-01–SAI-08`: Snapshot invariants.
- `IP-01–IP-08`: Impact Propagation invariants.
- `RP-01–RP-08`: Reproducibility invariants.
- `CF-01–CF-08`: Closure Forgery test cases.

The v4.2 design explicitly says two validators can agree and still be wrong if they share common-mode assumptions or corrupted inputs. Matching outputs alone do not prove independence.

### 16.3 v4.3 — Normative Audit Oracle

The v4.3 file on PR #117 defines the Normative Audit Oracle and Canonical Invariant Registry design, including cross-version reconciliation, the four canonical verdicts (`PASS/FAIL/BLOCKED/UNKNOWN`), evidence-to-test binding, Oracle independence, migration records, and normative conflict handling.

The source states that a DRAFT invariant cannot support an official audit PASS, expected results cannot substitute for observed results, and unresolved conflicts cannot yield PASS for affected obligations. The v4.3 document does not itself approve or freeze the CIR.

### 16.4 Expanded source-verified namespace collision register

| Collision | Source versions | Verified meanings | Disposition |
|---|---|---|---|
| RI identifiers | v4.1 vs v4.7 | Referential Integrity vs Global Recovery Invariants | Collision confirmed; canonical namespace resolution OPEN / UNKNOWN |
| CC test identifiers | v4.2 vs v4.4 | Concurrent Consistency tests vs Evidence Custody tests | Overlapping identifiers with different scenarios; resolution OPEN |
| CCI invariant identifiers | v4.2 vs v4.4 | Concurrent Consistency invariants vs Custody Continuity invariants | Overlapping identifiers with different meanings; resolution OPEN |
| VI invariant identifiers | v4.2 vs v4.8 | Validator Independence invariants vs Migration invariants | Overlapping identifiers with different meanings; resolution OPEN |
| CE identifiers | v4.6 within one document | Change Event categories vs Change Event test slots | Intra-version namespace reuse; source disambiguation unresolved |

A collision means the same identifier string is assigned to different semantic objects in the inspected source documents. It does not by itself prove a normative conflict or justify renaming. Canonical resolution requires registry ownership, namespace policy, exact lineage, impact assessment, and competent approval.

### 16.5 Relevance to EAC validation

When the exact EAC-01–EAC-10 wording and 58 Evidence IDs are recovered, matrix rows must not map by identifier string alone. Each mapping must bind:
1. source document and exact version;
2. source-local namespace and identifier;
3. normative meaning and applicability scope;
4. semantic relationship (IDENTICAL / REFINES / EXTENDS / CONFLICTS / UNKNOWN);
5. authority and approval evidence;
6. temporal validity and independent verification.

Until those fields are supported, the affected matrix disposition remains `PENDING`, `BLOCKED`, or `UNKNOWN` as appropriate. No identifier collision is silently normalized and no supersession is inferred.


## 17. Recovery update: EAC-01–EAC-10 criterion purposes

A targeted retrieval of the 2026-12-24 source conversation recovered the purpose-level definitions for all ten common EAC criteria. The recovered descriptions are recorded below. They are purpose summaries, **not asserted to be verbatim normative titles or full criterion wording**; the original source text must still be recovered before treating the criteria as fully reconstructed.

| Criterion ID | Recovered criterion purpose | Recovery status | Remaining source requirement |
|---|---|---|---|
| EAC-01 | Unique Evidence identifier | PURPOSE RECOVERED | Exact title, full rule, and failure/acceptance wording |
| EAC-02 | Evidence provenance and source identification | PURPOSE RECOVERED | Exact title, required source fields, and full rule |
| EAC-03 | Version, time, and effectivity control | PURPOSE RECOVERED | Exact temporal/version predicates and full rule |
| EAC-04 | Integrity verification | PURPOSE RECOVERED | Exact integrity method, scope, and full rule |
| EAC-05 | Authenticity verification beyond hash/integrity alone | PURPOSE RECOVERED | Exact authentication requirements and full rule |
| EAC-06 | Content-to-purpose suitability | PURPOSE RECOVERED | Exact relevance/scope test and full rule |
| EAC-07 | Authority validation | PURPOSE RECOVERED | Exact authority and delegation requirements |
| EAC-08 | Temporal validity | PURPOSE RECOVERED | Exact time-bound acceptance/rejection predicates |
| EAC-09 | Traceability | PURPOSE RECOVERED | Exact forward/reverse linkage requirements |
| EAC-10 | Independent, reproducible verification | PURPOSE RECOVERED | Exact independence and reconstruction requirements |

### 17.1. Interpretation boundary

The recovered purpose descriptions support adding criterion-level placeholders to the Validation Matrix, but do not support an ACCEPT/REJECT decision for any Evidence item. EAC-03 and EAC-08 are retained as separate criteria: version/effectivity control and temporal validity may overlap, but they must not be collapsed without the original definitions. EAC-04 and EAC-05 also remain separate: integrity does not establish authenticity.

### 17.2. Source recovery still outstanding

The following are still not present in the source material retrieved for this checkpoint:
- exact 58 Evidence ID strings and their original module names;
- per-item descriptions and acceptance/rejection criteria;
- verbatim EAC-01–EAC-10 text and any subclauses;
- item-level Gap Ledger rows and the evidence references supporting the 15 PARTIAL / 43 NOT FOUND summary;
- original author, reviewer, approval, and publication metadata.

No Evidence ID has been fabricated, no item disposition has been changed, and no EAC or HPR-02 approval is inferred from this recovery update.


## 18. Source retrieval audit — 2026-12-25

This section records the retrieval work performed after the initial checkpoint. It is a bounded search log, not a claim that every possible historical source has been exhausted.

### 18.1 Search surfaces inspected

| Surface | Search performed | Result | Limitation |
|---|---|---|---|
| ChatGPT Library | Exact/title and semantic searches for the EAC v0.1 title, 58 Evidence IDs, EAC-01–EAC-10, module inventory, and Evidence Gap Ledger 01 | No dedicated EAC source artifact located. Two large Markdown exports dated 2026-12-24 were found; inspected matches concern HPR-02 v4.x/v5.0 material, not the original EAC inventory. | Search/index results do not prove that no unindexed or differently named artifact exists. |
| Current conversation uploads | Files search for the same EAC source identifiers and title | No current-conversation files are present. | Does not cover prior conversation attachments unless retained in Library. |
| GitHub repository code search | Searches for EAC-01, the EAC source title, and Evidence Gap Ledger | No matching code-search results. | GitHub code search covers the default branch; it is not a complete search of every PR head or historical conversation. |
| GitHub branches | Branch search for EAC | One matching branch found: `audit/pwr07-eac-source-recovery-validation-matrix`. | Branch-name search is not a full repository object/history search. |
| GitHub PR #125 | Fetched PR metadata, diff, and exact checkpoint file on its head branch | Confirmed one 425-line documentation-only checkpoint; it contains recovered counts, lifecycle vocabulary, matrix columns, conflict candidates, and purpose-level EAC-01–EAC-10 summaries. It does not contain the 58 exact IDs or per-item ledger. | The checkpoint is a recovery artifact, not the missing original EAC v0.1. |
| HPR-02 cross-document PRs | Inspected linked PR heads #64, #67, #70, #71, #73–#77, and #82 | These are HPR-02 contracts, schema/migration/decision/reconciliation artifacts. They provide semantic dependencies but are not substitutes for the PWR-07 EAC source table. | Some PR contents are large; only EAC-relevant evidence was considered. |

### 18.2 Newly confirmed recovery boundary

The following are supported by the retrieved checkpoint and prior-context summary, but are not the original verbatim source:

- All ten criterion purposes are recoverable at summary level: EAC-01 unique identifier; EAC-02 provenance/source identity; EAC-03 version/time/effectivity; EAC-04 integrity; EAC-05 authenticity beyond hash; EAC-06 content-purpose suitability; EAC-07 authority; EAC-08 temporal validity; EAC-09 traceability; EAC-10 independent/reproducible verification.
- The ten purposes are not exact criterion titles, full normative wording, subclauses, or acceptance/rejection predicates.
- The M01–M08 counts and 15 PARTIAL / 43 NOT FOUND / 0 FOUND summary are recoverable, but the exact item IDs, module names, and item-level ledger rows remain unavailable in the inspected sources.

### 18.3 Status decision

Do **not** declare SOURCE RECOVERY FAILURE at this point. The search has not exhausted prior conversation retrieval and possible differently named/attached artifacts. Maintain:

- Exact 58 Evidence IDs: NOT RECOVERED.
- Original module names and item-to-module mapping: NOT RECOVERED.
- Per-item descriptions and acceptance/rejection criteria: NOT RECOVERED.
- Verbatim EAC-01–EAC-10: PURPOSE RECOVERED / VERBATIM NOT RECOVERED.
- Item-level Gap Ledger and supporting references: NOT RECOVERED.
- Historical aggregate counts and module counts: RECOVERED, not independently recalculated.

Next retrieval action: inspect the original 2026-12-24 source conversation and any attachment/export associated with the EAC drafting exchange, using the exact source title and the companion ledger title as anchors. Do not synthesize missing IDs or promote any status.


## 19. Prior-conversation and date-bounded Library retrieval — 2026-12-25

### 19.1 Conversation anchor recovered

A prior-conversation retrieval index surfaced the following anchors:

- Source conversation date: 2026-12-24.
- Approximate source time: 10:06–10:12 UTC (17:06–17:12 Vietnam time).
- Original EAC title: `PWR-07 — Evidence Acceptance Criteria v0.1 (PROVISIONAL) (DESIGN ONLY) (58 EVIDENCE IDs)`.
- Companion ledger title: `PWR-07 Evidence Gap Ledger 01 (PROVISIONAL) (READ-ONLY)`.
- Historical aggregate: 58 IDs across M01–M08 (7/6/8/7/8/7/7/8); FOUND 0, PARTIAL 15, NOT FOUND 43.
- The indexed prior messages explicitly characterize the material as provisional/design-only, not approved or published; no Evidence ID was ACCEPTED and no NCR was closed.

The retrieval index returned only these summary-level prior-message records, not the original full message bodies or the 58-row tables. A narrower follow-up retrieval for the exact conversation interval and verbatim table content returned no matching full conversation. Therefore the timestamp/title are recovery leads, not source evidence for the missing item-level content.

### 19.2 Date-bounded Library inventory

A recursive Library listing for files created between 2026-12-23 and 2026-12-26 returned four items:

| Created (UTC) | Library item | Relevance |
|---|---|---|
| 2026-12-24 04:50:12 | `Markdown đã dán (1)(2).md` | HPR-02 v5.0 material; no EAC v0.1 source identified. |
| 2026-12-24 04:41:07 | `Markdown đã dán (1)(1).md` | HPR-02 v4.9 material; no EAC v0.1 source identified. |
| 2026-12-24 04:37:44 | `Markdown đã dán (1).md` | HPR-02 v4.x material; contains related general evidence/provenance concepts, not the original EAC 58-ID table. |
| 2026-12-24 03:59:39 | `image(5).webp` | No evidence established that this is an EAC source artifact. |

No dedicated EAC v0.1 document or companion ledger was found in this date-bounded Library inventory. The inventory is limited to Library items and does not prove that no full conversation export exists elsewhere.

### 19.3 Recovery status refinement

- Original conversation anchor (date/time/title): RECOVERED AS INDEXED SUMMARY.
- Original full conversation body: NOT RETRIEVED.
- Original attachment/export for EAC v0.1: NOT LOCATED in the date-bounded Library inventory.
- Exact 58 Evidence IDs, module labels, item mappings, item-level descriptions, and acceptance criteria: NOT RECOVERED.
- EAC-01–EAC-10: PURPOSE-LEVEL SUMMARY ONLY; exact normative wording NOT RECOVERED.
- Historical aggregate counts: RECOVERED AS PRIOR-OUTPUT SUMMARY; not independently recalculated from item rows.

### 19.4 Next controlled retrieval step

The remaining viable path is to locate an export or attachment of the source conversation identified above, or a differently named document created outside the date-bounded Library inventory. Continue to preserve the current classifications. Do not reconstruct item IDs or promote any provisional criterion to approved status. Do not declare global SOURCE RECOVERY FAILURE solely from the searches recorded in sections 18–19.


## 20. Owner-supplied recovery of the complete EAC v0.1 content — 2026-12-25

### 20.1 Recovery event and source boundary

After sections 18–19 were recorded, the project owner supplied a substantial excerpt from the original EAC drafting conversation. It includes the historical Evidence Gap processing order, round-01 decision, all 58 Evidence IDs with individual acceptance/rejection criteria, the ten common EAC criteria, lifecycle states, Evidence Acceptance Decision Record schema, decision flow, approval boundaries, and the next-step instruction.

A structured transcription is preserved in:

- `docs/qualification/PWR07_EAC_V0_1_RECOVERED_SOURCE_TRANSCRIPTION.md`

Recovery classification: **RECOVERED FROM OWNER-SUPPLIED CONVERSATION CONTENT**. The original platform message ID/export metadata, original attachment bytes, and independent authentication of the source conversation are not available in this recovery event. The transcription must not be represented as an independently authenticated original export.

### 20.2 Corrections to the earlier recovery gaps

Sections 18–19 describe the state of retrieval before the owner supplied this content. Their statements that the exact 58 IDs and item criteria were NOT RECOVERED are historical and are superseded for the current working record by this section.

| Previously open gap | Current recovery status |
|---|---|
| Exact 58 Evidence IDs | RECOVERED FROM OWNER-SUPPLIED CONTENT |
| Module labels M01–M08 and item allocation | RECOVERED |
| Per-item acceptance criteria | RECOVERED |
| Per-item rejection criteria | RECOVERED |
| Common EAC-01–EAC-10 rules | RECOVERED |
| EAC lifecycle states | RECOVERED |
| Decision Record schema | RECOVERED |
| Acceptance decision flow and additional rules | RECOVERED |
| Historical Evidence Gap processing order | RECOVERED |
| Original source metadata / independent authentication | NOT VERIFIED |
| Original item-level Gap Ledger rows and evidence references | NOT RECOVERED by this excerpt |
| Original author/reviewer/approval metadata | NOT VERIFIED |

### 20.3 Inventory reconciliation

The recovered item allocation is:

| Module | IDs | Count |
|---|---|---:|
| M01 | M01-E01–M01-E07 | 7 |
| M02 | M02-E01–M02-E06 | 6 |
| M03 | M03-E01–M03-E08 | 8 |
| M04 | M04-E01–M04-E07 | 7 |
| M05 | M05-E01–M05-E08 | 8 |
| M06 | M06-E01–M06-E07 | 7 |
| M07 | M07-E01–M07-E07 | 7 |
| M08 | M08-E01–M08-E08 | 8 |
| **Total** | | **58** |

The total and per-module counts reconcile arithmetically. The source transcription preserves the item-level acceptance and rejection criteria. This does not independently re-perform the historical 58-item Evidence Gap Ledger assessment.

### 20.4 Historical ledger and decision states — unchanged

The recovered EAC design content does not itself establish that any qualification evidence artifact was found. Preserve the historical ledger aggregate as reported:

- FOUND: 0
- PARTIAL: 15
- NOT FOUND: 43
- NCR-M01–M08: OPEN
- Evidence execution: NOT VERIFIED
- Independent verification: NOT VERIFIED
- Supersession: NOT APPROVED
- Baseline freeze: NOT AUTHORIZED
- Evidence IDs ACCEPTED: 0 confirmed
- EAC approval: NOT GRANTED
- EAC execution: NOT STARTED
- HPR-02: FAIL / BLOCKED (unchanged)
- Implementation authorization: NOT GRANTED (unchanged)

Do not conflate recovery of EAC design criteria with recovery or acceptance of the underlying qualification evidence.

### 20.5 Required consistency correction

The PR description and this checkpoint must no longer state that the 58 IDs and per-item criteria are unavailable. Any remaining references to their absence in sections 18–19 are retained only as an audit trail of the earlier search state and are superseded by section 20.

### 20.6 Validation work now unblocked

The next controlled task is to instantiate the 58-row EAC Validation Matrix from the recovered transcription and reconcile each row against the actual repository source artifacts and exact version-local namespaces. In particular:

1. Resolve every referenced invariant against its exact source version and namespace; identifier-string equality is not semantic identity.
2. Keep semantic compatibility separate from authority, temporal validity, independent verification, supersession, and final disposition.
3. Record conflicts as candidates until supported by exact source text and adjudication.
4. Preserve `UNKNOWN` or `BLOCKED` where source authority, approval, applicability, or evidence is missing.
5. Do not infer supersession, approve EAC, accept evidence, close NCRs, or change HPR-02 state.

The source transcription is a recovered design artifact, not an approved normative baseline or qualification result.


## 21. Repository-backed EAC Validation Matrix — 2026-12-25

A separate 58-row Validation Matrix has now been added:

- `docs/qualification/PWR07_EAC_VALIDATION_MATRIX_v0.1.md`

The matrix was prepared by fetching the actual changed files from the head branches of HPR-02 reconstruction PRs #114–#124, rather than relying only on earlier summaries. It records:
- source inventory and current PR status for v4.0–v4.9;
- design-level semantic checks for EAC-01–EAC-10;
- proposed source mappings for each of the 58 Evidence IDs;
- separate semantic, temporal, authority, independent-verification and supersession dimensions;
- ten open conflict/gap candidates EAC-C01–C10;
- version-qualified namespace collision controls.

### 21.1 Principal findings

1. The common EAC principles are generally compatible at design level with the repository's traceability, provenance, admissibility, authority, temporal, recovery, resilience and QEL controls.
2. EAC-10 is only PARTIAL because the EAC source does not set a minimum independence level/risk rule, while v4.2 and v4.8 define explicit independence levels and dimensions.
3. M02-E05 requires explicit state coverage for ACTIVE, SUSPENDED, REVOKED and UNDER_REVIEW; the v4.8 CSA set does not demonstrate all four as a complete state-coverage set.
4. M06-E02's reference to IRC must be typed as a reconciliation case record, not an invariant.
5. M08-E05's use of v4.9 SR-01–SR-10 for Case/Closure supersession is a scope mismatch candidate; SR-01–SR-10 are invariant-supersession gates.
6. v4.2/v4.8 VI identifiers and v4.2/v4.4 CCI identifiers require version/family qualification; no bare identifier matching is permitted.
7. The EAC decision flow needs a clear distinction between positively demonstrated invalidity (FAIL/REJECTED), missing prerequisites (BLOCKED), and insufficient information (UNKNOWN).

### 21.2 Matrix limitations

- Item-level source mappings are proposed candidates based on each item's purpose and module-level references in EAC v0.1; they are not approved normative lineage.
- The HPR-02 source files are Draft reconstruction artifacts. Their repository presence does not establish normative authority.
- The matrix is a design comparison, not evidence execution, independent verification, EAC approval, or NCR closure.

The matrix is now the active working basis for the next PWR-07 validation step. No source invariant has been renamed, merged, superseded, or approved.


## 22. EAC-C01 / EAC-C02 resolution proposal — 2026-12-25

Created a separate proposal:

`docs/qualification/PWR07_EAC_C01_C02_CONFLICT_RESOLUTION_PROPOSAL.md`

The proposal is grounded in direct reads of the v4.0 (#114), v4.3 (#117), v4.5 (#119) and v4.7 (#122) source files on their respective open Draft PR heads.

### 22.1 Proposed C01 resolution

Separate the EAC evidence lifecycle (`SUBMITTED`, `UNDER_REVIEW`, `ACCEPTED`, `REJECTED`, `UNKNOWN`, etc.) from the four-valued assessment verdict (`PASS`, `FAIL`, `BLOCKED`, `UNKNOWN`). Define the verdict for each criterion, preserve all criterion-level outcomes, and aggregate in precedence order: established violation → FAIL; otherwise mandatory prerequisite blocked → BLOCKED; otherwise insufficient information → UNKNOWN; PASS only when all mandatory criteria pass.

A BLOCKED assessment remains under review with a recorded blocker; it is not automatically rejected. A proven violation is REJECTED; missing information is not proof of invalidity.

### 22.2 Proposed C02 resolution

Add explicit gates G01–G10 for EAC-01 through EAC-10, including separate gates for version/effectivity, integrity, authenticity, authority, temporal validity, traceability and independent verification. Require exactly one recorded verdict per gate. Missing gate results cannot be treated as PASS.

### 22.3 Status and limits

- C01: RESOLUTION PROPOSED / OPEN — not approved or closed.
- C02: RESOLUTION PROPOSED / OPEN — not approved or closed.
- Recovered EAC v0.1 transcription remains unchanged.
- Original matrix findings remain intact; the proposal is a separate companion artifact.
- No Evidence ID accepted; NCR-M01–M08 remain OPEN.
- HPR-02 remains FAIL / BLOCKED; implementation authorization NOT GRANTED.


## 23. EAC-C03 Closure Survival coverage resolution proposal — 2026-12-25

Created a separate proposal:

`docs/qualification/PWR07_EAC_C03_CONFLICT_RESOLUTION_PROPOSAL.md`

### 23.1 Source verification

The proposal is based on direct reads of:
- HPR-02 v4.6, PR #121 head `603881bfc77bb2498872533c295054e39f9256f0`, §7 and CSI-01–12.
- HPR-02 v4.8, PR #123 head `dfa1d4eb2db1f41fec079f599c1cef806314f2e9`, §7.1–7.3, §9 and §10.

v4.6 specifies the Closure lifecycle and related controls. v4.8 CSA-01–10 provides scenario definitions but not a one-to-one explicit coverage test for ACTIVE, SUSPENDED, REVOKED and UNDER_REVIEW. v4.8 §10 explicitly says the test catalogue is a design inventory and no execution is claimed.

### 23.2 Refined finding

EAC-C03 is a **test-coverage and execution-evidence gap**, not a demonstrated semantic contradiction or proof of implementation failure. State/lifecycle design definitions do not substitute for explicit state-specific tests, actual execution records and independent verification.

### 23.3 Proposed supplemental tests

- T01 — ACTIVE: no automatic reactivation; ACTIVE only after proven and authorized Closure Reconfirmation.
- T02 — SUSPENDED: preserve suspension history/scope; no silent lifting.
- T03 — REVOKED: preserve revocation and prevent old snapshot/replay from resurrecting the Closure.
- T04 — UNDER_REVIEW: preserve unresolved review; recovery success does not imply reconfirmation.

Each test requires exact object/version/scope, before/after snapshots, event ordering, event-time authority, evidence/reliance revalidation, expected-vs-actual result and independent reconstruction. Tests not executed remain NOT EXECUTED.

### 23.4 Status and boundary

- EAC-C03: RESOLUTION PROPOSED / OPEN — not approved or closed.
- M02-E05: PENDING; no execution or independent verification is established.
- Existing v4.6 CSI-01–12 and v4.8 CSA-01–10 remain unchanged.
- Recovered EAC transcription remains unchanged.
- No Evidence ID accepted; NCR-M01–M08 remain OPEN.
- HPR-02 remains FAIL / BLOCKED; implementation authorization NOT GRANTED.


## 24. EAC-C04 IRC object-type resolution proposal — 2026-12-25

Created the separate design-only proposal:

`docs/qualification/PWR07_EAC_C04_CONFLICT_RESOLUTION_PROPOSAL.md`

### 24.1 Direct source basis

Inspected HPR-02 v4.9 §2.1, §5.1 and §7.2 at PR #124 head `2a41ef2d3ef6c4da55461046112a0e43721b87ea`. Section 5.1 names IRC as **Invariant Reconciliation Case** and defines `reconciliation_case_id` plus two invariant ID/version references, comparison fields, impact, reviewer, approval reference and resolution status. IRC is a case record, distinct from the N3 Invariant object layer.

### 24.2 Finding and proposed correction

EAC-C04 is an object-type / registry-placement / mapping-boundary issue. IRC records a reconciliation case involving invariants; it is not an invariant definition or ID. It must not be placed in the Invariant Registry, treated as an automatic NCR entry, or interpreted as supersession authority.

For M06-E02, IRC is only a candidate governance/reconciliation record. It does not by itself establish the requested Case/Closure/Evidence/dependency scope mappings. M06-E02 remains PARTIAL / PENDING.

### 24.3 Status and boundary

- EAC-C04: RESOLUTION PROPOSED / OPEN — not approved or closed.
- HPR-02 v4.9 source and recovered EAC transcription remain unchanged.
- No invariant is renamed, retyped, amended or superseded.
- No Evidence ID accepted; NCR-M01–M08 remain OPEN.
- HPR-02 remains FAIL / BLOCKED; implementation authorization NOT GRANTED.


## 25. EAC-C05 Case/Closure Supersession scope resolution — 2026-12-25

Created the separate design-only proposal:

`docs/qualification/PWR07_EAC_C05_CONFLICT_RESOLUTION_PROPOSAL.md`

### 25.1 Direct source verification

Inspected:
- HPR-02 v4.6, PR #121 head `603881bfc77bb2498872533c295054e39f9256f0`, §7 and CSI-01–12.
- HPR-02 v4.9, PR #124 head `2a41ef2d3ef6c4da55461046112a0e43721b87ea`, §5.3–5.4.

v4.6 CSI-09 says a superseding Closure must reference the previous Closure. Related CSI controls preserve Closure identity/history and constrain authority, revalidation, reconfirmation, limitations and reliance eligibility. CSI-09 does not itself enumerate a complete ten-gate supersession audit.

v4.9 §5.3 explicitly defines SR-01–SR-10 as an **Invariant Supersession Audit**. The old/new subjects in SR-01/SR-02 are invariant identities and versions. No approved Case/Closure applicability bridge is established in the inspected source.

### 25.2 Finding and proposed correction

EAC-C05 is a scope mismatch in the M08-E05 candidate mapping, not a demonstrated defect in either source artifact.

The proposal separates:
- `INVARIANT_SUPERSESSION` — v4.9 SR-01–SR-10;
- `CLOSURE_SUPERSESSION` — a distinct Closure-specific contract for competent review, aligned with v4.6 CSI-01–CSI-12;
- `CASE_SUCCESSION` — typed Case predecessor/successor/reopening lineage, not interchangeable with Closure supersession.

CSC-01–CSC-10 is presented only as a candidate Closure Supersession Contract. It is not an approved invariant set. The proposal corrects M08-E05 wording and preserves the distinction between Case succession and Closure supersession.

### 25.3 Status and boundary

- EAC-C05: RESOLUTION PROPOSED / OPEN — not approved or closed.
- M08-E05: PARTIAL / PENDING.
- v4.6 and v4.9 source artifacts remain unchanged.
- Recovered EAC v0.1 transcription remains unchanged.
- SR-01–SR-10 remain confined to their explicit Invariant Supersession scope.
- No Evidence ID accepted; NCR-M01–M08 remain OPEN.
- HPR-02 remains FAIL / BLOCKED; implementation authorization NOT GRANTED.


## 26. EAC-C06 versioned identifier namespace resolution — 2026-12-25

Created the separate design-only proposal:

`docs/qualification/PWR07_EAC_C06_NAMESPACE_COLLISION_RESOLUTION_PROPOSAL.md`

### 26.1 Direct source verification

Inspected:
- HPR-02 v4.2, PR #116 head `517575d155b1bad730f1c6df329b4991e5d93834`, §5.1–5.3.
- HPR-02 v4.8, PR #123 head `dfa1d4eb2db1f41fec079f599c1cef806314f2e9`, §5.1–5.2 and §6.2.

v4.2 §5.2 uses VI-01–VI-06 for **Validator Independence invariants**. v4.8 §6.2 uses VI-01–VI-10 for **Migration Invariants**. v4.8 separately uses ID-01–ID-08 for Recovery Independence dimensions.

### 26.2 Finding and proposed correction

EAC-C06 is an identifier namespace collision risk at the cross-version reference layer, not a defect in either source's local identifiers. A bare `VI-01` is ambiguous because it names different predicates in v4.2 and v4.8.

The proposal requires a typed reference key comprising source baseline, source version, registry/section family and exact identifier. M05-E06 is corrected to identify v4.8 §6.2 MigrationInvariant VI-01–VI-10 explicitly. References to v4.2 ValidatorIndependence VI-01–VI-06 remain separately typed for independent-verification mappings.

No source identifier is renamed, merged or re-keyed.

### 26.3 Status and boundary

- EAC-C06: RESOLUTION PROPOSED / OPEN — not approved or closed.
- M05-E06: PENDING; the candidate mapping is now version/family-qualified.
- v4.2 and v4.8 source artifacts remain unchanged.
- Recovered EAC v0.1 transcription remains unchanged.
- No Evidence ID accepted; NCR-M01–M08 remain OPEN.
- HPR-02 remains FAIL / BLOCKED; implementation authorization NOT GRANTED.


## 27. EAC-C07 per-Evidence-ID mapping granularity — 2026-12-25

Created the separate design-only proposal:

`docs/qualification/PWR07_EAC_C07_PER_ID_MAPPING_GRANULARITY_PROPOSAL.md`

### 27.1 Direct source verification

Inspected:
- Recovered EAC v0.1 transcription, SHA `5850243d0cf626624a083143d4e7a291df50b6ca`.
- HPR-02 master lineage register, PR #120 head `5806fe026f7447a93fe50e164a4a41a6b979dab2`, file SHA `df047b4865b98e1bb2b126f37e70ec6c2870a34b`, especially §4.3, §5.1, §6–7 and §9–10.

The EAC transcription recovers all 58 Evidence IDs and their per-ID criteria, but its source references are listed at module level (M01–M08). PR #120 reports that an approved HPR-02 CIR was not established by the inspected evidence, and formal approval/implementation authority for v4.0–v4.4 was not established. It calls for an authoritative registry with owner, stable ID, version, source and approval references.

### 27.2 Finding and proposed correction

EAC-C07 is a mapping-granularity and provenance gap. It does not prove every candidate row in the current 58-row matrix is semantically wrong. It means module-level source references cannot be mechanically inherited by every Evidence ID, and the current per-ID crosswalk is not a source-provided or approved canonical mapping registry.

The proposal defines a typed per-ID mapping record, distinct mapping statuses, an individual review protocol and explicit competent-approval requirements. SOURCE_VERIFIED and SEMANTICALLY_REVIEWED do not imply APPROVED. Evidence acceptance remains a separate EAC-01–EAC-10 decision.

### 27.3 Status and boundary

- EAC-C07: RESOLUTION PROPOSED / OPEN.
- All 58 per-ID mappings: CANDIDATE / PENDING APPROVAL unless narrower evidence is separately recorded.
- EAC source transcription and PR #120 artifact remain unchanged.
- No Evidence ID accepted; NCR-M01–M08 remain OPEN.
- No CIR approval, baseline freeze, supersession, HPR-02 state change or implementation authorization is granted.


## 15. EAC-C08 — State-domain separation (proposal)

**Status:** RESOLUTION PROPOSED / OPEN.  
**Companion proposal:** `PWR07_EAC_C08_STATE_DOMAIN_SEPARATION_PROPOSAL.md`.  
**Effect:** DESIGN ONLY; no Evidence or Closure state is changed.

The direct source comparison distinguishes:

- Evidence lifecycle `ACCEPTED_WITH_LIMITATION`: one Evidence item is admissible only within its explicitly recorded scope and limitation.
- Closure outcome `QUALIFIED`: a separate Closure-domain qualification decision with its own predicate, scope and stated limitations.

These states are not synonyms and must not be directly mapped or automatically promoted. Evidence disposition may be an input to Closure assessment; it is not a Closure decision.

### 15.1 Source-grounded constraints

- Recovered EAC v0.1 states that `ACCEPTED_WITH_LIMITATION` must not satisfy an NCR mandatory requirement when its limitation removes the ability to prove the closure condition.
- Recovered EAC v0.1 requires a separate reconfirmation predicate, new Evidence Snapshot, authority and approval (M02-E06).
- HPR-02 v4.6 §7 lists `QUALIFIED` (with limitations stated) as a possible Closure outcome and defines CSI-05, CSI-06, CSI-07, CSI-10 and CSI-12.
- HPR-02 v4.6 is an OPEN / DRAFT reconstruction, not an approved normative baseline. The EAC source is PROVISIONAL / DESIGN ONLY.

### 15.2 Candidate C08 rules

C08-R01–R08 are proposed in the companion document: no state coercion; Evidence disposition is not Closure disposition; preserve/propagate limitations; protect mandatory predicates; require an independent authorized Closure decision; prohibit scope transfer; prohibit global promotion; and preserve history/revalidation integrity.

These are candidate rules, not approved invariants. They do not amend EAC v0.1 or CSI-01–CSI-12.

### 15.3 Impact and disposition

Potential investigation leads include M02-E01/E05/E06, M03-E05/E06/E07, M06-E01–E07 and M08-E03/E06/E08. These are not approved per-ID mappings; C07's mapping-granularity controls still apply.

Open questions include the authoritative `QUALIFIED` predicate distinct from `RECONFIRMED`, competent Closure authority, terminal/revalidation semantics, multi-Evidence limitation aggregation, transition guards and the approved Evidence-to-Closure reference contract.

- EAC-C08: **OPEN — RESOLUTION PROPOSED**.
- C08-R01–R08: **CANDIDATE / NOT APPROVED**.
- Evidence accepted: **0 confirmed**.
- NCR-M01–M08: **OPEN**.
- HPR-02: **FAIL / BLOCKED**.
- Normative baseline: **NOT ESTABLISHED / NOT FROZEN**.
- Implementation authorization: **NOT GRANTED**.
- No runtime, schema, validator, workflow, test, permission or production changes.


### 15.4 Cross-version findings for C08-G01 / C08-G02

A targeted source investigation was recorded in the companion C08 proposal, §11–13.

- v4.6 §7 lists `RECONFIRMED` and `QUALIFIED` as separate Closure outcomes but does not define a complete predicate for `QUALIFIED` or their semantic relationship.
- v4.7 §10 proposes a Closure Reconfirmation Predicate (`CR = H AND G AND E AND A AND V AND D AND I`). This is a reconfirmation predicate, not a definition of the distinct `QUALIFIED` outcome.
- v4.9 §2.1 and §7 describe a governance-to-qualification-decision evidence chain; §13's `QB` only makes a package eligible for qualification consideration. It does not create a qualification decision and is not the v4.6 Closure `QUALIFIED` predicate.
- PR #120's master lineage register states that an approved CIR, normative baseline freeze manifest, complete source-to-version lineage and authorized cross-version conflict-resolution record were not established by the inspected evidence.

Disposition:
- C08-G01 (Closure `QUALIFIED` predicate): **OPEN / NOT DEFINED IN INSPECTED SOURCES**.
- C08-G02 (`QUALIFIED` vs `RECONFIRMED` semantics): **OPEN / SEMANTIC RELATION UNKNOWN**.
- Preserve the labels as separate; do not infer equivalence, ordering, transition, terminality or expiry.
- The v4.7 CR predicate and v4.9 QB must not be repurposed to fill the v4.6 Closure `QUALIFIED` definition gap.

This is a conservative audit interpretation, not an approved normative invariant. No Evidence, Closure, NCR or HPR-02 state is changed.


### 15.5 Correction — original owner-provided v4.6 source recovered

A targeted Library search located the owner-provided source artifact `Markdown đã dán (1).md`, HPR-02 v4.6 §6.1, lines 4395–4474. It explicitly defines:
- `RECONFIRMED`: Closure is confirmed again.
- `QUALIFIED`: Closure is retained but its scope is limited.

This source recovery narrows and corrects the earlier §15.4 finding. The semantic distinction is now source-recovered; it is not wholly unknown. However, the source is phrased as a proposal, and original message/export metadata and independent authentication remain unverified.

Revised dispositions:
- C08-G01 meaning of `QUALIFIED`: **PARTIALLY RESOLVED** — retained Closure with restricted scope.
- C08-G01 full predicate, scope-calculation method, proof set and transition guards: **OPEN**.
- C08-G02 high-level distinction from `RECONFIRMED`: **SOURCE-RECOVERED**.
- C08-G02 formal outcome selection/transition relation: **OPEN**.

The source also lists `REVOKED`, `REOPENED`, and `SUPERSEDED` as separate Closure outcomes. CSI-06 requires complete proof for reconfirmation; CSI-07 requires qualification to state limitations.

Do not infer the exact limited scope, authority, proof set, expiry, or transition precedence. Do not treat these recovered proposal semantics as an approved normative baseline. See companion C08 proposal §14. The earlier §15.4 finding is retained as an audit trail but superseded where it said the semantic distinction was wholly unknown.


### 15.6 v4.6 Closure authority capability coverage lead

The recovered original owner-provided v4.6 source §7.1 lists `CLOSURE_RECONFIRM`, `CLOSURE_REVOKE`, `REVALIDATE` and `REVALIDATION_APPROVE`, but no distinct `CLOSURE_QUALIFY` in that inspected capability matrix. §7.4 requires a transition authorization record with precondition results, capability/authority/version references, approval reference, timestamp, reason and resulting state. §9.2's `REVALIDATION_CLOSEABLE` predicate is not mapped to a choice between `QUALIFIED` and `RECONFIRMED`.

This is a bounded source observation and an investigation lead, not yet a proven defect: the complete authoritative capability registry and approval status remain unverified. C08-G03 therefore remains **OPEN**. Do not invent or add a new capability in the source contract.

### 15.7 C08 historical lineage check — HPR-02 v1.0–v3.9 (PR #83–#112)

Complete PR patches for the 30 Draft/Open documentation proposals #83–#112 were searched for `QUALIFIED`, `RECONFIRMED`, `CLOSURE_QUALIFY` and Closure/qualification-scope formulations. No paired Closure outcome contract or `RECONFIRMED` outcome was found in that repository range. Earlier v1.x documents use lifecycle closure/readiness, decision dependency/approval, and bounded evidence qualification. v2.x uses evidence/source qualification and QG gate closure. v3.0–v3.1 use `NOT QUALIFIED / BLOCKED` at gate/aggregate level; v3.5's “qualified or unresolved” is a generic evidentiary conclusion; v3.9's “unqualified closure” concerns dependency completeness. None establishes the v4.6 Closure outcome `QUALIFIED`.

**Bounded conclusion:** v4.6 is the earliest direct definition currently recovered in the available source set, not proven to be the first historical use across all conversations/artifacts. The original v4.6 source defines `RECONFIRMED` as Closure reconfirmation and `QUALIFIED` as retaining Closure with limited scope, but is proposal text whose original message/export metadata and independent authentication remain unverified. Earlier lineage is **NOT FOUND within PR #83–#112**; completeness of historical conversations/Library remains OPEN.

**Disposition:** C08-G01/G02/G03 remain OPEN; do not conflate Qualification Gate outcomes with Closure outcomes; do not infer a `CLOSURE_QUALIFY` capability defect or create one. No source baseline, EAC transcription, Evidence acceptance, NCR status, HPR-02 status, or implementation authorization changes.

### 15.8 C08 v4.6–v4.9 predicate and domain cross-check

Direct patch inspection of PR #121–#124 confirms three non-equivalent controls: v4.6 `REVALIDATION_CLOSEABLE = E ∧ G ∧ I ∧ A ∧ V ∧ R ∧ C` (general revalidation closeability; CSI-07 says qualification must state limitations); v4.7 `CR = H AND G AND E AND A AND V AND D AND I` (Closure reconfirmation predicate, with UNKNOWN/BLOCKED/FAIL preventing reconfirmation); and v4.9 `QB = N ∧ C ∧ S ∧ Q ∧ I` (package-level Qualification Block Predicate, whose TRUE result only makes a package eligible for qualification consideration). v4.8 additionally requires `ACTIVE_post implies CR = TRUE` and keeps reliance revalidation, independent review, and Closure reconfirmation as separate status fields.

**C08 finding:** the reconfirmation side has a candidate predicate (CR) and activation guard, while the `QUALIFIED` side has only the high-level limited-scope meaning and CSI-07's requirement to state limitations. No separate `QUALIFIED` predicate, limitation/scope derivation, or rule selecting `QUALIFIED` versus `RECONFIRMED` was recovered. `REVALIDATION_CLOSEABLE`, `CR`, and `QB` must remain distinct; `QB` is not a Closure state predicate. G01/G02/G03 remain OPEN. All four PRs are draft reconstructions/proposals; no normative authority is inferred.

### 15.9 C08 limited-reliance and authority gap analysis

Recovered v4.6 source constraints: impact classes are DIRECT/TRANSITIVE/CONDITIONAL/POTENTIAL/NONE/UNKNOWN; `NONE` requires proof within examined scope and UNKNOWN cannot become NONE. Reliance edges carry scope, materiality, mandatory flag, conditions, temporal validity and provenance. Materiality M0–M4 distinguishes unrelated/reference/supporting/material/mandatory dependencies. Suspension policy proposes S0 monitor, S1 restrict reliance in the affected scope for limited or uncertain impact, and S2 suspend the affected Closure where a critical basis may be lost. Selection depends on materiality, certainty and scope. If an affected M4 dependency has no proven replacement basis, the Closure must not be represented as fully confirmed.

RSI-04 requires explicit revalidation scope; RSI-05 requires authority review before a restricted transition; RSI-07 bars a failed revalidation from producing a PASS Closure; RSI-08 bars a BLOCKED case from completion. The authority matrix names `CLOSURE_RECONFIRM` and `CLOSURE_REVOKE`, but not a qualification-specific capability. ATI-01–ATI-10 and the transition authorization record require capability matching, scope-specific authority, separation of duties, approval and an auditable transition record; missing authority basis requires reject/BLOCK.

**Investigative scope model only (not a normative predicate):** freeze the event/graph/rule snapshot; enumerate direct/transitive reliance paths; classify all paths; identify bounded affected and remaining reliance sub-scopes; explicitly assess every M4 dependency and any replacement basis; define allowed and excluded reliance scope, exceptions, conditions and review triggers; preserve the historic Closure. Open questions include minimum residual basis, whether an M4 replacement can support `QUALIFIED`, scope dimensions, UNKNOWN/conditional path treatment and expiry/revalidation rules.

**Outcome discrimination remains unresolved:** `RECONFIRMED` is the plausible candidate only where scoped impact is absent and complete proof/authority checks pass; `QUALIFIED` is the plausible candidate where impact is bounded and remaining reliance may be sufficient with enforceable limitations; an affected M4 dependency without proven replacement must not be presented as fully confirmed; unbounded UNKNOWN or failed revalidation must not be routed to `QUALIFIED` by default. These are investigative hypotheses, not authorized transition rules.

**G03 mapping gap:** absence of `CLOSURE_QUALIFY` in the inspected matrix plus RSI-05's restricted-transition authority requirement creates a concrete documentation mapping gap. It is not yet a proven defect because the complete authority registry and any generic restricted-transition capability remain unverified. Do not create the capability or assume `CLOSURE_RECONFIRM` covers it.

Updated gap register: G01-A eligibility predicate OPEN; G01-B scope derivation OPEN; G02 outcome precedence OPEN; G03 capability/approval authority OPEN. No invariant approved/superseded, no capability created, no Evidence/Closure state accepted, no runtime/schema change or implementation authorization.


### 15.10 C08 v4.5 → v4.6 authority/scope lineage reconciliation

**Source recovery:** owner-provided Library artifact `Markdown đã dán (1).md`, HPR-02 v4.5 sections 2–15, compared with v4.6 sections 5–7. This is proposal text; original message/export metadata, independent authentication and normative approval remain unverified.

The v4.5 source already proposes: (a) capability separation `ACCESS/ACQUIRE/ATTEST/APPROVE/RELY`; (b) authority binding to actor, authority reference, capability, object/evidence/purpose/jurisdiction scope, validity interval, delegation, revocation and verification status; (c) ACI-01–10 for identity/source, capability, scope, delegation, expiry, revocation, non-self-assertion and history; (d) EAI-01–12 for claim/purpose scope, authority, approval-scope match, jurisdiction, temporal validity, restrictions, conditional use and reliance; and (e) GAI-454–470 for authority traceability, actor capability, delegation, approval scope/time, jurisdiction, exclusions, conditional enforcement, downstream impact and reassessment. AC-03–AC-09 and `ADM_CLOSEABLE` reinforce these design controls. The v4.5 source nevertheless marks authority-source verification, delegation, approval-scope proof, temporal validity and independent reconstruction as UNKNOWN/PENDING; it is not an approved baseline.

| v4.5 predecessor | v4.6 counterpart | Reconciliation |
|---|---|---|
| ACCESS/ACQUIRE/ATTEST/APPROVE/RELY; ACI-03 | Event/Impact/Closure transition capabilities; ATI-01/02 | Capability-specific authorization principle continues; v4.6 specializes it to lifecycle transitions. No one-to-one identifier inheritance. |
| ACI-04 scope enforcement; EAI-04 / GAI-457 approval-scope matching | RSI-04 explicit revalidation scope; RSI-05 authority review; ATI-03 scope-specific authorization | Related principle, but v4.5 authority/evidence/purpose/jurisdiction dimensions are not the v4.6 reliance-graph scope calculation. |
| ACI-05/06 delegation continuity/non-expansion | ATI-04 delegation continuity | Strong conceptual predecessor; exact normative inheritance unproven. |
| ACI-07/08 expiry and revocation propagation | ATI-08 revocation propagation; authority-version/time fields | Related control intent; v4.6 applies it to transition-time authorization. |
| ACI-09, GAI-455 actor capability enforcement | ATI-01/02/05/06 authorized actor, capability matching, separation of duties, no self-approval | Semantic predecessor, operationalized for state transitions. |
| EAI-06 / GAI-458 temporal validity | v4.6 edge temporal validity and transition authorization timestamp/version | Temporal control carries forward to new object/edge types. |
| GAI-468–470 evidence-decision traceability, downstream impact, reassessment authority | Reliance Graph, Impact Classifier, RSI-04/05 and revalidation flow | v4.6 expands admissibility-change reassessment into Closure impact/revalidation. |
| GAI-471/472 history preservation/no silent Closure continuation | CSI-02/03/08/12; RSI-10 | Related preservation and current-reliance controls; v4.6 makes Closure lifecycle explicit. |
| v4.5 `ADM_CLOSEABLE` / AC-12 | v4.6 `REVALIDATION_CLOSEABLE` | Similar closeability role, but different objects and predicates; not equivalent. |
| No Closure-specific qualification capability found in inspected v4.5 sections | v4.6 matrix lists `CLOSURE_RECONFIRM` and `CLOSURE_REVOKE`, not `CLOSURE_QUALIFY` | No explicit predecessor grant recovered. This remains an open mapping question, not proof no generic capability exists elsewhere. |

**Boundary finding:** v4.5 `APPROVE` and `RELY` are generic capabilities in an Evidence/Decision admissibility model. The inspected text does not grant authority to issue a Closure `QUALIFIED` outcome. Likewise, its scope dimensions do not define the v4.6 remaining-reliance-subgraph calculation. Do not infer `CLOSURE_QUALIFY` from `APPROVE`/`RELY`, and do not infer Closure scope derivation from admissibility scope matching.

**Revised disposition:** v4.5 is a substantive conceptual predecessor to v4.6 capability separation, authority binding, delegation, scope matching, temporal validity, revocation and downstream reassessment. It does **not** close C08 gaps: G01-A predicate OPEN; G01-B Closure scope derivation OPEN; G02 outcome selection OPEN; G03 qualification authority/capability OPEN. No normative approval, invariant change, capability creation, Evidence/Closure state change, runtime/schema change or implementation authorization results from this reconciliation.


### 15.11 C08 G03 focused test — approval scope is not Closure transition authority

**Repository evidence inspected:** PR #119 v4.5 reconstruction file SHA `8294d0fa26493d499217375718eab293d26f4252` and PR #121 v4.6 reconstruction file SHA `815b4c24189810d3fa25ecd8f975ad5c5a20dbe4`. Both are proposals/reconstructions, not approved normative baselines; v4.5 explicitly states it is a new reconstruction, not a recovered historical GitHub artifact.

**v4.5 evidence:** §3 ACI-03/04 defines explicit capability and scope enforcement; §4 defines Approval scope matching across subject/object/action/purpose/claim/jurisdiction/time/conditions/exclusions; §11 XRI-06 prohibits implicit approval inheritance; §15 `ADM_CLOSEABLE` only closes an admissibility assessment and explicitly does not close a higher-level Audit, Decision or Closure. The source does not define a generic state-transition permission or Closure qualification capability. Its authority/delegation/approval risks remain UNKNOWN, and implementation authorization is NOT GRANTED.

**v4.6 evidence:** §5 RSI-05 requires authority review before a restricted transition. §7 lists `QUALIFIED` as a Closure outcome. §8.1's logical capability matrix lists `REVALIDATION_APPROVE`, `CLOSURE_REVOKE` and `CLOSURE_RECONFIRM`, but no `CLOSURE_QUALIFY` or generic restricted-Closure-transition capability. The source says these logical capability names are not real-account permissions. §8.4 requires capability, authority/version, approval and precondition references in every transition record; missing authority grounds require rejection or BLOCKED.

**Scope test:** `REVALIDATION_APPROVE` maps to “Approve Revalidation”; `CLOSURE_RECONFIRM` maps to “Reconfirm Closure”. Neither is expressly mapped to the distinct `QUALIFIED` outcome (retain Closure with limited scope). Applying either would infer an unproven capability scope expansion and conflict with v4.5 XRI-06's no-implicit-approval-inheritance boundary. A generic capability could exist in an uninspected authoritative registry; its global nonexistence is not established.

**G03 refined disposition:** unresolved authorization mapping, not proven implementation defect. Required evidence: (1) authoritative capability registry/effective version; (2) any generic restricted-transition capability and explicit Closure-qualification scope; (3) competent authority/delegation/approval policy and separation of duties; (4) approved mapping to the exact `QUALIFIED` transition; and (5) transition authorization record meeting v4.6 §8.4. Until recovered and approved, qualification transition authority remains UNKNOWN/BLOCKED for this audit. Do not create a capability or infer coverage from `REVALIDATION_APPROVE`/`CLOSURE_RECONFIRM`.

G01-A, G01-B and G02 remain OPEN. G03 remains OPEN with the narrower finding above. No invariant, capability, state, schema, runtime or implementation authorization changes.


### 15.12 C08 G03 — v4.0–v4.4 predecessor authority lineage

**Repository artifacts inspected:** PR #114 v4.0 (file SHA `c061bd4260aa4e4357daf411e877721e2331a4ce`); PR #115 v4.1 (`19fe322499fcef6d7cdda60ea5a770f8ddca47d3`); PR #116 v4.2 (`027b23384ec634d574ee5c653bcac43c70db654a`); PR #117 v4.3 (`75d8563a7f438dd3cf40f434b4aa7c00502a8586`); PR #118 v4.4 (`1ecd96a4e285d3f095d67041f805ec02a94c8bb0`); and PR #120 master lineage register (`df047b4865b98e1bb2b126f37e70ec6c2870a34b`). These are new Draft reconstructions, not authenticated historical originals or approved normative baselines.

| Version | Directly inspected authority-related control | What it does **not** establish for C08-G03 |
|---|---|---|
| v4.0 | Authority identity/scope/validity/continuity; Approval bound to exact object, scope and time; separate Authority and Approval proof in Closure Proof; version-A approval does not authorize version B | No restricted Closure qualification outcome or `CLOSURE_QUALIFY` permission |
| v4.1 | CTL relationships distinguish AUTHORIZES, APPROVES, PRODUCES and VERIFIES; complete ledger does not imply valid approval or authorized Closure; Closure Interface cannot grant Closure authority | Referential integrity or populated relationships do not authorize a Closure transition |
| v4.2 | Adversarial tests for stale/reused/revoked approval, scope drift, stale snapshots and Closure forgery; anti-forgery predicate is necessary, not automatic CLOSED assignment | Test/oracle result does not grant state-transition authority |
| v4.3 | NAO applies rules but is not an approval authority; invariant lifecycle transitions require their own authority and evidence; unresolved conflicts cannot be resolved by assumption | Oracle PASS or proposed registry lifecycle does not authorize `QUALIFIED` |
| v4.4 | Acquisition/custody/validation/verdict roles are distinct; explicit reopening authority; GCI proposals require registry owner, namespace, version and approval | Custody, verdict provenance or reopening authority is not a qualification-transition grant |

**Cross-version interpretation:** v4.0–v4.4 consistently separate supporting evidence/control layers from decision authority. Generic approval, ledger integrity, adversarial verification, Oracle verdict, custody, and reopening are not interchangeable with an explicit grant to issue Closure `QUALIFIED`. This aligns with the v4.5 XRI-06 no-implicit-approval-inheritance boundary and the v4.6 RSI-05/§8.4 requirement for authority review and an auditable transition authorization record.

**Approval/provenance boundary:** PR #120 §4 records no formal approval or implementation authorization established for v4.0–v4.4; PRs #114–#118 are OPEN / DRAFT / UNMERGED new reconstructions. The recovered Library text is proposal/source-conversation evidence, not independently authenticated normative authority. No global absence claim is made: an external authoritative capability registry or approval record may exist outside the inspected source set.

**G03 result:** predecessor lineage does not close the unresolved authorization mapping. Keep G03 **OPEN / UNKNOWN** pending (1) authoritative capability registry and effective version, (2) explicit scope of any generic restricted-transition capability, (3) competent authority/delegation and separation-of-duties policy, (4) approved mapping to the exact `QUALIFIED` transition, and (5) complete v4.6 §8.4 transition authorization record. Do not infer coverage from `APPROVE`, CTL relationships, NAO PASS, custody, or reopening controls. No capability or normative rule is created.


### 15.13 C08 G03 — v4.6 shared QUALIFIED label does not resolve object/action authority

**Original source recovered:** Library artifact `Markdown đã dán (1).md`, source result `turn255file0`. The artifact is user-provided conversation material; it is not independently authenticated or established as an approved normative baseline.

| Source location | Exact design meaning | C08 implication |
|---|---|---|
| v4.6 §7.2, lines 2927–2935 | Verdict lifecycle includes `QUALIFIED`: Verdict remains valid but is limited in scope; source expressly calls this the Verdict lifecycle, not Evidence | This is Verdict.QUALIFIED, not Closure.QUALIFIED |
| v4.6 §6.1, lines 4426–4435 | Closure outcomes include `QUALIFIED`: Closure is retained but reliance scope is limited | This is a separate Closure.QUALIFIED outcome |
| v4.6 §6.2, lines 4397–4410 | RSI-05 requires authority review before restricted transition | Restricted Closure transition requires authority review |
| v4.6 §7.1, lines 4467–4485 | Proposed transition capability matrix includes `CLOSURE_REVOKE` and `CLOSURE_RECONFIRM`, but no `CLOSURE_QUALIFY` row | No explicit capability-to-Closure.QUALIFIED mapping in the inspected matrix; matrix names are logical proposals, not real permissions |

**Refined finding:** the shared word `QUALIFIED` creates a potential object-domain ambiguity (Verdict versus Closure), while the transition matrix leaves the Closure qualification action unmapped. Neither the Verdict outcome nor `REVALIDATION_APPROVE` / `CLOSURE_RECONFIRM` can be assumed to authorize Closure.QUALIFIED. This is a proposal-level mapping gap, not a proven defect in an approved normative baseline or runtime.

**G03 status:** **OPEN / UNKNOWN**. Require explicit approved mapping to target object Closure + outcome QUALIFIED, with actor/capability, competent authority/delegation, scope/conditions, separation-of-duties and complete transition authorization evidence. No capability is inferred or created.


### 15.14 C08 G03 — cross-check against HPR-02 v5.0 owner-decision and governance records

Directly inspected the following Draft documents on PR #113:
- A.4 decision authority ledger (SHA `7597d12005789b2378a143cd40515a7d069c807d`);
- A.11 governance authority / decision-channel protocol (SHA `5d2527cd22d5615b8ba40187e6e0982f3af13a8f`);
- A.12 authority evidence intake templates (SHA `cdec95a8521917e9d42029f4f361cf87152592c5`);
- A.13 controlled handoff protocol (SHA `eb90f54182269c623edf7c119a3e59d95f69b885`);
- A.14 authority evidence lifecycle audit (SHA `5e94416668268c915895693b090bdd64df06c1ed`);
- A.16 documentary final review / owner decision boundary (SHA `cb789b54e7c80ef0ebf7e5407bef4746e6630032`).

| Record | Repository finding | Relevance to C08 |
|---|---|---|
| NDP-01..08 | OPEN / NOT OWNER-ACCEPTED; approver/date/rationale/contract-revision payload not evidenced in the A.4 bounded review | No accepted normative decision can be inferred from technical convergence |
| ODR-01..09 | All OPEN in owner decision register | These are not C08 decisions and cannot be repurposed as Closure qualification approval |
| O7-D01..08 | All OPEN in the non-normative ODR-07 worksheet | No selected/accepted finalization sub-decision |
| Governance authority / decision channel | NOT ESTABLISHED / NOT VERIFIED in A.11 and A.16 | No verified basis to attribute normative owner approval in the reviewed package |
| Actual authority evidence intake / handoff | NONE RECORDED in A.12–A.14 | No verified authority instrument or custody trail is available there |
| Phase A exit | NOT APPROVED in A.16 | Documentary completion does not authorize Phase B or implementation |

**Important scope qualification:** NDP/ODR/O7-D are historical v0.1/v0.2 protocol decisions, not direct decisions about v4.6 Closure.QUALIFIED. They are useful here only as evidence that the earlier owner-decision system distinguishes recommendation from acceptance and requires attributable approval. They do not themselves decide C08. The authority/channel finding is also bounded to the inspected PR #113 package; no global absence claim is made for external records.

**A.16 stop-boundary reconciliation:** A.16 says not to create another broad documentation phase without new authority evidence or a concrete defect. This C08 work remains limited to resolving and documenting the already identified v4.6 domain/action mapping gap. It does not initiate authority evidence collection, contact anyone, or bypass the stop boundary.

**G03 disposition:** OPEN / UNKNOWN. No owner approval of Closure.QUALIFIED or approved capability mapping is evidenced in the inspected records. Keep implementation authorization NOT GRANTED. Any later authority record must be submitted through a separately verified channel and assessed under A.11–A.14 before reliance.
