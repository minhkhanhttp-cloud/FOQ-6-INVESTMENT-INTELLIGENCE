# ODR-07 Evidence Closure & Audit Finding Resolution Matrix v0.1

- Status: **DOCUMENTATION-ONLY CLOSURE PLAN — NON-NORMATIVE / NOT APPROVED**
- Parent: PR #127 — ODR-07 Decision Consistency & Option Feasibility Review v0.1
- Audit baseline: PR #79 — ODR-07 Cross-Document Protocol Consistency Audit v0.1
- Decision worksheet: PR #80 — O7-D01..D08, all **OPEN / NOT SELECTED**
- HPR-02: **FAIL / BLOCKED**
- Execution: **NOT RUN**; this matrix creates no test, qualification or closure evidence.
- Scope: evidence requirements, evidence authority, acceptance criteria, dependency mapping and safe disposition for AUD-ODR07-01..06.
- Excluded: owner decisions, normative source changes, schema/validator/runtime/workflow/test changes, migration, filesystem/fixture/cleanup activity and qualification.

## 1. Purpose and closure semantics

This matrix converts each open audit finding into an evidence-backed closure contract. It distinguishes:

1. **Requirement stated** — a document says what must be true.
2. **Design specified** — a versioned protocol describes how it will be true.
3. **Evidence produced** — a test, inspection, storage proof or controlled record demonstrates the claim.
4. **Evidence independently reviewed** — provenance, scope, completeness and result have been checked.
5. **Finding closed** — every required criterion is satisfied, cross-document references agree, and the authorized reviewer records closure.

A proposed field, validator rule, test family, checklist item, passing CI run, or prose assertion is not by itself evidence that the underlying property holds.

Finding states used here:

- **OPEN — REQUIREMENT GAP:** normative/design requirement is missing or conflicting.
- **OPEN — EVIDENCE GAP:** design exists, but evidence has not been produced or independently reviewed.
- **BLOCKED — DEPENDENCY:** required owner decision or upstream ODR is unresolved.
- **CANDIDATE FOR CLOSURE:** all specified evidence appears available but has not yet been formally reviewed and accepted.
- **CLOSED:** only after explicit evidence review and authorized disposition; no finding is marked CLOSED by this document.

## 2. Authoritative audit findings

The six finding IDs and their core issues are retained from PR #79:

| Finding | Audit severity | Core issue | Current closure state |
|---|---|---|---|
| AUD-ODR07-01 | BLOCKING | Telemetry allowance conflicts with blanket post-FINALIZED event prohibition. | OPEN — requirement conflict / owner decision |
| AUD-ODR07-02 | BLOCKING | Terminal event, receipt R and FINALIZED lack one explicit atomic identity/commit model. | OPEN — commit semantics |
| AUD-ODR07-03 | HIGH | Closure boundary N and sequence namespace are underspecified. | OPEN — deterministic membership |
| AUD-ODR07-04 | HIGH | Exactly-once/idempotency requirements are not traced into normative fields and storage/validator constraints. | OPEN — retry/uniqueness proof |
| AUD-ODR07-05 | HIGH | Receipt integrity, provenance and durability are not fully field-traced or evidenced. | OPEN — receipt proof |
| AUD-ODR07-06 | HIGH | v0.1 behavior and proposed v0.2 terminality need a strict compatibility boundary. | OPEN — version/compatibility proof |

PR #79 explicitly says execution was NOT RUN. Its proposed protocol skeleton is NOT APPROVED. The finding severities and IDs are preserved; this matrix does not downgrade or reclassify them.

## 3. Finding-by-finding closure matrix

### AUD-ODR07-01 — Telemetry allowance versus post-FINALIZED terminality

**Issue:** PR #72 §6 prohibits any event after FINALIZED and treats a later same-run event as FAIL. PR #75/#78 contemplate isolated, non-dispositive telemetry. PR #76/PR #80 retain ODR-07 options; Option B is a recommendation in the register/worksheet, not owner approval.

