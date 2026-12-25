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


## 11. C08-G01 / C08-G02 — Cross-version source investigation

**Investigation date:** 2026-12-25  
**Method:** Direct inspection of the reconstructed version files on PR heads #114, #121, #122 and #124, plus the master lineage register on PR #120. These are Draft reconstructions, not approved historical baselines.

### 11.1 v4.0 — no explicit Closure outcome definition located

Inspected PR #114 file `hpr02-v4.0-end-to-end-decision-evidence-traceability-closure-proof.md` (SHA `c061bd4260aa4e4357daf411e877721e2331a4ce`). The targeted search found no occurrence of `QUALIFIED`, `RECONFIRMED`, or an explicit qualification-predicate definition. This is a bounded search result for that reconstructed file, not proof that no relevant material exists in any other source artifact.

**Disposition:** v4.0 does not presently supply a source-grounded definition for C08-G01/G02.

### 11.2 v4.6 — outcomes listed, semantics not defined

PR #121 §7 lists possible Closure outcomes as `RECONFIRMED`, `QUALIFIED` (with limitations stated), `REVOKED`, `REOPENED`, or `SUPERSEDED`. CSI-05 requires a new Evidence Snapshot for revalidation; CSI-06 requires complete proof for reconfirmation; CSI-07 requires qualification limitations to be stated; CSI-10 prohibits reactivation without validation; CSI-12 requires Closure status to reflect current reliance eligibility.

However, the inspected §7 does not define:
- a complete predicate for `QUALIFIED`;
- the semantic difference between `QUALIFIED` and `RECONFIRMED`;
- whether either outcome is terminal, time-bounded or reusable;
- a decision table assigning conditions to the listed outcomes.

**Finding:** v4.6 establishes that the labels are separately listed outcomes and supplies related invariants, but does not define their complete semantics. It would be unsafe to infer that `QUALIFIED` is a weaker/stronger form of `RECONFIRMED`, or that one automatically follows the other.

### 11.3 v4.7 — distinct lifecycle layers and a reconfirmation predicate

PR #122 expressly separates four outcomes: Technical Recovery, Historical Integrity, Decision Revalidation and Closure Reconfirmation. It states that system recovery does not automatically restore decision validity, authority or Closure.

Section 10 says:
- `RECOVERY_VERIFIED` does not reactivate Closure.
- `RECOVERY_VERIFIED`, `DECISION_REVALIDATED` and `CLOSURE_RECONFIRMED` must remain distinct.
- A Closure Reconfirmation Predicate is proposed: `CR = H AND G AND E AND A AND V AND D AND I`, where H = verified historical consistency; G = reconstructed/reconciled reliance graph; E = valid evidence chain and admissibility; A = verified authority continuity; V = reassessed relevant verdicts; D = no material UNKNOWN decision dependencies; I = completed independent review.
- Any UNKNOWN, BLOCKED or FAIL condition prevents Closure reconfirmation.

This gives a candidate predicate for **reconfirmation**, not for the separate v4.6 outcome `QUALIFIED`. It therefore does not close C08-G01. Nor does it define whether reconfirmation is a prerequisite, alternative, or subsequent review to qualification.

### 11.4 v4.9 — qualification decision is a distinct top-level governance layer

PR #124 §2.1 places Qualification Decision at N8, after Governance Authority, Normative Baseline, Requirement, Invariant, Test Specification, Execution Evidence and Verdict. Section 7.1 gives the traceability chain ending in `QUALIFICATION DECISION` and §7.2 includes `qualification_scope`, `qualification_status` and `known_exceptions[]` in the QEL record.

Section 13 defines the proposed Qualification Block Predicate `QB = N ∧ C ∧ S ∧ Q ∧ I`. It explicitly says that even `QB = TRUE` only makes the package eligible for qualification consideration; it does not itself create a qualification decision.

This is a **system/package qualification governance gate**, not a definition of the v4.6 Closure outcome `QUALIFIED`. Conflating the two would cross object/scope domains without an approved mapping.

### 11.5 Master lineage corroboration

PR #120 §10.5 records that no approved HPR-02 Canonical Invariant Registry, normative baseline freeze manifest, complete source-to-version lineage, or authorized cross-version conflict-resolution record was established by the inspected evidence. It also explicitly states that v4.9's Qualification Block Predicate is not a qualification decision.

This confirms that the inspected cross-version material cannot be treated as an approved authority for filling the missing Closure outcome semantics.

## 12. Updated C08-G01 / C08-G02 dispositions

| Gap | Finding | Disposition |
|---|---|---|
| C08-G01 — exact Closure `QUALIFIED` predicate | v4.6 names the outcome but does not define its predicate; v4.7 defines a reconfirmation predicate, not a qualification predicate; v4.9 QB is package-level eligibility only | **OPEN / NOT DEFINED IN INSPECTED SOURCES** |
| C08-G02 — `QUALIFIED` vs `RECONFIRMED` | v4.6 lists both separately; v4.7 defines reconfirmation layer but not its relation to qualification | **OPEN / SEMANTIC RELATION UNKNOWN** |

### 12.1 Safe interim interpretation

Until an authoritative, approved source resolves the gaps:

1. Preserve `QUALIFIED` and `RECONFIRMED` as distinct labels exactly as listed in v4.6; do not merge, alias, order, or transition between them.
2. Treat the v4.7 CR predicate solely as a proposed Closure Reconfirmation predicate, not as the `QUALIFIED` predicate.
3. Treat v4.9 QB solely as a proposed package-level gate for eligibility to be considered for a qualification decision, not as a Closure state predicate or qualification decision.
4. Do not issue a Closure `QUALIFIED` decision from the inspected Draft materials alone.
5. Preserve both gaps as UNKNOWN / OPEN; do not invent terminality, expiry, sequencing, or outcome precedence.

This interim interpretation is a conservative source-handling rule for this audit, not a new approved normative invariant.

## 13. Required source recovery to close G01/G02

