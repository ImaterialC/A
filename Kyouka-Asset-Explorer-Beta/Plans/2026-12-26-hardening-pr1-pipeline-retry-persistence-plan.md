# Kyouka Implementation Plan — Hardening PR 1: Pipeline, Retry & Process-Safe Persistence (`v1.0.145`)

- **Date:** 2026-12-26
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Senior AI Peer) & Chores Agent
- **Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `d3edce99ada37aa03d697eb14b4b87b9a8fe2535` (`v1.0.144`)
- **Audit Adjudication Reference:** `Kyouka-Asset-Explorer-Beta/Reviews/2026-12-26-dual-ai-audit-adjudication-v1-0-142.md` (`20df6759`)
- **Target Version:** `1.0.145` (recalculate from live `origin/main` at Chores promotion; do not bump during Smart Agent coding pass)
- **Status:** **Ready for Smart Agent critique & one-pass execution** — every affected symbol, locking loop, retry seam, and temp-file path below has been verified directly against `origin/main` (`d3edce99`). Smart Agent is invited to verify live source and refine or push back on any internal seam if a cleaner design exists.

---

## 1. Objective & Strict Scope Boundary

Resolve **Hardening PR 1** from the dual-AI audit adjudication (`20df6759`) across the download pipeline, failed-task store, retry planner, and process-safe JSON persistence:
- **A-03 (P1 High, Dual-Confirmed + Compounded):** Fix Windows `failed_tasks_process_lock` hard-failing after ~10s (`msvcrt.LK_LOCK`), replace `threading.get_ident()` temp filename in `save_failed_records()`, and stop holding `_FAILED_TASKS_LOCK` + OS lock across multi-GB SHA-256 hashing/unlinking in `RawCleanup.remove_verified()`.
- **A-05 (P1 Med-High):** Preserve AssetBundle provenance (`content_md5`, `manifest_name`, `truth_version`) in `retry_task_key()` so distinct conversion retries are never suppressed, verify restored `content_md5` (not just file size) before classifying local raw files as ready for conversion-only retry, and reject CDB retry records with `size <= 0` cleanly (`A-23` L1).
- **A-09 (P2 Med, Dual-Confirmed):** Make `versions.json` (`src/version_finder.py`), `export_changed_master_translation_entries()` (`src/delta_update.py`), and `RuntimeSettings.save()` (`src/config.py`) safe across concurrent processes using unique `tempfile.mkstemp()` staging + cross-process locking on `versions.json` and `kyouka_config.json` (plus `errno` filtering on Windows `LK_NBLCK` in `src/delta_update.py`).
- **A-10 (P2 Med):** Wrap `RobustDownloader` and the three executor pools (`download_pool`, `inspect_pool`, `convert_pool`) in `Dataminer._run_pipeline()` inside `try / finally` from the moment each resource is allocated so early exceptions in `_emit_telemetry` / `_emit_stage` / `_emit_log` or pool setup never leak HTTP sessions or worker threads/processes.

### Files Strictly In Scope
1. `src/failed_task_store.py` (A-03)
2. `src/dataminer.py` (A-03 cleanup lock release + A-10 `_run_pipeline` `try/finally` lifecycle)
3. `src/raw_cleanup.py` (A-03 — only if a small helper/docstring adjustment is needed; keep `RunCancellation` semantics intact!)
4. `src/retry_planner.py` (A-05 + A-23 L1)
5. `src/version_finder.py` (A-09)
6. `src/delta_update.py` (A-09 + Windows `LK_NBLCK` `errno` guard)
7. `src/config.py` (A-09)
8. Lean focused regressions in existing test files (reuse fixtures; no bloated new test walls):
   - `tests/test_dataminer_planners.py` (A-03 lock + `mkstemp` + A-05 retry pairing & MD5 verify)
   - `tests/test_pipelined_dataminer.py` (A-03 non-blocking lock during cleanup + A-10 early callback exception closes `dl` & pools)
   - `tests/test_version_finder.py` (A-09 cross-process `versions.json` serialization & unique staging)
   - `tests/test_delta_update.py` (A-09 unique staging for `export_changed_master_translation_entries`)
   - `tests/test_config_migration.py` (A-09 concurrent/atomic `RuntimeSettings.save` using `mkstemp`)

