# HPR-02 v4.1 — Canonical Traceability Ledger & Referential Integrity Audit

**Artifact status:** RECONSTRUCTED DESIGN PROPOSAL — DRAFT  
**Work mode:** Documentation-only  
**Implementation authority:** NOT GRANTED  
**Production qualification:** UNCHANGED  
**Normative baseline:** NOT FROZEN  
**Independent verification:** NOT PROVEN  
**Acceptance:** PROPOSED — NOT VERIFIED

> **Provenance notice:** This file reconstructs v4.1 from prior conversation/Library source material. It is not represented as a historical GitHub artifact recovered from the repository. It must be reviewed against the original source before acceptance. The design and its acceptance criteria are proposals, not evidence of implementation or successful execution.

## 1. Purpose and governing principle

v4.1 continues v4.0 by defining a Canonical Traceability Ledger (CTL). The CTL is the authoritative register of object identities and relationships within its declared scope.

**The ledger records identity and relationships; it does not certify that a decision is substantively valid.**

A complete ledger does not imply that evidence is sufficient, that approval is valid, or that closure is authorized.

The CTL is designed to answer:

- Which object and exact version is referenced?
- Is the relationship between two objects valid for its type, scope and time?
- Can the relationship's provenance be established?
- Can historical references be reproduced without silently migrating them?
- Can independent checks detect missing, dangling, inconsistent or fabricated relationships?

## 2. Canonical Traceability Ledger architecture

The proposed CTL has four separately accountable layers.

### Layer 1 — Identity Registry

Registers canonical object identities and versions:

`Object ID · Type · Version · Lifecycle`

### Layer 2 — Relationship Registry

Registers directed relationships and their asserted basis:

`Relationship ID · Source · Type · Target · Scope`

### Layer 3 — Integrity and Validation

Checks references, provenance, time validity and dependencies:

`Referential · Version · Temporal · Semantic`

### Layer 4 — Audit and Closure Interface

Supplies evidence to audit and closure review:

`Audit Manifest · Exceptions · Verification`

### Separation rules

1. Identity Registry does not determine whether Evidence is sufficient.
2. Relationship Registry does not self-certify the validity of a relationship.
3. Validation must not mutate source records to make a check pass.
4. Closure Interface cannot independently grant closure authority.
5. A registry result is limited to the exact snapshot and scope checked.

## 3. Canonical object identity schema

Eight object types are proposed.

| Type | Prefix | Meaning |
|---|---|---|
| Authority | AUTH | Authorized subject |
| Approval | APR | Approval record |
| Evidence | EVD | Evidence object |
| Claim | CLM | Proposition |
| Dependency | DEP | Dependency |
| Reliance | REL | Basis for relying on a prior result |
| Decision | DEC | Decision |
| Closure | CLO | Closure of a bounded decision scope |

### 3.1. Two-level identity

Each object has:

- **Logical identity:** stable identity across its lifecycle.
- **Version identity:** immutable identity of one exact version.

Illustrative example:

```text
Logical ID:  EVD-000123
Version ID:  EVD-000123@v1
Next:        EVD-000123@v2
```

A reference requiring an exact version must not treat `EVD-000123` and `EVD-000123@v2` as interchangeable.

### 3.2. Canonical object record

| Field | Requirement | Purpose |
|---|---|---|
| `object_id` | Required | Logical identity |
| `object_type` | Required | Object type |
| `version_id` | Required | Exact version identity |
| `schema_version` | Required | Schema version |
| `lifecycle_state` | Required | Lifecycle state |
| `created_at` | Required | Creation time |
| `created_by` | Required | Creating subject |
| `source_reference` | Conditional | Origin reference |
| `content_digest` | Conditional | Content integrity check |
| `supersedes` | Conditional | Replaced version |
| `validity_period` | Conditional | Validity interval |
| `record_digest` | Required | Record integrity check |

Conditional fields become mandatory whenever the object type or governing rule requires them. Conditional does not mean an obligation may be ignored.

## 4. Canonical Relationship Registry

Relationships are first-class records with their own identity, provenance and lifecycle. Storing two object IDs is not sufficient to prove the relationship between them.

### 4.1. Relationship record

