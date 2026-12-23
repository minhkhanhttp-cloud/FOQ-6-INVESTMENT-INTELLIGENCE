# HPR-02 v0.2 ODR-05 Scope Serialization and Digest Analysis 0.1

- Status: **DESIGN / REVIEW ONLY — NOT NORMATIVE**
- Related PR: #77 (documentation-only)
- Owner decision: **ODR-05 OPEN**
- Dependency: ODR-04 canonicalization profile is OPEN; no canonical byte format or digest preimage is frozen.
- HPR-02 disposition: **FAIL / BLOCKED**
- Baseline inspected: `test/hpr02-schema-implementation-v0.1-clean` and PR #77 traceability/matrix documents.
- Execution: no tests, filesystem operations, fixture mutation, cleanup, migration, or qualification actions were performed.

## 1. Purpose and boundary

ODR-05 defines how an authorization scope is represented, serialized, hashed, and bound to the plan, decision, operation, and observed action.

A scope digest is meaningful only if the validator can reconstruct the exact structured scope and recompute the digest under one approved canonicalization and domain-separation contract. A 64-character SHA-256 string alone is not proof that the scope was complete, correctly authorized, or unchanged.

ODR-05 depends on ODR-04. Since ODR-04 remains OPEN, this document intentionally does **not** specify final canonical bytes, a digest prefix, a frozen field order, or a production algorithm. All field names and rules below are candidates for owner review.

No v0.1 schema or behavior is changed. No v0.2 implementation is authorized.

## 2. Verified v0.1 baseline and limitations

The inspected v0.1 Test Case schema contains `plan_digest`, `plan_section`, `fixture_specification.fixture_ids`, and a preserve-only `cleanup_policy`. The Run Manifest contains a plan identity (version, path, content digest) and run-level `fixture_ids`. These fields establish useful plan/run/fixture references.

They do not constitute a complete operation scope. In particular, the reviewed v0.1 records do not provide one typed, immutable scope object that binds all of:

- operation type and exact operation identity;
- fixture and root identity;
- complete target/object set;
- allowed effects and explicit exclusions;
- path/object identity semantics;
- policy/version reference;
- authorization decision identity;
- scope serialization version and recomputable digest.

The v0.1 digest objects can declare SHA-256, lowercase hex, and a digest scope such as raw file bytes, canonical JSON bytes, or package bytes. That generic digest envelope does not define the semantic content of an authorization scope. The v0.1 plan digest must not be repurposed as a v0.2 cleanup-scope digest without an explicit contract.

## 3. Candidate scope model

A candidate scope record should describe the complete authority boundary for one narrowly identified operation or obligation. It should be immutable once authorized.

| Candidate field | Candidate meaning | Required design question |
|---|---|---|
| `scope_version` | Version of the scope data model. | How is an unknown or deprecated version handled? |
| `scope_id` | Stable identity for this scope instance. | Is it unique per run and obligation? |
| `run_id` | Run to which the scope belongs. | Must match every referenced record. |
| `test_id` | Test/case context, if applicable. | Can a scope span tests? Default should be no unless explicitly modeled. |
| `obligation_id` | Exact cleanup/preservation obligation. | Must resolve to a complete plan-bound obligation. |
| `operation_id` | Exact planned operation identity. | Must be unique and immutable within the run. |
| `operation_type` | Typed operation class. | Unknown operation type must fail closed. |
| `fixture_id` | Fixture identity. | Must match manifest and operation references. |
| `root_identity` | Stable identity of the authorized root, not merely a display path. | Which identity components are observable and trustworthy on each platform? |
| `targets` | Explicit complete set of target identities. | Are targets files, directories, objects, handles, or typed resources? |
| `allowed_effects` | Explicitly permitted effect classes and exact expected state transitions. | How are effects distinguished from broad permission? |
| `exclusions` | Explicitly excluded paths/objects/effect classes. | Are exclusions redundant with a strict allowlist, or necessary defense in depth? |
| `policy_ref` | Immutable policy ID/version/digest. | How is policy provenance authenticated and retained? |
| `authorization_context` | Decision identity, actor/authority reference and decision time/sequence. | How is authority verified without trusting a caller-supplied label? |
| `scope_digest` | Recomputed digest over the approved scope envelope. | Exact domain separation and canonicalization are blocked by ODR-04. |