The next recovery pass must seek, in order:

1. The original owner-provided HPR-02 source conversation/Library segment defining Closure qualification outcomes, including any outcome decision table.
2. Any authoritative Closure schema/state dictionary or Closure decision contract that defines `QUALIFIED` and `RECONFIRMED` separately.
3. Approval/authority evidence establishing which source/version is competent and effective.
4. Any explicit transition/precedence mapping, including whether reconfirmation may yield qualification or is a separate decision outcome.
5. Exact source lineage and effective-time metadata.

If none is recovered, record G01/G02 as unresolved source gaps. Do not fill them by drafting a convenient predicate.


## 14. Correction after recovery of the original owner-provided v4.6 source

**Source recovered:** Library file `Markdown đã dán (1).md`, HPR-02 v4.6 section, lines 4395–4474 (Files citation marker available in the audit record). This is the original owner-provided Library artifact located after the initial GitHub-only comparison. It is stronger source evidence for the wording than the reconstructed PR #121 file, but its original message/export metadata and independent authentication remain unverified; the content itself labels the lifecycle as a proposal (`Tôi đề xuất`).

The recovered source explicitly states:

- `RECONFIRMED`: “Closure được xác nhận lại.”
- `QUALIFIED`: “Closure được giữ nhưng phạm vi bị giới hạn.”
- `REVOKED`: Closure no longer has reliance effect.
- `REOPENED`: Closure returns to the processing procedure.
- `SUPERSEDED`: Closure is replaced by a new Closure.

This changes the prior finding: the high-level semantic distinction between `QUALIFIED` and `RECONFIRMED` is **present in the original owner-provided v4.6 text**. The earlier statement that the semantic relation was wholly unknown was too broad and is superseded by this more precise finding.

### 14.1 Revised C08-G01

The source defines the **meaning** of `QUALIFIED` at a high level: Closure is retained, but its reliance scope is restricted.

It does not define a complete decision predicate for:
- how the retained scope is calculated and proven;
- which conditions permit retaining a limited Closure rather than suspending/reopening/revoking it;
- how affected and unaffected dependencies are partitioned;
- what evidence, authority and independent review are mandatory for the limited-scope outcome;
- how limitations are represented, reviewed, expired or changed.

**Revised disposition:** G01 is **PARTIALLY RESOLVED AT SEMANTIC-DESCRIPTION LEVEL; DECISION PREDICATE AND GUARDS NOT DEFINED**.

### 14.2 Revised C08-G02

The source explicitly differentiates the outcomes:
- `RECONFIRMED` = Closure is confirmed again.
- `QUALIFIED` = Closure is retained with a restricted scope.

The accompanying CSI-06 says reconfirmation requires complete proof; CSI-07 says qualification must state limitations. This supports distinct outcome semantics, but does not fully define whether reconfirmation necessarily implies full original scope or how the two outcomes are selected in every case.

**Revised disposition:** G02 is **SEMANTIC DISTINCTION SOURCE-RECOVERED; FORMAL OUTCOME-SELECTION / TRANSITION RULES OPEN**.

### 14.3 Corrected interim interpretation

1. Do not treat `QUALIFIED` as an Evidence state. It is a Closure outcome.
2. Do not treat `QUALIFIED` as equivalent to `RECONFIRMED`.
3. Interpret `QUALIFIED` only at the recovered source's stated level: Closure retained with restricted reliance scope.
4. Do not infer the precise limited scope, predicate, transition guard, authority or expiry rules; those remain undefined.
5. Interpret `RECONFIRMED` as confirmation again, with CSI-06's complete-proof requirement and the v4.7 proposed CR predicate as a separate reconfirmation design lead, not as a definition of `QUALIFIED`.
6. Retain the v4.9 QB as a package-level eligibility gate, not as a Closure outcome predicate.
7. Because the source is a proposal and its provenance/approval metadata is not independently authenticated, these definitions are source-recovered design semantics, not an approved normative baseline.

### 14.4 Revised gap status

| Gap | Revised finding | Status |
|---|---|---|
| C08-G01 — `QUALIFIED` meaning | Closure retained with limited scope; source text recovered | **PARTIALLY RESOLVED** |
| C08-G01 — complete predicate/guards | No exact scope calculation, mandatory proof set or outcome guard recovered | **OPEN** |
| C08-G02 — `QUALIFIED` vs `RECONFIRMED` | Distinct high-level meanings explicitly recovered | **SEMANTIC DISTINCTION RECOVERED** |
| C08-G02 — formal selection/transition semantics | Relationship and outcome-selection conditions not defined | **OPEN** |

The original source's v4.6 wording must be preserved verbatim in any future reconstruction. The PR #121 reconstruction should be corrected only through a separately reviewed source-fidelity process; this C08 proposal does not edit it.


### 14.5 Additional authority/transition finding from original v4.6 §7–9

The recovered owner-provided v4.6 source continues beyond §6.1 and provides a transition capability matrix (§7.1), separation-of-duties rules (§7.2), authority invariants ATI-01–ATI-10 (§7.3), and a transition authorization record (§7.4).

The capability matrix explicitly includes:
- `REVALIDATE`
- `REVALIDATION_APPROVE`
- `CLOSURE_REVOKE`
- `CLOSURE_RECONFIRM`

It does **not** list a distinct `CLOSURE_QUALIFY` capability in the inspected matrix. This is a bounded observation about that matrix, not proof that no such capability exists elsewhere.

The transition record requires `precondition_results`, `capability_ref`, `authority_ref`, `authority_version`, `transition_rule_version`, `approval_ref`, timestamp, reason and resulting state. Missing authority basis requires rejection or BLOCKED.

The source also proposes a `REVALIDATION_CLOSEABLE` predicate, including event verification, graph snapshot, impact assessment, authority, verdict provenance, independent review when required and closure conditions. However, it does not map that predicate to a choice between `QUALIFIED` and `RECONFIRMED`.

