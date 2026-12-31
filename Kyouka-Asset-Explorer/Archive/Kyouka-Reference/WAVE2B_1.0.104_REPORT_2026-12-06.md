# WAVE 2B (`1.0.104`) Report — Issue #151 PR A: Core Streaming Pipelined Download + Inspection + Conversion

- **Date:** 2026-12-06
- **Base `main` HEAD:** `30a2898030139cb5f52332676257539b7e512eb4` (`1.0.103`)
- **Branch:** `feat/wave2b-pipelined-dataminer-1.0.104`
- **Pushed Commit SHA:** `cf466a0c6c7c98ca6b584adce7b6ef8a68cd9fef`
- **PR Scope:** Issue `#151` **PR A ONLY** (locks `151-F1..F5`; zero `#151` PR B / `#152` / `#149` Phase C3 features included)

---

## 1. Diff Stat (`main..HEAD`)

```text
 IMPLEMENTATION_STATUS.md          |    2 +-
 LEDGER.md                         |    2 +-
 README.md                         |    2 +-
 docs/ledger/DELTA_AND_GUI.md      |    2 +-
 docs/ledger/UNITY_PIPELINE.md     |    8 +
 src/__init__.py                   |    2 +-
 src/dataminer.py                  | 1625 +++++++++++++++++++++++--------------
 src/gui.py                        |   36 +-
 src/path_safety.py                |   16 +-
 tests/test_pipelined_dataminer.py |  931 +++++++++++++++++++++
 10 files changed, 1990 insertions(+), 636 deletions(-)
```

> **Note on `src/path_safety.py`:** Concurrent Stage 1 download testing on Windows Python 3.12 uncovered a thread-safety race in `ntpath.realpath()` (`Path.resolve()`) when multiple download threads concurrently resolve paths under a newly `mkdir`'d directory (`//?/C:/...` extended-length UNC prefix returned for one path while `root.resolve()` returned `C:/...`). Added `_normalize_resolved_path()` in `src/path_safety.py` to normalize transient `\\?\` / `\\?\UNC\` prefixes during containment checks while preserving symlink/traversal/reserved-name guards.

---

## 2. Coordinator, Backpressure & Cancellation Architecture

### Streaming 3-Stage Coordinator (`src/dataminer.py`)
`Dataminer._run_pipeline()` now orchestrates all three stages from a single parent-thread event loop (`wait(active_futures, timeout=0.1, return_when=FIRST_COMPLETED)`), eliminating batch barriers between download, inspection, and conversion:

1. **Stage 1 — Download (`ThreadPoolExecutor`, capped at `MAX_DOWNLOAD_WORKERS = 12`):**
   - Atomically downloads/verifies manifest size and field-2 MD5 (or Skip revalidation).
   - Direct non-bundle media (`sound`, `movie`) route directly into Stage 3 (`convert_queue`) when `settings.enable_convert` is enabled.
   - Raw `cdb` targets bypass Stage 2 and Stage 3 completely; Stage A provenance (`write_cdb_provenance_report`) writes once after downloads complete (`151-F5`).
2. **Stage 2 — Bounded Bundle Inspection (`_StreamingStagePool`, capped at `<= MAX_BUNDLE_INSPECTION_WORKERS = 2`):**
   - Active only when `content_profile != "all"` or `index_asset_inventory=True`.
   - Workers execute `_inspect_bundle_content_worker` and return pickle-safe `(BundleContentSummary, list[dict])`.
   - **Parent-Only Verification & DB Commits (`151-F1`):** The parent coordinator checks `_local_file_integrity` before and after worker inspection, commits `AssetInventory.index_bundle(..., expected_local_sha256=...)` and `BundleContentIndex.store(...)` strictly on the parent thread/process, immediately releases `del object_records`, and enforces the `content_profile` retention gate (digest-verified deletion of newly downloaded non-matching bundles **before** any Stage 3 conversion can be scheduled).
