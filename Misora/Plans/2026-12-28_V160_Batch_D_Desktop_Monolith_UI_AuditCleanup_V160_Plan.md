# Implementation Plan — `v1.6.0` Batch D: Desktop Monolith `misora.py`, UI/WCAG/Geometry/Ruby, Audit Cleanup & `v1.6.0` Release Cut (Segments 9–10)

- **Branch / Worktree:** Continue on existing `release/v160-audit-remediation` (`D:\Misora-Editor-v160`) immediately on top of Batch C's local checkpoint commit.
- **Testing Mode:** Smart Agent finishes Batch D production edits + removes `Audit_2026-12-27/` + bumps `__init__.py` to `"1.6.0"`, runs fast BOM-safe compile + Rule 22, creates local checkpoint commit `fix(v1.6.0): batch D — Desktop monolith, UI/WCAG/geometry/ruby & v1.6.0 cut` (NO push), and hands off ONCE to **Chores Agent** for the full unified test/CI/UnityPy/PR/merge delivery!

---

## 1. Exact File Scope (13 Production Files + Cleanup)

1. `misora.py`
2. `ui/geometry.py`
3. `ui/dialogs/common.py`
4. `ui/dialogs/debug_console.py`
5. `ui/dialogs/continuation_warning.py`
6. `ui/ruby_layout.py`
7. `ui/ruby_view.py`
8. `ui/theme_utils.py`
9. `ui/mixins/chrome.py`
10. `ui/mixins/side_drawer.py`
11. `ui/mixins/panels.py`
12. `ui/mixins/search_replace.py`
13. `__init__.py` (`"1.5.9"` -> `"1.6.0"`)
14. **Delete temporary audit folder:** `Audit_2026-12-27/` (all files inside, now permanently archived in `ImaterialC/A/Misora/Reviews/v159_audit/`).

---

## 2. Detailed Line-Level Changes & Invariants

### D1. Desktop Monolith `misora.py` Transaction & Lifecycle Fixes (`Seg 9`)
- **CRITICAL — `on_reload()` dirty confirmation for ALL document kinds (`S9-01`, P1/BLOCK, `:12337-12346`):**
  - Check dirty state across BOTH active state (`self.is_dirty`) AND the matching `open_documents` entry for EVERY document kind (story `.unity3d`, `.v2.txt`, plain `.txt`, LipSync, subtitle) BEFORE calling `open_file(current_file_path, reload_from_disk=True)`.
  - Prompt with `messagebox.askyesno` (or Save/Discard/Cancel matching subtitle reload behavior): on Cancel, return without touching document, cache, dirty flag, lifetime, or disk!
- **CRITICAL — `_poll_mtl_queue()` post-inject UID re-resolution, per-message isolation & watermark ordering (`SEG9-01`, `SEG9-03`, `SEG9-07`, P1/P2, `:15894-16028`):**
  - Wrap each queued message iteration inside `try/except Exception:` with logging so one poison result cannot abort the drain loop or skip later messages.
  - After `self.current_doc.inject_box(found_idx, old_speaker, result)` (`:15963`), re-resolve `new_box` by UID (`b_uid` when valid non-zero) instead of blind `self.current_doc.boxes[found_idx]`!
  - Move `self._latest_applied_mtl_seq[b_uid] = req_seq` (`:15955`) to AFTER `inject_box()` + `undo_journal.record()` succeed so a failed inject never poisons future retries.
  - Log superseded MTL error results (`:16012-16016`) at `INFO` level before `continue`.
- **Exception-atomic `on_box_paste()` (`S9-02`, P2, `:8354-8395, 8500-8523`):**
  - Snapshot `records`, `removed_records`, `_original_jp_by_uid`, `_modified_box_uids`, `_locked_box_uids`, and `current_box_idx` before both Insert and Replace paste loops; on any exception before delta recording, restore the snapshot, rebuild boxes, call `undo_journal.discard_batch()`, and re-raise/report error cleanly (never leave partial unjournaled/clean mutations!).
- **Exception-atomic `_apply_delta()` for `BoxEditDelta` & `MetadataDelta` (`S9-03`, P2, `:13458-13506, 13917-13985`):**
  - Capture pre-edit state before mutating `current_doc.inject_box()` / `set_metadata()`, and restore it in `except Exception:` if `_track_modified_box_uid()` / `_mark_document_dirty()` / refresh raises! Never claim `"the batch was rolled back and restored"` while leaving a mutated model behind.
- **Consistent `on_replace_all()` backup failure & UID resolution (`S9-04`, `SEG9-02`, P2, `:12731-12798, 13142-13196`):**
  - In `on_replace_all()`: guard UID matching with `box_uid is not None and box_uid != 0` and bounds-check `idx < len(self.current_doc.boxes)`.
  - For bundle writes (`:13142-13165`): if the post-write `"mod"` backup (`shutil.copy2`) fails AFTER `_save_bundle_for_doc()` succeeded, either restore the `"orig"` backup atomically before counting as failed, OR treat post-write `"mod"` backup failure as a non-fatal warning while still counting the written file and recording its Undo delta so disk state and UI/Undo stay 100% consistent!
- **Failure-isolated `_teardown_app_resources()` & `destroy()` (`S9-05`, P2, `:1438-1445, 1673-1726`):**
  - Wrap `_subtitle_workspace.destroy()` and each child teardown block in individual `try/except (tk.TclError, Exception)` guards so one dead child never skips `_destroyed = True`, controller/worker shutdown, or `_cleanup_drag_and_drop()`.
  - Protect `super().destroy()` inside `destroy()` with `try ... finally: super().destroy()`.
