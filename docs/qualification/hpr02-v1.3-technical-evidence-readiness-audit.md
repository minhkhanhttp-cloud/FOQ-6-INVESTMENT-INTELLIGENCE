
# HPR-02 v1.3 — Technical Evidence Readiness Audit

**Status:** Non-normative evidence plan; no owner decision or technology selection is made.  
**Disposition:** HPR-02 remains **FAIL / BLOCKED**. Implementation authorization: **NOT GRANTED**.  
**Review basis:** HPR-02 proposal chain through PR #85, especially ODR-02/03/04 in PR #84 and readiness ratings in PR #85.  
**Scope:** Design-level evidence requirements only. No code, dependency, runtime, storage, filesystem, fixture, test or workflow changes.

## 1. Executive result

| Decision | Current state | Main evidence gap | Safe conclusion |
|---|---|---|---|
| ODR-02 — durability tiers | R1 / OPEN | No selected platform/storage matrix, declared failure model or measured tier evidence | Do not claim durability beyond the exact observed test boundary |
| ODR-03 — action observation and journal | R1 / OPEN | No identified independent journal source, completeness argument or correlation/error model | An observation record alone cannot prove complete execution history |
| ODR-04 — canonical JSON | R1 / OPEN | No pinned implementation, conformance results, dependency review or compatibility decision | RFC 8785 remains a candidate, not an approved profile |

These gaps can be investigated in parallel. They are not independent at contract-freeze time: ODR-04 is a hard prerequisite for ODR-05; ODR-02/03/04 feed ODR-07's finalization/receipt boundary.

No technology, package, platform, filesystem, storage backend, journal implementation or canonicalization library is selected here.

## 2. Evidence maturity

- **E0 — assertion:** prose claim without reproducible evidence.
- **E1 — specified:** test method, threat model, scope and expected outcomes are written.
- **E2 — observed:** reproducible results exist for a named environment and exact revision.
- **E3 — independently checked:** a separate verifier reproduces the result and checks identity/provenance.
- **E4 — bounded qualification:** supported claims, exclusions and failure behavior are accepted for a declared platform matrix.

A decision can reach owner-review readiness only when material claims are at least E1. Claims about actual platform/library behavior require E2/E3. E4 is required before a durability tier or implementation guarantee is treated as qualified. E0 must never be represented as a passed test.

## 3. ODR-02 — Durability tier evidence plan

### 3.1 Claim model

Durability is not a single Boolean. Every tier must name the failure boundary it has actually survived. Distinguish at minimum:

1. Data visible to the writing process.
2. Data readable after writer close and independent reopen in the same live environment.
3. Data surviving a process crash.
4. Data surviving an operating-system or host crash.
5. Data surviving power loss.
6. Data surviving storage-device or remote-service failure.

These are distinct claims. Evidence for a lower tier does not imply a higher tier. A successful write, close, checksum, upload response or sync call is not sufficient by itself to prove a higher failure model.

### 3.2 Mandatory tier declaration

| Field | Required content |
|---|---|
| tier_id / revision | Stable tier identity and immutable revision |
| claim | Exact durability statement; no ambiguous “durable” without a boundary |
| failure_model | Events the tier claims to tolerate |
| exclusions | Process, OS, host, power, device, network, service, region and operator failures not covered |
| platform_matrix | OS/kernel/runtime, filesystem or storage service, mount/configuration and relevant versions |
| write_protocol | Exact write, flush/sync, close, rename and directory-entry sequence where applicable |
| verification_protocol | Independent reopen/read-back, byte-length and digest checks |
| identity | Run, artifact, writer, verifier, environment and storage identity |
| evidence_retention | Evidence location and its own durability claim |
| limitations | Known gaps and conditions invalidating the claim |
| qualification_tests | Test IDs, fault injection, expected outcomes and retained run evidence |

Do not infer platform guarantees from API names. Platform/storage documentation and empirical qualification must agree.

### 3.3 Proposed adversarial test catalogue

These are test classes, not tests already run.

