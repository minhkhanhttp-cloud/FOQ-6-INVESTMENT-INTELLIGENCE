# HPR-02 Test-Only Record Store — Reuse Audit v0.1

## Status

Read-only comparison prepared against repository commit `5f29bb43233c78282fecfdc67fe00cbcd577f938`.

This document adds no implementation and makes no test-execution claim. HPR-02 remains **FAIL / BLOCKED**. No production lock, updater, schema, ACL or provisioning code is changed.

## 1. Existing test patterns inspected

### `tests/test_updater_journal_store.py`

The existing journal-store tests already demonstrate useful storage-mechanics patterns:

- isolated `tempfile.TemporaryDirectory()` fixtures;
- exact before/after byte comparisons when an operation must fail closed;
- simulated `os.replace` failure and retention of a pending temporary artifact;
- simulated `os.fsync` failure and retention of evidence;
- corrupted existing record blocks replacement;
- subprocess crash injection using `os._exit`;
- concurrent subprocesses synchronized through a fixture-local signal file;
- cleanup of child processes in `finally`.

These are valuable testing patterns, not a ready-made HPR-02 adapter.

**Critical coupling:** the journal helpers `write_locked` and `inspect_locked` acquire `RuntimeProcessLock`; the concurrent transition test also uses `RuntimeProcessLock`. The HPR-02 production lock path is currently blocked by the parent-junction race. Reusing those helpers as a prerequisite for provisioning-record tests would make the new tests depend on the very mechanism that is not yet qualified.

The journal store also has its own record format, checksum and state-transition semantics. Those do not establish issuer authenticity or anti-rollback for provisioning records.

### `tests/test_recovery_temp_audit.py`

This module provides useful patterns for:

- creating synthetic files only inside a temporary directory;
- comparing bytes before and after a read-only audit;
- simulating abrupt child-process termination;
- asserting that staged files remain available for review;
- explicitly avoiding automatic cleanup of recovery candidates;
- skipping symlink-specific tests when the platform cannot create symlinks.

It audits updater backup/restore staging files. It does not implement provisioning-record publication, trust or recovery authority.

## 2. Reuse decision

| Existing pattern | Decision for HPR-02 | Reason |
|---|---|---|
| `TemporaryDirectory` fixture | REUSE PATTERN | Keeps test data disposable and bounded |
| Before/after byte snapshots | REUSE PATTERN | Detects unintended mutation |
| Fault injection at write/replace/flush boundaries | ADAPT LATER | Requires an HPR-02-specific isolated adapter |
| Child-process crash simulation | ADAPT LATER | Must prove child path is inside the fixture before launch |
| Fixture-local signal-file concurrency | ADAPT LATER | Can test collision semantics without production lock |
| RuntimeProcessLock-based serialization | DO NOT REUSE YET | Depends on an unqualified production path |
| Updater journal checksum/state machine | DO NOT COPY | Different schema and security claims |
| Automatic deletion of leftover record candidates | DO NOT ADD | Preserve evidence; cleanup must remain fixture-scoped and explicit |

## 3. Proposed minimal test-only architecture

If implementation is separately approved, use a small test-support module under `tests/` only. It should have no imports from `foq6.process_lock`, updater modules, production storage, DPAPI, registry, or OS credential APIs.

The interface should be deliberately narrow:

- constructor accepts only a test-owned fixture root created by the test;
- record name is a fixed constant or a validated single path component, not an arbitrary caller path;
- all operations are relative to that root;
- no configurable production data-directory argument;
- no ACL, owner, reparse, volume or trust claims;
- no issuer, verifier, key, token or anti-rollback behavior;
- no automatic fallback to an old record;
- no cleanup outside the fixture root.

The adapter's only purpose is to exercise byte persistence behavior for synthetic records. A passing test must be reported as **TEST-ONLY STORAGE MECHANICS**, never as provisioning, ACL, authentication or HPR-02 qualification.

## 4. Minimal test cases eligible for a future isolated implementation

| ID | Test | Required assertion |
|---|---|---|
| TS-01 | Write then read a synthetic byte payload | Exact byte equality |
| TS-02 | Read truncated or malformed bytes | Explicit rejection; bytes unchanged |
| TS-03 | Inject failure before final replacement | Existing record bytes remain unchanged |
| TS-04 | Inject replacement failure | Failure surfaced; old record preserved; temporary evidence retained |
| TS-05 | Inject flush failure | Failure surfaced; no claim of durability |
| TS-06 | Replace record between two controlled observations | Identity/hash mismatch is detected |
| TS-07 | Two writers contend without a production lock | Conflict is explicit; no silent trust decision or partial final bytes |
| TS-08 | Child process exits during staging | Final record is absent or complete; staged evidence is retained |
| TS-09 | Cleanup is deliberately denied/fails | Failure is reported; no broad recursive cleanup |
| TS-10 | Fixture boundary check | Every created/read/replaced/deleted path is proven beneath the fixture root |

TS-03 through TS-08 need a documented publication contract before their exact expected outcomes are frozen. In particular, do not assume `os.replace` alone establishes power-loss durability or directory-entry persistence on every supported Windows filesystem.

## 5. Isolation requirements

- Use a fresh per-test temporary directory; do not use the repository checkout as a record store.
- Resolve and record the fixture root once, and reject any target whose normalized parent escapes it.
- Reject unexpected symlink/reparse traversal rather than following it.
- Keep child processes on explicit fixture-relative paths and terminate/wait for them in `finally`.
- Preserve fixture evidence on unexpected cleanup failure; never recursively delete an unverified path.
- Do not run ACL changes, elevation, user creation, service installation, DPAPI, registry access or real profile operations.
- Tests must not open `%LOCALAPPDATA%\\FOQ-6\\data`, the user's real profile, production runtime lock, updater journal or backup paths.

## 6. Gates before implementation

1. Review this isolation design and approve a test-only implementation scope.
2. Define publication semantics for complete write, replacement, concurrent writer conflict, crash and cleanup.
3. Confirm the test-support module is not imported by production code and cannot be configured with a production path.
4. Add focused tests and run them on supported Windows CI.
5. Inspect the exact commit's logs and artifacts; classify each result narrowly as storage-mechanics-only.

No production lock or provisioning consumer is a dependency of this test adapter.

## 7. Current conclusion

Existing updater tests provide strong examples of fault injection and temporary-fixture discipline, but their lock-dependent paths must not be reused as an HPR-02 trust boundary while the production parent-junction race remains unresolved.

The next safe implementation, if approved, is an independent test-only byte-store harness. It must not claim authenticated record storage, ACL correctness, anti-rollback, trusted-anchor provenance or production readiness.

**Decision:** no implementation in this commit; HPR-02 remains **FAIL / BLOCKED**.
