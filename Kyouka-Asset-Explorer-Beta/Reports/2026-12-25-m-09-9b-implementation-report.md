# M-09.9B Implementation Report — Dataminer Workers & Stage Pool Extraction

Date: 2026-12-25
Worktree: `D:\Kyouka-Asset-Explorer-Beta-m09-9b` (existing local checkout `D:\Kyouka-Asset-Explorer-Beta` untouched on `main` @ `6fb02273`)
Branch: `refactor/m-09-9b-dataminer-workers-pool` (branched from `origin/main` @ `6fb0227350563859001eac72ec48470d5acf41ed`, `v1.0.141`)
Refined Plan: `Kyouka-Asset-Explorer-Beta/Plans/2026-12-25-m-09-9b-dataminer-workers-pool-plan-rev2.md` (`cf07d357`)

## Plan Critiques & Refinements Applied Over `633ebee3`

1. **1 Cohesive Module (`src/dataminer_workers.py`, 485 LOC):** Selected 1 flat module over splitting into `dataminer_workers.py` + `stage_pool.py` so mutable cross-process cancellation globals (`_PROCESS_POOL_CANCEL_EVENT`, `_THREAD_POOL_CANCEL_LOCAL`), `_IN_PROCESS_UNITYPY_LOCK`, `_ORIG_*`, top-level `spawn`-pickleable workers, `_iter_worker_results`, `_StreamingStagePool`, and worker-count policies share one dependency-clean owner with minimal Windows `spawn` import overhead.
2. **Closed Missed Seam #1 (`patch("src.dataminer._conversion_worker_count", ...)`):** `tests/test_dataminer_content_preview.py:640-654` imports `_bundle_inspection_worker_count` and `MAX_BUNDLE_INSPECTION_WORKERS` from `src.dataminer` and patches `src.dataminer._conversion_worker_count` with `object()` as `settings`. Kept `_bundle_inspection_worker_count` as a thin boundary wrapper on `src/dataminer.py` forwarding `conversion_worker_count_fn=_conversion_worker_count` and `max_inspection_workers=MAX_BUNDLE_INSPECTION_WORKERS`.
3. **Closed Missed Seam #2 (Direct `_StreamingStagePool` Contract):** `tests/test_typetree_provider.py:697-710` constructs `_StreamingStagePool(_inspect_bundle_content_worker, max_workers=1, pass_cancel_event=True)` directly without extra kwargs, sets `pool._pool`, and asserts `args[0].__name__ == "_run_thread_convert_worker"` and `acquire_unitypy_lock is True`. Defaulted `unitypy_lock_mode` to `"auto"` (preserving direct-caller auto-detection) while `Dataminer._run_pipeline()` passes `unitypy_lock_mode="always"` (inspect) and `unitypy_lock_mode="asset_bundle"` (convert) so `MagicMock` worker patches never bypass `_IN_PROCESS_UNITYPY_LOCK` and sound/movie jobs stay unblocked.
4. **Generator Wrapper Fidelity:** Wrapped `src.dataminer._iter_worker_results` with `yield from _iter_worker_results_impl(..., cpu_count_fn=available_cpu_count)` so `inspect.isgeneratorfunction` and lazy `available_cpu_count` evaluation remain identical, with `_DEFAULT_ITER_WORKER_RESULTS = _iter_worker_results` preserving `use_patched_iter`.
5. **Clean Import & Mutable-Global Hygiene:** Removed now-unused imports (`multiprocessing`, `ProcessPoolExecutor`, `nullcontext`, `capture_outputs`, `MAX_CONVERSION_WORKERS`, `Sequence`) from `src/dataminer.py`; kept `_PROCESS_POOL_CANCEL_EVENT` and `_THREAD_POOL_CANCEL_LOCAL` private inside `src/dataminer_workers.py` (no split-brain global aliases); annotated compatibility-only re-exports with `# noqa: F401`.

## Sanity Checks Executed (Stop-After-Coding Scope)

All executed inside `D:\Kyouka-Asset-Explorer-Beta-m09-9b`:
- `python -m py_compile src/dataminer_workers.py src/dataminer.py tests/test_dataminer_workers.py` -> **PASS** (`PY_COMPILE_OK`)
- Fresh-process import check (`import src.dataminer_workers, src.dataminer`) -> **PASS** (`UnityPy`, `tkinter`, `src.gui`, `PIL`, `pystray` absent from `sys.modules`)
- Seam-identity (`is` on all 12 direct re-exports), `_DEFAULT_ITER_WORKER_RESULTS is _iter_worker_results`, `inspect.isgeneratorfunction(_iter_worker_results)`, `pickle.loads(pickle.dumps(...))` on all 4 top-level `spawn` functions, `available_cpu_count` & `_conversion_worker_count` patch wrappers, AST forbidden-import check, and zero-JP scan across all 3 touched/new files -> **PASS** (`SEAMS_PICKLE_AST_JP_OK`)
- `git status` confirms ONLY `src/dataminer_workers.py`, `src/dataminer.py` (`+38/-418`), and `tests/test_dataminer_workers.py` are modified/untracked; `D:\Kyouka-Asset-Explorer-Beta` remains untouched on `main`.

