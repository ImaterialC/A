# Implementation Plan (Lead Version — Rev 2, Tempered Against Live `v1.5.1`) — `v1.5.2`: Post-`v1.5.0` Audit Hardening Wave B

- **Author:** Lead Web AI (Gemini) — **Rev 2 tempered against live `main@add947e1` source & AST locks; ready for Senior Smart Agent local critique, expansion, and finalization**
- **Target Repo & Verified Baseline:** `ImaterialC/Misora-Editor` @ `v1.5.1` (`main@add947e1f0e2bfce991225615bcb275967094cca`, `ai-slices@a858943a6817ee0b25364eb2b3446133a1242735`)
- **Target Version (`DEC-31`):** **`1.5.2`** (compact 3-segment `+1` per code merge; docs-only / N-4 commits do not increment `__version__`).
- **CI & Architecture Governance:**
  - Keep Hosted CI pinned at exactly **43 suites** (place all new pure-Python headless tests inside existing registered CI suites; place new live-Tk tests in `tests/test_v15_track5_live_tk.py` and `tests/test_v15_track4_live_tk.py`).
  - Preserve **every** mixin AST lock verified directly on `main@add947e1`:
    - `AllScriptViewMixin` (`test_mod_10`): exact **55 callables**, zero module-scope `import misora`.
    - `ShellIntegrationMixin` (`test_mod_11`): exact **27 callables**, exact **5 `tk.*Var`s**, **AND explicitly forbids `after_idle` / `after_cancel` AST calls** inside `ui/mixins/shell_integration.py`!
    - `PanelsMixin` (`test_mod_07`): exact **13 callables** / **2 `tk.*Var`s**.
    - `ChromeMixin` (`test_mod_06`): exact **16 callables** / **16 `tk.*Var`s**.
    - `DEC-04` (`assets/icons/**` untouched), Rule 22 (`import core` loads neither `tkinter` nor `UnityPy`), and byte caps (`AGENTS.md <= 6,144 B`, `PROJECT_STATE.md <= 15,360 B`).
- **Evidence Pointers:**
  - Dual-AI Consolidated Synthesis: `ImaterialC/A` `Misora/Reviews/v150_audit/2026-12-26_V150_Dual_AI_Consolidated_Synthesis.md` (`aaad138f`)
  - Segment 4 GPT Live-Tk Audit: `ImaterialC/A` `Misora/Reviews/v150_audit/2026-12-26_Seg4_GUI_Selection_Chrome_Lifecycle_GPT.md` (`7394dade`)
  - Segment 4 Qwen Audit: `ImaterialC/A` `Misora/Reviews/v150_audit/2026-12-26_Seg4_GUI_Selection_Chrome_Lifecycle_Qwen.md` (`aaad138f`)
  - Segment 3 GPT Regex Audit: `ImaterialC/A` `Misora/Reviews/v150_audit/2026-12-26_Seg3_XUAT_MTL_MeCab_Security_GPT.md` (`f490de2a`)

---

## 0. Seven Live-Codebase Traps Caught During Rev 2 Tempering (Verified on `main@add947e1`)

1. **`test_mod_11` Explicitly Forbids `after_cancel` in `ui/mixins/shell_integration.py` (`AUD-23d`):**
   - `tests/test_mod_11_ui_mixins_shell_integration_extract.py` asserts zero `after_idle`/`after_cancel` AST calls in `shell_integration.py`.
   - **Rule:** Cancel pending `self._dnd_after_job` inside **`misora.py:_teardown_app_resources()`** (where `after_cancel` is canonical), NEVER inside `ui/mixins/shell_integration.py:_cleanup_drag_and_drop()`.
2. **Search UI Preflight Catches `re.error`, Not `ValueError`, and Main-Thread Highlight/Replace Also Runs `re.compile()` (`AUD-21`):**
   - `ui/mixins/search_replace.py` preflight validates `re.compile(query, flags)` under `except re.error as e:` before spawning the search thread.
   - **Rule:** Expose a shared pure-stdlib `validate_safe_regex_pattern(pattern: str)` in `core/search_engine.py` raising **`re.error`** (so every existing `except re.error` catches it seamlessly!), and call it in **every** regex entry point: `ProjectSearchEngine._compile_matcher()`, `SearchReplaceMixin` preflight (`ui/mixins/search_replace.py`), and any main-thread regex highlight/replace sites (`_highlight_dialogue_matches`, `on_replace_next`, `on_replace_all` in `misora.py`) so `(a+)+$` cannot freeze the Tk main thread either!
