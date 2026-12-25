# Verification Report — `v1.5.1` Audit Hardening Wave A

- **Date:** 2026-12-26
- **Source:** `ImaterialC/Misora-Editor`, local `main@bc064248a3daf9fddd31206830be6dfd473ef36f`
- **Implementation handoff:** [Wave A implementation report](https://github.com/ImaterialC/A/blob/main/Misora/Reports/2026-12-26_V151_Audit_Hardening_WaveA_Implementation_Report.md) (`4cbcc3130e063e54132af47853320200f675f7b3`)
- **Outcome:** STOPPED before live Tk, UnityPy, N-4, or source delivery because the exact hosted headless suite has one remaining failure. No source commit, merge, or push was attempted.

## Preflight and mechanical corrections

- `git rev-parse HEAD`: expected `bc064248a3daf9fddd31206830be6dfd473ef36f`.
- `git status --short`: 26 modified tracked files, 0 untracked; the 26-file scope matched the expected Wave A set.
- `PRE_PYC == POST_PYC == 106`; `git ls-files '*.pyc'` is empty. No `.pyc` files were deleted.
- One test-fixture correction pass: imported `Record` in `tests/test_bugfix_w1b_replace_undo_save_kernel.py`; changed the invalid-encoding fixture in `tests/test_stab_w1_06_xuat_mixed_eol_safety.py` to a truncated CP932 byte.
- No production files or `assets/icons/**` were changed by verification.

## Passed gates

- Python: `3.12.10`; commands used `py -3.12 -B -W error::SyntaxWarning` with `PYTHONDONTWRITEBYTECODE=1`.
- BOM-safe in-memory compile: **235 tracked Python files passed**.
- Rule 22: `import core` loaded neither `tkinter` nor `UnityPy`.
- Runtime version parity: `misora.__version__`, `misora._get_app_version()`, `core.mtl_engine.APP_VERSION`, `assets.splash._VERSION`, and `ui.widgets.__version__` all equal `1.5.1`.
- Size caps: `AGENTS.md` 5,125 / 6,144 bytes; `PROJECT_STATE.md` 7,002 / 15,360 bytes.
- Icon diff check: `git diff --name-only -- assets/icons` was empty.
- Bytecode delta: 106 before and 106 after; tracked `.pyc` count 0.

## Headless gate

The exact 43-suite command from `.github/workflows/ci-headless.yml` was run with:

```powershell
py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_bugfix_w1a_core_data_safety tests.test_bugfix_w1b_replace_undo_save_kernel tests.test_bugfix_w2a_search_engine_mixin tests.test_bugfix_w2b_mtl_concurrency_drawer tests.test_bugfix_w3a_ui_shell_codec tests.test_mod_01_ui_foundation_extract tests.test_mod_02_ui_widgets_extract tests.test_mod_03_ui_dialogs_common_extract tests.test_mod_04_ui_dialogs_mtl_extract tests.test_mod_05_ui_dialogs_xuat_extract tests.test_mod_06_ui_mixins_chrome_extract tests.test_mod_07_ui_mixins_panels_extract tests.test_mod_08_ui_mixins_side_drawer_extract tests.test_mod_09_ui_mixins_speaker_autocomplete_extract tests.test_mod_10_ui_mixins_all_script_view_extract tests.test_mod_11_ui_mixins_shell_integration_extract tests.test_mod_12_ui_mixins_mtl_drawer_extract tests.test_mod_13_ui_mixins_search_replace_extract tests.test_glossary_v4_core tests.test_script_codec tests.test_s9a_search_unicode tests.test_stab_w1_04_v2_empty_and_inject_contract tests.test_stab_w1_05_ast_voice_span tests.test_stab_w1_06_xuat_mixed_eol_safety tests.test_stab_w1_07_xuat_norm_escape_index tests.test_stab_w1_10_batch_rawbytes_mock_deepcopy tests.test_stab_w1_11_bundle_external_fingerprint tests.test_bugfix_w3b_audit_hardening tests.test_pa01_layout_helpers tests.test_pa01_layout_contract tests.test_pa02a_headless_contract tests.test_pa02b_headless_contract tests.test_pa03_headless_contract tests.test_pa04_headless_contract tests.test_pa05a_headless_contract tests.test_pa05b_headless_contract tests.test_mecab_ruby_headless_contract tests.test_glossary_desktop tests.test_glossary_desktop_preferences tests.test_story_family tests.test_story_workflow_headless_contract tests.test_sub01_subtitle_model_and_codecs tests.test_sub01_subtitle_io_and_search
```

Final captured result: **480 tests, 477 passed, 2 skipped, 1 failed, 0 errors; exit code 1**. The single failure remains after the authorized fixture correction:

```text
FAIL: test_04_map033_lf_dominant_bare_cr_u2028_and_unreadable_scan_error (tests.test_stab_w1_06_xuat_mixed_eol_safety.TestStabW106XuatMixedEolSafety.test_04_map033_lf_dominant_bare_cr_u2028_and_unreadable_scan_error)
MAP-033: LF-dominant, bare-CR/U+2028 mixed EOLs preserved; unreadable files recorded in scan_error_files.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor\tests\test_stab_w1_06_xuat_mixed_eol_safety.py", line 204, in test_04_map033_lf_dominant_bare_cr_u2028_and_unreadable_scan_error
    self.assertEqual(res.files_scanned, 2)
AssertionError: 3 != 2

----------------------------------------------------------------------
Ran 480 tests in 32.414s

FAILED (failures=1, skipped=2)
```

The failing test requires triage. Live Windows Tk suites, the real `5012006.unity3d` scratch round-trip, N-4 regeneration and checks, feature-branch commits, merge, push, and GitHub Actions are **NOT RUN**. No hosted run URLs or source SHAs exist for this stopped attempt.
