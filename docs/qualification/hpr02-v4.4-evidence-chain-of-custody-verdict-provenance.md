# HPR-02 v4.4 — Evidence Chain-of-Custody & Verdict Provenance Closure Audit

> **Artifact class:** reconstructed design/audit proposal  
> **Status:** DESIGN BASELINE — EXECUTION & VERIFICATION PENDING  
> **Authority:** no approval, normative freeze, qualification PASS, or implementation authority is asserted by this document.  
> **Lineage:** freshly reconstructed from the available v4.4 source material in the project conversation/library. This is not represented as recovery of a historical GitHub v4.4 commit or PR.

## 0. Purpose and boundary

v4.4 addresses whether the exact Evidence relied upon by an Audit Oracle can be traced from its original source through acquisition, custody, transformation, validation, test execution, and final Verdict.

Six objectives:

1. Source-to-Evidence provenance.
2. Evidence custody continuity.
3. Evidence-to-Test binding integrity.
4. Test-to-Verdict provenance.
5. Post-audit Evidence mutation and revocation handling.
6. Independent Verdict reconstruction.

A reference, filename, identifier, or digest alone does not prove source authenticity, custody continuity, truth, or correct use. A successful later stage does not retrospectively validate an earlier stage.

Out of scope: runtime implementation, provider/data adapter changes, production execution, authority changes, and any modification to the current HPR-02 FAIL/BLOCKED disposition.

## 1. Chain-of-Custody trust model

Seven linked stages are required:

| Stage | Required record / question |
|---|---|
| SOURCE | What is the originating source and its scope? |
| ACQUISITION | Who acquired it, how, and when? |
| IDENTIFICATION | Which exact content and version were acquired? |
| CUSTODY | Who controlled it, and what transfers/access occurred? |
| VALIDATION | What integrity, authenticity, and scope checks were actually performed? |
| UTILIZATION | Which exact Evidence version entered which Test Execution? |
| VERDICT | Which rules, observations, exceptions, and reviewer produced the Verdict? |

Trust boundaries: source, acquisition, custody, validation, utilization, verdict, and archive. Acquisition actor is not automatically an authenticator; custodian is not automatically an approver; Verdict author is not automatically an independent verifier.

## 2. Evidence Provenance Contract

### 2.1 Canonical provenance record

| Field | Requirement | Meaning |
|---|---|---|
| provenance_id | Required | Unique provenance record |
| evidence_id / evidence_version | Required | Exact Evidence identity |
| source_identity | Required | Declared source identity |
| source_location | Conditional | Source locator, subject to access/sensitivity controls |
| acquisition_method / timestamp / actor | Required | How, when, and by whom acquired |
| original_format | Required | Original format |
| content_digest | Required | Content digest with algorithm identified |
| source_attestation | Conditional | Source-side attestation, if available |
| acquisition_log | Required | Acquisition event reference |
| provenance_status | Required | Explicit P0/P1/P2 status |

### 2.2 Provenance assurance levels

- **P0 — DECLARED:** source and acquisition are declared but not independently corroborated.
- **P1 — CORROBORATED:** independent corroboration exists and is referenced.
- **P2 — INDEPENDENTLY_AUTHENTICATED:** source identity and acquisition process have been authenticated by a method appropriate to the Evidence type.

Metadata volume or a hash does not upgrade P0 to P1 or P1 to P2. A digest identifies content under a specified algorithm; it does not establish who created the file, where it came from, or whether its assertions are true.

### 2.3 Evidence Provenance Invariants (EPI)

| ID | Invariant |
|---|---|
| EPI-01 | Source Identification |
| EPI-02 | Acquisition Traceability |
| EPI-03 | Exact Version Binding |
| EPI-04 | Content Identification |
| EPI-05 | Actor Accountability |
| EPI-06 | Source Scope |
| EPI-07 | No False Authentication |
| EPI-08 | Provenance Preservation |

All EPI identifiers and definitions are proposed pending registry ownership and approval. They must not silently be treated as approved CIR entries.

## 3. Evidence Chain-of-Custody Ledger

Custody history must be represented as append-only event records, not as a mutable free-text `custodian_history` field.

### 3.1 Custody Event schema

Required/conditional fields: `custody_event_id`, `evidence_id`, `evidence_version`, `event_type`, `previous_custodian`, `new_custodian`, `event_actor`, `event_timestamp`, `event_reason`, `integrity_check`, `transfer_reference`, `previous_event_digest`, and `event_digest`. Conditional fields must carry an explicit reason when absent.

Event types: ACQUIRED, REGISTERED, TRANSFERRED, ACCESSED, COPIED, TRANSFORMED, VALIDATED, QUARANTINED, RELEASED, REVOKED, ARCHIVED, RESTORED.

