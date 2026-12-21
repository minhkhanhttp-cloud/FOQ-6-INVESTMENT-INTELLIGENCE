# HPR-02 Trusted Volume GUID Root Probe — CI Contract

**Status:** test-only mechanism probe; HPR-02 remains **FAIL / BLOCKED**.  
**Production changes:** none. \`foq6/process_lock.py\` and the mandatory production race test remain untouched.

## Inputs and provenance boundary

The Windows API matrix reads only these explicitly supplied CI variables:

- \`FOQ6_HPR02_TRUSTED_VOLUME_GUID\`: exact \`\\?\Volume{GUID}\\\` root.
- \`FOQ6_HPR02_EXPECTED_VOLUME_SERIAL\`: independently configured 64-bit handle-identity serial, 16 hexadecimal characters.
- \`FOQ6_HPR02_EXPECTED_ROOT_FILE_ID\`: optional independently configured 128-bit root file ID, 32 hexadecimal characters.

These values are passed from GitHub Actions \`vars.*\`; the probe does not call volume enumeration, \`GetVolumePathNameW\`, \`GetVolumeNameForVolumeMountPointW\`, \`SystemDrive\`, \`TEMP\`, or drive-letter resolution to select a root. It opens only the exact configured Volume GUID path.

The repository owner must provision the variables separately from the runner and record their origin/change control. A variable value copied from the same runner's discovery output is not independent provisioning. Presence of CI variables proves only that explicit values were supplied; it does not authenticate the administrator, establish protected configuration storage, or close the trusted-anchor provisioning gate.

## Result semantics

- Missing GUID or expected serial: write evidence with \`status=BLOCKED\` and reason \`INDEPENDENT_TRUSTED_VOLUME_CONFIGURATION_MISSING\`; positive mechanism test is skipped. No root candidate is inferred.
- Malformed GUID/serial/file ID: \`FAIL\`; no volume is opened.
- Configured GUID cannot be opened or handle metadata is unavailable: \`FAIL\` with raw Win32 error.
- Returned handle is not a directory, is a reparse point, or handle-derived serial/file ID differs from the independent expected value: \`FAIL\`.
- Successful direct open and handle-derived identity comparison: \`PASS_MECHANISM_ONLY\`; \`provisioning_status=NOT_QUALIFIED\`.

Negative parser tests run regardless of whether positive CI variables exist. Separate JSON artifacts preserve negative-case results and positive/BLOCKED mechanism results.

## Mechanism details

The probe uses \`CreateFileW\` on the configured Volume GUID root with directory semantics and \`FILE_SHARE_READ\`, then queries \`FILE_ID_INFO\` and \`FILE_ATTRIBUTE_TAG_INFO\` from that same handle. It requires a directory and rejects reparse-point attributes. It compares the 64-bit volume serial from \`FILE_ID_INFO\` and, when configured, the 128-bit file ID. The root handle is closed in \`finally\`.

This probe does not traverse descendants, create a lock leaf, alter ACLs, or touch FOQ-6 data. It does not prove a complete parent-relative chain, hostile-race closure, API supportability, effective access, or production integration.

## CI matrix

The step runs in the existing \`hpr02-api-contract\` matrix on \`windows-2022\` and \`windows-latest\`. If the required CI variables are absent on either runner, that runner records **BLOCKED**, not a discovered-volume PASS. Evidence is uploaded independently for each matrix OS.

## Decision

A mechanism-only PASS is not a provisioning PASS and cannot change the HPR-02 decision. The unchanged \`tests/test_windows_hpr02_race.py\` remains the mandatory production gate. No pathname fallback, runtime modification, merge, or rollout is authorized by this probe.
