# Leave-it-to-Mimi — PR 9 Implementation Report (Ready for Testing & Chores)

**Date:** 2026-12-26  
**Branch:** `feat/full-backlog-dispatch-p9` (branched from `main` @ `35655eefda7f706348ffa67d0ec37c3a2f882508`)  
**Plan Reference:** [2026-12-26_MIMI_PR9_Full_Backlog_Dispatch_And_Budget_Cleanup_Plan.md](https://github.com/ImaterialC/A/blob/bb7375428aa90586f6a987a839dc4009a26d3b49/Mimi/Plans/2026-12-26_MIMI_PR9_Full_Backlog_Dispatch_And_Budget_Cleanup_Plan.md)  
**Verification Performed:** One-shot `py_compile` + JSON parse check across all 19 modified/new files (`SYNTAX_OK`). Full `pytest`, `ruff`, and disposable live-copy smoke are **UNVERIFIED** (handed off to Chores Agent).

---

## [HANDOFF: READY FOR TESTING & CHORES]

### Changes
- **`config/default_config.json`, `src/mimi/config.py`**:
  - `AgentWaveConfig`: `workers_per_wave: None`, `soft_ordinary_entries: 2000`, `hard_ordinary_entries: 2400`, `max_skill_groups: 300`, `skill_only_max_groups: 320`, `max_jp_chars: None`, `max_packet_bytes: None`.
  - `HybridConfig` / `WebSegmentConfig`: `batches_per_wave: None`, `web_segment.max_jp_chars: 60000`, `web_segment.max_packet_bytes: None`, `max_packs: 40`.
  - Added `_require_optional_int_setting()` preserving backward compatibility with integer overrides in `local_config.json`.
- **`src/mimi/ops/capacity.py`**:
  - `partition_bounded_workers()`: supports `max_jp_chars=None` and `max_packet_bytes=None`.
  - `partition_nested_hybrid()`: fixed `--unlimited` bug (`max_batches=None` now partitions 100% of packs instead of substituting `hybrid_cfg.batches_per_wave`).
  - Added `partition_even_workers(packs, worker_count)` for opt-in `agent --workers N`.
- **`src/mimi/ops/protocol.py` (zero `mimi.*` imports preserved)**:
  - Fixed 97× `VirtualAlloc` over-allocation in `read()` and `_read_child()` (`min(before.st_size + 1, limit + 1)`).
  - Guarded surrogate re-encode in `decode()` with `if b"\\u" in raw or b"\\U" in raw:`.
  - Added `atomic(path, raw, *, sync=True)`.
  - Eliminated duplicate `checkpoint_name_for()` loop in `_scan_agent_index()`.
- **`src/mimi/ops/manifest.py`, `src/mimi/ops/agent_job.py`, `src/mimi/ops/zip_bundle.py`, `src/mimi/ops/wizard.py`, `src/mimi/ops/collector.py`**:
  - Bulk immutable payload files use `atomic(..., sync=False)` while all commit-barrier/control files (`manifest.json`, `state.json`, `.mimi.db.ops.json`, `ASSIGNMENT.json`, `worker_dashboard.html`, checkpoints, `.collected_packs.json`) keep `sync=True`.
  - Fixed `zip_bundle.read_member()` (`source.read(info.file_size + 1)`).
  - Added `manifest.frozen_worker_header()` / `manifest.frozen_batch_header()` and wired `wizard.publish()` to use header-only verification.
  - Scoped `collector.assignments()`, `collector.batch_assignments()`, `collector.observe()`, and `collector.collect()` to load only targeted batches/segments/active lanes.
  - Updated `agent_job.format_handoff()` for concise range summaries on 6+ batches.
- **`src/mimi/ops/auto_flow.py`, `src/mimi/cli.py`**:
  - Removed dead constants/helpers (`DEFAULT_AUTO_BATCH_PACKS`, `_auto_batch_limit`, `AGENT_AUTO_*`, `AGENT_JOB_*`, `_trim_packs_to_budget`, `_select_agent_ordinary_packs`).
  - Separated modes cleanly: `agent` = 1 unbounded job `w01` (100% backlog, opt-in `--workers N` via `partition_even_workers`); `hybrid` = 100% backlog across `b01..bM` & `w01..wN` (`batches_per_wave: None`, removed bogus `max_packs_per_batch=495`); `zip` = 100% backlog via `partition_bounded_workers(..., web_segment)`; `github` = bounded cleanly by `_exceeds_github_board_limit()` (`<= 1,800` packs, `<= 3,000` publish files, `<= 4,000` walk files).
  - Deferred `github.Board.verify()` in Hybrid until after partitioning; auto-skips ONLY `github` lane with warning when `require_github_board=False`, fails closed when `require_github_board=True` or `lanes=["github"]`.
  - Fixed `auto_collect_apply()`: `want_partial = finalize_partial` and `tolerate_live_writes = (worker_id is None and not finalize_partial)` so mid-run Option 2 never prematurely closes unbounded `w01`; included `bool(receipts)` and `not col_res["cleanup_pending"]` in the `finalize_partial` close check so `--finalize-partial` cleanly closes a `PARTIAL` dispatch whose packs were already collected in an earlier mid-run call; scoped collects refresh dashboard via `health.inspect_dispatch_health()`.
- **`src/mimi/ops/health.py`, `src/mimi/ops/dashboard.py`**:
  - Added 4 bounded, thread-safe, stat-invalidated caches bypassed on `deep=True` / `?deep=1`: `_INPUT_HASH_CACHE`, `_CHECKPOINT_CACHE`, `_MANIFEST_CACHE`, `_DB_HEALTH_CACHE` (SQLite change-counter + WAL salts + skill state stat).
  - Added `inspect_dispatch_health_with_context()` shared with `dashboard.render_live_html()`.
  - Added `#search-filter`, `collapseByDefault` (`> 6` batches) + `Expand/Collapse All Segments` toggle, live `ref.promptNodes` hiding on `collected` in `applyHealth()`, and `Shift+Click` `?deep=1`.
- **`docs/USAGE_GUIDE.md`, `docs/README.md`, `docs/ledger/SYSTEM_LEDGER.md`**: Synced docs with PR 9 defaults.
- **`tests/test_pr6a_worker_protocol.py`, `tests/test_worker_protocol_v2.py`, `tests/test_pr9_full_backlog_dispatch.py`**: Migrated 2 legacy helper tests and added full PR 9 regression suite.

### Test Focus
1. Config defaults (`None` wave caps, `2000/2400/300` parent batches, `60000` Web segment `max_jp_chars`) + backward compatibility with integer overrides in `local_config.json`.
2. `partition_nested_hybrid(..., max_batches=None)` returning all batches even when `batches_per_wave` is set; `partition_even_workers` 100% pack conservation.
3. Single unbounded `agent` job `w01` + mid-run `auto_collect_apply()` keeping `w01` OPEN (`PARTIAL`) until `all_done` or `--finalize-partial`.
4. Full-backlog `hybrid` & `zip` dispatch, GitHub `1,800`-pack / `3,000`-publish / `4,000`-walk auto-skip vs fail-closed, and scoped `--worker b01 --lane agent` collect loading only `b01`.
5. 4-tier `health.py` caches (warm speedup, immediate tamper invalidation, `?deep=1` bypass) + `dashboard.py` scalable UX.
6. Disposable temp-copy live-DB smoke (`mode="agent"` and `mode="hybrid"`) proving live `data/mimi.db`, `data/skill_effects/state.json`, `master_cdb_derived.db`, and `PriconneRe-TL` remain SHA-256 unchanged.

### Remaining Chores
- Run `ruff check` on all modified/new files (0 findings).
- Run full `py -3.12 -m pytest -q` (100% PASS).
- Run disposable live-copy smoke check (strictly read-only on live data).
- Verify git hygiene (no untracked temp files, clean diff).
- If all gates PASS: commit on `feat/full-backlog-dispatch-p9`, merge into `main`, push `main` to `origin`, and clean up merged branch `feat/full-backlog-dispatch-p9`.