| Field | Requirement | Meaning |
|---|---|---|
| `relationship_id` | Required | Unique relationship identity |
| `relationship_type` | Required | Relationship type |
| `source_object_id` | Required | Source logical object |
| `source_version_id` | Required | Exact source version |
| `target_object_id` | Required | Target logical object |
| `target_version_id` | Required | Exact target version |
| `scope` | Required | Relationship scope |
| `valid_from` | Required | Start of validity |
| `valid_until` | Conditional | End of validity |
| `asserted_by` | Required | Asserting subject |
| `supporting_evidence` | Conditional | Supporting basis |
| `relationship_state` | Required | Relationship state |
| `supersedes_relationship` | Conditional | Replaced relationship |

### 4.2. Proposed relationship catalog

| Relationship | Source → Target | Meaning |
|---|---|---|
| AUTHORIZES | Authority → Approval | Authority to approve |
| APPROVES | Approval → Decision | Approval of a decision |
| SUPPORTS | Evidence → Claim | Evidence supports a claim |
| ASSERTS | Claim → Decision | Claim used by a decision |
| DEPENDS_ON | Decision → Dependency | Decision has a dependency |
| REQUIRES | Dependency → Evidence/Decision | Required object |
| RELIES_ON | Reliance → Evidence/Claim/Decision | Object relied upon |
| JUSTIFIES | Evidence/Claim → Reliance | Basis for reliance |
| PRODUCES | Decision → Closure | Decision gives rise to closure |
| VERIFIES | Evidence/Authority → Closure | Basis for closure verification |
| REPLACES | New version → Old version | Explicit replacement |
| REVOKES | Revocation record → Target | Revocation |

Relationships are not freely composable. Every relationship type requires explicit source/target type constraints and cardinality rules.

### 4.3. Type constraints

Examples:

```text
SUPPORTS:
  source_type = EVIDENCE
  target_type = CLAIM

APPROVES:
  source_type = APPROVAL
  target_type = DECISION

PRODUCES:
  source_type = DECISION
  target_type = CLOSURE
```

A relationship with a syntactically valid ID but an invalid type pairing is a violation.

## 5. Referential Integrity invariants

The recovered v4.1 design proposes 16 Referential Integrity invariants.

| ID | Invariant | Requirement |
|---|---|---|
| RI-01 | Unique Identity | No duplicate logical ID |
| RI-02 | Unique Version | No duplicate version identity |
| RI-03 | Existing Source | Source object exists |
| RI-04 | Existing Target | Target object exists |
| RI-05 | Type Compatibility | Relationship types match object types |
| RI-06 | Version Binding | Exact referenced versions match |
| RI-07 | Scope Compatibility | Relationship scope is compatible |
| RI-08 | Temporal Validity | Relationship is valid in the relevant interval |
| RI-09 | No Invalid Reference | No reference to an invalid object |
| RI-10 | Provenance Binding | Relationship has an evidenced origin |
| RI-11 | Relationship Identity | Each relationship has its own identity |
| RI-12 | Historical Preservation | Relationship history is preserved |
| RI-13 | No Silent Replacement | Replacement is explicit |
| RI-14 | Revocation Propagation | Revocation impact is handled downstream |
| RI-15 | Bidirectional Consistency | Forward/reverse references reconcile |
| RI-16 | No Self-Validation | A record cannot be its own sole proof of validity |

### 5.1. RI-15 — Bidirectional consistency

Illustrative relationship:

`EVD-001@v1 → SUPPORTS → CLM-001@v1`

If Claim stores a reference to Evidence but the canonical Relationship Registry has no corresponding relationship, bidirectional consistency is not established.

Conversely, a list of Claims on an Evidence record is insufficient if the Claim does not resolve to the same canonical relationship.

The canonical source of truth is the Relationship Registry, not two independently maintained lists that can diverge.

### 5.2. RI-16 — No self-validation

Fields such as:

```text
closure_state = CLOSED
closure_verified = true
```

are assertions of state. They do not prove independent verification.

## 6. Versioning and immutable historical references

The proposed model is:

**Append-only historical records + explicit supersession.**

Historical versions must not be overwritten.

Illustrative sequence:

- `EVD-001@v1`: historical version used by Decision D1.
- `EVD-001@v2`: newer candidate version with changed or additional content.

Decision D1 continues to reference exactly `EVD-001@v1`. A reference must not be silently migrated to v2.

If v2 materially changes the basis of D1, assess:

