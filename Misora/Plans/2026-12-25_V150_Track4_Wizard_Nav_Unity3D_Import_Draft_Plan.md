# Draft Implementation Plan — `v1.5.0` Track 4: First-Run Setup Wizard (+ GUI CDN Path), `Opened Files` Keyboard Navigation, and `.unity3d` Workspace Drop / Cross-Import

- **Status:** Lead Web AI Draft (for Senior Smart Agent local codebase audit, critique, expansion, and finalization)
- **Target Repo & Verified Baseline:** `ImaterialC/Misora-Editor` @ `main` `417c40f028bbe48bf9b1f7e55639a9c1a58aacb4` (post-Track 3 merge + N-4 `93904fb7`, `ai-slices` `0d3c0b98`)
- **Version & CI Policy (`DEC-01A` / `DEC-16`):** Keep internal `__version__ = "1.4.15.38"` during Track 4 (`v1.5.0` release cut occurs only after Tracks 1–5 pass). Keep Hosted CI pinned at **43 suites** (place new pure-Python headless tests inside existing registered suites to avoid governance pin churn).
- **Master Roadmap & Requirements Pointer:** `ImaterialC/A` `Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md` (`31bfde0cea6712882c19ea9789e3f4cf18c7b9df`) — covers **`WISH-04`**, **`WISH-05`**, and **`WISH-06`**, and completes the remaining GUI path onboarding slice of **`T-05`**.

---

## 1. Problem Statement & Observable Goals

1. **`WISH-04` — First-Run Setup Wizard When Config Is Empty + Unified GUI CDN Path:**
   - Currently (`main@417c40f0`), fresh launches with an empty/missing `misora_config.json` land directly in the empty editor without guiding users through essential paths. Furthermore, **CDN folder** configuration lives only in CLI `story_workflow` (`story.bat` -> `misora_config.json["story_workflow"]`) and is absent from GUI `Options -> Paths & Folders`.
   - **Target Behavior:**
     - When `misora_config.json` is missing, empty, or lacks core setup completion on an interactive startup, show a clean **First-Run Setup Wizard** (also re-openable later from `Options -> Paths & Folders` or `Help` / `Options` if desired).
     - **Step 1 (Core Paths — Primary Setup):** Configure with Auto-Detect + Browse + inline status validation:
       1. **Game Folder** (`project_folder` — auto-derives `RedirectedResources` via Track 3 `resolve_redirected_resources_dir()` and XUAT `en\Text` root).
       2. **CDN Folder** (unified with `story_workflow` CDN root in `misora_config.json` AND exposed in GUI `Options -> Paths & Folders`).
       3. **Glossary Folder** (Native Canonical Glossary v4 read-only directory, reusing `core/glossary_v4/` validation).
     - **Step 2 (Optional Next Step):** Clear finish screen offering:
       - **Finish & Start Editing** (saves config, marks wizard completed, closes wizard), OR
       - **Continue to Additional Settings...** (saves core paths, closes wizard, and opens `OptionsSettingsModal` so the user can configure Appearance, MTL Engines, MeCab Furigana, AI Quick Launch, etc.).
     - **CRITICAL Test-Isolation Safety:** Existing Live Tk test suites routinely pass an empty `{}` `CONFIG_PATH` and launch `MisoraApp(restore_session=False, show_splash=False)`. The auto-launch trigger MUST NOT block or pop up during automated tests or non-interactive startup (e.g., gate auto-launch behind interactive launch / `restore_session=True` / `not _test_bypass_dialogs`, and expose an explicit helper for testing the wizard deterministically!).

2. **`WISH-05` — Keyboard Arrow Navigation in `Opened Files` List:**
   - Currently, `self.txt_opened_files` (`ui/mixins/panels.py`) binds only `<Button-1>` and `<Button-3>` (unlike `self.txt_results`, which already supports keyboard stepping).
   - **Target Behavior:**
     - When `self.txt_opened_files` has focus, `<Up>` and `<Down>` (plus `<Home>` / `<End>` and `<Return>`) smoothly step through opened files, update visual highlight/scroll-into-view (`see(...)`), and switch the active opened file safely (reusing the exact same flush/guard contract as `_on_opened_files_click()`).
     - Must preserve `PanelsMixin` exact AST locks (`13` callables, `2` `tk.*Var`s — bind the widget in `panels.py` to host methods on `MisoraApp` in `misora.py`, matching `_on_opened_files_click`).

