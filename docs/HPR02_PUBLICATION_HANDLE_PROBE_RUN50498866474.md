# HPR-02 publication handle probe — CI evidence 50498866474

Date: 2026-12-19  
Workflow: [FOQ-6 Windows Smoke Test](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50498866474)  
PR: [#57](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/57)

## Scope

The test-only module `tests/test_windows_hpr02_publication_handle_probe.py` exercises native handle-relative publication on disposable Windows runner storage. It does not import or modify `RuntimeProcessLock`, and it does not modify application data.

The test duplicates the source file handle with `DuplicateHandle`, closes the original handle, retains the duplicate, and calls `NtSetInformationFile(FileRenameInformation=10)` with a retained target-directory handle. A separate actor renames the target directory and installs a junction at the old pathname while both handles remain open.

## Results

Both API-matrix jobs completed successfully:

- `HPR-02 API probe (windows-2022)`: SUCCESS.
- `HPR-02 API probe (windows-latest)`: SUCCESS.
- `FOQ-6 Quality Checks`: SUCCESS ([run 50498866337](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50498866337)).

Each Windows matrix job ran both new tests successfully.

### A. Duplicate source handle + retained target directory handle

Observed on both Windows matrix images:

- The source handle was duplicated, then the original handle was closed.
- The duplicate's volume serial + 128-bit file ID matched the source identity recorded before closing the original.
- The target directory was renamed to a parked name; a junction was installed at its former pathname and resolved to the external directory.
- `NtSetInformationFile` returned `NTSTATUS=0x00000000`; `IO_STATUS_BLOCK.Status=0x00000000`.
- Reopening the published leaf relative to the retained target-directory handle returned the same volume serial + file ID as the duplicated source handle.
- The published file appeared in the parked original target directory, not in the external junction target.
- The external sentinel remained byte-for-byte unchanged.

Representative evidence from the two jobs:

| Observation | windows-2022 | windows-latest |
|---|---|---|
| Rename NTSTATUS | `0x00000000` | `0x00000000` |
| IO_STATUS_BLOCK.Status | `0x00000000` | `0x00000000` |
| Publication destination | Parked original directory | Parked original directory |
| External publication | Absent | Absent |
| External sentinel | Unchanged | Unchanged |
| Source identity == published identity | Yes | Yes |

### B. No-replace collision + concurrent publishers

Observed on both Windows matrix images:

- Attempting to publish to an existing destination with replace disabled returned `0xC0000035` in both NTSTATUS and IO_STATUS_BLOCK.Status.
- Existing destination bytes remained unchanged; the source remained present and retained its original identity.
- Two independent source handles competed for one destination name. Exactly one operation returned success and the other returned `0xC0000035`.
- The destination file ID matched the winning source file ID.

This is an empirical result from two disposable CI executions. It is not a formal proof of linearizability under all schedules or filesystems, and it does not establish recovery when completion status is lost.

## Independent mandatory production gate

The same workflow completed with overall conclusion FAILURE because the unchanged production step `Run HPR-02 parent-directory junction race qualification` failed.

The regression and Windows file-recovery suite completed successfully (`Ran 391 tests ... OK`), and the NTFS disposable-runner recovery qualification step succeeded. Neither result overrides the production race failure.

The production race continues to demonstrate redirected acquisition. The test-only publication result does not repair or qualify the existing `RuntimeProcessLock` acquisition path.

## API supportability boundary

Microsoft documents that `DuplicateHandle` returns a handle referring to the same object as the original. Microsoft also documents the source-handle-based rename operation and relative target `RootDirectory` semantics:

- [DuplicateHandle](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-duplicatehandle)
- [NtSetInformationFile](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/nf-ntifs-ntsetinformationfile)
- [FILE_RENAME_INFORMATION](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/ns-ntifs-_file_rename_information)
- [FILE_RENAME_INFO](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_rename_info)

The native DDI references describe operation semantics and mention the `Nt` name for user-mode callers. They do not, by themselves, establish a complete supported, version-stable user-mode application contract for dynamically calling `NtSetInformationFile` through `ntdll.dll`. This supportability gate remains OPEN / NOT QUALIFIED.

The separate Win32 `SetFileInformationByHandle(FileRenameInfo)` relative-`RootDirectory` probe still returns WinError 87 in the current prototype. Do not interpret this empirical failure as overriding the documented Win32 structure contract; investigate the call contract and ABI separately. The new passing tests use the native class-10 operation, not the Win32 API.

## Decision and next tests

**Decision: test-only PASS for the narrow retained-source / retained-target identity scenario; HPR-02 production remains FAIL / BLOCKED.**

Next qualification cases:

1. Destination already open by another process, with exact share modes recorded.
2. Read-only destination and destination directory behavior under replace/no-replace.
3. Destination reparse point and hard-link cases, proving which directory entry is replaced and that no external target is touched.
4. Cross-volume rejection and explicit same-volume boundary.
5. Source pathname replacement/deletion after duplication, verifying the duplicate remains bound to the original file object and recording expected operation failures.
6. Interruption / lost completion outcome and recovery classification; do not infer commit status from a missing response.

No changes are authorized to `foq6/process_lock.py` or `tests/test_windows_hpr02_race.py`. No pathname fallback, production updater integration, merge, or rollout is authorized.


## Follow-up: explicit IOSB sentinel sampling — run 50499158857

The intermediate run [50499012823](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50499012823) failed because the probe had initialized the IOSB to zero and then required its status to equal the returned NTSTATUS. On both matrix images the call returned `0xC0000035`, while the observed IOSB value remained zero. With a zero-initialized structure, that observation could not distinguish an untouched IOSB from an IOSB status value of success. The assertion therefore overstated what the instrumentation had proved.

The probe was corrected to initialize both IOSB fields to `0xBAADF00D` before every call and record whether the kernel changed each field. It now repeats the existing-destination collision eight times on each matrix image.

Results from [run 50499158857](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50499158857):

- `windows-2022`: publication probe SUCCESS.
- `windows-latest`: publication probe SUCCESS.
- On each image, all 8/8 existing-destination attempts returned `NTSTATUS=0xC0000035`; all 8 also wrote `IO_STATUS_BLOCK.Status=0xC0000035`. The IOSB information field was written as zero.
- On each image, the two-publisher race produced one success and one `0xC0000035` collision; returned NTSTATUS and written IOSB status agreed.
- The collision destination remained byte-for-byte unchanged and the losing source retained its identity and source directory entry.
- The duplicated-source / retained-target directory path-swap test again passed on both images.

**Corrected interpretation:** the previous zero-valued IOSB observation was ambiguous because the test had used zero as its initial value. Sentinel sampling now shows the IOSB was written on all 16 repeated collision attempts across the two matrix images. This resolves the instrumentation ambiguity for the tested synchronous NTFS case; it does not establish behavior for every filesystem, asynchronous/pending completion, cancellation, process interruption, or lost response.

Quality Checks run [50499158830](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50499158830) succeeded. The overall Windows Smoke Test still concluded FAILURE solely because the unchanged mandatory production parent-directory junction race step failed; the regression/recovery suite and NTFS disposable-runner qualification succeeded.

The user-mode native API supportability gate and all production qualification gates remain open. No production changes, pathname fallback, test relaxation, merge, or rollout.


## Second sentinel run: IOSB reporting differs across hosted executions — run 50499310850

The next run repeated the same sentinel-instrumented tests on both matrix images. The no-replace operation's returned NTSTATUS and filesystem effects were consistent, but whether the IOSB fields were written differed:

| Observation | windows-2022 | windows-latest |
|---|---:|---:|
| Existing-destination attempts | 8 | 8 |
| Returned NTSTATUS | `0xC0000035` on all 8 | `0xC0000035` on all 8 |
| IOSB status written | 0/8 | 8/8 |
| IOSB status untouched (sentinel remains) | 8/8 | 0/8 |
| Existing destination preserved | Yes | Yes |
| Source identity and source entry preserved | Yes | Yes |
| Two-publisher race | 1 success + 1 collision | 1 success + 1 collision |
| IOSB on concurrent losing publisher | Untouched | Written as collision |

The previous run 50499158857 had observed 8/8 IOSB writes on both matrix jobs. Thus the windows-2022 result differs between hosted executions; the current evidence does not support assuming that `IO_STATUS_BLOCK` is always populated for this synchronous failure path. It also does not establish why the difference occurs. Possible causes must not be guessed from these observations.

**Required interpretation:** for these synchronous collision calls, the returned `NtSetInformationFile` NTSTATUS consistently reported `STATUS_OBJECT_NAME_COLLISION`, and the destination/source state checks consistently confirmed no publication occurred. IOSB reporting is a separate observed dimension and must retain an explicit `WRITTEN` versus `UNCHANGED` classification. Do not overwrite an untouched IOSB with the returned NTSTATUS or describe it as a completion status written by the I/O path. The test accepts either observed disposition while preserving the evidence.

The two publication tests passed on both matrix jobs in run 50499310850. Quality Checks [50499310817](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50499310817) succeeded. The Windows workflow still concluded FAILURE only because the independent, unchanged production parent-directory junction race step failed; the 391-test regression/recovery suite and disposable NTFS recovery qualification succeeded.

This variability keeps native API behavior and user-mode supportability gates open. It does not change the test-only result for the narrow retained-source/retained-target scenario and does not qualify production.


## Source-path substitution added — run 50499646370

The first publication test was strengthened to mutate both namespaces after the source handle was duplicated and its original handle closed:

1. The actor renames `stage/staged.bin` to `stage/staged.original.parked`.
2. The actor creates a different decoy file at the original `stage/staged.bin` pathname.
3. The actor also renames the target directory and installs a junction at the old target pathname.
4. Publication then uses only the retained duplicate source handle and retained target-directory handle.

Both Windows matrix jobs passed the strengthened test in [run 50499646370](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50499646370).

Observed on both `windows-2022` and `windows-latest`:

- The parked source file ID matched the source identity recorded before duplication/close.
- The decoy at the original source pathname had a different file ID and its bytes remained unchanged.
- After publication, the parked original source entry was gone, the decoy entry remained, and the published file ID matched the original source handle.
- The target directory pathname resolved to the external junction, but the publication appeared only in the parked original target directory.
- No file appeared in the external target and its sentinel remained unchanged.

The no-replace/collision and two-publisher tests also passed on both matrix images. This is stronger empirical evidence for the two-handle identity chain under simultaneous source-name and target-parent substitution. It remains a disposable NTFS prototype using `NtSetInformationFile`; it is not a formal concurrency proof or a production API supportability determination.

The same run's overall Windows workflow still failed only at the unchanged production parent-directory junction race gate. The regression/recovery suite and NTFS disposable-runner qualification succeeded; Quality Checks succeeded.

### IOSB reporting observation across runs

In run 50499646370, all eight repeated collision attempts wrote `IO_STATUS_BLOCK.Status=0xC0000035` on both Windows matrix images. This follows run 50499310850, where the windows-2022 job left the IOSB sentinel untouched while windows-latest wrote it, and run 50499158857, where both jobs wrote it. The return NTSTATUS and no-replace filesystem effects remained consistent. Therefore IOSB write disposition remains an observed, execution-dependent diagnostic dimension; do not assume it is always written or infer an outcome from an uninitialized/zero IOSB.
