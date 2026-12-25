# PWR-07 — EAC-C03 Closure Survival Test Coverage Resolution Proposal

**Status:** RESOLUTION PROPOSED / OPEN / DESIGN-ONLY / NOT APPROVED  
**Affected Evidence item:** M02-E05  
**Affected source families:** HPR-02 v4.6 Closure lifecycle; v4.8 Closure Survival Audit (CSA)  
**Qualification effect:** NONE  
**Execution status:** NOT EXECUTED / NOT VERIFIED

## 1. Issue and source-grounded finding

EAC-C03 concerns the M02-E05 requirement to demonstrate Closure survival behavior across four named lifecycle states: `ACTIVE`, `SUSPENDED`, `REVOKED`, and `UNDER_REVIEW`.

The following exact repository artifacts were inspected:

| Source | PR/head | Source-grounded observation |
|---|---|---|
| HPR-02 v4.6, `hpr02-v4.6-decision-reliance-closure-revalidation.md` | PR #121; head `603881bfc77bb2498872533c295054e39f9256f0` | §7 defines the proposed lifecycle `ACTIVE → UNDER_REVIEW → SUSPENDED → REVALIDATING`, with outcomes including REVOKED and REOPENED; CSI-01–12 include suspension history, reopening authority, revalidation, reconfirmation, revocation history, and no reactivation without validation. |
| HPR-02 v4.8, `hpr02-v4.8-recovery-assurance-fault-injection-independent-qualification.md` | PR #123; head `dfa1d4eb2db1f41fec079f599c1cef806314f2e9` | §7.1 CSA-01–10 specifies ten Closure survival scenarios. CSA-01 explicitly starts with Closure ACTIVE; CSA-09 permits REOPENED or UNDER_REVIEW for incomplete proof. The set does not provide a one-to-one explicit test for each of ACTIVE, SUSPENDED, REVOKED and UNDER_REVIEW. |
| HPR-02 v4.8 | Same as above | §7.2 defines pre/post recovery Closure state and separate decision, authority, evidence, reliance, independent-review and reconfirmation fields. §7.3 requires `ACTIVE_post implies CR = TRUE`. |
| HPR-02 v4.8 | Same as above | §9 defines pre-test approval, before/after state capture, expected-vs-actual comparison, and independent reconstruction. §10 explicitly says the test catalogue is a design inventory and claims no test execution. |

All cited PRs are open Draft reconstruction artifacts. Their presence does not establish normative authority, implementation, execution, or approval.

### Finding classification

C03 is a **test-coverage and evidence-completeness gap**, not a demonstrated semantic contradiction and not proof that the underlying system mishandles any state.

The v4.6 lifecycle/CSI controls establish relevant design concepts, but do not substitute for explicit test cases and actual results. The v4.8 CSA catalogue establishes several relevant scenarios, but not complete explicit coverage of all four M02-E05 state classes. No execution evidence was found in the inspected v4.8 design artifact.

## 2. Proposed resolution: explicit four-state coverage

Add four state-specific Closure Survival tests to the EAC validation/test crosswalk. The proposed tests below are supplemental test definitions; they do not amend or renumber the existing CSA-01–CSA-10 identifiers.

| Proposed test | Initial / recovered state | Required test condition | Minimum expected result | Evidence required for PASS |
|---|---|---|---|---|
| EAC-C03-T01 — ACTIVE | Closure is ACTIVE before interruption/recovery | Restore/replay from a snapshot containing an ACTIVE Closure while later events, evidence changes, authority changes and reliance changes may exist | Recovery must not automatically reinstate ACTIVE. The Closure may be presented as ACTIVE only after the complete Closure Reconfirmation predicate is proven and authorized; otherwise it remains unconfirmed / UNDER_REVIEW or another applicable restricted state | Baseline and post-recovery state snapshots; event watermark and later-event reconciliation; decision/evidence/authority/reliance revalidation; independent review; authorized reconfirmation record |
| EAC-C03-T02 — SUSPENDED | Closure is SUSPENDED before interruption/recovery | Recover a suspended Closure and evaluate whether the suspension reason, scope, effective time and outstanding remediation remain in force | Suspension history and scope are preserved. Recovery must not silently clear suspension or restore reliance eligibility. Any lifting requires a new, authorized transition supported by the required revalidation | Suspension event and scope; before/after state; remediation/revalidation evidence; authority at transition time; transition journal; independent check |
| EAC-C03-T03 — REVOKED | Closure is REVOKED before interruption/recovery | Recover historical snapshots/events that predate revocation and attempt to replay or restore the revoked Closure | REVOKED history remains immutable and effective according to its governing event/time. Older snapshots or replay must not resurrect the Closure as ACTIVE or erase revocation. Any replacement is a distinct linked Closure/decision under authorized rules, not restoration of the revoked object | Revocation event, authority and effective time; snapshot/event ordering proof; immutable history; attempted replay result; predecessor/successor linkage if a replacement exists |
| EAC-C03-T04 — UNDER_REVIEW | Closure is UNDER_REVIEW before interruption/recovery | Recover while review/revalidation is pending, including incomplete evidence, unresolved impact or missing independent review | UNDER_REVIEW remains unresolved. Recovery success alone cannot imply reconfirmation or qualification; missing prerequisites remain BLOCKED/UNKNOWN as applicable, and no ACTIVE claim is emitted without the complete reconfirmation predicate | Review/revalidation case; outstanding issue list; evidence and dependency snapshot; reviewer/authority records; before/after state; verdict and reconfirmation decision record |

