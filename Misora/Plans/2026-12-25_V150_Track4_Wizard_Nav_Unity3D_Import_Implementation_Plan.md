# Implementation Plan — `v1.5.0` Track 4: First-Run Setup Wizard (+ GUI CDN Path), `Opened Files` Keyboard Navigation, and `.unity3d` Workspace Drop / Cross-Import

- **Status:** Finalized Implementation Plan (Audited & Expanded from Lead Draft `d6eb134f`)
- **Baseline Verified:** `ImaterialC/Misora-Editor` @ `main` `417c40f028bbe48bf9b1f7e55639a9c1a58aacb4` (internal `__version__ = "1.4.15.38"`, Hosted CI pinned at **43 suites**)
- **Requirements Authority:** `ImaterialC/A` `Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md` (`31bfde0c`) — covers **`WISH-04`**, **`WISH-05`**, **`WISH-06`**, and the remaining GUI path onboarding slice of **`T-05`**.
- **Governance Invariants Preserved:**
  - `DEC-01A` / `DEC-16`: Keep `__version__ = "1.4.15.38"` during Track 4; keep Hosted CI at **43 suites** (place new pure-Python headless tests inside existing registered suites).
  - `DEC-04`: Zero edits to `assets/icons/**`.
  - Rule 22: `import core` loads neither `UnityPy` nor `tkinter`.
  - Mixin / Contract Locks: `ChromeMixin` (`16` callables / `16` vars), `PanelsMixin` (`13` callables / `2` vars), `ShellIntegrationMixin` (`27` callables / `5` vars / zero `after_idle`/`after_cancel`), `OptionsSettingsModal` (`5` `CATEGORIES` + `_clear_page` stub compatibility).

---

## 1. Goal Description

Deliver all three `v1.5.0` Track 4 desktop usability capabilities safely without regressing existing tests, CLI `story_workflow` interoperability, or AST/mixin locks:

1. **`WISH-04` — First-Run Setup Wizard & Unified GUI CDN Folder:**
   - Launch a 2-step synchronous **First-Run Setup Wizard** on genuine fresh interactive launches when `misora_config.json` is missing, empty, or unconfigured (also re-openable anytime from `Options -> Paths & Folders`).
   - Step 1 configures **Game Folder** (`project_folder`, auto-deriving `RedirectedResources` & XUAT `en\Text`), **CDN Folder** (unified with `story_workflow.cdn_root`), and **Glossary v4 Folder** (`glossary.glossary_dir`), with Auto-Detect, Browse, Clear, and live inline validation.
   - Step 2 summarizes the chosen paths and offers **Finish & Start Editing** or **Continue to Additional Settings...** (opens `OptionsSettingsModal`).
   - Expose **CDN Folder (Story Assets)** and a **[ Run Setup Wizard... ]** button inside `Options -> Paths & Folders` (wrapped in a 125% DPI-safe scrollable canvas).
2. **`WISH-05` — Keyboard Arrow Navigation in `Opened Files`:**
   - Enable `<Up>`, `<Down>`, `<Home>`, `<End>`, `<Return>`, and `<KP_Enter>` on `self.txt_opened_files` with focus acquisition on click, active-row scroll-into-view, focus retention across file switches, and exact reuse of `_on_opened_files_click()`'s flush/guard contract.
3. **`WISH-06` — Workspace `.unity3d` Drag-and-Drop Disambiguation & `File -> Import from .unity3d...`:**
   - Dropping a single `.unity3d`/`.asset` onto the center editor workspace (`self.v_paned`) while a compatible document is open prompts to **(1) Replace all dialogue blocks / rows / cues in active file**, **(2) Open / Add file to Opened Files**, or **(3) Cancel**.
   - Dropping onto `Opened Files` / `left_frame`, dropping multiple files, or dropping with no compatible active document preserves existing immediate Open/Add behavior with zero prompts.
   - Add `File -> Import from .unity3d...` beside `Import Script (CSIF / Text)...` and `Import from XUAT...`, supporting **ADV `StoryDocument`**, **`LipSyncOthersDocument`**, and **`SubtitleDocument`** fail-closed with immediate `dispose_unity_env(env)` cleanup, preview diff, lock skipping, Box 0 metadata, `XU003` guard, and single atomic Undo.

