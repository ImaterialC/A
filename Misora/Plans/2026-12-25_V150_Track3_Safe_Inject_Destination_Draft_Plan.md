# Draft Implementation Plan — `v1.5.0` Track 3: Safe Inject Confirmation, Single vs All-Dirty Scope & Destination Inject (`RedirectedResources`)

- **Status:** Lead Web AI Draft (for Senior Smart Agent local codebase audit, critique, expansion, and finalization)
- **Target Repo & Verified Baseline:** `ImaterialC/Misora-Editor` @ `main` `5d6df2ad47b5ad4a0d073d7645da95850f5bd793` (post-Track 2 merge + N-4 `4b26e281`, `ai-slices` `3fc32803`)
- **Version & CI Policy (`DEC-01A` / `DEC-16`):** Keep internal `__version__ = "1.4.15.38"` during Track 3 (`v1.5.0` promotion happens only in the dedicated final release-cut PR after Tracks 1–5 pass). Keep Hosted CI pinned at **43 suites** (place new pure-Python headless tests inside existing registered suites to avoid governance pin churn).
- **Master Roadmap & Requirements Pointer:** `ImaterialC/A` `Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md` (`bea6dbf65dc2d1e537255afc18e1c130f876ddee`) — covers **`WISH-02`** & **`WISH-03`** and reconciles **`T-20`**, **`T-21`**, **`T-06`**, and the `RedirectedResources` slice of **`T-05`**.

---

## 1. Problem Statement & Observable Goals

Currently (`main@5d6df2ad`):
- `Ctrl+Shift+S` and the footer button `btn_save` (`Save File / Patch Bundle (Ctrl+Shift+S)`) call `MisoraApp.on_save()` directly:
  1. It writes **only the single active file in-place** with **no confirmation prompt** (unless an external disk conflict `DEC-18`/`DEC-21` is hit), leaving translators unsure whether `Ctrl+Shift+S` injects 1 file or all dirty opened files.
  2. There is **no batch Inject All** for multiple dirty opened files (`T-20`).
  3. There is **no Export / Inject to Destination** flow writing patched `.unity3d` bundles into the game's `RedirectedResources` directory without overwriting the opened raw CDN source file (`WISH-03`).

**Target Observable Behavior (`WISH-02` + `WISH-03`):**
1. **Primary Inject Flow (`Ctrl+Shift+S` & Footer Button `btn_save`):**
   - Opens a fast, clear **Inject Confirmation & Scope Dialog** (`<Return>` confirms, `<Escape>` cancels) before writing any file to disk.
   - Displays exact scope options:
     - **Current File** (active opened file — showing filename, dirty/clean state, and doc kind), OR
     - **All Dirty Opened Files (`N` dirty, `M` clean skipped)** — listing every dirty file to inject and clean files that will be skipped (`T-20`).
   - Displays exact destination options:
     - **Inject to Destination (`RedirectedResources` default)** — writes patched `.unity3d` bundle(s) to the configured/auto-detected `BepInEx\Translation\en\RedirectedResources` folder (or user-selected destination/subfolder, remembered separately from `.misora` project save dir per `T-06`), protecting opened CDN source bundles from accidental in-place mutation.
     - **Overwrite Opened Source File(s) In-Place** — explicit secondary option when the user intentionally wants to patch the opened file on disk.
   - Surfaces per-file target status before execution (`New file`, `Overwrites existing`, `Same as source (in-place)`, `Non-bundle text -> in-place`, or `Filename collision — blocked`).
2. **Clean Separation of In-Place Save (`on_save()`) vs Primary Inject (`on_inject()`):**
   - Keep `MisoraApp.on_save()` programmatic contract **100% intact** (returns strict `bool`, silent in-place save except on `DEC-18`/`DEC-21` conflicts) so all 21+ existing automated test suites and internal `close_file()`/`_on_app_exit()` flows continue working without regressions.
   - Expose **Save Source File In-Place** as a distinct menu command (`File -> Save Source File In-Place`, e.g., `Ctrl+Alt+S`) separate from primary **`File -> Inject to Game / Export...` (`Ctrl+Shift+S`)**.
   - Keep `Ctrl+S` strictly bound to `Save Project (.misora)` (`Q-02`).

---

## 2. Proposed Architecture & Module Boundaries

### 2.1 Pure-Python Inject Planner & Destination Resolver (`core/inject_workflow.py` — NEW)

Pure stdlib module (zero `tkinter`, zero `UnityPy`, zero `misora` — Rule 22 compliant; auto-indexed by `tools/generate_symbol_index.py`).

