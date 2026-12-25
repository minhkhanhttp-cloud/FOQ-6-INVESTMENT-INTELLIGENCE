# PWR-07 — EAC-C08 State-Domain Separation Proposal

**Status:** RESOLUTION PROPOSED / OPEN  
**Classification:** Cross-domain state-semantic separation gap  
**Effect:** DESIGN ONLY — non-normative proposal; no state transition or qualification effect  
**Date:** 2026-12-25

## 1. Purpose

Resolve the semantic boundary between the EAC Evidence lifecycle state `ACCEPTED_WITH_LIMITATION` and the HPR-02 Closure outcome `QUALIFIED`.

The two labels describe different governed objects and different decisions:

- `ACCEPTED_WITH_LIMITATION` is an Evidence-domain disposition: a particular Evidence item may be relied upon only within an explicitly recorded scope and limitation.
- `QUALIFIED` is a Closure-domain outcome: a Closure has undergone its own qualification/revalidation decision, within an explicit scope and with its own limitations.

They are not synonyms, equivalent states, or directly convertible values.

This proposal does not change the recovered EAC v0.1 source, HPR-02 v4.6 CSI invariants, any state dictionary, or any production state machine.

## 2. Direct source basis

### 2.1 Recovered EAC v0.1 source transcription

Source: `docs/qualification/PWR07_EAC_V0_1_RECOVERED_SOURCE_TRANSCRIPTION.md`, SHA `5850243d0cf626624a083143d4e7a291df50b6ca`.

The recovered EAC source defines:

- `ACCEPTED_WITH_LIMITATION` as an Evidence lifecycle state accepted only within an explicitly recorded limitation.
- A fail-closed rule: missing mandatory criteria must not be treated as `ACCEPTED`.
- An explicit prohibition: `ACCEPTED_WITH_LIMITATION` must not satisfy an NCR mandatory requirement when its limitation removes the ability to prove the closure condition.
- Evidence scope non-transferability: evidence accepted for one scope is not automatically accepted for another.
- A separate Evidence decision record containing accepted scope, limitations, reviewer identity/authority, decision time and decision reference.

The same transcription's M02-E06 requires reconfirmation to have its own predicate, new Evidence Snapshot, authority and approval. Recovery PASS must not automatically restore Closure PASS.

### 2.2 HPR-02 v4.6 Closure state machine

Source: PR #121, `docs/qualification/hpr02-v4.6-decision-reliance-closure-revalidation.md`, source head file SHA `815b4c24189810d3fa25ecd8f975ad5c5a20dbe4`, §7.

The v4.6 proposal defines the Closure review path:

`ACTIVE → UNDER_REVIEW → SUSPENDED → REVALIDATING`

and lists possible outcomes:

`RECONFIRMED`, `QUALIFIED` (with limitations stated), `REVOKED`, `REOPENED`, or `SUPERSEDED`.

Relevant source invariants are preserved verbatim by reference:

- CSI-05 — Revalidation Uses New Evidence Snapshot.
- CSI-06 — Reconfirmation Requires Complete Proof.
- CSI-07 — Qualification Must State Limitations.
- CSI-10 — No Closure Reactivation Without Validation.
- CSI-12 — Closure Status Must Reflect Current Reliance Eligibility.

The source also says a suspended Closure remains in history and its current reliance eligibility must be explicit.

### 2.3 Authority and maturity boundary

PR #121 is an OPEN / DRAFT reconstruction, not an approved historical normative baseline. The EAC v0.1 transcription is PROVISIONAL / DESIGN ONLY. This proposal therefore records a source-grounded semantic distinction, not an approved normative rule or implementation contract.

## 3. Finding

EAC-C08 is a **cross-domain state-semantic separation gap**.

The recovered materials use limitation language in both domains, but the limitation attaches to different objects:

| Attribute | Evidence: `ACCEPTED_WITH_LIMITATION` | Closure: `QUALIFIED` |
|---|---|---|
| Governed object | One Evidence item | One Closure |
| Decision question | May this Evidence item be relied upon, and within what bounds? | Does this Closure satisfy its qualification predicate within a declared scope? |
| Primary decision basis | EAC-01–EAC-10 and item-specific acceptance/rejection criteria | Closure-specific predicate, current Evidence Snapshot, dependency/scope impact, authority and review |
| Limitation attaches to | Evidence admissibility/use | Closure qualification result and scope |
| Decision authority | EAC reviewer/approver under the applicable authority model | Competent Closure/revalidation authority under the applicable authority model |
| Effect | Bounded admissibility of that Evidence item only | Bounded qualification of that Closure only |
| Does not establish | Closure qualification, NCR closure, HPR-02 PASS | Acceptance of every input Evidence item, global qualification, implementation authorization |

The fact that both states may carry limitations does not make their semantics interchangeable.

## 4. Proposed separation rules

These are candidate rules for competent review; they are not approved invariants.

### C08-R01 — No State Coercion

No direct mapping, cast, alias, or automatic transition is permitted from Evidence `ACCEPTED_WITH_LIMITATION` to Closure `QUALIFIED`.

### C08-R02 — Evidence Disposition Is Not Closure Disposition

An Evidence lifecycle decision may be an input to Closure assessment, but it cannot itself create, complete, or change a Closure lifecycle state.

### C08-R03 — Limitation Preservation and Propagation

Every limitation attached to an Evidence item must remain traceable when that item is referenced by a Closure assessment. The Closure assessment must record whether the limitation is applicable, non-material to the assessed predicate, scope-restricting, or disqualifying; it must not silently drop or broaden the limitation.

### C08-R04 — Mandatory Predicate Protection

If an Evidence limitation prevents proof of any mandatory Closure/NCR predicate, that Evidence item cannot satisfy that mandatory predicate. The assessment must remain non-qualified or otherwise blocked under the applicable Closure rules; it must not be promoted by aggregation or by a label conversion.

### C08-R05 — Independent Closure Decision

A Closure may reach `QUALIFIED` only through its own authorized Closure decision, against its own predicate and declared scope, using the required current/new Evidence Snapshot and dependency impact assessment. Evidence acceptance alone is insufficient.

### C08-R06 — Scope Non-Transferability

An Evidence item's accepted scope does not automatically become the Closure's qualified scope. The Closure scope must be separately identified, justified, and bounded; exclusions and dependencies must be explicit.

### C08-R07 — No Global Promotion

A `QUALIFIED` outcome for one Closure or one bounded scope does not imply qualification of another Closure, the entire HPR-02 system, an NCR set, or production operation.

### C08-R08 — Historical and Revocation Integrity

A later Evidence limitation, revocation, supersession, or validity change must trigger the applicable impact/revalidation process. It must not rewrite the prior Evidence decision or Closure history. Current Closure reliance eligibility must be reassessed under the authorized process.

## 5. Candidate decision sequence (not an automatic state machine)

1. Identify the exact Evidence item, version, decision record, accepted scope and limitation.
2. Verify that the Evidence disposition is current and valid at the relevant event/decision time.
3. Identify the exact Closure predicate(s) for which the Evidence is proposed as support.
4. Compare the Evidence accepted scope with the Closure assessment scope and dependency graph.
5. Determine whether each limitation preserves or defeats the relevant mandatory predicate.
6. Preserve all unresolved authority, temporal, provenance, independence or scope issues as `UNKNOWN` / `BLOCKED` under the applicable approved vocabulary; do not infer PASS.
7. Build the required current/new Closure Evidence Snapshot and impact/revalidation record.
8. Obtain the distinct authorized Closure review and decision.
9. Record the Closure outcome, its exact scope, limitations, exclusions, evidence references, authority, timestamp and decision reference.
10. Preserve the prior Evidence and Closure decisions as append-only history.

This sequence is an analysis protocol proposal, not permission to execute transitions or modify production state.

