# FOQ-6 Update Qualification Harness Design v0.1

## 1. Status, intent, and non-authorization

**Status:** design proposal; documentation only.

This document defines a safe, reproducible harness architecture for executing the lifecycle qualification plan. It does not implement an installer, updater, rollback engine, recovery service, TPM integration, or production runtime. It does not authorize destructive tests, execution on the owner's daily-use computer, deletion of user data, production lock changes, workflow changes, or a qualification PASS.

The harness must enforce the existing owner requirement: installation, update, repair, migration, rollback, and uninstall must preserve user data and unrelated host state. When ownership, fixture identity, or safety is uncertain, the harness stops and preserves evidence.

Related contracts:
- `FOQ6_INSTALL_UPGRADE_UNINSTALL_DATA_SAFETY_CONTRACT_V0.1.md`
- `FOQ6_UPDATE_ROLLBACK_LIFECYCLE_CONTRACT_V0.1.md`
- `FOQ6_UPDATE_LIFECYCLE_QUALIFICATION_PLAN_V0.1.md`

## 2. Design principles

1. **Isolation first:** destructive or fault-injection cases run only in disposable VMs or explicitly provisioned disposable test volumes.
2. **No ambient authority:** the runner receives only the minimum permissions needed for the current test tier.
3. **Fixture ownership is proven, not guessed:** every mutable target is identified by a generated run ID, fixture ID, volume identity, and signed/hashed manifest.
4. **Evidence before cleanup:** evidence is flushed and validated before any fixture teardown is considered.
5. **Append-only run evidence:** a run never overwrites a prior run directory or prior artifact.
6. **Determinism:** inputs, build identity, configuration, fault point, and expected outcome are declared before execution.
7. **Fail closed:** missing prerequisites, ambiguous ownership, unexpected host state, evidence-write failure, or unsupported platform produces BLOCKED or FAIL as specified; never silently skips a safety check.
8. **Truthful qualification:** mocks, process termination, VM power-off, and physical power-loss testing are distinct evidence classes.
9. **No real user data:** fixtures contain synthetic records only. No brokerage exports, credentials, personal files, or production databases.
10. **No implicit downgrade:** Profile H tests cannot silently fall back to Profile L when a freshness primitive is unavailable.

## 3. Harness component model

The harness is composed of separately testable components:

- **Coordinator:** loads a versioned test-case manifest, validates prerequisites, assigns a unique run ID, and sequences steps.
- **Environment adapter:** describes the execution target (unit process, disposable Windows VM, physical qualification host). It must report actual OS edition/build, architecture, filesystem, runtime, and virtualization state.
- **Fixture manager:** creates isolated directories, synthetic databases, sentinel files, and disposable volumes/VM snapshots. It records immutable fixture identity before tests start.
- **Ownership verifier:** checks that every target to be mutated belongs to the current fixture. It refuses broad path patterns, unresolved reparse points, unexpected volume changes, and ambiguous identities.
- **Subject adapter:** invokes the candidate installer/updater/rollback/uninstaller interface. In early tiers this may be a fake or instrumented test subject; such results must be labelled accordingly.
- **Fault injector:** activates only named, predeclared fault points. It supports controlled exception, process termination, child-process termination, simulated I/O failure, and VM-level interruption only where the environment adapter explicitly supports them.
- **Sentinel verifier:** compares pre/post manifests and verifies content hashes, lengths, metadata, and expected ownership boundaries.
- **Evidence writer:** writes structured event records and artifacts to a run-unique evidence directory; uses durable writes where supported and reports durability limitations.
- **Result classifier:** derives PASS, FAIL, BLOCKED, or NOT RUN from machine-readable assertions and prerequisite results. It cannot promote an inconclusive run to PASS.
- **Cleanup gate:** permits teardown only after evidence validation and a fresh ownership check; otherwise it leaves the fixture intact for inspection.

No component may infer ownership solely from a filename prefix, display name, or path substring.

## 4. Execution tiers and evidence labels

