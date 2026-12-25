# Finalized Implementation Plan — `v1.5.2`: Post-`v1.5.0` Audit Hardening Wave B

- **Status:** **FINALIZED — Audited & Critiqued Against Live `ImaterialC/Misora-Editor` (`main@add947e1`)**
- **Supersedes / Finalizes:** Lead Plan Rev 2 (`ImaterialC/A` `Misora/Plans/2026-12-26_V152_Audit_Hardening_WaveB_Lead_Plan.md` @ `6e193e2d`)
- **Verified Local Baseline:** `D:\Misora-Editor` (`main@add947e1f0e2bfce991225615bcb275967094cca`, `__version__ = "1.5.1"`, Python `3.12.10`, `AGENTS.md` = 5,125 B / 6,144 B cap, `PROJECT_STATE.md` = 7,002 B / 15,360 B cap, Hosted CI = **43 suites**)
- **Target Version (`DEC-31`):** **`1.5.2`** (compact 3-segment `+1` per code merge; docs-only / N-4 commits do not increment `__version__`).
- **Scope:** `AUD-03` (P1), `AUD-04` (P2), `AUD-07` (P2), `AUD-13` (P2), `AUD-14` (P2), `AUD-21` (P2), `AUD-23a..d` (P2/P3), plus `DEC-31` bump to `1.5.2` and ledger sync.

---

## Goal Description

Close every remaining GUI selection, keyboard focus, nested modal grab, custom-theme WCAG AA contrast, search regex catastrophic backtracking (ReDoS), and workspace/teardown safety defect from the `v1.5.0` Dual-AI Audit in a single clean **`v1.5.2`** code merge, while keeping all 43 Hosted CI suites, all MOD AST locks, and all 4 built-in theme presets intact before **`v1.5.3+` (Misora Auto Story CLI)**.

---

## User Review Required

> [!IMPORTANT]
> **Audit Critique Summary — 8 Live-Codebase Traps Caught Beyond Rev 2:**
> Reviewing Rev 2 line-by-line against `main@add947e1` uncovered **8 concrete gaps/traps** that would have caused AST-lock test failures, visual accent regressions on built-in themes, or missed ReDoS/selection edge cases if implemented verbatim from Rev 2. All 8 are resolved in this finalized plan:
> 1. **`test_mod_10` AST lock on `resolve_legacy_callable("best_contrast_fg", ...)` (`AUD-07`):** `tests/test_mod_10_ui_mixins_all_script_view_extract.py:162-167` strictly asserts that `_bind_as_box0_card`, `_apply_as_card_visual_state`, `_populate_as_card_body`, and `_render_continuous_view` call `resolve_legacy_callable("best_contrast_fg", ...)`. Replacing `_legacy_best_contrast_fg(...)` directly with `_ensure_wcag_fg(...)` as written in Rev 2 would **immediately fail `test_mod_10`**. Fix: add optional keyword-only `fallback_fn` to `_ensure_wcag_fg()` in `ui/theme_utils.py` and keep `_legacy_best_contrast_fg` in all 4 methods.
> 2. **Built-in preset accent hue preservation (`AUD-07`):** Live contrast math on `THEME_PRESETS` shows that while `fg_text` passes `>= 4.5:1` on all 4 built-in presets, `accent_blue` (`#536dfe`: `3.20–4.21:1` on *Misora Purple & White*; `#0969da`: `3.95–4.26:1` on *Clean Daylight*) and `misora_pink` (`#a66cff`: `3.07–4.00:1` on *Midnight Violet*; `#ff7da7`: `4.48:1` on *Misora Classic Dark* selected state) dip below `4.5:1`. Routing accents through `_ensure_wcag_fg(..., "#14141a", "#ffffff")` as proposed in Rev 2 would snap signature pink/purple/blue labels to stark monochrome black/white. Fix: route accents through **`_wcag_muted_fg(accent, bg, fallback_fg, min_ratio=4.5)`**, which preserves accent hue by nudging in 5% steps only as far as needed to cross `4.5:1`.
> 3. **Missed live-retheme / tab-switch contrast overwrites (`AUD-07`):** Rev 2 only patched `ui/mixins/bottom_dock.py:113-114`. In live code, `bottom_dock.py` also overwrites Quick Edit, Raw Text, Ruby View, and bottom tabs with 2-candidate `legacy_best(bg, fg_text, "#ffffff")` at lines `261`, `289`, `422`, `492`, `531`, `534`, `550`, `553`, `562`, `774`, `776` — and `misora.py:2429-2431` + `2521/2533/2534/2546/2547` have the same 2-candidate bug in `_apply_theme_and_fonts_live()`. All are now covered.
> 4. **Missed `test_mod_13` AST lock + missed direct `re.compile()` sites (`AUD-21`):** Rev 2 omitted `test_mod_13_ui_mixins_search_replace_extract.py` (exact 20 callables, every imported name must be referenced, exact 2 `after(100)` calls, exact 3 `_legacy_put_queue_cancellable` calls). Also, `misora.py` (`_highlight_dialogue_matches`, `on_replace_next`, `on_replace_all`) already routes through `ProjectSearchEngine._compile_matcher()`, whereas **`ui/mixins/search_replace.py:905`** (`_apply_compiled_replacement`) and **`ui/subtitle_editor.py:615`** (`replace`) call `re.compile()` directly and were missed by Rev 2. Finally, `validate_safe_regex_pattern(pattern, flags=0)` must accept `flags` so `re.IGNORECASE` catches `(a|A)+$` when Match Case is OFF.
> 5. **5th `BoxStructuralDelta` site + `on_box_new` index resync (`AUD-03`):** `misora.py:8474` (`_on_card_paste_caret`) also emits `BoxStructuralDelta` on append. Also `on_box_new` (`misora.py:7276-7325`) inserts a box without calling `_resync_box_indices_from_uids()`, leaving shifted `_modified_boxes` / `_locked_boxes` stale. Both are fixed cleanly alongside `_snapshot_selected_box_uids` / `_restore_selected_box_uids`, plus `var_select_box_mode` sync when selection becomes empty.
> 6. **Plain `<Up>`/`<Down>` navigation stale cursor trap (`AUD-13`):** In All Script, plain `<Up>`/`<Down>` calls `on_prev_box()`/`on_next_box()`, which bypasses `_on_as_card_click()`. Without clearing `_as_shift_range` / `_as_shift_cursor` (and re-anchoring `_as_selection_anchor`) in `on_prev_box()` / `on_next_box()`, doing `Shift+Click` -> plain `<Down>` -> `<Shift-Down>` would jump backward to the stale `_as_shift_cursor`. Fixed.
> 7. **Off-screen Box 0 + broken existing test in `test_v15_track4_live_tk.py:151` (`AUD-04`):** In All Script, when `is_box0_active` is `True` and `_as_box0_card` is scrolled off-screen, `_on_opened_files_activate()` must call `_focus_continuous_box(-1)` before focusing `_as_box0_card.txt_summary`. Additionally, existing `tests/test_v15_track4_live_tk.py:151` literally contains the `app.ent_box0_title` typo and must be updated.
> 8. **Box 0 metadata header `tk.Text` widgets (`AUD-23a`):** `_AllScriptBox0Card.lbl_meta` and `lbl_src_meta` (`ui/mixins/all_script_view.py:556`) are also read-only `tk.Text` widgets bound to `<Shift-Button-1>`; guard `<Shift-B1-Motion>` on all 6 card `tk.Text` widgets (`txt_body`, `txt_source`, `txt_summary`, `txt_source_summary`, `lbl_meta`, `lbl_src_meta`).