### Files Strictly Out of Scope
- `src/gui.py`, `src/ui/*`, `src/asset_bundle.py`, `src/unity_text.py`, `src/cdb_*`, `src/coneshell_v3.py`, `src/cdn_explorer_tree.py`, `src/intent_resolver.py`, `src/cli.py`. (Those belong to Hardening PR 2 & PR 3.)

---

## 2. Source-Verified Design Details

### 2.1 A-03 — Non-Blocking Windows Failed-Task Lock + Cleanup Lock Isolation

#### Part 1: `src/failed_task_store.py`
Current verified code (`6fb02273`):
- `failed_tasks_process_lock(path: Path)` calls `msvcrt.locking(lock_file.fileno(), msvcrt.LK_LOCK, 1)` on Windows, which retries only ~10 times (~10 seconds) and then raises `OSError(errno.EDEADLK)` — losing pending failure writes in `_run_pipeline`'s `finally` block whenever another process holds the lock >10s.
- `save_failed_records()` stages writes via `queue_path.with_name(f".{queue_path.name}.{threading.get_ident()}.tmp")`, which can collide across independent processes with matching thread IDs.

Required fix:
1. Replace `msvcrt.LK_LOCK` in `failed_tasks_process_lock()` with a non-blocking poll loop matching `src/db_updater.py::_master_db_update_lock`:
   - Poll `msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)` on `os.name == "nt"` (and `fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)` on POSIX when optional `timeout` is given, or keep `LOCK_EX` when `timeout is None` — even better: unify both with optional `timeout: float | None = None`, default `None` for 100% backward compatibility!).
   - On Windows `OSError`: only retry when `exc.errno in {errno.EACCES, errno.EAGAIN, errno.EDEADLK}`; re-raise any other `OSError` immediately! Sleep `0.05`s between polls.
   - Keep zero sentinel-byte writes on Windows (byte 0 beyond EOF works cleanly without first-write races).
2. In `save_failed_records()`, replace `.{queue_path.name}.{threading.get_ident()}.tmp` with `tempfile.mkstemp(prefix=f".{queue_path.name}.", suffix=".tmp", dir=queue_path.parent)`, write + `flush()`, `os.replace(temporary, queue_path)`, and `unlink(missing_ok=True)` in `finally`.
3. Also add `with FAILED_TASKS_LOCK, failed_tasks_process_lock(queue_path):` around `load_failed_records(queue_path)`? **Be careful!** Remember `save_failed_records()` calls `load_failed_records(queue_path)` while ALREADY holding `failed_tasks_process_lock(queue_path)`! On Windows, calling `msvcrt.locking` twice on a second open handle to the same lock file in the same process **deadlocks**!
   - Therefore, keep `load_failed_records()` holding `FAILED_TASKS_LOCK` (RLock) ONLY — OR split `_load_failed_records_unlocked()` for `save_failed_records()` while `load_failed_records()` relies on atomic `os.replace()` (which is already atomic on both POSIX and Windows). Keeping `load_failed_records()` lock-free on the OS lock file avoids any re-entrant Windows self-deadlock AND ensures GUI `Refresh Failed List` never blocks on another process!

#### Part 2: `src/dataminer.py` + `src/raw_cleanup.py` — Never Hold Failed-Task Locks Across Multi-GB SHA-256 Hashing
Current verified code (`fd000518` / `6fb02273`):
In `Dataminer._run_pipeline()` after worker shutdown and final failed-task flush:
```python
queue = runtime_state_path("failed_tasks.json")
with _FAILED_TASKS_LOCK, _failed_tasks_process_lock(queue):
    pending = self.load_failed_records(path=queue)
    cleanup.remove_verified(pending, warn, effective_cancel_event)
```
Why this is severe:
- `cleanup.remove_verified(...)` re-reads and SHA-256-hashes EVERY downloaded raw file (potentially multi-GB of `.usm`/`.awb`/`.unity3d`) while holding BOTH `_FAILED_TASKS_LOCK` (freezing GUI `Refresh Failed List` / `Clear Failed List` / another thread) AND `_failed_tasks_process_lock(queue)` (blocking every other Kyouka process for minutes).

