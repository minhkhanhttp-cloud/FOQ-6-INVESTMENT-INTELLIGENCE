# ODR-07 Decision Consistency & Option Feasibility Review v0.1

- Status: **DOCUMENTATION-ONLY FEASIBILITY REVIEW — NON-NORMATIVE / NOT APPROVED**
- Parent decision-support artifact: PR #126 — ODR-07 Decision Impact & Normative Replacement Matrix v0.1
- Decision set: O7-D01..O7-D08 — **OPEN; no option selected**
- Cross-dependencies: ODR-02, ODR-03, ODR-04, ODR-05, ODR-06 and ODR-08 — **OPEN**
- HPR-02: **FAIL / BLOCKED**
- Scope: source-aligned consistency, architecture-level feasibility, proof obligations, unresolved dependencies and safe deferral conditions.
- Excluded: owner decision, normative replacement, schema/validator/runtime/workflow/test changes, execution, migration, filesystem/fixture/cleanup activity, and qualification.

## 1. Purpose and decision discipline

This review asks whether each O7-D01..D08 alternative can be specified and independently evidenced against the inspected draft architecture. “Feasible” means a coherent design can be described; it does **not** mean the current repository implements or proves it.

The review preserves all options. It does not convert a recommendation in a draft into an owner decision. An option is not ready for normative freeze merely because it is conceptually possible.

Disposition vocabulary:

- **DESIGN-FEASIBLE:** coherent in principle, subject to the stated proof obligations.
- **CONDITIONALLY FEASIBLE:** possible only after named dependencies and storage/identity guarantees are resolved.
- **HIGH COMPLEXITY / HIGH PROOF BURDEN:** possible, but the present drafts do not establish the required mechanism or evidence.
- **NOT ESTABLISHED:** current source material does not prove the capability; safe result remains BLOCKED.
- **NOT SELECTED:** no owner choice is recorded.

## 2. Evidence baseline inspected

The review re-read the current PR heads and relevant source documents:

| PR | Inspected artifact | Head SHA prefix | Relevant baseline |
|---|---|---|---|
| #72 | Lifecycle State-Machine Blueprint v0.1 | 307eed30 | Blanket post-FINALIZED event prohibition; Stage B describes terminal event then separately persisted receipt. |
| #75 | Normative Evidence Contract Draft 0.1 | d023939b | Two-stage closure, separate receipt, telemetry exclusion, durability and canonicalization dependencies remain proposals. |
| #76 | Owner Decision Register v0.1 | 16cadf22 | ODR-02..09 remain OPEN; ODR-07 is not approved. |
| #77 | Decision impact, field traceability, validator traceability and ODR analyses | eac3ffa4 | Candidate fields/rules only; ODR-02..06 dependencies remain unresolved. |
| #78 | Adversarial Finalization Matrix v0.2 | 9cdecf94 | O7-A01..A26 design scenarios; NOT RUN; explicitly does not prove atomic commit, idempotency or durability. |
| #79 | Cross-Document Consistency Audit v0.1 | db8b6e47 | AUD-ODR07 findings remain open pending source-aligned decisions and proof. |
| #80 | Protocol Decision Worksheet v0.1 | 915e7fe2 | D01..D08 alternatives retained; owner choices remain open. |
| #126 | Decision Impact & Normative Replacement Matrix v0.1 | 28782913 | Downstream impact map; non-normative and not approved. |

The PR heads above were fetched from GitHub during this review. The ODR-02 analysis distinguishes byte integrity, write completion, flush, read-back, process-crash, host-crash, power-loss and device/controller claims; these are not interchangeable. The ODR-03 analysis states that absence of an event cannot prove absence of an action and that an event stream cannot prove completeness of its own emission mechanism. The ODR-04 analysis records a v0.1 JCS implementation baseline but explicitly says it is not v0.2 owner approval. The ODR-05 analysis makes scope digest correctness dependent on an approved canonicalization profile and reconstructable structured scope. ODR-06 requires explicit complete inventories, including a positively established empty inventory.

## 3. Cross-document consistency findings

### C-01 — Finalization event versus terminal receipt

PR #72 describes a terminal event followed by a separately persisted receipt. PR #75 and #78 require a terminal outcome in which FINALIZED and accepted receipt R cannot be observably split. PR #79 flags this as an atomicity/identity gap.

**Feasibility consequence:** a sequential write description is insufficient. The protocol must identify one authoritative commit point and explain crash recovery before any option can support terminal PASS.

### C-02 — “Same run” is not a sufficient telemetry boundary

