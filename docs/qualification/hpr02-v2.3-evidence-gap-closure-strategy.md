# HPR-02 v2.3 — Evidence Gap Closure Strategy & Dependency-Gated Exit Criteria

**Status:** Documentation-only planning proposal; non-normative and not a closure result.  
**Baseline:** main at 54528cc62e63746c294f1ddd9631a57ecf3d7aae (observed 2026-12-23).  
**Related proposals:** HPR-02 v2.0 PR #93, v2.1 PR #94, v2.2 PR #95; all observed draft/open/unmerged at preparation time.  
**Disposition:** HPR-02 FAIL / BLOCKED; ODR-01..09 OPEN; NDP-01..08 not owner-approved; implementation authorization NOT GRANTED.

## 1. Purpose

This document converts the v2.2 Evidence Gap Register into a controlled closure strategy. It defines:
- gap class and closure route;
- prerequisites and dependencies;
- allowed planning/review actions versus separately authorized evidence collection or implementation;
- required evidence outputs and acceptance predicates;
- explicit exit criteria and stop conditions;
- aggregate gates preventing a document, proposal, or owner decision from being mistaken for demonstrated evidence.

This is a plan, not execution. No gap is closed by this document. No evidence is asserted to exist merely because an output is specified.

## 2. Non-negotiable interpretation rules

1. **Plan != evidence.** A strategy, checklist, design, test plan, or source registry cannot satisfy the underlying evidence requirement.
2. **Owner decision != implementation.** Approval of a normative rule does not authorize code, workflow, infrastructure, or data changes.
3. **Implementation != qualification.** A change landing or test passing does not establish the broader claim without accepted evidence and review.
4. **Evidence presence != evidence acceptance.** Every evidence item must pass identity, integrity, provenance, authority, independence (where required), semantic validity, completeness, consistency, freshness, and retention checks.
5. **No inferred closure.** Unknown, inaccessible, conflicting, stale, incomplete, or unqualified mandatory evidence remains BLOCKED.
6. **No retroactive upgrade.** Runs #2–#5 and their artifacts remain immutable; later rules do not silently upgrade their conclusions.
7. **No authorization by implication.** Continued drafting does not authorize tests, probes, artifact retrieval, external services, mutation, cleanup, or merge.

## 3. Gap classification and closure routes

| Class | Meaning | Permitted next step | What does not close it |
|---|---|---|---|
| E — Existing-evidence review | Potentially satisfiable by exact existing evidence, if retrieved and qualified | Separate read-only retrieval/review authorization; exact evidence identity and reviewer record | A summary, filename, or assertion that evidence exists |
| O — Owner decision | Normative choice, conflict, scope, or risk acceptance required | Explicit recorded owner decision with version, scope, rationale and approver | Assistant recommendation, draft PR, silence, or technical convenience |
| N — New independent source | A source outside current trust domain is needed | Owner-approved source architecture and bounded procurement/collection plan | Second job/process/artifact in same trust domain |
| A — Architecture / capability gap | Current design cannot establish required fact or guarantee | Separate architecture proposal and explicit approval; may require new capability | Claiming a stronger guarantee from existing outputs |
| M — Mixed | Requires multiple routes above | Sequence each component and close all mandatory sub-gaps | Closing only the easiest component |

A gap may have more than one class. Classification is a planning aid, not a disposition. The final gap status is OPEN, IN REVIEW, BLOCKED, CLOSED (ACCEPTED), or ACCEPTED RESIDUAL RISK. CLOSED and ACCEPTED RESIDUAL RISK require explicit reviewer/owner authority and exact scope.

## 4. Gap-by-gap closure plan

