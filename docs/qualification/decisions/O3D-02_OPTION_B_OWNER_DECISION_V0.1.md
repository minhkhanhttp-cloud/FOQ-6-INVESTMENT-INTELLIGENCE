# O3D-02 Owner Decision Record v0.1

**Decision:** ACCEPTED — Option B (Separate Supplemental Normative Contract architecture)  
**Decision date:** 2026-12-27 (Asia/Ho_Chi_Minh)  
**Decision source:** Explicit project-owner selection in the FOQ-6 project conversation  
**Decision package:** PR #143 — O3D-02 Normative Authority and Precedence Decision Package v0.1  
**Follow-through:** Draft supplement and source conflict/compatibility crosswalk on the branch \`docs/odr03-o3d02-option-b-supplement-draft-v0.1\`.

## 1. Owner decision

The project owner selected Option B: create a separately identified, versioned and owner-reviewed supplemental normative contract for cleanup lifecycle evidence semantics, with an explicit scope, precedence rule, compatibility statement and cross-references to the PR #64 HPR-02 contract set.

This decision authorizes preparation of the controlled draft supplement and its source conflict/compatibility crosswalk for review.

## 2. What is accepted

The accepted decision is the **document-authority architecture**:
- PR #64 retains its declared HPR-02 focused race/probe, evidence and release-gate scope.
- A separate cleanup lifecycle supplement is the intended normative home for lifecycle evidence semantics that the owner later approves.
- PR #69 remains proposal/rationale and source traceability, not itself the normative instrument.
- CLAV-01..25 remain test vectors; they become required acceptance tests only through an explicitly approved test matrix.
- PR #67 remains an implementation layer subordinate to approved normative sources.
- The supplement must use scope-specific precedence, explicit version compatibility, conflict registration, prospective applicability and historical-evidence protection.

## 3. What is not accepted by this decision

This decision does **not**:
- approve every CLI-INV-01..10 invariant;
- approve every CLAV-01..25 expected result as a mandatory acceptance test;
- approve the draft CLS-01..12 clause wording;
- close ODR-01..09 or O3D-03..07;
- close umbrella ODR-03 or ODR-06;
- amend PR #64 or make PR #69 normative by itself;
- authorize PR #67 schema, validator, tests, runtime, workflow or adapter changes;
- authorize filesystem, fixture, cleanup, process, installer, updater, rollback, T1/T2/T3/T4 or production operations;
- authorize PR merges, Phase A/B transitions, HPR-02 PASS or release.

## 4. Required review and adoption gates

Before the supplement becomes normative:
1. Review and approve the exact clause text, including explicit rejected/narrowed clauses.
2. Resolve or explicitly defer dependent ODR decisions with safe BLOCKED behavior.
3. Approve the exact PR #64 source compatibility and precedence rules.
4. Approve versioning, historical evidence and run-version declaration requirements.
5. Approve the final clause-to-schema-to-validator-to-test traceability matrix.
6. Record the final approval, approver, date and exact source commit.
7. Obtain separate implementation-scope authorization before any implementation work.

## 5. Related accepted decision

O3D-01 Option C (tiered + capability-based applicability) remains accepted and is a constraint on the supplement draft. It is not reopened by this decision.

## 6. Provenance qualification

This record transcribes the project owner's explicit selection in the project conversation on the date above. It records the approval as communicated and is not independent evidence of an external governance identity-verification process.
