# Kyouka Implementation Plan (Rev 3 — Final Locked Blueprint, Direct Coding) — `Wishlist 2026-12-22` PR B: `Options` Menu `BundleRenamerDialog` (`v1.0.153`)

- **Date:** 2026-12-28
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Direct Implementation — **NO `/plan` Mode**, Stop Strictly at `py_compile`; critique/fix concrete source gaps inline) → Chores / Tester Agent (Test Authoring, Native Windows Tk Smoke, Static Hygiene, Version/Doc Sync, Commit, Push, PR & Autonomous Squash-Merge when All Green)
- **Live Verified Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `73a9214d5a6a23e2a17b13499da42e41299ae4f9` (**`v1.0.152`**, PR `#207` / PR A merged; `0` open PRs)
- **Supersedes:** Rev 2 (`6488d030`) — converts all open planning questions into concrete locked rules for direct execution (zero `/plan` round!) and fixes `RevertPlan` field accuracy against `73a9214d`.
- **Parent Plan Reference:** `Kyouka-Asset-Explorer-Beta/Plans/2026-12-28-canonical-bundle-renamer-and-dedup-plan.md` (`4af7b1dc`, Rev 4 §3)
- **Verified Backend & Sibling UI References:**
  - `src/bundle_renamer.py`, `src/asset_inventory.py`, `src/cli.py` (`73a9214d`)
  - `src/ui/atlas_tab.py`, `src/gui.py` (`f423619f`, `64c34b3d`)
  - `src/ui/delta_review_dialog.py` (`8483ee68`), `src/ui/manifest_inspect_dialog.py` (`db632b7d`)
- **Target Version:** Next patch after live `origin/main` (`1.0.153` if uninterrupted — recalculated and synced by Chores Agent only)
- **Status:** **Rev 3 — Final Locked Blueprint Ready for Direct PR B Coding (No `/plan` Pass)**

---

## 1. Objective & Strict Scope Boundary

Expose the merged PR A offline bundle renamer (`src/bundle_renamer.py` @ `73a9214d`) through an opt-in `Options` menu dialog (`Normalize Existing Bundle Names...`), completing `Wishlist 2026-12-22`:
- Mandatory **Preview-before-Apply** locking for both **Normalize** and **Revert** (no silent disk mutations).
- Zero backend duplication: `src/gui.py` calls `src/bundle_renamer.py` lazily on a background worker via `_run_in_background(..., show_log=False, pipeline_mode=False)`.
- Strict **G-09** import isolation, **G-12** busy locking, **A-17** complete Tk trace/timer/tooltip disposal, and **`980x680` @ `tk scaling 2.0`** viewport fit.

### Files Strictly In Scope (PR B Coding Pass — 2 Files Only)
1. **`[NEW]` `src/ui/bundle_renamer_dialog.py`** — decoupled, callback-driven `BundleRenamerDialog` (`tk.Toplevel`), frozen request snapshots, and row/filter helpers.
2. **`[MODIFY]` `src/gui.py`** — `options_menu` entry + tooltip + G-12 busy lock, `_open_bundle_renamer_dialog()`, `_BundleRenameOutcome`, `_format_bundle_rename_rows()`, `_resolve_bundle_inventory_root()`, `_run_bundle_rename_job()`, `_handle_ui_event("done", ...)` hook, and `_on_close()` disposal.

### Files Strictly Out of Scope (PR B Coding Pass)
- `src/bundle_renamer.py`, `src/local_bundle_reuse.py`, `src/asset_inventory.py`, `src/dataminer*.py`, `src/cli.py`, `priconne_asset_extractor.py`, `src/ui/download_right_panel.py`, `src/ui/atlas_tab.py`, `src/config.py`, `rename_plugin_bundles.bat`.
- `tests/*` and version/doc files (`src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/*`) — owned by **Chores / Tester Agent**.

### Non-Negotiable Guardrails
- **Strict G-09:** `src/ui/bundle_renamer_dialog.py` must import **zero** of `src.gui`, `gui`, `src.config`, `config`, `src.dataminer`, `dataminer`, `src.bundle_renamer`, `bundle_renamer`, `PIL`, `pystray`, or `UnityPy` (including under `TYPE_CHECKING`). Allowed internal imports: `.palette` (and `.tooltips` only if attaching local `HoverTooltip`s directly inside the dialog; omit `.scroll_helper` since the dialog uses native `Treeview` scrollbars without an outer scroll canvas).
- **Zero raw Japanese characters** in all new/modified lines.
- **No side effects on unrelated state:** Opening, previewing, applying, or reverting never mutates `self.settings`, `kyouka_config.json`, `failed_tasks.json`, or triggers `DownloadCompleteDialog`.
- **Lean scope (zero overengineering):** Do NOT add WAL `pending`-intent recovery UI, manual `--preview-id` textboxes, manual `inventory_root` pickers, or multi-batch dropdown editors.

