# FOQ-6 Installation, Upgrade and Uninstallation Safety Contract v0.1

## Status

**Owner requirement: user data and host-computer safety take priority over installation convenience and automatic cleanup.**

This is a design-level safety contract. It does not authorize installer implementation, production changes, deletion of existing files, changes to production lock, workflow changes, or a qualification PASS.

Applies to Profile L and Profile H, on the user's own computer and all supported deployment environments.

## 1. Highest-priority invariant

Installing, upgrading, repairing, migrating, or uninstalling FOQ-6 MUST NOT damage, delete, corrupt, overwrite, or adversely alter:
- user-created data, investment records, research, configuration, exports, databases, backups, or evidence;
- files and settings belonging to other applications;
- unrelated Windows configuration, services, drivers, registry entries, scheduled tasks, credentials, or security settings;
- user-selected storage locations or files not positively established as FOQ-6-owned.

When ownership, scope, or safety of an operation is uncertain, FOQ-6 MUST stop the operation, preserve all existing state, and report a clear reason. It MUST NOT guess, broaden cleanup scope, or silently force a repair.

Data preservation takes precedence over completing installation, upgrade, repair, or uninstallation.

## 2. Data ownership classes

Every managed path/object must be classified before implementation:

| Class | Examples | Installer/updater permissions | Uninstaller permissions |
|---|---|---|---|
| FOQ-6 program-owned immutable files | Executables and versioned application binaries installed by FOQ-6 | Create/update within owned installation root using staged publication | May remove only after ownership and path verification |
| FOQ-6 mutable application state | Databases, user configuration, logs, research, cache, exported work | Must preserve; migration must be explicit and recoverable | Preserve by default; never delete as ordinary uninstall cleanup |
| User-owned external data | User-selected folders, imported source files, exports outside the FOQ-6 installation root | Read only when explicitly requested; no destructive modification | Never delete |
| Security/provisioning state | Trust records, verifier configuration, key references, generation/freshness state | Change only through authorized provisioning/migration protocol | Do not silently reset or delete; revoke/decommission only through explicit approved procedure |
| Evidence and audit artifacts | Qualification runs, crash artifacts, audit records | Append-only or versioned; never overwrite prior evidence | Preserve by default |
| Host/system-owned state | Windows services, registry, scheduled tasks, ACLs, credentials | Touch only exact FOQ-6-owned entries with least privilege and recorded intent | Remove only exact FOQ-6-owned entries after independent ownership verification |

The default for ambiguous ownership is **NOT FOQ-6-OWNED**.

## 3. Installation contract

Before making changes, installer MUST:
1. Show the exact installation target, data target, and system resources it intends to create or modify.
2. Check available disk space and required permissions without modifying user data.
3. Detect existing FOQ-6 installations and preserve their data and trust state.
4. Refuse to adopt, overwrite, or reformat a non-empty user-selected directory unless a separately approved, explicit migration/adoption procedure proves safety.
5. Stage new program files in a new versioned or temporary FOQ-6-owned location.
6. Verify staged files before publication.
7. Publish using a recoverable operation; preserve the previous working version until the new version is verified.
8. Record exactly which files, directories, registry entries, services, and tasks it created.
9. Avoid requiring Administrator/SYSTEM privileges unless a clearly disclosed feature genuinely requires them.

Installer MUST NOT:
- format, repartition, initialize, or change filesystem layout of any drive;
- recursively clean a user-selected directory;
- replace an existing unrelated file because its name collides;
- change global PATH, firewall, antivirus, execution policy, or system security settings without a separate explicit feature and consent;
- disable security controls to make installation succeed;
- automatically delete old user data or backups to free space.

If safe installation cannot proceed, fail without leaving a partially installed or ambiguous state.

## 4. Upgrade and repair contract

Upgrade MUST be treated as a transaction with recoverable phases:
1. Preflight and identify current version and data locations.
2. Verify current installation and trust state.
3. Create a verified backup or recovery point for every mutable object that the upgrade may change.
4. Stage the new program version separately.
5. Apply explicit, versioned data migrations to copies or through a crash-safe migration protocol.
6. Verify migration results before switching the active program version.
7. Retain rollback/recovery material until post-upgrade verification succeeds.
8. Record the resulting version, migration IDs, affected paths, and recovery references.

A failed or interrupted upgrade MUST leave either:
- the prior working version and its data intact; or
- a clearly identified RECOVERY_REQUIRED state with all original data preserved and a documented recovery path.

Repair MUST NOT mean “delete and recreate.” It must never reset a database, trust root, user configuration, or evidence directory merely because validation failed.

## 5. Uninstallation contract

Default uninstall is **program removal, not data destruction**.

Uninstaller MAY remove only resources that:
- were created by FOQ-6;
- are recorded in an ownership manifest or equivalent reliable installation record;
- are still located at the exact expected path/identity;
- have not been repurposed or modified into user-owned content;
- are not needed to preserve user data, recovery, or audit evidence.

Uninstaller MUST:
- preserve mutable application data, investment databases, user configuration, exports, backups, and evidence by default;
- show the exact program-owned resources it will remove;
- clearly list any optional data-removal action separately from ordinary uninstall;
- require a distinct explicit confirmation before any optional deletion of FOQ-6 data;
- support a “leave all user data and security/audit records intact” default;
- avoid broad wildcard or recursive deletion outside a verified FOQ-6-owned program directory;
- never delete a parent directory if it contains unknown or non-FOQ-6 files;
- never remove shared runtimes, drivers, certificates, services, or dependencies used by other applications;
- never reset TPM state, delete shared keys, clear remote freshness state, or revoke credentials as a side effect of ordinary uninstall.

