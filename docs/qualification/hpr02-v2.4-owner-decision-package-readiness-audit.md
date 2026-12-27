# HPR-02 v2.4 — Owner Decision Package & Decision Readiness Audit

**Status:** Proposal for owner review; no decision is approved by this document.  
**Baseline:** `main` at `54528cc62e63746c294f1ddd9631a57ecf3d7aae` when this branch was created.  
**Scope:** Governance and decision readiness for HPR-02; documentation only.

## 1. Purpose and authority boundary

This package consolidates normative choices that cannot be resolved by technical inspection alone. It is intended to make owner decisions explicit, bounded, traceable, and dependency-aware before further qualification work is authorized.

This document:
- does not approve any ODR or NDP item;
- does not close any evidence gap;
- does not certify the proposed dependency graph;
- does not authorize tests, probes, workflow dispatch, fault injection, evidence collection, artifact retrieval or mutation, implementation, deployment, cleanup, or merge;
- does not change historical runs or artifacts.

All options and recommendations below are **non-binding**. No default may be inferred from silence, prior implementation, an earlier draft, or a technical convenience.

## 2. Current governance baseline

The four prior HPR-02 documents remain separate draft proposals:
- PR #93 — v2.0 Normative Evidence Verification Contract.
- PR #94 — v2.1 Requirement-to-Evidence Verification Matrix.
- PR #95 — v2.2 Evidence Source Qualification & Authority Registry.
- PR #96 — v2.3 Evidence Gap Closure Strategy & Dependency-Gated Exit Criteria.

They are not merged or owner-approved by virtue of being present in the repository. Runs #2–#5 and their original artifacts remain immutable. The historical Run #5 result is limited to its bounded synthetic hosted-Linux FUSE CALL-IN-FLIGHT correlation scope; it is not evidence of power-loss durability, production recovery, independent external observation, or HPR-02 qualification.

Current disposition remains:
- ODR-01..ODR-09: OPEN.
- NDP-01..NDP-08: proposed; not owner-approved.
- Dependency graph: proposed, not certified.
- Independent external observer and reviewer independence: not established.
- Reproducible reviewer package: not established.
- HPR-02: FAIL / BLOCKED.
- Implementation authorization: absent.

No owner identity, decision authority, or approval channel is asserted here. These must be established by an authorized repository/project owner.

## 3. Decision status model

Use only these statuses in a decision register:

| Status | Meaning |
|---|---|
| PROPOSED | Options and impacts have been drafted; not yet assessed as ready for owner review. |
| READY FOR OWNER | Decision record is complete enough for an authorized owner to decide. This is not approval. |
| ACCEPTED | Authorized owner explicitly selected an option and recorded scope, rationale, effective version, and date. |
| REJECTED | Authorized owner explicitly rejected the proposal; downstream implications must be recorded. |
| DEFERRED | Authorized owner explicitly postponed the decision; dependent gates remain blocked. |
| SUPERSEDED | A previously accepted decision was replaced under an explicitly approved supersession policy. This status must not be used until ODR-08 semantics are accepted. |

A decision cannot be marked ACCEPTED solely because a PR is approved, merged, reviewed, or implemented. The decision record must identify the decision authority and the exact scope/version accepted.

## 4. Decision readiness classification

### 4.1 Critical before qualification can progress

These decisions define what is being qualified, what constitutes complete evidence, and where finalization boundaries lie:
- ODR-04 — canonicalization profile.
- ODR-06 — authoritative obligation inventory and completeness.
- ODR-07 / NDP-07 / NDP-08 — finalization and post-finalization telemetry.
- ODR-08 — decision identity, immutability, refusal, and supersession.
- ODR-01 / ODR-09 / NDP-04 / NDP-05 — preservation proof and cleanup disposition.
- ODR-02 / NDP-06 — durability tiers and named failure models.
- ODR-03 — event/operation journal and observability/independence boundary.
- NDP-02 / NDP-03 — identity cardinality and authorization/refusal behavior.

These are critical because downstream acceptance predicates would otherwise depend on unstated semantics.

### 4.2 May be deferred only under explicit isolation

- NDP-01 test-requirement field consistency may be deferred only if no schema/validator/runtime change or qualification claim relies on divergent definitions. Existing field presence is not proof of normative agreement.
- Detailed choices within ODR-02 durability tiers may be staged only if the current qualification scope is explicitly narrowed and makes no durability claim beyond the accepted tier.
- Non-critical telemetry detail may be deferred only after ODR-07 establishes a safe finalization boundary and deferred telemetry cannot alter finalized claims.

