# Kyouka M-09.8 — Detailed Implementation Plan: Download Presentation, Preview Tab & Delta Review Dialog Extraction

Date: 2026-12-25
From: Lead Web AI
To: Smart Agent (Senior AI Peer) & Chores Agent
Status: Drafted for direct execution — Smart Agent is explicitly invited to develop, improvise, refine, push back, or critique any boundary, module split, or API shape below against live `src/gui.py` and `tests/`.
Target Version: `1.0.140` (recalculate from live `origin/main` at Chores promotion; do not bump during Smart Agent coding pass)

## 1. Baseline & Authoritative References

- **Target Repo & Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta`, `origin/main` @ `71084b0f596d18374f8d96adcb91344a7c079084` (`v1.0.139`, PR #194 merged, 0 open PRs).
- **Consolidated M-09 Plan:** `ImaterialC/A` `Kyouka-Asset-Explorer-Beta/Plans/2026-12-25-m-09-consolidated-completion-plan.md` (`440c522c`, consolidates blueprint PRs 19–21; this is the **final GUI extraction batch** of `M-09` before `M-09.9A/B` Dataminer).
- **M-09 Blueprint & Agreed Exit Gate:** `ImaterialC/A` `Kyouka-Asset-Explorer-Beta/Reports/2026-12-20-m-09-decomposition-plan.md` (`9abf6cb6`).
- **Existing Decoupled UI Modules to Reuse Directly:**
  - `src/ui/download_right_panel.py` (`build_download_right_panel`, `DownloadRightPanelWidgets`)
  - `src/ui/scroll_helper.py` (`attach_subtree_mousewheel`, `SubtreeScrollController`)
  - `src/ui/manifest_inspect_dialog.py` (`DELTA_REVIEW_PAGE_SIZE`, `delta_review_page_indices`)
  - `src/ui/palette.py` (`COLORS`), `src/ui/tooltips.py` (`HoverTooltip`)
  - Proven tab/dialog patterns: `src/ui/settings_tab.py`, `src/ui/metadata_tab.py`, `src/ui/metadata_dialogs.py`, `src/ui/manifests_tab.py`, `src/ui/glossary_tab.py`.

## 2. Objective & Scope Boundary

Extract the **Download workspace presentation** (left preset list, scrollable right-panel host, and bottom action footer), the **Preview tab** (batched Treeview presentation), and the **Delta Review modal dialog** out of `src/gui.py` into clean, callback-driven flat `src/ui/` modules while preserving 100% of existing runtime behavior, UX-04 TruthVersion adoption/review guards, Stage 3 unified Download Queue & Advanced Filters semantics, Stage 4 transient `Delete Raw` consent, `980x680` @ `tk scaling 2.0` layout fit, and G-09 import isolation:

1. **Download Tab Shell (`src/ui/download_tab.py`):** Owns the outer Download workspace widgets — left preset card (`preset_tree` + visual tags, `btn_browse_explorer`, `btn_save_preset`, `btn_delete_preset`), right scrollable viewport (`Canvas` + adaptive scrollbar + `SubtreeScrollController` + embedded `DownloadRightPanelWidgets` + scroll/wrap sync), and bottom persistent action bar (`action_target_summary_label`, `action_preview_summary_label`, `btn_preview`, `btn_download`, responsive `_wrap_footer`).
2. **Preview Tab (`src/ui/preview_tab.py`, or co-located cleanly inside `src/ui/download_tab.py` if preferred):** Owns the `Preview` tab widgets (`preview_summary_var`, `preview_tree`, scrollbars) and generation-guarded batched Tk row insertion (`populate_rows(...)` / `clear()`).
3. **Delta Review Dialog (`src/ui/delta_review_dialog.py`):** Owns the paginated `Delta Update — Review Targets` modal `tk.Toplevel` window, reusing `DELTA_REVIEW_PAGE_SIZE` and `delta_review_page_indices` from `src/ui/manifest_inspect_dialog.py` (no duplicate pagination helper).

**Strictly Out of Scope for M-09.8:**
- Any behavior change, new UI feature, wording redesign, or new major tab.
- Any edits to `src/dataminer.py`, `src/delta_update.py`, `src/download_handoff.py`, `src/preset_capabilities.py`, `src/preset_resolver.py`, `src/preset_store.py`, `src/raw_cleanup.py`, or `src/version_finder.py`.
- Moving app-level state machines/orchestration out of `src/gui.py`: `_download_state`, `_dispatch_download_event()`, `_render_download_workspace()`, `_effective_filters()`, `_settings_for_current_target()`, `_current_preview_key()`, `_start_preview()`, `_start_download()`, `_download_metadata_queue()`, `_download_delta_selection()`, UX-04 `_guard_version()` / `_track_delta_review()`, and transient `Delete Raw` consent MUST stay owned by `src/gui.py`.
- Leaving `hasattr(...)` dual-path fallbacks in `src/gui.py` for moved widgets.

## 3. Source-Grounded Analysis (Verified vs. To Verify on Live `src/gui.py`)

### A. Download Tab & Preview Tab

**Verified from repository commits (`cd97ae0a`, `80ea2de0`, `266ad448`):**
- **Left Preset Pane:** `preset_tree` (`columns=("cdn", "label")`, tags `special_delta`, `special_cdb`, `saved_recipe`, `common_preset`, bound to `<<TreeviewSelect>>` and `<Double-1>`), `btn_browse_explorer` (`"Browse in Explorer…"`), `btn_save_preset` (`"Save Preset…"`), `btn_delete_preset` (`"Delete Preset"`).
- **Right Scrollable Viewport:** `right_canvas` (`download_filter_canvas`), `right_scroll` (`download_filter_scrollbar`), inner `right` frame hosting `build_download_right_panel(...)` (`_download_right_panel`), `attach_subtree_mousewheel(...)` (`SubtreeScrollController`), `_sync_right_filter_scroll` (calls `panel.update_wraplengths(right_canvas.winfo_width())`, hides/shows scrollbar, resets `yview_moveto(0.0)` when `!needs_scroll`), `_resize_right_filter_content`, and `<Destroy>` cleanup.
- **Bottom Action Footer:** `action_target_summary_var`/`label`, `action_preview_summary_var`/`label`, `btn_preview` (`"Preview Targets"` / `"Preview Queue"`), `btn_download` (`"Start Download"` / `"Download / Update Raw CDB"` / `"Download Queue (N)"`), and `_wrap_footer` bound to `<Configure>` on both `action_bar` and `action_buttons` (verified in `tests/test_preset_capabilities_and_ui.py::test_stage3_tk_inner_viewport_and_busy_transitions` at `980x680` @ `tk scaling 2.0`).
- **Stage 4 Transient Raw Cleanup Checkbox:** Verify exact widget location/owner (`quick_delete_raw_var` / checkbox inside `download_right_panel.py` or `gui.py`) on live `src/gui.py` and keep consent clearing (`_clear_raw_consent`) strictly app-owned.
- **Preview Tab (`_build_tab_preview` / `_populate_preview_tree`):**
  - Peer tab in `self.notebook` (`self.preview_tab`) with `preview_summary_var`, `preview_tree`, and batched `after(...)` insertion guarded by monotonic `_preview_render_generation` so changing filters/output/TruthVersion invalidates stale in-flight preview batches immediately.
- **Heavy existing test surface to keep green cleanly:**
  - `tests/test_preset_capabilities_and_ui.py` (especially `test_stage3_tk_inner_viewport_and_busy_transitions`, `test_story_capability_survives_movie_highlight_and_failed_verification`, `test_empty_selection_restores_applied_filters_and_preserves_parked_queue`, `test_busy_version_event_preserves_cdb_lock_and_rejects_deselection`).
  - `tests/test_scroll_helper.py` (`test_gui_panel_switch_and_not_needs_scroll_reset_yview_to_top`, `test_real_tk_no_bind_all_independent_toplevel_treeview_and_kind_reset`).
  - `tests/test_gui_settings_and_presets.py`, `tests/test_startup_probe.py`, `tests/test_explorer_tab.py`, `tests/test_download_handoff.py`.
  - Keep thin widget/var aliases on `KyoukaAssetExplorerApp` (matching `SettingsTab` / `MetadataTab` / `LogTab`) so existing `object.__new__` tests continue exercising the real single-path UI without churn, while `DownloadTab` / `PreviewTab` remain 100% standalone and callback-driven.

### B. Delta Review Modal Dialog (`_show_delta_review`)

**Verified from repository commits (`56037b05`, `266ad448`):**
- Opens modal `tk.Toplevel(parent)` (`title="Delta Update — Review Targets"`, `geometry="1240x700"`, `minsize(900, 520)`, `bg=COLORS["bg"]`, `transient(parent)`, centered on `parent`, `grab_set()`, `focus_set()`, `<Escape>` destroys window, `after_idle` tooltip installer).
- Header displays target count + `TruthVersion {current_truth_version}` + live selection summary (`"Selected {count:,} / {total:,} · Estimated download {bytes}"`).
- Notes panel displays `notes` (`wraplength=1160`), explicitly disclosing Master DB translation export side effect and baseline/evidence caveats.
- Filter/paging bar: `"Search targets:"` (`search_var`, focused on open), `page_info_var` (`"Showing {first:,}–{last:,} of {match_count:,} match(es) · Page {current_page + 1}/{page_count}"` or `"No matching targets"`), `Previous` / `Next` buttons, bounded to `DELTA_REVIEW_PAGE_SIZE = 250` via `delta_review_page_indices`.
- 7-column `Treeview` (`("include", "kind", "name", "cdn_path", "change", "size", "evidence")`, `selectmode="browse"`, `iid=str(index)`). Clicking column `#1` toggles inclusion (`"✓"` vs. `"—"`) and recalculates `selected_total_bytes` + `Download Selected ({count:,})` button text/state.
- Footer buttons: `Select All Targets`, `Select No Targets` (both operate across the complete `targets` list, not just the visible page), `Cancel` (destroys window without dispatching), and `Download Selected ({count:,})`.
- **Critical UX-04 adoption guard:**
  - `src/gui.py::_track_delta_review(win)` binds `<Destroy>` on `win` and sets `self._delta_review = win` so automatic startup TruthVersion probes remain deferred while the review window is open, and schedules adoption once `win` is destroyed.
  - Confirmation (`confirm_selected`) MUST run under `self._guard_version()` in `src/gui.py` so a startup version arriving during `messagebox.askyesno(...)` or between `win.destroy()` and `_download_delta_selection(plan, selected_targets, ...)` cannot mutate the reviewed version.
  - Design contract: `DeltaReviewDialog` invokes an injected callback `on_confirm_selected(selected_targets, dialog_win) -> bool` (or `on_confirm_selected(selected_targets, dialog)`), destroying `self.win` ONLY when the callback confirms (or letting the guarded callback handle confirmation/close cleanly without a gap between `win.destroy()` and `_download_delta_selection`). Inspect live `src/gui.py::_show_delta_review()` and `tests/test_startup_probe.py::test_delta_review_and_nested_confirmation_guard` carefully to preserve exact ordering!

