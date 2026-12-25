# Finalized Implementation Plan — `v1.5.0` Track 4: First-Run Setup Wizard (+ GUI CDN Path), `Opened Files` Keyboard Navigation, and `.unity3d` Workspace Drop / Cross-Import

- **Status:** Tempered & Finalized Execution Blueprint (Ready for Coding Agent upon Owner GO)
- **Verified Codebase Baseline:** `ImaterialC/Misora-Editor` @ `main` `417c40f028bbe48bf9b1f7e55639a9c1a58aacb4` (internal `__version__ = "1.4.15.38"`, Hosted CI pinned at **43 suites**)
- **Requirements Authority:** `ImaterialC/A` `Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md` (`31bfde0c`) — delivers **`WISH-04`**, **`WISH-05`**, **`WISH-06`**, and the remaining GUI path onboarding slice of **`T-05`**.
- **Governance & Hard Locks (Must Not Break):**
  - `DEC-01A` / `DEC-16`: Keep `__version__ = "1.4.15.38"` during Track 4; keep Hosted CI pinned at **43 suites** (add new pure-Python headless tests inside existing registered suites).
  - `DEC-04`: Zero edits to `assets/icons/**`.
  - Rule 22: `import core` (and all new `core/*` modules) must load neither `UnityPy` nor `tkinter`.
  - Standalone UI rule: No module-scope `import misora` inside `ui/**`.
  - AST / Contract Locks:
    - `ChromeMixin` (`test_mod_06`): exact **16 callables**, exact **16 `tk.*Var`s**.
    - `PanelsMixin` (`test_mod_07`): exact **13 callables**, exact **2 `tk.*Var`s**, `btn_dash` unmapped.
    - `ShellIntegrationMixin` (`test_mod_11`): exact **27 callables**, exact **5 `tk.*Var`s**, zero `after_idle`/`after_cancel` anywhere in `ui/mixins/shell_integration.py`.
    - `OptionsSettingsModal` (`test_pa02b_headless_contract`, `test_pa03_headless_contract`, `test_mecab_ruby_headless_contract`): exact **5 `CATEGORIES`**, minimal-stub `_clear_page()` compatibility.

---

## 1. Goal Description

Implement all three `v1.5.0` Track 4 desktop capabilities cleanly, deterministically, and without regressions:

1. **`WISH-04` — First-Run Setup Wizard & Unified GUI CDN Folder:**
   - On genuine fresh interactive launch (when `misora_config.json` is missing, empty, or has no configured core paths and `setup_wizard_completed` is not `True`), present a clean 2-step **First-Run Setup Wizard** (also re-openable anytime via `Options -> Paths & Folders -> Run Setup Wizard...`).
   - **Step 1 (Core Paths):** Auto-Detect + Browse + Clear + live inline validation for:
     1. **Game Folder** (`project_folder` — auto-derives `RedirectedResources` via Track 3 `resolve_redirected_resources_dir()` and XUAT `en\Text` root).
     2. **CDN Folder** (unified with `story_workflow.cdn_root` in `misora_config.json`, also exposed in `Options -> Paths & Folders`).
     3. **Glossary v4 Folder** (`glossary.glossary_dir` — live validation via `core/glossary_v4/desktop.py:load_directory()`, with **Enable Glossary v4** automatically turning ON when a valid v4 folder is selected/detected).
   - **Step 2 (Ready & Optional Additional Settings):** Summary of configured/skipped paths + derived `RedirectedResources` + Glossary status, offering **Finish & Start Editing** or **Continue to Additional Settings...** (saves & opens `OptionsSettingsModal`).
   - Expose **CDN Folder (Story Assets)** and **[ Run Setup Wizard... ]** in `Options -> Paths & Folders` inside a 125% DPI-safe scrollable canvas.
2. **`WISH-05` — Keyboard Arrow Navigation in `Opened Files`:**
   - Enable `<Up>`, `<Down>`, `<Home>`, `<End>`, `<Return>`, and `<KP_Enter>` on `self.txt_opened_files` with click-to-focus, active-row scroll-into-view, focus retention across file switches, and exact reuse of `_on_opened_files_click()`'s flush/guard contract.
3. **`WISH-06` — Workspace `.unity3d` Drag-and-Drop Disambiguation & `File -> Import from .unity3d...`:**
   - Dropping a single `.unity3d`/`.asset` onto the center editor workspace (`self.v_paned`) while a compatible document is open displays a 3-way disambiguation modal: **(1) Replace All Blocks in Active File**, **(2) Open / Add File to Project**, or **(3) Cancel**.
   - Dropping onto `Opened Files` (`left_frame`), dropping multiple files, or dropping when no compatible document is open preserves immediate Open/Add with zero prompts.
   - Add `File -> Import from .unity3d...` beside `Import Script (CSIF / Text)...` and `Import from XUAT...`, supporting **ADV `StoryDocument`**, **`LipSyncOthersDocument`**, and **`SubtitleDocument`** fail-closed with direct lossless `ParseResult` extraction (zero CSIF text-escaping fragility), guaranteed `dispose_unity_env(env)` in `finally:`, preview diff, lock skipping, Box 0 metadata, `XU003` leak guard, and single atomic Undo.

---

## 2. Finalized Product Recommendations (Resolved Decisions)

> [!IMPORTANT]
> **Locked Recommendations Ready for Owner Confirmation:**
> 1. **Glossary v4 Toggle Behavior in Setup Wizard (`WISH-04`) — Auto-ON When Valid Folder Selected:**
>    - **Unconfigured / skipped (blank path):** `GlossaryConfig(enabled=False, glossary_dir="")` — preserves `DEC-27` and `test_glossary_desktop_preferences.py` (`GlossaryConfig().is_armed == False` when no folder exists; `validate()` requires a folder when `enabled=True`).
>    - **Valid folder selected or auto-detected in Step 1:** Automatically set **"Enable Glossary v4" = ON (`True`)** as soon as `load_directory()` validates the folder! Users can still uncheck it manually if they want to save the path as Dormant; clearing or entering an invalid path automatically unchecks and disables the toggle.
>    - **Re-opening the wizard later:** Initialize the toggle from the user's currently committed `app.glossary_config.enabled` state (only auto-enabling if the user picks a *newly* filled folder that was previously blank).
> 2. **Self-Drop Onto Workspace (`WISH-06`) — Show Prompt with Inline Note:**
>    - Dropping the same `.unity3d` path that is currently open onto `self.v_paned` still displays the disambiguation modal with a clear inline note (`"This matches the currently open file — replacing will re-import text from disk into your current session with 1-step Undo."`), letting translators re-pull on-disk text cleanly without closing the tab.
> 3. **File-Association Fresh Launch (`misora.py episode.unity3d`) — Defer Wizard:**
>    - When `initial_path` is passed on the CLI, do **not** open the First-Run Setup Wizard on that launch and do **not** mark `setup_wizard_completed = True`, so double-clicking a `.unity3d` opens it immediately while the next bare launch still guides first-time setup.

---

## 3. Deep Audit & Critique Log (11 Critical Traps Caught Before Coding)

Every item below was verified against live source at `main@417c40f0` and directly fixes a flaw or hidden regression risk:

