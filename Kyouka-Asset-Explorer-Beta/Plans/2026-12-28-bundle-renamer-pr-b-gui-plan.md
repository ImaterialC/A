# Kyouka Implementation Plan (Rev 2 — Tempered & Elaborated Blueprint) — `Wishlist 2026-12-22` PR B: `Options` Menu `BundleRenamerDialog` (`v1.0.153`)

- **Date:** 2026-12-28
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Senior AI Peer — Critique, Refine & Expand before Coding) → Chores / Tester Agent (Test Authoring, Native Windows Tk Smoke, Static Hygiene, Version/Doc Sync, Commit, Push, PR & Autonomous Squash-Merge when All Green)
- **Live Verified Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `73a9214d5a6a23e2a17b13499da42e41299ae4f9` (**`v1.0.152`**, PR `#207` / PR A merged; `0` open PRs)
- **Supersedes / Tempers:** Rev 1 (`da21d171`)
- **Parent Plan Reference:** `Kyouka-Asset-Explorer-Beta/Plans/2026-12-28-canonical-bundle-renamer-and-dedup-plan.md` (`4af7b1dc`, Rev 4 §3)
- **Audited Backend & Sibling UI References:**
  - `src/bundle_renamer.py`, `src/asset_inventory.py`, `src/cli.py` (`73a9214d`)
  - `src/ui/atlas_tab.py`, `src/gui.py` (`f423619f`, `64c34b3d`)
  - `src/ui/delta_review_dialog.py` (`8483ee68`), `src/ui/manifest_inspect_dialog.py` (`db632b7d`)
- **Target Version:** Next patch after live `origin/main` (`1.0.153` if uninterrupted — recalculated and synced by Chores Agent only)
- **Status:** **Rev 2 — Tempered Blueprint Open for Smart Agent Critique & Refinement** — Lead forged Rev 1 (`da21d171`) against the exact PR A backend (`73a9214d`) and sibling GUI patterns to catch 7 concrete defects/gaps early. Smart Agent is explicitly invited to verify the live `src/gui.py` seams marked below, push back on anything flawed, and expand/improve the design (keeping it lean — no WAL/overengineering!).

---

## 1. What Was Tempered From Rev 1 (`da21d171` → Rev 2)

