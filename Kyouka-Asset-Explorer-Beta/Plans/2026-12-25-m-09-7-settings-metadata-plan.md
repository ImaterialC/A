# Kyouka M-09.7 — Detailed Implementation Plan: Settings Tab & Metadata Tab / Cross-Ref / Asset Matches Extraction

Date: 2026-12-25
From: Lead Web AI
To: Smart Agent (Senior AI Peer) & Chores Agent
Status: Drafted for direct execution — Smart Agent is explicitly invited to develop, improvise, refine, push back, or critique any boundary, module split, or API shape below against live `src/gui.py` and `tests/`.
Target Version: `1.0.139` (recalculate from live `origin/main` at Chores promotion; do not bump during Smart Agent coding pass)

## 1. Baseline & Authoritative References

- **Target Repo & Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta`, `origin/main` @ `db632b7d93306250007ff8984bd67fe36de849d8` (`v1.0.138`, PR #193 merged, 0 open PRs).
- **Consolidated M-09 Plan:** `ImaterialC/A` `Kyouka-Asset-Explorer-Beta/Plans/2026-12-25-m-09-consolidated-completion-plan.md` (`440c522c`, consolidates blueprint PRs 14–18).
- **M-09 Blueprint & Agreed Exit Gate:** `ImaterialC/A` `Kyouka-Asset-Explorer-Beta/Reports/2026-12-20-m-09-decomposition-plan.md` (`9abf6cb6`).
- **Proven Controller Templates:**
  - `src/ui/metadata_footer.py` (already extracted; MUST be reused by `MetadataTab`)
  - `src/ui/glossary_tab.py`, `src/ui/manifests_tab.py`, `src/ui/manifest_inspect_dialog.py` (PR #193, `M-09.6`)
  - `src/ui/local_converter_tab.py`, `src/ui/spine_tab.py`, `src/ui/failed_tab.py`, `src/ui/log_tab.py`

## 2. Objective & Scope Boundary

Extract the **Settings** tab and the **Metadata** tab (along with its **Unity Cross-Reference** and **Supporting CDN Asset Matches** result windows) out of `src/gui.py` into clean, callback-driven flat `src/ui/` modules while preserving 100% of existing runtime behavior, UX-04 TruthVersion provenance guards, `980x680` @ `tk scaling 2.0` layout fit, and G-09 import isolation:

1. **Settings Tab** (`_build_tab_settings`, External Media Tools / TypeTree controls, Master DB provider row, worker/timeout spinboxes, default conversion toggles, tray/bring-to-front options, tooltip list) -> `src/ui/settings_tab.py`.
2. **Metadata Tab** (`_build_tab_metadata`, search/category/Unit browser/skill-level controls, count label, dedicated out-of-tree alias banner, results `Treeview` with `iid=str(index)`, detail pane, and embedded `MetadataFooterWidgets`) -> `src/ui/metadata_tab.py`.
3. **Metadata Result Windows** (Unity Cross-Reference window and Supporting CDN Asset Matches window) -> `src/ui/metadata_dialogs.py` (or separate flat `*_dialog.py` modules if cleaner).

**Strictly Out of Scope for M-09.7:**
- Any behavior change, new settings field, wording redesign, or new major tab.
- Any edits to `src/dataminer.py`, `src/config.py`, `src/db_updater.py`, `src/metadata_catalog.py`, `src/metadata_asset_links.py`, `src/metadata_unity_links.py`, or `src/typetree_provider.py`.
- Leaving `hasattr(...)` dual-path fallbacks in `src/gui.py` for moved widgets.

## 3. Source-Grounded Analysis (Verified vs. To Verify on Live `src/gui.py`)

### A. Settings Tab (`_build_tab_settings` & Helpers)

**Verified from repository commits (`cff0207d`, `bb169ff7`, `266ad448`):**
- Pure-`grid()` two-column layout (`left`: Output Folder, External Media Tools `Audio Codec:`/`Video Codec:` + `Auto-Detect`, worker/timeout/retry spinboxes, `TruthVersion`, `Master DB Source` combobox + `Custom HTTPS URL`; `right`: Existing File Mode, Image Format, conversion toggles, tray & bring-to-front opt-ins, compact `TypeTree / DummyDll:` row with `Browse File...`, `Browse Folder...`, `Clear`; bottom row: `Save Settings to kyouka_config.json`, `Reset to Defaults`).
- **Layout & DPI contract:** Verified in `tests/test_typetree_provider.py::test_settings_ui_typetree_row_tooltips_save_clear_and_980x680_scaling_2` that `btn_clear_typetree` and `btn_save_settings` MUST fit within `980x680` at `tk scaling 2.0`. Preserve exact padding, entry widths, and grid layout.
- **Explicit per-widget tooltips & `_settings_tab_widgets`:** Every Settings control (28+ widgets) registers explicit English tooltips via `_register_widget_tooltip` and is tracked in `_settings_tab_widgets` (`tests/test_preset_capabilities_and_ui.py::test_settings_explicit_tooltips_cover_every_control_and_survive_renames`).
  - `Audio Codec:` and `Video Codec:` keep fixed base labels (no muted hint labels underneath; tool names `vgmstream-cli`, `UsmToolkit`, and `vgmstream\test.exe` live in tooltips).
  - Visible Master DB provider combo values are strictly `("Official Direct CDN (0003.cdb)", "Third-Party Mirror", "Custom URL")` (never `"Robo Ninon"` in visible labels or tooltips).
  - `Reset to Defaults` tooltip keeps the `⚠️` danger marker.
- **Codec auto-detect non-pinning semantics:** `_populate_codec_entries_from_settings()` displays auto-detected `vgmstream`/`UsmToolkit` paths inside blank entry boxes without mutating `self.settings` or writing `kyouka_config.json`; `_on_codec_entry_changed()` clears the corresponding `_auto_detected_codec_paths` marker only when the user edits away from the auto-detected path; `_save_settings_from_tab()` converts unchanged auto-detected paths back to `""` so unrelated saves never pin them.
- **App-owned save/apply/reset effects (MUST stay in `src/gui.py`):**
  - `_save_settings_from_tab()` (validation, `DatabaseUpdater.for_settings()`, zero-read `preflight_typetree_path()`, `RuntimeSettings.save()`), `_reset_settings_to_default()`, and `_apply_saved_settings()` (UX-04 `_supersede_probe()` / `_initialize_version_header()` / idle probe restart, preview invalidation without wiping Explorer tree on `typetree_path`-only changes, `Dataminer.reset_database_cache()`, `_clear_manifest_views()`, `_invalidate_explorer_alias_cache()`, `_refresh_tool_badges()`, `_refresh_master_db_status()`).
- **Heavy existing test surface to audit before choosing attribute aliases vs. test updates:**
  - `tests/test_preset_capabilities_and_ui.py`, `tests/test_typetree_provider.py`, `tests/test_gui_settings_and_presets.py`, and `tests/test_cdb_master_adapter.py` construct `object.__new__(KyoukaAssetExplorerApp)` and access `set_*` Tk vars, `audio_codec_label`, `video_codec_label`, `typetree_label`, `set_typetree_entry`, `btn_browse_typetree_*`, `btn_clear_typetree`, `btn_save_settings`, `master_db_source_combo`, `master_db_custom_url_entry`, `_settings_tab_widgets`, etc.
  - **Guidance for Senior AI:** Just like `LogTab` preserved `self.log_tab`/`self.log_text`/`self.btn_save_log` aliases on `KyoukaAssetExplorerApp`, check which thin aliases on `src/gui.py` avoid gratuitous churn in existing tests while keeping `SettingsTab` itself 100% standalone and callback-driven (instantiable without `KyoukaAssetExplorerApp`).

### B. Metadata Tab & Companion Result Windows

**Verified from repository commits (`80ea2de0`, `266ad448`):**
- **Metadata Tab (`_build_tab_metadata`):**
  - Uses `build_metadata_footer(...)` from `src/ui/metadata_footer.py` (`Export... ▾` Menubutton with 5 export items + `Find Supporting CDN Assets...` + `Cross-check DB ↔ Unity Text`).
  - Has dedicated out-of-tree `metadata_alias_banner_var` / `metadata_alias_banner_label` (`grid()`/`grid_remove()`), strictly outside `metadata_tree` so `iid=str(index)` stays 1:1 aligned with `_metadata_results` (`tests/test_preset_capabilities_and_ui.py::test_metadata_alias_banner_updates_outside_tree_without_shifting_iids`).
  - Availability gating (`_set_metadata_availability(available)`): disables DB-dependent search/unit/category/skill controls and calls `footer.set_db_export_enabled(available)` while keeping `Export Indexed Unity Text` enabled; clears alias banner and updates `metadata_count_var` when DB is missing.
- **Unity Cross-Reference Window (`_start_metadata_unity_cross_reference` -> dialog):**
  - Displays bounded DB-to-Unity text correlation and CDN candidate cross-evidence without conflating DB text, Unity serialized text, and filename/ID candidates.
  - Inspect-selected-bundle action is protected by UX-04 `@self._guard_version()` and `self._review_is_current(version)`.
- **Supporting CDN Asset Matches Window (`_start_metadata_asset_search` -> dialog):**
  - Displays manifest-scoped candidate matches (`MetadataAssetMatch`) with original CDN paths and evidence provenance.
  - Three explicit user-initiated handoffs (never auto-downloading on selection change or window close):
    1. Double-click / Use as exact target: checks `_review_is_current(source_truth_version)` and calls `_apply_exact_download_target(..., source="Master DB Metadata", source_version=source_truth_version)`, closing only when it returns `True`.
    2. Queue Selected: queues selected matches with `source_truth_version` into the unified Download Queue and closes.
    3. Download Selected: protected by UX-04 `@self._guard_version()` and `_review_is_current(source_truth_version)`, dispatching with `reviewed_version=source_truth_version`.

**To verify directly on live `src/gui.py` & `tests/` before editing:**
- Exact full bodies of `_build_tab_settings`, `_on_master_db_source_changed`, `_populate_codec_entries_from_settings`, `_auto_detect_codecs`, `_sync_settings_to_widgets`, `_save_settings_from_tab`, `_reset_settings_to_default`.
- Exact full bodies of `_build_tab_metadata`, `_set_metadata_availability`, `_set_metadata_alias_banner`, `_start_metadata_search`, `_show_selected_metadata_record`, Unit browser / skill level / inventory / comment-fields handlers, Unity cross-reference dialog builder, and Asset matches dialog builder.
- All test references to `metadata_*`, `btn_*metadata*`, `set_*`, `_settings_tab_widgets`, and `test_gui_localization.py` assertions for moved Settings/Metadata labels.

## 4. Proposed Architecture & Responsibility Split

### 1. `src/ui/settings_tab.py` — `SettingsTab`
- **Owns:**
  - `self.frame` (does NOT call `parent.add(...)`; `src/gui.py` remains sole owner of notebook registration).
  - All Settings form Tk variables (with explicit `master=self.frame`), widgets, `980x680` @ `tk scaling 2.0` pure-`grid()` layout, local custom-URL entry enable/disable toggle on Master DB provider change, local browse/clear handlers (with injectable dialog callbacks or callbacks passed from `src/gui.py`), explicit tooltip registration via injected `register_tooltip(widget, text)`, and `self.widgets` list (`_settings_tab_widgets` parity).
  - Clean `sync_from_values(...)` / `read_values()` (or snapshot dataclass) and `dispose()` for trace cleanup.
- **Imports allowed:** stdlib (`tkinter`, `tkinter.filedialog`, `tkinter.ttk`, `collections.abc`, `dataclasses`, `pathlib`, `typing`), `.palette` (if needed). **Zero imports** of `src.gui`, `src.config`, `src.dataminer`, `src.db_updater`, `src.typetree_provider`, `PIL`, `pystray`, or `UnityPy` — pass constants such as `master_db_provider_labels`, `max_download_workers`, `effective_process_limit`, and `image_formats` via constructor parameters!
- **Retained in `src/gui.py`:**
  - `_build_tab_settings()` instantiates `self._settings_tab_ui = SettingsTab(...)`, adds `frame` to `self.notebook` as `"Settings"`, and binds only the thin widget/var aliases required by existing app methods and test contracts.
  - `_populate_codec_entries_from_settings()`, `_auto_detect_codecs()`, `_sync_settings_to_widgets()`, `_save_settings_from_tab()`, `_apply_saved_settings()`, `_reset_settings_to_default()`, and header badge updates.

### 2. `src/ui/metadata_tab.py` — `MetadataTab`
- **Owns:**
  - `self.frame` (no auto-registration onto parent notebook).
  - Search/category/Unit browser/skill-level controls, `count_var`/`count_label`, out-of-tree `alias_banner_var`/`alias_banner_label` (`set_alias_banner(text)`), results `Treeview` (`set_results(...)` preserving `iid=str(index)` and clearing prior selection cleanly, `get_selected_index()`), detail `tk.Text` (`set_detail(text)`), `set_db_available(available)` toggling DB-dependent widgets + `self.footer.set_db_export_enabled(available)`, and embedded `MetadataFooterWidgets` via `build_metadata_footer(...)`.
  - Clean `dispose()` for trace cleanup.
- **Imports allowed:** stdlib, `.metadata_footer`, `.palette`, `.tooltips` (or injected `bind_tooltip`). **Zero imports** of `src.gui`, `src.config`, `src.dataminer`, `PIL`, `pystray`, or `UnityPy`.

### 3. `src/ui/metadata_dialogs.py` (or separate flat dialog modules)
- **Owns:**
  - **`MetadataUnityCrossRefDialog`:** `tk.Toplevel` presentation for DB ↔ Unity Text cross-reference results, evidence selection, `<Escape>` close, `on_install_tooltips` via `after_idle`, and explicit `on_inspect_bundle(...)` callback (app retains `@self._guard_version()` + `_review_is_current(version)` and background inspection).
  - **`MetadataAssetMatchesDialog`:** `tk.Toplevel` presentation for Supporting CDN Asset Matches, row selection, `<Escape>` close, `on_install_tooltips` via `after_idle`, and explicit callbacks `on_use_target(index) -> bool`, `on_queue_selected(indices) -> bool`, `on_download_selected(indices) -> bool` (destroying `win` only when the callback succeeds; closing/selection change never dispatches).
- **Retained in `src/gui.py`:**
  - `_metadata_results`, `_metadata_units`, `_metadata_units_cache_signature`, `_master_db_available`, all background search/export/cross-ref/download tasks, UX-04 `_guard_version()` / `_review_is_current()`, `_queue_metadata_targets()`, and `_apply_exact_download_target()`.

## 5. Mandatory Guard & Test Updates

1. **Lean focused regression tests:**
   - `tests/test_settings_tab.py`: standalone `SettingsTab` (callback-only, no app instance), custom-URL state toggling on provider change, tooltip registration coverage, `980x680` @ `tk scaling 2.0` fit, `dispose()` trace cleanup, plus app-level round-trip sanity.
   - `tests/test_metadata_tab.py`: standalone `MetadataTab` (callback-only, `set_results` preserving `iid=str(index)`, `set_alias_banner` outside tree, `set_db_available` disabling DB widgets + 4 DB exports while keeping Unity export enabled, detail text updates), plus standalone `MetadataUnityCrossRefDialog` & `MetadataAssetMatchesDialog` (selection change / `<Escape>` / close dispatches nothing; explicit action callbacks destroy only on `True`).
2. **Existing test & guard alignment:**
   - Update `tests/test_preset_capabilities_and_ui.py` (`test_tooltip_modules_stay_light_and_localized` AST & zero-JP check covering all new `src/ui/` modules — ensuring `gui`, `config`, `dataminer`, `PIL`, `pystray`, `UnityPy` are forbidden).
   - Update `tests/test_completion_popup_and_tray.py` (fresh-process import isolation for all new `src/ui/` modules).
   - Update `tests/test_gui_localization.py` (per-module `subTest` checks using `tab_source` for moved English labels while keeping all `gui.py` `source` checks intact).
   - Keep `tests/test_typetree_provider.py`, `tests/test_gui_settings_and_presets.py`, `tests/test_cdb_master_adapter.py`, and `tests/test_metadata_asset_links.py` green without leaving `hasattr` dual-path hacks in `src/gui.py`.

## 6. Execution Split (Quota-First Contract)

- **Phase 1 — Smart Agent (Tier 4, Core Engineering):**
  - Create clean worktree/branch `refactor/m-09-7-settings-metadata` from `origin/main` @ `db632b7d93306250007ff8984bd67fe36de849d8` (`v1.0.138`).
  - Inspect live `src/gui.py` and existing tests, critically evaluate and refine any seam in this plan if live code suggests a cleaner split, implement the extraction + lean focused tests + guard updates, and stop right after `py_compile` / AST / import / zero-JP sanity checks.
  - Publish implementation report to `ImaterialC/A/Kyouka-Asset-Explorer-Beta/Reports/2026-12-25-m-09-7-implementation-report.md`.
- **Phase 2 — Chores Agent (Tier 3):**
  - Run focused suites, real withdrawn native Tk smoke (including `980x680` @ `tk scaling 2.0`), Ruff, zero-JP diff scan, `compileall`, full unittest discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`), update `docs/ledger/DELTA_AND_GUI.md`, bump `1.0.138 -> 1.0.139` (`src/__init__.py`, `README.md`, `LEDGER.md`), commit & push branch, and publish verification report to `ImaterialC/A`.
- **Phase 3 — Lead Web AI (Tier 1):**
  - Open PR, audit exact head + Windows/Ubuntu CI, squash-merge, and advance to **`M-09.8`** (`Download` presentation + `Delta Review`).
