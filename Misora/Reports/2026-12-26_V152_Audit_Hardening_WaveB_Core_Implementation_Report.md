# `v1.5.2` Audit Hardening Wave B — Core Implementation Report

- **Date:** 2026-12-26
- **Baseline:** `ImaterialC/Misora-Editor` `main@add947e1f0e2bfce991225615bcb275967094cca` (`v1.5.1`)
- **Target Version (`DEC-31`):** `1.5.2`
- **Approved Plan:** `ImaterialC/A` `Misora/Plans/2026-12-26_V152_Audit_Hardening_WaveB_Final_Plan.md` (`82ec7339`)
- **Workspace State:** Uncommitted edits in `D:\Misora-Editor` (9 source files modified, 0 `.pyc` files).

---

## Changes

- **`__init__.py`**
  - Bumped `__version__` from `"1.5.1"` to `"1.5.2"` (`DEC-31`).
- **`ui/theme_utils.py`** (`AUD-07`)
  - Extended `_ensure_wcag_fg()` with optional keyword-only `fallback_fn` (defaulting to `best_contrast_fg`) so extracted UI mixins can preserve `resolve_legacy_callable("best_contrast_fg", ...)` AST locks and host monkey-patch interception while enforcing WCAG 2.1 AA `>= 4.5:1`.
- **`ui/mixins/all_script_view.py`** (`AUD-07`, `AUD-13`, `AUD-23a`)
  - Preserved exact 55-callable `AllScriptViewMixin` surface and `resolve_legacy_callable("best_contrast_fg", ...)` in all 4 `test_mod_10`-locked methods.
  - Enforced `>= 4.5:1` contrast via `_ensure_wcag_fg(..., fallback_fn=_legacy_best_contrast_fg)` for `editor_fg`, `hdr_fg`, `card_fg`, and hue-preserving `_wcag_muted_fg(..., min_ratio=4.5)` for card accents (`lbl_badge`, `lbl_segs`, `lbl_voice`, `lbl_sel`/`lbl_lock` text fallbacks, `selectforeground`, and Box 0 `meta_sep`).
  - Cleared `self._as_shift_cursor = None` at all 7 direct anchor/range reset sites (`_on_toggle_select_box_mode`, `_on_select_all_boxes`, `_on_deselect_all_boxes`, `_on_as_card_sel_click`, `_on_as_box0_sel_click`, `_on_as_box0_click`, `_on_as_card_click`).
  - Bound `<Shift-B1-Motion>` -> `"break"` on all 6 read-only card `tk.Text` widgets (`_AllScriptPoolCard.txt_body`/`txt_source`, `_AllScriptBox0Card.txt_summary`/`txt_source_summary`/`lbl_meta`/`lbl_src_meta`) without affecting plain `<B1-Motion>`.
- **`ui/mixins/bottom_dock.py`** (`AUD-07`)
  - Routed Quick Edit, Raw Text, Ruby View, MeCab button, and bottom tab normal foregrounds/selection foregrounds in `_build_bottom_dock`, `_sync_raw_text_mecab_button`, `_update_bottom_tab_styles`, and `_apply_raw_text_ruby_theme` through `_ensure_wcag_fg(..., "#14141a", "#ffffff", min_ratio=4.5, fallback_fn=...)`.
- **`core/search_engine.py`** (`AUD-21`)
  - Added pure-stdlib `validate_safe_regex_pattern(pattern, flags=0)` (`MAX_REGEX_PATTERN_LEN=512`, `MAX_REGEX_GROUP_DEPTH=16`, `MAX_FINITE_REPEAT=1000`) using `re._parser` (with `sre_parse` / minimal fallback) to reject nested variable quantifiers, quantified nullable/overlapping alternations (case-folding under `re.IGNORECASE`), quantified backreferences, and 3+ chained unbounded overlapping quantifiers with `re.error`.
  - Wired `validate_safe_regex_pattern(q, flags)` into `ProjectSearchEngine._compile_matcher()`.
