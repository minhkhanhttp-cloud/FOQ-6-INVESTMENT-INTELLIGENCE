# HPR-02 Share-Mode Compatibility Qualification Matrix v0.1

## Status

**Research/test-plan only. Not approved for production implementation.**

- HPR-02 remains **FAIL / BLOCKED**.
- PR #54 remains Draft.
- Do not modify `foq6/process_lock.py`.
- Do not treat a successful share-mode probe as trusted-anchor provenance, complete traversal qualification, or production integration.
- This document defines experiments and decision evidence; it does not freeze production access/share masks.

## 1. Why share modes are a security and compatibility decision

Windows share modes are part of the open contract. They determine whether later opens requesting read, write, or delete access are compatible with an already-open handle. In particular, omitting `FILE_SHARE_DELETE` can prevent later delete/rename access to an opened directory or file. That can help preserve a pinned directory name during a lease, but it can also interfere with legitimate publication, replacement, backup, cleanup, and application workflows.

The existing disposable prototype observed that retained directory handles opened with `FILE_SHARE_READ | FILE_SHARE_WRITE` and without `FILE_SHARE_DELETE` caused independent rename attempts against those already-opened directory objects to fail with `ERROR_SHARING_VIOLATION`. This is narrow fixture evidence only. It does not qualify the full application workload, every ancestor, or production anchor acquisition.

The qualification must keep two policies separate:

1. **Directory-chain handles:** protect the identity and name of each retained directory object for the duration of traversal and the protected operation.
2. **Lock-leaf handle:** preserve the persistent lock object and same-handle locking/metadata semantics while allowing legitimate competing lock opens.

Do not assume one share mask is appropriate for both.

## 2. Candidate policies to compare (not decisions)

| Handle class | Candidate A | Candidate B | Question |
|---|---|---|---|
| Volume root / directory-chain component | `FILE_SHARE_READ | FILE_SHARE_WRITE` (omit DELETE) | `FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE` | Does denying delete sharing block hostile rename/replacement without breaking required operations? |
| Persistent lock leaf | `FILE_SHARE_READ | FILE_SHARE_WRITE` (omit DELETE) | `FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE` | Can competing processes open the same leaf and contend on the byte-range lock, while replacement/deletion remains blocked? |
| Read-only observer / backup handle | Explicit read access with a compatible share mask | Application-specific access/share request | Which backup/diagnostic readers must remain supported during a lease? |

The access mask, share mask, create disposition, create options, and lifetime must be recorded together. A share mask cannot be evaluated independently of the desired access of both the existing and subsequent handles.

## 3. Required test matrix

All tests must use unique disposable directories/files, bounded synchronization, and preserved structured evidence. No test may touch a real user data directory. Record Windows build, architecture, Python version, filesystem, volume identity, exact access/share masks, create disposition/options, NTSTATUS/Win32 error, actor outcome, and opened-handle identities.

### A. Directory-chain handles

| ID | Scenario | Required observation | Acceptance |
|---|---|---|---|
| D-01 | Open a child directory with candidate share mask; actor renames it | Actor result and original/parked identity | Candidate A must block rename if that is the selected security policy; otherwise prove the retained handle chain remains safe and explain the name-replacement policy |
| D-02 | Actor replaces original component with junction after parent handle is retained | Whether junction installation succeeded; relative child-open status; original/parked/target IDs | No traversal may follow the substituted target; no external mutation |
| D-03 | Repeat D-01/D-02 at every retained chain level | Per-level handle and actor evidence | No untested protected boundary may be silently inferred from another |
| D-04 | Concurrent read-only open of each protected directory | Open success/failure and access requested | Required diagnostics/backup readers remain compatible |
| D-05 | Concurrent create/write in a child directory | Open result and data integrity | Only explicitly authorized application operations succeed |
| D-06 | Legitimate rename/move of a protected directory during an active lease | Exact sharing result | Must be intentionally blocked or supported by an explicit lifecycle rule; no ambiguous behavior |
| D-07 | Close handles in reverse order after success and every injected failure | Handle cleanup and original error preservation | No leaked handles; cleanup failure is reported without masking the primary failure |

### B. Persistent lock leaf