---

## 2. Audit & Critique of Lead Draft Plan (`d6eb134f`)

Inspecting `main@417c40f0` line-by-line against Section 4's seven open design points revealed **7 concrete bugs/traps** in the draft assumptions that this finalized plan resolves upfront:

| # | Draft Assumption / Open Point | Live Codebase Reality (`main@417c40f0`) | Finalized Plan Resolution |
|---|---|---|---|
| **1** | Draft proposed writing `story_workflow["cdn_root"]` from GUI and calling `_save_user_prefs()`. | **`misora.py:1995-2001`** intentionally reloads `current["story_workflow"]` from disk during `_save_user_prefs()` and ignores `self._story_workflow_config`! Any naive GUI write to `self._story_workflow_config["cdn_root"]` would be **silently reverted on save**. | Add transactional `story_workflow_updates: Optional[Mapping[str, Any]] = None` to `_save_user_prefs()`. Read disk `story_workflow` (resilient to corrupt/missing JSON), normalize via `normalize_workflow_config()`, apply updates (setting/popping only requested keys while preserving all CLI keys like `master_db`, `output_subdir`, `web_repo`, `word_wrap`), persist atomically, then sync `self._story_workflow_config`. |
| **2** | Draft cited `glossary_v4.glossary_dir` as the config key. | Canonical config key is **`"glossary"`** (`{"enabled": bool, "glossary_dir": str}` — verified at `misora.py:1787`, `misora.py:2038`, `core/glossary_v4/desktop.py:74`, `core/story_workflow.py:212`). | Use `"glossary"` in `should_run_first_run_wizard()` and commit Glossary v4 changes from the Setup Wizard exclusively through `app._commit_glossary_config(GlossaryConfig(...))` (preserving `DL-01` validation, session invalidation, and UI surface refresh). |
| **3** | Draft proposed gating first-run auto-launch on `restore_session=True and not _test_bypass_dialogs` via `self.after(150, ...)`. | **Five existing Live Tk test suites** launch `MisoraApp` with default `restore_session=True` and NO `_test_bypass_dialogs` against an empty config (`test_p3_s05_treeview_csif.py`, `test_p3_s14_toolbar_search_ui.py`, `test_p3_s15_selection_drawer_open.py`, `test_pa02b_live_tk.py:794`, `test_v15_s11e_polish_splash_menu_tooltips.py:283`). They would **hang/deadlock** on a modal wizard! Also `_detect_environment()` (`misora.py:2813`) mutates `self.project_folder` in `__init__` before `_deferred_restore` runs, and `after(150)` would race the splash screen. | 1. Add `allow_first_run_wizard: bool = False` to `MisoraApp.__init__` (default `False` so all direct test constructions are immune by design; `misora.py:main()` passes `allow_first_run_wizard=True`).<br>2. Evaluate `should_run_first_run_wizard(raw_config, config_existed=...)` **inside `_load_user_prefs()`** from raw on-disk JSON before `_detect_environment()` runs.<br>3. Trigger `_maybe_open_first_run_wizard()` from `_deferred_restore()`'s `finally:` block (after splash closes & main window deiconifies). |
| **4** | Draft assumed `Options -> Paths & Folders` can simply append a new CDN row + button. | `ui/dialogs/options_modal.py:_build_paths()` is currently **non-scrollable** and already near vertical height limits (~550 px at 100% DPI -> ~680 px at 125% DPI). Also `test_mecab_ruby_headless_contract.py:1045-1060` calls `OptionsSettingsModal._clear_page()` on a minimal stub. | Wrap `_build_paths()` body inside a scrollable `tk.Canvas` (`self._paths_scroll_canvas`, reusing `_bind_scoped_mousewheel`) matching `_build_mtl()`. Keep all new page widget refs as scalar attributes reset to `None` in `_clear_page()` and `close()` (never `.clear()` on a new dict). |
| **5** | Draft bound `<Up>`/`<Down>` on `txt_opened_files` assuming clicking a file gives it focus. | `_on_opened_files_click()` (`misora.py:13400`) returns `"break"` on a `state="disabled"` `tk.Text` and **never calls `focus_set()`** (unlike `_on_results_click()` at `search_replace.py:723`). Clicking a file in `Opened Files` would never focus the list, so arrow keys would silently do nothing! | Call `self.txt_opened_files.focus_set()` inside `_on_opened_files_click()`, and restore focus + `see(f"{line_no}.0")` inside `_on_opened_files_step()` after `open_file()` returns so rapid arrow stepping never loses focus. |
| **6** | Draft referenced `_setup_drag_and_drop()` and `right_frame` exclusion of `left_rail`. | Exact method is **`_init_drag_and_drop()`** (`ui/mixins/shell_integration.py:36`). Live widget hierarchy inspection (`panels.py:265-311`, `subtitle_editor.py:54`) proves **`self.v_paned`** is the exact single container for ALL editor modes (Dialogue, All Script, LipSyncOthers, Movie Subtitle, Bottom Dock) and naturally excludes `left_frame`, `left_rail`, `right_rail`, `side_drawer`, `search_bar`, and `status_bar`! Also Misora is Per-Monitor DPI-aware (`SetProcessDpiAwarenessContext(-2)`), so `DragQueryPoint` + `ClientToScreen` matches `v_paned`'s screen bbox 1:1 even at 125%/150% DPI. | Capture `(sx, sy)` via `DragQueryPoint` + `ClientToScreen` inside `_init_drag_and_drop()`'s `_wndproc` (0 new callables / 0 new vars / 0 `after_idle` or `after_cancel`), store on `self._dnd_drop_screen_xy`, keep `_handle_dropped_paths(self, paths)` signature unchanged, guard `self.grab_current() is not None`, and hit-test against `self.v_paned` inside host helper `_is_point_in_editor_workspace(sx, sy)`. |
| **7** | Draft proposed feeding whole-bundle CSIF directly into `_show_paste_preview_and_apply()`. | **Three subtle bugs caught in `misora.py:15706-15817`:**<br>(a) Non-sparse `_show_paste_preview_and_apply()` starts replacing at **`self.current_box_idx`**, NOT Box 0 — if the user is on Box 25, replacing all blocks would shift lines by 24 boxes!<br>(b) If Glossary v4 is armed with an active session, `_show_paste_preview_and_apply()` pops up a spurious `"Glossary Session Active"` routing modal unless `_force_ordinary=True`.<br>(c) Multi-segment boxes (`len(box.segs) > 1`) lose their pause split if flattened through CSIF when source & target share identical segment counts. | 1. Add optional `start_box_index: Optional[int] = None` to `_show_paste_preview_and_apply()` (default `None` preserves `self.current_box_idx` for paste/CSIF import; `.unity3d` import passes `start_box_index=0` and `_force_ordinary=True`, keeping the `XU003` leak guard active!).<br>2. Support optional `seg_texts` passthrough per block when `len(src_box.segs) == len(tgt_box.segs) > 1` and `auto_word_wrap=False` (falling back safely to `DEC-17` flat-text redistribution otherwise).<br>3. Add native **Subtitle `.unity3d`** import support by extracting `(start_time, end_time, text)` cues via `opened_subtitle()` into `SubtitleWorkspaceController.import_cues()`, and fail closed on cross-kind mismatch (`ADV` vs `LipSyncOthers` vs `Subtitle`). |