**New investigation lead:** G03 (competent authority/capability for a Closure `QUALIFIED` outcome) remains OPEN. The missing `CLOSURE_QUALIFY` entry may be an authority-model coverage gap, but must not be declared a defect until the complete authoritative capability registry and approval status are recovered.

## 15. Historical lineage check — HPR-02 v1.0–v3.9 (PR #83–#112)

### 15.1 Search boundary and method

The repository PR series #83–#112 was inspected as 30 separate Draft/Open documentation proposals. Changed-file inventories were obtained for representative early versions (#83–#86, #93, #103–#104, #107); complete PR patches were retrieved and searched across the full #83–#112 range for `QUALIFIED`, `RECONFIRMED`, `CLOSURE_QUALIFY` and Closure/qualification-scope formulations. The PRs target `main` and are not thereby an integrated or approved baseline.

### 15.2 Findings

| Source range | Direct observation | C08 relevance |
|---|---|---|
| v1.0–v1.3, PR #83–#86 | No Closure outcome enum or explicit `QUALIFIED` / `RECONFIRMED` pair found in inspected patches. v1.0 discusses lifecycle closure and conjunctive readiness gates; v1.2 covers decision dependency/approval; v1.3 uses E4 as bounded qualification for evidence claims. | No demonstrated predecessor for the v4.6 Closure outcome semantics. |
| v1.4–v1.9, PR #87–#92 | No `RECONFIRMED` or `CLOSURE_QUALIFY` transition/capability found in inspected patches. | No demonstrated Closure outcome lineage. |
| v2.0–v2.9, PR #93–#102 | Qualification is used for evidence/source qualification, bounded claims, and the Qualification Gate ledger/dependency model. v2.8–v2.9 define QG-12 as end-to-end closure and qualification decision, but no Closure `QUALIFIED` outcome paired with `RECONFIRMED` was found. | Qualification Gate closure is a different object/domain; it cannot be treated as the v4.6 Closure lifecycle outcome. |
| v3.0–v3.9, PR #103–#112 | v3.0–v3.1 define gate-state/aggregate outcomes such as `NOT QUALIFIED / BLOCKED`. v3.5 uses “qualified or unresolved” as a generic evidentiary conclusion, and v3.9 uses “unqualified closure” in a dependency-completeness context. No `RECONFIRMED` outcome or `CLOSURE_QUALIFY` capability was found. | These are gate/claim/closure-completeness usages, not a versioned Closure outcome contract. |

### 15.3 Lineage conclusion

Within the inspected repository PR series #83–#112, the paired Closure outcomes `QUALIFIED` and `RECONFIRMED` are **not evidenced as inherited from v1.x–v3.x**. The first directly recovered definition in the currently available source set remains the owner-provided HPR-02 v4.6 conversation material: `RECONFIRMED` means the Closure is reconfirmed; `QUALIFIED` means the Closure is retained with a limited scope. That source uses proposal language and its original message/export metadata and independent authentication remain unverified; it is recovered proposal text, not approved normative authority.

This result narrows the lineage question but does not prove the terms were first invented in v4.6 across all historical conversations, private artifacts, or uninspected sources. Record the earlier-source lineage as **NOT FOUND within repository PR #83–#112; historical conversation/library completeness still OPEN**.

### 15.4 Consequences for C08

1. Preserve the v4.6 high-level semantic distinction as recovered proposal wording; do not erase it or elevate it to normative status.
2. Do not map v2.x/v3.x `QUALIFICATION GATE` states or generic “qualified” evidence/claim language into `Closure.QUALIFIED`.
3. Continue G01/G02 work on the missing transition predicate, exact restricted reliance scope, proof package, and selection rules.
4. Continue G03 work on authority/capability coverage. The absence of `CLOSURE_QUALIFY` in the v4.6 inspected capability matrix remains a lead, not a proven defect.
5. No invariant is superseded, no capability is added, no evidence is accepted, and no baseline or production state changes.

## 16. v4.6–v4.9 predicate and domain cross-check

Direct PR-patch review of #121–#124 refines the C08 boundary:

| Version / PR | Recovered rule | What it establishes | What it does not establish for C08 |
|---|---|---|---|
| v4.6 / #121 | `REVALIDATION_CLOSEABLE = E ∧ G ∧ I ∧ A ∧ V ∧ R ∧ C`; CSI-06 requires complete proof for reconfirmation; CSI-07 requires qualification to state limitations. | A general revalidation closeability predicate and a requirement to state limitations for qualification. | No decision rule selecting `QUALIFIED` versus `RECONFIRMED`; no precise limited-scope computation or separate qualification predicate. |
| v4.7 / #122 | `CR = H AND G AND E AND A AND V AND D AND I`; any UNKNOWN/BLOCKED/FAIL prevents Closure reconfirmation. `RECOVERY_VERIFIED`, `DECISION_REVALIDATED`, and `CLOSURE_RECONFIRMED` are distinct. | A dedicated reconfirmation predicate and separation of technical recovery from decision/Closure validity. | No corresponding `QUALIFIED` predicate or rule for partial/limited reliance. |
| v4.8 / #123 | `ACTIVE_post implies CR = TRUE`; separate fields for reliance revalidation, independent review, and Closure reconfirmation status. | Closure activation after recovery is guarded by reconfirmation; related statuses must not be collapsed into one field. | No limited-scope `QUALIFIED` path or state-domain mapping to Evidence admission. |
| v4.9 / #124 | QEL includes `qualification_scope`, `qualification_status`, `known_exceptions[]`; `QB = N ∧ C ∧ S ∧ Q ∧ I`; `QB = TRUE` only makes a package eligible for qualification consideration. | Package-level qualification readiness and explicit scope/exceptions; no automatic qualification decision. | `QB` is not a Closure state predicate and cannot be reused as `Closure.QUALIFIED`. |

### 16.1 C08 implications