## 6. Prohibited equivalences and unsafe shortcuts

| Prohibited shortcut | Why it is invalid |
|---|---|
| `ACCEPTED_WITH_LIMITATION = QUALIFIED` | Different object types and decision domains |
| Evidence accepted for Scope A ⇒ Closure qualified for Scope A | Evidence admissibility does not prove the complete Closure predicate |
| Evidence limitation copied as the only Closure limitation | Closure may have additional dependencies, exclusions and predicates |
| Recovery/replay PASS ⇒ Closure QUALIFIED | Recovery correctness is not Closure qualification |
| One Closure QUALIFIED ⇒ HPR-02 PASS | Local Closure outcome cannot establish global qualification |
| A limitation is non-material because no failure was observed | Absence of observed failure is not proof that a mandatory predicate is satisfied |
| Missing authority/scope/time treated as PASS | Violates fail-closed and authority/temporal separation |

## 7. Unresolved source questions

The inspected sources establish the domain distinction but do not fully specify:

1. The complete normative predicate for Closure outcome `QUALIFIED`, distinct from `RECONFIRMED`.
2. The competent authority and exact approval record required to issue `QUALIFIED`.
3. Whether `QUALIFIED` is terminal, reusable, time-bounded, or subject to a defined revalidation interval.
4. The formal aggregation rule for multiple Evidence items with different limitations and overlapping dependencies.
5. The exact transition guards and failure outcomes when a limitation only partially covers a mandatory predicate.
6. The approved cross-reference from EAC Evidence decisions to Closure decision records and the canonical state dictionaries.

These questions remain OPEN / UNKNOWN until authoritative source and approval evidence are available. This proposal does not invent answers.

## 8. Impacted Evidence and source relationships

Potentially relevant EAC items include, without asserting a final approved mapping:

- M02-E01: Closure snapshot identity, version, state, timestamp and event watermark.
- M02-E05: Closure Survival Test across ACTIVE, SUSPENDED, REVOKED and UNDER_REVIEW.
- M02-E06: independent reconfirmation predicate, new Evidence Snapshot, authority and approval.
- M06-E01–E07: scope boundaries, object mapping, revalidation scope, qualification limitations and partial-scope tests.
- M03-E05–E07: evidence validity status, impact assessment and revalidation snapshot.
- M08-E03/E06/E08: Closure history, dependency impact and independent lineage reconstruction.

These are investigation leads only. Per-ID invariant mappings remain subject to the separate C07 mapping-granularity protocol and approval.

## 9. Required review and decisions

Before C08 can be closed:

1. Confirm the authoritative Evidence and Closure state dictionaries and their version/effectivity.
2. Confirm the competent authority for Evidence acceptance and Closure qualification, including separation of reviewer/approver roles.
3. Approve or reject C08-R01–R08 individually or through a bounded decision naming the exact rules and scope.
4. Define the Closure `QUALIFIED` predicate and distinguish it from `RECONFIRMED` using authoritative source text.
5. Approve the Evidence-to-Closure reference/limitation propagation record, if no existing approved contract covers it.
6. Reconcile the candidate EAC item mappings under C07 before treating any per-ID mapping as normative.
7. Perform independent semantic review and preserve dissent and historical versions.

## 10. Status and non-effects

- EAC-C08: **RESOLUTION PROPOSED / OPEN**.
- C08-R01–R08: **CANDIDATE / NOT APPROVED**.
- EAC v0.1 recovered source transcription: unchanged.
- HPR-02 v4.6 source and CSI-01–CSI-12: unchanged.
- No Evidence ID is accepted by this proposal.
- NCR-M01–M08 remain OPEN.
- No Closure is created, qualified, reconfirmed, reactivated, revoked or superseded by this proposal.
- HPR-02 remains FAIL / BLOCKED.
- Normative baseline remains NOT FROZEN / NOT ESTABLISHED.
- Implementation authorization remains NOT GRANTED.
- No schema, runtime, validator, workflow, test, permission or production changes are included.
