# M-09.5 Log Tab Extraction — Core Coding Handoff

[HANDOFF: READY FOR TESTING & CHORES]

- **Worktree:** `D:\Temp\m095log` (branch `codex/m-09-5-log`, cleanly reset to `origin/main` at `dad75a98b11ceef01cb6f0d6555fed012b85bfec`, v1.0.130; uncommitted coding-only changes: `src/ui/log_tab.py` + `src/gui.py`).
- **Original draft preservation:** `D:\Kyouka-Asset-Explorer-Beta` (`codex/m-09-4-simple-leaf-tabs`) and all other existing worktrees were left untouched.
- **Plan reference:** [2026-12-21-m-09-4-tab-extraction-plan.md](../Plans/2026-12-21-m-09-4-tab-extraction-plan.md) (`commit 4a31fccc`, `PR 2 · M-09.5 · Log` and `Acceptance checks`).
- **Verification status:** Only `python -m py_compile src/ui/log_tab.py src/gui.py` and `git diff --check` were run (both passed). Unverified: unit/Tk characterization tests, localization/AST/subprocess guards, full test suite, quality workflow checks, ledger/version bump, and PR/CI checks (intentionally deferred to the Test & Chores phase).

## Changes

- **`src/ui/log_tab.py`** (new, 116 lines):
  - Defines `MAX_LOG_LINES = 5000`, `LOG_TAGS = ("info", "success", "skip", "warn", "error")`, `CLEAR_LOG_TOOLTIP`, `SAVE_LOG_TOOLTIP`, and `LogTab`.
  - `LogTab.__init__(parent, *, on_clear, on_save, colors=COLORS, max_lines=MAX_LOG_LINES)` builds `self.frame` (`ttk.Frame`, `padding=8`), toolbar (`Session activity`, `self.btn_clear`, `self.btn_save`), direct 90 ms `HoverTooltip` bindings on both buttons (`self._clear_tooltip` with `⚠️` warning style, `self._save_tooltip`), `self.text` (`tk.Text`, platform monospace font, `height=8`, `wrap="word"`, `state="disabled"`), vertical `ttk.Scrollbar`, and all 5 color tags (`info`, `success`, `skip`, `warn`, `error`). Does **not** call `parent.add(...)` so the app remains sole owner of notebook registration.
  - Exposes `append(level, message)` (`[HH:MM:SS] {message}\n`, unknown level fallback to `"info"`, trimming beyond `self._max_lines` via `int(self.text.index("end-1c").split(".")[0])`, `see("end")`, restoring `state="disabled"` in `finally`), `clear()` (restoring `state="disabled"` in `finally`), `get_text()` (`self.text.get("1.0", "end")`, preserving Tk's implicit trailing newline), and `see_end()`.
  - Imports only stdlib (`datetime`, `sys`, `tkinter`, `typing`), `.palette.COLORS`, and `.tooltips.HoverTooltip` (no `gui`, `config`, `dataminer`, `PIL`, or `pystray`).
- **`src/gui.py`** (+14 / -71 lines):
  - Imports `LogTab` from `.ui.log_tab` and removes now-unused `from datetime import datetime`.
  - `_build_tab_log()` creates `self._log_tab_ui = LogTab(self.notebook, colors=COLORS, on_clear=self._clear_log, on_save=self._save_log)`, calls `self.notebook.add(self._log_tab_ui.frame, text="Log")` once, and preserves exact widget attribute identities (`self.log_tab`, `self.btn_clear_log`, `self.btn_save_log`, `self.log_text`).
  - `_append_log()` delegates directly to `self._log_tab_ui.append(level, message)` with no `hasattr` fallback.
  - `_clear_log()` keeps `if getattr(self, "_busy", False): return` before calling `self._log_tab_ui.clear()`.
  - `_save_log()` keeps `filedialog.asksaveasfilename(...)`, writes UTF-8 via `Path(dest).write_text(self._log_tab_ui.get_text(), encoding="utf-8")`, and appends `"Log saved to {dest}"` only after the write succeeds.
  - Leaves Spine/Failed adapters, `_set_busy`, `_run_in_background` (`self.notebook.select(self.log_tab)` / `self.log_text.see("end")`), `_purge_stale_ui_progress_events`, `_queue_ui_event`, `_handle_ui_event`, and `_drain_queue` untouched.

## Test Focus

Per `PR 2 · M-09.5 · Log` and `Acceptance checks` in the approved plan:

1. **Pre-move characterization (baseline check):** Optionally verify the new `tests/test_log_tab.py` builder assertions against clean `dad75a98` (e.g. detached check or temporary stash) before running against the extracted `LogTab`.
2. **Log display (`tests/test_log_tab.py` — both `_build_tab_log` and standalone `LogTab`):**
   - `[HH:MM:SS]` prefix, all 5 tags (`info`, `success`, `skip`, `warn`, `error`), unknown-level fallback to `"info"`, autoscroll (`see("end")`), and `state == "disabled"` after both `append` and `clear`.
   - Single-line and multiline trimming just below, at, and above line 5,000 using Tk `end-1c` (counting Tk's implicit trailing newline).
   - Direct 90 ms `HoverTooltip` bindings on Clear (warning style) and Save, plus idempotent `_install_tooltips` behavior.
3. **Log controls & busy policy:**
   - Foreground `show_log=True` selects `app.log_tab` and calls `see("end")`; `show_log=False` does not switch tabs.
   - While `_busy` is true, `btn_save_log` stays usable (identity exemption in `_set_busy`), `btn_clear_log` is disabled, and direct `_clear_log()` is a no-op without touching `LogTab`.
   - Save writes the exact UTF-8 pre-success snapshot (preserving Tk's trailing newline), cancel writes nothing, a write `OSError` prevents appending `"Log saved to ..."`, and widget states restore after success, error, and cancellation.
   - Clearing Log leaves Failed records untouched; clearing Failed leaves Log intact apart from its existing confirmation log line.
4. **Polling & integrated 3-tab lifecycle (real `FailedTab`, `SpineTab`, `LogTab`):**
   - 81 queued logs + 1 queued completion: first `_drain_queue()` handles 80 logs then completion; 81st log drains on the next poll.
   - Separate 20-control-event cap check.
   - `_purge_stale_ui_progress_events()` preserves queued logs while dropping stale stage/progress events; overflow warning defers until `_ui_queue` drains; handler error logs/recovers and reschedules `after(60, _drain_queue)` even if Log is destroyed.
   - Busy state releases (`_set_busy(False)`) before the completion callback refreshes Failed.
   - Re-verify PR 1 Spine and Failed integration scenarios with the extracted `LogTab` in place.
5. **Existing fixture compatibility:** Confirm `tests/test_local_converter_tab.py`, `tests/test_gui_settings_and_presets.py`, `tests/test_progress_telemetry.py`, `tests/test_spine_tab.py`, and `tests/test_failed_tab.py` pass with zero `hasattr` fallbacks in `src/gui.py`.

## Remaining Chores

- Author `tests/test_log_tab.py` covering all items in Test Focus above.
- Extend the three shared guard test files for `log_tab.py`:
  - `tests/test_preset_capabilities_and_ui.py` (add `"log_tab.py"` to `test_tooltip_modules_stay_light_and_localized`).
  - `tests/test_completion_popup_and_tray.py` (add `import src.ui.log_tab;` in the fresh-process isolation check before asserting `PIL`, `pystray`, and `src.gui` remain unloaded).
  - `tests/test_gui_localization.py` (add a `log_tab` `subTest` using `tab_source`, keeping existing `source` checks on `gui.py`).
- Update `docs/ledger/DELTA_AND_GUI.md` to record `src/ui/log_tab.py` / `LogTab` ownership.
- Recheck live `origin/main` and allocate version `1.0.131` across `src/__init__.py`, `README.md`, and `LEDGER.md` (recalculate if anything landed ahead of `dad75a98`).
- Run focused tests (`test_log_tab.py`, `test_spine_tab.py`, `test_failed_tab.py`, the 3 shared guard tests, `test_gui_settings_and_presets.py`, `test_local_converter_tab.py`, `test_quick_guide_dialog.py`, `test_progress_telemetry.py`, `test_download_reliability.py`).
- Run quality workflow checks (`UnityPy` import, `compileall`, `src.gui`/`assets` import, full `python -m unittest discover -s tests -v`, `git diff --check`) on the clean commit.
- Commit cleanly on `codex/m-09-5-log` (ensuring both `src/ui/log_tab.py` and `src/gui.py` are committed together with tests/docs/version) and open/verify PR when authorized.
