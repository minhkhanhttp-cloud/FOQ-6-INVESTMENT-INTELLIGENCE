# HPR-02 v3.5 — Evidence Claim Mapping, Relevance & Sufficiency Boundary Audit

- **Document status:** DRAFT — NON-NORMATIVE; proposed audit contract only.
- **Assessment status:** HPR-02 remains **FAIL / BLOCKED**.
- **Gate status:** QG-00 through QG-12 remain **BLOCKED**.
- **Implementation authorization:** NOT GRANTED.
- **Scope:** Document-only analysis; no implementation, evidence admission, gate closure, or certification.

## 1. Purpose

HPR-02 v3.4 proposed controls for evidence identity, custody, transformation lineage, completeness, review snapshots, export, retention, and disposal. Those controls address whether an evidence object can be traced and whether its declared scope is complete. They do not establish what the evidence proves.

This v3.5 proposal examines the reasoning boundary between evidence and claims. Its central question is:

**For each claim, can an independent reviewer identify the exact evidence relied upon, understand the inference connecting that evidence to the claim, assess contrary or missing evidence, and determine whether the conclusion is limited to what the evidence actually supports?**

Evidence integrity, provenance, completeness, relevance, reliability, and sufficiency are distinct dimensions. A successful result in one dimension must not be used as a substitute for another.

## 2. Scope and non-goals

This document proposes a claim-to-evidence reasoning model, relevance and sufficiency distinctions, contradiction handling, inference boundaries, and review requirements.

It does not:
- decide the truth of any historical or current HPR-02 claim;
- retrospectively reassess, alter, or reinterpret Runs #2–#5;
- admit evidence or satisfy any qualification gate;
- create a legal standard of admissibility or replace expert/legal judgment;
- implement claim graphs, scoring, automated reasoning, schemas, validators, or runtime controls;
- change workflows, permissions, branch protection, deployment, or repository settings;
- run tests, probes, fault injection, workflow dispatches, evidence collection, or external verification;
- grant authority to make decisions or change existing statuses.

All concepts are proposed for owner review. No current system capability is asserted.

## 3. Core terminology

- **Claim:** a proposition asserted for a defined purpose, scope, subject, and time.
- **Subclaim:** a proposition that contributes to a larger claim but is not necessarily sufficient on its own.
- **Evidence item:** an identifiable source object or derivative referenced in support of a claim.
- **Evidence assertion:** a specific observation, statement, measurement, or record extracted from an evidence item.
- **Inference:** the stated reasoning that connects one or more evidence assertions to a claim.
- **Assumption:** a proposition temporarily accepted for analysis but not established by the evidence set.
- **Warrant:** the rule, domain principle, causal model, or reasoning premise used to justify an inference.
- **Qualifier:** a limitation on scope, confidence, time, population, or applicability.
- **Counterevidence:** evidence that weakens, contradicts, narrows, or provides an alternative explanation for a claim.
- **Evidence gap:** missing, unavailable, uncollected, inaccessible, or unverified information relevant to a claim.
- **Review conclusion:** a bounded assessment of support, not a declaration of universal truth.

The claim itself must be represented separately from the evidence items and the reasoning applied to them. A file attached to a claim is not, by that fact alone, proof of the claim.

## 4. Claim specification and decomposition

A reviewable claim SHOULD identify:
1. proposition asserted;
2. subject/entity and relevant identifiers;
3. time period or point in time;
4. geographic, organizational, system, or population scope where relevant;
5. conditions and definitions used;
6. whether the proposition is descriptive, causal, predictive, normative, or interpretive;
7. materiality and intended decision use;
8. known dependencies, assumptions, and exclusions.

Compound claims should be decomposed into atomic subclaims where separate evidence may support or contradict different parts. Decomposition must preserve the original meaning and not remove inconvenient qualifiers.

A claim that cannot be stated with sufficient precision should be marked ambiguous or not yet reviewable. Reviewers must not silently choose a convenient interpretation.

### 4.1 Claim types and inference constraints

Different claim types require different reasoning:

- **Descriptive:** asserts that an event, state, or record exists or existed.
- **Temporal:** asserts when something occurred or was effective.
- **Causal:** asserts that one factor caused or materially contributed to another.
- **Comparative:** asserts a difference, ranking, or relationship between defined subjects.
- **Predictive:** asserts a future outcome or probability.
- **Normative:** asserts that an action or state complies with a rule or requirement.
- **Interpretive:** asserts meaning, intent, or significance based on context.

