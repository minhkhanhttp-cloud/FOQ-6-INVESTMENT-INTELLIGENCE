# HPR-02 v1.7 — Independent Evidence & Trust Boundary Audit

**Status:** Read-only trust-boundary assessment; no qualification executed  
**Inspection date:** 2026-12-23  
**Base commit:** `54528cc62e63746c294f1ddd9631a57ecf3d7aae`  
**Historical runs:** #2–#5, workflow ID `463569908`  
**Related audits:** HPR-02 v1.4, v1.5 and v1.6

## 1. Purpose and safety boundary

This audit identifies the actors and trust boundaries involved in producing, evaluating, packaging, hosting, and reviewing the historical FUSE qualification evidence. It asks whether the available evidence contains an observation independent of the probe/runner that could corroborate the claims used for a PASS.

This is a read-only assessment. It does not dispatch workflows, run tests or probes, alter historical artifacts, change source/schema/fixtures/dependencies, or touch user-machine data. The audit does not approve an implementation or authorize a new qualification.

## 2. System actors and trust domains

| Actor / layer | Observed responsibility | Trust classification | What it can establish | What it cannot independently establish |
|---|---|---|---|---|
| Workflow definition on `main` | Selects source ref, provisions hosted runner, invokes runner, creates inventory/archive, uploads artifact | T1 — orchestration | Workflow configuration, selected ref input, declared execution sequence, workflow/job result | Truth of probe claims or correctness of the test's semantic assumptions |
| GitHub-hosted Ubuntu runner | Executes workflow and probe processes | T2 — execution host | Execution environment facts available in job logs and metadata | Independent confirmation of events when the same runner executes and records the probe |
| Probe process | Creates synthetic FUSE fixture, controls child process and callback, emits JSON/stdout/stderr | T3 — observation producer | Its own process-visible state and values exposed by the FUSE fixture/API | Independent verification of its own claims; production filesystem or power-loss behavior |
| Qualification runner | Parses probe output and applies correlation predicates; writes records and manifest | T3 — evaluator in same execution domain | Whether parsed fields satisfy the coded predicates and process exit conditions | Independent validation of the probe output or hidden/unreported events |
| Read-only inventory tool | Walks the evidence directory, hashes files, checks manifest and journal structure | T3 — same-host verifier | Readability, file-set consistency and journal/manifest structural checks at inventory time | Authenticity, semantic truth, independent completeness, or tamper resistance before inventory |
| GitHub Actions artifact service | Stores uploaded ZIP artifact and exposes metadata/digest/expiry | T4 — platform custody | Downloaded bytes match the platform-reported artifact digest; artifact metadata and retention status | Truth of the contents or independent observation of the original FUSE event |
| Audit/reviewer | Reads repository source, metadata and recovered artifact bytes | T5 — post-run review | Cross-checks source, metadata, digests, and internal consistency | Reconstructs an event that was never independently recorded |

T1–T5 are labels for this audit only; they are not an approved HPR-02 trust taxonomy or normative schema.

## 3. Observed trust-boundary properties

### 3.1 Workflow source selection

The workflow definition is on `main` at `54528cc62e63746c294f1ddd9631a57ecf3d7aae`. It accepts a `source_ref` string, validates branch-name syntax, checks that a remote branch exists, and then checks out that ref.

The historical runs used different source refs and commits:
- Run #2: `test/integrated-updater-crash-matrix-v0.1`, SHA `6b1240edda509df730e1f25e0a7d80f8ace630e4`.
- Run #3: `test/lsi-fuse-phase-instrumentation-v0.1`, SHA `072736dd4de10f853384ec0328e90a21f93ad67c`.
- Run #4: `test/lsi-fuse-callback-release-order-v0.1`, SHA `5f9d778bae650643379619a98390c013cf375336`.
- Run #5: `test/lsi-fuse-callback-release-order-v0.1`, SHA `81503b6cc9989375cbab374acf3a104868c1f5d8`.

The run records distinguish the workflow-definition head SHA from the checked-out probe source SHA. This is essential provenance and must remain explicit.

**Residual risk:** the workflow input is a branch ref, not an immutable commit SHA input. The workflow checks that the branch exists before checkout, but the reviewed workflow does not bind the input to a previously approved immutable source digest in a signed run authorization. The historical commit SHAs were recovered after execution. This audit does not claim that a ref race occurred; it records that branch-name selection alone is weaker than immutable source authorization.

