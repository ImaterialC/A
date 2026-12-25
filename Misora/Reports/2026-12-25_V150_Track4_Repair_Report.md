# Repair Report — `v1.5.0` Track 4 Escalation Fixes

- **Date:** 2026-12-25
- **Source Repo & Baseline:** `ImaterialC/Misora-Editor` @ `main` `417c40f028bbe48bf9b1f7e55639a9c1a58aacb4` (uncommitted working tree, no commits/merges/pushes performed here)
- **Escalation Resolved:** `TypeError: _wcag_muted_fg() missing 1 required positional argument: 'fallback_fg'` plus two companion production bugs uncovered during verification.

---

## [HANDOFF: READY FOR TESTING & CHORES]

- **Changes (Production Fixes Only):**
  1. **`ui/dialogs/setup_wizard.py:55`:** Fixed swapped arguments and missing `fallback_fg` in `_wcag_muted_fg(self.theme.get("fg_muted", "#666666"), self.theme["bg_panel"], self._fg_panel)`.
  2. **`ui/dialogs/common.py:80`:** Fixed the same `_wcag_muted_fg(t.get("fg_muted", "#666666"), t["bg_panel"], fg_panel)` bug inside `ask_workspace_bundle_drop_action()`.
  3. **`ui/dialogs/setup_wizard.py:126`:** Fixed invalid tuple `pady=(14, 8)` passed to `tk.Frame(...)` constructor (changed to `pady=10`).
  4. **`misora.py:1075`:** Changed `self.after_idle(self._maybe_open_first_run_wizard)` to `self.after(50, self._maybe_open_first_run_wizard)` inside `_deferred_restore()`'s `finally:` block so `update_idletasks()` cannot prematurely trigger the modal wizard and block `wait_window(dlg)` before tests patch `on_open_setup_wizard` (and lets the main window finish painting before the wizard appears).

- **Verified During Repair (Targeted Checks Only):**
  - `FirstRunSetupWizard` instantiates, validates Glossary v4 auto-ON / manual uncheck / clear / invalid path blocking, advances Step 1 -> Step 2, and returns `SetupWizardResult` cleanly (`FIN SetupWizardResult(...)`, `DONE`).
  - `ask_workspace_bundle_drop_action()` instantiates and closes cleanly (`DROP DLG OK`, `CLEAN`).
  - `rg -n -F "pady=("` confirmed all remaining tuple `pady` values in `setup_wizard.py` and `common.py` are inside `.pack(...)`.
  - `git ls-files "*.pyc"` is `0` (106 `.pyc` files on disk are pre-existing untracked `__pycache__` artifacts; do not delete unrelated caches unless authorized, and note pre-existing count).
  - Live Tk spot check:
    - `test_options_paths_wizard_refresh`: PASS
    - `test_file_menu_import_entry`: PASS
    - Remaining 4 failures in `tests/test_v15_track4_live_tk.py` are **test-fixture bugs** (not production defects):
      1. `test_wizard_gate_and_persistence`: previously timed out due to `after_idle` firing during `update_idletasks()` — now fixed in `misora.py:1075`; re-run to verify.
      2. `test_opened_files_keyboard_focus_and_scroll`: must call `app._switch_dock_tab("files")` before querying `widget.bbox(...)` (default tab is `"search"` so `txt_opened_files` is unmapped). Also note `_refresh_opened_files_list()` and `_on_opened_files_step()` both call `see()`, so assert `>= 5` (or wrap after switch / count exact behavior).
      3. `test_workspace_drop_choices_and_replace_undo` (`widget='left_rail'`): `left_rail` is unmapped while left panel is expanded (Tk reports parent top-left `1x1`, overlapping `v_paned`); collapse the left dock (`app._set_left_panel_visible(False)`) to test mapped `left_rail`, and open side drawer (`app._open_side_drawer("mtl")`) to test mapped `side_drawer`, or assert `winfo_ismapped()`.
      4. `test_preview_locked_short_source_and_lipsync_speaker`: `story_files()` creates 3 boxes and `result` has 1 block, so expected label is `"2 remaining box(es)"` (not `"1 remaining box(es)"`).

- **Test Focus:**
  - Fix those 3 test-fixture assertions in `tests/test_v15_track4_live_tk.py`, re-run `tests.test_v15_track4_live_tk`, then complete the remaining Track 4 verification, N-4 symbol index regeneration/check, minimal canonical docs updates, and commit/merge/push `ImaterialC/Misora-Editor` if all checks pass green.

- **Remaining Chores:**
  - Full 43 Hosted CI suites (exact Step D list from `.github/workflows/ci-headless.yml`) + `test_mod_03`, `test_mod_06`, `test_mod_07`, `test_mod_11`, `test_pa02b_headless_contract`, `test_mecab_ruby_headless_contract`, `test_glossary_desktop_preferences`.
  - BOM-safe compile, Rule 22, standalone UI import checks.
  - Live Tk suites: `tests.test_v15_track4_live_tk`, `tests.test_p3_s05_treeview_csif`, `tests.test_p3_s14_toolbar_search_ui`, `tests.test_p3_s15_selection_drawer_open`, `tests.test_pa02b_live_tk`, `tests.test_v15_s11b_scanner_save_preview`, `tests.test_v15_s11e_polish_splash_menu_tooltips`.
  - Regenerate and `--check` `docs/architecture/MISORA_SYMBOL_INDEX.md`.
  - Minimal docs sync (`docs/architecture/ARCHITECTURE.md`, `PROJECT_STATE.md`, `docs/project/MILESTONES.md`, `docs/project/MANUAL_QA.md`), keeping `PROJECT_STATE.md <= 15360`, `AGENTS.md <= 6144`, `__version__ == "1.4.15.38"`, 43 CI suites, zero icon edits.
  - Commit, merge (if on branch), and push `ImaterialC/Misora-Editor` if green, and push verification report to `ImaterialC/A`.