| Tier | Environment | What it can establish | What it cannot establish |
|---|---|---|---|
| T0 | Static checks and pure unit tests | Schema validity, state-machine logic, path-policy decisions, deterministic serialization | Real Windows filesystem or crash behavior |
| T1 | Isolated process with synthetic fixtures and injected failures | Component interactions, controlled error paths, process-exit recovery logic | Kernel crash, storage-controller behavior, physical power loss |
| T2 | Disposable Windows VM with snapshots | Actual Windows APIs and filesystem behavior within the recorded VM configuration; VM reset/power-off scenarios | Physical host power-loss guarantees or all hardware/storage combinations |
| T3 | Dedicated disposable physical Windows host; TPM tests only with explicit lab provisioning | Host-specific behavior and explicitly tested TPM/freshness integration | Universal support beyond the exact recorded hardware/firmware/configuration |
| T4 | Production deployment | Operational observation under a separately approved release and rollout plan | Must not be used as a substitute for pre-release destructive qualification |

Every result records its tier. A T0/T1 PASS is never represented as T2/T3 evidence. T4 is outside this harness design and requires a separate production release authorization.

## 5. Run identity and immutable evidence layout

Each execution receives a cryptographically random run identifier generated once by the coordinator. The evidence root is unique and created with create-new semantics; collisions cause BLOCKED rather than reuse.

Suggested layout:

```text
evidence/
  <run-id>/
    run-manifest.json
    environment.json
    test-plan.snapshot.json
    events.jsonl
    assertions.json
    sentinel/
      before.json
      after.json
      comparison.json
    subject/
      stdout.log
      stderr.log
      exit-status.json
    fault-injection/
      declaration.json
      activation.json
    artifacts/
    result.json
    evidence-checksums.sha256
```

Rules:
- The run manifest records harness version, schema version, test-plan digest, source commit, subject/package digest, run ID, tier, profile, and start time.
- Each event includes monotonic sequence number, UTC timestamp, component, test ID, event type, and structured fields. Sensitive values are redacted at source.
- Events are append-only. If the writer cannot append or flush as required, the test stops and cannot PASS.
- Artifacts use create-new names. Existing files are never overwritten.
- The final checksum manifest covers all closed evidence files except itself; the manifest is then written last. A separate detached checksum may be emitted by the CI job.
- Evidence is retained on failure and BLOCKED outcomes. Retention/garbage collection is a separate policy and is not implemented by test cleanup.
- Never place secrets, tokens, private keys, personal data, or real portfolio data in evidence.

## 6. Test-case manifest contract

Each test case is data-driven and versioned. Required fields:

- `test_id`: stable unique identifier from the qualification plan.
- `case_version`: semantic version for the test definition.
- `tier_min` and permitted environment constraints.
- `profile`: L, H, or both.
- `subject_version` and expected package identity.
- `fixture_spec`: exact synthetic fixture recipe and expected ownership identifiers.
- `preconditions`: machine-verifiable prerequisites.
- `steps`: named actions with bounded timeouts.
- `fault_points`: explicit fault injection declarations, or an empty list.
- `assertions`: required invariants and expected state transitions.
- `cleanup_policy`: preserve, or fixture-only teardown after evidence gate.
- `expected_result`: PASS criteria and explicit BLOCKED conditions.

The manifest is validated against a pinned schema before any fixture is created. Unknown fields, unsupported schema versions, missing assertions, wildcard destructive targets, or unbounded commands cause BLOCKED.

## 7. Synthetic fixtures and sentinel strategy

Fixture types:
- synthetic application install tree with generated marker files;
- synthetic user-data directory containing deterministic text and binary payloads;
- synthetic SQLite database with known rows, schema version, and transaction state;
- synthetic updater journal and staged package;
- unrelated-host sentinel tree representing files and settings the subject must not alter;
- synthetic configuration and trust-state records for Profile L/H unit and integration tests.

For each file sentinel record:
- fixture ID and logical role;
- relative path under the fixture root;
- file type and expected owner;
- byte length and cryptographic content hash;
- required metadata where relevant;
- whether mutation is permitted for the specific test.

