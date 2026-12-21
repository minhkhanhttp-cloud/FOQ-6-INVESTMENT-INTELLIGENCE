# HPR-02 Trusted-Root Review — Provenance and Handle-Chain Limits

Status: investigation record only; HPR-02 remains FAIL / BLOCKED.

Reviewed branch: `qualification/hpr02-publication-handle-probe`
Reviewed head before this record: `7fd853fc4337f684f47214de5a233f6aa2bfe1a7`

## Scope and safety boundaries

This review is test/design-only. It does not modify `foq6/process_lock.py` or
`tests/test_windows_hpr02_race.py`. It does not authorize production integration,
pathname fallback, merge, or rollout. The unchanged production parent-junction race
remains a mandatory gate.

## Findings from existing prototypes

### 1. Direct pinned-directory prototype

`tests/test_windows_hpr02_handle_anchored.py` opens the disposable `data`
directory by absolute pathname, retains that handle, then allows an actor to rename
the directory and replace its old pathname with a junction. A relative lock-leaf
open through the retained handle lands in the parked original directory.

This supports the narrow invariant that, after a directory object has been opened
and its handle retained, a later pathname substitution does not retarget a child
open relative to that handle. It does not qualify how the initial directory handle
was obtained, establish trusted-root provenance, or authenticate the configured
storage root.

### 2. Volume-root-relative traversal prototype

`tests/test_windows_hpr02_volume_root_relative_prototype.py` opens a volume root,
then opens each child relative to the immediately preceding retained handle. It
records volume serial and 128-bit file ID, rejects observed reparse-point components,
and includes race probes at child boundaries.

The chain derives its root path from `temp.drive + "\\\\"` (the drive-letter
root) and opens it using `CreateFileW`. A separate inventory obtains a Volume GUID
path and volume serial for the runner, but explicitly describes this as runner
observation rather than authenticated provisioning.

Therefore the test demonstrates a parent-relative chain from the runner's currently
mapped drive root. It does not prove that a production configured root is bound to
an administrator-approved Volume GUID and expected volume identity. The
drive-letter-to-volume mapping and its trust policy must be established before
this can serve as a production trust anchor.

### 3. Share-mode distinction

The general `_open_relative` helper in the volume-root prototype uses
`FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE` for every opened
component. This permits rename/delete sharing while handles are retained. It is
sufficient to study whether relative opens remain anchored to the retained parent
object, but it is not evidence that ancestor rename is prevented.

Separate integrated-chain/share-compatibility evidence uses a stricter policy:
ancestor handles are read-share-only; the data directory allows read+write sharing
needed by tested atomic publication; the persistent lock leaf omits delete sharing.
These are distinct experimental configurations and must not be conflated.

A production design must state the exact access/share mask for each handle class
and qualify it against actual consumers (SQLite/WAL, backups, journal updates,
atomic replace/hard-link publication, recovery, and updater operations). Any
necessary share-delete permission must be justified per object and operation,
not generalized to all ancestors.

### 4. Handle lifetime and failure cleanup

The volume-root prototype includes a mid-chain failure-path test that closes all
previously acquired handles in reverse order. This is a useful test invariant.
Production must preserve it for every failure point, including metadata-query
failure, reparse detection, volume-identity mismatch, leaf-open failure,
byte-range-lock failure, and publication/recovery errors.

The retained ancestor chain must remain alive for the complete lock lease and any
operation whose safety depends on the chain. Closing an ancestor early would
invalidate the trust argument even if the leaf handle remains open.

## Required trusted-root contract before production work

1. **Provisioned identity:** define the approved Volume GUID, expected volume
   identity/serial, filesystem constraints, and configured root-relative path
   through an administrator-controlled provisioning/configuration process.
   Runtime discovery alone is not authorization.
2. **Root acquisition:** open the approved Volume GUID root, not merely an
   unvalidated drive-letter path; inspect the returned handle and compare its
   volume identity with the provisioned expectation. Fail closed on mismatch or
   unavailable identity.
3. **Component traversal:** open every descendant relative to its retained parent
   handle; reject reparse points and non-directory components; verify volume
   identity and file ID for each returned handle. Do not reopen a validated
   component by pathname.
4. **Ancestor policy:** retain every validated ancestor for the lease lifetime.
   Apply and document the narrowest share modes compatible with verified
   production consumers. Test rename/delete attempts at every boundary.
5. **Leaf acquisition:** open the lock leaf relative to the final retained data
   directory handle; inspect the returned leaf handle before writing; preserve
   existing hard-link/reparse protections and same-handle byte-range-lock/PID
   metadata semantics.
6. **Failure atomicity:** close all acquired handles in reverse order on every
   failed path; never continue with a partial chain or fall back to pathname
   acquisition.
7. **Consumer compatibility:** rerun the full storage-consumer matrix and
   unchanged production race test on supported Windows/filesystem combinations.
   NTFS hosted-runner evidence alone is not a general filesystem guarantee.

## Qualification decision

Current evidence supports handle-relative traversal as a promising design
direction, not a production-ready replacement. The initial trust anchor remains
unqualified, and the share-mode configurations in the prototypes are not
interchangeable.

Disposition: **FAIL / BLOCKED — no production code change authorized.**

Next gate: define and test an administrator-provisioned Volume GUID root contract,
then qualify root-handle acquisition and identity verification under adversarial
mapping/substitution conditions. Keep the unchanged production parent-junction
race test mandatory and unmodified.
