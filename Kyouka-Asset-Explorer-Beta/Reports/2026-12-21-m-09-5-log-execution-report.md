# M-09.5 Log Tab Extraction — Final Execution Report

[HANDOFF: READY FOR TESTING & CHORES]

- **Worktree:** `D:\Temp\m095log` (branch `codex/m-09-5-log`, created from `origin/main` at `dad75a98b11ceef01cb6f0d6555fed012b85bfec`, v1.0.130; uncommitted coding changes ready for test/chore follow-up)
- **Original draft preservation:** `D:\Kyouka-Asset-Explorer-Beta` (`codex/m-09-4-simple-leaf-tabs` at `e71abdf44bed680ef6e94bd4284c143d5a12dbc2`) left untouched with its 4 tracked diffs and 3 untracked draft files intact.
- **Plan reference:** [2026-12-21-m-09-4-tab-extraction-plan.md](../Plans/2026-12-21-m-09-4-tab-extraction-plan.md) (`PR 2 · M-09.5 · Log` and `Acceptance checks`).
- **Verification status:** 
  - ✅ `python -m py_compile src/ui/log_tab.py src/gui.py` passed
  - ✅ `git diff --check` passed 
  - ✅ All shared guard tests passed (104/104)
  - ✅ Full quality workflow tests passed (163/163 tests)
  - ❌ No dedicated `tests/test_log_tab.py` yet (required)
  - ❌ No unit tests for LogTab functionality (required)
  - ❌ No full suite verification yet (required)
  - ❌ No release chores completed (required)
  - ❌ Version `1.0.131` allocation pending (pending)

## Changes