The owner may choose a different record decomposition. A scope record should not duplicate mutable fields that can diverge from the authoritative plan or decision. Prefer stable references plus validator-enforced identity equality where possible.

## 4. Scope completeness and fail-closed target semantics

### 4.1 Explicit target enumeration

For destructive or preservation-affecting operations, the safest default candidate is an explicit, finite target set. Every target should have a stable identity and a declared relationship to the fixture/root.

A missing target list is not an empty target list. A null target list is not an empty target list. An empty target list is valid only where the operation semantics explicitly allow zero targets and the inventory is independently declared complete.

### 4.2 Wildcards and implicit expansion

Do not allow unbounded wildcard expansion, recursive traversal, globbing, environment-variable expansion, symlink-following, mount traversal, or implicit default targets unless each behavior is explicitly specified and bounded by the approved scope.

Candidate default rules:

- reject wildcard or pattern targets for destructive operations;
- reject path traversal and absolute-path escape from the declared root;
- reject implicit recursive expansion;
- reject targets whose resolved identity escapes or aliases outside the approved root;
- reject unrecognized path syntax or normalization ambiguity;
- if a platform cannot establish the required identity boundary, BLOCK rather than infer safety.

If an owner-approved operation genuinely requires a pattern, the scope must bind the pattern language/version, expansion root, expansion algorithm, complete pre-operation expansion result, and a rule preventing the set from changing between authorization and use. This is a separate, higher-risk option and is not assumed here.

### 4.3 Path strings are not object identities

A relative path alone may be insufficient: symlinks, hard links, case-folding, Unicode normalization, mount points, reparse points, rename races, and filesystem-specific semantics can make two strings refer to the same object or one string resolve to a different object over time.

Candidate target identity may need to bind:
- normalized relative locator under a declared root;
- platform-specific object identity where safely available;
- object type and expected ownership/classification;
- pre-operation metadata needed to detect replacement;
- explicit symlink/reparse-point policy;
- root identity and mount/volume identity.

Do not assume a single cross-platform identity tuple exists. If the implementation cannot prove that a target still denotes the authorized object at operation time, it must stop and report BLOCKED or FAIL according to whether uncertainty or a proven violation exists.

## 5. Allowed effects and exclusions

A scope should state what an operation is permitted to do, not merely what it is allowed to target.

Candidate allowed-effect dimensions include:
- operation verb/class (for example inspect, create, replace, rename, remove);
- exact object/target IDs;
- expected pre-state predicate;
- exact expected post-state or permitted state transition;
- metadata changes allowed (if any);
- maximum target count/byte range where relevant;
- whether child objects are included;
- whether cross-volume or cross-mount behavior is prohibited.

Candidate exclusions should explicitly prohibit:
- targets outside the root or explicit target set;
- unlisted descendants;
- symlink/reparse traversal unless separately approved;
- unrelated files, user data, application configuration, and system paths;
- any operation not enumerated by the authorized decision;
- cleanup of evidence, backups, logs, or historical artifacts unless separately and explicitly authorized.

An allowlist is not a blanket permission to mutate all attributes of an allowed object. Allowed effects must be narrow enough to compare observed outcome with the authorized intent. ODR-09 remains separately responsible for distinguishing expected mutation from preservation.

## 6. Binding chain: plan → scope → decision → operation → observation

The validator should establish one unbroken identity chain. Candidate relationship:

1. **Plan:** declares the complete obligation and operation inventory for the run.
2. **Scope:** binds one obligation and one operation to exact fixture/root/targets/effects/exclusions.
3. **Decision:** authorizes or refuses that exact scope digest and policy version.
4. **Operation:** records the exact operation ID, actor, target set and actual parameters used.
5. **Observation:** independently records the action/outcome and observer coverage.
6. **Proof/result:** compares actual effects with the authorized effects and expected post-state.

Each edge must resolve within the same run and applicable test/fixture. The decision must bind the exact scope digest, not a mutable reference that can be changed after authorization. The operation must bind the same scope digest and exact operation ID. The observation must bind the actual target set and outcome to the same operation.