3. **Stage 3 — Conversion (`_StreamingStagePool`, capped at `MAX_CONVERSION_WORKERS = 8` / `available_cpu_count()`):**
   - Verified, profile-approved `asset_bundle`, `sound`, and `movie` targets begin converting immediately while remaining Stage 1 downloads continue.
   - Lazy pool instantiation ensures zero Stage 2/3 pools are spawned when disabled or filtered empty; `Config.disable_multiprocessing` routes Stage 2/3 to single-worker `ThreadPoolExecutor`s with scoped thread-local cancellation (`_THREAD_POOL_CANCEL_LOCAL`).

### Bounded Backpressure, Cancellation & Crash Resilience (`151-F2`, `151-F3`)
- **Bounded Staging & In-Flight Caps:**
  - `download_inflight_cap = max(download_workers, download_workers * 2)`
  - `inspect_inflight_cap = max(2, inspect_workers * 2)`, `inspect_queue_cap = max(4, inspect_workers * 2)`
  - `convert_inflight_cap = max(2, convert_workers * 2)`, `convert_queue_cap = max(4, convert_workers * 2)`
  - Upstream Stage 1/2 submissions pause automatically whenever `inspect_queue` or `convert_queue` reaches cap, with zero blocking `queue.put()` or blocking `Future.result()` calls; completed Stage 3 futures are drained first each cycle to relieve backpressure promptly.
- **Cooperative Cancellation:**
  - Short `0.1s` `wait(...)` polling checks `effective_cancel_event.is_set()` / `dl.is_cancelled` both before submitting and immediately after `wait(...)` returns.
  - `_initiate_cancel()` cancels `RobustDownloader`, signals the shared `multiprocessing.Event` (terminating external converter trees via `src/process_control.py`), clears unstarted queues, cancels pending futures, shuts down all pools with `wait=True, cancel_futures=True`, saves dirty `content_index`, and flushes `failed_tasks.json` incrementally (every 25 records) and unconditionally in `finally`.
- **`BrokenProcessPool` Resilience:**
  - Caught on both `submit()` and `future.result()` in Stage 2 and Stage 3: Stage 3 crashes mark affected/queued conversion jobs as failed in `summary.failed_converts` and `failed_tasks.json`, drain `convert_queue` to unblock upstream producers, and leave valid raw downloads byte-intact; Stage 2 crashes preserve raw bundles without losing already-downloaded data.

### Spawn/Pickle Safety & Interleaved GUI Telemetry (`151-F4`)
- `_emit_progress()` passes an immutable snapshot `replace(summary)` to callbacks.
- `src/gui.py` (`_handle_ui_event` for `"progress"`) tracks `_pipeline_download_progress` so interleaved Stage 2/3 updates update `DL / SKIP / FAIL DL / CONV / FAIL CONV` live while anchoring the determinate progress bar to overall download progress until downloads reach 100%.

---

## 3. Validation Results

All checks executed after the final edit on `feat/wave2b-pipelined-dataminer-1.0.104` (`cf466a0c6c7c98ca6b584adce7b6ef8a68cd9fef`):

1. **Compile check:**
   ```text
   python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py
   -> exit code 0
   ```
2. **GUI import check:**
   ```text
   python -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon; print('GUI_IMPORT_OK')"
   -> GUI_IMPORT_OK (exit code 0)
   ```
3. **Focused regression suites:**
   ```text
   python -m unittest tests.test_pipelined_dataminer tests.test_download_reliability tests.test_conversion_parallelism tests.test_bundle_content_filter tests.test_asset_inventory -v
   -> Ran 104 tests in 23.067s — OK (skipped=1; POSIX-only executable stub test on Windows)
   ```
   - `tests/test_pipelined_dataminer.py`: **10/10 passed** (streaming overlap proof, real `spawn` `ProcessPoolExecutor` child-process execution, non-matching profile retention gate, digest mutation guard & parent-only inventory commits, backpressure saturation cap, cancellation under backpressure + `failed_tasks.json` flush, `BrokenProcessPool` resilience in both Stage 2 and Stage 3, Windows concurrent `resolve_output_path` + `mkdir` thread safety, pickle round-trip, CDB bypass/Stage A provenance, and interleaved GUI progress handling).
4. **Full repository test suite:**
   ```text
   python -m unittest discover -s tests -v
   -> Ran 656 tests in 129.816s — OK (skipped=5)
   ```
