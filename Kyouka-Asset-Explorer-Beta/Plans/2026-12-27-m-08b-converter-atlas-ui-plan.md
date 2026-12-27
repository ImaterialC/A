# Kyouka Implementation Plan (Rev 1 — Detailed Lead Blueprint) — `M-08B` Converter UI Atlas Sub-Tab (`v1.0.150`)

- **Date:** 2026-12-27
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Core/GUI Coding Only — Stop Before Running Tests) → Chores / Tester Agent (Test Authoring, Native Tk Verification, Static Hygiene, Version/Doc Sync, Commit, Push, PR & Squash-Merge when All Green)
- **Prerequisite Baseline:** `M-08A` (`feat/m-08a-atlas-utility-backend` @ `37409a04`, PR `#205` — `v1.0.149`) merged to `origin/main` with green Windows + Ubuntu CI.
- **Approved Architecture Reference:** `ImaterialC/A` `Kyouka-Asset-Explorer-Beta/Plans/2026-12-27-m-08-all-in-one-atlas-utility-plan.md` (`3d4b1429`, Rev 2 Approved).
- **Target Version:** Next patch after merged `M-08A` (`1.0.150` if uninterrupted — recalculated and synced by Chores Agent only).
- **Status:** **Detailed Rev 1 Implementation Blueprint** — source-verified against `src/atlas_utility.py` (`37409a04`), `src/ui/local_converter_tab.py` (`398eeae4`), `src/ui/settings_tab.py` (`64c34b3d`), `src/ui/spine_tab.py` (`64c34b3d`), `src/gui.py` (`64c34b3d`), and `tests/test_local_converter_tab.py` (`20ade091`/`398eeae4`).

---

## 1. Objective & Strict Boundaries

Expose the merged `M-08A` clean-room Python + Pillow Atlas Utility (`src/atlas_utility.py`) inside the existing **`Converter`** desktop tab without adding a 12th main notebook tab, without duplicating any backend atlas logic, and without regressing `LocalConverterTab`, G-09 import isolation, G-12 busy locking, A-17 trace/callback disposal, or `980x680` @ `tk scaling 2.0` viewport fit.

### Files Strictly In Scope (Smart Agent Coding Pass)
1. **`[NEW]` `src/ui/atlas_tab.py`** — decoupled, callback-driven `AtlasTab` view + frozen `AtlasOperationRequest` / `AtlasInspectRequest` snapshots.
2. **`[MODIFY]` `src/gui.py`** — wrap `LocalConverterTab` (`Offline Files`) and `AtlasTab` (`Atlas`) inside a `Section.TNotebook` in `_build_tab_local_converter()`, wire `_dispatch_atlas_inspect()` and `_dispatch_atlas_operation()` via `_run_in_background(..., show_log=False, pipeline_mode=False)`, handle `AtlasCancelled` cleanly, and preserve G-12 busy locking + disposal.

### Files Strictly Out of Scope (Smart Agent Coding Pass)
- `src/atlas_utility.py`, `src/cli.py`, `priconne_asset_extractor.py` (M-08A backend/CLI stays untouched unless Smart Agent discovers and documents a genuine blocking contract seam).
- `src/ui/local_converter_tab.py` (keep untouched; `LocalConverterTab` already accepts any `parent: tk.Misc`).
- `src/dataminer*.py`, `src/config.py`, `src/db_updater.py`, `src/cdb_*`, `src/cysp2skel.py`, `src/delta_update.py`.
- `tests/*` — test authoring (`tests/test_atlas_tab.py`) and existing test updates (`tests/test_local_converter_tab.py`, `tests/test_completion_popup_and_tray.py`, `tests/test_gui_localization.py`) belong to **Chores / Tester Agent** (Smart Agent stops strictly before running or authoring test suites).
- `src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/*` — version/doc sync belongs to **Chores / Tester Agent**.

