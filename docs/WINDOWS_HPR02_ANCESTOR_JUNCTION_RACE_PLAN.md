# HPR-02 Parent-Directory Junction Replacement Plan v0.1

## Purpose

Qualify whether lock acquisition remains anchored to the intended data-directory identity when an ancestor directory is replaced by a Windows junction after the initial lock-leaf validation.

This is a separate case from HPR-01, which replaces only the lock leaf with a hard link.

## Static code-review finding (not yet runtime evidence)

The current `RuntimeProcessLock` flow has the following properties:

1. `__init__` resolves `data_directory` and stores a path string.
2. `acquire()` performs `mkdir`, then calls `_reject_unsafe_lock_path(self.path)`.
3. The lock is opened with path-based `open(self.path, "a+b")`.
4. The lock path is checked again and compared with `fstat(handle)`.
5. The checks inspect the final lock leaf, but do not retain and verify the identity of every parent directory component.

A parent junction introduced after construction/initial validation may redirect the later path-based open into a different directory. Because the final lock leaf can be an ordinary newly created file there, the current leaf-only checks may not detect the changed parent identity.

This is a source-level risk hypothesis. It has not yet been reproduced on Windows CI and must not be described as a confirmed exploit.

## Proposed deterministic disposable fixture

1. Create a unique temporary root containing:
   - intended data directory;
   - parked original data directory path;
   - external target directory;
   - synchronization markers.
2. Construct `RuntimeProcessLock(intended_data_directory)` before the race.
3. Start a separate actor process and pause the parent immediately after the first `_reject_unsafe_lock_path` call has returned.
4. Actor renames the original data directory to the parked path and creates a directory junction at the original data-directory path pointing to the external target directory.
5. Resume lock acquisition.
6. Verify the actual outcome using file identity and directory identity, not path strings alone.
7. Assert fail-closed behavior: acquisition must raise a documented unsafe-path exception; no lock file or PID metadata may be created in the external target; the original directory and sentinel hashes must remain unchanged.

## Fixture and safety constraints

- Windows-only test; use a unique temporary directory created by the test itself.
- Use `cmd.exe /c mklink /J` or an equivalent documented junction-creation method; no admin-only operation should be assumed.
- Never accept a caller-supplied path.
- No ACL changes, privilege changes, or writes outside the fixture root.
- Bound actor and parent waits; terminate and reap the actor on every exit path.
- Preserve and print the fixture path on failure; remove it only after a successful complete test.
- Do not modify production lock or updater code as part of this qualification-plan PR.

## Acceptance criteria

- The actor proves the intended parent-directory swap occurred before the path-based open.
- The test distinguishes the original directory identity from the junction target identity.
- The lock operation fails closed after the parent identity changes.
- No external-target lock file, PID metadata, or sentinel modification is observed.
- Windows CI logs show the exact test executed (not skipped), with all assertions passing.

If current behavior permits acquisition through the junction, record HPR-02 as BLOCKED/FAIL with the evidence preserved. Do not weaken the expected invariant to make the test green.

## Status and boundaries

- Status: PLAN ONLY; HPR-02 runtime qualification remains UNKNOWN.
- No production runtime changes.
- HPR-01's passing hard-link-leaf test does not cover this parent-directory replacement.
- This test would not qualify ancestor races in updater journal storage, reparse-point types other than the tested junction, or all possible concurrent path replacement patterns.
- Handle-anchored parent traversal and identity verification remain candidate remediation directions, subject to separate API and threat-model review.