Clean, race-safe fix (verify against `tests/test_pipelined_dataminer.py`!):
- Split `RawCleanup.remove_verified(...)` OR perform the heavy I/O (output stamp checks + full SHA-256 verification of each original) **OUTSIDE** `_FAILED_TASKS_LOCK` and `_failed_tasks_process_lock(queue)`, and acquire the locks ONLY for brief, fast snapshots/checks:
  1. **Snapshot 1 (brief lock or atomic read):** Load `pending_before = self.load_failed_records(path=queue)` under `_FAILED_TASKS_LOCK, _failed_tasks_process_lock(queue)` (microseconds) and release the lock immediately.
  2. **Heavy verification pass (ZERO locks held!):** For each eligible candidate in `cleanup.outputs` not in `pending_before`:
     - Verify outputs (`_checked_path`, not shared, `_stamp(dest) == stamp`).
     - Verify original (`_checked_path`, `_local_file_integrity` full SHA-256 digest == `original.digest`, `_stamp` unchanged).
     - Check `cancel.is_set()` frequently.
     - Collect verified candidates ready to unlink (or verify one-by-one outside the lock).
  3. **Fast final recheck & unlink per verified item (microsecond lock per item, or brief lock over the verified batch):**
     - Re-acquire `_FAILED_TASKS_LOCK, _failed_tasks_process_lock(queue)` briefly:
       - Re-read `pending_now = self.load_failed_records(path=queue)` (validating malformed identities fail-closed just like today!).
       - Check that the item is still NOT referenced in `pending_now`, re-check `_stamp(path) == original.stamp` (fast `lstat()`, zero hashing!), call `cancel.commit_cleanup()` on the first irreversible unlink, check `not cancel.is_set()`, and `path.unlink()`.
     - Release the lock immediately!
- **Critical compatibility check:** Inspect `tests/test_pipelined_dataminer.py::test_cleanup_requires_fresh_verified_outputs_and_a_clean_terminal_run` and `test_cleanup_rejects_shared_paths_and_cancel_during_final_digest`!
  - Notice those tests also call `cleanup.remove_verified(failures, warn, cancel)` **directly** as a standalone method (passing `failures: list[dict]`)!
  - Therefore: keep `RawCleanup.remove_verified(self, failures, warn, cancel)` backward-compatible for direct callers, AND add an optional `load_failures: Callable[[], list[dict[str, Any]]] | None = None` or a dedicated two-phase helper (e.g. `verify_candidates(...)` + `unlink_verified(...)`, or `remove_verified_with_lock(load_pending_under_lock, ...)` / `with_queue_lock` context manager factory) so `Dataminer._run_pipeline()` NEVER holds `_FAILED_TASKS_LOCK` or `_failed_tasks_process_lock` during `_local_file_integrity()` SHA-256 hashing, while direct callers of `cleanup.remove_verified([], warn, cancel)` keep working with 100% identical behavior!
  - Double-check `test_cleanup_rejects_shared_paths_and_cancel_during_final_digest` (which patches `src.raw_cleanup._local_file_integrity` and sets `cancel` during verification): ensure cancellation during the unlocked SHA-256 verification still aborts BEFORE `commit_cleanup()` and leaves the raw file intact!

---

### 2.2 A-05 — Retry Provenance Pairing Key & Content-MD5 Verification (+ CDB `size <= 0` Guard)

Current verified code in `src/retry_planner.py` (`6fb02273`):
1. **Bug A-05a (`retry_task_key`, L97–110):**
   ```python
   def retry_task_key(record: Mapping[str, Any], default_content_profile: str) -> RetryTaskKey:
       raw_path = str(record.get("raw_path") or record.get("local_path") or "")
       return (
           str(record.get("kind", "") or "").casefold(),
           raw_path.replace("\\", "/").casefold(),
           str(record.get("hash", "") or "").casefold(),
           str(record.get("file_filter", "") or ""),
           bool(record.get("literal", False)),
           str(record.get("asset_content_profile", default_content_profile)),
       )
   ```
   - Drops `content_md5`, `manifest_name`, and `truth_version`! If a download failure for `(a/x.unity3d, md5=AAA, tv=100)` coexists with a conversion failure for `(a/x.unity3d, md5=BBB, tv=101)` (same pool token/path or refreshed manifest), `paired = retry_task_key(record) in download_task_keys` falsely pairs them and skips the conversion retry!
   - **Fix:** Extend `retry_task_key()` (and `RetryTaskKey` type alias) to 9 fields including:
     - `str(record.get("content_md5", "") or "").casefold()`
     - `str(record.get("manifest_name", "") or "").casefold()`
     - `str(record.get("truth_version", "") or "")`
   - Wait: verify `tests/test_dataminer_planners.py::test_retry_keys_preserve_active_profile_default_distinct_from_store_identity`! That test asserts the exact tuple returned by `retry_task_key(rec, ...)`. Update that assertion cleanly alongside new provenance-differentiation assertions.
