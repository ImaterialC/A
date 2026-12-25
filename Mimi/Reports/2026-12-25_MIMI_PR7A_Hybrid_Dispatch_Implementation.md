# Leave-it-to-Mimi — PR 7A Implementation Report & Chores Handoff

**Date:** 2026-12-25  
**Repo / Branch:** `ImaterialC/Leave-it-to-Mimi` — `feat/multi-worker-agent-hybrid-p7a` (branched from `main` @ `ae7246b2507452ebd6cb7073ca658207ec4feddc`)  
**Plan Reference:** `ImaterialC/A@69cc7614` (`Mimi/Plans/2026-12-25_MIMI_PR7_MultiWorker_Agent_Final_Plan.md` Rev 3)  
**Status:** Core coding complete & `py_compile` passed — **uncommitted working tree, ready for Chores Agent testing, review, and merge**.

---

## [HANDOFF: READY FOR TESTING & CHORES]

### Changes
19 source files modified across config, ops, standalone worker protocol, dashboard, CLI, and 5 pre-existing Ruff lint cleanups (plus `tests/test_pr7_multiworker_hybrid.py` added by Chores Agent; zero changes to live `data/mimi.db`, `data/skill_effects/state.json`, or `PriconneRe-TL`):

- **Pre-existing Ruff Blocker Cleanup (5 files — resolved scoped Ruff gate to 0 findings):**
  - `src/mimi/glossary/catalog.py`: removed unused `os` import (`F401`).
  - `src/mimi/glossary/placeholder.py`: renamed unused loop variable `surface` -> `_surface` (`B007`).
  - `src/mimi/workpack/__init__.py`: added `evaluate_v4_avoid_rules` to `__all__` (`F401`).
  - `src/mimi/workpack/binding.py`: removed unused `pathlib.Path` import (`F401`).
  - `src/mimi/workpack/warning_review.py`: sorted imports (`I001`).

- **`config/default_config.json` & `src/mimi/config.py`**
  - Added portable `AgentWaveConfig` (`ops.agent_wave`), `WebSegmentConfig` (`ops.hybrid.web_segment`), and `HybridConfig` (`ops.hybrid`) with strict bounds validation (`hard >= soft`, `max_packs <= 495`, non-empty `lanes` subset of `agent/zip/github`, `"hybrid"` accepted in `pilot_verified_modes` and `auto_batch_packs`).
- **`src/mimi/ops/capacity.py`**
  - Added `partition_bounded_workers(...)` (character-cohort-cohesive partitioning under ordinary/skill/JP-char/byte/pack ceilings) and `partition_nested_hybrid(...)` (`b01..bM` parent Agent batches, each subdivided into disjoint `w01..wN` Web segments with `flatten(bK.segments) == bK.packs`).
- **`src/mimi/ops/protocol.py`** *(strictly Python 3.12 stdlib-only, verified 0 `mimi.*` imports)*
  - Added `HYBRID_RULES`, `HYBRID_SKILL_RULES`, `HYBRID_MIXED_RULES`.
  - Tightened `WINDOW_MAX_WIRE_BYTES` from `9000` to `7500` and updated `BATCH_RULE` / `SKILL_BATCH_RULE` to recover immediately on stdout truncation (`py -3.12 worker.py batch`).
  - Added `wait_seconds=0.0` bounded retry backoff to `lock()` (`0.0` default preserves non-blocking behavior for existing callers).
  - Added `.collected_packs.json` (`COLLECTED_PACKS_FILE`) and per-segment `.worker.counts.<seg>.json` support to `_PROTECTED_JOB_FILES` / `_is_protected_job_file()`.
  - Added `--segment <wXX>` to `worker.py batch`, `step`, `next`, `next-pack` sharing `results/` with full-batch runs while keeping isolated per-segment cache files.
  - Added `active_window` receipt tracking in `.worker.counts*.json` so mid-window `.collected_packs.json` updates (when `w04` is collected via ZIP/GitHub while `b01` is translating a window) cleanly skip collected/concurrently-saved slots during `step` instead of failing with a stale batch token.
  - Extended `check_response()` and `build_return()` to accept `{"id", "clause_en"}` for `clauses_v2` skill packs and assemble `"en"` via `assemble_popup_v2()`.
