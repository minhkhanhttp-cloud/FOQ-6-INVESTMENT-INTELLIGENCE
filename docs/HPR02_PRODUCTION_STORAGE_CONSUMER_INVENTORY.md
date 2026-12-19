# HPR-02 Production Storage Consumer Inventory — Design Review

**Reviewed branch:** `qualification/hpr02-publication-handle-probe`  
**Reviewed files:** `foq6/storage.py`, `foq6/updater_journal_store.py`, `foq6/updater_journal.py`, `foq6/recovery.py`, `foq6/cli.py`, `foq6/windows_paths.py`  
**Production code changed:** None  
**Purpose:** Identify real pathname-based consumers that a future handle-anchored lifecycle lease must preserve.

## 1. Executive finding

The split-share CI prototype is consistent with the current storage design in the limited operations it exercised, but it is not yet a complete production compatibility qualification.

The current application has multiple independent path-based storage consumers:

- SQLite database open, schema initialization, transactions, queries, integrity checks, backup, restore, and WAL behavior in tests.
- Same-directory temporary-file creation and hard-link publication for SQLite backup/restore.
- Updater journal pending-file creation, file flush, readback, atomic replace, post-publication verification, and read-only recovery inventory.
- CLI health checks and backup/restore orchestration while the lifecycle lease is held.
- Recovery artifact inspection; no automatic cleanup is performed.

A future Windows handle-anchored lease must keep the namespace stable for these consumers while allowing the tested child-file create/write/replace/link operations. It must not assume every file operation can be rewritten as a relative native call in the first iteration, nor assume that pinning only the lock leaf protects the rest of the data namespace.

## 2. Consumer inventory

### 2.1 SQLiteObservationStore — `foq6/storage.py`

Observed operations:

| Method / operation | Filesystem behavior | Qualification implication |
|---|---|---|
| `__init__` | Resolves database path, creates parent directories, checks existence/size, opens SQLite for integrity/schema validation, initializes schema | Directory creation and SQLite path opens must work while ancestor handles are retained |
| `connect` | `sqlite3.connect(self.path)` | Path-based database open remains in use |
| `_initialize` | SQLite DDL/index creation; new DB selects DELETE journal mode | First-run initialization and existing DB behavior both need coverage |
| `insert_observations` | SQLite transaction, commit/rollback, page-count/page-size checks | Concurrent and crash/recovery semantics must be tested under the held lease |
| `query` / integrity checks | Reopen database by path | Read/query opens must remain compatible |
| `_publish_new_file` | `os.link(temp_path, target)`, then `temp_path.unlink()` | Same-directory hard-link publication requires data-directory sharing compatible with link/unlink |
| `backup` | Creates temp file in destination directory, SQLite backup, integrity/schema validation, hard-link publication | Test both backup inside and outside the protected data namespace; destination may be a different directory |
| `restore` | Opens source, creates destination temp file, SQLite backup, validates, hard-link publishes | Must qualify destination parent namespace and preserve no-overwrite semantics |

Important distinction: the integrated prototype proved SQLite WAL write/reopen and backup integrity on disposable runner storage. The ordinary production store initializes a new database using DELETE journal mode. Both modes, checkpoint/close behavior, and actual application call paths must be qualified separately.

### 2.2 Updater journal persistence — `foq6/updater_journal_store.py`

Observed write path:

1. Requires a held `RuntimeProcessLock` lease for the configured data directory.
2. Validates the journal parent and target using path-based reparse-component checks.
3. Refuses to continue when pending recovery artifacts exist.
4. Creates a same-directory `.pending` file with `tempfile.mkstemp`.
5. Writes bytes, flushes and `os.fsync`s the file.
6. Reads the temporary file back by pathname and validates exact bytes/schema/checksum.
7. Publishes with `os.replace(temp_path, target)`.
8. Calls directory fsync helper; on Windows this currently returns without flushing a directory handle.
9. Reads back the published target by pathname and validates it.
10. On failure, intentionally retains pending evidence rather than deleting it.

Observed recovery path:

- Requires the lifecycle lease.
- Uses path-based reparse checks, `exists/is_file`, `read_bytes`, and glob enumeration of pending files.
- It is read-only and never promotes or deletes a pending candidate automatically.

Qualification implications:

- The split-share probe's successful journal atomic replace is relevant but only covers one representative publication operation.
- Pending-file discovery/readback, schema-file access, failure retention, and post-replace verification need to be exercised under the real chain.
- Windows directory-entry durability is explicitly not established by the current helper; this remains a separate power-loss durability gate.
- The current journal store uses a pathname-based lifecycle lease check; that check does not itself bind the journal path to the same authenticated data-directory handle.

### 2.3 CLI lifecycle orchestration — `foq6/cli.py`

Observed flows:

- Default Windows data directory is under `LOCALAPPDATA/FOQ-6/data`.
- `doctor` resolves the data/database paths, creates the data directory, checks disk usage and opens SQLite by pathname.
- `assert-runtime-stopped` acquires and releases the lifecycle lock.
- `prepare-upgrade` acquires the lifecycle lock, validates backup destination, runs health checks, verifies SQLite, creates and verifies a backup, then releases the lease.
- `restore` acquires the lifecycle lock, restores from a source path to a destination path, verifies integrity, then releases the lease.
- The CLI explicitly notes that the installer must independently hold the same lease during application-file replacement.

Qualification implications:

- `prepare-upgrade` and `restore` need separate lifecycle tests because their file operations and path roots differ.
- The backup destination may be outside the live data directory; the trusted-anchor chain for a destination outside the protected root must be separately defined.
- The lease release boundary is intentional and must not be silently extended or shortened during refactoring.

### 2.4 Path policy and recovery inventory

- `foq6/windows_paths.py` canonicalizes paths with `realpath/abspath` and checks backup destinations against repository, live data, and database paths.
- `foq6/recovery.py` enumerates backup/restore temporary artifacts for review; cleanup is not automatic.
- These helpers are path-based. Their existing semantics must be preserved or explicitly redesigned if path identity is later bound to retained directory handles.

## 3. What CI #50500246243 did and did not qualify

### Observed PASS on both Windows API runners

- Ancestor handles with `FILE_SHARE_READ` blocked tested rename/replacement attempts at each pinned component.
- Data directory opened with `FILE_SHARE_READ | FILE_SHARE_WRITE` supported tested child creation and storage operations.
- A persistent lock leaf without delete sharing blocked tested rename/delete while held.
- Byte-range lock and PID metadata used the same leaf handle.
- SQLite WAL write/reopen and backup integrity passed in the integrated fixture.
- Updater journal reached `READY` / `PREFLIGHT_OK`; journal atomic replace and backup hard-link publication passed in the split-share fixture.
- No external lock leaf or sentinel modification was observed.

### Not qualified

- Full production CLI workflows end-to-end.
- Production backup destinations outside the trusted data root, including external or removable volumes.
- Every SQLite mode and operation (DELETE, WAL, SHM, checkpoint, concurrent readers, process crash at each boundary, restore while all expected handles are retained).
- Full updater pending-file recovery, failure retention, rollback, and all state transitions under the production path.
- Installer file replacement/rollback while a lifecycle lease is held by the installer process.
- Handle cleanup for every intermediate failure and exception.
- Effective thread-token and DACL/ACL authorization.
- Authenticated anchor provisioning, migration, repair, and reinstall behavior.
- Native API supportability and physical power-loss durability.
- The production parent-junction race, which remains FAIL.

## 4. Proposed next test-only matrix

Before any production implementation proposal, add a test-only integration matrix that calls the real application storage components while holding the prototype chain and lease handles:

| Scenario | Required checks |
|---|---|
| Fresh database initialization | CREATE TABLE/index, journal mode, close/reopen, schema/integrity |
| Existing database | DELETE-mode and WAL-mode open, read, write, commit, rollback |
| WAL lifecycle | WAL/SHM creation, checkpoint, close/reopen, backup while readers/writers are controlled |
| Observation backup | temp creation, SQLite backup, integrity, hard-link publication, no-overwrite collision |
| Restore | source validation, destination temp, no-overwrite publication, post-restore integrity |
| Updater journal | first write, state transition, temp readback, atomic replace, checksum/schema readback |
| Pending recovery | valid/invalid pending files, no auto-promotion, evidence retained |
| Upgrade preparation | actual CLI preflight + backup while lease is held |
| Failure/termination | terminate after each open/write/flush/publish step; preserve evidence; no unsafe cleanup |
| External backup destination | different parent and volume; authenticate destination separately; reject ambiguous trust |
| Release/cleanup | close handles once, release byte lock, reopen second process, no lingering share violation |

Each case must record the handle identity chain, share masks, exact operation result, artifact presence, and whether cleanup was performed. Keep the current production code unchanged while this matrix is developed.

## 5. Decision and boundaries

The evidence supports carrying the split-share policy forward as a **candidate**:

- Ancestors: read-share only, retained and opened parent-relative.
- Data directory: read + write share to preserve child storage operations.
- Lock leaf: retain exact relative-open handle; no delete sharing while lease is active.

It does not support implementing this policy in production yet.

- `foq6/process_lock.py` remains unchanged.
- `tests/test_windows_hpr02_race.py` remains unchanged.
- No pathname fallback.
- No PR merge or rollout.
- Trusted-anchor, token/ACL, API supportability, full storage compatibility, cleanup, durability, and production integration remain separate gates.

**HPR-02 status: FAIL / BLOCKED.**