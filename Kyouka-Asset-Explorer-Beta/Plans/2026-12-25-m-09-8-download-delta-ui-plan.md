# Kyouka M-09.8 — Detailed Implementation Plan (Rev 2): Download Tab Shell, Preview Tab & Delta Review Dialog

Date: 2026-12-25
From: Lead Web AI
To: Smart Agent (Senior AI Peer) & Chores Agent
Status: **Ready for Smart Agent execution & peer critique** — Smart Agent is explicitly invited to develop, improvise, simplify, or push back on any module split, callback signature, or alias boundary below after inspecting live `src/gui.py` and `tests/`.
Target Version: `1.0.140` (recalculate from live `origin/main` at Chores promotion; do not bump during Smart Agent coding pass)

## 1. Baseline & Authoritative References

- **Target Repo & Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta`, `origin/main` @ `71084b0f596d18374f8d96adcb91344a7c079084` (`v1.0.139`, PR #194 merged, 0 open PRs).
- **Consolidated M-09 Plan:** `ImaterialC/A` `Kyouka-Asset-Explorer-Beta/Plans/2026-12-25-m-09-consolidated-completion-plan.md` (`440c522c`, consolidates blueprint PRs 19–21; **final GUI extraction batch of `M-09`** before `M-09.9A/B` Dataminer).
- **M-09 Blueprint & Exit Criteria:** `ImaterialC/A` `Kyouka-Asset-Explorer-Beta/Reports/2026-12-20-m-09-decomposition-plan.md` (`9abf6cb6`).
- **Existing Decoupled UI Modules to Reuse Directly (Do NOT duplicate):**
  - `src/ui/download_right_panel.py` (`build_download_right_panel`, `DownloadRightPanelWidgets`, Stage 3 Queue/Advanced Filters, Stage 4 `quick_delete_raw_var`/`quick_delete_raw_check`)
  - `src/ui/scroll_helper.py` (`attach_subtree_mousewheel`, `SubtreeScrollController`)
  - `src/ui/manifest_inspect_dialog.py` (`DELTA_REVIEW_PAGE_SIZE`, `delta_review_page_indices`)
  - `src/ui/palette.py` (`COLORS`), `src/ui/tooltips.py` (`HoverTooltip`)
  - Proven extraction patterns: `src/ui/settings_tab.py`, `src/ui/metadata_tab.py`, `src/ui/metadata_dialogs.py`, `src/ui/manifests_tab.py`, `src/ui/glossary_tab.py`.

## 2. Objective & Strict Scope Boundary

Extract the last remaining coupled GUI surfaces out of `src/gui.py` into flat, callback-driven `src/ui/` modules:

1. **Download Tab Shell (`src/ui/download_tab.py` — `DownloadTab`):** Outer Download workspace presentation (left preset list & buttons, right scrollable canvas host wrapping `DownloadRightPanelWidgets` + `SubtreeScrollController`, and bottom persistent action bar with responsive wrap).
2. **Preview Tab (`src/ui/preview_tab.py` — `PreviewTab`):** Standalone Preview tab presentation (`preview_summary_var`, `preview_tree`, scrollbars, and generation-guarded batched row rendering/invalidation).
3. **Delta Review Modal Dialog (`src/ui/delta_review_dialog.py` — `DeltaReviewDialog`):** Paginated `Delta Update — Review Targets` modal `tk.Toplevel` dialog reusing `DELTA_REVIEW_PAGE_SIZE` and `delta_review_page_indices` from `src/ui/manifest_inspect_dialog.py`.

**Explicitly Out of Scope (Must Remain Untouched):**
- Backend/headless modules: `src/dataminer.py`, `src/delta_update.py`, `src/download_handoff.py`, `src/preset_capabilities.py`, `src/preset_resolver.py`, `src/preset_store.py`, `src/raw_cleanup.py`, `src/version_finder.py`.
- `src/ui/download_right_panel.py` and `src/ui/scroll_helper.py` (reuse as-is unless a tiny non-behavioral seam is demonstrably needed).
- All app-level state machines and execution orchestration in `src/gui.py`: `_download_state`, `_dispatch_download_event()`, `_render_download_workspace()`, `_effective_filters()`, `_effective_except_filter()`, `_settings_for_current_target()`, `_current_preview_key()`, `_validate_filters_live()`, `_start_preview()`, `_start_download()`, `_start_download_guarded()`, `_download_metadata_queue()`, `_download_delta_selection()` (including PR #192 G-07 isolation & Batch 1 recovery), transient `Delete Raw` consent (`_clear_raw_consent()`, `_sync_raw_consent()`), and UX-04 `_guard_version()` / `_track_delta_review()`.
- Zero `hasattr(...)` dual-path fallbacks left in `src/gui.py` for moved widgets.

## 3. Verified Contracts & Widget Inventory (Source-Grounded)

### A. Download Tab (`_build_tab_download` -> `src/ui/download_tab.py`)

Verified across commits `80ea2de0`, `cd97ae0a`, `fd000518`, and `266ad448`:
- **Left Preset Pane:**
  - `preset_tree` (`columns=("cdn", "label")`, tags `special_delta`, `special_cdb`, `saved_recipe`, `common_preset`, populated via `populate_presets(entries, tag_for_entry)` preserving `iid=str(index)`), bound to `<<TreeviewSelect>>` and `<Double-1>`.
  - `btn_browse_explorer` (`"Browse in Explorer…"`, tooltip: `"Browse individual CDN files without loading manifests automatically."`).
  - `btn_save_preset` (`"Save Preset…"`), `btn_delete_preset` (`"Delete Preset"`, starts `state="disabled"`, explicit danger tooltip `"⚠️ Delete the selected saved recipe. Built-in presets are kept."`).
- **Right Scrollable Host:**
  - `canvas` (`download_filter_canvas`), `scrollbar` (`download_filter_scrollbar`), inner `right` frame hosting `build_download_right_panel(...)` (`right_panel`), and `attach_subtree_mousewheel(...)` (`scroll_controller`).
  - `sync_scroll()` updates `scrollregion=canvas.bbox("all")`, calls `right_panel.update_wraplengths(canvas.winfo_width())` when `winfo_width() > 1`, toggles `scrollbar` via `grid()`/`grid_remove()`, and resets `canvas.yview_moveto(0.0)` when `!needs_scroll` (verified by `tests/test_scroll_helper.py`).
  - `_resize_content(event)` updates `canvas.itemconfigure(right_window, width=max(1, event.width))` and schedules `canvas.after_idle(sync_scroll)`.
  - `<Destroy>` cleanup detaches `SubtreeScrollController` and cancels any pending idle scroll/refresh callbacks.
- **Stage 4 Transient Raw Cleanup Wiring:**
  - `quick_delete_raw_var` and `quick_delete_raw_check` ALREADY live inside `DownloadRightPanelWidgets` (`src/ui/download_right_panel.py`), with `apply_capability()` hiding/unchecking outside standard non-queue convertible profiles and `src/gui.py` owning `_clear_raw_consent()` / `_sync_raw_consent()` / `_start_download()` consumption. Preserve the thin `self.quick_delete_raw_var` / `self.quick_delete_raw_check` aliases on `KyoukaAssetExplorerApp`.
- **Bottom Action Footer:**
  - `action_bar`, `action_target_summary_var` / `action_target_summary_label`, `action_preview_summary_var` / `action_preview_summary_label`, `action_buttons`, `btn_preview` (`"Preview Targets"` / `"Preview Queue"`), `btn_download` (`"Start Download"` / `"Download / Update Raw CDB"` / `"Download Queue (N)"`).
  - Dynamic tooltips via `bind_tooltip` on `btn_preview` and `btn_download` (providers injected by `src/gui.py` so they reflect `_queue_active()` and `_active_capability`).
  - `_wrap_footer` bound to `<Configure>` on both `action_bar` and `action_buttons` computing `width = max(200, action_bar.winfo_width() - action_buttons.winfo_reqwidth() - 36)` and updating both summary labels' `wraplength` only when changed.
  - **Layout gate:** Must continue passing `tests/test_preset_capabilities_and_ui.py::test_stage3_tk_inner_viewport_and_busy_transitions` at `980x680` @ `tk scaling 2.0` with zero clipped buttons and zero callback exceptions.

### B. Preview Tab (`_build_tab_preview` & `_populate_preview_tree` -> `src/ui/preview_tab.py`)

- **Owns:**
  - `self.frame` (`ttk.Frame(parent, padding=10)`; no auto-registration onto parent notebook).
  - `summary_var` (`tk.StringVar(master=self.frame, ...)`), `tree` (`ttk.Treeview`), scrollbars.
  - Generation-guarded batched insertion (`populate_rows(rows, *, batch_size=...)`) and `clear(summary_text=None)`:
    - Increments `self.render_generation` (and cancels any pending `after` handle) on every `clear()`, re-populate, or `<Destroy>` so stale batched `after` callbacks can never write rows into a cleared/restarted preview.
    - Keep `app._preview_render_generation` synchronized (or exposed as a property delegating to `self._preview_tab_ui.render_generation` if initialized, else local counter for `object.__new__` tests that don't build `PreviewTab`—verify exact usage in `tests/test_gui_settings_and_presets.py::test_queue_preview_version_warning_retry_and_cancel` and `test_save_settings_persists_and_applies_selected_output_directory`).

### C. Delta Review Modal Dialog (`_show_delta_review` -> `src/ui/delta_review_dialog.py`)

Verified across commits `56037b05` and `266ad448`:
- **Window & Modal Contract:**
  - `tk.Toplevel(parent)`, `title="Delta Update — Review Targets"`, `geometry="1240x700"`, `minsize(900, 520)`, `bg=colors["bg"]`, `transient(parent)`, centered on `parent`, `grab_set()`, `focus_set()`, `<Escape>` closes without dispatching, `on_install_tooltips(win)` scheduled via `after_idle`, and `on_track_window(win)` invoked immediately after setup so `src/gui.py::_track_delta_review(win)` keeps UX-04 automatic startup probes deferred until `<Destroy>`.
- **Header, Notes & Search/Paging Bar:**
  - Header title: `f"Review {len(targets):,} Delta target(s) · TruthVersion {truth_version}"` + live `selection_var` (`"Selected {count:,} / {total:,} · Estimated download {bytes}"`).
  - Notes card (`wraplength=1160`) rendering `notes` unchanged.
  - Search bar (`search_var` with `master=self.win`, `search_entry.focus_set()`), `page_info_var` (`"Showing {first:,}–{last:,} of {match_count:,} match(es) · Page {current_page + 1}/{page_count}"` or `"No matching targets"`), `Previous` / `Next` buttons.
  - Pagination MUST reuse `DELTA_REVIEW_PAGE_SIZE` and `delta_review_page_indices` from `.manifest_inspect_dialog` (never copy-paste the pagination function).
- **7-Column Treeview & Selection Semantics:**
  - Columns: `("include", "kind", "name", "cdn_path", "change", "size", "evidence")`, `selectmode="browse"`, `iid=str(index)` preserving original index in `targets`.
  - Clicking column `#1` (`<Button-1>`) toggles `index` in `selected_indexes`, updates `selected_total_bytes` incrementally, updates row cell `#1` (`"✓"` vs `"—"`), refreshes `selection_var` and `download_button` (`f"Download Selected ({count:,})"`, `state="normal" if count else "disabled"`), and returns `"break"`.
  - `Select All Targets` and `Select No Targets` apply to the **complete** `targets` sequence (all pages, not just the visible page) and re-render the current page.