- **`ui/mixins/search_replace.py`** (`AUD-21`)
  - Preserved exact 20-callable `SearchReplaceMixin` surface (`test_mod_13`).
  - Wired `validate_safe_regex_pattern()` into `on_start_search()` preflight and `_apply_compiled_replacement()` fallback before `re.compile()`.
- **`ui/subtitle_editor.py`** (`AUD-21`)
  - Wired `validate_safe_regex_pattern(key[0], flags)` before `re.compile()` in `replace()`.
- **`ui/dialogs/setup_wizard.py`** (`AUD-14`)
  - Added `_safe_previous_grab()` and `_restore_grab()` mirroring `ui/dialogs/inject_dialog.py`; captured `self._previous_grab` before `self.grab_set()` in `FirstRunSetupWizard.__init__()` and restored it in `_close()` after `safe_grab_release(self)` and `self.destroy()`.
- **`misora.py`** (`AUD-03`, `AUD-04`, `AUD-07`, `AUD-13`, `AUD-23b/c/d`)
  - Added `self._as_shift_cursor = None` in `__init__` and `_reset_as_selection_anchor()`; updated `_as_apply_shift_range()`, `_on_as_shift_arrow()`, `on_prev_box()`, and `on_next_box()` (`AUD-13`).
  - Added `_snapshot_selected_box_uids()` and `_restore_selected_box_uids()`, wired into `on_box_new()` (plus `_resync_box_indices_from_uids()`), `on_box_paste(mode="insert")`, `on_box_cut()`, `_on_card_paste_caret()`, and `_apply_delta()` `BoxStructuralDelta` with full exception rollback (`AUD-03`).
  - Rewrote `_on_opened_files_activate()` across all 5 mapped-widget states (subtitle, All Script Box 0 with off-screen realization, All Script standard card with realization, Dialogue Box 0 `txt_box0_summary`/`entry_box0_title`, Dialogue `txt_dialogue`) (`AUD-04`).
  - Routed `_apply_theme_and_fonts_live()` `panel_fg`, `editor_fg`, `hl_fg`, `r_btn_fg`, and checkbutton fallback colors through `_ensure_wcag_fg(..., "#14141a", "#ffffff", min_ratio=4.5)` (`AUD-07`).
  - Fixed `_is_point_in_editor_workspace()` with explicit `saw_v_paned = False` (`AUD-23b`), added `subtitle_session` early-return guards to `on_box_new()`, `on_box_copy()`, and `on_box_cut()` (`AUD-23c`), and added `"_dnd_after_job"` to `_teardown_app_resources()`'s `job_attr` cancellation tuple without touching `ui/mixins/shell_integration.py` (`AUD-23d`).

---

## Verification Performed & Unverified Scope

- **Verified:** Single quick in-memory UTF-8-SIG compile (`python -B -W error::SyntaxWarning`) across all 9 modified files + Rule 22 check (`import core` loads neither `tkinter` nor `UnityPy`) — **PASS** (0 `.pyc` files).
- **Unverified (deferred to Test/Chores Agent per quota rules):**
  - Full 43-suite Hosted CI headless unittest run (including `test_mod_10`, `test_mod_11`, `test_mod_13`, `test_pa02b`, `test_bugfix_w1b`, `test_s9a`).
  - Live Windows Tk suites (`test_v15_track4_live_tk`, `test_v15_track5_live_tk`, and remaining live-Tk suites).
  - Authoring the planned regression tests and updating `test_v15_track4_live_tk.py:151` (`ent_box0_title` typo).
  - N-4 symbol index regeneration (`tools/generate_symbol_index.py` + `--check`) and ledger updates (`CHANGELOG.md`, `PROJECT_STATE.md`, `docs/project/MILESTONES.md`).

---

## Test Focus