- **Pre-save speaker flush Undo delta & visible UX feedback (`SEG9-04`, `SEG9-B1`, `SEG9-B2`, `SEG9-08`, P2/BLOCK):**
  - In `_sync_active_doc_from_widgets()` (`:11368-11399`): record a `BoxEditDelta` when flushing a speaker change (or route through `_commit_speaker_edit`) and remove the redundant manual UID re-add at `:11394-11399`.
  - In stale-disk `"Yes: Reload"` (`:11335-11346`): display a clear status message (`"Reloaded from disk — press Save again to persist"`) on success, or an explicit error dialog if reload did not replace the entry.
  - On window-close flush abort (`:1361-1364`): call `self.set_status("Exit aborted: could not commit active editor widget.", is_error=True)` in addition to logging.
  - In `on_save` (`:11887-11889, 12001-12004`): align the `"Withholding speculative XUAT sync"` log message with actual behavior (emit it inside `:12001` or state `"syncing only explicitly modified boxes"`).
  - Replace silent `pass` in `misora.py:9714` (`_update_raw_view`) and `:2099` (MeCab render callback) with guarded `logger.warning(...)`.

### D2. UI Geometry, Dialogs, Ruby, & Light-Theme WCAG Contrast (`Seg 10`)
- **`ui/geometry.py` (`B-01`, P2, `:95-112, 148-200`):**
  - Fix Tk `-N` right/bottom edge offset parsing: distinguish signed `+-N` (negative absolute coordinate on multi-monitor) from legacy `-N` (distance from right/bottom work-area edge) and convert `-N` to `x = wa_right - w - off_x`, `y = wa_bottom - h - off_y` inside `sanitize_window_geometry()` (returning normalized `+X+Y` so windows never jump to `+0+0` on restore!).
- **`ui/dialogs/common.py` (`B-03`, P2, `:576, 878`):**
  - Wrap bare `self.grab_set()` in `ScriptPastePreviewDialog.__init__` and `AutoWordWrapDialog.__init__` inside `try: self.grab_set() except tk.TclError: pass` (matching all peer dialogs).
- **`ui/ruby_layout.py` & `ui/ruby_view.py` (`B-04`, `B-05`, `OE-06`, P2/P3):**
  - `hit_test_token()` (`:159-186`): when multiple `line_idx` rows match the expanded `y` band (exact midpoint tie), pick the row whose unexpanded cell contains `y`, else the row with closest vertical center, before running horizontal nearest-token matching.
  - `_clamp_range()` (`:188-201`): return `None` when `max(start, end) < 0` or `min(start, end) >= n` so wholly out-of-range selections return `""` instead of the first/last token.
  - `ui/ruby_view.py:477`: remove orphan `self._context_menu.grab_release()`.
- **`ui/dialogs/debug_console.py` (`B-06`, P3, `:22-26`):**
  - Update `filter_log_entries()` so `level_key == "ERROR"` includes both `"ERROR"` and `"CRITICAL"` (matching `_render`'s error styling).
- **`ui/theme_utils.py`, `ui/dialogs/continuation_warning.py`, `ui/mixins/{chrome,side_drawer,panels,search_replace}.py` (`S10-02` P2, `OE-05`):**
  - Add shared `is_light_theme(theme_or_bg) -> bool` (`wcag_relative_luminance(bg) >= 0.179`) in `ui/theme_utils.py` and use it in `ui/dialogs/continuation_warning.py:31` (replacing `>= 0.5`).
  - Add a contrast-safe accent text helper (e.g. `contrast_safe_fg(fg_hex, bg_hex, min_ratio=4.5)`) in `ui/theme_utils.py` and apply it for the light-theme `accent_blue` (`#536dfe`) text roles that failed WCAG AA (`4.00:1` / `4.21:1`): `Replace:` label (`ui/mixins/chrome.py:513-516`), glossary `gl_syntax` tag (`ui/mixins/side_drawer.py:262-266`), and search-result box badges (`ui/mixins/panels.py:172-176`, `ui/mixins/search_replace.py:696-700`) — both on initial setup and live theme refresh (`misora.py` if needed)!

### D3. Audit Directory Cleanup & `v1.6.0` Version Bump
- Remove temporary `Audit_2026-12-27/` directory completely from the repository (`git rm -r Audit_2026-12-27`).
- Bump `__init__.py` from `"1.5.9"` to **`"1.6.0"`** (official Milestone Promotion authorized by Project Lead!).

---

## 3. End-of-Batch Check & Final Handoff to Chores Agent
1. BOM-safe UTF-8-SIG in-memory compile across all tracked `.py` files (`py -3.12 -B -W error::SyntaxWarning`).
2. Fresh-process Rule 22 check (`import core` loads neither `tkinter` nor `UnityPy`).
3. Verify `0` new `.pyc` files, `__version__ == "1.6.0"`, and `Audit_2026-12-27/` deleted.
4. Create local checkpoint commit: `git commit -m "fix(v1.6.0): batch D — Desktop monolith, UI/WCAG/geometry/ruby, audit cleanup & v1.6.0 cut"` (DO NOT push).
5. Return `[HANDOFF: READY FOR FINAL v1.6.0 TESTING & CHORES]` so **Chores Agent** runs ONE unified regression test + 46-suite CI + real Windows `UnityPy` 4-bundle round-trip + docs/N-4 + PR + merge to `main`!
