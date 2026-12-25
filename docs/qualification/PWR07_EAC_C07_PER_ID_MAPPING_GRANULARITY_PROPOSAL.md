# PWR-07 — EAC-C07 Per-Evidence-ID Mapping Granularity Proposal

**Status:** RESOLUTION PROPOSED / OPEN  
**Classification:** Traceability granularity and mapping-provenance gap  
**Effect:** DESIGN ONLY — candidate mappings are not approved normative bindings  
**Date:** 2026-12-25

## 1. Purpose

Resolve the gap between the recovered EAC v0.1 source and the per-Evidence-ID mappings now shown in the validation matrix.

The recovered EAC source supplies eight module-level source-reference lists. It does not supply an individually approved mapping record for each of the 58 Evidence IDs to exact invariant/test/criterion versions, predicates, scope, temporal applicability and authority. The matrix's per-ID rows are useful candidate analysis, but their granularity must not be mistaken for source-proven or approved mapping.

This proposal defines a traceable, reviewable per-ID mapping record and a disposition model. It does not rewrite the recovered source or approve any mapping.

## 2. Direct source basis

### 2.1 Recovered EAC v0.1

Source: `PWR07_EAC_V0_1_RECOVERED_SOURCE_TRANSCRIPTION.md`, SHA `5850243d0cf626624a083143d4e7a291df50b6ca`.

The transcription preserves:
- the 58 Evidence IDs and their individual acceptance/rejection criteria;
- the common EAC-01–EAC-10 criteria;
- one source-reference list at the end of each module, not a separately approved invariant mapping for every Evidence ID.

Examples of module-level source-reference statements:
- M01: v4.6 ATI-01–ATI-10.
- M02: v4.6 CSI-01–CSI-12; v4.7 RI-04/RI-15/RI-21/RI-24; v4.8 CSA.
- M03: v4.4–v4.9; v4.7 RI-07/08/15/22.
- M04: v4.6 RSI-03/07/08; v4.7 RI-05/06/24.
- M05: v4.7 RI-01/09/11–14/19/22; v4.8 migration controls.
- M06: v4.6 CSI-03/07, RSI-04; v4.7 RI-20/21; v4.9 IRC.
- M07: v4.6 ATI-07; v4.8 RAI-07/08/09/17.
- M08: v4.6 CSI-01/08/09; v4.7 RI-11/12/23; v4.9 SR-01–SR-10.

These are module-level candidate references. Their presence does not prove that every listed control applies to every Evidence ID in that module.

### 2.2 HPR-02 master lineage and approval audit

Source: PR #120, head `5806fe026f7447a93fe50e164a4a41a6b979dab2`, file `docs/qualification/HPR02_V4_0_V4_9_MASTER_LINEAGE_REGISTER.md`, SHA `df047b4865b98e1bb2b126f37e70ec6c2870a34b`.

Relevant source findings:
- §4.3: no formal approval or implementation authorization for v4.0–v4.4 was established by the evidence inspected.
- §5.1: an approved HPR-02 Canonical Invariant Registry (CIR) was not established; v4.3 proposes a CIR but that is not an approved registry.
- §6–7: proposed invariants and criteria remain PROPOSED / UNVERIFIED; authoritative registry ownership, stable IDs, versions, source and approval references are required.
- §9 and §10: the reconstructed source comparison is bounded; cross-version namespace collisions and normative lineage remain unresolved in the cases described.

The PR #120 artifact itself is an audit reconstruction on an open Draft PR, not a normative approval record.

## 3. Finding

EAC-C07 is a **mapping-granularity and provenance gap**.

It is not evidence that every candidate per-ID mapping in the current matrix is semantically wrong. It means the available source does not establish, for every Evidence ID, a complete approved chain from:
1. that Evidence ID's exact acceptance/rejection predicate;
2. to the applicable invariant, test specification or control;
3. to the exact source baseline/version and identifier family;
4. to the relevant object, scope and temporal boundary;
5. to the authority/approval that makes the mapping normative.

The current per-ID matrix therefore remains a candidate crosswalk. A module-level reference list may guide investigation, but it cannot be mechanically copied to every row in that module.

## 4. Proposed per-ID mapping record

For each of the 58 Evidence IDs, maintain one or more typed mapping records with these fields:

| Field | Required content |
|---|---|
| `mapping_id` | Stable unique mapping-record identity; proposed until registry approval |
| `evidence_id` | Exact EAC Evidence ID (Mxx-Exx) |
| `eac_source_ref` | Recovered EAC source path, version and exact criterion location |
| `source_baseline` | HPR-02 baseline identity |
| `source_version` | Exact version, not a version range alone |
| `source_artifact_ref` | Immutable source/PR/commit and file reference |
| `registry_family` | Typed family or section (e.g. ClosureLifecycle, MigrationInvariant) |
| `source_identifier` | Exact invariant/test/control ID |
| `predicate_text` | Exact or faithful source-grounded predicate |
| `mapping_relation` | DIRECT, SUPPORTING, PARTIAL, ANALOGOUS, CONFLICTING, or NOT_APPLICABLE |
| `applicability_scope` | Objects, transitions, dependencies and exclusions covered |
| `temporal_applicability` | Effective interval, event time and version applicability |
| `evidence_obligation` | What source artifact or execution record must be produced |
| `authority_status` | Approval authority and approval reference, or UNKNOWN |
| `mapping_status` | Candidate/verified/approved disposition under §5 |
| `review_record` | Reviewer identity, independence, date and review evidence |
| `limitations` | Unresolved semantic, version, scope or evidence constraints |

