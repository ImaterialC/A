# Execution Report — `v1.5.0` Track 3: Safe Inject Confirmation, Single vs All-Dirty Scope & Destination Inject (`RedirectedResources`)

- **Date:** 2026-12-25
- **Repo / Workspace:** `D:\Misora-Editor` (`ImaterialC/Misora-Editor` @ `main` `5d6df2ad47b5ad4a0d073d7645da95850f5bd793`, uncommitted local changes only per repository delivery policy)
- **Version Policy:** Internal `__version__ = "1.4.15.38"` preserved (no release bump during Track 3).
- **Approved Plan:** `Misora/Plans/2026-12-25_V150_Track3_Safe_Inject_Destination_Implementation_Plan.md` (`1f6e115c5bc2f6776d63a3903b1028bd47953a06`)
- **Mode:** Core implementation complete (no `[ALLOW_FULL]` override supplied; tests, symbol index regeneration, and source-project doc updates handed off below).

---

## Changes

- **`core/inject_workflow.py` (NEW):** Pure-stdlib planner and canonical `RedirectedResources` resolver (zero `tkinter`, zero `UnityPy`, zero `misora`; reuses `core.story_files.assert_no_reparse_in_path`). Adds `InjectDestinationInfo`, `OpenDocDescriptor`, `InjectTarget`, `InjectPlan`, `canonical_path_key`, `is_path_inside_redirected_resources`, `validate_inject_destination_dir`, `resolve_redirected_resources_dir`, `resolve_default_inject_scope`, and `build_inject_plan`.
  - Priority order: explicit `inject_destination_dir` -> `project_folder` -> `story_workflow.translation_root` -> `xuat_search_roots` -> unset (fail-closed, never guesses).
  - Probes 8 canonical layouts including `RedirectedResources`, `src/BepInEx/Translation/en/RedirectedResources`, `BepInEx/Translation/en/RedirectedResources`, `Translation/en/RedirectedResources`, `en/RedirectedResources`, parent sibling (for `.../Text`), `UserData/RedirectedResources`, and `Mods/RedirectedResources`.
  - Fails closed on missing destination for bundle targets, invalid/relative/UNC/ADS/reparse paths, and destination filename collisions.
  - Forces non-bundle `.txt`/`.v2.txt` scripts to stay in-place (`forced_in_place=True`, `"Text -> In-place"`) under destination mode.
- **`ui/dialogs/inject_dialog.py` (NEW):** Synchronous WCAG >= 4.5 Light/Dark `InjectDialog` + `ask_inject_plan(...)` (zero module-scope `import misora`, bottom bar packed first for 125% DPI safety, previous grab restore, `<Return>` confirm when executable, `<Escape>` / close cancel, live target `ttk.Treeview`, skipped-clean summary, amber notices for external in-place overwrites or sibling dirty files, `Auto-Detect` / `Browse...` destination controls).
- **`misora.py` (MODIFIED):**
  - Imports/re-exports `core.inject_workflow` symbols and `ui.dialogs.inject_dialog` (`InjectDialog`, `ask_inject_plan`).
  - Adds state attributes and additive config persistence (`config_version: 4`): `inject_destination_dir`, `inject_mode` (`"destination"` default), and `last_project_dir` (`T-06`).
  - Separates `.misora` project save/open directory (`last_project_dir`) from `last_opened_dir` in `on_save_project`, `save_project`, `on_open_project`, and `open_project`; updates `.misora` toast/status wording to reference `Ctrl+Shift+S to inject`.
  - Extracts `_sync_active_doc_from_widgets()` from `on_save()` and reuses it across both `on_save()` and `on_inject()`.
  - Fixes pre-existing Track 2A gap in `_save_document_entry()` so inactive bundle and `.v2.txt` saves persist `save_artificial_box_registry_entry(...)`.
  - Adds `_resolve_inject_destination_info()`, `_collect_open_doc_descriptors(preferred_active=...)`, `_inject_document_entry(path, dest_path=..., is_active=...)`, `on_inject(...)`, and `on_inject_all()`.
    - Branch A (`dest_path == source_path`): delegates to `on_save()` / `_save_document_entry()`, preserving 100% of `DEC-18`, `DEC-21`, `.bak`, `XU003`, registry, and `DEC-19` XUAT sync.
    - Branch B (`dest_path != source_path`): validates parent + target reparse safety, runs `XU003` guard, creates collision-resistant `.bak` when overwriting an existing destination bundle, calls `_save_bundle_for_doc(..., expected_source_sha256=None)`, leaves `entry["source_fingerprint"]` and `entry["stale_disk_diverged"]` untouched, records Track 2A artificial-box registry keyed by destination SHA-256, clears dirty/checkpoint/undo/`sub.mark_saved()`, and runs `DEC-19` XUAT sync strictly on modified boxes (never failing verified bundle writes on secondary XUAT errors).
  - Updates `_on_misora_shortcut()` and `_bind_shortcuts()`: `Ctrl+Shift+S` -> `on_inject()` (single-fire `"break"`), `Ctrl+Alt+S` -> `on_save()` (also exempted inside `subtitle_session` guard), `Ctrl+S` unchanged (`on_save_project`).
