# HPR-02 v2.7 — Qualification Claim Boundary & Residual Risk Register

**Status:** Proposal for owner review; non-normative; not approved  
**Workstream:** HPR-02  
**Version:** 2.7  
**Predecessor:** v2.6 Normative Decision Dependency Graph & Cycle-Break Analysis  
**Baseline main SHA at branch creation:** `54528cc62e63746c294f1ddd9631a57ecf3d7aae`

## 1. Purpose

This document establishes a conservative boundary around statements that may be made about HPR-02 evidence and qualification. It separates:

1. claims reported within a narrowly bounded test scope;
2. claims reported by a platform or tool but not independently corroborated;
3. claims supported only for exact bytes or metadata actually inspected;
4. claims for which evidence is absent, incomplete, conflicted, or not authoritative;
5. claims explicitly outside the current demonstrated scope; and
6. residual risks that remain even if pending normative decisions are later resolved.

The governing rule is **claim strength must not exceed evidence strength**. A successful workflow, a passing bounded correlation trial, a digest, or a proposed contract must not be promoted into a broader claim without the additional evidence and authority required for that claim.

This is a documentation and review artifact only. It does not change schemas, validators, runtime behavior, workflows, fixtures, installers, updaters, uninstallers, cleanup behavior, or qualification criteria.

## 2. Governance and status boundary

The following status is carried forward as the working baseline and is not changed by this document:

- HPR-02 overall: **FAIL / BLOCKED**.
- ODR-01 through ODR-09: open proposals; none approved.
- NDP-01 through NDP-08: open proposals; none approved.
- PRs #93–#99: independent Draft PRs; this document neither modifies nor merges them.
- Owner identity, decision authority, and authoritative approval channel: not established.
- Independent external observer (E5): not established.
- Reviewer independence and a reproducible reviewer package: not established.
- Complete authoritative obligation inventory: not established.
- Complete preservation proof chain: not established.
- Durability under named failure models: not established.
- Finalization/post-finalization telemetry policy: conflicted and requires an owner decision.

This document does not itself accept any risk, approve any decision, satisfy any evidence gate, or authorize any activity.

## 3. Claim classification vocabulary

Classification is claim-specific. A single artifact may support one narrow claim while being insufficient for another.

| Class | Meaning | Permitted interpretation |
|---|---|---|
| `BOUNDED-REPORTED` | A result is reported for a defined, limited test scope. | Report the result together with its exact scope and limitations. |
| `PLATFORM-ATTESTED` | A platform reports a status or metadata value. | Attribute the statement to that platform; do not imply independent observation. |
| `BYTE-INTEGRITY-VERIFIED` | A digest or equivalent check matches the exact bytes actually inspected. | Support byte identity/integrity for those bytes only, subject to the digest and retrieval record. |
| `INDEPENDENTLY-CORROBORATED` | An independent source corroborates the claim under a defined independence model. | Not currently established for the material HPR-02 claims. |
| `NORMATIVELY-ACCEPTED` | An authorized owner has approved the applicable normative decision. | Not currently established for ODR/NDP decisions. |
| `UNSUPPORTED` | Required evidence is absent or inadequate. | Do not state as fact or use to pass a gate. |
| `OUT-OF-SCOPE` | The claim exceeds the demonstrated test or evidence scope. | Explicitly state that it has not been demonstrated. |
| `CONFLICTED` | Applicable proposals or records contain unresolved contradictions. | Do not choose a preferred interpretation by implication. |
| `BLOCKED` | A required prerequisite, authority, evidence item, or decision is unresolved. | Keep the dependent claim or gate blocked. |

These labels are not a maturity ladder. In particular, `PLATFORM-ATTESTED` is not automatically stronger than `BOUNDED-REPORTED`, and byte integrity does not establish provenance, truth, completeness, or semantic validity.

## 4. Evidence and trust-domain model

For every future claim, the reviewer package should identify:

- exact claim identifier and wording;
- exact artifact, run, event, record, or byte range relied upon;
- source system and source authority;
- retrieval time and immutable reference where available;
- digest algorithm and digest value where applicable;
- execution environment and scope;
- trust domain shared by producer, observer, collector, and verifier;
- independence assumptions and common-mode failure risks;
- exclusions, known defects, and unresolved decisions;
- reviewer identity, role, independence basis, and review record;
- the gate or decision to which the evidence is relevant.

