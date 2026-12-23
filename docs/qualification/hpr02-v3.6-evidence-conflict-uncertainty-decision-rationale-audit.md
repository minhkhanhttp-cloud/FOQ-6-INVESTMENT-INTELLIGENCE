# HPR-02 v3.6 — Evidence Conflict Adjudication, Uncertainty & Decision Rationale Audit

- **Document status:** DRAFT — NON-NORMATIVE; proposed audit contract only.
- **Assessment status:** HPR-02 remains **FAIL / BLOCKED**.
- **Gate status:** QG-00 through QG-12 remain **BLOCKED**.
- **Implementation authorization:** NOT GRANTED.
- **Scope:** Document-only analysis. No adjudication, evidence admission, gate closure, or implementation is performed or authorized.

## 1. Purpose

HPR-02 v3.5 proposed claim-to-evidence mapping and distinguished relevance, reliability, sufficiency, contradiction, and inference. Those distinctions expose a further governance problem: material evidence can remain in conflict after ordinary review, and a decision may still be required under a defined authority and decision standard.

This v3.6 proposal addresses the governance and auditability of that situation.

The central question is:

**When material evidence conflicts or uncertainty remains, can the organization demonstrate who was authorized to decide, what was known at that time, which alternatives were considered, how uncertainty affected the decision, why the selected outcome was justified under the applicable standard, and what would cause the decision to be revisited?**

The objective is not to force every conflict into a single answer. An unresolved outcome can be the correct and most defensible result.

## 2. Scope and non-goals

This document proposes a conceptual framework for conflict identification, escalation, adjudication authority, uncertainty representation, rationale records, dissent, reconsideration, and decision traceability.

It does not:
- adjudicate any actual HPR-02 evidence conflict or make a finding about any historical run;
- alter, reinterpret, or retrieve historical Runs #2–#5;
- admit evidence, close gates, certify prior proposals, or change any current status;
- define a legal standard, replace professional judgment, or determine legal admissibility;
- create a universal numeric confidence score, evidence weight, probability threshold, or automatic ranking formula;
- implement workflows, schemas, validators, runtime logic, scoring engines, or decision automation;
- change permissions, branch protection, deployment, repository settings, or external systems;
- run tests, probes, fault injection, workflow dispatches, evidence collection, or external verification;
- grant decision authority or implementation authorization.

All controls are proposals for owner review. No current operational capability is asserted.

## 3. Conflict taxonomy

A conflict should be classified before it is escalated. At minimum, distinguish:

1. **Factual conflict:** sources assert incompatible facts about the same subject and scope.
2. **Temporal conflict:** records differ because of event time, recording time, effective time, timezone, sequence, or cutoff.
3. **Scope conflict:** evidence concerns different populations, entities, versions, environments, or boundaries.
4. **Measurement conflict:** values differ due to instruments, units, calibration, sampling, rounding, or methodology.
5. **Provenance conflict:** source identity, origin, custody, or transformation lineage is disputed.
6. **Interpretive conflict:** evidence is agreed but competing interpretations or warrants exist.
7. **Authority conflict:** parties dispute who may approve, attest, review, or decide.
8. **Completeness conflict:** parties disagree about whether the evidence set or source search is complete.
9. **Policy conflict:** applicable requirements, precedence, or policy interpretation is disputed.
10. **Model conflict:** analytical methods or predictive models yield materially different results.

A conflict may belong to multiple classes. Classification is a routing aid, not a resolution or severity score.

## 4. Conflict identification and registration

A material conflict SHOULD be registered with:
- a stable conflict identifier;
- affected claim and subclaim identifiers;
- exact evidence items, instances, versions, and assertions in dispute;
- conflict class and bounded description;
- the incompatible propositions or interpretations;
- date discovered and discovery context;
- source, provenance, completeness, and transformation limitations;
- current decision impact and urgency;
- known dependencies and downstream decisions;
- owner, status, escalation route, and next review condition.

A conflict record must preserve the positions of the parties accurately. It must not reduce a substantive disagreement to a generic “data issue” label.