| # | Area | Source-Verified Finding (`main@417c40f0`) | Mandatory Implementation Design |
|---|---|---|---|
| **1** | `WISH-04` Config Save | `misora.py:1995-2001` reloads `current["story_workflow"]` from disk inside `_save_user_prefs()`, discarding in-memory `self._story_workflow_config` edits! | Add `story_workflow_updates: Optional[Mapping[str, Any]] = None` to `_save_user_prefs()`. Read disk `story_workflow` inside `try/except (OSError, UnicodeError, json.JSONDecodeError)`, normalize with `normalize_workflow_config()`, apply updates (set string or pop when `None`/empty), write atomically, then sync `self._story_workflow_config`. |
| **2** | `WISH-04` Glossary Key | Canonical config key is **`"glossary"`** (`misora.py:1787,2038`, `core/glossary_v4/desktop.py:74`), NOT `"glossary_v4"`. | Inspect `raw.get("glossary", {}).get("glossary_dir")` in `should_run_first_run_wizard()`, and commit glossary changes exclusively via `app._commit_glossary_config()` (`DL-01`). |
| **3** | `WISH-04` Test Deadlock | **5 existing Live Tk test suites** call `MisoraApp` with default `restore_session=True` and no `_test_bypass_dialogs` against an empty config (`test_p3_s05`, `test_p3_s14`, `test_p3_s15`, `test_pa02b_live_tk:794`, `test_v15_s11e:283`). Auto-opening a modal wizard on `restore_session=True` would hang CI/local test runs! | Add `allow_first_run_wizard: bool = False` to `MisoraApp.__init__` (default `False`; only `main()` and explicit wizard tests pass `True`). Belt-and-suspenders abort if `_destroyed`, `not winfo_exists()`, `_caller_withdrew`, `_test_bypass_dialogs`, or `grab_current() is not None`. |
| **4** | `WISH-04` Init & Splash Race | `_detect_environment()` (`misora.py:2813`) mutates `self.project_folder` in `__init__` if `C:\[Gacha]\PriconneRe-TL\...` exists on disk, and `after(150)` would race the splash screen. | Compute `self._first_run_wizard_needed = should_run_first_run_wizard(raw, config_existed=...)` **inside `_load_user_prefs()` BEFORE `_detect_environment()`**. Schedule `_maybe_open_first_run_wizard` from `_deferred_restore()`'s `finally:` block after splash closes and window deiconifies. |
| **5** | `WISH-04` DPI & Stub Safety | `options_modal.py:_build_paths()` is non-scrollable and near height limits at 125% DPI. `test_mecab_ruby_headless_contract.py:1045-1060` calls `OptionsSettingsModal._clear_page()` on a minimal stub without new dicts. | Wrap `_build_paths()` body in `self._paths_scroll_canvas` with `_bind_scoped_mousewheel` (matching `_build_mtl()`). Store all new page refs as scalar attributes reset to `None` in `_clear_page()` and `close()`. |
| **6** | `WISH-05` Focus Trap | `_on_opened_files_click()` (`misora.py:13400`) returns `"break"` on a `state="disabled"` `tk.Text` and **never calls `focus_set()`** (unlike `_on_results_click()` at `search_replace.py:723`). Clicking a file would never focus `txt_opened_files`! | Call `self.txt_opened_files.focus_set()` inside `_on_opened_files_click()`, and restore `see(f"{target_line}.0")` + `focus_set()` inside `_on_opened_files_step()` after `open_file()` completes. |
| **7** | `WISH-06` Exact DnD Method & Zone | Actual method is **`_init_drag_and_drop()`** (`shell_integration.py:36`). Widget tree (`panels.py:265-311`, `subtitle_editor.py:54`) proves **`self.v_paned`** is the exact container for ALL editor modes (Dialogue, All Script, LipSyncOthers, Movie Subtitle, Bottom Dock) while excluding `left_frame`, `left_rail`, `right_rail`, `side_drawer`, `search_bar`, and `status_bar`. | Capture `(sx, sy)` via `DragQueryPoint` + `ClientToScreen` inside `_init_drag_and_drop()`'s `_wndproc` before `DragFinish(hdrop)` (0 new callables/vars, 0 `after_idle`/`after_cancel`). Keep `_handle_dropped_paths(self, paths)` signature unchanged. Hit-test `(sx, sy)` against `self.v_paned` (1:1 accurate at 125%/150% DPI under Per-Monitor DPI awareness). |
| **8** | `WISH-06` **Lossy CSIF Round-Trip** | **Critical catch in `core/script_codec.py:209,255,433`:** Serializing a loaded `.unity3d` to CSIF text and re-parsing it with `parse()` is **LOSSY**: speakers starting with `#` or `!` crash or morph into metadata, and body lines with leading spaces before `@@` (e.g. `"  @@foo"`) are NOT escaped by `serialize()` (`^\\*@@`) yet ARE parsed as new dialogue headers by `_parse_csif()` (`line.lstrip(" \t").startswith("@@")`), splitting boxes and shifting the whole episode! | **Skip CSIF text round-tripping completely!** Build `ParseResult(blocks=..., metadata=..., is_sparse=False, format="unity3d")` **directly from the loaded `StoryDocument` / `LipSyncOthersDocument`** inside `core/bundle_import.py`, carrying exact speakers, bodies, metadata, and per-box `seg_texts` losslessly! |
| **9** | `WISH-06` Cursor Offset Bug | `_show_paste_preview_and_apply()` (`misora.py:15810`) starts non-sparse apply at `self.current_box_idx`, NOT Box 0 — replacing all blocks while viewing Box 25 would overwrite Boxes 25..58 instead of 1..58! | Add optional `start_box_index: Optional[int] = None` and `parsed_result: Optional[ParseResult] = None` to `_show_paste_preview_and_apply()`. `.unity3d` import passes `start_box_index=0` and `parsed_result=payload.parse_result`. |
| **10** | `WISH-06` Glossary Session Prompt & `XU003` | When Glossary v4 is armed with an active session, `_show_paste_preview_and_apply()` (`misora.py:15706-15737`) pops up a spurious `"Glossary Session Active"` routing modal unless `_force_ordinary=True`. | Pass `_force_ordinary=True` for `.unity3d` import — suppresses the AI-response routing dialog while **keeping the `XU003` placeholder-leak ingress guard (`misora.py:15740-15759`) active**! |
| **11** | `WISH-06` Preview UX & Subtitle/LipSync | `ScriptPastePreviewDialog` only checked `result.format == "csif"` for narration-only speaker defaults, didn't flag `[LOCKED]` rows or shorter-source counts, and didn't disable speaker checkbox on `LipSyncOthersDocument`. Meanwhile `SubtitleWorkspaceController.import_script()` already has the complete preview/lock/timing/Undo flow for Movie Subtitles. | Accept `result.format in ("csif", "unity3d")`, show `[LOCKED]` tag & locked count + shorter-source note, disable speaker toggle when `not supports_speaker_edit`, and extract `SubtitleWorkspaceController.import_cues()` for native Movie Subtitle `.unity3d`-to-`.unity3d` import. |

---

## 4. Proposed Changes (Component-by-Component Engineering Spec)

### Component A — First-Run Setup Wizard & Unified GUI CDN Path (`WISH-04`)

```mermaid
flowchart TD
    A["main() passes allow_first_run_wizard=(not no_wizard and initial_file is None)"] --> B["_load_user_prefs() reads raw CONFIG_PATH"]
    B --> C["self._first_run_wizard_needed = should_run_first_run_wizard(raw, config_existed)"]
    C --> D["_detect_environment() -> UI build -> _deferred_restore()"]
    D --> E{"Splash closed, deiconified, _allow_first_run_wizard, _first_run_wizard_needed, no grab?"}
    E -- No --> F["Editor Ready"]
    E -- Yes --> G["Open FirstRunSetupWizard (Modal, 2 Steps)"]
    G --> H["Step 1: Game Folder, CDN Folder, Glossary v4 (+ Auto-ON toggle) + Auto-Detect + Live Validation"]
    H --> I{"Skip / Esc / X?"}
    I -- Yes --> J["Save setup_wizard_completed=True only (preserve existing paths) & Close"]
    I -- No (Next ->) --> K["Step 2: Summary + RedirectedResources Preview + Glossary Armed/Dormant Status"]
    K --> L{"Button?"}
    L -- "Finish & Start Editing" --> M["Apply Game + merge story_workflow.cdn_root + commit Glossary v4 + setup_wizard_completed=True"]
    L -- "Continue to Additional Settings..." --> N["Apply & Save -> Open/Lift OptionsSettingsModal('appearance')"]
```

---

#### [NEW] `core/setup_wizard.py`
Pure-stdlib module (Rule 22: **zero `tkinter`, zero `UnityPy`, zero `misora`**).

**Data Types & Public API:**
```python
@dataclass(frozen=True)
class PathValidationResult:
    ok: bool
    path: Optional[Path]
    status: str           # User-facing concise status/advisory line
    error: str = ""       # Non-empty only when ok is False
    detail: str = ""      # Optional secondary hint (e.g. derived RedirectedResources path)
    entry_count: int = 0  # Populated for valid Glossary v4 directories

@dataclass(frozen=True)
class DiscoveredPaths:
    game_folder: Optional[Path] = None
    cdn_folder: Optional[Path] = None
    glossary_dir: Optional[Path] = None

@dataclass(frozen=True)
class SetupWizardResult:
    action: str           # "finish" | "more_settings" | "skip"
    game_folder: Optional[Path] = None
    cdn_folder: Optional[Path] = None
    glossary_dir: str = ""
    glossary_enabled: bool = False
```

