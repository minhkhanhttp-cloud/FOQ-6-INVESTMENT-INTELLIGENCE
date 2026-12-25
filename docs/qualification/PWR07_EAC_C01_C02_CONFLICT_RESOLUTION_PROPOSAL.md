# PWR-07 — EAC-C01 / EAC-C02 Conflict Resolution Proposal

**Status:** PROPOSED / DESIGN-ONLY / NOT APPROVED  
**Applies to:** Recovered EAC v0.1; all 58 Evidence IDs  
**Source preservation:** The recovered EAC v0.1 transcription is not modified by this proposal.  
**HPR-02 effect:** NONE — no invariant, verdict, baseline, authorization, or runtime behavior is changed.

## 1. Scope and repository basis

This proposal resolves the design questions recorded as EAC-C01 and EAC-C02 in the PWR-07 EAC Validation Matrix.

The following repository artifacts were read from the exact head commits of their respective open Draft PRs:

| Source | PR | Relevant rule |
|---|---:|---|
| HPR-02 v4.0 end-to-end decision/evidence/traceability/closure proof | #114 | §5 separates PASS, FAIL, BLOCKED and UNKNOWN; §10 establishes precedence: established violation → FAIL; mandatory check blocked → BLOCKED; insufficient information → UNKNOWN; PASS only when every mandatory condition is evidenced. |
| HPR-02 v4.3 Normative Audit Oracle | #117 | §4.1–4.3 defines four canonical verdicts, precedence, no inferred PASS, and that a confirmed violation cannot be masked by an unrelated BLOCKED condition. |
| HPR-02 v4.5 Evidence Admissibility, Authority and Temporal Validity | #119 | §9 separates prerequisite missing (BLOCKED), insufficient basis (UNKNOWN), and proven failure; a proven FAIL is not hidden by UNKNOWN; no aggregate PASS while a mandatory condition remains unresolved. |
| HPR-02 v4.7 Recovery/Historical Consistency | #122 | RI-05/RI-24 and §10 preserve UNKNOWN/BLOCKED/FAIL distinctions and prohibit UNKNOWN-to-PASS promotion. |

All four source PRs are open Draft reconstruction artifacts. Their contents provide a design comparison only; they are not treated here as approved normative baselines. Repository presence and semantic consistency do not establish authority or approval.

## 2. EAC-C01 — Separate evidence lifecycle from assessment verdict

### 2.1 Problem

The recovered EAC v0.1 lists evidence lifecycle states such as `SUBMITTED`, `UNDER_REVIEW`, `ACCEPTED`, `REJECTED` and `UNKNOWN`. Its decision flow, however, uses binary YES/NO branches and does not consistently distinguish:

- a demonstrated defect or violation;
- a prerequisite that prevents the assessment from being performed;
- information that is insufficient to determine whether the criterion is met.

This creates a risk that missing information is incorrectly treated as proof of invalidity, or that an unperformed check is incorrectly treated as a successful check.

### 2.2 Proposed two-layer model

Keep the recovered EAC lifecycle vocabulary as the **Evidence Assessment Lifecycle**. Add a separate per-criterion and overall **Assessment Verdict** field using the four HPR-02 verdict values.

| Layer | Field | Values | Meaning |
|---|---|---|---|
| Lifecycle | `status` | Existing EAC v0.1 states | Where the evidence item is in the submission/review lifecycle |
| Criterion result | `criterion_verdict` | `PASS`, `FAIL`, `BLOCKED`, `UNKNOWN` | Result of evaluating one EAC criterion |
| Overall result | `assessment_verdict` | `PASS`, `FAIL`, `BLOCKED`, `UNKNOWN` | Aggregate result across all mandatory criteria |
| Disposition | `decision.status` | Existing EAC lifecycle disposition, subject to approval | Whether the item is accepted, rejected, still under review, or otherwise recorded |

The four verdict values are not lifecycle states and must not be substituted for `SUBMITTED`, `UNDER_REVIEW`, `REVOKED` or `SUPERSEDED`.

### 2.3 Canonical meanings

| Verdict | Use only when | Example in EAC assessment |
|---|---|---|
| `PASS` | Positive, sufficient evidence demonstrates that the criterion is satisfied for the exact scope and relevant time. | A verified source record identifies the Evidence ID uniquely and its identity binding is reproducible. |
| `FAIL` | Available evidence positively establishes a violation or a disqualifying condition. | Two distinct evidence objects are proven to use the same supposedly unique immutable identity; a verified signature is invalid; an approval is proven to have been issued by an unauthorized actor. |
| `BLOCKED` | A mandatory prerequisite or dependency prevents the criterion from being evaluated. The blocker must be identified. | The required authoritative registry or controlled source is inaccessible, so the reviewer cannot execute the required identity or authority check. |
| `UNKNOWN` | The available information is insufficient to determine whether the criterion is satisfied, and the condition is not simply an identified execution prerequisite that blocks the check. | A timestamp exists but its clock source or uncertainty is unknown; the available record does not establish whether the source is authentic. |