COPIED and TRANSFORMED events must identify parent and child Evidence; neither output may silently replace the original.

### 3.2 Custody Continuity Invariants (CCI)

| ID | Invariant |
|---|---|
| CCI-01 | No Unrecorded Custody Transfer |
| CCI-02 | Custodian Identity |
| CCI-03 | Transfer Authorization |
| CCI-04 | Transfer Acceptance |
| CCI-05 | Content Integrity Across Transfer |
| CCI-06 | No Silent Copy Substitution |
| CCI-07 | Transformation Lineage |
| CCI-08 | Historical Custody Preservation |
| CCI-09 | No Unauthorized Access Suppression |
| CCI-10 | Custody Gap Disclosure |

A custody gap produces `CUSTODY_CONTINUITY=UNKNOWN` unless sufficient independent evidence resolves it. The gap must not be filled by a retroactive record unless that record is explicitly marked retrospective, attributed, justified, and independently assessed. Missing history is not proof of tampering, but neither is it proof of continuity.

## 4. Evidence Transformation & Derivation Integrity

Evidence classes must remain distinct: Original Evidence, Derived Evidence, Transformed Evidence, Analytical Artifact, and Audit Output.

Each transformation record must identify parent Evidence, method, tool and version (if applicable), parameters, execution timestamp, actor, output digest, known limitations, and verification result.

### 4.1 Transformation Invariants (TI)

| ID | Invariant |
|---|---|
| TI-01 | Parent Preservation |
| TI-02 | Transformation Disclosure |
| TI-03 | Output Identity |
| TI-04 | Tool Version Binding |
| TI-05 | Parameter Traceability |
| TI-06 | Loss Disclosure |
| TI-07 | Semantic Preservation Assessment |
| TI-08 | Reproducible Transformation, where required |
| TI-09 | No Original Substitution |
| TI-10 | Correct Derived Evidence Classification |

A valid digest of OCR output does not prove OCR accuracy. Normalization does not automatically preserve semantics. Where loss or semantic alteration cannot be assessed, the relevant claim remains UNKNOWN or is blocked according to the applicable normative rule.

## 5. Evidence-to-Test Execution Binding

Every Test Execution must have its own immutable Input Evidence Manifest.

Required fields: `execution_id`, `test_id`, `test_version`, `input_manifest_id`, exact `evidence_refs` and `evidence_versions`, execution environment, executor identity, timestamp, observed output, output digest, and execution status.

### 5.1 Execution binding invariants (ETB)

- ETB-01: no Test Execution without an Input Evidence Manifest.
- ETB-02: every Evidence reference resolves to an exact version.
- ETB-03: post-execution Evidence replacement requires a new execution record; no silent mutation.
- ETB-04: record environment conditions that can affect the result.
- ETB-05: do not reuse another Test's output without a documented compatibility basis.
- ETB-06: distinguish input Evidence from output Evidence.
- ETB-07: trace execution to original Evidence.
- ETB-08: bind execution to the exact Invariant version.

Stale Evidence checks must distinguish: invalid at time of use; valid at time of use but revoked later; superseded by a newer version; and revoked for a reason immaterial to the claim. A simple `execution_status=PASS` is insufficient where Evidence status or reliance has changed.

## 6. Verdict Provenance Manifest

Each Verdict, including FAIL, BLOCKED, and UNKNOWN, must have a provenance record. Detailed provenance must not be reserved only for PASS.

### 6.1 Canonical Verdict Provenance Record

Required fields: `verdict_id`, `audit_id`, `invariant_ref`, `invariant_version`, `test_execution_refs`, `evidence_manifest_ref`, `custody_manifest_ref`, `provenance_manifest_ref`, `oracle_version`, `oracle_rule_ref`, `observed_facts`, `exceptions`, `verdict`, and `verdict_digest`. `reviewer_ref` is required where independent review is claimed.

A FAIL record additionally identifies the violated Invariant, observed facts establishing the violation, supporting Evidence, Test Execution, applicable rule, detection time, and impact scope. This distinguishes a demonstrated failure from an unconfirmed warning.

### 6.2 Verdict Provenance Invariants (VPI)

| ID | Invariant |
|---|---|
| VPI-01 | Every Verdict Has a Unique Identity |
| VPI-02 | Every Verdict Binds an Invariant Version |
| VPI-03 | Every PASS Binds Test Execution |
| VPI-04 | Every PASS Binds Supporting Evidence |
| VPI-05 | Evidence Custody Is Traceable |
| VPI-06 | Oracle Version Is Explicit |
| VPI-07 | Exceptions Are Preserved |
| VPI-08 | Reviewer Identity Is Verifiable |
| VPI-09 | Verdict History Is Immutable |
| VPI-10 | Verdict Can Be Independently Reconstructed |