Evidence sufficient for a descriptive claim may be insufficient for a causal or normative claim. A record that an action occurred does not, without additional evidence and a valid warrant, establish why it occurred, whether it was authorized, or whether it complied with a requirement.

## 5. Claim-to-evidence mapping

Each material claim SHOULD have an explicit mapping to:
- the evidence item and exact instance/version;
- the precise assertion or excerpt relied upon;
- source and provenance reference;
- relevant page, record, field, timestamp, or bounded location;
- whether the item supports, contradicts, qualifies, or is neutral to the claim;
- the inference and warrant;
- assumptions and qualifiers;
- reviewer and review snapshot.

Mappings must be many-to-many capable: one item may support several claims, and one claim may depend on several items. The mapping must not imply that an entire file supports a claim when only a narrow excerpt or field is relevant.

A mapping must also preserve negative and neutral findings where material. Unmapped evidence that may affect the conclusion should not be silently ignored.

### 5.1 Direct and indirect support

- **Direct support:** the evidence assertion itself records or demonstrates the proposition within a clearly bounded scope.
- **Indirect support:** the proposition depends on an inference, model, assumption, or chain of intermediate propositions.
- **Contextual support:** the evidence helps interpret another item but does not independently establish the claim.
- **Corroborative support:** an independent source or method increases confidence in an assertion, subject to dependency analysis.
- **Contrary evidence:** the item challenges or narrows the proposition or its warrant.
- **Neutral evidence:** the item has no identified material bearing on the claim.

These labels describe the relationship, not an automatic weight or outcome.

## 6. Relevance

Relevance asks whether an evidence assertion has a rational and material bearing on the specific claim under review.

A relevance assessment SHOULD identify:
- the claim element to which the item relates;
- the connection between the assertion and that element;
- temporal and contextual fit;
- population or subject match;
- whether the item is direct, indirect, contextual, or merely background;
- whether the connection depends on an unstated assumption.

An item can be authentic and complete but irrelevant. An item can be relevant to one subclaim and irrelevant to another. A source's general reputation does not make every item from that source relevant to every claim.

Reviewers should avoid relevance inflation: proximity, correlation, shared terminology, chronology, or common ownership do not automatically establish a material connection.

## 7. Reliability and source limitations

Reliability concerns how much confidence may reasonably be placed in an evidence assertion for the intended use.

Assessment factors may include:
- source competence and authority for the particular subject;
- first-hand versus second-hand knowledge;
- contemporaneity and record-generation process;
- measurement method, calibration, and error bounds;
- incentives, conflicts, or potential manipulation;
- consistency with independent sources;
- known source-system defects or data-quality limitations;
- transcription, translation, OCR, sampling, and transformation risks;
- uncertainty and missing context.

Reliability is purpose-relative. A source may be reliable for recording that a transaction was entered into a system but not for establishing the underlying economic reality, intent, or legal effect.

Reliability must not be reduced to a universal source ranking. Any source classification must be specific to the claim and use.

## 8. Sufficiency and support strength

Sufficiency asks whether the total relevant evidence, evaluated with its limitations and counterevidence, supports the claim to the degree required for the intended decision.

Sufficiency is not the same as:
- number of attached files;
- number of supporting citations;
- completeness of a package;
- absence of detected contradictions;
- a high integrity or provenance score;
- a reviewer confidence label without reasons.

A sufficiency conclusion SHOULD identify:
1. the decision standard or threshold being applied;
2. material claim elements and their evidence coverage;
3. strength and independence of supporting evidence;
4. counterevidence and alternative explanations;
5. assumptions and unresolved gaps;
6. sensitivity of the conclusion to disputed evidence or assumptions;
7. limits on the conclusion and residual uncertainty.

If no approved decision standard exists, the reviewer must not invent one. The outcome should remain qualified or unresolved pending owner direction.

## 9. Contradictory evidence and competing explanations

Contradictory evidence must be represented explicitly rather than removed, overwritten, or hidden by a single aggregate conclusion.

