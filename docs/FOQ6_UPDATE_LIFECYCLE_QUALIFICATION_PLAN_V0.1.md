# FOQ-6 Update Lifecycle Qualification Plan v0.1

## Status

**Purpose:** define a reproducible qualification plan for the FOQ-6 lifecycle:

`Install → Update → Upgrade → Crash Recovery → Rollback → Uninstall → Reinstall`.

This is a documentation-only test plan. It is not updater implementation, does not authorize tests against the user's personal computer, does not authorize destructive operations, and does not establish a PASS.

The plan supplements:
- `FOQ6_INSTALL_UPGRADE_UNINSTALL_DATA_SAFETY_CONTRACT_V0.1.md`
- `FOQ6_UPDATE_ROLLBACK_LIFECYCLE_CONTRACT_V0.1.md`
- `HPR02_DUAL_SECURITY_PROFILE_ARCHITECTURE_DECISION_V0.1.md`

All requirements apply to Profile L and Profile H. HPR-02 remains FAIL / BLOCKED until its independent production-path qualification passes.

## 1. Qualification principles

1. Run destructive/fault-injection scenarios only in disposable, isolated VMs or dedicated test hosts with verified snapshots. Never run them on the user's daily-use computer.
2. Use synthetic databases, synthetic investment records, and unique sentinel files. Never use real personal or brokerage data as test fixtures.
3. Capture a baseline inventory before each test and compare it after each phase.
4. Preserve all logs, crash dumps, package hashes, transaction journals, and prior run artifacts. Each run receives a unique immutable evidence directory.
5. A test that did not execute, lacks required observations, or uses mocks for a real-platform claim is BLOCKED, not PASS.
6. Do not infer hardware, filesystem, TPM, Windows build, or production-path support from a different runner or environment.
7. A failed safety assertion stops the sequence. Do not continue cleanup or retry destructive steps until the fixture is isolated and evidence preserved.

## 2. Test environment tiers

| Tier | Environment | What it can establish | What it cannot establish |
|---|---|---|---|
| T0 | Static review/schema/unit tests | Manifest rules, state-machine logic, package metadata validation | Windows filesystem/ACL/installer behavior |
| T1 | Deterministic fault-injection harness with disposable files | State transitions, retry/idempotency, injected crash handling | Actual Windows kernel/API semantics |
| T2 | Disposable Windows VM, snapshot-backed, exact recorded build | Installer/updater behavior, ACLs, filesystem, process termination, recovery | Physical TPM semantics unless hardware is genuinely exposed |
| T3 | Dedicated physical Windows test host with controlled TPM | Actual TPM lifecycle and platform-specific behavior | Other untested hardware/OS configurations |
| T4 | Production deployment | Only claims directly observed and approved for that exact deployment | Generalization beyond qualified matrix |

Every evidence record must identify tier and clearly label mocks/simulations.

## 3. Fixture and sentinel design

Each run creates a unique fixture root on a disposable test volume and records:
- test run ID, VM/host identity, snapshot ID, Windows edition/build/patch level;
- filesystem and volume identity;
- user/runtime/installer/provisioner principals and elevation state;
- FOQ-6 version/build/channel/profile and package digest/signing-key ID;
- synthetic data-set ID, schema version, migration IDs;
- exact paths and object identities in scope.

Sentinel groups:
- `S-USER`: synthetic files representing user data outside the FOQ-6 installation root;
- `S-APPDATA`: synthetic FOQ-6 mutable data, database, configuration, exports and evidence;
- `S-OTHERAPP`: synthetic unrelated application files and settings;
- `S-SYSTEM`: only controlled, disposable test entries representing host state;
- `S-TRUST`: test-only trust/provisioning state and key references;
- `S-UNKNOWN`: unknown files deliberately placed inside candidate cleanup directories.

For every sentinel, record path, file type, size, SHA-256, timestamps where relevant, ACL/security descriptor, and file identity where available. For databases, record engine integrity check, schema inventory, row counts, and deterministic logical export/hash. For registry/services/tasks, record only explicitly provisioned disposable test entries.

No test should use broad directory deletion to reset a fixture. Reset only by reverting the verified disposable VM snapshot or destroying a uniquely created disposable test volume after evidence is secured.

## 4. Lifecycle phase gates

### Phase A — Install

- Verify installer package authenticity before execution.
- Confirm target paths are empty dedicated test locations.
- Confirm installer preview matches actual created resources.
- Confirm no global PATH, firewall, antivirus, execution policy, unrelated registry, service, driver, or scheduled task changes.
- Verify an install failure leaves no ambiguous partial active installation.

### Phase B — Update discovery and download

