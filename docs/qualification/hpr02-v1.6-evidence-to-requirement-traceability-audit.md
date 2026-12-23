# HPR-02 v1.6 — Evidence-to-Requirement Traceability Audit

**Status:** Read-only traceability assessment; no new qualification executed  
**Inspection date:** 2026-12-23  
**Base commit:** `54528cc62e63746c294f1ddd9631a57ecf3d7aae`  
**Historical evidence source:** HPR-02 v1.5 / Runs #2–#5  
**Environment inventory source:** HPR-02 v1.4

## 1. Purpose and boundary

This audit maps the recovered Runs #2–#5 evidence to the requirement families and owner decisions it can legitimately inform. It does not create or reinterpret normative requirements. Where the available documents identify an LSI scenario or ODR decision but do not provide a complete normative acceptance clause, this audit records the traceability gap instead of inventing one.

Read-only actions only: repository files and historical artifacts were inspected; no workflow was dispatched, no test/probe was run, no artifact was modified, and no source, schema, fixture, dependency, runtime, cleanup, or user-machine state was changed.

## 2. Evidence classes

| Class | Meaning | Permitted inference |
|---|---|---|
| E1 — byte-level observed | Downloaded artifact bytes and GitHub-recorded ZIP digest agree; archive members can be parsed | Identity/integrity of the downloaded ZIP bytes against the recorded digest, not truth or provenance of internal assertions |
| E2 — artifact-reported | Manifest, trial records, inventory JSON, probe stdout/stderr, journal entries | What the artifact claims was observed or calculated |
| E3 — implementation-derived | Runner source and its correlation predicates at the exact probe source revision | What the runner was designed to check; not independent confirmation that a claim occurred |
| E4 — platform/workflow metadata | GitHub run/job conclusion, workflow revision, runner configuration, artifact metadata | Execution context and upload path facts |
| E5 — independent external observation | Observation independent of the probe/runner/artifact producer and its trust boundary | No E5 evidence identified for Runs #2–#5 |

A SHA-256 match is an integrity check over bytes. It is not an attestation that the producer was correct, that the artifact's semantic claims are true, or that the evidence was retained independently.

## 3. Requirement-to-evidence traceability

### 3.1 LSI scenario claims

| Requirement / scenario family | Runs #2–#4 | Run #5 | Traceability conclusion |
|---|---|---|---|
| LSI-01 — fsync request held in flight | #2 blocked by EROFS; #3 blocked by controller-release timeout; #4 output reached CALL-IN-FLIGHT but runner correlation rejected it | 3/3 runner PASS for the declared fsync case | Narrow positive evidence that the runner accepted three hosted-Linux FUSE CALL-IN-FLIGHT fsync trials at Run #5 source revision |
| LSI-02 — rename while request held, destination absent | #2/#3 blocked; #4 correlation gate rejected evidence | 3/3 runner PASS | Narrow positive evidence for the synthetic destination-absent case only |
| LSI-02 — rename while request held, destination exists | #2/#3 blocked; #4 correlation gate rejected evidence | 3/3 runner PASS | Narrow positive evidence for the synthetic destination-exists case only |
| Request PID / child PID correlation | Reported incompletely or rejected in earlier runs | Run #5 runner checks reported request context PID against child PID | Correlation is asserted by probe output and evaluated by runner code; no independent kernel trace or external observer was identified |
| Child termination and callback-release ordering | Not established for #2/#3; #4 evidence not accepted by stale field vocabulary | Run #5 runner checks kill-while-held, callback phase, termination-after-reply, and return code -9 | Accepted by the runner for nine trials; remains bounded to the probe's synthetic callback sequence |
| Post-kernel filesystem metadata / durability | Not tested | Explicitly excluded by artifact limitations | No evidence |
| Host/kernel crash, power loss, storage-device durability, recovery | Not tested | Explicitly excluded by artifact limitations | No evidence |