1. **`AUD-21` (`tests/test_s9a_search_unicode.py`):** Reject `(a+)+$`, `([a-z]+)*$`, `(a|a)+$`, `(a|aa)+$`, `(a|A)+$` (`IGNORECASE`), `(\w|[a-z])+$`, `(a|.)+$`, `(ab|a)+$`, `(\w+){2,}$`, `(a+)\1+`, `.*.*.*x`, >512 chars, >16 nesting, and `{1,5000}` in <50 ms with `re.error` / `ValueError`; allow `[ぁ-ん]+`, `\[[0-9A-Fa-f]{6}\]`, `\[rub:[^\]]+\].+?\[/rub\]`, `(?:Pecorine|Kokkoro)\d+`, `(foo|bar)+`, `(ab|ac)+`, `[a+]+`, `\+\+`, `(\d{2}-)+`; verify `SearchReplaceMixin.on_start_search` preflight rejects without spawning threads.
2. **`AUD-07` (`tests/test_pa02b_headless_contract.py` + `test_v15_track5_live_tk.py`):** Verify custom `#888888`/`#777777`/`#9a9a9a`/`#111111`/`#eeeeee` themes achieve `>= 4.5:1` across Dialogue, Quick Edit, Raw Text, and All Script cards/accents (surviving bottom tab switches), and verify `test_mod_10` passes unchanged.
3. **`AUD-03` & `AUD-23c/d` (`tests/test_bugfix_w1b_replace_undo_save_kernel.py` + `test_v15_track5_live_tk.py`):** Verify UID selection remap, anchor/cursor reset, `var_select_box_mode` sync, and exception rollback across `on_box_new`, `on_box_paste(insert)`, `on_box_cut`, `_on_card_paste_caret`, and `_apply_delta(BoxStructuralDelta)`; verify `subtitle_session` guards and `_dnd_after_job` cancellation in `_teardown_app_resources`.
4. **`AUD-13` & `AUD-23a` (`tests/test_v15_track5_live_tk.py`):** Verify `Shift+Click` Box #3 checkbox (idx 2) while pointer=0 -> `Shift+Down` extends `{0,1,2}` to `{0,1,2,3}`, plain `<Down>` resets shift cursor, and `<Shift-B1-Motion>` on card/Box 0 `tk.Text` widgets leaves empty `sel` tag.
5. **`AUD-04`, `AUD-14`, `AUD-23b` (`tests/test_v15_track4_live_tk.py`):** Fix line 151 `ent_box0_title` typo; verify `<Return>`/`<KP_Enter>` focus across all 5 editor modes; verify `Options -> Run Setup Wizard -> Skip/Close/Finish` restores `grab_current() == modal.window` + destroyed-grab safety + first-run `more_settings`; verify `_is_point_in_editor_workspace()` returns `False` over overlapping non-modal Toplevel.

---

## Remaining Chores

- Author regression tests in `tests/test_s9a_search_unicode.py`, `tests/test_pa02b_headless_contract.py`, `tests/test_bugfix_w1b_replace_undo_save_kernel.py`, `tests/test_v15_track4_live_tk.py` (including fixing line 151), and `tests/test_v15_track5_live_tk.py` (keeping Hosted CI pinned at 43 suites).
- Run full 43-suite headless CI + live Windows Tk suites and confirm 0 failures and 0 `.pyc` files.
- Update `CHANGELOG.md`, `PROJECT_STATE.md`, and `docs/project/MILESTONES.md` for `v1.5.1`/`v1.5.2` within byte caps.
- Regenerate N-4 symbol index (`python -B -W error::SyntaxWarning tools/generate_symbol_index.py` + `--check`).

---

## Repair Handoff Note (2026-12-26 — Step D Blockers Resolved)

Resolved the 2 production defects and 2 test-fixture errors reported in `2026-12-26_V152_Audit_Hardening_WaveB_Verification_Report.md` (`58568d79c8656885c6180423a35b8ac9dd003c5c`) in `D:\Misora-Editor` (uncommitted worktree on `main@add947e1f0e2bfce991225615bcb275967094cca`):