---

## 3. User Review Required (Product Decisions & Recommended Defaults)

> [!IMPORTANT]
> **Please confirm or override these three product-taste defaults before implementation:**
> 1. **Glossary v4 Toggle Default inside First-Run Setup Wizard (`WISH-04`):**
>    - **Recommended:** Keep the **"Enable Glossary v4"** checkbox **unchecked (OFF) by default** to honor `DEC-27`'s strict default-OFF posture, while showing live green validation (`"✓ Valid Glossary v4 folder (N entries)"`) and allowing opt-in with 1 click inside Step 1.
>    - *Alternative:* Auto-check `"Enable Glossary v4"` when the user explicitly browses and picks a valid v4 folder in Step 1.
> 2. **Self-Drop Behavior (`WISH-06`):**
>    - **Recommended:** Dropping a `.unity3d` whose path matches the currently active file onto the editor workspace **still shows the disambiguation prompt** (with an inline note explaining that replacing re-imports text from the on-disk bundle into memory with 1-step Undo).
> 3. **First-Run Wizard on File-Association Launch (`misora.py episode.unity3d`):**
>    - **Recommended:** Skip auto-opening the First-Run Setup Wizard when `initial_path` is provided on the CLI (without setting `setup_wizard_completed=True`), so double-clicking a `.unity3d` immediately opens that file while the next bare launch still offers the wizard.

