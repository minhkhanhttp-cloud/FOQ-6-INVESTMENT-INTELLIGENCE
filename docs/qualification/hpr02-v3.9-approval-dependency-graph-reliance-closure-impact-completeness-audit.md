# HPR-02 v3.9 — Approval Dependency Graph, Reliance Closure & Revocation Impact Completeness Audit

- **Document status:** DRAFT — NON-NORMATIVE; proposed audit contract only.
- **Assessment status:** HPR-02 remains **FAIL / BLOCKED**.
- **Gate status:** QG-00 through QG-12 remain **BLOCKED**.
- **Implementation authorization:** NOT GRANTED.
- **Scope:** Document-only dependency, reliance, and impact-completeness analysis. This document creates no approval, dependency record, or closure decision.

## 1. Purpose

HPR-02 v3.8 proposed approval lifecycle, exact subject/version binding, revocation propagation, and downstream reliance controls. Those controls depend on a further property: the ability to identify the full set of decisions, artifacts, processes, and actions that relied on an approval, including indirect and transitive reliance.

A revocation impact review cannot be considered complete merely because known consumers were notified or a direct-dependency list was examined. The dependency inventory itself may be incomplete, stale, ambiguous, or scoped too narrowly.

This v3.9 proposal examines whether approval dependencies can be represented as a traceable graph, whether the graph captures direct and transitive reliance, and whether a bounded review can justify a completeness claim.

The central question is:

**Can an independent reviewer establish that the impact assessment identified every relevant direct and transitive reliance within a defined scope, evaluated each affected node and relationship, resolved or explicitly bounded every uncertainty, and closed the review without silently treating unknown dependencies as absent?**

The key distinction is between:
- **impact assessed:** a defined review was performed over an identified scope and known dependency set;
- **impact complete:** the evidence supports that the relevant dependency search and reconciliation obligations were satisfied;
- **impact closed:** authorized disposition exists for every identified material impact and every residual uncertainty is explicitly accepted or remains open.

These are separate claims. None follows automatically from a status label.

## 2. Scope and non-goals

This is a document-only proposal. It does not:
- create or populate an operational dependency graph;
- collect evidence or enumerate actual approval consumers;
- assert that existing dependency inventories are complete;
- perform revocation, notification, revalidation, rollback, or remediation;
- approve any gate, evidence, exception, risk, implementation, test, migration, or deployment;
- change HPR-02, QG, ODR, NDP, or historical Run #2–#5 status;
- implement schemas, graph stores, validators, workflow automation, notification systems, or runtime enforcement;
- change repository settings, permissions, branch protection, secrets, or deployments;
- run tests, probes, permission checks, fault injection, workflow dispatches, or evidence collection.

All graph structures, evidence requirements, invariants, and scenarios below are proposed for owner review only.

## 3. Core terminology

- **Approval node:** an approval instance or decision event that may be relied upon.
- **Consumer node:** a downstream decision, artifact, process, gate, or action that relies on an approval or another consumer.
- **Dependency edge:** an explicit, typed relationship indicating reliance or a prerequisite.
- **Direct dependency:** a consumer that relies immediately on a specified approval or node.
- **Transitive dependency:** a consumer reachable through one or more dependency edges.
- **Reliance:** use of an approval or dependent object as a premise, authorization, condition, or input to another decision/action.
- **Dependency graph:** a scoped representation of nodes, edges, versions, and lifecycle events.
- **Impact frontier:** the set of nodes and edges that must be examined after a triggering approval event.
- **Completeness claim:** a bounded assertion that dependency discovery and reconciliation obligations were met for a stated scope and time.
- **Unknown dependency:** a plausible dependency whose existence, identity, or effect has not been resolved.
- **Unrecorded reliance:** actual use not represented in the declared dependency graph.
- **Impact disposition:** a recorded outcome for an affected node, such as unaffected with rationale, revalidate, suspend, remediate, rollback, or unresolved.
- **Closure certificate:** a proposed evidence package supporting a bounded impact-closure claim; not an authorization or proof beyond its stated scope.

A graph edge represents a relationship, not necessarily a conclusion that the downstream decision is invalid. Impact assessment determines the consequence.

## 4. Graph model

A future dependency model SHOULD represent at least:

### 4.1 Node attributes

