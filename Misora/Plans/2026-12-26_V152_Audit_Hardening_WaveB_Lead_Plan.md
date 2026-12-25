# Implementation Plan (Lead Version) — `v1.5.2`: Post-`v1.5.0` Audit Hardening Wave B (GUI Selection/Anchor, Focus, Modal Grab, Custom-Theme WCAG & Search Regex Safety)

- **Author:** Lead Web AI (Gemini) — **for Senior Smart Agent local codebase audit, critique, tempering, and expansion**
- **Target Repo & Verified Baseline:** `ImaterialC/Misora-Editor` @ `v1.5.1` (`main@add947e1f0e2bfce991225615bcb275967094cca`, `ai-slices@a858943a6817ee0b25364eb2b3446133a1242735`)
- **Target Version (`DEC-31`):** **`1.5.2`** (compact 3-segment `+1` per code merge; docs-only / N-4 commits do not increment `__version__`).
- **CI & Architecture Governance:**
  - Keep Hosted CI pinned at exactly **43 suites** (add new pure-Python headless tests inside existing registered CI suites; add new live-Tk tests in existing live-Tk suites such as `tests/test_v15_track5_live_tk.py` and `tests/test_v15_track4_live_tk.py`).
  - Preserve **every** mixin AST lock: `AllScriptViewMixin` (`test_mod_10`, exact 55 callables), `PanelsMixin` (`test_mod_07`, 13 callables / 2 `tk.*Var`), `ChromeMixin` (`test_mod_06`, 16 callables / 16 `tk.*Var`), `ShellIntegrationMixin` (`test_mod_11`, 27 callables / 5 `tk.*Var` — including any `after_cancel` lock!), `BottomDockMixin`, `DEC-04` (`assets/icons/**` untouched), and Rule 22 (`import core` loads neither `tkinter` nor `UnityPy`).
- **Evidence Pointers:**
  - Dual-AI Consolidated Synthesis: `ImaterialC/A` `Misora/Reviews/v150_audit/2026-12-26_V150_Dual_AI_Consolidated_Synthesis.md` (`aaad138f`)
  - Segment 4 GPT Live-Tk Audit: `ImaterialC/A` `Misora/Reviews/v150_audit/2026-12-26_Seg4_GUI_Selection_Chrome_Lifecycle_GPT.md` (`7394dade`)
  - Segment 4 Qwen Audit: `ImaterialC/A` `Misora/Reviews/v150_audit/2026-12-26_Seg4_GUI_Selection_Chrome_Lifecycle_Qwen.md` (`aaad138f`)
  - Segment 3 GPT Regex Audit: `ImaterialC/A` `Misora/Reviews/v150_audit/2026-12-26_Seg3_XUAT_MTL_MeCab_Security_GPT.md` (`f490de2a`)

---

## 1. Goal & Scope Boundary

Close every remaining GUI, focus, modal-grab, custom-theme WCAG contrast, and search regex ReDoS finding from the `v1.5.0` Dual-AI Audit in a single clean **`v1.5.2`** merge (`AUD-03`, `AUD-04`, `AUD-07`, `AUD-13`, `AUD-14`, `AUD-21`, plus targeted `AUD-23` UI safety items), leaving the desktop editor fully hardened before shifting focus to **`v1.5.3+` (Misora Auto Story CLI)**.

---

## 2. File-by-File Implementation Design

### 2.1 Version & Release Ledger Sync (`__init__.py`, `CHANGELOG.md`, `PROJECT_STATE.md`, `docs/project/MILESTONES.md`)

1. **`__init__.py`:** Bump `__version__ = "1.5.1"` -> `__version__ = "1.5.2"` (`DEC-31`).
2. **Concise Doc Sync (within caps: `AGENTS.md <= 6,144 B`, `PROJECT_STATE.md <= 15,360 B`):**
   - Record both `v1.5.1` (`add947e1`, Wave A) and `v1.5.2` (Wave B) succinctly in `CHANGELOG.md`, `PROJECT_STATE.md`, and `docs/project/MILESTONES.md` (since `v1.5.1` kept those ledgers lean).

---

### 2.2 All Script Structural Selection Remap & Shift-Click Cursor Continuity (`misora.py`, `ui/mixins/all_script_view.py`)

