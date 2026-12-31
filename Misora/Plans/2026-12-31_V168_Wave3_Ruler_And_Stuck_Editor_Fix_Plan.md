# Misora `v1.6.8` Marathon Wave 3 — Dialogue Ruler Disappearance & Stuck Workspace Editability Fix Plan

- **Date:** 2026-12-31
- **Status:** **EXECUTION-READY (MARATHON WAVE 3 ON `fix/v168-stage0-autofix-hardening` — DIRECT SMART CODING -> UNIFIED CHORES VERIFICATION)**
- **Target Repository:** `ImaterialC/Misora-Editor`
- **Active Local Branch & Working Tree:** `fix/v168-stage0-autofix-hardening` (off `main @ a7cd7923d17cc1b3aa968e98417b483e6961867f`, holding uncommitted Wave 1 `D1`/`D2`/`D4` + `__version__ = "1.6.8"` and Wave 2 Check Health / Revert Auto-Wrap edits — **preserve 100% of Wave 1 + Wave 2 changes; do NOT reset, switch branch, or re-bump version**)
- **Companion Marathon Plans:**
  - Wave 1 (Stage-0 & Auto-Fix): [2026-12-31_V168_Post_MimiRev3_Repair_And_Hardening_Lead_Plan.md](2026-12-31_V168_Post_MimiRev3_Repair_And_Hardening_Lead_Plan.md) (`0d072126`)
  - Wave 2 (Check Health & Revert Auto-Wrap): [2026-12-31_Check_Health_And_Revert_AutoWrap_Upgrade_Plan.md](2026-12-31_Check_Health_And_Revert_AutoWrap_Upgrade_Plan.md) (`f50c4624`)

---

## 1. Objective

Fix two concrete, reproducible Desktop GUI regressions in Dialogue View verified directly against `ImaterialC/Misora-Editor` (`main @ a7cd7923`):
1. **Dialogue Ruler disappears during rapid box navigation** (`Prev`/`Next`, keyboard navigation, `Ctrl+Wheel`).
2. **Editor workspace intermittently locks up / becomes uneditable** (`txt_dialogue` stops accepting or committing edits until manual workaround/restart).

---

## 2. Live-Code-Verified Root Causes (`main @ a7cd7923`)

### Part A — Dialogue Ruler Disappearance (`R-01` .. `R-03`)

| ID | Severity | Verified File & Symbol | Proven Root Cause in Live Code |
|---|---|---|---|
| **R-01** | **P0 (Exact Regression from `32b5cbdc`)** | `ui/dialogue_ruler.py:draw_calibrated_ruler()` & `ui/kernels/adv_host_kernel.py:_draw_single_pixel_ruler()` | `_draw_single_pixel_ruler()` **first deletes all ruler canvas items** (`canvas.delete(item_id)`) and sets `canvas.configure(bg=t["bg_panel"])`, then calls `draw_calibrated_ruler()`. In `32b5cbdc`, a guard was added: `if cap not in positions or len(positions) != len(steps): return`. Because `core/ruler_tiers.py:evaluate_dialogue_resize()` returns `effective_limit_digits = None` whenever a box is uncalibrated or out-of-range — **every box after ANY `CHOICE`/`GOTO`/`TAG` branch, any `36 TEXT_SIZE != 23`, any `85 CHANGE_WINDOW != 1` (Feeling/Emphasis), any `123 TEXT_SPACING_Y`, any inline `<size=...>` tag, or >144d / >6L** — `None not in positions` is `True` and `draw_calibrated_ruler()` returns immediately without drawing a single pixel! The entire ruler vanishes to a blank panel-colored strip. |
| **R-02** | **P1 (Rapid-Step Canvas Wipe & Cache Lockout)** | `ui/kernels/adv_host_kernel.py:_draw_single_pixel_ruler()`, `_measure_clean_dialogue()`, `_schedule_pixel_ruler_redraw()` & `ui/dialogue_ruler.py:draw_calibrated_ruler()` | During rapid box stepping across Box 0 <-> Box 1 or `ui/live_preview.py:sync_split()` re-packing (`editor_vp.pack_forget()` + re-pack), `_redraw_pixel_rulers()` can run while `ruler_clean.winfo_ismapped()` is momentarily `False` or `winfo_width() <= origin + 2`. `_draw_single_pixel_ruler()` already wiped the canvas, and `draw_calibrated_ruler()` returns early **without rescheduling a retry**. Worse, `_measure_clean_dialogue()` only calls `_schedule_pixel_ruler_redraw()` when `cache["paint_key"] != metrics["paint_key"]` — once wiped blank on a rapid step, stepping across subsequent normal boxes with identical `paint_key` **never triggers another redraw** until manual window resize! |
| **R-03** | **P1 (Orphaned / Misordered `ruler_clean` Re-Pack)** | `ui/kernels/document_io_kernel.py:_update_views()`, `ui/live_preview.py:_ensure_clean_editor_packed()`, `ui/kernels/theme_style_kernel.py:_hide_dialogue_preview_and_restore_editor()` | All three sites only re-pack `ruler_clean` INSIDE `if not self._is_widget_packed(self.clean_editor_row):`. If `clean_editor_row` is already packed while `ruler_clean` was forgotten (Box 0 / Preview transition), `ruler_clean` is **never re-packed**. Furthermore, `ruler_clean.pack(side="top", fill="x", pady=(0, 2))` omits `before=self.clean_editor_row`, risking placement below `clean_editor_row` (`expand=True`) and never forces a post-repack redraw. |

