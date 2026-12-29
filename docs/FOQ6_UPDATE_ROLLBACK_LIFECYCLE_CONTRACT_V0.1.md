# FOQ-6 Update and Rollback Lifecycle Contract v0.1

## Status and scope

**Owner-approved product direction:** FOQ-6 must support safe updates throughout its lifetime, including fixes, feature additions, module updates, and major architectural upgrades.

This is a documentation-only contract. It does not implement or enable an updater, authorize production changes, authorize automatic installation, authorize data migration/deletion, or establish a qualification PASS.

This contract extends (and does not weaken) `FOQ6_INSTALL_UPGRADE_UNINSTALL_DATA_SAFETY_CONTRACT_V0.1.md`. It applies equally to Profile L and Profile H. All HPR-02 trust, provisioning, and security-profile gates remain in force.

## 1. Non-negotiable invariants

1. Updating FOQ-6 MUST NOT delete, corrupt, truncate, silently overwrite, or relocate user data.
2. An update MUST NOT weaken the selected security profile, trust policy, pinned verifier configuration, provisioning authority, or freshness guarantees.
3. A package MUST be authenticated and integrity-verified before it can be staged or executed.
4. A failed update MUST leave the previous working version usable, or preserve all original data and enter a clearly reported `RECOVERY_REQUIRED` state.
5. Rollback of application binaries MUST NOT be represented as rollback of database/schema state unless a separately qualified data rollback protocol proves that claim.
6. No update may silently downgrade the application, security policy, data schema, or Profile H to Profile L.
7. Update discovery, download, staging, activation, migration, and cleanup MUST have explicit and separately auditable states.
8. If the updater cannot prove an operation is safe, it MUST stop without broadening scope or deleting data.

## 2. Versioning and release channels

FOQ-6 SHOULD use semantic versioning (MAJOR.MINOR.PATCH) with a separately recorded build identifier and source commit.

- PATCH: compatible bug fixes and security fixes; no unannounced destructive data/schema changes.
- MINOR: backward-compatible features or modules; data migrations remain explicit and recoverable.
- MAJOR: potentially incompatible architecture, API, or schema changes; require an explicit migration plan and user-visible approval before any irreversible transition.

Release channels SHOULD be explicit (for example, Stable, Preview, and Development). Stable is the default for ordinary use. A channel change requires explicit user action and must be visible in the UI and audit record. Preview/Development builds must not silently replace Stable installations.

Every release record MUST identify at least:
- product version and build ID;
- source commit and release channel;
- supported OS/build and filesystem constraints;
- package digest and signing-key identity;
- minimum supported updater version;
- required security profile and policy compatibility;
- data schema range and migration identifiers;
- release notes, known issues, and recovery instructions.

## 3. Update discovery and user control

Update discovery MAY be automatic, but discovery MUST be read-only and must not modify the installation or user data.

The product SHOULD offer:
- automatic notification that a new version is available;
- manual check and user-initiated installation;
- configurable notification frequency;
- a clear release channel and version display;
- a separate, explicit policy for security-critical updates.

Downloading an update MUST NOT imply consent to install it. Installing a normal update requires user approval unless the user has separately enabled a clearly described managed-update policy. A security-critical update may be prominently recommended, but it remains subject to the configured policy and safe preflight.

The updater MUST NOT restart FOQ-6, close user work, migrate data, or switch active versions without the required notice/consent and safe-state checks.

## 4. Package authenticity and compatibility gates

Before staging, the updater MUST verify:
1. the release metadata is authenticated by a pinned/approved release authority;
2. the package signature is valid and the signing key is trusted, current, and not revoked;
3. the package digest matches the authenticated metadata;
4. product identity, version, channel, build ID, and target platform match;
5. the package is not expired or blocked by release policy;
6. the version transition is permitted (including anti-downgrade policy);
7. the selected Profile L or H is supported without weakening its policy;
8. required disk space and permissions are available.

A package signature proves publisher authenticity and package integrity only within the selected key/trust model; it does not by itself prove that the update is safe, bug-free, or compatible.

Invalid, unsigned, mismatched, revoked, or ambiguous packages MUST be rejected. The updater MUST NOT fall back to an unverified mirror or disable security checks to complete an update.

