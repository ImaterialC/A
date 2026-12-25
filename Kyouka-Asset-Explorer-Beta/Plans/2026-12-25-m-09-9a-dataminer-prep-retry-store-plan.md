# Kyouka M-09.9A — Detailed Implementation Plan: Dataminer Local Discovery/Job Prep, Retry Grouping/Validation & Cross-Process Failure Store

Date: 2026-12-25
From: Lead Web AI
To: Smart Agent (Senior AI Peer) & Chores Agent
Status: **Ready for Smart Agent execution & peer critique** — Smart Agent is explicitly invited to develop, improvise, simplify, or push back on any module split, helper signature, or re-export seam below after inspecting live `src/dataminer.py` and `tests/`.
Target Version: `1.0.141` (recalculate from live `origin/main` at Chores promotion; do not bump during Smart Agent coding pass)

## 1. Baseline & Authoritative References

- **Target Repo & Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta`, `origin/main` @ `8483ee68112a36f24abc4d7b301a3bc6cf303053` (`v1.0.140`, PR #195 merged, 0 open PRs).
- **Consolidated M-09 Plan:** `ImaterialC/A` `Kyouka-Asset-Explorer-Beta/Plans/2026-12-25-m-09-consolidated-completion-plan.md` (`440c522c`, consolidates blueprint PRs 22–24 into `M-09.9A`, leaving blueprint PRs 25–26 for `M-09.9B`).
- **M-09 Blueprint & Agreed Exit Gate:** `ImaterialC/A` `Kyouka-Asset-Explorer-Beta/Reports/2026-12-20-m-09-decomposition-plan.md` (`9abf6cb6`):
  - *Dataminer exit criterion:* "Local job preparation, retry planning and worker execution have distinct owners. Verify cancellation under load, failure retention, raw file safety and parent-only commits. The scheduler can stay in place when it keeps these operations coordinated."
- **Authoritative Pipeline Spec:** `docs/ledger/DOWNLOAD_PIPELINE.md` (especially `Persistent failed-task queue` and `Download accounting and raw retention`).

## 2. Objective & Strict Scope Boundary

Extract the three non-scheduler, non-worker subsystems out of `src/dataminer.py` (`203.6 KB`) into clean, focused modules under `src/` while keeping 100% of public imports, method signatures, `DatamineSummary` semantics, monkeypatch seams in existing tests, and runtime behavior intact:

1. **Failure Store (`src/failed_task_store.py`, or `src/failure_store.py`):** Owns persisted failure-record construction (`_failed_record_for_target`), stable 11-field failure identity (`_failed_record_identity`), cross-process + in-process locking (`_FAILED_TASKS_LOCK`, `_failed_tasks_process_lock`), strict fail-closed loading/validation (JSON/root/dict/size checks), atomic merge/save, and explicit clear.
2. **Retry Planning & Target Reconstruction (`src/retry_planner.py`, or combined cleanly with failure store if tightly coupled):** Owns retry grouping keys (`retry_task_key` — distinct from persisted `_failed_record_identity`), retry record validation (including CDB `bool`/size/`truth_version` guards), and typed target reconstruction (`AssetBundle` preserving `content_md5`/`manifest_name`/`truth_version`, `CdbFile`, `SoundFile`, `MovieFile`, and local conversion target staging/validation). Keeps pipeline execution (`_run_pipeline`, `convert_local_files`, telemetry pre-declaration) inside `Dataminer`.
3. **Local Discovery & Job Construction (`src/local_convert_planner.py`, or `src/local_conversion.py`):** Owns deterministic local file discovery across mixed file/folder inputs, suffix allowlisting, deduplication, empty-input handling, and conversion job construction (preserving exact `file_filter`, `literal`, and `asset_content_profile`). Keeps worker dispatch, progress telemetry, and failure persistence in `Dataminer`.

**Explicitly Out of Scope for M-09.9A:**
- Moving top-level worker functions (`_inspect_bundle_content_worker`, `_convert_target_worker`, `_convert_file`), `_StreamingStagePool`, or `_iter_worker_results` — those belong to **`M-09.9B`**.
- Refactoring the 3-stage coordinating loop in `Dataminer._run_pipeline()` or modifying `src/raw_cleanup.py`, `src/gui.py`, `src/ui/*`, `src/db_updater.py`, `src/delta_update.py`, or `src/downloader.py`.
- Fixing the separate Windows extended-path SQLite URI bug in `src/db_updater.py` (strictly separate PR — keep M-09 100% behavior-preserving).

## 3. Verified Contracts, Subtle Patch Seams & Hazards (Source-Grounded)

Inspect live `src/dataminer.py` and existing tests carefully—these verified seams MUST NOT break:

### A. Public Exports & Internal Re-Exports on `src/dataminer.py` and `src/__init__.py`
- `src/__init__.py` imports `DatamineCallbacks`, `DataminePreview`, `Dataminer`, `DatamineSummary` from `.dataminer`.
- `src/dataminer.py` MUST continue exporting (via thin wrappers or direct re-exports) every symbol imported or patched by existing callers/tests:
  - `Dataminer.load_failed_records(path=None)`
  - `Dataminer._save_failed_records(records, *, resolved_records=(), queue_path=None)`
  - `Dataminer.clear_failed_records()`
  - `_failed_record_identity` and `_failed_record_for_target` (imported directly by `tests/test_download_reliability.py`)
  - `_FAILED_TASKS_LOCK` and `_failed_tasks_process_lock` (used directly by `Dataminer._run_pipeline()` for `RawCleanup.remove_verified()` under the retry queue lock!)
  - Any local-discovery helper or `_build_retry_target` helper imported/patched by `tests/test_progress_telemetry.py`, `tests/test_download_reliability.py`, `tests/test_failed_tab.py`, or `tests/test_local_converter_tab.py`.

### B. CRITICAL Monkeypatch Seam: `patch("src.dataminer.runtime_state_path", ...)`
- Multiple tests in `tests/test_download_reliability.py` and `tests/test_pipelined_dataminer.py` isolate queue writes via:
  ```python
  with patch("src.dataminer.runtime_state_path", return_value=failed_path):
      Dataminer.load_failed_records()
      Dataminer._save_failed_records([record])
      Dataminer(version=..., settings=settings).retry_failed()
  ```
- **Hazard to prevent:** If the extracted failure-store module resolves `runtime_state_path("failed_tasks.json")` from its *own* module global instead of receiving the resolved `Path` from `src/dataminer.py`, then `patch("src.dataminer.runtime_state_path", ...)` will be bypassed and tests will silently touch the live user's `failed_tasks.json`!
- **Clean contract:** Make the extracted store functions take an explicit `path: Path` (no implicit global state-path lookup inside the store), and let `Dataminer`'s thin static methods (`load_failed_records`, `_save_failed_records`, `clear_failed_records`) resolve `path = Path(path) if path is not None else runtime_state_path("failed_tasks.json")` using `src/dataminer.py`'s `runtime_state_path`! This both makes the extracted store purer and guarantees every existing `patch("src.dataminer.runtime_state_path", ...)` test remains 100% effective.

### C. Failure Store & Lock Semantics (Verified from PR #60, #63, #91, #92, #120)
- **Dual locks:** In-process `threading.RLock` (`_FAILED_TASKS_LOCK`) + persistent per-queue OS file lock (`_failed_tasks_process_lock(path)` using `.<queue_name>.lock`, `msvcrt.locking` on Windows, `fcntl.flock` on POSIX).
- **Windows lock initialization safety:** Preserve the exact current lock implementation in live `src/dataminer.py` (including the hardened lock behavior where concurrent Windows processes never collide writing an init byte / lock-file persistence without unlinking the lock file).
- **Fail-closed corruption guards:** Unreadable JSON, non-list roots, non-object entries, and invalid `size` fields (e.g., non-integer / negative / bool, while preserving legacy numeric-string size support from PR #63) MUST raise `RuntimeError` mentioning refusal to overwrite without touching the original file bytes.
- **Exact identity (`_failed_record_identity`):** Preserves all 11 fields (`source`, `kind`, normalized `local_path or raw_path`, `hash`, `content_md5`, `manifest_name`, `truth_version`, `failure_stage`, `file_filter`, `literal`, `asset_content_profile`). Resolving a download failure must never erase a conversion failure for the same file, and unrelated runs must never erase existing unresolved failures.
- **Atomic replacement:** Unique/safe same-directory temp file + `replace()` with `unlink(missing_ok=True)` in `finally`; when merged queue becomes empty, unlink queue file if present.

### D. Retry Grouping & Validation Semantics (Verified from PR #25, #60, #130, `test_failed_tab.py`, `test_progress_telemetry.py`)
- **Retry keys vs. persisted failure identity:** Blueprint PR 23 explicitly warns: *"Retry keys differ from persisted failure identity. Preserve both, including distinct defaults."* Inspect exact live `retry_failed()` grouping keys (`source`, `failure_stage`, `file_filter`, `literal`, `asset_content_profile`, etc.) and defaults (`source="cdn"`, `failure_stage="download"`, `asset_content_profile="all"`, etc.) before extracting.
- **AssetBundle provenance restoration:** Reconstructed `AssetBundle` targets MUST retain `manifest_name`, `truth_version`, and `content_md5` across download retry, conversion retry, and missing-raw-file CDN fallback (using size-verifying `DownloadMode.SKIP` so `SKIP_ANY` never accepts stale bytes).
- **CDB retry validation:** Preserve strict `CdbFile` guards rejecting `bool` `size` / `truth_version` and non-positive/invalid sizes (logging a warning and skipping unretryable CDB records cleanly without crashing other retries).
- **Paired stages & disabled conversions:** Preserve exact conversion-retry vs. download-retry routing, disabled-conversion handling, `literal` flag, non-default `asset_content_profile` (verified by `tests/test_failed_tab.py::RetryScopeTests.test_worker_reads_current_scopes`), and telemetry plan pre-declaration (`_build_retry_target` in `tests/test_progress_telemetry.py`).
- **Raw retention safety:** Retries MUST NEVER opt into `delete_raw_after_convert=True`.

### E. Local Discovery & Job Construction Semantics (Blueprint PR 22)
- Inspect live `convert_local_files()` and local-discovery helpers in `src/dataminer.py`:
  - Deterministic deduplication and ordering across mixed file and folder inputs.
  - Supported asset suffixes (`.unity3d`, `.awb`, `.acb`, `.usm`, etc. — verify exact allowlist in live `src/dataminer.py`; ensure `.cdb`/`.sig` never sneak into Unity/local conversion).
  - Empty input handling, exact `file_filter`, `literal`, and `asset_content_profile` forwarding, offline cancellation checks, and untouched original raw files.

## 4. Open Design Choices & Critique Space for Smart Agent (Senior AI)

Evaluate live `src/dataminer.py` and existing tests critically—push back or refine any of the following if live code shows a cleaner design:

1. **Module granularity (2 modules vs. 3 modules):**
   - Option A (3 flat modules): `src/failed_task_store.py`, `src/retry_planner.py`, `src/local_convert_planner.py`.
   - Option B (2 flat modules): `src/failed_task_store.py` (store + retry planning/validation if they share tight record-schema helpers) and `src/local_convert_planner.py` (local discovery + job construction).
   - Pick whichever yields the cleanest dependency graph with zero circular imports and zero bloated wrapper boilerplate.
2. **Naming & zero-UI/zero-UnityPy hygiene:** Extracted planner/store modules should remain pure stdlib + core config/file/path helpers (zero `tkinter`, zero `src.gui`, zero eager `UnityPy` imports).
3. **`Dataminer._build_retry_target` & telemetry coordination:** Verify how `tests/test_progress_telemetry.py` interacts with `retry_failed()` and `_build_retry_target()` so pre-declared multi-scope telemetry denominators (`N_dl`, `N_proc`) stay bit-for-bit identical.
4. **Cross-process spawn test pickling:** Remember `tests/test_download_reliability.py::test_concurrent_process_writers_preserve_every_failed_task_record` spawns 3 worker processes calling `Dataminer._save_failed_records([record], queue_path=Path(queue_path))` — verify no import cycle or lock-state issue under Windows `spawn`.

## 5. Mandatory Verification & Test Plan

1. **Lean focused tests for new extracted module(s):**
   - Add concise unit tests (`tests/test_dataminer_planners.py` or per-module lean test files) exercising the extracted modules directly without constructing a full `Dataminer`:
     - Failure store: round-trip merge, 11-field identity isolation, malformed JSON/root/entry/size fail-closed preservation, atomic replace, explicit clear.
     - Retry planner: retry grouping keys vs. persisted identity defaults, AssetBundle provenance restoration (`content_md5`/`manifest_name`/`truth_version`), invalid CDB skipping, local vs. CDN scope separation, missing-raw fallback classification.
     - Local discovery/job prep: deterministic deduplication across mixed files/dirs, suffix filtering, empty input, cancellation check, exact filter/literal/profile preservation.
2. **Existing regression suites that MUST remain 100% green (without weakening assertions):**
   - `tests/test_download_reliability.py` (including 3-process spawn lock test!)
   - `tests/test_pipelined_dataminer.py`
   - `tests/test_progress_telemetry.py`
   - `tests/test_cdb_acquisition.py`
   - `tests/test_failed_tab.py`
   - `tests/test_local_converter_tab.py`
   - `tests/test_download_handoff.py`
   - `tests/test_runtime_state_paths.py` (if present)
   - `tests/test_cdb_master_adapter.py` (zero-JP scan check)
3. **Zero-JP & import hygiene:** 0 raw Japanese characters across all new/touched source and test files; zero `tkinter`/`src.gui`/`UnityPy` imports in the extracted modules.

## 6. Execution Split (Quota-First Contract)

- **Phase 1 — Smart Agent (Tier 4, Core Engineering):**
  - Fetch `origin/main` and create clean worktree/branch `refactor/m-09-9a-dataminer-prep-retry-store` from `8483ee68112a36f24abc4d7b301a3bc6cf303053` (`v1.0.140`).
  - Inspect live `src/dataminer.py` and existing tests against Sections 3–4, refine/push back on any seam as warranted, implement the extraction + lean standalone tests.
  - Stop right after `py_compile` / AST / import / zero-JP sanity checks (do NOT run full test sweeps, Ruff loops, `1.0.141` version/doc sync, commit, or push).
  - Publish implementation report to `ImaterialC/A/Kyouka-Asset-Explorer-Beta/Reports/2026-12-25-m-09-9a-implementation-report.md`.
- **Phase 2 — Chores Agent (Tier 3):**
  - Run focused suites (including the 3-process Windows `spawn` concurrency test in `test_download_reliability.py`), Ruff, zero-JP scan, `compileall`, `src.gui`/`UnityPy` import checks, and full unittest discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`).
  - Update `docs/ledger/DOWNLOAD_PIPELINE.md` (and `docs/ledger/ARCHITECTURE.md` if applicable), bump `1.0.140 -> 1.0.141` (`src/__init__.py`, `README.md`, `LEDGER.md`), commit & push branch, and publish verification report to `ImaterialC/A`.
- **Phase 3 — Lead Web AI (Tier 1):**
  - Open PR, audit exact head + Windows/Ubuntu CI, squash-merge, and immediately prepare **`M-09.9B`** (final batch of `M-09`: workers & pool lifecycle) -> close `M-09` -> unlock **`M-08` (Atlas Utility)**.
