# PWR-07 — EAC-C04 IRC Object-Type Classification Resolution Proposal

**Status:** RESOLUTION PROPOSED / OPEN / DESIGN-ONLY / NOT APPROVED  
**Affected Evidence item:** M06-E02  
**Source:** HPR-02 v4.9 §2.1, §5.1 and §7.2  
**Source artifact:** `docs/qualification/hpr02-v4.9-normative-baseline-freeze-cross-version-conflict-qel.md`  
**Inspected source head:** PR #124, `2a41ef2d3ef6c4da55461046112a0e43721b87ea`  
**Qualification / implementation effect:** NONE

## 1. Source-grounded finding

HPR-02 v4.9 §5.1 names IRC as **Invariant Reconciliation Case** and specifies a record containing:

- `reconciliation_case_id`;
- two invariant identity/version pairs;
- `relationship_type`;
- semantic, scope, temporal and authority comparisons;
- conflict description and impact assessment;
- proposed resolution, reviewer, approval reference and resolution status.

This structure describes a **case/record that documents a reconciliation activity and its decision trail**. The record references invariants as its subjects; it is not itself an invariant predicate or invariant definition.

The same v4.9 source distinguishes document/governance layers in §2.1 (including N3 Invariant, N4 State Machine Contract, N5 Test Specification, N6 Execution Evidence, N7 Verdict and N8 Qualification Decision). IRC is introduced separately as a record in §5.1, not as an N3 invariant. Section 7.2 also uses a separate QEL record schema, reinforcing that record objects and invariant objects have different roles.

**Classification:** EAC-C04 is an object-type / registry-placement and mapping-boundary issue. It is not evidence of a semantic conflict between two invariants, nor proof that the v4.9 source itself declares IRC to be an invariant.

The source is a Draft reconstruction on an open Draft PR. This classification is a design interpretation for the EAC crosswalk, not an approved normative amendment.

## 2. Proposed canonical object classification

Classify IRC as:

| Attribute | Proposed classification |
|---|---|
| Canonical label | Invariant Reconciliation Case |
| Object type | Reconciliation case record / governance workflow record |
| Primary identity | `reconciliation_case_id` |
| Primary purpose | Record the comparison of two version-qualified invariant references, the analysis, impact, proposed disposition, review and approval trail |
| References | Invariant A and Invariant B; applicable baseline/version/scope/time; supporting evidence and decision records where available |
| Registry placement | Reconciliation Case Register / case-record collection, not the Invariant Registry |
| Normative force | None by record creation alone; it does not create, amend, approve, or supersede an invariant |
| Lifecycle | `resolution_status` belongs to the case workflow and must not be confused with an invariant lifecycle or invariant verdict |

Do not classify IRC as:
- an invariant ID or invariant definition;
- a state-machine transition;
- a test specification or test execution;
- an execution-evidence object;
- an independent verdict or qualification decision;
- an automatic supersession or conflict-resolution authority.

The acronym `IRC` may be retained as the source's label. The proposal changes only the crosswalk's object typing and usage, not the source's field names or identifier.

## 3. Relationship to the v4.9 object layers

The proposed separation is:

| Object | Role | Relationship to IRC |
|---|---|---|
| Invariant A / Invariant B | Normative objects being compared | Referenced subjects; retain their own immutable IDs and versions |
| IRC record | Reconciliation case | Stores comparison, relationship candidate, scope/time/authority analysis, impact, proposed resolution and review trail |
| Normative Conflict Register (NCR) entry | Record of an identified normative conflict and its lifecycle | May be linked when the comparison identifies a conflict; an IRC is not automatically an NCR entry |
| QEL record | Qualification evidence chain record | May reference the IRC as a supporting governance/reconciliation artifact; IRC does not substitute for required execution evidence |
| Reviewer / approval record | Review and authority evidence | Referenced by the case; a populated field alone does not prove valid authority or approval |
| Invariant Registry | Inventory of invariant definitions and versions | Stores Invariant A and B, not the IRC case record |

A reconciliation case may conclude that a relationship is `IDENTICAL`, `EXTENDS`, `REFINES`, `SUPERSEDES`, `CONFLICTS`, or `UNKNOWN` only where the applicable source defines those relationship values and the case contains the required analysis. Creating an IRC record or assigning a proposed relationship does not make that relationship authoritative.

## 4. M06-E02 mapping boundary