**Exact Behavior Specifications:**
1. **`should_run_first_run_wizard(raw_config: Optional[Mapping[str, Any]], *, config_existed: bool) -> bool`**:
   - If `isinstance(raw_config, Mapping)`:
     - If `raw_config.get("setup_wizard_completed") is True`: return `False`.
     - Check core keys for any non-empty trimmed string:
       - `raw_config.get("project_folder")`
       - `raw_config.get("bepinex_project_folder")`
       - `raw_config.get("inject_destination_dir")`
       - `raw_config.get("story_workflow", {}).get("cdn_root")` (if `story_workflow` is a `Mapping`)
       - `raw_config.get("glossary", {}).get("glossary_dir")` (if `glossary` is a `Mapping`)
     - If any of those 5 is non-empty -> return `False` (never interrupts upgrading `v1.4.x` users!).
   - Return `True` (covers missing file, empty `{}`, or config with only theme/font defaults and zero core paths).
2. **`validate_game_folder(raw: Optional[Union[str, Path]]) -> PathValidationResult`**:
   - Empty/whitespace -> `PathValidationResult(ok=True, path=None, status="Not set (optional)")`.
   - Non-empty -> run `validate_inject_destination_dir(raw)` (from `core/inject_workflow.py` — enforces absolute local path, rejects NUL/UNC/`..`/ADS/reparse/regular file). Require `checked.is_dir()` (fail-closed if missing).
   - Auto-derive:
     - `rr_info = resolve_redirected_resources_dir(project_folder=checked)`
     - Check XUAT text root candidates (`src/BepInEx/Translation/en/Text`, `BepInEx/Translation/en/Text`, `Translation/en/Text`, `Text`).
   - Return `ok=True` with concise status (`"✓ Valid Game Folder · RedirectedResources detected"` or `"✓ Valid Game Folder (RedirectedResources will be created on inject)"`) and `detail=str(rr_info.path)` when resolved.
3. **`validate_cdn_folder(raw: Optional[Union[str, Path]]) -> PathValidationResult`**:
   - Empty/whitespace -> `PathValidationResult(ok=True, path=None, status="Not set (optional)")`.
   - Non-empty -> run `validate_inject_destination_dir(raw)` AND require `checked.is_dir()`.
   - Inspect read-only CDN hints:
     - `_is_cdn_root(checked)` (from `core/story_workflow.py`: `manifests/` + `a/storydata/assetbundle/`), OR
     - Any direct child matching `*assetmanifest*` or `storydata_*.unity3d` or `a/` directory.
   - Return `ok=True` with `"✓ Priconne CDN root detected"` if matched, or advisory `"✓ Valid folder (no CDN manifests found yet)"` if empty/new (never blocks a valid local directory!).
4. **`validate_glossary_v4_folder(raw: Optional[Union[str, Path]]) -> PathValidationResult`**:
   - Empty/whitespace -> `PathValidationResult(ok=True, path=None, status="Not set (optional)")`.
   - Non-empty -> call `core.glossary_v4.desktop.load_directory(str(raw).strip())`.
   - On success: `count = len(snap._index)`; return `PathValidationResult(ok=True, path=Path(str(raw).strip()), status=f"✓ Valid Glossary v4 ({count} entries)", entry_count=count)`.
   - On `(ValueError, OSError)` -> return `PathValidationResult(ok=False, path=None, status="", error=str(exc))`.
5. **`discover_initial_paths(repo_root: Path, raw_config: Optional[Mapping[str, Any]] = None) -> DiscoveredPaths`**:
   - Read-only discovery (never creates folders, never raises):
     - Reuse `discover_workflow_paths(repo_root, raw_config)` for `translation_root` and `cdn_root`.
     - Game Folder priority: existing valid `raw_config` (`project_folder` / `bepinex_project_folder`) -> `wf["translation_root"]` -> legacy `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en` -> `C:\[Gacha]\PriconneRe-TL\src\BepInEx`.
     - CDN Folder priority: existing valid `raw_config.story_workflow.cdn_root` -> `wf["cdn_root"]`.
     - Glossary v4 Folder priority: existing valid `raw_config.glossary.glossary_dir` -> scan immediate child directories of `repo_root` and `repo_root.parent` containing `manifest.json` (max 64 dirs), keep those passing `load_directory()`; adopt ONLY if `len(valid_matches) == 1` (unambiguous).

---

#### [NEW] `ui/dialogs/setup_wizard.py`
Synchronous modal `FirstRunSetupWizard(tk.Toplevel)` (zero module-scope `import misora`, WCAG >= 4.5 Light/Dark theme, 125% Windows DPI safe).

**Constructor & Lifecycle:**
- Signature:
  ```python
  class FirstRunSetupWizard(tk.Toplevel):
      def __init__(
          self,
          parent: Any,
          *,
          initial_game_folder: Optional[Path] = None,
          initial_cdn_folder: Optional[Path] = None,
          initial_glossary_dir: str = "",
          initial_glossary_enabled: bool = False,
          repo_root: Optional[Path] = None,
          raw_config: Optional[Mapping[str, Any]] = None,
          first_run: bool = True,
      ) -> None:
  ```
- Geometry: `"740x540"`, `minsize(660, 480)`, centered on `parent`, `transient(parent)`, `grab_set()`, `apply_window_icon(self)`.
- **DPI Layout Discipline:** Pack `self._footer` (`side="bottom"`, `fill="x"`) FIRST, then `self._header` (`side="top"`, `fill="x"`), then `self._body` (`side="top"`, `fill="both"`, `expand=True`) so action buttons are **never** pushed off-screen at 125%/150% DPI.
- Track all `StringVar`/`BooleanVar` `trace_add` IDs and tooltips in lists; remove every trace and release grab via `safe_grab_release(self)` on destroy/`<Escape>`/`WM_DELETE_WINDOW`.
- **Step 1 (`"Step 1 of 2 — Core Folders"`):**
  - Intro caption + **`Auto-Detect Folders`** button (runs `discover_initial_paths()`, fills ONLY currently blank fields, and displays a concise note like `"Detected 2 folder(s)"` or `"No folders auto-detected — use Browse..."`).
  - On `first_run=True` when all 3 initial fields are empty: run `discover_initial_paths()` once to pre-fill any unambiguous local matches (clearly labeled with inline `"✓ Auto-detected ..."` status so the user can accept, edit, or clear).
  - Three rows (`Game Folder`, `CDN Folder`, `Glossary Folder (v4)`):
    - Each row: bold label, `ttk.Entry`, `Browse...` (`filedialog.askdirectory(parent=self, mustexist=True)` + `self.lift()`), `Clear`, and an inline status `tk.Label` (`fg` switched between WCAG-safe OK/muted/error colors).
    - Below `Glossary Folder (v4)`: `ttk.Checkbutton("Enable Glossary v4", variable=self._var_glossary_enabled)`:
      - Track `self._glossary_user_toggled: bool = False` (set `True` when user clicks the checkbox).
      - When `validate_glossary_v4_folder(val)` transitions to `ok=True and path is not None`: enable checkbutton; if `not self._glossary_user_toggled` and (`not self._had_initial_glossary` or `val != self._initial_glossary_dir`): automatically set `self._var_glossary_enabled.set(True)`!
      - When `val` is empty or invalid: set `self._var_glossary_enabled.set(False)` and disable the checkbutton.
  - Footer buttons: `Skip for Now` (left) | **`Next ->`** (`Pink.TButton`, right).
  - Clicking `Next ->`: re-runs all 3 validators synchronously. If any non-empty field has `ok=False`, focuses that Entry, highlights its error label, and refuses to advance.