- **UX-04 Guarded Confirmation Seam (CRITICAL):**
  - When the user clicks `Download Selected`, `DeltaReviewDialog` collects `selected_targets` in original order.
  - If empty: shows `"No Delta Targets Selected"` info dialog (`parent=self.win`, injectable `on_info` for clean testing) and returns without calling confirmation callback.
  - If non-empty: invokes `on_confirm_selected(selected_targets, self.win, self.close)` (or `on_confirm_selected(selected_targets, self)`).
  - Inside `src/gui.py`, that callback runs under **`with self._guard_version():`** so:
    1. `messagebox.askyesno("Confirm Delta Download", summary, parent=win)` runs while version adoption is guarded.
    2. If confirmed, `win.destroy()` runs, log is appended, and `self._download_delta_selection(plan, selected_targets, callbacks=None)` is invoked **still inside `self._guard_version()`** (so `<Destroy>` releasing `_delta_review` cannot trigger an automatic startup TruthVersion change before `_download_delta_selection` captures `plan.current_truth_version`).
    3. If cancelled (`askyesno` returns `False`), `win` stays open and nothing is dispatched.

## 4. Open Design Choices & Critique Space for Smart Agent (Senior AI)

Evaluate live `src/gui.py` and existing tests critically—push back or refine any of the following if you see a cleaner, safer path:

1. **`PreviewTab` as its own `src/ui/preview_tab.py` vs. co-located in `src/ui/download_tab.py`:** Separate `src/ui/preview_tab.py` gives every notebook tab a 1:1 module owner (matching `log_tab.py`, `spine_tab.py`, `failed_tab.py`, `glossary_tab.py`, `manifests_tab.py`, `settings_tab.py`, `metadata_tab.py`) and keeps `DownloadTab` focused. Feel free to confirm or propose an alternative if live code couples them tightly.
2. **Thin widget/var aliases on `KyoukaAssetExplorerApp`:** `test_preset_capabilities_and_ui.py`, `test_gui_settings_and_presets.py`, `test_scroll_helper.py`, and `test_startup_probe.py` construct `object.__new__(KyoukaAssetExplorerApp)` and touch `preset_tree`, `btn_browse_explorer`, `btn_save_preset`, `btn_delete_preset`, `download_tab`, `download_filter_canvas`, `download_filter_scrollbar`, `_download_right_panel`, `btn_preview`, `btn_download`, `action_target_summary_var`, `action_preview_summary_var`, `preview_tab`, `preview_tree`, `preview_summary_var`, etc. Keeping thin aliases on `KyoukaAssetExplorerApp` (as done in `M-09.5` and `M-09.7`) preserves zero-churn compatibility while keeping the new `src/ui/` modules 100% standalone. Verify whether any helper like `apply_preset_tree_rows` or `clear_preview_tree` should be exported as pure functions for single-path reuse.
3. **Modal `grab_set()` in headless/automated tests:** Consider an optional `grab: bool = True` parameter on `DeltaReviewDialog` (matching `DownloadCompleteDialog(..., grab=True)` in `src/ui/completion_dialog.py`) so real-Tk tests can run cleanly without stealing OS focus while production defaults to `grab=True`.
4. **Live `src/gui.py` verification:** Check whether any helper methods near `_build_tab_download`, `_build_tab_preview`, or `_show_delta_review` (such as `_preset_tree_tag` or `_preview_display_rows`) belong cleanly in the new UI modules (with re-exports in `src/gui.py` if imported by tests) or are better left in `src/gui.py`.

