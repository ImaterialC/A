# v1.5.0 Track 1 Chores Verification

- **Date:** 2026-12-25
- **Source repo:** `ImaterialC/Misora-Editor`
- **Source baseline:** `main@39ee80ae70186fde969cc76faae5c69e15df2b22`
- **Environment:** Windows 11, Python 3.12.10, Tk 8.6
- **Outcome:** Verification blocked. No source branch, source commit, merge, or push was performed.

## Preflight

The source checkout was on `main` at the requested baseline. Before work, the only dirty paths were the seven supplied core implementation paths. After adding the requested test work, status showed those seven paths plus the two requested legacy test edits and `tests/test_v15_track1_core_bugfixes.py`. No `.pyc` or temporary artifact was found in the repository by the final targeted file search.

## Verification

Ran the requested command:

```powershell
python -B -W error::SyntaxWarning -m unittest tests.test_v15_track1_core_bugfixes tests.test_v15_s02_fonts_ruler_metrics tests.test_v15_s09_core_fixes_54d tests.test_p3_s17_pixel_rulers tests.test_p3_s07_undo_locks_raw tests.test_p3_s13_ribbon_shortcuts tests.test_v15_s03_all_script_preview_paste tests.test_bugfix_w1b_replace_undo_save_kernel tests.test_stab_w2_04_t15_cross_file_clipboard_meta tests.test_phase2_required
```

Result: **80 tests; 59 passed, 10 skipped, 7 failed, 4 errored** (248.252s; exit 1). The test command reached all requested modules. Failure output included:

```text
ERROR: test_54d_global_and_jp_fit_and_overflow_at_55 ... KeyError: 'overflow_raw_start'
ERROR: test_probe_4_shared_54d_reference_pixel_contract_and_box0_immunity ... KeyError: 'overflow_raw_start'
FAIL: test_cross_box_undo_redo_and_file_stack_isolation ... AssertionError: 2 != 1
FAIL: test_os_clipboard_only_box_paste_handles_meta_and_xu003_guard ... Expected 'showerror' to have been called once. Called 0 times.
FAIL: test_select_all_copy_paste_round_trips_editor_text ... clipboard retained prior non-empty text for empty selections (4 subtest failures)
FAIL: test_two_process_clipboard_uses_eager_os_unicode_text ... Process B did not initialize
Ran 80 tests in 248.252s
FAILED (failures=7, errors=4, skipped=10)
```

The two overflow assertions read the line detail at the wrong result level; `overflow_raw_start` is under `metrics["lines"][0]`. The cross-box, empty-selection clipboard, XU003 guard, and subprocess checks also need investigation or correction. Existing-suite tests continued to completion, but the aggregate command is not green.

The symbol index generator and `--check` were **not run** because the required test gate failed. The conditional source branch/commit/merge/push steps were **not run**. No core source was edited during this verification task.

## Next action

Correct or investigate the four new regression areas and the two legacy overflow assertions, then rerun the prescribed command. Regenerate and check the symbol index, and perform source Git delivery only after all requested checks pass.