Covers **`AUD-03` (P1 — Convergent GPT + Qwen)**, **`AUD-13` (P2 — GPT `[SANDBOX-REPRODUCED]`)**, and **`AUD-23a` (`Shift-B1-Motion` text-selection leak — Qwen)**.

1. **`AUD-03` — Atomic UID-Based Selection Remap & Anchor Reset Across All `BoxStructuralDelta` Paths (`misora.py`):**
   - **Problem:** `on_box_new()` (Ctrl+N), `on_box_paste(mode="insert")`, `on_box_cut()` (clears `_selected_boxes` without `_reset_as_selection_anchor()`), and `_apply_delta(BoxStructuralDelta)` never remap `_selected_boxes` by surviving UID nor reset `_as_selection_anchor` / `_as_shift_range` / `_as_shift_cursor`. Subsequent Copy/Cut/Replace/Shift+Arrow silently targets the **wrong boxes**.
   - **Design:**
     - Add two small host helpers in `misora.py` (reusing the exact proven pattern from `on_insert_continuation_box()` / `on_delete_artificial_box()` / `DocumentRecordsDelta`):
       - `_snapshot_selected_box_uids(self) -> Tuple[Set[int], bool]`: lifts `self._selected_boxes` to `(surviving_uids, box0_selected)` before a structural mutation.
       - `_restore_selected_box_uids(self, selected_uids: Set[int], box0_selected: bool) -> None`: rebuilds `self._selected_boxes` from surviving UIDs in `current_doc.boxes` (plus `-1` if `box0_selected and current_doc.has_metadata()`), calls `self._reset_as_selection_anchor()`, and syncs `open_documents[open_k]["selected_boxes"]`.
     - Wire into all four missing paths:
       1. `on_box_new()` (`Ctrl+N`)
       2. `on_box_paste(mode="insert")`
       3. `on_box_cut()` (`Ctrl+Alt+X` — after clearing `_selected_boxes`, call `_reset_as_selection_anchor()` and sync `open_documents`)
       4. `_apply_delta()` `BoxStructuralDelta` branch (lift before mutation; remap + `_reset_as_selection_anchor()` after `_rebuild_boxes()` / `_resync_box_indices_from_uids()`, and preserve rollback snapshot on exception per `AUD-10`!).

2. **`AUD-13` — Independent Logical Selection Cursor for `Shift+Click -> Shift+Arrow` (`misora.py`, `ui/mixins/all_script_view.py`):**
   - **Problem:** Shift-clicking Box 3's checkbox (`move_pointer=False`) selects `[0, 1, 2]` while keeping `current_box_idx == 0`. Pressing `Shift+Down` immediately after calculates the next step from `current_box_idx` (`0 -> 1`) and **shrinks** the selection to `[0, 1]` instead of extending to Box 4 (`[0, 1, 2, 3]`).
   - **Design:**
     - Track `self._as_shift_cursor: Optional[int] = None` alongside `_as_selection_anchor` and `_as_shift_range` in `misora.py`.
     - Clear `_as_shift_cursor = None` inside `_reset_as_selection_anchor()`, select-all/deselect, and file/structural resets.
     - In `_as_apply_shift_range(target_idx, *, move_pointer: bool = True)`: update `self._as_shift_cursor = target_idx` on every Shift-Click and Shift-Arrow range operation!
     - In `_on_as_shift_arrow(delta)`: compute the current range endpoint from `self._as_shift_cursor` when a shift range is active (falling back to `-1 if self.is_box0_active else self.current_box_idx` when starting a fresh shift walk), step by `delta` inside `_compute_as_selectable_order()`, and apply `_as_apply_shift_range(next_target, move_pointer=True)` (updating both pointer and `_as_shift_cursor` so focus scrolls to the newly reached card cleanly).
     - **Preserve `AllScriptViewMixin` exact 55-callable lock (`test_mod_10`)**: keep all new helpers on `MisoraApp` in `misora.py` or as module-level functions if needed!

3. **`AUD-23a` — Prevent Text-Selection Leak on `Shift+Click` Drag (`ui/mixins/all_script_view.py`):**
   - In `_AllScriptPoolCard.__init__` (and `_AllScriptBox0Card` if applicable), bind `<Shift-B1-Motion>` (returning `"break"`) on read-only `txt_body` and `txt_source` right beside existing `<Shift-Button-1>` so slightly moving the mouse during Shift+Click never leaks a stale `"sel"` tag from a recycled card while preserving plain mouse drag-select for text copy!