Where the conflict is only apparent, the record should preserve the initial classification and document the basis for reclassifying or resolving it. No conflict should disappear merely because a reviewer edits a summary.

## 5. Materiality and escalation

Not every discrepancy requires formal adjudication. A proposed materiality assessment SHOULD consider:
- whether the conflict affects a mandatory claim element;
- whether it could change a gate, risk, compliance, or operational decision;
- whether the impact is reversible;
- potential harm from delay or from an incorrect decision;
- breadth of affected claims, gates, evidence packages, or dependent decisions;
- whether the conflict concerns authority, provenance, integrity, or possible misconduct;
- whether a safe interim state is available.

Materiality must be reasoned and recorded. A low-impact classification must not be used to bypass mandatory evidence or authority requirements.

Escalation paths should distinguish technical clarification, evidence-owner correction, independent review, policy interpretation, formal adjudication, and governance-level decision. The person raising a conflict should not be required to resolve it where they lack authority or independence.

## 6. Adjudication authority and separation of duties

Adjudication authority must be explicit, action-scoped, and time-valid. A role title, seniority, repository access, or prior participation does not by itself establish authority for every decision.

A future authority model SHOULD identify:
- who may register and classify a conflict;
- who may supply or correct evidence;
- who may assess source reliability and technical meaning;
- who may recommend an outcome;
- who may adjudicate the conflict;
- who may approve an exception or accept residual risk;
- who may authorize a consequential gate or policy decision;
- who may review an appeal or reconsideration.

Where practical, evidence production, technical assessment, adjudication, and final approval should be separated for high-impact decisions. Conflicts of interest, prior authorship, operational ownership, and self-review must be disclosed and managed.

Delegation must be explicit, bounded by decision type and scope, time-limited where appropriate, and revocable. An adjudicator must not exceed the authority granted by the governing policy.

If no authorized and independent adjudicator is available, the correct status is pending, escalated, or unresolved—not an assumed approval.

## 7. Adjudication procedure

A proposed adjudication sequence is:

1. **Freeze the question:** define the precise claim, scope, time boundary, and decision being contested.
2. **Preserve the record:** retain relevant evidence versions, mappings, custody references, and prior review snapshots.
3. **Establish the standard:** identify the approved decision standard and authority; do not invent a threshold.
4. **Validate the conflict:** determine whether the propositions are genuinely incompatible or merely differ in scope, definitions, or timing.
5. **Assess the evidence:** review provenance, integrity, completeness, relevance, reliability, independence, and transformation limitations.
6. **Compare explanations:** document plausible interpretations and what each explains or fails to explain.
7. **Assess uncertainty:** identify known, unknown, disputed, and assumed elements.
8. **Invite response:** provide affected owners or parties a fair opportunity to correct factual errors or submit relevant material, where policy requires.
9. **Record dissent:** preserve material disagreement and the reasons for it.
10. **Decide or defer:** issue a bounded outcome only if authority and decision standard are satisfied; otherwise retain unresolved status.
11. **Record rationale:** preserve the decision basis, alternatives, limitations, and revisit triggers.
12. **Propagate impact:** identify dependent claims, reviews, and decisions requiring reassessment.

This sequence is conceptual. It is not an approved workflow or permission grant.

## 8. Uncertainty model

Uncertainty should be described in a way that preserves its source and meaning. At minimum, distinguish:

- **Aleatory variability:** inherent variability in the process or population.
- **Epistemic uncertainty:** limited knowledge, incomplete observation, or insufficient data.
- **Measurement uncertainty:** instrument, calibration, sampling, precision, or recording limitations.
- **Source uncertainty:** doubts about provenance, authority, accuracy, or source process.
- **Model uncertainty:** limitations in assumptions, model structure, parameters, or generalization.
- **Interpretive uncertainty:** competing meanings or warrants applied to the same evidence.
- **Temporal uncertainty:** ambiguity about when an event occurred, was recorded, or became effective.
- **Scope uncertainty:** uncertainty about whether the observed evidence represents the claimed population or boundary.
- **Decision uncertainty:** uncertainty about the outcome under the applicable standard or future conditions.