- stable node identifier and node type;
- object identifier and immutable version;
- owner or accountable principal;
- source system or authoritative registry;
- lifecycle status and effective interval;
- scope and classification;
- creation, update, and observation times;
- provenance for the node record;
- supersession or correction lineage;
- confidence and unresolved identity mapping, if applicable.

### 4.2 Edge attributes

- stable edge identifier;
- source and target node identifiers;
- relationship type;
- direction and semantic meaning;
- scope and validity interval;
- creator/source and provenance;
- evidence supporting the relationship;
- whether the edge is mandatory, conditional, informational, or disputed;
- last verified time and verification method;
- confidence and known limitations;
- supersession or correction history.

### 4.3 Relationship types

Candidate edge types include:
- relies-on;
- authorized-by;
- derived-from;
- evidence-for;
- gated-by;
- condition-satisfied-by;
- supersedes;
- implements;
- deploys;
- validates;
- consumes;
- references;
- operationally-depends-on.

The owner must define which edge types propagate approval impact. A mere reference or hyperlink may not establish substantive reliance; conversely, operational reliance may exist without a formal link.

## 5. Graph semantics and direction

The graph must define direction consistently. For this proposal, an edge from node A to node B means:

**A depends on or relies upon B.**

Therefore, when approval B changes status, impact traversal follows reverse-consumer relationships from B to all nodes that point to B, then recursively to their consumers.

The graph must distinguish:
- approval prerequisite from evidentiary support;
- direct reliance from mere citation;
- hard dependency from optional input;
- runtime dependency from decision rationale dependency;
- current dependency from historical reliance;
- dependency existence from dependency materiality.

Direction ambiguity is a critical failure. A graph that traverses only outgoing edges from a revoked approval may miss consumers if its edge convention points from consumer to prerequisite.

## 6. Dependency discovery and source coverage

A completeness claim requires more than querying one registry. A future process SHOULD identify and reconcile relevant discovery sources, potentially including:
- approval and decision ledgers;
- gate and qualification records;
- evidence claim mappings;
- document and artifact references;
- implementation and release records;
- workflow and deployment metadata;
- exception and risk-acceptance records;
- service or process dependency declarations;
- manual decision records and owner attestations;
- downstream consumer inventories.

The list is illustrative, not a claim that these systems currently exist or are accessible.

For each discovery source, record:
- source identity and accountable owner;
- expected coverage and exclusions;
- authoritative or secondary status;
- query or extraction scope;
- observation time and source version;
- completeness limitations;
- unavailable periods or missing records;
- reconciliation outcome.

A source not queried, unavailable, or known to have partial coverage must be represented as a coverage gap, not silently treated as evidence that no dependency exists.

## 7. Direct and transitive dependency closure

For a triggering approval node, the impact frontier should include:
1. every known direct consumer;
2. every consumer of each direct consumer, where reliance is relevant;
3. all further reachable consumers within the defined propagation rules;
4. cross-boundary consumers discovered through external references or integrations;
5. unresolved or suspected consumers requiring investigation.

Traversal must:
- use the defined edge direction and propagation types;
- preserve node and edge version/time context;
- detect cycles and terminate safely;
- distinguish duplicate paths from distinct consumers;
- retain the path explaining why each node is in scope;
- identify edges excluded by policy and the reason for exclusion;
- record traversal limits and any truncation.

A cycle must not cause infinite traversal or cause a reachable node to be omitted. A maximum depth or boundary may be used only if explicitly justified and recorded; truncation cannot be represented as complete transitive closure.

## 8. Dependency completeness is claim-relative

Completeness is never an unqualified global property. A defensible claim must specify:
- triggering approval and exact version;
- lifecycle event and effective time;
- graph snapshot or ledger watermark;
- node/edge classes included;
- source systems and discovery channels covered;
- time interval examined;
- organizational, technical, and operational boundaries;
- relationship types that propagate impact;
- exclusions and rationale;
- unresolved identity mappings and unknown dependencies;
- traversal algorithm/version or review method;
- independent reconciliation evidence.

The claim should state what it does not cover. For example, a graph may be complete for recorded repository artifacts while not covering undocumented manual decisions or external systems.

No phrase such as “all dependencies found” is acceptable without a bounded scope and explicit coverage basis.

## 9. Unrecorded and latent reliance