3. **Wave A (`71b5c138`) Already Made `BoxStructuralDelta` Locally Transactional in `misora.py:13537-13615` (`AUD-03`):**
   - `BoxStructuralDelta` in `_apply_delta()` now captures `prev_records`, `prev_removed`, `prev_box_idx`, `prev_is_box0`, `prev_orig_jp`, `prev_mod_uids`, `prev_locked_uids` and rolls back on exception.
   - **Rule:** Integrate `_snapshot_selected_box_uids()` / `_restore_selected_box_uids()` directly into that existing transaction (also rolling back `prev_selected_boxes`, `prev_anchor`, `prev_shift_range`, `prev_shift_cursor` on exception, and guarding via `getattr`/`hasattr` so lightweight headless test stubs like `test_bugfix_w1b` / `test_pa04_headless_contract` stay green!).
4. **Seven Direct Anchor/Range Reset Sites in `ui/mixins/all_script_view.py` Would Leave `_as_shift_cursor` Stale (`AUD-13`):**
   - `all_script_view.py` directly assigns `_as_selection_anchor` / `_as_shift_range` in 7 methods (`_on_toggle_select_box_mode`, `_on_select_all_boxes`, `_on_deselect_all_boxes`, `_on_as_card_sel_click`, `_on_as_box0_sel_click`, `_on_as_box0_click`, `_on_as_card_click`) without calling `_reset_as_selection_anchor()`.
   - **Rule:** Clear `self._as_shift_cursor = None` at all 7 sites (0 new callables -> `test_mod_10` 55-callable lock intact) AND gate `_on_as_shift_arrow()` on `self._as_shift_range is not None and self._as_shift_cursor in order` (so tests like `test_v15_track5_live_tk::test_shift_walk_recycling_and_escape` that manually set `_as_shift_range = None` also reset cursor cleanly!).
5. **Quick Edit (`ui/mixins/bottom_dock.py:113-114`) Has the Exact Same 2-Candidate WCAG Bug (`AUD-07`):**
   - Verified verbatim: `qe_editor_fg = _legacy_best_contrast_fg(t["bg_editor"], t["fg_text"], "#ffffff")` and `qe_hl_fg = _legacy_best_contrast_fg(t["highlight_bg"], t["fg_text"], "#ffffff")`.
   - **Rule:** Route **both** All Script (`ui/mixins/all_script_view.py`, which already imports `_ensure_wcag_fg` and `_wcag_muted_fg` at line 18!) AND Quick Edit (`ui/mixins/bottom_dock.py`) AND live theme re-application in `misora.py:_apply_theme_and_fonts_live()` through `_ensure_wcag_fg(..., "#14141a", "#ffffff", min_ratio=4.5)` while keeping built-in preset colors identical.
6. **Exact Quadrant Order Bug in `_on_opened_files_activate()` (`AUD-04`):**
   - Verified verbatim from `76b2bc72`: `is_box0_active` is checked *before* `var_continuous_view` AND references nonexistent `ent_box0_title`, while `var_continuous_view` points at unmapped `txt_continuous`.
   - **Rule:** Dispatch across all 5 states cleanly (`subtitle_session`, `(continuous=True, box0=True)`, `(continuous=True, box0=False)`, `(continuous=False, box0=True)`, `(continuous=False, box0=False)`), checking `winfo_exists() and winfo_ismapped()` before `focus_set()`.
7. **`_AllScriptBox0Card` Also Lacks `<Shift-B1-Motion>` Guard (`AUD-23a`):**
   - Verified in `bfa156ff`: both `_AllScriptPoolCard` (`txt_body`, `txt_source`) AND `_AllScriptBox0Card` (`txt_summary`, `txt_source_summary`) bind `<Shift-Button-1>` without `<Shift-B1-Motion>`. Guard all 4 read-only Text widgets uniformly.

---

## 1. Goal & Scope Boundary

Close every remaining GUI, focus, modal-grab, custom-theme WCAG contrast, and search regex ReDoS finding from the `v1.5.0` Dual-AI Audit in a single clean **`v1.5.2`** merge (`AUD-03`, `AUD-04`, `AUD-07`, `AUD-13`, `AUD-14`, `AUD-21`, plus `AUD-23a..d`), leaving the desktop editor fully hardened before **`v1.5.3+` (Misora Auto Story CLI)**.

---

## 2. File-by-File Implementation Design

### 2.1 Version & Release Ledger Sync (`__init__.py`, `CHANGELOG.md`, `PROJECT_STATE.md`, `docs/project/MILESTONES.md`)