- **Step 2 (`"Step 2 of 2 — Ready & Additional Settings"`):**
  - Summary frame displaying:
    - Game Folder (`<path>` or `Skipped`) + Derived `RedirectedResources` (`<path>` or `Auto-detect later`)
    - CDN Folder (`<path>` or `Skipped`)
    - Glossary v4 (`<path> (Enabled)` / `<path> (Dormant)` / `Skipped`)
  - Info block: *"You can configure Appearance & Themes, MTL Engines (Google / DeepL / Offline / ATLAS), MeCab Furigana, and AI Quick Launch anytime in Options & Settings."*
  - Footer buttons: `<- Back` (left) | `Continue to Additional Settings...` (right) | **`Finish & Start Editing`** (`Pink.TButton`, right).
- **Result Contract:** Sets `self.result: SetupWizardResult`, calls `safe_grab_release(self)`, destroys self. Zero disk I/O inside dialog!

---

#### [MODIFY] `ui/dialogs/options_modal.py`
- Keep exact 5 `CATEGORIES` untouched.
- In `__init__`, `_clear_page()`, and `close()`: add scalar attributes initialized/reset to `None` (no new `.clear()` calls -> 100% compatible with `test_mecab_ruby_headless_contract.py` minimal-stub `_clear_page()` test):
  - `self._paths_scroll_canvas: Optional[tk.Canvas] = None`
  - `self._cdn_folder_var: Optional[tk.StringVar] = None`
  - `self._cdn_folder_entry: Optional[ttk.Entry] = None`
  - `self._cdn_folder_browse_btn: Optional[ttk.Button] = None`
  - `self._cdn_folder_clear_btn: Optional[ttk.Button] = None`
  - `self._cdn_folder_tooltip: Optional[Any] = None`
  - `self._cdn_folder_status_lbl: Optional[tk.Label] = None`
- In `_build_paths(self, parent: tk.Frame)`:
  - Create a scrollable canvas container (`scroll_wrap` -> `canvas` + `ttk.Scrollbar` + `body` window, width-synced on `<Configure>` and `self._bind_scoped_mousewheel(canvas, body)`, identical to `_build_mtl()` at lines 1437–1455).
  - Keep existing `_path_row(...)` lines (`Project`, `Game Folder`, `Translation Root`, `Backups`) inside `body`.
  - In `WORKSPACE & CONFIGURATION` button grid, add `("Run Setup Wizard...", self._on_run_setup_wizard)`.
  - Below `INJECT DESTINATION (REDIRECTEDRESOURCES)`, add section **`CDN FOLDER (STORY ASSETS)`**:
    - Readonly `ttk.Entry` (`self._cdn_folder_var`) + `Browse...` (`self._on_browse_cdn_folder`) + `Clear` (`self._on_clear_cdn_folder`) + tracked tooltip + small inline status label (`self._cdn_folder_status_lbl`) showing `validate_cdn_folder(...)` badge.
    - Helper `_sync_cdn_folder_row()` reads `app.get_cdn_folder()`, updates entry text (`str(path)` or `"(Not configured)"`), Clear button state, tooltip, and status label.
    - `_on_browse_cdn_folder()`: asks directory with `parent=self.window`, calls `app.set_cdn_folder(chosen)`, shows toast/status error if invalid, calls `_sync_cdn_folder_row()`, lifts `self.window`.
    - `_on_clear_cdn_folder()`: calls `app.set_cdn_folder(None)`, refreshes `_sync_cdn_folder_row()`.
    - `_on_run_setup_wizard()`: calls `app.on_open_setup_wizard(first_run=False, from_options=True)`, and if modal is still open after wizard closes, calls `self.show_category("paths")` to refresh all displayed paths cleanly!

---

#### [MODIFY] `misora.py`
- **`MisoraApp.__init__` signature (line 563):**
  ```python
  def __init__(
      self,
      initial_path: Optional[str] = None,
      show_splash: bool = True,
      _progress_callback=None,
      restore_session: bool = True,
      allow_first_run_wizard: bool = False,
  ):
  ```
  Store `self._allow_first_run_wizard: bool = bool(allow_first_run_wizard)`, `self._setup_wizard_completed: bool = False`, `self._first_run_wizard_needed: bool = False` BEFORE `_load_user_prefs()`.
- **`main()` (line 17203):**
  - Support optional `--no-wizard` CLI flag alongside `--no-splash` / `-ns`.
  - Instantiate `app = MisoraApp(initial_file, show_splash=show_splash, allow_first_run_wizard=(not no_wizard and initial_file is None))`.
- **`_load_user_prefs()` (line 1667):**
  - Track `config_existed = CONFIG_PATH.is_file()` and `loaded_raw: Dict[str, Any] = {}`.
  - After parsing `raw` dict: set `loaded_raw = raw`, read `self._setup_wizard_completed = raw.get("setup_wizard_completed") is True`.
  - Before returning `prefs`: compute `self._first_run_wizard_needed = should_run_first_run_wizard(loaded_raw, config_existed=config_existed)` (runs **before** `_detect_environment()`!).
- **`_save_user_prefs()` (line 1985):**
  - Add optional keyword `story_workflow_updates: Optional[Mapping[str, Any]] = None`.
  - Replace lines 1996–2001 with resilient disk-read + transactional merge:
    ```python
    workflow = dict(getattr(self, "_story_workflow_config", {}) or {})
    if CONFIG_PATH.is_file():
        try:
            current = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
            if isinstance(current, dict) and isinstance(current.get("story_workflow"), dict):
                workflow = dict(current["story_workflow"])
        except (OSError, UnicodeError, json.JSONDecodeError):
            pass
    if story_workflow_updates is not None:
        workflow = normalize_workflow_config(workflow)
        for wf_key, wf_val in story_workflow_updates.items():
            if wf_val is None or not str(wf_val).strip():
                workflow.pop(wf_key, None)
            else:
                workflow[wf_key] = str(wf_val).strip()
    ```
  - Add `"setup_wizard_completed": bool(getattr(self, "_setup_wizard_completed", False))` to `payload` (keeps `"config_version": 4`).
  - After atomic `os.replace(tmp_path, CONFIG_PATH)` succeeds: set `self._story_workflow_config = dict(workflow)`.
- **Deferred Wizard Launch (`_deferred_restore()` `finally:` block, line 1040):**
  - Right after `self._clamp_window_to_work_area()`:
    ```python
    if (
        getattr(self, "_allow_first_run_wizard", False)
        and getattr(self, "_first_run_wizard_needed", False)
        and self.winfo_exists()
        and not getattr(self, "_destroyed", False)
    ):
        self.after_idle(self._maybe_open_first_run_wizard)
    ```
- **New Host Methods on `MisoraApp`:**
  - `get_cdn_folder(self) -> Optional[Path]`: inspects latest `story_workflow.cdn_root` (checking `self._story_workflow_config` and refreshing from disk `CONFIG_PATH` if `story_workflow` was updated externally by `story.bat`, resilient to errors). Returns `Path(val)` if non-empty else `None`.
  - `set_cdn_folder(self, folder: Optional[Union[str, Path]]) -> Tuple[bool, str]`: validates via `validate_cdn_folder(folder)`; if invalid returns `(False, res.error)`; saves via `self._save_user_prefs(silent=True, story_workflow_updates={"cdn_root": str(res.path) if res.path else None})`; returns `(ok, res.status or "CDN folder cleared.")`.
  - `_maybe_open_first_run_wizard(self) -> bool`: guards `_destroyed`, `not winfo_exists()`, `_caller_withdrew`, `_test_bypass_dialogs`, `grab_current() is not None`, and `not self._first_run_wizard_needed`; calls `self.on_open_setup_wizard(first_run=True)`.
  - `on_open_setup_wizard(self, *, first_run: bool = False, from_options: bool = False) -> Optional[SetupWizardResult]`: opens `FirstRunSetupWizard(...)`, waits via `self.wait_window(dlg)`, and passes `dlg.result` to `_apply_setup_wizard_result(res, from_options=from_options)`.
  - `_apply_setup_wizard_result(self, res: Optional[SetupWizardResult], *, from_options: bool = False) -> bool`:
    - Always sets `self._setup_wizard_completed = True` and `self._first_run_wizard_needed = False`.
    - If `res is None or res.action == "skip"`: persists `self._save_user_prefs(silent=True)` (never overwrites existing paths) and returns `False`.
    - Applies **Game Folder**:
      - If `res.game_folder is not None`: `self._set_project_folder(res.game_folder)`.
      - Else if `not first_run` and `getattr(self, "project_folder", None) is not None`: clears `self.project_folder = self.bepinex_project_folder = None`, `self.xuat_search_roots = []`, and calls `self._refresh_xuat_index_async(show_progress=False)` if UI ready.
    - Applies **Glossary v4**:
      - Builds `cand = GlossaryConfig(enabled=bool(res.glossary_enabled and res.glossary_dir), glossary_dir=res.glossary_dir)`.
      - If `cand != self._get_glossary_config()`: calls `self._commit_glossary_config(cand, parent=self)` (validating and refreshing AI Prompt / Options Glossary surfaces).
    - Persists **CDN Folder + Game Folder + `setup_wizard_completed=True`** atomically via `self._save_user_prefs(silent=True, story_workflow_updates={"cdn_root": str(res.cdn_folder) if res.cdn_folder else None})`.
    - Syncs Options modal if open (`_sync_cdn_folder_row()`, `_sync_inject_dest_row()`, `refresh_glossary_status()`).
    - If `res.action == "more_settings"`: calls `self._open_options_dialog("appearance")`.
    - Shows concise confirmation toast (`"Setup complete — core folders saved."`) and returns `True`.

