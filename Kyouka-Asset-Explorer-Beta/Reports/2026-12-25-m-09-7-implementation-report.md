# Kyouka M-09.7 Implementation Report — Settings Tab & Metadata Tab / Dialogs Extraction

Date: 2026-12-25
From: Smart Agent
To: Chores Agent & Lead Web AI
Branch: `refactor/m-09-7-settings-metadata`
Worktree: `D:\Kyouka-Asset-Explorer-Beta-m-09-7` (baseline `db632b7d93306250007ff8984bd67fe36de849d8`, `v1.0.138`; `D:\Kyouka-Asset-Explorer-Beta` left untouched on `main`)
Plan Audited: `Kyouka-Asset-Explorer-Beta/Plans/2026-12-25-m-09-7-settings-metadata-plan.md` (`5cdf5b9fc53b4bccd40bbdbd4cf92f4ae8cca5dc`)
Target Version (Chores bump): `1.0.139` (not bumped in this pass)

## [HANDOFF: READY FOR TESTING & CHORES]

- **Changes:**
  - Added [src/ui/settings_tab.py](file:///D:/Kyouka-Asset-Explorer-Beta-m-09-7/src/ui/settings_tab.py) (`SettingsTab`, `apply_master_db_custom_url_state`, 571 lines) — standalone, callback-driven Settings tab with injected worker caps, download modes, image formats, and Master DB provider labels; explicit `master=self.frame` on all Tk vars; pure-`grid()` `980x680` @ `tk scaling 2.0` layout preserved; explicit per-widget English tooltips (`vgmstream-cli`, `UsmToolkit`, `vgmstream\test.exe`, `"Third-Party Mirror"` hiding `"Robo Ninon"`, `⚠️` marker on `Reset to Defaults`); `dispose()` trace cleanup.
  - Added [src/ui/metadata_tab.py](file:///D:/Kyouka-Asset-Explorer-Beta-m-09-7/src/ui/metadata_tab.py) (`MetadataTab`, `apply_metadata_alias_banner`, `apply_metadata_category_controls`, `apply_metadata_availability`, `populate_metadata_tree`, `write_metadata_detail`, 565 lines) — reuses `src/ui/metadata_footer.py` directly, keeps the out-of-tree alias banner (`grid()`/`grid_remove()`), enforces 1:1 `iid=str(index)` row identity, and disables DB controls + export entries `0..3` while keeping `Export Indexed Unity Text` (index `4`) active when Master DB is missing.
  - Added [src/ui/metadata_dialogs.py](file:///D:/Kyouka-Asset-Explorer-Beta-m-09-7/src/ui/metadata_dialogs.py) (`MetadataUnityCrossRefDialog`, `MetadataAssetMatchesDialog`, `_format_cross_ref_detail`, 907 lines) — flat dialog module keeping both result windows decoupled from `src.gui`; explicit-action-only callbacks (selection change, `<Escape>`, and closing dispatch nothing); dialogs close only when action callbacks return `True`; `MetadataUnityCrossRefDialog` preserves `has_unitypy` / `can_inspect` / `identifier_candidate` / `asset_bundle` eligibility gating and atomic JSON report export.
  - Updated [src/gui.py](file:///D:/Kyouka-Asset-Explorer-Beta-m-09-7/src/gui.py) (`10,447` → `9,133` lines; `-1,314` net) — `_build_tab_settings()`, `_build_tab_metadata()`, `_show_metadata_unity_cross_reference()`, and `_show_metadata_asset_matches()` now delegate strictly to the new `src/ui/` modules with zero `hasattr` dual-path fallbacks; thin widget/var aliases stay on `KyoukaAssetExplorerApp` so existing `object.__new__(KyoukaAssetExplorerApp)` tests remain intact without gratuitous mock churn; app retains `_populate_codec_entries_from_settings()`, `_on_codec_entry_changed()`, `_auto_detect_codecs()`, `_save_settings_from_tab()`, `_reset_settings_to_default()`, `_apply_saved_settings()`, background tasks, UX-04 `with self._guard_version():` + `_review_is_current(...)`, `_queue_metadata_targets()`, and `_apply_exact_download_target()`.
  - Added lean standalone tests: [tests/test_settings_tab.py](file:///D:/Kyouka-Asset-Explorer-Beta-m-09-7/tests/test_settings_tab.py) (133 lines) and [tests/test_metadata_tab.py](file:///D:/Kyouka-Asset-Explorer-Beta-m-09-7/tests/test_metadata_tab.py) (223 lines).
  - Updated shared guard suites: [tests/test_preset_capabilities_and_ui.py](file:///D:/Kyouka-Asset-Explorer-Beta-m-09-7/tests/test_preset_capabilities_and_ui.py) (expanded AST & zero-JP guard to `settings_tab.py`, `metadata_tab.py`, `metadata_dialogs.py` and added `UnityPy` to forbidden imports), [tests/test_completion_popup_and_tray.py](file:///D:/Kyouka-Asset-Explorer-Beta-m-09-7/tests/test_completion_popup_and_tray.py) (fresh-process import check now includes the 3 new modules and asserts `'UnityPy' not in sys.modules`), and [tests/test_gui_localization.py](file:///D:/Kyouka-Asset-Explorer-Beta-m-09-7/tests/test_gui_localization.py) (moved Settings labels checked in `settings_tab.py` and added `metadata_tab.py` / `metadata_dialogs.py` label subtests).
  - Untouched forbidden files verified clean: `src/dataminer.py`, `src/config.py`, `src/db_updater.py`, `src/metadata_catalog.py`, `src/metadata_asset_links.py`, `src/metadata_unity_links.py`, `src/typetree_provider.py`.

- **Key Plan Refinements / Audit Findings:**
  1. **Kept flat `src/ui/metadata_dialogs.py` (two classes, one file):** matches the plan's primary option and shares palette/tooltip/formatting conventions cleanly without fragmenting into extra tiny files. Note it is 907 lines (pure Tk view/layout/formatting extraction); splitting into `metadata_cross_ref_dialog.py` + `metadata_asset_matches_dialog.py` later is optional if desired.
  2. **Pure helper functions exported from `settings_tab.py` / `metadata_tab.py`:** extracting `apply_master_db_custom_url_state`, `apply_metadata_alias_banner`, `apply_metadata_category_controls`, `apply_metadata_availability`, `populate_metadata_tree`, and `write_metadata_detail` eliminated duplicate logic between `src/gui.py` and the new UI classes so `object.__new__` tests call through a single implementation (zero dual paths).
  3. **UX-04 guard shape in extracted dialog callbacks:** `_inspect_selected_bundle` and `_download_selected` wrap their entire body in `with self._guard_version():` (same runtime behavior as the previous `@self._guard_version()` decorator on the nested closure, since `_guard_version` is a `@contextmanager`), while `MetadataAssetMatchesDialog._handle_download_selected` returns `False` so the dialog stays open to display completion status matching the original behavior.
  4. **Pre-existing `src/__init__.py` eager-import discovery:** running `import src.ui.settings_tab` in a fresh interpreter triggers `src/__init__.py`, which already eagerly imports `src.config`, `src.dataminer`, `src.db_updater`, and `src.typetree_provider` on `main`. Therefore:
     - AST checks prove zero direct imports of `gui`, `config`, `dataminer`, `db_updater`, `typetree_provider`, `PIL`, `pystray`, or `UnityPy` in all 3 new `src/ui/` modules.
     - `test_completion_popup_and_tray.py` asserts `'PIL'`, `'pystray'`, `'UnityPy'`, and `'src.gui'` are absent from `sys.modules`, while omitting `'src.config'` / `'src.dataminer'` runtime assertions to avoid a false failure caused by `src/__init__.py` (outside M-09.7 scope).
  5. **`btn_clear_typetree` / `btn_save_settings` DPI test note:** `tests/test_settings_tab.py::test_standalone_fit_inside_980x680_at_tk_scaling_2` calls `root.deiconify()` briefly before `root.update()` so Tk realizes geometry on offscreen coordinates (`+9000+9000`); Chores Agent should confirm on both Windows and headless Linux/Xvfb (skip if Tk unavailable).

- **Static / Sanity Checks Completed (Smart Agent Scope):**
  - `python -m py_compile` on all 9 created/modified Python files: **PASS** (`PY_COMPILE_OK`).
  - AST forbidden-import + zero-JP check across `src/ui/settings_tab.py`, `src/ui/metadata_tab.py`, `src/ui/metadata_dialogs.py`, `tests/test_settings_tab.py`, `tests/test_metadata_tab.py`: **PASS** (`AST+JP_OK`).
  - Fresh-process subprocess import isolation check (exact `test_completion_popup_and_tray.py` snippet): **PASS** (`SUBPROCESS_IMPORT_OK`).
  - Zero-JP scan across `git diff -U0` added lines and all 5 new files: **PASS** (`DIFF_AND_NEW_ZERO_JP_OK`).
  - Existing checkout `D:\Kyouka-Asset-Explorer-Beta` clean on `main...origin/main`: **PASS**.

- **Unverified / Test Focus (for Chores Agent):**
  - No `unittest` / `pytest` suites, Ruff, full `compileall`, version bump, doc sync, git commit, or push have been run yet.
  - Critical runtime scenarios:
    1. `tests/test_settings_tab.py` and `tests/test_metadata_tab.py` (standalone Tk widgets, `980x680` @ `tk scaling 2.0`, trace `dispose()`, explicit-action-only dialog callbacks).
    2. `tests/test_typetree_provider.py` (specifically `test_settings_ui_typetree_row_tooltips_save_clear_and_980x680_scaling_2`).
    3. `tests/test_preset_capabilities_and_ui.py` (tooltips covering all 28+ controls, `"Third-Party Mirror"` hiding `"Robo Ninon"`, non-pinning auto-detected codec saves, alias banner outside tree without shifting `iid`s, AST guard).
    4. `tests/test_gui_settings_and_presets.py`, `tests/test_cdb_master_adapter.py`, `tests/test_metadata_asset_links.py`, `tests/test_metadata_unity_links.py`, `tests/test_completion_popup_and_tray.py`, `tests/test_gui_localization.py`.
    5. Verify `btn_clear_typetree` / `btn_save_settings` fit at `980x680` @ `tk scaling 2.0` on real Windows Tk and confirm `root.deiconify()` in `tests/test_settings_tab.py` does not cause focus flicker or Xvfb issues.
    6. Double-check `MetadataUnityCrossRefDialog` inspect flow (`_guard_version` + `_review_is_current`, cancellation, error recovery) and `MetadataAssetMatchesDialog` double-click/queue/use-target/download flows (closing/selection dispatches nothing; non-unique filename warning still blocks regex handoff).

- **Remaining Chores & Verification Checklist:**
  1. Run focused tests in `D:\Kyouka-Asset-Explorer-Beta-m-09-7`:
     `python -m unittest tests.test_settings_tab tests.test_metadata_tab tests.test_typetree_provider tests.test_preset_capabilities_and_ui tests.test_gui_settings_and_presets tests.test_cdb_master_adapter tests.test_metadata_asset_links tests.test_metadata_unity_links tests.test_completion_popup_and_tray tests.test_gui_localization`
  2. Run `ruff check` on modified/new files and `python -m compileall -q src tests`.
  3. Run full discovery suite: `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__ python -m unittest discover -s tests`.
  4. Verify zero-JP scan on final branch diff and confirm forbidden backend files remain unmodified.
  5. Update `docs/ledger/DELTA_AND_GUI.md` for `SettingsTab`, `MetadataTab`, and `metadata_dialogs.py`.
  6. Recalculate version from live `origin/main` and bump `1.0.138` → `1.0.139` in `src/__init__.py`, `README.md`, and `LEDGER.md`.
  7. Commit & push `refactor/m-09-7-settings-metadata`, then publish the Chores verification report to `ImaterialC/A`.