## 7. Post-Audit Evidence Mutation & Revocation

Recognized events: EVIDENCE_CORRECTED, EVIDENCE_SUPERSEDED, EVIDENCE_REVOKED, SOURCE_RETRACTED, CUSTODY_BREACH, DIGEST_MISMATCH, PROVENANCE_DISPUTED, NEW_CONTRADICTORY_EVIDENCE.

Proposed Verdict impact lifecycle:

`ACTIVE → IMPACT_REVIEW → CONFIRMED / QUALIFIED / REVOKED / REOPENED`

These are Verdict lifecycle states, not Evidence states. Impact assessment must identify affected downstream Verdicts and closures, preserve the original record, and require explicit reopening authority where applicable.

### 7.1 Post-Audit Impact Invariants (PAI)

| ID | Invariant |
|---|---|
| PAI-01 | No Silent Verdict Invalidation |
| PAI-02 | Revocation Event Preservation |
| PAI-03 | Downstream Verdict Identification |
| PAI-04 | Historical Verdict Preservation |
| PAI-05 | Impact Assessment Required |
| PAI-06 | No Automatic Validity Assumption |
| PAI-07 | No Automatic Rejection Without Assessment |
| PAI-08 | Explicit Reopening Authority |
| PAI-09 | Closure Impact Traceability |
| PAI-10 | Revalidation Evidence Binding |

If Evidence is revoked at T2 but a Verdict was issued at T1, do not rewrite the historical Verdict as though the revocation were known at T1. Preserve the original Verdict, Evidence status at T1, revocation event at T2, impact assessment, and any subsequent reassessment. Current reliance may change without rewriting history.

## 8. Independent Verdict Reconstruction

An independent reviewer must be able to start from a Verdict and reconstruct the chain backwards:

`VERDICT → ORACLE RULE + INVARIANT VERSION → TEST EXECUTION + INPUT MANIFEST → EVIDENCE + CUSTODY + PROVENANCE → ORIGINAL SOURCE`

The reviewer must determine the Invariant and version, Test and execution conditions, exact Evidence versions, custody gaps, transformations and limitations, Oracle rules, exceptions/conflicts, and whether the result is reproducible.

Reconstruction outcomes:

- RECONSTRUCTED
- PARTIALLY_RECONSTRUCTED
- NOT_RECONSTRUCTED
- RECONSTRUCTION_CONFLICT

`RECONSTRUCTED` is not equivalent to `VERDICT_VALID`; it establishes traceability/reproducibility of the decision path, not the substantive correctness of the conclusion.

## 9. Adversarial Test Matrix

The source proposal specifies 28 test cases:

| Group | Range | Count |
|---|---:|---:|
| Provenance | EP-01–05 | 5 |
| Custody | CC-01–05 | 5 |
| Transformation | TI-01–04 | 4 |
| Execution binding | ETB-01–04 | 4 |
| Verdict provenance | VP-01–04 | 4 |
| Post-audit mutation | PA-01–03 | 3 |
| Reconstruction | IR-01–03 | 3 |
| **Total** | | **28** |

Representative expected outcomes:

| Test | Adversarial condition | Expected outcome |
|---|---|---|
| EP-01 | File has hash but source cannot be identified | UNKNOWN |
| EP-02 | Source identity mismatch | FAIL |
| EP-03 | Undisclosed retrospective provenance | FAIL |
| CC-01 | Transfer lacks acceptance record | UNKNOWN or BLOCKED |
| CC-02 | Custody gap | UNKNOWN |
| CC-03 | Digest changes after transfer | FAIL |
| TI-01 | OCR omits material content | FAIL if conclusion is affected |
| TI-02 | Derived Evidence lacks original linkage | FAIL |
| ETB-01 | Test uses wrong Evidence version | FAIL |
| ETB-02 | Test lacks input manifest | FAIL |
| VP-01 | PASS has no Evidence binding | FAIL |
| VP-02 | Oracle version is unidentified | BLOCKED |
| PA-01 | Evidence revoked after audit | IMPACT REVIEW |
| PA-02 | New Evidence contradicts old conclusion | REOPEN REVIEW |
| IR-01 | Verdict cannot be traced to source | NOT_RECONSTRUCTED |
| IR-02 | Independent reviewer reconstructs a different result | RECONSTRUCTION_CONFLICT |

These are proposed expected outcomes, not executed test results. The full 28-case matrix requires formal test definitions, fixtures, expected/observed result separation, and execution evidence before any test can be marked PASS.

## 10. Unified Chain-of-Custody & Verdict Invariant Registry proposal

Twenty proposed high-level invariants (GCI):