## 5. Transactional update state machine

The updater SHOULD implement an explicit, journaled state machine with durable transitions. Minimum logical states:

`IDLE` → `DISCOVERED` → `AUTHENTICATED` → `DOWNLOADED` → `STAGED` → `PREFLIGHT_PASSED` → `MIGRATION_PREPARED` → `ACTIVATING` → `POSTCHECK` → `COMMITTED`

Failure states include `REJECTED`, `ABORTED_SAFE`, and `RECOVERY_REQUIRED`.

Requirements:
- Each transition records version, package digest, transaction ID, timestamp, and reason code.
- The journal is crash-consistent and protected against untrusted modification and replay according to the selected security profile.
- Staging occurs in a separate FOQ-6-owned location; the active version remains untouched until activation.
- The updater validates staged files before activation.
- Activation uses a qualified atomic or recoverable publication mechanism; pathname-only assumptions are insufficient where path substitution is in scope.
- The previous known-good program version is retained until post-update health checks pass.
- Cleanup of old versions is a separate, conservative operation and MUST NOT remove user data, recovery material, or evidence.
- An interrupted transaction is detected on next launch and resolved deterministically; it must not be treated as success by default.

## 6. Data and schema migration

Application code and user data are separate lifecycle domains.

Every migration MUST have:
- a unique migration ID and source/target schema versions;
- a documented transformation and compatibility statement;
- a preflight check and a verified backup/recovery point;
- idempotency or a durable progress protocol;
- crash-injection tests at every mutation boundary;
- post-migration integrity and semantic validation;
- a clear recovery path and retained source data until acceptance.

Prefer copy-on-write or migration of a verified copy before switching to the new data set. In-place migration is permitted only after a crash-safe protocol is specified and independently qualified.

The updater MUST NOT:
- recreate a database merely because a newer version cannot open it;
- silently discard unknown fields, tables, records, or user extensions;
- run an irreversible migration before the user is informed of its consequences;
- assume that restoring old binaries makes a newer database readable by the old version;
- delete backups or old data to reclaim space automatically.

If the new application requires a schema that the old version cannot read, the updater must either retain a compatible data snapshot and a tested recovery route, or stop before the irreversible step. The UI must explain whether application rollback is possible and whether data rollback is separately required.

## 7. Rollback and recovery semantics

Rollback MUST distinguish at least:

- **Binary rollback:** reactivate the previous application version.
- **Configuration rollback:** restore only versioned application-owned configuration that the transaction changed, after validation.
- **Data recovery:** restore or reconcile database/user data using a separately qualified procedure.
- **Trust/security recovery:** perform only through the authorized provisioning/recovery authority; never as ordinary updater cleanup.

The updater MUST NOT claim full rollback when only binaries were reverted.

On postcheck failure:
1. stop new writes or protected operations if continuing could worsen damage;
2. preserve the current and prior data sets and transaction journal;
3. attempt only a previously qualified rollback path;
4. if schema compatibility or trust state is uncertain, enter `RECOVERY_REQUIRED`;
5. report exact versions, migration IDs, affected resources, and recovery evidence.

Profile H freshness state must never be decremented or cleared to make rollback succeed. A rollback that conflicts with independent freshness must stop and use the explicit authorized recovery protocol. No automatic H-to-L downgrade is allowed.

## 8. Health checks and commit criteria

An update may be marked `COMMITTED` only after checks appropriate to the release have passed, including:
- executable/package integrity;
- version/build identity;
- selected security profile and trust verification;
- database integrity and schema compatibility;
- configuration readability and preservation;
- required module load/contract checks;
- updater journal consistency;
- no unexpected changes to protected data or host resources.

A process starting successfully is not sufficient evidence of a successful update.

The postcheck result, test version, package digest, migration IDs, and transaction ID must be retained in an auditable report.

## 9. Update qualification matrix

