# Kyouka M-09.9A — Implementation & Handoff Report

- **Date:** 2026-12-25
- **Worktree / Branch:** `D:\Kyouka-Asset-Explorer-Beta-m09-9a` on `refactor/m-09-9a-dataminer-prep-retry-store` (branched cleanly from `origin/main` @ `8483ee68112a36f24abc4d7b301a3bc6cf303053`, `v1.0.140`; primary checkout `D:\Kyouka-Asset-Explorer-Beta` left untouched)
- **Plan Reference:** `Plans/2026-12-25-m-09-9a-dataminer-prep-retry-store-plan.md` (`4376c5b5`)
- **Status:** Core extraction + lean standalone tests implemented; stopped after `py_compile`, AST, import, seam-identity, and zero-JP sanity checks (no test suites, Ruff, version bump, doc sync, commit, or push executed).

## Plan Evaluation & Design Refinements

1. **3 Flat Modules Selected Over 2 Modules:**
   - Chose Option A (`src/failed_task_store.py`, `src/local_convert_planner.py`, `src/retry_planner.py`) over combining failure store and retry planning into one module.
   - **Why:** `src/failed_task_store.py` stays a pure persistence leaf (stdlib + `BundleContentProfile`, zero runtime imports of `AssetBundle`/`CdbFile`/`SoundFile`/`MovieFile`/`RuntimeSettings`/`progress_telemetry`), which keeps Windows `spawn` import overhead minimal and enforces a clean architectural boundary between the **11-field persisted failure identity** (defaults missing `asset_content_profile` to `"all"`) and the **6-field retry pairing key / retry scope** (defaults missing `asset_content_profile` to `active_settings.asset_content_profile`).
2. **Eliminated Duplicate Re-construction & Inline Kind Mapping:**
   - Extracted `local_asset_kind_for_path()` and `conversion_enabled_for_kind()` into `src/local_convert_planner.py` to remove the duplicated `.unity3d`/`.awb`/`.usm` suffix mapping between `convert_local_files()` and `retry_failed()` telemetry planning.
   - In `plan_cdn_conversion_retry_group()`, missing conversion targets are classified directly from the already-validated `build_retry_target()` objects instead of calling `_build_retry_target()` a second time per missing record.
3. **Pure Boundary for `patch("src.dataminer.runtime_state_path", ...)`:**
   - `src/failed_task_store.py` accepts an explicit `path: Path` on `load_failed_records`, `save_failed_records`, and `clear_failed_records`.
   - `Dataminer.load_failed_records`, `Dataminer._save_failed_records`, and `Dataminer.clear_failed_records` remain thin static wrappers in `src/dataminer.py` resolving `runtime_state_path("failed_tasks.json")` via `src.dataminer.runtime_state_path`, so every existing monkeypatch test remains isolated from live user state.
4. **Callback-Free Planners:**
   - Both `src/local_convert_planner.py` and `src/retry_planner.py` return plain data structures (`LocalConversionPlan`, `RetryGroups`, `CdnDownloadRetryBatch`, `CdnConversionRetryGroupPlan`) with structured `warnings`/`logs`/`paired_missing_telemetry` rather than invoking callbacks directly. `Dataminer` remains the sole coordinator for logging, telemetry emission, worker dispatch (`_iter_worker_results` / `_convert_target_worker`), and queue flushes.

## Changes

- **Added `src/failed_task_store.py`** — Cross-process failed-task store: `FAILED_TASKS_LOCK`, `failed_tasks_process_lock` (persistent `.failed_tasks.json.lock` with Windows `msvcrt.locking` at byte 0 / POSIX `fcntl.flock`), 11-field `failed_record_identity`, `failed_record_for_target`, fail-closed `load_failed_records`, atomic merge/replace `save_failed_records`, and `clear_failed_records`.
- **Added `src/local_convert_planner.py`** — Local raw-asset discovery & job prep: `SUPPORTED_LOCAL_CONVERSION_SUFFIXES` (`.unity3d`, `.awb`, `.usm`), `conversion_enabled_for_kind`, `local_asset_kind_for_path`, `discover_local_conversion_files`, `LocalConversionPlan`, `prepare_local_conversion_plan`, and `build_local_conversion_record`.
- **Added `src/retry_planner.py`** — Retry grouping, validation, target reconstruction & batch planning: `retry_scope`, `retry_task_key`, `build_retry_target` (AssetBundle provenance restoration + strict CDB `bool`/size/`truth_version` guards + eager path-safety validation), `plan_retry_groups`, `build_retry_telemetry_plan`, `build_cdn_download_retry_batch`, `plan_cdn_conversion_retry_group`, and `build_cdn_conversion_retry_jobs`.
- **Modified `src/dataminer.py`** (`+123 / -635` lines) — Delegates failure store, local discovery/job prep, and retry grouping/planning/target-building to the three new modules while preserving all public exports, `DatamineSummary` semantics, worker/pool symbols (`M-09.9B` untouched), and test re-export seams (`_FAILED_TASKS_LOCK`, `_failed_tasks_process_lock`, `_failed_record_identity`, `_failed_record_for_target`, `_conversion_enabled_for_kind`, `_discover_local_conversion_files`, `_build_retry_target`). Cleaned up now-unused `json`, `contextmanager`, and `Iterator` imports.
- **Added `tests/test_dataminer_planners.py`** — Lean direct unit tests for `failed_task_store`, `local_convert_planner`, `retry_planner`, `Dataminer` seam/monkeypatch identity, and zero-JP / zero-`tkinter` / zero-`src.gui` / zero-`UnityPy` AST hygiene.