### Part B — Stuck / Uneditable Workspace (`W-01` .. `W-04`)

| ID | Severity | Verified File & Symbol | Proven Root Cause in Live Code |
|---|---|---|---|
| **W-01** | **P0 (Preview `legacy` `state="disabled"` Lockout & Incomplete Recovery)** | `ui/live_preview.py:sync_split()`, `hide_story_preview()`, `evaluate_effective_mode()`, `on_dialogue_content_changed()` | **(a)** In `sync_split()` (`eff_mode == "off"` branch), `txt.config(state="normal")` is ONLY called `if prev_eff == "legacy":` (unlike `eff_mode == "split"`, which checks `str(txt.cget("state")) != "normal"`). If `txt_dialogue` was left `"disabled"` via plain-text preview, rapid Box 0/tab switch, or `hide_story_preview()` after `prev_eff` had already transitioned, `txt_dialogue` stays **permanently disabled**.<br>**(b)** In `evaluate_effective_mode()`, when Preview is in Split mode, Condition 2 (`needed_text_h > avail_text_h` -> `editor_full`) triggers mid-edit or on taller boxes, calling `txt.config(state="disabled")` + `editor_vp.pack_forget()` and making `_commit_widget_edit()` / `_on_dialogue_edited()` reject all edits (`if is_legacy_mode(self): return False`). Verify existing live-preview tests for `editor_full` semantics, ensure stale `_live_preview_timer` callbacks cannot disable `txt_dialogue` after switching to a normal box or turning Preview off, and guarantee `state="normal"` recovery on every exit from `legacy` / plain-text preview. |
| **W-02** | **P1 (Stale `_widget_owners["dialogue"]` Silent Edit Drop)** | `ui/kernels/box_edit_kernel.py:on_insert_continuation_box()`, `on_delete_artificial_box()`, `_on_dialogue_edited()`, `ui/kernels/undo_kernel.py:_apply_document_records_delta()`, `on_undo()`, `on_redo()`, `ui/kernels/document_io_kernel.py:_update_views()` | `_on_dialogue_edited()` returns `False` immediately when `not self._widget_owner_matches("dialogue")`. `on_insert_continuation_box()` and `on_delete_artificial_box()` call `self._clear_widget_owners()` BEFORE mutating; on rollback/failure they return `False` **without restoring `_widget_owners`**, so subsequent typing in `txt_dialogue` is silently ignored and never committed! Similarly, `_apply_document_records_delta()` clears `_widget_owners` before rebuilding; on failed/rolled-back undo/redo (`refresh_ui=False`), `_widget_owners` is never restored. |
| **W-03** | **P1 (Modal Grab / Combobox Popdown Freeze)** | `ui/adv_inspector.py:open()`, `cancel_edit()` & `ui/dark_menubar.py:show()`, `dismiss()` | **(a)** `AdvInspector.open()` schedules `ttk::combobox::Post` via `after_idle` (acquiring a Tk popdown grab) without checking `picker.winfo_exists()` or box drift, and `cancel_edit()` destroys `picker` without calling `ttk::combobox::Unpost` or releasing any popdown grab — rapid box stepping / `Ctrl+Wheel` right after double-clicking Size/Type can leave a stale Tk grab or focus black hole.<br>**(b)** `DarkMenuBar.show()` calls `win.grab_set()` on an `overrideredirect(True)` `Toplevel` with no `<Destroy>` cleanup hook and unguarded `win.grab_release()` / `win.destroy()` / `previous_grab.grab_set()` in `dismiss()` — any `TclError` during dismissal can wedge input grabs across the whole main window. |
| **W-04** | **P2 (`_suppress_continuous_events` Clobber & Rapid Navigation Cleanup)** | `ui/mixins/all_script_view.py:_render_continuous_view()`, `ui/kernels/adv_host_kernel.py:on_prev_box()`, `on_next_box()`, `ui/kernels/document_io_kernel.py:_update_views()` | `_render_continuous_view()` unconditionally sets `self._suppress_continuous_events = False` in `finally` instead of restoring `prev_sup` (unsafe under nesting), and `_update_views()` should always ensure `self.adv_inspector.cancel_edit()` + `_close_speaker_autocomplete()` + safe `try...finally` suppression around programmatic `txt_dialogue` updates so no mid-update exception can leave `_suppress_continuous_events = True` or `txt_dialogue` stuck `disabled`. |

