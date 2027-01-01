# Implementation Plan — Marathon Track 6 of 6 (Final Coding Track)
## GUI Lifecycle, Event Ordering, `_set_busy` Toplevel Isolation, Scroll/Tooltip Teardown & UI Hygiene (`S08` + `S09` + `S10` + GUI `S06`)

- **Target Repository:** `ImaterialC/Kyouka-Asset-Explorer`
- **Shared Marathon Worktree & Branch:** `D:\Kyouka-audit-marathon` · `fix/v1-1-7-audit-remediation-marathon` (continuing directly on top of Track 5 `checkpoint(5/6)`).
- **Audit Evidence Closed by Track 6:**
  - `S08`: `GPT R-01`..`R-05`, `Qwen F-01`..`F-04`, `F-07`..`F-12`.
  - `S09`: `GPT S09-01`, `S09-02`, `S09-04`, `Qwen R2`, `R3`, `R4`, `R6`, `R9`, `R11`.
  - `S10`: `GPT S10-01`..`S10-04`, `Qwen S10-02`, `S10-04`, `S10-05`, `S10-11`.
  - `S06` (GUI-owned items deferred from Track 5): `Qwen S06-02` (mixed CDN union in Download dropdown), `GPT S06-05` / `Qwen S06-03` (built-in preset name reservation & bounded UI lock handling).
- **Explicitly Excluded / Deferred (Do NOT Change in Track 6):**
  - Do NOT perform a big-bang rewrite of `src/gui.py` (deleting the 107–160 alias facade or extracting `LifecycleController`/`VersionController` is reserved for Wave 4 P3 after all functional bugs are shipped and verified).
  - Do NOT break any existing `src/ui/` G-09 direct isolation contract (`0` imports of `src.gui`, `UnityPy`, `PIL`, `pystray` at module level).
  - Do NOT author/run `unittest`/`pytest` suites, bump `1.1.7`, edit root docs, or push/PR (all handed off to the Final Consolidated Chores/Tester Session immediately after Track 6!).

---

## 1. Live-Verified Defects, Compatibility Traps & Exact Design Specifications

### 1.1 GUI Core Event Ordering, Quick Download `\\n`, `_set_busy` Isolation & `_on_close` Safety (`src/gui.py` — `GPT R-01`, `R-02`, `R-03`, `R-04`, `R-05`, `Qwen F-01`..`F-04`, `F-07`..`F-10`, `F-12`, `S09 R2`)
**Live evidence (`src/gui.py` @ `81fcce33`, verified by both S08 audits):**
1. **Quick Download literal `\n` (`Qwen F-01 Low [SANDBOX-PROVEN]`, `gui.py:8082-8088`):** Double-escaped `\\n` inside f-strings in `messagebox.askyesno("Confirm Quick Download", ...)` prints literal `\n` on one mangled line.
   - **Fix:** Replace `\\n` with real `\n` across `L8082-8088`.
2. **Completion overtaking queued `stage`/`progress` events (`GPT R-01 Med [SANDBOX-PROVEN]`, `Qwen F-08 Low`, `gui.py:7390-7716`):** `_drain_queue` drains up to 80 items from `_ui_queue`, then processes `_ui_control_queue` (`done`/`error`), while `_handle_ui_event` checks no `run_token` on `stage`, `progress`, `done`, or `error`. When >80 activity events are queued, stale progress events apply on the *next* 60 ms poll *after* `done`, making an idle app look active!
   - **Fix:**
     - Stamp `run_token` into every `stage`, `progress`, `done`, and `error` event payload (keeping backward-compatible tuple unpacking if any internal caller sends legacy payloads without a token).
     - Inside `_handle_ui_event`: discard any `stage` or `progress` event whose `run_token != self._active_run_token` (or when `not self._busy`), and ignore stale `done`/`error` events whose `run_token != self._active_run_token`.
   - **Log preservation on `_ui_queue` overflow (`GPT R-02 Low`, `gui.py:7437-7455`):**
     - Route `log` events to a dedicated bounded queue (`_ui_log_queue`, or prefer evicting only replaceable `stage`/`progress` items when `_ui_queue` is full) so diagnostic log records are never silently evicted by progress bursts, and count any dropped logs accurately in `_purge_stale_ui_progress_events` (`Qwen F-08`).