### Non-Negotiable Guardrails
- **Strict G-09:** `src/ui/atlas_tab.py` must import **zero** of `src.gui`, `gui`, `src.config`, `config`, `src.dataminer`, `dataminer`, `src.atlas_utility`, `atlas_utility`, `PIL`, `pystray`, or `UnityPy` (including `TYPE_CHECKING` imports). Allowed internal imports are strictly `.palette` and `.scroll_helper` (plus Python stdlib & `tkinter`/`ttk`).
- **Zero raw Japanese characters** in all new/modified source files.
- **No silent overwrites / no game-folder writes:** GUI passes user-selected paths verbatim to `src/atlas_utility.py` (which enforces fresh output dirs and rejects game directories). Never pre-create or delete output directories in GUI code.
- **Zero settings/retry side effects:** Atlas runs must never mutate `self.settings`, `kyouka_config.json`, `failed_tasks.json`, or trigger the Download completion popup.

---

## 2. Verified Backend Contract to Reuse (`src/atlas_utility.py` @ `37409a04`)

`src/gui.py` lazily imports `.atlas_utility` inside the background worker function (keeping GUI startup Pillow-free):

- `load_atlas(metadata, *, page=None, cancel=None) -> Atlas`
  - `Atlas.format`: `"kyouka"` | `"xuat"` | `"spine"`
  - `Atlas.pages`: `tuple[AtlasPage(name, path, width, height, pma), ...]`
  - `Atlas.regions`: `tuple[AtlasRegion(name, index, page, x, y, width, height, rotation, ...), ...]`
- `slice_atlas(metadata, output, *, page=None, restore_canvas=False, cancel=None) -> AtlasResult`
  - `counts`: `{"pages": int, "sliced": int}`
  - `details`: rows `{name, index, page, status="sliced", path, mode, size=(w, h)}`
- `compare_atlas(metadata, target, *, page=None, target_page=None, cancel=None) -> AtlasResult`
  - Atlas vs. Atlas `counts`: `added`, `removed`, `modified`, `unchanged`, `geometry_changed`, `pixels_changed`; rows have `name`, `index`, `page`, `status`, `changes`, `changed_pixels`, `bbox`.
  - Atlas vs. Folder `counts`: `modified`, `unchanged`, `wrong_size`, `missing`, `extra`; matched rows have `name`, `index`, `page`, `status`, `path`, `size`, `expected`, `changed_pixels`, `bbox`; extra rows have `{"status": "extra", "path": name}`.
- `rebuild_atlas(metadata, sprites, output, *, page=None, cancel=None) -> AtlasResult`
  - `counts`: `{"pages": int, "replaced": int, "supplied_unchanged": int, "omitted": int}`
  - `details`: rows `{name, index, page, status=("replaced"|"supplied_unchanged"|"omitted"), path, size, expected, changed_pixels, bbox}`
- `AtlasCancelled(RuntimeError)` on cooperative cancellation (`cancel.is_set()`).

---

## 3. Detailed Design of `src/ui/atlas_tab.py`

### 3.1 Public Constants & Frozen Request Snapshots
- Filetype tuples:
  - `ATLAS_METADATA_FILETYPES`: `(("Atlas Metadata", "*.atlas.json *.json *.atlas *.atlas.txt"), ("NGUI JSON", "*.atlas.json *.json"), ("Spine Atlas", "*.atlas *.atlas.txt"), ("All Files", "*.*"))`
  - `ATLAS_PAGE_FILETYPES`: `(("PNG Image", "*.png"), ("All Files", "*.*"))`
- Modes: `ATLAS_MODES = ("Slice", "Compare", "Rebuild")` (mapped to lowercase operation keys `"slice"`, `"compare"`, `"rebuild"`).
- Status filter choices: `ATLAS_STATUS_FILTERS = ("All", "Changed / Issues", "Unchanged", "Omitted / Missing")`.
- Tooltips (explicit English, registered via injected `register_tooltip` callback):
  - Restore canvas checkbox: `"Inspection only: expands sprites onto padded/original transparent canvases. Restored folders are rejected by Tight Rebuild."`
  - Page override button/entry: `"Optional single-page PNG override (for renamed NGUI or single-page Spine PNGs). Leave blank for auto-detection or multi-page Spine atlases."`
  - Rebuild sprites folder: `"Select a folder containing tight upright replacement PNGs. Partial folders (even 1 edited sprite) are supported; omitted sprites preserve original pixels."`
  - Output folder: `"Must point to a new directory that does not exist yet. Source metadata and PNG pages are never modified."`