1. **`__init__.py`:** Bump `__version__ = "1.5.1"` -> `__version__ = "1.5.2"` (`DEC-31`).
2. **Concise Ledger Sync (within caps: `AGENTS.md <= 6,144 B`, `PROJECT_STATE.md <= 15,360 B`):**
   - Add concise `## [1.5.1]` (`add947e1`, Wave A) and `## [1.5.2]` (Wave B) sections to `CHANGELOG.md`, and sync `PROJECT_STATE.md` + `docs/project/MILESTONES.md` snapshot/tables so active docs reflect `v1.5.2` accurately.

---

### 2.2 All Script Structural Selection Remap, Shift Cursor & Shift-Drag Guard (`misora.py`, `ui/mixins/all_script_view.py`)

Covers **`AUD-03` (P1)**, **`AUD-13` (P2)**, and **`AUD-23a` (P2)**.

1. **`AUD-03` — Atomic UID-Based Selection Remap Across All `BoxStructuralDelta` Paths (`misora.py`):**
   - Add two lightweight host helpers on `MisoraApp`:
     - `_snapshot_selected_box_uids(self) -> Tuple[Set[int], bool]`: lifts valid indices in `self._selected_boxes` to surviving UIDs via `_get_box_uid(doc.boxes[i])` plus `box0_selected = (-1 in sel)`.
     - `_restore_selected_box_uids(self, selected_uids: Set[int], box0_selected: bool) -> None`: rebuilds `self._selected_boxes` from surviving UIDs in `current_doc.boxes` (plus `-1` if `box0_selected and current_doc.has_metadata()`), calls `self._reset_as_selection_anchor()`, and persists `open_documents[open_k]["selected_boxes"]`.
   - Wire into all four missing paths:
     1. `on_box_new()` (`Ctrl+N`)
     2. `on_box_paste(mode="insert")`
     3. `on_box_cut()` (`Ctrl+Alt+X` — after `self._selected_boxes.clear()`, call `self._reset_as_selection_anchor()` and sync `open_documents[open_k]["selected_boxes"]`)
     4. `_apply_delta()` `BoxStructuralDelta` branch (`misora.py:13537-13615`): snapshot `(selected_uids, box0_selected)` and `(prev_selected_boxes, prev_anchor, prev_shift_range, prev_shift_cursor)` before the `try:` block; restore `prev_*` inside the existing `except:` rollback; on success call `_restore_selected_box_uids(selected_uids, box0_selected)` (guarded for lightweight headless stubs that omit `_selected_boxes` / `_reset_as_selection_anchor`).

2. **`AUD-13` — Independent Logical Selection Cursor (`misora.py`, `ui/mixins/all_script_view.py`):**
   - Add `self._as_shift_cursor: Optional[int] = None` in `MisoraApp.__init__` and clear it in `_reset_as_selection_anchor()`.
   - In `ui/mixins/all_script_view.py` (0 new callables -> `test_mod_10` 55-callable lock intact): clear `self._as_shift_cursor = None` at all 7 existing anchor/range reset sites (`_on_toggle_select_box_mode`, `_on_select_all_boxes`, `_on_deselect_all_boxes`, `_on_as_card_sel_click`, `_on_as_box0_sel_click`, `_on_as_box0_click`, `_on_as_card_click`).
   - In `misora.py:_as_apply_shift_range(target_idx, *, move_pointer)`: set `self._as_shift_cursor = target_idx` after computing the range.
   - In `misora.py:_on_as_shift_arrow(delta)`:
     - Determine current range endpoint: if `getattr(self, "_as_shift_range", None) is not None` and `getattr(self, "_as_shift_cursor", None) in order`, use `cur_end = self._as_shift_cursor`; else use `cur_end = -1 if getattr(self, "is_box0_active", False) else self.current_box_idx`.
     - Step `new_pos = max(0, min(len(order) - 1, order.index(cur_end) + (1 if delta > 0 else -1)))` and apply `_as_apply_shift_range(order[new_pos], move_pointer=True)` (updating both pointer and `_as_shift_cursor` and keeping focus on the newly reached visible card!).
   - Verify existing `tests/test_v15_track5_live_tk.py` (`test_shift_walk_recycling_and_escape` and `test_shift_click_body_checkbox_and_native_quick_edit`) stay 100% PASS, and add regression proving `Shift+Click` Box 3 checkbox while pointer=0 -> `Shift+Down` extends selection from `{0, 1, 2}` to `{0, 1, 2, 3}` (not shrinking to `{0, 1}`)!