---

### Component B — `Opened Files` Keyboard Arrow Navigation (`WISH-05`)

#### [MODIFY] `ui/mixins/panels.py`
Inside `_build_main_panels()` right after lines 257–258 (**0 new callables, 0 new `tk.*Var`s** — preserves `test_mod_07` exact `13` callables / `2` `tk.*Var`s lock):
```python
self.txt_opened_files.bind("<Button-1>", self._on_opened_files_click)
self.txt_opened_files.bind("<Button-3>", self._on_opened_files_right_click)
self.txt_opened_files.bind("<Up>", lambda _e: self._on_opened_files_step(-1))
self.txt_opened_files.bind("<Down>", lambda _e: self._on_opened_files_step(1))
self.txt_opened_files.bind("<Home>", lambda _e: self._on_opened_files_step(-10**9))
self.txt_opened_files.bind("<End>", lambda _e: self._on_opened_files_step(10**9))
self.txt_opened_files.bind("<Return>", self._on_opened_files_activate)
self.txt_opened_files.bind("<KP_Enter>", self._on_opened_files_activate)
```

#### [MODIFY] `misora.py`
1. **`_refresh_opened_files_list(self) -> None`** (line 13366):
   - Track `active_line: Optional[int] = None` while iterating `self.open_documents.items()`. Match active file using canonical path comparison (`self._norm_meta_path_key(fpath) == self._norm_meta_path_key(self.current_file_path)` when `self.current_file_path` is set) so Windows drive-letter casing differences never fail to highlight the active row.
   - After `self.txt_opened_files.config(state="disabled")`, if `active_line is not None`: call `self.txt_opened_files.see(f"{active_line}.0")`.
2. **`_on_opened_files_click(self, event: tk.Event) -> str`** (line 13400):
   - Add `self.txt_opened_files.focus_set()` at the top of the handler (matching `_on_results_click()` at `ui/mixins/search_replace.py:723`).
   - Keep `[×]` close hit-test and `open_file(fpath)` switch unchanged.
3. **`_on_opened_files_step(self, delta: int) -> str`** (NEW host method):
   ```python
   def _on_opened_files_step(self, delta: int) -> str:
       """Navigate opened files via Up/Down/Home/End while preserving focus on the list."""
       line_map = getattr(self, "_opened_files_line_map", None) or {}
       entries = sorted(line_map.items(), key=lambda kv: kv[0])
       if not entries and getattr(self, "open_documents", None):
           entries = list(enumerate(self.open_documents.keys(), start=1))
       if not entries:
           return "break"

       cur_idx: Optional[int] = None
       if getattr(self, "current_file_path", None) is not None:
           cur_key = self._norm_meta_path_key(self.current_file_path)
           for idx, (_line_no, fpath) in enumerate(entries):
               if self._norm_meta_path_key(fpath) == cur_key:
                   cur_idx = idx
                   break

       if cur_idx is None:
           target_idx = len(entries) - 1 if delta < 0 else 0
       else:
           target_idx = max(0, min(len(entries) - 1, cur_idx + delta))

       target_line, target_path = entries[target_idx]
       cur_key = self._norm_meta_path_key(self.current_file_path) if self.current_file_path else ""
       if self._norm_meta_path_key(target_path) != cur_key:
           self.open_file(target_path)

       # Re-locate target line after open_file() / _refresh_opened_files_list() and keep focus
       if hasattr(self, "txt_opened_files") and self.txt_opened_files.winfo_exists():
           refreshed = getattr(self, "_opened_files_line_map", {}) or {}
           tgt_key = self._norm_meta_path_key(target_path)
           scroll_line = next(
               (ln for ln, fp in refreshed.items() if self._norm_meta_path_key(fp) == tgt_key),
               target_line,
           )
           try:
               self.txt_opened_files.see(f"{scroll_line}.0")
               self.txt_opened_files.focus_set()
           except tk.TclError:
               pass
       return "break"
   ```
4. **`_on_opened_files_activate(self, _event: Optional[tk.Event] = None) -> str`** (NEW host method):
   - Transfers focus from `txt_opened_files` into the active editor widget:
     1. If `vars(self).get("subtitle_session")` and `_subtitle_workspace` has an active cue text widget (`getattr(_subtitle_workspace, "text", None)`): focus it.
     2. Else if `getattr(self, "is_box0_active", False)` and `getattr(self, "ent_box0_title", None)`: focus `ent_box0_title`.
     3. Else if `getattr(self, "var_continuous_view", None)` and `self.var_continuous_view.get()`: focus `txt_continuous` (or active DualView editor if mounted).
     4. Else if `getattr(self, "txt_dialogue", None)` and `self.txt_dialogue.winfo_exists()`: focus `txt_dialogue`.
   - Always returns `"break"`.

---

### Component C — Workspace `.unity3d` Drop Disambiguation & `File -> Import from .unity3d...` (`WISH-06`)

```mermaid
flowchart TD
    A["Win32 WM_DROPFILES on target_hwnd"] --> B["DragQueryFileW + DragQueryPoint + ClientToScreen -> _dnd_drop_screen_xy"]
    B --> C["_handle_dropped_paths(paths)"]
    C --> D{"Single non-empty .unity3d/.asset AND _dnd_drop_screen_xy in self.v_paned AND compatible active doc?"}
    D -- No --> E["Existing Open / Add File(s) flow (zero prompts)"]
    D -- Yes --> F{"Modal grab active (grab_current() is not None)?"}
    F -- Yes --> G["Cancel drop cleanly with status message"]
    F -- No --> H["ask_workspace_bundle_drop_action() (Replace / Open / Cancel)"]
    H -- "open" --> E
    H -- "cancel" --> I["No-op + status"]
    H -- "replace" --> J["on_import_from_unity3d(bundle_path, confirm=True)"]
    K["File -> Import from .unity3d..."] --> J
    J --> L["core/bundle_import.py: extract_bundle_import_payload() (dispose_unity_env in finally:)"]
    L --> M{"Source kind == Target kind?"}
    M -- No --> N["Fail closed: Bundle Type Mismatch error"]
    M -- "story / lipsync_others" --> O["_show_paste_preview_and_apply(parsed_result=payload.parse_result, start_box_index=0, _force_ordinary=True)"]
    M -- "movie_subtitle" --> P["SubtitleWorkspaceController.import_cues(path, cues, notes)"]
    O --> Q["ScriptPastePreviewDialog -> Lock Skip -> XU003 Guard -> 1 Atomic Undo Batch"]
    P --> R["Subtitle Review Dialog -> Lock/Timing Check -> 1 Atomic Undo Batch"]
```

---

#### [NEW] `core/bundle_import.py`
Pure-Python, zero-Tk, zero-`misora` module (Rule 22: lazy `UnityPy` only inside bundle loader functions).

