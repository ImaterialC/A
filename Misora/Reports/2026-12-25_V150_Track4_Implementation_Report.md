# Implementation Report — `v1.5.0` Track 4 (`WISH-04`, `WISH-05`, `WISH-06`)

- **Date:** 2026-12-25
- **Source Repo & Baseline:** `ImaterialC/Misora-Editor` @ `main` `417c40f028bbe48bf9b1f7e55639a9c1a58aacb4` (internal `__version__ = "1.4.15.38"`, uncommitted working tree ready for Chores verification/commit)
- **Plan Authority:** `ImaterialC/A` `Misora/Plans/2026-12-25_V150_Track4_Wizard_Nav_Unity3D_Import_Implementation_Plan.md` (`443c8f75`)
- **Status:** Core implementation complete; syntax, Rule 22, and standalone UI import checks passed. Automated test suites, Live Tk verification, symbol index regeneration, docs sync, and Git commit/merge/push are **unverified / pending Chores Agent**.

---

## [HANDOFF: READY FOR TESTING & CHORES]

- **Changes:**
  - **[NEW] `core/setup_wizard.py`:** Pure-stdlib First-Run Setup Wizard helpers (`PathValidationResult`, `DiscoveredPaths`, `SetupWizardResult`, `should_run_first_run_wizard`, `validate_game_folder`, `validate_cdn_folder`, `validate_glossary_v4_folder`, `discover_initial_paths`).
  - **[NEW] `core/bundle_import.py`:** Lossless `.unity3d`/`.asset` extractor bypassing CSIF text round-tripping (`BundleImportPayload`, `bundle_kind_label`, `build_parse_result_from_document`, `extract_bundle_import_payload`) covering ADV `StoryDocument`, `LipSyncOthersDocument`, and `SubtitleDocument` with `dispose_unity_env(env)` in `finally:`.
  - **[NEW] `ui/dialogs/setup_wizard.py`:** 2-step synchronous modal `FirstRunSetupWizard` (footer packed first for 125% DPI, WCAG >= 4.5 palettes, Auto-Detect/Browse/Clear, live inline validation, Glossary v4 auto-ON on valid folder selection with manual opt-out, zero disk writes inside dialog).
  - **[MODIFY] `core/script_codec.py`:** Added optional `seg_texts: Optional[Tuple[str, ...]] = None` on `DialogueBlock`; `apply_to_document()` passes `seg_texts` to `doc.inject_box()` when segment counts match and `len(segs) > 1`.
  - **[MODIFY] `ui/dialogs/common.py`:** Added `ask_workspace_bundle_drop_action()` (`"replace" | "open" | "cancel"`, self-drop note, footer packed first); polished `ScriptPastePreviewDialog` (`format in ("csif", "unity3d")`, disables speaker toggle when `not supports_speaker_edit`, shows locked-box count + shorter-source note + `[LOCKED]` row prefix).
  - **[MODIFY] `ui/subtitle_editor.py`:** Extracted `SubtitleWorkspaceController.import_cues(source_path, cues, notes)` reused by `import_script()` and Movie Subtitle `.unity3d` import.
  - **[MODIFY] `ui/dialogs/options_modal.py`:** Wrapped `_build_paths()` in scrollable `_paths_scroll_canvas` with `_bind_scoped_mousewheel`; added `Run Setup Wizard...` button and `CDN FOLDER (STORY ASSETS)` row (`_sync_cdn_folder_row`, `_on_browse_cdn_folder`, `_on_clear_cdn_folder`, `_on_run_setup_wizard`); preserved exact 5 `CATEGORIES` and scalar-only `_clear_page()` resets.
  - **[MODIFY] `ui/mixins/panels.py`:** Bound `<Up>`, `<Down>`, `<Home>`, `<End>`, `<Return>`, `<KP_Enter>` on `self.txt_opened_files` (0 new callables / 0 new `tk.*Var`s).
  - **[MODIFY] `ui/mixins/chrome.py`:** Added `Import from .unity3d...` command beside `Import from XUAT...` in `file_menu` (0 new callables / 0 new `tk.*Var`s).
  - **[MODIFY] `ui/mixins/shell_integration.py`:** Added `DragQueryPoint` + `ClientToScreen` capture inside `_init_drag_and_drop()` storing `self._dnd_drop_screen_xy`; popped `_dnd_drop_screen_xy` in `_handle_dropped_paths()` and delegated single non-empty `.unity3d`/`.asset` drops to `_handle_workspace_unity3d_drop` (0 new callables / 0 new `tk.*Var`s / 0 `after_idle`/`after_cancel`).
  - **[MODIFY] `misora.py`:** Added `allow_first_run_wizard: bool = False` (default `False` for test safety; `main()` passes `not no_wizard and initial_file is None` plus `--no-wizard`); evaluated `_first_run_wizard_needed` inside `_load_user_prefs()` before `_detect_environment()`; added resilient `story_workflow_updates` merge and `setup_wizard_completed` persistence in `_save_user_prefs()`; added `get_cdn_folder()`, `set_cdn_folder()`, `_maybe_open_first_run_wizard()`, `on_open_setup_wizard()`, `_apply_setup_wizard_result()`; updated `_refresh_opened_files_list()` (canonical active match + `see()`) and `_on_opened_files_click()` (`focus_set()`); added `_on_opened_files_step()` and `_on_opened_files_activate()`; added `_is_point_in_editor_workspace()`, `_handle_workspace_unity3d_drop()`, `on_import_from_unity3d()`; extended `_show_paste_preview_and_apply()` with `parsed_result`, `start_box_index`, `supports_speaker_edit`, `format in ("csif", "unity3d")`, and `seg_texts` scanning inside the `XU003` guard.

