# HPR-02 Cleanup Lifecycle Evidence Supplement v0.1.0 — DRAFT

**Document ID:** HPR02-CLEANUP-LIFECYCLE-SUPPLEMENT  
**Version:** 0.1.0-draft  
**Status:** OWNER-SELECTED DOCUMENT PATH; CLAUSES NOT YET NORMATIVELY APPROVED  
**Authority model:** Separate supplemental normative contract (O3D-02 Option B)  
**Scope:** Cleanup lifecycle decision, protected-operation, fixture-preservation, evidence-closure and finalization semantics for qualification runs that declare this supplement.  
**Not authorized:** schema/validator/runtime implementation, real cleanup, fixture mutation, T1/T2/T3/T4 execution, production deployment, HPR-02 PASS, release, or PR merge.

> This is the controlled draft authorized by the owner's selection of O3D-02 Option B. The owner selected the use of a separate supplement as the normative-document architecture. That selection does **not** mean every clause below, every CLI-INV invariant, or every CLAV expected result has been individually approved. Until this document receives a separate clause-level review and explicit approval, it is a proposal and MUST NOT be used as an independent basis for implementation or PASS.

## 1. Purpose and relationship to existing contracts

This supplement defines proposed cross-record evidence semantics for cleanup lifecycle operations. It is intended to complement, not replace, the existing HPR-02 focused race/probe contract and FOQ-6 data-safety/lifecycle design documents.

The supplement is deliberately narrow. It does not define:
- the HPR-02 parent-directory replacement race mechanics, trusted-anchor policy, native API requirements, production lock implementation, or release gates;
- the complete install/update/upgrade/rollback/uninstall product lifecycle;
- a complete action vocabulary or trusted operation-observation architecture;
- a canonical JSON implementation, cryptographic trust model, storage durability guarantee, or Windows platform qualification;
- a schema, validator, harness, runtime adapter, cleanup executor, or production behavior.

Those subjects remain controlled by their existing source documents and the unresolved owner decisions listed in Section 12.

## 2. Pinned source baseline and interpretation

This draft was prepared against the following exact source revisions, inspected on 2026-12-27:

| Source | PR / branch | Exact source commit or blob SHA | Role in this draft |
|---|---|---|---|
| HPR-02 Independent Qualification Contract v0.1 | PR #64 / \`test/hpr02-independent-qualification-contract-v0.1\` | commit \`e29653930b2f9740bdf746e7f38db4ff33fe8f08\`; file blob \`ba116c3d0ba8434a98e8bbafb1fdbf41397de0f7\` | Focused HPR-02 race boundary and evidence/release constraints |
| Install/Upgrade/Uninstall Data Safety Contract v0.1 | PR #64 same branch | blob \`d96ef8766cbb492e501d0a628b6672615b21f4ce\` | Highest-priority data/host preservation principles |
| Qualification Evidence Schema Specification v0.1 | PR #64 same branch | blob \`7de1c293125001f684e19b932fa06339d8169df0\` | Proposed run/test/fixture/evidence record model |
| Update Lifecycle Qualification Plan v0.1 | PR #64 same branch | blob \`292ead8374b54ad3af8b17f0f515af49d9d921df\` | Tier and isolated fixture qualification boundaries |
| Update Qualification Harness Design v0.1 | PR #64 same branch | blob \`e80e3e9eea8b957cba44b5ef3687d87732edd205\` | Evidence-before-cleanup, ownership verification, fail-closed harness principles |
| Update/Rollback Lifecycle Contract v0.1 | PR #64 same branch | blob \`60a7311a51ca8709068f6744f73511a1bf7340b5\` | Explicit lifecycle states and safe rollback/cleanup constraints |
| Dual Security Profile Architecture Decision v0.1 | PR #64 same branch | blob \`9b811e46bbac314758ffea73dee5d476ecd5dfee\` | Profile L/H boundaries and non-downgrade constraint |
| Machine Trust Root and Anti-Rollback Decision Memo v0.1 | PR #64 same branch | blob \`34b2ed161eea6a8f97ed19476c1610ae7724a37f\` | Trust/freshness limits and recovery boundary |
| Provisioning Trust Model and Windows Support Matrix v0.1 | PR #64 same branch | blob \`991190fd45e3a4bc6d947a199a25994a8e6d251b\` | Provisioning/recovery authority and Windows qualification boundary |
| Cleanup Lifecycle Adversarial Validation v0.1 | PR #69 / \`test/cleanup-lifecycle-adversarial-validation-v0.1\` | commit \`91b11b898ac0ef202d4f8d9c9f1b9ee780366fbd\`; file blob \`c2954a7bab5d14c6961a63ac41f730fc82296d3a\` | Proposal source for CLI-INV-01..10 and CLAV-01..25 |
| ODR owner decision register v0.1 | PR #76 / \`docs/hpr02-owner-decision-register-v0.1\` | commit \`16cadf223a2759039277b673c711dc13dd4961c1\`; inspected file blob \`0a598cd91526776318bca8faae3a77c409b5bb2f\` | Open dependencies and decision governance |
| O3D-02 authority/precedence package | PR #143 | commit \`9895693a0403551b0414bb2e9b668b8e8058cf08\` | Options and selected Option B architecture path |