---

## 2. Verified Backend Contract (`src/bundle_renamer.py` @ `73a9214d`)

Exact live signatures and frozen dataclass fields verified directly in `73a9214d`:

| Function / Type | Exact Verified Signature / Fields |
|---|---|
| `plan_bundle_renames(root, *, mode="auto", cancel_event=None)` | Returns `RenamePlan(root: Path, mode: str, items: tuple[PlannedRename, ...], warnings: tuple[str, ...])`. Read-only (no lock/journal/DB created). Missing `a/storydata` or `a/lipsyncothers` in `auto` mode appends `"Missing folder: ..."` to `warnings`. |
| `apply_bundle_renames(root, *, mode="auto", plan=None, inventory_root=None, cancel_event=None)` | Re-scans and compares `plan != current` (raises `ValueError("Rename preview changed. Preview the folder again.")` on drift). Returns `RenameReport`. Best-effort `update_bundle_local_paths` on `(inventory_root or root) / ".kyouka_asset_inventory.sqlite3"` (`timeout=0.5`); DB errors land in `warnings`. Journal save failure sets `outcome="partial"` and `error="Files moved but the undo journal could not be saved: ..."`. |
| `plan_bundle_revert(root, *, batch_id=None, cancel_event=None)` | Returns `RevertPlan(root: Path, batch_id: str, journal_path: Path, items: tuple[RevertEntryPlan, ...], warnings: tuple[str, ...])`. *(Note: `RevertPlan` carries `batch_id`, NOT `created_at_utc` or `mode`.)* Defaults to latest batch; raises `ValueError("No bundle rename batch found: latest")` if absent/empty; raises `json.JSONDecodeError`/`ValueError` on corrupt journal. |
| `revert_bundle_renames(root, *, batch_id=None, inventory_root=None, cancel_event=None)` | Pass `batch_id=cached_revert_plan.batch_id` so Revert targets the exact previewed batch. Returns `RenameReport` with `mode="revert"`. |
| `preview_report(plan)` | Converts `RenamePlan` or `RevertPlan` to `RenameReport(dry_run=True, outcome="ok", counts=..., items=..., warnings=...)`. |
| `BundleRenameCancelled(RuntimeError)` | Raised on early cancellation (or before starting a batch). **Mid-loop cancellation returns `RenameReport(outcome="cancelled", ...)`** with already-moved rows saved in the journal! |
| `RenameExecutionRow` | `(source_rel, destination_rel, family, status, size_bytes, sha256, reason)`. **Orientation note (matches `src/cli.py`):** on `revert_bundle_names`, swap display to `Current = destination_rel`, `Target = source_rel`. |

---

## 3. Locked Design of `src/ui/bundle_renamer_dialog.py`

### 3.1 Constants, Frozen Requests & Row Model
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
Status-bucket helper `_status_bucket(status: str) -> str`:
- `"rename"`, `"revert"` → `"Actionable"`
- `"renamed"`, `"reverted"` → `"Completed"`
- `"collision"`, `"skipped_unsafe"`, `"missing"`, `"modified_skip"`, `"error"` → `"Skipped / Issues"`
- `"already_canonical"` → `"Already Canonical"`
- fallback → `"All"`

### 3.2 High-DPI Safe Layout (`980x680` @ `tk scaling 2.0`)
`self.win = tk.Toplevel(parent)` — `transient(parent)`, **no `grab_set()`**:
- Pure helper `_compute_dialog_geometry(screen_w: int, screen_h: int) -> tuple[int, int, int, int]` returning `(width, height, min_w, min_h)`:
  - When `screen_w <= 0` or `screen_h <= 0`: return `(920, 580, 680, 440)`.
  - Otherwise: `avail_w = max(360, screen_w - 40)`, `avail_h = max(260, screen_h - 80)`, return `(min(920, avail_w), min(580, avail_h), min(680, avail_w), min(440, avail_h))`.