**Data Model & Direct Lossless Extraction (Zero CSIF Round-Trip Corruption!):**
```python
@dataclass(frozen=True)
class BundleImportPayload:
    source_path: Path
    bundle_kind: str  # "story" | "lipsync_others" | "movie_subtitle"
    asset_name: str
    box_count: int
    has_metadata: bool
    parse_result: Optional[ParseResult] = None                  # For "story" & "lipsync_others"
    subtitle_cues: Tuple[Tuple[float, float, str], ...] = ()    # For "movie_subtitle"


def build_parse_result_from_document(doc: Any, *, format_name: str = "unity3d") -> ParseResult:
    """Losslessly project a StoryDocument or LipSyncOthersDocument into a ParseResult."""
    meta = MetadataBlock()
    if callable(getattr(doc, "has_metadata", None)) and doc.has_metadata():
        raw_meta = doc.get_metadata() or {}
        if raw_meta.get("title"):
            meta.title = str(raw_meta["title"])
        if raw_meta.get("subtitle"):
            meta.subtitle = str(raw_meta["subtitle"])
        if raw_meta.get("summary"):
            meta.summary = str(raw_meta["summary"])

    blocks: List[DialogueBlock] = []
    supports_speaker = bool(getattr(doc, "supports_speaker_edit", True))
    for box in getattr(doc, "boxes", ()):
        if supports_speaker:
            is_narr = (getattr(box, "kind", "") == "tag" or not str(getattr(box, "speaker", "") or "").strip())
            sp = "" if is_narr else PLAYER_PLACEHOLDER_RE.sub("{playername}", str(box.speaker))
            raw_hdr = "@@_" if is_narr else f"@@{sp}"
            segs = getattr(box, "segs", ()) or ()
            seg_texts = tuple(game_to_xuat(s.text) for s in segs) if len(segs) > 1 else None
        else:
            is_narr = True
            sp = ""
            raw_hdr = ""
            seg_texts = None
        blocks.append(
            DialogueBlock(
                speaker=sp,
                text=str(box.clean_text),
                is_narration=is_narr,
                index=None,
                raw_header=raw_hdr,
                seg_texts=seg_texts,
            )
        )
    return ParseResult(
        blocks=blocks,
        metadata=meta,
        is_sparse=False,
        format=format_name,
        warnings=[],
    )
```
- **`extract_bundle_import_payload(bundle_path: Union[str, Path]) -> BundleImportPayload`**:
  - Validates `p = Path(bundle_path)` exists, `p.is_file()`, and `p.stat().st_size > 0` (raises `BundleIOError` otherwise).
  - Load sequence (strict parity with `MisoraApp._load_supported_bundle()`):
    1. Try `doc, env, _obj, asset_name = load_bundle_story(p)` with `try ... finally: dispose_unity_env(env)` -> build `ParseResult` via `build_parse_result_from_document(doc)`.
    2. Except `NoTextAssetBundleError`:
       - Try `doc, env, _obj, asset_name, _fp = load_bundle_lipsync_with_fingerprint(p, require_japanese=False)` with `try ... finally: dispose_unity_env(env)` -> build `ParseResult` via `build_parse_result_from_document(doc)`.
       - Except `MonoBehaviourNotFoundError`:
         - `with opened_subtitle(p) as loaded:` (context manager guarantees `dispose_unity_env(loaded.env)`) -> extract `subtitle_cues = tuple((r.start_time, r.end_time, r.text) for r in loaded.doc.rows)`.
  - Guarantees zero leaked `UnityPy` environments on every success and error path.

---

#### [MODIFY] `core/script_codec.py`
- Add optional default field on `DialogueBlock` (line 86):
  ```python
  @dataclass
  class DialogueBlock:
      speaker: str
      text: str
      is_narration: bool = False
      index: Optional[int] = None
      raw_header: str = ""
      seg_texts: Optional[Tuple[str, ...]] = None
  ```
- In `apply_to_document(...)` (both sparse & non-sparse `mode == "replace"` paths):
  - Compute `explicit_segs = list(b.seg_texts) if (b.seg_texts is not None and len(b.seg_texts) == len(old_box.segs) > 1) else None`.
  - Pass `seg_texts=explicit_segs` into `doc.inject_box(curr_idx, new_speaker=sp, new_text=b.text, seg_texts=explicit_segs)`.
  - When segment counts differ (or `seg_texts is None`), behaves 100% identically to existing `DEC-17` flat-text redistribution!

---

#### [MODIFY] `ui/mixins/shell_integration.py`
**Strict `test_mod_11` AST Lock:** Keep **27 callables**, **5 `tk.*Var`s**, zero module-scope `import misora`, zero `after_idle`/`after_cancel`.
- Inside existing `_init_drag_and_drop()` (lines 60–130):
  - Declare Win32 signatures:
    ```python
    shell32.DragQueryPoint.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.POINT)]
    shell32.DragQueryPoint.restype = wintypes.BOOL
    user32.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
    user32.ClientToScreen.restype = wintypes.BOOL
    ```
  - Inside `_wndproc`, BEFORE `shell32.DragFinish(hdrop)`:
    ```python
    drop_screen_xy = None
    try:
        pt = wintypes.POINT()
        if shell32.DragQueryPoint(hdrop, ctypes.byref(pt)):
            if user32.ClientToScreen(hwnd, ctypes.byref(pt)):
                drop_screen_xy = (int(pt.x), int(pt.y))
    except Exception:
        drop_screen_xy = None
    ```
  - Store `self._dnd_drop_screen_xy = drop_screen_xy` right beside `self._dnd_movie_target = vars(self).get("subtitle_session")`.
- Inside existing `_handle_dropped_paths(self, paths: List[Path]) -> None` (signature UNCHANGED):
  - Pop `drop_screen_xy = vars(self).pop("_dnd_drop_screen_xy", None)` right at the start of `try:`.
  - Keep subtitle-script drop handling (`script_format(p)`) unchanged.
  - Right after computing `files` and `dirs` (and after the 0-byte empty-file guard):
    ```python
    if (
        len(paths) == 1
        and len(files) == 1
        and not dirs
        and files[0].suffix.lower() in (".unity3d", ".asset")
        and files[0].stat().st_size > 0
    ):
        ws_handler = getattr(self, "_handle_workspace_unity3d_drop", None)
        if callable(ws_handler) and ws_handler(files[0], drop_screen_xy):
            return
    ```
  - Notice: if `drop_screen_xy is None` (all existing direct calls to `_handle_dropped_paths([bundle])` in tests), `_handle_workspace_unity3d_drop` returns `False`, keeping 100% backward compatibility.

---

#### [MODIFY] `ui/mixins/chrome.py`
Inside `_build_menu()` right after line 264 (**0 new callables, 0 new `tk.*Var`s** — preserves `test_mod_06` exact `16` callables / `16` `tk.*Var`s lock):
```python
file_menu.add_command(label="Import Script (CSIF / Text)...", command=self.on_import_script, accelerator="Ctrl+Shift+I")
file_menu.add_command(label="Import from XUAT...", command=self.on_import_from_xuat)
file_menu.add_command(label="Import from .unity3d...", command=self.on_import_from_unity3d)
file_menu.add_command(label="Export Script (CSIF)...", command=self.on_export_script, accelerator="Ctrl+Shift+E")
```

---

#### [MODIFY] `ui/dialogs/common.py`
1. **New Modal Helper `ask_workspace_bundle_drop_action(parent, bundle_path: Path, active_file_path: Path, *, active_kind_label: str) -> str`**:
   - Returns `"replace"` | `"open"` | `"cancel"`.
   - WCAG >= 4.5 Light/Dark theme, bottom button bar packed FIRST for 125% DPI safety, `transient(parent)`, `grab_set()`, `apply_window_icon()`, `<Escape>` / `WM_DELETE_WINDOW` -> `"cancel"`, `safe_grab_release()`.
   - Shows dropped filename, active target filename (`active_kind_label`), self-drop inline note if `bundle_path.resolve() == active_file_path.resolve()`, and 3 clear buttons:
     - **`Replace All Blocks in Active File`** (`Pink.TButton` — explains preview, lock protection, and 1-step Undo)
     - **`Open / Add File to Project`**
     - **`Cancel`**
