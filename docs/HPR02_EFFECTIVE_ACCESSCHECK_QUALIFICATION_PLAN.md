# HPR-02 Effective AccessCheck Qualification Plan v0.1

## Status

**Design and test-plan only. No checker implementation, ACL changes, provisioner, or production runtime integration is authorized.**

Current ACL status remains **UNKNOWN**. The existing `scripts/inspect_windows_acl_readonly.ps1` is a diagnostic inventory and deliberately never returns PASS. HPR-02 production behavior remains **FAIL / BLOCKED**.

## 1. Purpose and decision boundary

This plan defines the minimum evidence required before a Windows ACL result can satisfy the ACL sub-gate of trusted-anchor qualification.

It does not:
- change ACLs, ownership, inheritance, or file attributes;
- create, rename, replace, delete, or write protected files;
- claim a point-in-time ACL check prevents a later filesystem race;
- authenticate a provisioning record;
- modify `foq6/process_lock.py`, the updater, or runtime lock behavior.

The checker must be read-only and operate only on disposable test fixtures in CI. The expected output is tri-state plus reason codes: `PASS`, `BLOCKED`, or `UNKNOWN`. No result may be upgraded based on absence of suspicious ACE strings alone.

## 2. Existing diagnostic boundary

The current PowerShell inventory records owner, SDDL, ACE identity/SID, allow/deny, rights, inheritance, current process identity and group SID strings. It flags obvious non-approved write-capable allow ACEs as BLOCKED and otherwise returns UNKNOWN.

Important limitations to retain:
- `WindowsIdentity.Groups` enumeration is not itself an effective-access calculation. A SID list does not fully represent enabled, deny-only, restricted, integrity, capability, or other token semantics.
- A raw ACE inventory does not apply Windows access-check ordering and generic-right mapping to a concrete requested access mask.
- A SID that cannot translate to an account name is not automatically an invalid SID; preserve the SID and distinguish SID validity from name resolution.
- The current `ExpectedTrustedSid` parameter is policy input, not proof that the current token or deployment is authorized.
- The script walks path objects and calls `Get-Acl`; it is not a handle-pinned, race-resistant path-chain assessor.
- The script's BLOCKED result is a conservative diagnostic finding, not a complete proof of effective access. UNKNOWN is the only possible clean-inventory result.

Do not retrofit a PASS into this script. Keep inventory and effective-access evaluation as separate evidence layers.

## 3. Authorization model to freeze before implementation

The policy owner must approve these inputs before a test harness is written:

1. **Protected object set:** each existing ancestor from volume root to data directory, plus lock/journal/backup/restore leaves and their containing directories.
2. **Trusted identities:** exact FOQ-6 user or service SID, Local System, and local Administrators only where the deployment policy explicitly permits them.
3. **Untrusted identities:** local standard user, Users, Authenticated Users, Interactive, Network, and a separately provisioned test principal. Do not infer that membership in a broad group is itself a violation; evaluate actual granted rights.
4. **Requested rights:** explicit file/directory masks, with generic rights mapped using the correct file object mapping. Include create/write, append, write attributes, delete, delete-child, WRITE_DAC, WRITE_OWNER, and GENERIC_WRITE/GENERIC_ALL.
5. **Object type and inheritance:** file versus directory, inherited versus explicit ACE, inheritance/propagation flags, protected DACL, and ACE origin along the ancestor chain.
6. **Token model:** the exact runtime process token and, where applicable, the actual impersonation token at the operation boundary. Record token user SID, group SIDs and attributes, restricted SIDs, privileges, integrity level, and whether the thread is impersonating.
7. **Policy for owner and privileges:** explicitly decide whether ownership alone, WRITE_DAC, take-ownership privilege, backup/restore privilege, or other enabled privileges are allowed to alter the protected object. Do not silently treat owner as equivalent to full access or ignore privileges.

A test principal must never be represented by simply adding its SID to a string list. Use a real test account/token where available, or a documented Authz context simulation with clear limitations. Do not claim a simulated context proves every property of a real logon token.

## 4. API and implementation review gate

Before coding, review and document the selected Windows authorization API contract:

- `AccessCheck` with a real access token and security descriptor, including required privilege-set buffer handling and generic mapping; or
- `AuthzAccessCheck` with an Authz client context, if the policy requires evaluating principals that cannot safely be logged on as test accounts.

The design must state which API is used for each case and why. A hybrid may be needed: real token checks for the runtime identity, Authz contexts for controlled negative-principal fixtures.

Required implementation properties:
- Obtain the security descriptor from the opened object handle or a documented race-safe mechanism, not by trusting a stale path string.
- Query the actual token used by the operation; if a thread token exists, do not silently substitute the process token.
- Use the correct generic mapping for files/directories and request one right set at a time where it improves reason attribution.
- Preserve API return value, granted access mask, privilege set, Win32 error, and NTSTATUS where relevant.
- Treat unsupported ACE forms, incomplete token data, access-check API errors, insufficient buffers, and concurrent descriptor changes as UNKNOWN.
- Never interpret API failure as access denied unless the documented return contract and error code prove that result.
- No elevation or privilege enabling merely to make a test pass. Record enabled privileges and test the intended deployment token.

A Windows API probe that merely loads the API or returns success on an empty fixture is not qualification.

## 5. Deterministic fixture matrix

All fixtures must be disposable and isolated. For each case, assert both status and granted/denied masks, preserve SDDL before/after, and prove no ACL or file content was modified.

| ID | Fixture | Expected result |
|---|---|---|
| EA-01 | Approved runtime SID has required read/write rights on data leaf; approved policy principals only | PASS only if every ancestor and protected leaf is fully evaluated |
| EA-02 | Untrusted user has explicit FILE_WRITE_DATA on data leaf | BLOCKED |
| EA-03 | Untrusted user has FILE_ADD_FILE / FILE_ADD_SUBDIRECTORY on ancestor | BLOCKED |
| EA-04 | Untrusted user has DELETE_CHILD on parent | BLOCKED |
| EA-05 | Untrusted user has WRITE_DAC or WRITE_OWNER on any protected ancestor/leaf | BLOCKED |
| EA-06 | Untrusted user has GENERIC_WRITE / GENERIC_ALL after correct mapping | BLOCKED |
| EA-07 | Explicit deny and allow ACEs in canonical ordering | Match documented Windows access-check result; mismatch or ambiguity is UNKNOWN |
| EA-08 | Inherited allow from parent, with inheritance flags and origin recorded | BLOCKED if untrusted write rights are effective |
| EA-09 | Inherited deny plus explicit allow, including non-canonical DACL fixture | Use native API result; non-canonical or unsupported ambiguity is UNKNOWN pending review |
| EA-10 | Broad group membership with only read/traverse rights | Not BLOCKED solely because the SID is broad; PASS only if all rights and chain are evaluated |
| EA-11 | Broad group with write through nested membership | BLOCKED when effective write is granted |
| EA-12 | Deny-only group SID and restricted token | Evaluate using native token semantics; missing token attributes means UNKNOWN |
| EA-13 | Runtime process token versus thread impersonation token | Evaluate the token actually used at the protected operation; missing/failed thread-token query means UNKNOWN |
| EA-14 | Unresolved account name but valid SID in descriptor | Preserve SID; use native access check; name lookup failure alone is not proof of grant or denial |
| EA-15 | Owner is untrusted principal, DACL otherwise appears restrictive | Apply approved owner/WRITE_DAC policy; absent policy means UNKNOWN |
| EA-16 | Enabled take-ownership / backup / restore privilege | Apply approved privilege policy and capture privilege set; unexpected enabled privilege means BLOCKED or UNKNOWN per policy |
| EA-17 | Unsupported callback/object ACE, conditional ACE, or claims-based policy | UNKNOWN unless explicitly supported and qualified |
| EA-18 | ACL unreadable, malformed descriptor, insufficient API buffer, or API error | UNKNOWN |
| EA-19 | ACL changes between descriptor acquisition and access check | UNKNOWN; retry only under bounded policy and preserve race evidence |
| EA-20 | Wrong volume, changed root identity, or reparse point in chain | BLOCKED/UNKNOWN per exact detection; never PASS |

## 6. Ancestor and operation-specific rights

