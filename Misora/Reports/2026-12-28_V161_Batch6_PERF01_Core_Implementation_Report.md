# Misora v1.6.1 — Batch 6 (`PERF-01` / `T-12`) Core Implementation Report

- **Date:** 2026-12-28
- **Worktree / Branch:** `D:\Misora-Editor-v161` · `release/v161-marathon`
- **Parent Commit:** `057cacb479258e5110f4295219a7fd2a55238611` (Batch 5)
- **Local Checkpoint Commit:** `7553be68ba8dc853717448a17796eaa6d86f7bf7` (`perf(v1.6.1): batch 6 — PERF-01 / T-12 incremental cache and bounded parallel XUAT & search scanning`, unpushed per code-first marathon rule)
- **Plan Reference:** `Misora/Plans/2026-12-28_V161_Full_Marathon_Execution_Plan.md` (Section 7)

## Changes

### 1. Bounded Parallel XUAT Indexing (`core/xuat_index.py`)
- Preserved strictly sequential, deterministic `_files(idx, category, cancel_event)` directory traversal, `_canonical()` reparse/symlink/junction/hardlink exclusion, and `excluded_paths` ordering.
- Added `PARALLEL_XUAT_THRESHOLD = 4`, `MAX_XUAT_WORKERS = 8`, `_xuat_worker_count()`, frozen `_FileScanOutcome`, `_scan_single_file()`, and `_merge_scan_outcome()`.
- Kept tiny scans (`< 4` files) inline with zero executor overhead; scans with `>= 4` files dispatch `_read_source()` / SHA-256 / `detect_encoding_and_decode()` / `_parse_rows()` across a bounded `ThreadPoolExecutor(max_workers=min(8, max(2, os.cpu_count() or 2), N))`.
- Workers check `cancel_event.is_set()` cooperatively before I/O, decode, and parse; `progress_cb` runs strictly on `_scan`'s coordinator thread; outcomes merge strictly in original discovery index order so `files_indexed`, `file_rows`, `file_fingerprints`, `file_stats`, `recent_bytes`, `skipped_files`, `decode_skipped_files`, `blocking_skipped_files`, `ScanHealth` (`DEC-28`), and entry/conflict precedence remain 100% deterministic.
- Preserved `previous: XuatIndex` reuse safety (still calling `_verify_open` via `_read_source` on every file to detect sharing violations/substitutions) and clean bounded teardown (`shutdown(wait=False, cancel_futures=True)` on cancel/exception, `shutdown(wait=True)` on normal completion).

### 2. Bounded Parallel Search & Session LRU Cache (`core/search_engine.py`)
- Added `MAX_SEARCH_FILE_CACHE = 256`, `PARALLEL_SEARCH_THRESHOLD = 4`, `MAX_SEARCH_WORKERS = 8`, frozen `_CachedSearchEntry` (pure-Python string/tuple payload — never retains `UnityPy.Environment` or mutable `StoryDocument`), and frozen `_FileSearchOutcome`.
- Added thread-safe LRU cache keyed by `(norm_path, st_mtime_ns, st_size)` with automatic eviction of stale stat entries on stat change, post-load stat stability verification before insertion, explicit `invalidate_path(path)` / `clear_cache()` / `cache_size()` APIs, and loader-identity guard (`_REAL_LOAD_BUNDLE_*` / `_REAL_READ_TEXT_FILE_STRICTLY`) so monkey-patched unit tests never read or pollute cached entries.
- Open-document snapshots (`doc is not None`, including empty-string `""` buffers per `test_bugfix_w2a`) always search in-memory snapshots directly and never touch disk or the disk cache.
- Added `ProjectSearchEngine.search_files()` and updated `search_directory()` with deterministic `os.walk` sorting (`dirs.sort(key=str.casefold)`, `sorted(files, key=str.casefold)`), single matcher compilation per batch, inline execution for `< 4` candidates, and bounded `ThreadPoolExecutor` for `>= 4` candidates.
- Workers buffer local `errors` and `skipped_lipsync` events and return `_FileSearchOutcome`; `on_progress`, `on_error`, and `on_skipped_lipsync` are invoked strictly on the coordinator thread, and results merge strictly in canonical discovery order `(file_order, box_idx, match_start)`.
- Added optional `cancel_event: Optional[threading.Event] = None` alongside `should_cancel`, checking cancellation before dispatch and before/after each completion with `pool.shutdown(wait=False, cancel_futures=True)` on cancel (preserving `test_v15_s01` prompt-abort semantics).
- Preserved `story -> subtitle -> lipsync` fallback chain and left locked `ui/mixins/search_replace.py` untouched.

