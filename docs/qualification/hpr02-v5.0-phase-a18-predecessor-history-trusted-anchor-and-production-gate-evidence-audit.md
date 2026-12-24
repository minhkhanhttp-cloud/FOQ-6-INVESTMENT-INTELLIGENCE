# HPR-02 v5.0 — Phase A.18 Predecessor History, Trusted-Anchor & Production-Gate Evidence Audit

- Document ID: HPR02-V5-PHA-018
- Version: 0.1.0-draft
- Assessment date: 2026-12-23
- Repository: `minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE`
- Working PR: #113 — `audit/hpr02-v5.0-phase-a-artifact-inventory`
- Reviewed PR range: #1–#63; focused source review #52–#58 and #65
- Change class: documentation-only; read-only repository and CI evidence review
- Governance authority: NOT ESTABLISHED
- Decision channel: NOT VERIFIED / NOT DESIGNATED
- HPR-02: FAIL / BLOCKED
- Production implementation authorization: NOT GRANTED
- Merge authorization: NOT GRANTED

## 1. Purpose and relation to A.17

A.17 inventoried PR metadata and changed-path topology for PR #64–#113. A.18 addresses the remaining earlier history, PR #1–#63, and performs a bounded source-level review of the predecessor HPR-02 security/qualification work in PR #52–#58.

This is justified by concrete source evidence located in that range:
- the original production parent-directory junction race failure;
- the distinction between test-only handle-chain mechanism and trusted-anchor authentication;
- CI records where successful test-job execution coexists with blocked positive evidence and a failing mandatory production gate;
- explicit unresolved production storage, ACL, provisioning, API supportability and test-harness cleanup gaps.

A.18 does not extend A.17's scope retroactively. It does not claim a complete line-by-line review of all PR diffs #1–#63, nor does it create authority or qualify production.

## 2. Method and bounded scope

Read-only GitHub retrieval covered:
1. PR metadata #1–#63 (state, draft, merge status, base/head branches and head SHA);
2. changed-file path lists for all PRs #1–#63;
3. full contents of selected primary HPR-02 design/evidence documents from PR #54–#58;
4. PR #54 and #58 head-commit workflow-run metadata and job outcomes;
5. PR #58 discussion comments and formal review submissions for PRs #54–#58.

No code was changed, no workflow was dispatched, no test/probe was run, no artifact was uploaded, no CI variable or secret was read or changed, and no branch/PR state was mutated.

## 3. PR #1–#63 aggregate history