A digest can show that two byte sequences match. It cannot, by itself, show who produced the bytes, whether the source was authoritative, whether the bytes describe the real event, whether the inventory is complete, or whether the event satisfies a normative requirement.

A platform status is evidence of what the platform reported. It is not automatically independent evidence of the underlying system property.

## 5. Current qualification claim register

### CBR-01 — Runs #2 and #3 workflow status

- **Classification:** `PLATFORM-ATTESTED`.
- **Permissible statement:** The hosted workflow records for Runs #2 and #3 reported workflow-job success; the associated evidence manifests were BLOCKED with 0/9 obligations represented as satisfied.
- **Prohibited overclaim:** “Runs #2 and #3 passed HPR-02”, “all evidence was collected”, or “the qualification gates passed”.
- **Source / authority:** Hosted workflow status and associated manifest records; platform-reported status.
- **Trust domain:** Hosted workflow/platform domain. No independent external corroboration is established here.
- **Scope and limitation:** Workflow job completion is distinct from evidence-manifest completeness and qualification.
- **Gap / gate:** A complete authoritative obligation inventory and admissible evidence for each obligation remain unestablished. HPR-02 remains blocked.

### CBR-02 — Run #4 probe outputs and correlation failure

- **Classification:** `BOUNDED-REPORTED` for the reported outputs; `UNSUPPORTED` for a successful correlation claim.
- **Permissible statement:** Run #4 reportedly produced nine probe outputs marked CALL-IN-FLIGHT, while correlation checks failed because the checks used stale pre-reply field names.
- **Prohibited overclaim:** “Run #4 validated the correlation contract” or “Run #4 independently proved the in-flight state”.
- **Source / authority:** Run #4 probe outputs and correlation-check results as previously reported.
- **Trust domain:** Shared hosted-runner/probe/inventory environment; independent observation not established.
- **Scope and limitation:** Output labels alone do not repair failed correlation checks.
- **Gap / gate:** Corrected correlation evidence is relevant to the narrow correlation claim only; it does not establish durability, production recovery, or independent observation.

### CBR-03 — Run #5 corrected bounded correlation trials

- **Classification:** `BOUNDED-REPORTED`.
- **Permissible statement:** Run #5 reportedly passed 9 of 9 trials against the corrected bounded CALL-IN-FLIGHT correlation contract in a synthetic hosted-Linux FUSE scope.
- **Prohibited overclaim:** “9/9 proves production correctness”, “the system is durable”, “power-loss recovery is proven”, “an independent observer verified the result”, or “HPR-02 passed”.
- **Source / authority:** Run #5 trial outputs and correlation results as previously reported.
- **Trust domain:** Runner, probe, and inventory tools shared the hosted runner trust domain; no independent external observer is established.
- **Scope and limitation:** The result is limited to the stated synthetic hosted-Linux FUSE test scope and the corrected correlation contract.
- **Gap / gate:** Separate evidence is required for each broader system property. This result does not close the overall qualification gate.

### CBR-04 — Byte integrity of exact inspected bytes

- **Classification:** `BYTE-INTEGRITY-VERIFIED` only where an actual digest/platform metadata record exists and was checked; otherwise `UNSUPPORTED`.
- **Permissible statement:** “The digest matched the exact bytes inspected” only when the exact artifact, digest algorithm, digest value, and inspection record are available.
- **Prohibited overclaim:** “The artifact is authentic”, “the event occurred”, “the evidence is complete”, or “the semantic claim is true” based on a digest alone.
- **Source / authority:** Exact retrieved bytes and corresponding digest/platform metadata, if present.
- **Trust domain:** Depends on the retrieval and digest-generation path; independence must be assessed rather than assumed.
- **Scope and limitation:** Byte identity is narrower than provenance, semantic correctness, completeness, and normative acceptance.
- **Gap / gate:** Provenance, authority, scope, and semantic verification require separate evidence.

### CBR-05 — Independent external observer (E5)

- **Classification:** `UNSUPPORTED` / `BLOCKED`.
- **Permissible statement:** An independent external observer satisfying the required E5 independence model has not been identified or established.
- **Prohibited overclaim:** “E5 independently verified the evidence” or any equivalent statement.
- **Source / authority:** Current qualification record and trust-domain analysis.
- **Trust domain:** Existing runner, probe, and inventory components share a hosted trust domain.
- **Scope and limitation:** Different tools or processes within one trust domain do not automatically constitute independent observers.
- **Gap / gate:** Independence criteria, observer authority, observation method, and evidence chain require owner-approved definition and separately authorized work. No procurement or evidence collection is authorized by this document.

