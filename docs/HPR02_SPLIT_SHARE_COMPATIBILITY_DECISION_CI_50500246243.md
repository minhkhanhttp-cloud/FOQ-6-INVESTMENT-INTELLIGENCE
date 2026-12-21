# HPR-02 Split-Share Compatibility Decision — CI 50500246243

**Reviewed commit:** `90ab698ad88b827ddc35d07647442c973c1c3b12`  
**Evidence:** Windows Smoke Test #50500246243, API jobs on `windows-2022` and `windows-latest`  
**Scope:** Test-only Windows/NTFS share-mode characterization.  
**Decision:** A split-share policy is the only currently evidenced candidate for further design; it is not yet approved for production.

## 1. Executive finding

A single restrictive share mask cannot satisfy both namespace pinning and FOQ-6 storage publication compatibility in the tested scenarios.

The CI results distinguish three objects that must not be conflated:

1. **Ancestor directories** (volume root through the parent of the data directory): retain handles with `FILE_SHARE_READ` only. Tested rename/replacement attempts were blocked with Windows sharing violation (WinError 32).
2. **Data directory**: retain a handle with `FILE_SHARE_READ | FILE_SHARE_WRITE`. This preserved the tested application operations that create and publish data files.
3. **Persistent lock leaf**: open relative to the retained data-directory handle, keep the exact leaf handle for byte-range locking and PID metadata, and omit `FILE_SHARE_DELETE` so the lock entry cannot be renamed/deleted while leased.

This is a test-derived compatibility candidate, not a production implementation or a general Windows guarantee.

## 2. Dual-runner evidence

Both API-probe jobs passed on Windows 2022 and Windows latest:

- [Windows Smoke Test #50500246243](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50500246243)
- Windows 2022 API job: `155821774593`
- Windows latest API job: `155821774824`

### 2.1 Ancestor pinning

The component-by-component probe reported `PASS_ALL_PINNED_COMPONENTS_REJECT_RENAME`. Attempts to rename the pinned `data`, `tenant`, and `anchor` directories returned WinError 32. The integrated root-to-data chain reported the same outcome at each tested boundary, including the temporary fixture root.

The chain opened each component relative to the preceding retained handle. Ancestors used `FILE_SHARE_READ`; the data directory used `FILE_SHARE_READ | FILE_SHARE_WRITE`. The integrated fixture recorded stable volume/file identities, no reparse attributes on opened components, and no lock leaf in the external target.

### 2.2 Why FILE_SHARE_READ-only on the data directory is incompatible

The isolated atomic-publication characterization returned:

| Operation | Data directory share mask | Observed result |
|---|---|---|
| `os.replace(pending, target)` | `FILE_SHARE_READ` | BLOCKED, WinError 32 |
| `os.link(source, target)` | `FILE_SHARE_READ` | BLOCKED, WinError 32 |
| `os.replace(pending, target)` | `FILE_SHARE_READ | FILE_SHARE_WRITE` | PASS |
| `os.link(source, target)` | `FILE_SHARE_READ | FILE_SHARE_WRITE` | PASS |

The temporary-file unlink operation passed in both modes. Therefore the strict read-only mask cannot be applied indiscriminately to the final data directory while the tested journal/backup publication flows are expected to continue.

### 2.3 Split-share integrated storage and lock probe

The integrated root-to-data probe passed with the split policy on both runners:

- Volume root and each ancestor component: `FILE_SHARE_READ`.
- Data directory: `FILE_SHARE_READ | FILE_SHARE_WRITE`.
- Child lock opened relative to the retained data handle.
- Lock leaf retained without delete sharing; byte-range lock acquired and released on the same handle.
- PID metadata written using the same handle; file identity before/after metadata remained identical.
- Lock leaf had one link, was not a directory, was not a reparse point, and was not delete-pending.
- Attempts to rename pinned ancestors and the data directory were blocked.
- SQLite WAL write/reopen and backup integrity checks passed.
- Updater journal inspection reached `READY` and `PREFLIGHT_OK`.
- Journal atomic replace and backup hard-link publication passed.
- Attempt to delete the active lock leaf was blocked (WinError 32).

These results establish compatibility only for the specific disposable NTFS fixtures and operations exercised by this CI run.

## 3. Security interpretation and limits

The split policy gives a promising separation:

- Ancestor handles prevent the tested directory rename/substitution operations while the lease is held.
- The data directory remains writable for expected child creation and publication.
- The lock leaf itself remains bound to one opened file object and protected against the tested post-open rename/delete attempt.

It does **not** close these independent questions:

- The first trusted anchor is still derived from a runner path in the prototype. It is not an authenticated FOQ-6 installation identity.
- Effective thread token, impersonation behavior, DACL/ACL evaluation, and AccessCheck remain unqualified.
- Native API supportability and compatibility across declared Windows versions, filesystems, and supported deployment configurations remain open.
- All production consumers and lifecycle operations have not been inventoried or tested under this exact policy.
- Error-path handle cleanup, process termination at every acquisition boundary, and real power-loss durability remain separate gates.
- The production `RuntimeProcessLock.acquire()` path still uses pathname-based open and still fails the unchanged parent-junction race.

A successful prototype must not be treated as proof that the production namespace is authenticated or that the implementation is production-safe.

## 4. Candidate policy to carry into the design review

| Object | Candidate access/share policy | Required invariant |
|---|---|---|
| Trusted volume/install anchor | Not yet selected; must be authenticated before traversal | Identity and authorization derive from protected enrollment, not from a path, serial, GUID, or file ID alone |
| Every ancestor directory handle | Minimum rights needed for traversal/inspection; share read only in the current prototype | Retain each parent handle; reject reparse components; block tested rename/delete substitution |
| Final data-directory handle | Traversal + required child creation/inspection rights; share read + write | Retain as the sole relative root for lock leaf and permitted child operations |
| Lock leaf handle | Required lock/read/write/metadata rights; omit share delete | Validate opened handle; same handle for byte lock and metadata; no pathname fallback |
| Other storage files | Operation-specific; must not inherit lock-leaf restrictions by assumption | Preserve journal, SQLite, backup, updater and recovery semantics |

This table is a candidate for further validation, not an authorization to change production code.

## 5. Required next qualification work

1. Produce a complete production consumer inventory: SQLite database/WAL/SHM/checkpoint/backup, updater journal, atomic replacement, hard-link publication, diagnostics, cleanup, recovery, and any external integrations touching the data directory.
2. Run each consumer under the exact split policy while the complete ancestor chain and persistent lock leaf remain held, including failure and restart paths.
3. Add handle-lifecycle accounting for every partial-open failure: each acquired handle closes exactly once, no leak, no double-close, no pathname-based cleanup.
4. Exercise process termination at each boundary: after anchor open, each ancestor open, data open, lock leaf create/open, validation, byte-lock acquisition, metadata flush, and lease publication.
5. Qualify actual effective thread token and ACL authorization independently; do not use process-token fallback as evidence of thread-token equivalence.
6. Resolve native API supportability and documented compatibility independently of runner success.
7. Only after those gates have evidence, prepare a production design proposal. Any eventual production change must still pass the unchanged production parent-junction race and full regression/storage matrix.

## 6. Non-negotiable status

- `foq6/process_lock.py` remains unchanged.
- `tests/test_windows_hpr02_race.py` remains unchanged and mandatory.
- No pathname fallback.
- PR #57 remains Draft/Open; no merge or rollout.
- Trusted-anchor, token/ACL, API supportability, full storage compatibility, cleanup/durability, and production integration remain independent gates.

**HPR-02 status: FAIL / BLOCKED.**