3. **`WISH-06` — Workspace Drag-and-Drop `.unity3d` Disambiguation & Dedicated `Import from .unity3d...`:**
   - Currently, dropping any `.unity3d` file anywhere onto Misora immediately opens/adds it as a new file in `Opened Files`, and there is no way to import/replace all dialogue blocks of the currently active story from another `.unity3d` bundle (e.g., importing an existing translated bundle onto a fresh updated CDN bundle, or transferring lines between two versions of an episode).
   - **Target Behavior:**
     - **Workspace Drag-and-Drop Disambiguation:**
       - Dropping a `.unity3d` onto the **left `Opened Files` / project dock** (or when no compatible active story is open, or when multiple files are dropped at once) preserves the existing **Open / Add file(s) to Project** behavior without annoying prompts.
       - Dropping a single `.unity3d` onto the **editor workspace area** (Dialogue / All Script / Raw area) while an active story/document is open presents a clear **disambiguation prompt**:
         1. **Replace all dialogue blocks in active file** (extracts boxes + Box 0 metadata from the dropped `.unity3d` and routes through Misora's preview, lock-protection, and 1-step Undo pipeline), OR
         2. **Open / Add file to Opened Files** (standard multi-file open), OR
         3. **Cancel**.
     - **Dedicated `File -> Import from .unity3d...` Menu Action:**
       - Placed right beside `Import Script (CSIF / Text)...` and `Import from XUAT...` in `File` menu (`ui/mixins/chrome.py`, preserving exact `16` callables / `16` `tk.*Var`s lock).
       - Opens a file picker filtered to `*.unity3d` / `*.asset`, loads the source bundle safely (disposing its temporary `UnityPy` `env` immediately in `finally:` — zero handle/memory leak!), converts/projects its dialogue boxes (+ Box 0 metadata if present) into the same preview, lock-skipping, and 1-step Undo pipeline.

---

## 2. Proposed Architecture & Module Boundaries

### 2.1 Component A — First-Run Setup Wizard & Unified GUI CDN Path (`WISH-04`)

1. **Pure-Python Config/Detection Helpers (`core/setup_wizard.py` — NEW, or extend `core/inject_workflow.py`):**
   - Pure stdlib (Rule 22 compliant: zero `tkinter`, zero `UnityPy`, zero `misora`).
   - `should_run_first_run_wizard(raw_config: Mapping[str, Any], *, config_existed: bool) -> bool`:
     - Returns `True` iff `setup_wizard_completed` is not `True` AND none of the core path keys (`project_folder`, `bepinex_project_folder`, `inject_destination_dir`, `story_workflow.cdn_root`, `glossary_v4.glossary_dir`) are already populated (so existing returning users upgrading from `v1.4.x` are NEVER interrupted by a surprise wizard on upgrade!).
   - `validate_cdn_folder(raw: Optional[Union[str, Path]]) -> Tuple[Optional[Path], str]`:
     - Validates absolute non-reparse directory (reusing `core/story_files.py:assert_no_reparse_in_path` / `validate_inject_destination_dir` conventions) and checks whether it looks like a Priconne CDN root (e.g., presence of `*assetmanifest*` or `storydata_*.unity3d` / `a/` subfolder) returning an advisory badge without blocking valid empty/new CDN folders.
   - `validate_glossary_folder(raw: Optional[Union[str, Path]])`:
     - Delegates to existing `core/glossary_v4/` catalogue loader/validator so the wizard shows immediate valid/invalid feedback (e.g., `"Valid Glossary v4 folder (N entries)"`).
2. **Synchronous Modal Setup Wizard (`ui/dialogs/setup_wizard.py` — NEW):**
   - Zero module-scope `import misora`, WCAG >= 4.5 Light/Dark palette, bottom action bar packed FIRST for 125% Windows DPI safety, `<Escape>` / `WM_DELETE_WINDOW` marks dismissal cleanly (with option to re-launch anytime from `Options -> Paths & Folders`).
   - **Page 1 — Core Paths:**
     - **Game Folder** (`Browse...`, live auto-detect readout of `RedirectedResources` & `XUAT en\Text`)
     - **CDN Folder** (`Browse...`, live advisory status matching `story_workflow.cdn_root`)
     - **Glossary Folder (v4)** (`Browse...`, live validation + toggle to enable/keep default off cleanly)
     - Actions: `Skip for Now` | `Next ->`
   - **Page 2 — Ready / Additional Settings:**
     - Concise summary of the 3 configured (or skipped) paths + auto-detected `RedirectedResources`.
     - Actions: `<- Back` | `Continue to Additional Settings...` (saves & opens `OptionsSettingsModal`) | **`Finish & Start Editing`** (primary `Pink.TButton`, saves & closes).
3. **GUI `Options -> Paths & Folders` Integration (`ui/dialogs/options_modal.py`):**
   - Keep exact 5 `CATEGORIES` (`test_pa02b_headless_contract.py` lock).
   - Add inline **`CDN FOLDER (STORY ASSETS)`** row in `_build_paths()` (right beside the Track 3 `INJECT DESTINATION` row, using the same safe `pack` layout) bound to `story_workflow.cdn_root` in `misora_config.json`, plus a small `[ Run Setup Wizard... ]` button to re-open the wizard anytime.
4. **Host Wiring (`misora.py`):**
   - Persist `setup_wizard_completed: bool` (additive config key, keeps `config_version: 4` backward compatible) and unify reading/writing `story_workflow["cdn_root"]` without clobbering other `story_workflow` keys (`story.bat` compatibility!).
   - Schedule first-run wizard via `self.after(150, self._maybe_open_first_run_wizard)` ONLY when interactive startup (`restore_session=True` and `not getattr(self, "_test_bypass_dialogs", False)` and `should_run_first_run_wizard(...)`).

### 2.2 Component B — `Opened Files` Keyboard Arrow Navigation (`WISH-05`)

1. **Bindings (`ui/mixins/panels.py` — 0 new callables / 0 new `tk.*Var`s):**
   - Right beside `self.txt_opened_files.bind("<Button-1>", self._on_opened_files_click)` and `<Button-3>`, add:
     - `self.txt_opened_files.bind("<Up>", lambda e: self._on_opened_files_step(-1))`
     - `self.txt_opened_files.bind("<Down>", lambda e: self._on_opened_files_step(1))`
     - `self.txt_opened_files.bind("<Home>", lambda e: self._on_opened_files_step(-10**9))`
     - `self.txt_opened_files.bind("<End>", lambda e: self._on_opened_files_step(10**9))`
     - `self.txt_opened_files.bind("<Return>", self._on_opened_files_activate)`
2. **Host Handlers (`misora.py`):**
   - `_on_opened_files_step(self, delta: int) -> str`:
     - Uses the exact ordered `self._opened_files_order` (or `_refresh_opened_files_list` line-to-path mapping), locates the current active file's index, clamps `new_idx = max(0, min(len(order) - 1, cur_idx + delta))`, opens/switches via `self.open_file(target_path)`, ensures `self.txt_opened_files.see(f"{line_no}.0")` and retains focus on `self.txt_opened_files` so repeated `<Up>`/`<Down>` presses glide seamlessly across files!
     - Always returns `"break"` so Tk's default `Text` cursor movement doesn't fight the selection.
   - `_on_opened_files_activate(self, _event: Optional[tk.Event] = None) -> str`:
     - Transfers focus cleanly from `txt_opened_files` into the active editor widget (`txt_dialogue` / All Script / Subtitle workspace) so pressing `<Enter>` after arrowing to a file lets the translator start typing immediately!

### 2.3 Component C — Workspace `.unity3d` Drop Disambiguation & `Import from .unity3d...` (`WISH-06`)

1. **Pure-Python Bundle-to-Blocks Import Extractor (`core/bundle_import.py` — NEW, or inside `core/bundle_io.py`):**
   - Pure-Python helper `extract_import_payload_from_bundle(bundle_path: Path) -> BundleImportPayload`:
     - Lazy-loads bundle via `load_bundle_story(bundle_path)` (or `load_bundle_lipsync(...)` / `load_subtitle_bundle(...)` if matching active doc type!) and **always calls `dispose_unity_env(env)` in `finally:`** so zero `UnityPy` handles stay open.
     - Produces clean structured blocks (and Box 0 metadata for `StoryDocument`) or serializes cleanly to lossless CSIF (`core.script_codec.serialize(doc, include_meta=doc.has_metadata())`) so it feeds straight into Misora's battle-tested `ScriptPastePreviewDialog` + `_show_paste_preview_and_apply()` pipeline (giving free box-by-box diff preview, lock skipping, Box 0 metadata support, `XU003` guard, and single atomic Undo!).
   - *Design point for Smart Agent to critique:* Feeding extracted `.unity3d` content into `_show_paste_preview_and_apply()` (or a thin wrapper reusing `ScriptPastePreviewDialog`) guarantees exact parity with `Import Script (CSIF / Text)...` and zero duplicated Undo/Lock/Metadata logic — verify whether multi-segment boxes or `LipSyncOthersDocument` need any special handling vs CSIF round-trip!
2. **Workspace vs Project-List Drop Zone Detection (`ui/mixins/shell_integration.py` + `misora.py`):**
   - **CRITICAL AST LOCK (`test_mod_11`):** `ShellIntegrationMixin` in `ui/mixins/shell_integration.py` is strictly locked to **27 callables** and **5 `tk.*Var`s**!
   - Inside existing `_setup_drag_and_drop()` (`WM_DROPFILES` handler): capture the drop point via `shell32.DragQueryPoint(hdrop, ctypes.byref(pt))` (client coordinates converted to screen coordinates via `user32.ClientToScreen`, or `winfo_pointerxy()` fallback) BEFORE calling `DragFinish(hdrop)`, and pass `(dropped, drop_screen_xy)` or store `self._last_drop_screen_xy = (sx, sy)` before scheduling `self.after(50, self._handle_dropped_paths, dropped)` — **adding 0 new callables and 0 new `tk.*Var`s to `ShellIntegrationMixin`**!
   - Inside `_handle_dropped_paths(self, paths)` (existing callable):
     - Determine if drop landed inside the editor workspace area (e.g., checking widget ancestry under `(sx, sy)` against `right_frame` / `gd_scroll_wrap` / `continuous_wrap` / `v_paned`, explicitly EXCLUDING `left_frame` / `txt_opened_files` / `left_rail`).
     - When ALL of these hold:
       - `len(paths) == 1` and `paths[0].suffix.lower() in (".unity3d", ".asset")`
       - Drop landed on the **editor workspace** (not `Opened Files` / `left_frame`)
       - An active compatible document is currently open (`self.current_doc is not None` and `not vars(self).get("subtitle_session")`, or matching subtitle bundle if in subtitle mode)
       - Dropped file is not literally the exact same file path? (Actually, even dropping another copy or any `.unity3d` onto the workspace should prompt cleanly!)
     - Delegate to host `self._prompt_and_handle_workspace_bundle_drop(paths[0])` in `misora.py`:
       - Shows a crisp 3-option modal prompt:
         - **Replace All Blocks in Current File** (imports text from dropped `.unity3d` into the active file via preview + lock protection + 1-step Undo)
         - **Open / Add File to Project** (opens the dropped `.unity3d` as a new file tab in `Opened Files`)
         - **Cancel**
3. **Explicit `File -> Import from .unity3d...` (`ui/mixins/chrome.py` + `misora.py`):**
   - In `ui/mixins/chrome.py` `_build_menu()` (0 new callables, 0 new `tk.*Var`s):
     - Add `file_menu.add_command(label="Import from .unity3d...", command=self.on_import_from_unity3d)` right after `Import Script (CSIF / Text)...` and `Import from XUAT...`.
   - In `misora.py`:
     - `on_import_from_unity3d(self, file_path: Optional[Union[str, Path]] = None, confirm: bool = True) -> bool`:
       - Guards: require active story/lipsync/subtitle document; if `file_path is None`, open `filedialog.askopenfilename(filetypes=[("Unity3D Bundle", "*.unity3d *.asset"), ("All Files", "*.*")])`.
       - Extracts import payload (safely disposing temp `UnityPy` `env` in `finally:`), detects type mismatch fail-closed (e.g., importing a `LipSyncOthers` bundle into an ADV `StoryDocument` or vice versa shows a clear error instead of corrupting), and routes into the preview + lock-safe + atomic-Undo apply flow!

---

## 3. Architecture & Mixin Locks to Preserve

- **`ChromeMixin` (`test_mod_06`):** Exact **16 callables**, exact **16 `tk.*Var`s**, zero module-scope `import misora`.
- **`PanelsMixin` (`test_mod_07`):** Exact **13 callables**, exact **2 `tk.*Var`s**, `btn_dash` unmapped.
- **`ShellIntegrationMixin` (`test_mod_11`):** Exact **27 callables**, exact **5 `tk.*Var`s**, zero module-scope `import misora`, zero `after_idle`/`after_cancel` violations.
- **`OptionsSettingsModal` (`test_pa02b_headless_contract`):** Exact **5 `CATEGORIES`** preserved.
- **`DEC-04` Icons:** Zero edits to `assets/icons/**`.
- **Rule 22:** `import core` loads neither `UnityPy` nor `tkinter`.
- **Hosted CI & Version:** Keep **43 suites** and `__version__ = "1.4.15.38"`.

---

## 4. Open Design Points & Risks for Senior Smart Agent to Audit, Critique & Expand

Please inspect the live local codebase (`main@417c40f0`) on these points, and push back or suggest cleaner alternatives wherever you see one:

1. **Existing `story_workflow` Config Schema (`WISH-04`):** Check exact keys in `misora_config.json["story_workflow"]` (`core/story_workflow.py`) so GUI `CDN Folder` in `Options -> Paths & Folders` and the Setup Wizard stay 100% interoperable with `story.bat` without dropping or clobbering any CLI fields.
2. **Existing `Glossary v4` Config Schema (`WISH-04`):** Check how `misora.py` / `ui/dialogs/options_modal.py` currently reads/saves Native Glossary v4 directory and toggle (`_commit_glossary_config`), and reuse that canonical path cleanly from the Setup Wizard.
3. **First-Run Wizard Trigger & Test Safety (`WISH-04`):** Verify every test fixture in `tests/` that constructs `MisoraApp` with an empty `{}` config so the Setup Wizard NEVER pops up unexpectedly during headless or Live Tk tests, while still firing reliably on a genuine fresh user install (including when `misora_config.json` does not exist yet on disk).
4. **Opened Files Ordering & Multi-Line Wrapping (`WISH-05`):** Inspect `_refresh_opened_files_list()` and `_on_opened_files_click()` in `misora.py` to see how line numbers map to `open_documents` paths (including any close `✕` marker, dirty `*`, or empty state) so `<Up>`/`<Down>`/`<Home>`/`<End>`/`<Return>` stay 100% in sync with mouse clicks.
5. **Drag-and-Drop Drop-Point Coordinate Accuracy (`WISH-06`):** Inspect `_setup_drag_and_drop()` and `_handle_dropped_paths()` in `ui/mixins/shell_integration.py` (including DPI scaling at 125% Windows scaling and fallback when `DragQueryPoint` vs `winfo_pointerxy()` is called on a `WM_DROPFILES` hook) to verify reliable discrimination between dropping onto the editor workspace vs `left_frame` (`Opened Files`) while keeping `ShellIntegrationMixin` strictly at `27` callables / `5` `tk.*Var`s.
6. **Exact Block Replacement Semantics for `.unity3d` Import (`WISH-06`):** Check how `ScriptPastePreviewDialog` / `_show_paste_preview_and_apply()` handles:
   - Exact box-count match vs box-count mismatch (e.g., source `.unity3d` has 59 boxes because of an inserted continuation box, target `.unity3d` has 58 boxes)
   - Multi-segment boxes (`len(box.segs) > 1`)
   - Locked boxes (`is_box_locked`), Box 0 metadata, and `LipSyncOthersDocument` / `SubtitleDocument` compatibility
   - Preserving target's original Japanese keys (`_original_jp_by_uid`, `DEC-19`) and audio/voice cues (never overwriting target's `voice_cue` or `cmd_id` staging commands!).
7. **Exact Existing Test & Contract Pin Inventory:** Verify whether any existing test asserts exact `file_menu` items, `txt_opened_files` bindings, `_handle_dropped_paths` signature, or `Options -> Paths & Folders` widget count.