The review should:
- identify the exact propositions in conflict;
- determine whether the items concern the same subject, time, scope, and definitions;
- check whether the apparent contradiction is caused by version, timezone, measurement, or transformation differences;
- assess source independence and possible common-origin dependencies;
- consider whether both items can be true under different conditions;
- record alternative explanations and what evidence would discriminate between them;
- state why one interpretation is preferred, if a decision is authorized;
- preserve unresolved conflict where evidence does not justify resolution.

A conflict is not resolved merely because one item is newer, has a higher-level signature, appears in a more formal document, or is repeated by several sources that all derive from the same origin.

## 10. Absence, negative evidence, and missing evidence

Absence of a record is meaningful only where the source process would reasonably be expected to create, preserve, and expose that record under the relevant conditions.

A negative inference SHOULD document:
- the system or population searched;
- search terms, filters, and time boundaries;
- expected record-generation behavior;
- retention and deletion characteristics;
- access limitations and known outages;
- completeness of the search and verification method;
- alternative explanations for non-observation.

“Not found” must not be rewritten as “did not happen” unless the search design and source behavior justify that inference.

Missing evidence should be classified, where known, as not collected, unavailable, inaccessible, destroyed under policy, not retained, not applicable, or not yet verified. Unknown causes remain unknown.

## 11. Independence, corroboration, and double counting

Multiple documents do not necessarily constitute multiple independent sources. They may quote the same original, use the same database, share a common author, or derive from one upstream dataset.

A corroboration assessment SHOULD identify:
- common-source and common-method dependencies;
- copied or syndicated content;
- shared measurement instruments or data pipelines;
- common incentives or coordinated reporting;
- temporal and organizational relationships;
- whether each source adds genuinely independent information.

Dependent evidence must not be counted as independent corroboration. Repetition can increase visibility without increasing evidential independence.

## 12. Causal and predictive inference boundary

Causal claims require more than temporal sequence or correlation. The review should identify the causal model, plausible confounders, alternative causes, mechanism evidence, counterfactual assumptions, and limits of identification.

Predictive claims should identify:
- forecast horizon and target variable;
- population and conditions of applicability;
- model/data version and evaluation period where relevant;
- uncertainty range or probability interpretation;
- known distribution shifts and structural breaks;
- baseline and competing models where material;
- conditions that would invalidate or require revision of the prediction.

A predictive claim is not converted into a historical fact merely because a forecast was formally approved or recorded. Later outcomes must not be used to rewrite what was knowable at the original decision time without preserving the temporal distinction.

## 13. Claim graph and dependency management

A conceptual claim graph may represent:
- parent claim and atomic subclaims;
- evidence assertions mapped to each subclaim;
- inference edges and warrants;
- assumptions and external dependencies;
- supporting, contradicting, qualifying, and neutral relationships;
- review decisions and snapshots.

The graph is a reasoning aid, not proof. Cycles, circular support, unsupported intermediate claims, and hidden assumptions must be identified.

A parent claim cannot be treated as established if a mandatory subclaim is unsupported or unresolved under the applicable decision standard. Optional subclaims must be explicitly marked as non-essential rather than silently omitted.

Changes to an evidence item, mapping, warrant, assumption, or subclaim should trigger an impact assessment for dependent claims and decisions. Historical review snapshots must remain reconstructable.

## 14. Review outcomes and uncertainty

Possible conceptual outcomes include:
- **SUPPORTED_WITHIN_SCOPE:** evidence supports the precisely bounded claim under the declared standard.
- **PARTIALLY_SUPPORTED:** only specified elements or narrower scope are supported.
- **NOT_SUPPORTED:** the evidence does not meet the declared support standard.
- **CONTRADICTED:** material evidence supports an incompatible proposition under the declared scope.
- **UNRESOLVED:** material uncertainty, conflict, or missing evidence prevents a defensible conclusion.
- **NOT_ASSESSED:** no authorized substantive review has occurred.
- **NOT_APPLICABLE:** the claim or criterion does not apply, with rationale.

These are proposed review labels, not current HPR-02 states and not substitutes for the qualification gate state machine. They must not be mapped automatically to SATISFIED, NOT_SATISFIED, or CLOSED.

Every outcome should include a reasoned narrative, scope, standard, reviewer authority, evidence snapshot, limitations, and review time. A confidence score alone is insufficient.

## 15. Proposed claim-evaluation invariants

### Claim Definition and Mapping Invariants (CMI)