- Frozen dataclasses:
  ```python
  @dataclass(frozen=True)
  class AtlasInspectRequest:
      metadata_path: str
      page_override: str | None = None

  @dataclass(frozen=True)
  class AtlasOperationRequest:
      operation: str  # "slice" | "compare" | "rebuild"
      metadata_path: str
      page_override: str | None = None
      restore_canvas: bool = False
      target_path: str | None = None
      target_page_override: str | None = None
      sprites_dir: str | None = None
      output_dir: str | None = None
  ```

### 3.2 Responsive Layout (`980x680` @ `tk scaling 2.0` Safe — Zero Clipping)
Inside `Converter` (`~956x331` shell notebook allocation minus `~32px` inner `Section.TNotebook` tab header → `~940x295` inner viewport at `tk scaling 2.0`):

- **`self.frame` (`ttk.Frame(parent, padding=(6, 4))`):**
  - `columnconfigure(0, weight=1)`
  - `rowconfigure(0, weight=1)` (expanding scrollable workspace canvas + vertical scrollbar)
  - `rowconfigure(1, weight=0)` (pinned bottom action & status bar — **ALWAYS visible without scrolling**)
- **Row 0 — Scrollable Workspace (`self.canvas` + adaptive `self.scrollbar`, reusing `attach_subtree_mousewheel` like `SettingsTab` `64c34b3d`):**
  - `self.content = ttk.Frame(self.canvas)` (`columnconfigure(0, weight=1)`) hosted via `self._content_window = self.canvas.create_window((0, 0), window=self.content, anchor="nw")`.
  - **Card 1 — Inputs (`ttk.LabelFrame`, `padding=(6, 4)`, `row=0`):**
    - Row 0: `Metadata:` | `metadata_entry` (`weight=1`) | `[Browse...]` | `[Inspect]`
    - Row 1: `Page PNG (opt):` | `page_entry` (`weight=1`) | `[Page...]` | `[Clear]`
    - Row 2: `Mode:` | `mode_combo` (`readonly`, `Slice` / `Compare` / `Rebuild`, width 12) | mode-inline hint label (`Muted.TLabel`)
    - Row 3–4 (mode-specific subframes swapped cleanly with `grid()` / `grid_remove()` — never stacking hidden rows):
      - **Slice panel:**
        - `Output (new):` | `slice_output_entry` (`weight=1`) | `[Browse...]`
        - Checkbox: `Restore canvas for inspection (cannot be used for Rebuild)` (`restore_canvas_var`)
      - **Compare panel:**
        - `Target:` | `compare_target_entry` (`weight=1`) | `[Atlas...]` | `[Folder...]`
        - `Target Page (opt):` | `compare_target_page_entry` (`weight=1`) | `[Page...]` | `[Clear]` (disabled automatically when target path is an existing directory!)
      - **Rebuild panel:**
        - `Sprites Folder:` | `rebuild_sprites_entry` (`weight=1`) | `[Browse...]`
        - `Output (new):` | `rebuild_output_entry` (`weight=1`) | `[Browse...]`
  - **Row 1 inside `self.content` — Filter & Diagnostics Strip:**
    - `summary_label` (`summary_var`, e.g., `"NGUI (xuat) · 1 page · 628 sprites"` or `"Rebuild ok · pages=1 · replaced=1 · unchanged=0 · omitted=627"`)
    - Right-aligned: `Filter:` `filter_entry` (width 18) + `status_filter_combo` (`readonly`, width 16)
    - Optional collapsible/auto-hidden `diagnostics_label` (`diagnostics_var`, `grid_remove()` when empty so it costs 0px when there are no PMA warnings/diagnostics).
  - **Row 2 inside `self.content` — Bounded Results Table (`ttk.Treeview`):**
    - Columns: `("name", "page", "size", "status", "detail")` with vertical + horizontal `ttk.Scrollbar`, `height=6` (compact minimum in small viewports, expanding cleanly when taller space is available).
    - Keeps a plain in-memory tuple of normalized row tuples `_all_rows: tuple[tuple[str, str, str, str, str, str], ...]` (`name`, `page`, `size`, `status`, `detail`, `status_bucket`).
    - **Generation-guarded batched rendering (`_BATCH_SIZE = 200`):** `set_rows()` increments `_render_generation`, cancels any pending `_render_after_id`, clears the tree, and inserts filtered rows in 200-row chunks via `self.frame.after(1, ...)` (capped display safeguard if ever huge, though backend caps regions at 8,192).