1. **Canonical `RedirectedResources` Resolution (`resolve_redirected_resources_dir`):**
   - Inspect candidate roots in explicit priority order:
     1. Explicit user-confirmed `inject_destination_dir` (if configured in `misora_config.json` and valid).
     2. Auto-derived from configured Game / Project folder (`folder_path_var` / `xuat_search_roots` / `story_workflow` game dir) covering all canonical layouts:
        - `<Root>\BepInEx\Translation\en\RedirectedResources`
        - `<Root>\src\BepInEx\Translation\en\RedirectedResources`
        - `<BepInEx>\Translation\en\RedirectedResources`
        - `<Translation>\en\RedirectedResources`
        - `<Translation\en>\RedirectedResources`
        - Direct `<...>\RedirectedResources` (or child subfolder inside `RedirectedResources`).
     3. Return typed `InjectDestinationInfo(path: Optional[Path], source: str, auto_detected: bool, exists: bool)` — never silently writing to an unconfirmed guessed directory if no Game Folder is configured (prompt user to Browse / choose destination in the dialog).
   - Reuse/align subfolder validation with `core/story_workflow.py:validate_output_subdir` if an optional relative subfolder inside `RedirectedResources` (e.g., `""` root vs `Auto/Misora`) is supported.

2. **Deterministic Pre-Flight Inject Plan (`InjectCandidate`, `InjectPlan`, `build_inject_plan`):**
   - Given open document descriptors, active file path, chosen scope (`"current"` | `"all_dirty"`), destination mode (`"destination"` | `"in_place"`), and `dest_dir`:
     - Partitions opened files into `targets` (to inject) and `skipped_clean` (clean opened files skipped under `"all_dirty"`).
     - Computes each target's resolved `dest_path`:
       - For bundle documents (`.unity3d` / `.asset`, including ADV, `LipSyncOthersData`, and Movie Subtitles): `dest_dir / source_path.name` in `"destination"` mode, or `source_path` in `"in_place"` mode.
       - For non-bundle plain text / `.v2.txt` documents: decide cleanly whether `"destination"` writes `dest_dir / source_path.name` or stays in-place / warns clearly (do NOT silently drop plain `.txt` files into `RedirectedResources/` where `PrincessRedirector` doesn't expect raw scripts!).
     - Detects `same_as_source` via canonical path comparison (`os.path.normcase(os.path.abspath(...))`).
     - Detects **destination filename collisions** (e.g., two different dirty source files with identical basenames both mapping to `dest_dir / storydata_5222000.unity3d`) and marks the plan **fail-closed / blocked** so the dialog refuses to execute until resolved.
     - Tags each target with `dest_exists` (`New` vs `Overwrite existing`) and `is_stale_diverged` (relevant when `same_as_source` is True).

### 2.2 Inject Confirmation & Scope Modal (`ui/dialogs/inject_dialog.py` — NEW, or inside `ui/dialogs/common.py`)

*Note for Smart Agent:* A dedicated small module `ui/dialogs/inject_dialog.py` (zero module-scope `import misora`, following `ui/dialogs/continuation_warning.py` pattern) avoids touching `ui/dialogs/common.py` (`test_mod_03` locks) and keeps dialog lifecycle clean.

- **Synchronous modal `InjectDialog(tk.Toplevel)` + `ask_inject_plan(...)`:**
  - `grab_set()` + `wait_window()`, WCAG >= 4.5 Light/Dark palette (`THEME_PRESETS`, `best_contrast_fg`), `<Escape>` / `WM_DELETE_WINDOW` cancel, DPI-safe computed geometry (no clipping at 125% DPI).
  - **Scope selector (radio buttons):**
    - `Current File: <filename>` *(default when only 0–1 dirty files exist, or if active file is the only dirty file)*
    - `All Dirty Opened Files (<N> dirty, <M> clean skipped)` *(enabled whenever `>= 1` dirty file exists; if `> 1` dirty files exist, consider defaulting or clearly highlighting count — Smart Agent to weigh best default!)*
  - **Destination selector:**
    - `Inject to Destination Folder` *(default when `RedirectedResources` is detected/configured; editable entry + `[ Browse... ]` + badge showing `Auto-detected RedirectedResources` / `Custom folder` / `Not configured — choose folder`)*
    - `Save / Overwrite Opened Source File(s) In-Place` *(explicit secondary radio with amber notice if source appears outside `RedirectedResources`)*
  - **Live File Preview List (`ttk.Treeview` or bounded scrollable text):**
    - Shows each target file, status (`Dirty` / `Clean`), doc type (`ADV` / `LipSync` / `Subtitle` / `Text`), and target outcome (`New in destination` / `Overwrites destination` / `In-place` / `COLLISION`).
    - Lists clean skipped files concisely underneath (reconciling `T-20`).
  - **Primary Confirm Button:** `Inject (<N> file(s))` (disabled if 0 targets, missing destination dir in destination mode, or collision present) + `Cancel`.

### 2.3 Host Execution Engine (`misora.py`)

1. **Unified Single-Entry Destination-Aware Writer (`_inject_document_entry(path, *, dest_path: Path, is_active: bool) -> Tuple[bool, str]`):**
   - Flushes active widget / Quick Edit / All Script cards before saving active doc.
   - Enforces **XU003 armed glossary guard** (`_guard_save_story_xu003` / `_guard_save_plain_text_xu003`) before touching disk!
   - **Branch A (`dest_path` == `source_path` — In-Place):**
     - Delegates directly to the existing battle-tested `on_save()` (if active) or `_save_document_entry(path)` (if inactive), preserving 100% of `DEC-18`, `DEC-21`, `.bak`, `XUAT sync`, `artificial_box_registry`, and checkpoint logic!
   - **Branch B (`dest_path` != `source_path` — Inject to Separate Destination):**
     - Creates `dest_path.parent` (`mkdir(parents=True, exist_ok=True)`).
     - If `dest_path` already exists on disk and `backup_dir` is set: creates collision-resistant backup (`make_collision_resistant_backup_path(dest_path, backup_dir, tag="bak")`) of the existing destination file before replacing.
     - Calls `_save_bundle_for_doc(env, obj, doc, dest_path, backup_dir=None, expected_source_sha256=None)` (or `save_subtitle_bundle` for Movie Subtitle session!) — preserving full `.tmp -> reopen -> verify -> os.replace` atomic write gates!
     - **Critical State Rules for Destination Inject (Must Verify Carefully):**
       - **Do NOT mutate `entry["source_fingerprint"]`** (the opened source file on disk did NOT change).
       - **Do NOT touch or overwrite `source_path`** (pristine CDN source stays untouched).
       - **Record Track 2A Artificial-Box Registry entry** keyed by the **written `dest_path`'s SHA-256** (`save_artificial_box_registry_entry(reg_path, compute_file_fingerprint(dest_path).sha256, doc, ...)`), so if the user later opens the injected `.unity3d` from `RedirectedResources`, `[Inserted]` artificial boxes remain recognized and deletable!
       - **Dirty state & undo checkpoint:** Clear dirty state (`entry["dirty"] = False`, `self.is_dirty = False` if active, `_record_saved_checkpoint(...)`, `undo_journal.mark_saved(...)`) so the user sees clean status after injecting and isn't forced to overwrite their raw CDN source on exit! *(Open point for Smart Agent to critique: verify interaction with `_on_app_exit()` and `close_file()` if user later makes another edit.)*
       - **XUAT sync (`var_sync_xuat`):** Run existing `_sync_modified_boxes_to_xuat()` cleanly per `DEC-19` without reverting the verified `.unity3d` destination write on secondary XUAT failure.
2. **Entry Points (`on_inject`, `on_inject_all`):**
   - `on_inject(self, *, default_scope: Optional[str] = None) -> bool`:
     - Handles Movie Subtitle mode (`subtitle_session`) cleanly too (either routing through the same destination inject dialog for the subtitle `.unity3d` or delegating cleanly — verify `ui/subtitle_editor.py` save hook!).
     - Flushes active edits, builds initial `InjectPlan`, opens `InjectDialog`, executes targets sequentially (fail-closed per file: records per-file success/error summary without aborting silently), refreshes UI/title/opened-files list, updates persisted `inject_destination_dir` if changed, and surfaces a crisp completion toast + status summary (e.g., `"Injected 3 file(s) to RedirectedResources (1 clean skipped)"`).
3. **Config Persistence (`misora_config.json`, `T-06`):**
   - Persist `inject_destination_dir` (separate from `.misora` project save dir `last_project_dir` / `folder_path_var`) and optional `inject_mode` (`"destination"` | `"in_place"`) in `_load_user_prefs()` / `_save_user_prefs()`.
   - Expose `Inject Destination (RedirectedResources)` inside `Options -> Paths & Folders` (`ui/dialogs/options_modal.py`, preserving exact 5 categories) with Auto-Detect and Browse.

### 2.4 Menu, Toolbar, Context Menu & Shortcuts (`ui/mixins/chrome.py`, `ui/mixins/shell_integration.py`, `misora.py`)

- **Preserve all mixin AST locks:**
  - `ChromeMixin` (`test_mod_06`): exact **16 callables**, exact **16 `tk.*Var`s**, zero module-scope `import misora`.
  - `PanelsMixin` (`test_mod_07`): exact **13 callables**, exact **2 `tk.*Var`s**.
  - `ShellIntegrationMixin` (`test_mod_11`): exact callable count lock (verify exact number on disk!).
- **Shortcut & Label Routing:**
  - `Ctrl+Shift+S` (`_on_misora_shortcut` + `_bind_shortcuts` — single-fire `"break"`): calls **`self.on_inject()`** (primary Inject action).
  - `Ctrl+Alt+S`: calls **`self.on_save()`** (explicit direct Save Source File In-Place).
  - `Ctrl+S`: stays **`self.on_save_project()`** (`Save Project (.misora)`).
  - `ui/mixins/chrome.py` `file_menu`:
    - `Inject to Game / Export...` (`Ctrl+Shift+S`, `self.on_inject`)
    - `Save Source File In-Place` (`Ctrl+Alt+S`, `self.on_save`)
  - `ui/mixins/chrome.py` `action_bar` `self.btn_save`:
    - Wide label: `" Inject... (Ctrl+Shift+S)"` (or `" Inject / Export... (Ctrl+Shift+S)"` — check `768px` width budget!)
    - Compact label: `"Inject"`
    - Command: `self.on_inject`
    - Tooltip (`DEC-03`, 350 ms): explains primary destination Inject (`RedirectedResources`) + single/all-dirty chooser, and mentions `Ctrl+Alt+S` for in-place save.
  - `ui/mixins/shell_integration.py` (`Opened Files` right-click menu):
    - `Inject File...` + `Save Source File In-Place (Ctrl+Alt+S)`.
- **Zero `assets/icons/**` edits (`DEC-04`):** Reuse existing `self.ico_save` icon on `btn_save`.

---

## 3. Open Design Points & Risks for Senior Smart Agent to Audit, Critique & Expand

Please verify these directly against local `D:\Misora-Editor` source and tests, and feel free to push back or propose a cleaner design on any item:

1. **Movie Subtitle & `LipSyncOthersData` Destination Inject:** Inspect `ui/subtitle_editor.py` and `misora.py:_save_bundle_for_doc()` to verify how destination inject works cleanly across all 3 bundle families (`StoryDocument`, `LipSyncOthersDocument`, `SubtitleDocument`) plus plain `.txt`/`.v2.txt` files.
2. **In-Memory `UnityPy` Env Mutation on Destination Write:** When `save_bundle_story(env, obj, doc, dest_path)` or `save_bundle_lipsync(...)` writes to `dest_path != source_path`, verify whether mutating `obj` inside `env` has any subtle side effect on subsequent saves, reloads, or `DEC-18` checks against `source_path`.
3. **Dirty State & Post-Inject UX:** Confirm whether clearing `is_dirty` after a verified Inject to `RedirectedResources` is the cleanest UX (preventing accidental CDN overwrite prompts on exit), and trace what happens if the user injects to `RedirectedResources`, makes another edit, and closes the file.
4. **Default Scope in `InjectDialog`:** When 1 dirty file is open vs when `>= 2` dirty files are open (or when active file is clean while other tabs are dirty), what should the dialog pre-select by default (`Current File` vs `All Dirty Opened Files`)?
5. **Plain-Text / `.v2.txt` Files Under Destination Mode:** When `All Dirty Opened Files` contains both `.unity3d` bundles and a plain `.txt`/`.v2.txt` script, should plain text files stay in-place (with clear indicator in the preview table) rather than being dropped into `RedirectedResources/`?
6. **Existing Test & Mixin Lock Inventory:** Audit verbatim every assertion in `tests/test_v15_s11b_scanner_save_preview.py`, `tests/test_stab_w2_03_t08b1_narrow_reachability.py`, `tests/test_pa01_layout_helpers.py`, `tests/test_pa01_layout_contract.py`, `tests/test_mod_06_*`, `tests/test_mod_11_*`, and `tests/test_pa02b_headless_contract.py` (`OptionsSettingsModal` locks) that touches `btn_save`, `Ctrl+Shift+S`, `file_menu`, or `Paths & Folders`.
7. **`T-05` / `T-06` / `T-20` / `T-21` Doc Reconciliation:** Identify exact doc updates needed in `docs/project/FEATURES.md`, `docs/specs/TECHNICAL_SPEC.md`, `docs/project/MILESTONES.md`, and `PROJECT_STATE.md` (and check whether `T-05` full path redesign should be partially satisfied here and finished in Track 4's Setup Wizard).
