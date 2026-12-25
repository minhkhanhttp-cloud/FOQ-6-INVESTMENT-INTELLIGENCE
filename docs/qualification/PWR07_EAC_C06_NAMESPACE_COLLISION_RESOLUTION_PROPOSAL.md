# PWR-07 — EAC-C06 Versioned Identifier Namespace Resolution Proposal

**Status:** RESOLUTION PROPOSED / OPEN  
**Classification:** Identifier namespace collision risk / reference qualification defect  
**Effect:** DESIGN ONLY — no normative approval or implementation authorization  
**Date:** 2026-12-25

## 1. Purpose

Resolve the unqualified `VI-01…VI-06` references in the EAC validation crosswalk. HPR-02 v4.2 and v4.8 reuse the same short identifier family for different subject domains. A bare identifier is therefore ambiguous without version and family qualification.

This proposal does not rename or modify source identifiers, invariants, tests, or historical records. It proposes a deterministic reference convention for the crosswalk and downstream records.

## 2. Direct source basis

### 2.1 HPR-02 v4.2 — Validator Independence

Source: PR #116, head `517575d155b1bad730f1c6df329b4991e5d93834`, file `docs/qualification/hpr02-v4.2-adversarial-ledger-consistency-independent-verification.md`, §5.1–5.3.

v4.2 §5.2 names the six Validator Independence invariants:
- VI-01 — No Shared Silent Assumption.
- VI-02 — Independent Input Reconciliation.
- VI-03 — Independent Schema Interpretation.
- VI-04 — Differential Verification.
- VI-05 — No Mutual Self-Approval.
- VI-06 — Reviewer Independence.

The same source distinguishes these from validator-independence levels L0–L3 and adversarial test cases VI-T01 onward.

### 2.2 HPR-02 v4.8 — Migration Invariants

Source: PR #123, head `dfa1d4eb2db1f41fec079f599c1cef806314f2e9`, file `docs/qualification/hpr02-v4.8-recovery-assurance-fault-injection-independent-qualification.md`, §6.1–6.3.

v4.8 §6.2 names ten Migration Invariants:
- VI-01 — Migration does not lose object identity.
- VI-02 — Migration does not overwrite the original version.
- VI-03 — Migration records source and target schema versions.
- VI-04 — Unclear mapping is UNKNOWN.
- VI-05 — Migration does not automatically change a normative verdict.
- VI-06 — Migration does not restore authority.
- VI-07 — Migration does not activate Closure.
- VI-08 — Migrated artifact can be traced to its source artifact.
- VI-09 — Migration failure is not hidden by a default output.
- VI-10 — Material migration receives independent review.

The same v4.8 source separately defines recovery-independence dimensions ID-01…ID-08 and levels I0…I3 in §5.1–5.2. Those identifiers must not be conflated with either VI family.

## 3. Finding

EAC-C06 is an **identifier namespace collision risk**, not evidence that either source's local identifier assignment is invalid.

The collision exists at the cross-version reference layer:
- `v4.2 VI-01` means No Shared Silent Assumption (Validator Independence).
- `v4.8 VI-01` means Migration does not lose object identity.
- Both are valid within their respective source/version and family contexts.
- A bare `VI-01` cannot uniquely identify which predicate is intended.

A version number alone is a minimum disambiguator. The family/type is also required where the same short prefix is reused by other source sections or registries.

## 4. Proposed canonical reference key

Use a typed, version-qualified reference with these required components:

`(source_baseline, source_version, registry_or_section_family, identifier)`

Illustrative display forms:
- `HPR-02@v4.2::ValidatorIndependence::VI-01`
- `HPR-02@v4.8::MigrationInvariant::VI-01`
- `HPR-02@v4.8::RecoveryIndependenceDimension::ID-01`
- `HPR-02@v4.8::ClosureSurvivalScenario::CSA-01`

These are crosswalk aliases/reference keys only. They do not alter source IDs or assert a new normative namespace schema.

Every crosswalk row and Evidence Decision reference should carry:
1. source document and exact source version;
2. PR/commit or immutable source reference;
3. section/table/registry family;
4. exact identifier;
5. subject/predicate summary;
6. applicability scope and time where relevant.

Do not resolve an ambiguous bare identifier by choosing the newest version, matching wording, or assuming the identifier family is globally unique.

## 5. Crosswalk corrections

For M05-E06 (migration manifest and migration verification), use the v4.8 Migration Invariant family only where the predicate is actually relevant, and cite the exact version/family-qualified identifier. Do not use v4.2 Validator Independence VI identifiers as migration controls.

Where M05-E08 or M03-E08/M04-E07 requires independent reconstruction, cite v4.2 Validator Independence VI-01–VI-06 and/or v4.8 Recovery Independence dimensions/levels by their own family names. Do not cite v4.8 Migration Invariants merely because their short prefix is VI.

The crosswalk must retain separate references when both source families legitimately contribute different controls to one Evidence ID.

## 6. Proposed validation controls

- C06-T01 — Reject or flag any bare `VI-xx` reference without source version and family.
- C06-T02 — Resolve each reference to exactly one source artifact, section and predicate.
- C06-T03 — Verify the identifier exists in the declared family and source version.
- C06-T04 — Preserve separate records when two families use the same short identifier.
- C06-T05 — Prevent migration/relabeling from silently changing the referenced predicate.
- C06-T06 — Preserve old reference keys and provenance when a crosswalk is corrected.
- C06-T07 — Independent reviewer confirms that each mapping's predicate matches the Evidence purpose.

These controls are proposed for review; no automated validation or independent execution is claimed.

## 7. Required decisions

1. Approve the canonical version-and-family-qualified reference convention.
2. Confirm registry-family names and source ownership for the relevant HPR-02 baselines.
3. Decide whether the convention must be applied to all reused identifier prefixes, not only VI.
4. Approve any historical crosswalk correction through a traceable change record.
5. Require independent review before any corrected mapping is treated as normative.

## 8. Status and non-effects

- EAC-C06: **RESOLUTION PROPOSED / OPEN**.
- A bare VI identifier remains ambiguous and must not be used as a final mapping.
- v4.2 and v4.8 source artifacts remain unchanged.
- Recovered EAC v0.1 transcription remains unchanged.
- No invariant is renamed, merged, amended or superseded.
- No Evidence ID is accepted; NCR-M01–M08 remain OPEN.
- HPR-02 remains FAIL / BLOCKED; implementation authorization NOT GRANTED.