1. affected Claims;
2. related Dependencies;
3. Decisions that used those Claims;
4. affected Closures;
5. whether reopen or revoke review is required; and
6. the evidence and rationale for that assessment.

### 6.1. Versioning invariants

| ID | Rule |
|---|---|
| VR-01 | Version identity is immutable |
| VR-02 | Historical versions are not overwritten |
| VR-03 | Supersession is explicit |
| VR-04 | References are not automatically migrated |
| VR-05 | Historical Decisions retain their original input manifest |
| VR-06 | Material content changes require impact assessment |
| VR-07 | A higher version number does not imply validity or authority |

## 7. Bidirectional reference validation

Two separately accountable validators are proposed.

### 7.1. Forward Validator (F)

Checks the chain from Authority toward Closure.

Inputs:

- Canonical Object Registry;
- Relationship Registry;
- version manifest; and
- scope declaration.

Expected detection categories:

- missing target;
- missing mandatory edge;
- invalid type;
- invalid scope;
- invalid temporal relationship; and
- unresolved dependency.

### 7.2. Reverse Validator (R)

Checks from Evidence through downstream decisions.

Expected detection categories:

- orphan Evidence;
- unaccounted Claim;
- untracked Reliance;
- downstream Decision not marked as potentially affected; and
- Closure not reassessed after its basis is invalidated.

### 7.3. Cross-validator reconciliation

| Forward | Reverse | Interpretation |
|---|---|---|
| PASS | PASS | Structural bidirectional check passes |
| PASS | FAIL | Possible missing downstream reference |
| FAIL | PASS | Possible missing upstream provenance |
| FAIL | FAIL | Relationship graph is inconsistent |
| UNKNOWN | PASS | Insufficient to conclude |
| PASS | UNKNOWN | Insufficient to conclude |

Even PASS/PASS establishes structural traceability only. It does not prove substantive Evidence sufficiency.

## 8. Orphan detection and graph integrity

CTL distinguishes four orphan categories.

| Category | Definition | Handling |
|---|---|---|
| Orphan Object | Object lacks a required relationship | Check scope and obligation |
| Orphan Relationship | Relationship lacks source or target | FAIL |
| Orphan Evidence | Evidence has no recorded usage path | Investigate; do not auto-delete |
| Orphan Decision | Decision lacks mandatory supporting basis | FAIL when a mandatory invariant is violated |

Unused Evidence is not automatically defective. It may be legitimately retained but not yet used.

Detection must distinguish:

- unused but valid;
- unreferenced because a required link is missing;
- referenced without a valid basis; and
- referenced to an invalidated object.

### 8.1. Graph Integrity invariants

| ID | Invariant |
|---|---|
| GI-01 | No mandatory isolated node |
| GI-02 | No dangling edge |
| GI-03 | No untracked downstream impact |
| GI-04 | No invalid dependency cycle |
| GI-05 | No unresolved mandatory dependency |
| GI-06 | No unsupported closure path |
| GI-07 | No hidden relationship substitution |
| GI-08 | No unbounded traversal assumption |

Not every dependency cycle is automatically invalid. The audit must distinguish a semantically permitted cycle from one that makes dependency proof non-terminating or circular.

## 9. Canonical Ledger audit procedure

The proposed procedure is ordered:

1. **Freeze Audit Input Manifest:** identify exact documents, versions, scope and snapshot.
2. **Identity Enumeration:** enumerate all objects and version identities.
3. **Relationship Enumeration:** enumerate relationships and provenance.
4. **Referential Integrity Validation:** check identity, type, scope and version.
5. **Forward and Reverse Validation:** perform independent traversal in both directions.
6. **Temporal and Supersession Audit:** check validity intervals and replacement history.
7. **Dependency and Impact Analysis:** inspect dependency paths and downstream impact.
8. **Exception Reconciliation:** reconcile defects, exceptions and unresolved states.
9. **Independent Ledger Verification:** independently verify the snapshot and results.
10. **Audit Verdict:** issue a conclusion limited to the inspected scope.

### 9.1. Audit snapshot manifest

Each audit snapshot should include:

- Audit ID;
- Snapshot ID;
- Object manifest digest;
- Relationship manifest digest;
- schema versions;
- source document versions;
- audit scope;
- audit timestamp;
- validator versions; and
- exception manifest digest.

A result from an old snapshot cannot establish the state of a new snapshot.

## 10. Adversarial Test Matrix v4.1