> [!NOTE]
> **Design Choice Check (No Blockers):**
> - **Accent contrast strategy (`AUD-07`):** This plan uses hue-preserving `_wcag_muted_fg(..., min_ratio=4.5)` for card accents (`lbl_badge`, `lbl_segs`, `lbl_voice`, `lbl_sel`/`lbl_lock` text fallbacks, Box 0 `meta_sep`) so *Midnight Violet*, *Misora Purple & White*, and *Clean Daylight* retain their purple/pink/blue tints while meeting WCAG 2.1 AA `>= 4.5:1`. If you prefer strict monochrome snapping (`#14141a`/`#ffffff`) for accents instead, let us know before execution.
> - **Regex analyzer implementation (`AUD-21`):** Uses CPython 3.12's `re._parser.parse(pattern, flags)` (verified on local Python `3.12.10`) with `sre_parse` and a minimal pure-stdlib fallback parser so CPython grammar edge cases (`[a+]+`, `(?#...)`, `(?i:...)`, Python 3.11+ atomic/possessive quantifiers) are handled with zero third-party dependencies and zero Rule 22 violations.

---

## Verified Architecture & AST-Lock Governance Matrix

Every touched module's verified structural lock on `main@add947e1`:

| Module | Contract / Test Suite | Verified Invariant |
|---|---|---|
| `core/search_engine.py` | Rule 22 (`test_mod_01..13`, `test_s9a`) | Pure stdlib only (`import core` loads neither `tkinter` nor `UnityPy`). |
| `ui/mixins/all_script_view.py` | `test_mod_10_ui_mixins_all_script_view_extract.py` | Exact **55 callables**; zero `import misora`; zero `after`/`after_idle`/`after_cancel`; zero `tk.*Var`; **must retain `resolve_legacy_callable("best_contrast_fg", ...)`** in `_bind_as_box0_card`, `_apply_as_card_visual_state`, `_populate_as_card_body`, `_render_continuous_view`. |
| `ui/mixins/shell_integration.py` | `test_mod_11_ui_mixins_shell_integration_extract.py` | Exact **27 callables**, **5 `tk.*Var`s**; **forbids `after_idle`/`after_cancel`** -> leave file **untouched**; cancel `_dnd_after_job` in `misora.py:_teardown_app_resources()`. |
| `ui/mixins/search_replace.py` | `test_mod_13_ui_mixins_search_replace_extract.py` | Exact **20 callables**; zero `import misora`; zero `after_idle`/`after_cancel`; exact **2 `after(100, ...)`** calls; exact **3 `_legacy_put_queue_cancellable`** calls; **every top-level import must be referenced**; zero unresolved globals. |
| `ui/mixins/bottom_dock.py` | `test_pa02a`, `test_pa02b` | Zero module-scope `import misora`; preserve `_sync_bottom_dock_right_controls` packing order. |
| `ui/mixins/panels.py` / `chrome.py` | `test_mod_07` (13 callables / 2 vars), `test_mod_06` (16 / 16) | Untouched in Wave B. |
| Repo hygiene & CI | `.github/workflows/ci-headless.yml` | Exactly **43 Hosted CI suites**; `AGENTS.md <= 6,144 B`; `PROJECT_STATE.md <= 15,360 B`; zero `.pyc` files; `assets/icons/**` untouched (`DEC-04`); N-4 symbol index regenerated & `--check` green after source edits. |

---

## Proposed Changes

### Component 1: Theme & Custom-Theme WCAG 2.1 AA Floor (`AUD-07`)