### CBR-06 — Reviewer independence and reproducible review package

- **Classification:** `UNSUPPORTED` / `BLOCKED`.
- **Permissible statement:** Reviewer independence and a reproducible reviewer package are not established.
- **Prohibited overclaim:** “Independently reviewed”, “reproducibly audited”, or “reviewer sign-off complete”.
- **Source / authority:** Current governance and evidence-readiness record.
- **Trust domain:** No verified independent reviewer arrangement or reproducible package has been established.
- **Scope and limitation:** A document prepared for review is not proof that independent review occurred.
- **Gap / gate:** Verified reviewer authority, independence basis, exact package manifest, reproduction instructions, and review outcome are required.

### CBR-07 — Complete authoritative obligation inventory

- **Classification:** `UNSUPPORTED` / `BLOCKED`.
- **Permissible statement:** A complete authoritative obligation inventory, including a justified empty-inventory case if applicable, is not established.
- **Prohibited overclaim:** “All obligations are covered”, “zero obligations means zero tests”, or “the inventory is complete” without authoritative proof.
- **Source / authority:** Current obligation/evidence manifests and unresolved ODR-06/NDP-01/NDP-02 decisions.
- **Trust domain:** Inventory-generation and validation authority remains unresolved.
- **Scope and limitation:** A manifest containing 0/9 satisfied obligations is not evidence that no obligations exist.
- **Gap / gate:** Authoritative inventory ownership, completeness rules, identity/cardinality semantics, and traceability to tests and decisions must be resolved.

### CBR-08 — Preservation proof chain

- **Classification:** `UNSUPPORTED` / `BLOCKED`.
- **Permissible statement:** The end-to-end preservation proof chain is incomplete or not established.
- **Prohibited overclaim:** “All artifacts were preserved”, “cleanup was safe”, or “preservation was proven” without a complete, applicable proof chain.
- **Source / authority:** Current HPR-02 lifecycle records and unresolved ODR-01/ODR-08/ODR-09 and NDP-04/NDP-05 semantics.
- **Trust domain:** Source authority, event identity, observer independence, and proof applicability remain unresolved.
- **Scope and limitation:** Existence of an artifact or a digest does not prove the lifecycle event or its preservation semantics.
- **Gap / gate:** The owner must resolve event-vs-proof semantics, applicability, immutable artifact identity, cleanup disposition, and required evidence links.

### CBR-09 — Durability under named failure models

- **Classification:** `OUT-OF-SCOPE` / `UNSUPPORTED` / `BLOCKED`.
- **Permissible statement:** Durability under power loss, kernel-internal interruption, production recovery, or other named failure models has not been established by the bounded Run #5 result.
- **Prohibited overclaim:** “Power-loss durable”, “crash-safe”, “production recovery proven”, or “durability qualified”.
- **Source / authority:** Run #5 bounded test scope and unresolved ODR-02/NDP-06.
- **Trust domain:** Synthetic hosted environment; no independent production observation established.
- **Scope and limitation:** A synthetic FUSE correlation test is not a substitute for a failure-model-specific durability test.
- **Gap / gate:** Failure models, durability tiers, acceptance criteria, and separately authorized evidence plans must be defined before any such claim is considered.

### CBR-10 — Finalization and post-finalization telemetry policy

- **Classification:** `CONFLICTED` / `BLOCKED`.
- **Permissible statement:** The current proposal set contains unresolved finalization/telemetry conflict requiring an authorized owner decision.
- **Prohibited overclaim:** “The finalization policy is settled” or silently applying one proposal as the accepted rule.
- **Source / authority:** Existing proposal records: PR #72 prohibits all same-run events after FINALIZED; PR #71 prohibits later dispositive events; PR #75 permits non-dispositive telemetry outside the finalized package.
- **Trust domain:** Normative proposal set; no authoritative resolution.
- **Scope and limitation:** These statements are not to be reconciled by implementation inference or by this register.
- **Gap / gate:** ODR-07 requires an explicit owner decision defining event classes, package boundary, timing, and treatment of telemetry.

### CBR-11 — HPR-02 overall qualification