| Closure dimension | Required content |
|---|---|
| Owner decision | Explicit O7-D01 choice and compatible O7-D02 choice, recorded in the authoritative owner register with approver, date, rationale and contract revision. |
| Normative evidence | One exact definition of the dispositive evidence domain; whether post-close telemetry exists; identity/package linkage; independent sequence namespace; allow-list; exclusion from M, classification and terminal proof; treatment of unknown record types and cross-domain references. |
| Source alignment | PR #72 lifecycle terminality; PR #75 evidence contract; PR #76 owner decision; PR #77 field/rule traceability; PR #78 adversarial cases; PR #79 finding; PR #80 decision worksheet must express the same selected policy. |
| Verification evidence | Positive tests for each permitted telemetry type; negative tests for telemetry entering M, satisfying evidence obligations, changing classification, or being accepted with an unknown type; ordering/late-arrival tests; identity collision and cross-reference tests. |
| Independent review | Confirm test inputs exercise the exact normative package/stream boundary and that the observed result is not inferred from timestamps or labels alone. |
| Closure criterion | No contradictory same-run terminality rule remains; selected telemetry boundary is mechanically distinguishable; all prohibited cross-domain paths reject; all permitted paths remain non-dispositive. |
| Safe disposition while open | BLOCKED for any post-finalization record whose domain or dispositive effect is ambiguous. Do not treat Option B as approved. |

**Required evidence artifacts:** owner decision record; normative redline approved under the selected option; field/validator traceability update; adversarial case-to-expected-result mapping; executed test evidence after separate authorization.

**Dependencies:** O7-D01, O7-D02, ODR-03 observation completeness, ODR-02 where telemetry persistence/durability is claimed.

### AUD-ODR07-02 — Atomic identity of terminal event, R and FINALIZED

**Issue:** PR #72 describes a terminal event followed by a separately persisted receipt. PR #78 requires FINALIZED and accepted R to be one logical committed outcome. A sequential write description does not establish atomic visibility or crash recovery.

| Closure dimension | Required content |
|---|---|
| Owner decision | O7-D03 and O7-D04 selected together, including the authoritative terminal representation and commit mechanism. |
| Normative evidence | Exact identity relationship among run state, terminal event (if any), receipt R and manifest M; one authoritative linearization/commit point; uniqueness scope; observer visibility; recovery states and transitions; unknown-outcome behavior. |
| Storage evidence | Identified storage substrate and transaction/consistency guarantees, or a fully specified recoverable protocol with durable commit marker, fencing, ordering and deterministic recovery. Evidence must cover the actual persistence boundary, not an abstract architecture diagram. |
| Verification evidence | Crash-window matrix covering before first write, partial write, commit marker, acknowledgement loss, recovery and concurrent terminal requests; read-after-crash and concurrent-reader observations; proof that no reader observes successful FINALIZED without accepted R and required M proof. |
| Independent review | Verify that each crash point is represented and that no untested intermediate state is reported as success. Confirm one accepted terminal R per run. |
| Closure criterion | One and only one authoritative commit outcome exists; recovery yields either a verifiable committed R or a non-success/blocked state; no partial success is observable. |
| Safe disposition while open | BLOCKED whenever terminal commit outcome is unknown, receipt missing/unavailable, state and receipt disagree, or recovery cannot determine the authoritative outcome. |

**Required evidence artifacts:** approved protocol and state transition table; storage capability evidence; crash/recovery/concurrency test results; independent result review; updated field and validator mapping.

**Dependencies:** O7-D03, O7-D04, O7-D06, O7-D07, ODR-02 durability, ODR-04 canonicalization where candidate identity is digest-based.

### AUD-ODR07-03 — Closure boundary N and exact M membership

**Issue:** PR #72 uses `last_pre_finalization_sequence`; PR #77 uses `closed_through_sequence`; PR #78 defines N as the highest evidence-stream sequence included in M. The stream domain, gaps, duplicates and late-arrival treatment are not fully aligned.

| Closure dimension | Required content |
|---|---|
| Owner decision | O7-D05 selected; one normative boundary model and one authoritative source of membership. |
| Normative evidence | Canonical field/name; stream identity and sequence domain; definition of N; exact M membership predicate; R exclusion; gap/duplicate rules; late records at/below N; records above N; telemetry namespace separation; inventory completeness and complete-empty behavior. |
| Completeness evidence | ODR-03 observer coverage and ODR-06 authoritative inventory evidence. Demonstrate that all required record sources are included and omissions can be detected; a self-asserted event stream or manifest is insufficient. |
| Integrity evidence | Approved ODR-04 canonicalization and ODR-05 scope serialization where they contribute to M identity/digest. |
| Verification evidence | Boundary tests for N−1, N, N+1; missing sequence; duplicate sequence; out-of-order arrival; late dispositive evidence; excluded telemetry; empty and non-empty inventories; mismatch between sequence and explicit inventory if composite. |
| Independent review | Recompute membership and digest from source records; independently compare the inventory with the declared observation domain. |
| Closure criterion | Every eligible record has deterministic membership; every ineligible record is excluded by rule; missing/unknown completeness is BLOCKED, not treated as an empty or complete set. |
| Safe disposition while open | BLOCKED if observer coverage, inventory provenance, boundary identity or record membership is unknown. |