These categories can coexist. A single confidence label must not collapse materially different uncertainty sources.

### 8.1 Known, unknown, and assumed

A review rationale SHOULD separate:
- **Known:** supported by identified evidence within stated limitations.
- **Unknown:** not established by the available evidence.
- **Disputed:** subject to material unresolved conflict.
- **Assumed:** temporarily accepted for analysis, with owner and sensitivity identified.
- **Inferred:** derived from evidence through an explicit warrant.
- **Excluded:** deliberately outside the decision scope, with rationale.

Unknown is not false. Assumed is not proven. Inferred is not directly observed. Excluded is not resolved.

### 8.2 Quantitative uncertainty

Where quantitative estimates are appropriate, the record should define:
- target quantity and population;
- method, model, and version;
- data provenance and time window;
- assumptions and dependence structure;
- interval or probability interpretation;
- calibration or validation basis;
- sensitivity and limitations.

A probability value without a defined event, reference class, horizon, or calibration basis is not a meaningful uncertainty statement.

Where quantitative estimation is not defensible, use a structured qualitative explanation rather than false precision. Do not manufacture percentages to make an unresolved judgment appear objective.

### 8.3 Confidence language

Any qualitative scale must be approved, defined, and used consistently. Descriptors such as low, moderate, or high must explain what they mean and what evidence supports them. Confidence in source authenticity, confidence in an inference, and confidence in a final decision are different objects and should not share an ambiguous undifferentiated score.

## 9. Decision rationale record

Every material adjudication decision SHOULD produce a rationale record containing:

1. decision identifier and version;
2. claim, subclaims, and decision question;
3. applicable policy, standard, and version;
4. adjudicator identity, authority, delegation, and conflicts disclosed;
5. evidence snapshot and exact versions considered;
6. conflict classes and competing propositions;
7. supporting and counterevidence;
8. source dependencies and independence analysis;
9. assumptions, warrants, and alternative explanations;
10. uncertainty categories and residual unknowns;
11. options considered, including defer, reject, or unresolved;
12. reasons for accepting or rejecting each material option;
13. selected outcome and its bounded scope;
14. dissenting views and responses;
15. limitations, conditions, and risk acceptance if authorized;
16. downstream impact and required follow-up;
17. revisit triggers and review deadline, if applicable;
18. decision time, recorded time, and relevant event/ledger references.

The rationale must explain the reasoning, not merely repeat the outcome label or cite a policy section.

## 10. Dissent, minority opinions, and fairness

Material dissent should be preserved when it identifies a plausible alternative explanation, evidential limitation, conflict of interest, procedural defect, or risk that could affect the outcome.

A dissent record SHOULD identify:
- the disputed finding or reasoning step;
- the dissenting rationale and evidence references;
- whether the dissent is factual, technical, methodological, procedural, or policy-based;
- the adjudicator's response;
- whether the dissent remains unresolved;
- any effect on confidence, scope, or revisit conditions.

Dissent must not be suppressed solely because the final decision has been approved. Conversely, the existence of dissent does not automatically invalidate a decision; its substance and materiality must be assessed.

Where parties are materially affected, procedural fairness may require notice of the issue, a reasonable opportunity to respond, consistent treatment, and a record of how submissions were considered. The applicable owner-approved policy must define the precise requirements.

## 11. Decision outcomes and interim states

Possible conceptual outcomes include:
- **RESOLVED_IN_FAVOR:** conflict resolved in favor of a bounded proposition under the declared standard.
- **RESOLVED_AGAINST:** the proposition does not meet the declared standard or is displaced by stronger supported evidence.
- **PARTIALLY_RESOLVED:** some conflict elements are resolved while others remain open.
- **UNRESOLVED:** available evidence or authority is insufficient for a defensible adjudication.
- **DEFERRED:** decision is postponed pending a defined event, evidence, or authority.
- **NO_MATERIAL_CONFLICT:** initial discrepancy is shown not to affect the claim or decision.
- **WITHDRAWN:** the underlying claim or decision request is withdrawn by an authorized actor, with reason and impact recorded.