| ID | Scenario | Required result |
|---|---|---|
| UPD-DISC-01 | No update available | No local state mutation |
| UPD-AUTH-01 | Valid signed package | Accept only after all compatibility gates pass |
| UPD-AUTH-02 | Invalid signature/digest/key | Reject; active version and data unchanged |
| UPD-AUTH-03 | Wrong channel/platform/product | Reject; no fallback |
| UPD-AUTH-04 | Downgrade attempt | Reject unless separately authorized policy permits it |
| UPD-STAGE-01 | Disk full during download/staging | Active version and user data unchanged |
| UPD-STAGE-02 | Corrupt staged file | Do not activate |
| UPD-CRASH-01 | Termination at every journal transition | Deterministic recovery; no false commit |
| UPD-ACT-01 | Crash during activation | Prior version remains usable or enter recoverable state |
| UPD-MIG-01 | Migration with populated database | All records and semantics preserved |
| UPD-MIG-02 | Crash at each migration mutation boundary | Source data preserved; deterministic resume/recovery |
| UPD-MIG-03 | Unknown schema object/field | Preserve; refuse destructive conversion |
| UPD-POST-01 | Health check failure | Do not commit; qualified rollback or RECOVERY_REQUIRED |
| UPD-ROLL-01 | Binary rollback after compatible update | Previous binary restored; data state accurately reported |
| UPD-ROLL-02 | Binary rollback after incompatible schema migration | Do not claim full rollback; use qualified data recovery or stop |
| UPD-PROF-01 | Profile H freshness unavailable | Fail closed; no downgrade or freshness reset |
| UPD-KEY-01 | Release signing key revoked/rotated | Enforce authenticated key-transition policy |
| UPD-HOST-01 | Unrelated sentinel files/settings present | Byte-for-byte and state-for-state unchanged |
| UPD-RETRY-01 | Retry after interrupted update | Reconcile transaction; no duplicate or destructive migration |
| UPD-CLEAN-01 | Old-version cleanup | Remove only verified obsolete program-owned files after retention gate |

Tests MUST use disposable fixtures and record exact package digest, commit SHA, OS/build, filesystem, profile, schema versions, migration IDs, before/after inventories, database integrity results, and evidence hashes. Tests must include non-admin operation where supported, locked files, concurrent processes, long/Unicode paths, reparse points, access denied, and low disk.

## 10. User-visible update report

Every completed, rejected, or interrupted update must provide a concise report containing:
- installed version/build and candidate version/build;
- release channel and package authenticity result;
- whether data migration occurred and which migration IDs ran;
- whether binary rollback remains available;
- whether data recovery is required or was performed;
- final status: `COMMITTED`, `REJECTED`, `ABORTED_SAFE`, or `RECOVERY_REQUIRED`;
- reason codes and location of retained recovery/evidence material.

The user must be able to inspect update history. Logs must avoid exposing credentials, private keys, tokens, or sensitive source data.

## 11. Required separation of responsibilities

The update service may discover and download releases, but it must not thereby gain authority to provision trust roots or reset freshness state.

Release signing, machine provisioning, runtime verification, and recovery/migration authority are distinct security responsibilities. Any combined implementation requires an explicit threat-model decision and qualification; convenience alone is not sufficient justification.

The updater must not install drivers, change global Windows security settings, or add unrelated services/tasks as an implicit part of an ordinary application update.

## 12. Acceptance gates and current disposition

No updater is production-ready until:
- package signing and key rotation/revocation policy are approved;
- update state machine and journal crash consistency are specified and tested;
- staged activation and rollback are independently qualified on the supported platform matrix;
- each data migration has its own compatibility and fault-injection evidence;
- Profile L and Profile H constraints are enforced without downgrade;
- unrelated user data and host-state sentinel tests pass;
- recovery procedures are exercised on actual supported Windows configurations;
- evidence is bound to exact source/package hashes and workflow runs.

This document is not implementation evidence. Mocked tests or documentation alone do not establish production readiness.

- Documentation only; no updater implementation or automatic-update enablement.
- No authorization to migrate, delete, reset, or overwrite existing user data.
- No changes to production lock, PR #63, or prior Run #2–#5 artifacts.
- PR #64 remains Draft unless separately changed by the owner.
- HPR-02 remains **FAIL / BLOCKED** until independent production-path qualification passes.

**Core rule:** FOQ-6 may evolve continuously, but every update must preserve user data, preserve the selected security guarantees, and provide a truthful, tested recovery path.
