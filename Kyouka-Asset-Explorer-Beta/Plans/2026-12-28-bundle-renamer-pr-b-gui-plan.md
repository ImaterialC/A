# Kyouka Implementation Plan (Detailed Source-Verified Blueprint) — `Wishlist 2026-12-22` PR B: `Options` Menu `BundleRenamerDialog` (`v1.0.153`)

- **Date:** 2026-12-28
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Coding Only — Stop Strictly Before Tests) → Chores / Tester Agent (Test Authoring, Native Windows Tk Smoke, Static Hygiene, Version/Doc Sync, Commit, Push, PR & Autonomous Squash-Merge when All Green)
- **Live Verified Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `73a9214d5a6a23e2a17b13499da42e41299ae4f9` (**`v1.0.152`**, PR `#207` / PR A merged; `0` open PRs; `pr207-ai-slices` torn down cleanly)
- **Parent Plan Reference:** `Kyouka-Asset-Explorer-Beta/Plans/2026-12-28-canonical-bundle-renamer-and-dedup-plan.md` (`4af7b1dc`, Rev 4 §3)
- **PR A Merged Backend Reference:** `src/bundle_renamer.py` (`73a9214d`), `src/gui.py` (`f423619f`), `src/ui/atlas_tab.py` (`f423619f`), `src/ui/manifest_inspect_dialog.py` (`db632b7d`)
- **Target Version:** Next patch after `v1.0.152` (`1.0.153` if uninterrupted — recalculated and synced by Chores Agent only)
- **Status:** **Detailed Source-Verified Blueprint Ready for PR B Coding**

---

## 1. Objective & Strict Scope Boundary

Expose the merged PR A offline bundle renamer (`src/bundle_renamer.py` @ `73a9214d`) cleanly inside Kyouka's desktop GUI via an opt-in `Options` menu dialog (`Normalize Existing Bundle Names...`), completing `Wishlist 2026-12-22` with:
- Mandatory **Preview-before-Apply** locking for both **Normalize** and **Revert** (zero silent mutations).
- Zero duplication of backend rename/revert/journal logic (`src/gui.py` calls `src/bundle_renamer.py` lazily on a background worker).
- Strict **G-09** import isolation, **G-12** busy locking, **A-17** complete Tk trace/timer/scroll disposal, and **`980x680` @ `tk scaling 2.0`** viewport fit.

### Files Strictly In Scope (PR B — Smart Agent Coding Pass, 2 Files Only)
1. **`[NEW]` `src/ui/bundle_renamer_dialog.py`** — decoupled, callback-driven `BundleRenamerDialog` (`tk.Toplevel`) + frozen request snapshots and row types.
2. **`[MODIFY]` `src/gui.py`** — add `Normalize Existing Bundle Names...` to `options_menu`, include it in `_busy_locked_options_entries` and `_options_menu_tooltip_text`, wire `_open_bundle_renamer_dialog()` and background dispatch via `_run_in_background(..., show_log=False, pipeline_mode=False)` + `RunCancellation`, and dispose the dialog cleanly on app close.

### Files Strictly Out of Scope (PR B — Smart Agent Coding Pass)
- `src/bundle_renamer.py`, `src/local_bundle_reuse.py`, `src/asset_inventory.py`, `src/dataminer*.py`, `src/cli.py`, `priconne_asset_extractor.py`, `src/ui/download_right_panel.py`, `src/ui/atlas_tab.py`, `src/config.py`, `rename_plugin_bundles.bat`.
- `tests/*` and version/doc files (`src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/*`) — owned strictly by **Chores / Tester Agent**.

### Non-Negotiable Guardrails
- **Strict G-09:** `src/ui/bundle_renamer_dialog.py` must import **zero** of `src.gui`, `gui`, `src.config`, `config`, `src.dataminer`, `dataminer`, `src.bundle_renamer`, `bundle_renamer`, `PIL`, `pystray`, or `UnityPy` (including under `TYPE_CHECKING`). Allowed internal imports are strictly `.palette` and `.scroll_helper` (plus stdlib and `tkinter`/`ttk`).
- **Zero raw Japanese characters** in all new/modified lines.
- **No silent overwrites / no settings or retry-queue side effects:** Opening, previewing, applying, or reverting never mutates `self.settings`, `kyouka_config.json`, `failed_tasks.json`, or triggers `DownloadCompleteDialog`.
- **Lean scope (no Rev 3 overengineering):** No WAL `pending` recovery mode, no `--preview-id` string entry, no manual `--inventory-root` picker, no complex multi-batch dropdown editor — keep the dialog focused on Preview Renames, Apply Renames, Preview Revert, and Revert Last Batch.