The Run #5 runner source at the checked-out source ref confirms the predicates used for acceptance: scenario/case identity, request observed, child alive while held, kill sent while held, callback phase, child termination after callback reply, return code -9, and request/child PID correlation. These are checks over probe-produced evidence fields. They do not constitute an independent observation channel.

### 3.2 Evidence package and integrity claims

| Assertion | Evidence | Strength | Limitation |
|---|---|---|---|
| ZIP downloaded bytes match GitHub artifact digest | Four computed ZIP SHA-256 values match GitHub metadata | E1 + E4 | Does not validate semantic truth or producer trust |
| Nested archive can be parsed and hashed | Nested TAR.GZ digests and archive parsing recorded in v1.5 | E1 | No external attestation of the archive's originating process |
| Inventory reports complete file set | Inventory JSON reports 20 files; manifest reports 19 declared files; no mismatches | E2 | Self-inventory; not an independent completeness oracle |
| Trial journal reports 18 events and complete status | Artifact inventory and journal records | E2 | Runner-local journal, produced in the same evidence-generation trust domain |
| Probe manifest says PASS/BLOCKED | Per-run manifest and trial records | E2 | Outcome is meaningful only within the runner's declared test and acceptance logic |
| Workflow run says SUCCESS | GitHub Actions run/job metadata | E4 | Upload/workflow completion; not equivalent to probe PASS |

## 4. Cross-run reconciliation

| Run | Workflow/job | Probe manifest | Accepted trials | Correct interpretation |
|---|---|---|---:|---|
| #2 | SUCCESS | BLOCKED | 0/9 | Evidence upload completed; all probe trials blocked by read-only filesystem errors |
| #3 | SUCCESS | BLOCKED | 0/9 | Evidence upload completed; controller-release timeout occurred, followed by cleanup-path EROFS |
| #4 | SUCCESS | BLOCKED | 0/9 | Probe outputs reported CALL-IN-FLIGHT, but the runner's stale field expectations rejected all nine correlation checks |
| #5 | SUCCESS | PASS | 9/9 | Runner accepted all nine bounded CALL-IN-FLIGHT trials after the correlation vocabulary was aligned |

Run #4 must not be retroactively relabelled PASS. Run #5 is a later source revision and a distinct execution. The correction demonstrates a runner/probe contract alignment change, not that Run #4's manifest was validly passed at the time.

## 5. ODR decision impact

| ODR | Evidence that can be admitted | Evidence that must not be inferred | Status recommendation |
|---|---|---|---|
| ODR-01 — preservation event vs proof | None of Runs #2–#5 directly tests an HPR-02 preservation proof contract | FUSE trial evidence is not proof that arbitrary FOQ-6 data/configuration was preserved | OPEN |
| ODR-02 — durability tiers | Run #5 supports one named, hosted-Linux FUSE CALL-IN-FLIGHT behavior under the tested fixture and runner | No host-crash, kernel-crash, power-loss, device durability, production backend, recovery, or cross-platform claim | OPEN |
| ODR-03 — Action Observation / independent journal | Local trial-events journal and package inventory provide evidence about this runner's own trial records | They do not establish independent Action Observation, completeness over all FOQ-6 mutations, tamper resistance, or an independent authoritative operation journal | OPEN |
| ODR-04 — canonical JSON | No relevant conformance evidence | Sorted-key JSON serialization in a runner is not RFC 8785/JCS conformance evidence | OPEN |
| ODR-05 — scope serialization/digest | No relevant closure evidence | ZIP or file SHA-256 values are not proof of a domain-separated canonical scope digest | OPEN |
| ODR-06 — zero obligations / zero required tests | The nine-trial matrix shows a non-empty probe plan for these runs | It does not establish completeness of the HPR-02 obligation inventory or authorize a zero-obligation declaration | OPEN |
| ODR-07 — post-finalization telemetry | No finalization protocol is exercised by these runs | Trial journal events are not post-finalization telemetry and do not resolve telemetry placement or dispositive authority | OPEN |
| ODR-08 — decision supersession | No decision lifecycle is exercised | Probe source revisions are not owner-decision supersession | OPEN |
| ODR-09 — mutable fixture classification | The rename scenarios use a synthetic FUSE namespace and report fixture behavior | Fixture namespace state is not preservation of production/user data or an approved mutable-fixture policy | OPEN |