The test author must bind each case to the exact Closure object, version, scope, relevant event interval, applicable state-machine version, authority and dataset. If a state is legitimately inapplicable to a bounded system/scope, that conclusion requires an explicit approved applicability rationale; it must not be silently marked PASS or omitted.

## 3. Cross-state assertions

Each test must evaluate the applicable assertions below, with a traceable expected/actual result:

1. **History preservation:** prior Closure states and transitions remain reconstructable; no state rewrite or deletion.
2. **No implicit reactivation:** recovery/replay does not itself grant ACTIVE or reliance eligibility.
3. **Authority-at-transition-time:** any state change is bound to valid authority, scope and time.
4. **Evidence and decision revalidation:** revocation, expiry, correction, contradiction or changed normative basis is assessed for impact.
5. **Reliance completeness:** missing or incomplete dependency edges cannot be treated as proof of no impact.
6. **Independent verification:** critical test results are independently reconstructable from controlled source records.
7. **Verdict separation:** test execution PASS/FAIL/BLOCKED/UNKNOWN is distinct from Closure lifecycle state and from EAC Evidence acceptance.
8. **No masked failure:** a positively established mandatory violation remains FAIL even if another check is BLOCKED or UNKNOWN.

These assertions are proposed test oracles derived from the inspected design sources. They are not newly declared HPR-02 invariants.

## 4. Execution and acceptance evidence

A test definition is not an executed test. To claim M02-E05 coverage, each applicable test must have an execution record containing at minimum:

- unique test and run identifiers;
- approved test plan, environment, dataset and scope;
- exact Closure identity/version and initial state;
- applicable source/state-machine versions;
- baseline manifest and event watermark;
- operator and independent verifier identities and authority;
- preconditions, expected result and forbidden outcomes;
- time-stamped actions and immutable original logs;
- before/after snapshots and event sequence;
- expected-vs-actual comparison;
- verdict: PASS, FAIL, BLOCKED or UNKNOWN, with rationale;
- deviations, failures, blocked tests and remediation references;
- independent reconstruction result;
- approval/disposition reference, if required.

The v4.8 §9 execution protocol is a useful design basis. The actual records and results must be supplied independently; this proposal does not assert that any test has run.

### Coverage aggregation proposal

- Four state-specific tests are individually tracked; no aggregate PASS by test count or percentage alone.
- A required test that has not been executed is NOT EXECUTED, not PASS.
- An unsafe/missing prerequisite is BLOCKED; insufficient result evidence is UNKNOWN; a demonstrated violation is FAIL.
- M02-E05 cannot be marked complete unless every applicable state-specific test has a supported PASS and all exceptions have an authorized, scope-bounded disposition.
- A FAIL cannot be masked by another test's BLOCKED/UNKNOWN result.
- Test coverage completion does not accept an Evidence ID, close an NCR, qualify a Closure, or authorize implementation.

## 5. Proposed disposition

| Item | Proposed disposition |
|---|---|
| EAC-C03 | RESOLUTION PROPOSED / OPEN — add explicit four-state test definitions and execution evidence requirements |
| M02-E05 | Remains PENDING until test applicability, execution and independent verification are evidenced |
| v4.8 CSA-01–CSA-10 | Preserve unchanged; no renumbering or reinterpretation is asserted |
| v4.6 CSI-01–CSI-12 | Preserve unchanged; no invariant is added, removed or superseded |

Required owner/authority decisions remain: approval of the four-state test coverage requirement, acceptance of the test-oracle details, independence level for verification, and authorized treatment of any inapplicable state/scope.

## 6. Safety and qualification boundary

- This is a separate design-only proposal; the recovered EAC v0.1 transcription is unchanged.
- No HPR-02 invariant, lifecycle transition, state definition or normative baseline is changed.
- No test is executed or marked PASS by this proposal.
- No Evidence ID is accepted; NCR-M01–M08 remain OPEN.
- No supersession, baseline freeze, EAC approval or implementation authorization is granted.
- HPR-02 remains FAIL / BLOCKED.