PR #72 prohibits any event after FINALIZED. PR #75/#78 contemplate non-dispositive telemetry outside the evidence package. PR #77/#79 identify missing stream/package and sequence-domain semantics.

**Feasibility consequence:** D01-B requires D02 to specify a truly separate identity/namespace and non-membership in M. D01-C requires an explicit, closed trailer grammar; it is not equivalent to generic telemetry.

### C-03 — N, M and R must occupy unambiguous domains

PR #72 uses `last_pre_finalization_sequence`; PR #77 uses `closed_through_sequence`; PR #78 defines N as the final included evidence sequence and places R outside M.

**Feasibility consequence:** a field rename alone does not resolve the issue. The contract must specify the authoritative stream, exact M membership, gap/duplicate/late-record handling, and how R is excluded from M without sequence collision.

### C-04 — Retry identity and terminal commit are coupled

PR #78 requires same K + same candidate to return the same R; a different candidate must conflict; concurrent requests must not create multiple accepted receipts. PR #77's field mapping does not yet fully define K/commit identity.

**Feasibility consequence:** D06 cannot be frozen independently of D03/D04/D05/D07. “Exactly once” can only describe one accepted terminal commit/receipt, not one physical request or execution.

### C-05 — Digest correctness is not completeness, authenticity or durability

ODR-02 separates integrity from durability; ODR-03 separates event absence from observation completeness; ODR-04/05 govern canonical bytes and scope serialization. PR #78 requires non-circular, domain-separated receipt inputs and provenance.

**Feasibility consequence:** a matching SHA-256 digest, successful API response, or ordinary CI artifact upload cannot independently justify a durability or completeness claim.

### C-06 — Historical compatibility is a hard boundary

PR #72, #75 and #78 preserve v0.1 semantics and Runs #2–#5. The v0.1 validator only checks for at least one `run_finalized` event; it does not establish exactly one receipt, closed boundary, atomic commit or telemetry isolation.

**Feasibility consequence:** no D01..D08 option may retroactively upgrade v0.1 records or Runs #2–#5. New guarantees require a separately versioned v0.2 contract and evidence.

## 4. Option feasibility by owner decision

### O7-D01 — Top-level post-finalization policy

| Option | Feasibility | Main proof burden | Consistency assessment |
|---|---|---|---|
| A — Strict terminality | DESIGN-FEASIBLE | Prove the dispositive run stream is closed; define treatment of any later record and distinguish external incident evidence. | Simplest terminal boundary. Must not imply that no external observation can ever occur; later observations need a separate incident path. |
| B — Dispositive terminality; isolated telemetry allowed | CONDITIONALLY FEASIBLE | Prove telemetry has separate identity, storage/package boundary, namespace, allow-list and zero influence on M/R/classification. | Consistent with PR #75/#78 candidate direction, but conflicts with PR #72 until D02 is fully specified. |
| C — Typed trailer | HIGH COMPLEXITY / HIGH PROOF BURDEN | Versioned closed type allow-list, envelope, ordering, identity, sequence allocation, exclusion from M and parser rejection of unknown types. | Feasible in principle, but adds in-package parsing and ambiguity risks. Not a shortcut to B. |

**Assessment:** A has the smallest proof surface. B can be coherent if D02 is settled with a genuinely separate telemetry domain. C is feasible only with a precise trailer grammar and stronger adversarial coverage. None is selected.

### O7-D02 — Telemetry boundary

| Option | Feasibility | Main proof burden | Consistency assessment |
|---|---|---|---|
| A — Same run ID, separate telemetry stream/package and sequence domain | CONDITIONALLY FEASIBLE | Unique stream identity; independent sequence namespace; strict non-membership in M; no cross-domain evidence references; explicit storage and provenance. | Supports D01-B only if “same run” is a linkage label, not shared evidence membership. |
| B — Separate package identity linked to run | CONDITIONALLY FEASIBLE | Package identity, one-way run linkage, provenance, access/storage boundary and prohibition on satisfying evidence references. | Cleaner isolation than shared stream identity; requires clear incident/telemetry discovery semantics. |
| C — No telemetry until separately authorized incident artifact | DESIGN-FEASIBLE | Separate incident identity, authorization and immutable link to original M/R. | Strongest separation; consistent with strict terminality. Does not permit routine post-close telemetry. |

**Assessment:** A and B both need ODR-03 completeness semantics and ODR-02 storage claims where persistence is asserted. C is the narrowest boundary but changes operational observability. None is selected.

### O7-D03 — Relationship among terminal event, R and FINALIZED