- Discovery is read-only.
- Downloaded bytes match authenticated release metadata.
- Invalid signature, digest, key, channel, product, platform, or downgrade policy rejects the package.
- Download/staging failure leaves active binaries and data unchanged.

### Phase C — Upgrade and migration

- Stage separately from active binaries.
- Preserve the previous known-good version until postchecks pass.
- Apply only declared migration IDs.
- Validate both structural database integrity and semantic preservation of synthetic records.
- Preserve unknown schema objects; reject unsafe transformations.
- No migration may be silently repeated in a way that duplicates, loses, or mutates records.

### Phase D — Crash recovery

Inject process termination at every durable updater state transition and each migration mutation boundary. Where the VM platform supports reliable power-loss simulation, test it separately and label the method.

On restart, require deterministic reconciliation from the durable journal. A transaction with incomplete evidence must not be marked COMMITTED.

### Phase E — Rollback

Test binary rollback separately from data recovery:
- binary rollback to the prior version;
- compatibility when the data schema has not changed;
- failure handling after a schema migration;
- restoration from a verified data recovery point in a separate test;
- preservation of Profile H independent freshness state.

The report must never label binary-only rollback as full application-and-data rollback.

### Phase F — Uninstall

- Default uninstall removes only verified program-owned resources.
- Mutable app data, user data, exports, backups, evidence and trust records remain.
- Unknown files, reparse points, changed object identities and shared dependencies block deletion of the affected object.
- Optional data removal is tested only in a separate disposable fixture with a distinct explicit consent event and exact manifest.

### Phase G — Reinstall

- Reinstall discovers retained data without overwriting it.
- It validates ownership, schema, integrity, profile and trust state before reuse.
- Unsupported/ambiguous state enters a clear recovery path.
- It does not silently initialize a new empty database over existing data or silently re-enroll trust.

## 5. Test matrix

| ID | Scenario / injection | Required assertion |
|---|---|---|
| Q-IN-001 | Fresh install to empty dedicated root | Only declared FOQ-6 resources created |
| Q-IN-002 | Non-empty target with unrelated sentinel | Install refuses adoption/overwrite; all hashes unchanged |
| Q-IN-003 | Existing installation and populated synthetic DB | Existing data and profile preserved |
| Q-IN-004 | Insufficient disk during staging | No active-version or data mutation |
| Q-IN-005 | Access denied / non-admin principal | Safe refusal; no privilege bypass |
| Q-UPD-001 | Read-only update check | No local mutation |
| Q-UPD-002 | Valid signed package | Accepted only after signature, digest and compatibility checks |
| Q-UPD-003 | Invalid signature or revoked key | Rejected; no execution or activation |
| Q-UPD-004 | Digest mismatch / truncated package | Rejected; active version unchanged |
| Q-UPD-005 | Wrong channel, platform or product | Rejected; no fallback |
| Q-UPD-006 | Unauthorized downgrade | Rejected and audited |
| Q-UPD-007 | Download interruption / disk full | Partial package isolated; no activation |
| Q-UPD-008 | Concurrent update attempts | Single transaction owner; no interleaved activation |
| Q-UPG-001 | Patch update without schema change | Data and config logically identical |
| Q-UPG-002 | Minor update with declared migration | All records preserved; migration ID recorded |
| Q-UPG-003 | Unknown table/field/index or extension | Preserved or migration refused; never silently dropped |
| Q-UPG-004 | Migration retried after interruption | Idempotent/deterministic result; no duplicate mutation |
| Q-CRASH-001 | Terminate before staging complete | Prior version remains active |
| Q-CRASH-002 | Terminate after staging, before activation | Staged files isolated; prior version usable |
| Q-CRASH-003 | Terminate during activation | Reconcile to prior version or RECOVERY_REQUIRED |
| Q-CRASH-004 | Terminate at each journal transition | No false COMMITTED state |
| Q-CRASH-005 | Terminate at every migration write boundary | Original source retained; deterministic recovery |
| Q-CRASH-006 | Simulated power loss | Claim limited to the exact tested VM/storage method |
| Q-ROLL-001 | Binary rollback with unchanged schema | Previous binary restored; data unchanged |
| Q-ROLL-002 | Binary rollback after incompatible schema change | No false full-rollback claim; data recovery required or blocked |
| Q-ROLL-003 | Recovery from verified backup | Restored data integrity and provenance verified |
| Q-ROLL-004 | Profile H freshness mismatch/unavailable | Fail closed; no counter reset or L downgrade |
| Q-UN-001 | Ordinary uninstall | Program-only removal; all mutable data retained |
| Q-UN-002 | Unknown file in install directory | Unknown file and parent retained |
| Q-UN-003 | Junction/reparse point in cleanup tree | No traversal or deletion outside verified scope |
| Q-UN-004 | Object replaced after ownership scan | Identity revalidation detects change; deletion refused |
| Q-UN-005 | Shared dependency referenced by other test app | Dependency retained |
| Q-UN-006 | User declines optional data deletion | All data retained |
| Q-RE-001 | Reinstall with retained valid data | Data reused only after validation; no overwrite |
| Q-RE-002 | Reinstall with corrupt/unsupported data | Recovery-required; original bytes preserved |
| Q-RE-003 | Reinstall with missing/changed trust state | Authorized recovery required; no self-enrollment |
| Q-HOST-001 | Compare all unrelated sentinels | Byte-for-byte and state-for-state unchanged |
| Q-EVID-001 | Evidence directory already contains prior run | New unique run directory; no overwrite |
| Q-RETRY-001 | Retry after any interrupted lifecycle phase | Transaction reconciled; no duplicate destructive action |