### 3.2 Probe and runner share an execution trust domain

The probe emits structured fields including request observation, child PID, FUSE request context, callback phase, kill state, and child return code. The runner parses those fields and evaluates correlation predicates. Both execute on the same hosted runner and the runner's manifest records the evaluation.

The runner checks are useful and fail closed for missing or mismatched fields. However, a field produced by the probe and evaluated by the runner is not independent corroboration. The runner can validate consistency between reported fields and expected values, but the same execution domain remains responsible for producing and judging the evidence.

### 3.3 Inventory is structural, not an independent observer

The inventory tool reads the evidence directory after the probe runner has completed, hashes regular files, checks for unsafe entries, and reconciles the local journal and manifest. It writes the inventory report to stdout for the workflow to upload.

This can detect certain file omissions, mismatches, malformed journal lines, and unreadable files at inventory time. It does not prove:
- that the probe's semantic assertions are true;
- that every relevant filesystem action was recorded;
- that the journal was not altered before inventory;
- that the inventory tool and runner have independent trust roots;
- that evidence remains available after artifact retention expires.

### 3.4 Artifact service proves custody/integrity only within its interface

For Runs #2–#5, the downloaded ZIP SHA-256 matched the digest exposed by GitHub artifact metadata. The ZIP and nested archive were parseable. This is strong evidence that the inspected bytes match the platform-reported digest for the downloaded artifact.

It is not a producer attestation, signed probe transcript, external event witness, or proof that a PASS assertion is semantically correct. The artifact service receives files generated by the same workflow execution; it does not independently witness the FUSE callback or child-process lifecycle.

### 3.5 Workflow success is a different result layer

The workflow deliberately continues to inventory/archive evidence after a failing runner result and uploads the evidence with an `always()` step. Therefore:
- workflow/job SUCCESS can coexist with a probe manifest BLOCKED;
- artifact upload success means evidence collection/upload completed, not that the qualification passed;
- only Run #5's manifest and runner predicates report 9/9 PASS within the bounded probe scope.

This distinction is confirmed by Runs #2–#4 and must be preserved in all later reporting.

## 4. Independent-observation assessment

| Candidate observation | Independent of probe? | Independent of runner? | Assessment |
|---|---:|---:|---|
| Probe JSON/stdout/stderr | No | Partly as parsed data, but same producer chain | Self-reported evidence |
| Runner trial record and manifest | No | No | Derived evaluation |
| Runner-local append-only trial journal | No | No | Useful local execution trace; not independent operation journal |
| Inventory report | No | No | Same-host structural validation |
| GitHub job logs/status | Yes, as platform metadata; no, as semantic witness | Yes for workflow metadata only | Independent evidence of workflow execution/result, not of the underlying FUSE event |
| GitHub artifact digest | Yes, as platform-reported byte digest | Yes for stored-byte identity | Integrity/custody metadata, not semantic attestation |
| Post-run source review | Yes, as code review | Yes | Establishes what code was present, not what happened at runtime |
| Independent kernel/FUSE observer or separately controlled witness | Not present in reviewed Runs #2–#5 | Not present | E5 evidence NOT IDENTIFIED |

**Finding:** no independent external observation was identified that corroborates the decisive FUSE request/callback/child-termination sequence. There are independent platform metadata signals about workflow and artifact handling, but they do not independently witness the qualification event.

## 5. Trust-boundary failure modes

The following are risks to address in a future design, not claims that an attack or tampering event occurred:

1. **Source substitution / ref movement:** branch-based source selection can make the intended source ambiguous unless the exact commit is approved and bound to the run before execution.
2. **Self-attestation:** a probe can emit a false or incomplete field; the runner can consistently accept it if the acceptance predicate depends only on that field.
3. **Shared-host compromise or process interference:** probe, runner, inventory and archive generation share a hosted-runner execution environment. A compromise in that domain could affect multiple evidence layers.
4. **Pre-inventory alteration:** a structurally valid hash manifest can faithfully describe bytes that were already altered before inventory.
5. **Incomplete event coverage:** an internally complete trial journal can omit an action class it was never designed to observe.
6. **Retention loss:** the workflow sets artifact retention to 30 days. A digest and artifact metadata do not themselves provide long-term preservation after expiry.
7. **Unpinned action implementation:** workflow references use major-version action tags such as `actions/checkout@v4`, `actions/setup-python@v5`, and `actions/upload-artifact@v4`; the workflow file does not pin those actions to immutable commit SHAs. This is a reproducibility and supply-chain boundary, not evidence that the actions were malicious.
8. **Reviewer/platform concentration:** GitHub metadata, artifact custody and repository source are valuable corroboration, but several evidence layers still depend on the same provider/account trust boundary.