2. **Enhancements to `ScriptPastePreviewDialog` (backward-compatible):**
   - Line 467 (`has_speakers`): accept `self.result.format in ("csif", "unity3d")`.
   - If `not getattr(self.app.current_doc, "supports_speaker_edit", True)` (`LipSyncOthersDocument`): force `has_speakers = False`, `self.var_apply_speakers.set(False)`, and disable `cb_speakers`.
   - In `_build_ui`:
     - Show locked-box count in info banner if any target box is locked (`"🔒 N locked box(es) will be skipped"`).
     - When `not self.result.is_sparse and len(blocks) < (total_doc_boxes - self.start_idx)`: show advisory `"ℹ Note: Source has {len(blocks)} block(s) vs {total_doc_boxes - self.start_idx} target box(es) — remaining box(es) will stay unchanged."`.
   - In `_populate_tree`: prefix `Box #{n} [LOCKED]` when `callable(getattr(self.app, "is_box_locked", None)) and self.app.is_box_locked(b_idx)` so locked boxes are visibly flagged before confirmation.

---

#### [MODIFY] `ui/subtitle_editor.py`
- Extract lines 668–684 of `import_script()` into `import_cues(self, source_path: Path, cues, notes: list[str]) -> bool`:
  - Flushes pending edits, snapshots `(canonical_checkpoint_digest(), s.locked.copy(), s.timing_unlocked)`, calls `self.preview(source_path, cues, notes)`, verifies target did not mutate during preview, calls `s.stage_import(cues, full=mode == "track")` and `self.publish(draft, index, "Import subtitles")`.
- Refactor `import_script()` to call `read_script(path, s.doc)` then `self.import_cues(path, cues, notes)` (zero duplication!).

---

#### [MODIFY] `misora.py`
1. **`_is_point_in_editor_workspace(self, drop_screen_xy: Optional[Tuple[int, int]]) -> bool`**:
   - Returns `False` if `drop_screen_xy is None`.
   - Checks `v_paned = getattr(self, "v_paned", None)`: must exist and `v_paned.winfo_ismapped()`.
   - Verifies `x0 <= sx < x0 + w and y0 <= sy < y0 + h` via `v_paned.winfo_rootx/y/width/height`.
   - Belt-and-suspenders check: if `w = self.winfo_containing(sx, sy)` is a descendant of `left_frame`, `left_rail`, `right_rail`, or `side_drawer`, return `False`.
   - Returns `True`.
2. **`_handle_workspace_unity3d_drop(self, bundle_path: Path, drop_screen_xy: Optional[Tuple[int, int]]) -> bool`**:
   - Returns `False` (fall through to standard Open/Add) if:
     - `not self._is_point_in_editor_workspace(drop_screen_xy)`, OR
     - Neither an editable `self.current_doc` (with `boxes`) nor `vars(self).get("subtitle_session")` is active.
   - If `self.grab_current() is not None`: sets status `"Drop cancelled while another dialog is open."` and returns `True`.
   - Determines `active_kind_label` (`"Movie Subtitle"` | `"LipSyncOthers"` | `"ADV Story"`).
   - Calls `ask_workspace_bundle_drop_action(self, bundle_path, self.current_file_path, active_kind_label=active_kind_label)`:
     - `"open"` -> returns `False` (falls through to standard Open/Add).
     - `"cancel"` -> sets status `"Bundle drop cancelled."` and returns `True`.
     - `"replace"` -> calls `self.on_import_from_unity3d(bundle_path, confirm=True)` and returns `True`.
3. **`_show_paste_preview_and_apply(...)` (line 15689):**
   - Extend signature with backward-compatible optional kwargs:
     ```python
     def _show_paste_preview_and_apply(
         self,
         script_text: str = "",
         source_label: str = "Script Paste",
         confirm: bool = True,
         auto_word_wrap: bool = False,
         _force_ordinary: bool = False,
         *,
         parsed_result: Optional[ParseResult] = None,
         start_box_index: Optional[int] = None,
     ) -> bool:
     ```
   - When `parsed_result is None`: keep exact existing empty-text check, Glossary envelope/session check, and `result = parse(script_text)`.
   - When `parsed_result is not None`: use `result = parsed_result` directly (skipping `parse()`), still executing the `XU003` placeholder-leak ingress scan when `self._is_glossary_armed()`!
   - Non-sparse start index: `start_idx = max(0, self.current_box_idx) if start_box_index is None else max(0, int(start_box_index))`.
   - `apply_speakers` detection: accept `result.format in ("csif", "unity3d")`, and gate on `bool(getattr(self.current_doc, "supports_speaker_edit", True))`.
   - When `wrap_enabled=True`: construct wrapped `DialogueBlock` with `seg_texts=None` (so wrapped lines use safe `DEC-17` redistribution rather than stale pre-wrap segments).
4. **`on_import_from_unity3d(self, file_path: Optional[Union[str, Path]] = None, confirm: bool = True) -> bool`**:
   - Flushes active edits (`_subtitle_workspace.flush_pending_edits()` if subtitle mode, else `_flush_quick_edit_session()`).
   - Verifies active compatible document exists (`subtitle_session` OR `current_doc` with `boxes`). Otherwise shows warning and returns `False`.
   - If `file_path is None`: opens `filedialog.askopenfilename(title="Import from .unity3d Bundle", filetypes=[("Unity3D Bundles", "*.unity3d;*.asset"), ("All Files", "*.*")], initialdir=..., parent=self)`.
   - Calls `payload = extract_bundle_import_payload(target_path)` (catching `BundleIOError`, `UnsupportedLipSyncBundleError`, `OSError` -> `messagebox.showerror("Import from .unity3d Failed", ...)`).
   - Active document kind:
     - `"movie_subtitle"` if `vars(self).get("subtitle_session")`
     - `"lipsync_others"` if `self._is_lipsync_doc(self.current_doc)`
     - `"story"` otherwise
   - Fail-closed kind parity: if `payload.bundle_kind != active_kind`, show `messagebox.showerror("Bundle Type Mismatch", f"Cannot import a {kind_label(payload.bundle_kind)} bundle into an active {kind_label(active_kind)} document.", parent=self)` and return `False`.
   - Dispatch:
     - `"movie_subtitle"`: call `self._subtitle_workspace.import_cues(target_path, list(payload.subtitle_cues), [f"Imported from .unity3d bundle '{target_path.name}' ({payload.asset_name})."])`.
     - `"story"` / `"lipsync_others"`: verify `payload.parse_result` has blocks or metadata; call `self._show_paste_preview_and_apply(script_text="", source_label=f"Import .unity3d ({target_path.name})", confirm=confirm, _force_ordinary=True, parsed_result=payload.parse_result, start_box_index=0)`.

---

## 5. Edge-Case Matrix (Coding Agent Checklist)

| Scenario | Expected Safe Behavior |
|---|---|
| Fresh user, no `misora_config.json`, `C:\[Gacha]\PriconneRe-TL` exists locally | `_load_user_prefs` sets `_first_run_wizard_needed = True` BEFORE `_detect_environment()`; wizard opens on interactive launch with Game Folder pre-suggested for confirmation. |
| Returning `v1.4.x` user with existing `project_folder` or `story_workflow.cdn_root` | `should_run_first_run_wizard()` returns `False`; zero surprise wizard on upgrade. |
| Corrupt `misora_config.json` on disk when GUI saves CDN folder | `_save_user_prefs` catches JSON error gracefully, preserves in-memory `story_workflow` + applies `cdn_root` update, writes valid atomic JSON. |
| CLI `story.bat` wrote `master_db`, `output_subdir`, `web_repo`, `word_wrap` to `story_workflow` before GUI updates `cdn_root` | `_save_user_prefs(story_workflow_updates={"cdn_root": ...})` merges onto disk's `story_workflow` -> all CLI keys preserved 100%. |
| User picks valid Glossary v4 folder in Wizard Step 1 | Inline status shows `✓ Valid Glossary v4 (N entries)` and `Enable Glossary v4` auto-checks `True`; user can still uncheck before `Next ->`. |
| User skips Glossary v4 in Wizard Step 1 | `GlossaryConfig(enabled=False, glossary_dir="")` — Dormant, 100% compliant with `DEC-27`. |
| User presses `Skip for Now` / `Esc` / `X` in Wizard | Persists `setup_wizard_completed = True` ONLY; does not wipe existing paths; wizard won't auto-open again (still re-openable via `Options -> Paths & Folders`). |
| User clicks item in `Opened Files` then presses `<Down>` `<Down>` `<Up>` `<End>` `<Home>` `<Return>` | Click focuses `txt_opened_files`; arrows switch files smoothly with `see()` + focus kept on list; `<Return>` moves focus to active editor. |
| User drops 2+ `.unity3d` files onto editor workspace | Zero disambiguation prompt -> opens all dropped files directly via existing batch-safety flow. |
| User drops 1 `.unity3d` onto `Opened Files` / `left_frame` / `side_drawer` | Zero disambiguation prompt -> opens/adds file directly to `Opened Files`. |
| User drops 1 `.unity3d` onto `v_paned` while on Box 25 of 58 and chooses **Replace** | Preview shows `Box 1 to 58 (of 58)` (NOT Box 25!), applies from Box 0, skips locked boxes, preserves `_original_jp_by_uid` & voice/staging cmds, reverts completely in 1 `Ctrl+Z`. |
| Source `.unity3d` has 59 boxes (inserted continuation box), target has 58 boxes | Preview warns `"1 excess block(s) will be skipped"`, applies Boxes 1..58 cleanly with zero `IndexError`. |
| Source `.unity3d` has speaker `#1` or body line `"  @@hello"` | Direct `ParseResult` extraction preserves both 100% losslessly with zero parse error or box-split corruption. |
| Source `.unity3d` has equal-count multi-segment boxes (`len(segs) == 2`) | Exact `seg_texts` preserved when `Auto Word Wrap` is OFF; safe `DEC-17` flat redistribution when segment counts differ or wrap is ON. |
| User drops a Movie Subtitle `.unity3d` onto an open ADV Story (or vice versa) and chooses **Replace** | Fails closed with `"Bundle Type Mismatch"`, disposes temp `UnityPy` `env` in `finally:`, leaves active document untouched. |