## 5. Mandatory Guard & Test Plan

1. **Lean focused standalone tests (real Tk, callback-only, no app instance):**
   - `tests/test_download_tab.py`:
     - `DownloadTab` construction without auto-registering on notebook, `populate_presets()` tags + `iid=str(index)`, `btn_browse_explorer` / `btn_save_preset` / `btn_delete_preset` callbacks + `⚠️` danger tooltip on `btn_delete_preset`, `sync_scroll()` resetting `yview_moveto(0.0)` when `!needs_scroll`, responsive footer wrap, and `dispose()`.
     - `PreviewTab` construction without auto-registering, `populate_rows()` batched insertion across >1 batch, `clear()` incrementing `render_generation` and preventing stale pending batch callbacks from inserting rows, and `dispose()`.
   - `tests/test_delta_review_dialog.py`:
     - `DeltaReviewDialog` with >250 targets (`DELTA_REVIEW_PAGE_SIZE`): page navigation (`Previous`/`Next`), search filtering across filename/CDN path/evidence, `#1` column click toggling `"✓"`/`"—"` and updating count + byte total, `Select All Targets` / `Select No Targets` applying across ALL pages, empty selection blocking confirmation, `Cancel`/`<Escape>`/close/selection change dispatching nothing, `on_track_window` invoked with `dialog.win`, confirmation callback controlling dispatch/close, and `dispose()` removing search trace.
