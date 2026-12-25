# Implementation Plan — `v1.5.0` Track 3: Safe Inject Confirmation, Single vs All-Dirty Scope & Destination Inject (`RedirectedResources`)

- **Status:** Finalized Implementation Plan (Audited, Critiqued & Expanded against Local Codebase)
- **Target Repo & Verified Baseline:** `ImaterialC/Misora-Editor` @ `main` `5d6df2ad47b5ad4a0d073d7645da95850f5bd793` (clean working tree verified locally)
- **Internal Version & CI Governance (`DEC-01A` / `DEC-16`):** Keep `__version__ = "1.4.15.38"` during Track 3 (`v1.5.0` release cut occurs only after Tracks 1–5 pass). Keep Hosted CI pinned at **43 suites** (add new headless tests to existing registered CI suites rather than adding a 44th CI entry).
- **Audited Inputs:**
  - Lead Draft Plan: `ImaterialC/A` `Misora/Plans/2026-12-25_V150_Track3_Safe_Inject_Destination_Draft_Plan.md` (`744a3292`)
  - Master Roadmap & Ledger: `ImaterialC/A` `Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md` (`bea6dbf6`)
- **Requirements Covered:** **`WISH-02`**, **`WISH-03`**; reconciles **`T-20`**, **`T-21`**, **`T-06`**, and the `RedirectedResources` slice of **`T-05`** (leaving full path terminology/CDN/Glossary onboarding to Track 4 `WISH-04`).

---

## Goal Description

Currently (`main@5d6df2ad`), `Ctrl+Shift+S`, `File -> Save File / Patch Bundle`, the footer button `btn_save`, and the Movie Subtitle workspace `"Save bundle"` button all call `MisoraApp.on_save()` directly:
1. They silently overwrite **only the active opened file in-place** with no confirmation prompt (unless `DEC-18`/`DEC-21` disk conflict triggers), creating ambiguity over whether 1 file or all dirty opened files were written.
2. There is **no batch Inject All** for multiple dirty opened files (`T-20`).
3. There is **no Destination Inject** to write patched `.unity3d` bundles into the game's `RedirectedResources` folder without mutating opened raw CDN source files (`WISH-03`).
4. `.misora` project save/open (`on_save_project` / `on_open_project`) shares `last_opened_dir` with story file opening instead of remembering a dedicated workspace directory (`T-06`).

Track 3 introduces a clean, safe, fail-closed **Inject to Game / Export** primary workflow (`Ctrl+Shift+S`) backed by a pure-Python planner (`core/inject_workflow.py`) and synchronous modal (`ui/dialogs/inject_dialog.py`), while preserving 100% of `MisoraApp.on_save()`'s programmatic contract and binding explicit in-place source save to `Ctrl+Alt+S` (`File -> Save Source File In-Place`).

---

## User Review Required

> [!IMPORTANT]
> **Key Design Decisions & Refinements Over Lead Draft (`744a3292`)**
> 1. **No Mandatory Relative Subfolder (`output_subdir`) in Desktop Inject:** Unlike headless Story CLI (`core/story_workflow.py:90`, which forbids flat `.` so automated output stays under `Auto/Misora`), human desktop translators routinely inject directly into `RedirectedResources/` or into a chosen subfolder (e.g., `RedirectedResources\Manual`). Desktop Inject therefore uses a single browsable **Destination Folder** defaulting to detected `RedirectedResources` (supporting any subfolder the user picks, persisted in `inject_destination_dir`).
> 2. **Smart Safe Default Scope in `InjectDialog`:**
>    - If the **active file is dirty** (or 0 files are dirty): default to **`Current File`** (fast `Ctrl+Shift+S` + `<Return>` cannot accidentally ship half-finished sibling tabs), with an amber summary note when other dirty tabs exist (`"N other opened file(s) also have unsaved changes"`).
>    - If the **active file is clean** while **≥ 1 other opened file is dirty**: default to **`All Dirty Opened Files`** (so pressing `Ctrl+Shift+S` from a clean tab immediately selects the dirty work instead of re-exporting an unmodified file).
>    - `File -> Inject All Dirty Files...` opens the same dialog pre-selected to **`All Dirty Opened Files`**.
>    - **Clean active file export is allowed** under `Current File` in Destination mode (e.g. re-exporting an already-translated bundle to `RedirectedResources`), whereas `All Dirty Opened Files` strictly skips clean files and lists them as skipped (`T-20`).
> 3. **Non-Bundle Text / `.v2.txt` Protection Under Destination Mode:** Never drop raw `.txt` or `.v2.txt` scripts into `RedirectedResources/` (where `PrincessRedirector` only loads Unity bundles).
>    - In a mixed `All Dirty Opened Files` batch under Destination mode, `.unity3d` bundles (ADV, `LipSyncOthersData`, Movie `SubtitleData`) write to `dest_dir / source.name`, while `.txt` / `.v2.txt` files stay **in-place** with an explicit preview badge: `Text script -> In-place (not a .unity3d bundle)`.
>    - When all selected targets are non-bundle text files, the dialog automatically switches to In-Place mode and disables the `RedirectedResources` radio with a clear explanation.
> 4. **Post-Inject Dirty State & `T-06b` Boundary:** A verified Destination Inject clears `entry["dirty"]` / `self.is_dirty`, records the saved checkpoint, calls `undo_journal.mark_saved(...)`, and calls `sub.mark_saved()` (subtitles) so closing/exiting does **not** prompt the user to overwrite their raw CDN source file. `close_file()` and `_on_app_exit()` remain intentionally untouched in Track 3 (deferred under `T-06b`).
> 5. **Explicit Label & Shortcut Changes (`T-21` + `WISH-03`):**
>    - `Ctrl+Shift+S`: **`Inject to Game / Export...`** (`self.on_inject`) — primary footer button wide label `" Inject / Export... (Ctrl+Shift+S)"` (34 chars, shorter than previous 40 chars -> safe at `768x720`), compact label `"Inject"` (6 chars, shorter than `"Save / Patch"` -> safe at `620x560`).
>    - `Ctrl+Alt+S`: **`Save Source File In-Place`** (`self.on_save`) — direct in-place source save (also enabled when Movie Subtitle workspace is active).
>    - `Ctrl+S`: **`Save Project (.misora)`** (`self.on_save_project`) — unchanged (`Q-02`), now remembers separate `last_project_dir` (`T-06`).
>    - Movie Subtitle workspace top button (`ui/subtitle_editor.py:70`): `"Save bundle"` -> `"Inject..."` wired to `app.on_inject`.