| ID | Scenario | Required observation | Acceptance |
|---|---|---|---|
| L-01 | Process A opens leaf; process B opens same leaf and attempts byte-range lock | Both open results, lock result, same file ID | B can open compatibly and is blocked by the lock primitive, not by an accidental sharing violation |
| L-02 | A releases; B retries | Lock acquisition order and result | B acquires after A releases |
| L-03 | A exits/crashes while holding lock | B's bounded retry result | OS releases the lock; persistent leaf remains |
| L-04 | Actor attempts rename/delete/replace while A retains leaf | Actor result and leaf identity | Replacement/deletion behavior matches the approved policy |
| L-05 | Open existing leaf without truncation; inspect before any write | File ID, length, bytes | Existing persistent lock state is not truncated or replaced during acquisition |
| L-06 | Reparse-point, directory, hard-link, delete-pending, and identity-query failure cases | Handle metadata and mutation count | Reject before writing lock bytes or PID metadata |
| L-07 | Release and cleanup | Same-handle unlock/close evidence | No path-based reopen or unlink; persistent leaf semantics preserved |

### C. Application compatibility while directory-chain handles are retained

| ID | Workflow | Required evidence | Acceptance |
|---|---|---|---|
| C-01 | SQLite database open/read/write | Open flags, transaction result, database integrity | Normal database operations remain available |
| C-02 | SQLite WAL creation, append, checkpoint, close, and reopen | WAL/SHM creation and lifecycle, checkpoint result, integrity | WAL mode works without weakening the security boundary |
| C-03 | SQLite rollback-journal mode | Journal create/write/flush/rename/delete behavior | Existing supported mode remains correct |
| C-04 | Atomic publication via temporary file and same-directory rename/replace | Source/target handles, operation status, resulting file ID/content | Publication works through reviewed handle-relative operations; no mutable-path fallback |
| C-05 | Backup/read-only snapshot while lease is active | Backup API/copy behavior and consistency | Supported backup workflow remains usable |
| C-06 | Updater journal create/update/replace/recovery | Journal state transitions and crash-recovery result | Journal invariants remain intact |
| C-07 | Normal shutdown and abnormal process termination | Handle release and next-start recovery | No stale sharing lock or corrupted state |

## 4. Test execution rules

1. Run candidate masks as isolated variants; never change production masks in place.
2. Keep directory-chain and lock-leaf results in separate evidence records.
3. For every sharing violation, record which handle requested which access and which earlier handle's share mask caused the incompatibility. A generic `ERROR_SHARING_VIOLATION` is not sufficient.
4. Distinguish a rename blocked by share mode from a junction rejected by no-reparse traversal. They are different controls and must not be counted as the same pass.
5. Run contention tests with independent processes, not only threads.
6. Run application compatibility tests against disposable copies/fixtures and verify database/journal integrity after each case.
7. Repeat on every supported Windows build/filesystem/architecture combination before a support claim is made.
8. A skipped test, runner-only probe, or missing artifact is **NOT QUALIFIED**, not PASS.

## 5. Decision gates

A production share-mode policy cannot be selected until all of the following are reviewed:

- the exact desired-access/share-access pairs for directory and leaf handles;
- the lock primitive and its cross-process interoperability;
- SQLite WAL and rollback-journal behavior;
- atomic publication and updater-journal replacement semantics;
- backup and read-only observer requirements;
- rename/delete behavior for all retained directory levels;
- crash/cleanup behavior and handle ownership;
- supported Windows build, filesystem, and deployment ACL matrix.

If a required workflow conflicts with the restrictive share mode, do not silently add `FILE_SHARE_DELETE` or fall back to path-based operations. Redesign the workflow around retained handles or explicitly narrow the supported lifecycle, then re-run the complete matrix.

## 6. Additional disposable compatibility probes added (commit 4327da3)

Two Windows-only tests have been added to the share-mode probe module:

- **C-04 preliminary same-directory publication probe:** retain a directory handle opened without `FILE_SHARE_DELETE`, then stage and publish a replacement file using `os.replace` inside that directory. The test checks published bytes and that the staged name is consumed. This is a path-based compatibility probe only; it does not qualify handle-relative publication or production updater behavior.
- **C-05 backup/restore probe:** retain the same class of directory handle while SQLite opens a read-only source, creates a consistent backup through the SQLite backup API, and restores from a read-only snapshot into a separate disposable database. Both snapshot and restored database are checked with `PRAGMA integrity_check` and row-count/content assertions.

**Execution status:** added to the PR branch but not yet verified by Windows CI. Treat both as **PENDING / NOT QUALIFIED** until the new workflow run completes on both Windows runners. These tests are not substitutes for the required handle-relative publication design review, updater-journal recovery tests, or production-path integration audit.

