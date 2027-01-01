# Implementation Plan — Marathon Track 6 of 6 (Final Coding Track — Rev 2, Live-Tempered)
## GUI Lifecycle, Event Ordering, `_set_busy` Toplevel Isolation, Scroll/Tooltip Teardown & UI Hygiene (`S08` + `S09` + `S10` + GUI `S06`)

- **Target Repository:** `ImaterialC/Kyouka-Asset-Explorer`
- **Shared Marathon Worktree & Branch:** `D:\Kyouka-audit-marathon` · `fix/v1-1-7-audit-remediation-marathon` (continuing directly on top of Track 5 `checkpoint(5/6)` and Track 4 `checkpoint(4/6)` `1f1174f8`).
- **Revision:** **Rev 2 (Live-Source Tempered)** — verified directly against live commits `ba71a54b` (`v1.0.147`), `f6df1ad3`, `e71abdf4`, `8483ee68`, `71084b0f`, `f423619f`, `da5552f6`, `fe7f32c3`, `81fcce33`, `06e8f993`, and Track 4 `1f1174f8` to lock 14 concrete compatibility traps before coding.
- **Audit Evidence Closed by Track 6:**
  - `S08`: `GPT R-01`..`R-05`, `Qwen F-01`..`F-04`, `F-07`..`F-12`.
  - `S09`: `GPT S09-01`, `S09-02`, `S09-04`, `Qwen R2`, `R3`, `R4`, `R6`, `R9`, `R11`.
  - `S10`: `GPT S10-01`..`S10-04`, `Qwen S10-02`, `S10-04`, `S10-05`, `S10-11`.
  - `S06` (GUI-owned items deferred from Track 5): `Qwen S06-02` (mixed CDN union in Download dropdown), `Qwen S06-03` (built-in preset name reservation wired to Track 5's `save_user_preset`).
- **Explicitly Excluded / Deferred (Do NOT Change in Track 6):**
  - Do NOT perform a big-bang rewrite of `src/gui.py` (retiring the 107–160 alias facade or extracting `LifecycleController`/`VersionController` is reserved for Wave 4 P3).
  - Do NOT touch Track 4's `exact_column_filter=request.exact_column_filter` wiring in `src/gui.py` (`1f1174f8`).
  - Do NOT break any existing `src/ui/` G-09 direct isolation contract (`0` imports of `src.gui`, `UnityPy`, `PIL`, `pystray` at module level).
  - Do NOT author/run `unittest`/`pytest` suites, bump `1.1.7`, edit root docs, or push/PR (all handed off to the Final Consolidated Chores/Tester Session immediately after Track 6).

---

## 1. Live-Verified Defects, Locked Compatibility Traps (14 Traps) & Exact Specifications

### 1.1 GUI Core Event Ordering, Quick Download `\\n`, `_set_busy` Isolation & `_on_close` Safety (`src/gui.py` — `GPT R-01`..`R-05`, `Qwen F-01`..`F-04`, `F-07`..`F-10`, `F-12`, `S09 R2`)

1. **Quick Download literal `\n` (`Qwen F-01` — `src/gui.py:8082-8088`):**
   - Replace double-escaped `\\n` inside the f-strings of `messagebox.askyesno("Confirm Quick Download", ...)` with real `\n`.

2. **Completion overtaking >80 queued `stage`/`progress` events + Log Preservation (`GPT R-01`, `R-02`, `Qwen F-08` — `src/gui.py:7390-7736`):**
   - **LOCKED TRAP (`object.__new__` & legacy direct-call test compatibility):** Existing GUI tests call `app._handle_ui_event("stage", "...")`, `app._handle_ui_event("progress", (done, total, label))`, or `app._handle_ui_event("done", (on_done, res))` directly with raw legacy payloads, and construct `app = object.__new__(KyoukaAssetExplorerApp)` without `__init__`.
   - **Exact fix:**
     - Introduce a tiny private wrapper `@dataclass(frozen=True) class _RunScopedPayload: run_token: int; data: Any` (never alter raw tuple arities!).
     - Stamp `_RunScopedPayload(run_token, payload)` on `stage`, `progress`, `done`, and `error` events emitted by `_run_in_background`.
     - Inside `_handle_ui_event`: if `isinstance(payload, _RunScopedPayload)`, verify `payload.run_token == getattr(self, "_active_run_token", payload.run_token)` (and for `stage`/`progress` also verify `getattr(self, "_busy", True)`). Discard stale events silently; otherwise unwrap `payload = payload.data`. Legacy unwrapped payloads continue to work unchanged.
     - Route `"log"` events into a separate bounded queue `self._ui_log_queue: queue.Queue[tuple[str, Any]] = queue.Queue(maxsize=5000)` (lazily resolved via `getattr` so `object.__new__` instances stay safe) and drain it in `_drain_queue()` alongside `_ui_queue`, tracking `_dropped_log_events` separately from `_dropped_ui_events` under `_ui_drop_lock` so progress bursts NEVER evict diagnostic log records and `_purge_stale_ui_progress_events()` only drains progress/stage items.

3. **`_set_busy()` Re-entrancy Lockup & `Toplevel` Ownership Isolation (`GPT R-04`, `Qwen F-02`, `F-03` — `src/gui.py:7195-7288`):**
   - **LOCKED TRAP (`tests/test_atlas_tab.py:553-577` `object.__new__` seam):** Tests construct `app = object.__new__(KyoukaAssetExplorerApp)` with only `app.root`, `app.btn_cancel`, `app._busy_widget_states = []` (no `_busy` or `_busy_ui_applied` pre-initialized).
   - **Exact fix:**
     - Always update `self._busy = bool(busy)` first.
     - Track widget-lock application separately via `applied = bool(getattr(self, "_busy_ui_applied", False))`:
       - If `busy and applied`: return early (prevents nested `_set_busy(True)` from overwriting `_busy_widget_states` with `"disabled"`!).
       - If `not busy and not applied`: still restore `options_menu` if `_saved_options_menu_states` is non-empty and call `renamer.set_app_busy(False)` if present, then return early.
       - Set `self._busy_ui_applied = bool(busy)`.
     - Inside the `busy=True` widget walk: check `if isinstance(widget, tk.Toplevel): continue` **before** `stack.extend(widget.winfo_children())` so `_set_busy(True)` NEVER descends into or disables independent dialogs (`SupportAuthorDialog`, `MetadataUnityCrossRefDialog`, `MetadataAssetMatchesDialog`, `QuickGuide`, `CompletionDialog`, `ManifestInspectDialog`, `DeltaReviewDialog`, `BundleRenamerDialog`, or inventory popups).
     - Remove `db_browser_tab.close_aux_windows()` from `_set_busy(True)` — `_run_db_browser_job()` already closes DB Browser aux popups right before starting DB Browser work, so unrelated downloads/previews must not destroy open DB Browser popups.
     - Keep explicit `renamer.set_app_busy(busy)` notification (paired with `S10-04` below).

4. **`_on_close` / `_finish_close` Guarded Disposal Chain (`Qwen F-07` — `src/gui.py:9694-9797`):**
   - **LOCKED TRAP (`v1.0.147` `ba71a54b` bounded 15s drain contract):** Do **NOT** insert a blocking `messagebox.askyesno(...)` inside `_wait_for_cancelled_task_before_close()` when `CLOSE_DRAIN_TIMEOUT_SECONDS` expires — `v1.0.147` (`docs/ledger/DELTA_AND_GUI.md`) and restored shutdown tests patch `CLOSE_DRAIN_TIMEOUT_SECONDS = 0.01` and require deterministic bounded exit (the second-close `messagebox.askyesno("Force Exit", ...)` already provides the manual user prompt!).
   - **Exact fix:**
     - Extract a shared `_dispose_for_close()` helper invoked in **BOTH** `_on_close()` (immediate exit) AND `_finish_close()` (post-drain exit — previously `_finish_close()` skipped `atlas_tab`/`db_browser_tab`/`renamer`/`_supersede_probe`!).
     - Inside `_dispose_for_close()`, wrap every individual teardown step (`atlas_tab.dispose()`, `db_browser_tab.dispose()`, `renamer.close()`, `explorer_tab.dispose()`, `download_tab.dispose()`, `settings_tab.dispose()`, `preview_tab.dispose()`, `_completion_dialog`, `_support_dialog`, `_supersede_probe()`, `tray.stop()`) in its own `try/except Exception` block so one failing widget can NEVER abort shutdown and leave a zombie window with `_closing=True`.
     - Ensure `self.root.destroy()` runs in `finally:` guarded with `suppress(tk.TclError)`.

5. **UX-04 Probe Stranding, Stale Completion Dialog, Keystroke I/O & Inventory Debounce (`Qwen F-04`, `F-09`, `F-10`, `F-12`, `S09 R2`, `GPT R-05`):**
   - **`_start_automatic_probe` / `_finish_automatic_probe` (`Qwen F-04`):** When `_AUTOMATIC_SLOT.acquire(blocking=False)` fails (slot contention) or a stale probe is dropped while `self._refresh_requested` is `True` and idle, schedule a single bounded retry (`self.root.after(1000, ...)` tracked in `self._probe_retry_after_id` and cancelled on close/version-pin/new probe) so the header never strands at `"Check failed · Retry"`.
   - **`_show_completion_dialog()` (`Qwen S09 R2`, `gui.py:8826`):** Clear `self._pending_completion_data = None` whenever a completion dialog is shown directly so an older deferred completion from a prior minimized run can never resurface on a later minimize->restore.
   - **Zero keystroke `Path.resolve()` (`Qwen F-09`):** Add a drift-proof 1-entry cache `(raw_output_dir, APP_ROOT) -> resolved_str` helper used by `_current_preview_key()` so typing in filter fields never calls `Path.resolve()` on every keystroke while still recomputing automatically whenever `settings.output_dir` or `APP_ROOT` changes (zero manual invalidation sites needed!).
   - **`_bind_inventory_filter` debounce (`GPT R-05`, `gui.py:563-591`):** Keep the initial `refresh()` synchronous so the dialog opens populated immediately, then debounce subsequent `StringVar` `"write"` edits by `120 ms` via `win.after(120, ...)`, cancelling any pending handle on each new edit AND inside `cleanup()` (`<Destroy>` / `close()`).
   - **Small cleanups (`Qwen F-10`, `F-12`):** Remove the unreachable `if not self._cancel_event.is_set():` dead branch in `_request_cancel()`; wrap `_save_log()` file write in `try/except OSError as exc:` showing `messagebox.showerror("Save Log Failed", str(exc), parent=self.root)`.

6. **GUI-Side `S06` Polish (`Qwen S06-02`, `S06-03` — verify Track 5 `checkpoint(5/6)` first!):**
   - **Built-in preset name reservation (`Qwen S06-03`):** Inspect live `src/preset_store.py::save_user_preset` signature from `checkpoint(5/6)` first, then pass `reserved_names=[p["label"] for p in PRESETS]` (matching the exact parameter name landed in Track 5) from `_save_current_preset()`.
   - **Preserve mixed CDN unions in Download dropdown (`Qwen S06-02`, `gui.py:6989-6999`):** In `_set_cdn_path_filter_value()` / `_cdn_path_filter_value()`, when an exact valid multi-root union like `"a/|v/|b/|s/"` or `"a/|m/"` is applied (from Manifests, Explorer, or a saved preset), store it in `self._custom_cdn_path_filter` and display `f"Mixed ({canonical})"` in `cdn_path_display_var` instead of silently widening it to `"*"` (`All CDN Paths`). Return `self._custom_cdn_path_filter` when the display var matches that mixed label, and clear `self._custom_cdn_path_filter` whenever a standard `CDN_PATH_CHOICES` option is selected.

---

### 1.2 Fix `WeakKeyDictionary` Tooltip Retention & Tcl `bind_class` Command Leaks (`src/gui.py`, `src/ui/glossary_aliases_panel.py`, `src/ui/scroll_helper.py`, `src/ui/quick_guide_dialog.py` — `GPT S08 R-03`, `S10-01`, `S10-02`)

7. **Break `WeakKeyDictionary` / `HoverTooltip` strong-value key cycles (`GPT S08 R-03`, `S10-02`):**
   - **`src/gui.py::_register_widget_tooltip` (`L837-866`):** Store plain `str` `text` in `registry[widget]` (NOT a closure capturing `widget`!). When instantiating `HoverTooltip(widget, ...)`, pass a provider backed by `weakref.ref(widget)` (or `event.widget` lookup) rather than `target=widget` strong default arg, and preserve compatibility when tests set `app._explicit_widget_tooltips = {}` (plain `dict`).
   - **`src/ui/glossary_aliases_panel.py:567-572` (`S10-02`):** Capture only `status_var = widgets.status_var` inside the status-label tooltip provider instead of closing over the full `widgets` dataclass (which owns `status_label`, its own weak key).

8. **Delete Tcl `bind_class` command tokens on cleanup (`GPT S10-01`):**
   - **`src/ui/scroll_helper.py:151-190, 269-298`:**
     - **LOCKED TRAP (`_AtlasCanvas` double-delete & fake-canvas tests):** `AtlasTab._AtlasCanvas` already overrides `unbind_class()` to delete tokens, and unit tests pass fake canvases whose `bind_class()` may return `None` and lack `_root()`.
     - Store every non-empty `str` token returned by `bind_class(...)` in `self._class_binding_tokens: list[tuple[str, str]]`.
     - In `cleanup()`: unbind each sequence via `unbind_class(self.bindtag, seq)`, then for each stored token call `root.deletecommand(token)` (via `getattr(self.canvas, "_root", None)`), wrapped in `try/except (tk.TclError, AttributeError): pass`, and clear `self._class_binding_tokens` idempotently so double-cleanup and `_AtlasCanvas` are both 100% safe.
   - **`src/ui/quick_guide_dialog.py:196-231`:** Either reuse `attach_subtree_mousewheel(canvas, inner)` from `.scroll_helper` (calling `controller.cleanup()` on `<Destroy>`) OR capture all 3 `bind_class` return tokens and call `deletecommand(token)` safely in `_cleanup_guide_bindtag` (see §3 Critique #3).

---

### 1.3 UI Workflows, Dialogs, High-DPI Clamping & Transitive G-09 Hygiene (`src/ui/*`, `assets/{splash,icon}.py` — `S09` + `S10` + `S08 F-11`)

9. **`src/ui/delta_review_dialog.py` Pre-indexed Search, Hybrid Debounce & Screen Clamping (`GPT S09-02`, `S09-04`):**
   - **LOCKED TRAP (`tests/test_delta_review_dialog.py:99-104, 135-138`):** Restored real-Tk tests call `dialog.search_var.set("ev_003"); root.update()` immediately without sleeping 150 ms!
   - **Exact fix:**
     - Precompute normalized lowercase searchable strings `_search_haystacks: tuple[str, ...]` once in `__init__` (using the exact same fields as `delta_review_page_indices` so match behavior is 100% identical while eliminating repeated string formatting).
     - Add optional `search_debounce_ms: int | None = None`: default `None` uses `0` ms (immediate) when `len(self._targets) <= 1_000` (sub-millisecond with precomputed haystacks, keeping synchronous tests 100% green!) and `140` ms when `len(self._targets) > 1_000`. Cancel `_search_after_id` on new edit, `render_page()`, `change_page()`, `set_all()`, and `dispose()`.
     - Clamp dialog geometry (`1240x700`) and `minsize` (`900x520`) against `winfo_screenwidth() - 40` / `winfo_screenheight() - 80` (matching `BundleRenamerDialog._compute_dialog_geometry`), and clamp `notes` label `wraplength` to `max(300, width - 80)`.

10. **`src/ui/explorer_tab.py` Tail-Preserving Breadcrumbs & Bounded Chip Overflow (`Qwen S09 R3`, `R4`):**
    - **Tail-preserving breadcrumb (`R3`):** When `len(path) > BREADCRUMB_SLOT_COUNT` (`4`), preserve the **last `BREADCRUMB_SLOT_COUNT - 1` (3) segments** (so the active deep folder is ALWAYS shown!) with a clickable `"…"` overflow segment at slot 0 jumping to the immediate hidden parent (or root), keeping the exact segment return structure expected by callers.
    - **Bounded chip overflow (`R4`):** In `compute_chip_grid_layout`, stop placing chips beyond `max_width` on the final row (`row == row_cap - 1`), keeping existing callers compatible and surfacing overflow cleanly (e.g., `"+N"` indicator or tooltip) instead of clipping buttons off-screen.

11. **`src/ui/metadata_tab.py` Recovery Placeholder Reset (`GPT S10-03`):**
    - **LOCKED TRAP (preserve live search results on idempotent `available=True`):** In `apply_metadata_availability(True, ...)`:
      - Reset `count_var` to `"Master DB ready — choose a category and search."` **only if** `count_var.get() == METADATA_DB_MISSING_COUNT`.
      - Reset `detail_text` to `"Select a matching database record to inspect its complete fields."` **only if** current text (`try/except (tk.TclError, AttributeError)`) equals `METADATA_DB_MISSING_DETAIL` (leaving active user search results untouched!).

12. **`src/ui/bundle_renamer_dialog.py` Preview Invalidation on App-Busy (`GPT S10-04`) & `src/ui/metadata_dialogs.py` `is_open()` (`Qwen S10-05`):**
    - In `BundleRenamerDialog.set_app_busy(busy)`: guard `if self._disposed: return`; when `busy` is `True` and `not self._running` and `self._ready_preview is not None`, clear `self._ready_preview = None`, invoke `self._on_invalidate()`, and set `self._status = "Preview cleared while another task runs — preview again when ready."` + `self.status_var.set(self._status)` before `_sync_controls()`. (When the renamer itself starts a job, `set_running()` already set `_running = True` and `_ready_preview = None` before `_set_busy(True)` runs!)
    - In `src/ui/metadata_dialogs.py`: add `is_open(self) -> bool` on `MetadataAssetMatchesDialog` (mirroring `MetadataUnityCrossRefDialog.is_open()`).

13. **`src/ui/completion_dialog.py` & `src/ui/progress_telemetry.py` (`Qwen S09 R6`, `R9`, `R11`):**
    - In `completion_dialog.py`: scale `duration_label` and `cdb_detail_label` `wraplength` with `dpi_scale` (matching `chars_per_line`), change `format_total_download_size` MB->GB threshold from `1000` to `1024` (binary GiB parity with telemetry footer), and log `_try_gif` fallback exceptions via `logging.getLogger(__name__).debug(...)`.
    - In `progress_telemetry.py`: clamp `value` to `[0.0, maximum]` inside `ProgressBarFacade.configure()` (matching `reset()`).

14. **Package-Level & Transitive G-09 Hygiene + Frozen Asset Hardening (`GPT S09-01`, `Qwen S10-02/04/11`, `S08 F-11`):**
    - **`src/ui/download_right_panel.py`:** Replace `from ..cdn_explorer_tree import format_bytes` with a pure `format_bytes` helper in `src/ui/palette.py` (breaking the transitive `download_tab -> download_right_panel -> cdn_explorer_tree -> intent_resolver -> src.config` chain!).
    - **`src/ui/palette.py` + `src/ui/glossary_aliases_panel.py` + `src/ui/explorer_tab.py`:** Move `DEFAULT_EXPLORER_BORDER_COLOR`, `DEFAULT_EXPLORER_SURFACE_COLOR`, and `build_bordered_tree_frame` into `src/ui/palette.py` (re-exporting them from `explorer_tab.py` for full backward compatibility) so `glossary_aliases_panel.py` no longer imports the 129 KB `explorer_tab.py`.
    - **`src/ui/spine_tab.py`:** Replace `from src.glossary import decode_unit_id` with `from ..glossary import decode_unit_id`.
    - **`src/ui/__init__.py`:** Convert eager sibling imports into lazy PEP 562 `__getattr__(name)` + `__dir__()` caching resolved symbols in `globals()[name]` and preserving 100% of `__all__` (so `import src.ui.download_tab` or `import src.ui.atlas_tab` loads zero `src.config`, `src.gui`, `UnityPy`, `PIL`, or `pystray`!).
    - **`assets/splash.py`:** Guard `ASSET_DIR.iterdir()` in `_discover_splash_images()` with `try/except OSError: return []`.
    - **`assets/icon.py`:** Move `import math` to module top; reject symlink/reparse on `%TEMP%/kyouka_asset_explorer_icon.ico`; if `icon_path` is missing, 0-byte, or fails `window.iconbitmap(default=str(icon_path))`, atomically write via `tempfile.mkstemp(..., dir=icon_path.parent)` + `os.replace()` and retry `iconbitmap` once. Check `src/gui.py` for any duplicate `apply_window_icon(self.root)` call and deduplicate if redundant.

---

## 2. Files Strictly in Scope (Track 6 of 6)

- `src/gui.py`
- `src/ui/__init__.py`
- `src/ui/palette.py`
- `src/ui/scroll_helper.py`
- `src/ui/quick_guide_dialog.py`
- `src/ui/delta_review_dialog.py`
- `src/ui/explorer_tab.py`
- `src/ui/download_right_panel.py`
- `src/ui/metadata_tab.py`
- `src/ui/metadata_dialogs.py`
- `src/ui/bundle_renamer_dialog.py`
- `src/ui/glossary_aliases_panel.py`
- `src/ui/completion_dialog.py`
- `src/ui/progress_telemetry.py`
- `src/ui/spine_tab.py`
- `assets/splash.py`
- `assets/icon.py`

**Strictly OUT OF SCOPE for Track 6:**
- Any non-UI backend file (`src/dataminer.py`, `src/cdb_*`, `src/db_*`, `src/delta_update.py`, `src/cli.py`, `src/config.py`, `src/preset_*`, etc.).
- Any `tests/*` edits/runs, version/doc bumps (`src/__init__.py`, `README.md`, `LEDGER.md`, `ROADMAP.md`, `IMPLEMENTATION_STATUS.md`), `git push`, PR, or merge — all owned by the Final Consolidated Chores Session right after Track 6.

---

## 3. Open Critique & Alternative Solutions Space for Smart Agent (Senior AI Peer)

Smart Agent is explicitly invited to inspect live files on top of `checkpoint(5/6)` and **challenge, simplify, or propose a cleaner solution** on any of these design points:

1. **`_set_busy(True)` skipping all `tk.Toplevel`s (`GPT R-04` / `Qwen F-02`):** Verify every open `Toplevel` in `src/gui.py` (`MetadataUnityCrossRefDialog`, `MetadataAssetMatchesDialog`, `SupportAuthorDialog`, `ManifestInspectDialog`, etc.) to confirm `_run_in_background()` single-flight gating prevents any conflicting worker launch while keeping Close/Escape/read-only controls responsive.
2. **Lazy PEP 562 `src/ui/__init__.py` & `mock.patch` safety:** Verify every `from src.ui import ...` and `import src.ui` consumer in `src/gui.py` and `tests/test_completion_popup_and_tray.py` so lazy `__getattr__` with `globals()[name]` caching introduces zero `AttributeError` or patch regression.
3. **`quick_guide_dialog.py` reusing `scroll_helper.py` vs local 3-token `deletecommand`:** Weigh replacing Quick Guide's bespoke wheel block with `attach_subtree_mousewheel(canvas, inner)` vs storing + deleting the 3 tokens locally (preserving the `else: canvas.bind(...)` fallback if any fake-widget test exercises it). Pick the cleaner, lower-risk option.
4. **Explorer chip overflow (`Qwen S09 R4`):** Inspect all call sites of `compute_chip_grid_layout` in `src/ui/explorer_tab.py` and choose the cleanest way to prevent chips overflowing past `max_width` on row 4 without breaking pure helper contracts.
5. **Tooltip `HoverTooltip` cycle audit (`GPT S08 R-03`):** Inspect `src/ui/tooltips.py` alongside `src/gui.py:837-866` — confirm whether `HoverTooltip` itself holds `self.widget` while `widget._kyouka_tooltip_instance` holds `self` (creating a 2-object cycle that GC collects vs a `WeakKeyDictionary` value->key pin that blocks weak-key eviction), and ensure both `_register_widget_tooltip` and `_bind_tooltip_provider` let destroyed widgets collect cleanly.
6. **Review-integrity asymmetry on plain Download (`Qwen F-05`):** Inspect `_start_download_guarded()` (`gui.py:8494-8558`) — decide whether an invalidated preview after deferred TruthVersion adoption should keep the passive warning + re-resolve or prompt briefly without breaking intentional skip-preview workflows.

---

## 4. Track 6 Completion & Checkpoint Contract (Final Coding Track — Tests Deferred to Chores)

1. Verify syntax & G-09 hygiene ONLY (do NOT run `unittest` or `pytest`):
   - `py -3.12 -m py_compile` on every modified `.py` file in Track 6.
   - `py -3.12 -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon"`
   - Fresh-interpreter transitive G-09 check: `py -3.12 -c "import sys, src.ui.download_tab; bad=[m for m in ('src.config','src.gui','UnityPy','PIL','pystray') if m in sys.modules]; assert not bad, bad; print('Transitive G-09 PASS')"`
   - `git diff --check` and confirm zero raw Japanese characters in all modified lines.
2. Create ONE clean local checkpoint commit in `D:\Kyouka-audit-marathon` on `fix/v1-1-7-audit-remediation-marathon`:
   - `checkpoint(6/6): harden GUI event ordering, _set_busy Toplevel isolation, scroll/tooltip cleanup, and UI hygiene`
   - Do **NOT** `git push`, open a PR, or merge.
3. Publish the final coding handoff report to `D:\A\Kyouka-Asset-Explorer\Reports\2027-01-01-track6-implementation-report.md` (on `main` of `D:\A`) ending with `[HANDOFF: ALL 6 TRACKS COMPLETE — READY FOR FINAL CONSOLIDATED TESTING & CHORES]`, listing all 6 checkpoint SHAs (`1/6`..`6/6`), changed files in Track 6, design calls on §3 critique items, and the Remaining Verification checklist for the Final Chores/Tester Session.