Formal graph edges may be missing even when reliance occurred. Potential causes include:
- a decision copied or summarized into another document;
- an approval referenced in meeting notes or messages;
- a human relying on prior approval without recording it;
- a process consuming an artifact through an undocumented integration;
- an external team using an exported package;
- a downstream record referencing a mutable URL rather than a version;
- an approval embedded in a template, policy, or inherited checklist.

A future review SHOULD compare graph results with independent source inventories, owner attestations, artifact searches, and known process boundaries where permitted and authorized.

Owner attestations may supplement but should not replace independent evidence for high-impact claims. A negative search result only supports the channels and scope actually searched.

If latent reliance cannot be ruled out, record it as residual uncertainty and prevent an unqualified closure claim.

## 10. Impact classification per node and edge

Each affected node SHOULD receive a disposition such as:
- **NOT_AFFECTED:** reasoned finding that the triggering change does not affect the node;
- **REVALIDATION_REQUIRED:** prior decision or artifact requires renewed review;
- **SUSPEND_RELIANCE:** new reliance must pause pending assessment;
- **REMEDIATION_REQUIRED:** corrective action is necessary;
- **ROLLBACK_OR_CONTAINMENT_REVIEW:** operational response must be evaluated by an authorized owner;
- **SUPERSEDED:** a new approved object replaces the affected object;
- **UNRESOLVED:** impact cannot yet be determined;
- **OUT_OF_SCOPE:** excluded under a documented boundary and approved rationale.

Disposition must consider:
- edge semantics and strength;
- whether the dependency was material to the downstream decision;
- timing of reliance relative to approval validity and revocation;
- downstream subject/version;
- reversibility and consequence;
- alternative independent grounds;
- evidence snapshot and policy version;
- residual uncertainty.

NOT_AFFECTED is a substantive conclusion requiring rationale. It must not be used as a default for nodes whose impact has not been reviewed.

## 11. Impact assessed, complete, and closed

These terms must not be conflated.

### 11.1 Impact assessed

The review has:
- identified the triggering event;
- declared a scope and graph snapshot;
- enumerated known reachable dependencies;
- assigned an assessment status to each in-scope node;
- recorded discovered gaps and unresolved items.

This does not prove the dependency universe is complete.

### 11.2 Impact complete

A bounded completeness claim additionally requires:
- defined source coverage and reconciliation;
- verified graph direction and traversal rules;
- transitive traversal to the declared boundary;
- duplicate, cycle, and missing-link handling;
- explicit treatment of unavailable sources and latent reliance;
- reconciliation of graph results with independent inventories;
- no unbounded unresolved gap concealed by a completion label;
- a reviewer independent of the original discovery where policy requires.

Impact complete means the declared search obligations are supported by evidence, not that omniscience has been achieved.

### 11.3 Impact closed

Closure additionally requires:
- a disposition for every identified material node;
- required revalidation, remediation, or containment decisions completed or explicitly held open;
- unresolved dependencies either resolved or retained as open blockers;
- residual risk accepted only by an authorized principal, where permitted;
- notification and acknowledgement requirements satisfied;
- closure rationale and evidence snapshot retained;
- authorized closure decision bound to the exact impact review version.

A review may be assessed but incomplete, complete but not closed, or closed only within a narrow explicitly bounded scope. No automatic status transition is implied.

## 12. Graph freshness, temporal snapshots, and change events

Dependency graphs evolve. A review must not assume that a graph snapshot remains current indefinitely.

A future process SHOULD record:
- snapshot identifier and graph version;
- ledger watermark or event sequence;
- extraction time and source freshness;
- node and edge effective intervals;
- late-arriving dependency events;
- graph changes during the impact review;
- re-traversal triggers and final freeze point.

If a new dependency edge is discovered after the initial traversal but before closure, the impact frontier must be recomputed for that node and its consumers.

If a dependency is discovered after closure, the prior closure claim must be preserved as a historical event but marked for reassessment under the applicable policy. The new discovery must not be silently appended while leaving a misleading current closure label unchanged.

A graph snapshot can support a historical claim only for the exact snapshot and scope represented. It does not prove the current graph remains complete.

## 13. Cross-boundary and external dependencies

Dependencies may cross repository, team, service, organization, vendor, or environment boundaries.

A future model SHOULD record:
- boundary owner and contact/accountability;
- external reference identifier and version;
- source and destination trust boundaries;
- evidence available to verify the relationship;
- access limitations and contractual constraints;
- last confirmed status and expiry;
- fallback or containment option;
- unresolved external dependencies.

