# ODR-03 O3D-01 Applicability and Complete-Empty Analysis v0.1

**Status: READ-ONLY DECISION ANALYSIS / NON-NORMATIVE / OWNER DECISION REQUIRED**
**Parent:** PR #140 — ODR-03 Owner Decision Package v0.1
**Source baseline:** PR #64 lifecycle qualification plan, harness design, evidence schema and data-safety contract; PR #76 Owner Decision Register; PR #139 source reconciliation.

## 1. Purpose

This analysis isolates O3D-01: when an execution must declare protected-operation obligations and when it must carry decision/action/observation evidence.

It resolves a classification ambiguity, not the owner decision itself. In particular:

- Tier labels describe the environment and the class of claim that environment can support.
- Test-case capabilities and declared effects determine whether cleanup/action obligations apply.
- A complete-empty declaration is evidence that the approved plan contains no applicable obligations; an omitted inventory is not equivalent.
- A synthetic model of cleanup is still a lifecycle-semantic test even when it runs entirely in memory at T0.
- No tier label or empty array authorizes a real cleanup operation.

No option is selected by this analysis. The owner must still decide the policy recorded in the authoritative decision register.

## 2. Source-grounded baseline

### 2.1 PR #64 lifecycle plan

The plan defines:
- T0: static review/schema/unit tests; can establish manifest rules, state-machine logic and package metadata validation, but not Windows filesystem/ACL/installer behavior.
- T1: deterministic fault-injection harness with disposable files; can establish state transitions, retry/idempotency and injected crash handling, but not actual Windows kernel/API semantics.
- T2: disposable Windows VM with snapshot; can establish actual Windows installer/updater, ACL, filesystem, process termination and recovery behavior within the recorded VM.
- T3: dedicated physical Windows test host with controlled TPM; can establish exact host/TPM behavior actually tested.
- T4: production deployment; only claims directly observed and separately approved for that exact deployment.

The plan requires synthetic fixtures, baseline inventories, preservation of logs and artifacts, and BLOCKED when required observations are absent or mocks are used for a real-platform claim. It says destructive/fault-injection scenarios belong only in disposable isolated environments, not the owner's daily-use computer.

### 2.2 PR #64 harness design

The harness design identifies a coordinator, environment adapter, fixture manager, ownership verifier, subject adapter, fault injector, sentinel verifier, evidence writer, result classifier and cleanup gate. It also requires:
- fixture ownership proven through run/fixture/volume identity and a manifest;
- evidence validated/flushed before teardown is considered;
- ambiguous ownership or unsupported prerequisites fail closed;
- T0/T1 results are not represented as T2/T3 evidence;
- production deployment is outside the harness design and requires separate release authorization.

### 2.3 PR #64 data-safety contract

The governing safety rule is that ambiguous ownership/scope/safety means stop, preserve state and report. The default for ambiguous ownership is NOT FOQ-6-OWNED. Mutable application state, user data, backups and evidence are preserved by default. Optional data removal requires separate explicit consent and exact scope.

### 2.4 PR #76 ODR-03 and ODR-06

ODR-03 is the combined decision about action vocabulary and action discovery, including how observation completeness is established. ODR-06 is the existing OPEN decision about representing zero obligations/zero required tests. This analysis must not silently close either item.

## 3. The classification rule that must be decided

The central question should not be expressed as "Does every T0 run need cleanup Action Observations?"

That question conflates three independent facts:

1. **Environment tier:** what platform and failure model are actually exercised?
2. **Test semantics:** does the test declare, model, invoke, or observe a protected operation?
3. **Evidence applicability:** what obligations and observation channels does the frozen test plan say are required?

A defensible classification model therefore needs two gates:

- **Gate A — applicability:** determine from the immutable test-plan snapshot whether any protected operation class is in scope for this test case.
- **Gate B — completeness:** prove that the inventory of applicable operations/obligations is complete, including an explicit complete-empty state where none apply.

If Gate A says no operation applies, the run should not fabricate authorization/refusal/action records. It should instead provide the approved, verifiable no-obligation declaration. If Gate A says one or more operations apply, the run must enumerate them and bind required decision/action/observation evidence. If applicability or completeness cannot be established, the result cannot PASS.

This is a proposed model for owner review, not a currently enforced rule.

## 4. Applicability matrix