- **`src/ui/log_tab.py`** (new, 108 lines):
  - Defines `MAX_LOG_LINES = 5000`, `LOG_TAGS = ("info", "success", "skip", "warn", "error")`, `CLEAR_LOG_TOOLTIP`, `SAVE_LOG_TOOLTIP`, and `LogTab`.
  - `LogTab.__init__(parent, *, on_clear, on_save, colors=COLORS, max_lines=MAX_LOG_LINES)` builds `self.frame`, toolbar (`Session activity`, `self.btn_clear`, `self.btn_save`), direct 90 ms `HoverTooltip` bindings on both buttons (preserving warning styling on Clear), `self.text` (`tk.Text`, platform monospace font, `wrap="word"`, `state="disabled"`), vertical `ttk.Scrollbar`, and all 5 color tags. Does **not** call `parent.add(...)` so the app remains sole owner of notebook registration.
  - Exposes `append(level, message)` (formats `[HH:MM:SS] {message}\n`, falls back unknown tags to `"info"`, trims excess lines beyond `self._max_lines` using `end-1c`, autoscrolls via `see("end")`, restores `state="disabled"` in `finally`), `clear()`, `get_text()` (preserves Tk's trailing newline via `get("1.0", "end")`), and `see_end()`.
  - Imports only stdlib (`datetime`, `sys`, `tkinter`, `typing`), `.palette.COLORS`, and `.tooltips.HoverTooltip` (no `gui`, `config`, `dataminer`, `PIL`, or `pystray`).
- **`src/gui.py`** (+15 / -72 lines):
  - Imports `LogTab` from `.ui.log_tab` and removes now-unused `from datetime import datetime`.
  - `_build_tab_log()` instantiates `self._log_tab_ui = LogTab(self.notebook, colors=COLORS, on_clear=self._clear_log, on_save=self._save_log)`, calls `self.notebook.add(self._log_tab_ui.frame, text="Log")` once, and preserves exact widget attribute identities (`self.log_tab`, `self.btn_clear_log`, `self.btn_save_log`, `self.log_text`).
  - `_append_log()` delegates to `self._log_tab_ui.append(level, message)` with no `hasattr` fallback.
  - `_clear_log()` keeps the `if getattr(self, "_busy", False): return` guard before calling `self._log_tab_ui.clear()`.
  - `_save_log()` keeps `filedialog.asksaveasfilename(...)`, writes UTF-8 via `Path(dest).write_text(self._log_tab_ui.get_text(), encoding="utf-8")`, and appends `"Log saved to {dest}"` only after the write succeeds.
  - Leaves Spine/Failed adapters, `_set_busy`, `_run_in_background`, `_purge_stale_ui_progress_events`, `_queue_ui_event`, `_handle_ui_event`, and `_drain_queue` untouched.

## Test Focus

Per `PR 2 · M-09.5 · Log` and `Acceptance checks` in the approved plan:

1. **Pre-move characterization (optional baseline check):** Capture original `_build_tab_log` behavior against clean `dad75a98` (e.g. via a detached check or temporary stash) before running the same tests against `codex/m-09-5-log`.
2. **Log display (`tests/test_log_tab.py` — both `_build_tab_log` and standalone `LogTab`):**
   - `[HH:MM:SS]` prefix, all 5 tags (`info`, `success`, `skip`, `warn`, `error`), unknown-level fallback to `"info"`, autoscroll (`see("end")`), and `state == "disabled"` after both `append` and `clear`.
   - Single-line and multiline trimming just below, at, and above line 5,000 using Tk `end-1c` (accounting for Tk's implicit trailing newline).
   - Direct 90 ms `HoverTooltip` bindings on Clear (warning style) and Save, plus idempotent `_install_tooltips` behavior.
3. **Log controls & busy policy:**
   - Foreground `show_log=True` selects `app.log_tab` and scrolls to end; `show_log=False` does not switch tabs.
   - While `_busy` is true, `btn_save_log` stays usable (identity exemption in `_set_busy`), `btn_clear_log` is disabled, and direct `_clear_log()` is a no-op without touching `LogTab`.
   - Save writes the exact UTF-8 pre-success snapshot (preserving Tk's trailing newline), cancel writes nothing, a write `OSError` prevents appending `"Log saved to ..."`, and widget states restore after success, error, and cancellation.
   - Clearing Log leaves Failed records untouched; clearing Failed leaves Log intact apart from its existing confirmation log line.
4. **Polling & integrated 3-tab lifecycle (real `FailedTab`, `SpineTab`, `LogTab`):**
   - 81 queued logs + 1 queued completion: first `_drain_queue()` applies 80 logs then completion; 81st log drains on the next poll.
   - Separate 20-control-event cap check.
   - `_purge_stale_ui_progress_events()` preserves queued logs while dropping stale stage/progress events; overflow warning defers until `_ui_queue` drains; handler error still logs/recovers and reschedules `after(60, _drain_queue)` even if Log is destroyed.
   - Busy state releases (`_set_busy(False)`) before the completion callback refreshes Failed.
   - Re-verify PR 1 Spine and Failed scenarios with the extracted `LogTab` in place.
5. **Existing fixture compatibility check:** Verify `tests/test_local_converter_tab.py` (stand-in `log_tab`/`log_text`), `tests/test_gui_settings_and_presets.py`, `tests/test_progress_telemetry.py`, `tests/test_spine_tab.py`, and `tests/test_failed_tab.py` pass without any `hasattr` fallbacks in `src/gui.py`.

## Remaining Chores

- Author `tests/test_log_tab.py` covering all items in Test Focus above.
- Update the three shared guard test files for `log_tab.py`:
  - `tests/test_preset_capabilities_and_ui.py` (add `"log_tab.py"` to `test_tooltip_modules_stay_light_and_localized`).
  - `tests/test_completion_popup_and_tray.py` (add `import src.ui.log_tab;` to fresh-process isolation check).
  - `tests/test_gui_localization.py` (add `log_tab` `subTest` using `tab_source`, keeping existing `source` checks on `gui.py`).
- Update `docs/ledger/DELTA_AND_GUI.md` to record `src/ui/log_tab.py` / `LogTab` ownership.
- Allocate version `1.0.131` across `src/__init__.py`, `README.md`, and `LEDGER.md` (if nothing landed ahead of `dad75a98`).
- Run focused tests (`test_log_tab.py`, `test_spine_tab.py`, `test_failed_tab.py`, the 3 shared guard tests, `test_gui_settings_and_presets.py`, `test_local_converter_tab.py`, `test_quick_guide_dialog.py`, `test_progress_telemetry.py`, `test_download_reliability.py`).
- Run quality workflow checks (`UnityPy` import check, `compileall`, `src.gui`/`assets` import check, full `python -m unittest discover -s tests -v`, and `git diff --check`) on the clean commit.
- Commit on `codex/m-09-5-log` and open/verify PR when authorized.