An inaccessible external consumer cannot be assumed unaffected. The impact review must state whether the boundary was verified, owner-attested, inferred, or left unknown.

A local closure claim must not be generalized to external systems not covered by the evidence.

## 14. Duplicate, orphan, and inconsistent graph records

The review should detect:
- duplicate node identities for the same object/version;
- duplicate edges with conflicting semantics;
- orphan edges with missing endpoints;
- nodes without accountable owners;
- dangling references to deleted or unavailable objects;
- cycles and unexpected self-dependencies;
- stale edges that no longer reflect actual reliance;
- version mismatches between edge and endpoint;
- contradictory source inventories;
- unlinked approval instances or reliance records.

Duplicate detection must not merge records solely because display names match. Stable identifiers, version, provenance, and owner confirmation may be required.

An orphan or inconsistent record must be classified and resolved or retained as an explicit completeness limitation.

## 15. Negative evidence and absence claims

A statement that no further dependency exists is a negative claim. Its evidentiary strength depends on:
- completeness of the sources searched;
- correctness of identifiers and search terms;
- time interval and version coverage;
- access and extraction success;
- known blind spots;
- independent reconciliation;
- whether informal or external reliance channels are in scope.

“No result found” is not equivalent to “no dependency exists.”

A negative finding SHOULD identify the discovery method, source coverage, known limitations, and confidence basis. If the search cannot cover a relevant channel, the finding must remain bounded or unresolved.

## 16. Proposed impact review record

A future impact review record SHOULD include:
- impact review ID and triggering approval ID/version;
- triggering lifecycle event and effective time;
- decision authority and reviewer identities;
- scope statement and exclusions;
- graph snapshot ID, version, and watermark;
- source coverage matrix;
- discovery method and traversal rules;
- node/edge inventory or immutable manifest;
- direct and transitive path evidence;
- duplicate, cycle, orphan, and stale-record findings;
- independent reconciliation results;
- per-node and per-edge dispositions;
- unresolved and suspected dependencies;
- notifications and acknowledgements;
- revalidation/remediation references;
- residual risk and authorized acceptance, if applicable;
- completeness rationale and limitations;
- closure decision, authority proof, and time;
- post-closure discovery/reopening references.

The record must preserve enough information to reproduce the bounded conclusion without relying on a mutable dashboard alone.

## 17. Reopening and post-closure discovery

A closed impact review may require reopening if:
- a previously unknown dependency is discovered;
- a source previously unavailable becomes accessible and reveals new consumers;
- a graph edge is corrected or its provenance is challenged;
- an external owner reports reliance;
- a downstream decision is found to have used the approval;
- a node disposition is shown to be incorrect;
- the triggering approval's lifecycle event is corrected;
- the graph snapshot or traversal method is found defective.

Reopening is a new attributable event linked to the prior closure. It does not erase the historical closure record.

The owner policy must define who may reopen, what interim reliance restrictions apply, and how a reopened review interacts with previously completed remediation.

## 18. Proposed graph and impact invariants

### Dependency Graph Integrity Invariants (DGI)

- **DGI-01 — Stable identity:** every graph node and edge has a stable identifier.
- **DGI-02 — Version binding:** dependency relationships identify relevant endpoint versions or validity intervals.
- **DGI-03 — Direction semantics:** graph direction and traversal meaning are explicitly defined.
- **DGI-04 — Typed edges:** edge types have documented semantics and propagation rules.
- **DGI-05 — Provenance:** every material edge has traceable source or an explicit unknown provenance state.
- **DGI-06 — Endpoint integrity:** orphan and dangling edges are detected and classified.
- **DGI-07 — Cycle safety:** cycles do not cause infinite traversal or silent omission.
- **DGI-08 — Duplicate control:** duplicate nodes and edges are reconciled without identity-by-name assumptions.
- **DGI-09 — Temporal validity:** graph snapshots preserve event and effective-time context.
- **DGI-10 — Freshness disclosure:** graph freshness and known staleness are visible in every completeness claim.

### Impact Completeness Invariants (ICI)

