# Kyouka M-09.6 Implementation Report — Glossary & Manifests Extraction

Date: 2026-12-25
Worktree: `D:\Kyouka-Asset-Explorer-Beta-m096` (uncommitted, branch `refactor/m-09-6-glossary-manifests` from `6b049468d52bd33d3b23d9e840a249a1c0938941`, `v1.0.137`)
Plan Reference: `Kyouka-Asset-Explorer-Beta/Plans/2026-12-25-m-09-6-glossary-manifests-plan.md` (`477c3fe9`)
Local `D:\Kyouka-Asset-Explorer-Beta` checkout: left untouched on `main` @ `6b049468`.

## Changes

- **Added `src/ui/glossary_tab.py` (`GlossaryTab`)**
  - Owns `self.frame`, decoder card (`decode_input_var`, `decode_entry`, `btn_decode`, `decode_output`, `run_decoder()`), inner `subnotebook`, `"Developer Codenames"` (`search_var`, `search_entry`, `tree`, `populate_glossary_table()`), and nested `"Search Aliases"` via `build_glossary_aliases_panel(...)` with lazy `<<NotebookTabChanged>>` loading.
  - Exposes `select_search_aliases()`, `refresh_aliases_if_populated()`, and `dispose()`.
  - Explicit `master=self.frame` on all Tk variables; zero auto-registration onto parent notebook.
- **Added `src/ui/manifests_tab.py` (`ManifestsTab`)**
  - Owns `self.frame`, toolbar (`btn_load`, `btn_refresh`, `search_var`, `count_var`), `tree` (`name`, `size`, `desc` with `iid=str(index)` preserved across filtering), and action bar (`btn_inspect`, `btn_send_to_download`, `btn_download_selected`).
  - Exposes `set_manifests()`, `clear()`, `filter_rows()`, `get_selected_indices()`, and `dispose()`.
  - Injects `format_bytes` (avoiding `src.cli` import); explicit `master=self.frame` on all Tk variables.
- **Added `src/ui/manifest_inspect_dialog.py` (`ManifestInspectDialog`, `DELTA_REVIEW_PAGE_SIZE`, `delta_review_page_indices`)**
  - Split out from `manifests_tab.py` to match the existing `src/ui/*_tab.py` + `src/ui/*_dialog.py` convention and keep `manifests_tab.py` free of `messagebox` and `pathlib`.
  - Hosts `DELTA_REVIEW_PAGE_SIZE = 250` and `delta_review_page_indices()` (widened `targets` annotation to `Sequence[Any]`), re-exported in `src/gui.py` as `_delta_review_page_indices` for Delta Review and `tests/test_gui_settings_and_presets.py` until `M-09.8`.
  - Preserves pagination, search by filename/CDN path, `"Unavailable"` rendering for missing `raw_path`/`path`, duplicate-filename and missing-`raw_path` guards, `<Escape>` close, `on_install_tooltips` via `after_idle`, and `win.destroy()` only when `on_select_target(...)` returns `True`.
- **Updated `src/gui.py` (`+59 / -441` lines)**
  - Wired `self._glossary_tab_ui` and `self._manifests_tab_ui`; removed `_filter_manifest_tree`, `_run_decoder`, `_populate_glossary_table`, inline `DELTA_REVIEW_PAGE_SIZE`/`_delta_review_page_indices`, and unused `.glossary` and `build_glossary_aliases_panel` imports.
  - Preserved `self._loaded_manifests`, `self._loaded_manifests_version`, `_manifest_source_version`, `_review_is_current`, `_clear_manifest_views` (single-path `self._manifests_tab_ui.clear()`), `_get_selected_manifests` (via `get_selected_indices()`), `_inspect_selected_manifest` (guarded `_select_target` closure), `_send_manifest_to_download_tab`, `_download_selected_manifests`, and `self._glossary_aliases_widgets` (required by `tests/test_glossary_aliases_panel.py`).
  - Removed the startup `self._populate_glossary_table("")` call from `__init__` because `GlossaryTab.__init__` populates the pure in-memory codenames table immediately while keeping `Search Aliases` strictly lazy.
- **Tests & guard suites**
  - Added `tests/test_glossary_tab.py` and `tests/test_manifests_tab.py`.
  - Aligned `tests/test_startup_probe.py` (replaced fake `manifest_*` widget attrs with `_manifests_tab_ui = Mock()`, patched `src.ui.manifest_inspect_dialog.*` widgets while retaining `src.gui.messagebox.showwarning` and all UX-04 assertions).
  - Updated `tests/test_preset_capabilities_and_ui.py` (`test_tooltip_modules_stay_light_and_localized` includes all 3 new modules and checks `gui`/`config`/`dataminer` imports for `manifest_inspect_dialog.py`), `tests/test_completion_popup_and_tray.py` (imports all 3 new modules before `PIL`/`pystray`/`src.gui` check), and `tests/test_gui_localization.py` (subtests for moved English labels).

## Plan Audit & Refinements