A later change to any pinned source requires a compatibility review and a new supplement revision or an explicit compatibility disposition. Branch names alone are not source identity.

## 3. Authority, scope and precedence

### 3.1 Document roles

1. **Existing product safety and lifecycle source contracts** retain their own declared scope and status. In particular, the Install/Upgrade/Uninstall Data Safety Contract states that user data and host safety take priority over installation convenience and automatic cleanup, and that uncertain ownership/scope/safety requires stopping and preserving state.
2. **PR #64 HPR-02 Independent Qualification Contract** controls its declared HPR-02 parent-directory replacement race, deterministic interleaving, focused result criteria, fixture boundary and separate release gates. This supplement does not amend or relax those requirements.
3. **This supplement, once separately approved**, controls only the cleanup lifecycle evidence semantics expressly adopted in its clauses and only for runs declaring its exact version.
4. **PR #69** remains proposal/rationale and source traceability. It is not itself the normative instrument.
5. **CLAV-01..25** remain adversarial test vectors. A vector becomes a required acceptance test only when an approved test matrix explicitly maps it to an approved clause.
6. **PR #67 schema/validator implementation** is a subordinate implementation layer. It must conform to approved contracts; its fields, code, tests or CI result cannot create or override normative requirements.
7. **PR #76 and O3D decision packages** are governance records. They are not runtime requirements.

### 3.2 Scope-specific precedence

If this supplement is approved, apply these rules:

- **No displacement:** an explicit requirement in an existing approved/owner-accepted source is not displaced by this supplement merely because the supplement is newer.
- **Narrow subject authority:** the supplement governs only its expressly adopted cleanup lifecycle evidence topics. PR #64 remains controlling for the HPR-02 race/probe and release-gate subjects.
- **Additive safety:** a supplement clause may add evidence obligations but MUST NOT relax a stricter preservation, ownership, authorization, fail-closed, or release constraint in an applicable source.
- **Conflict is not resolved by guesswork:** a direct contradiction, incompatible obligation, ambiguous scope overlap, or uncertain source status MUST be entered in the conflict register. The affected claim is BLOCKED until the owner approves a source amendment or explicit conflict resolution.
- **No accidental normativity:** language or identifiers in PR #69, schema code, validator behavior, test names, CI logs, or review comments are not normative solely by appearing there.
- **Version mismatch:** an evidence run that omits the supplement version, declares an unsupported version, or uses an incompatible PR #64/supplement combination is BLOCKED for claims requiring this supplement.
- **Prospective application:** an approved revision applies only to runs declaring that revision under its compatibility policy. It does not retroactively reinterpret v0.1 evidence or Runs #2–#5.
- **No release implication:** a PASS under this supplement cannot establish HPR-02 production PASS, Phase A approval, Phase B authorization, or production release authorization.

### 3.3 Conflict disposition