- **`src/mimi/ops/manifest.py`**
  - Extended `freeze(...)` for `mode == "hybrid"` (storing atomic segments in `manifest["workers"]`, parent batches in `manifest["batches"]`, unified `WORKER_RULES.md` across all 3 lanes, and `segment_id` on each pack inside `bXX/ASSIGNMENT.json`).
  - Added `frozen_batch(directory, batch)`.
- **`src/mimi/ops/agent_job.py`**
  - Reads `job["rules_path"]` instead of hardcoding `README_WORKER.md`.
  - Added `sync_collected_packs(...)` writing `.collected_packs.json` under `.worker.lock` (`wait_seconds=10`).
  - Updated `has_checkpoints(...)` and `reopen(...)` to handle Hybrid `b01..bM/` folders cleanly.
  - Updated `observe(...)` with `worker_ids` scoping, `tolerate_live_writes=True` (3 attempts × `150ms` + `"busy"` skip), `is_hybrid_batches=True` (maps complete packs back to canonical `wXX` `segment_id` with `batch_id`/`lane` provenance), `.worker.lock` running probe, and latest checkpoint mtime.
  - Updated `agents_md(...)`, `prompt(..., segment_id=..., hybrid_mode=..., total_workers=...)`, and `format_handoff(...)` for worker/segment-scoped auto-apply (`--worker <id> --lane agent`) and truncation recovery.
- **`src/mimi/ops/zip_bundle.py` & `src/mimi/ops/github.py`**
  - `zip_bundle.py`: reads `job["rules_path"]`; added `zip_bundle.prompt(...)` with `clauses_v2` `clause_en` note and remote-PR delivery note when GitHub lane is active.
  - `github.py`: added `target_worker_ids` scoping in `Board.observe(...)` (still checking unknown response directories against all run workers); added `clauses_v2` `clause_en` note and optional attached-ZIP hint to `github.prompt(...)`.
- **`src/mimi/ops/collector.py`**
  - Added `batch_assignments(...)`, `expand_worker_filter(...)` (`b01` -> child `w01..w04`), `_merge_hybrid_progress(...)`, and `_resolve_skill_item_en(...)` (`clause_en`-only assembly).
  - Updated `observe(...)` and `collect(...)` for multi-lane Hybrid merging (canonical digest agreement across lanes), per-lane `origin` attribution (`worker_agent`/`worker_zip`/`worker_github`), worker-scoped `verify_pending()`, and syncing `.collected_packs.json` into affected `bXX/` folders after commits.
- **`src/mimi/ops/wizard.py` & `src/mimi/ops/reset.py`**
  - `wizard.py`: added `"hybrid"` to `MODES`, idempotent multi-lane `publish()` (records `published_lanes` incrementally for `--resume` safety), Hybrid-aware `_has_delivered_work()` and `--reopen-hold`.
  - `reset.py`: updated `_WORKER_DIR_RE` to `^[wb]\d{2,}$` so `--scope jobs` cleans both `wXX` and `bXX` folders.
- **`src/mimi/ops/dashboard.py`**
  - Nested Hybrid UI (`b01..bM` expandable parent cards with `Copy Full Batch Agent Prompt` + child `w01..wN` rows with **3 Prompt Buttons: Agent / ZIP / GitHub**), static health summary banner, filter pills (`All`, `Remaining`, `Running`, `Attention / Error`, `Collected`), `Active in bXX Agent` overlap badges, `Collected (via <lane>)` display, and GitHub live-status panel enabled for both `github` and `hybrid` runs with a board.
- **`src/mimi/ops/auto_flow.py` & `src/mimi/cli.py`**
  - `auto_start(...)`: 4 modes (`agent`, `zip`, `github`, `hybrid`), `--workers`, `--batches`, `--lanes`, bounded wave split before `split_workpacks()`, `GITHUB_SAFE_MAX_PACKS = 1800` preflight, unenrolled-GitHub fallback when `require_github_board=False`, and immediate dashboard auto-open on `hybrid` / multi-worker `agent`.
  - `auto_status(...)` / `mimi auto-status [--open]`: refreshes static `worker_dashboard.html` health snapshot without mutating DB.
  - `auto_collect_apply(...)`: `--worker`, `--lane`, `--finalize-partial`, `lock(..., wait_seconds=30)`, keeps multi-worker/Hybrid waves `PARTIAL` until all packs collect (or `--finalize-partial`), gates `materialize_literals()` strictly on `dispatch_closed`.
  - Launcher Option 1 menu reordered to `1. Agent`, `2. GitHub (MCP)`, `3. ZIP`, `4. Hybrid`.