- **Classification:** `BLOCKED`; current outcome remains `FAIL / BLOCKED`.
- **Permissible statement:** HPR-02 is not qualified; the current qualification status is FAIL / BLOCKED pending normative decisions, authoritative evidence, independent verification, and closure of applicable gates.
- **Prohibited overclaim:** “HPR-02 passed”, “fully qualified”, “production ready”, or “all lifecycle invariants are proven”.
- **Source / authority:** Combined HPR-02 status, ODR/NDP proposal status, evidence gaps, and unresolved governance.
- **Trust domain:** This is a status synthesis, not a new independent verification result.
- **Scope and limitation:** No single bounded run or documentation PR changes the overall status.
- **Gap / gate:** All applicable normative, evidence, independence, reviewer, and closure gates must be satisfied under an authorized decision process.

## 6. Residual risk register

Likelihood and impact are qualitative only. No numeric probabilities are assigned because no defensible probability model is available.

| Risk ID | Residual risk | Likelihood | Impact | Current control / limitation | Required disposition |
|---|---|---|---|---|---|
| RR-01 | Common-mode failure across runner, probe, and inventory tools masks an incorrect observation. | Unknown | Critical | Shared hosted trust domain is disclosed; independence is not claimed. | Define and approve independence model; obtain separately authorized corroboration before relying on E5 claims. |
| RR-02 | Workflow success is mistaken for evidence completeness or qualification. | Medium | High | Claim wording separates platform status from manifest status. | Preserve explicit status separation in all reports and gates. |
| RR-03 | Bounded synthetic correlation result is generalized to production or durability. | Medium | Critical | Run #5 scope and prohibited wording are explicit. | Require failure-model-specific evidence and scope-limited acceptance. |
| RR-04 | Obligation inventory is incomplete or its zero state is misinterpreted. | Unknown | Critical | ODR-06/NDP-01/NDP-02 remain unresolved. | Establish authoritative inventory and completeness proof before coverage claims. |
| RR-05 | Artifact integrity is mistaken for provenance or semantic truth. | Medium | High | Digest claim is restricted to exact bytes. | Require source authority, provenance, semantic verification, and applicability evidence. |
| RR-06 | Preservation or cleanup semantics are inferred from incomplete lifecycle records. | Unknown | Critical | ODR-01/08/09 and NDP-04/NDP-05 unresolved. | Resolve normative semantics and prove the complete lifecycle chain. |
| RR-07 | Conflicting finalization/telemetry rules produce inconsistent acceptance decisions. | High | High | ODR-07 is explicitly conflicted. | Obtain explicit owner resolution before dependent policy or gate is treated as settled. |
| RR-08 | Reviewer lacks independence or cannot reproduce the review package. | Unknown | High | Independence and reproducible package are not established. | Verify reviewer authority, independence, package completeness, and review record. |
| RR-09 | Durability claims omit relevant failure modes. | Unknown | Critical | ODR-02/NDP-06 unresolved; current test scope is insufficient. | Define failure-model coverage and prohibit extrapolation beyond tested models. |
| RR-10 | Deferred decisions silently become defaults through implementation or documentation drift. | Medium | High | Decision dependency and conflict registers remain proposals. | Require explicit decision IDs, owner approval, change traceability, and no silent defaults. |
| RR-11 | Evidence becomes stale, detached from its scope, or loses its source context. | Medium | High | Claim register requires exact references and scope metadata. | Define retention, versioning, retrieval, and revalidation requirements through authorized decisions. |
| RR-12 | Risk acceptance is misused as a substitute for evidence or a qualification pass. | Medium | Critical | This document separates risk acceptance from claim truth and gate satisfaction. | Require owner-signed, bounded risk acceptance; never convert unsupported claims into PASS. |

## 7. Claim wording policy

### 7.1 Preferred wording

Use precise attribution and scope, for example:

- “The hosted workflow reported a successful job execution.”
- “The associated evidence manifest remained BLOCKED (0/9).”
- “Run #5 reportedly passed 9/9 bounded correlation trials in the synthetic hosted-Linux FUSE scope.”
- “The runner, probe, and inventory tools shared the hosted runner trust domain.”
- “Independent external observation has not been established.”
- “Durability under power-loss or production-recovery failure models has not been demonstrated.”
- “HPR-02 remains FAIL / BLOCKED.”

### 7.2 Prohibited wording unless separately proven and authorized

Do not use:

- “HPR-02 passed” or “fully qualified”;
- “production ready” or “production proven”;
- “durable”, “power-loss safe”, or “crash-safe”;
- “independently verified” or “E5 confirmed”;
- “complete evidence” or “all obligations covered”;
- “preservation proven” or “cleanup safe”;
- “finalization policy settled”;
- “reviewer sign-off complete”;
- “all lifecycle invariants proven”.