| # | Gap / Risk Found in Rev 1 (`da21d171`) | How Rev 2 Fixes It |
|---|---|---|
| **1** | **High-DPI horizontal overflow in Row 1:** Putting `"Family:"` + 36-char `"Auto (a/storydata + a/lipsyncothers)"` + `"Preview Renames"` + `"Preview Revert"` on one horizontal line risks clipping `Preview Revert` inside `980x680` @ `tk scaling 2.0` (~920px budget, doubled font metrics). | Shorten combobox labels (`"Auto (storydata + lipsync)"`, `"Force storydata"`, `"Force lipsyncothers"`) and give `Preview Renames` / `Preview Revert` their own compact action sub-row (or wrap cleanly) with `<Configure>`-driven `wraplength` on summary/diagnostics/status labels (`width=1`, expanding column). |
| **2** | **Mid-loop cancel & `report.error` blind spot:** `src/bundle_renamer.py::_execute()` does **not** raise `BundleRenameCancelled` mid-loop; it returns `RenameReport(outcome="cancelled", ...)` with completed moves already saved. Also, journal write failure returns `outcome="partial"` with `report.error` non-`None`. Rev 1 only mapped `outcome` on raised exceptions and didn't route `report.error` in `set_execution_result()`. | Worker explicitly maps `report.outcome == "cancelled"` into `_BundleRenameOutcome("cancelled", None, report)` so `_handle_ui_event("done", ...)` preserves honest cancellation AND `done()` surfaces partial counts, `batch_id`, and `report.error` alongside `report.warnings` in both the dialog diagnostics banner and Log tab. |
| **3** | **Interaction between `KyoukaAssetExplorerApp._set_busy()` and child `tk.Toplevel`:** Rev 1 did not flag verifying whether `_set_busy(True/False)` walks into `tk.Toplevel` children of `self.root` (which could disable `Close`, retain destroyed widget refs in `_busy_widget_states`, or wrongly re-enable `Apply`/`Revert` before `on_done`/`on_error` runs). | Explicitly flag live verification of `_set_busy()` traversal in `src/gui.py` (see §4.1 & §6 Q1) and make `set_error()`/`set_execution_result()` explicitly re-sync button states from `_ready_action` and `_running`. |
| **4** | **No dialog-local `Cancel` control:** Rev 1 made the dialog non-grabbing so users could hunt for `Cancel` in the main window footer behind the dialog. | Add an optional `on_cancel: Callable[[], None] | None` callback and compact `btn_cancel` in the dialog's pinned action bar (enabled ONLY while the dialog's own job is running; non-grabbing `transient(parent)` still preserved). |
| **5** | **UI thread stall risk on `inventory_root` resolution:** Calling `.resolve()` on user-entered paths or slow network shares on the Tk thread during edits/keystrokes stalls typing (lesson learned from `AtlasTab` `78bce0d8`). | Keep edit-time invalidation 100% pure string comparison (zero filesystem `stat()`/`resolve()` on keystrokes). Resolve `inventory_root` lazily inside the dispatch/worker thread (wrapped in `try/except (OSError, ValueError)`), and freeze it alongside the cached plan so a Settings change between Preview and Apply cannot retarget a different DB silently. |
| **6** | **Closing dialog while a rename job is actively running:** Rev 1 disposed the dialog silently without telling the user whether the disk operation was cancelled or still running. | Keep the proven non-destructive behavior (closing the view never silently cancels mid-flight disk renames), and emit a clear `[INFO]` Log message + `stage_var` note (`"Bundle rename dialog closed; background task continues — click Cancel to stop."`) when closed while running. |
| **7** | **Actionable vs. non-actionable `Revert` / `Apply` states & `warnings` visibility:** When `auto` mode finds missing `a/storydata` or `a/lipsyncothers` subfolders, or `Revert` finds only `modified_skip`/`missing`/`collision` rows, the user needs clear visibility without mistakenly enabling Apply/Revert. | Keep `btn_apply_rename` / `btn_apply_revert` strictly disabled when `actionable_count == 0`, while still rendering all skipped/colliding/missing/modified rows and displaying `report.warnings` (e.g., `"Missing folder: ..."`), `report.error`, and `"No bundle rename batch found"` clearly. |

---

## 2. Objective & Strict Scope Boundary

Expose the merged PR A offline bundle renamer (`src/bundle_renamer.py` @ `73a9214d`) through an opt-in `Options` menu dialog (`Normalize Existing Bundle Names...`), completing `Wishlist 2026-12-22`:
- Mandatory **Preview-before-Apply** locking for both **Normalize** and **Revert** (zero silent mutations).
- Zero backend duplication: `src/gui.py` calls `src/bundle_renamer.py` lazily on a background worker via `_run_in_background(..., show_log=False, pipeline_mode=False)`.
- Strict **G-09** import isolation, **G-12** busy locking, **A-17** complete Tk trace/timer/tooltip disposal, and **`980x680` @ `tk scaling 2.0`** viewport fit.

### Files Strictly In Scope (PR B Coding Pass — 2 Files)
1. **`[NEW]` `src/ui/bundle_renamer_dialog.py`** — decoupled, callback-driven `BundleRenamerDialog` (`tk.Toplevel`), frozen request snapshots, and row/filter helpers.
2. **`[MODIFY]` `src/gui.py`** — `options_menu` entry + tooltip + G-12 busy lock, `_open_bundle_renamer_dialog()`, `_BundleRenameOutcome`, `_format_bundle_rename_rows()`, `_resolve_bundle_inventory_root()`, `_run_bundle_rename_job()`, `_handle_ui_event("done", ...)` hook, and `_on_close()` disposal.