---

### 2.3 Opened Files `<Enter>` Target Resolution (`misora.py`)

Covers **`AUD-04` (P2 — Convergent GPT + Qwen `[SANDBOX-REPRODUCED]`)**.

- **Problem:** `_on_opened_files_activate()` (`misora.py:13849-13867`) tries to focus:
  - `txt_continuous` in All Script view — which is `pack_forget()`'d (unmapped) for virtualized bundle stories, leaving focus stranded in `Opened Files`;
  - `ent_box0_title` in Box 0 — a **nonexistent attribute typo** (actual widgets are `entry_box0_title` / `txt_box0_summary` in Dialogue mode and `_as_box0_card.txt_summary` in All Script mode).
- **Design:**
  - Resolve the visible, mapped target editor cleanly in priority order:
    1. **Movie Subtitle mode (`vars(self).get("subtitle_session")`):** focus the mapped subtitle workspace text editor (`_subtitle_workspace` active text widget).
    2. **All Script view (`var_continuous_view.get()`):**
       - If virtualized pool is active (`cont_canvas.winfo_ismapped()`):
         - If `is_box0_active` and `_as_box0_card` is mapped -> focus `_as_box0_card.txt_summary` (or `cont_canvas`).
         - Else focus the active visible card's `txt_body` (`_as_visible_cards.get(self.current_box_idx)`) if mapped, else ensure active card is scrolled into view (`_focus_continuous_box`) and focus its `txt_body` or `cont_canvas`.
       - Else (plain-text continuous fallback) -> focus `txt_continuous` only if `winfo_ismapped()`.
    3. **Dialogue view — Box 0 (`is_box0_active`):** focus `txt_box0_summary` (or `entry_box0_title`) if mapped.
    4. **Dialogue view — Standard Box:** focus `txt_dialogue` if mapped (checking `winfo_exists()` and `winfo_ismapped()` before calling `focus_set()`).
  - Always return `"break"`.

---

### 2.4 Setup Wizard Nested Modal Grab Restoration (`ui/dialogs/setup_wizard.py`)

Covers **`AUD-14` (P2 — GPT `[SANDBOX-REPRODUCED]`)**.

- **Problem:** Launching `FirstRunSetupWizard` from `Options -> Paths & Folders` (`from_options=True`) takes `self.grab_set()`, and `_close()` calls `safe_grab_release(self)` without restoring `OptionsSettingsModal`'s prior grab — leaving Options open and non-modal (`grab_current() == None`).
- **Design:**
  - Mirror `ui/dialogs/inject_dialog.py`'s proven pattern (`_safe_previous_grab` / `_restore_grab`):
    - Capture `self._previous_grab = _safe_previous_grab(parent)` **before** calling `self.grab_set()`.
    - On every exit path in `_close()`, call `safe_grab_release(self)`, destroy `self`, and then restore `prev_grab.grab_set()` ONLY if `prev_grab is not None and prev_grab is not self and prev_grab.winfo_exists()` (wrapped safely in `try ... except tk.TclError: pass`), handling the case where `action == "more_settings"` vs `from_options=True` cleanly (when `from_options=True`, Options is still alive and regains grab; when launched standalone at first-run, `_previous_grab` is `None`).

---

### 2.5 Custom-Theme WCAG 2.1 AA 4.5:1 Contrast Floor (`ui/theme_utils.py`, `ui/mixins/all_script_view.py`, `ui/mixins/bottom_dock.py`)

Covers **`AUD-07` (P2 — Convergent GPT + Qwen `[SANDBOX-REPRODUCED]`)**.

- **Problem:**
  1. `ui/mixins/all_script_view.py:1239` (and shared Quick Edit text color in `ui/mixins/bottom_dock.py`) uses `best_contrast_fg(t["bg_editor"], t["fg_text"], "#ffffff")`, which picks between `fg_text` and white only — producing `3.54:1` (`< 4.5:1`) when `bg_editor == fg_text == "#888888"`.
  2. `ui/mixins/all_script_view.py:1161-1183, 1250-1251` applies raw `t["misora_pink"]`, `t["accent_blue"]`, and `t["fg_muted"]` onto `hdr_bg` / `highlight_bg` without WCAG guards (`_ensure_wcag_fg` / `_wcag_muted_fg`).
