# Low-Level Syscall-In-Flight Crash Injection Plan v0.1

## Status and disposition

**DESIGN ONLY — NOT EXECUTED — NOT A QUALIFICATION RESULT.**

This document defines a test-only plan for creating deterministic process termination while a filesystem operation is still outstanding inside a syscall/native filesystem call. It does not claim that a process was terminated during an arbitrary kernel instruction, nor that hosted CI proves physical power-loss durability.

HPR-02 remains **FAIL / BLOCKED**. PR #59 remains Draft/Open. No production runtime, updater, process-lock implementation, live database, application file, or recovery path may be modified or exercised by this plan.

## 1. Terminology: what can and cannot be proven

Use these separate evidence labels:

- **BOUNDARY-BEFORE / BOUNDARY-AFTER**: process termination immediately before entering or after returning from the call.
- **CALL-IN-FLIGHT**: the child has entered the filesystem call and the operation is demonstrably blocked awaiting a controlled filesystem response; the controller terminates the child before that response is released.
- **KERNEL-INTERNAL-INSTRUCTION**: evidence that execution was interrupted at a particular internal kernel instruction or mutation point. The FUSE/oplock designs below do not prove this.
- **POWER-LOSS**: loss of power or equivalent storage-controller/device-cache interruption. Process termination and hosted CI do not prove this.

Only report CALL-IN-FLIGHT when the blocking event is observed independently and correlated to the child process and operation. Never relabel it KERNEL-INTERNAL-INSTRUCTION.

## 2. LSI-01 — Linux FUSE fsync held-request probe

### Topology

- Dedicated disposable Linux VM or runner with FUSE support and mount permission.
- A minimal test-only FUSE filesystem mounted under a fresh temporary directory.
- A child process opens a synthetic file on that mount and calls the real `os.fsync(fd)`.
- The FUSE daemon records the incoming FSYNC request (operation ID, inode, PID correlation token, monotonic timestamp) and deliberately withholds its reply.
- The controller waits for the daemon's confirmed pending-request marker, independently verifies the child remains alive, then sends SIGKILL to that child.
- The daemon records whether the kernel cancels the outstanding request and whether the mount remains responsive. Only after all evidence is captured may the daemon release/abort the request and unmount the disposable filesystem.

### Assertions

1. The child reached the real `os.fsync` call; this is not a monkeypatched Python function.
2. The daemon received the corresponding FUSE FSYNC request and had not replied at termination time.
3. The child was terminated while the request remained outstanding.
4. The daemon records request cancellation, disconnect, or timeout exactly as observed; no expected result is hard-coded.
5. A second disposable probe can mount and run after teardown; failure is BLOCKED, not a reason to bypass cleanup or filesystem safeguards.
6. Capture file bytes, length, SHA-256, mount options, kernel/FUSE versions, request trace, process status, and all errors before recovery or remount.
7. Do not infer stable-media persistence from the result. FUSE daemon acknowledgement and host page cache are not equivalent to power-loss-safe storage.

### Request-to-process correlation requirement

Both Linux reference probes now capture the FUSE request context from
`fuse_get_context()` inside the held FSYNC/RENAME callback. The fusepy API
returns a `(uid, gid, pid)` tuple; the probes unpack that exact contract and
record the kernel-reported caller PID, UID, and GID. The evidence records the child PID
and an explicit PID equality result. The qualification runner fails closed
unless the callback PID equals the exact child PID that is independently
observed alive while the request is held and then terminated before reply.

Cross-platform regression tests validate the runner's fail-closed correlation
contract and the source-level presence of the callback-context capture. These
tests do not import fusepy, mount FUSE, or validate the runtime ABI. The first
disposable Linux FUSE run must still verify that the installed fusepy/libfuse
combination exposes the expected request context and reports the child's PID;
a missing or mismatched PID is BLOCKED, not waived.

## 3. LSI-02 — Linux FUSE rename held-request probe

### Topology and current reference harness

A first opt-in harness is provided at `tools/qualification/linux_fuse_rename_inflight.py`. It uses a fresh in-memory FUSE fixture containing a synthetic source and, optionally, a synthetic pre-existing destination. A real child process invokes `os.replace(source, destination)`. The FUSE `rename` callback records the exact source/destination pair and blocks before replying. The controller verifies that the child remains alive, sends SIGKILL, records the child exit status, snapshots the daemon's in-memory namespace, and only then releases the callback with an interruption error.

Run only in a disposable Linux VM after reviewing the harness and mount policy:

```sh
python3 -m pip install fusepy
sudo python3 tools/qualification/linux_fuse_rename_inflight.py --timeout 20
sudo python3 tools/qualification/linux_fuse_rename_inflight.py --timeout 20 --destination-exists
```