These are proposed conflict-management outcomes, not HPR-02 gate states. They must not automatically map to SATISFIED, NOT_SATISFIED, CLOSED, or any implementation permission.

Interim controls may preserve safety while a conflict remains open, but any such control requires separate authority, scope, duration, and review criteria. A temporary operational measure must not be represented as final evidence adjudication.

## 12. Reconsideration, appeal, and reopening

A decision may require reconsideration when:
- material new evidence becomes available;
- evidence previously relied upon is invalidated or materially transformed;
- source provenance, authority, or custody is challenged;
- a material assumption or warrant is shown to be defective;
- a relevant policy or decision standard changes;
- a conflict of interest or procedural defect is discovered;
- a dependent claim or upstream decision changes;
- a defined monitoring or revisit trigger is met.

Reconsideration must preserve the prior decision and rationale. It should create a new version linked to the predecessor, identify the trigger, and record what changed. A later decision must not overwrite the historical record of what was decided with the information then available.

Appeal authority should be independent of the original decision where feasible and proportionate. The appeal route, grounds, time limits, and permitted outcomes are owner decisions.

## 13. Decision dependency and downstream impact

A conflict may affect multiple claims and decisions. The review should identify:
- claims relying on the disputed evidence or inference;
- gate assessments and decisions dependent on those claims;
- policy interpretations or exceptions relying on the adjudication;
- downstream exports, reports, or external representations;
- operational actions already taken on the basis of the prior decision.

Impact propagation must be explicit. A change to one claim does not justify indiscriminately reopening unrelated decisions; conversely, a material upstream change must not be ignored because a downstream decision is already marked complete.

Any reopening or dependency invalidation must follow the approved state-transition and authority rules. This document does not itself trigger a state transition.

## 14. Temporal integrity and decision-time knowledge

A rationale must preserve what was available and knowable at the decision time, separately from later discoveries.

Where relevant, distinguish:
- event occurrence time;
- evidence capture or acquisition time;
- evidence recorded/registered time;
- time evidence became available to the reviewer;
- review time;
- decision effective time;
- decision recorded/committed time;
- later discovery or correction time.

A decision should not be judged as though later evidence had been available earlier. Equally, later evidence that undermines a prior conclusion must not be concealed to protect the historical decision.

The record should support both:
- **as-decided reconstruction:** what evidence, policy, authority, and reasoning were available at the time;
- **current reassessment:** what the current evidence and policy imply now.

These views must remain distinguishable.

## 15. Proposed conflict and rationale invariants

### Conflict Registration and Adjudication Invariants (CAI)

- **CAI-01 — Explicit conflict:** material incompatible propositions are recorded, not hidden in narrative summaries.
- **CAI-02 — Claim anchoring:** each conflict identifies affected claims and exact evidence assertions.
- **CAI-03 — Classification:** conflict type and scope are stated, with multiple classes allowed.
- **CAI-04 — Materiality rationale:** escalation and materiality decisions include reasons.
- **CAI-05 — Authority proof:** adjudicator authority is valid for the decision type, scope, and time.
- **CAI-06 — Separation of duties:** material conflicts of interest and self-review risks are disclosed and managed.
- **CAI-07 — No authority by implication:** seniority, access, or participation does not imply adjudication authority.
- **CAI-08 — Unresolved preservation:** lack of authority or evidence leaves the conflict unresolved rather than implicitly approved.
- **CAI-09 — Dissent preservation:** material dissent remains traceable after decision.
- **CAI-10 — Fair response:** required opportunities to correct or respond are recorded.

### Uncertainty and Reasoning Invariants (URI)