**To verify directly on live `src/gui.py` & `tests/` before editing:**
- Exact full bodies of `_build_tab_download`, `_build_tab_preview`, `_populate_preview_tree`, `_show_delta_review`, `_track_delta_review`, `_clear_raw_consent`, and any Stage 4 widgets added inside `_build_tab_download` / `src/ui/download_right_panel.py`.
- Whether `src/ui/download_right_panel.py` needs any touch at all (prefer leaving `download_right_panel.py` untouched unless a tiny clean seam is genuinely warranted).
- Exact `tests/test_gui_localization.py` assertions for labels moving out of `src/gui.py` (e.g., `"Browse in Explorer"`, `"Download Queue"`, etc.).

## 4. Proposed Architecture & Responsibility Split

### 1. `src/ui/download_tab.py` — `DownloadTab` (and `PreviewTab` here or in `src/ui/preview_tab.py`)
- **Owns:**
  - `self.frame` (no auto-registration onto parent notebook).
  - Left preset panel (`preset_tree`, visual tags, `btn_browse_explorer`, `btn_save_preset`, `btn_delete_preset`, preset list refresh helper).
  - Right scrollable host (`canvas`, `scrollbar`, `scroll_controller`, `right_panel: DownloadRightPanelWidgets`, `_sync_scroll`, `_resize_content`, `<Destroy>` cleanup).
  - Bottom action bar (`action_bar`, `action_buttons`, `action_target_summary_var/label`, `action_preview_summary_var/label`, `btn_preview`, `btn_download`, responsive `_wrap_footer`).
  - Clean `dispose()` hook.