---

## 6. Recommended Coding Execution Order

1. **Step 1 (Pure Core — Zero Tk):** Create `core/setup_wizard.py` and `core/bundle_import.py`; add optional `seg_texts` to `DialogueBlock` & `apply_to_document()` in `core/script_codec.py`. Run Rule 22 check.
2. **Step 2 (UI Dialogs & Subtitle Helper):** Create `ui/dialogs/setup_wizard.py`; add `ask_workspace_bundle_drop_action()` and `ScriptPastePreviewDialog` polish in `ui/dialogs/common.py`; extract `import_cues()` in `ui/subtitle_editor.py`; add scrollable `_build_paths()` + CDN row + `Run Setup Wizard...` in `ui/dialogs/options_modal.py`. Run standalone UI import check.
3. **Step 3 (Locked Mixins — Minimal Surgical Edits):**
   - `ui/mixins/panels.py`: bind `<Up>`, `<Down>`, `<Home>`, `<End>`, `<Return>`, `<KP_Enter>` on `txt_opened_files` (0 new callables / 0 new vars).
   - `ui/mixins/chrome.py`: add `Import from .unity3d...` command to `file_menu` (0 new callables / 0 new vars).
   - `ui/mixins/shell_integration.py`: capture `DragQueryPoint` + `ClientToScreen` in `_init_drag_and_drop()` and add single-bundle delegate hook in `_handle_dropped_paths()` (0 new callables / 0 new vars / 0 `after_idle` or `after_cancel`).
   - Run `test_mod_06`, `test_mod_07`, `test_mod_11` immediately to confirm locks are green.
4. **Step 4 (Host Wiring in `misora.py`):** Wire `allow_first_run_wizard`, `_load_user_prefs` raw detection, `_save_user_prefs(story_workflow_updates=...)`, CDN/Wizard host methods, `Opened Files` focus/step/activate handlers, `_is_point_in_editor_workspace`, `_handle_workspace_unity3d_drop`, `_show_paste_preview_and_apply(parsed_result=..., start_box_index=...)`, and `on_import_from_unity3d`.
5. **Step 5 (Tests & Hygiene):** Add headless tests inside existing registered CI suites (`test_bugfix_w3a_ui_shell_codec`, `test_pa02b_headless_contract`, `test_bugfix_w1b_replace_undo_save_kernel`), add `tests/test_v15_track4_live_tk.py`, regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` (`--check`), verify 0 `.pyc` files and 0 icon changes.

---

## 7. Verification Plan

### Automated Headless Verification (43 Hosted CI Suites Pinned)
- **`tests/test_bugfix_w3a_ui_shell_codec.py`**: `core/setup_wizard.py` trigger/validation/discovery matrix + `ShellIntegrationMixin` drop-routing & backward-compat (`drop_screen_xy=None`, multi-file bypass).
- **`tests/test_pa02b_headless_contract.py`**: `OptionsSettingsModal` 5-category & stub `_clear_page()` contract + `_save_user_prefs(story_workflow_updates=...)` CLI key preservation & clear.
- **`tests/test_bugfix_w1b_replace_undo_save_kernel.py`**: `core/bundle_import.py` direct lossless `ParseResult` (including `#1` speaker & `"  @@"` body line!), `dispose_unity_env` in `finally:` on success/error, `start_box_index=0` from Box 25, box-count mismatch (59->58 and 56->58), multi-segment `seg_texts` preservation, lock skipping, `_original_jp_by_uid` preservation, `_force_ordinary=True` with `XU003` guard, cross-kind mismatch rejection, and 1-step Undo/Redo.

### Exact Commands to Run
```powershell
# 1. BOM-safe in-memory compile across all tracked Python files
python -B -W error::SyntaxWarning -c "import codecs, subprocess; from pathlib import Path; [compile(codecs.decode(Path(r).read_bytes(), 'utf-8-sig'), r, 'exec') for r in subprocess.check_output(['git','ls-files']).decode().splitlines() if r.endswith('.py') and (r in {'__init__.py','misora.py'} or Path(r).parts[0] in {'core','ui','assets','tools','tests'})]; print('COMPILE PASS')"

# 2. Rule 22 + Standalone UI import checks
python -B -W error::SyntaxWarning -c "import sys, core, core.setup_wizard, core.bundle_import; assert 'tkinter' not in sys.modules and 'UnityPy' not in sys.modules; print('RULE 22 PASS')"
python -B -W error::SyntaxWarning -c "import sys, tkinter as tk, ui.dialogs.setup_wizard, ui.dialogs.common, ui.dialogs.options_modal; assert 'misora' not in sys.modules and tk._default_root is None; print('STANDALONE UI PASS')"

# 3. All 43 Hosted CI suites (exact Step D list in .github/workflows/ci-headless.yml)
# + Targeted MOD locks: test_mod_03, test_mod_06, test_mod_07, test_mod_11, test_pa02b_headless_contract, test_mecab_ruby_headless_contract, test_glossary_desktop_preferences

# 4. New Live Windows Tk suite + restore_session=True regression suites
python -B -W error::SyntaxWarning -m unittest -v tests.test_v15_track4_live_tk tests.test_p3_s05_treeview_csif tests.test_p3_s14_toolbar_search_ui tests.test_p3_s15_selection_drawer_open tests.test_pa02b_live_tk tests.test_v15_s11b_scanner_save_preview tests.test_v15_s11e_polish_splash_menu_tooltips

# 5. Symbol index regeneration & N-4 check + zero .pyc assertion
python -B -W error::SyntaxWarning tools/generate_symbol_index.py
python -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
```

### Manual Visual QA (Windows 125% OS DPI, Light & Dark Themes)
1. Fresh launch (missing/empty `misora_config.json`) -> verify Setup Wizard Step 1 (Auto-Detect, Browse, Clear, Glossary v4 auto-ON on valid folder, inline badges, pinned footer buttons) and Step 2 (`Finish & Start Editing` vs `Continue to Additional Settings...`).
2. `Options -> Paths & Folders` -> verify smooth mousewheel scroll at 125% DPI, `CDN FOLDER (STORY ASSETS)` row, and `Run Setup Wizard...` refresh.
3. `Opened Files` with 5+ files -> click first file -> verify `<Down>`/`<Up>`/`<Home>`/`<End>` glide cleanly with active row scrolling into view and `<Return>` moving focus into the active editor.
4. Drag real `.unity3d` from Explorer onto center Dialogue pane vs `Opened Files` -> verify disambiguation prompt vs direct open, preview diff (`Format: UNITY3D`, `[LOCKED]` markers), locked box preservation, and `Ctrl+Z` full revert.