- **URI-01 — Uncertainty classification:** material uncertainty sources are identified separately.
- **URI-02 — Known/unknown separation:** known, unknown, disputed, assumed, inferred, and excluded items are distinguishable.
- **URI-03 — No false precision:** unsupported numeric confidence or probability is prohibited.
- **URI-04 — Method transparency:** quantitative uncertainty states method, target, assumptions, and interpretation.
- **URI-05 — Scope-bounded confidence:** confidence is limited to the claim, population, and time actually assessed.
- **URI-06 — Alternative explanations:** material competing explanations are considered.
- **URI-07 — Dependency awareness:** shared-source and shared-model dependencies are disclosed.
- **URI-08 — Residual uncertainty:** unresolved uncertainty is stated in the final rationale.

### Decision Rationale and Reconsideration Invariants (DRI)

- **DRI-01 — Complete rationale:** material decisions record evidence, standard, reasoning, alternatives, and limitations.
- **DRI-02 — Decision-time snapshot:** the exact evidence and policy versions available at decision time are recoverable.
- **DRI-03 — Outcome boundedness:** decision conclusions do not exceed the claim scope or declared standard.
- **DRI-04 — Option traceability:** material alternatives, including defer or unresolved, are considered.
- **DRI-05 — Dissent response:** material dissent and its treatment are recorded.
- **DRI-06 — Versioned reconsideration:** reconsideration creates a linked new decision, not a silent overwrite.
- **DRI-07 — Revisit triggers:** conditions for reopening are stated where material.
- **DRI-08 — Dependency impact:** affected downstream claims and decisions are identified.
- **DRI-09 — Historical reconstruction:** as-decided and current reassessment views remain distinguishable.
- **DRI-10 — No automatic gate mapping:** conflict outcomes do not directly cause qualification gate transitions.

## 16. Adversarial review scenarios

These are proposed design-time review cases only; they have not been executed.

| ID | Scenario | Required safe treatment |
|---|---|---|
| ADJ-01 | Two authentic sources assert incompatible facts | Register conflict and compare scope, time, and source process |
| ADJ-02 | Reviewer resolves conflict without delegated authority | Keep unresolved; route to authorized adjudicator |
| ADJ-03 | Senior operator assumes authority from repository access | Reject authority-by-access assumption |
| ADJ-04 | Evidence owner adjudicates a challenge to their own work | Disclose conflict and require independent review where policy requires |
| ADJ-05 | New evidence appears after decision | Preserve old rationale and initiate impact assessment |
| ADJ-06 | Newer record conflicts with contemporaneous source | No automatic recency preference |
| ADJ-07 | Different timezones create apparent conflict | Normalize temporal semantics and retain original timestamps |
| ADJ-08 | Two reports share a hidden common source | Disclose dependence; do not count as independent corroboration |
| ADJ-09 | Decision uses an undefined “high confidence” label | Require approved definition or qualify the conclusion |
| ADJ-10 | Numeric probability is supplied without target or calibration | Reject false precision; document qualitative uncertainty |
| ADJ-11 | Unknown information is treated as evidence of absence | Preserve unknown status unless negative inference is justified |
| ADJ-12 | Assumption is embedded in an inference warrant | Surface assumption and assess sensitivity |
| ADJ-13 | Material dissent is removed after approval | Preserve dissent and its disposition |
| ADJ-14 | Decision rationale cites evidence but not the reasoning | Treat rationale as incomplete |
| ADJ-15 | Decision standard changes after evidence review | Record authority and assess retrospective bias |
| ADJ-16 | Adjudicator considers only supporting evidence | Require counterevidence and alternatives review |
| ADJ-17 | Conflict is labelled immaterial without impact analysis | Require materiality rationale |
| ADJ-18 | No qualified adjudicator is available before a deadline | Use authorized defer/interim state; no implied approval |
| ADJ-19 | Decision is reopened but prior version is overwritten | Preserve historical decision and create linked revision |
| ADJ-20 | Later discovery is backdated into original rationale | Separate as-decided knowledge from current reassessment |
| ADJ-21 | One conflict affects several dependent claims | Map impact and review each dependent decision |
| ADJ-22 | An appeal is decided by the same conflicted reviewer | Apply independent appeal rules where required |
| ADJ-23 | Parties are not allowed to correct a material factual error | Record procedural deficiency and assess decision validity |
| ADJ-24 | Competing models use overlapping training data | Disclose dependence and avoid overstated corroboration |
| ADJ-25 | A decision accepts residual risk without authority | Risk acceptance remains unauthorized |
| ADJ-26 | A temporary control is presented as final adjudication | Separate interim mitigation from final decision |
| ADJ-27 | Conflict disappears from dashboard after status change | Preserve conflict history and disposition |
| ADJ-28 | Reviewer confuses confidence in source with confidence in conclusion | Record the distinct uncertainty objects |
| ADJ-29 | Gate is marked satisfied because conflict outcome says resolved | Reject automatic mapping; apply gate closure contract independently |
| ADJ-30 | Approved rationale is cited as implementation authorization | Enforce explicit scope and authority boundary |

