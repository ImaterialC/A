# `v1.5.0` Release Cut — Live Tk Gate Repair Report

- **Date:** 2026-12-25
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` (`D:\Misora-Editor`) @ `main` `df257c4b5a0428217350f0a51ac72e7dee449239` (uncommitted working tree, now **21 modified files**, `0` untracked)
- **Triggering Failure Report:** `D:\A\Misora\Reports\2026-12-25_V150_Release_Cut_Verification_Report.md` (Step 8 Live Tk gate: `59 PASS, 2 FAIL, 1 ERROR`)

---

## Root Causes & Surgical Fixes

1. **`test_probe_2_mtl_translate_all_bounded_workers_backpressure_and_shared_ssl` (`cur_peak == 0`) & `test_stress_3b_mtl_cancel_pending_futures_and_stale_rejection` (`AttributeError: 'NoneType' object has no attribute 'is_set'`)**
   - **Root cause:** Both legacy S01/S08 tests exercise external MTL worker-pool backpressure and cancellation directly by calling `_on_mtl_all_script_translate_all()` followed by `time.sleep(0.08)` without pumping Tk. Since `PA-05a` introduced `MTLConfig.use_xuat_cache = True` by default, `_on_mtl_all_script_translate_all()` deferred into async `ui.xuat_cache.refresh(..., on_terminal=ready)` and returned before initializing `_mtl_all_batch_cancel` or starting any worker threads.
   - **Fix:** Explicitly set `self.app.mtl_config.use_xuat_cache = False` inside `tests/test_v15_s01_stability_remediation.py` (`test_probe_2`) and `tests/test_v15_s08_release_gate_stress.py` (`test_stress_3b`), matching `PA-05a`/`PA-05b` external-MTL test convention without altering `PA-05a` production gating.

2. **`test_probe_6_logger_close_idempotent_full_queue_and_post_close_log` (`_file_queue.empty()` was `False`)**
   - **Root cause:** Shutdown race in `core/logger.py:MisoraLogger.close()` and `_file_writer_loop()`. After `flush(timeout=1.0)` returned and `_stop_event.set()` fired, the writer thread could break out of `_file_writer_loop()` on `queue.Empty` while `t.is_alive()` was still `True` on the main thread, causing `self._file_queue.put_nowait(None)` to leave an orphaned `None` sentinel in `_file_queue` (or leaving unflushed entries behind on slow-disk full-queue timeout).
   - **Fix (`core/logger.py`):**
     - In `_file_writer_loop()`: exit cleanly (`task_done()` + `break`) when `entry is None or self._stop_event.is_set()` (normal writes still drain during `flush(timeout=1.0)` before `_stop_event.set()`).
     - In `close()`: once `t is None or not t.is_alive()`, clear `self._writer_thread = None` and drain any remaining orphaned sentinel/items from `self._file_queue` under `self._writer_lock`.

---

## [HANDOFF: READY FOR TESTING & CHORES]

- **Changes (3 repair files added to the 18 Release Cut files = 21 total modified files):**
  - `core/logger.py`: `MisoraLogger._file_writer_loop()`, `MisoraLogger.close()`
  - `tests/test_v15_s01_stability_remediation.py`: `test_probe_2_mtl_translate_all_bounded_workers_backpressure_and_shared_ssl`
  - `tests/test_v15_s08_release_gate_stress.py`: `test_stress_3b_mtl_cancel_pending_futures_and_stale_rejection`
- **Targeted Verification Run (Windows / Python 3.12, `-B -W error::SyntaxWarning`):**
  - BOM-safe compile on 3 repaired `.py` files: `COMPILE PASS: 3`
  - Targeted 3-test run (`test_probe_2`, `test_probe_6`, `test_stress_3b`): **`3/3 PASS`** (`Ran 3 tests in 18.577s — OK`)
- **Test Focus (Unverified full-gate rerun):**
  - Full 21-file preflight, Step A compile, Rule 22, 4-module runtime version parity, Step B caps/icons, all 43 Step D headless suites (note `core/logger.py` changed!), full 9-suite Live Windows Tk & hygiene gate, and N-4 symbol index regeneration (must include both `__init__.py` and `core/logger.py` in Commit 1 before Commit 2 N-4).
- **Remaining Chores:** Rerun full release verification gate with the 21-file allowlist; if all green, record actual counts in `PROJECT_STATE.md` / `CHANGELOG.md` / `docs/project/MILESTONES.md`, commit 1 (21 files) -> commit 2 (N-4) on `release/v1.5.0`, `--no-ff` merge to `main`, push, hygiene, wait for Hosted CI green, push annotated tag `v1.5.0`, and publish updated verification report to `ImaterialC/A`.