2. **Bug A-05b (`plan_cdn_conversion_retry_group` & `build_retry_telemetry_plan`):**
   - Currently checks ONLY:
     ```python
     actual_size = item.path.stat().st_size if item.path.is_file() else 0
     raw_is_current = actual_size > 0 and (size <= 0 or actual_size == size)
     ```
   - Ignores `getattr(item, "content_md5", "")`! A same-size corrupted/stale AssetBundle on disk is treated as `ready_targets`, fed to conversion-only retry, and falsely resolves the failure record without re-downloading valid bytes from CDN.
   - **Fix:** Extract a small shared helper `_local_raw_file_matches_target(item: ConvertibleRetryTarget) -> bool` used by BOTH `plan_cdn_conversion_retry_group()` AND `build_retry_telemetry_plan()`:
     - Check `item.path.is_file()` and `actual_size > 0` and `(size <= 0 or actual_size == size)`.
     - If `expected_md5 := str(getattr(item, "content_md5", "") or "").strip().casefold()`:
       - Compute streaming MD5 of `item.path` (`hashlib.md5(usedforsecurity=False)` in 1 MiB chunks) and require `actual_md5 == expected_md5`!
       - On `OSError`, return `False`.
     - When `raw_is_current` is `False` and not paired with a download retry, the item routes to `missing_bundles` / CDN recovery (`DownloadMode.SKIP`, which re-downloads and verifies MD5!).
     - Update the paired-missing warning message slightly (e.g., `"raw file is still missing or does not match the manifest size/MD5 after the download retry; conversion remains queued."`) — verify no existing test asserts the exact old substring without `"size"`.
3. **Co-located A-23 L1 (`build_retry_target`, L127–165):**
   - For `kind == "cdb"`, `CdbFile(...)` already validates positive size/MD5 inside `CdbFile.__init__`, or verify `size <= 0` raises `ValueError("CDB manifest entries must declare a positive exact size.")` explicitly before constructing `CdbFile`. (Confirm live `src/files/cdb_file.py` vs `build_retry_target`.)

---

### 2.3 A-09 — Process-Safe Persistence (`versions.json`, Delta Export, `kyouka_config.json`)

1. **`src/version_finder.py` (`_publish_version` & `versions.json`):**
   - Current verified code (`266ad448`): holds only process-local `_VERSION_CACHE_LOCK` and writes `path.with_name(f".{path.name}.{get_ident()}.tmp")`. Two Kyouka processes (e.g., GUI + headless `--update-master-db`) can race on read-merge-write or collide on `.versions.json.<tid>.tmp`!
   - **Fix:**
     - Add a persistent cross-process lock `_version_cache_process_lock(path: Path)` (same non-blocking `msvcrt.LK_NBLCK` retry on `{EACCES, EAGAIN, EDEADLK}` on Windows / `fcntl.flock(LOCK_EX)` on POSIX, locking `.{path.name}.lock` with zero sentinel write).
     - Hold `_VERSION_CACHE_LOCK` + `_version_cache_process_lock(path)` inside `_publish_version()` across `_load_version_cache(path, writing=True)` -> monotonic/stale check -> `tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)` -> write/flush -> `_check_cancel(cancel_event)` -> `os.replace(temporary, path)`.
     - **Important test seam check!** Inspect `tests/test_version_finder.py`:
       - `test_cancellation_after_staging_retains_original` patches `Path.write_text` AND asserts `list(self.path.parent.iterdir()) == [self.path]`!
       - `test_replace_failure_preserves_previous_cache` patches `Path.replace` AND asserts `list(self.path.parent.iterdir()) == [self.path]`!
       - **CRITICAL CATCH:** Look at those two existing tests in `tests/test_version_finder.py` (L275–297)!
         1. They assert `list(self.path.parent.iterdir()) == [self.path]` — if a persistent `.versions.json.lock` is created in `self.path.parent`, those two assertions will see `[.versions.json.lock, versions.json]` instead of `[versions.json]`!
         2. They patch `Path.write_text` and `Path.replace` — if we switch to `os.fdopen` + `os.replace`, those monkeypatches would stop intercepting unless either we write via `temporary.write_text(...)` + `temporary.replace(path)` (after closing the `mkstemp` fd, exactly like `src/db_updater.py::_create_unique_staging_path`!) AND update the two directory-listing assertions in `tests/test_version_finder.py` to allow the persistent `.versions.json.lock` while confirming zero `.tmp` leftovers!
         - Using `fd, tmp_name = tempfile.mkstemp(...); os.close(fd); temporary = Path(tmp_name)` followed by `temporary.write_text(...)` and `temporary.replace(path)` preserves BOTH `Path.write_text` and `Path.replace` test seams cleanly AND gives globally unique process-safe staging!
         - Update the two `iterdir()` checks in `tests/test_version_finder.py` to assert no `*.tmp` files remain and only expected `{self.path.name, f".{self.path.name}.lock"}` exist!