| Measure | Observed result |
|---|---:|
| PRs reviewed | 63 |
| Merged | 12 |
| Open / Draft / not merged | 50 |
| Closed / unmerged | 1 (#11) |
| Implementation-bearing or mixed-scope proposals | Multiple |
| Focused HPR-02 security lineage | #52–#58, with #65 later based on #58 |

Merged PRs in this range: #1–#8, #10, #14, #60 and #61.
Closed/unmerged PR: #11.
The remaining 50 PRs are Open/Draft at the inspected snapshot.

This is a PR-state count, not a statement that every merged change has been independently requalified or that every open branch is safe to execute.

## 4. Historical workstream classification

### 4.1 FOQ-6 core, market intelligence and provider qualification

PRs #1–#8 establish early FOQ-6 guardrails, SI/MRD/CIE specifications and engines, ingestion envelopes, Phase 0.2A integration, read-only provider adapter specification and offline user-file adapter. These PRs are merged.

Provider qualification and valuation work:
- PR #9: Vietstock provider qualification dossier — Open/Draft.
- PR #10: SSI MCP provider qualification dossier — Merged.
- PR #11: SSI field mapping — Closed/Unmerged.
- PR #12: SSI field mapping main-sync branch — Open/Draft.
- PR #13: SSI access/data-rights qualification — Open/Draft.
- PR #14: multi-provider qualification — Merged.
- PR #15: commercial/technical findings — Open/Draft.
- PR #16: PM-02 valuation contract — Open/Draft.
- PRs #17–#27: additional market/valuation engines, freshness, source verification and evidence-reconciliation work; mostly Open/Draft.

These are separate FOQ-6 product/data workstreams. Their approval status does not establish HPR-02 trusted-anchor authority.

### 4.2 Local runtime, storage, updater and Windows qualification

PRs #28–#51 develop a local-first runtime, SQLite storage/recovery, Windows CLI and backup guards, schema-version gates, process locking, updater journal, ACL probes, NTFS and hostile-path-race qualification.

This history is technically relevant to HPR-02 because the trusted data directory and runtime lock are consumed by SQLite, backup/restore, updater journal, recovery and maintenance operations. It is not itself a trusted-anchor authorization.

### 4.3 HPR-02 predecessor security lineage

PR #52 begins a deterministic HPR-01 lock-leaf race test.
PR #53 proposes HPR-02 parent-directory junction race qualification.
PR #54 adds the deterministic parent-directory junction race test and extensive test-only handle-relative prototypes.
PR #55 adds test-only Windows token-acquisition work and trusted-anchor/handle-chain gate material.
PR #56 adds trusted-anchor evidence/provisioning negative tests and deployment-scope decision material.
PR #57 adds test-only publication-handle qualification and production storage-consumer inventory.
PR #58 adds a test-only trusted Volume GUID root probe and integrated configured-root mechanism attempt.

PRs #52–#58 are all Open/Draft and unmerged at the inspected snapshot.

## 5. Exact HPR-02 branch lineage

| PR | Base branch | Head branch | Head SHA | State |
|---:|---|---|---|---|
| 52 | test/windows-handle-api-native-probe-ci-v0.1 | test/windows-hpr01-deterministic-race-v0.1 | 0e3502f3c3a12b01468973cc5cf68b936b9d433f | Open/Draft |
| 53 | test/windows-hpr01-deterministic-race-v0.1 | test/windows-hpr02-ancestor-junction-plan-v0.1 | c2dadc28d8126676eb531de0147fb8e50b5e035c | Open/Draft |
| 54 | test/windows-hpr02-ancestor-junction-plan-v0.1 | test/windows-hpr02-junction-race-test-v0.1 | 1b0e3a6f831cbbea5c08e66933436d7f10660eb4 | Open/Draft |
| 55 | test/windows-hpr02-junction-race-test-v0.1 | qualification/hpr02-anchor-chain-gates | 97492c2d3021e776dd6061ec2722d45cca1ed152 | Open/Draft |
| 56 | test/windows-hpr02-junction-race-test-v0.1 | qualification/hpr02-run359-anchor-gate | af8b209a74b4f4bfa5789ea07c6b85019bba712e | Open/Draft |
| 57 | qualification/hpr02-run359-anchor-gate | qualification/hpr02-publication-handle-probe | 44dee601a0bfbec21f380068e8db70c2a8296eb7 | Open/Draft |
| 58 | qualification/hpr02-publication-handle-probe | qualification/hpr02-trusted-volume-guid-probe | dc5a68d66b35f550fb5c0af933373f1ef5d94b9a | Open/Draft |
| 65 | qualification/hpr02-trusted-volume-guid-probe | test/hpr02-independent-red-control-v0.1 | 34b6a66722de12cceab7142471c7320990eabd12 | Open/Draft |

Important topology details:
- PR #55 and #56 both branch from PR #54's head branch; they are parallel proposals, not a single sequential chain.
- PR #57 is based on #56.
- PR #58 is based on #57.
- PR #65 is based on #58's head branch. This resolves the previously external-looking base of PR #65 in A.17: its base is the HPR-02 trusted-volume probe branch from PR #58.
- All listed PRs remain unmerged. Branch ancestry is not approval or production integration.

## 6. Normative technical distinction: TA-01 versus HC-01

The primary source documents consistently separate two independent conditions:

### TA-01 — Trusted-anchor authentication

Must establish who authorized/provisioned the anchor, the authorized data-root identity, expected owner SID/DACL, provisioning record authenticity, anti-rollback and authorized recovery/re-enrollment semantics.

A Volume GUID, volume serial, file ID, fixed-drive classification, NTFS check, CI variable, or successful API call is an identifier/observation, not an authenticated authority credential.

### HC-01 — Handle-chain integrity

Must establish that each path component is opened relative to a retained and validated parent handle, reparse traversal is rejected, the relevant namespace remains pinned for the operation, the lock leaf is created through the final retained handle, and all failure paths clean up handles without pathname fallback.

A passing handle-chain prototype does not authenticate the initial root.

**Invariant:** `HC-01 PASS != TA-01 PASS`; both are required. Neither alone qualifies production HPR-02.

## 7. Primary production-gate evidence

### 7.1 PR #54 — production parent-junction race

Source: `docs/HPR02_TRUSTED_ANCHOR_DESIGN_GATE_V0.1.md` and `docs/WINDOWS_HPR02_RUN308_FAILURE_ANALYSIS.md`.

The documents record:
- Production-path `RuntimeProcessLock.acquire()` was redirected through a substituted parent junction.
- Result: `FAIL_REDIRECTED_ACQUISITION`.
- The external target received/contained the lock leaf.
- The unchanged sentinel does not mitigate the failure: the lock acquisition itself was redirected.
- The existing path-based leaf pre-check and post-open file identity comparison do not bind the opened leaf to the intended parent-directory chain.

Workflow evidence for PR #54 head `1b0e3a6f831cbbea5c08e66933436d7f10660eb4`:
- Windows Smoke Test run `50471671223`: completed / failure.
- HPR-02 API probe jobs on `windows-2022` and `windows-latest`: job success.
- Windows Python 3.12 storage and recovery tests: failure.
- Separate Quality Checks run `50471671205`: Schema and regression tests job success.

This is a direct example of why a green API-probe job or green Quality Checks job cannot override the mandatory production-path race failure.

### 7.2 PR #54–#57 — mechanism prototypes are not production qualification

The reviewed documents report test-only evidence for:
- relative opens using retained handles;
- reparse-point rejection at tested boundaries;
- ancestor pinning and rename denial under specific share modes;
- handle-derived volume serial and file IDs;
- SQLite WAL write/reopen and backup-integrity checks in disposable fixtures;
- updater-journal atomic replace and selected publication operations.

The same source documents state that these results do not establish:
- trusted-root provenance or authenticated provisioning;
- production ACL/effective-access authorization;
- full API supportability across declared Windows versions;
- complete production storage-consumer compatibility;
- all production CLI, backup-destination and recovery workflows;
- Windows directory-entry/power-loss durability;
- production integration or a pass of the unchanged production race test.

### 7.3 PR #56 — deployment scope remains a proposal

`docs/HPR02_DEPLOYMENT_SCOPE_DECISION_RECORD_V0.1.md` is explicitly an evidence-based scope proposal; owner approval is still required.

It proposes qualifying the current per-user local-first deployment first, but does not select a trusted provisioning issuer or authenticate self-enrollment. It explicitly leaves service/multi-user deployment as a separate profile requiring its own authority, service identity, ACL and qualification evidence.

No owner decision or production authorization is established by this document.

### 7.4 PR #58 — configured trusted Volume GUID evidence is BLOCKED

Source: `docs/HPR02_TRUSTED_VOLUME_GUID_ROOT_PROBE.md` and PR #58 discussion comments.

Workflow evidence for PR #58 head `dc5a68d66b35f550fb5c0af933373f1ef5d94b9a`:
- Windows Smoke Test run `50773112425`: completed / failure.
- Quality Checks run `50773112461`: completed / success.
- API probe jobs on `windows-2022` and `windows-latest`: job success.
- Windows Python 3.12 storage and recovery tests: failure.

PR #58's recorded result:
- Positive configured-root/integrated-chain evidence on both runners: `BLOCKED`.
- Reason: `INDEPENDENT_TRUSTED_VOLUME_CONFIGURATION_MISSING`.
- Required independent CI variables were absent.
- `discovery_used=false` and `fallback_used=false`.
- Five negative/missing/malformed-input cases were rejected; `PASS_NEGATIVE_CASES`.
- The unchanged production parent-junction race still produced `FAIL_REDIRECTED_ACQUISITION`.

The green API-probe job is a successful execution of fail-closed/blocked semantics. It is not a positive trusted-root mechanism PASS, provisioning PASS, or production qualification.

The PR #58 discussion also records that the integrated prototype's earlier positive mechanism result used a runner-derived temporary volume root and therefore was not independently provisioned. A later configured-root composition was added, but its positive path remained blocked because the required independently supplied variables were absent.

## 8. Test-harness lifecycle residuals

The PR #58 discussion records a separate test-harness issue:
- The actor is started with `subprocess.Popen` and starts a nested PowerShell helper.
- Killing the Python actor does not establish termination of the nested PowerShell process.
- The success result is written before cleanup is independently qualified.
- Junction removal and recursive fixture cleanup errors can be suppressed.
- Actor termination, handle-close outcomes and fixture cleanup are not separately recorded in the evidence artifact.

These are test-harness quality findings, not proof of a production exploit. They mean a mechanism PASS must not be interpreted as an actor/fixture cleanup PASS. A future test-only hardening change should record process-tree termination, junction removal, handle close and fixture cleanup as separate outcomes.

## 9. Formal review and approval evidence

For PRs #54–#58:
- Formal GitHub PR review submissions retrieved: none.
- PR #54–#57 discussion comments retrieved: none.
- PR #58 contains repository-account discussion comments recording CI and audit findings; these comments are not independent formal approval reviews.
- PR #52–#58 remain Open/Draft and unmerged.

Absence of formal review submissions is bounded negative evidence for the inspected GitHub review records. It does not prove no external or separately stored owner decision exists. No owner authority, approval scope or independent verifier is established by the records reviewed here.

## 10. Consolidated findings

| ID | Finding | Evidence | Disposition |
|---|---|---|---|
| A18-F01 | Production parent-junction race is a reproducible security failure | PR #54 source and Windows Smoke Test run 50471671223 | FAIL; mandatory production gate remains blocking |
| A18-F02 | Handle-chain mechanics and trusted-anchor authentication are independent | PR #54–#58 design documents | Require separate HC-01 and TA-01 closure |
| A18-F03 | Positive configured-root test did not execute | PR #58 run 50773112425; missing independent CI variables | BLOCKED; do not infer runner root |
| A18-F04 | Green API probe/Quality Checks do not override production race failure | PR #54 and #58 workflow jobs | Keep results separated by test objective |
| A18-F05 | Production storage compatibility remains partial | PR #57 production storage consumer inventory | No production implementation |
| A18-F06 | Windows directory-entry/power-loss durability remains unqualified | PR #57 source document | Separate durability gate |
| A18-F07 | Test actor/fixture cleanup evidence is incomplete | PR #58 discussion audit | Test-harness residual; do not overclaim prototype PASS |
| A18-F08 | Deployment scope and provisioning authority remain owner decisions | PR #56 decision record | No inferred owner approval |
| A18-F09 | PR #52–#58 are parallel/stacked Open/Draft proposals | GitHub base/head metadata | Preserve topology; no branch mutation |
| A18-F10 | PR #65 is based on PR #58 trusted-volume branch | PR #65 base metadata | Include #58 in the HPR-02 lineage chain |

## 11. Current qualification disposition

- PRs #1–#63: metadata and changed-path inventory completed at bounded GitHub snapshot.
- PR #52–#58: focused primary-source and CI-evidence review completed.
- PR #52–#58: Open/Draft, unmerged.
- PR #65: Open/Draft; based on PR #58 branch; implementation/test scope remains unmerged.
- TA-01 trusted-anchor authentication: NOT QUALIFIED.
- HC-01 handle-chain integrity: test-only prototype evidence; NOT PRODUCTION QUALIFIED.
- Production parent-junction race: FAIL.
- Positive configured-root integrated test: BLOCKED by missing independently provisioned variables.
- ACL/effective access: UNKNOWN / NOT QUALIFIED.
- Production storage-consumer compatibility: PARTIAL / NOT QUALIFIED.
- Directory-entry/power-loss durability: NOT QUALIFIED.
- Test-harness actor/fixture cleanup: RESIDUAL / NOT FULLY EVIDENCED.
- Governance authority: NOT ESTABLISHED.
- Decision channel: NOT VERIFIED / NOT DESIGNATED.
- WP-00: BLOCKED.
- QG-00..QG-12: BLOCKED.
- HPR-02: FAIL / BLOCKED.
- Phase A exit: NOT ELIGIBLE / NOT APPROVED.
- Phase B: NOT AUTHORIZED.
- Production implementation, deployment and qualification: NOT AUTHORIZED.

## 12. Next decision boundary and stop rule

A.18 closes a concrete historical source-recovery gap. It does not authorize another implementation or probe.

The next meaningful action requires one of:
1. independently provisioned trusted-root configuration under an authorized owner-controlled process, followed by a separately authorized test-only run;
2. a valid owner decision establishing deployment scope, trusted-anchor issuer and provisioning/recovery authority;
3. separately approved test-harness hardening and production-storage compatibility qualification;
4. a separately authorized production remediation proposal, with the unchanged mandatory race test retained.

No CI variables, secrets, ACLs, machine configuration, data directories, branches or PR states may be changed under this audit. No test or workflow is to be dispatched by this document.

No A.19 is recommended absent new authority evidence, a concrete new defect, or an explicitly authorized next action.

## 13. Explicit non-claims

A.18 does not claim:
- line-by-line semantic review of every PR #1–#63;
- independent third-party audit or formal owner approval;
- a trusted-root authentication PASS;
- production handle-chain qualification;
- production storage compatibility or power-loss durability;
- a passing mandatory HPR-02 production race;
- HPR-02 PASS, WP-00 closure, Phase A exit, Phase B authorization, implementation, deployment or production qualification.

Historical CI success, prototype mechanism results, negative-input test passes, and documentation completeness must not be promoted into claims of production trust or authority.


## 14. Supplemental evidence — PR #65 independent red control

A subsequent bounded retrieval of PR #65's existing workflow records was completed after the initial A.18 snapshot. No workflow was dispatched by this audit.

PR #65:
- Head SHA: `34b6a66722de12cceab7142471c7320990eabd12`
- Base: `qualification/hpr02-trusted-volume-guid-probe` (PR #58 head branch)
- State: Open / Draft / not merged
- Windows Smoke Test run: `51027799686` — completed / failure.
- Quality Checks run: `51027799784` — completed / success.

Detailed Windows Smoke Test job results:
- Independent vulnerable-baseline red control on `windows-latest`: SUCCESS.
- Independent vulnerable-baseline red control on `windows-2022`: SUCCESS.
- HPR-02 API probe jobs on both runners: SUCCESS.
- Windows Python 3.12 storage and recovery job: FAILURE.
- Within that storage/recovery job, the mandatory `Run HPR-02 parent-directory junction race qualification` step: FAILURE.
- Regression and Windows file recovery tests, which run as a separate gate after the HPR-02 failure, completed successfully.
- Quality Checks `Schema and regression tests`: SUCCESS.

### A18-F11 — Independent red control succeeds while mandatory production gate remains failed

PR #65 provides an independently named vulnerable-baseline red-control test on two Windows runners. Its test job succeeded on both runners, while the unchanged mandatory parent-directory junction race qualification still failed in the same workflow run.

This is a useful control result: the independent red control can execute and report success, but it does not remediate or supersede the production-path failure. The successful API probes and Quality Checks likewise remain separate evidence classes.

**Disposition:** record the red-control evidence as a successful test-control execution only. Keep the production parent-junction race at FAIL. Do not infer that a green red-control job proves the production implementation is fixed, that the red control is an independent external verifier, or that HPR-02 is qualified.

This supplemental evidence does not change any gate, authority, approval, branch or PR status recorded in A.18.