The first invocation tests an absent destination; the second tests replacement of an existing synthetic destination. Both are separate evidence cases.

### Evidence interpretation and limitations

- The namespace snapshot is the FUSE daemon's in-memory state **while the RENAME callback is held and before the callback performs any mutation**. It is not a post-kernel-mutation snapshot and must not be described as one.
- The harness demonstrates that the child is blocked in the real `os.replace` syscall path awaiting a FUSE RENAME response. It does not prove that the kernel has partially changed directory metadata.
- The callback deliberately does not perform the rename after release. The child is already terminated; the error release exists only to let the FUSE request unwind.
- The current implementation targets the fusepy/libfuse callback contract `rename(old, new)`; a platform exposing a different callback ABI is BLOCKED until explicitly adapted and reviewed.
- No cleanup, retry, repair, or namespace mutation is permitted before the held-state snapshot.
- Record the exact OS/kernel, libfuse/fusepy versions, command line, stdout/stderr, child status, callback arguments, namespace snapshot, and unmount result.

This is a controlled filesystem request boundary. It demonstrates termination while the syscall is outstanding, not interruption at a selected instruction inside the kernel's rename implementation, and not power-loss durability. The harness is committed but has **not been executed** in a disposable VM; LSI-02 remains **NOT EXERCISED**.

## 4. LSI-03 — Windows NTFS rename/oplock probe

### Topology

- Dedicated disposable Windows Server 2022 VM, local NTFS volume, no production paths.
- Test controller opens a synthetic destination with a documented sharing mode and requests a supported oplock using a test-only native helper.
- Child process invokes the real rename/replacement operation against that destination using the exact API under test (record whether Python `os.replace`, `MoveFileExW`, or `SetFileInformationByHandle(FileRenameInfo[Ex])` is used).
- Controller waits for an actual oplock-break notification correlated to the destination handle and confirms the child has not returned from the rename call.
- Before acknowledging the break, controller terminates the child and records the native completion/error state, oplock state, handles, directory entries, and file identities.
- Oplock acknowledgement/release and fixture teardown happen only after evidence capture.

### Required controls

- First prove that the selected oplock level is supported on the exact NTFS build and that the test handle's share flags permit the intended rename semantics.
- Verify that the break notification is caused by the child operation, not by antivirus, indexing, backup, or unrelated activity.
- Include a positive control where the controller acknowledges the oplock and the child completes normally.
- Include a negative control where the child never issues rename and no break notification is expected.
- Record API return values, GetLastError/NTSTATUS where applicable, process exit status, file IDs, volume serial, sizes, and hashes.

### Limit

An oplock break proves a cache-coherency coordination event. It does not by itself prove the exact internal NTFS metadata mutation point. Report CALL-IN-FLIGHT only if the child is confirmed waiting on the correlated operation. Do not claim KERNEL-INTERNAL-INSTRUCTION.

## 5. LSI-04 — Windows flush path

An oplock is not a valid substitute for a blocked `FlushFileBuffers` operation. A separate Windows flush probe requires a dedicated, reviewed test environment with a controllable storage/filter layer capable of holding the actual flush request outstanding.

Do not install an unreviewed minifilter, patch kernel behavior, or alter a user's storage stack as part of ordinary CI. The probe must be isolated to a disposable VM and use a reviewed driver/signing/deployment procedure. If this environment is unavailable, record LSI-04 as **NOT EXERCISED / BLOCKED**.

Evidence must distinguish:
- user-mode API entry and return;
- kernel request dispatch and completion, if independently observable;
- lower storage stack completion, if instrumented;
- device-cache flush semantics and actual power-loss protection, which require separate device/platform qualification.

## 6. Shared evidence contract

Each run emits an immutable evidence directory before teardown:

- run ID, scenario ID, UTC and monotonic timestamps;
- OS build, kernel build, filesystem type/version, mount/volume identity;
- exact operation/API and arguments (redact no test-relevant fields; never include user data);
- child PID, parent PID, process start identity, exit code/signal;
- independent blocked-request event and correlation identifier;
- request-entered, controller-terminate, request-cancelled/completed timestamps;
- source/destination names, file IDs/inodes, sizes and SHA-256 before and after;
- directory listing before and after;
- handle/oplock state and native error codes;
- evidence manifest with hashes for every evidence file;
- explicit evidence grade: BOUNDARY, CALL-IN-FLIGHT, KERNEL-INTERNAL-INSTRUCTION, or POWER-LOSS.

If evidence capture fails, the scenario fails. Do not delete or rewrite the evidence to make a rerun pass.

## 7. Scenario matrix