---

## 3. Concrete Fix Specification

### Fix Group 1 — Rock-Solid Dialogue Ruler (`R-01`, `R-02`, `R-03`)
1. **`ui/dialogue_ruler.py:draw_calibrated_ruler()`:**
   - Change the `cap` guard from `if cap not in positions or len(positions) != len(steps): return False` to:
     `if (cap is not None and cap not in positions) or len(positions) != len(steps): return False`.
   - Keep `if cap is not None and positions[57] < min(positions[cap], width):` conditional so uncalibrated/out-of-range boxes still render the full Normal reference bands, boundary ticks, decade ticks, and labels (`57d`, `60`, `67`, `72`, `96`, `115`, `144`) cleanly without an active extension bar!
   - Guard the label loop (`[57, 60, *( (cap,) if cap is not None else () ), *widths, *decades]`).
   - Return `True` when painted, `False` when skipped due to unmapped/unrealized geometry (`not canvas.winfo_ismapped() or width <= origin + 2 or height < 6 or not widths`).
2. **`ui/kernels/adv_host_kernel.py` (`_draw_single_pixel_ruler`, `_redraw_pixel_rulers`, `_schedule_pixel_ruler_redraw`, `_measure_clean_dialogue`):**
   - When `clean` and `state is not None`: check readiness BEFORE wiping existing items (or if `draw_calibrated_ruler()` returns `False`, set `self._ruler_clean_needs_paint = True` and schedule a bounded retry — e.g. `after(20, ...)` up to 5 attempts — without leaving the canvas permanently empty).
   - Clear `self._ruler_clean_needs_paint = False` ONLY after a successful paint (`painted is True` or legacy fallback painted).
   - In `_measure_clean_dialogue()`: schedule `_schedule_pixel_ruler_redraw()` whenever `getattr(self, "_ruler_clean_needs_paint", False)` is `True` OR `not cache or cache["paint_key"] != metrics["paint_key"]`.
   - Ensure `<Map>` on `ruler_clean` (or inside `_ensure_clean_ruler_packed` / `_redraw_pixel_rulers`) triggers a redraw when `_ruler_clean_needs_paint` is set (WITHOUT adding new methods or TkVars to `ui/mixins/panels.py`!).
3. **Unified Pack-Order Helper (`ui/kernels/adv_host_kernel.py` or `ui/live_preview.py` -> `ensure_clean_editor_and_ruler_packed(app)`):**
   - Independently check and pack:
     1. `clean_editor_row` (`fill="both", expand=True`) if not packed.
     2. If `getattr(app, "show_column_ruler", True)` and `ruler_clean` exists: ensure `ruler_clean` is packed with **`before=clean_editor_row`** (even when `clean_editor_row` was already packed!). Check `dual_target_frame.pack_slaves()` to repair misordered packing cleanly.
     3. Whenever `ruler_clean` was newly packed or re-ordered, set `app._ruler_clean_needs_paint = True`, call `app._schedule_pixel_ruler_redraw()`, and sync `sync_select_box_placement(app)`.
   - Wire `ensure_clean_editor_and_ruler_packed(self)` into:
     - `ui/kernels/document_io_kernel.py:_update_views()` (story & plain-text non-Box-0 branches)
     - `ui/live_preview.py:_ensure_clean_editor_packed()`
     - `ui/kernels/theme_style_kernel.py:_hide_dialogue_preview_and_restore_editor()`

