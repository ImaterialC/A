# Tempered Execution Plan — `v1.6.0` Batch D: Desktop Monolith `misora.py`, UI/WCAG/Geometry/Ruby & Audit Cleanup (Segments 9–10)

- **Status:** TEMPERED & EXECUTION-READY (v2 — Incorporates Full Qwen Seg 10 UI Fixes + Exact `misora.py` Transaction Contracts)
- **Branch / Worktree:** Continue on `release/v160-audit-remediation` (`D:\Misora-Editor-v160`) right on top of Batch C's local checkpoint commit.
- **Batch Rules:** Production fixes + remove `Audit_2026-12-27/` + bump `__init__.py` to `"1.6.0"`. NO test authoring, NO full test run, NO N-4 regen, NO push. End with full tracked BOM-safe compile + fresh-process Rule 22 + 1 local checkpoint commit `fix(v1.6.0): batch D — Desktop monolith, UI/WCAG/geometry/ruby, audit cleanup & v1.6.0 cut`.

---

## 1. Exact File Scope (13 Production Files + Cleanup)
`misora.py`, `ui/geometry.py`, `ui/dialogs/common.py`, `ui/dialogs/debug_console.py`, `ui/dialogs/continuation_warning.py`, `ui/ruby_layout.py`, `ui/ruby_view.py`, `ui/theme_utils.py`, `ui/mixins/chrome.py`, `ui/mixins/side_drawer.py`, `ui/mixins/panels.py`, `ui/mixins/search_replace.py`, `__init__.py` (`"1.6.0"`), plus `git rm -r Audit_2026-12-27`.

**CRITICAL MOD-01..13 INVARIANT:** Do NOT add or remove public/method callables on `ChromeMixin` (16), `PanelsMixin` (13), `SideDrawerMixin`, `AllScriptViewMixin` (55), `MtlDrawerMixin` (26), or `SearchReplaceMixin` (20)! Edit only inside existing methods of those mixins (calling helpers in `ui/theme_utils.py`), and NEVER add module-scope `import misora` inside `ui/**`!

---

## 2. Surgical Line-by-Line Specifications & Existing-Test Guardrails

### D1. Desktop Monolith `misora.py` Transaction & Lifecycle Fixes (`Seg 9`)
1. **CRITICAL — `on_reload()` dirty confirmation for ALL document kinds (`S9-01`, P1/BLOCK, `:12337-12346`):**
   - Compute `is_dirty` from BOTH `bool(vars(self).get("is_dirty", False))` AND the matching `open_documents` entry (`entry.get("dirty", False)`) — plus flush active widget state cleanly or check uncommitted editor text — for EVERY document type (`.unity3d`, `.v2.txt`, plain `.txt`, LipSync, subtitle).
   - If dirty, prompt `messagebox.askyesno("Reload from Disk", "You have unsaved changes. Discard unsaved changes and reload from disk?")` (matching existing subtitle reload UX; check `tests/` read-only to confirm no test mocks `askyesnocancel` vs `askyesno` on `on_reload`!). On `False`/Cancel, return immediately without calling `open_file()` or mutating any cache, dirty flag, or lifetime!
2. **CRITICAL — `_poll_mtl_queue()` post-inject UID re-resolution, per-message isolation & watermark ordering (`SEG9-01`, `SEG9-03`, `SEG9-07`, P1/P2, `:15894-16028`):**
   - Wrap the body of each queued message inside `try: ... except Exception as exc:` logging via `self.logger.exception("MTL", ...)` so one poison message never aborts draining subsequent messages.
   - After `self.current_doc.inject_box(found_idx, old_speaker, result)` (`:15963`), re-resolve `new_box` by UID (`b_uid` when `b_uid is not None and b_uid != 0`), falling back to `boxes[found_idx]` ONLY if `0 <= found_idx < len(boxes)` and UID lookup misses; if `new_box is None`, log and skip `BoxEditDelta` recording safely!
   - Move `self._latest_applied_mtl_seq[b_uid] = req_seq` (`:15955`) to AFTER `inject_box()` and `undo_journal.record()` succeed so a failed inject never poisons retries.
   - When discarding a superseded MTL error result (`:16012-16016`), log at `INFO` level before `continue`.