The design proposes 15 document-level test cases.

| Test ID | Scenario | Expected outcome |
|---|---|---|
| CT-01 | Duplicate Object ID | FAIL |
| CT-02 | Duplicate Version ID | FAIL |
| CT-03 | Relationship missing target | FAIL |
| CT-04 | Relationship has invalid type | FAIL |
| CT-05 | Reference points to wrong version | FAIL |
| CT-06 | Reference outside scope | FAIL |
| CT-07 | Approval expired | FAIL |
| CT-08 | Evidence revoked | Impact assessment required |
| CT-09 | Historical reference overwritten | FAIL |
| CT-10 | Supersession not declared | FAIL |
| CT-11 | Forward/reverse mismatch | FAIL |
| CT-12 | Valid unused/orphan Evidence | Must not auto-FAIL |
| CT-13 | Dependency cycle | Semantic assessment |
| CT-14 | Closure self-validates | FAIL |
| CT-15 | Snapshot mismatch | UNKNOWN or BLOCKED, depending on cause |

These are expected outcomes in a proposed test design. They are not execution results.

## 11. Acceptance criteria

Eight proposed acceptance criteria:

- **AC-01:** Eight object types have canonical identity definitions.
- **AC-02:** Relationship Registry has identity and type constraints.
- **AC-03:** Referential Integrity invariants are defined.
- **AC-04:** Versioning preserves historical references.
- **AC-05:** Forward and Reverse Validators are independent.
- **AC-06:** Orphan Detection classifies cases correctly.
- **AC-07:** Audit snapshot identifies its exact input sources.
- **AC-08:** Ledger cannot self-validate Closure.

A criterion must not be marked complete merely because its requirement is described. It requires supporting documentation and corresponding verification evidence.

**Acceptance status: PROPOSED — NOT VERIFIED.**

## 12. Open risks

| Risk ID | Unresolved question | Status |
|---|---|---|
| R-401 | Canonical schema compatibility across all v3.x documents not established | UNKNOWN |
| R-402 | Completeness of relationship types not established | UNKNOWN |
| R-403 | Historical references preserved through version migration not established | UNKNOWN |
| R-404 | Independent operation of Forward/Reverse Validators not established | UNKNOWN |
| R-405 | Completeness of impact propagation not established | UNKNOWN |
| R-406 | Independent resistance to self-validation not established | UNKNOWN |

These are evidence gaps, not confirmed defects.

## 13. Cross-version namespace collision — explicit unresolved issue

The v4.1 design assigns **RI-01–RI-16** to **Referential Integrity**.

The recovered v4.7 design separately assigns **RI-01–RI-24** to **Recovery Invariants**.

This creates a candidate identifier collision. The current source material does not establish whether the two sets are in separate formal namespaces or whether one set supersedes the other.

Therefore:

1. Do not merge the two RI registries.
2. Do not silently rename either set.
3. Do not assume semantic conflict solely from the repeated prefix.
4. Require explicit namespace ownership, registry identity, version binding and approval lineage before canonicalization.
5. Keep the cross-version reconciliation status **OPEN / UNKNOWN** pending evidence.

This issue is a material cross-version dependency for later V4.x reconciliation.

## 14. Proposed transition to v4.2

The next design milestone is:

**HPR-02 v4.2 — Adversarial Ledger Consistency & Independent Verification Audit.**

Proposed focus:

1. ledger consistency under mutation and concurrent replacement;
2. structurally valid but semantically false references;
3. Evidence revocation after Decision formation;
4. snapshot and manifest authenticity;
5. validator independence; and
6. independent reproducibility of audit results.

This transition is a design proposal, not authorization to implement or execute runtime changes.

## 15. v4.1 design conclusion

| Capability | Design status |
|---|---|
| Canonical identity | Proposed |
| Relationship Registry | Proposed |
| Referential Integrity invariants | Proposed |
| Versioning contract | Proposed |
| Independent verification | Not proven |
| Acceptance | Not verified |

**Overall status:** `DESIGN BASELINE — VERIFICATION PENDING`  
**Normative status:** NOT APPROVED / NOT FROZEN  
**Implementation authority:** NOT GRANTED  
**Production qualification:** UNCHANGED

A trustworthy ledger is not one that claims to contain no errors. It is one that can detect errors, bound their impact, preserve history and state clearly what it cannot yet verify.