#### [MODIFY] `ui/theme_utils.py`
- Extend `_ensure_wcag_fg()` with an optional keyword-only `fallback_fn: Optional[Callable[[str, str, str], str]] = None` (default `None`, using `best_contrast_fg`):
  ```python
  def _ensure_wcag_fg(
      preferred_hex: str,
      bg_hex: str,
      dark_fg: str = "#14141a",
      light_fg: str = "#ffffff",
      min_ratio: float = 4.5,
      *,
      fallback_fn: Optional[Callable[[str, str, str], str]] = None,
  ) -> str:
      """Return `preferred_hex` if it achieves >= `min_ratio` on `bg_hex`, else fallback contrast pick."""
      if HEX_COLOR_RE.match(preferred_hex) and HEX_COLOR_RE.match(bg_hex):
          if wcag_contrast_ratio(preferred_hex, bg_hex) >= min_ratio:
              return preferred_hex
      resolver = fallback_fn if callable(fallback_fn) else best_contrast_fg
      return resolver(bg_hex, dark_fg, light_fg)
  ```
- Why: preserves full backward compatibility for every existing caller while allowing `all_script_view.py` and `bottom_dock.py` to keep `resolve_legacy_callable("best_contrast_fg", best_contrast_fg)` active (satisfying `test_mod_10` and host monkey-patch interception).

#### [MODIFY] `ui/mixins/all_script_view.py`
Zero new callables (preserves `test_mod_10` 55-callable lock) and keeps `resolve_legacy_callable("best_contrast_fg", best_contrast_fg)` in all 4 locked methods:
1. `_set_box0_meta_header_widget()` (`~L130-132`): route `fg_sep` through `_wcag_muted_fg(theme.get("misora_pink", "#7b42bc"), card_bg, fg_title, min_ratio=4.5)`.
2. `_bind_as_box0_card()` (`~L1024-1095`):
   - `editor_fg = _ensure_wcag_fg(t["fg_text"], t["bg_editor"], "#14141a", "#ffffff", min_ratio=4.5, fallback_fn=_legacy_best_contrast_fg)`
   - `hdr_fg = _ensure_wcag_fg(t["fg_text"], hdr_bg, "#14141a", "#ffffff", min_ratio=4.5, fallback_fn=_legacy_best_contrast_fg)`
   - `rail_fallback = _legacy_best_contrast_fg(rail_bg, "#14141a", "#ffffff")`
   - `sel_glyph_fg = _wcag_muted_fg(t["misora_pink"], rail_bg, rail_fallback, min_ratio=4.5)`
   - `badge_fg = _wcag_muted_fg(t["misora_pink"], hdr_bg, hdr_fg, min_ratio=4.5)`
   - `hl_fg = _ensure_wcag_fg(t["misora_pink"], t["highlight_bg"], "#14141a", "#ffffff", min_ratio=4.5, fallback_fn=_legacy_best_contrast_fg)` (or `_wcag_muted_fg(t["misora_pink"], t["highlight_bg"], _legacy_best_contrast_fg(t["highlight_bg"], "#14141a", "#ffffff"), min_ratio=4.5)`) for `box0.txt_summary` `selectforeground`.
   - Use `hdr_fg` on `box0.lbl_title_tag`.
3. `_apply_as_card_visual_state()` (`~L1113-1185`):
   - `hdr_fg = _ensure_wcag_fg(t["fg_text"], hdr_bg, "#14141a", "#ffffff", min_ratio=4.5, fallback_fn=_legacy_best_contrast_fg)`
   - `card_fg = _ensure_wcag_fg(t["fg_text"], card_bg, "#14141a", "#ffffff", min_ratio=4.5, fallback_fn=_legacy_best_contrast_fg)` for `lbl_dual_src_actor` / `lbl_dual_tgt_actor` (which sit on `card_bg`).
   - `rail_fallback = _legacy_best_contrast_fg(rail_bg, "#14141a", "#ffffff")` -> `sel_glyph_fg = _wcag_muted_fg(t["misora_pink"], rail_bg, rail_fallback, min_ratio=4.5)` and `lock_glyph_fg = _wcag_muted_fg(t["accent_yellow"], rail_bg, rail_fallback, min_ratio=4.5)`.
   - `badge_fg = _wcag_muted_fg(t["misora_pink"], hdr_bg, hdr_fg, min_ratio=4.5)` for `lbl_badge` and `lbl_segs`.
   - `voice_fg = _wcag_muted_fg(t["accent_blue"], hdr_bg, hdr_fg, min_ratio=4.5)` for `lbl_voice`.
   - `muted_speaker_fg = _wcag_muted_fg(t["fg_muted"], hdr_bg, hdr_fg, min_ratio=4.5)` for non-spoken `lbl_speaker`.
4. `_populate_as_card_body()` (`~L1230-1255`):
   - `editor_fg = _ensure_wcag_fg(t["fg_text"], t["bg_editor"], "#14141a", "#ffffff", min_ratio=4.5, fallback_fn=_legacy_best_contrast_fg)`
   - `hl_fg = _wcag_muted_fg(t["misora_pink"], t["highlight_bg"], _legacy_best_contrast_fg(t["highlight_bg"], "#14141a", "#ffffff"), min_ratio=4.5)` for `selectforeground`.
5. `_render_continuous_view()` (`~L1685-1695`):
   - `editor_fg = _ensure_wcag_fg(t["fg_text"], t["bg_editor"], "#14141a", "#ffffff", min_ratio=4.5, fallback_fn=_legacy_best_contrast_fg)`.