### Fix Group 2 — Guaranteed Workspace Editability (`W-01`, `W-02`, `W-03`, `W-04`)
1. **`ui/live_preview.py` (`sync_split`, `hide_story_preview`, `evaluate_effective_mode`):**
   - In `sync_split()` (`eff_mode == "off"` and `eff_mode == "split"`) AND `hide_story_preview()`: unconditionally restore `txt_dialogue.config(state="normal")` whenever `getattr(app, "current_doc", None) is not None` and `not getattr(app, "is_box0_active", False)` (not gated on `prev_eff == "legacy"`).
   - Guard stale `_live_preview_timer` callbacks cleanly and verify `evaluate_effective_mode()` Condition 2 (`editor_full`) against existing Preview tests (`tests/` — read-only inspect before editing): preserve any tested `editor_full` contract, while ensuring that stepping away from a tall box or exiting Preview ALWAYS restores `editor_vp`, `clean_editor_row`, `ruler_clean`, `txt_dialogue` (`state="normal"`), and `_widget_owners["dialogue"]` cleanly.
   - Check if any plain-text-preview -> story-doc switch can leave `txt_dialogue` disabled: in `document_io_kernel.py:_update_views()`, guarantee `self.txt_dialogue.config(state="normal")` and `self._stamp_widget_owner("dialogue", self._expected_widget_owner("dialogue"))` execute on every non-legacy story Dialogue render, and log any unexpected exception visibly instead of swallowing it silently.
2. **Rollback-Safe `_widget_owners` Restoration (`ui/kernels/box_edit_kernel.py`, `ui/kernels/undo_kernel.py`):**
   - In `on_insert_continuation_box()` and `on_delete_artificial_box()`: snapshot `prev_owners = dict(getattr(self, "_widget_owners", {}) or {})` before `self._clear_widget_owners()`; restore `self._widget_owners = prev_owners` on every rollback/error exit!
   - In `undo_kernel.py:on_undo()` / `on_redo()` rollback paths and `_apply_document_records_delta()` failure rollback: ensure `_sync_clean_view_to_current_box()` / `_stamp_widget_owner("dialogue", ...)` restores valid widget ownership after rollback so `txt_dialogue` never silently ignores keystrokes.
3. **Grab-Safe `AdvInspector` & `DarkMenuBar` (`ui/adv_inspector.py`, `ui/dark_menubar.py`):**
   - In `AdvInspector.cancel_edit()`: before `picker.destroy()`, safely call `ttk::combobox::Unpost` (`picker.tk.call("ttk::combobox::Unpost", str(picker))`) and release any grab on `picker` or `f"{picker}.popdown"` (all guarded with `tk.TclError`).
   - In `AdvInspector.open()`'s `after_idle(post)`: verify `self.picker is picker`, `picker.winfo_exists()`, and `self.app._current_adv_state() is self.state` before posting.
   - In `DarkMenuBar`: bind `<Destroy>` on `win` to clean up `self.window`/`self.current` safely; wrap `grab_release()`, `destroy()`, `previous_grab.grab_set()`, and `previous_focus.focus_set()` in `try/except tk.TclError`; and ensure `show()` cancels any dangling grab if `populate()` or `deiconify()` raises.
4. **Navigation & Suppression Hygiene (`ui/kernels/adv_host_kernel.py`, `ui/mixins/all_script_view.py`):**
   - In `on_prev_box()` / `on_next_box()`: safely call `self.adv_inspector.cancel_edit()` (if present) before moving boxes so a posted combobox popdown never lingers across rapid navigation.
   - In `ui/mixins/all_script_view.py:_render_continuous_view()`: save/restore `prev_sup = getattr(self, "_suppress_continuous_events", False)` in `try...finally` (without adding any callable or TkVar to `AllScriptViewMixin`!).

---

## 4. Hard Invariants
- **Preserve 100% of uncommitted Wave 1 + Wave 2 changes** on `fix/v168-stage0-autofix-hardening` (including `__version__ = "1.6.8"`).
- **Zero mixin AST regressions:** Do NOT add/remove callables or `tk.*Var`s in `ui/mixins/panels.py` (13/2), `ui/mixins/chrome.py` (16/16), `ui/mixins/all_script_view.py` (55), `ui/mixins/mtl_drawer.py`, `ui/mixins/side_drawer.py`, `ui/mixins/bottom_dock.py`, or `ui/mixins/shell_integration.py`.
- Zero module-scope `import misora` across `ui/**`; Rule 22 preserved; `core/story_worker.py` and `assets/icons/**` (`DEC-04`) untouched.
- Stop after coding + compile/AST/Rule 22 checks so Chores Agent executes ONE unified verification + delivery pass for the entire `v1.6.8` marathon (Wave 1 + Wave 2 + Wave 3).