- **Test Focus (Designed for Chores Agent):**
  1. **`tests/test_bugfix_w3a_ui_shell_codec.py`** (existing Hosted CI suite — keep 43 suites pinned):
     - `should_run_first_run_wizard()`: missing config -> `True`; empty `{}` -> `True`; `setup_wizard_completed=True` -> `False`; any of `project_folder`, `bepinex_project_folder`, `inject_destination_dir`, `story_workflow.cdn_root`, `glossary.glossary_dir` populated -> `False`.
     - `validate_game_folder()`, `validate_cdn_folder()`, `validate_glossary_v4_folder()`, `discover_initial_paths()`: empty optional OK; rejects relative/UNC/`..`/ADS/NUL/missing/regular file; valid CDN vs empty folder advisory; valid/invalid Glossary v4 dir (with disposable temp v4 fixture).
     - `ShellIntegrationMixin._handle_dropped_paths()`: `drop_screen_xy=None` falls through to Open/Add; single `.unity3d` with `_handle_workspace_unity3d_drop` returning `True` skips `open_file`; multi-file `.unity3d` drop never invokes `_handle_workspace_unity3d_drop`.
  2. **`tests/test_pa02b_headless_contract.py`** (existing Hosted CI suite):
     - Confirm 5 `CATEGORIES` intact and `_clear_page()` minimal-stub call still works with the new scalar `_paths_scroll_canvas`/`_cdn_folder_*` attributes.
     - Verify `_save_user_prefs(story_workflow_updates={"cdn_root": ...})` merges onto existing disk `story_workflow` without clobbering `master_db`, `output_subdir`, `web_repo`, `word_wrap`, survives corrupt JSON on disk, and clearing `cdn_root=None` removes only `cdn_root`.
  3. **`tests/test_bugfix_w1b_replace_undo_save_kernel.py`** (existing Hosted CI suite):
     - `build_parse_result_from_document()` preserves speaker starting with `#` / `!` and body line `"  @@hello"` losslessly (no CSIF split/corruption), preserves multi-segment `seg_texts` when segment counts match, and sets `seg_texts=None` for LipSyncOthers.
     - `extract_bundle_import_payload()` disposes `UnityPy` `env` in `finally:` on both success and failure for ADV, LipSyncOthers, and Subtitle bundles (mocked loaders).
     - `_show_paste_preview_and_apply(parsed_result=..., start_box_index=0, _force_ordinary=True)` replaces starting at Box 0 even when `current_box_idx` is non-zero, skips locked boxes, handles excess/fewer source boxes without error, preserves `_original_jp_by_uid`, preserves equal-count `seg_texts` (and flattens safely when `auto_word_wrap=True` or counts differ), suppresses spurious Glossary session prompt while still blocking `XU003` placeholder leaks in body/speaker/segments, and reverts cleanly in 1 Undo/Redo step.
     - `on_import_from_unity3d()` rejects cross-kind bundle mismatch (`story` vs `lipsync_others` vs `movie_subtitle`) fail-closed.
  4. **`tests/test_v15_track4_live_tk.py`** (new Live Windows Tk suite — do NOT add to the 43 Hosted CI list):
     - Wizard does NOT open when `allow_first_run_wizard=False` (default); DOES open when `allow_first_run_wizard=True` with missing/empty config; skips when config already has a core path or `setup_wizard_completed=True`.
     - Step 1 valid Glossary v4 folder auto-checks `Enable Glossary v4` (and manual uncheck persists Dormant; Clear/invalid disables & unchecks).
     - Step 1 -> Step 2 `Finish & Start Editing` saves `project_folder`, `story_workflow.cdn_root`, `glossary`, and `setup_wizard_completed=True`; `Continue to Additional Settings...` opens `OptionsSettingsModal`; `Skip for Now` saves `setup_wizard_completed=True` without wiping paths.
     - `Options -> Paths & Folders` renders scrollable canvas, `CDN FOLDER (STORY ASSETS)` row, and `Run Setup Wizard...` button; updating CDN preserves CLI `story_workflow` keys.
     - `Opened Files` click sets focus to `txt_opened_files`; `<Down>`, `<Up>`, `<End>`, `<Home>` step cleanly across 3+ opened files while keeping focus on `txt_opened_files` and calling `see()`; `<Return>` and `<KP_Enter>` focus the active editor widget.
     - `File -> Import from .unity3d...` menu entry exists beside `Import from XUAT...`; workspace hit-test `_is_point_in_editor_workspace()` returns `True` for `v_paned` center and `False` for `left_frame`/`left_rail`/`right_rail`/`side_drawer`; `Replace` / `Open` / `Cancel` flows work end-to-end with lock skipping and 1-step `Ctrl+Z`.
     - `ScriptPastePreviewDialog` shows `[LOCKED]` prefix & locked count, shorter-source note, and disables speaker toggle on `LipSyncOthersDocument`.