| Option | Feasibility | Main proof burden | Consistency assessment |
|---|---|---|---|
| A — R authoritative; event is an envelope/reference | CONDITIONALLY FEASIBLE | Every reader must treat R as the sole terminal proof; event cannot independently assert success; identity/reference and recovery semantics must be deterministic. | Reduces split-authority risk, but requires careful alignment of event and result schemas. |
| B — Paired event and R committed atomically | HIGH COMPLEXITY / HIGH PROOF BURDEN | One transaction/linearization point or proven recoverable protocol; atomic visibility, uniqueness and crash recovery across both records and state. | Matches the paired-record interpretation but cannot be implemented as ordinary sequential writes. |
| C — Receipt-only terminal record | CONDITIONALLY FEASIBLE | Remove the separate dispositive event from v0.2; all consumers and validators use R as the terminal record; versioned compatibility boundary. | Simplifies authority but requires broader schema/event-contract changes. |

**Assessment:** A and C can reduce competing terminal authorities. B is viable only if D04 proves atomicity. All options require durable, retrievable R and exact M/N binding; no option is currently proven by the repository.

### O7-D04 — Commit guarantee

| Option | Feasibility | Main proof burden | Consistency assessment |
|---|---|---|---|
| A — Single atomic transaction | CONDITIONALLY FEASIBLE | Storage engine must support the required transaction, uniqueness/CAS and isolation over every object that constitutes terminal success. | Strongest direct model when the chosen storage actually provides the guarantee. No inspected evidence establishes such a store. |
| B — Recoverable transaction protocol with authoritative commit marker | HIGH COMPLEXITY / HIGH PROOF BURDEN | Durable state machine, marker authority, write ordering, idempotent recovery, every crash window, concurrent writer fencing and no partial success visibility. | Can emulate one logical commit only with a complete proof and adversarial crash tests. A marker alone is not proof. |
| C — Owner-defined alternative | NOT ESTABLISHED until specified | Exact mechanism, failure model, observer semantics, recovery algorithm and acceptance tests must be supplied before review. | Not assessable as a design until the mechanism is named; no implicit fallback. |

**Assessment:** A is the cleanest if a suitable transactional substrate exists. B may be necessary where it does not, but has a substantially larger proof burden. C is an unresolved placeholder. D03 and D06 must be evaluated with this choice.

### O7-D05 — Closure boundary N and manifest membership

| Option | Feasibility | Main proof burden | Consistency assessment |
|---|---|---|---|
| A — Evidence-stream sequence boundary | CONDITIONALLY FEASIBLE | Define stream identity, contiguous/allowed sequence semantics, gaps, duplicates, late arrivals and completeness through N. | Natural fit for ordered events, but sequence N alone does not prove the stream is complete. ODR-03 is a hard dependency. |
| B — Explicit record-set/inventory boundary | CONDITIONALLY FEASIBLE | Authoritative complete inventory, stable record identities, deterministic membership, inclusion/exclusion rules and digest profile. | Makes membership explicit; still depends on ODR-06 completeness and ODR-04/05 digest semantics. |
| C — Composite sequence plus explicit inventory | HIGH COMPLEXITY / HIGH PROOF BURDEN | Prove sequence and inventory agree exactly; define mismatch outcomes and avoid two competing authorities. | Potentially strongest cross-check, but adds duplicated assertions and reconciliation logic. |

**Assessment:** A is simpler but vulnerable to false completeness if observation coverage is weak. B is explicit but cannot be trusted without authoritative inventory provenance. C is feasible only if one representation is declared authoritative and the other is a consistency check. None is selected.

### O7-D06 — Idempotency key K

| Option | Feasibility | Main proof burden | Consistency assessment |
|---|---|---|---|
| A — Client-supplied stable request key | CONDITIONALLY FEASIBLE | Key scope/uniqueness, authenticated association with run, immutable candidate binding and conflict behavior. | Simple API contract, but caller-controlled identity cannot alone prove candidate equality. |
| B — Server-derived key from immutable candidate | CONDITIONALLY FEASIBLE | Deterministic candidate digest, approved canonicalization, scope identity and collision-resistant domain separation. | Avoids caller key reuse but depends on ODR-04/05 and exact M/N semantics. |
| C — Composite request identity plus server-verified candidate digest | CONDITIONALLY FEASIBLE | Both identities must be checked; define exact equality predicate and reject same key with changed candidate. | Strong separation of request identity and candidate equality; more fields and validation paths. |

**Assessment:** all three are design-feasible only after D03/D04/D05 and ODR-04/05 dependencies are settled. Required invariants across all choices: same candidate retry returns the same R; changed candidate conflicts; concurrent retries yield one accepted commit; unknown commit outcome remains BLOCKED. No “exactly-once execution” claim.