- **ICI-01 — Bounded claim:** completeness claims specify scope, time, source coverage, and exclusions.
- **ICI-02 — Direct coverage:** all identified direct consumers in scope are enumerated.
- **ICI-03 — Transitive closure:** traversal reaches the declared boundary for all propagating edge types.
- **ICI-04 — Path evidence:** each affected node has a traceable path to the triggering approval.
- **ICI-05 — Independent reconciliation:** high-impact completeness claims use an independent discovery or reconciliation basis as owner policy requires.
- **ICI-06 — Unknown visibility:** unknown and suspected dependencies remain explicit.
- **ICI-07 — No negative overclaim:** absence claims are limited to channels actually searched.
- **ICI-08 — Cross-boundary disclosure:** external and inaccessible dependencies are identified as verified, attested, inferred, or unknown.
- **ICI-09 — No silent truncation:** depth limits, query limits, and source gaps prevent unqualified completeness.
- **ICI-10 — Snapshot reproducibility:** the evidence basis for a completeness claim is identifiable and reproducible.

### Reliance Closure Invariants (RCI)

- **RCI-01 — Explicit reliance:** consequential consumers identify the approval or dependent node relied upon.
- **RCI-02 — Per-node disposition:** every identified material impact receives an attributable disposition.
- **RCI-03 — Assessed is not complete:** impact assessment does not imply dependency completeness.
- **RCI-04 — Complete is not closed:** completeness does not imply all remediation or decisions are complete.
- **RCI-05 — No unknown closure:** unresolved material dependencies block unqualified closure.
- **RCI-06 — Closure authority:** impact closure requires explicit authority and a version-bound decision.
- **RCI-07 — Post-closure discovery:** new dependency evidence triggers reassessment under policy.
- **RCI-08 — Historical preservation:** reopening does not erase prior assessment or closure events.
- **RCI-09 — Residual-risk authority:** residual risk is accepted only by a principal authorized for that risk and scope.
- **RCI-10 — No retrospective laundering:** a closure record cannot legitimize unsupported prior reliance.

## 19. Adversarial review scenarios

These are proposed design-time review cases only; they have not been executed.

| ID | Scenario | Required safe treatment |
|---|---|---|
| DEP-01 | Graph edge direction is reversed | Detect semantic mismatch before traversal |
| DEP-02 | Traversal checks only direct consumers | Require transitive traversal to declared boundary |
| DEP-03 | A cycle exists in the graph | Terminate safely and preserve all reachable nodes |
| DEP-04 | Traversal depth limit truncates results | Mark incomplete; no full-closure claim |
| DEP-05 | One source registry is unavailable | Record source gap and bound or block completeness |
| DEP-06 | Graph contains orphan edge | Classify and resolve or retain as limitation |
| DEP-07 | Duplicate display names represent different versions | Preserve distinct identities |
| DEP-08 | Same object appears under duplicate identifiers | Reconcile with provenance; do not merge blindly |
| DEP-09 | Downstream consumer relies through an intermediate decision | Include transitive consumer and path |
| DEP-10 | External consumer is inaccessible | Record boundary uncertainty; no assumed absence |
| DEP-11 | Human relies on approval informally without graph edge | Treat as latent/unrecorded reliance requiring investigation |
| DEP-12 | Dependency edge arrives after traversal | Recompute affected frontier |
| DEP-13 | Edge arrives after impact closure | Preserve old closure and trigger reassessment |
| DEP-14 | Graph snapshot is stale | Disclose freshness gap and restrict claim |
| DEP-15 | Search finds no results in a partial source | Do not claim no dependencies exist |
| DEP-16 | Approval is referenced but not materially relied upon | Assess edge semantics; do not over-propagate automatically |
| DEP-17 | Hard prerequisite is misclassified as informational | Correct propagation semantics and reassess impact |
| DEP-18 | Material node marked NOT_AFFECTED without rationale | Reject disposition as unsupported |
| DEP-19 | One node remains UNRESOLVED but review is marked closed | Block unqualified closure |
| DEP-20 | All nodes assessed but source coverage is incomplete | Assessed may stand; complete must not be claimed |
| DEP-21 | Graph is complete but remediation remains pending | Complete does not imply closed |
| DEP-22 | Closure is declared by an unauthorized reviewer | Closure decision invalid or pending authorized review |
| DEP-23 | Two paths reach the same consumer | Deduplicate consumer but retain all material paths |
| DEP-24 | A consumer's consumer is omitted | Continue transitive traversal |
| DEP-25 | External owner attestation conflicts with local graph | Record conflict and adjudicate; do not silently prefer either |
| DEP-26 | Dependency points to mutable artifact reference | Resolve exact version or retain version uncertainty |
| DEP-27 | Post-closure discovery reveals previously unknown reliance | Reopen and assess downstream impact |
| DEP-28 | Excluded edge type actually carries authorization reliance | Reassess edge taxonomy and closure validity |
| DEP-29 | Negative search claim omits query scope and source limitations | Reject unbounded absence assertion |
| DEP-30 | Successful notification is treated as proof of impact resolution | Separate notification, assessment, disposition, and closure |