- **CMI-01 — Claim precision:** every material claim states proposition, subject, scope, and relevant time.
- **CMI-02 — Atomic decomposition:** compound claims are decomposed where evidence supports distinct elements.
- **CMI-03 — Exact reference:** mappings identify exact evidence item, instance/version, and relevant location.
- **CMI-04 — Relationship classification:** each material mapping states support, contradiction, qualification, or neutrality.
- **CMI-05 — Inference transparency:** indirect support identifies its inference and warrant.
- **CMI-06 — Assumption visibility:** material assumptions are explicit and are not represented as evidence.
- **CMI-07 — Scope consistency:** evidence scope and claim scope are compared; overgeneralization is prohibited.
- **CMI-08 — Dependency visibility:** parent claims identify mandatory subclaims and external dependencies.

### Relevance, Reliability and Sufficiency Invariants (RSI)

- **RSI-01 — Relevance is claim-specific:** relevance is assessed against a particular claim element.
- **RSI-02 — Reliability is purpose-relative:** source reliability is evaluated for the actual assertion and use.
- **RSI-03 — Sufficiency is aggregate:** sufficiency considers the whole relevant evidence set, limitations, and counterevidence.
- **RSI-04 — No proxy substitution:** file count, signatures, hashes, or completeness labels cannot substitute for sufficiency.
- **RSI-05 — Standard declared:** the support threshold is stated or the conclusion remains qualified.
- **RSI-06 — Alternative explanations:** material plausible alternatives are considered.
- **RSI-07 — Independence assessed:** dependent sources are not double-counted as independent corroboration.
- **RSI-08 — Uncertainty bounded:** conclusions state residual uncertainty and scope limits.

### Contradiction and Inference Invariants (CII)

- **CII-01 — Conflict preservation:** material contradictory evidence is retained in the review record.
- **CII-02 — Like-for-like comparison:** conflicts are checked for subject, time, scope, units, definitions, and version alignment.
- **CII-03 — No recency shortcut:** newer evidence is not automatically treated as superior.
- **CII-04 — Negative inference discipline:** absence supports non-occurrence only where source behavior and search completeness justify it.
- **CII-05 — Causal restraint:** correlation or sequence alone does not establish causation.
- **CII-06 — Prediction boundary:** forecasts remain time-bounded and probabilistic where appropriate.
- **CII-07 — Circularity detection:** claims cannot substantiate themselves through circular dependency.
- **CII-08 — Change impact:** material changes to evidence or reasoning trigger dependent-claim review.

## 16. Adversarial review scenarios

These are design-time review cases only; they have not been executed.

| ID | Scenario | Required safe treatment |
|---|---|---|
| CLM-01 | A complete, hash-verified file is attached to an unrelated claim | Reject relevance-by-attachment assumption |
| CLM-02 | One excerpt supports a narrow claim but is used for a broader population | Limit conclusion to supported scope |
| CLM-03 | A record proves an action occurred but not who authorized it | Separate occurrence from authorization |
| CLM-04 | A timestamp is used to infer motive | Do not infer intent from chronology alone |
| CLM-05 | Several reports all copy one original source | Identify common origin; do not count as independent corroboration |
| CLM-06 | Two sources conflict because they use different timezones | Normalize temporal basis before assessing conflict |
| CLM-07 | A newer record conflicts with an earlier contemporaneous record | Assess source process and context; no automatic recency preference |
| CLM-08 | A search finds no record, but retention is short or unknown | Treat negative inference as unresolved or qualified |
| CLM-09 | A missing record is described as proof that an event never occurred | Require evidence of expected record creation and search completeness |
| CLM-10 | A source is authoritative for system logging but not underlying truth | Limit reliability to the source's demonstrated competence |
| CLM-11 | A causal conclusion relies only on correlation | Require causal warrant and alternative-cause analysis |
| CLM-12 | A forecast is later presented as if it were a verified historical fact | Preserve forecast status and temporal context |
| CLM-13 | A parent claim depends on an unsupported subclaim | Parent cannot be treated as supported |
| CLM-14 | Two claims support each other in a circular loop | Flag circular reasoning; require independent grounding |
| CLM-15 | Contradictory evidence is omitted from the review package | Reopen assessment of completeness and conclusion integrity |
| CLM-16 | Reviewer chooses a convenient interpretation of an ambiguous claim | Mark claim ambiguous pending clarification |
| CLM-17 | A large number of weak sources is used to imply sufficiency | Assess quality, independence, and inference rather than count |
| CLM-18 | A signed document is treated as proof that every statement is true | Separate signer identity/integrity from statement accuracy |
| CLM-19 | An item is relevant but unreliable for the asserted measurement | Qualify or exclude the assertion for that use |
| CLM-20 | Evidence supports one subclaim but contradicts another | Record differentiated subclaim outcomes |
| CLM-21 | A redacted derivative removes a qualifier that narrows the claim | Assess parent and redaction impact; do not overstate support |
| CLM-22 | A model output is treated as direct observation | Identify model-derived inference and limitations |
| CLM-23 | A claim is generalized beyond the sampled period | Limit conclusion to temporal coverage |
| CLM-24 | A source's silence is treated as endorsement | Do not infer agreement without a justified mechanism |
| CLM-25 | A reviewer changes the support threshold after seeing the evidence | Require predeclared or independently authorized standard |
| CLM-26 | A material evidence version changes after the review | Preserve old snapshot and reassess dependent claims |
| CLM-27 | A disputed assumption is hidden inside a warrant | Surface assumption and evaluate sensitivity |
| CLM-28 | A conclusion is reported without counterevidence or uncertainty | Treat rationale as incomplete |
| CLM-29 | A claim outcome label is mapped directly to a gate state | Reject automatic state transition |
| CLM-30 | A formally approved conclusion is used to claim implementation authorization | Preserve authority boundaries; approval scope must be explicit |