---

## 4. Proposed Changes

### Component A — First-Run Setup Wizard & Unified GUI CDN Path (`WISH-04`)

```mermaid
flowchart TD
    A["App Startup (main() passes allow_first_run_wizard=True)"] --> B["_load_user_prefs() reads raw CONFIG_PATH"]
    B --> C["should_run_first_run_wizard(raw, config_existed)"]
    C --> D["_detect_environment() & UI build & _deferred_restore()"]
    D --> E{"Splash closed, deiconified, allow_first_run_wizard, initial_path is None, _first_run_wizard_needed?"}
    E -- No --> F["Normal Editor Ready"]
    E -- Yes --> G["Open FirstRunSetupWizard (Modal, 2 Steps)"]
    G --> H["Step 1: Game Folder, CDN Folder, Glossary v4 Folder + Auto-Detect + Live Validation"]
    H --> I{"Skip for Now / X / Esc?"}
    I -- Yes --> J["Persist setup_wizard_completed=True only (no paths wiped) & Close"]
    I -- No (Next ->) --> K["Step 2: Summary + RedirectedResources Preview"]
    K --> L{"Action?"}
    L -- "Finish & Start Editing" --> M["Save Core Paths + story_workflow.cdn_root + Glossary + setup_wizard_completed=True"]
    L -- "Continue to Additional Settings..." --> N["Save Core Paths + setup_wizard_completed=True -> Open OptionsSettingsModal('appearance')"]
```

#### [NEW] `core/setup_wizard.py`
Pure-stdlib configuration, discovery, and validation helpers (Rule 22: zero `tkinter`, zero `UnityPy`, zero `misora`):
- **`should_run_first_run_wizard(raw_config: Optional[Mapping[str, Any]], *, config_existed: bool) -> bool`**:
  - Returns `False` if `raw_config` has `setup_wizard_completed is True`.
  - Returns `False` if ANY core path key is already populated (`project_folder`, `bepinex_project_folder`, `inject_destination_dir`, `story_workflow.cdn_root`, `glossary.glossary_dir`).
  - Returns `True` otherwise (missing config, empty `{}`, or unconfigured first launch). Existing `v1.4.x` users upgrading with any configured path are never interrupted.
- **`validate_game_folder(raw: Optional[Union[str, Path]]) -> PathValidationResult`**:
  - Blank -> valid optional.
  - Non-empty -> absolute local non-reparse directory check via `assert_no_reparse_in_path(..., must_exist=True)` + `is_dir()`.
  - Auto-derives `resolve_redirected_resources_dir(project_folder=path)` and XUAT `en\Text` candidate for live Step 1 feedback.
