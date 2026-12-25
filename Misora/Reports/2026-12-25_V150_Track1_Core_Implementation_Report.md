# Misora Editor `v1.5.0` Track 1 — Core Implementation Report

- **Date:** 2026-12-25
- **Baseline:** `ImaterialC/Misora-Editor` @ `main` (`39ee80ae70186fde969cc76faae5c69e15df2b22`, internal `__version__ = "1.4.15.38"`)
- **Plan Reference:** [`2026-12-25_V150_Track1_Core_Bugfixes_Plan.md`](https://github.com/ImaterialC/A/blob/main/Misora/Plans/2026-12-25_V150_Track1_Core_Bugfixes_Plan.md) (`c01b401`)
- **Status:** Core source changes applied in working tree (`D:\Misora-Editor`, uncommitted). Syntax check passed (`SYNTAX_OK 7`). Tests, symbol index regeneration, and Git commit/merge/push are handed off to the Chores Agent.

## Changes

- **`BUG-NEW-01` (Active-font 54d calibration):**
  - [`misora.py`](file:///d:/Misora-Editor/misora.py):
    - `_get_ruler_measure_font()` now delegates directly to `_get_dialogue_measure_font()` so ruler ticks, overflow highlight, `lbl_char_overflow`, All Script card width, Auto Word Wrap, XUAT wrap, Box 0 summary, and Dialogue Preview share the active font's exact `54d` width.
    - `_apply_theme_and_fonts_live()` refreshes `_compute_as_card_metrics()` even while in Dialogue view and re-renders Dialogue Preview when `var_preview_compiled` is active.
    - `_render_dialogue_preview_frame()` configures `txt_dialogue_preview` with `self._get_dialogue_font_tuple(d_sz)` instead of `(d_fam, d_sz)`.
  - [`ui/mixins/panels.py`](file:///d:/Misora-Editor/ui/mixins/panels.py): initialized `txt_dialogue_preview` with `font=d_font_tuple`.
  - [`ui/mixins/all_script_view.py`](file:///d:/Misora-Editor/ui/mixins/all_script_view.py): updated `_compute_as_card_metrics()` docstring to reflect active-font `54d` calibration.
- **`BUG-NEW-02` (Per-file cross-box Undo/Redo with auto-jump):**
  - [`core/undo_journal.py`](file:///d:/Misora-Editor/core/undo_journal.py): raised `MAX_HISTORY` from `50` to `200` per file.
  - [`misora.py`](file:///d:/Misora-Editor/misora.py):
    - `_bind_shortcuts()`: added CapsLock-safe `<Control-Z>`/`<Control-Y>` root bindings and returned `"break"` for Undo/Redo root shortcuts.
    - `on_prev_box()` / `on_next_box()`: flush active editor widget via `_commit_widget_edit()` alongside `_flush_quick_edit_session()` before changing box index.
    - `_sync_clean_view_to_current_box()`: added early return when `is_box0_active` is `True`.
    - `_apply_delta()`: clears `is_box0_active = False` for `BoxEditDelta`; sets `is_box0_active = bool((not self.current_doc.boxes) and self.current_doc.has_metadata())` for `BoxStructuralDelta` and guards post-refresh `_sync_clean_view_to_current_box()`.
    - Added `_should_sync_clean_view_after_history()` and `_after_undo_redo_jump()`; wired into `on_undo()` and `on_redo()` (including rollback paths) to avoid Box 0/Preview/All Script clobbering, sync `open_documents`, scroll/focus jumped editor, and append destination suffix (` (Box #N)` / ` (Meta)`) when jumping.
  - [`ui/mixins/chrome.py`](file:///d:/Misora-Editor/ui/mixins/chrome.py): `_sync_edit_menu_states()` updates `btn_ribbon_undo` / `btn_ribbon_redo` tooltips via `set_tooltip_text()`.
- **`BUG-NEW-03` (`Ctrl+A -> Copy -> Paste` extra linebreak):**
  - [`misora.py`](file:///d:/Misora-Editor/misora.py): added `_clamp_text_selection_before_eof()`, `_on_text_select_all()`, `_on_text_copy()`, `_on_text_cut()`, bound on Tk `"Text"` class for `<<SelectAll>>`, `<<Copy>>`, and `<<Cut>>`. Updated `on_text_cut()`, `on_text_copy()`, and `on_text_paste()` to resolve target via `_get_active_text_widget() or self.txt_dialogue` (skipping `_on_card_paste_caret` for `txt_box0_summary` and `_qe_seg_widgets`).
  - [`ui/pa01_layout.py`](file:///d:/Misora-Editor/ui/pa01_layout.py): `select_active_editor_text()` clears existing `"sel"` and skips `tag_add` when text is empty.
- **`BUG-NEW-04` (Cross-instance `Copy Box -> Paste Box`):**
  - [`core/win_clipboard.py`](file:///d:/Misora-Editor/core/win_clipboard.py) *(NEW)*: pure-stdlib 64-bit-safe Win32 `CF_UNICODETEXT` helper (`win32_clipboard_set()`, `win32_clipboard_get()` with `GlobalSize` bounding and LF normalization).
  - [`misora.py`](file:///d:/Misora-Editor/misora.py): imported `win32_clipboard_get`/`win32_clipboard_set`, captured baseline `_ORIG_TK_CLIPBOARD_*`, added `_is_tk_clipboard_method_patched()`, updated `safe_clipboard_get()`/`safe_clipboard_set()` to use eager Win32 `CF_UNICODETEXT` on Windows (clearing Tk local ownership synchronously before write; falling back to Tk when monkey-patched or non-Windows), and routed Meta-only CSIF in `on_box_paste()` to `_show_paste_preview_and_apply()`.

## Test Focus

- **`BUG-NEW-01`:** Verify both `PRESET_GLOBAL` (`Nunito Bold`) and `PRESET_JP` (`nintendoP_Humming-E_002pr`) fit 54 digits (`has_width_overflow == False`, `d_equiv == 54`), overflow at index `54` on 55 digits, All Script card `txt_body.bbox("1.53")` fits unclipped under `PRESET_JP`, and Auto Word Wrap uses active-font `54d`.
- **`BUG-NEW-02`:** Verify multi-box Undo/Redo jump sequence (Dialogue -> Dialogue -> Meta -> Dialogue), per-file stack isolation, uncommitted edit flush on `on_next_box()`/`on_prev_box()`, Box 0 header not clobbered to `"Box 1 / N"`, and rollback safety (`test_bugfix_w1b_replace_undo_save_kernel`).
- **`BUG-NEW-03`:** Verify `<<SelectAll>>` + `<<Copy>>` + `<<Paste>>` round-trips identically for `""`, single-line, multi-line, and trailing-`\n` inputs across `txt_dialogue`, `txt_box0_summary`, and `txt_quick_edit`; verify EOF-clamped `<<Copy>>` and `<<Cut>>`.
- **`BUG-NEW-04`:** Verify two-subprocess Windows test (Process B sets Tk clipboard first, Process A sets ASCII + Japanese CSIF via `safe_clipboard_set()`, Process B reads exact CSIF via `safe_clipboard_get()` both while A is alive and after A exits), OS-clipboard-only `on_box_paste()` (`insert`/`replace`/Meta-only CSIF), XU003 leak guard, and mocked Tk clipboard compatibility (`test_stab_w2_04_t15_cross_file_clipboard_meta`, `test_phase2_required`).

## Verification Performed (Core Stage)

- **Syntax check:** `python -B -W error::SyntaxWarning -c "import ast, warnings; ..."` across all 7 modified/new Python files -> `SYNTAX_OK 7` (exit `0`).
- **Unverified:** No unit test suites executed, no existing test files modified, no symbol index regeneration run, no live GUI/manual verification run, and no Git commit/merge/push performed in `D:\Misora-Editor`.

## Remaining Chores

- Update legacy `safe_w_global == safe_w_jp` assertions in `tests/test_v15_s02_fonts_ruler_metrics.py` (line 163) and `tests/test_v15_s09_core_fixes_54d.py` (line 390) to active-font `54d` contract.
- Author `tests/test_v15_track1_core_bugfixes.py` covering all 4 bugs (including two-subprocess Windows clipboard test).
- Run targeted Track 1 unittest suites (and broader CI-equivalent checks if desired) with `python -B -W error::SyntaxWarning`.
- Regenerate and `--check` `docs/architecture/MISORA_SYMBOL_INDEX.md` using `tools/generate_symbol_index.py`.
- If all checks pass, commit on branch `fix/v150-track1-core-bugfixes`, merge into `main`, and push `origin main` in `D:\Misora-Editor` (user-authorized conditional on all green).
- Record manual Windows 11 125% DPI QA after automated checks.