- **Row 1 (Pinned Outside Scroll Canvas) — Action Bar (`action_row`, `style="Card.TFrame"`, `padding=(6, 4)`):**
  - Left: `status_badge_label` (`run_status_var`, e.g., `"Ready — Source files are never modified."`)
  - Right: `self.btn_run` (`text="Run Slice"` / `"Run Compare"` / `"Run Rebuild"`, `style="Primary.TButton"`, `command=self.submit`) — **always mapped and clickable at `980x680` @ `tk scaling 2.0` without scrolling!**

### 3.3 Input Validation, Injected Pickers & Trace Ownership
- Constructor accepts explicit optional callbacks for clean standalone unit testing without modal dialogs:
  - `on_submit: Callable[[AtlasOperationRequest], None]`
  - `on_inspect: Callable[[AtlasInspectRequest], None]`
  - `register_tooltip: Callable[[tk.Misc, str], None] | None = None`
  - `colors: Mapping[str, str] = COLORS`
  - `pick_open_file`, `pick_directory`, `notify_error` (defaulting to `filedialog` / `messagebox`).
- Every Tk variable (`metadata_var`, `page_var`, `mode_var`, `slice_output_var`, `restore_canvas_var`, `compare_target_var`, `compare_target_page_var`, `rebuild_sprites_var`, `rebuild_output_var`, `filter_var`, `status_filter_var`, `summary_var`, `diagnostics_var`, `run_status_var`) MUST be constructed with `master=self.frame`.
- Track every `trace_add("write", ...)` in `self._trace_bindings: list[tuple[tk.Variable, str]]` via a private `_watch(var, callback)` helper (matching `DownloadRightPanelWidgets` in `64c34b3d`).
- **Idempotent `dispose(self) -> None` + `<Destroy>` binding (`event.widget is self.frame`):**
  1. Sets `self._disposed = True` and bumps `self._render_generation += 1`.
  2. Cancels `_layout_after_id`, `_filter_after_id`, and `_render_after_id` safely inside `try/except tk.TclError`.
  3. Calls `self.scroll_controller.cleanup()`.
  4. Removes every `(var, token)` in `self._trace_bindings` safely and clears the list.