### O7-D07 — Receipt R integrity and provenance

| Option | Feasibility | Main proof burden | Consistency assessment |
|---|---|---|---|
| A — Minimal binding: run, M digest, N, digest profile | CONDITIONALLY FEASIBLE | Prove omitted identities and provenance are independently and unambiguously derivable; verify non-circular digest and exact profile. | Small receipt, but external dependencies may make independent audit difficult. |
| B — Extended binding: A plus M identity, K, commit identity, provenance and canonicalization profile | CONDITIONALLY FEASIBLE | Define exact versioned preimage, domain separation, excluded derived fields, provenance verification and lifecycle of any signing identity. | Stronger self-contained audit trail; depends on D03–D06 and ODR-02/04/05. |
| C — Owner-defined versioned field set | NOT ESTABLISHED until specified | Enumerate every included/excluded field and verification rule; no unspecified default. | Not assessable until owner supplies the exact field set. |

**Assessment:** B has the largest direct audit surface but also the most dependencies. A is possible only if omitted facts are provably recoverable. A digest is not authenticity; provenance and durability remain separate proof obligations. None is selected.

### O7-D08 — Durability tier and incident policy

| Option | Feasibility | Main proof burden | Consistency assessment |
|---|---|---|---|
| A — Same approved ODR-02 tier for M and R | CONDITIONALLY FEASIBLE | Same tier/failure model must be supported for both artifacts and their retrieval/retention boundaries. | Simpler policy; may over-constrain artifacts if their storage paths differ. |
| B — Independently declared tiers for M and R | CONDITIONALLY FEASIBLE | Each tier must name artifact boundary, storage boundary, platform, failure class, assumptions and evidence; lower-than-required or unsupported tier cannot PASS. | More expressive but increases policy and validator complexity. |
| C — Explicit owner-defined tier mapping | NOT ESTABLISHED until specified | Versioned mapping by artifact class/platform/risk, no implicit fallback, and testable minimums. | Requires ODR-02 to be resolved first. |

Incident rule common to the choices: preserve original M/R; append a separately identified incident artifact; any reassessment is a new, separately authorized artifact. An incident must not rewrite historical closure.

**Assessment:** D08 cannot close before ODR-02. D08-A is easier to reason about if M and R share a storage/failure domain. D08-B is viable if their domains differ and the minimum requirements are explicit. C is not reviewable without a concrete mapping. No durability tier is approved here.

## 5. Dependency and feasibility gates

| Dependency | Blocks | Why it matters | Safe disposition while OPEN |
|---|---|---|---|
| ODR-02 durability | D04/D07/D08; terminal PASS | M and R persistence/retention claims require a named failure model and evidence. | BLOCKED for any unsupported durability claim. |
| ODR-03 observation completeness | D01/D02/D05; evidence closure | Cannot prove no later dispositive evidence or complete membership from an event stream alone. | BLOCKED when relevant observer coverage is absent/incomplete. |
| ODR-04 canonicalization | D05/D06/D07; digest identity | Exact bytes, library/version and input admission must be approved. | BLOCKED for unresolved digest profile; never assume v0.1 pin equals v0.2 approval. |
| ODR-05 scope serialization | D06/D07 where scope-bound | Structured scope and digest must be reconstructable and recomputable. | BLOCKED for missing/ambiguous scope identity. |
| ODR-06 inventory completeness | D05; manifest closure | Explicit complete inventory (including complete-empty) is required. | Missing/incomplete inventory is BLOCKED, not zero. |
| ODR-08 decision supersession | D05/closure classification where decisions affect evidence | Effective decision and lineage must be stable before final classification. | BLOCKED on unresolved conflicting active decisions. |

### Minimum ordering

1. Resolve ODR-03 and ODR-06 sufficiently to establish what the evidence domain contains and how it is observed.
2. Resolve ODR-04 before ODR-05 is finalized; ODR-05 must define the exact scope object and recomputation contract.
3. Resolve ODR-02 durability tier/failure model before asserting M/R durability.
4. Revisit D01/D02/D05 using the approved observation and inventory model.
5. Decide D03/D04 together; no terminal protocol without one authoritative commit/recovery point.
6. Decide D06/D07 together after the candidate identity and digest profile are stable.
7. Decide D08 after ODR-02; re-run the full source-aligned audit and adversarial expected-outcome review.

This is a dependency-aware review order, not an owner-imposed decision order. Work may be parallelized for analysis, but normative closure must respect the dependencies.

## 6. Option interaction matrix