| ID | OS / fixture | Operation | Controlled hold | Intended grade |
|---|---|---|---|---|
| LSI-01 | Linux / FUSE | real fsync | pending FUSE FSYNC reply | CALL-IN-FLIGHT |
| LSI-02 | Linux / FUSE | real replace/rename | pending FUSE RENAME reply | CALL-IN-FLIGHT |
| LSI-03 | Windows Server 2022 / NTFS | native rename/replace | correlated oplock break before acknowledgement | CALL-IN-FLIGHT, only if child wait is independently confirmed |
| LSI-04 | Windows Server 2022 / disposable storage stack | FlushFileBuffers | controlled lower-stack flush hold | CALL-IN-FLIGHT, only if independently instrumented |
| LSI-05 | Each fixture | process termination | terminate while request is outstanding | corroborates LSI-01..04 |
| LSI-06 | Each fixture | read-only inventory | repeated post-termination observation | evidence-preservation result |

## 8. Acceptance gates

A scenario is PASS only when:
1. the exact intended API is called by a real child process;
2. the external hold is observed and correlated to that child operation;
3. termination occurs before the held request is released;
4. process termination and request cancellation/completion are recorded;
5. pre/post namespace and file evidence is captured without mutation;
6. evidence manifest hashes verify;
7. a fresh disposable fixture can be created and torn down safely;
8. the result is reproducible on at least three independent runs on the same qualified image.

Any missing correlation, timeout, unsupported oplock, missing privilege, FUSE unavailable, evidence loss, or unexpected fixture state is **BLOCKED / NOT EXERCISED**, never PASS.

## 9. What this plan does not certify

- Arbitrary kernel-internal instruction interruption.
- NTFS/ext4/APFS implementation correctness for all crash points.
- Controller, drive, firmware, volatile write-cache, or power-loss behavior.
- SQLite checkpoint/backup internal crash points not separately instrumented.
- Target-machine equivalence.
- Production updater recovery or HPR-02.
- Safety of any production file replacement or rollout.

## 10. Next execution order

1. Implement LSI-01 in a disposable Linux VM with FUSE; run positive, negative, and three repeated in-flight termination trials.
2. Implement LSI-02 with source-absent and destination-present cases.
3. Implement LSI-03 on a disposable Windows Server 2022 NTFS VM; first qualify oplock support and correlation.
4. Keep LSI-04 blocked until a reviewed storage/filter test environment exists.
5. Attach raw traces and evidence manifests to the draft PR. Update the PR's NOT EXERCISED list only for scenarios actually completed.
6. Keep HPR-02 **FAIL / BLOCKED** and PR #59 Draft/Open until the user explicitly approves any change in disposition.


## 11. LSI-01 reference harness

A first opt-in harness is provided at `tools/qualification/linux_fuse_fsync_inflight.py`.

### Preconditions

- Disposable Linux VM; do not run on a production host.
- Root or equivalent mount capability, `/dev/fuse`, `fusermount3` (or `fusermount`), libfuse, and Python package `fusepy`.
- The test creates a private `TemporaryDirectory` and mounts only beneath it. It does not accept a user data path.
- Run only after reviewing the script and the VM's mount/security policy.

Example setup and invocation (distribution package names vary):

```sh
python3 -m pip install fusepy
sudo python3 tools/qualification/linux_fuse_fsync_inflight.py --timeout 20
```

The harness:
1. starts a minimal in-memory FUSE filesystem;
2. launches a real child that writes a synthetic file and calls `os.fsync`;
3. waits for the FUSE daemon's actual FSYNC callback to enter and hold;
4. confirms the child is still alive, then sends SIGKILL before replying to the callback;
5. releases the callback, unmounts before temporary-directory cleanup, and prints a JSON evidence record.

A return code of zero reports only the harness's **CALL-IN-FLIGHT** criterion. It is not a durability certification. A nonzero return, missing device, unsupported mount, timeout, or unmount failure is BLOCKED. Preserve the complete stdout/stderr and host/kernel details with the run record.

### Current implementation qualification

The reference harness is committed but has **not been executed** in this session. It has not yet been exercised on a disposable Linux VM, reviewed against multiple fusepy/libfuse versions, or independently audited. Therefore LSI-01 remains **NOT EXERCISED** until a real VM run produces retained evidence and a reviewer verifies the request/termination correlation.


## 12. LSI-02 reference harness execution status

The LSI-02 reference harness is committed but not run in this session. No Linux FUSE request trace, repeated trial, or runtime evidence is available. Its implementation status is not a qualification result; LSI-02 remains **NOT EXERCISED / BLOCKED** pending disposable-VM execution and independent review.


## 12. Repeatable LSI-01 / LSI-02 execution and evidence capture

A test-only runner now repeats each FUSE case at least three times and retains each probe's stdout/stderr plus a SHA-256 manifest in a newly created evidence directory:

```sh
sudo python3 tools/qualification/linux_fuse_inflight_qualification.py \
  --trials 3 --timeout 30 \
  --evidence-dir ./qualification-evidence/lsi-fuse-$(date -u +%Y%m%dT%H%M%SZ)
```

The runner executes nine trials by default: three LSI-01 FSYNC trials, three LSI-02 rename trials with destination absent, and three LSI-02 rename trials with destination present. It refuses to overwrite an existing evidence directory, stores stdout and stderr separately for every trial, and writes `manifest.json` last. The manifest records per-trial process exit status, reported evidence grade, correlation checks, and SHA-256/size for each retained raw output file. A failed or unparsable trial is BLOCKED; evidence is not deleted on failure.

The runner's PASS is limited to repeated **CALL-IN-FLIGHT** observations according to the existing FUSE callback contract. It does not establish post-kernel namespace mutation state, KERNEL-INTERNAL-INSTRUCTION, power-loss durability, or production recovery. Run only in a disposable Linux VM after reviewing the harnesses and confirming FUSE mount permission. Do not upload evidence containing unrelated host information; use only the synthetic fixture environment.

The runner and documentation are source changes only until executed on a disposable Linux VM. LSI-01 and both LSI-02 cases remain **NOT EXERCISED** until the complete nine-trial run and manifest verification are independently reviewed.


### Runner interruption and process-tree handling

The repeatable runner starts each probe in a new POSIX session/process group. On a runner timeout, SIGINT, or SIGTERM, it sends SIGTERM to the whole probe process group, allows a bounded one-second unwind interval, then sends SIGKILL to any remaining members and waits for the direct child. The append-only trial journal is written before each launch; direct stdout/stderr files preserve partial output. A handled SIGINT/SIGTERM produces an INTERRUPTED manifest. SIGKILL, host failure, or power loss can still prevent final manifest publication; in that case, preserve the evidence directory and inspect the journal without modifying it.

The process-tree unit test is exercised only on Linux/POSIX CI. Hosted CI validates this cleanup helper with a synthetic parent/grandchild process; it does not execute either FUSE filesystem probe. The FUSE runtime qualification remains NOT EXERCISED until the nine-trial command above runs on a disposable Linux VM.


### Runner SIGKILL supervision hardening

The runner now applies Linux `PR_SET_PDEATHSIG=SIGKILL` to each probe child before executing it, with a parent-PID race check. This closes a critical lifecycle gap: SIGKILL cannot be caught by the runner, and without parent-death supervision a FUSE probe could otherwise outlive a killed runner and continue writing into the evidence directory. The child remains in its own process session for bounded process-group cleanup on handled timeout/SIGINT/SIGTERM; parent death independently kills the direct probe process.

A Linux-only synthetic regression test kills the runner with SIGKILL and verifies that its probe child is no longer running. This tests process supervision only; it does not execute FUSE or establish evidence-directory quiescence against unrelated processes. The inventory must still be run only after the VM operator confirms that all runner/probe descendants and external writers have stopped.


### Opt-in disposable GitHub-hosted Linux VM execution

An opt-in job is defined in `.github/workflows/windows-smoke.yml`. It runs only when manually dispatching that workflow **and** the repository Actions variable `FOQ6_ENABLE_LINUX_FUSE_QUALIFICATION` is exactly `true`. It uses a fresh `ubuntu-24.04` hosted runner, installs FUSE prerequisites and fusepy, executes all nine trials, runs the read-only evidence inventory, and uploads a 30-day evidence archive even when the qualification step fails.

The job fails closed if `/dev/fuse` is unavailable, the runner is not PASS, the inventory is not `INVENTORY_INTEGRITY_OK`, or evidence packaging fails. The variable is not enabled by this change; no FUSE mount or probe has been executed by merely adding this workflow. An operator must explicitly enable the repository variable and manually dispatch the workflow to request the test. Hosted-runner support and the actual FUSE/libfuse behavior remain unverified until that run completes and its artifact is independently reviewed.


### Full runner → probe → syscall-worker lifetime chain

The first parent-death-signal hardening covered only runner → probe. A second lifecycle review found that both FUSE probes launch a separate syscall worker (`fsync()` or `os.replace()`), which could outlive a killed probe unless it also has parent-death supervision.

Both `linux_fuse_fsync_inflight.py` and `linux_fuse_rename_inflight.py` now set `PR_SET_PDEATHSIG=SIGKILL` on their syscall worker before exec, with the same expected-parent-PID race check. The Linux-only regression test now creates a synthetic three-level process tree (runner → probe → worker), SIGKILLs the runner, and verifies that both descendants are no longer running.

This is process-lifetime containment, not a proof that every possible daemon/library helper or unrelated external writer has stopped. The operator must still verify the disposable VM is quiescent before inventory or artifact sealing. The FUSE opt-in variable remains disabled; no real FUSE probes have yet run.