Deferral never means selecting an implicit default. Every dependent gate remains BLOCKED and every claim must state the excluded scope.

## 5. Owner decision register

The following entries define the decision surface. All statuses are PROPOSED pending owner/authority identification and review. Recommendations are non-binding.

### D-01 — ODR-04: Canonicalization profile

**Question:** What exact canonicalization contract governs evidence objects and digest inputs?

**Options for owner consideration:**
1. Adopt RFC 8785 JSON Canonicalization Scheme as the normative serialization profile, with a separately specified input domain and implementation/conformance policy.
2. Adopt another explicitly named and versioned canonicalization standard.
3. Define a project-specific canonicalization profile with a complete grammar and testable conformance rules.

**Required decision detail:** profile identifier/version; permitted JSON value domain; number and Unicode handling; duplicate-key policy; invalid-input behavior; treatment of absent/null/empty values; digest algorithm; encoding; cross-implementation conformance requirement; migration/versioning policy.

**Dependencies:** ODR-05 scope/digest; ODR-06 inventory identity; evidence integrity and reproducibility.

**Deferral safety:** Not safe for any claim that depends on recomputed canonical digests. Such claims remain BLOCKED.

**Non-binding readiness note:** Option 1 may reduce bespoke specification burden, but RFC selection alone does not settle project-specific inputs, invalid inputs, or implementation conformance.

### D-02 — ODR-06: Authoritative obligation inventory

**Question:** What authoritative source defines the complete population of obligations for a qualification scope?

**Options:**
1. A versioned, owner-approved normative manifest is the sole population authority.
2. A defined set of normative sources is reconciled into a versioned inventory under a prescribed process.
3. Another explicitly identified authority and reconciliation method.

**Required decision detail:** source authority; scope boundary; inventory freeze point; obligation identity; inclusion/exclusion rules; duplicate handling; change control; reconciliation owner; proof of completeness; empty-inventory semantics.

**Important distinction:** zero obligations is a claim about the complete normative population; zero tests is a statement about executed verification. Neither implies the other.

**Dependencies:** ODR-05 scope completeness; evidence coverage; NDP-02 identity model; aggregate HPR-02 disposition.

**Deferral safety:** Not safe for a completeness or all-obligations-satisfied claim. Inventory-dependent qualification remains BLOCKED.

### D-03 — ODR-07 / NDP-07 / NDP-08: Finalization and post-finalization telemetry

**Question:** Which events may occur after FINALIZED, and what is their relationship to the finalized package?

**Known proposal conflict:** PR #72 disallows every same-run event after FINALIZED; PR #71 disallows later dispositive events; PR #75 proposes separate non-dispositive telemetry outside the finalized inventory. These positions are not reconciled.

**Options:**
1. **Strict closure:** prohibit all same-run events after FINALIZED. Any further activity requires a new run/lifecycle identity.
2. **External telemetry exception:** allow only explicitly typed, non-dispositive telemetry after FINALIZED, with no ability to mutate, reinterpret, invalidate, or extend the finalized package.
3. **Split lifecycle streams:** permit a separately identified telemetry stream that is explicitly outside the finalized package, with independently defined identity, ordering, retention, and conflict rules.
4. Another owner-defined policy that resolves the same boundaries without ambiguity.

**Required decision detail:** definition of dispositive; event taxonomy; same-run identity; package membership; ordering; late-arrival handling; conflict resolution; retention; whether telemetry may trigger review/requalification; manifest/receipt/result relationship; retry/idempotency semantics.

**Dependencies:** ODR-01/03/06/08/09; NDP-04/05/08; finalization receipt and post-finalization telemetry contract.

**Deferral safety:** Not safe for any finalization, receipt, post-finalization, or lifecycle-closure claim. All dependent gates remain BLOCKED.

**Non-binding readiness note:** The strict-closure option is easiest to reason about, but may sacrifice useful observability. Any exception requires a strong non-dispositive boundary and independent auditability. No option is selected here.

### D-04 — ODR-08: Decision immutability, refusal, and supersession

**Question:** Are decisions immutable, and under what explicit conditions may a later decision supersede an earlier one?

**Options:**
1. Immutable append-only decisions; corrections require a new decision record, while supersession is prohibited.
2. Immutable append-only decisions with explicitly authorized supersession links and effective-time semantics.
3. Versioned decision records with a separately preserved immutable history and a normative rule for determining the effective decision.

