# Release `1.0.113` Implementation Plan — Aligned 3-Bar Per-File DL, Delete Raw After Convert, Red Danger Tooltips, & Compact 2x3 Completion Dialog

- **Repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta`
- **Live `origin/main` HEAD:** `8caaf9b7` (`update`, atop `a10ee6eb` v1.0.112)
- **Target Version:** `1.0.113`
- **Status:** Plan archived before implementation

> **Live `HEAD` vs. `a10ee6eb` discrepancy (`Done1.gif`):**
> Live `origin/main` at `8caaf9b7` replaced `assets/Done1.gif` with a `498x270` (`3,649,488`-byte) GIF and moved the `240x130` (`429,614`-byte) GIF to `assets/Done2.gif`. Running `python -m unittest tests/test_completion_popup_and_tray.py` on unmodified `HEAD` currently fails 2 assertions (`test_done1_gif_exists_and_under_500kb_budget` and `test_download_complete_dialog_lifecycle_cdb_section_and_actions`) because those tests expect `(240, 130)` and `<= 512,000` bytes. Owner decision needed before execution on whether to keep `Done1.gif` at `498x270` (updating tests/budget) or restore/optimize it.

---

## 1. Aligned 3-Bar Footer & Per-File `DL` Progress
**Files:** `src/progress_telemetry.py`, `src/ui/progress_telemetry.py`, `src/gui.py`

1. **Per-file `DL` state in `src/progress_telemetry.py`:**
   - Extend `TelemetrySnapshot` (`L96-L120`) with defaulted trailing fields: `dl_active_name: str = ""`, `dl_active_bytes_written: int = 0`, `dl_active_bytes_expected: int = 0`.
   - In `PipelineTelemetryState.snapshot()` (`L335-L477`):
     - Keep Bar 1 (`total_fraction`) unchanged (monotonic fixed-denominator work units across `n_dl + n_proc`).
     - Select a deterministic primary active transfer from `matched_inflight`: `min(matched_inflight.values(), key=lambda t: t.token)` so parallel workers do not cause the displayed filename to flicker between ticks.
     - Compute `dl_fraction` as **per-file active transfer progress** (no longer using `_max_dl_fraction` across the batch):
       - `1.0` when `self._completed and not self._cancelled and not self._failed and n_dl > 0`.
       - `0.0` when `self._cancelled`, `self._failed`, `n_dl <= 0`, or no active `primary` transfer is in flight (idle / between files).
       - When `primary` is active: `expected = max(0, int(primary.expected_bytes) or self._dl_targets.get(primary_tid, 0))`; if `expected > 0`, `min(1.0, max(0.0, bytes_written / float(expected)))`; if `expected == 0`, `min(0.95, bytes_written / float(bytes_written + 64 * 1024))` when `bytes_written > 0` else `0.0`.

2. **Flush 3-row shared grid & `DL` detail formatting in `src/ui/progress_telemetry.py`:**
   - In `build_progress_telemetry_footer()` (`L699-L860`), place `Total`, `DL`, and `Conv` inside the **same grid** (either directly on `parent` or a shared `bars_frame` with `columnconfigure(1, weight=1)`):
     - Row 0: `status_row` (`column=0, columnspan=5, sticky="ew"`).
     - Row 1 (`Total`): col 0 `Label("Total")`, col 1 `total_bar` (`height=14, sticky="ew"`), col 2 `total_pct_label`, col 3 `btn_minimize_tray`, col 4 `btn_cancel`.
     - Row 2 (`DL`): col 0 `Label("DL")`, col 1 `dl_bar` (`height=6, sticky="ew"`), col 2 (`columnspan=3, sticky="w"`) `dl_detail_label`.
     - Row 3 (`Conv`): col 0 `Label("Conv")`, col 1 `conv_bar` (`height=6, sticky="ew"`), col 2 (`columnspan=3, sticky="w"`) `conv_detail_label`.
   - In `ProgressTelemetryFooter.__init__()` / `set_subbars_visible()` (`L440-L508`): accept optional `subbars_widgets: Sequence[tk.Widget] = ()` alongside `subbars_row` (kept optional for existing unit-test mocks) and call `.grid()` / `.grid_remove()` on all `DL` and `Conv` row widgets so they collapse cleanly when idle or in single-bar mode, while sharing exact column 1 bounds with `total_bar` when visible.
   - In `apply_snapshot()` (`L598-L613`): when `n_dl > 0`:
     - If `dl_active_name`: format `<truncated_filename> · <done>/<total>` (or `<done>/?` if `dl_active_bytes_expected <= 0`), appending ` (+{inflight_count - 1})` when `inflight_count > 1` (keeping detail width bounded so columns 2-4 do not jitter column 1).
     - If batch completed (`completed and not cancelled and not failed`): `Done · {dl_done:,}/{n_dl:,}`.
     - Otherwise (idle/between files/cancelled/failed): `{dl_done:,}/{n_dl:,}`.
   - Update `dl_bar.canvas` tooltip (`L892-L896`) to describe per-file active transfer progress (`(+N)` parallel note).

3. **Status prefix in `src/gui.py`:**
   - In `_handle_ui_event()` (`L8698-L8712`), remove the per-file `dl_pct` from the batch `DL {p_snap.dl_done:,}/{p_snap.n_dl:,}` prefix (or use `p_snap.total_fraction * 100.0`) so `stage_var` does not show `(0.0%)` between files while `dl_done > 0`.

- **Edge cases:** Zero-byte or unknown-`Content-Length` transfers (`expected_bytes == 0`), parallel workers (`inflight_count > 1`) finishing out of order, cancel/fail clearing `dl_fraction` to `0.0`, and High-DPI scaling (`tk scaling 2.0`).

---

## 2. Opt-In `Delete raw file after conversion`
**Files:** `src/config.py`, `src/preset_capabilities.py`, `src/preset_store.py`, `src/dataminer.py`, `src/ui/download_right_panel.py`, `src/gui.py`

1. **Settings & capability sanitization:**
   - `src/config.py`: Add `delete_raw_after_convert: bool = False` to `RuntimeSettings` (`L273`) and include `"delete_raw_after_convert"` in `boolean_fields` inside `RuntimeSettings.load()` (`L431-L444`).
   - `src/preset_capabilities.py`: In `sanitize_settings_for_capability()` (`L224-L246`), force `updates["delete_raw_after_convert"] = False` when `profile.kind in {PresetCapabilityKind.DELTA, PresetCapabilityKind.CDB}` or `not allowed`.
   - `src/preset_store.py`: Add `"delete_raw_after_convert"` to `_BOOLEAN_KEYS` (`L49-L61`) and `_normalize_preset()` (`L211`), defaulting to `False`.

2. **Safe raw-file unlinking in `src/dataminer.py`:**
   - Add a small shared helper `_maybe_delete_raw_after_convert(raw_path: Path, *, kind: str, settings: RuntimeSettings, converted_count: int, worker_errors: Sequence[str], cancelled: bool, callbacks: DatamineCallbacks | None) -> bool` that unlinks `raw_path` **only when all conditions hold**:
     1. `bool(getattr(settings, "delete_raw_after_convert", False))` is `True`
     2. `kind != "cdb"`
     3. `_conversion_enabled_for_kind(kind, settings)` is `True`
     4. `not worker_errors`
     5. `int(converted_count or 0) > 0`
     6. `not cancelled`
   - Wrap `raw_path.unlink(missing_ok=True)` in `try ... except OSError` (logging `"info"` on removal, `"warn"` if `OSError` prevents deletion without failing the conversion).
   - Call this helper in all three places:
     1. `_run_pipeline()` -> `_process_conversion_result()` (`L4052-L4073`), checking `cancelled or summary.cancelled or effective_cancel_event.is_set()`.
     2. `convert_local_files()` (`L2897-L2921`), checking `summary.cancelled or (cancel_event is not None and cancel_event.is_set())`.
     3. `retry_failed()` conversion pass (`L2711-L2721`), passing `conversion_settings`, `int((result or {}).get("converted", 0) or 0)`, and `aggregate.cancelled or (cancel_event is not None and cancel_event.is_set())`.

3. **UI checkbox & wiring in `src/ui/download_right_panel.py` & `src/gui.py`:**
   - `src/ui/download_right_panel.py`:
     - Add `quick_delete_raw_var: tk.BooleanVar` and `quick_delete_raw_check: ttk.Checkbutton` to `DownloadRightPanelWidgets` (`L181`) and build it at row 6 of `run_box` (`L1218`) with `text="Delete raw file after conversion"` and a `⚠️` danger tooltip.
     - In `apply_capability()` (`L325-L361`), `grid_remove()` it in `delta` mode (and when `not allowed`), and `grid()` it in `standard` mode when `allowed` is non-empty.
   - `src/gui.py`:
     - Bind `self.quick_delete_raw_var` and `self.quick_delete_raw_check` (`L2203`), sync in `_sync_settings_to_widgets()` (`L3609`), persist in `_push_quick_settings()` (`L3706`), and include in `_apply_preset_entry()` / `_save_current_preset()` (`L7274`, `L7361`, `L7391`).
     - Update `_update_quick_conv_state()` (`L3615-L3618`) and call it from `_sync_download_capability_ui()` (`L6962`): `quick_delete_raw_check` is `"normal"` **only** when `self._active_capability_profile().panel_mode == "standard"` and `bool(self.quick_enable_conv_var.get())` (and `"disabled"` otherwise).
     - In `_start_delta_batches()` (`L8079-L8085`), explicitly pass `delete_raw_after_convert=False`. Also in `_start_local_convert()` (`L10249-L10263`), pass `delete_raw_after_convert=False` so offline Converter tab runs cannot unexpectedly delete local files just because the Download tab checkbox is checked.

- **Edge cases:** `converted == 0`, partial cancellation mid-worker, worker exception / `BrokenProcessPool`, Windows `OSError` file-lock on `unlink()`, and CDB/Delta runs ignoring a previously persisted `True`.

---

## 3. Red Danger Tooltips (`⚠️`) Across All Risky Settings
**Files:** `src/gui.py`, `src/ui/download_right_panel.py`, `src/ui/progress_telemetry.py`

1. **Danger styling in `HoverTooltip` (`src/gui.py:L424-L551`):**
   - Add `danger: bool = False` parameter to `HoverTooltip.__init__()`.
   - In `_show()`, treat the tooltip as danger when `self.danger or content.lstrip().startswith("⚠️")`:
     - Normal palette: `bg=COLORS["surface"]`, `fg=COLORS["text"]`, border `COLORS["border"]`.
     - Danger palette: `bg="#FFF5F5"`, `fg="#991B1B"`, border `highlightbackground="#DC2626"` (using `popup.configure(bg=border_color, highlightthickness=1, highlightbackground=border_color, highlightcolor=border_color)` and `label.configure(bg=bg_color, fg=fg_color, relief="flat", bd=0)`).
   - Expose `is_danger_tooltip(content: str, *, danger: bool = False) -> bool` for deterministic headless assertions.

2. **Prefix `⚠️ ` + clear risk warning on all risky/destructive/bypass controls:**
   - `src/ui/download_right_panel.py`: `quick_delete_raw_check`, `quick_mode_combo`, `cdb_skip_signature_check`, `cdb_overwrite_check`.
   - `src/ui/progress_telemetry.py`: `btn_cancel`.
   - `src/gui.py`: `self.set_mode_combo` & `mode_lbl`, Local Converter `Overwrite existing converted files` checkbutton, `self.btn_reset_settings` (`reset_settings_tip` & `common["Reset to Defaults"]`), `Clear Failed List`, `Delete Preset`, and `Cancel`.
   - *Note:* No `Clear Cache` button exists on `HEAD`.

---

## 4. `DownloadCompleteDialog` 2x3 Little Lyrical Grid, `Total Size`, & Compact GIF Width
**Files:** `src/dataminer.py`, `src/gui.py`, `src/ui/completion_dialog.py`

1. **`downloaded_bytes` tracking:**
   - `src/dataminer.py`: Add `downloaded_bytes: int = 0` to `DatamineSummary` (`L119-L140`); in `_handle_download_result()` (`L4425-L4434`) add actual file size ONLY when `status == "downloaded"`; sum in `retry_failed()` -> `merge_summary()` (`L2212-L2233`).
   - `src/gui.py`: Sum `"downloaded_bytes"` in `_merge_download_summaries()` (`L7452-L7469`).

2. **2x3 Little Lyrical grid & `Total Size` formatter in `src/ui/completion_dialog.py`:**
   - Add `format_total_download_size(size_bytes: int | None) -> str`: `mb = max(0, int(size_bytes or 0)) / (1024.0 * 1024.0)`; if `mb > 1000.0`: `f"{mb / 1024.0:.2f} GB"` else `f"{mb:.2f} MB"`.
   - Fixed 2-row x 3-column grid (left-to-right from top-left):
     - Row 0: `("Downloaded", f"{downloaded:,}", "#6C5CE7")`, `("Converted", f"{converted:,}", "#FF6FAE")`, `("Total Size", format_total_download_size(downloaded_bytes), "#E08E2B")`
     - Row 1: `("Skipped", f"{skipped:,}", "#64748B")`, `("Failed DL", f"{failed_dl:,}", "#C62828" if failed_dl > 0 else "#6E6385")`, `("Failed Conv", f"{failed_conv:,}", "#D97706" if failed_conv > 0 else "#6E6385")`
   - Move `content_filtered` (`> 0`) out of the 2x3 grid into the subtitle/duration line so the stats card stays strictly 2x3.

3. **Compact GIF width in `src/ui/completion_dialog.py`:**
   - `banner_frame`: use `pack(anchor="center", pady=(0, 12))` (instead of `fill="x"`) so `banner_frame` hugs the GIF + `padx=6` cleanly without wide empty white sidebars.
   - `_position_window()`: lower the hardcoded `480` / `440` width floors to a compact minimum (`280` clamped to `screen_w - 40`).

---

## Versioning, Docs & Test Plan
- Bump `1.0.112` -> `1.0.113` in `src/__init__.py`, `README.md`, `LEDGER.md`, `IMPLEMENTATION_STATUS.md`, `docs/ledger/DELTA_AND_GUI.md`, `docs/ledger/DOWNLOAD_PIPELINE.md`.
- Headless + Real-Tk tests in `tests/test_progress_telemetry.py`, `tests/test_config_migration.py`, `tests/test_preset_capabilities_and_ui.py`, `tests/test_pipelined_dataminer.py`, `tests/test_download_reliability.py`, `tests/test_cdb_acquisition.py`, and `tests/test_completion_popup_and_tray.py`.