1. **`core/search_engine.py` (`AUD-21`):**
   - Root cause: Python 3.12's `re._parser.parse()` folds single-character alternations into `IN` charsets (`(a|A)+$` with `re.IGNORECASE` -> `(IN, [(LITERAL, 97), (LITERAL, 65)])`, `(\w|[a-z])+$` -> `(IN, [(CATEGORY, CATEGORY_WORD), (RANGE, (97, 122))])`), bypassing the AST `BRANCH` check.
   - Fix: Extracted `_check_branch_list_overlap(branches, ignorecase)` and added `_quantifier_is_repeated()` + `_check_raw_folded_alternations(pattern, flags, root_ic)` to inspect raw `|` alternations (respecting escapes, char classes, inline flags, atomic groups, and lookarounds) before CPython folds them into `IN`, leaving `[0-9A-Fa-f]{6}` and all translator patterns accepted.
2. **`ui/theme_utils.py` (`AUD-07`):**
   - Fix: In `_ensure_wcag_fg()`, validate the color returned by `resolver(bg_hex, dark_fg, light_fg)`. When `bg_hex` is valid `#RRGGBB` and the returned color is invalid or still `< min_ratio` (e.g. `#777777` with `#14141a` / `#ffffff`), fall back to `best_contrast_fg(bg_hex, "#000000", "#ffffff")` (`#000000` yields `4.69:1` on `#777777`). Preserves preset identity and `fallback_fn` monkey-patch semantics.
3. **`tests/test_bugfix_w1b_replace_undo_save_kernel.py` (2 fixture errors):**
   - `test_17_aud03_selection_uid_remap_and_subtitle_structural_guards`: Imported `BoxSnapshot`, passed `BoxSnapshot(speaker="Inserted", voice_cue="", kind="print", seg_texts=["new"])` to `insert_box(0, ...)`, and built a 3-box `StoryDocument` (since `V2_PASTE_BOXES` merges the two `Pecorine` records into 1 box, giving only 2 boxes total).
   - `test_18_aud23d_teardown_cancels_pending_dnd_after_job`: Replaced `MisoraApp.__new__` (which triggered `tk.Misc.__getattr__` `RecursionError`) with a `SimpleNamespace` stub providing `_TK_VAR_ATTRS` and `_cleanup_drag_and_drop`, calling `MisoraApp._teardown_app_resources(app)` directly, and asserting `_dnd_after_job` is cleared and `_cleanup_drag_and_drop` is called.

### Verification Run
- Environment: Windows, `PYTHONDONTWRITEBYTECODE=1 py -3.12 -B -W error::SyntaxWarning`
- BOM-safe compile (`utf-8-sig` + `compile()`) on `core/search_engine.py`, `ui/theme_utils.py`, `tests/test_bugfix_w1b_replace_undo_save_kernel.py`: **PASS**
- Targeted unittest (`tests.test_s9a_search_unicode`, `tests.test_pa02b_headless_contract`, `tests.test_bugfix_w1b_replace_undo_save_kernel`): **48 tests run in 1.508s — OK (0 failures, 0 errors)**
- `.pyc` count: **106** (0 new `.pyc` files created)
- Unverified / deferred to Chores Agent: full 43-suite CI, live Tk suites, N-4 symbol index regeneration, and release/commit/push in `D:\Misora-Editor`.

---

## Repair Handoff Note #2 (2026-12-26 — Live Windows Tk Blockers Resolved)

Resolved the 2 remaining Live Windows Tk failures reported in `2026-12-26_V152_Audit_Hardening_WaveB_Verification_Report.md` (`b769ed0f45c352c618b4fa5ed16cd1a8c434c19e`) in `D:\Misora-Editor` (uncommitted worktree on `main@add947e1f0e2bfce991225615bcb275967094cca`):