| Gap | Class / route | Prerequisites | Required closure package | Acceptance / exit criteria | Current status |
|---|---|---|---|---|---|
| GAP-01 Independent external observer | N + O + A | Define which action claims require independence; approve threat/trust boundary; decide acceptable observer separation | Observer identity/control model; direct observation channel; event correlation; completeness/failure model; custody; independent review | Observer is demonstrably outside subject runner/probe control domain; does not merely consume its assertions; every mandatory observation is correlated and bounded | NOT IDENTIFIED |
| GAP-02 Preservation proof chain | E + O + possibly N | ODR-01/09 and NDP-04/05 semantics approved; protected-object population and capture policy defined | Exact object identity; before/after captures; source provenance; byte integrity; comparison method; proof record; event-to-proof reference | Both states are retrievable and identity-bound; comparison follows accepted policy; immutable/mutable classes handled correctly; proof population complete; no contradictory mutation | NOT ESTABLISHED |
| GAP-03 Durability under failure models | O + A + M | Owner selects durability tiers and explicit failure models; platform/storage scope defined | Operation semantics; exact data identity; flush/sync/read-back chain; independent read-back; failure-model-specific test evidence; exclusions | Evidence demonstrates only the selected tier and tested failure model; no power-loss/host-crash claim without corresponding test and authoritative platform basis | NOT ESTABLISHED |
| GAP-04 Authoritative obligation inventory | O + E + M | Approve source population, version/freeze boundary, inclusion/exclusion rules, obligation/test distinction | Frozen plan; authoritative source references; complete enumerated population; independent reconciliation; empty-set rationale and approval if zero | Every obligation reconciled; explicit denominator; zero obligations distinguished from zero tests; no absent-file inference | NOT ESTABLISHED |
| GAP-05 Canonicalization profile/conformance | O + E + M | Owner selects exact profile and input domain; resolve invalid-input semantics | Versioned normative profile; vectors; implementation identity; cross-implementation outputs; independent byte recomputation | Exact profile/version and all required input/rejection rules approved; conformance demonstrated for declared scope; no generalization beyond vectors/domain | NOT ESTABLISHED |
| GAP-06 Scope grammar/digest inputs | O + E + M | GAP-04 population and GAP-05 canonicalization accepted; identity model settled | Scope grammar; identities; exclusions; ordering; version/domain separation; exact bytes; digest algorithm; independent recomputation | Digest reproducible from exact structured scope; scope reconciles to complete authoritative obligation population | NOT ESTABLISHED |
| GAP-07 Finalization/receipt/telemetry | O + A + M | Owner resolves PR #71/#72/#75 conflict; NDP-08 protocol choices settled; failure model selected | Frozen manifest; receipt binding exact manifest/run; Final Result references both; telemetry identity/namespace and non-dispositive proof; retry/atomicity/idempotency cases | One coherent terminality policy; dispositive package immutable; any allowed telemetry provably separate and cannot alter result or inventory; crash/retry states deterministic | BLOCKING CONFLICT |
| GAP-08 Decision immutability/refusal/supersession | O + E + M | Identity/cardinality model and supersession policy approved; GAP-04 population available | Complete immutable decision history; actor/approver/scope; refusal/action correlation; duplicate/conflict cases; effective-decision algorithm | Every action maps to one permitted effective decision and scope; refusal cannot authorize action; supersession (if allowed) explicit and deterministic | NOT ESTABLISHED |
| GAP-09 Fixture immutable/mutable transition policy | O + E + M | ODR-09/NDP-04/05 policy approved; object inventory and mutation vocabulary defined | Pre-action classification; immutable baseline; exact mutation authorization; expected post-state; before/after proof | Immutable fixtures remain unchanged; mutable fixtures change only within authorized scope and match expected post-state; mutation never labelled preservation | NOT ESTABLISHED |
| GAP-10 Reviewer independence/reproducibility | O + E + possibly N | Define reviewer separation/conflict policy; evidence references and retention available | Reviewer identity; separation basis; exact evidence list; retrieval instructions; digests; predicate results; adverse evidence/conflicts; rationale | Reviewer can independently reproduce the bounded conclusion without relying solely on producer summaries; independence and conflict basis documented | NOT ESTABLISHED |
| GAP-11 Retention/durable retrieval | O + A + M | Owner selects retention period and required availability; failure model and data sensitivity considered | Retention policy; storage/custody controls; retrieval tests; expiry/renewal rules; integrity recheck records | Every mandatory evidence item remains retrievable and integrity-verifiable for approved period; expiry cannot silently erase an open obligation | NOT ESTABLISHED |

## 5. Dependency-gated sequence

The following is a **proposed planning order**, not a certified dependency DAG. It must be reconciled with owner-approved ODR/NDP decisions before being treated as normative.

### Gate G0 — Governance and baseline freeze
- Confirm exact applicable contract/version and immutable baseline.
- Record owner, reviewer, and approval authority for each decision.
- Preserve PR #93–#95 as independent drafts until owner directs otherwise.
- No tests, evidence retrieval, source procurement, or implementation under this gate.

