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
