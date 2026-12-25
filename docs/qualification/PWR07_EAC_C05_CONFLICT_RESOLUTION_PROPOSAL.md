# PWR-07 — EAC-C05 Case/Closure Supersession Scope Resolution Proposal

**Status:** RESOLUTION PROPOSED / OPEN  
**Classification:** Scope mismatch; typed relationship and governance-contract boundary  
**Effect:** DESIGN ONLY — no normative approval, no Evidence Acceptance Decision, no supersession approval  
**Date:** 2026-12-25

## 1. Purpose

Resolve the mismatch in M08-E05, which currently points to HPR-02 v4.9 SR-01–SR-10 as if those gates directly governed Case/Closure supersession.

This proposal does not modify the recovered EAC v0.1 transcription, HPR-02 v4.6, HPR-02 v4.9, any invariant, or any existing relationship. It defines a reviewable design boundary and a candidate typed contract for later competent approval.

## 2. Direct source basis

### 2.1 HPR-02 v4.6 — Closure-specific rule

Source: PR #121, head `603881bfc77bb2498872533c295054e39f9256f0`, file `docs/qualification/hpr02-v4.6-decision-reliance-closure-revalidation.md`, §7.

The proposed Closure lifecycle explicitly permits `SUPERSEDED` as an outcome and requires reference to the prior Closure. CSI-09 states: **“Superseding Closure Must Reference Previous Closure.”**

Related Closure controls include:
- CSI-01 — Closure Identity Is Immutable.
- CSI-02 — Suspension Does Not Delete History.
- CSI-03 — Suspension Scope Must Be Explicit.
- CSI-04 — Reopening Requires Authority.
- CSI-05 — Revalidation Uses New Evidence Snapshot.
- CSI-06 — Reconfirmation Requires Complete Proof.
- CSI-07 — Qualification Must State Limitations.
- CSI-08 — Revocation Must Preserve Prior Closure.
- CSI-10 — No Closure Reactivation Without Validation.
- CSI-11 — No Silent Suspension Removal.
- CSI-12 — Closure Status Must Reflect Current Reliance Eligibility.

This is a Closure-specific lifecycle and history boundary. CSI-09 itself establishes a prior-Closure reference requirement; it does not enumerate a complete ten-gate supersession audit equivalent to SR-01–SR-10.

### 2.2 HPR-02 v4.9 — Invariant-specific audit

Source: PR #124, head `2a41ef2d3ef6c4da55461046112a0e43721b87ea`, file `docs/qualification/hpr02-v4.9-normative-baseline-freeze-cross-version-conflict-qel.md`, §5.3.

Section 5.3 explicitly titles the mechanism **Invariant Supersession Audit**. SR-01–SR-10 require:
1. Exact identity/version of the old invariant.
2. Exact identity/version of the new invariant.
3. Semantic difference analysis.
4. Explicit replacement scope.
5. Effective time.
6. Authority permitting supersession.
7. Approval record.
8. Migration impact assessment.
9. Review of affected dependencies.
10. Non-overwritable supersession history.

Section 5.3 says a proposed `SUPERSEDES` relationship remains `PROPOSED_SUPERSESSION` or `UNKNOWN` when a material gate is missing. Section 5.4 distinguishes full, partial and conditional supersession outcomes.

The subject of SR-01 and SR-02 is expressly an **invariant**, not a Case or Closure.

## 3. Finding

EAC-C05 is a **scope mismatch** in the EAC crosswalk:

- M08-E05 concerns historical Case/Closure lineage and a supersession record.
- v4.6 CSI-09 is a Closure-specific requirement to reference the previous Closure.
- v4.9 SR-01–SR-10 is an Invariant-specific supersession audit.
- The inspected sources do not establish that the SR contract has been approved for direct application to Case/Closure objects.

Therefore:
- Do not label SR-01–SR-10 as the governing Case/Closure supersession contract.
- Do not infer that CSI-09 alone supplies every approval, temporal, impact and audit-history gate.
- Do not mark a Case or Closure as superseded solely because an SR checklist was completed.
- Do not equate Case succession/reopening with Closure supersession. They are distinct relationship/lifecycle events and require typed records.

This is a demonstrated mapping-scope defect in the candidate crosswalk, not proof of an implementation defect in either source artifact.

## 4. Proposed typed relationship boundary

Maintain separate relationship types and records:

| Relationship type | Subject | Meaning | Source/design boundary |
|---|---|---|---|
| `INVARIANT_SUPERSESSION` | Old/new invariant versions | Invariant replacement under SR-01–SR-10 | v4.9 §5.3–5.4 |
| `CLOSURE_SUPERSESSION` | Prior/new Closure versions | A new Closure supersedes a prior Closure while preserving history and reliance boundaries | v4.6 CSI-01–CSI-12; candidate contract below |
| `CASE_SUCCESSION` | Prior/new Case identities | Case predecessor/successor or reopening lineage | Must remain a typed Case relationship; not automatically a Closure or invariant supersession |

