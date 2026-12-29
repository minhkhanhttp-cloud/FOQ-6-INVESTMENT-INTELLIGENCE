# JQ-01 Owner Decision Record — Option C v0.1

**Decision ID:** JQ-01  
**Parent:** ODR-03 / O3D-03 Option B  
**Status:** ACCEPTED — OPTION C, WITH OPERATIONAL-USABILITY CONDITIONS  
**Decision date:** 2026-12-29 (Asia/Ho_Chi_Minh)  
**Record type:** Owner decision transcription; documentation only.

## 1. Owner selection

The project owner selected **Option C — Hybrid governed catalogue + platform discovery profiles + plan-bound coverage attestations** and explicitly required that the design be optimized for practical use throughout operation.

## 2. Accepted architecture

1. A governed baseline catalogue defines stable, shared protected-operation semantics.
2. Versioned platform discovery profiles map those semantics to platform-specific execution paths, including alternate and delegated paths and known blind spots.
3. Each frozen qualification plan references exact catalogue/profile versions and declares tier/capability-specific applicability.
4. Action Observation (AO) and Independent Operation Journal (IOJ) provide separate coverage attestations bound to the same declared boundary and interval.
5. Independent review and adversarial qualification challenge omissions, platform mapping gaps, and source-coverage claims.
6. Unknown or newly discovered operation paths are not silently mapped or ignored; they enter controlled review and change-impact handling.

## 3. Operational-usability conditions

The accepted design must be operationally rigorous without imposing unnecessary manual work:

- **Simple guided workflow:** expose a small number of clear user-facing steps; keep internal governance complexity behind the workflow.
- **Versioned reuse:** reuse approved catalogue entries, platform profiles, plan templates, and qualified evidence when exact scope and compatibility conditions remain valid.
- **Single-source declarations:** avoid asking users to repeat the same platform/applicability facts across multiple artifacts.
- **Automatic deterministic validation:** automate reference integrity, version compatibility, boundary consistency, missing evidence, and change-impact checks where feasible.
- **Actionable diagnostics:** explain the missing evidence, its consequence, and the smallest safe next step in plain language.
- **Lightweight routine operation:** do not repeat full discovery/review for every routine run when compatible, previously qualified evidence remains valid.
- **Progressive disclosure:** show exceptions and required decisions first; keep detailed provenance and audit evidence inspectable.
- **No paper assurance:** generated records, checklists, synthetic tests, or silent collectors are not substitutes for evidence of real coverage.
- **Fail-closed safety:** stale, missing, ambiguous, unsupported, or mismatched evidence remains BLOCKED; convenience cannot create PASS.
- **Explicit platform boundaries:** optimize the initial workflow for qualified platforms without implying support or portability beyond evidence.

## 4. What this decision does not establish

This acceptance does not prove that any operation catalogue, platform profile, discovery method, coverage attestation, or collector is complete or qualified.

The following remain to be specified before normative adoption:
1. operation vocabulary and catalogue ownership/change authority;
2. platform discovery methodology and evidence;
3. profile structure and version compatibility;
4. coverage attestation semantics and source-specific health/continuity evidence;
5. invalidation and impact rules when application, platform, profile, or collector changes;
6. independent review and adversarial qualification criteria;
7. user workflow and diagnostics, subject to all evidence constraints.

JQ-01 acceptance does not close JQ-02 Negative Evidence and Coverage Completeness, JQ-03 AO/IOJ Reconciliation, or JQ-04 Closure and Late Evidence.

ODR-03 remains PARTIALLY ACCEPTED. O3D-03 Option B remains the accepted architecture direction, not a complete normative contract.

## 5. Governance and authorization boundary

This is a documentation-level Owner decision record. It does not authorize:
- amendments to PR #64;
- schema, validator, runtime, instrumentation, collector, adapter, installer, or test implementation;
- filesystem, fixture, cleanup, migration, or preservation operations;
- T1/T2/T3/T4 execution or qualification;
- changes to Runs #2–#5;
- merge of this or any stacked PR;
- HPR-02 PASS, Phase A approval, Phase B authorization, or release.

HPR-02 remains FAIL / BLOCKED; Phase A remains NOT APPROVED; Phase B remains NOT AUTHORIZED.

## 6. Provenance

This record transcribes the project owner's explicit selection and condition in the FOQ-6 project conversation. It records the approval as communicated and is not independent evidence of an external governance identity-verification process.