### Files Strictly Out of Scope (PR B Coding Pass)
- `src/bundle_renamer.py`, `src/local_bundle_reuse.py`, `src/asset_inventory.py`, `src/dataminer*.py`, `src/cli.py`, `priconne_asset_extractor.py`, `src/ui/download_right_panel.py`, `src/ui/atlas_tab.py`, `src/config.py`, `rename_plugin_bundles.bat`.
- `tests/*` and version/doc files (`src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/*`) — owned by **Chores / Tester Agent**.

### Non-Negotiable Guardrails
- **Strict G-09:** `src/ui/bundle_renamer_dialog.py` must import **zero** of `src.gui`, `gui`, `src.config`, `config`, `src.dataminer`, `dataminer`, `src.bundle_renamer`, `bundle_renamer`, `PIL`, `pystray`, or `UnityPy` (including under `TYPE_CHECKING`). Allowed internal imports: `.palette` (and `.scroll_helper` only if actually needed — avoid pulling in `attach_subtree_mousewheel` unless a scroll canvas is genuinely required!).
- **Zero raw Japanese characters** in all new/modified source and test lines.
- **No side effects on unrelated state:** Opening, previewing, applying, or reverting never mutates `self.settings`, `kyouka_config.json`, `failed_tasks.json`, or triggers `DownloadCompleteDialog`.
- **Lean discipline (lesson from Rev 3):** Do NOT add WAL `pending`-intent recovery UI, manual `--preview-id` textboxes, manual `inventory_root` pickers, or multi-batch dropdown editors.

---

## 3. Verified Backend Contract (`src/bundle_renamer.py` @ `73a9214d`)

Exact live signatures and return contracts verified directly in `73a9214d`:

| Function / Type | Verified Contract |
|---|---|
| `plan_bundle_renames(root, *, mode="auto", cancel_event=None)` | Returns `RenamePlan(root: Path, mode: str, items: tuple[PlannedRename, ...], warnings: tuple[str, ...])`. Read-only (no lock/journal/DB created). Missing `a/storydata` or `a/lipsyncothers` in `auto` mode appends `"Missing folder: ..."` to `warnings`. |
| `apply_bundle_renames(root, *, mode="auto", plan=None, inventory_root=None, cancel_event=None)` | Re-scans and compares `plan != current` (raises `ValueError("Rename preview changed. Preview the folder again.")` on drift). Returns `RenameReport`. Best-effort `update_bundle_local_paths` on `(inventory_root or root) / ".kyouka_asset_inventory.sqlite3"` (`timeout=0.5`); DB errors land in `warnings`. Journal save failure sets `outcome="partial"` and `error="Files moved but the undo journal could not be saved: ..."`. |
| `plan_bundle_revert(root, *, batch_id=None, cancel_event=None)` | Returns `RevertPlan(root: Path, batch_id: str, journal_path: Path, items: tuple[RevertEntryPlan, ...], warnings: tuple[str, ...])`. Defaults to latest batch; raises `ValueError("No bundle rename batch found: latest")` if absent/empty; raises `json.JSONDecodeError`/`ValueError` on corrupt journal. |
| `revert_bundle_renames(root, *, batch_id=None, inventory_root=None, cancel_event=None)` | Pass `batch_id=cached_revert_plan.batch_id` so Revert targets the exact previewed batch. Returns `RenameReport` with `mode="revert"`. |
| `preview_report(plan)` | Converts `RenamePlan` or `RevertPlan` to `RenameReport(dry_run=True, outcome="ok", counts=..., items=..., warnings=...)`. |
| `BundleRenameCancelled(RuntimeError)` | Raised on early cancellation (or before starting a batch). **Mid-loop cancellation returns `RenameReport(outcome="cancelled", ...)`** with already-moved rows saved in the journal! |
| `RenameExecutionRow` | `(source_rel, destination_rel, family, status, size_bytes, sha256, reason)`. **Orientation note (matches `src/cli.py`):** on `revert_bundle_names`, swap display to `Current = destination_rel`, `Target = source_rel`. |

---

## 4. Detailed Design of `src/ui/bundle_renamer_dialog.py`