No record may broaden the scope by adding targets, effects, permissions, wildcard expansions, or a new policy version after the decision. Any required scope change should produce a new scope and a new decision before the affected operation begins; the old scope/decision remains immutable. Whether that new decision is allowed by ODR-08 remains an owner decision.

## 7. Digest semantics and separation

A v0.2 design should distinguish at least these digest roles:

| Digest role | Candidate input | What it establishes | What it does not establish |
|---|---|---|---|
| Plan digest | Exact plan bytes or approved canonical plan representation. | Identity/integrity of the declared plan representation. | Completeness or authorization of a particular operation scope. |
| Scope digest | Exact versioned scope envelope under approved canonicalization/domain. | Identity/integrity of that scope representation. | That the scope is safe, complete, approved, or actually enforced. |
| Decision binding digest/reference | Decision identity plus exact scope digest and policy identity. | Which scope a decision purports to authorize/refuse. | Authenticity of actor/authority without a separate trust mechanism. |
| Operation/evidence digest | Exact operation record or evidence artifact bytes. | Integrity of the recorded operation/evidence representation. | That the recorded operation matches the actual external action absent reliable observation. |

Do not reuse one digest value across these semantic domains merely because the underlying JSON happens to be byte-identical. Candidate domain separation is appropriate to prevent cross-context substitution, but the exact envelope/prefix, encoding, and version must be selected only after ODR-04 is approved.

Digest inputs must include every field that changes authority: operation type, fixture/root identity, target set, allowed effects, exclusions, policy reference/version, and scope version. Omitting an authority-bearing field creates a scope-substitution risk.

Array ordering needs an explicit rule. If targets are semantically a set, normalize them using a specified deterministic ordering and reject duplicates before serialization. If order is semantically meaningful, preserve it and include it in the digest. Never let one producer treat targets as a set while another treats them as an ordered sequence.

Missing, null, empty, and omitted fields must have distinct, documented semantics. Do not silently insert defaults during digest reconstruction.

## 8. Mutation, TOCTOU and scope drift

A valid digest at authorization time does not prove the operation later used the same targets. The system must address time-of-check/time-of-use drift.

Candidate controls:
- freeze the scope and decision before operation start;
- revalidate target identity immediately before each operation;
- use handle-based or equivalent identity-preserving operations where supported;
- reject target replacement, root change, mount change, or unexpected link resolution;
- record actual parameters/targets independently of the requested scope;
- compare observed actual effects against both the scope and the expected post-state;
- stop on scope drift; do not automatically widen/re-authorize;
- preserve immutable evidence of the original scope and decision.

If a platform cannot enforce or observe the required identity continuity, the applicable operation is unsupported and must be BLOCKED. A matching scope digest does not cure an unobserved TOCTOU window.

## 9. Candidate validator classifications

| Condition | Candidate result | Reason |
|---|---|---|
| ODR-04 canonicalization/domain contract is unresolved. | BLOCKED | Cannot reconstruct authoritative digest preimage. |
| Scope record or required target inventory is absent/incomplete. | BLOCKED | Authority boundary is unknown. |
| Explicit complete-empty scope is valid for the operation and policy. | Continue only if operation semantics permit zero targets. | Empty must be explicit and proven complete. |
| Scope digest cannot be recomputed due to missing profile/dependency/platform support. | BLOCKED | Digest is unverified. |
| Recomputed digest differs from declared digest. | FAIL | Concrete integrity contradiction. |
| Decision references a different scope digest or policy version. | FAIL | Authorization mismatch. |
| Actual operation adds a target/effect or expands beyond scope. | FAIL if proven; BLOCKED if observation cannot determine it. | Out-of-scope action or unknown actual behavior. |
| Wildcard/recursive target expansion is implicit or unbounded. | BLOCKED before operation; FAIL if unauthorized expansion is observed. | Scope is not finite or controlled. |
| Target identity changes between authorization and operation. | FAIL if replacement/drift is proven; BLOCKED if identity cannot be established. | Authorization no longer binds the actual target. |
| Scope/decision/operation evidence is reused across runs or fixtures. | FAIL | Cross-context binding contradiction. |
| Scope changes after operation begins without an approved ODR-08 mechanism. | FAIL | Retroactive or unauthorized scope change. |
| Required scope/operation tests are not run. | NOT RUN; qualification remains BLOCKED. | No execution evidence. |