1. The reconfirmation side has a candidate predicate in v4.7 (`CR`) and a downstream activation guard in v4.8; these are design proposals, not approved normative rules.
2. The qualification side has only a high-level outcome meaning plus CSI-07's requirement to state limitations in v4.6. No equivalent predicate or transition-selection rule is recovered in v4.6–v4.9.
3. The v4.6 `REVALIDATION_CLOSEABLE` predicate, v4.7 `CR`, and v4.9 `QB` are three different controls. They must not be treated as interchangeable or combined without an approved semantic bridge.
4. v4.9's `qualification_scope` / `qualification_status` fields are QEL package metadata; their names do not establish a Closure lifecycle state.
5. G01/G02 remain OPEN for the missing `QUALIFIED` predicate, limitation/scope derivation, minimum proof set, and outcome selection rule. G03 remains OPEN for transition authority/capability coverage.

## 17. C08 deep-dive — limited reliance, scope derivation and authority

### 17.1 Newly recovered source constraints

The owner-provided v4.6 source adds material constraints relevant to a limited Closure outcome:

- Impact classes are DIRECT, TRANSITIVE, CONDITIONAL, POTENTIAL, NONE and UNKNOWN. `NONE` requires proof that no impact path exists within the examined scope; UNKNOWN cannot be collapsed into NONE.
- Reliance edges carry `reliance_scope`, `materiality`, `mandatory`, conditions, temporal validity and provenance. Materiality M0–M4 distinguishes unrelated, reference, supporting, material and mandatory dependencies.
- The suspension policy proposes S0 (monitor), S1 (limit reliance in the affected scope for limited or uncertain impact), and S2 (suspend the affected Closure where a critical basis may be lost). Selection is to depend on materiality, certainty and impact scope; S2 is not automatic for every event.
- If an M4 dependency is affected and no replacement basis can be proven, the Closure must not continue to be presented as fully confirmed.
- RSI-04 requires explicit revalidation scope; RSI-05 requires authority review before a restricted transition; RSI-07 prevents failed revalidation from producing a PASS Closure; RSI-08 prevents a BLOCKED case from being marked complete.
- The transition flow includes AUTHORITY_REVIEW before REVALIDATION_IN_PROGRESS and later review before CLOSED. The capability matrix separately names `CLOSURE_RECONFIRM` but does not name a qualification-specific capability.

### 17.2 Candidate scope derivation — investigative model only

The source does not define a complete algorithm for the limited scope of `QUALIFIED`. The following is a traceable investigation model, **not a proposed normative predicate**:

1. Freeze the relevant Change Event, graph snapshot, graph/rule versions and event sequence.
2. Enumerate all downstream Closure reliance paths, including direct and transitive paths; retain edge type, scope, mandatory flag, materiality, conditions and temporal validity.
3. Classify each affected path as DIRECT, TRANSITIVE, CONDITIONAL, POTENTIAL, NONE or UNKNOWN; preserve UNKNOWN where graph completeness or conditions are unresolved.
4. Identify the affected reliance sub-scope and the unaffected/replacement-supported sub-scope. Do not infer that an unlocated path is NONE where the graph is incomplete.
5. For every M4 dependency, record whether it remains valid, is invalidated, is conditionally affected, is unknown, or has a separately admissible replacement basis. The source explicitly blocks representing the Closure as fully confirmed when an affected M4 basis has no proven replacement.
6. State the exact permitted reliance scope and excluded scope, affected Decisions/Claims/Closure objects, conditions, known exceptions and review triggers. A label such as “limited” without these boundaries does not satisfy CSI-03/CSI-07/RSI-04.
7. Preserve the prior Closure and its historical scope; the restriction changes current reliance eligibility, not historical truth.

**Unresolved design questions:** whether `QUALIFIED` may be used when a mandatory M4 dependency is removed but a substitute basis exists; what minimum residual basis must remain; whether the qualified scope is defined by graph nodes, reliance edges, Decisions, claims, purposes, time windows, or a combination; how conditional and potential paths affect exclusions; and when the limited state expires or must be revalidated. These cannot be answered from the recovered source.

### 17.3 Candidate outcome discrimination — not normative

| Observed result after scoped revalidation | Candidate disposition to investigate | Source constraint / open issue |
|---|---|---|
| No material reliance impact is found within a demonstrably complete scope; all required proof and authority checks pass | `RECONFIRMED` is the plausible candidate | Exact transition criteria still need authoritative confirmation. |
| Impact is bounded to an identifiable scope; the remaining reliance basis may still be sufficient; limitations can be explicitly enforced | `QUALIFIED` is the plausible candidate | No formal sufficiency test, scope algorithm or qualified-state predicate recovered. |
| A potentially critical M4 basis is affected and no replacement can be proven | Do not represent Closure as fully confirmed; likely suspend/block pending resolution | Source supports this prohibition, but does not fully specify whether `SUSPENDED`, `BLOCKED`, or another state is the required result in every case. |
| Impact or graph completeness is UNKNOWN, and the affected scope cannot be bounded safely | Do not infer `QUALIFIED` merely because a smaller scope can be written down | Need an authoritative UNKNOWN/containment policy and scope-completeness test. |
| Revalidation fails | No PASS Closure; do not route to `QUALIFIED` by default | RSI-07; the exact terminal/next state remains to be reconciled. |

### 17.4 Authority and transition contract gap

The recovered v4.6 matrix maps `CLOSURE_RECONFIRM` and `CLOSURE_REVOKE`, but has no explicit `CLOSURE_QUALIFY`. Separately, RSI-05 says authority review is required before a restricted transition, and ATI-01–ATI-10 require authorized actor, capability matching, scope-specific authorization, delegation continuity, separation of duties, no self-approval, revocation propagation and preserved authority snapshot. The transition authorization record requires actor, capability, authority/version, rule version, preconditions, approval reference, timestamp, reason and resulting state; missing authority basis must reject or BLOCK the transition.

