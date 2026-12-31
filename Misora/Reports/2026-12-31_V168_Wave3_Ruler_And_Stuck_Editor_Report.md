# Misora `v1.6.8` Marathon Wave 3 — Dialogue Ruler Disappearance & Stuck Workspace Editability Execution Report

- **Date:** 2026-12-31
- **Plan Reference:** `ImaterialC/A` `Misora/Plans/2026-12-31_V168_Wave3_Ruler_And_Stuck_Editor_Fix_Plan.md` (`282e89e07afcb50eb2e00cf42265440472d023ea`)
- **Branch:** `fix/v168-stage0-autofix-hardening` (uncommitted Wave 1 + Wave 2 + Wave 3 layered cleanly; `__version__ = "1.6.8"` preserved)
- **Status:** Core implementation complete; static compile/AST/mixin-lock/Rule 22 checks passed; unified marathon test & Live-Tk/headless verification deferred to Chores Agent.

---

## Changes

### Fix Group 1 — Dialogue Ruler (`R-01`, `R-02`, `R-03`)
- **`ui/dialogue_ruler.py`**: Updated `draw_calibrated_ruler()` to allow `cap is None` (`(cap is not None and cap not in positions)`) so uncalibrated/out-of-range boxes (post-`CHOICE`/`GOTO`/`TAG`, `TEXT_SIZE != 23`, `CHANGE_WINDOW != 1`, `TEXT_SPACING_Y`, inline `<size=...>`, >144d / >6L) still paint the full Normal reference bands, boundary ticks, decade ticks, and labels without an active extension bar, returning `True` when painted and `False` when skipped for unmapped/unrealized geometry.
- **`ui/kernels/adv_host_kernel.py`**:
  - Added `ensure_clean_editor_and_ruler_packed(app)` to independently pack `clean_editor_row` and pack/re-order `ruler_clean` with `before=clean_editor_row`, attach a lazy `<Map>` redraw hook without touching `ui/mixins/panels.py`, set `_ruler_clean_needs_paint = True`, schedule redraw, and sync `sync_select_box_placement(app)`.
  - Updated `_draw_single_pixel_ruler()`, `_redraw_pixel_rulers()`, `_schedule_pixel_ruler_redraw()`, and added bounded delayed retry (`_schedule_ruler_retry()`, max 5 retries @ 20ms) so unmapped/unsized `ruler_clean` is never wiped blank without retry; checks `painted is False` explicitly for mock compatibility and guards `_measure_clean_dialogue()` against re-entrant scheduling via `_in_ruler_draw`.
  - Updated `_measure_clean_dialogue()` so `_ruler_clean_needs_paint` forces `_schedule_pixel_ruler_redraw()` on both cache-hit and cache-miss paths (eliminating the `paint_key` lockout).
  - Updated `on_prev_box()` / `on_next_box()` to cancel any open `adv_inspector` edit before navigating (`W-04`).
- **`ui/kernels/document_io_kernel.py`**: Replaced all 3 non-Box-0 inline pack guards in `_update_views()` with `ensure_clean_editor_and_ruler_packed(self)`.
- **`ui/kernels/theme_style_kernel.py`**: Wired `ensure_clean_editor_and_ruler_packed(self)` into `_hide_dialogue_preview_and_restore_editor()` and `_on_toggle_column_ruler()`.

### Fix Group 2 — Stuck Workspace Editability (`W-01`, `W-02`, `W-03`, `W-04`)
- **`ui/live_preview.py`**:
  - Delegated `_ensure_clean_editor_packed()` to `ensure_clean_editor_and_ruler_packed()`.
  - Added `_ensure_txt_dialogue_editable(app, stamp_owner=...)` and invoked it unconditionally in `hide_story_preview()` and `sync_split()` (`"off"` and `"split"` branches) so `txt_dialogue` never stays stuck `"disabled"` regardless of prior `prev_eff` state, and re-stamps `_widget_owners["dialogue"]` when exiting `"legacy"`.
  - Hardened `schedule()`'s `_live_preview_timer` callback so stale timers cannot enter `"legacy"` or disable `txt_dialogue` after Preview is turned off or becomes ineligible.
