# HPR-02 Trusted Anchor and Handle-Relative Traversal Gate — v0.1

**Status:** design/qualification note only. No production authorization.
**Applies to:** Windows runtime lock path resolution and updater-journal directory access.
**Current decision:** HPR-02 remains BLOCKED. `foq6/process_lock.py` is unchanged.

## 1. Problem statement

The current lock flow resolves a configured directory path, creates missing directories, checks the lock leaf with `lstat`, and then opens the leaf by pathname. The parent-junction race test demonstrates that a parent component can be replaced after the leaf validation and before the pathname open. Leaf-only reparse checks and post-open leaf identity comparisons do not establish that the opened leaf is beneath the intended directory.

The test-only prototype shows that a chain of retained directory handles, with each child opened relative to its immediate parent and with reparse traversal disabled, can keep the final lock creation anchored to the retained directory even after the visible pathname is replaced. This is a mechanism experiment, not a production trust decision.

## 2. Trusted-anchor decision is still unresolved

A volume root handle is not automatically a trusted anchor. Observing a volume GUID, NTFS, a fixed-drive type, volume serial, and a root file ID describes the runner volume; it does not prove that the volume or configured application directory is authorized for FOQ-6 state.

Before implementation, the owner must define and approve:

- **Provisioning authority:** which installer/service/account creates the application data root, and how that authority is established independently of the path being checked.
- **Anchor identity:** the expected volume identity and root/tenant directory file identities, including whether identities are provisioned, enrolled, or revalidated on every start.
- **Allowed volume policy:** fixed local NTFS only, or an explicit allow-list for other filesystems/volumes; network, removable, mount-point and volume-substitution behavior must be explicit.
- **Ownership and ACL policy:** expected owner SID, DACL requirements, inherited ACE policy, and effective-access evaluation for the runtime identity. A read-only ACL inventory is not an authorization check.
- **Reprovisioning and recovery:** how legitimate directory replacement, restore, migration, volume replacement, backup restore, and identity changes are approved without silently trusting a new path target.
- **Failure behavior:** missing anchor, changed volume serial, changed file ID, inaccessible security descriptor, unknown SID, unsupported filesystem, or failed native API call must fail closed and must not create the lock or journal path.

No anchor may be accepted solely because it is the current process temp directory, a caller-supplied path, a path returned by `Path.resolve()`, or a volume root opened from an untrusted pathname.

## 3. Required traversal protocol

A future implementation proposal must specify and test this sequence:

1. Obtain the approved anchor through the provisioning/trust mechanism; retain its native directory handle for the complete operation.
2. Query and record volume identity, 128-bit file ID, file attributes/reparse tag, and security identity from the handle itself.
3. For every relative component, reject empty, dot, dot-dot, separator-containing, device, and alternate-stream names; open the child relative to the immediately preceding retained parent handle.
4. Use native open semantics that prevent reparse traversal (including the required object attributes and create options); inspect the returned handle, not a second pathname lookup.
5. Verify every child is a directory, not a reparse point, on the expected volume, and record its file ID. Apply explicit mount-point and hard-link policy.
6. Retain all handles until the operation is complete. Do not close a parent and later reopen it by path.
7. Open/create the lock leaf relative to the retained final directory handle. Inspect leaf handle attributes, file ID, volume, link count and type before writing or locking.
8. Acquire the OS byte-range lock on that exact handle. Ensure the native handle ownership transfer to the CRT/Python descriptor is single-owner and all error paths close handles exactly once.
9. Release handles in reverse order. On every failure, leave external targets and recovery evidence unchanged.

The implementation must define the exact Windows API contracts, NTSTATUS handling, access/share modes, inheritance, case sensitivity, maximum component length, and behavior on Windows versions actually supported by FOQ-6. It must not treat a successful native call as proof that all policy checks passed.

## 4. Prototype evidence: what it does and does not establish

The existing test-only volume-root prototype records volume serial and 128-bit file ID for the volume root and each opened child; it checks reparse attributes and same-volume identity, retains the final data handle, swaps the visible data path to a junction, and creates the lock leaf relative to the retained handle. It also checks that the external target receives no lock file and its sentinel remains unchanged.

This establishes a useful API/mechanism proof on the disposable CI fixture. It does **not** establish:

- that the root handle is an authenticated/approved FOQ-6 anchor;
- that the application data directory is provisioned with trusted ownership and ACLs;
- that every path component's ACL/effective access has been authorized;
- that the approach works across every supported Windows build, filesystem, volume type, and deployment configuration;
- that all production call sites use the handle-relative protocol;
- that the lock and journal share one approved anchor and lifecycle;
- that native handle lifetime, cancellation, exception, process termination and concurrent provisioning are fully qualified;
- that power-loss durability or updater recovery is safe.

## 5. Required adversarial qualification matrix

Before production code is proposed, add isolated tests for:

- parent rename/junction swap before each component open, not only before the leaf open;
- reparse point at every ancestor depth, including mount points and dangling links;
- volume substitution and cross-volume child;
- changed volume serial or file ID between provisioning and startup;
- hard-linked lock leaf, directory leaf, existing reparse leaf, and leaf replacement races;
- denied/ambiguous ACL access, owner mismatch, inherited and explicit ACE combinations;
- concurrent provisioning and two runtime acquisitions;
- native API failure at each step, including partial handle-chain cleanup;
- process termination while handles are retained and immediately after leaf creation;
- supported Windows builds and explicitly supported filesystem configurations.

Every test must identify the exact handle/file IDs involved, prove no redirected object was opened or modified, and preserve failure fixtures for review.

## 6. Exit criteria and decision

HPR-02 remains **BLOCKED** until all of the following are reviewed:

- approved trusted-anchor and provisioning policy;
- security/ACL and volume policy;
- complete handle-relative production design covering every relevant call site;
- adversarial race and cleanup matrix passing on supported Windows targets;
- independent review of native API use and handle ownership;
- exact-head CI evidence;
- explicit decision on crash/power-loss and storage durability boundaries.

Until then: do not modify `process_lock.py`, do not switch production lock acquisition to the prototype, do not enable automatic updater recovery, and do not merge PR #54.
