# HPR-02 Traversal Qualification Matrix v0.1

## Status

This is a test-evidence inventory for review. It is not production qualification.

- PR #54 remains Draft and unmerged.
- `foq6/process_lock.py` remains unchanged by this work.
- Production HPR-02 remains **FAIL / BLOCKED**.
- The Windows API-contract matrix is green on Windows Server 2022 and windows-latest for the tested disposable fixtures.
- The production race test still demonstrates redirected lock acquisition.

## 1. Evidence sources

| Evidence | Location | What it establishes | What it does not establish |
|---|---|---|---|
| Production regression | `tests/test_windows_hpr02_race.py` | Reproduces the current production path-based race | Safe production acquisition |
| Handle/API prototype | `tests/test_windows_hpr02_handle_anchored.py` | Handle-relative opens, identity queries, selected share-mode and lock-leaf probes | A trusted provisioning/anchor contract |
| Reparse boundary race | `tests/test_windows_hpr02_traversal_boundary_races.py` | An independently installed junction is rejected on relative open at the tested anchor, tenant and data boundaries | Reparse-race coverage for every prefix component |
| API probe workflow | `.github/workflows/windows-smoke.yml`, job `hpr02-api-contract` | Executes the two prototype test files on Windows Server 2022 and windows-latest | Target-machine or production qualification |
| Windows Smoke workflow | `.github/workflows/windows-smoke.yml`, job `windows-python-312` | Runs the production race and separate regression suite | A green overall HPR-02 gate while production race fails |

## 2. Current runner evidence