| ID | Threat / fault | Required observation | Expected safe result |
|---|---|---|---|
| D-01 | Truncated/partial artifact | Reopened byte length or digest differs from manifest | Reject artifact; tier not satisfied |
| D-02 | Writer reports success but independent read-back fails | Verifier cannot read exact bytes | BLOCKED or FAIL under the approved missing-vs-contradictory evidence rule |
| D-03 | Close/flush ordering defect | Evidence captured before required boundary | Do not claim tier; BLOCKED |
| D-04 | Rename/metadata persistence gap | Content exists but required name/manifest entry is absent after declared failure test | Tier not qualified |
| D-05 | Duplicate/conflicting artifact identity | Different byte streams claim same immutable identity | FAIL; preserve both observations |
| D-06 | Evidence store unavailable | Required evidence cannot be retrieved | BLOCKED; no PASS |
| D-07 | Fault outside claimed model | Injected fault is explicitly excluded | Record as out-of-scope; not proof of tier |
| D-08 | Evidence altered after closure | Digest/identity differs from receipt | FAIL; retain original and conflicting observation |

Higher tiers require fault injection matching the named failure model and supported platform matrix. A process-only test cannot establish host-crash or power-loss durability.

### 3.4 Required evidence bundle and exit condition

The bundle must contain the tier declaration, platform matrix, exact procedure and test revision, raw logs, fault-injection record, artifact inventory (identity/length/digest), independent read-back, environment/storage configuration, limitations and reviewer sign-off.

**ODR-02 closure:** the owner may choose a narrowly worded tier only after evidence exists for its declared scope. If no higher tier is proven, use the lower proven tier or classify the affected operation BLOCKED. No tier is currently claimed as qualified by this audit.

## 4. ODR-03 — Action observation and independent journal evidence plan

### 4.1 Completeness problem

An Action Observation describes an observed action; it does not prove that every action was observed. If observation and execution share a failure mode or source of truth, a missing record may be indistinguishable from an action that never occurred.

The decision package must identify the journal producer, why it is independent enough for the threat model, and how missing, duplicate, reordered, conflicting or forged records are detected.

### 4.2 Required source and trust model

| Question | Evidence required |
|---|---|
| Who emits the journal entry? | Named component/process and version |
| Can the executor suppress or rewrite it? | Permission boundary and adversarial analysis |
| Is it independent of Action Observation? | Separate source/capture path or independently verifiable mechanism |
| What is the completeness boundary? | Start/end markers, sequence domain, expected count or equivalent closure proof |
| How are records correlated? | Immutable run/obligation/decision/operation/scope identities |
| How is ordering established? | Monotonic sequence or explicitly bounded ordering model |
| How are gaps detected? | Missing sequence, missing terminal marker, count/digest or equivalent |
| How are duplicates handled? | Idempotency identity and duplicate/conflict classification |
| How is integrity checked? | Provenance, digest/signature where applicable, access control and verifier |
| What if journal is unavailable? | BLOCKED; never infer that no action occurred |

Two copies of the same executor-generated event are not independent evidence merely because they are stored in separate files.

### 4.3 Minimum record relationship

- One immutable decision binds one obligation, one planned operation and one exact scope.
- Each Action Observation binds the same run, obligation, decision, operation and scope.
- Each journal entry correlates to the relevant observation using a stable correlation identity.
- A journal entry without a corresponding observation, or an observation without the required journal entry, is visible as a discrepancy.
- The contract must decide whether multiple low-level journal entries can belong to one operation and how partial execution is represented.

This is a design constraint for owner review, not an accepted schema.

### 4.4 Proposed adversarial test catalogue

| ID | Threat / fault | Required observation | Expected safe result |
|---|---|---|---|
| J-01 | Action occurs but observation is suppressed | Journal shows operation without observation | FAIL; preserve journal and mismatch |
| J-02 | Observation fabricated without execution | No trusted journal counterpart | FAIL or BLOCKED if journal unavailable; never PASS |
| J-03 | Journal entry omitted | Sequence/count/closure check detects gap | BLOCKED or FAIL under approved rule |
| J-04 | Duplicate observation | Same identity repeated | Allow only if byte-identical and explicitly idempotent; conflicting duplicate = FAIL |
| J-05 | Reordered events | Ordering constraints violated | Reject or BLOCKED; do not silently sort away evidence |
| J-06 | Cross-run/cross-obligation replay | IDs mismatch frozen plan/authorization | FAIL |
| J-07 | Scope substitution | Observation/journal digest differs from approved scope | FAIL |
| J-08 | Journal unavailable or truncated | Completeness cannot be established | BLOCKED; no PASS |
| J-09 | Shared compromise/failure | Same control can erase executor and journal evidence | Reject or narrow independence claim |
| J-10 | Unauthorized/out-of-scope action | Trusted record shows action outside authorization | FAIL; preserve evidence and prohibit cleanup |