- **Imports allowed:** stdlib, `.download_right_panel`, `.palette`, `.scroll_helper`, `.tooltips`. **Zero direct imports** of `src.gui`, `src.config`, `src.dataminer`, `PIL`, `pystray`, or `UnityPy` (inject constants like `cdn_path_choices`, `bundle_content_options`, `initial_filter_scope`, `initial_mode`, `format_bytes`, and callbacks via constructor).

### 2. `src/ui/preview_tab.py` (or inside `src/ui/download_tab.py`) — `PreviewTab`
- **Owns:**
  - `self.frame` (no auto-registration onto parent notebook).
  - `summary_var`, `tree`, scrollbars, `clear()`, and generation-guarded batched `populate_rows(rows, batch_size=...)` that cancels pending `after(...)` jobs cleanly on `clear()` / re-populate / `<Destroy>`.

### 3. `src/ui/delta_review_dialog.py` — `DeltaReviewDialog`
- **Owns:**
  - Modal `tk.Toplevel` creation, centering, `grab_set()`, `<Escape>` close, `after_idle` tooltip hook, and `on_track_window(self.win)` hook for UX-04.
  - Paginated `Treeview` reusing `DELTA_REVIEW_PAGE_SIZE` and `delta_review_page_indices` from `.manifest_inspect_dialog`.
  - Selection state (`selected_indexes`, `selected_total_bytes`), `Select All Targets` / `Select No Targets`, `#1` column click toggle, search + `Previous`/`Next` paging, empty-selection info guard (`parent=self.win`), and `dispose()` trace cleanup.
  - Delegates final confirmation & dispatch to injected `on_confirm_selected(selected_targets, self.win)` so `src/gui.py` retains the single UX-04 guarded confirmation and `_download_delta_selection(plan, selected_targets, ...)` authority.