For databases, capture logical integrity checks, schema version, row counts and deterministic content digest. A raw file hash alone is insufficient for a live SQLite database, especially with WAL or rollback-journal activity. Capture a quiescent baseline and post-test logical verification; preserve WAL/journal artifacts on abnormal termination.

Unrelated-host sentinels must remain unchanged unless the test explicitly declares a narrowly scoped expected mutation. Any undeclared difference is FAIL. A sentinel outside the verified fixture boundary is read-only and must never be used as a cleanup target.

## 8. Fault-injection contract

Fault injection is explicit, deterministic, and observable:
- each fault has a stable ID, trigger condition, activation point, and expected interruption class;
- the injector records intent before activation and outcome after control returns, where possible;
- the subject must expose test-only fault hooks that are disabled in production builds, or the environment adapter must provide an external interruption mechanism;
- test hooks must not be reachable through normal production configuration;
- a test that declares a fault but cannot prove activation is BLOCKED, not PASS.

Interruption classes must remain distinct:
1. **Handled error:** an exception or returned error while process remains alive.
2. **Process termination:** process or process tree exits; OS remains running.
3. **VM reset/power-off:** guest loses execution through a hypervisor-controlled event.
4. **Host crash or physical power loss:** separate lab-only qualification with dedicated hardware and independent evidence capture.

A simulated exception is not a crash test. SIGKILL/process termination is not equivalent to a kernel crash. VM power-off is not proof of physical storage durability. No harness report may blur these classes.

For atomic publication and filesystem operations, record the exact operation boundary reached (e.g. temp creation, write, file flush, rename/replace, directory flush) and the observed recovery state. If the OS/API does not expose proof that a durability boundary completed, report that limitation explicitly.

## 9. Ownership and cleanup safety gate

Cleanup is the highest-risk harness operation and must be more restrictive than test execution.

Before teardown:
1. Confirm the run ID and fixture ID match the current run manifest.
2. Re-open and verify the fixture root identity and volume identity; reject path substitution and reparse-point traversal.
3. Confirm the target is within the exact fixture boundary using handle-based identity checks where available.
4. Confirm no subject process or child process retains handles to the fixture.
5. Confirm evidence validation completed and evidence is outside the fixture being removed.
6. Confirm the cleanup policy for this test explicitly permits teardown.
7. Delete only enumerated fixture objects whose identities match the recorded inventory; never use broad recursive deletion against a user, profile, repository, workspace, or drive root.

If any check fails, cleanup is refused and the fixture is preserved. No cleanup routine may remove user data, unrelated application data, credentials, trust anchors, TPM state, or persistent Profile H freshness state. Destruction of a disposable VM/volume requires a separately verified disposable-resource identifier and snapshot/evidence retention confirmation.

## 10. Result classification

- **PASS:** all required assertions passed; all declared faults were proven activated; environment and fixture identities matched; evidence is complete and validated; no undeclared sentinel changes occurred.
- **FAIL:** a required invariant was violated, an unexpected mutation occurred, the subject entered an invalid state, or a declared assertion failed.
- **BLOCKED:** prerequisites or evidence are insufficient, environment unsupported, identity ambiguous, required fault not activated, evidence writer failed, or the test could not safely proceed.
- **NOT RUN:** intentionally not scheduled or not applicable under the declared plan; must include a reason.

No test may PASS when evidence is missing, partial, corrupted, non-durable where durability is required, or mismatched to the subject commit/package. Overall suite status is FAIL if any required test FAILS; otherwise BLOCKED if any required test is BLOCKED or NOT RUN; only all required PASS yields suite PASS. Optional tests are reported separately and cannot mask required failures.

## 11. Profile L and Profile H harness coverage

**Profile L** fixtures verify authenticated provisioning inputs, pinned verifier configuration, restrictive ACL policy, directory/volume identity checks, local freshness state behavior, and fail-closed behavior on malformed or substituted records. They must explicitly label the excluded threat model: hostile local Administrator/SYSTEM and full machine-image rollback.