3. **`AUD-23a` — Suppress Text-Selection Leak on Shift-Drag (`ui/mixins/all_script_view.py`):**
   - Bind `<Shift-B1-Motion>` -> `"break"` on all 4 read-only card `tk.Text` widgets: `_AllScriptPoolCard.txt_body`, `_AllScriptPoolCard.txt_source`, `_AllScriptBox0Card.txt_summary`, and `_AllScriptBox0Card.txt_source_summary` (preserving plain `<B1-Motion>` drag-select for text copying).

---

### 2.3 Opened Files `<Enter>` Focus Resolution (`misora.py`)

Covers **`AUD-04` (P2 — Convergent GPT + Qwen)**.

- Replace `_on_opened_files_activate()` with exact mapped-target resolution across all 5 modes:
  1. **Movie Subtitle (`vars(self).get("subtitle_session")`):** focus `getattr(sub_ws, "text", None)` if exists & mapped.
  2. **All Script (`var_continuous_view.get()`):**
     - If virtualized pool canvas is mapped (`cont_canvas.winfo_ismapped()`):
       - If `is_box0_active`: target `_as_box0_card.txt_summary` (fallback `cont_canvas`).
       - Else: if `current_box_idx` is not currently in `_as_visible_cards`, call `_focus_continuous_box(current_box_idx)` so its pool card is realized, then target `_as_visible_cards[current_box_idx].txt_body` (fallback `cont_canvas`).
     - Else (plain-text continuous mode): target `txt_continuous` iff `winfo_ismapped()`.
  3. **Dialogue — Box 0 (`is_box0_active`):** target `txt_box0_summary` if exists & mapped (fallback `entry_box0_title` — eliminating the `ent_box0_title` typo!).
  4. **Dialogue — Standard Box:** target `txt_dialogue` if exists & mapped.
- Always check `target.winfo_exists() and target.winfo_ismapped()` before `focus_set()`, and return `"break"`.

---

### 2.4 Setup Wizard Nested Modal Grab Restoration (`ui/dialogs/setup_wizard.py`)

Covers **`AUD-14` (P2 — GPT `[SANDBOX-REPRODUCED]`)**.

- Mirror `ui/dialogs/inject_dialog.py` (`_safe_previous_grab` / `_restore_grab`):
  - Before `self.grab_set()` in `FirstRunSetupWizard.__init__()`, capture `self._previous_grab = _safe_previous_grab(parent)` (calling `parent.grab_current()` safely).
  - In `_close()`, after `safe_grab_release(self)` and `self.destroy()`, restore `prev.grab_set()` ONLY if `prev is not None and prev is not self and prev.winfo_exists()` (wrapped in `try ... except tk.TclError: pass`).
  - Verify both normal `Options -> Run Setup Wizard -> Skip/Close/Finish` (Options regains grab) AND destroyed-previous-modal safety (no `TclError`).

---

### 2.5 Custom-Theme WCAG 2.1 AA 4.5:1 Contrast Floor (`ui/theme_utils.py`, `ui/mixins/all_script_view.py`, `ui/mixins/bottom_dock.py`, `misora.py`)

Covers **`AUD-07` (P2 — Convergent GPT + Qwen)**.

1. **All Script Body & Header (`ui/mixins/all_script_view.py` — `_ensure_wcag_fg` & `_wcag_muted_fg` already imported at line 18!):**
   - Replace 2-candidate `best_contrast_fg(t["bg_editor"], t["fg_text"], "#ffffff")` in `_populate_as_card_body`, `_bind_as_box0_card`, and `_render_continuous_view` with `_ensure_wcag_fg(t["fg_text"], t["bg_editor"], "#14141a", "#ffffff", min_ratio=4.5)` (built-in presets already pass 4.5:1 so they stay visually identical; custom `#888888`/`#888888` upgrades from `3.54:1` to `#14141a` at `5.18:1`!).
   - In `_apply_as_card_visual_state()` and `_bind_as_box0_card()`:
     - Route `hdr_fg` through `_ensure_wcag_fg(t["fg_text"], hdr_bg, "#14141a", "#ffffff", min_ratio=4.5)`.
     - Route `lbl_badge` (`misora_pink`), `lbl_segs` (`misora_pink`), `lbl_voice` (`accent_blue`), and `selectforeground` (`misora_pink` on `highlight_bg`) through `_ensure_wcag_fg(..., min_ratio=4.5)`.
     - Route non-spoken muted `lbl_speaker` through `_wcag_muted_fg(t["fg_muted"], hdr_bg, hdr_fg)`.
     - Route text-glyph fallbacks for `lbl_sel` (`misora_pink`) and `lbl_lock` (`accent_yellow`) on `rail_bg` through `_ensure_wcag_fg(..., rail_bg, min_ratio=4.5)`.