This is a concrete **mapping gap in the inspected proposal artifacts**, not yet proof of a normative defect. The complete authority registry, role/capability bindings, approval policy and any alternative generic restricted-transition capability have not been recovered. Do not add `CLOSURE_QUALIFY` or assume `CLOSURE_RECONFIRM` authorizes qualification.

### 17.5 Updated C08 gap register

| Gap | Evidence recovered | Still missing | Status |
|---|---|---|---|
| G01-A — qualification eligibility | S1 restricted reliance; CSI-07; M4 replacement prohibition; RSI-04/05/07/08 | Formal minimum residual basis and qualification predicate | OPEN |
| G01-B — scope derivation | Graph edges carry scope/materiality/mandatory/conditions/time/provenance; impact classes defined | Canonical scope algorithm, completeness proof, excluded-scope representation | OPEN |
| G02 — outcome selection | High-level `QUALIFIED` and `RECONFIRMED` meanings; S0/S1/S2 response levels | Deterministic precedence, handling of mixed/conditional/unknown impact, failed/blocked routes | OPEN |
| G03 — authority | RSI-05, ATI-01–ATI-10, transition record contract; `CLOSURE_RECONFIRM` exists | Authorized capability/policy for restricted qualification transition and approval separation | OPEN |

All findings remain proposal-level. No invariant is approved, superseded or frozen; no capability is created; no Evidence or Closure state is accepted; no runtime/schema change or implementation authorization is made.


## 18. v4.5 → v4.6 authority and scope lineage check

**Investigation date:** 2026-12-25. **Source:** owner-provided Library artifact `Markdown đã dán (1).md`, HPR-02 v4.5 sections 2–15 and v4.6 sections 5–7. The artifact is proposal text; its original message/export metadata and independent authentication are not established. It is source-recovery evidence, not an approved normative baseline.

### 18.1 v4.5 controls recovered

The v4.5 proposal already specifies an Evidence/Decision admissibility authority model:

- Capability separation: `ACCESS`, `ACQUIRE`, `ATTEST`, `APPROVE`, `RELY`; an actor may exercise only a capability supported by an authority basis.
- Authority binding fields include actor identity, authority reference, capability, object/evidence/purpose/jurisdiction scopes, validity interval, delegation, revocation and verification status.
- Authority continuity invariants ACI-01–ACI-10 cover identity/source traceability, explicit capability, scope enforcement, delegation continuity, expiry, revocation, non-self-assertion and historical preservation.
- Evidence admissibility invariants EAI-01–EAI-12 cover purpose/claim scope, identifiable authority, matching approval scope, jurisdiction, temporal validity, restrictions, conditional use, rejection traceability, versioning and reliance constraints.
- Global invariants GAI-454–GAI-470 include authority-source traceability, actor capability enforcement, delegation continuity, approval scope/temporal validity, jurisdiction, no retroactive authorization, explicit exclusions, conditional enforcement, evidence-to-decision traceability, downstream impact propagation and reassessment authority.
- AC-03–AC-09 and ADM_CLOSEABLE explicitly require capability distinction, delegation, approval scope, temporal validity, clock uncertainty, exclusion history and conditional enforcement. The v4.5 source itself records these as proposed design controls and leaves source authority/reconstruction/verification risks UNKNOWN or pending.

### 18.2 Cross-version mapping (bounded)

| v4.5 source control | v4.6 control / subject | Lineage assessment |
|---|---|---|
| ACCESS/ACQUIRE/ATTEST/APPROVE/RELY capability separation | EVENT_REGISTER, IMPACT_ASSESS, CLOSURE_SUSPEND, REVALIDATE, REVALIDATION_APPROVE, CLOSURE_RECONFIRM, CLOSURE_REVOKE, etc. | Same general principle of capability-specific authorization; v4.6 specializes it to Change Event and Closure transitions. Not a demonstrated one-to-one inheritance of capability identifiers. |
| ACI-03 explicit capability; ACI-04 scope enforcement | ATI-01/02 capability-to-transition matching; ATI-03 scope-specific authorization | Strong semantic predecessor; v4.6 extends authorization from evidence/decision use to lifecycle transitions. |
| ACI-05/06 delegation traceability and non-expansion | ATI-04 delegation continuity | Direct conceptual continuity; exact normative lineage/approval remains unproven. |
| ACI-07/08 expiry and revocation propagation | ATI-08 authority revocation propagation; transition authorization record with authority version | Related control intent; v4.6 transition-time enforcement and snapshot fields are more specific. |
| ACI-09 no self-asserted authority; GAI-455 actor capability enforcement | ATI-01/02/05/06 authorized actor, capability matching, separation of duties and no self-approval | Semantic predecessor, with v4.6 operationalized around state transitions. |
| EAI-04 / GAI-457 approval scope matching; v4.5 authority binding scopes | RSI-04 explicit revalidation scope; RSI-05 authority review before restricted transition; ATI-03 | Scope/approval discipline carries forward in principle. v4.5 scopes are authority/evidence/purpose/jurisdiction dimensions; v4.6 adds reliance-graph/revalidation scope. These are related but not interchangeable scope models. |
| EAI-06 / GAI-458 temporal validity; ACI-07 | v4.6 edge temporal validity and authority-version/time-bound transition records | Temporal validity is a predecessor; v4.6 applies it to reliance paths and transition authorization. |
| GAI-468/469/470 evidence-to-decision traceability, downstream impact, reassessment authority | v4.6 Reliance Graph, Impact Classifier, RSI-04/05 and revalidation flow | Clear conceptual expansion from admissibility change to downstream Closure impact/revalidation. |
| GAI-471/472 historical decision preservation and no silent Closure continuation | CSI-02/03/08/12 and RSI-10 | Historical preservation/reliance transparency continues, now expressed as Closure lifecycle invariants. |
| v4.5 ADM_CLOSEABLE and AC-12 impact reassessment | v4.6 REVALIDATION_CLOSEABLE and Closure revalidation package | Similar gate/closeability role but different objects and predicates; no algebraic or semantic equivalence is established. |
| No v4.5 Closure-specific `QUALIFIED` transition capability located in the inspected v4.5 sections | v4.6 matrix lists `CLOSURE_RECONFIRM` and `CLOSURE_REVOKE`, but no `CLOSURE_QUALIFY` | No predecessor capability for Closure qualification has been recovered. This is an open authority mapping question, not proof that no generic capability exists elsewhere. |