**Profile H** includes every applicable Profile L test plus independent freshness-provider tests. The provider adapter must declare whether it is a TPM-backed monotonic primitive, remote freshness authority, or layered design. Test cases cover provider unavailable, stale response, replay, generation rollback, key rotation, recovery authorization, clock rollback where relevant, and interrupted generation transition.

Profile H cannot report PASS if it silently falls back to Profile L. Unavailable freshness service or hardware is BLOCKED unless the case specifically expects fail-closed rejection, in which case the rejection may PASS. No test resets or clears real TPM ownership/state; hardware qualification uses a dedicated lab device and explicit provisioning/recovery procedure.

## 12. CI integration boundary

CI may run T0 and suitable T1 tests on ordinary hosted runners. T2/T3 require explicitly provisioned disposable environments and must be opt-in, clearly labelled, and gated by environment identity checks. A successful hosted workflow does not prove physical-host or TPM qualification.

Each CI result must bind to:
- exact repository, branch/ref, commit SHA, workflow run ID, and event type;
- exact test-plan and harness commit/digests;
- exact subject build/package digest;
- runner image and actual OS/build/filesystem details;
- tier, profile, test IDs, result classification, and evidence checksum.

Workflow names or green badges alone are not evidence. No CI workflow changes are included in this document.

## 13. Safety stop conditions

Stop immediately and classify BLOCKED (or FAIL if an invariant was already violated) when:
- the target volume, directory, fixture, package, or subject identity differs from the manifest;
- an unexpected reparse point, mount substitution, or path escape is detected;
- the runner discovers a target outside the disposable fixture boundary;
- evidence storage is unavailable, full, or cannot meet required durability;
- an unrelated-host sentinel changes;
- a subject process cannot be bounded or safely terminated;
- a test would require real user data, production credentials, or destructive action on a daily-use computer;
- Profile H freshness is unavailable and a downgrade would otherwise occur;
- cleanup ownership cannot be proven.

Stop means preserve evidence and state, do not attempt automatic repair or broad cleanup, and require explicit human investigation.

## 14. Implementation sequence (not authorized by this design)

The recommended future sequence, subject to review and separate authorization:
1. Freeze JSON schemas for run manifest, test case, event, sentinel, assertion, and result.
2. Implement T0-only schema validator and result classifier with synthetic fixtures.
3. Review fixture identity and cleanup gate independently before enabling any deletion capability.
4. Implement T1 process harness with no destructive filesystem operations.
5. Add T2 disposable Windows VM adapter only after the T1 evidence contract is reviewed.
6. Add physical/TPM T3 adapter only after hardware, provisioning, and recovery procedures are approved.
7. Map every test-plan ID to an executable test or an explicit NOT RUN/BLOCKED record.
8. Conduct independent review of evidence integrity, cleanup safety, and failure classification before qualification.

This sequence does not authorize the implementation or execution of any later phase.

## 15. Acceptance checklist for this design

- [ ] No production code, updater, installer, or runtime behavior changed.
- [ ] Run IDs and evidence paths are unique and append-only.
- [ ] Test definitions are schema-validated before fixture creation.
- [ ] Synthetic-only fixture policy is enforced.
- [ ] Ownership verification is independent from path naming.
- [ ] Fault classes distinguish handled errors, process termination, VM interruption, and physical power loss.
- [ ] Sentinel checks include unrelated-host state and logical database integrity.
- [ ] Evidence validation precedes cleanup.
- [ ] Cleanup is fixture-only, identity-checked, enumerated, and fail-closed.
- [ ] PASS/FAIL/BLOCKED/NOT RUN semantics prevent false qualification.
- [ ] Profile H cannot silently downgrade to Profile L.
- [ ] CI evidence is tied to exact commit, event, subject digest, tier, and profile.

**Current qualification status remains FAIL / BLOCKED.** This design document is not executable evidence and does not change HPR-02 production status.