2. **Quick Edit & Live Theme Re-Apply (`ui/mixins/bottom_dock.py`, `misora.py`):**
   - In `ui/mixins/bottom_dock.py:113-114`: replace `_legacy_best_contrast_fg(t["bg_editor"], t["fg_text"], "#ffffff")` and `qe_hl_fg` with `_ensure_wcag_fg(..., "#14141a", "#ffffff", min_ratio=4.5)`.
   - Audit `misora.py:_apply_theme_and_fonts_live()` for `txt_dialogue`, `txt_box0_summary`, and `txt_quick_edit` so switching to a custom `#888888` theme live also enforces `>= 4.5:1`!

---

### 2.6 Search Regex Catastrophic Backtracking Guard (`core/search_engine.py`, `ui/mixins/search_replace.py`, `misora.py`)

Covers **`AUD-21` (P2 — GPT `[SANDBOX-REPRODUCED]`)**.

1. **Pure-Stdlib Validator (`core/search_engine.py:validate_safe_regex_pattern(pattern: str) -> None`):**
   - Zero third-party dependencies (Rule 22 compliant).
   - Enforces bounded pattern length (`MAX_REGEX_PATTERN_LEN = 512`, raising `re.error("Regex pattern is too long (max 512 characters).")`).
   - Uses a clean pure-stdlib regex analyzer (either `re._parser.parse()` AST walk with fallback, OR a compact zero-private-API recursive-descent regex tokenizer handling `\x` escapes, `[...]` character classes, `(...)` / `(?:...)` / `(?P<...>)` groups, `|` alternations, `{m,n}` / `*` / `+` / `?` quantifiers, and backreferences `\1`):
     - Rejects **nested quantifiers** — any quantified group/subpattern whose max repeat > 1 that contains an inner variable/unbounded quantifier (`+`, `*`, `{m,}`, `{m,n}` with `n > m`) or nested quantified group, such as `(a+)+$`, `([a-z]+)*$`, `(\w+){2,}`.
     - Rejects **quantified overlapping alternation** — any quantified group (`+`, `*`, `{m,}`) containing multiple alternation branches with overlapping/ambiguous character prefixes or repeating tokens such as `(a|a)+$`, `(a|aa)+$`, `(\w|[a-z])+`.
     - Rejects **quantified backreferences** (`\1+`, `\1*`) inside repeating constructs.
     - Raises **`re.error(f"Unsafe regex pattern (potential catastrophic backtracking): ...")`** so every existing `except re.error` site in `core/search_engine.py`, `ui/mixins/search_replace.py`, and `misora.py` handles it cleanly without unhandled exceptions!
     - **Must NOT false-positive** on legitimate translator regexes: `[ぁ-ん]+`, `\[[0-9A-Fa-f]{6}\]`, `\[rub:[^\]]+\].+?\[/rub\]`, `(?:Pecorine|Kokkoro)\d+`, `(foo|bar)+`, `[a+]+`, literal escaped `\+\+`.
2. **Wire All Regex Entry Points:**
   - `core/search_engine.py:ProjectSearchEngine._compile_matcher()`: call `validate_safe_regex_pattern(q)` BEFORE `re.compile(q, flags)`.
   - `ui/mixins/search_replace.py`: call `validate_safe_regex_pattern(query)` right before preflight `re.compile(query, flags)` so invalid/unsafe regexes fail immediately in the UI status bar without ever launching a worker thread!
   - `misora.py`: audit `_highlight_dialogue_matches()`, `on_replace_next()`, and `on_replace_all()` so main-thread regex highlights/replaces also call `validate_safe_regex_pattern()` (preventing main-thread Tk freeze!).

---

### 2.7 Targeted UI & Teardown Safety Polish (`misora.py`)