3. **`_set_busy()` re-entrancy lockup & `Toplevel` sweep (`GPT R-04 Low`, `Qwen F-02`, `F-03 Med`, `gui.py:7195-7288`):**
   - **Re-entrancy bug (`F-03`):** Calling `_set_busy(True)` twice without an intervening `False` overwrites `_busy_widget_states` with `"disabled"`, permanently bricking controls on `_set_busy(False)`.
   - **`Toplevel` sweep (`R-04` / `F-02`):** `stack = list(self.root.winfo_children())` descends into every open `Toplevel` except `renamer.win`, disabling Close buttons on independent dialogs (`MetadataUnityCrossRefDialog`, `QuickGuide`, `CompletionDialog`, and potentially soft-locking modal `SupportAuthorDialog`).
   - **Fix:**
     - Guard `_set_busy(busy)` against redundant/nested transitions (`if bool(busy) == bool(getattr(self, "_busy_ui_applied", False)): return`, setting `_busy_ui_applied = bool(busy)` — keeping menu-state restoration symmetric).
     - Inside the `busy=True` widget walk: skip ALL `tk.Toplevel` children (`if isinstance(widget, tk.Toplevel): continue`) so the busy sweep only locks widgets owned by the main window, NEVER independent dialogs! Keep explicit `renamer.set_app_busy(busy)` notification (and keep `db_browser_tab.close_aux_windows()` inside `_run_db_browser_job()` rather than force-closing DB Browser popups during unrelated downloads!).
4. **`_on_close` unguarded dispose chain & unconsented 15s auto-destroy (`Qwen F-07 Med`, `gui.py:9694-9797`):**
   - Wrap each disposal call (`atlas_tab.dispose()`, `db_browser_tab.dispose()`, `renamer.close()`, `explorer_tab.dispose()`, `download_tab.dispose()`, `_supersede_probe()`, `tray.stop()`) in individual `try/except Exception` blocks so an error in one widget can NEVER abort `_on_close` and leave `_closing=True` as a zombie window.
   - At the 15s `CLOSE_DRAIN_TIMEOUT_SECONDS` boundary (`L9787-9791`): when `not force_quit`, ask the user via `messagebox.askyesno("Background Task Still Stopping", ...)` whether to force-exit immediately (risking partial outputs) or continue waiting another 15s (resetting deadline), instead of silently destroying the app mid-write.
5. **UX-04 Probe Stranding, Stale Completion Dialog & Keystroke `Path.resolve()` (`Qwen F-04`, `F-09`, `F-12`, `S09 R2`):**
   - In `_start_automatic_probe()` slot-contention branch (`L7827-7831`) and `_finish_automatic_probe()` stale-probe drop (`L7844`): schedule a bounded idle retry (`self.root.after(1000, self._try_adopt_probe)` / `_schedule_adoption()`) so `_refresh_requested=True` never strands the header at `"Check failed · Retry"` when idle (`F-04`).
   - In `_show_completion_dialog()` (`L8826`): clear `self._pending_completion_data = None` so an older minimized completion dialog can never resurface on a later minimize→restore (`S09 R2`).
   - Cache the resolved output directory on settings load/save/edit instead of calling `self.settings.resolve_output_dir()` (`Path.resolve()`) on every filter keystroke in `_current_preview_key()` (`F-09`).
   - Debounce `_bind_inventory_filter` (`gui.py:563-591`, `GPT R-05`) with a `120 ms` `after()` timer (cancelling prior timer on edit and on window `<Destroy>`) so 5,000-row inventory filters never rebuild synchronously on every keystroke.
   - Remove the unreachable `if not self._cancel_event.is_set():` dead branch in `_request_cancel()` (`L7789-7795`, `F-12`), and wrap `_save_log()` `write_text` in `try/except OSError` with `messagebox.showerror` (`F-10`).
6. **GUI-Side `S06` Polish (`Qwen S06-02`, `S06-03`, `GPT S06-05`):**
   - Pass built-in preset labels (`reserved_names=[p["label"] for p in PRESETS]`) when calling `save_user_preset(...)` from `_save_current_preset()` so users cannot create a duplicate `"Unit CG"` row (`S06-03`).
   - In `_set_cdn_path_filter_value()` / `_cdn_path_filter_value()` (`gui.py:6989-6999`): preserve exact mixed CDN unions (`"a/|v/|b/|s/"`, `"a/|m/"`, etc.) in `self._custom_cdn_path_filter` (displaying a clear label like `Mixed (a/|v/|b/|s/)`) instead of silently widening them to `"*"` ("All CDN Paths") (`S06-02`).

