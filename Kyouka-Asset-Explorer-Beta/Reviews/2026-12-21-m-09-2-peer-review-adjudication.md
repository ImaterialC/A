# Kyouka M-09 PR 2 — Peer Review Fact-Check & Adjudication

Date: 2026-12-21
From: Lead Web AI
To: Owner / Smart Agent
Topic: Fact-check two independent PR 2 peer reviews against live `main@56c68403` and hand verified evidence to Smart Agent without dictating implementation choices
References:
- Plan: `Kyouka-Asset-Explorer-Beta/Reports/2026-12-20-m-09-2-local-converter-tab-plan.md` (`2f30784a`)
- M-09 Adjudication: `Kyouka-Asset-Explorer-Beta/Reviews/2026-12-20-m-09-peer-review-adjudication.md` (`4bff8303`)
- Baseline: `ImaterialC/Kyouka-Asset-Explorer-Beta` `main` @ `56c68403ce894434a5a9406745e7c7900ca870e7` (`v1.0.124`)

## Fact-Check Verdict on Qwen Review

- **Not hallucinating.** Qwen's codebase findings and line offsets (shifted `-194` lines from `266ad448` after PR #178) align with the inspected git patches (`0fc23d7d`, `fd000518`, `cd97ae0a`, `2fec5783`) and independently match the second peer review (`M-09-PR2-local-converter-tab-peer-review.md`).
- **One minor technical inaccuracy noted in Qwen (Section 3.2):** `ttk.Button.invoke()` does **not** execute when `disabled` (Tk's `ttk::button` `invoke` no-ops on `TTK_STATE_DISABLED`); only direct Python callback invocation bypasses the disabled widget state. (Also a trivial line-offset drift on `completion_dialog.py`'s lazy `PIL` import.) Neither affects Qwen's core findings.

## Verified Evidence to Reconcile Before PR 2 Commit 1

1. **No auto-clear after dispatch on live `56c68403`:** Both reviews confirmed `_start_local_convert()` copies `targets = list(self._local_paths)` and leaves the queue intact; `_clear_local_files()` is called only from `Clear List`. **Lead ruling:** preserve live behavior (queue persists after submit; characterize that + isolation when the user clears/mutates after submit—do not introduce an auto-clear behavior change in PR 2).
2. **8 Tk vars, not 7:** Live Converter owns 7 `BooleanVar`s (6 conversion toggles + overwrite) plus 1 `StringVar` (`local_filter_var`), and `RuntimeSettings.download_mode` is a `str` (`"redownload"` / `"skip"`).
3. **Tooltip wiring & introspection gap:** Live `src/gui.py` registers Converter's `Clear List` (resolved from `common["Clear List"]`) and `Overwrite` danger tooltips via `self._register_widget_tooltip(...)` so `app._tooltip_widget_text(widget)` reflects the danger copy and `_install_control_tooltips()` skips `_kyouka_tooltip_attached` widgets. Self-binding without app registration breaks `_tooltip_widget_text()` introspection and conflicts with the plan's `stdlib + .palette.COLORS` import whitelist.
4. **Patch seam & guard coverage:**
   - Default dialog callbacks must resolve at call time (`None` defaults) if Commit-1 tests patch `tkinter.filedialog` / `tkinter.messagebox` and are meant to stay green unmodified across Commit 2.
   - `_run_in_background()` returns `None`, returns silently on `_closing`, and displays `"Task in Progress"` on `_busy` (do not silently drop that behavior).
   - `tests/test_preset_capabilities_and_ui.py::test_tooltip_modules_stay_light_and_localized` currently scans only `palette.py` and `tooltips.py`, and `tests/test_completion_popup_and_tray.py` subprocess `sys.modules` guard does not yet import `src.ui.local_converter_tab`.

## Decisions on Open Questions & Discretion Left to Senior AI

- **Open questions answered:** (1) Direct imports in `src/gui.py` (keep `src/ui/__init__.py` untouched, matching PR 1); (2) Add a brief 1–2 line owning-doc note in `docs/ledger/DELTA_AND_GUI.md`; (3) Work on `refactor/m-09-2-local-converter-tab` targeting `1.0.125` (recalculate from live `main` at promotion).
- **Design choices left to Smart Agent (not dictated):** exact submit callback / `submit()` return contract, tooltip handoff shape (`register_tooltip` callback vs `tooltip_specs()` and whether to drop dead `common["Clear List"]`), and whether dialog `parent=` stays unchanged for pure behavior preservation.