3. **Exception-atomic `on_box_paste()` (`S9-02`, P2, `:8354-8395, 8500-8523`):**
   - Before BOTH Insert (`:8354`) and Replace (`:8500`) mutation loops, snapshot `prev_records = copy.deepcopy(self.current_doc.records)`, `prev_removed = set(self.current_doc.removed_records)`, `prev_orig_jp = dict(self._original_jp_by_uid)`, `prev_mod_uids = set(self._modified_box_uids)`, `prev_locked = set(self._locked_box_uids)`, and `prev_box_idx = self.current_box_idx`.
   - Use `with self.undo_journal.batch(...):` (which calls `discard_batch()` on exception!) and on any exception before delta recording completes, restore all snapshots, call `self.current_doc._rebuild_boxes()`, resync indices, and re-raise/report error cleanly!
4. **Exception-atomic `_apply_delta()` for `BoxEditDelta` & `MetadataDelta` (`S9-03`, P2, `:13458-13506, 13917-13985`):**
   - In `BoxEditDelta` (`:13917-13969`) and `MetadataDelta` (`:13970-13985`): snapshot `prev_records = copy.deepcopy(self.current_doc.records)`, `prev_removed = set(self.current_doc.removed_records)`, `prev_mod_boxes`, `prev_mod_uids`, and `prev_dirty` BEFORE mutating. If `_track_modified_box_uid()`, `_mark_document_dirty()`, or refresh raises, restore the snapshot and rebuild boxes before re-raising so `on_undo()`'s rollback banner is 100% truthful!
5. **Consistent `on_replace_all()` backup failure & UID guard (`S9-04`, `SEG9-02`, P2, `:12731-12798, 13142-13196`):**
   - At `:12757-12760` (and `:12617-12620`): match by `_get_box_uid(b) == box_uid` ONLY when `box_uid is not None and box_uid != 0`, and guard `idx < len(self.current_doc.boxes)`.
   - At `:13142-13165` (post-write `"mod"` backup after `_save_bundle_for_doc()` succeeded): wrap the secondary `"mod"` `shutil.copy2` so if it fails, attempt atomic restore from the `"orig"` backup before counting as failed — and if restore fails, report the actual modified disk state and record the warning accurately rather than reporting `"0 files updated"` while leaving modified bytes on disk without Undo!
6. **Failure-isolated `_teardown_app_resources()` & `destroy()` (`S9-05`, P2, `:1438-1445, 1673-1726`):**
   - Wrap `_subtitle_workspace.destroy()` (`:1444`) and every independent child/controller/drag-drop cleanup block in individual `try/except Exception:` guards so one dead child never skips `_destroyed = True`, worker shutdown, or `_cleanup_drag_and_drop()`.
   - Inside `destroy()`: wrap `_teardown_app_resources()` and environment disposal in `try ... finally: super().destroy()` so root destruction is guaranteed.
7. **Pre-save speaker flush Undo + visible UX feedback (`SEG9-04`, `SEG9-06`, `SEG9-08`, `SEG9-B1`, `SEG9-B2`, P2/BLOCK):**
   - In `_sync_active_doc_from_widgets()` (`:11368-11399`): record a `BoxEditDelta(source="flush")` whenever a speaker change is injected into `current_doc`, and remove the redundant manual UID re-add at `:11394-11399`.
   - In `_handle_stale_disk_diverged_before_save()` (`:11335-11346`): on `"Yes: Reload"`, set visible status `"Reloaded from disk — press Save again to persist"` when reload replaced the entry, or show an error dialog/status if reload failed to replace it.
   - In `_on_app_exit()` (`:1361-1364`): call `self.set_status("Exit aborted: could not commit active editor widget.", is_error=True)` before returning.
   - In `on_save()` (`:11887-11889, 12001-12004`): align the `"Withholding speculative XUAT sync"` log message so it only claims full withhold when `:12001` actually withholds (otherwise log `"Saved comparison unavailable; syncing only explicitly modified boxes."`).
   - Replace silent `pass` at `:9714` (`_update_raw_view`) and `:2099` (MeCab render callback) with guarded `logger.warning(...)`.