| Execution class | Example | Protected-operation applicability | Minimum evidence concept | What a PASS can mean |
|---|---|---|---|---|
| T0 schema-only | JSON Schema validation, canonicalization vectors, pure structural validation with no modeled cleanup operation | Normally none, if the immutable plan explicitly excludes protected operations | Frozen plan identity + explicit complete-empty declaration and rationale; no invented action records | Only the declared schema/structural behavior |
| T0 pure validator lifecycle model | In-memory test of authorization/refusal/action/finalization records; no real filesystem or process action | Yes, for the operations modeled by the test | Complete synthetic obligation inventory and typed synthetic decision/action/observation records; label all evidence synthetic/in-memory | Only the validator's handling of modeled records, not real operation interception or OS observation |
| T1 isolated-process fixture | Disposable files and deterministic fault injection | Yes whenever the subject/harness may perform a protected operation | Frozen inventory, exact fixture/target scope, decision and observation evidence, observer coverage and loss status | Only process/fixture behavior in the stated T1 threat boundary |
| T2 disposable Windows VM | Real Windows API/filesystem/installer/updater behavior in a disposable snapshot-backed VM | Yes for each cleanup-capable or otherwise protected operation | T1 evidence plus actual VM/build/filesystem/volume/object identity and platform observations | Only the exact tested VM configuration and supported claim |
| T3 dedicated physical host | Host/TPM-specific qualification | Yes where protected operations are in scope | T2-like lifecycle evidence plus exact host/firmware/TPM and provisioning evidence as applicable | Only the exact tested host configuration |
| T4 production deployment | Separately approved rollout and operational observation | Applicability is determined by the approved production operation and release plan | Separate production authorization, exact scope, operational monitoring and retained audit evidence | Only the exact approved deployment; never inferred from T0–T3 |

**Important:** "Normally none" for schema-only T0 is conditional on the plan proving that the test does not model or invoke a protected operation. A T0 test that validates cleanup-decision semantics is not schema-only for O3D-01 merely because it uses in-memory objects.

## 5. Candidate policy options

### Option A — Universal inventory declaration

Every run declares a versioned protected-operation inventory and completeness state. Decision/action records are required only for applicable obligations.

**Advantages**
- One uniform completeness rule.
- Missing inventory is consistently distinguishable from complete-empty.
- Easier cross-tier aggregation and audit.

**Costs and risks**
- Adds metadata to schema-only tests.
- Requires a stable inventory vocabulary even when no operation is in scope.
- May create an unnecessarily heavy record for very small T0 tests.

**Minimum safe semantics**
- Inventory must be bound to immutable plan/test identity.
- Complete-empty is explicit; absent inventory is BLOCKED.
- Inventory completeness cannot be inferred solely from observed action events.

### Option B — Lifecycle-only inventory declaration

Only tests that exercise or model cleanup/lifecycle operations carry an operation inventory. Pure schema-only tests rely on their immutable test plan to show that cleanup is out of scope.

**Advantages**
- Smaller evidence burden for schema-only T0.
- Avoids adding action-related records to unrelated tests.

**Costs and risks**
- Requires an independently verifiable classification of "schema-only" versus "lifecycle-capable".
- A test may be incorrectly labelled schema-only to avoid obligations.
- Cross-test aggregation must reject missing classification metadata.

**Minimum safe semantics**
- Every test case still declares its operation applicability class in the frozen plan.
- Omitted classification is BLOCKED.
- Any modeled or invoked protected operation moves the case into the applicable evidence path.

### Option C — Tiered and capability-based declaration

The plan declares both tier and operation capabilities. Schema-only T0 uses an explicit no-protected-operation declaration; synthetic lifecycle T0 and all higher lifecycle-capable tiers carry a complete typed inventory. Higher tiers add platform-specific evidence, not a different meaning of authorization.

**Advantages**
- Aligns evidence burden with what the test actually claims.
- Distinguishes in-memory semantic testing from actual operation observation.
- Allows the same action vocabulary to be tested synthetically at T0 and observed on a real disposable fixture at higher tiers.

**Costs and risks**
- More complex applicability matrix and plan schema.
- Requires precise definitions of schema-only, synthetic lifecycle and lifecycle-capable.
- Tier/capability combinations need adversarial tests to prevent misclassification.

**Minimum safe semantics**
- Tier and capability are separately declared.
- A test cannot self-classify as non-applicable based only on runtime events.
- Complete-empty must be explicit and plan-bound.
- A higher-tier claim requires the platform evidence for that tier; synthetic T0 records cannot substitute.

## 6. Complete-empty: required distinctions

The following states must remain distinct:

| State | Meaning | Candidate result |
|---|---|---|
| Inventory absent | No declaration supplied | BLOCKED |
| Inventory present but completeness unknown | Some entries may be missing | BLOCKED |
| Inventory explicitly incomplete/truncated | Discovery did not complete | BLOCKED; FAIL only if prohibited operation is positively established |
| Complete inventory with zero applicable obligations | Approved plan proves none apply | Eligible for evaluation of other requirements; not automatically PASS |
| Complete inventory with one or more obligations | Protected operations are in scope | Each applicable obligation must resolve to required decision/action/observation evidence |
| Runtime reveals an unplanned protected operation | Plan and observed operation disagree | FAIL if proven prohibited/unauthorized; otherwise BLOCKED pending classification, never silently append and PASS |

A complete-empty declaration must be more than an empty JSON array. At minimum, the proposed record needs:
- run ID and immutable test-plan/test-case identity;
- inventory schema/version;
- explicit state such as `complete`;
- zero-item count or an explicit empty obligations array;
- declared operation classes considered and the applicability rule used;
- authoring/source identity and plan digest;
- a statement that the declaration is frozen before execution, not inferred from the absence of runtime events.