## 17. Relationship to v3.0–v3.4

This proposal is intended to complement, not certify or supersede:
- v3.0 — Qualification Gate State Machine & Transition Invariant Audit;
- v3.1 — Cross-State Consistency & Transition Reachability Audit;
- v3.2 — Temporal Consistency, Event Ordering & Concurrent Decision Audit;
- v3.3 — Event Provenance, Authority Chain & Audit Ledger Integrity Audit;
- v3.4 — Evidence Custody, Transformation & Completeness Verification Audit.

Conceptual separation:
- v3.3 addresses event origin, authority, acceptance, and ledger provenance;
- v3.4 addresses evidence object custody, lineage, and bounded completeness;
- v3.5 addresses the reasoning relationship between evidence assertions and claims;
- v3.0–v3.2 address gate states, reachability, event ordering, and consistency.

No layer can substitute for another. A claim may be well-mapped but rely on unreliable evidence; evidence may be complete but irrelevant; a relevant and reliable item may still be insufficient; and a well-supported claim does not itself authorize a gate transition.

## 18. Open owner decisions

Before normative adoption, owners must decide:
1. What claim types and levels of decomposition are required for each HPR-02 decision?
2. Which support standards apply to each decision class?
3. Who may define or change those standards, and when?
4. What constitutes a material contradiction requiring escalation?
5. How are source independence and common-origin dependencies assessed?
6. Which assumptions require explicit owner approval?
7. What evidence is required for causal or predictive claims?
8. How are uncertainty and confidence expressed without creating false precision?
9. Which claim outcomes are permitted, and how do they relate to existing gate states without automatic mapping?
10. Who adjudicates unresolved conflicts and appeals?
11. What change threshold triggers re-review of dependent claims?
12. How are expert judgments, translations, and model-derived assertions reviewed?

No numeric weights, scoring formula, universal confidence threshold, or automatic decision rule is assumed.

## 19. Current status and closure boundary

At the time of this draft:
- HPR-02 remains **FAIL / BLOCKED**.
- QG-00 through QG-12 remain **BLOCKED**.
- ODR-01 through ODR-09 remain **OPEN**.
- NDP-01 through NDP-08 remain unapproved proposals.
- Implementation authorization remains **NOT GRANTED**.
- No evidence is admitted and no qualification gate is closed by this document.

No tests, probes, fault injection, workflow runs, runtime operations, artifact retrieval, evidence collection, or historical artifact mutation were performed as part of this document-only change. All scenarios are proposed review cases only.

## 20. Suggested next step

A possible next document-only step is **HPR-02 v3.6 — Evidence Conflict Adjudication, Uncertainty & Decision Rationale Audit**, focused on how unresolved conflicts are escalated, how uncertainty is represented without false precision, how adjudication authority is separated from evidence review, and how decision rationales remain reproducible over time. This is a proposal only and does not authorize implementation.