- Pure `grid()` layout on `self.win` (`columnconfigure(0, weight=1)`):
  - **Row 0 (`weight=0`) — Controls Card (`ttk.LabelFrame`, `text="Target Folder & Family"`, `padding=(6, 4)`):**
    - Row 0: `Folder:` | `root_entry` (`width=1`, `sticky="ew"`) | `btn_browse` (`"Browse..."`)
    - Row 1: `Family:` | `mode_combo` (`readonly`, display labels from `RENAME_MODE_LABELS`, `width=26`) *(keep `mode_hint` concise or omit redundant prose — tooltip carries full explanation to protect High-DPI vertical/horizontal budget!)*
    - Row 2 (compact preview buttons sub-row — avoids horizontal clipping at `scaling 2.0`): `btn_preview_rename` (`"Preview Renames"`, `style="Primary.TButton"`) | `btn_preview_revert` (`"Preview Revert"`) | right-aligned muted hint `"Dry-run first — raw bytes stay unchanged."`
  - **Row 1 (`weight=0`) — Summary, Diagnostics & Filter Strip:**
    - Row 0: `summary_label` (`summary_var`, `width=1`, expanding, dynamic `wraplength` via `<Configure>`) | `Filter:` | `filter_entry` (`width=14`) | `status_filter_combo` (`readonly`, `RENAME_STATUS_FILTERS`, `width=16`)
    - Row 1 (auto-hidden via `grid_remove()` when empty): `diagnostics_label` (`diagnostics_var`, `foreground=colors["warn"]`, `width=1`, expanding, dynamic `wraplength`, capped to first 2 entries / 360 chars + `"... See Log for details."`)
  - **Row 2 (`weight=1`) — Bounded 5-Column `ttk.Treeview` (`height=7`, `show="headings"`):**
    - Columns: `("current", "target", "family", "status", "notes")` with vertical + horizontal `ttk.Scrollbar`.
    - Generation-guarded batched rendering (`_BATCH_SIZE = 200`, `_MAX_ROWS = 20_000`, 100 ms debounced text/status filter, matching `src/ui/atlas_tab.py`).
    - *(Optional lean UX touch if trivial: `<Double-1>` copies `current` or `current -> target` to clipboard and briefly updates `status_var`.)*
  - **Row 3 (`weight=0`) — Pinned Bottom Action Bar (`action_row`, `style="Card.TFrame"`, `padding=(6, 4)`):**
    - Left: `status_label` (`status_var`, `width=1`, expanding, dynamic `wraplength`)
    - Right: `btn_cancel` (`"Cancel"`, `state="disabled"`, wired to optional `on_cancel`) | `btn_apply_rename` (`"Apply Renames"`, `style="Primary.TButton"`, `state="disabled"`) | `btn_apply_revert` (`"Revert Batch"`, `state="disabled"`) | `btn_close` (`"Close"`, command=`self.close`).

### 3.3 Explicit State Transitions, Confirmation & A-17 Disposal
Constructor signature (all side effects injected for clean standalone unit testing):
- `on_rename_request: Callable[[BundleRenameDialogRequest], None]`
- `on_revert_request: Callable[[BundleRevertDialogRequest], None]`
- `on_invalidate: Callable[[], None] | None = None`
- `on_cancel: Callable[[], None] | None = None`
- `on_closed: Callable[[], None] | None = None`
- `register_tooltip: Callable[[tk.Misc, str], None] | None = None`
- `pick_directory: Callable[..., str] | None = None`
- `confirm_action: Callable[[str, str], bool] | None = None` (default `messagebox.askyesno(..., parent=self.win)`)
- `notify_error: Callable[[str, str], None] | None = None` (default `messagebox.showerror(..., parent=self.win)`)
- `initial_dir: str = ""`
- `colors: Mapping[str, str] = COLORS`