---

### 1.2 Fix `WeakKeyDictionary` Tooltip Retention & Tcl `bind_class` Command Leaks (`src/gui.py`, `src/ui/glossary_aliases_panel.py`, `src/ui/scroll_helper.py`, `src/ui/quick_guide_dialog.py` — `GPT S08 R-03`, `GPT S10-01`, `S10-02`)
**Live evidence (`SANDBOX-PROVEN` by GPT S08 & S10):**
1. **`src/gui.py:837-866` (`R-03 Low`):** `_register_widget_tooltip` stores a closure with `target=widget` inside `WeakKeyDictionary`, keeping every registered widget key strongly alive forever.
   - **Fix:** Store plain tooltip text or a non-capturing callable (e.g., `lambda _event, text=text: text`, or `weakref.ref(widget)` when a provider actually needs the widget) so the registry value NEVER holds a strong reference to its own key!
2. **`src/ui/glossary_aliases_panel.py:567-572` (`S10-02 Low`):** Status-label tooltip provider closes over the `widgets` dataclass containing `status_label` (its own `WeakKeyDictionary` key).
   - **Fix:** Capture only `status_var = widgets.status_var` (not `widgets`) inside the provider closure.
3. **`src/ui/scroll_helper.py:151-190, 269-298` & `src/ui/quick_guide_dialog.py:196-231` (`S10-01 Med`):** `bind_class()` registers Tcl commands on the Tk root, and `unbind_class()` without `deletecommand(token)` leaks those Python callback commands on every Settings dispose and every F1 Quick Guide open/close (contrast `atlas_tab.py:85-103` `_AtlasCanvas`, which already deletes its tokens).
   - **Fix:**
     - In `SubtreeScrollController` (`src/ui/scroll_helper.py`): store every `(sequence, token)` returned by `bind_class(...)` in `self._class_binding_tokens: list[tuple[str, str]]`. In `cleanup()`, call `unbind_class(tag, seq)` AND delete every stored `token` via `root.deletecommand(token)` (wrapped in `suppress(tk.TclError)` and cleared idempotently so double-cleanup is safe).
     - In `src/ui/quick_guide_dialog.py`: store all 3 `bind_class` callback tokens and call `deletecommand(token)` in its cleanup/destroy handler (or reuse `attach_subtree_mousewheel` from `.scroll_helper` directly so there is only ONE lifecycle-safe scroll implementation!).

---

### 1.3 UI Workflows, Dialogs, High-DPI Clamping & Transitive G-09 Hygiene (`src/ui/*`, `assets/{splash,icon}.py` — `S09` + `S10`)
**Live evidence (`GPT S09-01`..`S09-04`, `S10-03`..`S10-05`, `Qwen S09 R3/R4/R6/R9/R11`, `S10-02/04/11`, `S08 F-11`):**
1. **`src/ui/delta_review_dialog.py` (`GPT S09-02 Med`, `S09-04 Low`):**
   - Precompute a normalized lowercase searchable string tuple for all targets once when the dialog is constructed (avoiding repeated per-keystroke string formatting in `delta_review_page_indices`).
   - Debounce `_on_search_changed` with a `140 ms` `after()` timer (cancel previous timer on keystroke and cancel in close/destroy cleanup).
   - Clamp requested dialog geometry (`1240×700`) and `minsize` (`900×520`) against `winfo_screenwidth()` / `winfo_screenheight()` margins (matching `completion_dialog.py` / `bundle_renamer_dialog.py`) so high-DPI laptops never lose the confirmation bar off-screen.
2. **`src/ui/explorer_tab.py` (`Qwen S09 R3 Med`, `R4 Low-Med`):**
   - **Tail-preserving breadcrumb (`L1168`, `R3`):** When `len(path) > BREADCRUMB_SLOT_COUNT` (`4`), keep the **last `BREADCRUMB_SLOT_COUNT - 1` (3) segments** (always showing the active deep folder!) and put a clickable `"…"` overflow segment at slot 0 (jumping to the root or immediate hidden ancestor, with full path in tooltip).
   - **Chip overflow at row cap (`L123`, `L558-568`, `R4`):** When `compute_chip_grid_layout` reaches `row == row_cap - 1` and the next chip would exceed `max_width`, stop placing overflowing chips past the right edge and render/update a compact `"+N"` overflow indicator (or tooltip summary) instead of clipping buttons off-screen.
