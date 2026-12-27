# Mimi Post-Slice 4 Audit Batch 2 handoff

**2026-12-27 · Ready for testing and chores**
Production edits are uncommitted in `D:\Leave-it-to-Mimi` on `fix/audit-batch2-host-worker-consistency`. The exact base after `git checkout main` and `git pull --ff-only origin main` was [ccfddd91debe7877a9a817037270581227ea77cb](https://github.com/ImaterialC/Leave-it-to-Mimi/commit/ccfddd91debe7877a9a817037270581227ea77cb), equal to `origin/main`. Batch 1 commit `4a0f0908a90442cf36a2961257695931b9c9ffde` was an ancestor. The Batch 1 delivery report records [green base CI](https://github.com/ImaterialC/Leave-it-to-Mimi/actions/runs/52043436625). GitHub CLI authentication was unavailable for an independent CI query.

Scope follows the [Batch 2 plan](https://github.com/ImaterialC/A/blob/fb688f46c29e5ae70e7dc51b8d6fb4ba7d454417/Mimi/Plans/2026-12-27_MIMI_Audit_Batch2_Host_Worker_Consistency_Plan.md) and [audit synthesis](https://github.com/ImaterialC/A/blob/dfcb225071cb3151989d0ab2a5a86d5e60774715/Mimi/Reviews/2026-12-27_MIMI_Dual_AI_6Segment_Mass_Audit_Synthesis.md). Schema version remains `"2"`. No new runtime dependencies. Owner decision #2, Slice 5 replay, caps and M-P2-18 remain untouched.

## Changes

All 19 paths are relative to `src/mimi/`. Shared files recur where they implement multiple contracts.

| Finding | Files and implementation hooks |
| --- | --- |
| M-P1-03 | `ops/protocol.py`, `ops/agent_job.py`, `ops/collector.py`, `workpack/importer.py` — `frozen_collapse_windows` reuses worker admission on frozen packets after stable checkpoint scans. `verify_collapse_windows` binds coverage, attempts and truncation at observation, inventory and ordinary import. Check the full window, each pack’s share and the ordinary DB sources. Retain whole-pack detection. Isolate implicated translations, including skill groups. Host evidence stays in memory and out of receipt digests. |
| M-P1-05 | `ops/auto_flow.py` — `auto_start` reloads the glossary, rechecks `manifest.current`, resolved units, ordinary generation, specs, packet bytes, assignments and selected skill state under the publication lock before `freeze`. Compare against the plan before retry decoration and partitioning. |
| M-P2-05 | `extract/kyouka_sync.py` — `_parse_kyouka_json_strict` requires the exact 17 v1 fields, checks types and nullable provider metadata, requires a success digest and checks all populated hashes against 64 lowercase ASCII hex characters. |
| M-P2-08 | `workpack/binding.py`, `ops/manifest.py`, `ops/collector.py`, `workpack/importer.py` — `supported_matcher_version` defaults to the current digest. The explicit frozen v1 collection path alone opts into the bare legacy matcher. |
| M-P2-12 | `workpack/importer.py` — `import_responses` checks decoded source hashes and recomputes linked effective keys independently of cached hashes. Use the authenticated representative key for `Assignment.finish()`. Keep target-specific validation, newline handling and protection of current resolutions. |
| M-P2-13 | `cli.py`, `runner/pipeline.py`, `xuat/indexer.py`, `xuat/seeder.py` — pass newline policy through `sync_manual_edits` and `seed_from_corpus`. Consider raw and effective forms, stage manual claims across files, reject conflicting values and deduplicate writes. Preserve curated story priority, name constraints and boss grouping policy. |
| M-P2-14 | `skill/collisions.py`, `skill/state.py`, `skill/workflow.py` — `overlap` explores reachable pairs of literal and decimal-run positions during static unfolding and global rule checks. |
| M-P2-15 | `skill/workflow.py`, `ops/collector.py` — `commit_skill_answers` returns verifier failures before mutation. Collection refreshes durable ordinary receipts, hybrid markers and consumed ZIPs even when the skill step fails. Skill pack success follows receipt commit. |
| M-P2-16 | `workpack/splitter.py` — `_generation_transaction` and `_publish_verified` use same-directory temporary files, flush, fsync, replace and byte readback for packs, prompts and manifests before latest metadata and SQLite commit. Restore the previous discovery manifest on handled publication or commit failures. |
| M-P2-17 | `extract/readonly.py`, `extract/extractor.py`, `extract/global_masterdb.py` — parse and hash one schema buffer. `pinned_sqlite` hashes the private immutable image used for extraction or EN/optional JP cache reads. Supply those hashes to `compute_global_import_fingerprint`. |

## Design limits

- Host reconstruction checks canonical batch and segment projections, including original and receipt-filtered hybrid membership. Missing slots advance admission without diluting the observed answer count. This cannot establish the precise historical order of arbitrary interleaved sessions. A truncated attempt in a window with at least three observed non-hold attempts blocks verification conservatively.
- Numeric intersection is exact for independent decimal runs. Relaxing repeated backreferences to independent runs can flag a disjoint pair when equality alone proves disjointness.
- Publishing files and committing SQLite are separate operations. Rollback can leave unreferenced generation files. A process crash between manifest replacement and commit can require regeneration. Snapshot pinning needs temporary disk space even with strict sidecar policy.

## Checks performed

- PASS — one `py -3.12 -m py_compile` invocation over all 19 changed Python files, exit 0 on Python 3.12.10. Bytecode was redirected outside the repository.
- PASS — Python 3.12 AST walk of `ops/protocol.py`, exit 0. All 20 imported module references were standard library, with zero relative or `mimi.*` imports.
- Runtime behavior, compatibility, regression gates and protected-file hashes remain **UNVERIFIED**. No Mimi commit, merge or push.

## Test Focus and Remaining Verification

### Real-program checks first

- [ ] Establish read-only baselines for the protected Kyouka DB, Mimi DB and pre-rescue backup. Preserve the live TL tree, local config, GlobalMasterData and jobs. Redirect all writes, including reports, workpacks, glossary cache, jobs and databases, to disposable paths.
- [ ] Run the real CLI through extract, Global import, split, auto-start, worker save and collection with ordinary and skill packs. Exercise agent and hybrid delivery. Inspect actual SQLite status, ledger, receipt targets, markers and archives. Recollect to check idempotence. Run a frozen v1 full and partial fixture through the same host.
- [ ] In disposable jobs forge isolated checkpoints into individually valid duplicate English answers. Cover three distinct eligible sources in a small window inside a larger clean pack, cross-pack and per-pack-only hits, segment switching, receipt skips, holds and truncated attempts. Require no implicated promotion to REVIEWED. Verify clean neighbors, protected translations and decision #2.
- [ ] Exercise a real .NET success and a missing host after ordinary success. Check failure status, ordinary pack accounting and cleanup, unchanged failed skill state and retry.

### Focused regressions and release gates

- [ ] Barrier before publication lock acquisition. Change snapshot, glossary, generation, packet, assignment or skill state independently. Assert no freeze or pointer creation. Include unchanged retry and quota controls.
- [ ] Remove each Kyouka key in turn, add an extra key and vary nulls, types and hashes. Cover success, skipped and error envelopes. Reject bare and stale matchers on fresh dispatch while accepting frozen v1.
- [ ] Fan out raw-different aliases across fields. Test source tampering, effective-key drift, exact representative mismatch, policy off/on, conflicting raw and stripped manual files, ambiguous seeds and v4 reservations.
- [ ] Exercise the audit overlap pair, truly disjoint patterns, Unicode digits, repeated captures, existing verified rules and new candidates. Inject .NET transport failure and timeout.
- [ ] Fail pack, prompt and both manifest writes, readback and SQL commit independently. Verify prior metadata and usable files, then retry. Swap source DB and schema paths during extraction and cache building. Compare stored hashes with consumed images, including optional JP and sidecar rejection.
- [ ] Run scoped Ruff, full pytest, `git diff --check` and protected-input SHA-256 comparisons. Record actual counts, skips, failures and identities. Only after all gates pass, commit Mimi, merge to main, push origin/main and check hosted CI on the resulting SHA.