2. **`src/delta_update.py` (`export_changed_master_translation_entries` & `_state_transaction_lock`):**
   - Inspect live `export_changed_master_translation_entries()` around line 718: replace fixed `.tmp` filename with unique `tempfile.mkstemp(prefix=f".{destination.name}.", suffix=".tmp", dir=destination.parent)`, write + flush, atomic `os.replace(temporary, destination)`, and `unlink(missing_ok=True)` in `finally`.
   - In `_state_transaction_lock()`: on Windows `LK_NBLCK` `except OSError as exc:`, add `if exc.errno not in {errno.EACCES, errno.EAGAIN, errno.EDEADLK}: raise` so unexpected OS errors (bad fd, disk fault) don't spin forever! (Also remove any leftover sentinel write if still present — `4170e41a` already removed it; verify in live source.)

3. **`src/config.py` (`RuntimeSettings.save`):**
   - Current verified code (`98a8a18b`): uses fixed `temporary = target.with_name(target.name + ".tmp")` with no cross-process lock.
   - **Fix:**
     - Add an in-process `threading.RLock()` + persistent cross-process lock `.{target.name}.lock` (non-blocking `msvcrt.LK_NBLCK` poll on Windows with `errno` check; `fcntl.flock(LOCK_EX)` on POSIX).
     - Allocate a unique staging file via `tempfile.mkstemp(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent)`, close the fd (or write via `os.fdopen` + `flush()` + `os.replace(temporary, target)`), and clean up `temporary.unlink(missing_ok=True)` in `finally`.
     - Check `tests/test_config_migration.py` and `tests/test_gui_settings_and_presets.py` to ensure no test asserts `list(dir.iterdir()) == [config_path]` without tolerating `.kyouka_config.json.lock` (update any such strict assertion if found, asserting zero `*.tmp` leftovers).

---

### 2.4 A-10 — `_run_pipeline()` Resource Lifecycle Safety (`src/dataminer.py`)

Current verified structure in `Dataminer._run_pipeline()` (`ef2ff663` / `fd000518`):
- `dl = RobustDownloader(...)`, `download_pool = ThreadPoolExecutor(...)`, `inspect_pool = _StreamingStagePool(...)`, `convert_pool = _StreamingStagePool(...)` are instantiated BEFORE the main `try:` block, with `_emit_stage(...)`, `_emit_telemetry(...)`, `_emit_log(...)`, and `AssetInventory(...)` / `BundleContentIndex(...)` initialization occurring between allocation and `try:`.
- If a caller's `callbacks.on_telemetry` / `on_stage` / `on_log` raises, or if constructing a later pool fails, previously created `dl` (HTTP sessions) and `download_pool` / `inspect_pool` / `convert_pool` are leaked without `.close()` / `.shutdown()`.

Required fix:
- Initialize `dl: RobustDownloader | None = None`, `download_pool: ThreadPoolExecutor | None = None`, `inspect_pool: _StreamingStagePool | None = None`, `convert_pool: _StreamingStagePool | None = None` BEFORE the outer `try:`.
- Enter the outer `try:` **before** allocating `dl`, `download_pool`, `inspect_pool`, `convert_pool`, and before invoking `_emit_stage` / `_emit_telemetry` / `_emit_log` after setup.
- In `finally:`, safely guard each teardown with `if pool is not None:` and `if dl is not None:` (keeping existing `cleanup = None` on pool shutdown exception, `content_index.save()` flush, failed-task flush, and CDB provenance report intact!).
- Verify zero behavioral change on normal runs, cancellation, and `BrokenProcessPool` recovery.