**Exit:** governance roles and review scope are explicit; no historical artifact is modified; unresolved decisions remain visible.

### Gate G1 — Normative decisions before technical design
Resolve, at minimum:
- ODR-04 canonicalization profile and conformance domain;
- ODR-06 authoritative obligation population and zero-obligation semantics;
- ODR-07 finalization/telemetry conflict;
- ODR-08 decision immutability/supersession;
- ODR-09 fixture classification and expected-transition policy;
- ODR-01 preservation proof semantics;
- ODR-02 durability tiers/failure models;
- ODR-03 action vocabulary and independence requirement;
- NDP-01..08 cross-document alignment.

**Exit:** each decision is explicitly accepted/rejected/deferred by authorized owner with rationale, version, scope and downstream impact. Deferred decisions keep dependent gates BLOCKED.

### Gate G2 — Source and evidence architecture qualification
- Map every mandatory claim to a primary source.
- Identify trust-domain boundaries and independent observer requirements.
- Determine which gaps can use existing evidence and which need new capabilities.
- Define evidence retention, retrieval and reviewer package.

**Exit:** source architecture and collection plan are owner-approved; no source is called independent without demonstrated separation. This gate does not collect evidence by itself.

### Gate G3 — Evidence collection and item-level qualification
Only after separate authorization:
- Retrieve only explicitly scoped evidence.
- Preserve originals and record exact immutable identifiers/digests.
- Apply source-specific authority and completeness predicates.
- Keep adverse, contradictory, rejected and missing evidence traceable.
- Do not mutate historical artifacts.

**Exit:** every mandatory evidence item has a completed qualification record; gaps remain open where evidence is absent or invalid.

### Gate G4 — Requirement and dependency closure review
- Complete one Requirement Verification Record per atomic claim.
- Reconcile all obligation populations and scope digests.
- Verify independent observations, preservation, durability, decisions, fixture transitions, and finalization boundary as applicable.
- Have a separated reviewer reproduce the evidence assessment.

**Exit:** every mandatory requirement is PASS or FAIL; no mandatory requirement is UNKNOWN/BLOCKED; all dependencies are closed or explicitly accepted residual risks under an approved policy. A requirement PASS remains bounded to its exact scope.

### Gate G5 — HPR-02 aggregate disposition
- Reconcile all ODR and NDP decisions against the approved normative contract.
- Confirm no unresolved blocking conflicts or missing mandatory evidence.
- Confirm reviewer independence and reproducible package.
- Obtain explicit owner disposition.

**Exit:** HPR-02 may be reconsidered only if every mandatory lifecycle gate is demonstrated and accepted. This strategy itself cannot grant HPR-02 PASS or implementation authorization.

### Gate G6 — Separate implementation authorization (not part of qualification)
Any technical implementation requires a distinct authorization specifying exact files/components, operations, tests, rollback/preservation plan, and allowed side effects. Approval of G0–G5 does not imply this authorization.

## 6. Dependency constraints that must not be bypassed

| Dependency | Rule | If prerequisite is open |
|---|---|---|
| ODR-04 → ODR-05 | Scope canonical bytes/digest cannot be finalized before canonicalization profile is accepted | ODR-05 BLOCKED |
| ODR-06 → ODR-05 | Scope completeness requires authoritative obligation population where scope is obligation-defined | Scope-completeness BLOCKED |
| ODR-01 + ODR-09 | Preservation proof and mutable expected-transition are distinct proof paths | Preservation/fixture claims BLOCKED |
| ODR-03 + ODR-08 + NDP-02/03 | Action observation must bind to unambiguous authorization/decision/operation identities | Action authorization claims BLOCKED |
| ODR-02 + platform scope | Durability claims are limited to demonstrated failure model | Stronger durability claims BLOCKED |
| ODR-07 + NDP-07/08 | Receipt/finalization/telemetry boundary requires one consistent policy and protocol | Finalization claims BLOCKED |
| ODR-06 + NDP-01/05 | Obligation population, required tests and cleanup disposition must not be conflated | Zero-obligation / disposition claims BLOCKED |
| GAP-10 across all gaps | Independent review must inspect exact evidence and unresolved contradictions | Aggregate closure BLOCKED |

No dependency edge in this planning table is certified merely by appearing here. The owner-approved dependency model must be versioned and checked for cycles, missing nodes, and unowned decisions.

