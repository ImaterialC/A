# Wave 3B (`1.0.106`) Execution Report — Issue #151 PR B

- **Branch:** `feat/wave3b-popup-tray-ux-1.0.106` (branched from `origin/main` @ `81cf3392681a7cc05fbd2ee588131c29caedf621`)
- **Pushed Commit SHA:** `0a01a23fb9faecba57db50947bb9958476cde045`
- **Status:** Pushed to `origin/feat/wave3b-popup-tray-ux-1.0.106` (not merged)
- **Version Bump:** `1.0.105` -> `1.0.106` (`src/__init__.py`, `README.md`, `LEDGER.md`)

---

## `assets/Done1.gif` Optimization Metrics

- **Source:** `D:\Kyouka-Reference\Done1.gif` (`3,649,488` bytes, `498x270`, `52` frames, `120 ms`/frame)
- **Bundled Output:** `assets/Done1.gif`
  - **Size:** `429,614` bytes (`419.5 KiB` — strictly `<= 512,000` bytes / `500 KB`)
  - **Dimensions:** `240 x 130` px
  - **Frames:** `26` frames (`240 ms`/frame, `loop=0`, 128-color shared palette, `optimize=True`)

---

## `git diff --stat origin/main..HEAD`

```text
 IMPLEMENTATION_STATUS.md                 |   2 +-
 LEDGER.md                                |   2 +-
 README.md                                |   2 +-
 assets/Done1.gif                         | Bin 0 -> 429614 bytes
 docs/ledger/DELTA_AND_GUI.md             |  12 +-
 src/__init__.py                          |   2 +-
 src/config.py                            |   6 +
 src/gui.py                               | 307 ++++++++++++-
 src/ui/__init__.py                       |  40 +-
 src/ui/completion_dialog.py              | 535 ++++++++++++++++++++++
 src/ui/tray_controller.py                | 231 ++++++++++
 tests/test_completion_popup_and_tray.py  | 734 +++++++++++++++++++++++++++++++
 tests/test_preset_capabilities_and_ui.py |  16 +-
 tests/test_startup_splash.py             |   4 +-
 14 files changed, 1854 insertions(+), 39 deletions(-)
```

---

## Contract Checklist (`151-F6..F10`)

- [x] **`151-F6` Unified Completion Dialog & Header/Menu Cleanup:**
  - Created `DownloadCompleteDialog` in `src/ui/completion_dialog.py` (decoupled from `src/gui.py`).
  - Displays run header (`Datamine Complete`, `Datamine Complete (with warnings/failures)`, `Datamine Cancelled`), elapsed duration (`_run_started_monotonic`), counters (`Downloaded`, `Skipped`, `Converted`, `Failed DL`, `Failed Conv`, plus `Content Filtered` when `> 0`), and unified `Master Data (CDB C1/C2)` section when `summary.cdb_post_summary` is present (replacing duplicate `_show_cdb_completion_dialog()` call in `_on_pipeline_finished()`, while preserving standalone local `Decode / Export 0003.cdb Now`).
  - Action buttons: **Open Kyouka Output** (resolving `cdb_post_summary["export_dir"]` when non-Story CDB export succeeded, else `settings.resolve_output_dir()`) and **Explore Again** (switches cleanly back to Download tab).
  - Removed top-right `Open Folder` button beside `TruthVersion` from header; added `Open Output Folder...` and separator + `Exit Kyouka` to top `Options` menu while keeping existing alias entries (`0, 1, 3`) intact.
- [x] **`151-F7` Animated GIF Optimization & Lifecycle Safety:**
  - Optimized `assets/Done1.gif` (`429,614` bytes, `240x130`, `26` frames).
  - `DownloadCompleteDialog` caps decoded frames (`<= 40`), degrades gracefully to a static banner when Pillow or GIF is absent/headless, tracks at most one `_anim_after_id` handle, and cancels it via `after_cancel()` + clears `_frames` on `<Destroy>` and `close()`.
- [x] **`151-F8` Safe Close (`X`) State Machine & Footer Control:**
  - Added `Minimize to Tray` footer button beside `Cancel` (enabled when busy, disabled when idle).
  - Implemented `resolve_close_action()` in `src/ui/tray_controller.py`: `force_quit=True` always exits (draining cancelled worker if busy + stopping tray icon); `minimize_to_tray_on_close=True` minimizes to tray; default `minimize_to_tray_on_close=False` exits immediately when idle and prompts `Yes` (minimize to tray) / `No` (cancel & drain + exit) / `Cancel` (stay open) when busy.
- [x] **`151-F9` Optional Lazy Tray Controller & Completion Attention Policy:**
  - `TrayController` lazily imports `pystray` only inside `show()`, degrades cleanly to `root.iconify()` when `pystray` is absent/unavailable, uses `assets/kyouka.ico`, exposes `Restore Kyouka` (default) and `Quit / Exit Kyouka`, marshals `"tray_restore"` / `"tray_quit"` strictly via `_ui_control_queue`, and stops/removes the icon on both restore and exit.
  - Added opt-in `minimize_to_tray_on_close` and `bring_to_front_on_finish` (both default `False`, validated in `RuntimeSettings.load`, exposed in `Settings` with explicit tooltips).
  - Default `bring_to_front_on_finish=False` notifies via tray toast (`notify`) and Windows taskbar flash (`FlashWindowEx` via `ctypes` on `os.name == "nt"`, no-op elsewhere) without stealing focus; opt-in `bring_to_front_on_finish=True` restores and raises `DownloadCompleteDialog`.
- [x] **`151-F10` Safety Locks & Regression Coverage:**
  - Preserved `G-01..G-12` (no `pack`/`grid` sibling mixing, no tuple `pady` on `tk.Label`, no `src/ui/` -> `src/gui.py` imports, zero Tk calls from tray/worker threads, English-only UI/tooltips/logs/docs, optional `pystray`).
  - Added `tests/test_completion_popup_and_tray.py` and updated `IMPLEMENTATION_STATUS.md` and `docs/ledger/DELTA_AND_GUI.md`.

---

## Validation Results

1. **Bytecode compile check:**
   `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> **exit 0**
2. **GUI & asset import check:**
   `python -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon; print('GUI_IMPORT_OK')"` -> **`GUI_IMPORT_OK` (exit 0)**
3. **Focused GUI suite (`5` modules):**
   `python -m unittest tests.test_completion_popup_and_tray tests.test_preset_capabilities_and_ui tests.test_gui_localization tests.test_gui_settings_and_presets tests.test_startup_splash -v`
   - **Result:** `Ran 92 tests in 2.218s` — **OK (92 passed, 0 failed, 0 skipped)**
4. **Full test suite:**
   `python -m unittest discover -s tests -v`
   - **Result:** `Ran 679 tests in 99.447s` — **673 passed, 5 skipped, 1 failed**
   - **Note on the 1 failure:** `test_nine_additional_story_prefix_samples_parse_without_modification (sample='0000011.unity3d')` in `tests/test_story_sample_acceptance.py` failed on an external local fixture SHA-256 mismatch in `D:\Kyouka-Reference\sample\0000011.unity3d` (`28ca3161...` on disk vs `4c6e682d...` expected in test table), unrelated to Wave 3B changes.