A schema-valid scope object is not automatically a valid authorization. The validator must enforce the cross-record chain and the observation layer must establish what actually happened.

## 10. Candidate test coverage

These are proposed test families, not verified HLV/MIG/CLAV case mappings and not executed.

| ID | Scenario | Candidate expected result |
|---|---|---|
| SCOPE-01 | Exact finite target set; recomputed scope digest matches; decision and operation bind the same digest. | Eligible to continue; not sufficient alone for PASS. |
| SCOPE-02 | Change one target while retaining old digest. | FAIL. |
| SCOPE-03 | Add an extra target and recompute digest, but decision still references old digest. | FAIL. |
| SCOPE-04 | Missing target inventory versus explicitly complete empty inventory. | Missing => BLOCKED; explicit empty => evaluate operation semantics. |
| SCOPE-05 | Wildcard or recursive expansion without a frozen bounded expansion record. | BLOCKED before action. |
| SCOPE-06 | Parent traversal, absolute path, symlink escape or reparse-point escape. | FAIL if proven; BLOCKED if boundary cannot be established. |
| SCOPE-07 | Root/volume identity differs between plan, decision and operation. | FAIL. |
| SCOPE-08 | Same scope bytes/digest presented under a different semantic domain. | Reject domain mismatch; FAIL for proven substitution. |
| SCOPE-09 | Omitted field versus explicit null/default changes interpretation. | Distinct input or deterministic rejection per approved contract; never silently equate. |
| SCOPE-10 | Duplicate target identity or duplicate normalized locator. | FAIL or reject scope before authorization. |
| SCOPE-11 | Target replaced/renamed between authorization and operation. | FAIL if drift proven; BLOCKED if unobservable. |
| SCOPE-12 | Actual operation has a target/effect not listed in scope. | FAIL if observed; BLOCKED if observer coverage is incomplete. |
| SCOPE-13 | Scope or decision from another run/test/fixture is referenced. | FAIL. |
| SCOPE-14 | Scope changes after action starts; no approved supersession policy. | FAIL. |
| SCOPE-15 | Cross-implementation canonical bytes/digest differ. | FAIL. |
| SCOPE-16 | Required test case is not executed. | NOT RUN; qualification remains BLOCKED. |

Before closure, each family must be mapped to exact current catalogue IDs and new cases must be added only under separate authorization. Existing HLV-05..07, HLV-24, HLV-27, CLAV-06, CLAV-23, MIG-03 and MIG-13 are candidate pointers only; exact case contents and expected results have not been revalidated here.

## 11. Dependency order and open decisions

ODR-05 remains OPEN and must not be finalized before ODR-04. The owner must decide:

- the exact scope record boundary and whether scope is per operation or per obligation;
- target identity model across supported platforms;
- finite explicit target enumeration versus any narrowly controlled pattern expansion;
- allowed-effect and exclusion vocabulary;
- root, symlink, hard-link, mount and TOCTOU policy;
- whether complete-empty target sets are permitted for any operation class;
- plan/scope/decision/operation/observation digest domains;
- deterministic treatment of target ordering, duplicates, missing/null/empty fields;
- scope-change behavior and its interaction with ODR-08;
- required observation completeness from ODR-03.

ODR-04 must first approve canonicalization, implementation/runtime, byte encoding, digest algorithm and domain-separation rules. ODR-05 can then specify the exact digest preimage and conformance vectors.

## 12. Disposition

- ODR-05: **OPEN**.
- Canonical byte format / digest preimage: **NOT FROZEN — BLOCKED BY ODR-04**.
- Candidate scope fields and binding chain: **DESIGN ONLY**.
- Target identity and wildcard policy: **NOT APPROVED**.
- Exact HLV/MIG/CLAV case mapping: **PENDING CATALOGUE REVALIDATION**.
- Test execution: **NOT RUN**.
- Schema / validator / runtime / workflow / migration / filesystem changes: **NOT AUTHORIZED**.
- HPR-02: **FAIL / BLOCKED**.