Latest confirmation: [Windows Smoke Test #276](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50463041494) — commit `a5489872da1a123fe5a380b295bc14a745560801`. The prior #275 run is retained as historical evidence.

| Runner / gate | Observed result | Interpretation |
|---|---|---|
| Windows Server 2022 API contract | PASS | 18 handle/API tests and 2 traversal-boundary race tests pass |
| Windows Latest API contract | PASS | 18 handle/API tests and 2 traversal-boundary race tests pass |
| Windows production race | FAIL | Run #276: `RuntimeProcessLock` acquires through the installed parent junction; `external_lock_exists = true` after acquire and release; sentinel unchanged |
| Regression suite | PASS | 299 tests pass in run #276; does not override the HPR-02 failure |
| Quality checks | PASS | Quality Checks run `50463041448` passed for commit `a5489872` |

### Production failure evidence

The production race actor:
- renamed the original disposable `data` directory and confirmed the parked identity matched the original;
- installed a junction at the original `data` path and confirmed it resolved to the external fixture target;
- observed `external_lock_exists = true` after `RuntimeProcessLock.acquire()`;
- observed the external lock still existed after release;
- observed the external sentinel hash unchanged.

This is **redirected lock creation**, not sentinel corruption. The unchanged sentinel does not make the operation safe.

## 3. Parent-to-child boundary matrix

The dedicated reparse-substitution test injects a junction after pinning the parent handle at anchor, tenant and data. A separate root-edge test now covers the runner temp-root -> disposable fixture-root child entry:

| Boundary | Parent handle pinned before actor? | Actor proves junction points to external fixture? | Relative child open | Result |
|---|---:|---:|---|---|
| runner temp root -> disposable fixture root | Yes | Yes | `OBJ_DONT_REPARSE` | PASS both runners; refined marker-isolation version |
| fixture root -> `anchor` | Yes | Yes | `OBJ_DONT_REPARSE` | PASS / fail closed |
| `anchor` -> `tenant` | Yes | Yes | `OBJ_DONT_REPARSE` | PASS / fail closed |
| `tenant` -> `data` | Yes | Yes | `OBJ_DONT_REPARSE` | PASS / fail closed |

For each injected boundary, evidence includes:
- original directory identity;
- parked directory identity, equal to original;
- external target identity;
- relative-open NTSTATUS;
- absence of external lock leaf;
- unchanged external sentinel hash.

The observed fail-closed NTSTATUS on both runners was `0xC000050B` (`STATUS_REPARSE_POINT_ENCOUNTERED`). Run #276 independently reconfirmed the root-edge case on both runners: original and parked identities matched, target identity differed, no external lock was created, and the sentinel SHA-256 was unchanged. The root-edge evidence also confirms `external_lock_exists = false` and identical before/after sentinel SHA-256 values. The workflow's traversal-evidence upload step warned that its dedicated artifact directory was empty; the structured evidence remains visible in the two API-probe job logs, so do not treat this as a preserved downloadable artifact.

## 4. Absolute-prefix pinning prototype — not a parent-relative chain

A source audit of `HPR02VolumeRootTraversalTests.test_pin_every_absolute_path_component_from_volume_root_before_relative_lock_open` found that the test does **not** traverse the path by opening each child relative to the retained parent handle. It separately opens each absolute prefix with `CreateFileW(..., FILE_FLAG_OPEN_REPARSE_POINT)`, retains those handles, and then obtains the final `data` handle with `_nt_open_directory(ntdll, data)` using the absolute path. Only the lock-leaf open is relative to that final data handle.

The test therefore establishes narrower facts:
- the listed absolute prefixes were individually opened and their reparse attributes/tags inspected;
- selected rename attempts against fixture directories were blocked while handles were retained;
- the lock leaf can be opened relative to the final data handle in this disposable fixture;
- `anchor`, `tenant`, and `data` identities are sampled with `os.stat()` before and after the actor, not read as stable IDs from every retained handle.

It does **not** establish a trusted volume-root-to-data handle-relative traversal, a per-handle 128-bit file-ID chain, or an identity correlation for every prefix. The test name and earlier summaries must not be interpreted as evidence of those stronger properties. A new test must open each next component relative to the immediately retained parent handle, query identity and reparse metadata from that returned handle, and record parent/child IDs before this gate can be marked complete.

The dedicated junction-installation race still covers only its explicitly tested boundaries; the separate temp-root -> disposable fixture-root race is a genuine relative-open race for that one boundary, not proof of a complete volume-root chain.

**Important limitation:** the dedicated junction-installation race does not yet inject a junction at every component edge. Selected rename-blocking attempts are not equivalent to successful reparse-substitution attempts. Trusted root provenance and complete relative traversal remain unqualified.

## 5. Remaining adversarial cases

| Case | Current evidence | Required next evidence |
|---|---|---|
| Junction substitution at anchor/tenant/data | PASS, both runners | Preserve exact test and runner evidence |
| Junction substitution at runner temp-root -> disposable fixture root | PASS on both runners in run #275; marker files are outside the renamed fixture | Run #275 records original/parked identity equality, distinct external target identity, `0xC000050B`, no external lock leaf, and unchanged sentinel hash |
| Junction substitution at each remaining component boundary | Not complete | Deterministic actor, parent identity, parked/target identity, relative-open status |
| Ordinary directory replacement at each boundary | Selected rename attempts PASS | Explicit boundary-by-boundary matrix; distinguish rename-blocking from reparse rejection |
| Per-handle identity | Integrated chain records volume serial + file ID | Correlate identity of parent, original child, parked child and target in the same race record |
| Volume-root provenance | Root handle and metadata cross-check in fixture | Provisioned trusted-volume identity and independent provenance policy |
| Volume allowlist | Policy proposal only | Runtime-enforced fixed/local/NTFS check and negative fixtures |
| Unsupported identity API | Not fully tested | Missing/failed FileIdInfo and volume query must hard-fail |
| Unsupported reparse flag/API | Capability probes only | Deterministic negative test proving no fallback |
| Wrong volume / changed volume identity | Not complete | Provisioning-record mismatch fixtures |
| Mount point / nested volume mount | Not complete | Explicit rejection fixtures at every protected-chain boundary |
| Stale or malformed provisioning record | Policy proposal only | Reject before lease acquisition and before filesystem mutation |
| Lock leaf hard-link/reparse/delete-pending | Prototype probes exist | Integrate checks with final handle-relative production leaf open |
| Cleanup on every error path | Partial prototype coverage | Handle-count/cleanup evidence for every negative branch |

## 6. API support and fallback requirements

The current CI probes establish observed behavior on the two GitHub-hosted Windows runner classes only. They do not, by themselves, establish a documented support contract for all supported customer Windows versions.

Before production design approval:
- document the exact Windows APIs, flags, structure layouts, access masks, share masks, and create dispositions;
- distinguish documented Win32 contracts from Native API behavior relied upon by the prototype;
- specify the minimum supported Windows build and architecture;
- make unavailable or ambiguous API behavior a hard failure;
- prohibit path-based fallback after any handle-relative operation fails;
- test the exact production implementation on both runners, not only isolated prototypes.

The `NtCreateFile` / `OBJ_DONT_REPARSE` behavior is promising experimental evidence, not an unconditional portability guarantee.

## 7. Release gates

Do not change `foq6/process_lock.py` until:
1. trusted-volume provisioning and anchor provenance are reviewed;
2. all attacker-controlled parent-to-child boundaries have an explicit test or documented exclusion;
3. per-handle identities are correlated with actor identities in the same race evidence;
4. unsupported API, wrong-volume, mount-point, reparse, and provisioning-record cases fail closed;
5. the handle-relative RuntimeProcessLock design specifies leaf creation, identity verification, locking, metadata writes, cleanup, and error mapping;
6. production HPR-02 and full regression pass on both Windows runner classes;
7. an independent review confirms there is no mutable-path fallback.

Until every gate is met, HPR-02 remains **FAIL / BLOCKED** and PR #54 remains Draft.