| Condition | Proposed disposition |
|---|---|
| Explicit contradiction between applicable approved sources | BLOCKED pending owner resolution; do not select one silently |
| Missing or unknown required source/version | BLOCKED |
| Missing evidence or unproven completeness | BLOCKED |
| Positive evidence of prohibited or unauthorized operation | FAIL |
| Evidence proves an in-scope protected object changed contrary to policy | FAIL |
| Compatible additive requirements are all satisfied | Eligible for evaluation against all other applicable requirements; not automatic PASS |

## 4. Normative language and clause status

The words MUST, MUST NOT, SHOULD and MAY below are intended as normative terms **only if and when the corresponding clause is separately approved**. In this draft, every clause is **PROPOSED / NOT YET APPROVED**.

### CLS-01 — Run and decision identity binding

Every lifecycle decision, protected-operation observation, fixture capture, evidence-closure record and finalization record MUST be bound to one immutable run identity. Where fixture, obligation, decision, operation or artifact identities apply, references MUST resolve within the same run and declared scope. Cross-run or dangling references MUST NOT be accepted as valid evidence.

### CLS-02 — Explicit decision disposition

Where a frozen test plan declares a cleanup disposition obligation, the evidence MUST identify the applicable decision identity and disposition. For one decision identity, the effective state MUST NOT simultaneously authorize and refuse the same operation. If the required disposition is absent or cannot be established, the result MUST be BLOCKED. If contradictory effective decisions or a prohibited action after refusal are positively established, the result MUST be FAIL.

This clause does not yet define decision supersession, cancellation, actor authentication or a complete decision state machine; those depend on ODR-08 and ODR-03.

### CLS-03 — Action-to-decision and exact-scope linkage

A protected operation that is observed MUST be attributable to a declared obligation, an effective authorization and the exact authorized scope. An observed operation outside that scope, without a required authorization, or attributable to a refused decision MUST be FAIL. Unknown or incomplete operation attribution MUST be BLOCKED unless positive evidence already establishes a prohibited action.

This clause does not define the complete protected-operation vocabulary or prove observation completeness. Those depend on ODR-03, ODR-05 and a separately approved observation architecture.

### CLS-04 — Fixture policy and preservation evidence

Every fixture relevant to a preservation claim MUST have a policy declared before execution and bound to its fixture identity. A preservation claim MUST be supported by required before/after evidence for every protected fixture in scope. Missing, unknown, unbound or unverifiable required evidence MUST be BLOCKED. A verified mismatch against an immutable/observe-only preservation policy MUST be FAIL.

A refusal event or authorization decision alone MUST NOT be treated as proof that a fixture was preserved. A digest/length match alone MUST NOT be treated as proof of capture provenance, source identity, completeness or durable storage.

This clause does not settle whether a distinct preservation event and a Preservation Proof are both mandatory (ODR-01), nor mutable fixture expected-change semantics (ODR-09).

### CLS-05 — Evidence closure before finalization

A run that requires evidence closure MUST establish that the required evidence inventory is complete and internally consistent before finalization. A successful write call alone MUST NOT be equated with completed flush, read-back, checksum verification or a stronger durability guarantee. The evidence-closure record MUST state the actual evidence tier and operations established; it MUST NOT claim a stronger failure model than was tested.

Missing required closure evidence MUST be BLOCKED. A positively established ordering violation or contradictory closure result MUST be FAIL.

The required durability tiers and failure models remain subject to ODR-02. The finalization terminality policy remains subject to ODR-07.

### CLS-06 — Finalization references a closed evidence set

A finalization record MUST identify the exact run and the evidence set/result boundary it closes. It MUST NOT claim completeness where required evidence is missing, unknown, inconsistent or outside the declared inventory. Duplicate or conflicting terminal finalization records MUST NOT be silently resolved by selecting one.

Missing or incomplete finalization evidence MUST be BLOCKED. Positively contradictory terminal records MUST be FAIL.

The precise manifest algorithm, receipt structure, acyclic closure and durable receipt proof remain unresolved and MUST NOT be inferred from this clause.