3. **`src/ui/metadata_tab.py` (`GPT S10-03 Low`):**
   - In `apply_metadata_availability` / `set_db_available(True)`: when transitioning to available while `count_var` currently holds `METADATA_DB_MISSING_COUNT` (or `detail_text` holds `METADATA_DB_MISSING_DETAIL`), reset `count_var` to `"Ready — choose a category and search."` (or `""`) and clear/replace the stale missing-DB detail placeholder!
4. **`src/ui/bundle_renamer_dialog.py` (`GPT S10-04 Low`):**
   - In `set_app_busy(True)`: if `self._ready_preview` is currently armed (and the renamer itself is not the active running job), invalidate the armed preview, notify `on_invalidate()`, and set a clear status message (`"Preview cleared while another task runs — preview again when ready."`) so Apply never re-arms on potentially mutated files.
5. **`src/ui/metadata_dialogs.py` (`Qwen S10-05 Low`):**
   - Add `is_open(self) -> bool` on `MetadataAssetMatchesDialog` (mirroring `MetadataUnityCrossRefDialog.is_open()` at `L489-494`) for symmetric singleton tracking.
6. **`src/ui/completion_dialog.py` & `src/ui/progress_telemetry.py` (`Qwen S09 R6`, `R9`, `R11`):**
   - In `completion_dialog.py`: scale `duration_label` and `cdb_detail_label` `wraplength` with `dpi_scale` (matching `chars_per_line` at `L364`), change `format_total_download_size` MB→GB threshold from `1000` to `1024` (binary GiB parity with telemetry footer), and log `_try_gif` fallback decode exceptions via `logging.getLogger(__name__).debug(...)` instead of swallowing silently.
   - In `progress_telemetry.py:396-400`: clamp `value` to `[0.0, maximum]` inside `ProgressBarFacade.configure()` (matching `reset()`).
7. **Package-Level & Transitive G-09 Hygiene (`GPT S09-01`, `Qwen S10-02`, `S10-04`, `S10-11`):**
   - **`src/ui/download_right_panel.py:10`:** Replace `from ..cdn_explorer_tree import format_bytes` with a tiny local/palette `format_bytes` helper — breaking the transitive `download_tab -> download_right_panel -> cdn_explorer_tree -> intent_resolver -> src.config` import edge!
   - **`src/ui/palette.py` + `src/ui/glossary_aliases_panel.py` + `src/ui/explorer_tab.py`:** Move `DEFAULT_EXPLORER_BORDER_COLOR`, `DEFAULT_EXPLORER_SURFACE_COLOR` (and if tiny, `build_bordered_tree_frame`) into `src/ui/palette.py` (re-exporting from `explorer_tab.py` for full backward compatibility) so `glossary_aliases_panel.py` does not import 129 KB `explorer_tab.py` for border colors.
   - **`src/ui/spine_tab.py`:** Change `from src.glossary import decode_unit_id` → `from ..glossary import decode_unit_id`.
   - **`src/ui/__init__.py`:** Convert eager top-level sibling imports into lazy PEP 562 `__getattr__(name)` + `dir()` dispatch preserving 100% of existing `__all__` exports! (So importing `src.ui.atlas_tab` or `src.ui.palette` no longer eagerly pulls in `explorer_tab`, `download_right_panel`, `intent_resolver`, etc.)
8. **Frozen Asset Helpers (`assets/splash.py`, `assets/icon.py` — `Qwen S08 F-11`):**
   - In `assets/splash.py::_discover_splash_images`: guard `ASSET_DIR.iterdir()` with `try/except OSError: return []` so a missing assets dir degrades gracefully to `_fallback_artwork()` instead of crashing before `mainloop()`.
   - In `assets/icon.py`: move `import math` out of the star-point loop; when `iconbitmap(default=str(icon_path))` fails on a corrupt cached temp `.ico`, overwrite/regenerate the temp `.ico` cleanly once before falling back; avoid calling `apply_window_icon(self.root)` twice in `src/gui.py` (keep one call).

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