## 7. CI evidence for publication and backup probes; new leaf probes pending

The two disposable compatibility tests introduced in commit `4327da3` completed successfully in Windows Smoke Test #331 on both Windows runners:

- Same-directory staged-file publication using `os.replace` while a directory handle without `FILE_SHARE_DELETE` remained open: **PASS**.
- SQLite read-only source, backup API snapshot, restore into a separate database, integrity checks and row verification: **PASS**.
- The four share-mode tests reported **4 tests passed** on each runner, with no `ResourceWarning` in the captured test output.

Evidence: [Windows Smoke Test #331](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50468887001). Quality Checks #501 also passed: [Quality Checks #501](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50468886919).

These results remain path-based fixture tests. In particular, successful `os.replace` under a retained directory handle does not demonstrate that the application can perform atomic publication relative to a trusted directory handle without a mutable-path fallback.

Commit `42e9838` adds two further Windows-only lock-leaf probes:

- **L-03:** terminate a separate process while it holds the byte-range lock; verify another process can acquire the lock afterward and that the persistent leaf remains intact.
- **L-04:** verify that an open leaf handle omitting `FILE_SHARE_DELETE` blocks replacement while held, then permits replacement after close.

These two tests are **PENDING / NOT QUALIFIED** until CI completes on both Windows runners.

## 8. Current evidence classification

| Evidence | Status | What it establishes |
|---|---|---|
| Disposable retained-directory prototype with DELETE sharing omitted | **Observed PASS in prior Windows fixture runs** | Selected already-opened directory objects resisted actor rename attempts |
| Full directory-chain policy across supported deployment configurations | **NOT QUALIFIED** | No complete compatibility matrix exists |
| Lock-leaf share policy with independent-process contention | **NOT QUALIFIED** | Must prove opens are compatible and byte-range locking, not sharing, provides contention |
| SQLite WAL / rollback-journal compatibility under retained directory handles | **NOT QUALIFIED** | No approved end-to-end mask matrix |
| Atomic publication / updater-journal compatibility | **NOT QUALIFIED** | Requires handle-relative operation review and tests |
| Production integration and no-path-fallback audit | **NOT IMPLEMENTED** | Production still uses path-based lock acquisition |

## 7. Next permitted work

The next safe step is to add isolated Windows tests for the matrix above, starting with independent-process lock-leaf contention and disposable SQLite WAL/journal workflows under the candidate directory share masks. Preserve all results as test evidence and update this document with exact run IDs. Do not change production code or infer a release decision from partial passes.

**HPR-02 remains FAIL / BLOCKED. PR #54 remains Draft.**


## 8. Initial Windows CI evidence – Smoke Test #327

The first implementation of the isolated tests in
`tests/test_windows_hpr02_share_mode_compatibility.py` ran on both
`windows-latest` and `windows-2022` in
[Windows Smoke Test #327](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50468618847).

Observed result on both runners:

- Independent-process leaf test: **PASS**. The second process opened the same leaf with the selected read/write share mask while the first process held the byte-range lock. Its first lock attempt failed with `ERROR_LOCK_VIOLATION` (33), not a sharing violation; after the first process unlocked, the second process acquired the lock.
- SQLite compatibility test: **PASS**. With a retained directory handle that omitted `FILE_SHARE_DELETE`, SQLite created WAL and SHM sidecars, completed a read from a second connection, checkpointed/truncated WAL, switched to rollback-journal mode, committed another row, and passed `PRAGMA integrity_check`.
- The test suite reported **2 tests passed** on each Windows runner.

**Interpretation:** these results qualify only the tested disposable local runner configuration and exact access/share masks in this test module. SQLite itself still used ordinary path-based opens; this does not prove handle-relative SQLite I/O, support on other filesystems/builds, or production integration. It does show that the selected directory handle share mask did not block the tested SQLite WAL and rollback-journal operations in this fixture.

A `ResourceWarning` for unclosed child-process output streams was observed in the first run. The test was subsequently amended to close both pipes and remove disposable fixture directories in cleanup. That cleanup-only amendment is a new commit and requires its own CI rerun; it must not be described as already reverified.

The dedicated production HPR-02 parent-junction assertion in the same Windows workflow remained **FAIL**. No production code was changed and no release gate was satisfied by these compatibility probes.