**Required decision detail:** decision identity; scope; actor/authority; refusal representation; whether actions after refusal are prohibited or require a new authorization; supersession authority; predecessor/successor links; effective time; conflict resolution; historical reproducibility.

**Dependencies:** ODR-03 journal; ODR-06 inventory; NDP-02 identity/cardinality; NDP-03 authorization/refusal behavior; NDP-08 finalization.

**Deferral safety:** Not safe where decisions can be changed, refused, or superseded. Dependent action and audit claims remain BLOCKED.

### D-05 — ODR-09 / NDP-04 / NDP-05: Preservation, fixtures, and cleanup disposition

**Question:** What must be preserved, how is preservation proven, and when can cleanup be authorized?

**Options:**
1. Treat all qualification fixtures and historical artifacts as immutable; represent expected changes only as separately generated transition outputs.
2. Permit narrowly scoped mutation only for explicitly classified mutable fixtures, with pre-action classification, authorization, and independent before/after preservation evidence.
3. Define a hybrid policy by artifact class, with immutable-by-default behavior and explicit exceptions.

**Required decision detail:** immutable/mutable classification; classification authority and timing; preservation object and boundary; proof method; mandatory applicability; treatment of unavailable proof; cleanup states; authorization preconditions; recovery/rollback expectations.

**Cleanup disposition candidates:** `preserved`, `not_applicable`, `separately_authorized`. Their exact meanings and preconditions require owner acceptance.

**Dependencies:** ODR-01 preservation proof; ODR-03 event journal; ODR-08 decision immutability; NDP-04/05.

**Deferral safety:** No cleanup or mutating operation may be inferred as authorized. Preservation-dependent qualification remains BLOCKED where proof requirements are unresolved.

### D-06 — ODR-01: Preservation proof semantics

**Question:** What constitutes sufficient proof that protected artifacts and user data remain unchanged?

**Options:**
1. Require preservation proof for every operation and every protected object.
2. Require proof for a defined set of risk-bearing operations, with a formally justified applicability rule.
3. Define tiered proof obligations by operation class and failure model.

**Required decision detail:** protected-object population; baseline authority; observation points; independent observer requirements; digest/metadata limits; missing-proof behavior; proof retention; distinction between preservation event and preservation proof.

**Dependencies:** ODR-09; ODR-02; ODR-03; cleanup authorization; evidence source qualification.

**Deferral safety:** No operation that can affect protected data may proceed under an assumed proof exemption. Qualification claims relying on preservation remain BLOCKED.

### D-07 — ODR-02 / NDP-06: Durability tiers and failure models

**Question:** Which durability properties are required, and against which explicitly named failure models?

**Options:**
1. Define a single minimum durability target and a precise failure-model boundary.
2. Define multiple named tiers with explicit guarantees and exclusions.
3. Limit the current qualification to the demonstrated bounded environment and defer stronger durability claims to a separately authorized qualification.

**Required decision detail:** failure model; persistence boundary; acknowledged-write semantics; crash/power-loss scope; filesystem/kernel/storage assumptions; recovery expectations; observation method; excluded environments; tier-to-claim mapping.

**Dependencies:** ODR-01 proof semantics; ODR-03 event journal; source qualification; future evidence collection authorization.

**Deferral safety:** A narrower scope can be considered only if every claim is explicitly limited to that scope. No durability tier is inferred from Run #5.

### D-08 — ODR-03: Operation journal and independent observability

**Question:** What event/operation record is authoritative, and what degree of observer independence is required?

**Options:**
1. Separate operation journal from typed event stream, with independently controlled observation.
2. Use a unified append-only journal with explicit event classes and independently verified records.
3. Define a different architecture with equivalent separation, authority, and auditability.

**Required decision detail:** source of truth; operation/event identity; ordering; correlation; writer authority; observer trust domain; independent observation threshold; tamper evidence; missing/conflicting record behavior.

**Dependencies:** ODR-01/06/07/08; source registry; reviewer independence and reproducibility.

**Deferral safety:** Not safe for claims of independent observation, complete lifecycle traceability, or event/operation consistency.

**Current evidence boundary:** Runner and probe outputs in Runs #2–#5 share a hosted runner trust domain. A second process/job/run in that domain does not establish independent external observation.

### D-09 — NDP-02: Identity and cardinality model

**Question:** How do obligation, decision, operation, event, and evidence identities relate?

**Options:**
1. Distinct typed identifiers with explicit many-to-many relationship rules.
2. A constrained hierarchy with one-to-many links where justified by lifecycle semantics.
3. Another model that makes cardinality and referential integrity explicit.