- **`ui/mixins/chrome.py` (MODIFIED):** Keeps exact 16 callables and 16 `tk.*Var`s (`test_mod_06`). Updates `file_menu` to `"Inject to Game / Export..."` (`Ctrl+Shift+S`), `"Inject All Dirty Files..."`, and `"Save Source File In-Place"` (`Ctrl+Alt+S`). Updates `btn_save` wide label to `" Inject / Export... (Ctrl+Shift+S)"`, compact label to `"Inject"`, command to `self.on_inject`, and tooltip text.
- **`ui/pa01_layout.py` (MODIFIED):** Updates default `btn_save` tuple in `sync_pa01_footer_labels()` to `("btn_save", " Inject / Export... (Ctrl+Shift+S)", "Inject")`.
- **`ui/mixins/shell_integration.py` (MODIFIED):** Keeps exact 27 callables and 5 `tk.*Var`s (`test_mod_11`). Delegates `on_open_redirected_resources_folder()` to `core.inject_workflow.resolve_redirected_resources_dir()`. Updates `_show_file_context_menu()` to expose `"Inject File... (Ctrl+Shift+S)"` / `"Inject / Save File... (Ctrl+Shift+S)"` alongside `"Save Source File In-Place (Ctrl+Alt+S)"` / `"Save File In-Place (Ctrl+Alt+S)"`.
- **`ui/subtitle_editor.py` (MODIFIED):** Changes top bar `"Save bundle"` button (`app.on_save`) to `"Inject..."` (`app.on_inject`).
- **`ui/dialogs/options_modal.py` (MODIFIED):** Keeps exact 5 `CATEGORIES`. Adds inline `INJECT DESTINATION (REDIRECTEDRESOURCES)` pack row under `EXTERNAL EDITOR` in `_build_paths()` with `Auto`, `Browse...`, `Clear`, tooltip lifecycle cleanup, and preference persistence.

## Verification Status & Unverified Items

- **Ran once:** BOM-safe in-memory `compile(..., 'exec')` with `python -B -W error::SyntaxWarning` passed syntax compilation on all 8 touched/new files (no `SyntaxError` / `SyntaxWarning`).
  - Caught and fixed one wrong import name after the compile check: `ui/dialogs/inject_dialog.py` now imports `_get_work_area` (with `lambda x, y: _get_work_area(x, y, fallback_widget=parent)`) instead of non-existent `get_monitor_work_area` from `ui/geometry.py`.
  - Pre-existing `.pyc` files were already present in `D:\Misora-Editor` (`__pycache__`, `core/__pycache__`, `ui/__pycache__`, etc.) from earlier local execution; none were generated by `-B`.
- **Not run (hard stop per Global Coding & Quota Efficiency Rules):**
  - Re-compile / runtime import smoke test on `ui/dialogs/inject_dialog.py` after the `_get_work_area` edit.
  - Hosted CI 43 headless unittest suites and Live Windows Tk suites.
  - `tools/generate_symbol_index.py` regeneration and `--check`.
  - Manual Windows 125% OS DPI visual verification across Light/Dark themes and all 3 bundle families (`StoryDocument`, `LipSyncOthersDocument`, `SubtitleDocument`).

## Test Focus