### 18.3 Key boundary: inherited authority principles do not grant Closure authority

v4.5's `APPROVE` and `RELY` are generic capability labels in an Evidence/Decision admissibility model. They are not, on the inspected wording, explicit authority grants to qualify a Closure after impact/revalidation. Likewise, v4.5's object/evidence/purpose/jurisdiction scopes do not calculate the remaining reliance subgraph or the allowed/excluded Closure scope required by the v4.6 `QUALIFIED` outcome.

Therefore:
1. Record v4.5 as a semantic predecessor for capability separation, authority binding, delegation, scope matching, temporal validity, revocation and downstream reassessment.
2. Record v4.6 as a domain expansion/specialization, not a clean-sheet invention of all authority controls.
3. Do not infer that generic `APPROVE` or `RELY` authorizes `CLOSURE_QUALIFY`.
4. Do not infer a Closure-scope derivation algorithm from v4.5's admissibility scopes.
5. Preserve the missing qualification-capability mapping as OPEN pending the complete authority registry, any generic restricted-transition rule and competent approval evidence.

### 18.4 Revised C08 gap disposition

- **G01-A — Closure qualification eligibility predicate:** OPEN; v4.5 does not supply it.
- **G01-B — Closure scope derivation:** OPEN; v4.5 supplies authority/admissibility scope dimensions, not the v4.6 reliance-graph scope calculation.
- **G02 — outcome selection/precedence:** OPEN; v4.5 does not define the v4.6 Closure outcomes.
- **G03 — Closure qualification authority/capability:** OPEN; v4.5 establishes general capability/approval principles but no explicit Closure qualification grant was recovered.
- **Lineage conclusion:** v4.5 is a substantive conceptual predecessor to v4.6 authority controls. It does not close any of G01-A, G01-B, G02 or G03.

No invariant is approved, merged, renamed or superseded by this investigation. No capability is created. No EAC/HPR-02 state, schema, runtime or implementation authorization changes.


## 19. Focused authority-mapping test — v4.5 generic approval vs v4.6 Closure transition

**Direct repository source inspection:** PR #119 file SHA `8294d0fa26493d499217375718eab293d26f4252`; PR #121 file SHA `815b4c24189810d3fa25ecd8f975ad5c5a20dbe4`. Both are document-only reconstructions/proposals, not approved normative baselines. PR #119 explicitly says it is a new reconstruction rather than a recovered historical v4.5 GitHub commit/PR.

### 19.1 Exact v4.5 scope of approval/authority

- v4.5 §3 binds authority to actor, capability, object, action, scope and relevant time; ACI-03 requires explicit capability and ACI-04 enforces scope.
- v4.5 §4 defines approval dimensions (subject, object, action, purpose, claim, jurisdiction, time, conditions and exclusions) and an `APPROVAL_MATCH` predicate. This is approval admissibility/scope matching for Evidence use, not a Closure state-transition authorization predicate.
- v4.5 §11 includes XRI-06, **No Implicit Approval Inheritance**. Its cross-version boundary explicitly rejects deriving Authority PASS merely from Approval PASS without verified subject, capability and delegation chain.
- v4.5 §15's `ADM_CLOSEABLE` is expressly scoped to an admissibility assessment; it does not close an Audit, Decision or Closure at a higher level.
- v4.5 §§12–14 keep the GAI/acceptance criteria proposed and the authority, delegation and approval-scope risks UNKNOWN; implementation authorization is NOT GRANTED.

**Important source boundary:** v4.5 has generic capability/approval principles, but the inspected reconstruction does not define a generic state-transition capability, restricted-Closure-transition grant, Closure qualification role, or `CLOSURE_QUALIFY` action. Do not treat `APPROVE` as a proven v4.5 Closure capability: it is an approval concept, not a mapped transition permission in this source.

### 19.2 Exact v4.6 transition mapping

- v4.6 §5 RSI-05 requires authority review before a restricted transition.
- v4.6 §7 lists `QUALIFIED` as a Closure outcome, but its §8.1 capability matrix lists `REVALIDATION_APPROVE`, `CLOSURE_REVOKE` and `CLOSURE_RECONFIRM`; it does not list `CLOSURE_QUALIFY` or a generic `CLOSURE_RESTRICT` / restricted-transition capability.
- v4.6 §8.1 explicitly says these are proposed logical capability names, not permissions assigned to a real account or organization.
- v4.6 §8.4 requires each transition to carry `capability_ref`, `authority_ref`, `authority_version`, `approval_ref` and precondition results; missing authority grounds require rejection or BLOCKED.

### 19.3 Can REVALIDATION_APPROVE or CLOSURE_RECONFIRM cover QUALIFIED?

**Not established by the inspected source.** The matrix names `REVALIDATION_APPROVE` for “Approve Revalidation” and `CLOSURE_RECONFIRM` for “Reconfirm Closure”; it does not map either capability to the separate “retain Closure with limited scope” outcome. Reusing either capability would be an inferred scope expansion. v4.5 XRI-06 specifically cautions against implicit approval inheritance. A distinct qualification capability may or may not exist in an uninspected external/authoritative registry; absence from these reconstructed documents is not proof of global nonexistence.

### 19.4 Determination and required evidence

G03 is refined from a broad “missing capability” concern to a **specific unresolved authorization mapping**:

1. Identify the authoritative capability registry and its effective version.
2. Determine whether a generic restricted-transition capability exists and whether its scope explicitly includes Closure qualification.
3. Obtain the authority/delegation and approval policy establishing who may issue a restricted Closure outcome, with separation of duties.
4. Map the approved capability to the exact `QUALIFIED` transition and its scope/limitations record.
5. Verify the authorization record satisfies v4.6 §8.4, including capability, authority/version, approval and precondition evidence.

Until those sources are recovered and approved, `QUALIFIED` transition authority remains UNKNOWN/BLOCKED for this audit. Do not create a new capability, assume `REVALIDATION_APPROVE` or `CLOSURE_RECONFIRM` covers it, or perform a transition.

**Disposition:** G03 remains OPEN. This is a source-documentation/authority-mapping gap, not a proven implementation defect. No invariant is approved, no capability is created, and no state/schema/runtime/implementation authorization changes.


## 20. C08-G03 — v4.0–v4.4 predecessor authority boundary

**Investigation date:** 2026-12-25. **Repository sources:** reconstructed files on PR #114–#118 and the master lineage register on PR #120. These are new Draft reconstructions, not authenticated historical originals or approved normative baselines. The owner-provided Library material is proposal/source-conversation evidence; original message/export metadata and independent authentication are not established.

### 20.1 v4.0 — Authority and Approval are explicit prerequisites, not interchangeable grants

