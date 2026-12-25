# v1.5.0 Track 5 Core Implementation Report (`WISH-09`, `WISH-10`, `WISH-11`)

- **Date:** 2026-12-25
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` @ `main` `40033c80d4bab3dafdc13222ea0a8d2ef627c0a5` (internal `__version__ = "1.4.15.38"`, uncommitted working tree ready for testing & chores)
- **Approved Plan:** `Misora/Plans/2026-12-25_V150_Track5_Selection_DarkChrome_Title_Final_Plan.md` (`d21504b`)
- **Quick Syntax Check:** All 12 modified/new `.py` files passed `python -B -W error::SyntaxWarning` BOM-safe `utf-8-sig` in-memory `compile()` with 0 syntax errors/warnings and 0 new `.pyc` files created. (Full test suites, N-4 symbol index regeneration, and live Tk QA are **unverified** per coding-handoff scope.)

---

## Changes

- **`core/win_chrome.py` (NEW):**
  - Pure-stdlib, zero-Tk Windows DWM helper: `resolve_top_level_hwnd()`, `apply_windows_dark_title_bar()` (`DWMWA_USE_IMMERSIVE_DARK_MODE = 20` with fallback `19` + `SetWindowPos(..., SWP_FRAMECHANGED)` live repaint), and `apply_windows_dark_title_bar_to_tk()` (skips `wm_overrideredirect()` popups and caches `(top_hwnd, enabled)` state; safe `False` no-op on non-Windows).
- **`ui/theme_utils.py`:**
  - Added `blend_hex_color()` and `get_all_script_card_palette()` producing distinct WCAG-safe visual tokens for 4 All Script card states (`Normal`, `Active Pointer`, `Selected`, and `Active Pointer + Selected`) with custom-theme collision guards.
- **`ui/mixins/all_script_view.py`:**
  - Added pure module-level helpers `_compute_as_selectable_order()` and `_compute_as_shift_selection()` (preserving `AllScriptViewMixin`'s exact 55-callable `test_mod_10` lock).
  - Updated `_AllScriptPoolCard` and `_AllScriptBox0Card` bindings for `<Shift-Button-1>`, `<Shift-Up>`, `<Shift-Down>`, `<Escape>`, and Box 0 `<Up>`/`<Down>` (suppressing read-only text selection on `Shift+Click`).
  - Updated `_apply_as_card_visual_state()` and `_bind_as_box0_card()` to render all 4 Pointer-vs-Selected states in-place.
  - Updated `_on_as_card_click()`, `_on_as_card_sel_click()`, `_on_as_box0_click()`, `_on_as_box0_sel_click()`, and `_on_as_card_key_scroll()` with backwards-compatible optional `event=None` and `"shift_up"`/`"shift_down"` handling; cleared `_as_shift_range`/`_as_selection_anchor` on select-all/deselect/toggle-off.
- **`misora.py`:**
  - **WISH-09:** Added `_as_selection_anchor`, `_as_shift_range`, `_reset_as_selection_anchor()`, `_as_apply_shift_range()`, `_on_as_shift_arrow()` (re-focusing active visible card across virtualized pool recycling), and `_on_as_escape_clear_selection()`; wired anchor resets on `open_file()`, `on_select_whole_story()`, `on_insert_continuation_box()`, `on_delete_artificial_box()`, structural `_apply_delta()`, `_reset_to_empty_state()`, and Auto Word Wrap.
  - **WISH-10:** Added `_apply_windows_title_bar_theme()` and `_on_toplevel_map_win_chrome()` hooked into `deiconify()`, `bind_class("Toplevel", "<Map>", ...)`, and recursive `tk.Toplevel` traversal in `_apply_theme_and_fonts_live()`. Added dark/light flat `clam` `TScrollbar`, `Vertical.TScrollbar`, and `Horizontal.TScrollbar` styling in `_apply_styles()`.
  - **WISH-11:** Updated startup title (`L596`) and `_build_window_title()` to place `Misora: Story Editor v{__version__}` at the far right with dirty `*` prefix and preserved Q-12 `<= 65`-char truncation.
- **Classic `tk.Scrollbar` -> `ttk.Scrollbar` Migration (19 instances across 8 UI files, `WISH-10`):**
  - `ui/mixins/panels.py` (7 scrollbars + `<Shift-Up>`/`<Shift-Down>`/`<Escape>` on `cont_canvas` & `txt_all_script`), `ui/mixins/bottom_dock.py` (4), `ui/mixins/mtl_drawer.py` (2), `ui/mixins/side_drawer.py` (1), `ui/dual_view.py` (1 + `ttk` import), `ui/ai_prompt_panel.py` (1), `ui/dialogs/debug_console.py` (2), `ui/dialogs/mtl.py` (1).

---

## Test Focus

- **`WISH-09` (All Script Selection & Visuals):**
  - `Shift+Down`/`Shift+Up` extend, shrink, anchor-cross, Box 0 (`-1`) inclusion, and focus persistence across >15 virtualized cards (pool cap <= 1,000, zero `_render_continuous_view()` calls).
  - `Shift+Click` on card body/header (moves pointer + selects range without selecting card text) vs checkbox `lbl_sel` (selects range while preserving pointer).
  - Disjoint base selection preservation across plain clicks and `Shift` gestures; `<Escape>` clearing selection in All Script; native `Shift+Up/Down` text selection preserved inside editable widgets (`txt_quick_edit`, `entry_speaker`, etc.).
  - 4-state visual distinctness (`Normal`, `Active`, `Selected`, `Active+Selected`) & WCAG >= 4.5 contrast across all 4 built-in themes + custom theme collision fallback.
- **`WISH-10` (Dark Chrome & Scrollbars):**
  - `core/win_chrome.py`: non-Windows no-op, mocked `DWMWA=20` success, `20 -> 19` fallback, foreign-HWND rejection, `wm_overrideredirect()` skip, state deduplication cache.
  - Live `TScrollbar` dark/light styling across all migrated `ttk.Scrollbar` widgets and live `deiconify()`/`Toplevel` `<Map>`/theme-switch dark title bar application.
  - All `test_mod_*` AST locks (`test_mod_04`, `test_mod_06`, `test_mod_07`, `test_mod_08`, `test_mod_10`, `test_mod_11`, `test_mod_12`) remain green.
- **`WISH-11` (Right-Aligned Title Version):**
  - Startup no-file title (`Misora: Story Editor v1.4.15.38`), clean/dirty `*` prefix, Box 0 metadata Q-12 sanitization & `<= 65`-char truncation, undo/tab-switch/close transitions.

---

## Remaining Chores

- **Unit & Contract Tests (keep Hosted CI pinned at 43 suites):**
  - Add pure-Python headless tests for `core/win_chrome.py` and `_build_window_title()` in `tests/test_bugfix_w3a_ui_shell_codec.py`.
  - Add pure-Python headless tests for `_compute_as_selectable_order()`, `_compute_as_shift_selection()`, `get_all_script_card_palette()`, zero classic `tk.Scrollbar(` AST check, and `TScrollbar` style presence in `tests/test_pa02b_headless_contract.py`.
  - Reconcile existing live-Tk assertions in `tests/test_stab_w2_01_t03_all_script_highlight.py` (`_assert_single_active` selected card `bg == sel_bg`) and `tests/test_v15_s11d_import_ux_productivity.py` (`test_probe_4` L504–508 middle-segment split & L565 base title with `v{__version__}`).
  - Author standalone live-Tk suite `tests/test_v15_track5_live_tk.py`.
- **Verification & Index Parity:**
  - Regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` via `python -B -W error::SyntaxWarning tools/generate_symbol_index.py` and verify `--check` (N-4).
  - Run all 43 Hosted CI headless suites + live Windows Tk suites (`test_v15_track5_live_tk`, `test_stab_w2_01_t03_all_script_highlight`, `test_v15_s11d_import_ux_productivity`, `test_v15_s10_all_script_quick_edit`, `test_p3_s15_selection_drawer_open`, `test_pa02b_live_tk`).
  - Complete native Windows 10/11 visual QA checklist from the finalized plan.