1. **`core/inject_workflow.py` unit coverage:** all 8 `RedirectedResources` layouts + configured override priority + unset fail-closed + reparse/UNC/relative/ADS rejection; `current` vs `all_dirty` partitioning + `skipped_clean`; default scope matrix (dirty active -> `current` + `other_dirty_count`, clean active + dirty sibling -> `all_dirty`); destination filename collision blocking; non-bundle `.txt`/`.v2.txt` forced in-place under destination mode; Windows case-folded `same_as_source` detection.
2. **Host execution (`_inject_document_entry`, `on_inject`, `_save_document_entry`):** destination bundle write leaves raw source byte-identical, creates destination `.bak` when overwriting, keeps `source_fingerprint` & `stale_disk_diverged` untouched, writes Track 2A artificial-box registry keyed by destination SHA-256 (and inactive `_save_document_entry` now persists it too), clears dirty/checkpoint/undo/`sub.mark_saved()`, skips XUAT sync on clean re-exports and honors `DEC-19` on modified boxes, blocks `XU003` placeholder leaks before disk writes, handles partial batch failures without silent abort, and preserves `last_project_dir` separately from `last_opened_dir` and `inject_destination_dir` (`T-06`).
3. **UI, shortcuts & AST lock migrations:** `test_mod_06` (16/16), `test_mod_11` (27/5), `test_pa01_layout_contract`, `test_pa02b_headless_contract`, `test_pa02b_live_tk`, `test_sub02_subtitle_workspace_ui`, `test_bugfix_w3a_ui_shell_codec` (new `src/BepInEx/...` + configured override coverage + standalone `inject_dialog` import check), and surgical string/shortcut updates in `test_pa01_layout_helpers.py`, `test_stab_w2_03_t08b1_narrow_reachability.py`, and `test_v15_s11b_scanner_save_preview.py` (including `Ctrl+Alt+S` in both ADV and Subtitle modes + `Options -> Paths & Folders` Inject Destination row).
4. **Live Windows 125% DPI QA:** Light/Dark `InjectDialog` geometry/clipping, reopening injected `.unity3d` from `RedirectedResources` with `[Inserted]` tags intact, clean app exit without raw CDN overwrite prompt, Movie Subtitle `"Inject..."` + `"Modified"` filter retention.

## Remaining Chores

- Author/update the tests listed under **Test Focus** (keeping Hosted CI pinned at **43 suites** by placing new headless tests inside `tests/test_bugfix_w1b_replace_undo_save_kernel.py`, `tests/test_bugfix_w3a_ui_shell_codec.py`, and Live Tk checks in `tests/test_v15_s11b_scanner_save_preview.py`).
- Run BOM-safe compile, all 43 Hosted CI headless suites, and affected Live Tk suites (`test_v15_s11b_scanner_save_preview`, `test_stab_w2_03_t08b1_narrow_reachability`, `test_pa02b_live_tk`, `test_sub02_subtitle_workspace_ui`).
- Regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` and pass `--check`.
- Update `README.md`, `docs/specs/TECHNICAL_SPEC.md`, `docs/architecture/ARCHITECTURE.md`, `docs/project/FEATURES.md` (close `T-06`, `T-20`, `T-21`; narrow `T-05` to Track 4 `WISH-04`), `docs/project/MILESTONES.md`, and `PROJECT_STATE.md` (`<= 15,360` bytes).
- Note: pre-existing `.pyc` files exist in local `D:\Misora-Editor` (not created by this task); verify clean zero-`.pyc` checkout before CI/PR.

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: core/inject_workflow.py (new planner/resolver), ui/dialogs/inject_dialog.py (new modal), misora.py (on_inject/on_inject_all/_inject_document_entry/_sync_active_doc_from_widgets, T-06 last_project_dir, Ctrl+Shift+S / Ctrl+Alt+S incl. subtitle exemption, inactive Track 2A registry fix), ui/mixins/chrome.py, ui/pa01_layout.py, ui/mixins/shell_integration.py, ui/subtitle_editor.py, ui/dialogs/options_modal.py
- Test Focus: 8 RedirectedResources layouts & path validation; single vs all-dirty & collision/non-bundle planning; destination inject leaves source/fingerprint untouched, writes dest .bak + dest SHA-256 registry, DEC-19 XUAT sync & XU003 guard; LipSync/Subtitle inject + Ctrl+Alt+S; T-06 last_project_dir isolation; surgical test lock updates (pa01_layout_helpers, stab_w2_03, v15_s11b) & 125% DPI QA
- Remaining Chores: author/update & run 43 headless + Live Tk suites, re-verify inject_dialog import/compile after _get_work_area fix, regenerate MISORA_SYMBOL_INDEX.md + --check, update README/TECHNICAL_SPEC/ARCHITECTURE/FEATURES/MILESTONES/PROJECT_STATE
```