### 4.5 Required evidence bundle and exit condition

Require an architecture/data-flow diagram (executor, observation producer, journal producer, storage, verifier); threat model and trust boundaries; examples for success, partial execution, no-op, refusal, failure and recovery; completeness/sequence algorithm; correlation vectors; adversarial results for suppression, fabrication, replay, duplication and unavailability; retained raw journal and independent verifier output.

**ODR-03 closure:** no approval until there is a credible completeness argument and explicit fail-closed behavior. If independent observation cannot be established, narrow the claim and block any decision relying on unproven execution completeness.

## 5. ODR-04 — Canonical JSON evidence plan

### 5.1 Candidate is not approval

RFC 8785 JSON Canonicalization Scheme (JCS) is the candidate recorded in PR #84, not an accepted project dependency. Before selection, prove that a specific implementation conforms in the actual supported runtime and that the contract's data model fits the profile.

Canonicalization must not silently normalize invalid or ambiguous input into an apparently valid identity.

### 5.2 Required profile decisions

| Topic | Required explicit rule |
|---|---|
| Input encoding | UTF-8 policy and invalid-byte handling |
| Duplicate object keys | Reject before canonicalization; define parser behavior |
| Unicode | Exact permitted input and escaping behavior; no undocumented normalization |
| Numbers | Numeric domain, precision limits, exponent handling and negative-zero behavior |
| Object member ordering | Canonical ordering per selected profile |
| Strings and escaping | Exact canonical output behavior |
| Null vs absent | Schema semantics must distinguish or explicitly equate them |
| Arrays | Ordering preserved unless schema defines another representation |
| Unsupported values | Reject; no coercion of NaN, infinity or implementation-specific values |
| Versioning | Profile ID/version and implementation identity recorded with digest |
| Digest | Domain separation and algorithm/version explicit; hash canonical bytes |

### 5.3 Minimum conformance vectors

Include empty object/array; nested objects with unsorted keys; Unicode BMP and supplementary-plane strings; escaped control characters and quotation/backslash; numeric boundaries and exponent notation; negative zero and precision boundaries; null/absent/empty distinctions; duplicate keys at multiple nesting levels; invalid UTF-8 and malformed JSON; values outside the schema's data model; same logical input across supported runtimes; byte-for-byte canonical output and digest equality.

Each vector must include source bytes, semantic value where applicable, expected accept/reject, canonical bytes for accepted cases, digest profile and expected digest. Expected outcomes must be frozen before execution.

### 5.4 Dependency and implementation qualification

Before pinning a library, review exact package/version/source/release provenance; license and maintenance; security advisories and known defects; runtime/platform support; transitive dependencies and reproducible lockfile; published and project-specific conformance vectors; independent implementation cross-check where practical; and upgrade policy. A version change triggers conformance rerun and profile review.

No library is named or selected here because the available proposal record does not establish the project's actual runtime and dependency constraints.

### 5.5 Proposed adversarial test catalogue

| ID | Threat / fault | Required observation | Expected safe result |
|---|---|---|---|
| C-01 | Duplicate-key ambiguity | Parser receives repeated member name | Reject before identity/digest acceptance |
| C-02 | Cross-runtime disagreement | Same accepted input produces different canonical bytes | FAIL conformance |
| C-03 | Numeric precision loss | Input rounded/coerced silently | Reject or explicitly constrain domain |
| C-04 | Unicode disagreement | Canonical output differs across implementations | FAIL conformance |
| C-05 | Null/absent confusion | Distinct schema states collapse unexpectedly | Reject profile or revise schema semantics |
| C-06 | Invalid encoding | Malformed UTF-8 replaced or implicitly accepted | Reject input |
| C-07 | Unsupported numeric values | NaN/infinity/out-of-domain number accepted | Reject input |
| C-08 | Digest profile substitution | Bytes labelled under different algorithm/profile | FAIL identity validation |
| C-09 | Dependency drift | Runtime uses unpinned/changed implementation | BLOCKED until qualified |
| C-10 | Canonical bytes mutated after digest | Recomputed digest differs | FAIL; preserve original and mismatch |