## 20. Relationship to HPR-02 v3.0–v3.8

This proposal complements:
- v3.0 — Qualification Gate State Machine & Transition Invariant Audit;
- v3.1 — Cross-State Consistency & Transition Reachability Audit;
- v3.2 — Temporal Consistency, Event Ordering & Concurrent Decision Audit;
- v3.3 — Event Provenance, Authority Chain & Audit Ledger Integrity Audit;
- v3.4 — Evidence Custody, Transformation & Completeness Verification Audit;
- v3.5 — Evidence Claim Mapping, Relevance & Sufficiency Boundary Audit;
- v3.6 — Evidence Conflict Adjudication, Uncertainty & Decision Rationale Audit;
- v3.7 — Decision Authority, Approval Scope & Delegation Boundary Audit;
- v3.8 — Approval Lifecycle, Revocation Propagation & Decision Binding Audit.

Conceptual division:
- v3.7 asks whether the decision-maker had authority;
- v3.8 asks whether the approval is validly bound and remains correctly governed through its lifecycle;
- v3.9 asks whether all relevant downstream reliance is identified, assessed, and dispositioned within a defensible scope;
- v3.4's evidence completeness concepts inform source coverage and manifest integrity;
- v3.2's temporal and concurrency concepts inform graph snapshots and late events;
- v3.3's provenance concepts inform node/edge source and auditability.

A complete graph does not prove that the original approval was valid. A valid approval does not prove every consumer is recorded. A completed impact review does not establish that downstream remediation is complete unless closure evidence supports that separate claim.

## 21. Open owner decisions

Before normative adoption, owners must decide:
1. Which systems and records are authoritative sources for approval dependencies?
2. Which edge types propagate impact, and what are their exact semantics?
3. Who owns graph node/edge registration and verification?
4. What discovery sources and independent reconciliation are mandatory by risk tier?
5. What boundaries and exclusions are permitted in a completeness claim?
6. How are informal, human, and external dependencies discovered and attested?
7. What freshness and graph snapshot rules apply?
8. What traversal limits, if any, are acceptable and how must truncation be reported?
9. Which unresolved dependencies block completeness or closure?
10. Who may assign NOT_AFFECTED, OUT_OF_SCOPE, or other dispositions?
11. What evidence is required for a negative dependency claim?
12. Who may authorize impact closure and reopening?
13. What post-closure discovery window and monitoring obligations apply?
14. How are cross-organization dependencies and access restrictions handled?

No source registry, graph owner, traversal policy, approval consumer inventory, or closure authority is established by this document.

## 22. Current status and closure boundary

At the time of this draft:
- HPR-02 remains **FAIL / BLOCKED**.
- QG-00 through QG-12 remain **BLOCKED**.
- ODR-01 through ODR-09 remain **OPEN**.
- NDP-01 through NDP-08 remain unapproved proposals.
- Implementation authorization remains **NOT GRANTED**.
- No dependency graph is asserted complete.
- No revocation impact review is asserted assessed, complete, or closed.
- No approval, gate, exception, risk acceptance, remediation, or implementation authorization is created by this document.

No tests, probes, permission checks, fault injection, workflow runs, runtime operations, artifact retrieval, evidence collection, or historical artifact mutation were performed as part of this document-only change. All scenarios are proposed review cases only.

## 23. Suggested next step

A possible next document-only step is **HPR-02 v4.0 — End-to-End Decision-to-Evidence Traceability & Closure Proof Audit**, examining whether a decision can be traced bidirectionally through authority, approval, evidence claims, dependency relationships, downstream reliance, and closure records, and whether the combined chain supports a bounded, independently reviewable closure claim. This is a proposal only and does not authorize implementation.