## 7. Evidence closure state machine

| State | Entry condition | Allowed transition |
|---|---|---|
| OPEN | Gap identified; closure package not yet accepted | IN REVIEW when exact scope and evidence references are available |
| IN REVIEW | Evidence package exists and reviewer is evaluating it | CLOSED (ACCEPTED), BLOCKED, or OPEN with documented findings |
| BLOCKED | Mandatory evidence/authority/decision/independence is absent or conflict unresolved | IN REVIEW only after the blocking prerequisite is supplied; otherwise remain BLOCKED |
| CLOSED (ACCEPTED) | All mandatory predicates pass for exact gap scope; reviewer and owner acceptance recorded where required | Reopen only through versioned change/adverse evidence process |
| ACCEPTED RESIDUAL RISK | Owner explicitly accepts a defined residual risk where policy permits | Must not be used where a mandatory invariant or legal/safety constraint cannot be waived |

No transition is permitted solely because a document was created, a PR opened, a workflow succeeded, a test count is zero, or the same claim is repeated by another artifact in the same trust domain.

## 8. Required Gap Closure Record

Each gap closure record MUST contain:

| Field | Meaning |
|---|---|
| gap_id / version | Stable identifier and revision |
| claim | Atomic, falsifiable closure claim |
| scope | Exact product, component, revision, run, platform, period and exclusions |
| class / route | E, O, N, A, M and approved closure route |
| prerequisites | Required ODR/NDP decisions and other gap IDs |
| owner_decision_ref | Exact accepted decision or explicit not-required rationale |
| evidence_refs | Exact immutable references and digests |
| source_qualification_refs | v2.2 source qualification records |
| completeness_rule | Expected population and reconciliation method |
| acceptance_predicates | Pass/fail predicates, including negative/adverse cases |
| conflicts_and_exclusions | Contradictory, rejected, unavailable and excluded evidence |
| reviewer_record | Identity, independence basis, date, findings and claim boundary |
| disposition | OPEN / IN REVIEW / BLOCKED / CLOSED (ACCEPTED) / ACCEPTED RESIDUAL RISK |
| residual_risk | Explicit remaining limitations and owner acceptance if permitted |
| change_history | Versioned changes; no silent replacement |

A closure record with missing mandatory fields is incomplete and cannot be CLOSED.

## 9. Stop conditions and escalation

Stop the affected closure path and retain BLOCKED if:
- the source cannot be retrieved or its identity/revision is ambiguous;
- integrity, provenance, or authority fails;
- an observer is inside the subject trust domain when independence is required;
- expected population or denominator cannot be established;
- material evidence conflicts or adverse evidence remain unresolved;
- the failure model exceeds what was tested;
- a normative ODR/NDP conflict remains open;
- a requested action would mutate, delete, overwrite, expire, or risk historical/user data without separate explicit authorization;
- the proposed route requires a new external service, credential, key, or infrastructure not separately approved.

Escalation must identify the exact blocker, decision owner, minimum evidence/decision needed, and whether the current architecture can plausibly satisfy the requirement. Do not relabel an infeasible or unapproved route as complete.

## 10. Current disposition

| Item | Status after this planning document |
|---|---|
| GAP-01..11 | OPEN / NOT ESTABLISHED / BLOCKING CONFLICT as specified in §4; none closed by this document |
| ODR-01..09 | OPEN |
| NDP-01..08 | Not owner-approved |
| Dependency graph | Proposed only; not certified |
| Reviewer independence | NOT ESTABLISHED |
| Reproducible reviewer package | NOT ESTABLISHED |
| HPR-02 | FAIL / BLOCKED |
| Implementation authorization | NOT GRANTED |

## 11. Explicit non-authorization and preservation controls

This proposal authorizes no schema, validator, runtime, workflow, test, fixture, dependency, filesystem, artifact, cleanup, installer, updater, uninstaller, signing, key, archive, or user-machine changes. It authorizes no workflow dispatch, probe, test, fault injection, destructive scenario, external observer procurement, credential creation, evidence collection, historical artifact retrieval/mutation/deletion/expiry/replacement, or merge.

Runs #2–#5 and their artifacts remain immutable. PRs #93–#95 remain independent draft proposals. Any future action that may affect data or system state requires a separate explicit authorization, bounded plan, and appropriate reversible safeguards.

---
**End of proposed HPR-02 v2.3 strategy.**