## Verification Performed (Sanity Only)

- `python -m py_compile src/failed_task_store.py src/local_convert_planner.py src/retry_planner.py src/dataminer.py tests/test_dataminer_planners.py` — **PASS**
- AST import hygiene + live import smoke (`tkinter` and `UnityPy` absent from `sys.modules`; all 6 re-export seam identities verified with `is`; `src.Dataminer is src.dataminer.Dataminer`) — **PASS**
- Zero-JP regex scan across all 5 touched/new files — **PASS**
- `git status --short` / `git diff --stat` — Confirmed only the 5 files above are modified/added; zero forbidden files touched.

**Unverified (left for Chores Agent):** No `unittest` suites, no Windows 3-process `spawn` lock test, no Ruff lint, no `compileall`, and no doc/version sync or git commit/push were run.

## Test Focus

- Cross-process lock contention under Windows `spawn` (`test_concurrent_process_writers_preserve_every_failed_task_record` in `tests/test_download_reliability.py`).
- `patch("src.dataminer.runtime_state_path", ...)` isolation across `load_failed_records`, `_save_failed_records`, `clear_failed_records`, and `retry_failed`.
- Retry telemetry plan denominators (`N_dl`, `N_proc`) across mixed local, CDN download, paired download+conversion, invalid CDB, and disabled-conversion cases (`tests/test_progress_telemetry.py`).
- AssetBundle `content_md5`/`manifest_name`/`truth_version` restoration and `DownloadMode.SKIP` missing-raw fallback (`tests/test_download_reliability.py`, `tests/test_failed_tab.py`).
- CDB retry rejection of `bool`/non-positive `size` and `bool` `truth_version` (`tests/test_cdb_acquisition.py`).
- Offline local conversion discovery, suffix allowlist, and cancellation (`tests/test_local_converter_tab.py`, `tests/test_dataminer_planners.py`).

## Remaining Chores (Verification Checklist for Chores Agent)

1. Run focused regression suites in `D:\Kyouka-Asset-Explorer-Beta-m09-9a`:
   - `python -m unittest tests/test_dataminer_planners.py tests/test_download_reliability.py tests/test_pipelined_dataminer.py tests/test_progress_telemetry.py tests/test_cdb_acquisition.py tests/test_failed_tab.py tests/test_local_converter_tab.py tests/test_download_handoff.py tests/test_runtime_state_paths.py tests/test_cdb_master_adapter.py`
2. Run full test discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__ python -m unittest discover -s tests`).
3. Run Ruff lint, `python -m compileall -q src tests`, zero-JP scan, and verify `src.failed_task_store` / `src.local_convert_planner` / `src.retry_planner` import cleanly without `tkinter`, `src.gui`, or `UnityPy`.
4. Optionally add `src/failed_task_store.py`, `src/local_convert_planner.py`, and `src/retry_planner.py` to `wave4b_paths` in `tests/test_cdb_master_adapter.py` if desired for centralized zero-JP coverage.
5. Update `docs/ledger/DOWNLOAD_PIPELINE.md` (and `docs/ledger/ARCHITECTURE.md` if applicable) to document the three extracted modules.
6. Recalculate next patch version from live `origin/main` (`1.0.140 -> 1.0.141`) and update `src/__init__.py`, `README.md`, and `LEDGER.md`.
7. Commit and push `refactor/m-09-9a-dataminer-prep-retry-store` and publish the verification report to `ImaterialC/A`.