### Design Adjustments / Notes
- **Mid-window `.collected_packs.json` race hardening:** In addition to checking `.collected_packs.json` in `_scan_agent_index()`, `protocol.py` now persists an `active_window` receipt in `.worker.counts*.json` when `batch`/`step` prints a window. If a sibling ZIP/GitHub lane collects a pack (or a concurrent `--segment` Agent saves a slot) between `batch` and `step`, `step` hydrates the original slot mapping, skips the already-collected/already-saved slots cleanly, writes remaining valid slots, and recomputes counts + next window.
- **Uncollected `bXX` segment reporting on scoped collect:** When `--worker` or `--lane` is passed to `auto_collect_apply()`, it runs a best-effort `tolerate_live_writes=True` full-wave `observe()` afterward solely to keep `worker_dashboard.html` accurate across sibling batches.

### Test Focus
1. **Config & partitioning:** `ops.agent_wave` / `ops.hybrid.web_segment` defaults & invalid-bound errors; `partition_nested_hybrid()` exact conservation (`union(bK.segments) == bK.packs`); `reset --scope jobs` recognizes `b01` and `w01`.
2. **Single-folder Hybrid freeze/publish & 3-prompt dashboard:** Only `b01..bM/` created in `agent_jobs_dir`; unified `WORKER_RULES.md` SHA integrity across `bXX/`, `wXX/`, ZIP, and mocked GitHub; 3 prompt buttons & `<details>` in HTML; graceful fallback when GitHub board is unenrolled.
3. **`--segment wXX` + `.collected_packs.json` convergence:** Shared `b01/results/`, isolated `.worker.counts.wXX.json`, full-batch `b01` skips packs collected via ZIP/GitHub, **mid-window race** (pack added to `.collected_packs.json` between `batch` and `step` succeeds and advances with `skipped_collected > 0`).
4. **Incremental collect & zero-drift contract:** `w01`/ZIP -> `PARTIAL` (no `materialize_literals()`), `b01`/Agent -> `RECEIVED` (`materialize_literals()` runs), per-lane `origin` attribution (`worker_agent`/`worker_zip`/`worker_github`), held-pack safety in `PARTIAL`, `--finalize-partial` recovery & close, cross-lane conflict fail-closed, `reopen()` & `has_checkpoints()` on Hybrid `b01/`.
5. **Concurrency & protocol:** `lock(..., wait_seconds=2)` contention retry, `tolerate_live_writes=True` sibling skip, `WINDOW_MAX_WIRE_BYTES == 7500`, zero `mimi.*` imports in `protocol.py`, `clause_en`-only assembly in `check_response()` / `build_return()` / `collector.py`.

### Remaining Chores
- Author `tests/test_pr7_multiworker_hybrid.py` covering the Test Focus items above.
- Run `py -3.12 -m ruff check src tests` and `py -3.12 -m pytest -q` (fix any lint/regression issues).
- Run disposable live-copy smoke against a temp copy of `data/mimi.db` + `data/skill_effects/state.json` (verify `auto-start --mode hybrid`, nested 3-prompt HTML, incremental ZIP + Agent convergence, `reset --scope jobs --dry-run`).
- Commit `feat/multi-worker-agent-hybrid-p7a`, merge to `main`, and push once 100% green.
- **Verified so far:** Scoped Ruff (`py -3.12 -m ruff check --no-cache tests src/mimi/cli.py src/mimi/config.py src/mimi/glossary src/mimi/ops src/mimi/skill src/mimi/workpack`) passed with **0 findings**, `py -3.12 -m py_compile` passed on all modified `.py` files, and AST check confirmed 0 `mimi.*` imports in `src/mimi/ops/protocol.py`.
- **Unverified so far:** Full `pytest -q` and disposable live-copy smoke have **not** been executed yet.