- **Remaining Chores:**
  1. Author the headless & Live Tk tests listed above (keep Hosted CI pinned at 43 suites).
  2. Run BOM-safe compile, Rule 22 check, standalone UI import check, all 43 Hosted CI Step D suites, `test_mod_03`, `test_mod_06`, `test_mod_07`, `test_mod_11`, `test_glossary_desktop_preferences`, `test_v15_track4_live_tk`, and regression Live Tk suites (`test_p3_s05_treeview_csif`, `test_p3_s14_toolbar_search_ui`, `test_p3_s15_selection_drawer_open`, `test_pa02b_live_tk`, `test_v15_s11b_scanner_save_preview`, `test_v15_s11e_polish_splash_menu_tooltips`).
  3. Regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` with `tools/generate_symbol_index.py` and verify `--check`.
  4. Update canonical docs minimally for the new modules/Track 4 engineering state (`docs/architecture/ARCHITECTURE.md`, `PROJECT_STATE.md`, `docs/project/MILESTONES.md`, `docs/project/MANUAL_QA.md`) while keeping `PROJECT_STATE.md <= 15360` bytes, `AGENTS.md <= 6144` bytes, `__version__ = "1.4.15.38"`, `0 .pyc` files, and `0` changes to `assets/icons/**`.
  5. Only if all checks pass green: commit, merge (if branched), and push `ImaterialC/Misora-Editor` (explicit owner authorization), then publish verification report to `ImaterialC/A`.

---

## Single Quick Verification Performed (Core Implementation Agent)

Command run in `D:\Misora-Editor`:
```powershell
python -B -W error::SyntaxWarning -c "... compile 11 files (utf-8-sig) + import core/setup_wizard/bundle_import (Rule 22) + import ui.dialogs.setup_wizard/common/options_modal/ui.subtitle_editor (no misora, no Tk root) ..."
```
Observed output:
- `COMPILE OK: 11`
- `RULE22 OK`
- `STANDALONE UI OK`

### Unverified Items
- All 43 Hosted CI suites (including `test_mod_03`, `test_mod_06`, `test_mod_07`, `test_mod_11`, `test_pa02b_headless_contract`, `test_mecab_ruby_headless_contract`).
- Live Windows Tk suites (including existing `restore_session=True` suites and new `test_v15_track4_live_tk`).
- `tools/generate_symbol_index.py` regeneration and `--check`.
- Manual Windows 125% OS DPI Light/Dark visual QA and real Win32 Explorer `.unity3d` drag-and-drop test.