#### [MODIFY] `ui/mixins/bottom_dock.py`
Import `_ensure_wcag_fg` alongside `best_contrast_fg` from `ui.theme_utils` and update all 2-candidate calls so both initial build AND live theme / tab switches enforce `>= 4.5:1`:
- `_build_bottom_dock()` (`L113-114`, `L261`, `L289`): `qe_editor_fg`, `qe_hl_fg`, `readonly_fg`, and `raw_text_ruby_view` `select_fg` -> `_ensure_wcag_fg(t["fg_text"], bg, "#14141a", "#ffffff", min_ratio=4.5, fallback_fn=_legacy_best_contrast_fg)`.
- `_sync_raw_text_mecab_button()` (`L422`): inactive `fg` -> `_ensure_wcag_fg(theme.get("fg_text", "#221833"), panel_bg, "#14141a", "#ffffff", min_ratio=4.5, fallback_fn=legacy_best)`.
- `_update_bottom_tab_styles()` (`L492`, `L531`, `L534`, `L550`, `L553`, `L562`): `normal_fg`, `txt_quick_edit` `fg`/`selectforeground`, `txt_raw_text` `fg`/`selectforeground`, `ruby_view` `fg`/`select_fg` -> `_ensure_wcag_fg(theme["fg_text"], bg, "#14141a", "#ffffff", min_ratio=4.5, fallback_fn=legacy_best)`.
- `_apply_raw_text_ruby_theme()` (`L774`, `L776`): `fg` and `sel_fg` -> `_ensure_wcag_fg(theme.get("fg_text", "#221833"), bg, "#14141a", "#ffffff", min_ratio=4.5, fallback_fn=legacy_best)`.

#### [MODIFY] `misora.py` (`_apply_theme_and_fonts_live`)
- `L2429-2431`: replace 2-candidate `panel_fg`, `editor_fg`, `hl_fg` with:
  ```python
  panel_fg = _ensure_wcag_fg(t["fg_text"], t["bg_panel"], "#14141a", "#ffffff", min_ratio=4.5)
  editor_fg = _ensure_wcag_fg(t["fg_text"], t["bg_editor"], "#14141a", "#ffffff", min_ratio=4.5)
  hl_fg = _ensure_wcag_fg(t["fg_text"], t["highlight_bg"], "#14141a", "#ffffff", min_ratio=4.5)
  ```
- `L2489`: `r_btn_fg = _ensure_wcag_fg(t["fg_text"], r_btn_bg, "#14141a", "#ffffff", min_ratio=4.5)`.
- `L2521`, `L2533-2534`, `L2546-2547`: replace the dark fallback argument `t["fg_text"]` with `"#14141a"` so checkbuttons on custom `#888888` themes don't fall back to `#888888` vs `#ffffff` (`3.54:1`).

---

### Component 2: All Script Structural Selection Remap, Shift Cursor & Shift-Drag Guard (`AUD-03`, `AUD-13`, `AUD-23a`, `AUD-23c`)

#### [MODIFY] `misora.py`
1. **State initialization (`MisoraApp.__init__`, `~L816`):**
   - Add `self._as_shift_cursor: Optional[int] = None`.
   - Update `_reset_as_selection_anchor()` (`~L6941`) to also set `self._as_shift_cursor = None`.
2. **UID-based selection snapshot/restore helpers (`AUD-03`):**
   - Add two lightweight host helpers on `MisoraApp`:
     ```python
     def _snapshot_selected_box_uids(self) -> Tuple[Set[int], bool]:
         raw_sel = getattr(self, "_selected_boxes", None)
         if not isinstance(raw_sel, set) or not raw_sel:
             return set(), False
         doc = getattr(self, "current_doc", None)
         boxes = getattr(doc, "boxes", None) or ()
         uids: Set[int] = set()
         for idx in raw_sel:
             if isinstance(idx, int) and 0 <= idx < len(boxes):
                 b_uid = _get_box_uid(boxes[idx])
                 if b_uid is not None:
                     uids.add(b_uid)
         return uids, (-1 in raw_sel)

     def _restore_selected_box_uids(self, selected_uids: Set[int], box0_selected: bool) -> None:
         doc = getattr(self, "current_doc", None)
         remapped: Set[int] = set()
         if doc is not None:
             for idx, box in enumerate(getattr(doc, "boxes", None) or ()):
                 b_uid = _get_box_uid(box)
                 if b_uid is not None and b_uid in selected_uids:
                     remapped.add(idx)
             if box0_selected and callable(getattr(doc, "has_metadata", None)) and doc.has_metadata():
                 remapped.add(-1)
         if hasattr(self, "_selected_boxes"):
             self._selected_boxes = remapped
         if hasattr(self, "_reset_as_selection_anchor"):
             self._reset_as_selection_anchor()
         var_sel = getattr(self, "var_select_box_mode", None)
         if var_sel is not None and hasattr(var_sel, "set"):
             try:
                 var_sel.set(bool(remapped))
             except Exception:
                 pass
         fp = getattr(self, "current_file_path", None)
         if fp and hasattr(self, "open_documents"):
             open_k = self._find_open_doc_key(fp) if hasattr(self, "_find_open_doc_key") else Path(fp).resolve()
             if open_k and open_k in self.open_documents:
                 self.open_documents[open_k]["selected_boxes"] = set(remapped)
     ```
   - Wire into **all 5** `BoxStructuralDelta` paths:
     1. **`on_box_new()` (`L7276`):** Add `if vars(self).get("subtitle_session"): return` guard; snapshot `sel_uids, box0_sel = self._snapshot_selected_box_uids()` before `insert_box()`; after insert, call `self._restore_selected_box_uids(sel_uids, box0_sel)` and `self._resync_box_indices_from_uids()` before refreshing views.
     2. **`on_box_paste(mode="insert")` (`L8145`):** Snapshot `sel_uids, box0_sel = self._snapshot_selected_box_uids()` before the insert loop; after loop (before `_update_views()`), call `self._restore_selected_box_uids(sel_uids, box0_sel)`.
     3. **`on_box_cut()` (`L7800`):** Add `if vars(self).get("subtitle_session"): return` at entry (`AUD-23c`); after `self._selected_boxes.clear()` (`L7859`), call `self._reset_as_selection_anchor()`, clear `var_select_box_mode` if present, and sync `self.open_documents[open_k]["selected_boxes"] = set()`.
     4. **`on_box_copy()` (`L7743`):** Add `if vars(self).get("subtitle_session"): return` at entry (`AUD-23c`).
     5. **`_on_card_paste_caret()` (`L8430-8500`):** Snapshot `sel_uids, box0_sel = self._snapshot_selected_box_uids()` before the chunk loop; if any `BoxStructuralDelta` was appended (`structural_inserted`), call `self._restore_selected_box_uids(sel_uids, box0_sel)` before view refresh.
     6. **`_apply_delta()` `BoxStructuralDelta` branch (`L13527-13625`):**
        - Before `try:`, capture `sel_uids, box0_sel = self._snapshot_selected_box_uids()` (guarded by `hasattr(self, "_selected_boxes")`) AND snapshot `prev_selected_boxes = set(self._selected_boxes)` (if present), `prev_anchor = getattr(self, "_as_selection_anchor", None)`, `prev_shift_range = set(self._as_shift_range) if isinstance(getattr(self, "_as_shift_range", None), set) else None`, `prev_shift_cursor = getattr(self, "_as_shift_cursor", None)`.
        - Inside `except Exception:` rollback, restore `self._selected_boxes`, `self._as_selection_anchor`, `self._as_shift_range`, `self._as_shift_cursor` cleanly.
        - On success (right before `_resync_box_indices_from_uids()`), call `self._restore_selected_box_uids(sel_uids, box0_sel)` (guarded for lightweight headless test stubs like `test_15_aud10` / `test_pa04_headless_contract`).