M06-E02 asks for scope mapping among Case, Closure, Evidence and dependencies.

The v4.9 IRC schema directly supports **invariant-to-invariant reconciliation case tracking**. It does not, by itself, define a complete Case/Closure/Evidence/dependency Scope Registry or prove all required object-to-scope relationships.

Therefore:

1. Keep v4.9 IRC as a candidate governance/reconciliation record mapping only.
2. Do not use an IRC identifier as the scope identity for a Case, Closure, Evidence object or dependency.
3. Do not mark M06-E02 complete solely because an IRC record exists.
4. M06-E02 remains PARTIAL / PENDING until separately identified, typed and versioned scope/relationship records demonstrate the required mappings.
5. Any relationship between an IRC and a scope record must be an explicit typed reference with source, version, scope and effective-time context; do not infer it from matching labels or free text.

This preserves the original M06-E02 requirement while avoiding a false equivalence between an invariant-reconciliation case and a general object-scope registry.

## 5. Proposed minimum typing and reference controls

The following are proposed crosswalk/record controls, not changes to the v4.9 source schema:

| Control | Requirement |
|---|---|
| C04-T01 — Type identity | Every IRC record is explicitly typed as `RECONCILIATION_CASE`, not `INVARIANT`. |
| C04-T02 — Case identity | `reconciliation_case_id` uniquely identifies the case in its governed namespace. |
| C04-T03 — Subject references | Both invariant references resolve to exact invariant IDs and versions; no unversioned name-only mapping. |
| C04-T04 — Scope/time binding | Record the scope and effective-time context being compared, or explicitly mark it UNKNOWN/BLOCKED. |
| C04-T05 — Relationship semantics | Relationship type is a case finding/proposal with supporting comparison; it is not itself a state transition or supersession approval. |
| C04-T06 — Authority separation | Reviewer and approval references are separately validated for identity, capability, scope and event-time validity. |
| C04-T07 — Resolution lifecycle | Case `resolution_status` does not overwrite the status or historical definition of either referenced invariant. |
| C04-T08 — Downstream links | NCR, QEL, scope records and qualification decisions are linked using explicit typed references; no implicit equivalence. |

For a missing source, unresolved reference or incomplete comparison, record the appropriate BLOCKED/UNKNOWN state under the applicable approved assessment rules. Do not infer PASS from the existence of a case record.

## 6. Proposed corrected M06-E02 crosswalk wording

Suggested wording for the candidate repository mapping:

> v4.9 §5.1 IRC — reconciliation case record referencing two version-qualified invariants and recording comparison/impact/review data. Use as a governance/reconciliation record only. It is not an invariant and does not, by itself, satisfy the Case/Closure/Evidence/dependency Scope Registry requirement.

Suggested semantic classification: **PARTIAL — RECORD-TYPE COMPATIBLE; SCOPE-MAPPING COVERAGE NOT ESTABLISHED.**

Suggested final disposition: **PENDING** until independent source/record evidence demonstrates the required object-scope relationships.

This wording is a proposal for the EAC matrix. It does not change the source artifact or assert that the required scope registry exists.

## 7. Open decisions and approval boundary

The following remain unresolved and must not be decided by this proposal:

1. Which authorized owner approves the canonical object taxonomy and registry placement.
2. Whether the project will create a dedicated Reconciliation Case Register or store typed case records in an existing governed registry.
3. The approved schema for explicit links from IRC cases to NCR, QEL and scope/relationship records.
4. The authority and evidence required to transition an IRC case to a final resolution status.
5. Whether M06-E02 requires additional scope/relationship evidence beyond the v4.9 IRC record.

**EAC-C04 remains RESOLUTION PROPOSED / OPEN.** No source invariant is retyped, renamed, changed or superseded. No NCR is closed and no Evidence ID is accepted.

## 8. Safety and qualification boundary

- The recovered EAC v0.1 transcription is unchanged.
- HPR-02 v4.9 source is unchanged; this proposal does not edit PR #124.
- No invariant registry, normative baseline, state machine, test suite or runtime schema is modified.
- No IRC case is deemed accepted or resolved merely by this proposal.
- M06-E02 remains PARTIAL / PENDING.
- NCR-M01–M08 remain OPEN; EAC approval and baseline freeze remain NOT AUTHORIZED.
- HPR-02 remains FAIL / BLOCKED; implementation authorization remains NOT GRANTED.