---

## 3. Lean Verification & Test Plan

Keep tests focused, deterministic, zero-network, and zero-JP:
1. **`tests/test_dataminer_planners.py`:**
   - A-03: verify `save_failed_records` uses unique staging files (zero `.{name}.{tid}.tmp` pattern; concurrent/spawned process serialization under `failed_tasks_process_lock` with `LK_NBLCK` retry on `EACCES`/`EDEADLK`, and immediate re-raise on unexpected `OSError` like `EBADF`).
   - A-05: verify `retry_task_key()` distinguishes distinct `content_md5`, `manifest_name`, and `truth_version` so a download failure does NOT suppress a distinct conversion retry; verify `plan_cdn_conversion_retry_group()` and `build_retry_telemetry_plan()` reject a same-size, wrong-MD5 local AssetBundle as NOT ready (routing it to `missing_bundles` for CDN re-download) while accepting a matching-size, matching-MD5 bundle.
2. **`tests/test_pipelined_dataminer.py`:**
   - A-03: verify during `RawCleanup` SHA-256 verification (`_local_file_integrity` hook), `_FAILED_TASKS_LOCK` is NOT held (a second thread can acquire `_FAILED_TASKS_LOCK` and call `load_failed_records` without blocking!), AND if a new failure referencing the raw file is written before final unlink, the brief re-check preserves the raw file!
   - A-10: inject an exception inside `callbacks.on_telemetry` (or `on_stage`) right after `RobustDownloader` / `ThreadPoolExecutor` creation in `_run_pipeline()`, asserting `dl.close()` and `pool.shutdown(...)` are still called cleanly in `finally`.
3. **`tests/test_version_finder.py`:**
   - A-09: spawned-process concurrent `_publish_version` test across two processes publishing distinct hosts (JP + EN) and monotonic versions for JP without losing updates or leaving `.tmp` files; update the two `iterdir()` assertions cleanly for `.versions.json.lock`.
4. **`tests/test_delta_update.py`:**
   - A-09: verify `export_changed_master_translation_entries()` writes via unique `mkstemp` staging (no fixed `.tmp` file) and cleans up on error without clobbering an existing export.
5. **`tests/test_config_migration.py`:**
   - A-09: spawned-process concurrent `RuntimeSettings.save()` test confirming valid JSON, zero corruption, and zero leftover `.tmp` files.

---

## 4. Execution Split (Quota-First Contract)

- **Phase 1 — Smart Agent (Tier 4, Core Engineering):**
  - Fetch `origin/main` and create clean worktree/branch `fix/hardening-pr1-pipeline-retry-persistence` from `d3edce99ada37aa03d697eb14b4b87b9a8fe2535` (`v1.0.144`; leave `D:\Kyouka-Asset-Explorer-Beta` untouched).
  - Critically review this plan against live source, implement Sections 2–3 cleanly, run `py -3.12 -m py_compile` + targeted focused `unittest` on the modified test files (NOT full discovery), and stop.
  - Publish implementation handoff report to `ImaterialC/A/Kyouka-Asset-Explorer-Beta/Reports/2026-12-26-hardening-pr1-implementation-report.md`.
- **Phase 2 — Chores Agent (Tier 3):**
  - Run focused suites (`test_dataminer_planners`, `test_dataminer_workers`, `test_pipelined_dataminer`, `test_download_reliability`, `test_version_finder`, `test_startup_probe`, `test_delta_update`, `test_config_migration`), Ruff, zero-JP scan, `compileall`, import gates, full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`), and a real-program CLI/smoke check.
  - Sync version to `1.0.145` (`src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/DOWNLOAD_PIPELINE.md`, `docs/ledger/DELTA_AND_GUI.md`), commit & push branch, and publish verification report to `ImaterialC/A`.
- **Phase 3 — Lead Web AI (Tier 1):**
  - Open PR, audit exact head + hosted Windows/Ubuntu CI, squash-merge `v1.0.145`, and immediately write the plan & prompt for Hardening PR 2 (`v1.0.146`) without ping-ponging.
