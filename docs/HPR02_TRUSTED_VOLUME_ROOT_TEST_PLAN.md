# HPR-02 Trusted Volume Root — Test Plan and Acceptance Contract

Status: design/test plan only. No production implementation is authorized.
HPR-02 remains FAIL / BLOCKED.

## Why a separate root probe is required

The current volume-root prototype starts with `temp.drive` and opens that
drive-letter root using `CreateFileW`. Its `_handle_metadata` helper already
uses `GetFileInformationByHandleEx(FileIdInfo)` to read the volume serial and
128-bit file ID from an opened handle. This gives us a reusable handle-bound
identity check, but the current root-selection method is not an approved
provisioning contract.

The existing real-volume-mount-point probe proves a disposable mount-point
fixture is backed by a distinct Volume GUID target. It does not establish an
administrator-approved storage root and must not be repurposed as such.

## Separate the two claims

The next qualification must report two independent outcomes:

1. **Mechanism qualification:** a supplied Volume GUID root can be opened
   directly; its returned handle yields a volume identity; a configured
   expected serial/identity is compared with the handle-derived value; mismatch
   and unavailable identity fail closed.
2. **Provisioning qualification:** the configured Volume GUID and expected
   identity came from an administrator-controlled, integrity-protected
   configuration/provisioning process. CI auto-discovery, environment defaults,
   a drive-letter mapping, or a value read from the same untrusted directory
   does not prove this claim.

A passing mechanism test must never be reported as passing provisioning.

## Proposed test-only configuration interface

Use explicit test inputs, with no silent defaults:

- `FOQ6_HPR02_TRUSTED_VOLUME_GUID`: exact Volume GUID root, normalized to
  `\\\\?\\Volume{GUID}\\` form.
- `FOQ6_HPR02_EXPECTED_VOLUME_SERIAL`: expected 64-bit serial as fixed-width
  hexadecimal, sourced independently from the test configuration.
- Optional `FOQ6_HPR02_EXPECTED_ROOT_FILE_ID`: expected 128-bit root directory
  file ID if the deployment contract provisions that value.

If required inputs are absent, malformed, or inconsistent, the positive
integration test reports BLOCKED/UNKNOWN and does not infer a value from
`SystemDrive`, `temp.drive`, or a junction. Negative tests must still run and
prove malformed/mismatched values are rejected.

The production provisioning mechanism is intentionally unspecified until the
deployment owner chooses and documents how the approved values are installed,
protected from modification, rotated after volume replacement, and audited.

## Required mechanism test cases

1. Open the configured Volume GUID root directly with directory semantics and
   a deliberately documented share mask; do not first resolve through a drive
   letter.
2. Query `FILE_ID_INFO` and `FILE_ATTRIBUTE_TAG_INFO` from the returned handle.
   Require a directory, reject reparse attributes, and compare the handle-derived
   volume serial to the independently supplied expected serial.
3. If a root file ID is configured, compare the 128-bit value from that same
   handle. Never substitute path-based `GetVolumeInformationW` output for
   handle-derived identity.
4. Repeat with a different valid Volume GUID and expected serial; require a
   mismatch rejection before any child open or filesystem write.
5. Repeat with malformed GUID, missing serial, malformed serial, unavailable
   handle metadata, and non-directory/reparse candidates. Each must fail closed.
6. After a successful root open, rename or substitute the original textual
   root/mount path where the test environment permits; subsequent child opens
   must remain relative to the retained root handle and must not follow the
   replacement.
7. Record raw Win32/NTSTATUS, handle-derived serial, file ID, attributes, and
   cleanup result. Preserve UNKNOWN separately from PASS/FAIL.

## Handle and cleanup invariants

- Keep the root handle alive until all descendant handles and the lease are
  closed; close in reverse acquisition order on every failure.
- Never reopen a validated root or descendant by pathname.
- Do not use `FILE_SHARE_DELETE` on the trusted root/ancestor chain unless a
  separately documented consumer requirement demonstrates it is necessary and
  the rename threat is still blocked by a stronger invariant.
- Test share-mode compatibility separately for root ancestors, the data
  directory, and the persistent lock leaf. The known data-directory atomic
  replace/hard-link requirements do not justify broad delete sharing on every
  ancestor.
- No pathname fallback is permitted.

## CI and reporting rules

- The Windows matrix should run deterministic negative tests on both
  `windows-2022` and `windows-latest`.
- A positive configured-volume test may run only where the CI environment
  supplies an independently provisioned test configuration. If it does not,
  report BLOCKED; do not auto-promote discovered runner values into trusted
  configuration.
- Keep the unchanged `tests/test_windows_hpr02_race.py` production gate
  mandatory and unmodified.
- A passing root probe is a prerequisite for the next design stage, not a
  replacement for the production race test or full storage-consumer matrix.

## Exit criteria

The root mechanism is qualified only when both Windows matrix jobs show:
- direct Volume GUID root open succeeds for an explicitly configured fixture;
- handle-derived volume identity matches the independent expected value;
- every malformed/mismatch case fails closed before child access;
- retained-handle substitution test remains anchored to the original root;
- every failure path closes all acquired handles;
- no path-based fallback or unexpected write occurs.

Provisioning remains a separate gate until an administrator-controlled
configuration source and its integrity/rotation model are documented and tested.

Disposition until all gates pass: **FAIL / BLOCKED**.