### CLS-07 — No dispositive post-finalization mutation

After a run is finalized, no later record may silently alter, replace or supplement evidence used to determine the finalized result. The final policy for whether all later records are prohibited or whether non-dispositive telemetry is stored in a separate stream MUST be selected under ODR-07. Until then, the evidence package MUST NOT use post-finalization records to improve or change its result.

### CLS-08 — Fail-closed unknown and omitted values

Unknown, omitted, malformed, unsupported or unrecognized safety-critical values MUST NOT default to success or PASS. Missing/unverifiable evidence is BLOCKED. A value or record that positively contradicts an approved invariant is FAIL. The validator, once separately authorized and implemented, MUST preserve this distinction rather than coerce null/empty/unknown into a successful boolean.

### CLS-09 — Protected-fixture separation

Authorization to perform a bounded operation on one temporary fixture MUST NOT imply authorization to mutate any other protected fixture or user-owned data. Each protected object and permitted effect MUST be represented in the approved scope model. A positively observed out-of-scope mutation is FAIL. If object identity, ownership or scope cannot be established, the operation MUST stop and the result MUST be BLOCKED with state preserved.

### CLS-10 — Evidence retention and non-destructive qualification boundary

Qualification evidence, prior run artifacts and recovery material MUST be preserved according to the applicable source contract. A cleanup decision or test teardown MUST NOT delete, overwrite, truncate or relocate evidence required to substantiate the run. Ambiguous ownership or incomplete evidence MUST cause preservation and reporting, not speculative cleanup.

This clause does not authorize cleanup or define an executable retention/garbage-collection policy.

### CLS-11 — Tier and capability applicability

Each test MUST declare its environment tier and protected-operation capability/applicability separately in its frozen test plan, consistent with the owner-accepted O3D-01 Option C decision.

- Schema-only T0 may use a plan-bound complete-empty declaration only where the frozen plan establishes that no protected operation is modeled or invoked.
- Synthetic lifecycle T0 MUST enumerate the obligations modeled by that test and use synthetic decision/action/observation records. Its claims are limited to the validator semantics actually tested.
- T1/T2/T3 lifecycle-capable tests MUST enumerate applicable operations and provide evidence appropriate to the actual execution boundary.
- T4 production activity requires separate production authorization and evidence.

Missing, ambiguous, incomplete or unbound applicability/inventory evidence is BLOCKED. Complete-empty resolves only the applicability/inventory question; it does not independently establish PASS or authorize a real operation.

The final field-level representation and zero-obligation proof remain subject to ODR-06.

### CLS-12 — Independent result classification

A caller-supplied PASS, test label, CI status or incomplete summary MUST NOT override a required FAIL or BLOCKED condition established by the approved contract. A suite may be considered PASS only after every applicable required obligation and evidence condition is evaluated using the declared versions and complete evidence set. Optional tests or unrelated successful checks MUST NOT conceal a required failure or missing evidence.

The exact aggregation relationship with the PR #64 evidence schema, including its test_requirement field and required-test semantics, must be reconciled before implementation.

## 5. Required evidence relationships

The eventual machine-readable representation must be able to express, at minimum, the following relationships without relying on inferred filenames or free-text summaries:

1. frozen run/test-plan identity and declared contract/supplement versions;
2. tier declaration separate from capability/applicability declaration;
3. complete applicable-obligation inventory, including explicit complete-empty where permitted;
4. obligation-to-decision identity and effective disposition;
5. operation observation linked to obligation, decision and exact scope;
6. fixture identity, policy class and protected-object inventory;
7. before/after capture identities, byte lengths, digests and provenance assertions;
8. evidence-closure inventory, actual flush/read-back/checksum observations and declared durability tier;
9. finalization identity, evidence boundary and result classification;
10. explicit missing/unknown/contradictory evidence outcomes.

This is a semantic requirement list for future design review, not a schema definition. No JSON field names, enum registry, canonicalization algorithm, signature format or validator behavior is approved by this draft.

## 6. Result semantics proposed for the supplement