## 6. Evidence gaps and required closure material

The following gaps prevent the recovered evidence from closing HPR-02:

1. **Normative clause binding:** a frozen requirement ID, exact acceptance predicate, scope, and failure model must be linked to each admitted test. This audit uses only the LSI-01/LSI-02 labels exposed by the recovered evidence; it does not claim a complete normative requirement mapping.
2. **Independent observation:** an observer outside the probe/runner trust domain is not present in the reviewed evidence. Define and qualify the source, identity, correlation, completeness, and trust boundary before treating observations as independent.
3. **Journal authority and completeness:** the 18-event local trial journal is useful execution evidence, but there is no proof that it is an authoritative journal for every FOQ-6 filesystem action or that missing actions can be detected independently.
4. **Durability tier:** identify the exact platform, filesystem, storage backend, failure model, and durability claim before selecting additional tests. The current Run #5 scope expressly excludes crash/power-loss durability and production recovery.
5. **Preservation and cleanup:** no recovered run proves installer/updater/uninstaller preservation, rollback, cleanup authorization, or restoration of pre-existing user data/configuration.
6. **Canonicalization and scope binding:** no RFC 8785/JCS conformance, pinned implementation, canonical scope serialization, or domain-separated digest proof is supplied by these artifacts.
7. **Finalization lifecycle:** no atomic boundary freeze, manifest/receipt binding, crash-window handling, idempotent retry, or post-finalization telemetry separation is exercised.
8. **Platform coverage:** the positive result is hosted Ubuntu 24.04 / Python 3.12 and a FUSE fixture. It does not qualify the user's Windows machine or any other deployment platform.

Closure evidence must be collected under separately approved scope and must preserve the historical artifacts. No new qualification is authorized by this audit.

## 7. Admission rules for future evidence

A future evidence item should not be admitted as requirement-closing unless its record includes, at minimum:

- immutable requirement ID and revision;
- exact scope and named failure model;
- source commit and workflow definition revision;
- run ID, attempt, job ID, platform/runtime, and test/probe revision;
- artifact identity and digest with verification method;
- exact acceptance predicate and raw observations supporting each predicate;
- clear distinction between probe-reported, runner-derived, and independently observed fields;
- explicit exclusions and known limitations;
- reviewer/owner disposition recorded separately from automated PASS.

Missing requirement binding, missing source identity, incomplete observation, or an unproven trust boundary must remain BLOCKED rather than being inferred from a green workflow.

## 8. Decision

**Evidence-to-requirement traceability: PARTIAL.** Runs #2–#5 can be mapped to the bounded LSI-01/LSI-02 probe scenarios and their package/runner result layers. They cannot be mapped to a complete HPR-02 normative acceptance set because the reviewed evidence does not supply a frozen, complete requirement-to-test binding.

**HPR-02 remains FAIL / BLOCKED.**

- Run #5: PASS only for nine bounded hosted-Linux FUSE CALL-IN-FLIGHT trials.
- Runs #2–#4: remain BLOCKED.
- E5 independent external observation: NOT IDENTIFIED.
- ODR-01..09: OPEN; no owner decision is closed by this audit.
- Dependency graph: NOT CERTIFIED.
- Normative contract: NOT FROZEN.
- Implementation authorization: NOT GRANTED.

This change adds one documentation file only. No tests, probes, workflows, dependencies, schemas, runtime code, fixtures, filesystem operations, cleanup, installer/uninstaller behavior, or user-machine changes were performed.