1. **`misora.py::_is_point_in_editor_workspace()` (`test_workspace_drop_choices_and_replace_undo` line 190):**
   - **Observed live root cause:** On Windows, when unobstructed, `app.winfo_containing(center(app.v_paned))` hits `.!panedwindow.!frame2.!panedwindow.!frame.!frame6.!canvas.!frame.!frame.!panedwindow.!frame.!frame2.!text2` (whose `.master` chain passes through `app.v_paned`; sash hits return `app.v_paned` directly). When another OS window covers the drop point (reproduced directly via `root.lower(); root.update(); root.winfo_containing(cx, cy)` -> `None`), `winfo_containing()` returns `None`. Wave B's `saw_v_paned` default of `False` caused `hit is None` to return `False`, whereas `HEAD` returned `True`. Overlapping Tk `Toplevel`s return the `Toplevel` widget (`hit.winfo_toplevel() is not self`), not `None`.
   - **Fix:** Kept the strict `saw_v_paned` ancestry walk (plus explicit `hit.winfo_toplevel() is not self` check) whenever `hit is not None`. When `hit is None`, reject `(sx, sy)` if it falls inside any mapped excluded dock (`left_frame`, `left_rail`, `right_rail`, `side_drawer`) or any mapped, non-withdrawn/non-iconic child `tk.Toplevel` (including nested `Toplevel`s), and otherwise return `True` based on the verified `v_paned` bounds.
   - **Optional further hardening note:** If future WinDND tests run behind non-Tk windows while a real `Toplevel` overlaps inside a different monitor/DPI scale, comparing HWND z-order or calling `tk.call('winfo', 'containing', '-displayof', self, sx, sy)` wouldn't help for non-Tk occlusion; the explicit `hit is None` mapped-dock + nested-`Toplevel` rectangle check stays pure-Tk and cross-platform.
2. **`tests/test_v15_track5_live_tk.py` (`test_aud13_shift_click_checkbox_then_shift_down_uses_selection_cursor` line 250):**
   - **Root cause:** After `Shift+Down` (`pointer=3`, `_selected_boxes={0, 1, 2, 3}`), plain `<Down>` moves the logical pointer to `4`, clears `_as_shift_cursor` and `_as_shift_range`, sets `_as_selection_anchor=4`, and preserves `{0, 1, 2, 3}` per `WISH-09`. Calling `focus_force()` on card 3 does not move the logical pointer or clear selections, so the next `<Shift-Down>` extends from `4 -> 5`, producing `{0, 1, 2, 3, 4, 5}`.
   - **Fix:** Removed the contradicting `focus_force()`/`{3, 4}` expectation and tightened assertions to cover the full `AUD-13` + `WISH-09` contract: `Shift+Click` checkbox on card 2 while pointer=0 (`(0, {0, 1, 2})`, `_as_shift_cursor=2`), `<Shift-Down>` (`(3, {0, 1, 2, 3})`, `_as_shift_cursor=3`), plain `<Down>` (`pointer=4`, `_as_shift_cursor=None`, `_as_shift_range=None`, `_as_selection_anchor=4`, `_selected_boxes={0, 1, 2, 3}`), and subsequent `<Shift-Down>` (`(5, {0, 1, 2, 3, 4, 5})`, `_as_shift_range={4, 5}`, `_as_shift_cursor=5`).

### Verification Run
- Environment: Windows, `PYTHONDONTWRITEBYTECODE=1 py -3.12 -B -W error::SyntaxWarning`
- BOM-safe compile (`utf-8-sig` + `compile()`) on `misora.py` and `tests/test_v15_track5_live_tk.py`: **PASS**
- Targeted Live Tk unittest (`tests.test_v15_track4_live_tk`, `tests.test_v15_track5_live_tk`): **16 tests run in 77.149s — OK (0 failures, 0 errors)**
- `.pyc` count: **106** (0 new `.pyc` files created)
- `assets/icons/**` and `ui/mixins/shell_integration.py`: untouched
- Unverified / deferred to Chores Agent: full 10-module Live Tk batch re-run (or remaining 8 modules), N-4 symbol index regeneration, and release/commit/push in `D:\Misora-Editor`.