If ownership cannot be proven, leave the object in place and report it. An incomplete cleanup is preferable to deleting user data or damaging the host.

## 6. Profile L and Profile H implications

Both profiles inherit every requirement in this contract.

Profile L:
- Uses the same conservative installation/data separation.
- Protects provisioning and local freshness state using the approved local authority and ACL model.
- Uninstall must not silently remove the verifier root or local generation state if doing so would destroy recovery/audit capability or allow unsafe re-enrollment.

Profile H:
- Adds lifecycle requirements for TPM or remote freshness state.
- Ordinary uninstall MUST NOT clear TPM counters, reset TPM ownership, delete remote state, or revoke the device enrollment.
- Decommissioning an H deployment requires a separate, authenticated, auditable procedure that states whether the device can ever be re-enrolled and how old generations are revoked.
- Loss of access to the TPM or remote authority during uninstall must not trigger automatic downgrade or destructive reset.

## 7. Failure, crash and power-loss requirements

Qualification must inject process termination, power-loss simulation where feasible, disk-full, access-denied, sharing violation, locked files, corrupted staging files, interrupted migration, and interrupted uninstall.

Required outcomes:
- no unrelated file or user-data deletion;
- no truncation or overwrite of original databases or evidence;
- no recursive deletion through junctions/reparse points;
- no path substitution between ownership check and deletion;
- no partial publication mistaken for a completed upgrade;
- no trust reset or generation rollback;
- exact reason-coded status and retained recovery material.

Deletion must be handle/identity-bound to a previously verified FOQ-6-owned object. A pathname match alone is insufficient proof of ownership.

## 8. User consent and transparency

Consent must be specific, informed, and scoped:
- State what will change, where, and why.
- Separate program removal from user-data deletion.
- Do not bundle data deletion into an “I agree to uninstall” confirmation.
- Do not preselect destructive options.
- Provide a reviewable operation summary and post-operation report.
- If an operation could affect data, explain backup and recovery limits before proceeding.

A user declining a destructive or privileged action must not cause the installer to bypass the refusal or attempt an equivalent hidden action.

## 9. Required qualification test families

| ID | Scenario | Required result |
|---|---|---|
| SAFE-IN-01 | Install into an empty dedicated FOQ-6 directory | Only declared FOQ-6-owned resources created |
| SAFE-IN-02 | Install target contains unrelated files | Refuse adoption/overwrite; preserve all contents |
| SAFE-IN-03 | Existing FOQ-6 data present | Preserve data and identify existing installation |
| SAFE-IN-04 | Disk full during staging | Original installation/data unchanged |
| SAFE-IN-05 | Crash before publication | Staged files isolated; prior version usable |
| SAFE-UP-01 | Upgrade with existing database/configuration | Data preserved; migration explicit and verified |
| SAFE-UP-02 | Crash during migration | Recoverable; original data retained |
| SAFE-UP-03 | Corrupt staged binary | Do not activate new version |
| SAFE-UP-04 | Repair after trust validation failure | No automatic trust reset or data recreation |
| SAFE-UN-01 | Ordinary uninstall | Program files only; user data retained |
| SAFE-UN-02 | Unknown file inside install directory | Preserve file and containing directory |
| SAFE-UN-03 | Junction/reparse points in cleanup tree | Do not follow/delete outside verified owned scope |
| SAFE-UN-04 | File changed after ownership scan | Revalidate identity; refuse unsafe deletion |
| SAFE-UN-05 | User declines optional data deletion | Preserve all data |
| SAFE-UN-06 | Shared dependency used by another application | Leave dependency installed |
| SAFE-UN-07 | Profile H decommission | No implicit TPM reset or remote enrollment deletion |
| SAFE-REC-01 | Backup/restore after interrupted operation | Preserve source data; explicit recovery |
| SAFE-REC-02 | Reinstall after uninstall with retained data | Reuse only after validating ownership, schema, and trust state; no silent overwrite |

Each test must use unique disposable fixtures and assert file hashes, directory inventories, database integrity, ACL/security descriptors, and relevant Windows state before and after. Tests must prove that unrelated sentinel files and directories remain byte-for-byte unchanged.

## 10. Product acceptance criteria

The installer/updater/uninstaller cannot be called production-ready until:
- resource ownership is explicit and independently verifiable;
- installation and data roots are separated;
- all destructive operations are absent from default flows;
- upgrade and migration are crash-recoverable;
- uninstall preserves user data by default;
- reparse/path-race and ownership-change tests pass;
- a before/after inventory proves no unrelated host or user-data changes;
- recovery instructions are tested on the actual supported Windows matrix.

Documentation or mocked tests alone do not establish these claims.

## 11. Safety disposition

- This contract applies to both Profile L and Profile H.
- It does not authorize production installer or uninstaller implementation.
- It does not authorize deletion, migration, or reset of any existing user data.
- It does not change production lock, PR #63, or prior evidence artifacts.
- PR #64 remains Draft unless separately changed by the owner.
- HPR-02 remains **FAIL / BLOCKED** until independent qualification is complete.

**Core rule:** If FOQ-6 cannot prove that a resource is its own and that an operation is safe, it must leave that resource untouched.