---

## 2. Verified Backend Contract to Reuse (`src/bundle_renamer.py` @ `73a9214d`)

`src/gui.py` lazily imports from `.bundle_renamer` inside the background worker function:
- `plan_bundle_renames(root, *, mode="auto", cancel_event=None) -> RenamePlan`
- `apply_bundle_renames(root, *, mode="auto", plan=None, inventory_root=None, cancel_event=None) -> RenameReport`
  - Passing `plan=cached_plan` automatically re-scans and raises `ValueError("Rename preview changed. Preview the folder again.")` if disk state drifted since Preview!
- `plan_bundle_revert(root, *, batch_id=None, cancel_event=None) -> RevertPlan`
  - Returns `RevertPlan(root, batch_id, journal_path, items, warnings)` selecting the latest batch when `batch_id=None`.
- `revert_bundle_renames(root, *, batch_id=None, inventory_root=None, cancel_event=None) -> RenameReport`
  - Pass `batch_id=cached_revert_plan.batch_id` so Revert targets the exact batch shown in Preview!
- `preview_report(plan: RenamePlan | RevertPlan) -> RenameReport`
- `BundleRenameCancelled(RuntimeError)` on early cancellation; mid-loop cancellation returns `RenameReport(..., outcome="cancelled", counts=..., batch_id=...)` with all already-moved files recorded in the journal.
- `RenameExecutionRow(source_rel, destination_rel, family, status, size_bytes=None, sha256=None, reason="")`
  - Note: in `RevertPlan` / `revert_bundle_names`, `source_rel` is the original legacy name and `destination_rel` is the current renamed name (matching `src/cli.py:2063-2065`, swap display to `Current = destination_rel`, `Target = source_rel` when `command == "revert_bundle_names"`!).

---

## 3. Detailed Design of `src/ui/bundle_renamer_dialog.py`

### 3.1 Public Constants & Frozen Request Snapshots
- Mode labels and mapping:
  ```python
  RENAME_MODE_LABELS: tuple[tuple[str, str], ...] = (
      ("auto", "Auto (a/storydata + a/lipsyncothers)"),
      ("storydata", "Force storydata (recursive)"),
      ("lipsyncothers", "Force lipsyncothers (recursive)"),
  )
  RENAME_STATUS_FILTERS: tuple[str, ...] = (
      "All",
      "Actionable",
      "Completed",
      "Skipped / Issues",
      "Already Canonical",
  )
  BundleRenameRow = tuple[str, str, str, str, str]  # (current, target, family, status, notes)
  ```
- Frozen request dataclasses:
  ```python
  @dataclass(frozen=True)
  class BundleRenameDialogRequest:
      root_dir: str
      mode: str  # "auto" | "storydata" | "lipsyncothers"
      apply: bool = False

  @dataclass(frozen=True)
  class BundleRevertDialogRequest:
      root_dir: str
      apply: bool = False
  ```
- Explicit English tooltips (registered via optional `register_tooltip` callback):
  - Root entry/Browse: `"Folder to scan for legacy .unity3d bundle names. Game installation directories and linked folders are rejected."`
  - Mode selector: `"Auto scans a/storydata and a/lipsyncothers under the selected folder. Forced modes scan the selected folder recursively for one family."`
  - Preview Renames: `"Read-only dry-run scan. Writes no lock, journal, or database files."`
  - Apply Renames: `"Rename the previewed files using no-clobber rules and record an undo batch. Re-preview if you change the folder or mode."`
  - Preview Revert: `"Read-only preview of undoing the latest recorded rename batch after checking sizes and SHA-256."`
  - Revert Last Batch: `"Restore the exact previewed batch to its original filenames. Edited or colliding files are skipped safely."`

