# Kyouka M-09.9B — Peer Critique & Refined Implementation Plan (Rev 2)

Date: 2026-12-25
Baseline: `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `6fb0227350563859001eac72ec48470d5acf41ed` (`v1.0.141`)
Supersedes / Refines: `Kyouka-Asset-Explorer-Beta/Plans/2026-12-25-m-09-9b-dataminer-workers-pool-plan.md` (`633ebee3`)
Status: **Ready for Owner Approval (Plan Mode — no source edits performed yet)**

## 1. Peer Critique & Missed Gaps Found Against Live Source/Tests

Auditing Plan `633ebee3` against live `src/dataminer.py` and **all 123 `patch("src.dataminer.*")` occurrences across `tests/`** surfaced **6 concrete gaps/traps**:

1. **CRITICAL — Missed Seam #1 (`patch("src.dataminer._conversion_worker_count", ...)`):**
   - Plan `633ebee3` misnamed `_bundle_inspection_worker_count` as `_inspection_worker_count` and omitted `tests/test_dataminer_content_preview.py` (L640–654) from its inspection/regression lists.
   - That test imports `MAX_BUNDLE_INSPECTION_WORKERS` and `_bundle_inspection_worker_count` from `src.dataminer`, patches `src.dataminer._conversion_worker_count`, and passes `object()` as `settings`.
   - Direct re-export of `_bundle_inspection_worker_count` would bypass the patch and crash with `AttributeError`.
   - **Resolution:** Add optional `conversion_worker_count_fn` and `max_inspection_workers` parameters in `src/dataminer_workers.py::_bundle_inspection_worker_count`, and keep a thin boundary wrapper on `src/dataminer.py` forwarding `conversion_worker_count_fn=_conversion_worker_count` and `max_inspection_workers=MAX_BUNDLE_INSPECTION_WORKERS`.

2. **CRITICAL — Missed Seam #2 (Direct `_StreamingStagePool` Contract in `tests/test_typetree_provider.py`):**
   - Plan `633ebee3` omitted `tests/test_typetree_provider.py` (L697–710), which constructs `_StreamingStagePool(_inspect_bundle_content_worker, max_workers=1, pass_cancel_event=True)` without any new kwarg, directly sets `pool._pool = fake_executor`, calls `pool.submit(...)`, and asserts `args[0].__name__ == "_run_thread_convert_worker"` and `kwargs.get("acquire_unitypy_lock") is True`.
   - **Resolution:** Default `unitypy_lock_mode: Literal["auto", "none", "always", "asset_bundle"] = "auto"` (NOT `"none"`), preserve `self._pool`, `_run_thread_convert_worker`, and `acquire_unitypy_lock`, and explicitly pass `unitypy_lock_mode="always"` (Stage 2 inspect) and `unitypy_lock_mode="asset_bundle"` (Stage 3 convert) in `Dataminer._run_pipeline()`.

3. **Subtle Generator Contract on `_iter_worker_results`:**
   - The thin boundary wrapper on `src/dataminer.py` should use `yield from _iter_worker_results_impl(..., cpu_count_fn=available_cpu_count)` rather than `return ...`, preserving both `inspect.isgeneratorfunction(src.dataminer._iter_worker_results) == True` and original lazy evaluation of `available_cpu_count` on first iteration.
   - Keep `_DEFAULT_ITER_WORKER_RESULTS = _iter_worker_results` directly below the wrapper so `use_patched_iter = _iter_worker_results is not _DEFAULT_ITER_WORKER_RESULTS` remains exact.

4. **Module Granularity Verdict (1 Cohesive Module) & Mutable Global Hygiene:**
   - **Choose 1 cohesive flat module `src/dataminer_workers.py` (~450 LOC)** over splitting into `src/dataminer_workers.py` + `src/stage_pool.py`: avoids coupling 7 private symbols across two modules, avoids split-brain mutable globals, and keeps Windows `spawn` child imports minimal.
   - Keep `_PROCESS_POOL_CANCEL_EVENT` and `_THREAD_POOL_CANCEL_LOCAL` private inside `src/dataminer_workers.py` (never re-exported as globals on `src/dataminer.py`, where reassignment would cause stale aliases); expose `_initialize_process_pool_cancel_event` and `_get_process_pool_cancel_event` directly so all callers share `src.dataminer_workers.__dict__`.

5. **Exact `src/dataminer.py` Import & Ruff `F401` Hygiene:**
   - Remove now-unused imports from `src/dataminer.py`: `multiprocessing`, `ProcessPoolExecutor`, `nullcontext`, `capture_outputs`, `MAX_CONVERSION_WORKERS`.
   - Retain still-used imports in `src/dataminer.py`: `BrokenProcessPool`, `ExternalProcessCancelledError`, `available_cpu_count`, `AssetBundle` (shared class — preserves `patch("src.dataminer.AssetBundle.from_local", ...)` in `tests/test_download_reliability.py:1118`), and `inspect` (`_download_accepts_target_id`, which stays in `src/dataminer.py` as Stage 1 download plumbing).
   - Annotate compatibility-only re-exports (`_IN_PROCESS_UNITYPY_LOCK`, `_initialize_process_pool_cancel_event`, `_get_process_pool_cancel_event`, `_convert_file`, `_ORIG_INSPECT_BUNDLE_CONTENT_WORKER`, `_ORIG_CONVERT_TARGET_WORKER`, `_run_thread_convert_worker`) with `# noqa: F401`.

