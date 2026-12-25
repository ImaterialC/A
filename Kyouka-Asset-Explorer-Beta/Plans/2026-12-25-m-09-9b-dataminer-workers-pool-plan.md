# Kyouka M-09.9B — Detailed Implementation Plan: Dataminer Workers & Stage Pool Lifecycle Extraction (Final Batch of M-09)

Date: 2026-12-25
From: Lead Web AI
To: Smart Agent (Senior AI Peer) & Chores Agent
Status: **Ready for Smart Agent execution & peer critique** — Smart Agent is explicitly invited to develop, improvise, simplify, or push back on any module split, helper signature, or re-export seam below after inspecting live `src/dataminer.py` and `tests/`.
Target Version: `1.0.142` (recalculate from live `origin/main` at Chores promotion; do not bump during Smart Agent coding pass)

## 1. Baseline & Authoritative References

- **Target Repo & Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta`, `origin/main` @ `6fb0227350563859001eac72ec48470d5acf41ed` (`v1.0.141`, PR #196 merged, 0 open PRs).
- **Consolidated M-09 Plan:** `ImaterialC/A` `Kyouka-Asset-Explorer-Beta/Plans/2026-12-25-m-09-consolidated-completion-plan.md` (`440c522c`, consolidates blueprint PRs 25–26 into **`M-09.9B` — the FINAL decomposition batch of `M-09`**).
- **M-09 Blueprint & Agreed Exit Gate:** `ImaterialC/A` `Kyouka-Asset-Explorer-Beta/Reports/2026-12-20-m-09-decomposition-plan.md` (`9abf6cb6`):
  - *Dataminer exit criterion:* "Local job preparation, retry planning and worker execution have distinct owners. Verify cancellation under load, failure retention, raw file safety and parent-only commits. The scheduler can stay in place when it keeps these operations coordinated."
- **Preceding `M-09.9A` Template:** `src/failed_task_store.py`, `src/local_convert_planner.py`, `src/retry_planner.py`, and `tests/test_dataminer_planners.py` (`6fb02273`).

## 2. Objective & Strict Scope Boundary

Extract the **top-level worker execution functions** and **stage pool / batch worker lifecycle** out of `src/dataminer.py` into clean flat module(s) under `src/`, completing the `M-09` Dataminer decomposition gate while keeping the 3-stage coordinating scheduler, parent-only SQLite/index commits, terminal `RawCleanup` verification, and public API intact inside `src/dataminer.py`:

1. **Worker Execution (`src/dataminer_workers.py`):** Owns top-level pickleable inspection and conversion workers plus thread/process cancellation state and helper predicates:
   - `_IN_PROCESS_UNITYPY_LOCK`, `_PROCESS_POOL_CANCEL_EVENT`, `_THREAD_POOL_CANCEL_LOCAL`
   - `_initialize_process_pool_cancel_event`, `_get_process_pool_cancel_event`
   - `_inspect_bundle_content_worker` (plain metadata return only — parent process owns all SQLite/index writes)
   - `_convert_target_worker` & `_convert_file` (including Stage 4 `capture_outputs()` 8-tuple `written_outputs` tracking, `AssetBundle.release()` in `finally`, and `SoundFile`/`MovieFile` `cancel_event` forwarding)
   - `_ORIG_INSPECT_BUNDLE_CONTENT_WORKER`, `_ORIG_CONVERT_TARGET_WORKER`
   - `_run_thread_convert_worker`, `_is_external_process_cancelled`
2. **Pool Lifecycle & Worker Policy (`src/stage_pool.py`, or co-located cleanly inside `src/dataminer_workers.py` if one cohesive module is cleaner):**
   - Worker-count policies (`_conversion_worker_count`, `_inspection_worker_count` — verify exact helper names in live `src/dataminer.py`)
   - `_iter_worker_results` (bounded batch execution with single-worker direct path and `spawn` `ProcessPoolExecutor` + shared `process_cancel_event`)
   - `_StreamingStagePool` (lazy `ProcessPoolExecutor` / `ThreadPoolExecutor` creation, `signal_cancel()`, `submit()` with thread-fallback UnityPy lock serialization, and `shutdown()`)

**Explicitly Out of Scope for M-09.9B:**
- Rewriting or extracting the 3-stage coordinating loop inside `Dataminer._run_pipeline()`, `_handle_download_result()`, parent-only `AssetInventory` / `BundleContentIndex` commits, `RawCleanup.remove_verified()`, `write_cdb_provenance_report()`, or `Dataminer.convert_local_files()` / `retry_failed()` orchestration (explicitly kept in `src/dataminer.py` per the agreed blueprint exit gate).
- Any edits to `src/gui.py`, `src/ui/*`, `src/raw_cleanup.py`, `src/process_control.py`, `src/asset_bundle.py`, `src/db_updater.py`, `src/delta_update.py`, `src/downloader.py`, `src/failed_task_store.py`, `src/local_convert_planner.py`, or `src/retry_planner.py`.
- Any behavior change, new feature, or fixing the separate pre-existing `src/db_updater.py` Windows extended-path SQLite URI bug (keep M-09 strictly behavior-preserving).

## 3. Verified Subtle Hazards & Monkeypatch Seams (CRITICAL — Audit Against Live `src/dataminer.py`)

These four seams are verified directly from existing tests and MUST remain 100% intact:

### Hazard 1: `patch("src.dataminer._inspect_bundle_content_worker", ...)` + Thread-Fallback UnityPy Serialization
- In `tests/test_pipelined_dataminer.py::test_thread_fallback_serializes_in_process_unitypy_across_inspect_and_convert`:
  - The test patches `src.dataminer._inspect_bundle_content_worker` and `src.dataminer._convert_target_worker` with `side_effect=instrumented_*` (replacing them with `MagicMock` objects on `src.dataminer`), sets `Config.disable_multiprocessing = True`, and asserts `max_active_unitypy == 1` across concurrent Stage 2 inspect + Stage 3 bundle convert calls while `sound` conversions are NOT blocked by the UnityPy lock!
  - Previously, `_StreamingStagePool.submit()` checked `self._worker_fn is _inspect_bundle_content_worker` against `src.dataminer`'s module global (which was the patched `MagicMock`).
  - **Trap if moved naively:** If `_StreamingStagePool` moves to another module and compares `self._worker_fn` against that new module's unpatched global `_inspect_bundle_content_worker`, then `MagicMock is <real fn>` evaluates to `False`, the UnityPy lock is NOT acquired, and `max_active_unitypy` can exceed `1`!
  - **Clean design:** Make UnityPy serialization declarative on `_StreamingStagePool` (e.g., `unitypy_lock_mode: Literal["none", "always", "asset_bundle"] = "none"` or `needs_unitypy_lock: Callable[[Any], bool] | None = None`, while keeping backward-compatible default behavior when omitted so direct `_StreamingStagePool(_inspect_bundle_content_worker, ...)` callers still serialize automatically). Then `_run_pipeline()` explicitly passes `unitypy_lock_mode="always"` for `inspect_pool` and `unitypy_lock_mode="asset_bundle"` for `convert_pool` — making it completely immune to mock identity drift AND cleaner than inspecting function globals!

### Hazard 2: `patch("src.dataminer.available_cpu_count", ...)`
- Multiple tests in `tests/test_download_reliability.py` and `tests/test_worker_policy.py` patch `src.dataminer.available_cpu_count` before calling `_conversion_worker_count(...)`, `_iter_worker_results(...)`, or `Dataminer._run_pipeline(...)`.
- **Trap if moved naively:** If `_conversion_worker_count` or `_iter_worker_results` imports `available_cpu_count` directly into a new module and calls its own module global, `patch("src.dataminer.available_cpu_count", ...)` will be bypassed!
- **Clean design:** Accept an optional `cpu_count_fn: Callable[[], int] = available_cpu_count` parameter in the extracted worker-policy / `_iter_worker_results` helpers, and keep thin boundary wrappers on `src/dataminer.py` (just like `M-09.9A`'s `runtime_state_path` boundary!) that forward `cpu_count_fn=available_cpu_count` from `src.dataminer`'s global namespace. Also verify `use_patched_iter` detection in `_run_pipeline()` still recognizes when a test patches `src.dataminer._iter_worker_results`!

### Hazard 3: Windows `spawn` Pickling & Direct Re-Exports on `src/dataminer.py`
- `ProcessPoolExecutor(mp_context=multiprocessing.get_context("spawn"))` pickles worker functions and pool initializers by `(module_name, qualname)`.
- `_inspect_bundle_content_worker`, `_convert_target_worker`, `_convert_file`, and `_initialize_process_pool_cancel_event` MUST be top-level `def` functions in their owning module (never closures, lambdas, or `functools.partial`), and `src/dataminer.py` MUST re-export them directly so:
  - `from src.dataminer import _StreamingStagePool, _convert_target_worker, _inspect_bundle_content_worker, _iter_worker_results, _conversion_worker_count, _get_process_pool_cancel_event` continues working seamlessly.
  - `tests/test_pipelined_dataminer.py::test_streaming_overlap_starts_conversion_before_next_download_finishes` (real `spawn` `ProcessPoolExecutor` with `_spawn_probe_convert_worker` calling `_convert_target_worker`) and `tests/test_download_reliability.py::test_cancel_stops_already_running_converter_processes_in_pool` (real `spawn` pool with `_worker_run_cancellable_converter` calling `_get_process_pool_cancel_event()`) continue passing on Windows and Ubuntu!
  - Note: Check `tests/test_pipelined_dataminer.py::test_submit_oserror_and_runtime_error_contained_in_stage2_and_stage3` — it patches `src.dataminer._StreamingStagePool` and inspects `worker_fn is _inspect_bundle_content_worker`, and `test_cleanup_requires_fresh_verified_outputs_and_a_clean_terminal_run` patches `src.dataminer._StreamingStagePool.shutdown`! Re-exporting `_StreamingStagePool` directly (the actual class, not a wrapper subclass) preserves `patch.object(_StreamingStagePool, "shutdown", ...)` and `patch("src.dataminer._StreamingStagePool", ...)` cleanly.

### Hazard 4: Zero-Eager-UnityPy & Zero-UI Import Hygiene
- `tests/test_startup_splash.py::test_startup_imports_do_not_eagerly_load_unitypy` verifies importing `src.dataminer` / `src.gui` does NOT eagerly load `UnityPy`.
- Extracted worker/pool module(s) MUST NOT eagerly import `UnityPy`, `tkinter`, `src.gui`, `PIL`, or `pystray` at module import time (keep any `UnityPy` use strictly inside `AssetBundle` / lazy call paths as today).
- Strict zero-JP compliance across all touched/new source and test files.

## 4. Open Design Choices & Critique Space for Smart Agent (Senior AI)

Evaluate live `src/dataminer.py` and existing tests critically—push back or refine any of the following if live code shows a cleaner design:

1. **1 Module vs. 2 Modules:**
   - Option A (1 flat module): `src/dataminer_workers.py` owning both the top-level workers (`_inspect_bundle_content_worker`, `_convert_target_worker`, `_convert_file`), cancellation helpers, worker-count policy, `_iter_worker_results`, and `_StreamingStagePool`. Because `_run_thread_convert_worker`, `_iter_worker_results`, and `_StreamingStagePool` all share `_IN_PROCESS_UNITYPY_LOCK`, `_PROCESS_POOL_CANCEL_EVENT`, `_THREAD_POOL_CANCEL_LOCAL`, `_ORIG_*`, and `_initialize_process_pool_cancel_event`, keeping them in **one cohesive module** avoids splitting tightly coupled cross-process cancellation globals across two files!
   - Option B (2 flat modules): `src/dataminer_workers.py` (workers + cancellation globals) and `src/stage_pool.py` (pool lifecycle + `_iter_worker_results` + worker counts).
   - Pick whichever gives the cleanest dependency graph and pickling behavior under Windows `spawn`.
2. **Checking `use_patched_iter` & `_ORIG_*` references in live `src/dataminer.py`:** Audit exact lines of `_run_pipeline()`, `convert_local_files()`, and `retry_failed()` where `_iter_worker_results`, `_convert_target_worker`, `_inspect_bundle_content_worker`, and `_StreamingStagePool` are called or checked for patching.
3. **Any remaining small worker/pool helpers in `src/dataminer.py`:** Check whether helpers like `_inspection_worker_count` or `_is_external_process_cancelled` live right next to `_StreamingStagePool` and belong cleanly in the extracted module.

## 5. Mandatory Verification & Test Plan

1. **Lean focused direct tests (`tests/test_dataminer_workers.py`):**
   - Direct tests for worker-count calculation (respecting `cpu_count_fn`, caps, `disable_multiprocessing`), `_StreamingStagePool` lazy creation / `signal_cancel()` / thread-fallback UnityPy serialization vs. non-blocking sound jobs / `shutdown()` idempotency, `_iter_worker_results` single-worker cancellation and exception yielding, `_convert_target_worker` 7-tuple vs. 8-tuple `capture_outputs()` behavior, `Dataminer` re-export seam identities (`is`), and AST zero-JP / zero-`tkinter` / zero-`src.gui` / zero-`UnityPy` hygiene.
2. **Existing regression suites that MUST remain 100% green without weakening assertions:**
   - `tests/test_pipelined_dataminer.py` (3-stage streaming overlap with real `spawn`, `BrokenProcessPool`, `OSError`/`RuntimeError` submit containment, thread-fallback UnityPy lock serialization, `RawCleanup` 22 scenarios)
   - `tests/test_download_reliability.py` (real `spawn` pool cancellation, 3-process queue lock, conversion staging)
   - `tests/test_worker_policy.py`
   - `tests/test_process_control.py`
   - `tests/test_progress_telemetry.py`
   - `tests/test_bundle_content_filter.py`
   - `tests/test_download_handoff.py`
   - `tests/test_dataminer_planners.py`
   - `tests/test_startup_splash.py` (no eager `UnityPy` import on startup!)

## 6. Execution Split (Quota-First Contract)

- **Phase 1 — Smart Agent (Tier 4, Core Engineering):**
  - Fetch `origin/main` and create clean worktree/branch `refactor/m-09-9b-dataminer-workers-pool` from `6fb0227350563859001eac72ec48470d5acf41ed` (`v1.0.141`).
  - Inspect live `src/dataminer.py` and existing tests against Sections 3–4, refine/push back on any seam as warranted, implement the extraction + lean standalone `tests/test_dataminer_workers.py`.
  - Stop right after `py_compile` / AST / fresh-process import (no eager `UnityPy`/`tkinter`/`src.gui`) / seam-identity / zero-JP sanity checks (do NOT run full test sweeps, Ruff loops, `1.0.142` version/doc sync, commit, or push).
  - Publish implementation report to `ImaterialC/A/Kyouka-Asset-Explorer-Beta/Reports/2026-12-25-m-09-9b-implementation-report.md`.
- **Phase 2 — Chores Agent (Tier 3):**
  - Run all focused suites (including real Windows `spawn` pool tests and `test_startup_splash.py`), Ruff (0 findings on new files; 0 `F401`/`F821`/`F841` on `src/dataminer.py`), zero-JP scan, `compileall`, `UnityPy`/`src.gui`/assets import checks, and full unittest discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`).
  - Update `docs/ledger/DOWNLOAD_PIPELINE.md` (and `ROADMAP.md` / `IMPLEMENTATION_STATUS.md` if appropriate to mark `M-09` complete), bump `1.0.141 -> 1.0.142` (`src/__init__.py`, `README.md`, `LEDGER.md`), commit & push branch, and publish verification report to `ImaterialC/A`.
- **Phase 3 — Lead Web AI (Tier 1):**
  - Open PR, audit exact head + Windows/Ubuntu CI, squash-merge, formally close **`M-09`** on Issue `#170`, and advance to the next priority (either the focused `src/db_updater.py` Windows extended-path SQLite URI bugfix PR or **`M-08` All-in-One Atlas Utility**).