## 5. Mandatory Guard & Test Updates

1. **Lean focused regression tests:**
   - `tests/test_download_tab.py`: standalone `DownloadTab` & `PreviewTab` (callback-only, no app instance; preset tag rendering, scroll/wrap sync, footer button callbacks, generation-guarded `PreviewTab.populate_rows()` + `clear()` invalidation, `dispose()`).
   - `tests/test_delta_review_dialog.py`: standalone `DeltaReviewDialog` (callback-only; >250 pagination, search across name/path/evidence, `#1` column toggle recalculating count & bytes, `Select All` / `Select No` applying across full list not just current page, empty selection blocks confirmation, `Cancel`/`<Escape>`/close dispatches nothing, `on_track_window` invoked, confirmation callback controls close, `dispose()` cleans search trace).
2. **Existing guard alignment:**
   - `tests/test_preset_capabilities_and_ui.py`: add all new `src/ui/` module filename(s) to `test_tooltip_modules_stay_light_and_localized` (AST check forbidding `gui`, `config`, `dataminer`, `PIL`, `pystray`, `UnityPy` + zero-JP scan).
   - `tests/test_completion_popup_and_tray.py`: add new `src/ui/` module imports before `PIL`/`pystray`/`UnityPy`/`src.gui` absence assertions.
   - `tests/test_gui_localization.py`: move any extracted Download/Delta Review English label assertions cleanly into per-module `subTest` blocks using `tab_source` while keeping `gui.py` assertions intact.
   - Ensure `test_startup_probe.py`, `test_download_handoff.py`, `test_scroll_helper.py`, `test_gui_settings_and_presets.py`, `test_delta_update.py`, and `test_explorer_tab.py` stay green with zero `hasattr` dual-path hacks in `src/gui.py`.

## 6. Execution Split (Quota-First Contract)

- **Phase 1 — Smart Agent (Tier 4, Core Engineering):**
  - Create clean worktree/branch `refactor/m-09-8-download-delta-ui` from `origin/main` @ `71084b0f596d18374f8d96adcb91344a7c079084` (`v1.0.139`).
  - Inspect live `src/gui.py` and existing tests, refine/critique any seam in this plan if live source suggests a cleaner split, implement the extraction + lean focused tests + guard updates, and stop right after `py_compile` / AST / import / zero-JP sanity checks.
  - Publish implementation report to `ImaterialC/A/Kyouka-Asset-Explorer-Beta/Reports/2026-12-25-m-09-8-implementation-report.md`.
- **Phase 2 — Chores Agent (Tier 3):**
  - Run focused suites, real native Tk smoke (`980x680` @ `tk scaling 2.0` Download viewport + Delta Review pagination/toggle/Escape), Ruff, zero-JP diff scan, `compileall`, full unittest discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`), update `docs/ledger/DELTA_AND_GUI.md`, fix the minor M-09.7 anchor link in `LEDGER.md` (`#m-097-settings-metadata-and-metadata-result-dialogs`), bump `1.0.139 -> 1.0.140` (`src/__init__.py`, `README.md`, `LEDGER.md`), commit & push branch, and publish verification report to `ImaterialC/A`.
- **Phase 3 — Lead Web AI (Tier 1):**
  - Open PR, audit exact head + Windows/Ubuntu CI, squash-merge, close out the **entire GUI track of `M-09`**, and advance directly to **`M-09.9A`** (`src/dataminer.py` local prep + retry + failure store).