2. **Shared guard suite updates:**
   - `tests/test_preset_capabilities_and_ui.py`: add `download_tab.py`, `preview_tab.py` (if separate), and `delta_review_dialog.py` to `test_tooltip_modules_stay_light_and_localized` (AST forbidden imports `gui`, `config`, `dataminer`, `PIL`, `pystray`, `UnityPy` + zero-JP scan).
   - `tests/test_completion_popup_and_tray.py`: add fresh-process imports of the new modules before asserting `'PIL'`, `'pystray'`, `'UnityPy'`, and `'src.gui'` remain absent from `sys.modules`.
   - `tests/test_gui_localization.py`: move any extracted Download/Delta Review label checks (`"Browse in Explorer"`, etc.) into per-module `subTest` blocks using `tab_source` while keeping all remaining `gui.py` `source` checks intact.

## 6. Execution Split (Quota-First Contract)

- **Phase 1 — Smart Agent (Tier 4, Core Engineering):**
  - Fetch `origin/main` and create clean worktree/branch `refactor/m-09-8-download-delta-ui` from `71084b0f596d18374f8d96adcb91344a7c079084` (`v1.0.139`).
  - Audit live `src/gui.py` and existing tests against Sections 3–4, refine/push back on any seam as warranted, implement the extraction + lean standalone tests + shared guard updates.
  - Stop after `py_compile` / AST / fresh-process import / zero-JP sanity checks (do NOT run full test sweeps, Ruff loops, `1.0.140` version/doc sync, commit, or push).
  - Publish implementation report to `ImaterialC/A/Kyouka-Asset-Explorer-Beta/Reports/2026-12-25-m-09-8-implementation-report.md`.
- **Phase 2 — Chores Agent (Tier 3):**
  - Run focused suites (`test_download_tab`, `test_delta_review_dialog`, `test_preset_capabilities_and_ui`, `test_scroll_helper`, `test_startup_probe`, `test_gui_settings_and_presets`, `test_download_handoff`, `test_delta_update`, `test_explorer_tab`, `test_completion_popup_and_tray`, `test_gui_localization`), real native Tk smoke (`980x680` @ `tk scaling 2.0` Download viewport + Delta Review pagination/toggle/`<Escape>`), Ruff, zero-JP diff scan, `compileall`, and full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`).
  - Update `docs/ledger/DELTA_AND_GUI.md`, fix the minor M-09.7 anchor link in `LEDGER.md` (`#m-097-settings-metadata-and-metadata-result-dialogs`), bump `1.0.139 -> 1.0.140` (`src/__init__.py`, `README.md`, `LEDGER.md`), commit & push branch, and publish verification report to `ImaterialC/A`.
- **Phase 3 — Lead Web AI (Tier 1):**
  - Open PR, audit exact head + Windows/Ubuntu CI, squash-merge, close out the **complete GUI track of `M-09`**, and advance directly to **`M-09.9A`** (`src/dataminer.py` local prep + retry + failure store).