6. **6 Missing Regression Suites + Worktree Isolation + 5-Module Import Hygiene:**
   - Add 6 omitted test suites that directly import/patch extracted symbols to Chores Agent's focused verification list:
     `tests/test_dataminer_content_preview.py`, `tests/test_typetree_provider.py`, `tests/test_conversion_parallelism.py`, `tests/test_inventory_scan_integrity.py`, `tests/test_metadata_asset_links.py`, `tests/test_preset_capabilities_and_ui.py`.
   - Use sibling worktree `D:\Kyouka-Asset-Explorer-Beta-m09-9b` on branch `refactor/m-09-9b-dataminer-workers-pool` from `6fb0227350563859001eac72ec48470d5acf41ed` so `D:\Kyouka-Asset-Explorer-Beta` stays untouched.
   - Verify AST + fresh-subprocess import hygiene for all 5 forbidden eager modules: `UnityPy`, `tkinter`, `src.gui`, `PIL`, and `pystray`.

## 2. Target Architecture & Seam Ownership

| Symbol | Owner | `src/dataminer.py` Surface |
|---|---|---|
| `_IN_PROCESS_UNITYPY_LOCK` | `src/dataminer_workers.py` | Direct re-export (`# noqa: F401`) |
| `_PROCESS_POOL_CANCEL_EVENT`, `_THREAD_POOL_CANCEL_LOCAL` | `src/dataminer_workers.py` | Internal to `src/dataminer_workers.py` |
| `_initialize_process_pool_cancel_event`, `_get_process_pool_cancel_event` | `src/dataminer_workers.py` | Direct re-export (`# noqa: F401`) |
| `_inspect_bundle_content_worker`, `_convert_target_worker` | `src/dataminer_workers.py` | Direct re-export |
| `_convert_file`, `_ORIG_INSPECT_BUNDLE_CONTENT_WORKER`, `_ORIG_CONVERT_TARGET_WORKER`, `_run_thread_convert_worker` | `src/dataminer_workers.py` | Direct re-export (`# noqa: F401`) |
| `_StreamingStagePool` | `src/dataminer_workers.py` | Direct re-export (exact class, `unitypy_lock_mode="auto"` default) |
| `MAX_BUNDLE_INSPECTION_WORKERS`, `_is_external_process_cancelled` | `src/dataminer_workers.py` | Direct re-export |
| `_conversion_worker_count` | `src/dataminer_workers.py` | Thin wrapper forwarding `cpu_count_fn=available_cpu_count` |
| `_bundle_inspection_worker_count` | `src/dataminer_workers.py` | Thin wrapper forwarding `conversion_worker_count_fn=_conversion_worker_count`, `max_inspection_workers=MAX_BUNDLE_INSPECTION_WORKERS` |
| `_iter_worker_results` (+ `_DEFAULT_ITER_WORKER_RESULTS`) | `src/dataminer_workers.py` | Thin `yield from` wrapper forwarding `cpu_count_fn=available_cpu_count` |

## 3. Execution & Handoff Contract

- **Files touched (Phase 1 — Smart Agent):** ONLY `src/dataminer_workers.py` (new), `src/dataminer.py` (modified), `tests/test_dataminer_workers.py` (new) inside sibling worktree `D:\Kyouka-Asset-Explorer-Beta-m09-9b`.
- **Phase 1 stop-after-coding checks:** `py_compile`, fresh-process import hygiene (all 5 forbidden modules), seam-identity / pickling / generator / boundary-wrapper checks, AST + zero-JP scan, and handoff report published to `Kyouka-Asset-Explorer-Beta/Reports/2026-12-25-m-09-9b-implementation-report.md`.
- **Phase 2 (Chores Agent):** Full 16-file focused sweep (including Windows `spawn` tests), full unittest discovery, Ruff lint, `compileall`, `docs/ledger/DOWNLOAD_PIPELINE.md` & `1.0.142` version bump (`src/__init__.py`, `README.md`, `LEDGER.md`), commit, and push.