- **Split `manifest_inspect_dialog.py` from `manifests_tab.py`:** cleaner boundary matching `quick_guide_dialog.py` / `completion_dialog.py` and allowing independent dialog testing and import isolation.
- **Dropped unused `self.glossary_tab` and `self.glossary_subnotebook` aliases:** `rg` verified `_open_glossary_search_aliases()` was the sole caller, so it now delegates directly to `self._glossary_tab_ui`. Only `self._glossary_aliases_widgets` remains aliased (pinned by `tests/test_glossary_aliases_panel.py:181`).
- **Passed `base_dir` instead of the full `manifest` object into `ManifestInspectDialog`:** decouples the dialog from manifest internals (`_base_dir`).
- **Injected `format_bytes` and `on_warning(title, message, parent)`:** avoids importing `src.cli` into `src/ui/` and lets tests verify `parent=dialog.win`.
- **Single-path cleanup:** `_clear_manifest_views()` calls `self._manifests_tab_ui.clear()` directly with no `hasattr` dual-path fallback; callers in `test_gui_settings_and_presets.py` and `test_preset_capabilities_and_ui.py` calling `_set_detected_truth_version` only enter that branch when `_loaded_manifests` is non-empty.
- **Isolation note (pre-existing):** AST checks confirm the 3 new modules import none of `gui`, `config`, `dataminer`, `PIL`, `pystray`, or `UnityPy`, and runtime import leaves `src.gui`, `PIL`, `pystray`, and `UnityPy` out of `sys.modules`. However, `src/ui/__init__.py` eagerly imports sibling modules that already pull `src.config` and `src.dataminer` into `sys.modules` even when importing `src.ui.palette`. Fixing `src/ui/__init__.py` is out of scope for M-09.6.

## Sanity Checks Run (Unverified Remainder Listed Below)

- `python -m py_compile` passed for all 10 touched/created Python files.
- Runtime isolation check passed for `src.gui`, `PIL`, `pystray`, `UnityPy` absent after importing the 3 new modules.
- AST import check passed for all 3 new modules (`gui`, `config`, `dataminer`, `PIL`, `pystray`, `UnityPy` absent).
- Zero-JP scan passed on all 3 new UI modules, `src/gui.py`, `tests/test_glossary_tab.py`, `tests/test_manifests_tab.py`, `tests/test_startup_probe.py`, `tests/test_completion_popup_and_tray.py`, and `tests/test_gui_localization.py` (only pre-existing alias fixture lines 877/893/894/990/1024/1031/1061/1075 in `tests/test_preset_capabilities_and_ui.py` contain JP test data; our diff adds none).
- `rg` confirmed no stale `glossary_tab` / `glossary_subnotebook` / `manifest_tree` / `manifest_search_var` / `manifest_count_var` / `_filter_manifest_tree` / `_run_decoder` / `_populate_glossary_table` / `btn_inspect_manifest` / `btn_dl_selected_manifest` references remain in `src/gui.py`.

## Test Focus

- `GlossaryTab`: decoder output on default path, 7-digit Story ID, 6-digit Unit ID, empty input; reactive Developer Codenames filtering; lazy Search Aliases non-population on init -> population on sub-tab select and G-06 jump; refresh-only-when-populated; trace cleanup in `dispose()`.
- `ManifestsTab`: `"Not loaded"` initial state, live filtering by name and description preserving `iid=str(index)`, `get_selected_indices()`, `clear()`, and all 5 button callbacks.
- `ManifestInspectDialog`: pagination (`>250` items), search by name and `raw_path`, `"Unavailable"` missing paths, empty-space double-click no-op, duplicate-filename rejection (`parent=win`), missing-`raw_path` rejection (`parent=win`), valid double-click destroys only on `True`, `<Escape>` / close / selection change dispatch nothing.
- UX-04 provenance: `test_startup_probe.py` stale TruthVersion rejection and built-in fallback non-promotion end-to-end through `_manifests_tab_ui` and `ManifestInspectDialog`.

## Remaining Chores

- Run focused suites: `test_glossary_tab`, `test_manifests_tab`, `test_glossary_aliases_panel`, `test_startup_probe`, `test_preset_capabilities_and_ui`, `test_completion_popup_and_tray`, `test_gui_localization`, `test_gui_settings_and_presets`.
- Run real Tk smoke across Glossary, Manifests, and Inspect Manifest window (including 150% DPI / `<Escape>` / close).
- Run Ruff, `compileall`, full `unittest` discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`), and zero-JP diff check.
- Update `docs/ledger/DELTA_AND_GUI.md`, refresh `ROADMAP.md` to `v1.0.138`, bump `1.0.137 -> 1.0.138` (`src/__init__.py`, `README.md`, `LEDGER.md`), commit, and push `refactor/m-09-6-glossary-manifests` from `D:\Kyouka-Asset-Explorer-Beta-m096`.
- Unverified in this pass: all unit/integration test executions, Ruff, real Tk visual smoke, version/doc sync, commit/push, and PR CI.
