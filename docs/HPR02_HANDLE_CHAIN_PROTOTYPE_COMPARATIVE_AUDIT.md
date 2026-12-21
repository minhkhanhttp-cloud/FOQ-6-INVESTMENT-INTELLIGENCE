# HPR-02 Handle-Chain Prototype Comparative Audit

**Status:** TEST-ONLY DESIGN REVIEW  
**Reviewed head:** `936ef31bfd96d3fdf0adee2042c738c4369f437b`  
**Production files changed:** None  
**Decision:** HPR-02 remains **FAIL / BLOCKED**; PR #56 remains Draft/Open.

## 1. Purpose

This note compares the current production acquisition path with the two test-only handle-relative prototype layers. It records what the prototypes demonstrate, what they do not demonstrate, and the gaps that must be closed before a production implementation can be proposed.

## 2. Production path: confirmed redirection window

`foq6/process_lock.py` currently:

1. Resolves the configured data directory into a pathname in `RuntimeProcessLock.__init__`.
2. Calls `mkdir`, then checks the lock leaf with `_reject_unsafe_lock_path`.
3. Opens the lock leaf using pathname-based `open(self.path, "a+b")`.
4. Checks the pathname again and compares the opened file identity with the post-open pathname identity.

The deterministic test pauses after the first successful leaf check and swaps the parent directory for a junction before the pathname open. The open can therefore create the lock in the junction target. The post-open comparison can agree with that redirected target because it compares two observations made after the redirection. It does not prove that the opened parent is the originally intended directory.

### 2.1 Identity proof: why the post-open check is insufficient

The relevant identity chain in `tests/test_windows_hpr02_race.py::test_parent_junction_swap_before_path_open_fails_closed` is:

| Observation | Object actually observed in the deterministic race | Security meaning |
|---|---|---|
| Intended data identity before the actor runs (`I₀`) | Original `data` directory | The object the caller intended to protect |
| Original directory after rename (`Iparked`) | Parked original directory | Confirms the original object still exists; `Iparked = I₀` |
| Configured `data` pathname after junction installation (`Ipath`) | External target directory | The mutable pathname now resolves to a different object |
| Handle returned by `open(self.path, "a+b")` (`Ihandle`) | Lock leaf created under the external target | The actual object on which the runtime may acquire its lease |
| Second pathname leaf check (`Ipost`) | The same external lock leaf | A post-open pathname observation, not proof of continuity with `I₀` |

The production comparison establishes only `Ihandle = Ipost`. In the hostile schedule, both observations are made after the parent substitution, so that equality is compatible with `Ihandle ≠ I₀`. The first leaf check returns `None` when the leaf does not yet exist; it records no parent-directory identity that could bridge the two observations.

The unchanged race test deliberately places the actor between the first `_reject_unsafe_lock_path(self.path)` call and `open(self.path, "a+b")`. The actor parks the original directory, installs a junction at the configured `data` name, and confirms that the visible name resolves to the external target. The test then requires acquisition to fail closed and requires the external lock leaf not to exist. It is therefore testing the real production pathname open, not the handle-relative prototype.

**Required invariant for any future Windows backend:** the directory handle used as the relative root for lock-leaf creation must be proven to represent the authenticated intended data namespace, and the exact leaf handle returned from that relative open must remain the handle used for lock-byte acquisition and metadata I/O. A pathname observation after the open cannot substitute for that binding. A path revalidation may additionally detect stale configuration, but it must never authorize or redirect subsequent I/O.

This analysis does not authorize implementation changes. The current test-only handle chain demonstrates the mechanics of relative open after a directory has already been pinned; trusted-anchor enrollment and authentication are still separate gates. The production race remains mandatory and must pass unchanged before HPR-02 can advance.

The latest Windows Smoke Test #375 reproduced this behavior: `FAIL_REDIRECTED_ACQUISITION`, `external_lock_exists=true`, and `external_lock_exists_after_release=true`. The sentinel remaining unchanged is not a pass: unauthorized lock-leaf creation itself violates the invariant.

## 3. Prototype layers and what each proves

### 3.1 Volume-root parent-relative prototype

`tests/test_windows_hpr02_volume_root_relative_prototype.py` contains a test-only chain that starts at a runner volume root and opens each child using `NtCreateFile` with the immediately preceding retained handle as `OBJECT_ATTRIBUTES.RootDirectory`. It records volume serials, 128-bit file IDs, reparse attributes, and per-component results.