**Required evidence artifacts:** approved boundary definition; source inventory and observer coverage map; reproducible M reconstruction; exact expected-result tests; independent membership/digest recomputation.

**Dependencies:** O7-D05, O7-D01/D02, ODR-03, ODR-06, ODR-04, ODR-05.

### AUD-ODR07-04 — Idempotency K, uniqueness and exactly-one accepted receipt

**Issue:** PR #78 defines same-K/same-candidate retry behavior, conflicting candidate rejection, one accepted R per run and concurrency/CAS requirements. Candidate fields and validator/storage constraints are not fully traced.

| Closure dimension | Required content |
|---|---|
| Owner decision | O7-D06 selected with an explicit equality predicate and key scope; aligned with O7-D03/D04/D05/D07. |
| Normative evidence | K definition, uniqueness scope, key provenance, candidate identity inputs, equality predicate, immutable binding, same-key/different-candidate conflict behavior, one-R-per-run invariant, response semantics for indeterminate commit. |
| Storage evidence | Enforced uniqueness/compare-and-swap/transaction or equivalent fencing guarantee at the authoritative persistence layer. Application-level pre-checks alone do not prove concurrency safety. |
| Verification evidence | Same candidate repeated; same K with changed M/N/profile; different K with same candidate; concurrent identical candidates; concurrent conflicting candidates; lost acknowledgement; process restart; recovery after indeterminate commit. |
| Independent review | Verify exactly one durable accepted R and that all successful retries return that same R; conflicting attempts cannot replace or fork the accepted candidate. |
| Closure criterion | One accepted terminal commit/receipt per run under all tested retry/concurrency paths; equality is deterministic; unknown outcome never becomes PASS by timeout or assumption. |
| Safe disposition while open | BLOCKED on key collision, duplicate accepted receipt, conflicting candidate, uncertain commit, or missing uniqueness evidence. |

**Terminology guard:** “Exactly once” applies only to the accepted terminal commit/receipt outcome. It must not claim that a physical request, process execution or network delivery occurred exactly once.

**Required evidence artifacts:** normative K/equality contract; storage uniqueness/fencing evidence; retry/concurrency/crash test results; receipt lineage and independent verification report.

**Dependencies:** O7-D03, O7-D04, O7-D05, O7-D06, O7-D07, ODR-04 and ODR-05 if digest/scope fields form candidate identity.

### AUD-ODR07-05 — Receipt R integrity, provenance and durability

**Issue:** candidate fields include receipt digest, manifest digest and closure boundary, but the digest preimage, domain separation, provenance/authenticity and ODR-02 durability tier are not fully settled.

| Closure dimension | Required content |
|---|---|
| Owner decision | O7-D07 and O7-D08 selected; exact receipt field set and durability policy for M and R. |
| Normative evidence | Versioned receipt schema; included/excluded fields; exact digest preimage; domain separation; non-circularity; M identity/digest and N binding; approved canonicalization profile; scope identity where relevant; commit identity/K as selected; provenance/authenticity verification method. |
| Canonicalization evidence | ODR-04 approved algorithm, implementation/version, input constraints and test vectors; ODR-05 approved scope serialization and recomputation rules where scope-bound. |
| Durability evidence | ODR-02 tier, failure model, storage boundary, retention/retrieval assumptions and test evidence for both M and R. Integrity checksums do not prove durability; API success or CI artifact upload does not prove host-crash or power-loss survival. |
| Verification evidence | Independent recomputation of receipt digest from the specified preimage; mutation/tamper tests; missing/altered provenance tests; M/R retrieval and retention tests under the claimed failure model; key/signature lifecycle tests only if an approved authenticity scheme requires them. |
| Independent review | Reconstruct R from source evidence without relying solely on the producer's own digest result; verify provenance chain and durability claim scope. |
| Closure criterion | A reviewer can independently verify which run, M, N, candidate and commit R attests to, and can retrieve the required artifacts within the approved durability/retention model. |
| Safe disposition while open | BLOCKED if digest profile, provenance, scope, M/R binding, retrieval or durability tier is missing or unverified; FAIL only for a proven contradiction/tamper under the approved rules. |