**Required decision detail:** identifier scope; uniqueness domain; cardinality; stable identity across retries; event correlation; relationship to requirement IDs; duplicate and orphan handling.

**Dependencies:** ODR-03/06/08; NDP-03/08.

**Deferral safety:** Not safe for identity-sensitive evidence reconciliation or lifecycle closure.

### D-10 — NDP-03: Authorization, refusal, and action gating

**Question:** What action is permitted after an authorization refusal, expiry, revocation, or scope mismatch?

**Options:**
1. Refusal is terminal for the specified operation; a new authorization is required for any retry.
2. A retry may occur only under a new operation identity and fresh authorization.
3. Define a narrowly scoped retry policy with explicit idempotency and authority rules.

**Required decision detail:** refusal states; authorization scope; expiry/revocation; retries; idempotency; action identity; audit record; emergency exception policy, if any.

**Dependencies:** ODR-08; ODR-03; NDP-02; NDP-04/05.

**Deferral safety:** No action after refusal or ambiguous authorization is permitted by implication. Related lifecycle claims remain BLOCKED.

### D-11 — NDP-01: Test requirement consistency

**Question:** How must the existing `test_requirement` field align across normative contract, schema, validator, and qualification matrix?

**Options:**
1. Treat the current field as the single canonical representation and align documentation to it.
2. Define a versioned semantic contract and retain the field only if it fully satisfies that contract.
3. Specify a migration/compatibility rule if the existing representation is insufficient.

**Required decision detail:** field semantics; required/optional status; allowed values; relationship to obligation IDs; validation behavior; compatibility/versioning; source of truth.

**Dependencies:** ODR-06; NDP-02; requirement coverage matrix.

**Deferral safety:** May be deferred only if no implementation or claim assumes a semantic interpretation that has not been accepted. Existing field presence does not settle its meaning.

### D-12 — NDP-08: Manifest → receipt → final result relationship

**Question:** What is the normative lifecycle and atomicity contract among manifest, finalization receipt, and final result?

**Options:**
1. Stage A manifest, Stage B receipt, then final result referencing both, with explicit commit/abort states.
2. A single atomic finalization record containing the manifest and receipt references.
3. Another staged protocol with defined retry, recovery, and partial-publication semantics.

**Required decision detail:** lifecycle states; atomicity boundary; receipt authority; digest binding; retries/idempotency; crash recovery; partial publication; relationship to ODR-07 telemetry.

**Dependencies:** ODR-04/06/07/08; NDP-02/03/07.

**Deferral safety:** Not safe for finalization-completeness or receipt-validity claims.

## 6. Bundling and sequencing guidance

Some decisions should be reviewed together because choosing one without the other risks inconsistent semantics:

| Decision bundle | Members | Reason |
|---|---|---|
| Evidence identity and completeness | D-01, D-02, D-09, D-11 | Canonical digests, obligation population, IDs, and test requirement semantics must agree. |
| Lifecycle authority and finalization | D-03, D-04, D-08, D-12 | Decision authority, event ordering, post-finalization policy, and receipt protocol are coupled. |
| Preservation and safe mutation | D-05, D-06, D-10 | Preservation proof, fixture classification, cleanup, and authorization gates must not conflict. |
| Durability claim boundary | D-07 with D-05/D-06/D-08 | Failure models determine what preservation and observation evidence can establish. |

**Suggested review order (non-binding):**
1. Confirm decision authority, scope, and approval channel.
2. Decide evidence population and identity foundations (D-02, D-09, D-11), then canonicalization (D-01).
3. Decide decision/action semantics (D-04, D-10).
4. Decide preservation and durability boundaries (D-05, D-06, D-07).
5. Decide journal/observer and finalization semantics (D-08, D-03, D-12).
6. Reconcile all accepted decisions into a versioned dependency graph before any further qualification activity.

This is a review sequence, not a certified dependency DAG. If the owner chooses a different order, unresolved dependencies must remain explicitly blocked.

## 7. Deferral policy

A decision may be DEFERRED only when all of the following are recorded:
- the authorized owner explicitly approves deferral;
- the exact deferred scope and review trigger/date are stated;
- no downstream implementation, test, evidence claim, or qualification disposition relies on the undecided semantics;
- all dependent gates and claims are marked BLOCKED or explicitly excluded;
- no default, legacy behavior, or implementation detail is silently promoted to normative policy;
- deferral does not weaken preservation, authorization, or historical artifact immutability.