State matrix:
- Initial open: `_ready_action = None`, `_ready_key = None`, `_ready_batch_id = None`, `_ready_actionable = 0`, `_ready_skipped = 0`, `_running = False`; `btn_apply_rename`, `btn_apply_revert`, `btn_cancel` all `disabled`.
- Edit `root_var` or `mode_label_var`: pure string invalidation (**zero** `Path.is_dir()`/`resolve()` on keystrokes!) → clears `_ready_*`, disables both Apply buttons, calls `on_invalidate()`.
- `set_running(label)`: sets `_running = True`, disables inputs, preview buttons, and Apply/Revert buttons; enables `btn_cancel` (if `on_cancel` is provided); keeps `btn_close` enabled.
- `set_preview_result(*, action, root_dir, mode, actionable_count, skipped_count=0, summary, rows, batch_id=None, diagnostics=())`: sets `_running = False`, re-enables inputs/preview buttons, disables `btn_cancel`; enables ONLY the matching Apply/Revert button when `actionable_count > 0` AND `(root_dir, mode)` matches the current inputs. When `actionable_count == 0`, both Apply buttons stay `disabled` while all skipped/colliding/missing/modified rows and `diagnostics` remain visible.
- `set_execution_result(*, action, outcome, summary, rows, batch_id=None, diagnostics=())`: sets `_running = False`, clears `_ready_*`, disables Apply/Revert/Cancel, restores inputs/preview buttons.
- `set_cancelled(action, summary=..., rows=(), diagnostics=())` and `set_error(action, message)`: set `_running = False`, clear `_ready_*`, disable Apply/Revert/Cancel, restore inputs/preview buttons.
- `apply_rename()` / `apply_revert()`: guard `not _disposed`, `not _running`, matching `_ready_action` and `_ready_key`; show `confirm_action` naming exact actionable count (plus skipped/collision count when `> 0`, and exact `batch_id` for revert); emit `apply=True` only on `True`.
- `close()` / `<Escape>`: calls `self.win.destroy()` (never dispatches rename/revert).
- Idempotent `dispose()` (wired to `<Destroy>` where `event.widget is self.win` and called by `src/gui.py::_on_close`): sets `self._disposed = True`, bumps `_render_generation`, cancels `_filter_after_id` and `_render_after_id`, removes every `(var, token)` in `_trace_bindings` (all `tk.StringVar` created with `master=self.win`), clears `_all_rows`, and invokes `on_closed()` once.

### 3.4 Explicit English Tooltips
- `root_entry` / `btn_browse`: `"Folder to scan for legacy .unity3d bundle names. Game installation directories and linked folders are rejected."`
- `mode_combo`: `"Auto scans a/storydata and a/lipsyncothers under the selected folder. Forced modes scan recursively for one family."`
- `btn_preview_rename`: `"Read-only dry-run scan. Writes no lock, journal, or database files."`
- `btn_apply_rename`: `"Rename previewed files using no-clobber rules and record an undo batch. Re-preview after editing folder or family."`
- `btn_preview_revert`: `"Read-only preview of undoing the latest recorded rename batch after verifying sizes and SHA-256."`
- `btn_apply_revert`: `"Restore the previewed batch to its original filenames. Edited, missing, or colliding files are skipped safely."`
- `btn_cancel`: `"Request cancellation of the active bundle rename or revert task."`

---

## 4. Locked Wiring in `src/gui.py`

1. **`Options` menu placement & G-12 lock:**
   - Constant `OPTIONS_NORMALIZE_BUNDLES_LABEL = "Normalize Existing Bundle Names..."`, added to `_busy_locked_options_entries`.
   - Insert immediately after the separator following `"Reload Aliases"` (preserving existing test-asserted indices `0`, `1`, `3` — resulting order: `0` Edit User Aliases, `1` Open Alias Folder..., `2` sep, `3` Reload Aliases, `4` sep, `5` **Normalize Existing Bundle Names...**, `6` Open Output Folder..., `7` sep, `8` Exit Kyouka).
   - Add matching entry in `_options_menu_tooltip_text()`.
   - Guard `_open_bundle_renamer_dialog()` with `if getattr(self, "_closing", False) or getattr(self, "_busy", False): return`; lift/focus existing open dialog instead of duplicating.
2. **Concrete rules for `_set_busy()` & tooltip lifetime (verify inline while editing, no `/plan` needed!):**
   - Check `_set_busy()` in `src/gui.py`: if it walks `self.root.winfo_children()` including child `tk.Toplevel`s, skip ONLY `self._bundle_renamer_dialog.win` (because `BundleRenamerDialog` owns its own `set_running()` / `set_preview_result()` / `set_execution_result()` / `set_error()` / `set_cancelled()` states, preventing `_set_busy` from locking `Close`/`Cancel` or wrongly re-enabling `Apply`/`Revert`).
   - Check `_ensure_tooltip_registry()` / `_explicit_widget_tooltips`: if it is a plain `dict` (strong references), attach tooltips directly inside `BundleRenamerDialog` using local `HoverTooltip` (or omit registering ephemeral dialog widgets into the permanent app dict) so destroyed dialog widgets are garbage-collected cleanly!