**Required evidence artifacts:** approved receipt schema/preimage specification; canonicalization and scope test vectors; provenance verification record; ODR-02 durability evidence; independent receipt reconstruction report.

**Dependencies:** O7-D03..D08 as applicable, ODR-02, ODR-04, ODR-05.

### AUD-ODR07-06 — v0.1/v0.2 compatibility and historical evidence boundary

**Issue:** existing v0.1 behavior checks at least one `run_finalized` event and does not establish v0.2 exact-one receipt, closure boundary, atomicity or telemetry isolation. Historical records and Runs #2–#5 must not be retroactively upgraded.

| Closure dimension | Required content |
|---|---|
| Owner decision | Explicit versioning and migration/compatibility policy; no retroactive v0.2 claim for v0.1 records. |
| Normative evidence | Separate v0.1 and v0.2 contract/schema/validator identities; version dispatch rule; exact semantics for each version; policy for unknown versions; explicit statement that v0.1 PASS does not imply v0.2 guarantees. |
| Historical evidence | Immutable inventory/checksums/identities for Runs #2–#5 and relevant v0.1 artifacts; confirmation that this workstream did not alter them. |
| Verification evidence | Regression tests showing v0.1 fixtures retain prior behavior; v0.2 tests enforce only v0.2 requirements; unknown/mismatched version rejects or BLOCKS; no silent reinterpretation or migration. |
| Independent review | Compare before/after historical artifact identities and verify no rewrite/reclassification occurred. |
| Closure criterion | Version-specific behavior is deterministic; no cross-version guarantee leakage; historical evidence remains unchanged and is not represented as having passed v0.2 checks. |
| Safe disposition while open | Preserve v0.1 behavior and historical artifacts; do not claim v0.2 terminality or use a v0.2 result to reclassify old runs. |

**Required evidence artifacts:** versioned contract/schema/validator mapping; compatibility regression results; immutable historical artifact inventory; independent before/after comparison.

**Dependencies:** all O7-D01..D08 choices that affect v0.2 behavior; owner approval of version boundary; separate implementation authorization.

## 4. Cross-finding dependency and closure order

| Upstream dependency | Findings affected | Why it blocks closure | Required upstream output |
|---|---|---|---|
| ODR-03 observation completeness | 01, 03 | Telemetry separation and evidence closure cannot be trusted without knowing which observation sources are complete. | Approved observer/source coverage model, omission detection and failure disposition. |
| ODR-06 inventory completeness | 03 | M membership cannot be proven from an incomplete or self-asserted inventory. | Authoritative inventory generation, complete-empty semantics and independent reconciliation. |
| ODR-04 canonicalization | 03, 04, 05 | Digest and candidate identity need stable bytes and versioned deterministic rules. | Approved canonicalization profile, implementation/version pin and test vectors. |
| ODR-05 scope serialization | 03, 04, 05 | Scope-bound identity cannot be recomputed if scope representation is ambiguous. | Structured scope schema, canonical serialization and independent recomputation. |
| ODR-02 durability | 02, 05 | Accepted R and M cannot support terminal PASS if required persistence/retention is unproven. | Named failure model, storage boundary, retrieval/retention criteria and evidence. |
| ODR-07 D01/D02 | 01, 03 | Determines whether telemetry is prohibited, isolated or typed trailer. | Explicit owner selection and approved boundary wording. |
| ODR-07 D03/D04 | 02, 04, 05 | Defines authoritative terminal commit and recovery. | Explicit event/R/state identity and commit protocol. |
| ODR-07 D05/D06/D07 | 03, 04, 05 | Defines membership, retry candidate and receipt proof. | Exact N/M/K/R contracts. |
| ODR-07 D08 | 05 | Defines durability policy for M and R. | Explicit tier mapping after ODR-02. |

### Recommended dependency-aware work sequence

1. Resolve or explicitly defer ODR-03 and ODR-06 with safe BLOCKED behavior.
2. Resolve ODR-04, then ODR-05; preserve exact reproducibility of canonical bytes and scope.
3. Resolve ODR-02 storage/failure model.
4. Record owner decisions for D01/D02 and align telemetry boundary.
5. Record D03/D04 together and specify commit/recovery proof.
6. Record D05 with ODR-03/06 evidence; then D06/D07 with ODR-04/05.
7. Record D08 after ODR-02.
8. Reconcile all source documents and exact validator/test case mappings.
9. Execute authorized adversarial tests and independent review.
10. Close findings individually only after their criteria and dependencies are satisfied.