**Unverified (deferred to Chores Agent per stop-after-coding rule):** Full and focused `unittest` runs (including Windows `spawn` pool tests), Ruff lint, `compileall`, version/doc sync (`1.0.142`), commit, and push.

## [HANDOFF: READY FOR TESTING & CHORES]

- **Changes:**
  - `src/dataminer_workers.py` (new, 485 lines): `_IN_PROCESS_UNITYPY_LOCK`, `_PROCESS_POOL_CANCEL_EVENT`, `_THREAD_POOL_CANCEL_LOCAL`, `_initialize_process_pool_cancel_event`, `_get_process_pool_cancel_event`, `_inspect_bundle_content_worker`, `_convert_target_worker`, `_convert_file`, `_ORIG_INSPECT_BUNDLE_CONTENT_WORKER`, `_ORIG_CONVERT_TARGET_WORKER`, `_run_thread_convert_worker`, `_iter_worker_results`, `_StreamingStagePool` (with declarative `unitypy_lock_mode="auto"|"none"|"always"|"asset_bundle"`), `MAX_BUNDLE_INSPECTION_WORKERS`, `_conversion_worker_count`, `_bundle_inspection_worker_count`, `_is_external_process_cancelled`.
  - `src/dataminer.py` (modified, `+38/-418` -> 3878 lines): direct re-exports from `.dataminer_workers`, thin boundary wrappers for `_iter_worker_results` (`yield from` + `_DEFAULT_ITER_WORKER_RESULTS`), `_bundle_inspection_worker_count`, `_conversion_worker_count`, explicit `unitypy_lock_mode` on `inspect_pool` / `convert_pool` in `_run_pipeline()`, unused import cleanup.
  - `tests/test_dataminer_workers.py` (new, 388 lines): standalone unit tests for worker policies, boundary monkeypatch seams, `_StreamingStagePool` lifecycle & thread-fallback UnityPy locking vs. unblocked sounds, `_iter_worker_results` cancellation/errors, `_convert_target_worker` 7-tuple vs. 8-tuple `capture_outputs()`, `_is_external_process_cancelled`, re-export identities, `spawn` pickling, AST/subprocess import hygiene, and zero-JP compliance.
- **Test Focus:**
  - All 16 affected regression suites in `D:\Kyouka-Asset-Explorer-Beta-m09-9b`:
    - `tests/test_dataminer_workers.py`
    - `tests/test_pipelined_dataminer.py` (real Windows `spawn` overlap, thread-fallback UnityPy serialization with mocked workers, `BrokenProcessPool`, `OSError`/`RuntimeError` submit containment, 22 `RawCleanup` scenarios)
    - `tests/test_download_reliability.py` (real `spawn` pool cancellation, `AssetBundle.from_local` patch, `available_cpu_count` patch)
    - `tests/test_dataminer_content_preview.py` (`patch("src.dataminer._conversion_worker_count", ...)` with `object()`, `_iter_worker_results`)
    - `tests/test_typetree_provider.py` (direct `_StreamingStagePool(_inspect_bundle_content_worker, ...)` auto lock + `_run_thread_convert_worker` name check)
    - `tests/test_conversion_parallelism.py` (real `spawn` `_iter_worker_results`)
    - `tests/test_worker_policy.py`, `tests/test_process_control.py`, `tests/test_progress_telemetry.py`, `tests/test_bundle_content_filter.py`, `tests/test_download_handoff.py`, `tests/test_dataminer_planners.py`, `tests/test_startup_splash.py`, `tests/test_inventory_scan_integrity.py`, `tests/test_metadata_asset_links.py`, `tests/test_preset_capabilities_and_ui.py`
- **Remaining Chores:**
  1. Run focused 16-suite `unittest` sweep + full `unittest` discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`) in `D:\Kyouka-Asset-Explorer-Beta-m09-9b`.
  2. Run Ruff lint (`0` findings on `src/dataminer_workers.py` and `tests/test_dataminer_workers.py`; `0` `F401`/`F821`/`F841` on `src/dataminer.py`), `python -m compileall -q src tests`, and zero-JP check.
  3. Update `docs/ledger/DOWNLOAD_PIPELINE.md` (and owning M-09 status docs if appropriate), recalculate version from live `origin/main` and bump `1.0.141 -> 1.0.142` in `src/__init__.py`, `README.md`, and `LEDGER.md`.
  4. Commit and push branch `refactor/m-09-9b-dataminer-workers-pool`, publish verification report to `ImaterialC/A`.
  5. **Worktree cleanup after PR push/merge:** Remove the temporary sibling worktree once the branch is pushed/merged (`git -C D:\Kyouka-Asset-Explorer-Beta worktree remove D:\Kyouka-Asset-Explorer-Beta-m09-9b` and prune/delete merged local branch if desired).