### 5.6 Required evidence bundle and exit condition

Require chosen profile/version; pinned package/runtime metadata and provenance; positive/negative vectors; raw output and byte comparison; independent cross-implementation results; security/compatibility review; and upgrade/requalification policy.

**ODR-04 closure:** accept a profile only after required vectors pass on the declared runtime matrix and the owner explicitly accepts its data-model constraints. Until then, no ODR-05 scope digest or receipt digest is normative.

## 6. Cross-decision interactions

| Interaction | Required closure |
|---|---|
| ODR-02 → ODR-07 | Receipt/manifest storage claim cannot exceed proven evidence durability tier |
| ODR-03 → ODR-07 | Finalization must prove action/journal stream completeness through declared boundary |
| ODR-04 → ODR-05 | Scope bytes/digest require accepted canonicalization profile |
| ODR-04 → ODR-07 | Manifest/receipt digests require the same accepted, versioned canonical byte profile |
| ODR-02 + ODR-03 + ODR-04 | Recovery cannot infer missing evidence, fabricate journal closure or use unapproved canonicalization |

No dependent decision is automatically accepted when a prerequisite closes. Exact revisions and evidence references must be bound in the approval register.

## 7. Evidence package manifest

Each ODR evidence package should include:

1. Decision ID and evidence-package revision.
2. Exact source PR/document revision and commit SHA.
3. Claim register with claim IDs, scope and exclusions.
4. Platform/runtime/dependency inventory as applicable.
5. Test plan frozen before execution.
6. Test IDs, expected outcomes and threat mapping.
7. Raw logs, machine-readable results and artifact inventory.
8. Artifact identity, byte length, digest and provenance.
9. Independent verifier identity and result.
10. Known gaps, deviations and rejected claims.
11. Proposed owner decision and affected downstream decisions.

Evidence is append-only and revision-bound. Corrections create a new evidence revision; they do not overwrite prior results. Failed or incomplete tests remain visible.

## 8. Readiness matrix and exit criteria

| Decision | Before owner decision | Before implementation authorization |
|---|---|---|
| ODR-02 | E1 tier specification plus E2/E3 evidence for claimed platform behavior; explicit exclusions | E4 bounded qualification for each supported tier/platform; storage/recovery mapped to contract |
| ODR-03 | E1 trust/completeness model plus E2/E3 adversarial evidence for selected source | E4 qualified journal/observation correlation and failure handling |
| ODR-04 | E1 canonical profile plus E2/E3 conformance on target runtime(s) | Pinned dependency, reproducible lock, complete regression vectors and approved upgrade policy |

A decision may instead be rejected or deferred. Deferral must specify affected functionality as disabled/BLOCKED, with no route to PASS based on missing evidence.

## 9. Current closure

- ODR-02: **OPEN / R1** — no platform/failure-model qualification evidence supplied.
- ODR-03: **OPEN / R1** — no independent journal source or completeness proof supplied.
- ODR-04: **OPEN / R1** — no pinned implementation or conformance result supplied.
- ODR-05: **BLOCKED by ODR-04**.
- ODR-07: **BLOCKED by ODR-02/03/04/05/06/08**.
- Dependency graph: **NOT CERTIFIED**.
- Normative contract: **NOT FROZEN**.
- Implementation authorization: **NOT GRANTED**.
- HPR-02: **FAIL / BLOCKED**.

This audit does not assert that the project currently has or lacks a particular platform capability or library. It records what must be evidenced before making such a claim.

## 10. Scope and preservation statement

This proposal adds one Markdown document on a new branch from main. It does not modify existing PRs, branches, Runs #2–#5, historical evidence, schemas, validators, runtime, workflows, dependencies, lockfiles, tests, migrations, fixtures, filesystem behavior, installers, uninstallers or cleanup. No test is executed or represented as passed. No user data is accessed or changed.

## 11. Next safe step

Prepare separate evidence dossiers for ODR-02, ODR-03 and ODR-04 using the exact runtime, platform and storage context already declared by the project. If those facts are not documented, first perform a read-only repository inventory and report unknowns; do not infer or install dependencies. Once dossiers reach the stated evidence threshold, submit decision options to the owner. ODR-05 and ODR-07 remain gated until prerequisites are explicitly accepted.