One Evidence ID may legitimately map to multiple controls. Each control must be a separate record; no mapping may be hidden inside a prose list. A single control may support multiple Evidence IDs only when its predicate and scope independently satisfy each mapping.

## 5. Proposed mapping-status vocabulary

- `CANDIDATE`: plausible source correspondence identified; not yet fully checked.
- `SOURCE_VERIFIED`: exact source artifact, version, family, identifier and predicate have been checked; this does not mean approved.
- `SEMANTICALLY_REVIEWED`: an explicit comparison shows why the predicate supports the Evidence ID and records limits; still not approved.
- `APPROVED`: competent authority has approved the exact mapping record and scope with a traceable approval reference.
- `REJECTED`: evidence shows the proposed mapping is inapplicable or semantically wrong.
- `UNKNOWN`: available sources do not permit a reliable determination.
- `BLOCKED`: a required source, authority, registry or prerequisite is unavailable.
- `SUPERSEDED`: only after an authorized, versioned mapping-replacement decision preserving history.

Do not use SOURCE_VERIFIED or SEMANTICALLY_REVIEWED as synonyms for APPROVED. Do not infer APPROVED from a Draft PR, a source citation, a matrix row or a conversational sequencing instruction.

## 6. Mapping review protocol

For each mapping record:

1. **Resolve the EAC side:** quote/locate the exact Evidence ID criterion and its rejection condition in the recovered transcription.
2. **Resolve the source side:** fetch the exact HPR-02 source artifact and record immutable version/commit, section, family and identifier.
3. **Compare predicates:** state whether the source control directly covers the EAC criterion, only supports part of it, is analogous, conflicts, or does not apply.
4. **Compare scope:** identify objects, lifecycle states, transitions, dependencies and exclusions; do not generalize from a module label.
5. **Compare time/version:** bind source and target version, effective time, event time and migration/replay context where relevant.
6. **Check authority:** determine whether the source control is merely proposed, approved, frozen, or unknown. Keep approval separate from semantic fit.
7. **Record evidence obligation:** identify the actual artifact/test/execution evidence needed to demonstrate the EAC criterion. A design specification is not execution evidence.
8. **Independent review:** reviewer must be able to reconstruct the mapping from controlled source records, not just accept the author's summary.
9. **Preserve dissent and history:** retain rejected, superseded and unresolved mappings; never silently replace a prior mapping.

## 7. Minimum completeness and aggregation rules

- All 58 Evidence IDs must have an explicit mapping disposition, including `UNKNOWN`, `BLOCKED` or `NOT_APPLICABLE` where justified.
- A row with no applicable control must say why; an empty cell is not a pass.
- Module-level source references are discovery hints, not default inheritance.
- A mapping cannot be marked APPROVED while its source identity, exact version/family, predicate, scope or competent approval reference is missing.
- One approved mapping does not approve the Evidence ID itself; Evidence Acceptance still requires EAC-01–EAC-10 and actual item evidence.
- One module's mapping approval does not approve the other seven modules.
- Any namespace ambiguity, conflict or unresolved temporal applicability blocks promotion to APPROVED.
- The aggregate mapping readiness must preserve per-ID and per-criterion states; no majority or module-level PASS may mask a single mandatory FAIL/BLOCKED/UNKNOWN.

## 8. Current matrix disposition

The 58-row validation matrix remains a **candidate analytical crosswalk**. It is useful for identifying likely source relationships and conflicts, but it is not a canonical approved mapping registry.

The matrix must visibly distinguish:
- source reference recovered from EAC v0.1 at module level;
- exact source artifact/version verified by repository inspection;
- semantic fit assessed for the individual Evidence ID;
- competent approval of that exact mapping;
- actual evidence/test execution and independent verification.

Until these layers are evidenced, the final Evidence ID mapping status remains PENDING. This proposal does not claim that every row has already passed the protocol.

## 9. Required decisions before C07 closure

1. Identify the owner and competent approval authority for the HPR-02 Canonical Invariant Registry or equivalent mapping registry.
2. Approve the mapping-record schema and status vocabulary, or provide an existing approved standard.
3. Decide whether mapping records are stored in the CIR, a separate EAC-to-control crosswalk registry, or both with explicit references.
4. Determine required independence level by risk/scope.
5. Authorize a controlled per-ID review of all 58 rows after the registry and source authority are established.
6. Approve each mapping record individually or under a bounded batch approval that names exact records, versions and scope.

## 10. Status and non-effects

- EAC-C07: **RESOLUTION PROPOSED / OPEN**.
- All 58 per-ID mappings: **CANDIDATE / PENDING APPROVAL**, unless a narrower status is separately evidenced.
- EAC v0.1 source transcription: unchanged.
- HPR-02 master lineage register and source reconstruction PRs: unchanged.
- No Canonical Invariant Registry is declared approved by this proposal.
- No Evidence ID is accepted; NCR-M01–M08 remain OPEN.
- No supersession is approved; no baseline freeze is authorized.
- HPR-02 remains FAIL / BLOCKED; Phase A remains NOT APPROVED; Phase B remains NOT AUTHORIZED; implementation authorization NOT GRANTED.