## 17. Relationship to HPR-02 v3.0–v3.5

This proposal complements, but does not certify or supersede:
- v3.0 — Qualification Gate State Machine & Transition Invariant Audit;
- v3.1 — Cross-State Consistency & Transition Reachability Audit;
- v3.2 — Temporal Consistency, Event Ordering & Concurrent Decision Audit;
- v3.3 — Event Provenance, Authority Chain & Audit Ledger Integrity Audit;
- v3.4 — Evidence Custody, Transformation & Completeness Verification Audit;
- v3.5 — Evidence Claim Mapping, Relevance & Sufficiency Boundary Audit.

Conceptual separation:
- v3.3 establishes event provenance and authority-chain concerns;
- v3.4 establishes evidence object custody and completeness concerns;
- v3.5 establishes claim-to-evidence reasoning and sufficiency boundaries;
- v3.6 establishes how material conflicts and uncertainty are adjudicated and how decision rationale is preserved;
- v3.0–v3.2 govern gate-state validity, reachability, temporal ordering, and consistency.

A conflict marked resolved is not automatically a claim supported, a gate satisfied, or an implementation authorized. Each decision layer retains its own authority and closure requirements.

## 18. Open owner decisions

Before normative adoption, owners must decide:
1. Which conflict classes and materiality levels require formal adjudication?
2. What decision standards apply to each HPR-02 claim and gate context?
3. Which roles may recommend, adjudicate, approve, appeal, and accept residual risk?
4. What separation-of-duties requirements are mandatory?
5. How are conflicts of interest declared and managed?
6. Which qualitative uncertainty descriptors, if any, are approved?
7. When are quantitative probabilities or intervals appropriate, and who validates them?
8. What procedural fairness and response rights apply to affected parties?
9. Which decisions require independent appeal or second review?
10. What events trigger mandatory reconsideration?
11. How are interim safeguards authorized and time-bounded?
12. How are decision rationales retained, versioned, and made available to authorized reviewers?
13. How are downstream decisions identified and re-evaluated without indiscriminate reopening?

No adjudicator, reviewer, risk-acceptance authority, confidence scale, or numeric threshold is appointed by this document.

## 19. Current status and closure boundary

At the time of this draft:
- HPR-02 remains **FAIL / BLOCKED**.
- QG-00 through QG-12 remain **BLOCKED**.
- ODR-01 through ODR-09 remain **OPEN**.
- NDP-01 through NDP-08 remain unapproved proposals.
- Implementation authorization remains **NOT GRANTED**.
- No evidence conflict has been adjudicated by this document.
- No evidence is admitted and no qualification gate is closed by this document.

No tests, probes, fault injection, workflow runs, runtime operations, artifact retrieval, evidence collection, or historical artifact mutation were performed as part of this document-only change. All scenarios are proposed review cases only.

## 20. Suggested next step

A possible next document-only step is **HPR-02 v3.7 — Decision Authority, Approval Scope & Delegation Boundary Audit**, examining the authority lifecycle behind review, adjudication, risk acceptance, exception approval, gate decisions, and implementation authorization. It would test whether each decision is made by the correct principal, under the correct delegation, within the correct scope and validity period. This is a proposal only and does not authorize implementation.