The v4.0 reconstruction (PR #114, file SHA `c061bd4260aa4e4357daf411e877721e2331a4ce`) separates Authority from Approval in the chain `AUTHORITY → APPROVAL → … → CLOSURE`. Its Authority continuity controls require identity, scope, validity and continuity; Approval controls bind approval to the exact object, scope and time. It expressly states that approval of version A does not automatically authorize version B. Its Closure Proof contract separately requires Authority proof and Approval proof, plus bounded scope and independent verification. The lifecycle ends in CLOSED only after eligibility and independent verification; it does not define a restricted Closure qualification outcome or a `CLOSURE_QUALIFY` permission.

### 20.2 v4.1 — Ledger integrity cannot grant Closure authority

The v4.1 reconstruction (PR #115, SHA `19fe322499fcef6d7cdda60ea5a770f8ddca47d3`) defines the Canonical Traceability Ledger as an identity/relationship register. It expressly says a complete ledger does not imply sufficient evidence, valid approval or authorized Closure, and that the Closure Interface cannot independently grant Closure authority. Its relationships distinguish AUTHORIZES (Authority → Approval), APPROVES (Approval → Decision), PRODUCES (Decision → Closure) and VERIFIES (Evidence/Authority → Closure). Thus a populated or internally consistent reference graph is not a grant to perform a Closure state transition.

### 20.3 v4.2 — Stale/reused approval and Closure manipulation are adversarial risks

The v4.2 reconstruction (PR #116, SHA `027b23384ec634d574ee5c653bcac43c70db654a`) tests stale approval reuse, approval revocation during Closure, scope changes, stale snapshots and Closure forgery. Its anti-forgery predicate is a necessary condition for considering Closure valid, not an automatic mechanism for assigning CLOSED. The document also says the Oracle is not a new authority to change business decisions or grant implementation permission. These controls support preserving approval identity, scope and temporal binding; they do not identify an authorized restricted-Closure-transition capability or a qualification decision authority.

### 20.4 v4.3 — Rule application and registry lifecycle do not self-authorize

The v4.3 reconstruction (PR #117, SHA `75d8563a7f438dd3cf40f434b4aa7c00502a8586`) defines the Normative Audit Oracle as a rule-application mechanism, not an approval authority. Its proposed invariant lifecycle `DRAFT → REVIEWED → APPROVED → ACTIVE → SUPERSEDED` requires its own authority and evidence; a DRAFT invariant cannot support an official audit PASS. Migration records include an approval reference, and unresolved normative conflicts cannot be resolved by designer assumption. This reinforces that neither an Oracle verdict nor a proposed rule registration supplies Closure transition authority.

### 20.5 v4.4 — Custody, verdict provenance and reopening authority remain separate

The v4.4 reconstruction (PR #118, SHA `1ecd96a4e285d3f095d67041f805ec02a94c8bb0`) separates acquisition, custody, validation, utilization and verdict roles; custodian is not automatically approver, and Verdict author is not automatically independent verifier. It requires explicit reopening authority where applicable and says its proposed GCI family is not registered or approved merely by appearing in the document. Its scope expressly excludes authority changes and production execution. No Closure qualification capability or `QUALIFIED` transition mapping was located in the inspected sections.

### 20.6 Cross-version result and bounded conclusion

Across v4.0–v4.4, the consistent design boundary is: traceability/ledger integrity, adversarial verification, rule application, custody and verdict provenance are supporting controls. None of the inspected reconstructions establishes that generic `APPROVE`, a ledger relationship, an Oracle PASS, evidence custody, or reopening authority grants permission to issue the distinct Closure outcome `QUALIFIED`.

PR #120's master lineage register (SHA `df047b4865b98e1bb2b126f37e70ec6c2870a34b`, §4) records no formal approval or implementation authorization established for v4.0–v4.4; all PRs #114–#118 are OPEN / DRAFT / UNMERGED reconstructions and the source text withholds implementation authority. This is bounded to inspected repository and Library sources; it does not prove that no external authority registry or approval record exists.

**G03 disposition:** unresolved authorization mapping remains OPEN. The v4.0–v4.4 predecessor chain does not close the gap and provides additional anti-inference constraints. Required evidence remains: authoritative capability registry/effective version; explicit restricted Closure transition scope (if any); competent authority/delegation and separation-of-duties policy; approved mapping to `QUALIFIED`; and a complete transition authorization record. Do not infer from generic approval, ledger, Oracle, custody, or reopening controls.

No capability, invariant, state, schema, runtime or implementation authorization is created or changed. HPR-02 remains FAIL / BLOCKED.


## 21. C08 — v4.6 source-level collision of the label QUALIFIED across Verdict and Closure

A more precise source-level distinction was recovered from the original v4.6 Library conversation artifact (`Markdown đã dán (1).md`; citation marker `turn255file0`):

1. **Verdict lifecycle, §7.2, source lines 2927–2935:** `ACTIVE → IMPACT_REVIEW → CONFIRMED / QUALIFIED / REVOKED / REOPENED`. Here `QUALIFIED` means the *Verdict* remains valid but must be limited in scope. The source explicitly says this is the lifecycle of Verdict, not Evidence.
2. **Closure lifecycle, §6.1, source lines 4426–4435:** `ACTIVE → UNDER_REVIEW → SUSPENDED → REVALIDATING`, with outcomes `RECONFIRMED`, `QUALIFIED`, `REVOKED`, `REOPENED`, and `SUPERSEDED`. Here `QUALIFIED` means *Closure* is retained but its reliance scope is limited.
3. **Transition capability matrix, §7.1, source lines 4467–4485:** explicitly lists `CLOSURE_SUSPEND`, `CASE_REOPEN`, `REVALIDATION_APPROVE`, `CLOSURE_REVOKE`, and `CLOSURE_RECONFIRM`, among others, but contains no `CLOSURE_QUALIFY` row. The source says the listed capability names are proposed logical names, not real account or organizational permissions.
4. **Restricted-transition control, §6.2, source lines 4397–4410:** RSI-05 requires authority review before a restricted transition. The transition authorization record in §7.4 requires capability_ref, authority_ref/version, approval_ref and related fields; absent authority grounds require rejection or BLOCKED (source lines 4517–4537).

### Interpretation

This is not merely a missing capability label. The same string `QUALIFIED` is used for two distinct object domains: Verdict.QUALIFIED and Closure.QUALIFIED. The transition matrix names a Closure reconfirm action but does not specify a Closure qualify action. It would therefore be unsafe to treat a Verdict qualification, a general `REVALIDATION_APPROVE`, or `CLOSURE_RECONFIRM` as authority to produce Closure.QUALIFIED.

The source evidence supports a **two-part mapping gap**:
- **Domain mapping:** the target object must be explicit (Verdict versus Closure); the shared label alone is ambiguous.
- **Action-authority mapping:** the Closure.QUALIFIED transition has no explicit row in the inspected proposed capability matrix.

This remains a source-level design gap in a proposal/reconstruction, not proof of a defect in an approved normative baseline or deployed system. The original Library artifact is user-provided conversation material; independent authentication and formal approval are not established.

**G03 refinement:** retain OPEN / UNKNOWN and require an approved mapping that explicitly identifies (a) target object domain = Closure, (b) requested outcome = QUALIFIED, (c) actor/capability and delegated authority, (d) scope and conditions, (e) separation-of-duties/approval evidence, and (f) the complete transition authorization record. Do not create `CLOSURE_QUALIFY` by inference.

No state, capability, invariant, schema, runtime or implementation authority is changed.


## 22. C08 authority evidence cross-check against HPR-02 v5.0 Phase A decision ledger

A direct cross-check was made against the documentary authority records in PR #113 (all source artifacts below remain Draft; PR #113 is OPEN / DRAFT / UNMERGED):

- **Phase A.4** (`hpr02-v5.0-phase-a4-decision-authority-historical-ledger-audit.md`, blob SHA `7597d12005789b2378a143cd40515a7d069c807d`) explicitly records NDP-01..08 as OPEN / NOT OWNER-ACCEPTED, ODR-01..09 as OPEN, and O7-D01..08 as OPEN. Its §7 says required approver/date/rationale/affected-contract-revision evidence was NOT FOUND in the inspected decision artifacts. It also records no separate implementation authorization.
- **Phase A.11** (`hpr02-v5.0-phase-a11-governance-authority-decision-channel-verification-protocol.md`, SHA `5d2527cd22d5615b8ba40187e6e0982f3af13a8f`) records governance authority NOT ESTABLISHED and decision channel NOT VERIFIED. It explicitly prohibits inferring normative decision authority from repository ownership, PR authorship, account permissions, commit history or conversation statements alone.
- **Phase A.12** (SHA `cdec95a8521917e9d42029f4f361cf87152592c5`) records no actual authority evidence submission, no completed verification record and no positive authority outcome.
- **Phase A.13** (SHA `eb90f54182269c623edf7c119a3e59d95f69b885`) records no approved submission channel, custodian, intake mandate, verification mandate or actual handoff.
- **Phase A.14** (SHA `5e94416668268c915895693b090bdd64df06c1ed`) records no actual authority evidence package and no operational authority lifecycle events.
- **Phase A.16** (SHA `cb789b54e7c80ef0ebf7e5407bef4746e6630032`) states owner identity/authority and decision channel are unverified, no owner signature is recorded, and Phase A exit is not approved. Its stop rule says not to create another broad documentation phase absent new authority evidence or a concrete defect.

### C08-specific implication

The inspected owner-decision ledgers concern earlier HPR-02 v0.1/v0.2 protocol choices and do **not** themselves constitute a direct owner decision on v4.6 Closure.QUALIFIED. More importantly, the project-wide governance prerequisites for attributing any normative owner decision remain unverified in the inspected package. No approval of C08, no approved capability mapping, and no implementation permission can therefore be claimed from these records.

The present C08 investigation is a narrowly scoped documentary examination of a concrete source-level domain/action mapping gap already identified in v4.6, not a new broad governance phase or an attempt to bypass A.16's stop boundary. It must stop short of requesting, collecting, or fabricating authority evidence. If an actual authority instrument or decision record is later supplied through a separately approved channel, assess it under A.11–A.14 and only within its verified scope.

**Disposition:** G03 remains OPEN / UNKNOWN; authority evidence and channel remain NOT VERIFIED in the inspected Phase A package; no owner approval is evidenced for Closure.QUALIFIED; implementation authorization remains NOT GRANTED. This conclusion is bounded to the named repository artifacts and reviewed decision records, not a global assertion that no external record exists.