- **Design:**
  - Keep all 4 built-in presets visually identical (they already pass >= 4.5:1!).
  - For normal-size body text in All Script (`_populate_as_card_body`, `_render_continuous_view`) and Quick Edit (`ui/mixins/bottom_dock.py`), switch to `_ensure_wcag_fg(t["fg_text"], t["bg_editor"], "#14141a", "#ffffff", min_ratio=4.5)` (which keeps `t["fg_text"]` untouched whenever it already meets 4.5:1, and falls back to the higher-contrast `#14141a` or `#ffffff` — giving `5.18:1` on `#888888`!).
  - Route All Script card header `lbl_badge`, `lbl_segs`, `lbl_voice`, `lbl_speaker` (non-spoken muted), and `selectforeground` through `_ensure_wcag_fg(..., min_ratio=4.5)` / `_wcag_muted_fg(...)` matching Box 0's already-guarded header pattern.

---

### 2.6 Search Regex Catastrophic Backtracking Protection (`core/search_engine.py`)

Covers **`AUD-21` (P2 — GPT Seg3 S3-04 `[SANDBOX-REPRODUCED]`)**.

- **Problem:** User-supplied regex patterns like `(a+)+$` passed to stdlib `re.finditer()` pin a search worker thread exponentially and cannot be interrupted by a cancellation event.
- **Design (Pure-Stdlib, Rule 22 Compliant — Zero External Dependencies):**
  - Add a pure-stdlib static regex complexity validator `_validate_safe_regex_pattern(pattern: str) -> None` inside `core/search_engine.py` called by `_compile_matcher()` when `options.use_regex` is `True`:
    1. Enforce a generous bounded pattern length cap (e.g., `MAX_REGEX_PATTERN_LEN = 512`) so malformed megabyte regexes fail fast with `ValueError`.
    2. Parse/tokenize the regex (handling `\` escapes and `[...]` character classes cleanly, ignoring literal `+`/`*`/`?` inside character classes!) to reject **nested/ambiguous quantifiers** (e.g., a quantified group `(...)+` / `(...)*` / `(...){m,n}` containing an inner unbounded quantifier `+`, `*`, `{m,}` or overlapping alternation inside a quantified group like `(a|a)+` / `(a|aa)+`) with a clear user-facing `ValueError("Unsafe regex pattern: nested quantifiers can freeze search...")`.
    3. Also reject excessive backreference+quantifier combinations (e.g., `\1+` on large captures) and bound maximum search-line length per regex scan if needed (preserving normal Priconne dialogue/script lines).
  - *Alternative for Smart Agent to evaluate:* If `re._parser` / `sre_parse` (Python 3.12 stdlib!) can walk the exact parsed AST of the regex cleanly in ~35 lines, it eliminates manual regex-lexer edge cases (character classes, comments `(?x)`, non-capturing groups `(?:...)`, lookarounds)! Ask Smart Agent to verify `re._parser` availability in Python 3.12 vs clean custom parser.

---

### 2.7 Targeted UI & Shortcut Safety Polish (`misora.py`, `ui/mixins/shell_integration.py`)

Covers **`AUD-23b/c/d` (P3 — Qwen Seg4)**:
1. **`misora.py:_is_point_in_editor_workspace()`:** Track `saw_v_paned = False`, set `saw_v_paned = True` when `hit is v_paned`, and return `saw_v_paned` instead of unconditional `True` (prevents false-positive workspace drop when an overlapping non-modal Toplevel like Debug Console sits over `v_paned`'s bounding box).
2. **`misora.py:on_box_cut()` & `on_box_copy()`:** Add explicit `if vars(self).get("subtitle_session"): return` guards at entry (matching `on_box_paste()` and `on_delete_artificial_box()`).
3. **`ui/mixins/shell_integration.py:_cleanup_drag_and_drop()`:** Cancel pending `self._dnd_after_job` ONLY IF `test_mod_11_ui_mixins_shell_integration_extract.py` permits `after_cancel` inside `shell_integration.py` (otherwise keep existing entry-guard mitigation or cancel from `misora.py:_teardown_app_resources()` without breaking `test_mod_11`!).

---

## 3. Test Placement Matrix (Keep Hosted CI Pinned at 43 Suites)

| Suite | Runner | New Regression Coverage |
|---|---|---|
| `tests/test_s9a_search_unicode.py` | Hosted CI (43) | `AUD-21`: `(a+)+$`, `([a-z]+)*$`, `(a|aa)+$` rejected fast with `ValueError` (<50 ms), while legitimate regexes (`[ぁ-ん]+`, `(?:Pecorine|Kokkoro)\d+`, `\[[0-9A-Fa-f]{6}\]`, literal `[a+]+`) still compile and match cleanly |
| `tests/test_pa02b_headless_contract.py` | Hosted CI (43) | `AUD-07`: pure-Python WCAG >= 4.5:1 checks on custom gray/saturated/near-black `bg_editor`/`fg_text` (`#888888`, `#777777`, `#9a9a9a`, `#111111`, `#eeeeee`) and card header helper contrast |
| `tests/test_bugfix_w1b_replace_undo_save_kernel.py` | Hosted CI (43) | `AUD-03`: headless `_apply_delta(BoxStructuralDelta)` & `on_box_cut`/`on_box_new`/`on_box_paste(insert)` selection UID remap + anchor/cursor reset |
| `tests/test_v15_track5_live_tk.py` | Live Tk | `AUD-03` (cut/insert/undo -> `Shift+Arrow` selects right boxes), `AUD-13` (`Shift+Click` Box 3 checkbox while pointer=0 -> `Shift+Down` extends to `[0,1,2,3]`), `AUD-23a` (`<Shift-B1-Motion>` produces empty `sel` tag), `AUD-07` (custom `#888888` theme renders >= 4.5:1 body & header fg) |
| `tests/test_v15_track4_live_tk.py` | Live Tk | `AUD-04` (`Opened Files` `<Enter>` focuses mapped All Script card `txt_body`, All Script Box 0 summary, Dialogue Box 0 `txt_box0_summary`, Dialogue `txt_dialogue`, and Movie Subtitle text), `AUD-14` (`Options -> Run Setup Wizard -> Close` restores `grab_current() == Options` + destroyed-parent safety), `AUD-23b` (`_is_point_in_editor_workspace` rejects overlapping non-modal Toplevel) |

---

## 4. Open Audit Points for Senior Smart Agent to Critique & Finalize

1. **`test_mod_*` Lock Audit:** Verify exact AST assertions in `test_mod_10` (`AllScriptViewMixin` 55 callables), `test_mod_11` (`ShellIntegrationMixin` 27 callables / 5 `tk.*Var` / `after_cancel` rules), `test_mod_07` (`PanelsMixin`), and `test_pa02b_headless_contract` before placing any helper.
2. **Regex Guard Implementation (`AUD-21`):** Weigh Python 3.12 stdlib `re._parser.parse()` AST inspection vs a tiny zero-private-API custom regex tokenizer so it stays future-proof across Python 3.12/3.13 without false-positively rejecting real translator regexes (like `\[rub:[^\]]+\].+?\[/rub\]` or `(?:foo|bar)+`).
3. **`AUD-13` `Shift+Click` -> `Shift+Arrow` Pointer Behavior:** Confirm whether pressing `Shift+Down` after a `move_pointer=False` Shift-Click should move `current_box_idx` to the new cursor (`Box 4`) so focus/scroll follows the growing selection smoothly, while leaving `Shift+Click` on `lbl_sel` itself `move_pointer=False`.
4. **`AUD-07` Quick Edit & Dialogue View Parity:** Check `ui/mixins/bottom_dock.py` and `misora.py` to see if `txt_dialogue` or `txt_quick_edit` also use 2-candidate `best_contrast_fg(bg_editor, fg_text, "#ffffff")` and should share the same `_ensure_wcag_fg(..., min_ratio=4.5)` guard consistently.
5. **Subtitle Shortcut Dispatch (`AUD-23c`):** Verify whether `self.current_doc` can ever remain non-`None` while `subtitle_session` is active, and confirm adding explicit `subtitle_session` guards to `on_box_cut`/`on_box_copy` has zero regressions on `test_sub02_subtitle_workspace_ui`.