- **`ui/kernels/document_io_kernel.py`**: Hardened `_update_views()` to cancel `adv_inspector` edits and close speaker autocomplete upfront, wrap programmatic `txt_dialogue` updates in save/restore `_suppress_continuous_events`, guarantee `txt_dialogue.config(state="normal")` + `_stamp_widget_owner("dialogue", ...)`, and log unexpected highlight/resize exceptions visibly instead of leaving the editor broken.
- **`ui/kernels/box_edit_kernel.py`**: Saved and restored `_widget_owners` across rollback/failure exits in `on_insert_continuation_box()` and `on_delete_artificial_box()`.
- **`ui/kernels/undo_kernel.py`**: Saved and restored `_widget_owners` on `_apply_document_records_delta()` rebuild failure, and ensured `on_undo()` / `on_redo()` rollback paths (and `_apply_box_structural_delta()`) re-stamp `_widget_owners["dialogue"]` when in editable Dialogue view.
- **`ui/kernels/word_wrap_kernel.py`** *(extra live `W-02` vector)*: Saved and restored `_widget_owners` on `undo_journal.record()` rollback in both `apply_auto_word_wrap()` and `revert_auto_word_wrap()`.
- **`ui/adv_inspector.py`**: Added `_dispose_picker()` (`ttk::combobox::Unpost` + popdown/picker grab release + destroy, `tk.TclError`-guarded) used in both `cancel_edit()` and `_choose()`, and hardened `open()`'s `after_idle(post)`, `start_typing`, and `leave` callbacks against destroyed widgets or box/state drift.
- **`ui/dark_menubar.py`**: Added `<Destroy>` cleanup hook in `show()`, guarded `focus_get()`/`grab_current()`/`grab_release()`/`destroy()`/`grab_set()`/`focus_set()` against `tk.TclError`/`KeyError`, and cleared dangling grabs on `show()` failure.
- **`ui/mixins/all_script_view.py`**: Saved and restored `prev_sup` for `_suppress_continuous_events` in `_render_continuous_view()` (zero callable / `tk.*Var` AST changes).

---

## Extra Live-Codebase Findings Fixed
1. **`word_wrap_kernel.py` `W-02` parity:** Both `apply_auto_word_wrap()` and `revert_auto_word_wrap()` cleared `_widget_owners` before `undo_journal.record()` without restoring it on rollback — fixed alongside `box_edit_kernel.py` and `undo_kernel.py`.
2. **`_measure_clean_dialogue()` cache-hit bypass & re-entrant redraw:** Added `_ruler_clean_needs_paint` check to the cache-hit early return (not just cache-miss) and guarded against redundant self-scheduling inside `_draw_single_pixel_ruler()` via `_in_ruler_draw`.
3. **`AdvInspector._choose()` popdown grab before `_ask_scope()`:** Routed `_choose()` through `_dispose_picker()` so choosing a shared-command value cleanly unposts/releases the combobox popdown grab before opening the modal scope dialog.
4. **`_on_toggle_column_ruler()` order repair:** Routed enabling the clean column ruler through `ensure_clean_editor_and_ruler_packed()` so toggling the ruler on also repairs misordered packing.

---

## Checks Actually Run
Command environment: Windows, `PYTHONDONTWRITEBYTECODE=1`, `py -3.12 -B -W error::SyntaxWarning`:
- In-memory UTF-8-SIG `compile()` across all 30 modified `.py` files (Wave 1 + Wave 2 + Wave 3): **`COMPILE_OK: 30 modified .py files (Wave 1+2+3)`**
- AST zero module-scope `import misora` across all 71 files under `ui/**`: **`UI_ZERO_MODULE_IMPORT_MISORA_OK: 71 files`**
- Mixin callable & `tk.*Var` AST locks across all 10 `ui/mixins/*.py` files: **`MIXIN_AST_LOCKS_OK: 10 files unchanged`** (`all_script_view.py` 70/0, `panels.py` 16/2, `chrome.py` 24/16, etc.)
- Worker AST zero-`core.*` re-check on `core/story_worker.py`: **`WORKER_AST_ZERO_CORE_OK`**
- Fresh-process Rule 22 check (`core.*` including `ruler_tiers`, `adv_commands`, `adv_edits`): **`RULE22_FRESH_PROCESS_OK: zero tkinter/UnityPy loaded`**
- New `.pyc` check: **`RECENT_PYC_LAST_2H: 0`**