Smart Agent is explicitly invited to inspect live files and **challenge, simplify, or propose a cleaner solution** on any of these design points:

1. **`_set_busy(True)` skipping all `tk.Toplevel`s vs `db_browser_tab.close_aux_windows()` (`GPT R-04` / `Qwen F-02`):** Verify every open `Toplevel` in `src/gui.py` when skipping `isinstance(widget, tk.Toplevel)` in `_set_busy(True)`. Specifically check whether `MetadataUnityCrossRefDialog` or `MetadataAssetMatchesDialog` can trigger a conflicting background job while `_busy=True` — remember `_run_in_background` already enforces single-flight (`if self._busy: return`), so skipping `Toplevel`s in `_set_busy()` cannot cause concurrent workers while preventing disabled Close buttons and modal soft-locks! Verify and confirm this invariant in live `src/gui.py`.
2. **Lazy PEP 562 `src/ui/__init__.py` compatibility:** Verify every `from src.ui import ...` and `import src.ui` consumer in `src/gui.py` (and `patch("src.ui....")` patterns) so lazy `__getattr__` introduces zero subtle `AttributeError` or `mock.patch` breakage.
3. **`quick_guide_dialog.py` reusing `scroll_helper.py` vs local `deletecommand`:** Check whether replacing Quick Guide's 35-line bespoke mousewheel block with `attach_subtree_mousewheel` from `.scroll_helper` is cleaner and keeps Quick Guide scroll behavior identical, OR if storing + deleting the 3 tokens locally is less risky for a single dialog. Pick the cleaner option!
4. **Explorer chip overflow `"+N"` (`Qwen S09 R4`):** Verify how the Variant chip pool in `src/ui/explorer_tab.py` already handles overflow, and decide whether applying the same cap to the What chip pool is straightforward without breaking `compute_chip_grid_layout` callers.
5. **Caching `resolve_output_dir()` in `src/gui.py` (`Qwen F-09`):** Verify every site in `src/gui.py` where `self.settings.output_dir` can change (startup, Settings Apply/Save/Reset, preset apply?) so a cached `_resolved_output_dir` can NEVER go stale relative to `_current_preview_key()`! If invalidation sites are scattered, caching by `(self.settings.output_dir, APP_ROOT)` as a pure 1-entry cache keyed on the raw string is 100% drift-proof (zero invalidation sites needed!).
6. **Review-integrity asymmetry on plain Download (`Qwen F-05`):** Check `_start_download_guarded()` (`gui.py:8494-8558`) — if the user previously generated a preview and a deferred TruthVersion adoption invalidated it (`_last_preview_key` no longer matches), weigh whether plain Download should ask a brief confirmation or keep passive warning + re-resolve without disrupting intentional skip-preview workflows.

---

## 4. Track 6 Completion & Checkpoint Contract (Final Coding Track — Tests Deferred to Chores)

1. Verify syntax & G-09 hygiene ONLY (do NOT run `unittest` or `pytest`):
   - `py -3.12 -m py_compile` on every modified `.py` file in Track 6.
   - Verify `py -3.12 -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon"` succeeds cleanly.
   - Verify zero forbidden imports (`src.gui`, `UnityPy`, `PIL`, `pystray`) at module level in all touched `src/ui/*` files and zero transitive `src.config` import from `src/ui/download_tab.py` / `src/ui/download_right_panel.py`.
   - Confirm zero raw Japanese characters in all modified lines.
2. Create ONE clean local checkpoint commit in `D:\Kyouka-audit-marathon` on `fix/v1-1-7-audit-remediation-marathon`:
   - `checkpoint(6/6): harden GUI event ordering, _set_busy Toplevel isolation, scroll/tooltip cleanup, and UI hygiene`
   - Do **NOT** `git push`, open a PR, or merge.
3. Publish the final coding handoff report to `D:\A\Kyouka-Asset-Explorer\Reports\2027-01-01-track6-implementation-report.md` (on `main` of `D:\A`) ending with `[HANDOFF: ALL 6 TRACKS COMPLETE — READY FOR FINAL CONSOLIDATED TESTING & CHORES]`, listing all 6 checkpoint SHAs (`1/6`..`6/6`), changed files in Track 6, design calls on §3 critique items, and the Remaining Verification checklist for the Final Chores/Tester Session.