A disclaimer elsewhere in a report does not cure an overbroad headline or summary claim.

## 8. Claim-specific reclassification gates

A claim may be reclassified only when all requirements relevant to that claim are met and the evidence package is reviewable.

| Claim class transition | Minimum prerequisite |
|---|---|
| `BOUNDED-REPORTED` → stronger bounded claim | Exact run/artifact references, defined scope, reproducible correlation, and documented limitations. |
| `PLATFORM-ATTESTED` → independently corroborated | A separately qualified observer and a documented independence/common-mode analysis. |
| `BYTE-INTEGRITY-VERIFIED` → provenance-supported | Verified source identity, chain of custody, authoritative origin, and retrieval records. |
| `UNSUPPORTED` → supported | Complete claim-specific evidence, applicability mapping, source authority, and review. |
| `CONFLICTED` → normatively accepted | Explicit decision by verified authorized owner through an established approval channel, with decision record and supersession semantics. |
| `BLOCKED` → gate eligible | All prerequisites and dependencies satisfied; evidence independently reviewed where required; no unresolved conflict affecting the gate. |

Reclassification must be claim-specific. Satisfying one row does not automatically reclassify neighboring claims or the overall HPR-02 result.

## 9. Residual risk acceptance requirements

Risk acceptance, if later authorized, must be explicit and recorded by a verified owner. Each accepted risk record must include:

1. stable risk identifier and exact risk statement;
2. affected claims, requirements, artifacts, and qualification gates;
3. evidence reviewed and known evidence gaps;
4. scope, environment, assumptions, and exclusions;
5. impact and consequence of the residual risk;
6. compensating controls and their limitations;
7. named accountable owner and verified approval authority;
8. approval channel, decision timestamp, and immutable decision reference;
9. expiry date or mandatory review trigger;
10. conditions that revoke or reopen acceptance.

Risk acceptance does **not**:
- make an unsupported claim true;
- convert a conflicted proposal into an approved normative rule;
- establish missing evidence or independent observation;
- waive a mandatory gate unless the authorized normative framework explicitly permits that waiver;
- change HPR-02 from FAIL / BLOCKED to PASS by itself.

No residual risk is accepted by this document.

## 10. Owner review questions

The authorized owner should resolve, through the established approval process:

1. Which claims are mandatory for HPR-02 qualification, and which are informational only?
2. What independence model is required for E5 and for reviewer sign-off?
3. Which failure models and durability tiers are in scope?
4. What constitutes an authoritative and complete obligation inventory?
5. What is the accepted preservation proof chain and cleanup disposition model?
6. Which finalization/telemetry proposal is authoritative, and how are non-dispositive events handled?
7. Which residual risks, if any, may be accepted, by whom, for what period, and under what revocation triggers?
8. What evidence and review package must accompany any future qualification decision?

Until authority and approval channel are verified, these remain questions for owner review, not assumed decisions.

## 11. Non-authorization and change control

This document authorizes none of the following:

- test execution, probes, workflow dispatch, fault injection, or environment changes;
- artifact retrieval, mutation, replacement, deletion, or cleanup;
- external observer procurement or evidence collection;
- schema, validator, runtime, workflow, fixture, installer, updater, uninstaller, or cleanup implementation;
- approval, merge, risk acceptance, or qualification status change.

Any such activity requires separate, explicit authorization under the project's governance and preservation rules.

The document is additive and proposal-only. Existing historical artifacts and PRs #93–#99 must remain untouched. No prior evidence is rewritten or reinterpreted by this register.

## 12. Exit criteria for this documentation step

This v2.7 documentation step is complete only when:

- the claim taxonomy and current claim register are recorded;
- each material claim has permissible and prohibited wording;
- residual risks and their required dispositions are explicit;
- unresolved authority, independence, evidence, and normative conflicts remain visible;
- no claim is promoted beyond its evidence;
- the artifact is presented as a separate Draft PR for review.

Completion of this documentation step does not close HPR-02, approve ODR/NDP, accept residual risk, or authorize implementation.

---

**Current conclusion:** The strongest defensible statement remains that Run #5 reportedly passed 9/9 corrected bounded correlation trials in a synthetic hosted-Linux FUSE scope, within a shared hosted trust domain. The result does not establish independent verification, durability, production recovery, complete preservation, or overall HPR-02 qualification. HPR-02 remains **FAIL / BLOCKED**.