If any condition is not met, the decision remains PROPOSED or READY FOR OWNER and dependent work remains BLOCKED.

## 8. Owner Decision Record template

Copy this record once per decision. Do not fill in owner identity or approval facts without evidence.

| Field | Required content |
|---|---|
| decision_id | Stable identifier, e.g. D-01. |
| decision_title | Exact normative question. |
| decision_scope | Components, lifecycle stages, artifact classes, and exclusions. |
| decision_version | Version of the proposal being decided. |
| authority_identity | Verified owner/decision-maker identity and basis of authority. |
| approval_channel | Approved channel and durable reference to the approval. |
| options_considered | All options considered, including any owner-proposed option. |
| selected_option | Exact selected option or explicit rejection/deferral. |
| rationale | Owner's rationale and risk acceptance, if applicable. |
| effective_from | Effective version/date/scope boundary. |
| dependencies | Upstream and downstream decisions, including unresolved edges. |
| evidence_reviewed | Exact evidence references and revisions reviewed. |
| residual_risks | Accepted risks, exclusions, and follow-up actions. |
| status | One value from the status model in §3. |
| recorded_at | Timestamp with timezone. |
| supersedes | Only when supersession is authorized and ODR-08 permits it. |
| reviewer_attestation | Independent confirmation that the record faithfully represents the owner's decision. |

An owner decision is not effective for qualification until its authority, exact scope, version, and durable record are independently reviewable.

## 9. Readiness audit

| Readiness criterion | Current assessment | Consequence |
|---|---|---|
| Decision authority identified and verified | NOT ESTABLISHED | No item can be accepted. |
| Approval channel established | NOT ESTABLISHED | No durable owner decision record available. |
| Exact normative questions enumerated | PROPOSED IN THIS DOCUMENT | Requires owner review. |
| Options and consequences described | PARTIALLY STRUCTURED | Owner may add alternatives and refine scope. |
| Cross-decision dependencies certified | NOT ESTABLISHED | Dependency graph remains proposed. |
| Evidence package sufficient for each decision | NOT ESTABLISHED | Some choices are governance decisions; technical claims still need qualified evidence. |
| Deferral impact defined | PROPOSED IN §7 | Must be accepted before using deferral as a gate state. |
| Reviewer independence established | NOT ESTABLISHED | Independent attestation unavailable. |
| Decisions accepted | NONE RECORDED | ODR/NDP remain open/unapproved. |

**Overall result: STRUCTURED FOR OWNER REVIEW, NOT YET OWNER-READY.** The package enumerates the decision surface, but cannot be considered ready for formal approval until an authorized decision-maker and approval channel are verified, source documents are reviewed at the intended revisions, and any missing options or scope details are resolved.

## 10. Stop conditions

Stop and retain BLOCKED status if:
- decision authority or scope is disputed or unverifiable;
- two accepted decisions conflict;
- a decision would silently weaken preservation, authorization, or immutable-history requirements;
- an option depends on evidence not yet qualified;
- a deferred decision is required by a downstream claim;
- a proposed decision requires implementation or data mutation before the decision itself can be reviewed;
- owner approval is inferred from silence, PR review, merge, or prior behavior.

Escalate unresolved conflicts to the authorized owner; do not resolve them by implementation convenience.

## 11. Exit criteria for this decision package

This package may be considered reviewed (not necessarily all decisions accepted) only when:
1. the decision authority and approval channel are verified;
2. each decision is either ACCEPTED, REJECTED, or explicitly DEFERRED by that authority;
3. every decision record identifies exact scope and version;
4. dependencies and conflicts are reconciled into a reviewed, versioned decision graph;
5. deferred items have explicit blocked downstream gates;
6. independent review confirms the decision records faithfully reflect the authorized outcomes.

Even after these criteria are met, HPR-02 remains FAIL / BLOCKED until its separate evidence and closure criteria are satisfied. Decision acceptance does not authorize implementation or evidence collection.

## 12. Explicit non-authorization

This document authorizes no code/schema/validator/runtime/workflow/test/fixture/installer/updater/uninstaller/cleanup changes; no test execution, probe, workflow dispatch, fault injection, external observer procurement, evidence collection, or historical artifact retrieval/mutation; no merge; and no change to Runs #2–#5 or PRs #93–#96.

**Final disposition:** ODR-01..09 remain OPEN; NDP-01..08 remain unapproved; all recommendations remain non-binding; HPR-02 remains FAIL / BLOCKED.