Evaluate each directory from the volume root through the data directory. A safe leaf DACL is insufficient if an untrusted principal can replace or rename the leaf through a parent.

Minimum right categories:
- Data leaf: read, write data, append, write attributes/extended attributes, delete, WRITE_DAC, WRITE_OWNER.
- Parent directories: list/traverse, add file, add subdirectory, delete child, delete, WRITE_DAC, WRITE_OWNER.
- Lock leaf: read/write as required by lock semantics, delete/replace protection, link-count and reparse checks from the separate handle-chain gate.
- Backup/restore destinations: create/replace/delete rights on the nearest existing parent and all ancestors.
- Deployment/staging/active pointer: separate policy and qualification; do not infer these are covered by data-directory checks.

Map generic rights separately for files and directories. A generic mask string in SDDL is not an adequate final result; report the mapped mask and its semantic names.

## 7. Evidence schema

Each run should emit one JSON record per object/principal/requested-mask tuple:

```json
{
  "schema_version": "hpr02-effective-access-v0.1",
  "status": "UNKNOWN",
  "commit": "<exact commit>",
  "windows_build": "<build>",
  "filesystem": "<filesystem>",
  "object": {
    "role": "data_directory",
    "volume_identity": "<handle-derived identity>",
    "file_identity": "<handle-derived identity>",
    "is_directory": true,
    "is_reparse_point": false
  },
  "token": {
    "source": "process|thread_impersonation|authz_context",
    "user_sid": "<SID>",
    "group_sids_with_attributes": [],
    "restricted_sids": [],
    "privileges": [],
    "impersonating": false
  },
  "security_descriptor": {
    "owner_sid": "<SID>",
    "dacl_present": true,
    "dacl_protected": false,
    "sddl_sha256": "<hash>",
    "source": "opened_handle"
  },
  "access_check": {
    "api": "AccessCheck|AuthzAccessCheck",
    "requested_mask": "0x00000000",
    "generic_mapping": {},
    "granted": false,
    "granted_mask": "0x00000000",
    "privilege_set": [],
    "win32_error": 0
  },
  "reason_codes": []
}
```

The schema is illustrative and not yet frozen. Never store access tokens, credentials, private keys, or sensitive user data in CI artifacts. Use synthetic SIDs and disposable fixtures where possible.

## 8. Status semantics

- **PASS:** every required object, principal and right was evaluated using the approved API and token model; no untrusted effective write capability exists; identity and descriptor stability checks passed.
- **BLOCKED:** an untrusted principal has effective prohibited rights, a forbidden owner/privilege condition exists, or a prohibited path/object condition is positively identified.
- **UNKNOWN:** token, descriptor, identity, API, ACE semantics, or race evidence is incomplete or unsupported.
- **NOT_RUN:** a case was not executed. It cannot satisfy a gate.

A diagnostic inventory with no suspicious ACE is not PASS. A green test that only proves the API function loaded is not PASS. A single PASS fixture does not qualify the deployment matrix.

## 9. Exit criteria

The ACL sub-gate may be proposed for review only after:
1. The policy owner approves the trusted/untrusted principal model and privilege policy.
2. The API contract and token acquisition path are documented and reviewed.
3. All EA-01 through EA-20 cases have deterministic expected outcomes and executable tests.
4. Tests run on every supported Windows build and installation layout.
5. Evidence captures token attributes, object identity, descriptor hash, requested/granted masks, API status, and reason codes.
6. Read-only invariants prove no ACL, ownership, file, directory, lock, journal, backup, or restore artifact changed.
7. An independent reviewer confirms the test harness does not conflate inventory, simulated tokens, and real effective access.
8. The result remains separate from HPR-02 production race qualification and trusted-record authentication.

## 10. Current decision

- Existing ACL inventory: **DIAGNOSTIC ONLY; NO PASS POSSIBLE**.
- Effective AccessCheck implementation: **NOT IMPLEMENTED / NOT RUN**.
- Token and privilege policy: **OPEN**.
- ACL qualification: **UNKNOWN / OPEN**.
- Trusted-anchor authentication and anti-rollback: **OPEN**.
- Production HPR-02: **FAIL / BLOCKED**.
- Production runtime changes: **NOT AUTHORIZED**.