> [!WARNING]
> **6 Concrete Codebase Traps Discovered During Local Audit (All Addressed in This Plan)**
> 1. **`LipSyncOthersDocument` & `SubtitleDocument` `mark_saved_baseline` + `verify_raw_noop` (`core/lipsync_others.py:678`, `core/subtitle_io.py:282`):** Both writers mutate `mb_obj` inside `env` AND call `doc.mark_saved_baseline(patched)`. On Destination Inject (`dest_path != source_path`), we **must** pass `expected_source_sha256=None` (so `dest_path` is never compared against `source_path`'s SHA-256) and **must NOT overwrite `entry["source_fingerprint"]`** or clear `entry["stale_disk_diverged"]` (both track `source_path` on disk for `DEC-18`/`DEC-21` in-place saves). Keeping `mark_saved_baseline` keeps `doc._raw_typetree` aligned with the mutated `mb_obj` in `env` so a subsequent re-inject or in-place save passes `verify_raw_noop=True` cleanly; meanwhile `SubtitleSession.original` stays untouched so the Subtitle `"Modified"` filter remains accurate while `self.saved` resets cleanly.
> 2. **Pre-Existing Gap in `_save_document_entry()` (`misora.py:10845`):** Currently, only active `on_save()` persists Track 2A's artificial-box registry (`save_artificial_box_registry_entry`); inactive saves in `_save_document_entry()` skip it. Track 3 fixes this for **both** in-place `_save_document_entry()` and separate-destination `_inject_document_entry()`, keying Destination Inject entries by `compute_file_fingerprint(dest_path).sha256` so reopening an injected bundle from `RedirectedResources` restores `[Inserted]` tags.
> 3. **Subtitle Mode Shortcut Swallow (`misora.py:4249-4251`):** `_on_misora_shortcut()` has `if vars(self).get("subtitle_session") and is_ctrl: if is_alt ...: return None`. Without exempting `key_lower == "s"` (when `not is_shift`), `Ctrl+Alt+S` would bypass `_on_misora_shortcut` in subtitle mode. We explicitly exempt `Ctrl+Alt+S` in `_on_misora_shortcut` (returning `"break"`) and bind `<Control-Alt-s>` / `<Control-Alt-S>` in `_bind_shortcuts`.
> 4. **Subtitle Workspace `"Save bundle"` Button (`ui/subtitle_editor.py:70`):** Missed in the Lead draft; wired directly to `app.on_save`. Updating to `app.on_inject` unifies all 3 bundle families (`StoryDocument`, `LipSyncOthersDocument`, `SubtitleDocument`) under the same confirmation & destination flow.
> 5. **`ShellIntegrationMixin` 5-`tk.*Var` & 27-Callable AST Lock (`tests/test_mod_11_ui_mixins_shell_integration_extract.py:153,329`):** `shell_integration.py` is strictly locked to **27 callables** and **5 `tk.*Var` calls**! Therefore, the new **Inject Destination (`RedirectedResources`)** settings UI MUST live inside `OptionsSettingsModal._build_paths()` (`ui/dialogs/options_modal.py`, which has no `tk.*Var` count lock) rather than adding `tk.*Var`s to `on_open_paths_dialog()` in `shell_integration.py`.
> 6. **Duplicate & Incomplete `RedirectedResources` Detection (`ui/mixins/shell_integration.py:748`):** Existing `on_open_redirected_resources_folder()` misses `src/BepInEx/Translation/en/RedirectedResources` (used by `core/story_workflow.py` and `misora.py:_resolve_xuat_text_root`) and direct `RedirectedResources` roots. Making `core/inject_workflow.py:resolve_redirected_resources_dir()` the single canonical resolver fixes both `Open Redirected Resources Folder` and Track 3 Inject simultaneously.

---

## Open Questions

No blocking ambiguities remain if the defaults in **User Review Required** above are approved. Two minor optional UX preferences to confirm before coding:
1. **Menu & Button Copy Confirmation:** Confirm the exact UI strings below (all verified to satisfy narrow `768x720` / `620x560` width budgets and `T-21`):
   - Footer `btn_save`: wide `" Inject / Export... (Ctrl+Shift+S)"`, compact `"Inject"`
   - `File` menu: `"Inject to Game / Export..."` (`Ctrl+Shift+S`), `"Inject All Dirty Files..."`, `"Save Source File In-Place"` (`Ctrl+Alt+S`)
   - Subtitle workspace button: `"Inject..."`
2. **Destination Overwrite Backup Policy:** When Injecting to `RedirectedResources` and `dest_path` already exists on disk, confirm creating a collision-resistant `.bak` in `self._get_backup_dir()` before `os.replace` (consistent with Misora's existing in-place backup contract). Recommended: **Yes (enabled whenever `backup_dir` is available)**.

---

## Architecture Overview

```mermaid
flowchart TD
    Trigger["Trigger: Ctrl+Shift+S / Footer btn_save / File menu / Subtitle 'Inject...' / Opened Files Context Menu"]
    Flush["1. Flush active editor widget & Quick Edit / Subtitle pending edits"]
    Resolve["2. core/inject_workflow.py: resolve_redirected_resources_dir()\n(explicit inject_destination_dir -> project_folder / story_workflow / xuat_roots)"]
    Plan["3. core/inject_workflow.py: build_inject_plan()\n(partition targets & skipped_clean, detect collisions, same_as_source, non-bundle -> in-place)"]
    Modal["4. ui/dialogs/inject_dialog.py: ask_inject_plan()\n(Scope: Current vs All Dirty | Dest: RedirectedResources vs In-Place | Live Preview Table)"]
    Exec["5. Host sequential execution: _inject_document_entry() per target"]
    BranchA["Branch A: dest_path == source_path (In-Place)\n-> on_save() (active) / _save_document_entry() (inactive)\nPreserves 100% DEC-18, DEC-21, .bak, XU003, registry, XUAT sync"]
    BranchB["Branch B: dest_path != source_path (Destination Inject)\n-> XU003 guard -> reparse guard -> dest .bak if exists\n-> _save_bundle_for_doc(expected_source_sha256=None)\n-> registry keyed by dest SHA-256 (keep source_fingerprint untouched)\n-> mark clean/checkpoint/undo/subtitle.mark_saved -> DEC-19 XUAT sync"]
    Summary["6. Persist inject_destination_dir / inject_mode if changed\nRefresh UI/title/Opened Files + crisp toast & status summary"]

    Trigger --> Flush --> Resolve --> Plan --> Modal
    Modal -- Cancel --> Stop["Return False (zero disk writes)"]
    Modal -- Confirm --> Exec
    Exec -- "same_as_source or non-bundle" --> BranchA --> Summary
    Exec -- "bundle to separate dest_dir" --> BranchB --> Summary
```

---

## Proposed Changes

### Component 1 — Pure-Python Inject Planner & Canonical `RedirectedResources` Resolver

#### [NEW] `core/inject_workflow.py`

Pure stdlib module (zero `tkinter`, zero `UnityPy`, zero `misora`; imports only stdlib + `core.story_files.assert_no_reparse_in_path` / `StoryError`). Automatically indexed by `tools/generate_symbol_index.py`.

**Data Models:**
```python
@dataclass(frozen=True)
class InjectDestinationInfo:
    path: Optional[Path]
    source: str            # "configured" | "game_folder" | "story_workflow" | "xuat_root" | "unset"
    auto_detected: bool
    exists: bool

@dataclass(frozen=True)
class OpenDocDescriptor:
    path: Path             # Canonical source Path
    is_bundle: bool        # True for ADV / LipSyncOthers / Movie Subtitle .unity3d bundles
    doc_kind: str          # "story" | "lipsync_others" | "movie_subtitle" | "v2_text" | "plain_text"
    is_dirty: bool
    is_active: bool
    stale_disk_diverged: bool = False

@dataclass(frozen=True)
class InjectTarget:
    source_path: Path
    dest_path: Optional[Path]     # None only when destination mode is selected with no valid dest_dir
    is_bundle: bool
    doc_kind: str
    is_dirty: bool
    is_active: bool
    same_as_source: bool
    forced_in_place: bool         # True when non-bundle .txt/.v2.txt stays in-place under destination mode
    dest_exists: bool
    collision: bool               # True if >=2 targets resolve to the same normalized dest_path
    stale_disk_diverged: bool
    status_label: str             # "New in destination" | "Overwrites destination" | "In-place" | "Text -> In-place" | "COLLISION (blocked)" | "No destination folder"

@dataclass(frozen=True)
class InjectPlan:
    scope: str                                # "current" | "all_dirty"
    mode: str                                 # "destination" | "in_place"
    dest_dir: Optional[Path]
    targets: Tuple[InjectTarget, ...]
    skipped_clean: Tuple[OpenDocDescriptor, ...]
    collisions: Tuple[Tuple[Path, Tuple[Path, ...]], ...]
    blocking_reason: Optional[str]            # None when ready to execute
    other_dirty_count: int                    # Dirty opened files outside current targets (for UX notice)

    @property
    def can_execute(self) -> bool:
        return self.blocking_reason is None and len(self.targets) > 0
```

**Core Functions:**
1. `canonical_path_key(path: Union[str, Path]) -> str`:
   - Uses `os.path.normcase(os.path.abspath(str(path)))` (safe on Windows case-insensitive paths and non-existent target files).
2. `validate_inject_destination_dir(raw: Union[str, Path, None]) -> Tuple[Optional[Path], Optional[str]]`:
   - Rejects empty strings, NUL bytes, relative paths (must be absolute), UNC/device paths on Windows (`\\...`), existing regular files (must not be a file), and symlink/reparse ancestors via `assert_no_reparse_in_path(abs_path, must_exist=False)`.
   - Returns `(Path, None)` on valid directory (existing or creatable) or `(None, error_message)` on invalid input.
3. `resolve_redirected_resources_dir(*, configured_dest: Optional[Path] = None, project_folder: Optional[Path] = None, story_workflow_translation_root: Optional[Path] = None, xuat_search_roots: Sequence[Path] = ()) -> InjectDestinationInfo`:
   - Priority 1: `configured_dest` (when non-empty and valid via `validate_inject_destination_dir`). Returns `source="configured"`, `auto_detected=False`, `exists=p.is_dir()`.
   - Priority 2: Derive from `project_folder` (and fallback `story_workflow_translation_root`, then `xuat_search_roots`):
     For each candidate root `r`:
     - If `r.name.casefold() == "redirectedresources"` or any ancestor in `(r, *r.parents)` has name `"redirectedresources"` and `r.is_dir()`: return `r`.
     - Check existing directories in strict order:
       1. `r / "RedirectedResources"`
       2. `r / "src" / "BepInEx" / "Translation" / "en" / "RedirectedResources"`
       3. `r / "BepInEx" / "Translation" / "en" / "RedirectedResources"`
       4. `r / "Translation" / "en" / "RedirectedResources"`
       5. `r / "en" / "RedirectedResources"`
       6. `r.parent / "RedirectedResources"` (handles `project_folder == .../Translation/en/Text`)
       7. `r / "UserData" / "RedirectedResources"` (MelonLoader)
       8. `r / "Mods" / "RedirectedResources"`
   - Priority 3: If nothing exists on disk, return `InjectDestinationInfo(path=None, source="unset", auto_detected=False, exists=False)`. Never guess an unconfirmed path!
4. `resolve_default_inject_scope(docs: Sequence[OpenDocDescriptor], *, requested_scope: Optional[str] = None) -> str`:
   - If `requested_scope in ("current", "all_dirty")`: return `requested_scope` (falling back to `"current"` if `"all_dirty"` is requested with 0 dirty files).
   - Otherwise: find active doc; if active doc exists and `not active.is_dirty` and any doc is dirty -> return `"all_dirty"`; else return `"current"`.
5. `build_inject_plan(docs: Sequence[OpenDocDescriptor], *, scope: str, mode: str, dest_dir: Optional[Union[str, Path]]) -> InjectPlan`:
   - Partitions `docs` into selected raw targets + `skipped_clean`:
     - `scope == "current"`: active doc only (if present); `skipped_clean = ()`; `other_dirty_count = count(d for d in docs if d.is_dirty and not d.is_active)`.
     - `scope == "all_dirty"`: all `d` with `d.is_dirty`; `skipped_clean = tuple(d for d in docs if not d.is_dirty)`; `other_dirty_count = 0`.
   - Validates `dest_dir` when `mode == "destination"` and at least one selected target is a bundle (`any(d.is_bundle for d in selected)`).
   - Maps each selected target:
     - If `mode == "in_place"` -> `dest_path = d.path`, `same_as_source = True`, `forced_in_place = False`.
     - If `mode == "destination"` and `not d.is_bundle` -> `dest_path = d.path`, `same_as_source = True`, `forced_in_place = True` (never drops `.txt`/`.v2.txt` into `RedirectedResources/`!).
     - If `mode == "destination"` and `d.is_bundle` -> if `valid_dest_dir` is present, `dest_path = valid_dest_dir / d.path.name`, `same_as_source = (canonical_path_key(dest_path) == canonical_path_key(d.path))`, `forced_in_place = False`; else `dest_path = None`.
   - Detects collisions across all targets sharing the same `canonical_path_key(dest_path)` when `dest_path is not None` and `len(group) > 1`.
   - Computes fail-closed `blocking_reason`:
     - `"No files selected to inject."` if `not selected` (e.g., `all_dirty` with 0 dirty files)
     - `dest_error` if `mode == "destination"` and any bundle target lacks a valid `dest_dir`
     - `"Filename collision detected in destination folder: ..."` if `collisions` is non-empty.
   - Detects `is_path_inside_redirected_resources(path: Path) -> bool` helper so the UI can show a subtle amber notice when overwriting a bundle in-place that lives *outside* `RedirectedResources` (e.g., raw CDN directory).

---

### Component 2 — Synchronous Inject Confirmation & Scope Modal

#### [NEW] `ui/dialogs/inject_dialog.py`

Standalone UI module (zero module-scope `import misora`, uses `ui.theme_utils.best_contrast_fg` and `ui.dialogs.common.safe_grab_release` / `ui.geometry` helpers).

**Public API:**
- `class InjectDialog(tk.Toplevel)`
- `def ask_inject_plan(parent, *, docs, initial_scope, initial_mode, dest_info, theme) -> Optional[InjectPlan]`

**UI Structure & Ergonomics (125% Windows DPI Safe):**
- Window title: `"Inject to Game / Export"`
- Dynamic geometry (`width = min(760, max(620, ...))`, `height = min(560, max(440, ...))`), centered over `parent` via work-area-clamped placement, resizable with `minsize(580, 400)`.
- Bottom action bar packed FIRST (`side="bottom"`, never clipped at 125% DPI):
  - Right-aligned `Cancel` (`<Escape>` / `WM_DELETE_WINDOW`) and primary `Pink.TButton` **`Inject (<N> file(s))`** (`<Return>` when enabled).
  - Left-aligned concise validation/warning label (red on collision or missing destination; amber when in-place overwriting bundles outside `RedirectedResources` or when other dirty tabs exist under `Current File`).
- **Section 1 — Scope (Radiobuttons):**
  - `Current File: <active.name> (<Dirty|Clean> · <Kind>)`
  - `All Dirty Opened Files (<N> dirty, <M> clean skipped)` (disabled if `dirty_count == 0`, with clear label `"All Dirty Opened Files (0 dirty)"`).
- **Section 2 — Destination (Radiobuttons + Folder Row):**
  - `Inject to Destination Folder (RedirectedResources default)`
    - Inline `ttk.Entry` (live-validated on edit) + `[ Auto-Detect ]` (enabled when auto-detected `RedirectedResources` differs from current entry) + `[ Browse... ]` (`filedialog.askdirectory`).
    - Small status badge underneath: `Auto-detected RedirectedResources` / `Custom folder (will be created)` / `Configured folder` / `Not configured — choose a folder`.
    - Auto-disabled with info text when all selected targets are non-bundle `.txt`/`.v2.txt` scripts.
  - `Overwrite Opened Source File(s) In-Place`
    - Secondary explicit option; shows amber note `"Source file(s) outside RedirectedResources will be overwritten in-place"` whenever any target bundle is outside `RedirectedResources`.
- **Section 3 — Live Target Preview (`ttk.Treeview` + vertical scrollbar):**
  - Columns: `File`, `Type` (`ADV` / `LipSync` / `Subtitle` / `V2 Script` / `Text`), `State` (`Dirty` / `Clean`), `Action / Target` (`New in destination`, `Overwrites destination`, `In-place`, `Text -> In-place`, `COLLISION — blocked`).
  - Concise collapsible/compact footer line beneath tree when `skipped_clean` is non-empty:
    `"Skipped clean file(s) (<M>): file1.unity3d, file2.unity3d..."` (truncated cleanly with full tooltip or bounded text).
- **Keyboard & Grab Safety:**
  - `transient(parent)`, `grab_set()`, restores previous grab cleanly via `safe_grab_release`, `<Escape>` cancels, `<Return>` triggers confirm ONLY when `self._plan.can_execute` and focus is not on `Browse`/`Cancel`.
  - WCAG >= 4.5 contrast across Light & Dark themes (`best_contrast_fg`).

---

### Component 3 — Host Execution Engine, Shortcuts & Config Persistence

#### [MODIFY] `misora.py`

1. **Imports & Re-exports:**
   - Import from `core.inject_workflow`: `InjectDestinationInfo`, `InjectPlan`, `InjectTarget`, `OpenDocDescriptor`, `build_inject_plan`, `is_path_inside_redirected_resources`, `resolve_default_inject_scope`, `resolve_redirected_resources_dir`, `validate_inject_destination_dir`.
   - Import from `ui.dialogs.inject_dialog`: `InjectDialog`, `ask_inject_plan`.
2. **State Attributes (in `__init__`):**
   - `self.inject_destination_dir: Optional[Path] = None`
   - `self.inject_mode: str = "destination"` (`"destination"` | `"in_place"`)
   - `self.last_project_dir: Optional[Path] = None` (`T-06`)
3. **Config Persistence (`_load_user_prefs` & `_save_user_prefs`):**
   - Load additive keys (keeping `config_version: 4`, 100% backward-compatible):
     - `"inject_destination_dir"` -> `self.inject_destination_dir` (via `_load_path`)
     - `"inject_mode"` -> validated in `{"destination", "in_place"}`, default `"destination"`
     - `"last_project_dir"` -> `self.last_project_dir` (via `_load_path`)
   - Persist all three keys in `_save_user_prefs()` payload.
4. **Separate `.misora` Project Directory (`T-06`, `on_save_project` / `save_project` / `on_open_project`):**
   - `on_save_project`: `init_dir` prefers `cur_ws.parent` -> `self.last_project_dir` (if exists) -> `self.last_opened_dir` (if exists).
   - `save_project`: on success, sets `self.last_project_dir = ws_path.parent` (does NOT overwrite `self.last_opened_dir`!). Updates status/toast text to preserve `"not yet written to bundle/XUAT"` and `"Ctrl+Shift+S"` (preserving `test_v15_s11b` assertion!).
   - `on_open_project`: `init_dir` prefers `self.last_project_dir` (if exists) -> `self.last_opened_dir` (if exists); `open_project()` records `self.last_project_dir = ws_path.parent` on successful open.
5. **Fix Pre-Existing Track 2A Gap in `_save_document_entry()` (`misora.py:10845`):**
   - After successful inactive bundle save (`isinstance(doc, StoryDocument)`) and inactive v2 save (`isinstance(doc, StoryDocument)`), persist `save_artificial_box_registry_entry(self._get_artificial_box_registry_path(), saved_sha, doc, source_path=str(cur_p), is_bundle=...)` matching `on_save()`.
6. **New Host Helper: `_resolve_inject_destination_info(self) -> InjectDestinationInfo`:**
   - Gathers `configured_dest=getattr(self, "inject_destination_dir", None)`, `project_folder=getattr(self, "project_folder", None) or getattr(self, "bepinex_project_folder", None)`, `story_workflow_translation_root` (from `self._story_workflow_config.get("translation_root")`), and `xuat_search_roots=getattr(self, "xuat_search_roots", ())`, and delegates to `resolve_redirected_resources_dir(...)`.
7. **New Host Helper: `_collect_open_doc_descriptors(self, *, preferred_active: Optional[Path] = None) -> List[OpenDocDescriptor]`:**
   - Builds deterministic `OpenDocDescriptor` list from `self.open_documents` (plus `self.current_file_path` fallback if an active file isn't cached in `open_documents`).
   - Correctly classifies `doc_kind`:
     - `entry.get("subtitle")` -> `"movie_subtitle"`, `is_bundle=True`
     - `self._is_lipsync_doc(doc)` -> `"lipsync_others"`, `is_bundle=True`
     - `entry.get("is_bundle")` -> `"story"`, `is_bundle=True`
     - `doc is not None` -> `"v2_text"`, `is_bundle=False`
     - `else` -> `"plain_text"`, `is_bundle=False`
   - Derives `is_dirty` accurately from `(is_active and self.is_dirty) or bool(entry.get("dirty", False))`.
8. **New Host Execution Kernel: `_inject_document_entry(self, path: Union[str, Path], *, dest_path: Path, is_active: bool) -> Tuple[bool, str]`:**
   - **Branch A (`canonical_path_key(dest_path) == canonical_path_key(cur_p)` — In-Place):**
     - If `is_active`: returns `(self.on_save(), "")` (or error string on False).
     - Else: returns `(self._save_document_entry(cur_p), "")`.
     - Zero duplication — preserves 100% of `DEC-18`, `DEC-21`, `.bak`, `XU003`, registry, and `DEC-19` XUAT sync!
   - **Branch B (`canonical_path_key(dest_path) != canonical_path_key(cur_p)` — Separate Destination Bundle Inject):**
     1. Look up `entry = self.open_documents.get(matched_k)`; for `is_active`, commit active widget/box0/speaker/continuous/subtitle edits into `doc` (reusing a small shared helper `_sync_active_doc_from_widgets()` factored cleanly out of `on_save()` or flushing before plan build!).
     2. Validate `dest_path.parent` via `validate_inject_destination_dir(dest_path.parent)` (fail-closed reparse/symlink check!).
     3. Enforce `XU003` armed glossary guard: `self._guard_save_story_xu003(doc, cur_p)` (handles ADV, LipSyncOthers, and Movie Subtitle `doc_kind == "movie_subtitle"`!).
     4. Create `dest_path.parent.mkdir(parents=True, exist_ok=True)`.
     5. If `dest_path.is_file()` and `backup_dir`: create collision-resistant backup `make_collision_resistant_backup_path(dest_path, backup_dir, tag="bak")` via `shutil.copy2(dest_path, bak_path)`.
     6. Call `written_size = self._save_bundle_for_doc(env, obj, doc, dest_path, backup_dir=None, expected_source_sha256=None)` — full `.tmp -> reopen -> verify -> os.replace` atomic write across `StoryDocument`, `LipSyncOthersDocument`, and `SubtitleDocument`!
     7. **Preserve `entry["source_fingerprint"]` and `entry["stale_disk_diverged"]` untouched** (source file on disk was NOT modified!). Store `entry["last_injected_path"] = dest_path`.
     8. **Persist Track 2A Artificial-Box Registry** for `StoryDocument`: compute `dest_sha = compute_file_fingerprint(dest_path).sha256` and call `save_artificial_box_registry_entry(self._get_artificial_box_registry_path(), dest_sha, doc, source_path=str(dest_path), is_bundle=True)` (non-fatal warning on IO error, matching `on_save`).
     9. **Reset dirty/checkpoint/undo cleanly:**
        - `entry["dirty"] = False`
        - If `is_active`: `self.is_dirty = False`
        - `self._record_saved_checkpoint(cur_p, doc, "")`
        - `self.undo_journal.mark_saved(str(cur_p))`
        - If `sub` (`SubtitleSession`): `sub.mark_saved()`
     10. **Run `DEC-19` XUAT Sync** (when `self.var_sync_xuat.get() and self.xuat_search_roots` and `not sub` and `doc` has boxes): exact same `_sync_modified_boxes_to_xuat` + `_clearable_xuat_sets` contract as `on_save()`/`_save_document_entry()` — secondary XUAT failure logs warning, retains failed UIDs, and does NOT fail the verified bundle inject!
     11. Return `(True, f"Injected {dest_path.name} ({written_size / 1024:.1f} KB)")`.
9. **New Host Entry Points: `on_inject(self, *, default_scope: Optional[str] = None, target_path: Optional[Path] = None) -> bool` & `on_inject_all(self) -> bool`:**
   - Guard: if no open documents and no `self.current_file_path`, show `"Nothing to Inject"` info dialog and return `False`.
   - Call `if not self._flush_active_widget(): return False` and `self._save_active_document_state()` so `open_documents` dirty flags and `modified_box_uids` are 100% up-to-date before the dialog opens!
   - Collect `docs = self._collect_open_doc_descriptors(preferred_active=target_path)`.
   - Resolve `dest_info = self._resolve_inject_destination_info()`.
   - Compute `initial_scope = resolve_default_inject_scope(docs, requested_scope=default_scope)` and `initial_mode = self.inject_mode if any(d.is_bundle for d in docs) else "in_place"`.
   - Show `plan = ask_inject_plan(self, docs=docs, initial_scope=initial_scope, initial_mode=initial_mode, dest_info=dest_info, theme=self.theme)`.
   - If `plan is None or not plan.can_execute`: return `False`.
   - Persist preference updates when user explicitly changed destination or mode:
     - If `plan.mode == "destination"` and `plan.dest_dir is not None`:
       - If user picked a folder different from the auto-detected `dest_info.path` (or `dest_info.source == "unset"`), store `self.inject_destination_dir = plan.dest_dir`.
       - Store `self.inject_mode = "destination"` (only if at least one bundle was targeted).
     - Else if `plan.mode == "in_place"` and any target was a bundle:
       - Store `self.inject_mode = "in_place"`.
     - Call `self._save_user_prefs(silent=True)` if preferences changed.
   - Execute `plan.targets` sequentially; collect `(succeeded, failed)` lists (do NOT abort remaining files silently on a single file error; surface a clear summary if any file failed, and refresh `_dirty_state_changed()` / `_refresh_opened_files_list()` / `_subtitle_workspace.refresh()` if active).
   - Surface crisp status + toast summary, e.g.:
     - Single destination inject: `"[INJECTED] storydata_1001.unity3d -> RedirectedResources"`
     - Batch destination inject: `"[INJECTED] 3 file(s) -> RedirectedResources (2 clean skipped)"`
     - Partial failure: `messagebox.showwarning("Inject Completed with Errors", ...)` + error status.
   - Return `len(succeeded) > 0 and len(failed) == 0`.
10. **Shortcut Routing (`_on_misora_shortcut` & `_bind_shortcuts`):**
    - In `_on_misora_shortcut`:
      - Line 4249 subtitle guard: exempt `is_alt and not is_shift and key_lower == "s"` so `Ctrl+Alt+S` works cleanly in Movie Subtitle mode too!
      - In `if is_ctrl and is_alt: if not is_shift:` add `elif key_lower == "s": self.on_save(); return "break"`.
      - In `if is_ctrl and not is_alt: else: # is_shift`: change `if key_lower == "s": self.on_inject(); return "break"`.
    - In `_bind_shortcuts`:
      - `<Control-Shift-S>` / `<Control-Shift-s>` -> `lambda e: (self.on_inject(), "break")[1]`
      - `<Control-Alt-s>` / `<Control-Alt-S>` -> `lambda e: (self.on_save(), "break")[1]`
      - Keep `<Control-s>` -> `lambda e: self.on_save_project()` untouched.

---

### Component 4 — Chrome, Layout, Context Menu, Subtitle Button & Options UI

#### [MODIFY] `ui/mixins/chrome.py`
*(Preserve exact 16 callables and exact 16 `tk.*Var`s — zero `test_mod_06` churn!)*
- `file_menu` (lines 257-260):
  ```python
  file_menu.add_command(label="Inject to Game / Export...", command=self.on_inject, accelerator="Ctrl+Shift+S")
  file_menu.add_command(label="Inject All Dirty Files...", command=self.on_inject_all)
  file_menu.add_command(label="Save Source File In-Place", command=self.on_save, accelerator="Ctrl+Alt+S")
  file_menu.add_command(label="Reload Current File", command=self.on_reload, accelerator="F5")
  ```
- Footer `self.btn_save` (lines 667-674):
  ```python
  self.btn_save = ttk.Button(
      action_bar,
      text=" Inject / Export... (Ctrl+Shift+S)",
      image=self.ico_save,
      compound="left",
      style="Pink.TButton",
      command=self.on_inject,
  )
  self.btn_save._pa01_wide_label = " Inject / Export... (Ctrl+Shift+S)"
  self.btn_save._pa01_compact_label = "Inject"
  self.btn_save.pack(side="right", padx=4)
  _legacy_create_tooltip(
      self.btn_save,
      "Inject active or all dirty files to RedirectedResources / destination (Ctrl+Shift+S). Use Ctrl+Alt+S to save source file in-place, or Ctrl+S to save the .misora project.",
  )
  ```
- Zero changes to `assets/icons/**` (`DEC-04` — reuses `self.ico_save`).

#### [MODIFY] `ui/pa01_layout.py`
- Update line 456 default tuple in `sync_pa01_footer_labels`:
  ```python
  ("btn_save", " Inject / Export... (Ctrl+Shift+S)", "Inject"),
  ```

#### [MODIFY] `ui/mixins/shell_integration.py`
*(Preserve exact 27 callables and exact 5 `tk.*Var`s — zero `test_mod_11` churn!)*
- `on_open_redirected_resources_folder(self)`:
  - Delegate resolution to `resolve_redirected_resources_dir(configured_dest=getattr(self, "inject_destination_dir", None), project_folder=getattr(self, "project_folder", None) or getattr(self, "bepinex_project_folder", None), xuat_search_roots=getattr(self, "xuat_search_roots", ()))` so it finds `src/BepInEx/Translation/en/RedirectedResources`, configured `inject_destination_dir`, and all legacy layouts cleanly while keeping `test_bugfix_w3a_ui_shell_codec.py` green!
- `_show_file_context_menu(self, event, target_path)` (lines 480-493):
  - For bundle targets:
    - `"Inject File... (Ctrl+Shift+S)"` -> `lambda p=target_path: self.on_inject(default_scope="current", target_path=p)`
    - `"Save Source File In-Place (Ctrl+Alt+S)"` -> `self.on_save` (if active) else `lambda p=target_path: self._save_document_entry(p)`
  - For non-bundle targets (`.v2.txt` / `.txt`):
    - `"Inject / Save File... (Ctrl+Shift+S)"` -> `lambda p=target_path: self.on_inject(default_scope="current", target_path=p)`
    - `"Save File In-Place (Ctrl+Alt+S)"` -> `self.on_save` (if active) else `lambda p=target_path: self._save_document_entry(p)`

#### [MODIFY] `ui/subtitle_editor.py`
- Line 70: change `_button(actions, "Save bundle", app.on_save)` to `_button(actions, "Inject...", app.on_inject)`.

#### [MODIFY] `ui/dialogs/options_modal.py`
*(Preserve exact 5 `CATEGORIES` and all `test_pa02b_headless_contract.py` / `test_pa02b_live_tk.py` assertions!)*
- In `_build_paths(self, parent)`:
  - Keep existing `_path_row` entries (`Project`, `Game Folder`, `Translation Root`, `Backups`), both `_button_grid` blocks (`WORKSPACE & CONFIGURATION`, `OPEN FOLDERS`), and `EXTERNAL EDITOR` block untouched.
  - Add an inline **`INJECT DESTINATION (REDIRECTEDRESOURCES)`** section below `EXTERNAL EDITOR` (same `pack` pattern — does not affect `_button_grid` measurements in `test_pa02b_live_tk.py`!):
    - Readonly `ttk.Entry` (`self._inject_dest_var`) showing either configured path or `(Auto-detected: <path>)` / `(Not detected — choose folder)`.
    - `[ Auto ]` button (clears explicit override to re-enable auto-detection from Game Folder), `[ Browse... ]` button (`filedialog.askdirectory`, validates via `validate_inject_destination_dir`, updates `app.inject_destination_dir` + calls `app._save_user_prefs(silent=True)`), and `[ Clear ]` button.
    - Tooltip registered in `self._tooltips` for clean teardown.

---

### Component 5 — Documentation & Symbol Index Reconciliation

- **`README.md`**: Update keyboard shortcuts table row for `Ctrl + Shift + S` (`Inject to Game / Export...`) and add `Ctrl + Alt + S` (`Save Source File In-Place`), retaining `Ctrl + S` / `Save Project` (verified against `test_v15_s11b_scanner_save_preview.py:367-370`).
- **`docs/specs/TECHNICAL_SPEC.md`**: Document Track 3 Safe Inject confirmation, single vs all-dirty scope, canonical `RedirectedResources` resolution, destination vs in-place invariants (`source_fingerprint` preservation, destination SHA-256 artificial-box registry, `DEC-19` XUAT sync, non-bundle in-place safeguard), and separate `last_project_dir` (`T-06`).
- **`docs/architecture/ARCHITECTURE.md`**: Add `core/inject_workflow.py` and `ui/dialogs/inject_dialog.py` ownership rows.
- **`docs/project/FEATURES.md`**: Remove completed `T-06`, `T-20`, `T-21` from Active Proposals; narrow `T-05` to remaining full path-terminology/CDN/XUnity Text Folder onboarding (Track 4 `WISH-04`).
- **`docs/project/MILESTONES.md`** & **`PROJECT_STATE.md`**: Record Track 3 completion (keeping `PROJECT_STATE.md <= 15,360` bytes hygiene gate!).
- **`docs/architecture/MISORA_SYMBOL_INDEX.md`**: Regenerate via `python -B -W error::SyntaxWarning tools/generate_symbol_index.py` and verify `--check` passes.

---

## Existing Test Lock & Migration Matrix

| Test Suite | Runner | Impact | Exact Action |
|---|---|---|---|
| `tests/test_mod_06_ui_mixins_chrome_extract.py` | Hosted CI | **Zero edits** | Keep `ChromeMixin` at 16 callables & 16 `tk.*Var`s |
| `tests/test_mod_07_ui_mixins_panels_extract.py` | Hosted CI | **Zero edits** | Do not touch `PanelsMixin` |
| `tests/test_mod_11_ui_mixins_shell_integration_extract.py` | Hosted CI | **Zero edits** | Keep `ShellIntegrationMixin` at 27 callables & 5 `tk.*Var`s |
| `tests/test_pa01_layout_contract.py` | Hosted CI | **Zero edits** | Preserve 6 top-level menubar cascades & all checked menu labels |
| `tests/test_pa02b_headless_contract.py` | Hosted CI | **Zero edits** | Preserve 5 `CATEGORIES` and all existing `Paths & Folders` labels |
| `tests/test_pa02b_live_tk.py` | Live Tk | **Zero edits** | Keep `_button_grid` and `_ext_editor_*` widgets untouched |
| `tests/test_sub02_subtitle_workspace_ui.py` | Live Tk | **Zero edits** | No `"Save bundle"` lock exists |
| `tests/test_pa01_layout_helpers.py` | Hosted CI | **Surgical update (3 lines: L517, L531, L536)** | Update `btn_save` wide/compact strings to `" Inject / Export... (Ctrl+Shift+S)"` / `"Inject"` |
| `tests/test_stab_w2_03_t08b1_narrow_reachability.py` | Live Tk | **Surgical update (2 lines: L286, L290)** | Update `btn_save` compact/wide strings to `"Inject"` / `" Inject / Export... (Ctrl+Shift+S)"` |
| `tests/test_v15_s11b_scanner_save_preview.py` | Live Tk | **Surgical update (Probe 2: L310-415)** | Assert `Ctrl+Shift+S` single-fires `on_inject`, `Ctrl+Alt+S` single-fires `on_save`; update `file_menu`, `btn_save`, and Opened Files context menu assertions |

---

## Verification Plan

### Automated Tests (Hosted CI Pinned at 43 Suites)

1. **New Pure-Python Headless Tests** (added into existing registered CI suites to preserve the exact 43-suite CI pin):
   - In **`tests/test_bugfix_w1b_replace_undo_save_kernel.py`**:
     - `resolve_redirected_resources_dir`: tests all 8 directory layouts (including `src/BepInEx/Translation/en/RedirectedResources`, `BepInEx/...`, `Translation/en/Text` sibling parent, MelonLoader `UserData`, direct `RedirectedResources`, configured override priority, unset fail-closed, and reparse/UNC/relative rejection).
     - `build_inject_plan`: tests `current` vs `all_dirty` scope partitioning, `skipped_clean` listing (`T-20`), default scope matrix (clean active + dirty sibling -> `all_dirty`; dirty active + dirty sibling -> `current` + `other_dirty_count`), destination filename collision blocking (fail-closed), mixed `.unity3d` + `.txt`/`.v2.txt` non-bundle forced in-place safeguard, and `same_as_source` canonical Windows case-folding detection.
     - Host `_inject_document_entry` & `on_inject` headless tests (using `MisoraApp.__new__`):
       - Destination inject writes patched `.unity3d` to `dest_dir / name`, leaves raw source bundle byte-identical, creates `.bak` of existing destination file, leaves `entry["source_fingerprint"]` and `stale_disk_diverged` untouched, writes Track 2A artificial-box registry keyed by `dest_path` SHA-256, clears dirty/checkpoint/undo, and executes `DEC-19` XUAT sync cleanly.
       - Inactive `_save_document_entry()` now persists Track 2A artificial-box registry.
       - `XU003` armed placeholder guard blocks both destination and in-place inject before any disk write.
       - Batch `All Dirty` inject writes all dirty files (including `LipSyncOthersDocument` & `SubtitleDocument`), skips clean files, and handles partial failure without silent abort.
       - `T-06` `last_project_dir` persistence stays separate from `last_opened_dir` and `inject_destination_dir`.
   - In **`tests/test_bugfix_w3a_ui_shell_codec.py`**:
     - Verify `ShellIntegrationMixin.on_open_redirected_resources_folder` finds `src/BepInEx/Translation/en/RedirectedResources` and honors configured `inject_destination_dir`.
     - Verify `ui/dialogs/inject_dialog.py` standalone import does not import `misora` and does not create a Tk root.

2. **New Live Tk Integration Tests** (in **`tests/test_v15_s11b_scanner_save_preview.py`**):
   - End-to-end `Ctrl+Shift+S` opening `InjectDialog` (confirming destination inject to temp `RedirectedResources`, verifying source untouched & destination valid, verifying `Ctrl+Alt+S` saves in-place in both ADV and Movie Subtitle modes, verifying `Options -> Paths & Folders` Inject Destination Browse/Auto/Clear lifecycle).

3. **Verification Commands (Windows / Python 3.12, zero `.pyc`):**
   ```powershell
   # 1. BOM-safe compile check across all tracked .py files
   # 2. Full 43 Hosted CI headless suites
   python -B -W error::SyntaxWarning -m unittest -v tests.test_bugfix_w1b_replace_undo_save_kernel tests.test_bugfix_w3a_ui_shell_codec tests.test_pa01_layout_helpers tests.test_pa01_layout_contract tests.test_mod_06_ui_mixins_chrome_extract tests.test_mod_11_ui_mixins_shell_integration_extract tests.test_pa02b_headless_contract
   # 3. Live Tk regression suites
   python -B -W error::SyntaxWarning -m unittest -v tests.test_v15_s11b_scanner_save_preview tests.test_stab_w2_03_t08b1_narrow_reachability tests.test_pa02b_live_tk tests.test_sub02_subtitle_workspace_ui
   # 4. Symbol index regeneration & strict parity check
   python -B -W error::SyntaxWarning tools/generate_symbol_index.py
   python -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
   ```

### Manual Verification (Windows 125% OS DPI)
1. Open 2 raw CDN `.unity3d` story bundles + 1 `.v2.txt` script; edit 1 bundle + the `.v2.txt` (leave 2nd bundle clean).
2. Press `Ctrl+Shift+S`: verify `InjectDialog` renders crisply at 125% DPI (Light & Dark themes) with zero clipped buttons, shows `RedirectedResources` auto-detected, shows the `.unity3d` -> `RedirectedResources` and `.v2.txt` -> `In-place`, and lists the clean bundle as skipped when `All Dirty Opened Files` is selected.
3. Confirm Inject: verify raw CDN bundle timestamp/SHA-256 is unchanged, `RedirectedResources\<name>.unity3d` exists and loads cleanly in Misora (preserving any `[Inserted]` artificial boxes!), and closing Misora exits cleanly without prompting to overwrite the raw CDN file.
4. Open a Movie Subtitle `.unity3d` bundle, edit a cue, click `"Inject..."` -> verify destination inject works, `"Modified"` filter still highlights edited cues, and `Ctrl+Alt+S` saves in-place.
5. Open `Options -> Paths & Folders` -> test `Inject Destination` `Browse...`, `Auto`, and `Clear`, and verify persistence across restart.