### 4.1 Constants, Frozen Requests & Row Model
```python
RENAME_MODE_LABELS: tuple[tuple[str, str], ...] = (
    ("auto", "Auto (storydata + lipsync)"),
    ("storydata", "Force storydata"),
    ("lipsyncothers", "Force lipsyncothers"),
)
RENAME_STATUS_FILTERS: tuple[str, ...] = (
    "All",
    "Actionable",
    "Completed",
    "Skipped / Issues",
    "Already Canonical",
)
BundleRenameRow = tuple[str, str, str, str, str]  # (current, target, family, status, notes)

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
Status-bucket mapping helper `_status_bucket(status: str) -> str`:
- `"rename"`, `"revert"` → `"Actionable"`
- `"renamed"`, `"reverted"` → `"Completed"`
- `"collision"`, `"skipped_unsafe"`, `"missing"`, `"modified_skip"`, `"error"` → `"Skipped / Issues"`
- `"already_canonical"` → `"Already Canonical"`
- fallback → `"All"`

### 4.2 High-DPI Safe Layout (`980x680` @ `tk scaling 2.0`)
`self.win = tk.Toplevel(parent)` — `transient(parent)`, **no `grab_set()`**:
- Screen-clamped initial geometry: compute `avail_w = max(360, screen_w - 40)`, `avail_h = max(260, screen_h - 80)`, target `min(920, avail_w) x min(580, avail_h)`, `minsize(min(680, avail_w), min(440, avail_h))` (pure helper `_compute_dialog_geometry(screen_w, screen_h)` so layout tests stay crisp and deterministic). Fallback to `(920, 580, 680, 440)` when `screen_w <= 0 or screen_h <= 0`.
- Pure `grid()` layout on `self.win` (`columnconfigure(0, weight=1)`):
  - **Row 0 (`weight=0`) — Controls Card (`ttk.LabelFrame`, `text="Target Folder & Family"`, `padding=(6, 4)`):**
    - Row 0: `Folder:` | `root_entry` (`width=1`, `sticky="ew"`) | `btn_browse` (`"Browse..."`)
    - Row 1: `Family:` | `mode_combo` (`readonly`, `RENAME_MODE_LABELS` display strings, `width=26`) + compact `mode_hint` (`Muted.TLabel`, wrapped via `<Configure>`)
    - Row 2 (compact preview buttons row — zero horizontal collision at `scaling 2.0`!): `btn_preview_rename` (`"Preview Renames"`, `style="Primary.TButton"`) | `btn_preview_revert` (`"Preview Revert"`) | right-aligned muted hint `"Dry-run first — raw bytes stay unchanged."`
  - **Row 1 (`weight=0`) — Summary, Diagnostics & Filter Strip:**
    - Row 0: `summary_label` (`summary_var`, `width=1`, expanding, dynamic `wraplength`) | `Filter:` | `filter_entry` (`width=14`) | `status_filter_combo` (`readonly`, `RENAME_STATUS_FILTERS`, `width=16`)
    - Row 1 (auto-hidden via `grid_remove()` when empty): `diagnostics_label` (`diagnostics_var`, `foreground=colors["warn"]`, `width=1`, expanding, dynamic `wraplength`, capped to first 2 entries / 360 chars + `"... See Log for details."`)
  - **Row 2 (`weight=1`) — Bounded 5-Column `ttk.Treeview` (`height=7`, `show="headings"`):**
    - Columns: `("current", "target", "family", "status", "notes")` with vertical + horizontal `ttk.Scrollbar`.
    - Generation-guarded batched rendering (`_BATCH_SIZE = 200`, `_MAX_ROWS = 20_000`, 100 ms debounced text/status filter, matching `src/ui/atlas_tab.py`).
  - **Row 3 (`weight=0`) — Pinned Bottom Action Bar (`action_row`, `style="Card.TFrame"`, `padding=(6, 4)`):**
    - Left: `status_label` (`status_var`, `width=1`, expanding, dynamic `wraplength`)
    - Right: `btn_cancel` (`"Cancel"`, `state="disabled"`, wired to optional `on_cancel`) | `btn_apply_rename` (`"Apply Renames"`, `style="Primary.TButton"`, `state="disabled"`) | `btn_apply_revert` (`"Revert Batch"`, `state="disabled"`) | `btn_close` (`"Close"`, command=`self.close`).
    *(Verify at `980x680` @ `tk scaling 2.0` that all 4 buttons + status label fit with zero horizontal clipping — Smart Agent may tune labels/padding if tighter fits cleaner!)*

### 4.3 Explicit State Transitions & Invalidation Matrix
Constructor accepts injectable callbacks for clean headless/standalone testing:
- `on_preview_rename(BundleRenameDialogRequest) -> None` (or unified `on_rename_request(BundleRenameDialogRequest) -> None`)
- `on_revert_request(BundleRevertDialogRequest) -> None`
- `on_invalidate: Callable[[], None] | None = None`
- `on_cancel: Callable[[], None] | None = None`
- `on_closed: Callable[[], None] | None = None`
- `register_tooltip: Callable[[tk.Misc, str], None] | None = None`
- `pick_directory: Callable[..., str] | None = None`
- `confirm_action: Callable[[str, str], bool] | None = None` (default `messagebox.askyesno(..., parent=self.win)`)
- `notify_error: Callable[[str, str], None] | None = None` (default `messagebox.showerror(..., parent=self.win)`)
- `initial_dir: str = ""`
- `colors: Mapping[str, str] = COLORS`

| Event | `_ready_action` / `_ready_key` | `_running` | `btn_apply_rename` | `btn_apply_revert` | `btn_cancel` | Inputs & Preview buttons |
|---|---|---|---|---|---|---|
| Initial open | `None` / `None` | `False` | `disabled` | `disabled` | `disabled` | `normal` / `readonly` |
| Edit `root_var` or `mode_label_var` | cleared + `on_invalidate()` | unchanged | `disabled` | `disabled` | unchanged | unchanged |
| `set_running(label)` | preserved until result | `True` | `disabled` | `disabled` | `normal` (if `on_cancel`) | `disabled` |
| `set_preview_result(action="rename", actionable>0, matching key)` | `("rename", (root, mode))` | `False` | **`normal`** | `disabled` | `disabled` | `normal` / `readonly` |
| `set_preview_result(action="revert", actionable>0, matching key)` | `("revert", (root, mode))` | `False` | `disabled` | **`normal`** | `disabled` | `normal` / `readonly` |
| `set_preview_result(..., actionable==0)` | `None` / `None` | `False` | `disabled` | `disabled` | `disabled` | `normal` / `readonly` |
| `set_execution_result(...)` (ok / partial) | `None` / `None` | `False` | `disabled` | `disabled` | `disabled` | `normal` / `readonly` |
| `set_cancelled(...)` | `None` / `None` | `False` | `disabled` | `disabled` | `disabled` | `normal` / `readonly` |
| `set_error(...)` | `None` / `None` | `False` | `disabled` | `disabled` | `disabled` | `normal` / `readonly` |

- **Additional guards:**
  - `preview_rename()` / `preview_revert()`: validate trimmed `root_var` non-empty via `notify_error` (zero dispatch if empty). Do **not** call `Path.is_dir()` on the Tk thread during edits; let the backend validate in the worker thread so slow shares never freeze typing.
  - `apply_rename()` / `apply_revert()`: verify `not self._disposed`, `not self._running`, `_ready_action` matches, and current `(trimmed_root, mode_code) == _ready_key`; show confirmation dialog (`confirm_action`) naming exact actionable count (and skipped/collision count if > 0, plus `batch_id` for revert); emit `apply=True` only on `True`.
  - `close()` / `<Escape>`: calls `self.win.destroy()` (never dispatches any rename/revert).
  - `dispose()` (idempotent, triggered by `<Destroy>` where `event.widget is self.win` and by `src/gui.py::_on_close`): sets `self._disposed = True`, bumps `_render_generation`, cancels `_filter_after_id` and `_render_after_id`, removes every `(var, token)` in `_trace_bindings`, clears `_all_rows`, and calls `on_closed()` once (passing/ignoring exceptions safely).

### 4.4 Explicit English Tooltips
- `root_entry` / `btn_browse`: `"Folder to scan for legacy .unity3d bundle names. Game installation directories and linked folders are rejected."`
- `mode_combo`: `"Auto scans a/storydata and a/lipsyncothers under the selected folder. Forced modes scan recursively for one family."`
- `btn_preview_rename`: `"Read-only dry-run scan. Writes no lock, journal, or database files."`
- `btn_apply_rename`: `"Rename previewed files using no-clobber rules and record an undo batch. Re-preview after editing folder or family."`
- `btn_preview_revert`: `"Read-only preview of undoing the latest recorded rename batch after verifying sizes and SHA-256."`
- `btn_apply_revert`: `"Restore the previewed batch to its original filenames. Edited, missing, or colliding files are skipped safely."`
- `btn_cancel`: `"Request cancellation of the active bundle rename or revert task."`

---

## 5. Detailed Wiring in `src/gui.py`

### 5.1 Live Seams to Verify Directly Before Editing
Smart Agent should inspect these exact spots in live `src/gui.py` (`73a9214d`):
1. **`_set_busy(busy: bool)`:** Confirm whether it walks `self.root.winfo_children()` including child `tk.Toplevel`s. If yes, avoid saving/restoring `BundleRenamerDialog` widgets (or ensure `BundleRenamerDialog` does not fight `_set_busy(False)` state restoration when a job ends or errors, and destroyed dialog widgets don't error).
2. **`_options_menu` exact entries & indices:** Confirm indices `0`, `1`, `3` stay untouched (`Edit User Aliases (user_aliases.json)...`, `Open Alias Folder...`, `Reload Aliases`) and insert `"Normalize Existing Bundle Names..."` after the separator following `"Reload Aliases"` (before `"Open Output Folder..."` and `"Exit Kyouka"`).
3. **`_options_menu_tooltip_text()`:** Add concise English tooltip text for `"Normalize Existing Bundle Names..."`.
4. **`_explicit_widget_tooltips` container type:** Confirm whether registering tooltips on ephemeral `Toplevel` widgets leaks strong references after window close (if it's a plain `dict`, either skip permanent registry or note/clean safely if small).
5. **`_handle_ui_event("done", ...)` (`src/gui.py:6834` area):** Extend the `_AtlasOutcome` late-cancel guard to cover `_BundleRenameOutcome` as well:
   ```python
   if isinstance(res, (_AtlasOutcome, _BundleRenameOutcome)):
       was_cancelled = res.status == "cancelled"
   ```

### 5.2 Controller State, `inventory_root` Snapshot & Worker Flow
- Constant: `OPTIONS_NORMALIZE_BUNDLES_LABEL = "Normalize Existing Bundle Names..."` added to `_busy_locked_options_entries`.
- Instance state initialized in `__init__`:
  - `self._bundle_renamer_dialog: BundleRenamerDialog | None = None`
  - `self._bundle_rename_plan: Any = None`
  - `self._bundle_rename_inventory_root: Path | None = None`
  - `self._bundle_rename_generation: int = 0`
  - `self._bundle_rename_active_job: bool = False`
- `_invalidate_bundle_rename_plan()`: bumps `_bundle_rename_generation`, clears `_bundle_rename_plan = None` and `_bundle_rename_inventory_root = None`.
- `_open_bundle_renamer_dialog()`:
  - Guard `if getattr(self, "_closing", False) or getattr(self, "_busy", False): return`.
  - If existing `self._bundle_renamer_dialog` is alive (`not dlg.is_disposed` and `dlg.win.winfo_exists()`): `lift()` + `focus_set()` and return (no duplicate window).
  - Default `initial_dir` = `str(self.settings.resolve_output_dir())` (wrapped safely in `try/except OSError`).
  - Wire `on_cancel=self._request_cancel` and `on_closed` (if `self._bundle_rename_active_job` is True, log `[INFO] Bundle rename dialog closed; background task continues — click Cancel to stop.` and update `stage_var`; clear `self._bundle_renamer_dialog = None` and invalidate plan).
- `_resolve_bundle_inventory_root(target_dir: Path, configured_output_dir: Path) -> Path | None` (called inside **worker thread**, never on Tk thread!):
  - Wrap `resolve()` in `try/except (OSError, ValueError)`. If `target.is_relative_to(output_dir)`, return `output_dir`; else return `None`.
- `_run_bundle_rename_job(...)`:
  - Check `if getattr(self, "_closing", False) or dlg is None or dlg.is_disposed: return`.
  - Snapshot `req_gen`, `cached_plan`, `cached_inv_root`, and `configured_output_dir` (from `self.settings.resolve_output_dir()` safely) before spawning the worker.
  - Only call `dlg.set_running(...)` and set `self._bundle_rename_active_job = True` if `not getattr(self, "_busy", False)` (matching `_run_atlas_job`!).
  - Worker lazily imports `BundleRenameCancelled, RenamePlan, RevertPlan, apply_bundle_renames, plan_bundle_renames, plan_bundle_revert, preview_report, revert_bundle_renames` from `.bundle_renamer`:
    - **Preview Rename:** `plan = plan_bundle_renames(...)` → `report = preview_report(plan)` → `_BundleRenameOutcome("ok", plan, report, inv_root)` (also records `inv_root` computed in worker so Apply uses the exact same DB binding!).
    - **Apply Rename:** assert `isinstance(cached_plan, RenamePlan)` → `report = apply_bundle_renames(..., plan=cached_plan, inventory_root=cached_inv_root, cancel_event=cancel)` → `status = "cancelled" if report.outcome == "cancelled" else "ok"` → `_BundleRenameOutcome(status, None, report, cached_inv_root)`.
    - **Preview Revert:** `plan = plan_bundle_revert(...)` → `report = preview_report(plan)` → `_BundleRenameOutcome("ok", plan, report, inv_root)`.
    - **Apply Revert:** assert `isinstance(cached_plan, RevertPlan)` → `report = revert_bundle_renames(..., batch_id=cached_plan.batch_id, inventory_root=cached_inv_root, cancel_event=cancel)` → `status = "cancelled" if report.outcome == "cancelled" else "ok"` → `_BundleRenameOutcome(status, None, report, cached_inv_root)`.
    - Catch `BundleRenameCancelled` → `_BundleRenameOutcome("cancelled", None, None, None)`.
  - `done(outcome)`:
    - Always clears `self._bundle_rename_active_job = False`.
    - Always logs concise summary, `batch_id`, every `report.warnings` entry (`"warn"`), and `report.error` (`"error"`) to Log tab + updates `self.stage_var` even if the dialog was closed mid-run!
    - Checks `active = not self._closing and self._bundle_renamer_dialog is dlg and not dlg.is_disposed and req_gen == self._bundle_rename_generation`.
    - If `active`:
      - On `outcome.status == "cancelled"`: clear cached plan, pass any partial `report` counts/rows/warnings/error into `dlg.set_cancelled(...)` (no `messagebox.showerror`!).
      - On preview: store `self._bundle_rename_plan = outcome.plan` and `self._bundle_rename_inventory_root = outcome.inv_root`, compute `actionable_count` (`counts.get("rename", 0)` or `counts.get("revert", 0)`), call `dlg.set_preview_result(...)` passing warnings as `diagnostics`.
      - On execute (`ok` / `partial`): clear cached plan, combine `([report.error] if report.error else []) + list(report.warnings)` into `diagnostics`, call `dlg.set_execution_result(...)`.
  - `error(exc)`:
    - Clears `self._bundle_rename_active_job = False` and clears cached plan.
    - If `active`, calls `dlg.set_error(action, str(exc))` and shows `messagebox.showerror("Error", str(exc), parent=dlg.win)` (fallback `parent=self.root` if closed).
- `_on_close()`: dispose `self._bundle_renamer_dialog` cleanly alongside `self._atlas_tab`.

---

## 6. Open Questions & Improvement Seams for Smart Agent Critique / Expansion

Smart Agent is explicitly encouraged to evaluate, push back on, or improve any of these points during `/plan` review (before coding):

1. **`_set_busy()` traversal over `tk.Toplevel`s in `src/gui.py`:** Does `_set_busy()` descend into `BundleRenamerDialog`? Recommend the cleanest minimal guard so `Close` and dialog-local `Cancel` stay responsive and `_set_busy(False)` never clobbers dialog button states.
2. **High-DPI layout (`980x680` @ `tk scaling 2.0`) & compact controls:** Is 3 rows in Controls Card + pinned 4-button Action Bar spacious and unclipped at `980x680` @ `tk scaling 2.0`, or is a tighter layout (e.g., shortening button labels or folding `mode_hint` into tooltip) cleaner?
3. **`_explicit_widget_tooltips` lifetime:** Does registering tooltips on ephemeral `Toplevel` widgets retain strong references after destroy? If so, propose the lightest safe cleanup or injection pattern.
4. **Optional lean UX wins (within the 2-file boundary):** Weigh whether any small usability addition is worth including (e.g., showing `batch_id` + skipped/collision count inside the Apply confirmation prompt, `Revert` preview showing batch timestamp & mode, or double-click row to copy relative path) — keep what helps real users and trim anything bloated.
5. **Test-impact verification:** Confirm whether any test besides `tests/test_gui_settings_and_presets.py` and `tests/test_completion_popup_and_tray.py` asserts exact `options_menu` indices/entries or enumerates `src/ui/*` dialog modules.

---

## 7. Verification & Autonomous Release Plan (Owned by Chores / Tester Agent After Coding)

Smart Agent stops **strictly before writing or running tests** (`py_compile` only on coding pass). Chores / Tester Agent will then:
1. Author `tests/test_bundle_renamer_dialog.py`:
   - Standalone `BundleRenamerDialog`: picker cancel, frozen snapshots, mode label↔code mapping, Preview-before-Apply lock & edit invalidation (no disk `stat()` on keystrokes), confirmation decline no-op, empty `actionable_count` keeping Apply/Revert disabled while showing skipped/missing/modified rows & warnings, `report.error` + partial diagnostics truncation, 200-row batched rendering + debounced filter + status filter, `<Escape>` no-op close, and idempotent `dispose()` / `<Destroy>` releasing all traces & timers (`trace_info() == []`).
   - G-09 AST import isolation + zero-JP scan on `src/ui/bundle_renamer_dialog.py`.
   - `src/gui.py` integration: `options_menu` indices `0`, `1`, `3` preserved & index `5` = `"Normalize Existing Bundle Names..."`, tooltip, G-12 busy lock/restore + blocked handler when busy, Preview→Apply→Preview Revert→Revert round-trip (SHA-256 preserved, forced-subfolder `inventory_root` refreshing `bundles.local_path` inside `output_dir`, zero settings/retry/completion-dialog side effects), early `BundleRenameCancelled` & mid-loop `outcome="cancelled"` preserving partial counts & `batch_id` without error popup, `report.error` journal-save partial failure surfacing, stale callback / close-mid-run logging, and dialog-local `Cancel` wiring.
   - Native Windows Tk layout test at `980x680` @ `tk scaling 2.0`: controls & pinned action buttons (`Cancel`, `Apply Renames`, `Revert Batch`, `Close`) mapped and unclipped.
2. Update `tests/test_gui_settings_and_presets.py` (add `"Normalize Existing Bundle Names..."` to `options_menu` mock dict + busy assertion) and `tests/test_completion_popup_and_tray.py` (add `import src.ui.bundle_renamer_dialog; assert 'PIL' not in sys.modules`).
3. Run focused suites, native Windows Tk smoke, Ruff (`0` added findings), G-09 AST (`0` violations), zero-JP (`0`), `compileall`, full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`), recalculate next patch version from live `origin/main` (`1.0.153` if uninterrupted), sync `src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/DELTA_AND_GUI.md`, `docs/ledger/ARCHITECTURE.md`, and autonomously commit, push, open PR, wait for Windows + Ubuntu + publish CI ALL GREEN, and squash-merge to `main` (falling back to Lead only if local `gh` is unauthenticated).
