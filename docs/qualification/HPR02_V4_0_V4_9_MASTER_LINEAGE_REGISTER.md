# HPR-02 v4.0–v4.9 — Master Source Lineage, Reconstruction & Approval Evidence Audit

**Audit date:** 2026-12-24  
**Audit class:** Documentation-only, read-only source review plus repository audit note  
**Source:** Library file `Markdown đã dán (1).md` (4,844 lines; contains v4.0–v4.6 material)  
**Normative status:** NOT ESTABLISHED  
**Implementation authority:** NOT GRANTED  
**HPR-02 qualification:** FAIL / BLOCKED; production qualification unchanged

## 1. Purpose and evidence boundary

This note reconstructs the documentary lineage of HPR-02 v4.0–v4.4 from the recovered Library source and compares it with the repository's current GitHub records.

The Library source is treated as evidence of what was proposed in the source conversation/document. It is not, by itself, evidence of formal approval, normative freeze, implementation, test execution, or production qualification.

GitHub evidence was checked against:
- the repository `main` recursive tree;
- governance files `APPROVAL_REGISTER.md`, `docs/CONSISTENCY_AUDIT.md`, and `docs/IMPLEMENTATION_STATUS.md`;
- PRs #114–#118, their current state, changed-file metadata, and review/comment endpoints.

The v4.0–v4.4 GitHub files are reconstructions created as new PR artifacts. They are not historical source commits recovered from the original version dates.

## 2. Version lineage matrix

| Version | Source-defined purpose | Source identifiers / controls | Test and acceptance design | Source-declared status |
|---|---|---|---|---|
| **v4.0** | End-to-End Decision-to-Evidence Traceability & Closure Proof Audit | Eight proposed deliverables HPR4-DOC-01–08; bidirectional traceability; authority/approval continuity; evidence provenance and sufficiency; dependency/reliance closure; independent closure proof; reopening and exception handling. No single dedicated invariant ID family is declared in the v4.0 section. | Eight proposed completion criteria. The source does not declare a numbered adversarial test matrix in the v4.0 section. | DESIGN BASELINE — AUDIT EXECUTION PENDING; criteria not confirmed complete; implementation authority NOT GRANTED. |
| **v4.1** | Canonical Traceability Ledger & Referential Integrity Audit | 16 RI invariants (RI-01–16); 7 versioning invariants (VR-01–07); 8 graph invariants (GI-01–08). Eight canonical object types; Relationship Registry; forward/reverse validation. | 15 proposed CT test cases (CT-01–15); 8 proposed acceptance criteria; 6 open risks R-401–R-406. Expected outcomes are explicitly not execution results. | DESIGN BASELINE — VERIFICATION PENDING; independent verification unproven; implementation NOT AUTHORIZED. |
| **v4.2** | Adversarial Ledger Consistency & Independent Verification Audit | 24 proposed Global Audit Invariants GAI-01–24; threat model, mutation/concurrency, snapshot authenticity, validator independence, revocation impact, reproducibility and closure anti-forgery. | 56 designed test specifications (not executed); 7 proposed acceptance gates AG-01–07; 8 open risks R-421–R-428. | DESIGN BASELINE — EXECUTION & VERIFICATION PENDING; AG-04 and AG-06 require independent evidence; implementation authorization NOT GRANTED. |
| **v4.3** | Normative Audit Oracle & Cross-Version Invariant Reconciliation | Proposes a Canonical Invariant Registry spanning v3.0–v4.2; normative verdict contract PASS/FAIL/BLOCKED/UNKNOWN; evidence-to-test binding; conflict and migration lineage. The source does not establish a completed/frozen registry. | 20 proposed AO tests (AO-01–20); 10 proposed acceptance criteria; 8 open risks R-431–R-438. AO cases are specifications, not execution reports. | DESIGN BASELINE — RECONCILIATION & VERIFICATION PENDING; oracle independence, migration integrity and independent reproduction unproven; implementation NOT GRANTED. |
| **v4.4** | Evidence Chain-of-Custody & Verdict Provenance Closure | 20 proposed GCI invariants (GCI-01–20), expressly proposed as an extension to v4.3 CIR and not automatically APPROVED; provenance, custody, transfer, transformation, test binding, verdict provenance, post-audit mutation and reconstruction. | 28 planned test slots (EP-01–05, CC-01–05, TI-01–04, ETB-01–04, VP-01–04, PA-01–03, IR-01–03); only 16 concrete adversarial scenarios are actually specified in the source and reconstruction, leaving 12 test IDs without scenario definitions; 12 proposed acceptance criteria; 8 open risks R-441–R-448. | DESIGN BASELINE — EXECUTION & VERIFICATION PENDING; independent reconstruction and cross-version reconciliation unproven; implementation NOT GRANTED. |

## 3. Dependency and evolution chain

1. **v4.0 → v4.1:** v4.0's end-to-end traceability model is made more concrete through canonical object identity, a Relationship Registry, versioning, graph integrity, and bidirectional validators.
2. **v4.1 → v4.2:** v4.2 adversarially tests the ledger against mutation, concurrency, stale snapshots, validator common-mode failure, revocation propagation, and forged closure.
3. **v4.2 → v4.3:** v4.3 proposes a normative registry and independent Oracle so that invariant status and cross-version continuity can be evaluated consistently. It explicitly warns not to assume all v3.x–v4.2 invariants are present without exact source artifacts.
4. **v4.3 → v4.4:** v4.4 addresses the evidence-to-verdict custody/provenance gap, binding source evidence, custody events, transformations, test execution, Oracle version and final verdict, with independent reconstruction.
5. **v4.4 → v4.5:** the source proposes admissibility, authority-to-evidence binding, approval scope and temporal validity as the next unresolved dimension. This is the subject of PR #119 and is outside the v4.0–v4.4 lineage table.

These are design dependencies stated by the source, not verified implementation dependencies.

## 4. Approval, authorization and execution audit

### 4.1 Source record

The source repeatedly labels the versions as document-only design baselines and explicitly states:
- v4.0: `Implementation authority: NOT GRANTED`.
- v4.1: `Implementation: NOT AUTHORIZED`.
- v4.2 and v4.3: `Implementation authorization: NOT GRANTED`.
- v4.4: `Implementation authorization: NOT GRANTED`.
- Acceptance criteria and test matrices are proposals; execution/independent verification remain pending.
- v4.4's GCI-01–20 are proposed extensions to v4.3 CIR, not automatically approved invariants.

Conversation choices such as “I choose v4.1/v4.2/v4.3/v4.4 as the next step” are sequencing instructions to continue the design work. They are not a formal normative approval, registry freeze, implementation authorization, or production qualification decision.

### 4.2 GitHub record

