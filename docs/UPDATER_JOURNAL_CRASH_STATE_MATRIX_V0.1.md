# Updater Journal Crash-State Matrix — Draft 0.1

## Status and scope

This is a design/qualification artifact for the journal-only prototype. It does not define or authorize active-version pointer changes, installation, rollback execution, or automatic recovery. The prototype currently has no active-version pointer implementation. All outcomes below describe evidence inspection only.

## Invariants

1. Journal and pending files are evidence; inspection is read-only.
2. `selected_candidate` must remain null for every state in this matrix.
3. No file is deleted, renamed, overwritten, or promoted by inspection.
4. A valid checksum/schema proves only structural integrity under the current unkeyed checksum model; it does not authenticate the writer.
5. A process-termination test is not evidence of power-loss or physical media durability.
6. HPR-02 path/handle safety remains a separate production blocker.

## Journal publication crash matrix

| Termination boundary | Expected on-disk evidence after a process crash | Inspection outcome | Qualification status |
|---|---|---|---|
| Before temp file creation | Existing target unchanged; no new pending file expected | `READY` if target valid, otherwise corresponding missing/invalid state | Existing baseline behavior; process-crash test not separately injected at this boundary |
| During partial temp write | Existing target unchanged; partial pending file retained | `PENDING_RECOVERY_REQUIRED`; pending invalid; no selection | Process-crash test exists |
| After complete write, before file fsync | Existing target unchanged; complete pending file may exist | `PENDING_RECOVERY_REQUIRED`; pending may validate, no selection | Process-crash test exists; no durability claim |
| After file fsync, before atomic replace | Existing target unchanged; complete pending file retained | `PENDING_RECOVERY_REQUIRED`; no selection | Replace-failure test exists; process crash at this exact boundary should remain distinct if needed |
| Immediately after atomic replace | New target generation visible; pending temp name absent if replace consumed it | `READY` if target validates; no selection is needed or made by recovery | Process-crash test exists; does not prove power-loss durability |
| During/after post-replace verification | Target may already contain new generation; any retained temp evidence is inventoried | If pending evidence exists, `PENDING_RECOVERY_REQUIRED`; otherwise target validity decides | Existing injected failure tests; inspect exact test coverage before claiming all crash timings |

## State-machine ambiguity matrix

The journal state machine contains `SWITCH_PENDING`, `SWITCHED`, `HEALTHCHECK_OK`, `COMMITTED`, `ROLLED_BACK`, and terminal `BLOCKED` states. These labels alone do not prove that the corresponding filesystem action occurred. In particular, this prototype has not established an atomic transaction spanning the journal and an active-version pointer.

| Journal state observed | What can safely be concluded now | What cannot be concluded | Required action in a future design |
|---|---|---|---|
| `STAGE_VERIFIED` | Journal claims staging verification completed | Candidate active path is not independently proven by the journal alone | Independently verify staged object identity and volume |
| `SWITCH_PENDING` | A switch was intended or entered as a state transition | Whether pointer switch happened before crash | Stop; inspect pointer and filesystem identities under a separately designed protocol |
| `SWITCHED` | Journal claims switch completion | Whether active pointer still identifies the intended object | Compare independently validated active selection and object identity |
| `HEALTHCHECK_OK` | Journal claims health check passed | Whether active selection still points to the same object | Revalidate pointer/object identity and health evidence |
| `COMMITTED` | Journal is terminal according to its own state machine | Does not independently prove installation is active or durable | Require independently verifiable commit evidence before any recovery decision |
| `ROLLED_BACK` | Journal claims rollback completion | Does not independently prove previous version is active | Verify previous active identity independently |
| Conflicting valid records or pending files | Multiple structurally valid evidence items exist | Which item is authoritative | Preserve all evidence; require explicit authorized resolution |

## Required conflict tests

- Two valid pending files for the same transaction and sequence but different legal next states.
- Two valid pending files with different transaction IDs.
- A valid target at sequence 2 with stale and apparently newer pending records from different transaction IDs; neither sequence nor timestamp may authorize selection.
- Target valid plus multiple pending files, including stale and newer sequences.
- Target invalid plus multiple valid pending files.
- Pending filename matches the inventory pattern but is a symlink/reparse point to an external file; inspection must reject the link itself without reading or modifying the external target.
- Duplicate sequence numbers and timestamp ordering conflicts.
- All cases must preserve bytes, report `PENDING_RECOVERY_REQUIRED`, and return `selected_candidate = null`. Current inspection intentionally reports validity and filenames only; it does not expose sequence/transaction metadata as a selection hint.

## Exit criteria for pointer-aware recovery

Before any pointer operation or recovery action is implemented, define the pointer mechanism, trusted anchor, object identity, volume identity, ACL policy, reparse handling, atomicity boundary, crash-state pairs, anti-rollback strategy, operator authorization, and power-loss qualification. HPR-02 must be independently resolved before path-sensitive production changes.