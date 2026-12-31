# PR #157 Final Polish Report (`feat/wave3b-popup-tray-ux-1.0.106`)

- **Branch:** `feat/wave3b-popup-tray-ux-1.0.106`
- **Previous HEAD:** `0a01a23fb9faecba57db50947bb9958476cde045`
- **New HEAD SHA:** `c5f23faef5eb4c78a6cf9229c10ddc185c6dfa80`
- **Version:** `1.0.106` (kept unchanged; PR not merged)
- **Push Target:** `origin/feat/wave3b-popup-tray-ux-1.0.106`

---

## Changes Applied

### 1. P1-1 — Defer Modal Completion Dialog While Taskbar-Minimized
- **`src/ui/tray_controller.py::resolve_completion_attention()`**:
  - Updated hidden-window attention policy (`not bring_to_front_on_finish`) to return:
    - `"flash_taskbar": bool(is_minimized)` (taskbar flash only when minimized to taskbar, not when withdrawn in tray)
    - `"defer_dialog_until_restore": bool(in_tray or is_minimized)` (defer modal dialog for both tray and taskbar-minimized states)
- **`src/gui.py`**:
  - Bound `<Map>` on `self.root` (`self.root.bind("<Map>", self._on_root_mapped, add="+")`).
  - Added `self._on_root_mapped(event=None)` (guarded to `event.widget is self.root`) and `self._consume_pending_completion_dialog()` (only surfacing `_pending_completion_data` when `not _in_tray`, `not _is_window_minimized()`, `not _busy`, and `not _close_when_idle`).
  - Reused `self._consume_pending_completion_dialog()` in `self._restore_from_tray()`.
  - Cleared `self._pending_completion_data = None` before calling `self._restore_from_tray()` in `self._on_pipeline_finished()` when `attention["restore_window"]` is `True`.

### 2. P2-1 — Invalidate Stale `_pending_completion_data` on New Run Start & Close
- **`src/gui.py`**:
  - Cleared `self._pending_completion_data = None` in `self._run_in_background()` before launching the worker thread.
  - Cleared `self._pending_completion_data = None` on the `_close_when_idle` early return in `self._on_pipeline_finished()`.

### 3. P2-2 — Once-Only Close Callback Symmetry in `DownloadCompleteDialog`
- **`src/ui/completion_dialog.py`**:
  - Separated `self._anim_stopped: bool = False` from `self._closed: bool = False` and `self._close_callback_fired: bool = False`.
  - Added `_notify_closed_once()` invoked from both `close()` and `_on_destroy()` so `_on_close_callback()` executes exactly once regardless of whether closure happens via `close()`, buttons, or direct `window.destroy()`.
  - Updated `_cleanup_animation()` to set `self._anim_stopped = True` (instead of `self._closed = True`), preventing transient errors in `_step_animation()` from marking the dialog closed or suppressing `_on_close_callback()` on later destroy.

### 4. P2-3 — Four Micro-Hardenings
- **`src/ui/completion_dialog.py::format_elapsed_duration()`**: checked `round(total, 1) < 60.0` before formatting `f"{total:.1f}s"`, so `59.96` formats as `"1m 00s"`.
- **`src/ui/completion_dialog.py::DownloadCompleteDialog._load_gif()`**: switched from `ImageOps.contain(...)` to downscale-only `rgb = bg.convert("RGB"); rgb.thumbnail(MAX_GIF_SIZE, Image.Resampling.LANCZOS)` so `240x130` `Done1.gif` renders at native `240x130` without upscaling.
- **`src/ui/completion_dialog.py::resolve_completion_output_dir()`**: changed `bool(cdb_post_summary.get("export_nonstory", True))` to `bool(cdb_post_summary.get("export_nonstory", False))`.
- **`src/gui.py::_minimize_to_tray()`**: rolled back `self._in_tray = False` and called `tray.stop()` if `self.root.withdraw()` raises after `tray.show()` succeeded, before falling back to `self.root.iconify()`.

### 5. Regression Tests (`tests/test_completion_popup_and_tray.py`)
- Updated `test_completion_helpers_formatting_headers_and_output_resolution` (`59.94`, `59.96`, and omitted `export_nonstory` fallback).
- Extended `test_download_complete_dialog_lifecycle_cdb_section_and_actions` (native `240x130` GIF frame size check, transient animation error check, and once-only `on_close_callback` on direct `win.destroy()` followed by `dlg.close()`).
- Extended `test_tray_controller_pystray_absent_and_active_lifecycle` (`withdraw()` exception rollback stopping tray and calling `iconify()`).
- Updated `test_completion_attention_policy_and_tray_restore_queue_handling` (updated `resolve_completion_attention` expectations, added taskbar-minimized `iconic` deferral + `<Map>` restore verification, child `<Map>` ignore check, and stale pending clearing when `bring_to_front_on_finish=True`).
- Added `test_new_background_run_and_close_when_idle_invalidate_stale_pending_completion_data`.

---

## Validation Results

1. **Compile check:**
   `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> **Passed** (`exit 0`).
2. **Focused GUI & Tray Suite:**
   `python -m unittest tests.test_completion_popup_and_tray tests.test_preset_capabilities_and_ui tests.test_gui_localization tests.test_gui_settings_and_presets tests.test_startup_splash -v` -> **Ran 93 tests in 2.643s — OK (93 passed, 0 failed, 0 skipped)**.
3. **Full Suite:**
   `python -m unittest discover -s tests -v` -> **Ran 680 tests in 114.783s — 679 passed (5 skipped), 1 failure**:
   - Unrelated external-sample SHA-256 mismatch in `test_story_sample_acceptance.RealStorySampleAcceptanceTests.test_nine_additional_story_prefix_samples_parse_without_modification (sample='0000011.unity3d')`: local `D:\Kyouka-Reference\sample\0000011.unity3d` SHA-256 `28ca31611e36668589aa691633d51591d2e4338a40c14edf47c1559f9b148e73` != expected `4c6e682d9f09b996e769ce533e7443c1aef06c42fcf999f5cf0e2f1b63523494`.