## 6. Minimum design requirements before claiming independent evidence

These are proposed qualification gates, not owner-approved decisions or implementation instructions.

- **Immutable execution identity:** bind the workflow definition SHA, probe source SHA, dependency resolution, action implementation SHAs, input parameters, and run authorization to one immutable run identity before execution.
- **Independent witness:** define an observer outside the probe/runner process and preferably outside the same mutable execution domain. Specify what it observes, how it correlates PID/request/callback events, and how its identity and records are authenticated.
- **Signed provenance:** provide a verifiable attestation binding source identities, workflow identity, environment, inputs, outputs, artifact digests, and builder identity. A signature authenticates provenance claims; it does not by itself prove the test's semantic correctness.
- **Evidence chain of custody:** preserve raw evidence, digest it at capture, bind it to the run identity, record custody transitions, and verify it after transfer. Define key ownership, rotation, revocation, and verification policy.
- **Independent completeness check:** establish which event classes must be observed and how missing, duplicated, reordered, or uncorrelated events are detected by a component outside the producer.
- **Retention policy:** define retention and archival guarantees for raw evidence, manifests, witness records, attestations, and verification keys; 30-day workflow artifact retention alone is not a durable archive policy.
- **Trust separation:** document threat model, administrator access, credential scope, runner isolation, artifact permissions, and recovery process. Do not call two processes independent merely because they are separate executables.
- **Failure-closed admission:** missing witness data, invalid signatures, source mismatch, incomplete chain of custody, or unknown trust boundary must result in BLOCKED, never inferred PASS.

Do not implement these gates until the relevant owner decisions, scope, and authorization are explicitly resolved.

## 7. ODR impact

| ODR | Trust-boundary finding | Status |
|---|---|---|
| ODR-01 — preservation event vs proof | No independent proof of preservation or restore state in Runs #2–#5 | OPEN |
| ODR-02 — durability tiers | Run #5 remains bounded CALL-IN-FLIGHT evidence; no independent durability witness or power-loss/host-crash evidence | OPEN |
| ODR-03 — Action Observation / independent journal | Probe, runner and inventory share one execution domain; no independent authoritative operation journal identified | OPEN |
| ODR-04 — canonical JSON | No JCS conformance or signed canonical payload evidence | OPEN |
| ODR-05 — scope serialization/digest | Artifact hashes do not bind a canonical, domain-separated requirement scope | OPEN |
| ODR-06 — zero obligations | No independently verified complete obligation inventory | OPEN |
| ODR-07 — post-finalization telemetry | No finalization/telemetry trust boundary exercised | OPEN |
| ODR-08 — decision supersession | No owner-decision provenance or supersession flow exercised | OPEN |
| ODR-09 — mutable fixture | Synthetic fixture events are not independently witnessed production-data preservation | OPEN |

## 8. Decision

**Independent evidence status: NOT ESTABLISHED.** Platform metadata and artifact digest provide useful corroboration of workflow execution and stored-byte identity. They do not independently corroborate the semantic FUSE event sequence.

**Trust-boundary status: PARTIAL / INSUFFICIENT FOR HPR-02 CLOSURE.**

- E5 independent external observation: NOT IDENTIFIED.
- Run #5: remains PASS only for nine bounded hosted-Linux FUSE CALL-IN-FLIGHT trials under the existing probe/runner trust domain.
- Runs #2–#4: remain BLOCKED.
- ODR-01..09: OPEN; no owner decision is closed by this audit.
- HPR-02: FAIL / BLOCKED.
- Dependency graph and normative contract: NOT CERTIFIED / NOT FROZEN.
- Implementation authorization: NOT GRANTED.

This change adds one documentation file only. No workflow, test, probe, dependency, schema, runtime, fixture, artifact, cleanup behavior, or user-machine state was changed. Historical evidence and prior PRs remain untouched.
