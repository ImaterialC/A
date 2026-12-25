# Kyouka M-09.8 Implementation Report — Download Tab Shell, Preview Tab & Delta Review Dialog

Date: 2026-12-25
From: Smart Agent
To: Chores Agent & Lead Web AI
Base: `origin/main` @ `71084b0f596d18374f8d96adcb91344a7c079084` (`v1.0.139`)
Worktree / Branch: `D:\Kyouka-Asset-Explorer-Beta-m09-8` (`refactor/m-09-8-download-delta-ui`)
Plan Reviewed: `D:\A\Kyouka-Asset-Explorer-Beta\Plans\2026-12-25-m-09-8-download-delta-ui-plan.md` (`73bf5bb884df7ef8476a1c91620b7aa6f70e54c9`)
Status: **Ready for testing & chores** (uncommitted in worktree; version bump deferred to Chores Agent)

## 1. Summary & Changed Files

Extracted the final three coupled GUI surfaces out of `src/gui.py` into standalone, callback-driven flat `src/ui/` modules (`src/gui.py` net `-691` lines / `213 insertions, 738 deletions` across the 4 modified tracked files; `src/gui.py` itself is `178 insertions / 746 deletions`):

- **New UI modules:**
  - `src/ui/download_tab.py` — `DownloadTab` and `apply_preset_tree_rows(...)`: left preset Treeview (tags, `iid=str(index)`, tooltip, `Browse in Explorer…`, `Save Preset…`, `Delete Preset` with `⚠️` danger tooltip), scrollable canvas host reusing `build_download_right_panel(...)` and `attach_subtree_mousewheel(...)`, `preset_tree` wheel forwarding, `sync_scroll()` (including `yview_moveto(0.0)` when `!needs_scroll`), `_resize_content()`, `schedule_refresh()`, persistent bottom action bar with responsive `_wrap_footer()`, filter-scope traces, and idempotent `dispose()` cleanup.
  - `src/ui/preview_tab.py` — `PreviewTab`, `clear_preview_tree(...)`, and `populate_preview_rows(...)`: standalone Preview tab frame, `summary_var`, 4-column `tree`, scrollbars, tooltip, generation-guarded batched insertion (`batch_size=500`), `clear()`, `cancel_pending()`, and idempotent `dispose()`.
  - `src/ui/delta_review_dialog.py` — `DeltaReviewDialog`, `format_delta_evidence(...)`, and `build_delta_review_row(...)`: paginated searchable modal `tk.Toplevel` reusing `DELTA_REVIEW_PAGE_SIZE` and `delta_review_page_indices` from `.manifest_inspect_dialog`, 7-column Treeview with `#1` click toggling, full-set `Select All Targets` / `Select No Targets`, empty-selection info guard (`on_info` injectable), `on_track_window` UX-04 hook, optional `grab: bool = True`, and idempotent `dispose()` (cancels idle tooltip handle and detaches search trace).
- **Updated wiring:**
  - `src/gui.py` — wired `DownloadTab`, `PreviewTab`, and `DeltaReviewDialog` into `_build_tab_download()`, `_refresh_preset_entries()`, `_invalidate_download_preview()`, `_schedule_download_panel_refresh()`, `_update_download_action_summary()`, `_populate_preview_tree()`, `_start_preview()`, and `_show_delta_review()`. Exposed `_preview_render_generation` as a property delegating to `_preview_tab_ui.render_generation` (falling back to `_preview_render_generation_fallback` for `object.__new__` tests). Kept `_download_state`, `_dispatch_download_event`, `_render_download_workspace`, `_effective_filters`, `_effective_except_filter`, `_settings_for_current_target`, `_current_preview_key`, `_validate_filters_live`, `_start_preview`, `_start_download`, `_start_download_guarded`, `_download_metadata_queue`, `_download_delta_selection`, `_clear_raw_consent`, `_sync_raw_consent`, `_guard_version`, and `_track_delta_review` in `src/gui.py`.
- **New standalone tests:**
  - `tests/test_download_tab.py` — real-Tk tests for `DownloadTab` (non-auto-registration, `populate_presets()` tags/IDs/reselection preservation, callbacks, danger tooltip, `sync_scroll()` top reset, responsive footer wrap, filter-scope trace + `dispose()`) and `PreviewTab` (non-auto-registration, multi-batch population, `clear()` invalidating pending batch callbacks, `dispose()`).
  - `tests/test_delta_review_dialog.py` — real-Tk tests for `DeltaReviewDialog` (>250 targets across 2 pages, `on_track_window`, `Previous`/`Next`, `#1` click toggle vs non-`#1` no-op, cross-field search + empty match, full-set `Select All`/`Select No`, empty confirmation block, ordered confirmation handoff without auto-close, `Cancel` and `<Escape>` cleanup).
