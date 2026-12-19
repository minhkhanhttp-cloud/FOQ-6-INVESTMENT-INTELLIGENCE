# HPR-01 Deterministic Lock-Leaf Race Test v0.1

## Scope

This first P1 test forces one specific interleaving in a disposable Windows fixture:

1. The FOQ-6 lock guard completes its initial `lstat` validation.
2. A separate actor process moves the original lock leaf aside.
3. The actor installs a hard link at the lock pathname pointing to an external sentinel located outside the data child directory but inside the test-owned root.
4. The lock acquisition resumes and attempts its normal open/validation sequence.

The test is implemented in `tests/test_windows_hpr01_race.py` and is discovered by the existing Windows Smoke Test unittest command.

## Expected invariant

The lock acquisition must fail closed with `UnsafeRuntimeLockPath`. The external sentinel bytes and SHA-256 must remain unchanged. The test also verifies that the raced lock pathname identifies the sentinel hard link, proving that the actor's intended interleaving actually occurred.

## Isolation and evidence

- The test creates its own unique temporary root; it accepts no external path.
- The actor is a separate Python process and synchronizes through files inside that root.
- No ACL changes are made.
- No production data, lock, journal, backup, or recovery artifacts are accessed.
- A timeout bounds both the actor wait and parent wait.
- If any assertion or actor step fails, the test prints `HPR01_EVIDENCE_PRESERVED=<path>` and retains the fixture for CI inspection. Successful fixtures are removed.
- Non-Windows environments skip this Windows-specific hard-link test.

## Interpretation

A pass demonstrates that the current lock implementation rejects this forced pre-open hard-link replacement and does not modify the sentinel in this fixture. It does not prove all HPR-01 variants, junction/ancestor replacement resistance, journal safety, hostile same-identity code isolation, or complete P1 qualification.

## Current status

Implementation added; Windows CI execution is pending. Until a Windows run confirms the forced interleaving and sentinel assertions, HPR-01 remains **UNKNOWN**. Runtime code has not been changed.