This sequence is a review recommendation, not an owner decision or implementation authorization.

## 5. Evidence register template

The following fields are mandatory for any future closure submission. Blank or unknown values keep the finding OPEN/BLOCKED.

| Field | Required value |
|---|---|
| Finding ID | AUD-ODR07-01..06 |
| Evidence ID | Stable unique ID; no reuse across materially different evidence |
| Claim tested | Exact acceptance criterion, not a broad topic |
| Source revision | Commit SHA and file/section or test case revision |
| Evidence artifact identity | Immutable path/ID plus digest where applicable |
| Producer / environment | Tool/version, platform, storage boundary and relevant configuration |
| Preconditions | Run/version/ODR decisions and setup assumptions |
| Procedure | Reproducible steps or exact test invocation |
| Expected result | Explicit PASS/FAIL/BLOCKED oracle |
| Actual result | Raw observed result, not inferred summary |
| Completeness | All required cases/records included; omissions disclosed |
| Provenance | Who/what produced it and how it is bound to the claim |
| Independent reviewer | Reviewer and review date |
| Disposition | OPEN / BLOCKED / CANDIDATE FOR CLOSURE / CLOSED |
| Residual limitations | Failure classes, untested paths and assumptions |

Do not fabricate evidence IDs, test results, reviewer identities, dates, artifact digests or source revisions. The template is not an evidence record until populated from real artifacts.

## 6. Finding status ledger — current verified state

| Finding | Requirement specified in PR #79 | Evidence execution | Independent review | Status |
|---|---|---|---|---|
| AUD-ODR07-01 | Yes, but conflicting rules remain | NOT RUN | NOT RECORDED | OPEN / BLOCKED |
| AUD-ODR07-02 | Partial; commit model unresolved | NOT RUN | NOT RECORDED | OPEN / BLOCKED |
| AUD-ODR07-03 | Partial; boundary/completeness unresolved | NOT RUN | NOT RECORDED | OPEN / BLOCKED |
| AUD-ODR07-04 | Partial; K/uniqueness traceability incomplete | NOT RUN | NOT RECORDED | OPEN / BLOCKED |
| AUD-ODR07-05 | Partial; receipt/durability proof incomplete | NOT RUN | NOT RECORDED | OPEN / BLOCKED |
| AUD-ODR07-06 | Compatibility guard stated; no new v0.2 proof | NOT RUN | NOT RECORDED | OPEN / BLOCKED |

“Requirement specified” refers only to the existence of PR #79's requirement text. It does not mean the requirement is normatively approved or implemented.

## 7. Global stop conditions

Any of the following prevents closure and terminal PASS:

- Required owner choice is absent, ambiguous or not recorded in the authoritative register.
- Upstream ODR needed by the claim remains unresolved without an approved safe deferral.
- Source documents, fields, validator rules and expected test outcomes contradict each other.
- Evidence provenance, completeness, source revision or artifact identity cannot be verified.
- Commit outcome, receipt identity, manifest membership or durability is unknown.
- A required test is NOT RUN, skipped, non-reproducible or lacks an explicit oracle.
- A test result proves only a weaker failure class than the claim being made.
- Historical v0.1 artifacts or Runs #2–#5 were changed, silently migrated or reclassified.
- A finding is marked CLOSED without independent review and explicit disposition authority.

**Disposition rule:** unknown or missing evidence → BLOCKED; proven violation of an approved invariant → FAIL; only a complete, reproducible and independently reviewed proof can support PASS/closure.

## 8. Current disposition and non-authorization

- AUD-ODR07-01..06: **OPEN / BLOCKED**; none is closed by this matrix.
- O7-D01..D08: **OPEN / NOT SELECTED**.
- ODR-02..06 and ODR-08: **OPEN**.
- Normative source replacement: **NOT PERFORMED**.
- Schema / validator / runtime / workflow / test changes: **NOT AUTHORIZED / NOT PERFORMED**.
- Test execution, migration, filesystem, fixture, cleanup and qualification: **NOT PERFORMED / NOT AUTHORIZED**.
- Runs #2–#5 and historical evidence: **UNCHANGED**.
- HPR-02: **FAIL / BLOCKED**.

**Conclusion:** this matrix defines what would be needed to close each audit finding, but it does not supply the missing proof. The next step is to resolve upstream owner decisions and ODR dependencies, then collect and independently review the specified evidence. No finding should be closed by documentation alone.