### D2. UI Geometry, Dialogs, Ruby & Light-Theme WCAG AA Contrast (`Seg 10`)
1. **`ui/geometry.py` (`B-01`, P2, `:95-112, 148-200`):**
   - Distinguish Tk's two negative-sign forms:
     - `+-N` (explicit `+` followed by `-N`): negative absolute coordinate (multi-monitor left/above primary).
     - `-N` (bare `-` without leading `+`): distance from right/bottom work-area edge!
   - Update `_parse_tk_geometry()` (or return an internal helper `_parse_tk_geometry_detailed()` keeping `_parse_tk_geometry()` 4-tuple return signature intact if any existing test imports `_parse_tk_geometry` directly!) so `sanitize_window_geometry()` converts legacy `-off_x` / `-off_y` to `x = wa_right - w - off_x`, `y = wa_bottom - h - off_y` BEFORE clamping, and always emits normalized `WxH+X+Y`!
   - **Existing-test guardrail:** Check `tests/test_mod_01_ui_foundation_extract.py` & `tests/test_stab_w2_02_t08a_geometry_win64.py` read-only so `_parse_tk_geometry()` signature and multi-monitor `+-3000+100` tests stay 100% green!
2. **`ui/dialogs/common.py` (`B-03`, P2, `:576, 878`):**
   - Wrap bare `self.grab_set()` in `ScriptPastePreviewDialog.__init__` and `AutoWordWrapDialog.__init__` with `try: self.grab_set() except tk.TclError: pass` (matching all peer dialogs).
3. **`ui/ruby_layout.py` & `ui/ruby_view.py` (`B-04`, `B-05`, `OE-06`, P2/P3):**
   - In `hit_test_token()` (`:159-186`): when multiple `line_idx` rows match the expanded `y` band (exact inter-row midpoint tie), filter `row_items` down to ONE row: prefer the row whose unexpanded `[item.y, item.y + item.cell_h]` contains `y`, else the row whose vertical center `item.y + item.cell_h / 2` is closest to `y` (tie-breaking toward the upper row), before selecting the nearest horizontal token.
   - In `_clamp_range()` (`:188-201`): return `None` when `max(start, end) < 0` or `min(start, end) >= n` (so `extract_selected_surface` returns `""` on wholly out-of-range selections).
   - In `ui/ruby_view.py:477`: remove orphan `self._context_menu.grab_release()`.
4. **`ui/dialogs/debug_console.py` (`B-06`, P3, `:22-26`):**
   - In `filter_log_entries()`: add `if level_key == "ERROR" and entry_level not in {"ERROR", "CRITICAL"}: continue` (mirroring `WARN` -> `{WARN, WARNING}`).
5. **`ui/theme_utils.py`, `ui/dialogs/continuation_warning.py`, & Mixin Light-Theme WCAG AA (`S10-02` P2, `OE-05`):**
   - Add `is_light_theme(theme_or_bg) -> bool` using canonical `wcag_relative_luminance(bg) >= 0.179` in `ui/theme_utils.py`, and use it in `ui/dialogs/continuation_warning.py:31` (replacing `>= 0.5`).
   - Add `contrast_safe_accent_fg(accent_hex: str, bg_hex: str, min_ratio: float = 4.5) -> str` in `ui/theme_utils.py` (keeps `accent_hex` unchanged if contrast `>= min_ratio`, otherwise darkens/lightens iteratively toward `#000000`/`#ffffff` via `blend_hex_color` until `>= min_ratio`, preserving hue!).
   - Apply `contrast_safe_accent_fg(accent_blue, surface_bg)` (both at creation AND live theme refresh in `misora.py`!) for the 3 light-theme text roles that measured `4.00:1` / `4.21:1`:
     - `Replace:` label on `bg_panel` (`ui/mixins/chrome.py:513-516`)
     - Glossary `gl_syntax` tag on `bg_editor` (`ui/mixins/side_drawer.py:262-266`)
     - Search-result box badges on `bg_editor` (`ui/mixins/panels.py:172-176`, `ui/mixins/search_replace.py:696-700`)

### D3. Audit Folder Cleanup & `v1.6.0` Version Promotion
- `git rm -r Audit_2026-12-27` (all 20 audit files + synthesis are permanently archived in `ImaterialC/A/Misora/Reviews/v159_audit/`).
- Update root `__init__.py`: `__version__ = "1.6.0"`.