### 3.2 Layout & High-DPI Budget (`980x680` @ `tk scaling 2.0` Safe)
Construct `self.win = tk.Toplevel(parent)` (transient to `parent`, NOT `grab_set()` modal so the main window's `Cancel` button in the footer stays reachable during background runs!):
- Compute clamped initial geometry against `parent.winfo_screenwidth()` / `parent.winfo_screenheight()` (e.g. target `920x580`, clamped to `<= screen - 40 x screen - 80`, `minsize(min(720, avail_w), min(460, avail_h))`), ensuring the entire dialog fits comfortably inside `980x680` @ `tk scaling 2.0`.
- `self.win.columnconfigure(0, weight=1)`, `self.win.rowconfigure(0, weight=0)` (controls), `rowconfigure(1, weight=0)` (summary/filter strip), `rowconfigure(2, weight=1)` (bounded table), `rowconfigure(3, weight=0)` (pinned bottom action bar — **always visible without scrolling**).
- **Row 0 — Controls Card (`ttk.LabelFrame`, `text="Target Folder & Family"`, `padding=(6, 4)`):**
  - Row 0: `Folder:` | `root_entry` (`weight=1`, `width=1`) | `btn_browse` (`"Browse..."`)
  - Row 1: `Family:` | `mode_combo` (`readonly`, display labels from `RENAME_MODE_LABELS`) | `btn_preview_rename` (`"Preview Renames"`, `style="Primary.TButton"`) | `btn_preview_revert` (`"Preview Revert"`)
- **Row 1 — Summary, Diagnostics & Filter Strip:**
  - Left: `summary_label` (`summary_var`, default `"Preview a folder to inspect legacy .unity3d names. No files are changed until you click Apply."`)
  - Right: `Filter:` `filter_entry` (`width=16`) + `status_filter_combo` (`readonly`, `RENAME_STATUS_FILTERS`, `width=16`)
  - Row 1b (auto-hidden via `grid_remove()` when empty): `diagnostics_label` (`diagnostics_var`, warning color, bounded to first 2 warnings / 360 chars + `"See Log for details."`).
- **Row 2 — Bounded Results Table (`ttk.Treeview`, 5 columns: `current`, `target`, `family`, `status`, `notes`):**
  - Vertical + horizontal `ttk.Scrollbar`, `height=8`, `show="headings"`.
  - Uses **generation-guarded batched rendering** (`_BATCH_SIZE = 200`, `_MAX_ROWS = 20_000`, 100 ms debounced text/status filter — mirroring `src/ui/atlas_tab.py` `f423619f`!).
- **Row 3 — Pinned Bottom Action Bar (`action_row`, `style="Card.TFrame"`, `padding=(6, 4)`):**
  - Left: `status_label` (`status_var`, `width=1`, expanding, shows ready/running/batch ID/result status).
  - Right:
    - `btn_apply_rename` (`"Apply Renames"`, `style="Primary.TButton"`, starts `state="disabled"`)
    - `btn_apply_revert` (`"Revert Last Batch"`, starts `state="disabled"`)
    - `btn_close` (`"Close"`, command=`self.close`)

### 3.3 Preview-Before-Apply State Machine & Lifecycle
- Track `self._ready_action: str | None = None` (`"rename"` | `"revert"` | `None`) and `self._ready_key: tuple[str, str] | None = None` (`(trimmed_root, mode_code)`).
- Track `self._running: bool = False`.
- **Automatic invalidation on edit:** Watch `self.root_var` and `self.mode_label_var` via `_watch(...)`: whenever either changes, call `self._invalidate_preview()` which sets `self._ready_action = None`, `self._ready_key = None`, disables both `btn_apply_rename` and `btn_apply_revert`, and calls an optional `on_invalidate: Callable[[], None] | None` callback so `src/gui.py` clears its cached `RenamePlan`/`RevertPlan` immediately!
- **Enabling Apply / Revert:**
  - `set_preview_result(*, action: str, root_dir: str, mode: str, actionable_count: int, summary: str, rows: Sequence[BundleRenameRow], batch_id: str | None = None, diagnostics: Sequence[str] = ()) -> None`:
    - Stores `self._ready_action = action if actionable_count > 0 else None` and `self._ready_key = (root_dir, mode) if actionable_count > 0 else None`.
    - Enables `btn_apply_rename` ONLY when `not self._running and action == "rename" and actionable_count > 0` (and matching current inputs!).
    - Enables `btn_apply_revert` ONLY when `not self._running and action == "revert" and actionable_count > 0` (and matching current root!).
  - `set_execution_result(*, action: str, outcome: str, summary: str, rows: Sequence[BundleRenameRow], batch_id: str | None = None, diagnostics: Sequence[str] = ()) -> None`:
    - Clears `_ready_action` / `_ready_key` and disables both Apply buttons (requiring a fresh Preview before any further mutation).
  - `set_running(label: str) -> None` / `set_idle() -> None`:
    - Disables input & action buttons inside the dialog while a job is running (`set_running`) while keeping `Close` safe and leaving the main window's `Cancel` button reachable; `set_idle()` restores input controls and updates Apply/Revert button states truthfully.
  - `set_cancelled(action: str, summary: str = ..., rows: Sequence[BundleRenameRow] = (), diagnostics: Sequence[str] = ()) -> None`
  - `set_error(action: str, message: str) -> None`
- **Confirmation before Apply/Revert:**
  - Optional injected `confirm_action: Callable[[str, str], bool] | None` (default `messagebox.askyesno(..., parent=self.win)`). Before emitting `apply=True`, asks a concise confirmation (e.g., `"Rename N .unity3d file(s) in place? Raw file bytes will not be modified, and an undo batch will be recorded."` or `"Revert batch <batch_id> (N file(s)) back to original names?"`). If user declines, returns `False` without dispatching.
- **Complete A-17 Disposal (`dispose()` + `<Destroy>` + `<Escape>`):**
  - All `tk.StringVar` created with `master=self.win`.
  - `<Escape>` binds to `self.close()` (destroys window without dispatching any operation).
  - `dispose()` is idempotent: sets `self._disposed = True`, bumps `_render_generation`, cancels `_filter_after_id` and `_render_after_id`, removes every `(var, token)` in `_trace_bindings`, invokes `on_closed` callback once (so `src/gui.py` clears `self._bundle_renamer_dialog` and cached plans), and clears `_all_rows`.

---

## 4. Detailed Wiring in `src/gui.py`

### 4.1 `Options` Menu Placement & G-12 Busy Locking
- Define constant label: `OPTIONS_NORMALIZE_BUNDLES_LABEL = "Normalize Existing Bundle Names..."`.
- Update `_busy_locked_options_entries`:
  ```python
  _busy_locked_options_entries = (
      "Edit User Aliases (user_aliases.json)...",
      "Reload Aliases",
      "Normalize Existing Bundle Names...",
  )
  ```
- In `_build_menubar()`: insert `"Normalize Existing Bundle Names..."` (command=`self._open_bundle_renamer_dialog`) **immediately after the separator following `"Reload Aliases"`** and before `"Open Output Folder..."`:
  - Index `0`: `Edit User Aliases (user_aliases.json)...` (unchanged!)
  - Index `1`: `Open Alias Folder...` (unchanged!)
  - Index `2`: separator (unchanged!)
  - Index `3`: `Reload Aliases` (unchanged!)
  - Index `4`: separator (unchanged!)
  - Index `5`: **`Normalize Existing Bundle Names...`** (new!)
  - Index `6`: `Open Output Folder...`
  - Index `7`: separator
  - Index `8`: `Exit Kyouka`
- Update `_options_menu_tooltip_text()` with a clear English description for `"Normalize Existing Bundle Names..."`.
- Guard `_open_bundle_renamer_dialog()` with `if getattr(self, "_closing", False) or getattr(self, "_busy", False): return`. If `self._bundle_renamer_dialog` is already open and alive, lift/focus it instead of spawning duplicate windows.

### 4.2 Controller State, Inventory Binding & Background Dispatch
- Initialize on `KyoukaAssetExplorerApp.__init__`:
  - `self._bundle_renamer_dialog: BundleRenamerDialog | None = None`
  - `self._bundle_rename_plan: Any = None` (holds latest `RenamePlan` or `RevertPlan` in memory)
  - `self._bundle_rename_generation: int = 0` (invalidates stale callbacks if dialog closes/reopens or inputs change)
- **Inventory root helper (`_resolve_bundle_inventory_root(target_dir: Path) -> Path | None`):**
  - If `target_dir.resolve()` equals or is inside `self.settings.resolve_output_dir().resolve()`, return `self.settings.resolve_output_dir()` so forced-subfolder runs under `output_dir` still refresh `<output_dir>/.kyouka_asset_inventory.sqlite3`! Otherwise return `None` (backend checks `<target_dir>` itself).
- **Row formatter (`_format_bundle_rename_rows(report) -> list[BundleRenameRow]`):**
  - For `normalize_bundle_names`: `(item.source_rel, item.destination_rel, item.family, item.status, item.reason)`.
  - For `revert_bundle_names`: `(item.destination_rel, item.source_rel, item.family, item.status, item.reason)` (Current → Target).
- **Shared `_run_bundle_rename_job(...)` using `_run_in_background(..., show_log=False, pipeline_mode=False)`:**
  - Uses a small `_BundleRenameOutcome(NamedTuple)` (`status: str`, `plan: Any`, `report: Any`) so `_handle_ui_event("done", ...)` preserves committed results against late Cancel clicks (exact same pattern as `_AtlasOutcome` in `src/gui.py:6834`!).
  - Worker lazily imports `src.bundle_renamer`:
    - Preview rename: `plan = plan_bundle_renames(req.root_dir, mode=req.mode, cancel_event=cancel)` → `report = preview_report(plan)`.
    - Apply rename: requires `cached_plan` matching `isinstance(cached_plan, RenamePlan)` → `report = apply_bundle_renames(req.root_dir, mode=req.mode, plan=cached_plan, inventory_root=inv_root, cancel_event=cancel)`.
    - Preview revert: `plan = plan_bundle_revert(req.root_dir, cancel_event=cancel)` → `report = preview_report(plan)`.
    - Apply revert: requires `cached_plan` matching `isinstance(cached_plan, RevertPlan)` → `report = revert_bundle_renames(req.root_dir, batch_id=cached_plan.batch_id, inventory_root=inv_root, cancel_event=cancel)`.
    - Catches `BundleRenameCancelled` and returns `_BundleRenameOutcome("cancelled", None, None)`.
  - `done(outcome)`:
    - Always logs summary / batch ID / warnings to Log tab (`_append_log`) and updates `self.stage_var` even if the dialog was closed mid-run (so users never lose sight of committed renames/batch IDs!).
    - Updates the dialog UI ONLY if `not self._closing and self._bundle_renamer_dialog is dlg and not dlg.is_disposed and req_gen == self._bundle_rename_generation`.
    - Handles both early cancel (`report is None`) and mid-loop cancel (`report.outcome == "cancelled"` with partial counts & `batch_id`) cleanly without `messagebox.showerror`!
  - `error(exc)`: updates dialog `set_error(...)` (if active), sets `stage_var`, and shows `messagebox.showerror("Error", str(exc), parent=...)`.
- **App close (`_on_close`):** Dispose `self._bundle_renamer_dialog` cleanly alongside `self._atlas_tab`.

---

## 5. Verification & Autonomous Release Plan (Owned by Chores / Tester Agent)

Smart Agent stops **strictly before writing or running tests** (`py_compile` only). Chores / Tester Agent will then:
1. Author `tests/test_bundle_renamer_dialog.py`:
   - Standalone `BundleRenamerDialog`: picker cancellation, frozen snapshots, mode label↔code mapping, Preview-before-Apply lock & invalidation on folder/mode edit, confirmation decline no-op, batched 200-row rendering + debounced filter + status filter, diagnostics truncation, `<Escape>` no-op close, idempotent `dispose()` / `<Destroy>` releasing all traces & timers (`trace_info() == []`).
   - G-09 AST import isolation + zero-JP scan on `src/ui/bundle_renamer_dialog.py`.
   - `src/gui.py` integration: `options_menu` ordering (indices 0, 1, 3 preserved; index 5 is `Normalize Existing Bundle Names...`), tooltip text, G-12 busy-lock/restore + blocked handler when busy, Preview→Apply→Preview Revert→Revert round-trip on a temp folder (verifying exact SHA-256 preservation, `AssetInventory` `local_path` refresh when inside `output_dir`, and zero settings/retry/completion-dialog side effects), early & mid-loop cancellation without error popup, error recovery, and late-callback safety after close/dispose.
   - Native Windows Tk layout test at `980x680` @ `tk scaling 2.0`: all action buttons (`Apply Renames`, `Revert Last Batch`, `Close`) mapped and inside viewport without scrolling, zero horizontal clipping.
2. Update existing guard tests:
   - `tests/test_gui_settings_and_presets.py`: add `"Normalize Existing Bundle Names..."` to the `options_menu` mock state dict and busy-disabled assertion (plus verify `_open_bundle_renamer_dialog()` no-op while busy).
   - `tests/test_completion_popup_and_tray.py`: add `import src.ui.bundle_renamer_dialog; assert 'PIL' not in sys.modules` to subprocess import isolation.
3. Run focused suites, native Windows Tk smoke, Ruff (`0` added), G-09 AST (`0`), zero-JP (`0`), `compileall`, full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`), sync `1.0.153` (`src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/DELTA_AND_GUI.md`, `docs/ledger/ARCHITECTURE.md`), and autonomously commit, push, open PR, wait for Windows + Ubuntu + publish CI ALL GREEN, and squash-merge to `main` (falling back to Lead only if local `gh` is unauthenticated).