Its integrated test retains the final data-directory handle, replaces the visible data pathname with a junction, then creates `.foq6.runtime.lock` relative to that retained handle. The expected result is a lock in the parked original directory and no lock in the external target.

Important limitations visible in this implementation:

- The starting volume root is opened from a runner-derived drive-root pathname. This is a capability demonstration, not authenticated provisioning or proof that the root belongs to the intended FOQ-6 installation.
- The basic `_open_relative` helper requests `FILE_SHARE_ALL`. That permits concurrent rename/delete sharing and does not itself establish the stronger ancestor-pinning policy needed against ordinary directory substitution.
- The integrated test is intentionally a junction-redirection experiment. It does not by itself qualify all ordinary rename/replacement races, deployment ACLs, token authorization, or supported user-mode native API contracts.
- The test bypasses the production `RuntimeProcessLock.acquire()` implementation. A passing prototype must not be represented as a production HPR-02 pass.

### 3.2 Handle-anchored and split-share prototype

`tests/test_windows_hpr02_handle_anchored.py` adds broader experiments:

- It explicitly tests the limitation that `OBJ_DONT_REPARSE` does not reject ordinary directory substitution. Therefore no-reparse flags alone are insufficient.
- It tests ancestor handles opened without write/delete sharing to block tested rename/replacement attempts.
- It tests a split-share arrangement: restrictive sharing on ancestors, while preserving the sharing needed by the data leaf and storage operations.
- It exercises lock-leaf checks (reparse state, hard-link count, delete-pending/directory state), byte-range locking, and selected journal/SQLite operations using a test-only handle-anchored lease.

This is materially stronger evidence than the simpler `FILE_SHARE_ALL` chain, but remains a prototype. The exact share-mode policy must be reconciled with all real FOQ-6 consumers and supported Windows/filesystem combinations. A share-mode test that blocks one rename actor does not prove every mutation or lifecycle race is covered.

## 4. Required design separation

The next implementation design must keep these independent gates explicit:

| Gate | Required proof | Current status |
|---|---|---|
| TA-01 trusted anchor | Authenticated enrollment authority, protected record, product/install binding, migration/recovery and ACL policy | OPEN |
| HC-01 initial chain | Start from TA-01-approved anchor; open each child relative to its retained parent; inspect each opened handle | Prototype evidence only |
| HC-02 ancestor pinning | Explicit share policy blocks unauthorized rename/delete/substitution while retaining required application compatibility | Partial prototype evidence |
| HC-03 lock leaf | Relative create/open; validate opened handle; hard-link/reparse/type checks; retain same handle for byte lock; no pathname fallback | Prototype evidence only |
| API supportability | Authoritative compatibility decision for native calls, structures, flags, OS and filesystem matrix | OPEN |
| Production integration | Actual production acquisition uses qualified chain and passes unchanged hostile race | BLOCKED |

A volume GUID, volume serial, file ID, fixed-drive check, NTFS check, or successful CI run is an identifier/observation, not an authentication credential. Handle-relative traversal protects object binding after a trusted handle exists; it does not decide whether that initial handle is authorized.

## 5. Required next experiments before implementation

1. Add or retain a dedicated negative test for ordinary directory rename/replacement at every ancestor boundary, separate from junction/reparse substitution.
2. Compare `FILE_SHARE_ALL` against the restrictive ancestor share policy using the same deterministic actor and preserve raw actor outcomes.
3. Test each supported storage consumer while ancestor handles remain open under the restrictive policy: journal atomic replace, SQLite WAL/checkpoint/backup, updater publish/rollback, diagnostics, and cleanup.
4. Verify cleanup on every failed intermediate open: every acquired handle is closed exactly once; no path-based cleanup is used.
5. Keep leaf validation and byte-range lock on the same native handle; test pre-existing hard links, post-open replacement, contention, process termination, and error paths.
6. Resolve the native API supportability question independently. Do not infer a supported public user-mode contract solely from successful hosted-runner observations.
7. Keep trusted provisioning/authentication and effective ACL/AccessCheck qualification separate from HC-01/HC-03.

## 6. Non-negotiable boundaries

- Do not change `foq6/process_lock.py` in this qualification-only audit.
- Do not replace or weaken `test_parent_junction_swap_before_path_open_fails_closed`.
- Do not add a pathname fallback if a relative native open fails.
- Do not treat prototype PASS, API-probe PASS, or schema/regression PASS as production HPR-02 PASS.
- Do not merge PR #56 or authorize rollout.
- HPR-02 remains **FAIL / BLOCKED** until the production-path hostile race passes on the declared supported platform matrix and all independent trust/API/ACL gates are closed.

