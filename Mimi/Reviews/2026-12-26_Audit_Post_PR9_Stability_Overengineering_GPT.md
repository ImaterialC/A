# Leave-it-to-Mimi — Post-PR 9 Stability, Regression & Architecture Review

**Audit date:** 2026-12-26  
**Target:** [ImaterialC/Leave-it-to-Mimi](https://github.com/ImaterialC/Leave-it-to-Mimi)  
**Audited ref:** \`c125507f59b35f4070f7f9214f4de566cbe10204\` (main; post PR 8A, 8B, 8C and PR 9)  
**Requested destination:** \`ImaterialC/A/Mimi/Reviews/2026-12-26_Audit_Post_PR9_Stability_Overengineering_GPT.md\`

## 1. Executive summary

The post-PR 9 architecture is largely coherent. Protocol decoding rejects malformed UTF-8 and escaped unpaired surrogates; the Agent uses bounded per-turn windows even when its assignment covers the full backlog; scoped Hybrid collection avoids loading unrelated worker contracts; normal SQLite WAL commits invalidate the DB-health cache; and the 1,686-pack / 143-segment workload fits the current GitHub publish and walk ceilings.

One high-severity workflow defect is confirmed: a scoped Hybrid partial collection can close the entire dispatch even though other batches were never collected and packs remain pending. This is distinct from the tested single-worker Agent w01 flow.

Health inspection has a second confirmed defect group. Metadata-keyed caches can return stale input hashes, checkpoint parses, or manifests after same-size in-place content changes with the original mtime restored. An additional, fifth skill-state cache is not bypassed by deep=True. These defects affect dashboard/health observability; this audit did not reproduce a bypass of the collector's independent validation gates.

There is also a confirmed durability-contract gap at machine power-loss/kernel-crash boundaries: sync=False does not fsync file data; sync=True fsyncs the temporary file but not the parent directory after rename; and PR 8C's undo intent writer does not fsync. Ordinary process-exception recovery works, but the implementation does not establish power-loss durability.

No full-suite pass is claimed. Four .NET-dependent test variants were blocked by NO_DOTNET_HOST in the Linux sandbox and are excluded from defect classification as requested.

### Finding summary

| ID | Classification | Severity | Summary |
|---|---|---:|---|
| F-01 | Confirmed, reproduced | **P1** | Scoped Hybrid --finalize-partial closes the dispatch after collecting only one batch. |
| F-02 | Confirmed, reproduced | **P2** | Stat-keyed input-hash, checkpoint and manifest caches can miss same-stat mutations. |
| F-03 | Confirmed, reproduced | **P2** | Hidden _SKILL_STATE_CACHE remains active during deep=True health inspection. |
| F-04 | Confirmed, reproduced | **P3** | health._loads_strict accepts lone escaped surrogates rejected by protocol.decode. |
| F-05 | Confirmed code-level gap; power-loss outcome not reproduced | **P2** | Atomic publication and PR 8C undo lack complete durability barriers. |
| H-01 | Unverified hypothesis | — | Global MasterDB fingerprint omits extraction-schema identity. |
| H-02 | Unverified hypothesis | — | Protocol path reads have a narrow lstat/open symlink TOCTOU window. |

## 2. Source identity, inputs and test limits

The uploaded archive was checked against GitHub files fetched at the exact requested commit. Blob SHAs matched for the principal reviewed modules:

| File | Blob SHA |
|---|---|
| README.md | a6528407d756fd3b45ba31db54668d5f21edad2b |
| src/mimi/ops/protocol.py | 6e62d67e6f8622c38aabc04516fb5059e98fea33 |
| src/mimi/ops/health.py | dc7767ebfbdd9ef0aa98167588a2ee7a4e2de9cd |
| src/mimi/ops/manifest.py | b7346741bcd9a94208e87575bf39dadf8d5d5865 |
| src/mimi/ops/agent_job.py | f162d74a4c4b8e45ee8d691cdc3f6645fe899fca |
| src/mimi/ops/collector.py | b7e5dec1a62e45ad401dd6c9ff2a7de0f703ee46 |
| src/mimi/ops/github.py | 6688d4533de555544b19056c295a3bebc490a593 |

The read-only derived DB passed PRAGMA quick_check. It contains 380 physical tables; config/extraction_schema.json selects 345 curated tables. The archive did not contain a live Global MasterDB EN/reference pair for a full production-source import replay, so Global-import conclusions rely on code inspection and synthetic regression fixtures.

Runtime was Python 3.13.5, not an exact Python 3.12 interpreter (the project declares >=3.12). The focused PR 8A/8B/8C and PR 9 suites produced **71 passed**, with two .NET-outage parameter variants deselected. Additional skill, Glossary and XUAT suites produced **47 passed**; two variants could not execute their .NET verification path because dotnet.run_batch() raised NO_DOTNET_HOST. Those four host-blocked variants are environment limitations, not product defects.

Thus, **118 selected tests passed** across the disjoint focused groups. A full pytest attempt exceeded the 240-second sandbox limit at approximately 65%; it is not represented as passing. Ruff was unavailable. GitHub board limits were checked by source, arithmetic and tests, not by publishing to the user's live board.

## 3. Confirmed and reproduced defects

### F-01 — Scoped Hybrid partial finalize can close the whole dispatch

**Severity: P1.** This is a reproducible premature-close defect in the collection workflow.

In src/mimi/ops/auto_flow.py:1071-1083, finalize_partial becomes want_partial and the collector receives any worker/lane scope. The subsequent close decision at :1084-1099 treats any partial ordinary commit, verified skill, held skill or receipt as sufficient to close the whole dispatch. It does not verify that collection covered all batches/workers. The close branch persists CLOSED and releases the active pointer at :1100-1107.

The CLI permits combining --worker and --finalize-partial (src/mimi/cli.py:514-535). Scope is honoured by the collector: src/mimi/ops/collector.py:469-489 expands the selected target and loads the matching frozen batch contract rather than every batch.

**Sandbox reproduction:** using the existing PR 9 Hybrid fixture, dispatch creation produced 10 batches. I wrote one valid checkpoint for one entry in the first pack of b01, leaving that pack incomplete, then invoked auto_flow.auto_collect_apply(cfg, worker_id="b01", finalize_partial=True).

Observed state:
- partial_ordinary_committed=True
- dispatch_closed=True
- persisted dispatch state=CLOSED
- pending_packs=11
- the other Hybrid batches were not collected

Once closed, the normal active-dispatch collect path rejects continuation when an explicit dispatch id no longer matches the active pointer (auto_flow.py:1063-1069). Results may remain in job folders, but the normal collection workflow has been retired around them.

This is not the intended Agent w01 behavior. The single-worker Agent regression test verifies mid-run partial collection keeps the dispatch open and unscoped finalization closes it (tests/test_pr9_full_backlog_dispatch.py:179-216).

**Fix:** For multi-batch/multi-worker dispatches, disallow scoped finalize. Separate scoped collect from run-wide finalize, or have finalize perform a full run-wide collection/reconciliation irrespective of the preceding scope. Add a regression test asserting that b01 scoped partial collection cannot close a 10-batch dispatch with other batches outstanding.

### F-02 — Stat-keyed health caches can hide same-stat file mutations

**Severity: P2.** Three named cache paths were reproduced.

The input SHA helper uses (size, mtime_ns, inode) as its cache key (src/mimi/ops/health.py:112-136). A same-size in-place overwrite with the original mtime restored returns the cached old digest at :123-126. The deep path, which rereads the content, detects the new digest.

The checkpoint cache has the same metadata signature and caches parsed checkpoint results (health.py:1146-1188). Rewriting a valid checkpoint to invalid JSON of the same length and restoring mtime caused _inspect_agent_unit to continue reporting no corrupt checkpoint while the cache was warm. Clearing the cache exposed the corruption.

The manifest cache also keys by file metadata and returns the cached parse on a hit (health.py:157-199). A same-length manifest marker mutation with restored mtime returned the old marker from cache; deep=True bypassed that wrapper and the underlying strict digest loader rejected the changed frozen manifest.

**Impact boundary:** this is a confirmed stale health/dashboard observation. The collector has separate assignment/rules/helper/packet rehashing and validation (src/mimi/ops/agent_job.py:274-310; protocol.py:1250-1259 and :1333-1360). I did not reproduce a collect/apply safety-gate bypass by changing a file while its stat tuple remained constant.

**Fix:** Metadata-only caching can remain as a fast display optimization, but it must not imply integrity verification. Make deep verification explicitly content-based; label cached results as cached; and use immutable publication identity or content digests for any green/verified result.

### F-03 — Hidden fifth cache defeats deep=True

**Severity: P2.** Reproduced independently of F-02.

health.py:60-69 defines _SKILL_STATE_CACHE, and :238-265 implements _load_skill_status_index_cached(). Its signature is only (size, mtime_ns, inode) (:247-251). The DB health inspection calls it without a deep/bypass argument (health.py:767-795).

I changed a temporary skill-state value from PENDING to the same-length FLAGGED value and restored the original mtime. The warm cache continued to report PENDING; clearing it returned FLAGGED. inspect_dispatch_health(..., deep=True) bypasses the four named cache wrappers, but this inner skill-state cache remains active. The outer DB cache key also includes only a stat/header signature for the skill-state input (health.py:217-225).

**Fix:** Thread deep into the skill-state loader and bypass its cache for deep inspection. Prefer one declarative registry of all caches, with a required deep-mode policy, so nested/hidden caches cannot escape the integrity contract.

### F-04 — Health strict JSON parser accepts unpaired escaped surrogates

**Severity: P3.** Reproduced at the byte level.

protocol.decode() rejects lone surrogate escapes by re-encoding parsed data when the input contains a Unicode escape (src/mimi/ops/protocol.py:321-336). health._loads_strict() enforces duplicate-key and non-finite rejection but omits the surrogate invariant (src/mimi/ops/health.py:85-103).

For b'"\\ud800"' and b'"\\udc00"', protocol.decode rejects with UnicodeEncodeError while health._loads_strict accepts the lone surrogate. Both accept a valid escaped pair b'"\\ud83d\\ude00"' as 😀.

The protocol fast path itself passed the tested edge-byte corpus: strict UTF-8 rejects raw surrogate encoding ED A0 80; escaped lone surrogates are rejected; valid pairs pass; duplicate keys and NaN are rejected; invalid JSON escapes fail; and an escaped literal backslash followed by uD800 remains plain text.

**Fix:** Reuse protocol.decode for health JSON if dependency direction permits; otherwise share one strict-decoding implementation and a common byte corpus.

### F-05 — Atomic visibility is not power-loss durability

**Severity: P2.** The missing barriers are confirmed by source and system-call instrumentation; an actual power-loss result was not reproduced.

protocol.atomic() writes the temporary file, conditionally fsyncs it, then os.replace() (src/mimi/ops/protocol.py:388-400). Instrumentation observed:
- sync=False: replace
- sync=True: fsync(temp file), replace

Neither branch fsyncs the parent directory after rename. Dispatch publication writes helper/rules/packet inputs with sync=False (src/mimi/ops/manifest.py:769-775, :824-830, :868-876), then writes manifest, state and active pointer using the default sync=True (:889-901). This gives atomic visibility and sensible process-exception ordering, but it does not guarantee that staged packet bytes and directory entries survive power loss before the active pointer does.

PR 8C's _atomic_write_bytes() writes then renames without file or directory fsync (src/mimi/xuat/archiver.py:121-129). undo_run() records UNDO_IN_PROGRESS before file mutations (:1361-1368), but that intent is not durably flushed before the mutations begin. A kernel crash/power failure can therefore violate the assumed ordering between restored files and persisted intent. Workspace SQLite is WAL with synchronous=NORMAL (src/mimi/db/store.py:26-37), so cross-resource durability should be specified deliberately.

The PR 8C fault-injection test raises a Python exception during a restore and confirms UNDO_IN_PROGRESS plus subsequent recovery (tests/test_pr8c_audit_hardening.py:202-227). That demonstrates process-level recovery, not SIGKILL/power-cut durability.

**Fix:** Add one durable_replace primitive: write, flush, fsync temp file, replace, then fsync parent directory where supported. For dispatch staging, ensure every required input is durable before publishing the active pointer. Consider staging a complete agent directory and publishing it atomically rather than exposing ASSIGNMENT.json before related files. For undo, durably persist UNDO_IN_PROGRESS and its directory entry before the first destination mutation. Document SQLite durability and align the journal protocol with the guarantee claimed.

## 4. Verified behavior and regression coverage

### PR 9 Agent, partial collection and bounded windows

workers_per_wave defaults to None (src/mimi/config.py:164-172). auto_flow.py:865-870 groups the selected backlog into one group unless a worker count greater than one is explicitly selected. This is an intentionally unbounded w01 assignment.

It does not send all 1,686 pack bodies in one model interaction. protocol.py:3201-3209 scans assignment/checkpoint state, and _build_turn_window loads packets incrementally (:2011-2074). Turn windows are bounded by entry/JP-character, glossary/speaker and rendered-wire limits, including a 7,500-byte wire limit (protocol.py:304-307, :2027-2057, :2080-2096). This property should be retained.

The PR 9 single-worker test verifies default w01 full-backlog dispatch, mid-run partial collect remaining open, and unscoped finalize closing it (tests/test_pr9_full_backlog_dispatch.py:179-216). F-01 is a separate scoped Hybrid finalization interaction.

### PR 9 scoped collector loading

The Hybrid collector expands a batch/segment filter and, for an Agent-lane scoped collection, materializes only the matching frozen batch assignment (src/mimi/ops/collector.py:469-489). The regression test spies on frozen_batch/frozen_worker and verifies b01-only collection does not load all worker segments (tests/test_pr9_full_backlog_dispatch.py:219-250). This optimization is verified.

After scoped collection, auto_flow refreshes a full-dispatch health view (auto_flow.py:1110-1122), with empty progress to avoid re-decoding every pack. That preserves whole-run visibility but may remain a cost centre at 143 segments. Fix cache correctness before making this refresh more aggressive.

### PR 9 GitHub gates: 1,800 / 3,000 / 4,000

The gates are pack_count <= 1,800, published inputs <= 3,000, and walked files <= 4,000 (src/mimi/ops/auto_flow.py:64-76). Public inputs contain one shared WORKER_RULES.md, one assignment per worker and one packet per pack (src/mimi/ops/github.py:379-386). Publisher rejects more than 3,000 inputs (:185-190); response walker rejects more than 4,000 files (:154-165).

For 1,686 packs across 143 segments:
- Published inputs = 1 + 143 + 1,686 = **1,830**.
- Walked files = 1 + 143 + 2 × 1,686 = **3,516**.
- Pack count = **1,686**, leaving 114 packs under the ceiling.

The arithmetic matches the actual file construction. Tests cover the helper boundary (tests/test_pr9_full_backlog_dispatch.py:154-158) and mocked hybrid skip/strict overflow behavior (:276-301). Those are not live 1,686-pack GitHub publish tests. No off-by-one defect was found.

### PR 9 dashboard

The dashboard collapses segment lists when there are more than six batches (src/mimi/ops/dashboard.py:223-234) and renders the view in a single pass (:235-280). The committed regression test covers a seven-batch/seven-worker shape and collapse/search/prompt hiding (tests/test_pr9_full_backlog_dispatch.py:304-369), not 18/143.

A separate synthetic 18-batch / 143-segment render produced ~470,685 bytes of HTML in 12.56 ms in this sandbox. This measures Python template rendering only, not browser DOM/layout, JS hydration, polling, network or memory.

### PR 8A: Global MasterDB, Glossary v4 and Skill Effects

Global shared-key import and stale-cleanup tests cover semantic drift, quality placeholders, popup newlines, crushed ellipses and configured exclusions (tests/test_pr8a_audit_hardening.py:84-130). Production cleanup protects APPROVED rows and clears only stale Global-owned rows whose status is not APPROVED (src/mimi/extract/global_masterdb.py:1006-1026). The synthetic test confirms an APPROVED row and worker_agent-origin row survive while a stale global row is cleared (tests/test_pr8a_audit_hardening.py:106-130). No stale-revert regression was reproduced.

The import fingerprint includes DB SHAs, tags, snapshot, Glossary, policy options and quality-filter version (global_masterdb.py:448-477); schema identity is the unverified H-01 below.

Glossary v4 tests tamper each serialized cache field and require rebuild, and reject an active WAL sidecar for raw read-only DB access and resolved snapshot loading (tests/test_pr8a_audit_hardening.py:26-65). SCHEMA_VERSION_V4 is 4 (src/mimi/glossary/catalog.py:15). The staged JSON writer fsyncs the temporary file before replace (src/mimi/glossary/staged.py:48-56), but does not fsync the parent directory.

Workspace SCHEMA_VERSION remains "2" (src/mimi/db/store.py:15), with WAL, foreign keys and synchronous=NORMAL (:26-37). Derived DB quick_check passed.

AoE range extraction is constrained to verified multi-target local AoE and excludes single-target, full-field and reactive/type-35 cases (src/mimi/skill/metadata.py:214-253). Seven range semantic variants pass (tests/test_pr8a_audit_hardening.py:133-153).

clause_v1 preserves clause_en and marks reassembly pending when the .NET verifier is unavailable (src/mimi/skill/state.py:805-882 and :1020-1080). End-to-end .NET recovery could not be verified here because NO_DOTNET_HOST prevented the verifier from running.

### PR 8B: receipt convergence, protocol hardening and dashboard

The selected PR 8B tests cover partial receipt convergence/replay, external-target drift, reset behavior, Unicode/markup, step error normalization, dashboard sentinels, fail-closed collected markers, sync cleanup, segment replay and counts (tests/test_pr8b_audit_hardening.py:52-267). The selected PR 8B suite passed; no remaining convergence/replay defect was reproduced.

### PR 8C: undo, ownership, Assignment and XUAT %3D

Undo writes UNDO_IN_PROGRESS before destination mutations and finalizes UNDONE after the idempotent DB update (src/mimi/xuat/archiver.py:1361-1381). Tests cover interrupted undo detection, conflict blocking, resume and DB/manifest idempotence (tests/test_pr8c_audit_hardening.py:159-269). Process-level behavior works; F-05 is the power-loss caveat.

--reconcile-missing preserves an existing managed_files ownership row after undo (tests/test_pr8c_audit_hardening.py:308-350).

Canonical Assignment verification rebuilds from source and checks masked_jp, ledger, active unmasked terms, stutter skips and unconfirmed terms (src/mimi/glossary/assignment.py:414-488). Tampered local state and missing/tampered local Assignment import are tested (tests/test_pr8c_audit_hardening.py:360-430).

XUAT literal uppercase %3D is rejected in literal fields and regex text; ordinary "=" remains escaped as %3D, while lowercase %3d remains valid (src/mimi/xuat/codec.py:295-329 and :351-367; tests/test_pr8c_audit_hardening.py:558-600). The selected regression suite passed.

## 5. Protocol read/decode edge assessment

protocol.decode() first decodes bytes using strict UTF-8, rejects duplicate keys/non-finite constants, and only re-encodes parsed values when Unicode escape bytes occur (src/mimi/ops/protocol.py:321-336). This catches escaped lone surrogates without an extra encode on ordinary JSON strings. Tested inputs included plain JSON, high/low lone surrogates, valid surrogate pair 😀, raw invalid UTF-8 surrogate bytes ED A0 80, duplicate keys, NaN, invalid \x escape and an escaped literal backslash followed by uD800. All behaved as expected.

read() checks safe_path, stat and before/after metadata (protocol.py:373-385). _read_child() uses lstat around the read (protocol.py:1222-1236). Both enforce regular-file/size/stability constraints in the tested cases. No ordinary file-change or edge-byte regression was reproduced.

H-02 remains unverified: neither final open uses O_NOFOLLOW or an equivalent handle-based no-follow check. A concurrent writer who can swap a leaf path between validation and open may create a narrow symlink TOCTOU. I did not build a deterministic race exploit. If the worker folder is intended to resist a hostile concurrent local process, use handle-based no-follow open plus fstat.

## 6. Verified simplifications and overengineering review

### A. Consolidate protocol file-read primitives

read() and _read_child() duplicate regular-file, size and metadata-stability logic (protocol.py:373-385 and :1222-1236). Their parent/path assumptions differ, so use one low-level reader with explicit parent-chain and leaf-check options rather than blindly merging the call sites.

### B. Unify strict JSON policy

protocol.decode() and health._loads_strict() duplicate duplicate-key/non-finite handling, but only protocol enforces the lone-surrogate invariant (protocol.py:321-336; health.py:85-103). This duplication caused F-04. Reuse one strict decoder or one shared implementation with a common byte corpus.

### C. Make health caching declarative

health.py has four named cache tiers plus _SKILL_STATE_CACHE (health.py:60-69). Key construction and deep bypass are implemented separately. Consolidate behind a small policy declaring key signature, deep-mode behavior, validation on miss, and whether nested caches are permitted. F-03 is precisely the kind of defect a cache registry should prevent.

### D. Do not split protocol.py just because it is large

protocol.py is roughly 3,366 lines, but it is deliberately distributed as a standalone standard-library worker. The PR 9 test enforces that it does not import the mimi package (tests/test_pr9_full_backlog_dispatch.py:161-176). Splitting into package-only modules would weaken the deployment contract unless standalone bundling is redesigned and tested. A shared helper inside the standalone file is safer initially.

health.py also combines health scanning/caches and the loopback HTTP server (server begins around health.py:1992; lifecycle at :2150-2228), while dashboard.py owns HTML/JS rendering. Moving the HTTP wrapper to health_server.py could improve separation, but it is not a correctness priority. Fix F-01/F-02/F-03/F-05 first.

### E. No verified dead CLI flows

I did not establish that any current CLI flow is dead. protocol.py still exposes batch, step, next, save, next-pack, save-pack and responses subcommands (:3307-3354). Do not delete run/import/finish/auto-* or worker subcommands merely because newer orchestration overlaps them. Require a call graph plus operator telemetry before removing compatibility paths.

## 7. Unverified hypotheses

### H-01 — Global MasterDB fingerprint omits extraction-schema identity

The fingerprint includes DB bytes, Glossary identity, snapshot and import policy (src/mimi/extract/global_masterdb.py:448-477). Auto-sync computes/checks that fingerprint and can skip import (src/mimi/ops/auto_flow.py:376-408), while the importer reads cfg.extraction_schema_path (global_masterdb.py:648-656). The schema file digest/revision is not included in the fingerprint inputs.

If the curated extraction schema changes but the DBs, Glossary, snapshot and options do not, auto-sync may incorrectly consider the prior import current. This is a source-level omission, but a full reproduction was not possible because the archive did not include a live Global EN/reference DB pair. Add the extraction schema digest or explicit schema revision and test schema-only invalidation.

### H-02 — lstat/open symlink race

safe_path() validates parents and leaf symlinks (protocol.py:358-370), then read() stats and opens by path (:373-385). _read_child() similarly lstat-checks around an ordinary path open (:1222-1236). No deterministic race exploit was reproduced; exploitability depends on folder permissions and concurrent-writer control. Use handle-based no-follow opens if hostile local mutation is within the threat model.

### DB health cache adversarial boundary

The DB cache signature includes the main SQLite change counter, WAL salts and stat signatures (health.py:139-154 and :214-225). A normal WAL transaction commit was exercised: the main DB change counter did not move while WAL was active, but the WAL signature changed and invalidated the cache. No ordinary SQLite commit produced a stale cache hit.

A raw-byte edit that preserves DB stats/header counter and WAL stats/salts could defeat this metadata/header fingerprint, but that adversarial case was not reproduced and is not equivalent to a normal SQLite transaction. It is not classified as a confirmed defect.

## 8. Practical innovations for the remaining ~1,686 packs

### 1. Persist deterministic coverage instead of translating it again

auto_sync already materializes canonical v4 unit names, shadow names, optional Global MasterDB imports, literals and pattern-known literal coverage (src/mimi/ops/auto_flow.py:361-430). Pack selection already excludes Mimi-done entries (:629-661). Do not add a second deterministic translation engine.

Expose a persisted coverage ledger keyed by entry_id, source_sha256, active Glossary v4 tree SHA, snapshot ID and deterministic-rule revision. Record origin/reason (v4_name, literal, pattern, global_masterdb or human-reviewed) and classify entries as deterministically complete, approved/reviewed, needs model translation or blocked/manual review. Keep all seven validation gates mandatory: placeholder, markup, glossary, source-hash and status protections still apply. The benefit is auditable proof that deterministic coverage is removed from the model backlog and not repeatedly reconsidered.

### 2. Keep safe w01 default, but make throughput cost visible

Single-worker Agent is operationally simple and has bounded windows. Keep it. Before dispatch, estimate entries, JP characters, packet bytes, predicted turn windows, checkpoints, collection scan cost, assignment size and largest window. Offer a data-based recommendation for worker count/Hybrid based on model context budget and observed completion time per pack/segment. The capacity layer already tracks entries, JP characters and bytes (src/mimi/ops/capacity.py:35-58) and supports bounded partitioning (:61-115). Extend that model instead of partitioning only by pack count.

### 3. Make scoped collect and run-wide finalize separate actions

After F-01 is fixed, present two distinct operations: scoped collect, which processes one batch/segment/lane and leaves dispatch open; and finalize whole dispatch, which scans all remaining workers/batches, commits eligible partials and closes with an explicit pending/held summary. Show scope and closure effect before the action.

### 4. Reduce repeated health work safely

A scoped collect currently refreshes a whole-dispatch health view (auto_flow.py:1110-1122). After cache correctness is fixed, consider deeply refreshing the selected batch and cheaply updating the whole-run aggregate, with a scheduled full deep scan at milestones and before finalize. Never use a fast cached green status as the finalize precondition.

### 5. Make GitHub capacity preflight visible

Print projected totals before publishing: 1,686 packs / 143 segments / 1,830 input files / 3,516 walked files. Keep current safe Hybrid auto-skip behavior when the GitHub lane does not fit, without dropping Agent/ZIP coverage (auto_flow.py:837-863). Add a non-mocked test that constructs the exact public_inputs and response-walk shape at 1,686/143.

### 6. Add a crash/durability test matrix

Cover interruption before packet replace; after packet replace but before manifest; after manifest/state but before active-pointer replace; after pointer replace; after durable UNDO_IN_PROGRESS but before first restore; after one restore but before DB commit; and after DB commit but before UNDONE. For unit tests, assert fsync/replace ordering. For integration tests, terminate subprocesses and verify next-process recovery. The documented durability guarantee must match actual barriers.

## 9. Recommended priority

1. Fix F-01: block scoped partial-finalize from closing a multi-batch dispatch; add the b01 regression.
2. Fix F-03 and F-02: ensure deep health bypasses every cache; add same-size/same-mtime mutation tests; distinguish fast cached status from verified status.
3. Fix F-05: durable replacement for dispatch intent/pointer and undo write-ahead state; assert fsync/rename ordering.
4. Fix F-04: unify strict JSON/surrogate policy.
5. Resolve H-01 by including extraction-schema identity in Global MasterDB fingerprint.
6. Consolidate protocol read and cache policy after regression coverage is in place.
7. Add deterministic coverage ledger and throughput preflight; these have the best leverage for finishing the remaining backlog without wasting model calls or obscuring operator state.

## 10. Final assessment

PR 9's core choices remain sound: one Agent worker can cover the backlog while presenting small bounded windows; scoped Hybrid collection avoids loading unrelated workers; GitHub ceilings are correctly calculated for the stated workload; and the protocol decoder's tested Unicode/JSON edge paths are robust. PR 8A–8C protections for Global-owned stale cleanup, Glossary v4 cache invalidation/WAL rejection, AoE range semantics, clause_v1 preservation, ownership reconciliation, canonical Assignment verification and XUAT %3D are supported by tests or source-level evidence, subject to the .NET-host limitation.

The required work is targeted, not a rewrite: correct scoped finalization, make every health cache obey one integrity contract, and align durability barriers with crash-recovery claims. Then prioritize deterministic coverage visibility and capacity-aware dispatch to complete the remaining ~1,686 packs efficiently.
