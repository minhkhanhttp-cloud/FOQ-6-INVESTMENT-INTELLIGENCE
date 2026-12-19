# Windows Effective-Access Qualification Design v0.1

## Status

Design only. No effective-access implementation is approved by this document. The PowerShell ACL inventory remains diagnostic-only and can return only `BLOCKED` or `UNKNOWN`. Runtime Host and updater remain blocked.

## Goal

Replace raw-ACE inference with Windows authorization evaluation for the exact security token used by FOQ-6 and for test identities representing untrusted local principals. The evaluator must not claim that a SID is harmless merely because its display name is unresolved or because no obvious allow ACE was found.

## Required evaluation boundary

1. Open the target object without following reparse points silently; obtain a stable handle and file identity.
2. Read the owner and security descriptor from that handle. Failure to open/read the security descriptor is `UNKNOWN`.
3. Obtain the real access token for the process identity. Preserve enabled, deny-only, restricted, and integrity-related token attributes; do not reconstruct group membership from account names.
4. Use a Windows-native authorization API with the correct file/directory generic mapping and requested access masks. The implementation must delegate ACE ordering, inherited ACE processing, deny semantics, owner rights, and token group expansion to Windows. The diagnostic inventory must also emit one path-level record per inspected object (including owner SID, protected/canonical DACL flags, and descriptor SDDL), independently of ACE rows; an empty DACL/ACE collection must not erase object-level security metadata.
5. Evaluate directory mutation rights separately from file content rights. At minimum include create file, create directory, append/write data, write attributes, delete child, delete, write DACL, and take ownership.
6. For a non-current test principal, use a real isolated test account and obtain its actual logon token. Do not synthesize an incomplete token from a SID string.
7. If conditional/callback/object ACEs, claims, restricted tokens, privileges, or unsupported filesystem semantics cannot be evaluated faithfully, return `UNKNOWN`.
8. Revalidate the handle's file identity and canonical path before emitting a result. A path-only check followed by a later path reopen does not close a replacement race.
9. Record the exact token identity, enabled and deny-only group SIDs, requested access mask, granted/denied result, API error, object type, and descriptor fingerprint in structured diagnostics.

## API implementation decision gate

The implementation spike must compare:
- `AccessCheck` using an actual token and correct `GENERIC_MAPPING`; and
- `AuthzAccessCheck` where conditional ACEs, claims, or resource-manager context require richer authorization semantics.

The selected API must be validated against Windows Security Reference Monitor behavior on supported Windows 10/11 builds. Do not implement a hand-written ACE-order algorithm as a substitute.

The evaluator must explicitly document unsupported ACE types and privilege semantics. A successful API call for one requested mask is not proof for all write-capable operations; each relevant operation class must be checked.

## Required test matrix

| Fixture | Expected result |
|---|---|
| Current user token with read-only access | Read allowed; all write masks denied |
| Current user token with write access | Write allowed for the exact mask; policy result depends on principal allowlist |
| Untrusted local user with explicit write ACE | `BLOCKED` |
| Nested local group grants write | `BLOCKED` |
| Deny ACE overrides an applicable allow ACE | Windows API result must match effective denial |
| Deny-only group SID | Must follow token attributes; never treat as enabled allow group |
| Inheritance disabled / protected DACL | Report protected state and evaluate actual descriptor |
| Inherited allow from parent | Report inherited origin and evaluate effective access |
| Unresolved SID in descriptor | Preserve SID; return `UNKNOWN` unless Windows API can conclusively evaluate the token impact |
| ACL/security descriptor cannot be read | `UNKNOWN` with native error code |
| Unsupported callback/conditional/object ACE | `UNKNOWN` until full semantics are supported |
| Reparse-point or handle identity changes | `BLOCKED` or `UNKNOWN`; never `PASS` |
| Concurrent parent replacement attempt | No path-only success; stable-handle verification required |

All ACL-changing fixtures must run only in disposable CI directories or isolated VMs. The production inspector itself must never call `Set-Acl`, `icacls /grant`, `icacls /reset`, take ownership, or alter descriptor contents.

## Evidence and non-mutation proof

For every fixture:
- capture SDDL and owner before inspection;
- capture target file hashes and directory entry inventory where applicable;
- run the inspector;
- capture SDDL, owner, hashes, and directory inventory again;
- compare before/after exactly;
- preserve API return codes and structured reports as CI artifacts.

A failed or incomplete before/after comparison is `UNKNOWN`, not a warning that can be ignored.

## Release gate

ACL may be promoted beyond `UNKNOWN` only after:
- native effective-access implementation is reviewed;
- all supported Windows CI fixtures pass;
- Windows 10 and Windows 11 qualification passes on supported local filesystems;
- unreadable ACL and unsupported ACE cases demonstrably fail closed;
- before/after security descriptor and data-integrity evidence is clean;
- handle/path race assumptions are closed or explicitly excluded from the threat model.

Even then, ACL qualification satisfies only the ACL sub-gate. It does not independently authorize Runtime Host or updater activation.
