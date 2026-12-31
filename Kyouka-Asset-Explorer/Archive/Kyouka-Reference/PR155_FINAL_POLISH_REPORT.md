# PR #155 Final Polish Report — `feat/wave2b-pipelined-dataminer-1.0.104`

- **Branch:** `feat/wave2b-pipelined-dataminer-1.0.104`
- **Previous HEAD:** `cf466a0c6c7c98ca6b584adce7b6ef8a68cd9fef`
- **New HEAD:** `754345cd25821272046dce094ce297ef6d70f30a`
- **Version:** `1.0.104` (preserved)
- **Merge Status:** Not merged (pushed to `origin/feat/wave2b-pipelined-dataminer-1.0.104`)

## Applied Fixes

1. **P1-1 — Broadened `submit()` Spawn/Shutdown Error Containment (`src/dataminer.py`, `tests/test_pipelined_dataminer.py`)**
   - Broadened `except BrokenProcessPool as exc:` around `convert_pool.submit(payload)` and `inspect_pool.submit(payload)` in `Dataminer._run_pipeline()` to `except (BrokenProcessPool, OSError, RuntimeError) as exc:`, routing into `_handle_broken_convert_pool(exc, ...)` and `_handle_broken_inspect_pool(exc, ...)` respectively.
   - Added `test_submit_oserror_and_runtime_error_contained_in_stage2_and_stage3` covering both `OSError` and `RuntimeError` in Stage 2 (`inspect_pool.submit`) and Stage 3 (`convert_pool.submit`), verifying failure recording, `failed_tasks.json` persistence, and raw asset preservation.

2. **P1-2 — Serialized In-Process `UnityPy` Calls in Thread-Fallback Mode (`src/dataminer.py`, `tests/test_pipelined_dataminer.py`)**
   - Added module-level `_IN_PROCESS_UNITYPY_LOCK = threading.RLock()` in `src/dataminer.py`.
   - Updated `_StreamingStagePool.submit()` and `_run_thread_convert_worker()` so thread-fallback mode (`not self._use_process_pool`) acquires `_IN_PROCESS_UNITYPY_LOCK` around `_inspect_bundle_content_worker` and `_convert_target_worker` when `kind == "asset_bundle"`, while leaving `sound`/`movie` external subprocess conversions and spawned child processes unlocked.
   - Added `test_thread_fallback_serializes_in_process_unitypy_across_inspect_and_convert` with `Config.disable_multiprocessing = True` and 4 `AssetBundle` targets + 1 `SoundFile`, asserting `max_active_unitypy == 1`.

3. **P1-3 — Cooperative `cancel_event` Polling Inside Active UnityPy Inspection & Extraction (`src/asset_bundle.py`, `src/monobehaviour_extractors.py`, `src/dataminer.py`, `tests/test_pipelined_dataminer.py`)**
   - Passed `pass_cancel_event=True` when constructing `inspect_pool` in `_run_pipeline()` and called `inspect_pool.signal_cancel()` in `_initiate_cancel()`.
   - Updated `_inspect_bundle_content_worker(payload, *, cancel_event=None)` to resolve `active_cancel = cancel_event if cancel_event is not None else _get_process_pool_cancel_event()` and pass `cancel_event=active_cancel` to `bundle.inspect_bundle_details(...)`, suppressing `ExternalProcessCancelledError` in `_process_inspection_result` when cancellation is active.
   - Updated `_convert_target_worker()` to pass `cancel_event=active_cancel_event` to `bundle.extract_matching(...)`.
   - Added optional `cancel_event: Any | None = None` to `AssetBundle.inspect_bundle_details()`, `AssetBundle.extract_matching()`, and `extract_monobehaviour_structures()`, polling `cancel_event.is_set()` between objects:
     - `inspect_bundle_details()` raises `ExternalProcessCancelledError("Bundle inspection cancelled.")` mid-bundle.
     - `extract_matching()` and `extract_monobehaviour_structures()` return cleanly without emitting further derivatives.
   - Added `test_cooperative_cancel_event_stops_multi_object_extraction_and_inspection` verifying mid-bundle extraction stops after the first derivative and `inspect_bundle_details()` raises `ExternalProcessCancelledError` mid-bundle.

4. **P2-1 (+ P2-4) — Case-Insensitive Windows Extended-UNC Normalization (`src/path_safety.py`, `src/dataminer.py`, `tests/test_pipelined_dataminer.py`)**
   - Updated `src/path_safety.py::_normalize_resolved_path()` to check `raw[:8].upper() == "\\\\?\\UNC\\"` before `raw.startswith("\\\\?\\")`.
   - Added `test_windows_extended_unc_path_normalization_is_case_insensitive` verifying `\\?\UNC\`, `\\?\unc\`, `\\?\Unc\`, and `\\?\C:\` normalization under monkeypatched `os.name == "nt"`.
   - Renamed `successful_cdb_records` to `cdb_attempt_records` in `Dataminer._run_pipeline()` (P2-4).

## Validation Results

1. **Compile check:**
   `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> **exit code 0**
2. **Focused suite:**
   `python -m unittest tests.test_pipelined_dataminer tests.test_download_reliability tests.test_conversion_parallelism tests.test_bundle_content_filter tests.test_asset_inventory -v` -> **Ran 108 tests in 25.057s — OK (skipped=1)** (`test_local_video_conversion_uses_multiple_worker_processes`, POSIX-only stub)
3. **Full discovery suite:**
   `python -m unittest discover -s tests -v` -> **Ran 660 tests in 101.070s — FAILED (failures=1, skipped=5)**
   - **654 passed, 5 skipped** (Windows platform-specific FIFO/symlink/POSIX-stub tests).
   - **1 pre-existing external sample failure (unrelated to PR #155):** `test_nine_additional_story_prefix_samples_parse_without_modification` (`sample='0000011.unity3d'`) in `tests/test_story_sample_acceptance.py`: local `D:\Kyouka-Reference\sample\0000011.unity3d` SHA-256 `28ca31611e36668589aa691633d51591d2e4338a40c14edf47c1559f9b148e73` did not match expected `4c6e682d9f09b996e769ce533e7443c1aef06c42fcf999f5cf0e2f1b63523494`.