3. **`_handle_ui_event("done", ...)` late-cancel protection:**
   - Extend the `_AtlasOutcome` guard to cover `_BundleRenameOutcome`:
     ```python
     if isinstance(res, (_AtlasOutcome, _BundleRenameOutcome)):
         was_cancelled = res.status == "cancelled"
     ```
4. **Controller state & worker execution:**
   - Init in `__init__`: `_bundle_renamer_dialog = None`, `_bundle_rename_plan = None`, `_bundle_rename_inventory_root = None`, `_bundle_rename_generation = 0`, `_bundle_rename_active_job = False`.
   - `_resolve_bundle_inventory_root(target_dir: Path, configured_output_dir: Path) -> Path | None` runs **inside the worker thread** (`try/except (OSError, ValueError)`): returns `configured_output_dir` iff `target_dir.resolve().is_relative_to(configured_output_dir.resolve())`, else `None`. Freeze it alongside the cached plan on preview so Apply binds to the exact same DB.
   - Worker lazily imports `.bundle_renamer`, handles all 4 actions (`preview_rename`, `apply_rename` with `plan=cached_plan`, `preview_revert`, `apply_revert` with `batch_id=cached_plan.batch_id`), maps **both** raised `BundleRenameCancelled` AND returned `report.outcome == "cancelled"` into `_BundleRenameOutcome("cancelled", None, report_or_none, ...)`.
   - `done(outcome)`: clears `_bundle_rename_active_job = False`; **always** logs concise summary, `batch_id`, `report.warnings` (`"warn"`), and `report.error` (`"error"`) to Log tab + updates `self.stage_var` (even if the dialog was closed mid-run); updates dialog UI only if `not self._closing and self._bundle_renamer_dialog is dlg and not dlg.is_disposed and req_gen == self._bundle_rename_generation`.
   - `error(exc)`: clears `_bundle_rename_active_job = False` and invalidates cached plan; if active, calls `dlg.set_error(...)` and `messagebox.showerror("Error", str(exc), parent=dlg.win)` (fallback `parent=self.root`).
   - Closing dialog while `_bundle_rename_active_job` is True: does NOT cancel disk work; logs `[INFO] Bundle rename dialog closed; background task continues — click Cancel to stop.` and updates `stage_var`.
   - `_on_close()`: calls `dlg.dispose()` cleanly alongside `self._atlas_tab`.

---

## 5. Execution & Autonomous Release Split

- **Stage 1 — Smart Agent (Direct Coding, NO `/plan` Mode — Stop Strictly Before Tests):**
  - Isolated worktree `D:\Kyouka-renamer-b` on branch `feat/bundle-renamer-options-dialog` from `origin/main` @ `73a9214d` (`v1.0.152`).
  - Implement `src/ui/bundle_renamer_dialog.py` and `src/gui.py` directly against Sections 3–4 (freely flagging or fixing any real flaw/gap discovered in live `src/gui.py` within the 2-file boundary — zero overengineering!).
  - Run **ONLY** `py -3.12 -m py_compile src/ui/bundle_renamer_dialog.py src/gui.py` (no tests, no Ruff, no version/doc sync, no commit/push/PR/merge).
  - Publish handoff report to `D:\A\Kyouka-Asset-Explorer-Beta\Reports\2026-12-28-bundle-renamer-pr-b-implementation-report.md` (on `main` of `D:\A`) ending with `[HANDOFF: READY FOR TESTING & CHORES]`.
- **Stage 2 — Chores / Tester Agent (FULL GREEN AUTONOMY):**
  - Authors `tests/test_bundle_renamer_dialog.py`, updates `tests/test_gui_settings_and_presets.py` (add `"Normalize Existing Bundle Names..."` to `options_menu` mock state dict + busy check) and `tests/test_completion_popup_and_tray.py` (add `import src.ui.bundle_renamer_dialog; assert 'PIL' not in sys.modules`), runs focused suites + native Windows Tk smoke (`980x680` @ `tk scaling 2.0`), Ruff (`0` added), G-09 AST (`0`), zero-JP (`0`), `compileall`, full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`), syncs next patch version + owning docs (`src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/DELTA_AND_GUI.md`, `docs/ledger/ARCHITECTURE.md`), and autonomously commits, pushes, opens PR, waits for Windows + Ubuntu + publish CI ALL GREEN, and squash-merges to `main` (fallback to Lead only if local `gh` is unauthenticated).