---

## Test Focus & Remaining Chores (Unverified)
- **Unverified:** Full `--tier 1` / `--tier 2` test suites, new Wave 1–3 tests, Live-Tk GUI smoke checks, and symbol index refresh were not executed per Wave 3 stop-after-coding contract.
- **Targeted Live-Tk / Headless Checks for Chores Agent:**
  1. `R-01`: `draw_calibrated_ruler()` with `effective_limit_digits=None` (post-`CHOICE`/`TEXT_SIZE != 23`/`CHANGE_WINDOW != 1`/inline `<size>`/>144d) returns `True` and creates `reference_band`, `boundary`, `minor_tick`, `ruler_label` items with zero `extension` item; returns `False` when unmapped or `width <= origin + 2`.
  2. `R-02`: Rapid Box 0 <-> Box 1 and Preview transitions while `ruler_clean.winfo_ismapped() == False` keep existing items intact, set `_ruler_clean_needs_paint = True`, retry via bounded timer / `<Map>`, and recover even when stepping across identical-`paint_key` boxes.
  3. `R-03`: `ensure_clean_editor_and_ruler_packed()` packs `ruler_clean` with `before=clean_editor_row` even when `clean_editor_row` is already packed, and repairs inverted pack order (`clean_editor_row` above `ruler_clean`).
  4. `W-01`: Plain-text compiled preview -> story doc switch, tall-box `editor_full` `legacy` -> short-box `split` / `off` exit, `hide_story_preview()`, and stale `_live_preview_timer` firing after Preview off all leave `txt_dialogue` in `state="normal"` with valid `_widget_owners["dialogue"]`.
  5. `W-02`: Simulated failure in `insert_continuation_box`, `delete_artificial_box`, `undo_journal.record`, and `_apply_document_records_delta` preserves `_widget_owners["dialogue"]` so `_on_dialogue_edited()` still commits edits immediately.
  6. `W-03` / `W-04`: Double-clicking `AdvInspector` Size/Type then immediately calling `on_next_box()` / `Ctrl+Wheel` unposts combobox with zero residual Tk grab; `DarkMenuBar.show()` / `dismiss()` / external destroy leaves zero dangling grab; nested `_render_continuous_view()` restores prior `_suppress_continuous_events`.

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: ui/dialogue_ruler.py, ui/kernels/adv_host_kernel.py, ui/kernels/document_io_kernel.py, ui/kernels/theme_style_kernel.py, ui/live_preview.py, ui/kernels/box_edit_kernel.py, ui/kernels/undo_kernel.py, ui/kernels/word_wrap_kernel.py, ui/adv_inspector.py, ui/dark_menubar.py, ui/mixins/all_script_view.py
- Test Focus: R-01 (cap=None uncalibrated ruler render), R-02 (unmapped canvas no-wipe + bounded retry + <Map> + paint_key recovery), R-03 (ensure_clean_editor_and_ruler_packed before=clean_editor_row), W-01 (unconditional txt_dialogue state="normal" & stale preview timer guard), W-02 (rollback-safe _widget_owners across box_edit/undo/word_wrap kernels), W-03 (AdvInspector combobox Unpost/grab release & DarkMenuBar destroy/TclError safety), W-04 (nested _suppress_continuous_events & rapid-nav inspector cancel)
- Remaining Chores: Unified v1.6.8 marathon verification (Wave 1 + 2 + 3 unit/integration + Live-Tk smoke + --tier 1 / --tier 2), symbol index refresh + --check, final review/commit/PR
```
