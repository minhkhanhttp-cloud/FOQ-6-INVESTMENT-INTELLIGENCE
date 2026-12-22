# Integrated Updater / SQLite / Lease / Recovery Crash Matrix v0.1

## Status

**Qualification specification only. Not production approval.**

This matrix is a test-only continuation stacked on the disposable Windows NTFS qualification work (PR #46). It does not change runtime behavior, acquire a production lease, mutate a live database, perform application-file replacement, or authorize recovery.

HPR-02 remains **FAIL / BLOCKED** independently. This work does not change `foq6/process_lock.py`, HPR-02 probes, acceptance criteria, or any open PR's merge state.

## 1. Objective and system boundary

Exercise the interaction of four independently implemented boundaries:

1. **Held-handle lifecycle lease** — one process owns the OS-backed lease for the complete synthetic transaction; competing processes must not enter the protected section.
2. **SQLite** — transaction atomicity, WAL recovery, integrity checks, and backup preservation.
3. **Updater journal** — monotonic state transitions, checksum validation, same-directory pending-file publication, flush/read-back/replace, and post-publication verification.
4. **Recovery/evidence inventory** — read-only classification of journal, pending files, SQLite main/WAL/SHM, backup/staging artifacts, and process/lease outcome.

The test harness must use a unique disposable local directory per test invocation. It must refuse the repository root, FOQ-6 application/data roots, synchronized/network paths, reparse-point paths, and any caller-supplied path not explicitly confirmed disposable. No test may open or modify a user's existing database, backup, WAL/SHM, journal, or recovery artifact.

## 2. Global invariants

- The same lease instance remains held from preflight through journal inspection/publication, SQLite work, and final evidence capture. No release/reacquire gap is allowed inside one synthetic transaction.
- A second process cannot enter the protected section while the first process holds the lease.
- Abrupt process termination releases OS-owned handles eventually; the next process must acquire only after the OS confirms the prior ownership is gone. A timeout is BLOCKED, not permission to bypass the lease.
- SQLite is opened with explicitly recorded journal mode and synchronous setting. Every test records the effective values, not merely requested values.
- SQLite recovery must preserve committed transactions and reject/roll back uncommitted transactions according to SQLite's documented atomicity. `PRAGMA integrity_check` must return exactly `ok` after recovery.
- Journal state and sequence are monotonic. A state transition is never inferred from the SQLite state alone or from a pending file alone.
- A `.pending` file is evidence, never an automatically promotable journal candidate, even if schema- and checksum-valid.
- No recovery path deletes, renames, truncates, overwrites, or auto-selects a journal, pending file, database, WAL/SHM, backup, or staging file.
- Conflicting transaction IDs, generations, sequence numbers, checksums, or active-version observations stop recovery with an explicit conflict classification.
- Every crash test records before/after SHA-256, size, path, file identity where available, process exit code/signal, journal inventory, SQLite integrity result, and lease reacquisition result.
- Evidence is copied or emitted to the CI artifact channel before the test reports failure. Evidence capture failure is itself a test failure and must not trigger cleanup.
- Cleanup is not part of the test's success path. The disposable test root and artifacts are retained for review; CI artifact retention is configured explicitly.

## 3. Integrated scenario matrix

| ID | Fault injection point | Expected post-restart observation | Required assertions |
|---|---|---|---|
| INT-01 | Process A holds lease; process B attempts acquisition | B remains excluded until A exits | Exactly one owner; no overlapping critical sections |
| INT-02 | Kill A while lease is held, before SQLite begins | Lease becomes acquirable after OS handle release | B acquires through normal API; no stale-owner bypass |
| INT-03 | Kill after SQLite BEGIN and one or more uncommitted writes | Uncommitted rows absent after reopen | Integrity `ok`; committed baseline intact; main/WAL/SHM preserved until evidence captured |
| INT-04 | Kill immediately before COMMIT | Transaction is absent after recovery | Integrity `ok`; baseline row count/hash unchanged |
| INT-05 | Kill immediately after COMMIT, before journal transition | Committed transaction remains | Journal remains at prior durable state; classifier reports cross-store lag, not automatic replay |
| INT-06 | Kill during WAL checkpoint | SQLite recovers to a valid state | Integrity `ok`; no manual WAL/SHM deletion; record effective synchronous/journal mode |
| INT-07 | Kill while writing journal pending bytes | Current journal remains valid or journal remains absent for initial publication | Partial pending retained; inventory reports pending recovery required |
| INT-08 | Kill after pending flush, before read-back | Pending retained as evidence | No promotion; hashes and bytes captured |
| INT-09 | Kill after read-back validation, before atomic replace | Old published journal remains authoritative for observation only | Pending retained; no sequence advancement inferred |
| INT-10 | Kill immediately after atomic replace, before post-publish verification | New journal may be present; outcome classified by independent read-only validation | No speculative rollback; no cleanup |
| INT-11 | Force post-publish checksum/schema mismatch in disposable fixture | Journal invalid / blocked | Original bytes retained; no rewrite from pending |
| INT-12 | Create two valid pending files with different sequences/generations | Pending recovery required / conflict | Both files retained; selected candidate is null |
| INT-13 | Pending transaction ID differs from published journal | Conflict / review required | Neither candidate is promoted; both hashes retained |
| INT-14 | Published journal sequence moves backward or skips a transition | Journal validation failure | No write; prior journal bytes unchanged |
| INT-15 | SQLite commit succeeds but journal write fails | Cross-store mismatch is surfaced | No silent journal advancement or database rollback |
| INT-16 | Journal transition publishes but SQLite commit fails | Cross-store mismatch is surfaced | No automatic journal rollback or database repair |
| INT-17 | Kill while backup is being created | Source database and any partial backup retained | Source hash stable; partial backup classified review-only; no overwrite |
| INT-18 | Kill during restore to a new disposable destination | Source backup remains unchanged; destination classified incomplete/invalid | No restore over source or existing destination; integrity check before acceptance |
| INT-19 | Run recovery inventory twice, then a third time | Identical classifications and unchanged evidence | Byte hashes, sizes, names and file identities unchanged |
| INT-20 | Two processes race recovery inspection/publication | One lease owner; second process excluded | No overlapping writers; pending evidence blocks new publication |
| INT-21 | Terminate process during evidence manifest creation | Original evidence files remain | Partial manifest retained and marked incomplete; no evidence file removed |
| INT-22 | Restart after any prior crash scenario | Deterministic fail-closed classification | No auto-select, auto-promote, auto-rollback, auto-repair, or auto-delete |

### Crash injection requirements

Use real child processes for termination scenarios. The child must emit a durable phase marker immediately before each fault boundary; the controller must verify that marker before terminating the child. Use both graceful termination and forceful termination where the OS supports them. Python exceptions and mocked `os.replace` failures are useful unit tests but do not substitute for process-termination tests.

For journal publication, expose test-only synchronization points around:
- pending file creation;
- partial write;
- file flush;
- read-back;
- atomic replace;
- post-replace validation.

These hooks must be test-only and must not change the production API or weaken the existing lease precondition. If a boundary cannot be deterministically paused without changing production code, record it as NOT EXERCISED rather than claiming coverage.

For SQLite, use a child process and a synthetic database with known committed baseline rows plus uniquely identifiable uncommitted rows. Test the configured rollback-journal and WAL modes separately. Do not infer power-loss behavior from process termination.

## 4. Cross-store reconciliation oracle

The test harness records a tuple after restart:

`(lease, journal, pending[], sqlite_integrity, sqlite_commit_marker, active_version_observation, evidence_manifest)`

The oracle may return only:

- `CONSISTENT` — all independently observed durable facts agree;
- `RECOVERY_REQUIRED` — an interrupted operation left evidence requiring explicit review;
- `CONFLICT` — independently durable facts disagree;
- `BLOCKED` — required observation or trust boundary unavailable;
- `NOT_EXERCISED` — the test did not reach the intended fault boundary.

The oracle must never return a recovery action. In particular, it must not choose a pending journal, replay a database transaction, change an active-version pointer, or delete artifacts.

A journal `COMMITTED` state alone does not prove that the expected application version is active. An SQLite commit marker alone does not prove that the updater transaction completed. Until a separately qualified active-version observation exists, that field remains `UNKNOWN` and the overall result cannot be promoted to production PASS.

## 5. Evidence manifest and preservation protocol

Each run creates a unique evidence directory beneath the disposable root. The manifest is append-only where practical and contains:

- run ID, scenario ID, UTC timestamps, OS build, Python/SQLite versions;
- process IDs, parent IDs, exit codes, termination method, phase markers;
- lease acquisition/release observations and elapsed wait;
- journal state/sequence/transaction ID and checksum validation result;
- every journal and pending path, size, SHA-256, and file identity where available;
- SQLite database, WAL, SHM, backup, and restore-destination path, size, SHA-256, integrity result, effective journal mode and synchronous setting;
- before/after inventories and explicit missing/unreadable classifications;
- test result, failure reason, and artifact-upload result.

Capture hashes before the fault where possible and immediately after restart before any recovery operation. Hashing must be read-only. If a file is unreadable, record `UNREADABLE`; do not replace that observation with an empty file or a guessed hash.

The harness must upload evidence even when a scenario fails. A failed upload must fail the job and leave the runner-side evidence directory intact until the runner is discarded by CI. No `finally` block may remove evidence.

## 6. Execution lanes

| Lane | Environment | Required coverage | Meaning of PASS |
|---|---|---|---|
| L-UNIT | All supported Python CI platforms | Transition, checksum, classification, deterministic fault hooks | Logic regression only |
| L-PROC | Windows + Linux CI | Child-process lease contention, abrupt process exit, SQLite crash recovery | Process-level behavior on those OS runners |
| L-WIN | Windows Server 2022 and windows-latest | Windows handle lease, NTFS replace/flush, WAL recovery, artifact preservation | Hosted-runner qualification only |
| L-TARGET | Explicitly provisioned disposable target Windows/NTFS machine | Same scenarios plus target filesystem/ACL configuration | Target-specific evidence only |

A hosted-runner PASS does not certify a user's target machine. Process termination is not a power-loss test. Directory-entry durability and physical power-loss behavior remain UNKNOWN unless independently tested by an appropriate method.

## 7. Release gates and stop conditions

The integrated matrix is not complete until:
1. Every scenario has a recorded result, including explicit NOT EXERCISED entries.
2. Every required process-termination case runs on Windows and at least one non-Windows CI platform where supported.
3. SQLite integrity and committed/uncommitted row assertions pass after each crash.
4. Journal inventory never selects a pending candidate and never mutates evidence.
5. All before/after evidence hashes match the expected preservation contract.
6. The workflow uploads evidence for both PASS and FAIL scenarios.
7. The exact commit, workflow run, OS build, SQLite version, artifacts, and test results are recorded.

Stop and classify BLOCKED on any unexplained hash change, missing evidence, unreadable required artifact, lease overlap, journal/SQLite disagreement, ambiguous generation, or failed integrity check. Do not proceed to production design, updater implementation, application-file replacement, automatic recovery, merge, or rollout based only on this matrix.

## 8. Implementation sequence

1. Add a test-only integration harness and immutable synthetic fixtures.
2. Implement deterministic child-process phase markers and termination controller.
3. Add SQLite transaction/WAL crash scenarios.
4. Add journal pending/replace crash scenarios using test-only fault hooks.
5. Add cross-store reconciliation and repeated read-only recovery inventory checks.
6. Add evidence manifest hashing and unconditional CI artifact upload.
7. Run L-UNIT, L-PROC, then L-WIN on Windows Server 2022 and windows-latest.
8. Review failures and preserve all evidence before changing any implementation.

## 9. Executed journal qualification (2026-12-21)

The following test-only journal scenarios were executed through the real
write_journal_atomic and inspect_journal_recovery APIs, using real child-process
termination. Fault synchronization is monkeypatched only inside disposable
child processes; no production module or public API was changed.

| Test | Fault boundary | Observed result |
|---|---|---|
| JCR-01 | Immediately after pending-file creation, before first write | Child terminated; zero-length pending evidence retained; published journal stayed at prior generation; inventory reported pending recovery required |
| JCR-02 | After file flush and read-back validation, immediately before atomic replace | Child terminated; validated pending file retained; published journal stayed at prior generation; no candidate selected |
| JCR-03 | Immediately after atomic replace, before post-replace validation | Child terminated; new published generation remained; no pending file; read-only inventory reported READY |
| JCR-04 | Repeat read-only inventory three times after each crash | All three observations identical; journal and pending file names, sizes, and SHA-256 values unchanged |
| JCR-05 | Pure cross-store classification cases | CONSISTENT, RECOVERY_REQUIRED, CONFLICT, and BLOCKED cases passed fail-closed unit assertions |

The existing journal-store unit suite also contains injected fsync failure,
os.replace failure, and post-replace read/validation failure checks. Those are
exception-injection tests, not process-termination tests at those exact I/O
instructions.

### Current executed CI evidence

Workflow run [#50779508301](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50779508301)
ran the integrated lease/SQLite and journal crash harnesses on Ubuntu latest,
Windows latest, and Windows Server 2022. The journal harness ran 4/4 tests
successfully on each lane; the prior lease/SQLite harness ran 2/2 tests
successfully on each lane. Evidence artifacts were uploaded for all three lanes.

**Scope limitation:** the cross-store oracle is currently a pure test-only
classifier. A single end-to-end test correlating a real SQLite commit marker
with a real journal transition under one held lease has NOT YET BEEN EXERCISED.
Power-loss behavior, checkpoint interruption, multiple valid pending generations,
backup/restore interruption, target-machine qualification, and production
recovery remain NOT EXERCISED. The separate full Windows storage/recovery job
and quality checks must also finish before this PR's CI disposition is final.

**Disposition:** journal process-crash scenarios JCR-01 through JCR-04 and the
pure oracle unit cases JCR-05 are CI-PASS on the three hosted lanes. Overall
integrated qualification remains INCOMPLETE / BLOCKED; HPR-02 remains FAIL /
BLOCKED. This is not production approval.

## 10. Executed SQLite / journal cross-store crash qualification (2026-12-22)

Two new tests now exercise the real SQLite and journal APIs under one continuous
held lifecycle lease, with process termination at the cross-store boundary.
Each scenario uses a unique disposable directory and synthetic transaction ID.

| Test | Crash boundary | Durable observations | Oracle |
|---|---|---|---|
| XSR-01 | SQLite transaction marker committed; process terminated before journal transition | SQLite marker is present; journal remains LEASED; journal inventory valid; no pending candidate | RECOVERY_REQUIRED |
| XSR-02 | Journal transition to PREFLIGHT_OK published; SQLite marker inserted but not committed; process terminated | Journal is PREFLIGHT_OK; SQLite marker absent after native WAL recovery; journal inventory valid | CONFLICT |

Both tests assert that the same child-owned lease spans journal initialization,
SQLite work, and the fault boundary. After termination the parent reacquires
the lease normally, reads the journal through inspect_journal_recovery, checks
SQLite integrity, and repeats read-only journal inventory three times. No
recovery action is taken. Journal bytes remain unchanged by inventory.

### CI evidence for XSR-01 / XSR-02

Workflow run [#50946352332](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50946352332):
- Ubuntu latest: XSR-01 and XSR-02 both PASS.
- Windows Server 2022: XSR-01 and XSR-02 both PASS.
- Windows latest: XSR-01 and XSR-02 both PASS.
- Journal harness: 4/4 PASS on each of the same three lanes.
- Lease/SQLite harness: 2/2 PASS on each of the same three lanes.
- Evidence artifact upload succeeded on the completed Ubuntu and Windows Server 2022 lanes; Windows latest upload status is pending final job completion at the time this section was authored.

The tests establish the two intended cross-store disagreement classifications
under hosted CI process termination. They do not establish power-loss ordering,
hardware cache durability, or the correctness of any production recovery action.
The classifier remains test-only and read-only.


## Multiple pending-generation qualification

A test-only case now creates two independently schema/checksum-valid `.pending` files with distinct transaction identities beside a valid published journal. The real read-only inventory must enumerate both in deterministic filename order, return `PENDING_RECOVERY_REQUIRED`, and keep `selected_candidate` null. A subsequent write attempt must fail with `JOURNAL_PENDING_RECOVERY_REQUIRED`. SHA-256 and byte-size snapshots of the target and both pending files must remain unchanged across repeated inspection and the blocked write attempt.

This verifies inventory and fail-closed behavior for multiple valid pending generations; it does not establish which generation is correct, reconcile transaction identity with an active-version pointer, or authorize recovery. No generation is promoted.


## Corrupt SQLite evidence qualification

A test-only fixture writes non-database bytes to a synthetic SQLite path while retaining a valid journal under the lifecycle lease. SQLite integrity inspection must raise `DatabaseError`; the read-only cross-store oracle classifies the observation as `BLOCKED`. The test snapshots the corrupt file's size and SHA-256 and verifies both remain unchanged, with no WAL/SHM sidecars created. This is a preservation/classification check only; it does not attempt SQLite repair, restore, checkpoint, or recovery.


## Evidence-manifest integrity qualification (2026-12-22)

The integrated lease/SQLite crash harness now validates each generated evidence manifest immediately after writing it. The test-only verifier fails closed on unsupported/incomplete manifest metadata, missing integrity fields, absolute or parent-traversal paths, duplicate entries, missing files, symlink evidence files, and size/SHA-256 mismatches. A dedicated negative test proves that altered evidence bytes and a parent-traversal path are rejected. The manifest itself is not recursively included in its own evidence list; its integrity is provided by the CI artifact transport and artifact digest.

This is a test-harness integrity check, not a cryptographic signature or provenance attestation. It does not establish tamper resistance after an artifact is downloaded, and it does not qualify backup/restore interruption. CI verification of this addition is pending until the exact new head SHA completes all required lanes.


## Interrupted SQLite backup / restore publication probes (2026-12-22)

Two additional test-only child-process scenarios now terminate a process after SQLite's backup API has populated and validated its same-directory temporary file, but immediately before the atomic no-overwrite publish step:

- **BKR-01:** interrupted backup leaves the original database byte-identical, does not create the requested backup destination, and leaves the `.tmp` file visible to the read-only recovery-temp inventory as `backup_temp`.
- **BKR-02:** interrupted restore leaves the verified backup byte-identical, does not create the requested restore destination, and leaves the `.restore` file visible to the read-only recovery-temp inventory as `restore_temp`.

The child-process fault hook is a test-only monkeypatch of `_publish_new_file`; no production storage code is modified. The recovery inventory is asserted not to delete the abandoned temporary file. These probes cover the boundary after copy/validation and before publication; they do **not** terminate inside SQLite's backup-copy operation, during hard-link publication, or during temp-file cleanup. CI verification on all three OS lanes is pending for the commits introducing these tests.


## Evidence manifest verifier hardening (2026-12-22)

The manifest verifier was tightened after reviewing cross-platform path semantics. It now rejects Windows drive-qualified / rooted paths as well as POSIX absolute paths and parent traversal; rejects symlinks at every path component (not only the leaf); resolves each evidence path and enforces containment under the manifest root; validates non-negative integer sizes and lowercase 64-character SHA-256 values; and rejects a missing or symlinked manifest itself. This remains test-only code. The new verifier hardening and BKR-01/BKR-02 probes are all pending CI on the exact current head SHA.


## Crash after atomic no-overwrite publication, before temp unlink (2026-12-22)

Two additional child-process probes now exercise the narrow post-publication cleanup window using the real `SQLiteObservationStore._publish_new_file` implementation and a wrapper around the real `os.link` call:

- **BKR-03:** backup creates the destination hard link, then the child is terminated before the temporary name is unlinked. Both names must remain, `os.path.samefile` must confirm the same file identity, content hashes must match, the live source DB must remain unchanged, and read-only inventory must classify the surviving `.tmp` as `backup_temp` without deleting either name.
- **BKR-04:** restore applies the same interruption after destination hard-link creation and before temp unlink. Both names remain the same file identity, the source backup remains unchanged, and inventory reports `restore_temp` without cleanup.

Unlike BKR-01/BKR-02, these tests invoke the actual `_publish_new_file` method and intercept only after the real OS hard-link operation has completed. They do not kill inside the kernel hard-link syscall or qualify power-loss durability. CI verification is pending for the new commits.


## Journal file-fsync completion boundary (2026-12-22)

Added **JCR-06**, which wraps the real `os.fsync` in the disposable child process, calls the real fsync first, then pauses immediately after it returns and before the journal writer closes the file, reads back the pending bytes, or attempts `os.replace`. The parent terminates the child at that marker and reuses the read-only inventory oracle to verify that the previous published journal remains `LEASED`, the pending generation is preserved as evidence, no candidate is selected, repeated inventory is stable, and no evidence bytes change. This is a post-syscall boundary probe, not termination inside the kernel fsync call. The new case is pending CI verification.


## SQLite WAL truncate-checkpoint completion boundary (2026-12-22)

Added **CKP-01**: a child process holds the real lifecycle lease, commits a synthetic row in WAL mode with `synchronous=FULL`, executes the real `PRAGMA wal_checkpoint(TRUNCATE)`, records the returned checkpoint tuple, and pauses immediately after the checkpoint statement returns. The parent terminates the child at that point, snapshots any remaining DB/WAL/SHM files before reopening SQLite, reacquires the lifecycle lease, then verifies `integrity_check=ok`, both committed rows remain, and pre-open evidence snapshots are unchanged. This tests the post-checkpoint completion boundary; it does not interrupt SQLite inside its checkpoint implementation and does not claim power-loss durability. CI verification is pending.