| Interaction | Feasible combination condition | Incompatibility / risk if ignored |
|---|---|---|
| D01-B + D02-A | Separate telemetry stream/package identity and sequence namespace; telemetry excluded from M and classification. | “Same run” ambiguity can permit telemetry to be misread as evidence. |
| D01-B + D02-B | Separate package with one-way run linkage and no evidence references. | Shared evidence storage or package membership undermines isolation. |
| D01-C + D02-A/B | Trailer grammar and telemetry package semantics must not overlap ambiguously. | Two post-close channels with unclear authority. |
| D03-B + D04-A | Same transaction atomically commits all required terminal objects/state. | If objects are stored in different transactional domains, paired-record atomicity is not established. |
| D03-B + D04-B | Recovery protocol proves no observer sees partial success and exactly one accepted R. | A sequence of durable writes without a single authoritative marker is unsafe. |
| D03-A/C + D04 | Receipt authority still needs atomic persistence/uniqueness and recovery. | “Receipt authoritative” does not eliminate receipt corruption, loss or duplicate commits. |
| D05-A + ODR-03 | Complete observer coverage through N and explicit gap/late-record policy. | Sequence order alone can conceal unobserved actions. |
| D05-B + ODR-06 | Authoritative inventory provenance and complete-empty semantics. | A self-asserted manifest inventory can omit required evidence. |
| D06-B/C + ODR-04/05 | Approved canonical bytes and exact scope serialization. | Candidate identity becomes unstable or ambiguous. |
| D07-B + D06 | Receipt binds the accepted candidate identity and commit identity consistently. | R can be internally valid but detached from the accepted request/candidate. |
| D08-A/B + ODR-02 | Declared tier meets the minimum evidence class on the actual platform/storage boundary. | CI/API success may be misrepresented as host-crash or power-loss durability. |

## 7. Feasibility conclusions — not owner selections

1. **No option is presently implementation-ready.** All eight decisions depend on one or more unresolved ODRs and on evidence not established by the inspected repository.
2. **The terminal protocol's hardest proof obligation is D03 + D04 + D06 as one unit.** Choosing an event/receipt shape without a commit/recovery and retry identity model leaves the central false-success risk unresolved.
3. **The closure-set proof is D05 + ODR-03 + ODR-06.** A sequence number or manifest digest alone cannot prove that all relevant evidence was observed and inventoried.
4. **The receipt proof is D07 + ODR-04/05 + ODR-02.** Canonical bytes, scope identity, provenance and persistence must be treated as distinct, linked requirements.
5. **D01-A/D02-C is the narrowest post-close policy family; D01-B requires real isolation; D01-C carries a higher parser/protocol burden.** This is a comparison of proof surface, not a recommendation or selection.
6. **D08 is downstream of ODR-02.** No M/R durability tier is selected or inferred from CI status, checksum verification, or API success.

## 8. Required evidence before normative freeze

- [ ] Owner decisions O7-D01..D08 explicitly recorded in PR #76, including rationale, approver, date and affected contract revision.
- [ ] ODR-02..06 and ODR-08 resolved, or each has an explicitly approved safe deferral that prevents PASS where material.
- [ ] One authoritative terminal commit/recovery point and its failure model are specified.
- [ ] K and candidate-equality semantics are deterministic and testable.
- [ ] N/M membership and observation/inventory completeness are independently established.
- [ ] R field set, digest preimage, domain separation, provenance and durability are verifiable.
- [ ] Telemetry/incident identity and exclusion rules are unambiguous.
- [ ] PR #72/#75/#76/#77/#78/#79/#80 are source-aligned; all AUD-ODR07 findings have evidence-backed closure.
- [ ] Exact HLV/MIG/CLAV cases are revalidated against the current catalogue; option-conditional expected outcomes are frozen.
- [ ] Adversarial tests are authored and executed only after separate authorization; execution artifacts are retained and independently reviewed.
- [ ] Separate owner approval for normative contract and separate implementation authorization are recorded.

## 9. Current disposition

- O7-D01..D08: **OPEN / NOT SELECTED**.
- ODR-02..06 and ODR-08: **OPEN**.
- Normative source replacement: **NOT PERFORMED**.
- Schema / validator / runtime / workflow / test changes: **NOT AUTHORIZED / NOT PERFORMED**.
- Test execution, migration, filesystem, fixture, cleanup and qualification: **NOT PERFORMED / NOT AUTHORIZED**.
- Runs #2–#5 and historical evidence: **UNCHANGED**.
- HPR-02: **FAIL / BLOCKED**.

**Conclusion:** the alternatives are distinguishable at design level, but no complete option path is yet proven feasible for a terminal PASS in the current architecture. The next valid step is owner review of the decision dependencies and evidence gates, not implementation.