**Boundary rules**

1. Missing evidence is not automatically proof of a violation. Record `BLOCKED` when a required prerequisite prevents the check; record `UNKNOWN` when the available basis is insufficient to determine the fact.
2. A failed check is not automatically `FAIL`. Use `FAIL` only when a violation is positively established. If the check could not be completed, use `BLOCKED` or `UNKNOWN`.
3. A confirmed `FAIL` in one mandatory criterion cannot be masked by `BLOCKED` or `UNKNOWN` in another criterion.
4. No `PASS` may be inferred from file existence, a digest alone, expected test results, an unverified approval, a current status lookup, or an assessment that was not executed.
5. Record the factual basis, source reference, scope, relevant time, reviewer and rationale for every non-PASS result.

### 2.4 Overall verdict aggregation

For the complete set of mandatory criteria, use this precedence:

1. If at least one mandatory criterion is `FAIL`, overall `assessment_verdict = FAIL`.
2. Otherwise, if at least one mandatory criterion is `BLOCKED`, overall `assessment_verdict = BLOCKED`.
3. Otherwise, if at least one mandatory criterion is `UNKNOWN`, overall `assessment_verdict = UNKNOWN`.
4. Overall `PASS` is permitted only if every mandatory criterion is `PASS`.

Preserve all criterion-level results even when the overall result is determined by a higher-precedence result. The aggregate verdict must not erase secondary blockers or unknowns.

### 2.5 Mapping verdict to lifecycle disposition

This mapping is proposed and requires EAC owner/authority approval:

| Overall assessment verdict | Proposed lifecycle handling | Rule |
|---|---|---|
| `PASS` | Eligible for `ACCEPTED`, or `ACCEPTED_WITH_LIMITATION` only where all mandatory criteria pass within an explicit bounded scope | Acceptance still requires an authorized decision record and reviewer authority. |
| `FAIL` | `REJECTED` | Record the proven violation and rejection basis. A later resubmission is a new assessment; it does not erase the prior rejection. |
| `BLOCKED` | Remain `UNDER_REVIEW` with overall verdict `BLOCKED` | Do not issue acceptance or rejection merely because a prerequisite is unavailable. Record blocker owner and resolution condition. |
| `UNKNOWN` | Remain `UNDER_REVIEW` or use lifecycle `UNKNOWN`, with overall verdict `UNKNOWN` | Do not infer acceptance or rejection. Record the information gap and what would resolve it. |

`REVOKED` and `SUPERSEDED` remain lifecycle events/dispositions and are not assessment verdicts. Revocation or supersession does not rewrite the historical assessment verdict.

### 2.6 Required record fields

Proposed additions to the EAC Decision Record schema:

```yaml
assessment:
  lifecycle_status: UNDER_REVIEW
  assessment_verdict: UNKNOWN
  criterion_results:
    EAC-01:
      verdict: UNKNOWN
      rationale: null
      evidence_refs: []
      scope: null
      relevant_time: null
    EAC-02:
      verdict: UNKNOWN
      rationale: null
      evidence_refs: []
      scope: null
      relevant_time: null
    # Repeat for EAC-03 through EAC-10.
  blockers: []
  unknowns: []
  established_violations: []
  aggregation_rule_version: null
  reviewer_id: null
  reviewer_authority_ref: null
  decision_timestamp: null
  decision_reference: null
```

This is a proposal, not an approved schema or implementation instruction.

## 3. EAC-C02 — Complete decision-gate coverage for EAC-01 through EAC-10

### 3.1 Finding

The recovered EAC v0.1 decision flow does not visibly expose separate gates for EAC-03 (version/effectivity), EAC-05 (authenticity), EAC-08 (temporal validity) and EAC-09 (traceability). A single generic provenance/integrity gate is not sufficient to demonstrate that these distinct obligations were assessed.

### 3.2 Proposed complete gate matrix