| PR | Version | Current state at audit | Review evidence | Meaning |
|---|---|---|---|---|
| [#114](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/114) | v4.0 | OPEN / DRAFT / UNMERGED | No submitted reviews or issue comments returned by the inspected endpoints | New reconstruction for review, not historical original |
| [#115](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/115) | v4.1 | OPEN / DRAFT / UNMERGED | No submitted reviews or issue comments returned | New reconstruction; identifier collision explicitly flagged in PR |
| [#116](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/116) | v4.2 | OPEN / DRAFT / UNMERGED | No submitted reviews or issue comments returned | New reconstruction; 56 tests are design specifications |
| [#117](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/117) | v4.3 | OPEN / DRAFT / UNMERGED | No submitted reviews or issue comments returned | New reconstruction; CIR reconciliation and approval not established |
| [#118](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/118) | v4.4 | OPEN / DRAFT / UNMERGED (GitHub draft flag true) | No submitted reviews or issue comments returned | New reconstruction; GCI and tests remain proposals |

All five PRs add one documentation file each and target `main`. None is merged. Their presence proves that reconstruction files have been submitted to GitHub; it does not prove that the source versions were historically committed, approved, frozen, or executed.

### 4.3 Approval conclusion

**No formal approval or implementation authorization for v4.0–v4.4 was established by the evidence inspected.** No PR approval reviews were returned for #114–#118. The repository approval register does not list these versions as approved. Their source text expressly withholds implementation authority.

This is a bounded finding: it does not exclude an approval record in an unsearched external system or conversation source. Such a record must be produced and verified before changing the status.

## 5. Lineage conflicts and unresolved questions

1. **Canonical registry not established:** v4.3 proposes a CIR but the repository's `main` branch does not contain an approved HPR-02 canonical invariant registry. The `Module interface registry` entry in `APPROVAL_REGISTER.md` is `0.1-draft` and pending review; it is not the HPR-02 CIR.
2. **v3.x predecessor lineage:** v4.3 requires complete v3.0–v4.2 source inventory. This audit did not re-verify every v3.x source artifact; v4.3's R-431 and its own warning remain applicable.
3. **v4.1/v4.7 RI namespace collision — source verified, disposition unresolved:** the separate v4.7 Library source explicitly labels RI-01–RI-24 as Global Recovery Invariants (source file Markdown đã dán (1)(1).md, lines 593–622), while the v4.1 source labels RI-01–RI-16 as Referential Integrity (source file Markdown đã dán (1).md, v4.1 section). The repeated identifiers and different meanings are confirmed in source. Neither source establishes a canonical namespace separation, a registry identity that disambiguates them, or an approved supersession decision. The PR #115 collision warning is therefore SOURCE-CONFIRMED AS A CANDIDATE COLLISION, but its normative resolution remains OPEN / UNKNOWN. Do not rename, merge, or infer supersession.
4. **GCI approval boundary:** v4.4 explicitly says GCI-01–20 are proposals for v4.3 CIR extension, not approved invariants.
5. **Test execution:** the listed test cases and expected outcomes are specifications. No test execution or qualification PASS is evidenced by this lineage audit.
6. **Source-to-reconstruction fidelity:** a bounded section/identifier comparison of v4.0–v4.4 is now recorded in Section 9. It is not a line-by-line proof of semantic equivalence; the material omissions and unresolved examples remain explicitly listed there.

## 6. Evidence disposition

| Claim | Disposition |
|---|---|
| A Library source containing v4.0–v4.4 exists | SOURCE LOCATED |
| The source describes the lineage in Section 2 and Section 3 | SOURCE-VERIFIED |
| GitHub reconstruction PRs #114–#118 exist | REPOSITORY-VERIFIED |
| PRs #114–#118 are merged or approved | FALSE — all open/draft/unmerged; no reviews returned |
| v4.0–v4.4 are frozen normative baselines | NOT ESTABLISHED |
| GAI/GCI and other proposed identifiers are approved registry entries | NOT ESTABLISHED |
| Test suites were executed and passed | NOT ESTABLISHED |
| Implementation or production authority exists | NOT GRANTED |

## 7. Required next evidence

- The authoritative HPR-02 Canonical Invariant Registry, including owner, stable ID, version, status, source reference, approval reference, supersession and conflict-resolution history.
- Exact approved source artifacts for v3.0–v3.9 and any formal v4.0–v4.4 approval records, if they exist.
- A source-to-reconstruction diff for each PR #114–#118.
- Explicit disposition for identifier namespace collisions and any proposed supersession.
- Independent execution evidence for each acceptance criterion that requires execution.

Until those records are verified, keep every proposed invariant and acceptance criterion PROPOSED / UNVERIFIED, retain UNKNOWN/BLOCKED where evidence is missing, and do not freeze the normative baseline.

## 8. Safety boundary

This audit artifact is documentation-only. It does not modify runtime, schemas, validators, workflows, permissions, tests, fixtures, adapters, provider access, installer, filesystem behavior, production configuration, or qualification state. It does not approve or merge PRs #114–#119. HPR-02 remains FAIL / BLOCKED; implementation authorization remains NOT GRANTED.


## 9. Source-to-reconstruction semantic comparison (bounded)

### 9.1 Method and limits

The comparison used the Library source Markdown đã dán (1).md and the exact GitHub file content on the head commits of PRs #114–#118. The source ranges inspected were: v4.0 lines 1–679; v4.1 lines 680–1229; v4.2 lines 1230–1889; v4.3 lines 1890–2459; and v4.4 lines 2460–3159. For each version, the review compared section structure, named control/invariant/test/acceptance/risk identifiers, explicit examples, and source-declared limitations. This is a bounded semantic review, not a byte-for-byte or sentence-by-sentence equivalence certification.

### 9.2 Version-by-version disposition

| Version / PR | Comparison result | Confirmed preservation | Confirmed omission / qualification |
|---|---|---|---|
| v4.0 / #114 | **PARTIAL** | All source-defined control families and numbered identifiers found in the reconstruction: FT-01–03, RT-01–03, APC-01–05, EPC-01–04, ML-01–06, ES-01–05, CP-01–10, PCI-01–06 and DOC-01–08. | The source's Section 11, “Kế thừa các trạng thái HPR-02 đã biết” (source lines 565–594), records concrete prior runtime status: process-lock/junction-redirection FAIL/BLOCKED, PR #54 and related PRs held Draft, handle-anchored design not proven production-complete, and the specific trusted-anchor / handle-relative traversal / reparse / identity-verification evidence gaps, as well as prototype-vs-production and old-commit CI limits. PR #114 replaces this with a shorter generic runtime-qualification section. Some concerns are alluded to, but the complete historical status and its explicit qualifications are not preserved. The source's illustrative object chain AUTH-001 → APR-001 → EVD-001 → CLM-001 → DEP-001 → REL-001 → DEC-001 → CLO-001 is also omitted. |
| v4.1 / #115 | **MATCH for the v4.1 source-defined identifier inventory; external addition requires separate provenance review** | All source-defined v4.1 identifiers were found: RI-01–16, VR-01–07, GI-01–08, CT-01–15, AC-01–08 and R-401–406. Core architecture, object identity, relationship registry, versioning, bidirectional validation, graph integrity, audit procedure, tests, acceptance criteria and risks are represented. | PR #115 adds a cross-version namespace-collision note referencing v4.7 Recovery Invariants. That note is not sourced from the v4.1 section itself and must be supported by the separate v4.7–v4.9 Library source before being treated as verified lineage. No v4.1 core identifier omission was found. |
| v4.2 / #116 | **MATCH for the checked section and identifier inventory** | All source identifiers were found in the reconstruction: T-421–427, MUT-01–10, MDI-01–04, CC-01–07, CCI-01–05, SAI-01–08, VI-01–06, IP-01–08, RP-01–08, CF-01–08, GAI-01–24, AG-01–07 and R-421–428. The source's 56 test specifications, 24 GAI proposals, seven gates and eight risks are represented as design proposals, not execution results. | Section labels/headings are consolidated or translated in places; no missing source-defined v4.2 identifier was detected by this comparison. This is not independent verification that every sentence has identical meaning. |
| v4.3 / #117 | **PARTIAL — core inventory preserved, one explanatory reconciliation example omitted** | All principal v4.3 identifier families were found: CR-01–08, EB-01–07, OI-01–08, CMI-01–05, NCI-01–05, AO-01–20, AC-01–10 and R-431–438. The CIR, Oracle verdict contract, evidence-to-test binding, migration, conflict resolution and 20 AO test specifications are represented. | The source's reconciliation example (source lines 2028–2057) explicitly distinguishes RI-06, VR-04 and GAI-03 as related but non-identical obligations. This explanatory example is absent from PR #117. These are references to earlier-version identifiers, not newly defined v4.3 invariants; the omission reduces traceability illustration but does not establish that a v4.3 core identifier was dropped. |
| v4.4 / #118 | **MATCH WITH AN EXPLICIT SOURCE-DEFINED TEST SPECIFICATION GAP** | All source-defined families found: EPI-01–08, CCI-01–10, TI-01–10, ETB-01–08, VPI-01–10, PAI-01–10, GCI-01–20, AC-01–12 and R-441–448. Provenance, custody, transformation, test binding, verdict provenance, post-audit impact and independent reconstruction are represented. | The source declares 28 planned test slots but gives only 16 concrete scenario rows: EP-01–03, CC-01–03, TI-01–02, ETB-01–02, VP-01–02, PA-01–02 and IR-01–02. The remaining 12 planned IDs have no scenario definition in the inspected source: EP-04–05, CC-04–05, TI-03–04, ETB-03–04, VP-03–04, PA-03 and IR-03. PR #118 preserves the 28-slot plan and the 16 representative scenarios, and correctly states that the full matrix still requires definitions. The illustrative derived-evidence chain EVD-001 / EVD-002 / EVD-003 / ART-001 in the source is not reproduced in PR #118. |

### 9.3 Cross-version identifier and test-count controls

- **v4.0:** no dedicated invariant namespace is declared in the source; the source-defined numbered control families listed above are preserved. The omission of the explicit prior-runtime-status section is material and must not be silently accepted as equivalent to the generic PR #114 section.
- **v4.1/v4.7:** v4.1 source assigns RI-01–16 to Referential Integrity; the separately recovered v4.7 source assigns RI-01–24 to Global Recovery Invariants. This confirms a source-level identifier collision. The sources do not resolve namespace ownership or supersession; keep canonical disposition OPEN / UNKNOWN.
- **v4.2:** all identifier families and the 56-test design inventory were found; test design is not execution evidence.
- **v4.3:** the RI-06 / VR-04 / GAI-03 example is an omitted source illustration. Do not collapse or rename those earlier-version obligations as part of this audit.
- **v4.4:** 28 is the planned test-slot count, not the count of fully specified adversarial scenarios. The 12 undefined test IDs remain **UNDEFINED / NOT SPECIFIED**; do not fabricate expected outcomes or test fixtures.

### 9.4 Required correction path

1. Keep PRs #114–#118 unchanged and Draft; this audit does not amend or merge them.
2. Before accepting the v4.0 reconstruction, restore or explicitly account for the omitted historical-state section using the exact source text and verified supporting records; do not replace concrete prior status with a generic paragraph.
3. Restore the v4.3 RI-06 / VR-04 / GAI-03 reconciliation example if a later authorized document correction is undertaken.
4. Preserve v4.4's 12 undefined test IDs as undefined until source evidence supplies their actual scenarios.
5. The v4.1/v4.7 RI identifier reuse is now source-verified; retain OPEN / UNKNOWN only for canonical namespace ownership, registry identity, and approved supersession.
6. Do not freeze the normative baseline, grant implementation authority, change runtime, or alter HPR-02 qualification as a result of this documentation comparison.

**Comparison disposition:** v4.0 PARTIAL; v4.1 MATCH for its own source-defined inventory; v4.1/v4.7 RI identifier reuse SOURCE-VERIFIED, canonical resolution OPEN / UNKNOWN; v4.2 MATCH for checked identifiers/structure; v4.3 PARTIAL due omitted explanatory example; v4.4 MATCH WITH SOURCE-DEFINED TEST SPECIFICATION GAP. Overall source-to-reconstruction equivalence is **NOT ESTABLISHED**.


### 9.5. Follow-up source verification — v4.7 RI namespace

The separate Library source Markdown đã dán (1)(1).md was inspected at lines 540–719. It explicitly contains the v4.7 section Global Recovery Invariants and enumerates RI-01 through RI-24. The same source's cross-version reconciliation table identifies v4.1 as Canonical Ledger and v4.7 as Recovery & Historical Consistency, and states that v4.7 is intended to preserve earlier controls during recovery.

**Verified conclusion:** PR #115's warning that v4.1 RI-01–RI-16 and v4.7 RI-01–RI-24 reuse the same identifier range for different concepts is grounded in the recovered source. This is not merely an unsupported PR assertion.

**Not established:** the recovered source does not provide an approved global namespace registry, namespace owner, stable registry IDs, or a formal decision that the two RI families are separate namespaces or that one supersedes the other. The source itself calls the v4.7 items proposed system-level invariants. Therefore:
- collision existence: **SOURCE-VERIFIED**;
- semantic distinction: **SOURCE-VERIFIED** (Referential Integrity vs Global Recovery Invariants);
- canonical namespace resolution: **NOT ESTABLISHED**;
- approval / normative freeze / supersession: **NOT ESTABLISHED**.

No identifier is renamed, merged, re-keyed, or promoted by this follow-up.


## 10. v4.5–v4.9 cross-version identifier, source-lineage and repository-presence audit

### 10.1 Method and evidence boundary

This follow-up compares the two recovered Library source files — `Markdown đã dán (1).md` (v4.5–v4.6) and `Markdown đã dán (1)(1).md` (v4.7–v4.9) — against the exact GitHub reconstruction files and PR metadata for #119 and #121–#124, plus the lineage/audit PR #120. The Library files are source/design records; they are not historical GitHub commit history, approval records, execution evidence, or proof of normative adoption. This addendum updates the repository-presence snapshot after the v4.6–v4.9 reconstruction PRs were created.

Repository searches were performed separately for v4.5, v4.6, v4.7, v4.8 and v4.9. Branch searches were performed for v4.6–v4.9 and for the HPR-02 branch family. Default-branch code searches used version-specific identifiers. Search results are bounded by GitHub search/index coverage and do not prove absence from deleted refs, unindexed history, external stores, or conversations.

### 10.2 Source-defined inventory

| Version | Source-defined scope and identifiers | Planned design volume | Source-declared status |
|---|---|---|---|
| **v4.5** | Evidence admissibility, authority continuity, approval scope and temporal validity; EAI-01–08, ASI-01–12, XRI-01–08, GAI-451–474; test groups ADM, AUTH, APR, TMP, EXC, CON, REL and XMC; risks R-451–R-460. | 32 planned test IDs, but only 18 individually specified scenarios; 14 IDs have no scenario definition. 14 proposed acceptance criteria. | Proposal; GAI/XRI not approved; tests not executed; implementation authorization NOT GRANTED. |
| **v4.6** | Change-event registration, reliance graph, impact classification, state transitions, closure lifecycle, authority, concurrency and reconstruction; CEI-01–08, RGI-01–12, IMI-01–10, RSI-01–12, CSI-01–12, ATI-01–18 and GSM-01–28. | 40 planned test slots across eight groups; 20 individually specified scenarios and 20 IDs UNDEFINED / NOT SPECIFIED; 16 proposed acceptance criteria. | Design proposal; GSM items require separate CIR registration/review/approval; tests are specifications, not execution results. |
| **v4.7** | End-to-end lifecycle recovery and historical consistency; RF-01–12 failure scenarios; RI-01–24 Global Recovery Invariants. | 48 proposed recovery tests, 15 recovery-proof artifact types and 20 proposed acceptance criteria. | Document design only; implementation not authorized; fault injection not executed; historical reconciliation on real artifacts not demonstrated; production qualification unchanged. |
| **v4.8** | Recovery assurance, fault injection, failure containment, independent resilience and closure survival; RAI-01–20 Global Resilience Invariants. | 12 failure domains; 32 additional fault-injection tests; 80 combined recovery tests across v4.7–v4.8; 20 proposed acceptance criteria; 4 proposed qualification gates. | Implementation authorization NOT GRANTED; fault-injection execution and independent qualification NOT VERIFIED; production qualification unchanged. |
| **v4.9** | Normative baseline freeze, cross-version conflict resolution, supersession audit and Qualification Evidence Ledger; N49-01–36 tests; NBI-01–24 Global Normative Invariants; risks OR-49-01–10. | 36 proposed tests; 24 proposed normative invariants; 20 proposed acceptance criteria. | DOCUMENT-ONLY proposal; implementation authorization NOT GRANTED; production qualification unchanged. The source itself lists missing inventory, authority mapping, semantic reconciliation, supersession approvals, conflict register, QEL, freeze manifest and independent review as open risks. |

Counts above are source-declared design quantities, not verified executions or approved registry totals. In particular, v4.5's 32 is a planned identifier range, not 32 fully specified scenarios; v4.8's 80 is a cumulative v4.7–v4.8 recovery-test count, not 80 passed tests.

### 10.3 Repository presence and reconstruction lineage

| Version | Current repository evidence inspected | Disposition |
|---|---|---|
| **v4.5** | PR [#119](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/119), branch `docs/hpr02-v4.5-admissibility-reconstruction`, one changed file at `docs/qualification/hpr02-v4.5-evidence-admissibility-authority-temporal-validity.md`. PR is OPEN / DRAFT / UNMERGED, 3 commits, 1 changed file. The exact GitHub file was fetched; blob SHA `c4eed86d2b8a2fef13560d36811b6357848eed6c`. Review and PR-comment endpoints returned no submitted reviews or comments. | REPOSITORY-VERIFIED NEW RECONSTRUCTION. It is not a recovered historical v4.5 commit or proof of approval. |
| **v4.6** | PR [#121](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/121), branch `docs/hpr02-v4.6-state-machine-reconstruction`, one added file `docs/qualification/hpr02-v4.6-decision-reliance-closure-revalidation.md`; OPEN / DRAFT / UNMERGED. | REPOSITORY-VERIFIED NEW RECONSTRUCTION; not a historical original. |
| **v4.7** | PR [#122](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/122), branch `docs/hpr02-v4.7-recovery-reconstruction`, one added file `docs/qualification/hpr02-v4.7-end-to-end-recovery-historical-consistency.md`; OPEN / DRAFT / UNMERGED. | REPOSITORY-VERIFIED NEW RECONSTRUCTION; not a historical original. |
| **v4.8** | PR [#123](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/123), branch `docs/hpr02-v4.8-resilience-assurance-reconstruction`, one added file `docs/qualification/hpr02-v4.8-recovery-assurance-fault-injection-independent-qualification.md`; OPEN / DRAFT / UNMERGED. | REPOSITORY-VERIFIED NEW RECONSTRUCTION; not a historical original. |
| **v4.9** | PR [#124](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/124), branch `docs/hpr02-v4.9-normative-baseline-reconstruction`, one added file `docs/qualification/hpr02-v4.9-normative-baseline-freeze-cross-version-conflict-qel.md`; OPEN / DRAFT / UNMERGED. | REPOSITORY-VERIFIED NEW RECONSTRUCTION; not a historical original. |

**Chronology correction:** PR #113's earlier inventory snapshot said no v4.0–v4.9 PR had been found at that snapshot. Subsequent reconstruction PRs #114–#119 and audit PR #120 were created, followed by the dedicated reconstruction PRs #121–#124 for v4.6–v4.9. These later PRs do not retroactively establish historical original commits for the versions; they are new reconstructions/audit artifacts. The current evidence establishes dedicated GitHub reconstruction artifacts for v4.5–v4.9, but not historical original commits or approval for those versions.

The repository search boundary does not justify the absolute statement that no other material exists anywhere. The PRs establish only the presence of new reconstruction artifacts in GitHub; they do not establish historical source commits, approval, freeze, execution or qualification.

### 10.4 Cross-version identifier collisions and namespace risks

1. **RI-01–RI-16: v4.1 vs v4.7 — exact identifier collision, source-verified.** v4.1 assigns RI-01–16 to Referential Integrity; v4.7 assigns RI-01–24 to Global Recovery Invariants. The same identifiers refer to different controls. The canonical namespace owner, registry identity and approved disposition remain NOT ESTABLISHED. This extends the finding already recorded in Section 9.5.

2. **CC-01–CC-05: v4.2 vs v4.4 — exact test-ID collision, source-verified.** v4.2 uses CC-01–07 for Concurrent Consistency test cases; v4.4 uses CC-01–05 for Custody test cases. For example, v4.2 CC-01 concerns concurrent decision/snapshot consistency, while v4.4 CC-01 concerns a custody handover without an acceptance record. These are not interchangeable tests.

3. **CCI-01–CCI-05: v4.2 vs v4.4 — exact invariant-ID collision, source-verified.** v4.2 CCI-01–05 describe concurrent consistency (including atomic decision snapshot, optimistic concurrency, stale closure, conflict preservation and temporal ordering); v4.4 CCI-01–10 describe custody continuity (including unrecorded transfer, custodian identity, transfer authorization/acceptance and integrity across transfer). The overlapping identifiers have materially different semantics.

4. **GAI family reuse: v4.2 GAI-01–24 vs v4.5 GAI-451–474 — prefix-level namespace ambiguity, not an exact numeric collision.** v4.2 calls GAI-01–24 Global Audit Invariants; v4.5 calls GAI-451–474 Global Admissibility Invariants and proposes their registration in the CIR. The numeric ranges do not overlap, but no approved registry evidence establishes whether this is one governed GAI namespace, a reserved range, or separate families. Do not infer ownership or registry acceptance.

5. **v4.5 XRI-01–08, v4.6 GSM-01–28, v4.8 RAI-01–20 and v4.9 NBI-01–24** are source-defined proposed families. Their stated responsibilities touch or depend on earlier controls (cross-version rules, reliance/state transitions, recovery/resilience, baseline governance). The source describes dependencies and intended reconciliation, but no approved cross-version registry, semantic-equivalence mapping, stable global IDs, or supersession decisions were located. Similar subject matter is not proof of identical semantics or formal inheritance.

**No identifier has been renamed, merged, re-keyed, assigned a canonical owner, marked superseded, or promoted to APPROVED.**

### 10.5 Normative lineage, approval and execution disposition

- The v4.5–v4.9 source sections consistently describe design proposals and withhold implementation authorization. v4.7–v4.9 explicitly state DOCUMENT-ONLY / no implementation authorization / production qualification unchanged; v4.5 and v4.6 likewise leave their proposals subject to registry review and execution.
- No approved HPR-02 Canonical Invariant Registry, normative baseline freeze manifest, complete source-to-version lineage, or authorized cross-version conflict-resolution record has been established by the evidence inspected.
- No source-declared test count in v4.5–v4.9 is proof of execution. No independent qualification PASS or production qualification change is established.
- v4.9's proposed Qualification Block Predicate is not a qualification decision. Its own source states that satisfying the predicate would only permit consideration of a qualification decision, not create one.
- Cross-version semantic equivalence and normative continuity for v4.5–v4.9 are **NOT ESTABLISHED**. The exact identifier collisions above are **SOURCE-VERIFIED**; their canonical resolution remains **OPEN / UNKNOWN**.

### 10.6 Required correction and continuation path

1. Keep PR #119 and PR #120 OPEN / DRAFT / UNMERGED; do not treat the v4.5 reconstruction as historical or approved.
2. Dedicated reconstruction PRs #121–#124 now exist. The remaining task is source-to-reconstruction fidelity review against the exact Library sections, not creation of additional version files. Do not claim these new PRs are historical originals.
3. Create an explicit collision register for RI, CC, CCI and the GAI family; require authoritative registry/owner and approval evidence before resolving any collision.
4. Keep the 14 undefined v4.5 test scenarios UNDEFINED / NOT SPECIFIED. Keep v4.6–v4.9 test suites as NOT EXECUTED unless separate execution evidence is produced.
5. Do not freeze a normative baseline, approve/supersede identifiers, authorize implementation, or alter HPR-02 qualification based on this source comparison.

**Updated overall v4.5–v4.9 disposition (2026-12-24):** source content LOCATED; dedicated GitHub reconstruction PRs #119 and #121–#124 REPOSITORY-VERIFIED as OPEN / DRAFT / UNMERGED; no historical original commits or formal approvals established; RI/CC/CCI exact identifier collisions SOURCE-VERIFIED; GAI prefix-level namespace ambiguity OPEN; v4.4, v4.5 and v4.6 source test-definition gaps preserved. v4.5 inventory now matches after restoring omitted invariant families; its source still defines only 18 of 32 planned test scenarios. v4.6 source defines 20 of 40 planned test scenarios. v4.5–v4.9 tests NOT EXECUTED. Bounded source-to-reconstruction inventory checks record v4.5–v4.9 identifiers/control structures as matched with stated limits; full-document semantic equivalence remains NOT ESTABLISHED. Normative baseline, approval, supersession and independent review remain NOT ESTABLISHED. HPR-02 remains **FAIL / BLOCKED** and implementation authorization remains **NOT GRANTED**.


### 10.7 v4.6 source-to-reconstruction comparison — PR #121

**Sources checked:** Library file `Markdown đã dán (1).md`, v4.6 section, lines 4059–4844; exact GitHub file in PR [#121](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/121), branch `docs/hpr02-v4.6-state-machine-reconstruction`, path `docs/qualification/hpr02-v4.6-decision-reliance-closure-revalidation.md` (574 lines at review).

**Bounded inventory comparison:** all checked source-defined identifiers are present in the GitHub reconstruction, with no missing or extra identifiers detected in these families:

- CEI-01–08 (8); RGI-01–12 (12); IMI-01–10 (10); RSI-01–12 (12); CSI-01–12 (12);
- ATI-01–18 (18), preserving the source's split between ATI-01–10 authority-transition invariants and ATI-11–18 atomicity/concurrency invariants;
- RP-01–12 (12); GSM-01–28 (28); AC-01–16 (16); and risk records R-461–R-470 (10).

The source's eight-layer architecture, three distinct state-bearing objects, six impact classes, M0–M4 materiality scale, Closure suspension levels S0–S2, capability matrix, transition record fields, cross-version responsibility table, non-inference boundaries and next-step recommendation are represented in PR #121. The 20 individually described adversarial scenario rows are represented; the source's 40 planned slots and 20 undefined slots are explicitly preserved as such. No test execution is claimed.

**Source discrepancies correctly preserved by PR #121:**

1. `CE-01–CE-14` are event-category identifiers, while `CE-01–CE-05` are also used as test identifiers. The source does not define a separate namespace; PR #121 records this without renaming.
2. The planned concurrency test range is `RC-01–RC-05`; the race-condition catalogue contains `RC-01–RC-07`; the individually described scenario table contains `RC-01–RC-03`. PR #121 preserves all three and flags the discrepancy.
3. The source's illustrative graph using EVD-001/EVD-002/EVD-003, CLM-001/CLM-002/CLM-003, VRT-001 and DEC/CLO objects is not reproduced as a diagram in PR #121. Its multi-level Evidence → Claim/Verdict → Decision → Closure structure is summarized in prose. This is a bounded illustrative omission, not evidence that the graph model or its relationship types were omitted.

**Disposition:** v4.6 / PR #121 = **MATCH FOR CHECKED IDENTIFIER AND CONTROL INVENTORY, WITH ONE ILLUSTRATIVE GRAPH OMISSION AND SOURCE-DEFINED TEST/RANGE GAPS**. This is not a sentence-by-sentence equivalence certification, independent review, registry approval, test execution or normative adoption. The source-to-reconstruction semantic equivalence remains NOT ESTABLISHED at full-document level.


### 10.8 v4.7 source-to-reconstruction comparison — PR #122

**Sources checked:** Library file `Markdown đã dán (1)(1).md`, v4.7 section (lines 1–approximately 720); exact GitHub file in PR [#122](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/122), branch `docs/hpr02-v4.7-recovery-reconstruction`, path `docs/qualification/hpr02-v4.7-end-to-end-recovery-historical-consistency.md` (517 lines at review).

**Bounded identifier comparison:** all checked source-defined identifiers are present in PR #122, with no missing or extra identifiers detected:

- RF-01–12 (12 recovery threat domains);
- HC-01–10 (10 historical-consistency invariants);
- RI-01–24 (24 proposed Global Recovery Invariants);
- RP-01–15 (15 recovery-proof artifacts);
- T01–T48 (48 proposed test cases);
- AG-01–20 (20 proposed acceptance gates);
- OR-01–10 (10 open risks).

The six proposed recovery object types (RIN, RCP, RJN, RPL, RCN, RPF), four distinct recovery outcomes, interrupted-transition journal states, seven interruption-handling conditions, no-exactly-once safeguards, historical difference classifications, six recovery modes, rollback/compensation boundaries, authority/separation-of-duties controls, Closure Reconfirmation Predicate, independent reconstruction outcomes, six cross-version conflict points, and the explicit no-auto-Closure-restoration boundary are represented in PR #122. The source's DEC-001/DEC-002/DEC-003 compensation/reversal illustration is also present. The 48 test cases and 24 invariants remain design proposals; no execution is claimed.

**Bounded source limitation:** the Library extraction contains a rendered state-machine diagram with state labels, but does not expose a complete textual edge/transition specification in the inspected text output. PR #122 represents the lifecycle as a proposed ordered state sequence plus exception states. Therefore the exact diagram-edge equivalence cannot be certified from the extracted source text; this is **NOT VERIFIED**, not a proven omission or proof of equivalence.

**Cross-version collision:** the v4.1 `RI-01–RI-16` vs v4.7 `RI-01–RI-24` reuse is preserved and flagged in PR #122. Its canonical namespace ownership, registry identity and approval/supersession disposition remain OPEN / UNKNOWN.

**Disposition:** v4.7 / PR #122 = **MATCH FOR CHECKED IDENTIFIER AND CONTROL INVENTORY; STATE-DIAGRAM EDGE EQUIVALENCE NOT VERIFIED FROM THE RECOVERED TEXT EXTRACTION**. This is not a sentence-by-sentence equivalence certification, independent review, registry approval, test execution or normative adoption.


### 10.9 v4.8 source-to-reconstruction comparison — PR #123

**Sources checked:** Library file `Markdown đã dán (1)(1).md`, v4.8 section (lines 776–approximately 1468); exact GitHub file in PR [#123](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/123), branch `docs/hpr02-v4.8-resilience-assurance-reconstruction`, path `docs/qualification/hpr02-v4.8-recovery-assurance-fault-injection-independent-qualification.md` (592 lines at review).

**Bounded identifier comparison:** all checked source-defined identifier families are present in PR #123, with no missing or extra identifiers detected:

- FD-01–12 (12 failure domains); FI-01–16 (16 representative fault-injection rows);
- CI-01–08 (8 containment invariants); ID-01–08 (8 independence dimensions);
- VI-01–10 (10 migration invariants); CSA-01–10 (10 Closure survival scenarios);
- V48-01–32 (32 proposed additional tests); RAI-01–20 (20 resilience invariants);
- AC-01–20 (20 proposed acceptance criteria); OR-48-01–10 (10 open risks).

The four assurance levels A0–A3, independence levels I0–I3, containment boundaries CB-0–CB-3, six coverage dimensions and status vocabulary, coverage and blast-radius predicates, independent-verdict contract, version-compatibility matrix, normative-version binding, Closure Survival Contract and `ACTIVE_post ⇒ CR = TRUE` safety condition, G0–G3 qualification gates, execution protocol/verdicts, 16-row representative FI matrix and 32-row V48 catalogue are represented in PR #123. The source's explicit distinction between 16 representative FI rows and the 48 v4.7 tests is preserved. The cumulative 80-test figure is represented as a design inventory, not execution evidence.

**Disposition:** v4.8 / PR #123 = **MATCH FOR CHECKED IDENTIFIER AND CONTROL INVENTORY**. The source explicitly describes v4.8 as proposed A0/A1 only; PR #123 preserves that no A2 execution or A3 independent qualification is evidenced. This is not a sentence-by-sentence equivalence certification, independent review, acceptance result, qualification decision or normative adoption.


### 10.10 v4.9 source-to-reconstruction comparison — PR #124

**Sources checked:** Library file `Markdown đã dán (1)(1).md`, v4.9 section, lines 1488–2366; exact GitHub file in PR [#124](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/124), branch `docs/hpr02-v4.9-normative-baseline-reconstruction`, path `docs/qualification/hpr02-v4.9-normative-baseline-freeze-cross-version-conflict-qel.md`.

**Bounded identifier comparison:** all checked source-defined identifiers are present in the current PR #124 file, with no missing or extra identifiers detected:

- NC-01–10 (10 conflict categories); QE-01–10 (10 evidence classes); BC-01–10 (10 change categories); FZ-01–09 (9 freeze steps);
- N49-01–36 (36 proposed tests); NBI-01–24 (24 proposed invariants); AC-01–20 (20 proposed acceptance criteria); OR-49-01–10 (10 open risks).

**Source-fidelity corrections applied to PR #124 in commit `2a41ef2`:**

1. Restored the omitted N0–N8 normative object hierarchy and the source-defined normative precedence order.
2. Replaced reconstruction-added baseline lifecycle labels with the source-preserved primary path `DRAFT → INVENTORIED → CONFLICT_ANALYSIS → REVIEW_PENDING → APPROVAL_PENDING → FROZEN → ACTIVE → SUPERSEDED`, plus source-preserved branches `REJECTED`, `BLOCKED`, `SUSPENDED`, `REOPENED`, `RETIRED`. The source distinction that FROZEN is not ACTIVE remains explicit.
3. Restored the exact source relationship vocabulary: `IDENTICAL`, `REFINES`, `EXTENDS`, `SUPERSEDES`, `CONFLICTS`, `DUPLICATES`, `COMPLEMENTS`, `UNRELATED`, `UNKNOWN`. Removed non-source substitutions from the relationship list.
4. Added the source's IRC record fields and six semantic-comparison attributes (subject, predicate, scope, time, authority, consequence).
5. Added the distinct Supersession Audit gates SR-01–SR-10 and the source-defined partial-supersession outcomes `SUPERSEDES_FULL`, `SUPERSEDES_PARTIAL`, `SUPERSEDES_CONDITIONALLY`, `SUPERSESSION_PROPOSED`, `SUPERSESSION_REJECTED`.
6. Explicitly identified NCR as the Normative Conflict Register.

The checked source content also includes the N0–N8 hierarchy, baseline record schema, conflict categories/severity/lifecycle, QEL evidence chain and record, QE-01–10 classes, QEC predicate and EG-01–10 gaps, BC-01–10 change control, FZ-01–09 freeze procedure and manifest, exception classes, conflict-resolution algorithm, qualification block predicate, v4.0–v4.9 reconciliation scope and non-tradeable principles. These are represented in the current PR file. No test execution, approval, freeze or qualification result is claimed.

**Disposition:** v4.9 / PR #124 = **MATCH FOR CHECKED IDENTIFIER INVENTORY; SOURCE-FIDELITY CORRECTIONS APPLIED; FULL-DOCUMENT SEMANTIC EQUIVALENCE NOT INDEPENDENTLY CERTIFIED**. This is not historical authorship/commit proof, normative approval, baseline freeze, independent review, test execution or qualification.


### 10.11 v4.5 source-to-reconstruction comparison — PR #119

**Sources checked:** Library file `Markdown đã dán (1).md`, complete v4.5 source section, lines 3201–4000; exact GitHub file in PR [#119](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/119), branch `docs/hpr02-v4.5-admissibility-reconstruction`, path `docs/qualification/hpr02-v4.5-evidence-admissibility-authority-temporal-validity.md`.

**Initial discrepancy found and corrected:** the first PR #119 reconstruction omitted the source's EAI-09–12 and the entire source-defined ACI, TVI, EXI, CEI and DRI invariant tables, although their subject areas were partially discussed in prose. This was a material source-fidelity defect. Commit `1ccfbc1` restores all omitted invariant IDs and names and records the correction in section 20 of PR #119.

**Post-correction identifier comparison:** all checked source-defined identifier families now match exactly, with no missing or extra identifiers detected:

- EAI-01–12 (12); ACI-01–10 (10); ASI-01–12 (12); TVI-01–12 (12);
- EXI-01–10 (10); CEI-01–08 (8); DRI-01–10 (10); XRI-01–08 (8);
- GAI-451–474 (24); 18 individually specified adversarial scenario IDs;
- AC-01–14 (14); R-451–R-460 (10).

**Source-defined test gap:** the source plans 32 tests in eight groups of four but describes only 18 individual scenarios. The other 14 IDs remain `UNDEFINED / NOT SPECIFIED`. PR #119 preserves this source gap; it does not invent the missing scenarios or claim execution.

The source's six independent evidence properties; scoped admissibility tuple; canonical admissibility record and five outcomes; authority capability/delegation model; approval scope dimensions and predicate; four-time model and temporal record; exclusion categories and record; conditional-use contract; reliance classes and reassessment sequence; nine-dimensional evaluation output; separate admissibility/sufficiency assessments; cross-version responsibility boundaries; GAI list; 14 acceptance criteria; 10 UNKNOWN risks; and ADM_CLOSEABLE predicate are represented in the current PR file. This is a bounded content/inventory review, not a full sentence-by-sentence semantic certification.

**Disposition:** v4.5 / PR #119 = **MATCH FOR CHECKED SOURCE IDENTIFIER INVENTORY AFTER CORRECTION; 18/32 TEST SCENARIOS SPECIFIED IN SOURCE; 14 UNDEFINED**. No test execution, independent reconstruction, canonical registry match, approval, normative adoption or baseline freeze is established.


## 11. Consolidated HPR-02 v4.0–v4.9 master lineage register

This register consolidates the bounded source and repository checks in Sections 2, 9 and 10. It distinguishes source design inventory, GitHub reconstruction presence, source-to-reconstruction comparison, and normative/qualification status.

| Version | Source-defined focus / principal inventory | Test design in source | GitHub reconstruction | Bounded source comparison |
|---|---|---|---|---|
| v4.0 | Decision-to-Evidence traceability; 8 HPR4-DOC deliverables; dependency/reliance and Closure proof | 8 completion criteria; no numbered adversarial test matrix declared in the source section | [PR #114](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/114) | PARTIAL — detailed historical runtime-status inheritance and illustrative object chain omitted |
| v4.1 | RI-01–16, VR-01–07, GI-01–08; canonical objects and Relationship Registry | 15 CT tests; 8 acceptance criteria; 6 risks | [PR #115](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/115) | MATCH for checked source identifier inventory; cross-version RI namespace collision is separate and unresolved |
| v4.2 | GAI-01–24; adversarial ledger consistency and independent verification | 56 planned test specifications; 7 acceptance gates; 8 risks | [PR #116](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/116) | MATCH for checked section and identifier inventory; tests not executed |
| v4.3 | CIR / normative Oracle; CR, EB, OI, CMI, NCI, AO families | 20 AO tests; 10 acceptance criteria; 8 risks | [PR #117](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/117) | PARTIAL — core inventory matched; source reconciliation example RI-06 / VR-04 / GAI-03 omitted |
| v4.4 | Evidence provenance, custody, transfer, transformation and verdict provenance; GCI-01–20 proposed | 28 planned slots; 16 concrete scenarios; 12 undefined; 12 acceptance criteria; 8 risks | [PR #118](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/118) | MATCH for checked identifier inventory with source-defined test gap; illustrative derived-evidence chain omitted |
| v4.5 | EAI, ACI, ASI, TVI, EXI, CEI, DRI, XRI and GAI-451–474 | 32 planned slots; 18 concrete scenarios; 14 undefined; 14 acceptance criteria; 10 risks | [PR #119](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/119) | MATCH for checked identifier inventory after source-fidelity correction; see §10.11 |
| v4.6 | CEI, RGI, IMI, RSI, CSI, ATI, RP, GSM families | 40 planned slots; 20 concrete scenarios; 20 undefined; 16 acceptance criteria; 10 risks | [PR #121](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/121) | MATCH for checked identifier/control inventory with RC/CE namespace inconsistencies and illustrative graph omission; see §10.7 |
| v4.7 | RF, HC, RI, RP; recovery proof and historical consistency | 48 proposed tests; 20 acceptance gates; 10 risks | [PR #122](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/122) | MATCH for checked identifier/control inventory; exact state-diagram edge equivalence NOT VERIFIED; see §10.8 |
| v4.8 | FD, FI, CI, ID, VI, CSA, V48, RAI families; resilience assurance | 16 representative FI rows plus 32 additional V48 test IDs; 20 acceptance criteria; 10 risks | [PR #123](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/123) | MATCH for checked identifier/control inventory; source stage is proposed A0/A1, not A2/A3 qualification; see §10.9 |
| v4.9 | N0–N8 normative hierarchy; baseline lifecycle; IRC/NCR; QEL; NC/QE/BC/FZ/NBI families | 36 proposed tests; 20 acceptance criteria; 10 risks | [PR #124](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/124) | MATCH for checked identifier inventory after source-fidelity corrections; full-document semantic equivalence not independently certified; see §10.10 |

### 11.1 Repository state snapshot

PR metadata was re-fetched from GitHub on 2026-12-24. Every version reconstruction PR #114–#119 and #121–#124 is OPEN / DRAFT / UNMERGED and targets `main`. PR #120 is the separate lineage-audit PR and is also OPEN / DRAFT / UNMERGED. No merge into `main` is evidenced by this snapshot.

These are new reconstruction artifacts, not recovered historical original commits. A Draft PR is not an approval. A commit is not normative adoption. A source-to-reconstruction identifier match is not semantic equivalence certification.

### 11.2 Cross-version conflicts requiring an authority decision

| Conflict | Source evidence | Current disposition |
|---|---|---|
| RI-01–16 reused | v4.1 Referential Integrity vs v4.7 Global Recovery Invariants | SOURCE-VERIFIED collision; canonical ownership/supersession UNKNOWN |
| CC-01–05 reused | v4.2 Concurrent Consistency tests vs v4.4 Custody tests | SOURCE-VERIFIED collision; typed namespace/ownership unresolved |
| CCI-01–05 reused | v4.2 Concurrent Consistency invariants vs v4.4 Custody Continuity invariants | SOURCE-VERIFIED collision; canonical disposition unresolved |
| GAI prefix family | v4.2 GAI-01–24 vs v4.5 GAI-451–474 | Numeric ranges do not overlap; common namespace governance UNKNOWN |
| CE-01–05 reused in v4.6 | Change-event category IDs vs test IDs | Source-level type collision; no silent renaming permitted |
| RC ranges in v4.6 | Planned RC-01–05, catalogue RC-01–07, scenario RC-01–03 | Source-level range discrepancy; preserve all ranges pending authorized resolution |

No identifier has been renamed, merged, re-keyed, assigned canonical ownership, marked superseded or promoted to APPROVED.

### 11.3 Global qualification and authorization boundary

- Normative baseline: **NOT FROZEN**.
- Canonical invariant registry: **NOT LOCATED / NOT ESTABLISHED**.
- Historical approval and authority lineage: **NOT ESTABLISHED**.
- Full semantic equivalence across v4.0–v4.9: **NOT ESTABLISHED**.
- Test execution and independent qualification: **NOT EVIDENCED**.
- HPR-02: **FAIL / BLOCKED**.
- Implementation authorization: **NOT GRANTED**.
- Production qualification: **UNCHANGED**.

### 11.4 Next controlled work item

The next work item is not another version reconstruction. It is a source-backed **v4.0–v4.9 invariant and requirement crosswalk**: map each source-defined invariant to its exact source version, subject/predicate/scope/time/authority/consequence, dependencies, duplicate or conflict candidates, and available approval evidence. Keep unresolved mappings UNKNOWN. No canonical IDs, supersession edges or baseline freeze decisions may be created by inference.


## 12. Detailed source-verified identifier collision register

This section records exact meanings from the recovered Library source. It identifies repeated labels and different object meanings; it does **not** decide canonical ownership, merge records, or supersede any invariant/test.

### 12.1 RI-01–RI-16 — v4.1 vs v4.7

| ID | v4.1 — Referential Integrity | v4.7 — Global Recovery Invariant | Source-level assessment |
|---|---|---|---|
| RI-01 | Unique Identity | Recovery must not overwrite committed history | Different obligation |
| RI-02 | Unique Version | Recovery does not grant authority | Different obligation |
| RI-03 | Existing Source | Recovery does not approve a decision | Different obligation |
| RI-04 | Existing Target | Recovery does not activate Closure | Different obligation |
| RI-05 | Type Compatibility | UNKNOWN cannot be inferred into PASS | Different obligation |
| RI-06 | Version Binding | Missing events must not be filled by assumption | Different obligation |
| RI-07 | Scope Compatibility | Snapshot does not prove completeness | Different obligation |
| RI-08 | Temporal Validity | Hash does not prove authenticity | Different obligation |
| RI-09 | No Invalid Reference | Replay does not replace normative review | Different obligation |
| RI-10 | Provenance Binding | Rollback is limited to uncommitted transactions | Different obligation |
| RI-11 | Relationship Identity | A committed event is amended only by a new event | Different obligation |
| RI-12 | Historical Preservation | Compensation links to the original event | Different obligation |
| RI-13 | No Silent Replacement | Every recovery action has a journal | Different obligation |
| RI-14 | Revocation Propagation | Recovery action has idempotency control | Different obligation |
| RI-15 | Bidirectional Consistency | Stale snapshot cannot be used to commit | Different obligation |
| RI-16 | No Self-Validation | Concurrent recovery must be controlled | Different obligation |

**Finding:** the same 16 textual IDs map to different invariant meanings. This is an exact source-level identity collision, not merely a similarity of subject matter. The v4.7 source continues RI-17–RI-24 with recovery-specific invariants and has no corresponding v4.1 RI identifiers in that range. No namespace owner, disambiguating registry key, or authorized supersession record is present in the recovered sources.

### 12.2 CC-01–CC-05 — v4.2 vs v4.4 test identifiers

| ID | v4.2 — Concurrent Consistency | v4.4 — Custody |
|---|---|---|
| CC-01 | Two processes modify the same object; no lost update | Handover without an acceptance record; UNKNOWN or BLOCKED |
| CC-02 | Object changes while a relationship is being created; reference must not dangle | Custody gap; UNKNOWN |
| CC-03 | Evidence is replaced between validations; snapshot consistency | Digest changes after handover; FAIL |
| CC-04 | Approval is revoked during Closure; prevent stale-approval Closure | No source-defined CC-04 scenario row in the recovered concrete-scenario table |
| CC-05 | Dependency changes after validation; detect stale result | No source-defined CC-05 scenario row in the recovered concrete-scenario table |

**Finding:** CC-01–CC-03 are explicitly reused with different test scenarios. v4.4 plans CC-01–05 but only defines concrete CC-01–03 scenarios; CC-04–05 remain planned slots without individual scenario definitions. Do not invent v4.4 CC-04/05 outcomes.

### 12.3 CCI-01–CCI-05 — v4.2 vs v4.4 invariant identifiers

| ID | v4.2 — Concurrent Consistency Invariant | v4.4 — Custody Continuity Invariant |
|---|---|---|
| CCI-01 | Atomic Decision Snapshot | No Unrecorded Custody Transfer |
| CCI-02 | Optimistic Concurrency Verification | Custodian Identity |
| CCI-03 | No Stale Closure | Transfer Authorization |
| CCI-04 | Conflict Preservation | Transfer Acceptance |
| CCI-05 | Temporal Ordering | Content Integrity Across Transfer |

**Finding:** all five overlapping labels carry different meanings. v4.4 continues CCI-06–10 with custody-specific obligations. This is a source-verified identifier collision; semantic equivalence is not asserted.

### 12.4 GAI prefix family — v4.2 vs v4.5

| Source version | Range | Declared family | Example meanings |
|---|---|---|---|
| v4.2 | GAI-01–GAI-24 | Global Audit Invariants | Identity immutability; relationship immutability; historical preservation; concurrent consistency; validator independence; reproducibility |
| v4.5 | GAI-451–GAI-474 | Global Admissibility Invariants | Evidence identity preservation; purpose/claim-specific admissibility; authority traceability; approval and temporal validity; exclusion; downstream reliance; independent admissibility reconstruction |

The numeric ranges do not overlap. The shared GAI prefix and both sources' references to a Canonical Invariant Registry create a governance/namespace question, not an exact numeric ID collision. No registry evidence establishes whether these are one global family, reserved subranges or distinct families. Do not infer one-to-one mappings or common ownership.

### 12.5 Disposition and containment

- Preserve each source's exact identifier, source version, family name, object type and source meaning.
- Keep the collisions SOURCE-VERIFIED and canonical disposition OPEN / UNKNOWN.
- Do not rename, merge, re-key, assign global IDs, or infer supersession.
- Resolve only through an authoritative Canonical Invariant Registry plus owner/authority and approval evidence.
- A matching or repeated identifier is not evidence that two obligations are identical; a different identifier is not evidence that two obligations are unrelated.


## 13. v4.6 source-level semantic and namespace crosswalk

This section records only distinctions directly supported by the recovered v4.6 source. It is a source audit, not a canonical namespace decision or an approval of the proposed design.

### 13.1 CE-01–CE-05: event-category identifiers versus test identifiers

The v4.6 Change Event Registry uses CE-01–CE-14 as **event-category IDs**. The adversarial test matrix separately uses CE-01 and CE-02 as **test-case IDs**.

| Textual ID | Change Event Registry meaning | Adversarial test meaning | Assessment |
|---|---|---|---|
| CE-01 | Evidence Revoked | Change Event has no authority reference; expected BLOCKED | Same token, different object type |
| CE-02 | Evidence Corrected | Event is recorded more than once; expected idempotent handling | Same token, different object type |
| CE-03 | Evidence Superseded | No concrete CE-03 test row in the recovered mandatory-scenario table | Event category only in the checked source section |
| CE-04 | Custody Breach | No concrete CE-04 test row in the recovered mandatory-scenario table | Event category only in the checked source section |
| CE-05 | Provenance Disputed | No concrete CE-05 test row in the recovered mandatory-scenario table | Event category only in the checked source section |
| CE-06–CE-14 | Approval Revoked; Approval Expired; Authority Suspended; Authority Revoked; Invariant Superseded; Verdict Revoked; New Contradictory Evidence; Oracle Rule Defect; Closure Proof Defect | No matching CE-06–CE-14 test IDs are listed in the checked matrix | Event categories, not test coverage evidence |

**Finding:** CE-01 and CE-02 are a verified cross-type identifier collision inside v4.6 itself. The source uses the same unqualified textual namespace for event categories and tests. The source does not state a typed-ID convention (for example, event_type_id versus test_case_id) that would formally disambiguate them. Do not silently rename either family or assume the collision is harmless.

### 13.2 CEI-01–CEI-08: a third, distinct family

The v4.6 source separately lists eight Event Invariants:

| ID | Source-defined obligation |
|---|---|
| CEI-01 | Every change has its own ID |
| CEI-02 | A recorded event must not be directly edited |
| CEI-03 | A correction must create a correction event |
| CEI-04 | Actor and authority must be identified |
| CEI-05 | Effective time and recorded time must be distinguished |
| CEI-06 | An event must have an impact scope |
| CEI-07 | Impact must not be inferred automatically without grounds |
| CEI-08 | Every transition must trace to an event or valid delegated decision |

The source therefore distinguishes CE event categories, CEI event invariants, and CE-labelled test cases by headings/context, but does not provide one global typed identifier schema in the checked material. The CEI prefix is textually distinct; this does not resolve the CE event/test collision.

### 13.3 RC-01–RC-05: planned concurrency range versus concrete scenarios

The v4.6 test-group summary allocates five concurrency tests, RC-01–RC-05. The recovered mandatory-scenario table defines only three concrete RC scenarios:

| ID | Concrete source scenario | Expected result |
|---|---|---|
| RC-01 | Evidence is revoked concurrently with Closure approval | Conflict |
| RC-02 | Graph snapshot is stale | Reject transition |
| RC-03 | Retry of an already committed transition | No duplicate record |
| RC-04 | No individual scenario row found in the recovered mandatory-scenario table | UNDEFINED / NOT SPECIFIED |
| RC-05 | No individual scenario row found in the recovered mandatory-scenario table | UNDEFINED / NOT SPECIFIED |

**Finding:** the 5-slot planned range is not equivalent to five specified scenarios. RC-04 and RC-05 must remain undefined; no expected outcome or test procedure is inferred.

### 13.4 RC versus other v4.6 namespaces

The same v4.6 source declares the concurrency group as RC-01–05, while its listed invariant families include RGI (Reliance Graph Invariants) and RSI (Revalidation State Invariants), alongside CEI, IMI, CSI, ATI, RP and GSM. The source-level group label RC is therefore not, by itself, a declared invariant family. The recovered excerpt does not define a canonical relationship between the RC test IDs and RGI/RSI/CSI obligations.

Disposition: preserve RC as the source's test-group prefix; do not reinterpret it as RGI, RSI or another invariant family without an explicit source mapping.

### 13.5 v4.6 evidence completeness boundary

The recovered source specifies 40 planned test slots (eight groups × five), but the mandatory-scenario table supplies 20 concrete rows in total. The source's own v4.6 register identifies 20 remaining slots as undefined. The concrete rows are design specifications with expected outcomes, not evidence of execution. In particular:

- A test ID appearing in a matrix proves specification presence only.
- An expected outcome is not an observed result.
- The 20 undefined slots cannot be filled by extrapolating neighboring cases.
- AC-15 (Independent State Reconstruction) and AC-16 (Cross-version reconciliation) explicitly require experimental/independent evidence; design text alone is insufficient.

### 13.6 Required containment

- Preserve the three source object types: event category, event invariant, and test case.
- Record CE-01/CE-02 as a SOURCE-VERIFIED cross-type collision; canonical namespace disposition remains OPEN / UNKNOWN.
- Preserve RC-04/RC-05 as UNDEFINED / NOT SPECIFIED.
- Do not create test procedures, expected outcomes, typed-ID migrations, or invariant mappings by inference.
- Resolve namespace design only through an authoritative registry and documented owner/approval evidence.


## 14. v4.7–v4.9 source-level identifier and evidence crosswalk

This section extends the bounded source audit to v4.7, v4.8 and v4.9. Counts and identifiers below describe what the recovered design source specifies; they do not establish test execution, approval, or normative adoption.

### 14.1 v4.7 — recovery identifiers and cross-version RI collision

The recovered v4.7 source specifies:

| Family | Source range / count | Object type |
|---|---:|---|
| T01–T48 | 48 | Recovery/fault-injection test cases |
| RI-01–RI-24 | 24 | Global Recovery Invariants |
| RP-01–RP-15 | 15 | Recovery proof artifacts |
| AG-01–AG-20 | 20 | Acceptance criteria / gates |
| OR-01–OR-10 | 10 | Open risks |

The RI-01–RI-16 overlap with v4.1 is already itemized in Section 12. It is a verified same-token/different-meaning collision, not evidence that one family supersedes the other. v4.7 RI-17–RI-24 continue the recovery-specific family and must remain version-scoped.

The v4.7 source expressly distinguishes `RECOVERY_VERIFIED`, `DECISION_REVALIDATED` and `CLOSURE_RECONFIRMED`; success at one layer does not imply success at the next. Its 48 T-cases and 20 AG gates are described as design proposals; the source states fault injection was not executed and historical reconciliation was not proven against actual artifacts.

### 14.2 v4.8 — distinct test, invariant and dimension namespaces

The recovered v4.8 source specifies these separate families:

| Family | Source range / count | Object type |
|---|---:|---|
| FI-01–FI-16 | 16 | Representative fault-injection matrix rows |
| V48-01–V48-32 | 32 | Additional v4.8 adversarial test cases |
| CI-01–CI-08 | 8 | Containment invariants |
| ID-01–ID-08 | 8 | Independence dimensions, not test IDs |
| RAI-01–RAI-20 | 20 | Global Resilience Invariants |
| AC-01–AC-20 | 20 | Acceptance criteria |
| OR-48-01–OR-48-10 | 10 | Open risks |

The source explicitly says the 16 FI rows are representative and do not replace the v4.7 set of 48 tests. The V48-01–V48-32 group is described as 32 additional cases, yielding 80 test cases across v4.7–v4.8 in the source's stated accounting. That total is a design inventory, not an execution count.

The prefix `ID` is used for Independence Dimensions (ID-01–ID-08), while `FI` and `V48` are test families. Do not classify ID-01–ID-08 as test cases merely because they are numbered. Similarly, CI and RAI are invariant families and must not be conflated with test IDs.

### 14.3 v4.9 — normative baseline identifiers

The recovered v4.9 source specifies:

| Family | Source range / count | Object type |
|---|---:|---|
| N49-01–N49-36 | 36 | Adversarial test cases |
| NBI-01–NBI-24 | 24 | Global Normative Invariants |
| NC-01–NC-10 | 10 | Normative conflict categories |
| SR-01–SR-10 | 10 | Supersession requirements / gates |
| EG-01–EG-10 | 10 | Evidence-gap classifications |
| BC-01–BC-10 | 10 | Baseline change categories |
| FZ-01–FZ-09 | 9 | Baseline freeze procedure steps |
| AC-01–AC-20 | 20 | Acceptance criteria |
| OR-49-01–OR-49-10 | 10 | Open risks |

The v4.9 source uses the prefix `NC` for conflict categories, not test cases; `N49` is the test-case prefix. `SR`, `EG`, `BC` and `FZ` are separate requirement/classification/process families. These must not be collapsed into one test catalogue.

### 14.4 AC-01–AC-20 repeated across v4.6, v4.8 and v4.9

The same unqualified `AC-01`…`AC-20` sequence is reused in different version documents with different acceptance-criterion meanings. Examples from the source:

| Token | v4.6 meaning | v4.8 meaning | v4.9 meaning |
|---|---|---|---|
| AC-01 | Change Event Registry has a standard schema | Failure Domain Taxonomy exists | Normative Baseline Registry exists |
| AC-02 | Each event has actor, authority and temporal provenance | Fault Injection Matrix exists | Baseline Lifecycle exists |
| AC-03 | Reliance Graph has forward/reverse traceability | Coverage Record Schema exists | Freeze Contract exists |
| AC-04 | Graph has snapshot identity and version | Recovery Coverage Predicate exists | Cross-Version Invariant Reconciliation exists |
| AC-05 | Impact classification has defined rules | Containment Boundary Contract exists | Supersession Audit exists |

**Finding:** AC identifiers are version-local in the source context, not globally unique. A cross-version registry that stores only `AC-01` without version and source-artifact binding would be ambiguous. No source evidence authorizes renumbering or treating the repeated AC rows as identical.

### 14.5 v4.7–v4.9 design status and assurance boundary

- v4.7 labels the 48 tests and 24 recovery invariants as proposed design; fault injection is not executed.
- v4.8 labels its test suite and resilience controls as design; fault-injection execution and independent qualification are not verified.
- v4.9 states its 36 tests and 24 normative invariants are proposed; it separately states the actual normative baseline is not frozen, cross-version reconciliation is not verified over all artifacts, QEL is design-only, and independent baseline review has not occurred.
- None of these source statements constitutes an approval record, execution log, independent verdict, or baseline freeze manifest.

### 14.6 Containment and required canonical fields

Until an authoritative registry and valid approval evidence are recovered:

1. Preserve each identifier with `source_version`, `source_artifact`, `family`, `object_type`, and source meaning.
2. Treat `RI-01–RI-16` (v4.1/v4.7) and `AC-01–AC-20` (v4.6/v4.8/v4.9) as SOURCE-VERIFIED cross-version collisions.
3. Preserve ID-01–ID-08 in v4.8 as independence dimensions, not tests.
4. Preserve N49, NBI, NC, SR, EG, BC, FZ and OR-49 as distinct v4.9 families.
5. Do not infer global uniqueness, equivalence, extension, supersession, or approval from matching prefixes or sequence numbers.
6. Keep all design-only inventories separate from executed-test and qualification evidence.


## 15. Semantic crosswalk — v4.2 vs v4.4 CCI-01–CCI-05 (six-attribute review)

### 15.1 Evidence basis and method

This bounded comparison uses the recovered Library source `Markdown đã dán (1).md`:
- v4.2 CCI definitions: source lines 1380–1398.
- v4.4 CCI catalogue: source lines 2655–2668.
- v4.4 concrete custody scenarios: source lines 3038–3054.

The six comparison attributes are **Subject, Predicate, Scope, Time, Authority, Consequence**. An attribute is recorded only where the cited source states it. A family heading or short invariant label is not expanded into an unstated rule. The v4.4 source provides names for CCI-01–CCI-05 in the inspected catalogue, but no full normative predicate for those five rows in that section. Therefore the comparison cannot establish semantic equivalence, extension, refinement, supersession or conflict.

### 15.2 Attribute-level crosswalk

| ID | v4.2 source meaning | v4.4 source meaning | Subject | Predicate | Scope | Time | Authority | Consequence | Relationship disposition |
|---|---|---|---|---|---|---|---|---|---|
| CCI-01 | Atomic Decision Snapshot: a Decision references a defined input set and must not mix incompatible snapshots | No Unrecorded Custody Transfer | v4.2: Decision and its input set; v4.4: custody transfer (subject inferred only from the catalogue label) | v4.2: prohibit mixing incompatible snapshots; v4.4: UNKNOWN beyond label | v4.2: Decision input snapshot; v4.4: UNKNOWN | UNKNOWN in both definitions | UNKNOWN in both definitions | v4.2: incompatible snapshot mixing prohibited; v4.4: UNKNOWN | UNKNOWN |
| CCI-02 | Optimistic Concurrency Verification: detect data changes after the prior read or check | Custodian Identity | v4.2: data read/checked; v4.4: custodian identity (label only) | v4.2: detect post-read/check change; v4.4: UNKNOWN beyond label | v4.2: data participating in a read/check; v4.4: UNKNOWN | v4.2: after read/check; v4.4: UNKNOWN | UNKNOWN in both definitions | v4.2: change must be detected; v4.4: UNKNOWN | UNKNOWN |
| CCI-03 | No Stale Closure: Closure must not be issued from an outdated validation result | Transfer Authorization | v4.2: Closure and validation result; v4.4: transfer authorization (label only) | v4.2: prohibit Closure based on stale validation; v4.4: UNKNOWN beyond label | v4.2: Closure issuance; v4.4: UNKNOWN | v4.2: validation result must remain current at issuance; v4.4: UNKNOWN | UNKNOWN in both definitions | v4.2: stale-result Closure prohibited; v4.4: UNKNOWN | UNKNOWN |
| CCI-04 | Conflict Preservation: conflict must not be automatically resolved by overwriting one side | Transfer Acceptance | v4.2: conflicting states/sides; v4.4: transfer acceptance (label only) | v4.2: prohibit automatic overwrite resolution; v4.4: UNKNOWN beyond label | v4.2: conflict handling; v4.4: UNKNOWN | UNKNOWN in both definitions | UNKNOWN in both definitions | v4.2: conflict preserved rather than silently overwritten; v4.4: UNKNOWN | UNKNOWN |
| CCI-05 | Temporal Ordering: event order must be sufficiently determined to distinguish before/after mutation | Content Integrity Across Transfer | v4.2: events and mutation; v4.4: transferred content (label only) | v4.2: establish sufficient event order; v4.4: UNKNOWN beyond label | v4.2: event sequence around mutation; v4.4: UNKNOWN | v4.2: before/after mutation ordering; v4.4: UNKNOWN | UNKNOWN in both definitions | v4.2: distinguish pre-/post-mutation state; v4.4: UNKNOWN | UNKNOWN |

**Interpretation guard:** The v4.4 labels point to a custody domain distinct from the v4.2 definitions, but label-level contrast is not enough to certify a formal semantic conflict. The correct disposition for all five pairs is **IDENTIFIER COLLISION — SOURCE-VERIFIED; SEMANTIC RELATIONSHIP UNKNOWN**. This preserves the source-level finding in Section 12.3 without overstating the evidence.

### 15.3 What the v4.4 test scenarios do and do not establish

The v4.4 source defines three concrete custody scenarios:
- CC-01: handover without acceptance record → UNKNOWN or BLOCKED.
- CC-02: custody gap → UNKNOWN.
- CC-03: digest changes after handover → FAIL.

These scenarios support the custody domain represented by the v4.4 CCI catalogue, but they are **CC test cases**, not full definitions of CCI-01–CCI-05. The source does not explicitly map each CC test to a specific CCI invariant. No one-to-one mapping is inferred. The source's CC-04 and CC-05 planned slots have no concrete scenario definition in the inspected matrix.

### 15.4 Required disposition

1. Keep v4.2 CCI-01–CCI-05 and v4.4 CCI-01–CCI-05 as separate, version-scoped source records.
2. Preserve the six attributes independently; do not fill v4.4 gaps from its family title, nearby test cases, or assumptions about custody practice.
3. Do not classify these pairs as IDENTICAL, EXTENDS, REFINES, SUPERSEDES or CONFLICTS until complete normative definitions and an authorized cross-version decision are available.
4. Keep canonical mapping, ownership, approval and supersession **OPEN / UNKNOWN**.
5. This section is a source-based design crosswalk only; it is not a test result, independent review, invariant approval or baseline freeze.


## 16. Six-attribute semantic crosswalk — v4.1 vs v4.7 RI-01–RI-16

### 16.1 Source basis and evidence levels

Sources recovered from Library:
- v4.1 Referential Integrity table and RI-15 / RI-16 elaborations: Markdown đã dán (1).md, source lines 878–930.
- v4.7 Global Recovery Invariants table: Markdown đã dán (1)(1).md, source lines 593–619.
- v4.7 cross-version reconciliation statement: same v4.7 source, lines 645–658.

The six attributes are **Subject, Predicate, Scope, Time, Authority, Consequence**. UNKNOWN means the inspected source does not define that attribute at the individual-invariant level. Section headings provide context, not a complete per-invariant rule.

Two evidence levels must remain separate:

1. **Version-level preservation statement — SOURCE-VERIFIED:** v4.7 says it does not replace previously designed control layers and requires preservation of v4.1 identity and referential integrity during recovery.
2. **Pair-level semantic relationship — NOT ESTABLISHED:** the v4.7 RI table gives concise recovery obligations but does not formally map each v4.7 RI-01–RI-16 to each v4.1 RI-01–RI-16. The version-level statement is not a pairwise mapping.

### 16.2 Pair-by-pair six-attribute inventory

| ID | v4.1 source meaning | v4.7 source meaning | Subject | Predicate | Scope | Time | Authority | Consequence | Pair disposition |
|---|---|---|---|---|---|---|---|---|---|
| RI-01 | Unique Identity — no duplicate logical ID | Recovery must not overwrite committed history | v4.1: logical identity; v4.7: committed history | v4.1: logical ID unique; v4.7: recovery must not overwrite committed history | v4.1: logical-ID namespace; v4.7: recovery context, exact boundary UNKNOWN | v4.7: already committed history; v4.1: UNKNOWN | UNKNOWN | v4.1: duplicate logical ID disallowed; v4.7: committed history protected | UNKNOWN |
| RI-02 | Unique Version — no duplicate version identity | Recovery does not grant authority | v4.1: version identity; v4.7: recovery authority | v4.1: version identity unique; v4.7: recovery cannot itself grant authority | v4.1: version identity; v4.7: recovery authority boundary | UNKNOWN | v4.7 addresses authority but does not identify actor or authority source | v4.1: duplicate version identity disallowed; v4.7: recovery alone cannot grant authority | UNKNOWN |
| RI-03 | Existing Source — source must exist | Recovery does not approve a decision | v4.1: relationship source object; v4.7: decision approval | v4.1: referenced source must exist; v4.7: recovery cannot approve a decision | v4.1: source endpoint; v4.7: decision approval during recovery | UNKNOWN | v4.7 does not define approver/authority | v4.1: missing source violates condition; v4.7: recovery is not an approval act | UNKNOWN |
| RI-04 | Existing Target — target must exist | Recovery does not activate Closure | v4.1: relationship target object; v4.7: Closure state | v4.1: referenced target must exist; v4.7: recovery cannot activate Closure | v4.1: target endpoint; v4.7: Closure activation during recovery | UNKNOWN | v4.7 does not define who may activate Closure | v4.1: missing target violates condition; v4.7: recovery cannot activate Closure | UNKNOWN |
| RI-05 | Type Compatibility — relationship type must be correct | UNKNOWN must not be inferred into PASS | v4.1: relationship and endpoint types; v4.7: verdict states | v4.1: enforce correct relationship type; v4.7: prohibit UNKNOWN-to-PASS inference | v4.1: relationship type constraints; v4.7: verdict evaluation in recovery context | UNKNOWN | UNKNOWN | v4.1 source says incompatible type is FAIL; v4.7 says UNKNOWN cannot become PASS by inference | UNKNOWN |
| RI-06 | Version Binding — reference must point to correct version | Missing events must not be filled by assumption | v4.1: versioned reference; v4.7: missing event/history record | v4.1: bind reference to correct version; v4.7: do not invent absent events | v4.1: reference/version relationship; v4.7: recovery event history | v4.1: version-specific; v4.7: event absence in reconstructed history, exact boundary UNKNOWN | UNKNOWN | v4.1: incorrect binding violates condition; v4.7: assumed events must not be inserted | UNKNOWN |
| RI-07 | Scope Compatibility — scopes must be compatible | Snapshot does not prove completeness | v4.1: related-object scopes; v4.7: recovery snapshot | v4.1: require compatible scopes; v4.7: snapshot alone does not establish completeness | v4.1: relationship scope; v4.7: recovery snapshot coverage | UNKNOWN | UNKNOWN | v4.1: incompatible scope violates condition; v4.7: snapshot alone is insufficient completeness proof | UNKNOWN |
| RI-08 | Temporal Validity — within valid time interval | Hash does not prove authenticity | v4.1: validity interval; v4.7: hash and authenticity | v4.1: reference within effective interval; v4.7: hash alone cannot establish authenticity | v4.1: temporal validity of reference/object; v4.7: authenticity of recovery evidence/artifact | v4.1 explicitly concerns validity interval; v4.7: UNKNOWN | UNKNOWN | v4.1: out-of-interval reference violates condition; v4.7: hash alone is insufficient authenticity proof | UNKNOWN |
| RI-09 | No Invalid Reference — no reference to invalid object | Replay does not replace normative review | v4.1: referenced object; v4.7: replay and normative review | v4.1: prohibit invalid-object reference; v4.7: replay cannot substitute for normative review | v4.1: reference validity; v4.7: recovery replay and normative evaluation | UNKNOWN | v4.7 requires normative review but does not define its authority/owner | v4.1: invalid reference violates condition; v4.7: replay alone cannot satisfy normative review | UNKNOWN |
| RI-10 | Provenance Binding — source/provenance basis required | Rollback limited to uncommitted transactions | v4.1: provenance basis; v4.7: rollback transaction | v4.1: bind record/reference to provenance; v4.7: restrict rollback to uncommitted transactions | v4.1: provenance of record/reference; v4.7: transaction rollback boundary | v4.7 explicitly distinguishes uncommitted transactions; v4.1: UNKNOWN | UNKNOWN | v4.1: provenance basis required; v4.7: rollback constrained to uncommitted transactions | UNKNOWN |
| RI-11 | Relationship Identity — relationship has its own ID | A committed event is amended only by a new event | v4.1: relationship record; v4.7: committed event | v4.1: each relationship has its own ID; v4.7: amend committed event by creating a new event | v4.1: Relationship Registry; v4.7: event history | v4.7 explicitly applies after event commit; v4.1: UNKNOWN | UNKNOWN | v4.1: relationship identity distinct; v4.7: do not directly rewrite committed event | UNKNOWN |
| RI-12 | Historical Preservation — preserve history | Compensation must link to original event | v4.1: historical records; v4.7: compensation and original event | v4.1: preserve history; v4.7: link compensation to originating event | v4.1: historical record set; v4.7: compensation-event lineage | v4.7 presupposes an original event; exact timing UNKNOWN | UNKNOWN | v4.1: history preserved; v4.7: compensation must retain original-event linkage | UNKNOWN |
| RI-13 | No Silent Replacement — no silent replacement | Every recovery action must have a journal | v4.1: replaced object/version; v4.7: recovery action | v4.1: prohibit silent replacement; v4.7: journal every recovery action | v4.1: record/object replacement; v4.7: recovery-action audit trail | UNKNOWN | UNKNOWN | v4.1: silent replacement prohibited; v4.7: each recovery action journaled | UNKNOWN |
| RI-14 | Revocation Propagation — handle revocation impact | Recovery action must have idempotency control | v4.1: revoked object/reference and dependents; v4.7: recovery action | v4.1: handle revocation impact; v4.7: require idempotency control | v4.1: revocation dependencies; v4.7: repeated/retried recovery actions | v4.1: upon revocation; v4.7: during action/retry, exact window UNKNOWN | UNKNOWN | v4.1: revocation impact handled; v4.7: repeated action controlled for idempotency | UNKNOWN |
| RI-15 | Bidirectional Consistency — both reference directions must agree | Stale snapshot must not be used to commit | v4.1: reciprocal references/Relationship Registry; v4.7: snapshot used for commit | v4.1: require bidirectional consistency; v4.7: prohibit commit using stale snapshot | v4.1: both sides of relationship; v4.7: commit based on recovery snapshot | v4.7 explicitly identifies staleness at commit; v4.1: UNKNOWN | UNKNOWN | v4.1: inconsistent reciprocal reference not accepted; v4.7: stale-snapshot commit prohibited | UNKNOWN |
| RI-16 | No Self-Validation — record cannot validate itself | Concurrent recovery must be controlled | v4.1: record and validity proof; v4.7: concurrent recovery operations | v4.1: prohibit self-validation; v4.7: control concurrent recovery | v4.1: independent validation of record/Closure; v4.7: concurrent recovery execution | v4.7 explicitly concerns concurrency; v4.1: UNKNOWN | v4.1 requires validation not to rely solely on self-declared fields; actor/role details UNKNOWN; v4.7: UNKNOWN | v4.1: self-declared fields do not prove independent validity; v4.7: concurrent recovery must be controlled | UNKNOWN |

### 16.3 Version-level reconciliation — established finding

The v4.7 source explicitly states that it does **not replace** previously designed control layers and instead adds preservation and recovery capability. Its version matrix specifically requires v4.7 to preserve v4.1 identity and referential integrity during recovery. The same source states that actual artifacts were not available to confirm the complete cross-version reconciliation.

This supports a **version-level preservation requirement** for v4.1's identity/referential-integrity layer. It does not supply a pairwise mapping from v4.7 RI-01–RI-16 to v4.1 RI-01–RI-16. Matching numeric suffixes must not be treated as one-to-one mappings.

### 16.4 Classification and containment

- All 16 repeated textual IDs remain **SOURCE-VERIFIED IDENTIFIER COLLISIONS**.
- For each same-numbered pair, the six-attribute semantic relationship remains **UNKNOWN** on the inspected definitions. Different short labels alone do not prove a formal semantic conflict.
- At version level, v4.7's stated relationship to v4.1 is **PRESERVE / DO NOT REPLACE**. This is a source-stated design dependency, not an approval or implementation result.
- Do not assign IDENTICAL, EXTENDS, REFINES, SUPERSEDES or CONFLICTS to individual pairs without complete definitions and an authorized mapping decision.
- Preserve source version, artifact, family, object type, exact identifier and source meaning as mandatory disambiguating fields.
- No canonical namespace, owner, approval, test execution, independent qualification or normative freeze is established by this crosswalk.


## 17. Version-scoped AC crosswalk — v4.6, v4.8 and v4.9

### 17.1 Source basis and limits

Recovered Library sources:
- `Markdown đã dán (1).md`: v4.6 section **Acceptance Criteria HPR-02 v4.6** (16 proposed gates).
- `Markdown đã dán (1)(1).md`: v4.8 section **Acceptance Criteria** (20 proposed gates) and v4.9 section **Acceptance Criteria v4.9** (20 proposed gates).

The three lists reuse the same unqualified identifiers, but they specify different version-local requirements. The criterion wording is the full source-level description available in these tables; the sources do not provide a separate complete normative definition for every AC row. Accordingly:
- **Subject** and **Predicate** below are limited to the criterion's literal stated artifact/condition.
- **Scope**, **Time**, **Authority**, and **Consequence** remain **UNKNOWN** at individual-criterion level unless explicitly stated in the row wording.
- A requirement to "have" a document, schema, matrix or test case is not evidence that the artifact exists, was approved, was executed, or passed.
- v4.6 defines only AC-01–AC-16. AC-17–AC-20 are **NOT DEFINED IN THE INSPECTED v4.6 SOURCE**, not missing requirements inferred from later versions.

### 17.2 Complete version-local criterion inventory

| ID | v4.6 source criterion | v4.8 source criterion | v4.9 source criterion |
|---|---|---|---|
| AC-01 | Change Event Registry has a standard schema | Failure Domain Taxonomy exists | Normative Baseline Registry exists |
| AC-02 | Each Event has actor, authority and temporal provenance | Fault Injection Matrix exists | Baseline Lifecycle exists |
| AC-03 | Reliance Graph has forward/reverse traceability | Coverage Record Schema exists | Freeze Contract exists |
| AC-04 | Graph has snapshot identity and version | Recovery Coverage Predicate exists | Cross-Version Invariant Reconciliation exists |
| AC-05 | Impact classification has defined rules | Containment Boundary Contract exists | Supersession Audit exists |
| AC-06 | UNKNOWN must not be converted to NONE | Blast-radius assessment exists | Partial Supersession Rules exist |
| AC-07 | M4 dependency is separately controlled | Independence Dimensions exist | Normative Conflict Register exists |
| AC-08 | Revalidation State Machine has a transition contract | Independent Verdict Contract exists | Conflict Severity Model exists |
| AC-09 | Illegal transitions are absent | Cross-Version Compatibility Matrix exists | Conflict Resolution Lifecycle exists |
| AC-10 | Closure suspension does not erase history | Migration Invariants exist | Qualification Evidence Ledger exists |
| AC-11 | Reopening has valid authority | Closure Survival Contract exists | Evidence Completeness Predicate exists |
| AC-12 | Separation of duties is checked | Qualification Boundary exists | Baseline Change Control exists |
| AC-13 | Concurrency and stale snapshots are checked | Fault Injection Execution Protocol exists | Freeze Manifest exists |
| AC-14 | Revalidation Proof Package is complete | 32 additional test cases exist | Conflict Resolution Engine Specification exists |
| AC-15 | Independent State Reconstruction succeeds | 20 Resilience Invariants exist | 36 test cases exist |
| AC-16 | Cross-version reconciliation has evidence | Cross-version reconciliation exists | 24 normative invariants exist |
| AC-17 | NOT DEFINED IN INSPECTED v4.6 SOURCE | Exception handling exists | Qualification Block Predicate exists |
| AC-18 | NOT DEFINED IN INSPECTED v4.6 SOURCE | No automatic qualification path | Cross-version reconciliation exists |
| AC-19 | NOT DEFINED IN INSPECTED v4.6 SOURCE | No automatic Closure reactivation | Exception register exists |
| AC-20 | NOT DEFINED IN INSPECTED v4.6 SOURCE | Every claim has evidence binding | No automatic qualification path |

### 17.3 Six-attribute semantic disposition

For each version-local AC row, the inspected source supports only the following bounded extraction:

| Attribute | What is supported | What remains unresolved |
|---|---|---|
| Subject | The artifact or condition named in the criterion wording (for example, Registry, Matrix, Closure, Evidence Ledger) | Full object model, owner and canonical identity |
| Predicate | The literal requirement stated (for example, "exists", "has schema", "must not", "is checked") | Normative testable predicate, threshold and validation method unless separately specified |
| Scope | UNKNOWN at individual AC level | System boundary, affected object types, exclusions and dependency reach |
| Time | UNKNOWN at individual AC level; v4.6 AC-02 mentions temporal provenance as a required Event attribute, not a complete temporal validity rule | Applicable time window, effective date, ordering and expiry |
| Authority | v4.6 AC-02 names an Event authority field; other AC rows do not identify an approving authority | Authorized owner, approver, delegation, approval record and authority scope |
| Consequence | Only explicit negative constraints can be stated literally (e.g. no UNKNOWN-to-NONE conversion; no automatic qualification or Closure reactivation) | Failure disposition, blocking propagation, remediation and qualification effect for each AC |

This is deliberately not a fabricated 56-row expansion of six attributes. The source lists are acceptance-criterion headlines, not full normative definitions. Filling missing attributes by extrapolating from nearby sections would exceed the evidence.

### 17.4 Collision analysis and version-level distinctions

- **AC-01–AC-16:** repeated tokens are SOURCE-VERIFIED across all three versions, but the criterion subjects and predicates differ. For example, AC-01 refers respectively to an Event Registry schema, a Failure Domain Taxonomy, and a Normative Baseline Registry.
- **AC-17–AC-20:** v4.8 and v4.9 define these rows; the inspected v4.6 list ends at AC-16. The absence in v4.6 is not evidence of supersession or conflict.
- **Version-local grouping:** v4.6 ACs concern Decision Reliance / Closure revalidation; v4.8 ACs concern resilience and fault-injection assurance; v4.9 ACs concern normative baseline, conflict and freeze governance. These are source-described themes, not proof of formal dependency or priority.
- **No pairwise semantic relationship is assigned.** The available criterion wording is sufficient to establish repeated identifiers and differing stated subjects, but not to certify IDENTICAL, EXTENDS, REFINES, SUPERSEDES or CONFLICTS as formal normative relationships.
- Preserve each row as `(source_version, source_artifact, family=Acceptance Criteria, object_type=AC, exact_id, exact_source_wording)`. Do not merge the three sequences into one global AC namespace.

### 17.5 Acceptance and qualification boundary

All three source lists describe proposed acceptance criteria. In particular:
- v4.6 explicitly states AC-15 (Independent State Reconstruction) and AC-16 (Cross-Version Reconciliation) cannot be accepted by design documents alone; experimental data, independent checking and reproducible evidence are required.
- v4.8 explicitly states that satisfying the design criteria permits only consideration of design completion; it does not mean qualification has been achieved.
- v4.9's acceptance list is a design requirement inventory; the source separately states the normative baseline is not frozen and cross-version reconciliation is not verified across all artifacts.

Therefore, this crosswalk establishes **source wording and identifier reuse only**. It does not establish artifact existence, test execution, acceptance, approval, normative freeze or production qualification.