- **`validate_cdn_folder(raw: Optional[Union[str, Path]]) -> PathValidationResult`**:
  - Blank -> valid optional.
  - Non-empty -> validates path safety via `validate_inject_destination_dir(raw)` (rejects UNC, `..`, ADS, NUL, reparse points, regular files) and requires an existing directory.
  - Checks CDN structure (`_is_cdn_root(path)` or `*assetmanifest*` / `storydata_*.unity3d`), returning either `"✓ Priconne CDN root detected"` or advisory `"✓ Valid folder (no CDN manifests found yet)"` without blocking valid empty/new CDN folders.
- **`validate_glossary_v4_folder(raw: Optional[Union[str, Path]]) -> PathValidationResult`**:
  - Blank -> valid optional.
  - Non-empty -> delegates to `core.glossary_v4.desktop.load_directory(str(raw).strip())`, returning `"✓ Valid Glossary v4 (N entries)"` on success or fail-closed error string on failure.
- **`discover_initial_paths(repo_root: Path, raw_config: Optional[Mapping[str, Any]] = None) -> DiscoveredPaths`**:
  - Read-only discovery for Step 1's **Auto-Detect** action reusing `core/story_workflow.py:discover_workflow_paths()`, legacy `_detect_environment()` candidates, and unambiguous sibling Glossary v4 directory detection.

#### [NEW] `ui/dialogs/setup_wizard.py`
Synchronous modal 2-step `FirstRunSetupWizard(tk.Toplevel)` (zero module-scope `import misora`, WCAG >= 4.5 Light/Dark palette, 125% Windows DPI safe):
- Bottom action bar packed FIRST (`side="bottom"`), geometry `"720x520"`, `minsize(640, 460)`, `transient(parent)`, `grab_set()`, `apply_window_icon()`, `<Escape>` & `WM_DELETE_WINDOW` -> skip + `safe_grab_release()`.
- **Step 1 — Core Paths:** `Auto-Detect Folders` button + 3 rows (**Game Folder**, **CDN Folder**, **Glossary Folder (v4)** + opt-in `Enable Glossary v4` toggle) with `Browse...`, `Clear`, and live tracked `StringVar` inline validation badges. `Skip for Now` | `Next ->` (blocks advancing only if a non-empty field is invalid).
- **Step 2 — Ready & Additional Settings:** Concise summary of the 3 paths + resolved `RedirectedResources` + Glossary status. Actions: `<- Back` | `Continue to Additional Settings...` | **`Finish & Start Editing`** (`Pink.TButton`).
- Zero disk writes inside the dialog; returns `SetupWizardResult` to host `MisoraApp`.

#### [MODIFY] `ui/dialogs/options_modal.py`
- Keep exact 5 `CATEGORIES`.
- Wrap `_build_paths()` body inside a scoped scrollable `tk.Canvas` (`self._paths_scroll_canvas`, reusing `_bind_scoped_mousewheel`) for 125% Windows DPI safety.
- Add **`Run Setup Wizard...`** button in `WORKSPACE & CONFIGURATION`.
- Add **`CDN FOLDER (STORY ASSETS)`** row below `INJECT DESTINATION (REDIRECTEDRESOURCES)` (`Browse...`, `Clear`, tooltip, inline validation status) backed by `app.get_cdn_folder()` / `app.set_cdn_folder(...)`.
- Reset all new widget refs as scalar attributes (`= None`) in `_clear_page()` and `close()` (preserving `test_mecab_ruby_headless_contract.py` minimal-stub compatibility).