3. **Independent logical shift cursor (`AUD-13`):**
   - In `_as_apply_shift_range(self, target_idx, *, move_pointer)` (`L6946`): set `self._as_shift_cursor = target_idx` immediately after `self._as_shift_range = new_range`.
   - In `_on_as_shift_arrow(self, delta)` (`L6982`):
     ```python
     cur_ptr = -1 if getattr(self, "is_box0_active", False) else self.current_box_idx
     active_range = getattr(self, "_as_shift_range", None)
     shift_cursor = getattr(self, "_as_shift_cursor", None)
     if active_range is not None and shift_cursor in order:
         cur_end = shift_cursor
     else:
         cur_end = cur_ptr
     cur_pos = order.index(cur_end) if cur_end in order else 0
     new_pos = max(0, min(len(order) - 1, cur_pos + (1 if delta > 0 else -1)))
     new_idx = order[new_pos]
     if getattr(self, "_as_selection_anchor", None) not in order:
         self._as_selection_anchor = order[cur_pos]
     self._as_apply_shift_range(new_idx, move_pointer=True)
     ```
     (Gating on `active_range is not None and shift_cursor in order` ensures tests that manually set `app._as_shift_range = None` without touching `_as_shift_cursor` reset cleanly!)
   - In `on_prev_box()` (`L9625`) and `on_next_box()` (`L9655`): after moving `is_box0_active` / `current_box_idx` in All Script (when `self.var_continuous_view.get()`), clear `self._as_shift_range = None`, `self._as_shift_cursor = None`, and set `self._as_selection_anchor = -1 if self.is_box0_active else self.current_box_idx` so plain `<Up>`/`<Down>` navigation never leaves a stale shift cursor behind.

#### [MODIFY] `ui/mixins/all_script_view.py`
1. **`AUD-13` (0 new callables -> `test_mod_10` 55-callable lock intact):** Clear `self._as_shift_cursor = None` at all 7 direct anchor/range reset sites:
   - `_on_toggle_select_box_mode` (`~L700`)
   - `_on_select_all_boxes` (`~L732`)
   - `_on_deselect_all_boxes` (`~L748`)
   - `_on_as_card_sel_click` (`~L1582`)
   - `_on_as_box0_sel_click` (`~L1614`)
   - `_on_as_box0_click` (`~L1636`)
   - `_on_as_card_click` (`~L1665`)
2. **`AUD-23a` (suppress text-selection leak on Shift-drag):** Bind `<Shift-B1-Motion>` -> `lambda _e: "break"` on all 6 read-only card `tk.Text` widgets:
   - `_AllScriptPoolCard`: `self.txt_body`, `self.txt_source`
   - `_AllScriptBox0Card`: `self.txt_summary`, `self.txt_source_summary`, `self.lbl_meta`, `self.lbl_src_meta`
   (Plain `<B1-Motion>` drag-select remains completely untouched for text copying.)

---

### Component 3: Opened Files `<Enter>` Focus Resolution (`AUD-04`)

#### [MODIFY] `misora.py` (`_on_opened_files_activate`, `L13907`)
Dispatch across all 5 active editor states, always checking `winfo_exists() and winfo_ismapped()`:

```mermaid
flowchart TD
    Start["Opened Files &lt;Return&gt; / &lt;KP_Enter&gt;"] --> Sub{"subtitle_session active?"}
    Sub -->|Yes| SubTxt["_subtitle_workspace.text"]
    Sub -->|No| Cont{"var_continuous_view.get()?"}
    Cont -->|Yes| Pool{"cont_canvas mapped?"}
    Pool -->|Yes| ASBox0{"is_box0_active?"}
    ASBox0 -->|Yes| EnsureB0["Realize _as_box0_card via _focus_continuous_box(-1) if unmapped"]
    EnsureB0 --> B0Sum["_as_box0_card.txt_summary (fallback cont_canvas)"]
    ASBox0 -->|No| EnsureCard["Realize _as_visible_cards[current_box_idx] via _focus_continuous_box() if absent"]
    EnsureCard --> CardBody["card.txt_body (fallback cont_canvas)"]
    Pool -->|No| PlainCont["txt_continuous (if mapped)"]
    Cont -->|No| DlgBox0{"is_box0_active?"}
    DlgBox0 -->|Yes| DlgB0["txt_box0_summary (fallback entry_box0_title)"]
    DlgBox0 -->|No| DlgTxt["txt_dialogue"]
```

- Eliminates the nonexistent `ent_box0_title` typo (`entry_box0_title` is the real fallback, with `txt_box0_summary` primary).
- Checks `var_continuous_view` **before** `is_box0_active` so All Script Box 0 routes to `_as_box0_card.txt_summary` instead of unmapped Dialogue widgets.
- Every candidate passes `_is_focusable(w) -> w is not None and w.winfo_exists() and w.winfo_ismapped()` before `w.focus_set()`, returning `"break"`.

---

### Component 4: Setup Wizard Nested Modal Grab Restoration (`AUD-14`)

#### [MODIFY] `ui/dialogs/setup_wizard.py`
Mirror `ui/dialogs/inject_dialog.py:76-94`:
1. Add module helpers `_safe_previous_grab(parent)` and `_restore_grab(prev_grab, closing_win)`.
2. In `FirstRunSetupWizard.__init__()` (`~L160`, **before** `self.grab_set()`):
   - Capture `self._previous_grab = _safe_previous_grab(parent)`.
3. In `_close()` (`~L630`):
   - Capture `prev = getattr(self, "_previous_grab", None)`; set `self._previous_grab = None`.
   - Call `safe_grab_release(self)`, then destroy `self` if `winfo_exists()`.
   - Call `_restore_grab(prev, self)` which calls `prev.grab_set()` iff `prev is not None and prev is not self and prev.winfo_exists()`, catching `tk.TclError`.
4. **Verified `more_settings` safety (`misora.py:2338`):** When launched on first run (`from_options=False`), `parent.grab_current()` is `None`, so `_previous_grab` is `None` and `_close()` will not interfere with `_open_options_dialog("appearance")` acquiring its own grab immediately after `wait_window(dlg)` returns. When launched from Options (`from_options=True`), `parent.grab_current()` returns `options_modal.window`, so Skip / Close / Finish cleanly restores modal grab to Options.

---

### Component 5: Search Regex Catastrophic Backtracking Guard (`AUD-21`)

#### [MODIFY] `core/search_engine.py`
Expose pure-stdlib `MAX_REGEX_PATTERN_LEN = 512`, `MAX_REGEX_GROUP_DEPTH = 16`, `MAX_FINITE_REPEAT = 1000`, and `validate_safe_regex_pattern(pattern: str, flags: int = 0) -> None`:
- **Parser backend:** Try `re._parser` (Python 3.11+, verified on local Python `3.12.10`), fallback `sre_parse`, fallback minimal pure-stdlib bracket/escape-aware parser. Zero third-party deps (Rule 22 compliant).
- **Exact rejection rules (raising `re.error`):**
  1. `len(pattern) > MAX_REGEX_PATTERN_LEN` -> `re.error("Regex pattern is too long (max 512 characters).")`.
  2. Group nesting depth `> MAX_REGEX_GROUP_DEPTH` -> `re.error("Regex pattern nesting is too deep (max 16 levels).")`.
  3. Any explicit finite repeat count (`min` or finite `max != MAXREPEAT`) `> MAX_FINITE_REPEAT` -> `re.error("Unsafe regex pattern: repetition bound too large (max 1000).")`.
  4. **Nested variable quantifiers:** Any `MAX_REPEAT` / `MIN_REPEAT` with `max > 1` (skipping `POSSESSIVE_REPEAT` and contents isolated inside `ATOMIC_GROUP`, which cannot backtrack) that contains an inner `MAX_REPEAT` / `MIN_REPEAT` where `inner_max > inner_min` (e.g., `(a+)+$`, `([a-z]+)*$`, `(\w+){2,}$`, `(a?a+)+`, `(a{1,5}){2,}`). Fixed-length inner repeats (`inner_min == inner_max`, e.g., `(\d{2}-)+`) are **allowed**.
  5. **Quantified overlapping or nullable alternation:** Any `MAX_REPEAT` / `MIN_REPEAT` with `max > 1` containing a `BRANCH` where:
     - any branch is nullable (can match empty string, e.g., `(a|)+`), OR
     - any pair of branches has overlapping first-match character/category sets (respecting `re.IGNORECASE` / inline `(?i)` flags) AND is not a strictly distinguishable literal prefix pair (e.g. `(ab|ac)+` diverges at index 1 and is **allowed**, whereas `(a|a)+$`, `(a|aa)+$`, `(a|A)+$` with `IGNORECASE`, `(ab|a)+$`, `(\w|[a-z])+$`, `(a|.)+$` are **rejected**).
  6. **Quantified backreferences:** `GROUPREF` inside any repeating construct (`max > 1`, e.g. `(a+)\1+`, `(\1)+`).
  7. **Chained unbounded overlapping repeats:** 3+ consecutive unbounded `MAX_REPEAT`/`MIN_REPEAT` (`max == MAXREPEAT`) tokens whose matchable character sets pairwise overlap (e.g., `.*.*.*x`, `\w+\w+\w+$`), preventing polynomial $O(n^3+)$ backtracking while permitting common 2-term patterns like `\[rub:[^\]]+\].+?\[/rub\]`.