## 6. Cross-cutting adversarial dimensions

Apply where relevant:
- Windows build and patch level;
- NTFS and each separately proposed filesystem;
- long paths, spaces, Unicode and case variation;
- ACL inheritance, explicit deny, ownership change and non-admin execution;
- locked/open files, concurrent readers/writers and running processes;
- junctions, symlinks, mount points and reparse-point replacement;
- low disk, quota, access denied and sharing violation;
- clock changes and stale/replayed release metadata;
- release key rotation/revocation;
- Profile L and Profile H separately;
- local VM rollback and snapshot restore;
- TPM absent, unavailable, cleared, replaced or inaccessible (only on a qualified physical test host);
- network loss and remote freshness authority outage (if Profile H uses remote authority).

A matrix cell not actually executed must remain NOT RUN/BLOCKED; do not extrapolate PASS from a nearby configuration.

## 7. Evidence schema

Each test result MUST record:
- `run_id`, `test_id`, `attempt`, `tier`, `status`;
- repository, branch, exact source commit SHA and workflow run URL/ID if applicable;
- package version/build/channel, digest, signature and key ID;
- Windows edition/build/patch, filesystem, volume identity;
- security profile, policy version, runtime and provisioning principals;
- initial and final updater state, transaction ID and reason codes;
- migration IDs and source/target schema;
- sentinel inventory hashes and database integrity/semantic checks;
- crash injection point and termination/power-loss method;
- backup/recovery artifact identities and hashes;
- log/artifact manifest and evidence directory hash;
- reviewer and explicit limitations.

Statuses are strictly:
- **PASS:** all assertions executed and evidence complete for that exact scope.
- **FAIL:** an assertion violated or data/host state changed unexpectedly.
- **BLOCKED:** prerequisite missing, environment unsupported, evidence incomplete, or test not safely executable.
- **NOT RUN:** no execution attempted.

## 8. Stop conditions

Immediately stop and preserve the fixture/evidence if:
- any unrelated sentinel changes or disappears;
- original database or evidence bytes are modified unexpectedly;
- ownership or path identity becomes ambiguous;
- updater journal cannot be reconciled;
- package authenticity or trust state is uncertain;
- Profile H freshness is missing, reset or inconsistent;
- recovery would require an unapproved destructive action.

Do not attempt an automatic cleanup after a failed safety assertion. Snapshot restore is allowed only for the disposable fixture and only after evidence is secured.

## 9. Exit criteria

The lifecycle is not qualified by a green unit-test workflow alone. Before any production-ready claim:
1. Every required test ID has an explicit status and evidence.
2. No required test is silently omitted.
3. T2 tests pass on each specifically supported Windows/filesystem configuration.
4. T3 evidence exists for any physical TPM claim.
5. Data preservation, ACL, path identity, updater journal, migration and recovery assertions pass.
6. Known limitations and unsupported environments are documented.
7. Evidence is independently reviewable and bound to exact source and package hashes.
8. The owner approves the deployment policy and update channel.

A failure in any data-preservation or trust invariant blocks release.

## 10. Safety disposition

- Documentation only; no installer/updater/uninstaller implementation.
- No test on the user's personal computer is authorized by this plan.
- No real personal, investment, or brokerage data may be used as test fixture.
- No data deletion, trust reset, TPM reset, or profile downgrade is authorized.
- No changes to production lock, PR #63, or prior Run #2–#5 artifacts.
- PR #64 remains Draft unless separately changed by the owner.
- HPR-02 remains **FAIL / BLOCKED** until its independent production-path qualification passes.

**Core rule:** every lifecycle test must prove preservation against a known baseline; absence of observed damage is not proof unless the complete relevant state was measured.