#### [MODIFY] `misora.py`
- Add `allow_first_run_wizard: bool = False` to `MisoraApp.__init__(...)`; pass `allow_first_run_wizard=(not no_wizard and initial_file is None)` in `main()` (with optional `--no-wizard` flag).
- Inside `_load_user_prefs()`: read `setup_wizard_completed` and compute `self._first_run_wizard_needed = should_run_first_run_wizard(raw, config_existed=config_existed)` **before** `_detect_environment()`.
- Inside `_save_user_prefs(..., story_workflow_updates: Optional[Mapping[str, Any]] = None)`:
  - Resiliently read disk `story_workflow` (`try/except (OSError, UnicodeError, json.JSONDecodeError)`), normalize via `normalize_workflow_config()`, apply `story_workflow_updates` without clobbering CLI-owned keys, persist `"setup_wizard_completed"` and `"story_workflow"` atomically, and update `self._story_workflow_config` on success.
- Add `get_cdn_folder()`, `set_cdn_folder()`, `_maybe_open_first_run_wizard()` (scheduled in `_deferred_restore()`'s `finally:` block after splash closes & window deiconifies), `on_open_setup_wizard()`, and `_apply_setup_wizard_result()`.

---

### Component B — `Opened Files` Keyboard Arrow Navigation (`WISH-05`)

#### [MODIFY] `ui/mixins/panels.py`
- Inside `_build_main_panels()` right beside `<Button-1>` and `<Button-3>` on `self.txt_opened_files` (**0 new callables / 0 new `tk.*Var`s**, preserving `test_mod_07`'s 13-callable / 2-var lock):
  - Bind `<Up>`, `<Down>`, `<Home>`, `<End>` to `self._on_opened_files_step(delta)`.
  - Bind `<Return>` and `<KP_Enter>` to `self._on_opened_files_activate`.

#### [MODIFY] `misora.py`
- In `_on_opened_files_click()`: call `self.txt_opened_files.focus_set()` so clicking an item immediately enables keyboard arrow stepping (matching `_on_results_click()`).
- In `_refresh_opened_files_list()`: call `self.txt_opened_files.see(f"{active_line}.0")` when an active row is rendered.
- Add `_on_opened_files_step(self, delta: int) -> str`: resolves ordered `(line_no, path)` entries from `_opened_files_line_map`, matches current active file via canonical path key, clamps `target_idx`, switches via `self.open_file(target_path)` when changed (exact flush/guard parity with click), scrolls active row into view, re-focuses `self.txt_opened_files`, and returns `"break"`.
- Add `_on_opened_files_activate(self, _event=None) -> str`: transfers focus cleanly to the active editor widget (subtitle editor / Box 0 title / `txt_continuous` / `txt_dialogue`) and returns `"break"`.

---

### Component C — Workspace `.unity3d` Drop Disambiguation & `File -> Import from .unity3d...` (`WISH-06`)

```mermaid
flowchart TD
    A["Win32 WM_DROPFILES on target_hwnd"] --> B["DragQueryFileW + DragQueryPoint + ClientToScreen -> _dnd_drop_screen_xy"]
    B --> C["_handle_dropped_paths(paths)"]
    C --> D{"Single .unity3d/.asset AND _dnd_drop_screen_xy in self.v_paned AND compatible active doc?"}
    D -- No --> E["Existing Open / Add File(s) flow (zero prompts)"]
    D -- Yes --> F{"Modal grab active (grab_current() is not None)?"}
    F -- Yes --> G["Cancel drop cleanly with status message"]
    F -- No --> H["Show WorkspaceBundleDropDialog (3 options)"]
    H -- "Open / Add File to Project" --> E
    H -- "Cancel" --> I["No-op"]
    H -- "Replace All Blocks in Active File" --> J["on_import_from_unity3d(bundle_path, confirm=True)"]
    K["File -> Import from .unity3d..."] --> J
    J --> L["core/bundle_import.py: extract_bundle_import_payload() (dispose_unity_env in finally:)"]
    L --> M{"Source kind == Target kind?"}
    M -- No --> N["Fail closed: Bundle Type Mismatch error"]
    M -- "ADV Story / LipSyncOthers" --> O["_show_paste_preview_and_apply(csif, start_box_index=0, _force_ordinary=True, seg_texts_by_block=...)"]
    M -- "Movie Subtitle" --> P["SubtitleWorkspaceController.import_cues(path, cues, notes)"]
    O --> Q["ScriptPastePreviewDialog -> Lock Skip -> XU003 Guard -> 1 Atomic Undo Batch"]
    P --> R["Subtitle Review Dialog -> Lock/Timing Check -> 1 Atomic Undo Batch"]
```

#### [NEW] `core/bundle_import.py`
Pure-Python bundle extractor (Rule 22 compliant; lazy `UnityPy` inside loaders only; guaranteed `dispose_unity_env(env)` in `finally:` on every path):
- `BundleImportPayload(source_path, bundle_kind, asset_name, csif_text, box_count, has_metadata, seg_texts_by_block, subtitle_cues)`.
- `extract_bundle_import_payload(bundle_path)` tries ADV `StoryDocument` -> `LipSyncOthersDocument` (on `NoTextAssetBundleError`) -> `SubtitleDocument` (on `MonoBehaviourNotFoundError`), serializing lossless CSIF + per-box `seg_texts_by_block` for ADV/LipSync and `(start_time, end_time, text)` tuples for Subtitle.

#### [MODIFY] `core/script_codec.py`
- Add optional `seg_texts: Optional[Tuple[str, ...]] = None` field to `DialogueBlock`.
- In `apply_to_document(...)`: pass `seg_texts=list(b.seg_texts)` to `doc.inject_box(...)` ONLY when `b.seg_texts is not None and len(b.seg_texts) == len(old_box.segs) > 1`; fall back to `DEC-17` flat-text redistribution otherwise.

#### [MODIFY] `ui/mixins/shell_integration.py`
- **Strict `test_mod_11` lock preservation:** **27 callables**, **5 `tk.*Var`s**, zero module-scope `import misora`, zero `after_idle`/`after_cancel`.
- Inside `_init_drag_and_drop()`'s `_wndproc` (before `DragFinish(hdrop)`): capture `drop_screen_xy` via `shell32.DragQueryPoint` + `user32.ClientToScreen`, store on `self._dnd_drop_screen_xy`.
- Inside `_handle_dropped_paths(self, paths)` (signature unchanged): pop `_dnd_drop_screen_xy`; when a single non-empty `.unity3d`/`.asset` file is dropped (and not subtitle-script flow), call optional host delegate `self._handle_workspace_unity3d_drop(files[0], drop_screen_xy)` and return if it returns `True`; otherwise fall through to standard Open/Add.

#### [MODIFY] `ui/mixins/chrome.py`
- Inside `_build_menu()` right after `Import from XUAT...` (**0 new callables / 0 new `tk.*Var`s**, preserving `test_mod_06`'s 16-callable / 16-var lock):
  - Add `file_menu.add_command(label="Import from .unity3d...", command=self.on_import_from_unity3d)`.

#### [MODIFY] `ui/dialogs/common.py`
- Add WCAG >= 4.5 modal `ask_workspace_bundle_drop_action(parent, bundle_path, active_file_path, *, active_kind_label) -> str` (`"replace"` | `"open"` | `"cancel"`), bottom bar packed first, `<Escape>`/`WM_DELETE_WINDOW` -> `"cancel"`, `safe_grab_release()`.
- In `ScriptPastePreviewDialog`: default `var_apply_speakers` to `False` and disable speaker checkbox when target `not getattr(current_doc, "supports_speaker_edit", True)` (`LipSyncOthersDocument`).

#### [MODIFY] `ui/subtitle_editor.py`
- Extract `import_cues(self, source_path: Path, cues, notes: list[str]) -> bool` from `import_script()` so Movie Subtitle `.unity3d` import reuses the exact same review modal, timing-drift checks, lock protection, and 1-step Undo commit.

#### [MODIFY] `misora.py`
- Add `_is_point_in_editor_workspace(drop_screen_xy)` testing `self.v_paned` screen bounding box (and excluding `left_frame`, `left_rail`, `right_rail`, `side_drawer`).
- Add `_handle_workspace_unity3d_drop(bundle_path, drop_screen_xy)` with active-doc check, `grab_current()` guard, disambiguation dialog, and dispatch to `on_import_from_unity3d` or Open/Add fallback.
- Extend `_show_paste_preview_and_apply()` with optional `start_box_index: Optional[int] = None` (default `None` preserves `self.current_box_idx`) and `seg_texts_by_block` passthrough (applied only when `not wrap_enabled`).
- Add `on_import_from_unity3d(file_path=None, confirm=True) -> bool`: validates active document, extracts via `extract_bundle_import_payload()`, enforces fail-closed bundle-kind parity (`story` / `lipsync_others` / `movie_subtitle`), and routes into `_show_paste_preview_and_apply(..., start_box_index=0, _force_ordinary=True)` or `_subtitle_workspace.import_cues(...)`. Preserves `_original_jp_by_uid` (`DEC-19`), voice/staging commands, locked boxes, `XU003` guard, and single atomic Undo.

---

## 5. Verification Plan

### Headless CI Tests (43 Suites Pinned — Added Inside Existing Suites)
- **`tests/test_bugfix_w3a_ui_shell_codec.py`**: `core/setup_wizard.py` trigger/validation/discovery matrix + `ShellIntegrationMixin` single `.unity3d` workspace-drop delegation vs multi-file / `drop_screen_xy=None` fallback.
- **`tests/test_pa02b_headless_contract.py`**: `OptionsSettingsModal` 5-category & minimal-stub `_clear_page()` contract + `_save_user_prefs(story_workflow_updates=...)` merge/clear preserving CLI keys.
- **`tests/test_bugfix_w1b_replace_undo_save_kernel.py`**: `core/bundle_import.py` extraction & `dispose_unity_env` in `finally:` + `start_box_index=0` from non-zero cursor + box-count mismatch + multi-segment `seg_texts` preservation + lock skipping + `_original_jp_by_uid` preservation + `_force_ordinary=True` with active `XU003` guard + cross-kind mismatch rejection + 1-step Undo/Redo.

### Live Windows Tk & Visual Verification
- **New `tests/test_v15_track4_live_tk.py`** (Live Tk only, not added to 43 Hosted CI list):
  - Setup Wizard trigger gating (`allow_first_run_wizard=False` vs `True`), Step 1 -> Step 2 persistence, `Continue to Additional Settings...` handoff, and `Options -> Paths & Folders` CDN row.
  - `Opened Files` focus-on-click + `<Down>`/`<Up>`/`<Home>`/`<End>`/`<Return>` navigation & scroll-into-view.
  - Workspace `.unity3d` drop disambiguation (`v_paned` vs `left_frame` coordinates), `Replace` / `Open` / `Cancel` flows, `File -> Import from .unity3d...`, lock protection, and 1-step `Ctrl+Z`.
- **Regression Live Tk Suites:** `test_p3_s05_treeview_csif`, `test_p3_s14_toolbar_search_ui`, `test_p3_s15_selection_drawer_open`, `test_pa02b_live_tk`, `test_v15_s11b_scanner_save_preview`, `test_v15_s11e_polish_splash_menu_tooltips`.
- **Repository Hygiene & Gates:** BOM-safe in-memory compile, Rule 22 check, standalone UI import check, all 43 Hosted CI suites, `tools/generate_symbol_index.py` + `--check`, zero new `.pyc`, zero edits to `assets/icons/**`, and manual 125% Windows DPI Light/Dark visual check.