| ID | Invariant |
|---|---|
| GCI-01 | Source Identity Preservation |
| GCI-02 | Acquisition Accountability |
| GCI-03 | Provenance Continuity |
| GCI-04 | Custody Event Immutability |
| GCI-05 | Transfer Authorization |
| GCI-06 | Transfer Acceptance |
| GCI-07 | Transformation Lineage |
| GCI-08 | Original Evidence Preservation |
| GCI-09 | Derived Evidence Disclosure |
| GCI-10 | Evidence-to-Test Binding |
| GCI-11 | Test-to-Invariant Binding |
| GCI-12 | Verdict-to-Oracle Binding |
| GCI-13 | Verdict Provenance Completeness |
| GCI-14 | No Unsupported PASS |
| GCI-15 | Post-Audit Mutation Disclosure |
| GCI-16 | Revocation Impact Propagation |
| GCI-17 | Historical Verdict Preservation |
| GCI-18 | Independent Reconstruction |
| GCI-19 | No Provenance Self-Authentication |
| GCI-20 | No Unsupported Verdict Finality |

The source proposal suggests these as an extension to the v4.3 CIR. This document does not register them, assign ownership, approve them, or resolve possible identifier collisions. Registration requires an authorized registry owner, canonical namespace, version, approval record, and cross-version reconciliation.

## 11. Acceptance Criteria

Twelve proposed gates:

- AC-01: Evidence Provenance has a canonical schema.
- AC-02: Chain-of-Custody uses an independently addressable event ledger.
- AC-03: Custody gaps are never silently ignored.
- AC-04: Evidence transformations preserve lineage.
- AC-05: Original Evidence cannot be silently replaced by Derived Evidence.
- AC-06: Test Execution binds an Input Evidence Manifest.
- AC-07: Every Verdict has a Verdict Provenance Manifest.
- AC-08: PASS has complete Evidence-to-Test binding.
- AC-09: Post-audit mutation triggers impact assessment.
- AC-10: Historical Verdicts are preserved.
- AC-11: Independent Verdict Reconstruction is demonstrable.
- AC-12: Closure cannot rely on a Verdict with insufficient provenance.

**Special AC-11 condition:** a process diagram or schema is not sufficient. At least one independently performed reconstruction must include complete inputs, applicable rules, Evidence, custody/provenance, execution record, and observed result.

## 12. Open Risk Register

| Risk | Description | Status |
|---|---|---|
| R-441 | Source authenticity not independently verified | UNKNOWN |
| R-442 | Custody continuity not demonstrated | UNKNOWN |
| R-443 | Transformation fidelity not tested | UNKNOWN |
| R-444 | Evidence-to-Test binding not demonstrated | UNKNOWN |
| R-445 | Verdict provenance completeness not demonstrated | UNKNOWN |
| R-446 | Post-audit revocation propagation not tested | UNKNOWN |
| R-447 | Independent reconstruction not performed | UNKNOWN |
| R-448 | Full reconciliation against v3.x normative requirements incomplete | UNKNOWN |

These are unresolved risks, not confirmed defects. Their status must not be upgraded without evidence.

## 13. Cross-version dependencies and conflict controls

- v4.4 depends conceptually on the v4.3 Audit Oracle and its Evidence-to-Test/Verdict binding model; dependency does not imply v4.3 approval.
- Proposed GCI-01–GCI-20 must be reconciled against the CIR proposal and any existing registry before adoption.
- EPI, CCI, TI, ETB, VPI, PAI, EP/CC/VP/PA/IR and GCI identifiers are local proposal namespaces in this artifact. They are not asserted to be globally unique.
- Any collision, semantic overlap, supersession, or conflicting normative rule must be recorded as unresolved until supported by authoritative lineage and approval evidence.
- Expected outcomes are not observed results; design completeness is not test execution; reconstruction is not substantive validity.

## 14. Disposition

**Current artifact disposition:** reconstructed design proposal only.  
**Test execution:** NOT PERFORMED.  
**Independent reconstruction:** NOT PERFORMED.  
**Normative approval / freeze:** NOT VERIFIED.  
**HPR-02 qualification:** remains FAIL / BLOCKED pending authoritative evidence and required verification.  
**Implementation authority:** NOT GRANTED.

No production action, runtime modification, data-provider connection, adapter creation, or qualification-state change is authorized by this document.

## 15. Source-to-artifact reconstruction note

This file is a fresh GitHub reconstruction based on the available v4.4 source material describing: the seven-stage trust model; provenance levels P0–P2; EPI/CCI/TI/ETB/VPI/PAI invariants; the 28-case adversarial test matrix; 20 GCI proposals; 12 acceptance criteria; and risks R-441–R-448. The source material itself describes these as proposals. This GitHub commit records the reconstruction now; it does not prove a historical v4.4 GitHub artifact existed.