## 7. Follow-up evidence — dual-Windows integrated lock leaf and PID metadata (Smoke Test #379)

Reviewed head: `b43a96c24a2d622e9176ebe5d87eb412bceb7b1e`.

The integrated test-only chain has now been exercised on both `windows-latest` and `windows-2022` in [Windows Smoke Test #379](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50495254964). Both API-probe jobs passed. The full retained chain is opened from the volume root through each parent-relative component with `FILE_SHARE_READ`; the final lock leaf is created relative to the retained final data-directory handle.

The integrated lock test reports `PASS_INTEGRATED_CHAIN_LOCK_LEAF_ANCHORED` and now also proves:
- The intended `data` directory was parked while the retained handle remained usable; the visible `data` name resolves to the actor's junction target.
- The lock leaf exists in the parked original data directory; no lock leaf exists in the external target.
- Byte-range lock acquisition succeeds on the lock leaf handle.
- PID metadata is written after the lock byte using the same CRT/native handle; handle volume/File ID identity is identical before and after metadata I/O.
- The exact lock bytes match the expected initial lock byte plus PID record; `number_of_links=1`, `directory=false`, and `delete_pending=false`.
- The external sentinel hash is unchanged.

The initial follow-up run exposed a test-only unlock-position bug: metadata writing moved the CRT file position, so `LK_UNLCK` was attempted at the wrong offset. The test now seeks back to byte zero before releasing the exact range acquired. This is a test correctness fix, not a relaxed assertion. Both Windows API-probe runners subsequently passed the integrated test.

**Important qualification boundary:** this result materially strengthens HC-01/HC-03 prototype evidence and closes the prior test-only gap for PID metadata on the same lock handle. It does not prove authenticated provisioning, initial-root trust, effective deployment ACLs, full API supportability, or production integration. The separate production `RuntimeProcessLock` race in the same Windows run still fails with `FAIL_REDIRECTED_ACQUISITION`; the Windows workflow is therefore overall FAIL while Quality Checks and the regression/recovery step pass.

**Decision unchanged:** no production implementation change, no pathname fallback, no relaxation of race tests, no merge/rollout. HPR-02 remains **FAIL / BLOCKED**.

Quality Checks: [#50495254986](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50495254986).


## 8. Follow-up CI evidence — Windows Smoke Test #404

Reviewed head: 8ed2ce8b0270198602864de8dcb942684ec08b1f.

- [Quality Checks #571](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50496695368) completed successfully.
- [Windows Smoke Test #404](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50496695387) completed FAIL at the unchanged production-path parent-junction race. The evidence is FAIL_REDIRECTED_ACQUISITION, external_lock_exists=true, and external_lock_exists_after_release=true. The external sentinel bytes/hash remained unchanged; that does not make the unauthorized lock-leaf creation acceptable. The fixture was preserved.
- The separate Windows regression/recovery suite completed 389 tests: OK. Both API-probe runners and the test-only traversal/handle-chain prototype steps passed. These results do not qualify the production RuntimeProcessLock.acquire() path.
- Test-only token acquisition remains UNKNOWN: the thread-token open returned error 1008, process-token acquisition succeeded, and token/AccessCheck qualification remains open. The native AccessCheck spike remains UNKNOWN / NOT_QUALIFIED. Durability remains UNKNOWN for actual power-loss behavior; process termination is not a power-loss simulation.

### 8.1 Narrow next test-only gap: one combined volume-root share policy

Source review found that the existing evidence is strong but still split across test cases:

- The combined restrictive-ancestor + write-shared-data + relative lock-leaf + byte-lock + same-handle PID metadata + storage-consumer test opens the volume-root handle through _nt_open_directory(ntdll, Path(root.anchor)) using that helper's default FILE_SHARE_ALL.
- A separate volume-root test uses FILE_SHARE_READ and proves a first-component rename attempt is denied, but it does not run the complete lock/PID/storage workflow under that exact root-handle policy.
- Other tests separately cover child-directory replacement when the parent omits write sharing, and per-component ancestor pinning. Those separate PASS results must not be silently composed into a claim that the single combined configuration has already been exercised.

**Next permitted experiment:** extend or add a test-only integrated case that opens the volume-root handle with FILE_SHARE_READ only, opens every subsequent mutable ancestor relative to its retained parent with the selected restrictive share mode, and then executes the existing relative lock-leaf validation, byte-range lock, same-handle PID metadata/identity recheck, and supported journal/SQLite/updater operations without changing handles or broadening shares. While the volume-root handle is held, a deterministic actor must attempt to rename/replace the first path component; preserve its raw Win32 result and require denial. Retain the existing separate junction and ordinary-replacement actors. A failure must remain a failed qualification result; do not work around it with pathname access or broader sharing.

This is a test-only evidence gap, not authorization to edit foq6/process_lock.py. The production-path #404 failure remains independently dispositive.

**Decision:** HPR-02 remains FAIL / BLOCKED. PR #54 and PR #56 remain Draft/Open; no merge or rollout is authorized.

### 8.2 Follow-up CI — Windows Smoke Test #405 / Quality Checks #572

Reviewed head: edafb302b940aa1e55402bf508e9d25849e3740c.

- [Windows Smoke Test #405](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50497105431): **FAIL**. The unchanged production-path race again reports FAIL_REDIRECTED_ACQUISITION, with external_lock_exists=true and external_lock_exists_after_release=true. The sentinel hash is unchanged, but the external lock leaf was still created. The race fixture was preserved.
- The Windows Python 3.12 regression/recovery stage completed **390 tests: OK**. This is separate from, and does not override, the dedicated HPR-02 race failure.
- Both test-only API-probe jobs completed SUCCESS on windows-latest and windows-2022. Each reports 13 native API seam tests, 6 share-mode/SQLite compatibility tests, 2 traversal-boundary tests, and 6 volume-root relative traversal tests passing. These are prototype results and do not exercise the production acquire path.
- Quality Checks #572 completed SUCCESS: [run](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50497105477).
- Token acquisition still reports UNKNOWN: no thread token was available (error 1008), the process primary token was acquired, and token/AccessCheck qualification remains open. The native AccessCheck spike explicitly remains UNKNOWN / NOT_QUALIFIED.
- The native handle-relative capability probe reports overall PASS for its disposable CI scope, but one cross-directory FileRenameInfo operation remains UNKNOWN. Its own qualification note says this is a capability probe only, not hostile-race or production qualification.
- NTFS smoke checks report overall UNKNOWN. File flush, same-volume atomic replace, process-termination recovery, SQLite WAL recovery, and directory-entry flush passed; actual power-loss durability remains UNKNOWN. Local preflight, bootstrap/CLI, and pre-upgrade guard steps were SKIPPED.

**Assessment:** #405 reproduces the same production defect with no regression in the test-only prototypes. The previously recorded unified volume-root share-policy gap remains OPEN; #405 does not close it because the current test suite still runs the root-share and combined storage/metadata evidence in separate cases.

**Decision unchanged:** HPR-02 remains FAIL / BLOCKED. No production runtime change, pathname fallback, race-test relaxation, merge, or rollout is authorized.

### 8.3 Integrated restrictive-ancestor + write-shared data-leaf qualification — Windows Smoke Test #410

Reviewed head: d7ec91c2afe12c2217e459db137f4c40504e5048.

- [Windows Smoke Test #410](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50497842699): both HPR-02 API probe jobs completed SUCCESS on `windows-2022` and `windows-latest`, including the integrated volume-root test, injectable API seam, share-mode/SQLite compatibility, deterministic traversal-boundary races, and volume-root parent-relative traversal/identity prototype.
- The integrated test now uses `FILE_SHARE_READ` for the volume root and all path ancestors through `tenant`, and `FILE_SHARE_READ | FILE_SHARE_WRITE` only for the final `data` directory. Every component is still opened relative to its retained parent handle with `OBJ_DONT_REPARSE`; the parent of `data` remains pinned without write/delete sharing, so the deterministic rename attempt against `data` is denied with WinError 32.
- Under that exact policy, the test-only lock leaf is opened relative to the retained data handle; byte-range lock and same-handle PID metadata identity recheck pass; updater journal transitions `LEASED` -> `PREFLIGHT_OK` and recovery inspection `READY` pass; SQLite backup integrity is `ok`; SQLite WAL write/reopen passes; sentinel bytes/hash remain unchanged. Evidence was reproduced on both Windows runners.
- A deliberately stricter first variant kept `FILE_SHARE_READ` on the `data` leaf too. It failed at updater journal atomic publication with WinError 32 (`JOURNAL_ATOMIC_PUBLISH_FAILED`). This is a useful negative result: the final data directory needs write sharing for the current updater's atomic replace/backup publication. The corrected test does not broaden sharing on the volume root or mutable ancestors; it scopes write sharing to the data leaf only.
- [Quality Checks #577](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50497842693) completed SUCCESS. The Windows storage/recovery suite completed **389 tests: OK**.
- The separate production-path parent-junction race remains **FAIL** on #410: `FAIL_REDIRECTED_ACQUISITION`, `external_lock_exists=true`, and `external_lock_exists_after_release=true`. Sentinel bytes/hash remained unchanged; the unauthorized external lock-leaf creation is still dispositive.
- Token evidence remains UNKNOWN (`PROCESS_FALLBACK_NO_THREAD_TOKEN`, thread-token error 1008; process primary token acquired). Native AccessCheck remains `UNKNOWN / NOT_QUALIFIED`. The native handle-relative capability probe reports overall PASS only within disposable CI scope; cross-directory `FileRenameInfo` remains UNKNOWN. NTFS power-loss durability remains UNKNOWN; process-termination tests are not power-loss simulation. Local preflight/bootstrap/pre-upgrade checks were skipped.

**Decision:** the combined test-only share-policy gap is closed for the exercised NTFS CI fixture, but this does not qualify trusted provisioning, effective access, production acquisition, or durability. HPR-02 remains **FAIL / BLOCKED** because the production-path redirect is still reproducible. PR #54/#56 remain Draft/Open; no production runtime change, pathname fallback, race-test relaxation, merge, or rollout is authorized.

## 8.4 Follow-up CI evidence — Windows Smoke Test #412 / Quality Checks #579

Reviewed head: `bd265e70d35f53b8a0d970c66a8cb9db210c6c7a`.

- [Windows Smoke Test #412](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50498274125) completed **FAIL**. The unchanged production-path parent-junction race reports `FAIL_REDIRECTED_ACQUISITION`; the external lock exists both before and after `release()`. The actor evidence confirms `parked_identity = original_identity`, while `target_identity` differs. The sentinel bytes/hash are unchanged; the unauthorized external lock creation remains dispositive. The fixture was retained as artifact [hpr02-windows-fixture-50498274125](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50498274125/artifacts/17313672263).
- [Quality Checks #579](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50498274126) completed SUCCESS. The Windows regression/recovery stage completed **389 tests: OK**. Both HPR-02 API-probe jobs completed SUCCESS on `windows-latest` and `windows-2022`.
- The integrated volume-root / restrictive-ancestor / write-shared-data-leaf prototype continues to pass its lock, same-handle PID metadata, updater-journal, SQLite backup/WAL, and sentinel-preservation assertions. This is still a disposable fixture and does not execute the production acquisition path.
- **Token acquisition:** the real runner acquired and duplicated a process primary token, and queried token metadata, but `OpenThreadToken` returned error 1008. Evidence is explicitly `UNKNOWN` with `PROCESS_FALLBACK_NO_THREAD_TOKEN`; the token test step passing means its expected branch behavior was exercised, not that the security gate passed. Error-injection seams for thread-token failure and process-token failure also behaved as specified.
- **Native AccessCheck:** both file and directory probes return `NATIVE_ACCESSCHECK_SPIKE_NOT_QUALIFIED` / `UNKNOWN`. The report explicitly lists unqualified token group attributes, restricted SIDs, integrity level, privileges, AuthzAccessCheck comparison, and full race resistance. A successful API call on a disposable object is not effective-access qualification.
- **Native handle API:** relative `NtCreateFile`, FileIdInfo, FlushFileBuffers, and native `NtSetInformationFile` relative rename (same directory and cross-directory) passed on the disposable runner. The cross-directory native rename also passed with a target-directory handle opened with only traverse/read-attributes. The analogous Win32 `SetFileInformationByHandle(FileRenameInfo)` relative and cross-directory forms returned error 87 and remain UNKNOWN. Do not substitute the successful native probe for a documented supportability/compatibility decision.
- **NTFS process-recovery checks:** file flush, same-volume atomic replace, crash-before-replace, crash-after-replace, committed FULL-synchronous SQLite WAL recovery after process termination, and directory-entry FlushFileBuffers passed. Actual power-loss durability remains UNKNOWN because process termination is not power-loss simulation.
- Local environment preflight, real bootstrap/PowerShell CLI, and pre-upgrade guard were skipped after the mandatory race gate failed.

**Assessment:** #412 adds useful evidence for the native relative rename path and disposable NTFS process-recovery behavior, but it does not close trusted-anchor authentication, token/effective-access qualification, actual power-loss durability, or the production pathname race. The production race still fails before these independent unknowns can be considered closed.

**Decision unchanged:** HPR-02 remains **FAIL / BLOCKED**. PR #54 and #56 remain Draft/Open. No change to `foq6/process_lock.py`, no pathname fallback, no race-test relaxation, no merge, and no rollout are authorized.


## 8.5 Evidence reconciliation — exact-head Windows Smoke Test #471 / Quality Checks #638 (2026-12-21)

Reviewed exact PR #57 head: `ee2929784cca3bfc51083e7ebd8a60393eed49f4`.

### Correction to the earlier root-share gap statement

Section 8.1 correctly described the narrower `test_read_only_ancestors_write_shared_leaf_persistent_lock_preserves_atomic_publish` case, whose root open uses the helper default share mode. However, the repository also contains the separate, broader `HPR02IntegratedVolumeRootChainTests.test_volume_root_to_data_relative_chain_uses_read_only_ancestors_and_write_shared_data` at the same current head. Source inspection confirms that this integrated case:

- Opens the volume-root handle explicitly with `FILE_SHARE_READ` only.
- Traverses every component from the volume root using the immediately preceding retained parent handle and `OBJ_DONT_REPARSE`.
- Includes a deterministic rename actor for the first component immediately below the volume root (the fixture root name), then for `anchor`, `tenant`, and `data`; each attempt is required to return `RENAME_BLOCKED` / WinError 32 before the child is opened.
- Uses `FILE_SHARE_READ` on mutable ancestors and `FILE_SHARE_READ | FILE_SHARE_WRITE` only on the final data directory.
- Creates the lock leaf relative to the retained data handle, performs the byte-range lock and same-handle PID metadata write/flush/identity recheck, and exercises updater journal publication/recovery plus SQLite backup and WAL/reopen behavior.
- Checks that the external target receives no lock and its sentinel remains unchanged.

Therefore the specific combined **test-only volume-root read-share + first-child rename attempt + restrictive ancestor + write-shared data + lock/PID/storage workflow** is already represented in source and was exercised by the integrated API-probe test. The separate `HPR02VolumeRootSharePinTests` remains a focused root-child rename test, not the only evidence for that boundary. Do not schedule a duplicate experiment solely to close the earlier 8.1 wording. This correction does not authenticate the volume root or qualify production integration.

### Exact-head CI outcome

- Windows Smoke Test run #471: [run 50728974500](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50728974500), exact head above, **FAIL overall**.
- HPR-02 API probe on `windows-2022`: **SUCCESS**; native handle/reparse probes, traversal-boundary tests, volume-root parent-relative identity prototype, publication-handle probe, and handle-lifecycle probes completed successfully.
- HPR-02 API probe on `windows-latest`: **SUCCESS**; the same probe stages completed successfully.
- Windows Python 3.12 storage/recovery job: **FAIL overall** solely at the unchanged `Run HPR-02 parent-directory junction race qualification` step; the general regression and Windows file recovery stage subsequently completed successfully. The later token, impersonation, AccessCheck, native handle-relative open/identity/rename, and NTFS process-recovery stages also completed successfully. Local preflight, bootstrap/PowerShell CLI, and pre-upgrade guard were skipped by workflow conditions after the mandatory race failure.
- Quality Checks #638: [run 50728974499](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50728974499), **SUCCESS**.
- The AccessCheck fixture now reports PASS for READ grant / WRITE deny after the descriptor owner/group SID correction and the process-primary-token fallback was changed to pass its duplicated impersonation token. This closes that specific disposable-fixture diagnostic failure; it is not a complete deployment ACL/effective-access qualification.
- The production race artifact `hpr02-windows-fixture-50728974500` records `FAIL_REDIRECTED_ACQUISITION`: the original data directory was parked with its identity preserved, the junction resolved to the external target, and `RuntimeProcessLock.acquire()` created the external `.foq6.runtime.lock`. The external sentinel remained unchanged. The unauthorized lock creation is sufficient to keep the production gate FAIL.

**Decision:** the integrated root-share prototype gap described in earlier wording is closed for the exercised disposable Windows/NTFS fixture. HPR-02 remains **FAIL / BLOCKED** because the unchanged production acquisition still follows the replaced pathname. Trusted-anchor authentication/provisioning, authoritative native API supportability, complete deployment ACL policy, and actual power-loss durability remain separate open gates. PR #57 remains Draft/Open; no production edit, pathname fallback, race-test relaxation, merge, or rollout is authorized.