Whether the declaration also needs a separate owner approval reference is part of the owner decision. The current sources do not establish that exact field-level requirement.

## 7. Relationship to PR #67 current implementation

PR #67 v0.1 cross-record validator verifies several identities, event ordering, artifact references, assertions, required-test aggregation, fault activation, sentinel pairing and preservation-related fields. Its current synthetic PASS path has been identified in the prior ODR-03 audit as not requiring cleanup authorization/refusal or Action Observation records.

This analysis does **not** conclude that every PR #67 PASS must be rejected. First, the owner must decide whether the tested case is:
- schema-only T0, for which a complete-empty declaration may be appropriate; or
- synthetic lifecycle T0, for which modeled obligations and action/decision evidence may be required.

The current source set does not yet establish a complete, independently checkable operation inventory or an approved O3D-01 applicability rule. Therefore, PR #67's existing PASS behavior cannot be interpreted as proof of real cleanup observation completeness. Any code/test change must wait for the owner decision and normative reconciliation.

The separate `test_requirement` extension in PR #67 is O3D-07 in PR #140. It must not be used as a substitute for operation-inventory completeness.

## 8. Required adversarial decision vectors

Before an O3D-01 policy is accepted for implementation, the test catalogue should include at least:

1. Schema-only T0 with a valid complete-empty declaration: eligible for non-lifecycle assertions.
2. Schema-only T0 with inventory omitted: BLOCKED.
3. Schema-only T0 whose frozen plan says no operation, but a modeled protected action appears: plan/evidence contradiction; FAIL or BLOCKED according to whether prohibited action is proven.
4. Synthetic lifecycle T0 with one declared obligation and matching synthetic decision/action records: eligible only for synthetic validator claims.
5. Synthetic lifecycle T0 with an empty inventory but a cleanup action record: contradiction; never PASS.
6. T1 with a protected operation and no decision: BLOCKED if action is not observed; FAIL if unauthorized action is positively observed.
7. T1 with refusal followed by attributed action: FAIL.
8. T1 with observer overflow, dropped records or incomplete interval: BLOCKED unless prohibited action is positively established.
9. T2/T3 with platform evidence missing but synthetic records present: BLOCKED for the platform claim.
10. T4 evidence presented without separate production authorization: NOT AUTHORIZED / BLOCKED; lower-tier evidence cannot fill the gap.
11. Complete-empty declaration altered after execution: integrity/plan-binding failure; cannot PASS.
12. A new operation class introduced in a newer plan/schema version: unknown class cannot silently default to no obligation.

These are proposed acceptance vectors, not tests that have been implemented or run.

## 9. Recommended decision framing (non-binding)

The most conservative and coherent candidate is **Option C, tiered and capability-based declaration**, with these safeguards:

1. Every test case declares tier and operation applicability separately in its frozen plan.
2. Schema-only T0 may use a plan-bound complete-empty declaration.
3. Synthetic lifecycle T0 must enumerate modeled obligations and synthetic decision/action evidence; its result is explicitly limited to validator semantics.
4. T1/T2/T3 must enumerate applicable protected operations and provide evidence appropriate to the actual execution boundary.
5. T4 requires a separate production authorization and cannot be inferred from the qualification harness.
6. Missing, ambiguous or incomplete applicability/inventory evidence is BLOCKED.
7. Proven prohibited/unauthorized operation is FAIL.
8. Complete-empty does not itself produce PASS; it only closes the applicable-operation inventory question.

This recommendation is not an owner decision and must not be entered as ACCEPTED without explicit approval.

## 10. Exact owner decision required

Please select one policy for O3D-01 / O3D-06 linkage:

- **A — Universal inventory declaration** for every run, with explicit complete-empty where no operation applies.
- **B — Lifecycle-only inventory**, provided every test is independently classified in the frozen plan and omission is BLOCKED.
- **C — Tiered + capability-based declaration**, with explicit complete-empty for schema-only T0 and complete inventories for synthetic lifecycle T0 and lifecycle-capable tiers.
- **DEFER** — keep O3D-01 OPEN and prohibit any implementation that relies on an unresolved applicability assumption.

No selection is pre-recorded. A choice here would still require updating the authoritative decision register and normative contract through a separate reviewed repository change; it would not itself authorize code/schema/test implementation.

## 11. Disposition

- O3D-01: OPEN — OWNER DECISION REQUIRED.
- ODR-03 and ODR-06: remain OPEN.
- PR #64, #67, #69, #76, #139 and #140 source files: unchanged.
- No schema, validator, test, runtime, workflow, filesystem, fixture, cleanup, T1/T2/T3/T4 or qualification operation performed.
- No tests run.
- HPR-02 remains FAIL / BLOCKED; Phase A NOT APPROVED; Phase B NOT AUTHORIZED.
- Runs #2–#5 remain preserved.

**Conclusion:** tier is not a substitute for applicability. The plan must establish whether protected operations are in scope; a complete-empty declaration can close that inventory question only when it is explicit, frozen and independently checkable.