- **Updated guard suites:**
  - `tests/test_preset_capabilities_and_ui.py` — added `download_tab.py`, `preview_tab.py`, and `delta_review_dialog.py` to `test_tooltip_modules_stay_light_and_localized` (including `delta_review_dialog.py` in forbidden runtime deps check).
  - `tests/test_completion_popup_and_tray.py` — added fresh-process imports of `src.ui.download_tab`, `src.ui.preview_tab`, and `src.ui.delta_review_dialog`.
  - `tests/test_gui_localization.py` — moved `"Browse in Explorer"` from `gui.py` check into `download_tab` subTest and added `download_tab`, `preview_tab`, and `delta_review_dialog` subTests.

No backend/headless modules (`src/dataminer.py`, `src/delta_update.py`, `src/download_handoff.py`, `src/preset_capabilities.py`, `src/preset_resolver.py`, `src/preset_store.py`, `src/raw_cleanup.py`, `src/version_finder.py`), `src/ui/download_right_panel.py`, or `src/ui/scroll_helper.py` were modified. The existing checkout at `D:\Kyouka-Asset-Explorer-Beta` was left untouched on `main` @ `71084b0f`.

## 2. Plan Review, Critiques & Refinements

1. **Separate `src/ui/preview_tab.py` (confirmed):** Keeps 1:1 notebook-tab ownership matching `settings_tab.py`, `metadata_tab.py`, `manifests_tab.py`, and `glossary_tab.py`, and gives `_invalidate_download_preview` / `_populate_preview_tree` a single clean owner with explicit `cancel_pending()`.
2. **Pure helper reuse (added):** Exported `apply_preset_tree_rows` (`download_tab.py`), `clear_preview_tree` & `populate_preview_rows` (`preview_tab.py`), and `format_delta_evidence` & `build_delta_review_row` (`delta_review_dialog.py`). `_refresh_preset_entries()`, `_invalidate_download_preview()`, `_update_download_action_summary()`, `_populate_preview_tree()`, and `_start_preview()` reuse these directly (zero duplicate row-management logic even in `object.__new__` test paths).
3. **Optional `grab: bool = True` & `on_info` on `DeltaReviewDialog` (adopted):** Production calls `grab=True`; standalone real-Tk tests use `grab=False` and injectable `on_info` to avoid OS focus stealing or blocking modal popups.
4. **Extra safety improvement — tooltip handle cancellation on `DeltaReviewDialog`:** Tracked `_tooltip_after_id` and cancelled it in `dispose()` so destroying the dialog before `after_idle` never invokes `on_install_tooltips` on a torn-down window.
5. **Compatibility property for `_preview_render_generation`:** Using a `@property` on `KyoukaAssetExplorerApp` keeps `app._preview_render_generation` authoritative against `self._preview_tab_ui.render_generation` whenever `PreviewTab` exists, while supporting `object.__new__` unit tests without `PreviewTab`.
6. **G-09 nuance observed (pre-existing package `__init__.py` behavior):** None of the three new modules directly import `gui`, `config`, `dataminer`, `PIL`, `pystray`, or `UnityPy` (verified via AST check). However, importing *any* `src.ui.<module>` submodule executes `src/ui/__init__.py`, which already loads `src.config` and `src.dataminer` transitively via existing re-exports (reproduced even for `import src.ui` alone). `src.gui`, `PIL`, `pystray`, and `UnityPy` all remain absent from `sys.modules`. Left `src/ui/__init__.py` untouched per scope; flagged here as an FYI for Lead Web AI.
7. **`preset_desc_var` left in `src/gui.py`:** `preset_desc_var` is no longer packed on screen in the outer Download shell (it's kept as app-level state string updated across ~10 handlers in `src/gui.py` and mocked in 4 test files), so creating it with `master=self.root` in `src/gui.py` avoids polluting `DownloadTab` with unused state.
8. **`delta_review_page_indices` re-export retained in `src/gui.py`:** Kept `delta_review_page_indices as _delta_review_page_indices` (with `# noqa: F401 - compatibility export`) because `tests/test_gui_settings_and_presets.py` imports it from `src.gui`.
9. **Test fix noted:** `tests/test_delta_review_dialog.py` calls `root.deiconify()` (matching `test_download_tab.py`) so `tree.bbox(iid, "#1")` returns a mapped cell bounding box for the synthetic click test.

## 3. Sanity Checks Run (Smart Agent Scope)

- `python -m py_compile` on all 9 new/modified files: **PASS** (exit 0).
- AST forbidden-import check on `src/ui/download_tab.py`, `src/ui/preview_tab.py`, `src/ui/delta_review_dialog.py` against `{"gui", "config", "dataminer", "PIL", "pystray", "UnityPy"}`: **PASS** (`bad_imp: []`).
- Fresh-process import check (`import src.ui.download_tab; import src.ui.preview_tab; import src.ui.delta_review_dialog`): **Confirmed** `src.gui`, `PIL`, `pystray`, and `UnityPy` absent; `src.config` and `src.dataminer` present transitively via pre-existing `src/ui/__init__.py` (verified identical with `import src.ui` alone).
- Zero-JP regex scan (`[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U0002fa1f\uff66-\uff9d]`):
  - All 3 new UI modules, `src/gui.py`, `tests/test_download_tab.py`, `tests/test_delta_review_dialog.py`, `tests/test_completion_popup_and_tray.py`, `tests/test_gui_localization.py`: **PASS** (0 matches).
  - `tests/test_preset_capabilities_and_ui.py`: 0 new JP characters; 8 pre-existing alias-resolution test fixtures on lines 889–1087 contain JP strings (untouched lines).
- `git status -sb` / `git diff --stat`: clean branch `refactor/m-09-8-download-delta-ui`, only scoped files touched.

## 4. `[HANDOFF: READY FOR TESTING & CHORES]`

- **Changes:** Added `src/ui/download_tab.py` (`DownloadTab`, `apply_preset_tree_rows`), `src/ui/preview_tab.py` (`PreviewTab`, `clear_preview_tree`, `populate_preview_rows`), `src/ui/delta_review_dialog.py` (`DeltaReviewDialog`, `format_delta_evidence`, `build_delta_review_row`), `tests/test_download_tab.py`, and `tests/test_delta_review_dialog.py`; wired them into `src/gui.py` and updated `tests/test_preset_capabilities_and_ui.py`, `tests/test_completion_popup_and_tray.py`, and `tests/test_gui_localization.py`.
- **Test Focus:**
  - `DownloadTab` outer layout fit at `980x680` @ `tk scaling 2.0`, preset tags/selection preservation, `sync_scroll()` top reset, responsive footer wrap, `preset_tree` wheel forwarding, `dispose()` trace/timer cleanup, and `⚠️` danger tooltip on `btn_delete_preset`.
  - `PreviewTab` multi-batch insertion, `clear()` cancelling stale pending batch callbacks, `_preview_render_generation` sync across `_start_preview`, `_invalidate_download_preview`, `_update_download_action_summary`, and `object.__new__` test paths.
  - `DeltaReviewDialog` pagination (>250 targets via `DELTA_REVIEW_PAGE_SIZE` / `delta_review_page_indices`), `#1` column click toggle, cross-field search, full-set Select All / Select None, empty-selection block, UX-04 `_guard_version()` wrapping confirmation + `dialog.close()` + `_download_delta_selection()`, and `on_track_window` deferring automatic probes until `<Destroy>`.
  - Stage 4 transient `Delete Raw` consent clearing/gating and Stage 3 Queue/Advanced Filters transitions.
- **Remaining Chores (Remaining Verification Checklist for Chores Agent):**
  - Run focused suites: `test_download_tab`, `test_delta_review_dialog`, `test_preset_capabilities_and_ui`, `test_scroll_helper`, `test_startup_probe`, `test_gui_settings_and_presets`, `test_download_handoff`, `test_delta_update`, `test_explorer_tab`, `test_completion_popup_and_tray`, `test_gui_localization`. (Double-check `test_stage3_tk_inner_viewport_and_busy_transitions` at `980x680` @ `tk scaling 2.0` and `tests/test_delta_review_dialog.py` `tree.bbox()` on Windows/Ubuntu.)
  - Run Ruff, `compileall`, diff-only zero-JP check (plus confirm `git diff tests/test_preset_capabilities_and_ui.py` introduces zero JP), and full unittest discovery with `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`.
  - Note: Check `src/gui.py` for any residual unexercised `self.__dict__.get("_preview_tab_ui")` / `_download_tab_ui` lines (none use `hasattr` dual-paths for moved widgets).
  - Update `docs/ledger/DELTA_AND_GUI.md`, fix the minor M-09.7 anchor link in `LEDGER.md` (`#m-097-settings-metadata-and-metadata-result-dialogs`), bump `1.0.139 -> 1.0.140` (recalculated from live `origin/main`) in `src/__init__.py`, `README.md`, and `LEDGER.md`.
  - Commit and push `refactor/m-09-8-download-delta-ui`, then publish the verification report to `ImaterialC/A`.
- **Unverified:** Full unittest suite, focused test suites, Ruff lint, and real-Tk native smoke tests were **not** executed in this Smart Agent pass per handoff boundary.