Covers **`AUD-23b/c/d` (P3 — Qwen Seg4)**:
1. **`misora.py:_is_point_in_editor_workspace()`:** Replace the `while hit is not None:` break-only loop with explicit `saw_v_paned = False`, setting `saw_v_paned = True` only when `hit is v_paned` and returning `saw_v_paned` (rejecting drops over overlapping non-modal Toplevels like Debug Console).
2. **`misora.py:on_box_cut()` & `on_box_copy()`:** Add `if vars(self).get("subtitle_session"): return` at entry (matching `on_box_paste()` and `on_delete_artificial_box()`).
3. **`misora.py:_teardown_app_resources()`:** Explicitly cancel pending `self._dnd_after_job` via `self.after_cancel(dnd_job)` and clear `self._dnd_after_job = None` inside `misora.py` (NEVER inside `ui/mixins/shell_integration.py` — preserving `test_mod_11`!).

---

## 3. Test Placement Matrix (Keep Hosted CI Pinned at 43 Suites)

| Suite | Runner | New Regression Coverage |
|---|---|---|
| `tests/test_s9a_search_unicode.py` | Hosted CI (43) | `AUD-21`: `(a+)+$`, `([a-z]+)*$`, `(a|a)+$`, `(a|aa)+$`, `(\w+){2,}$`, >512-char pattern rejected fast (<50 ms) with `re.error`; legitimate regexes (`[ぁ-ん]+`, `\[[0-9A-Fa-f]{6}\]`, `\[rub:[^\]]+\].+?\[/rub\]`, `(?:Pecorine|Kokkoro)\d+`, `(foo|bar)+`, `[a+]+`) compile and match cleanly |
| `tests/test_pa02b_headless_contract.py` | Hosted CI (43) | `AUD-07`: pure-Python WCAG >= 4.5:1 checks on custom `#888888`, `#777777`, `#9a9a9a`, `#111111`, `#eeeeee` editor/header/selection colors; built-in 4 presets unchanged |
| `tests/test_bugfix_w1b_replace_undo_save_kernel.py` | Hosted CI (43) | `AUD-03`: headless `on_box_new`, `on_box_paste(insert)`, `on_box_cut`, and `_apply_delta(BoxStructuralDelta)` UID selection remap + anchor/cursor reset + rollback preservation on exception |
| `tests/test_v15_track5_live_tk.py` | Live Tk | `AUD-03` (cut/insert/undo -> `Shift+Arrow` targets right boxes), `AUD-13` (`Shift+Click` Box 3 checkbox while pointer=0 -> `Shift+Down` extends to `{0,1,2,3}` + plain click resets cursor), `AUD-23a` (`<Shift-B1-Motion>` on pool card & Box 0 leaves empty `sel` tag), `AUD-07` (custom `#888888` theme renders >= 4.5:1 body, Quick Edit, and card header fg) |
| `tests/test_v15_track4_live_tk.py` | Live Tk | `AUD-04` (`Opened Files` `<Enter>` focuses mapped All Script card `txt_body`, All Script Box 0 `txt_summary`, Dialogue Box 0 `txt_box0_summary`, Dialogue `txt_dialogue`, and Movie Subtitle text), `AUD-14` (`Options -> Run Setup Wizard -> Skip/Close` restores `grab_current() == Options` + destroyed-previous-grab safety), `AUD-23b` (`_is_point_in_editor_workspace` returns `False` when `winfo_containing` hits non-modal Toplevel outside `v_paned`) |

---

## 4. Remaining Critique Points for Senior Smart Agent (Local Disk Check)

1. **`AUD-21` Regex AST vs Custom Tokenizer:** Confirm on local Python 3.12 whether `re._parser` (with graceful fallback) or a small zero-private-API tokenizer is cleaner, and verify every regex call site across `core/search_engine.py`, `ui/mixins/search_replace.py`, and `misora.py` (`_highlight_dialogue_matches`, `on_replace_next`, `on_replace_all`).
2. **`AUD-07` Legacy Seam Compatibility:** Verify whether `test_mod_10` or `test_mod_02` asserts any specific call count for `_legacy_best_contrast_fg` in `all_script_view.py` or `bottom_dock.py` before switching those call sites to `_ensure_wcag_fg`.
3. **`AUD-03` `on_box_paste(mode="insert")` Exact Code Inspection:** Check the exact lines of `on_box_paste(mode="insert")` and `on_box_new()` in `misora.py` to confirm whether `BoxStructuralDelta` already records/replays any selection state or if UID lifting before mutation handles all forward/undo/redo paths cleanly.
4. **`AUD-14` `FirstRunSetupWizard` `more_settings` Path:** Verify that when launched from first-run (`from_options=False`) with `action == "more_settings"`, `_previous_grab` is `None` so `_close()` doesn't interfere with `_open_options_dialog("appearance")` acquiring its own grab immediately after `wait_window(dlg)` returns.