| Gate | EAC criterion | Minimum decision question | Minimum positive basis | Example of established FAIL | Typical BLOCKED / UNKNOWN condition |
|---|---|---|---|---|---|
| G01 | EAC-01 Identity | Is the Evidence ID unique and unambiguous in its governed namespace? | Registry lookup and stable object identity, including namespace/version context | Proven duplicate identity or identity reassigned contrary to immutable-ID rule | Registry unavailable = BLOCKED; conflicting/incomplete identity records = UNKNOWN unless collision is proven |
| G02 | EAC-02 Provenance | Can the source system, origin and acquisition path be established? | Source reference, origin metadata and traceable acquisition record | Proven falsified or misrepresented source path | Source system unavailable = BLOCKED; origin cannot be corroborated = UNKNOWN |
| G03 | EAC-03 Version/effectivity | Is the exact artifact version identified, and is its declared effectivity established? | Immutable version/reference, creation or publication time, applicable version record | Proven artifact differs from the version required by the claim/approval | Version registry inaccessible = BLOCKED; incomplete version lineage = UNKNOWN |
| G04 | EAC-04 Integrity | Is the content unchanged relative to the trusted digest/signature baseline? | Recomputed digest or equivalent integrity proof bound to the exact artifact | Digest/signature mismatch against a trusted baseline | Trusted baseline unavailable = BLOCKED; algorithm/baseline provenance uncertain = UNKNOWN |
| G05 | EAC-05 Authenticity | Is the issuer/source and responsible principal authenticated independently of content integrity? | Verified signature/issuer identity or equivalent trusted authentication evidence | Proven forged signature or false issuer identity | Trust service unavailable = BLOCKED; issuer identity cannot be established = UNKNOWN |
| G06 | EAC-06 Content-purpose suitability | Does the content actually support the claim/purpose and remain within its scope? | Claim-to-content mapping, coverage and explicit limitations | Content is proven irrelevant, contradictory, or outside the required scope | Required claim definition unavailable = BLOCKED; ambiguous support = UNKNOWN |
| G07 | EAC-07 Authority | Did the creator, executor and approver possess the required capability, delegation and scope? | Event-time authority chain and approval bound to actor/action/object/scope | Proven unauthorized actor, invalid delegation or self-approval where prohibited | Authority registry unavailable = BLOCKED; authority continuity cannot be established = UNKNOWN |
| G08 | EAC-08 Temporal validity | Was the evidence/authority/approval valid at the time of the action or claim? | Relevant event time, valid-time interval, timezone/clock basis and expiry/revocation history | Proven expired/revoked authority or evidence at the relevant action time | Clock uncertainty overlaps boundary = UNKNOWN; required time source unavailable preventing evaluation = BLOCKED |
| G09 | EAC-09 Traceability | Can the evidence be linked to the exact invariant, claim, case, transition, decision or artifact it is used to support? | Typed, version-qualified, scope-qualified resolvable relationship records | Proven wrong-version or wrong-object binding, or fabricated relationship | Registry/graph unavailable = BLOCKED; incomplete/ambiguous dependency graph = UNKNOWN |
| G10 | EAC-10 Independent verification | Can a suitably independent reviewer reproduce the conclusion from controlled source evidence? | Reviewer identity/authority, independence assessment, source access and reproducible work record | Proven reviewer conflict or reviewer merely copied the assessor's unsupported conclusion | Reviewer/source unavailable = BLOCKED; independence level or common-mode risk unresolved = UNKNOWN |

The examples above are decision guidance, not new invariant definitions. A given fact must be assessed against the applicable approved rule and exact scope before it is classified as a violation.

### 3.3 Revised decision sequence

The proposed assessment sequence is:

1. Register the submission and preserve its original identity and source references.
2. Evaluate all ten gates G01–G10 independently; do not collapse authenticity into integrity, version into temporal validity, or traceability into provenance.
3. For each gate, record `PASS`, `FAIL`, `BLOCKED` or `UNKNOWN`, with evidence references, scope, relevant time and rationale.
4. Preserve every established violation even if other gates are blocked or unknown.
5. Aggregate using the precedence in §2.4.
6. If and only if the aggregate verdict is PASS, prepare an authorized acceptance decision. A PASS assessment alone is not an approval record.
7. Record limitations explicitly. A limitation cannot waive a mandatory criterion or be used to satisfy an NCR closure requirement whose scope demands full proof.
8. Preserve subsequent revocation, expiry, reassessment and supersession as new linked events; do not overwrite historical assessments.

### 3.4 Coverage completeness rule

A completed EAC assessment must have exactly one result for each of EAC-01 through EAC-10. A missing gate result is not an implicit PASS. Until the missing result is supplied, the assessment cannot aggregate to PASS; classify the overall assessment as BLOCKED if a required evaluation prerequisite is unavailable, otherwise UNKNOWN if the evidence basis is insufficient.

## 4. Proposed disposition of C01 and C02

| Conflict | Proposed disposition | Remaining approval requirement |
|---|---|---|
| EAC-C01 | RESOLUTION PROPOSED — separate lifecycle state from four-valued assessment verdict; define non-PASS semantics and aggregation precedence | EAC owner/authorized approver must approve the model and lifecycle mapping |
| EAC-C02 | RESOLUTION PROPOSED — make all ten EAC criteria explicit gates and require one recorded result per gate | EAC owner/authorized approver must approve gate wording and evidence requirements |

**Neither conflict is marked CLOSED.** The proposals are ready for owner review but are not normative until the applicable authority and approval record are established.

## 5. Synchronization and safety boundary

- Recovered EAC v0.1 transcription remains unchanged.
- The existing 58-row Validation Matrix remains a comparison artifact; this proposal supplements it and does not silently rewrite its historical findings.
- HPR-02 v4.0, v4.3, v4.5 and v4.7 source files were compared on their respective Draft PR heads.
- No HPR-02 invariant is created, renamed, merged, re-keyed or superseded.
- No Evidence ID is accepted; NCR-M01–M08 remain OPEN.
- No baseline is frozen; no implementation or execution is authorized.
- HPR-02 remains FAIL / BLOCKED.