A record of one type must not satisfy another type's acceptance gates by implication.

## 5. Candidate Closure Supersession Contract (CSC-01–CSC-10)

The following is a design proposal, not a recovered or approved invariant set. It is intended to make the v4.6 Closure-specific requirements reviewable without claiming that v4.9 SR gates automatically apply.

| Candidate gate | Required evidence | Source alignment |
|---|---|---|
| CSC-01 — Prior Closure identity | Exact prior Closure ID and immutable version | CSI-01, CSI-09 |
| CSC-02 — Successor Closure identity | Exact new Closure ID/version; no identity overwrite | CSI-01 |
| CSC-03 — Lineage and reason | Explicit prior-to-new reference, relationship type and reason | CSI-09; preserve history under CSI-02/08 |
| CSC-04 — Basis comparison | Compare prior and new decision basis, evidence snapshot and material limitations | CSI-05/06/07 |
| CSC-05 — Replacement scope | Explicit objects, claims, dependencies and reliance scope replaced; identify excluded scope | CSI-03/07/12 |
| CSC-06 — Effective time | Effective time and event boundary for the new Closure; preserve prior temporal history | Candidate clarification; not fully specified by CSI-09 |
| CSC-07 — Transition authority | Actor, capability, authority scope and validity for the supersession transition | CSI-04 plus applicable authority-control contract |
| CSC-08 — Approval record | Approval reference tied to exact prior/new Closure versions and scope | Candidate clarification; approval detail not enumerated by CSI-09 |
| CSC-09 — Dependency/reliance impact | Affected Case, Evidence, decisions, dependencies and current reliance eligibility assessed | CSI-07/12 and applicable dependency controls |
| CSC-10 — Immutable history and safe terminal state | Preserve prior Closure and transition history; no silent deletion, reactivation or status rewrite | CSI-01/02/08/10/11 |

The competent authority must determine whether CSC-01–CSC-10 are sufficient, whether additional controls are required, and whether any gate may be combined. No candidate gate is approved by this proposal.

## 6. Case lineage is not Closure supersession

M08-E01–E04 and M08-E08 concern Case identity, predecessor/successor links, reopening, Closure history and independent lineage reconstruction. These should use typed Case and Closure relationship records.

In particular:
- A reopened Case must retain its prior Case reference and authorized reason; reopening is not proof that a prior Closure was superseded.
- A successor Case does not automatically replace a Closure.
- A new Closure may supersede a prior Closure only through an explicit Closure relationship and its authorized contract.
- Case succession and Closure supersession may be linked, but neither relationship substitutes for the other.

## 7. Corrected M08-E05 crosswalk wording

Replace the current candidate mapping description:

> “Supersession record satisfies SR-01–SR-10, with approval and effective scope.”

With the following proposed wording:

> “Typed supersession/lineage record. For Closure supersession, apply the Closure-specific contract approved for the applicable baseline, including prior-Closure reference (v4.6 CSI-09), immutable identity/history, explicit scope, authority, effective time, approval, impact and reliance controls. v4.9 SR-01–SR-10 apply to Invariant Supersession only unless a competent authority explicitly approves a versioned applicability bridge. Case succession/reopening remains a separate typed relationship.”

**Matrix disposition:** Semantic = PARTIAL pending approved Case/Closure contract; Temporal = PARTIAL; Conflict = EAC-C05 OPEN; Final = PENDING. No Evidence Acceptance Decision is implied.

## 8. Required decisions before closure

1. Identify the competent authority for approving Case/Closure supersession semantics.
2. Decide whether CSC-01–CSC-10 is acceptable, requires amendment, or must be replaced.
3. Approve the typed relationship vocabulary and registry ownership.
4. Determine the exact applicability boundary between Case succession, Closure supersession and Invariant supersession.
5. Establish whether any historical records need reclassification; do not rewrite them without an authorized migration and preserved lineage.
6. Define independent verification and evidence requirements before any real Case/Closure supersession is accepted.

Until these decisions are evidenced, M08-E05 remains PENDING and no Case/Closure supersession is accepted by this proposal.

## 9. Status and non-effects

- EAC-C05: **RESOLUTION PROPOSED / OPEN**.
- M08-E05: **PARTIAL / PENDING**.
- HPR-02 v4.6 and v4.9 source files: unchanged.
- Recovered EAC v0.1 transcription: unchanged.
- SR-01–SR-10: unchanged and confined to their explicit Invariant Supersession scope.
- No invariant is created, modified, renamed or superseded.
- No Evidence ID is accepted; NCR-M01–M08 remain OPEN.
- No baseline freeze, HPR-02 state transition, Phase A approval, Phase B authorization or implementation authorization is granted.