- **Validation in `submit()` / `inspect()`:**
  - Trims all string inputs; empty `page_override` / `target_page_override` normalizes to `None`.
  - Rejects missing required fields (Metadata for all modes; Output for Slice; Target for Compare; Sprites + Output for Rebuild) via `notify_error(...)` and returns `False` without calling `on_submit`.
  - For Compare: if `target_path` is an existing directory and `target_page_override` is set, notifies error cleanly (or clears/ignores disabled target page override — better: disable target page controls when target is a folder AND normalize `target_page_override=None` when disabled so users don't hit stale overrides!).
  - Emits frozen `AtlasOperationRequest` / `AtlasInspectRequest` so post-submit UI edits cannot mutate an in-flight job.

### 3.4 Result Formatting Methods on `AtlasTab`
Expose clean, backend-agnostic update methods invoked by `src/gui.py` on the Tk main thread:
- `set_inspect_result(*, format_name: str, page_count: int, region_count: int, rows: Sequence[tuple[str, str, str, str, str]], diagnostics: Sequence[str] = ()) -> None`
- `set_operation_result(*, operation: str, counts: Mapping[str, int], rows: Sequence[tuple[str, str, str, str, str]], diagnostics: Sequence[str] = ()) -> None`
- `set_cancelled(operation: str) -> None`
- `set_error(operation: str, message: str) -> None`
- `current_operation() -> str`

---

## 4. Detailed Wiring in `src/gui.py`

### 4.1 `Converter` Sub-Notebook (`_build_tab_local_converter`)
Keep `Converter` in its exact existing position in `self.notebook`:
```python
def _build_tab_local_converter(self) -> None:
    converter_host = ttk.Frame(self.notebook, padding=(4, 4))
    converter_host.columnconfigure(0, weight=1)
    converter_host.rowconfigure(0, weight=1)

    self._converter_notebook = ttk.Notebook(converter_host, style="Section.TNotebook")
    self._converter_notebook.grid(row=0, column=0, sticky="nsew")

    self._local_converter_tab = LocalConverterTab(
        self._converter_notebook,
        on_submit=self._dispatch_local_convert,
        register_tooltip=self._register_widget_tooltip,
        colors=COLORS,
    )
    self._converter_notebook.add(self._local_converter_tab.frame, text="Offline Files")

    self._atlas_tab = AtlasTab(
        self._converter_notebook,
        on_submit=self._dispatch_atlas_operation,
        on_inspect=self._dispatch_atlas_inspect,
        register_tooltip=self._register_widget_tooltip,
        colors=COLORS,
    )
    self._converter_notebook.add(self._atlas_tab.frame, text="Atlas")

    self.notebook.add(converter_host, text="Converter")
```
- Initialize `self._converter_notebook: ttk.Notebook | None = None` and `self._atlas_tab: AtlasTab | None = None` in `KyoukaAssetExplorerApp.__init__`.
- Ensure `self._atlas_tab.dispose()` is called during close/destroy (in addition to `<Destroy>` on `self._atlas_tab.frame`).

### 4.2 Background Execution, Cancellation & Late-Callback Safety
Add two thin handlers in `src/gui.py`:
1. **`_format_atlas_result_rows(operation: str, details: Sequence[Mapping[str, Any]]) -> list[tuple[str, str, str, str, str]]`:**
   - Formats `AtlasResult.details` cleanly for `AtlasTab`'s 5 columns `(name, page, size, status, detail)`:
     - **Slice:** `size = f"{w} x {h}"`, `detail = row["path"]` (`mode` noted when `"restored"`).
     - **Compare (Atlas):** `detail` summarizes geometry changes (`changes` keys) + `changed_pixels` / `bbox` when present.
     - **Compare (Folder):** `size` shows actual vs expected (`f"{w}x{h} (exp {ew}x{eh})"` on `wrong_size`), `detail` shows `path` + `changed_pixels` when modified; extra rows show `name = row["path"]`, `page = "-"`, `status = "extra"`.
     - **Rebuild:** `status` = `replaced` / `supplied_unchanged` / `omitted`, `detail` shows `path` + `changed_pixels` when replaced.
2. **`_dispatch_atlas_inspect(self, request: AtlasInspectRequest) -> None`:**
   - Guard: `if getattr(self, "_closing", False) or getattr(self, "_busy", False):` (let `_run_in_background` handle busy notice identically to `LocalConverterTab` — keep consistent behavior!).
   - Runs inside `self._run_in_background(..., show_log=False, pipeline_mode=False)`:
     - Worker lazily imports `AtlasCancelled, load_atlas` from `.atlas_utility`.
     - Calls `load_atlas(request.metadata_path, page=request.page_override, cancel=cancel)`.
     - On `AtlasCancelled`: returns a small sentinel `("cancelled", "inspect")` rather than raising an error so `on_done` routes cleanly to `set_cancelled("inspect")` without `messagebox.showerror`!
     - On success: returns `("ok", atlas)` → `on_done` verifies `not self._closing and self._atlas_tab is not None and not self._atlas_tab.is_disposed` before updating `AtlasTab` with `format`, `len(pages)`, `len(regions)`, PMA diagnostics, and region rows (`(r.name if r.index < 0 else f"{r.name} [#{r.index}]", r.page, f"{r.width} x {r.height}", "Ready", f"({r.x}, {r.y}) rot={r.rotation}")`).
3. **`_dispatch_atlas_operation(self, request: AtlasOperationRequest) -> None`:**
   - Runs inside `self._run_in_background(..., show_log=False, pipeline_mode=False)`:
     - Worker lazily imports `AtlasCancelled, compare_atlas, rebuild_atlas, slice_atlas` from `.atlas_utility`.
     - Calls the exact matching function with `cancel=cancel`:
       - `"slice"` → `slice_atlas(request.metadata_path, request.output_dir, page=request.page_override, restore_canvas=request.restore_canvas, cancel=cancel)`
       - `"compare"` → `compare_atlas(request.metadata_path, request.target_path, page=request.page_override, target_page=request.target_page_override, cancel=cancel)`
       - `"rebuild"` → `rebuild_atlas(request.metadata_path, request.sprites_dir, request.output_dir, page=request.page_override, cancel=cancel)`
     - Catches `AtlasCancelled` inside the worker and returns `("cancelled", request.operation)` so `on_done` sets `"Atlas operation cancelled."` + `self._atlas_tab.set_cancelled(request.operation)` + `[WARN]` log cleanly (NO error popup, NO completion popup!).
     - On success: returns `("ok", result)` → `on_done` checks `not self._closing` and `self._atlas_tab` still alive, updates `AtlasTab.set_operation_result(...)`, sets `self.stage_var.set(...)` with concise counts, and appends `[INFO]` summary (plus `[WARN]` for any PMA diagnostics) to the Log tab.
     - On `Exception`: `_run_in_background`'s `on_error` handler updates `self._atlas_tab.set_error(request.operation, str(exc))`, logs `[ERROR]`, sets `stage_var`, and shows `messagebox.showerror("Error", str(exc))`.
   - **Important `RunCancellation` check:** Verify in `src/gui.py` what `cancel` argument `_run_in_background` passes to `task_fn(cb, cancel)` and confirm `cancel.is_set()` works directly with `src/atlas_utility.py::_check(cancel)`.
   - **Important G-12 `_set_busy` check:** Verify `_set_busy()` walks descendants of `self.notebook` (including inside `self._converter_notebook`), disables `ttk.Button`, `ttk.Entry`, `ttk.Combobox`, `ttk.Checkbutton` inside both `Offline Files` and `Atlas`, leaves `ttk.Notebook` (`Section.TNotebook`) and `ttk.Treeview` readable/scrollable, and restores exact prior states (`"readonly"` vs `"normal"` vs `"disabled"`) on unlock!

---

## 5. Verification & Test Authoring Plan (Owned by Chores / Tester Agent After Smart Agent Handoff)

Smart Agent stops **strictly before writing or running tests** (source files + `py_compile` only). Chores / Tester Agent will then execute:

1. **Test updates & new suite:**
   - Update `tests/test_local_converter_tab.py::_find_converter_controls()` to scope widget lookup to `app._local_converter_tab.frame` (or the `"Offline Files"` sub-tab) so existing `LocalConverterTab` tests stay exact while verifying `Converter` still defaults to `"Offline Files"`.
   - Update `tests/test_completion_popup_and_tray.py` subprocess import isolation check to include `import src.ui.atlas_tab; assert 'PIL' not in sys.modules`.
   - Author `tests/test_atlas_tab.py` covering:
     - Standalone `AtlasTab` callback lifecycle, immutable request snapshots, mode switching (`Slice` / `Compare` / `Rebuild`), folder target disabling target-page override, empty-field validation without dispatch, tooltips, filter + batched rendering, and `dispose()` / `<Destroy>` trace & callback cleanup (`trace_info() == []`).
     - G-09 AST import isolation + zero-JP scan on `src/ui/atlas_tab.py`.
     - App wiring in `src/gui.py`: `Converter` sub-notebook (`Offline Files` default + `Atlas`), `_dispatch_atlas_inspect`, `_dispatch_atlas_operation` (Slice / Compare / Rebuild), **exact GUI vs. CLI parity** (same partial replacement counts and identical decoded PNG page RGBA pixels!), double-submit/busy-lock G-12, `AtlasCancelled` handling without error popup, error recovery, and late-callback safety after close/dispose.
     - Native Windows Tk layout test at **`980x680` @ `tk scaling 2.0`** (both full shell and `956x331` Converter simulation across all 3 modes): `btn_run` mapped & inside viewport without scrolling, zero horizontal clipping (`<= 980`), all inputs reachable via scroll, and both `Offline Files` and `Atlas` sub-tabs usable.
2. **Full gates & autonomous release (when ALL GREEN):**
   - Focused suites (`test_atlas_tab`, `test_local_converter_tab`, `test_atlas_utility`, `test_atlas_cli`, `test_settings_tab`, `test_completion_popup_and_tray`, `test_gui_settings_and_presets`, `test_gui_localization`).
   - Native Windows Tk smoke + disposable `AtlasCommon` GUI-vs-CLI parity check.
   - Ruff (`0` added findings), G-09 AST (`0` violations), zero-JP (`0`), `compileall`, full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`), version/doc sync (`1.0.150` in `src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/DELTA_AND_GUI.md`, `docs/ledger/ARCHITECTURE.md`), commit, push, PR, Windows + Ubuntu CI wait, and squash-merge to `main`.