- **Legitimate translator regexes explicitly guaranteed to PASS:**
  - `[ぁ-ん]+`, `\[[0-9A-Fa-f]{6}\]`, `\[rub:[^\]]+\].+?\[/rub\]`, `(?:Pecorine|Kokkoro)\d+`, `(foo|bar)+`, `(ab|ac)+`, `[a+]+`, `\+\+`, `(\d{2}-)+`.
- **Wire in `ProjectSearchEngine._compile_matcher()` (`L192`):**
  ```python
  if options.use_regex:
      try:
          validate_safe_regex_pattern(q, flags)
          rx = re.compile(q, flags)
      except re.error as e:
          raise ValueError(f"Invalid regex '{q}': {e}")
  ```
  This single choke point automatically protects background project search, `misora.py:_highlight_dialogue_matches()` (`L8655`), `misora.py:on_replace_next()` (`L12066`), `misora.py:on_replace_all()` (`L12203`), and `ui/mixins/all_script_view.py:_populate_as_card_body()` (`L1273`).

#### [MODIFY] `ui/mixins/search_replace.py`
Import `validate_safe_regex_pattern` from `core.search_engine` (referenced -> satisfies `test_mod_13`'s unused-import check; 0 new callables -> preserves 20-callable lock):
- `on_start_search()` (`L226-232`): call `validate_safe_regex_pattern(query, flags)` immediately before `re.compile(query, flags)` inside the existing `except re.error as e:` block — rejects unsafe patterns synchronously in UI preflight without spawning a worker thread.
- `_apply_compiled_replacement()` (`L905`): call `validate_safe_regex_pattern(q, flags)` immediately before fallback `re.compile(q, flags)`.

#### [MODIFY] `ui/subtitle_editor.py`
- `replace()` (`L615`): import `validate_safe_regex_pattern` from `core.search_engine` and call `validate_safe_regex_pattern(key[0], flags)` immediately before `re.compile(key[0], flags)` so direct main-thread subtitle regex replace is also protected.

---

### Component 6: Workspace Hit-Test & DnD Teardown Safety (`AUD-23b`, `AUD-23d`)

#### [MODIFY] `misora.py`
1. **`_is_point_in_editor_workspace()` (`L16688-16719`, `AUD-23b`):**
   ```python
   hit = self.winfo_containing(sx, sy)
   excluded = [
       getattr(self, name, None)
       for name in ("left_frame", "left_rail", "right_rail", "side_drawer")
   ]
   saw_v_paned = False
   while hit is not None:
       for ex in excluded:
           if ex is not None and hit is ex:
               return False
       if hit is v_paned:
           saw_v_paned = True
           break
       hit = getattr(hit, "master", None)
   return saw_v_paned
   ```
   Rejects drops landing over an overlapping non-modal Toplevel (such as detached Debug Console) or `hit is None`, while continuing to return `True` for any widget inside `v_paned`.
2. **`_teardown_app_resources()` (`L1480-1495`, `AUD-23d`):**
   - Add `"_dnd_after_job"` to the existing `job_attr` cancellation tuple inside `misora.py:_teardown_app_resources()`.
   - Do **NOT** touch `ui/mixins/shell_integration.py` (preserving `test_mod_11`'s zero-`after_cancel` AST lock).

---

### Component 7: `DEC-31` Version Bump & Release Ledger Sync

#### [MODIFY] `__init__.py`
- Bump `__version__ = "1.5.1"` -> `__version__ = "1.5.2"` (`DEC-31`).

#### [MODIFY] `CHANGELOG.md`, `PROJECT_STATE.md`, `docs/project/MILESTONES.md`
- **`CHANGELOG.md`:** Update header authority note to reflect `DEC-31` compact `+1` versioning, add concise `## [1.5.1]` (Wave A, `add947e1`) and `## [1.5.2]` (Wave B) sections, and point `[Unreleased]` to `v1.5.3+` (Misora Auto Story).
- **`PROJECT_STATE.md`:** Update snapshot header, version (`1.5.2`), verification summary, and queued target (`v1.5.3+`), staying well below the `15,360 B` cap (currently `7,002 B`).
- **`docs/project/MILESTONES.md`:** Append concise `v1.5.1` (Wave A) and `v1.5.2` (Wave B) rows.
- **Post-code N-4 regeneration:** Run `python -B -W error::SyntaxWarning tools/generate_symbol_index.py` and `--check` (never hand-edit `docs/architecture/MISORA_SYMBOL_INDEX.md`).

---

## Verification Plan

### Automated Tests (Hosted CI Pinned at Exactly 43 Suites + Local Live Windows Tk)

All new headless regressions go into **existing registered CI suites** (zero new CI suite files):

| Suite | Runner | Exact New Regression Coverage |
|---|---|---|
| `tests/test_s9a_search_unicode.py` | Hosted CI (43) | `AUD-21`: rejects `(a+)+$`, `([a-z]+)*$`, `(a|a)+$`, `(a|aa)+$`, `(a|A)+$` (case-insensitive), `(\w|[a-z])+$`, `(a|.)+$`, `(ab|a)+$`, `(\w+){2,}$`, `(a+)\1+`, `.*.*.*x`, >512-char pattern, deep nesting >16, and huge `{1,5000}` fast (<50 ms) with `re.error` (and `ValueError` via `_compile_matcher`); accepts `[ぁ-ん]+`, `\[[0-9A-Fa-f]{6}\]`, `\[rub:[^\]]+\].+?\[/rub\]`, `(?:Pecorine|Kokkoro)\d+`, `(foo|bar)+`, `(ab|ac)+`, `[a+]+`, `\+\+`, `(\d{2}-)+`; verifies `SearchReplaceMixin.on_start_search` preflight & `_apply_compiled_replacement` fallback reject unsafe regexes without spawning worker threads. |
| `tests/test_pa02b_headless_contract.py` | Hosted CI (43) | `AUD-07`: pure-Python WCAG `>= 4.5:1` checks on custom `#888888`, `#777777`, `#9a9a9a`, `#111111`, `#eeeeee` editor/panel/header/highlight/accent colors; verifies `_ensure_wcag_fg(..., fallback_fn=...)` honors custom fallback; verifies built-in 4 presets keep exact `fg_text` identity and achieve `>= 4.5:1` on nudged accents. |
| `tests/test_bugfix_w1b_replace_undo_save_kernel.py` | Hosted CI (43) | `AUD-03` & `AUD-23c`: headless `on_box_new`, `on_box_paste(mode="insert")`, `on_box_cut`, `_on_card_paste_caret`, and `_apply_delta(BoxStructuralDelta)` UID selection remap + anchor/cursor reset + `var_select_box_mode` sync + rollback preservation on exception; verifies `on_box_copy` and `on_box_cut` early-return when `subtitle_session` is active; verifies `_teardown_app_resources` cancels `_dnd_after_job` (`AUD-23d`). |
| `tests/test_v15_track5_live_tk.py` | Live Windows Tk | `AUD-03` (cut/insert/undo -> `Shift+Arrow` targets remapped boxes), `AUD-13` (`Shift+Click` Box #3 checkbox idx 2 while pointer=0 -> `Shift+Down` extends `{0,1,2}` -> `{0,1,2,3}`; plain `<Down>` resets shift cursor; plain click resets cursor), `AUD-23a` (`<Shift-B1-Motion>` on pool card `txt_body`/`txt_source` and Box 0 `txt_summary`/`lbl_meta` leaves empty `sel` tag while plain `<B1-Motion>` still works), `AUD-07` (custom `#888888` theme renders `>= 4.5:1` on `txt_dialogue`, `txt_quick_edit`, `txt_raw_text`, All Script card body, headers, and accent badges, surviving bottom tab switches). |
| `tests/test_v15_track4_live_tk.py` | Live Windows Tk | `AUD-04` (fix line 151 `ent_box0_title` typo; assert `Opened Files` `<Return>` / `<KP_Enter>` focuses mapped `txt_dialogue`, Dialogue `txt_box0_summary`, All Script card `txt_body`, All Script Box 0 `txt_summary` including off-screen scroll realization, and Movie Subtitle `text`), `AUD-14` (`Options -> Run Setup Wizard -> Skip/Close/Finish` restores `grab_current() == modal.window` + destroyed-previous-grab safety + first-run `more_settings` clean transition), `AUD-23b` (`_is_point_in_editor_workspace` returns `False` when `winfo_containing` hits an overlapping non-modal Toplevel outside `v_paned`). |

### Exact Verification Commands (Execution Phase)
1. **Step A (BOM-safe in-memory compile) & Step B (hygiene caps + 0 `.pyc`):** Run exact `.github/workflows/ci-headless.yml` Step A & B snippets with `python -B -W error::SyntaxWarning`.
2. **Rule 22 check:** `python -B -W error::SyntaxWarning -c "import sys, core; assert 'tkinter' not in sys.modules and 'UnityPy' not in sys.modules"`
3. **Full 43-suite Hosted CI run (local Windows Python 3.12):** Run the exact 43-suite `python -B -W error::SyntaxWarning -m unittest -v ...` command from `.github/workflows/ci-headless.yml`.
4. **Live Windows Tk suites:** Run `tests.test_v15_track4_live_tk`, `tests.test_v15_track5_live_tk` (and full 9 live-Tk suites prior to merge).
5. **N-4 symbol index:** `python -B -W error::SyntaxWarning tools/generate_symbol_index.py` followed by `python -B -W error::SyntaxWarning tools/generate_symbol_index.py --check`.
6. **Step E (zero `.pyc`):** Confirm 0 `.pyc` files in checkout after all runs.

### Manual Verification (Post-Merge / Release Smoke)
- Launch desktop Misora (`py -3.12 -B misora.py`), verify right-aligned title shows `Misora: Story Editor v1.5.2`.
- Open a story file with Box 0 metadata, switch to All Script, test `Shift+Click` checkbox -> `Shift+Down`, `Ctrl+N` / `Ctrl+Alt+X` / `Ctrl+Z` with selected boxes, and `Opened Files` `<Enter>` in both Dialogue & All Script views.
- Open `Options -> Paths & Folders -> Run Setup Wizard -> Skip` and verify `Options` remains modal without clicking behind it.
- Enter `(a+)+$` in Search with Regex ON and confirm instant error feedback without UI freeze.
- Apply a mid-gray custom theme (`#888888` editor/panel/text) and verify crisp readable text in Dialogue, All Script, and Quick Edit, then switch back to built-in presets and confirm visual parity.