### 3. Host Cache Invalidation Hooks & Batch 5 Tier-2 Hot-Path Optimization
- `core/xunity_sync.py`: added `synced_file_paths: Set[Path]` to `BatchSyncResult` (retaining `synced_files: Set[str]` unchanged).
- `ui/kernels/persistence_kernel.py`: added `_invalidate_search_cache_path()` and wired invalidation after bundle save, text save, and CSIF export.
- `ui/kernels/document_io_kernel.py`: wired `invalidate_path(safe_dest)` after separate-destination bundle inject (`_inject_document_entry` Branch B).
- `ui/kernels/replace_kernel.py`: wired `_invalidate_search_cache_path(self, fpath)` after bulk bundle replace, bundle rollback restore, and bulk text replace.
- `ui/kernels/xuat_host_kernel.py`: wired `invalidate_path()` across `result.synced_file_paths` after `sync_manager.batch_sync()` (with `clear_cache()` fallback if a mock populates only `synced_files`).
- `ui/kernels/undo_kernel.py`: wired `invalidate_path()` on bulk undo/redo disk restores and rollback writes in `_apply_bulk_file_delta()`.
- `ui/tier2_restore_dialog.py`: wired `invalidate_path(current.path)` after `backup.revert_xuat()`.
- `ui/kernels/tier2_kernel.py`: optimized `original_for_index()` (Dual View & All Script pool-card source lookup) by caching `{link.current.index: link.source}` on `entry["_tier2_lineage_cache"]` keyed by `(session, _doc_lineage_state(doc))` — still executing `_verify_session_fast()` and all 6 `_stamp()` checks on every lookup, leaving `start()`, `capture()`, `finish()`, and `current(full=True)` cryptographic verification completely unchanged, while eliminating repeated O(N_boxes) JSON+SHA-256 `extract_groups(doc)` recomputation on unchanged docs during box navigation and All Script scrolling.

## Checks Executed (Code-First Gate)
1. **UTF-8-SIG in-memory compile (`py -3.12 -B -W error::SyntaxWarning`):** PASS across all 10 modified `.py` files.
2. **AST zero-runtime-`import misora` across `ui/**`:** PASS across all 67 `ui/**/*.py` files (`0` `ui/mixins/*` touched).
3. **Fresh-process Rule 22 + type-hints check:** PASS (`import core` loaded neither `tkinter` nor `UnityPy`; `typing.get_type_hints(ProjectSearchEngine.search_directory)` resolved cleanly).
4. **Zero `.pyc` & whitespace check:** PASS (`0` `.pyc` files in `D:\Misora-Editor-v161`; `git diff --check` clean).

## Unverified / Concurrency & Benchmark Notes for Consolidated Final Gate
- Full unittest matrix, live Windows Tk suites, N-4 symbol index regeneration, and cold/warm `PERF-01` benchmarks were intentionally deferred to the Consolidated Final Gate (`DEC-06`: no latency claims prior to measurement).
- **UnityPy 1.25.0 thread-safety findings (inspected live):**
  - `core.bundle_io.get_unitypy()` is already serialized under `_unitypy_lock`, and `UnityPy.config.FALLBACK_UNITY_VERSION` is initialized once (must never be mutated per-worker).
  - Each search worker owns and immediately disposes its own `UnityPy.Environment`; LZ4/LZMA decompression releases the GIL, enabling multi-core parallel bundle reads.
  - `UnityPy.helpers.Tpk.get_typetree_node()` / `generate_node()` populate module-global `CLASSES_CACHE` and `NODES_CACHE` dicts without an explicit lock; this is safe under CPython 3.12's GIL (idempotent dict inserts of immutable `TypeTreeNode` trees), but should be revisited with a lock or serialized bundle decode if Misora ever targets free-threaded Python (`3.13t`/`3.14t`).
- **Test Focus:**
  - `core/xuat_index.py`: serial vs parallel (`>= 4` files) exact parity on `files_indexed`, `entries`, `ScanHealth.PARTIAL`/`ERROR`/`EXCLUDED`/`CANCELLED`, `previous` reuse, and cancellation cleanup.
  - `core/search_engine.py`: parallel vs serial deterministic `(file_order, box_idx, match_start)` ordering, LRU cache hit/miss/eviction at `MAX_SEARCH_FILE_CACHE = 256`, stat-change auto-miss, `invalidate_path()` / `clear_cache()`, `test_bugfix_w2a` empty-string and `StoryDocument` snapshot isolation, `test_s8b2_memory_guards` zero leaked `UnityPy.Environment` refs, `test_lipsync_editor_integration` mock fallback parity, `test_v15_s01` prompt cancel abort, and cold vs warm timings on representative `.txt` + `.unity3d` corpus (`DEC-06`).
  - `ui/kernels/tier2_kernel.py`: `original_for_index()` cache hit on repeated box/card lookups, immediate invalidation on any box/record mutation or external stamp change, and unchanged `current(full=True)` / `capture()` / `finish()` guarantees.
- **Remaining Chores:** Consolidated Final Gate (reconcile/add tests for Batches 1–6, cold/warm `PERF-01` measurements, docs/changelog/ledger sync, N-4 regeneration + `--check`, full headless + isolated live Tk suites, push `release/v161-marathon` -> PR -> CI 3/3 -> merge -> sync `D:\Misora-Editor`).
