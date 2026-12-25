# Misora Editor v1.5.0 — Segment 4 Independent Adversarial Audit (Qwen)
## GUI Host Wiring · All Script Excel Selection · Dark Chrome/Scrollbars · Dialogs · Shortcuts & Lifecycle Safety

- **Auditor role:** Independent adversarial auditor (paired-comparison track — Qwen)
- **Date:** 2026-12-26
- **Baseline:** `main` @ `bc064248a3daf9fddd31206830be6dfd473ef36f` · Mirror `ai-slices` @ `a66f02c62db51d28d914803d46cb7a230b184591`

## 0. Access / Environment Disclosure
- Uploaded sandbox pack was NOT present (`/home/workspace` empty). Cloned `ai-slices` directly from GitHub and verified canonical `.py` files byte-identical to `main@bc064248`.
- Sandbox had no `_tkinter` / Xvfb / DISPLAY; all findings are `[CODE-VERIFIED]` or `[HYPOTHESIS]` from direct source + grep/AST audits.

## 1. Findings Summary

| ID | Sev | Evidence | Area | One-liner |
|---|---|---|---|---|
| S4-01 | **P1** | `[CODE-VERIFIED]` | All Script selection / undo | `BoxStructuralDelta` / `on_box_new` / `on_box_paste(insert)` / `on_box_cut` never remap `_selected_boxes` or reset `_as_selection_anchor` → wrong-box copy/cut/replace |
| S4-02 | P2 | `[CODE-VERIFIED]` + `[HYPOTHESIS]` | Opened Files keyboard nav | `<Enter>` (`_on_opened_files_activate`) focuses hidden `txt_continuous` in virtualized pool |
| S4-03 | P2 | `[CODE-VERIFIED]` + `[HYPOTHESIS]` | All Script `Shift+Click` | `<Shift-Button-1>` broken, but `<B1-Motion>`/`<Shift-B1-Motion>` unguarded → text-select leak on shift-drag |
| S4-04 | P2 | `[CODE-VERIFIED]` + `[HYPOTHESIS]` | Theme WCAG | Card badge/seg/voice/muted/selection fg bypass WCAG helpers on custom themes |
| S4-05 | P3 | `[CODE-VERIFIED]` | Workspace drop hit-test | `_is_point_in_editor_workspace` returns `True` without confirming `v_paned` ancestry |
| S4-06 | P3 | `[HYPOTHESIS]` | Subtitle shortcut routing | Dispatcher subtitle `return None` does not block root `Ctrl+Alt+X/C`; `on_box_cut`/`on_box_copy` lack explicit subtitle guard |
| S4-07 | P3 | `[CODE-VERIFIED]` | DnD lifecycle hygiene | Pending `after(50)` `_dnd_after_job` not explicitly cancelled in `_cleanup_drag_and_drop` (entry guard mitigates) |

## 2. Detailed Findings

- **S4-01 `[P1][CODE-VERIFIED]`:** `on_box_new` (`misora.py:7268-7317`), `on_box_paste` insert (`L8137-8191`), `on_box_cut` (`L7792-7858`, clears `_selected_boxes` without `_reset_as_selection_anchor()`), and `_apply_delta(BoxStructuralDelta)` (`L13501-13572`) fail to lift/remap `_selected_boxes` by UID and reset `_as_selection_anchor` (contradicting the tested contract in `tests/test_pa04_live_tk.py:347-377`). Subsequent Cut/Copy/Replace acts on shifted wrong boxes.
- **S4-02 `[P2][CODE-VERIFIED]+[HYPOTHESIS]`:** `_on_opened_files_activate` (`misora.py:13849-13867`) targets `txt_continuous` which is `pack_forget()`'d in virtualized bundle All Script (`ui/mixins/all_script_view.py:1724-1725`).
- **S4-03 `[P2][CODE-VERIFIED]+[HYPOTHESIS]`:** `_AllScriptPoolCard.__init__` breaks `<Shift-Button-1>` (`L365-368`, `L292-295`), but leaves `<B1-Motion>`/`<Shift-B1-Motion>` unguarded, leaking text selection on slight mouse drag.
- **S4-04 `[P2][CODE-VERIFIED]+[HYPOTHESIS]`:** `ui/mixins/all_script_view.py` (`L1161-1183`, `L1250-1251`) uses raw `misora_pink`, `accent_blue`, `fg_muted` without `_ensure_wcag_fg`/`_wcag_muted_fg` on custom themes.
- **S4-05 `[P3][CODE-VERIFIED]`:** `_is_point_in_editor_workspace` (`misora.py:16630-16661`) returns `True` even if `winfo_containing` walks to root without seeing `v_paned`.
- **S4-06 `[P3][HYPOTHESIS]`:** Add explicit `if vars(self).get("subtitle_session"): return` to `on_box_cut`/`on_box_copy` for defense-in-depth.
- **S4-07 `[P3][CODE-VERIFIED]`:** Cancel `_dnd_after_job` in `_cleanup_drag_and_drop` (`ui/mixins/shell_integration.py:165-186`).

## 3. Positive Verifications
- `core/win_chrome.py` HWND ownership, `wm_overrideredirect()` skip, dedup cache, `SWP_NOACTIVATE`: sound.
- Scrollbars: 0 raw `tk.Scrollbar` in app code, 42 `ttk.Scrollbar` sites, `clam` Dark/Light `TScrollbar` styles complete.
- `InjectDialog` grab save/restore, `OptionsSettingsModal` seq-guarded timers & cleanup, `DragQueryPoint`→`ClientToScreen` + `DragFinish` in `finally`, `_compute_as_shift_selection`: all verified sound.
