# Windows NTFS Durability Qualification Plan v0.1

## Status

The probe is implemented for disposable roots. CI execution on a GitHub-hosted Windows runner is a harness smoke test only. The user's actual Windows installation, filesystem, ACL model, storage controller, and power-loss behavior remain `UNKNOWN` until the probe is run on that target and reviewed.

## Safe invocation

Run only against a pre-existing disposable directory on a local fixed NTFS volume:

```powershell
python scripts/qualify_ntfs.py --test-root "$env:TEMP" --confirm-disposable-root --confirm-not-synced
```

The command refuses the default FOQ-6 data directory, reparse-point paths, non-NTFS or non-fixed volumes, network paths, and roots without explicit disposable/not-synced confirmations. It creates a unique child directory and deliberately retains evidence; it does not clean up automatically. Never point it at the live FOQ-6 data directory, repository, backup, or restore path.

CI uses `--ci-smoke` only on the ephemeral hosted runner. An `UNKNOWN` result is not converted to `PASS`; CI may remain green when the script has no `FAIL` because directory flush and power-loss behavior are intentionally unknown.

## Checks

- Python `os.fsync` on a disposable file, followed by closed-file hash verification.
- Same-volume `os.replace` of a flushed sibling pending file.
- Abrupt process termination after pending-file flush but before replace; old target and pending evidence must remain.
- Abrupt process termination immediately after replace; target must be a complete new generation.
- SQLite WAL with `synchronous=FULL`: commit, terminate without normal close, reopen, run `integrity_check`, and verify committed row.
- Native directory-handle `FlushFileBuffers` probe. Unsupported or denied directory flush is `UNKNOWN`, never silently accepted.
- Power-loss durability is always `UNKNOWN`: process termination does not model loss of power, volatile controller cache, or storage firmware behavior.

## Status semantics

`PASS` means only that the individual disposable probe behaved as expected. `FAIL` blocks qualification. `UNKNOWN` means the behavior cannot be established by this probe or the environment is outside scope. Overall status is `UNKNOWN` whenever any check is unknown; it must not be promoted to PASS because other checks pass.

## Remaining target-machine qualification

1. Run on every supported Windows 10/11 build and each supported local NTFS volume.
2. Record volume serial, filesystem, drive type, OS build, Python version, free space, and the full JSON report.
3. Run under the intended standard user/service SID and separately review ACLs on the data root and every parent.
4. Repeat with the actual deployment directory layout on a separate disposable volume or VM.
5. Review behavior with open readers, antivirus/indexer activity, compression, BitLocker, and any storage filter drivers used by the deployment.
6. Power-loss qualification requires a controlled VM/storage test with snapshots or a dedicated test volume. Do not simulate it by terminating a process and claiming equivalent evidence.
7. Preserve all probe artifacts until review is complete.

## Release gate

NTFS qualification is a sub-gate only. A green hosted-runner smoke test does not certify the user's machine. Runtime Host and unattended updater remain blocked while ACL status, hostile path-replacement assumptions, and power-loss durability remain UNKNOWN.