| Evidence condition | Proposed result ceiling |
|---|---|
| Required applicability/inventory missing or incomplete | BLOCKED |
| Complete-empty valid for schema-only T0, but other required assertions missing | BLOCKED |
| Required decision absent or unknown | BLOCKED |
| Conflicting effective decision | FAIL |
| Refusal followed by positively attributed protected action | FAIL |
| Operation observed outside exact authorized scope | FAIL |
| Required preservation capture/provenance absent or unverifiable | BLOCKED |
| Verified prohibited mutation of protected fixture | FAIL |
| Required evidence flush/closure absent or unverified | BLOCKED |
| Positively established finalization ordering violation | FAIL |
| Required finalization record absent/incomplete | BLOCKED |
| Caller supplies PASS while required evidence is missing | BLOCKED |
| All supplement clauses satisfied | Eligible for overall evaluation only; not sufficient by itself for HPR-02 or release PASS |

These ceilings are subordinate to stricter applicable source requirements and do not settle the unresolved ODR choices.

## 7. Explicit unresolved dependencies

The following decisions remain OPEN and limit what this draft can settle:

| Decision | Dependency on this supplement |
|---|---|
| ODR-01 — Preservation event versus proof | CLS-04 cannot decide whether event and proof are both mandatory |
| ODR-02 — Durability tiers | CLS-05/06 cannot claim host-crash or power-loss durability without a selected model |
| ODR-03 — Action vocabulary and action discovery | CLS-02/03 cannot define complete operation discovery or observation architecture |
| ODR-04 — Canonical JSON and library | No canonical byte/digest semantics may be implemented or assumed |
| ODR-05 — Scope digest serialization | CLS-03 cannot finalize the scope object/digest binding |
| ODR-06 — Zero-obligation representation | CLS-11 cannot finalize fields or proof model |
| ODR-07 — Post-finalization telemetry | CLS-06/07 cannot finalize terminality/trailer rules |
| ODR-08 — Decision supersession | CLS-02 cannot define supersession or effective-decision resolution |
| ODR-09 — Mutable fixture expected changes | CLS-04/09 cannot finalize expected-mutation semantics |

O3D-01 Option C is accepted and recorded separately. O3D-02 Option B selects the separate-supplement document architecture. Neither decision closes ODR-03 or ODR-06, nor approves all proposed clauses.

## 8. Adoption and change control

Before this supplement becomes normative:

1. Review every CLS clause against the pinned PR #64 source set and PR #69 proposal.
2. Resolve or explicitly defer each dependent ODR with safe behavior that prevents unsupported PASS claims.
3. Approve the exact clause text and its scope, including any rejected or narrowed CLI-INV material.
4. Approve the compatibility matrix, versioning policy and historical-evidence rule.
5. Publish a clause-to-schema-to-validator-to-test traceability matrix.
6. Record owner, approval date, exact commit, and accepted version in the decision register.
7. Only then may a separately authorized implementation proposal be prepared.

Any later change to a normative clause requires a new version/revision, impact analysis and owner approval. No accepted revision may silently rewrite earlier runs or prior evidence.

## 9. Explicit non-authorization and current status

- This document is a draft, not an approved normative contract.
- PR #69 remains proposal/rationale until the relevant clauses are individually adopted here.
- CLAV test vectors are not automatically mandatory acceptance tests.
- PR #64 source documents are unchanged.
- PR #67 schema, validator, tests and workflows are unchanged.
- No filesystem, fixture, cleanup, process, installer, updater, rollback, T1/T2/T3/T4 or production operation was performed or authorized.
- No tests were run by this documentation change.
- No PR merge, HPR-02 gate transition or release authorization is implied.
- HPR-02 remains FAIL / BLOCKED; Phase A remains NOT APPROVED; Phase B remains NOT AUTHORIZED; Runs #2–#5 remain preserved.

**Draft conclusion:** this supplement supplies a separately versioned home for proposed cleanup lifecycle evidence requirements under the owner-selected Option B architecture. Its clauses remain subject to explicit clause-level approval and dependent ODR decisions.
