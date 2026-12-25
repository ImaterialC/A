# Verification Report - `v1.5.1` Audit Hardening Wave A

- **Date:** 2026-12-26
- **Outcome:** PASS; source and generated index merged and pushed to `main`.
- **Source repo:** `ImaterialC/Misora-Editor`
- **Base:** `bc064248a3daf9fddd31206830be6dfd473ef36f`
- **Implementation handoff:** [Wave A implementation report](https://github.com/ImaterialC/A/blob/main/Misora/Reports/2026-12-26_V151_Audit_Hardening_WaveA_Implementation_Report.md) (`4cbcc3130e063e54132af47853320200f675f7b3`)

## Preflight and hygiene

- Preflight HEAD matched the requested base. At verification start, 27 tracked files were modified, 0 untracked; the extra test-only file was `tests/test_v15_track1_core_bugfixes.py`, whose two-process clipboard test pumps Tk while waiting for child-process signals. No pre-existing edits were discarded.
- Existing `.pyc` inventory stayed at **106 before and after**; `git ls-files '*.pyc'` returned 0. No `.pyc` was deleted.
- `assets/icons/**` diff: empty. `AGENTS.md`: 5,125 / 6,144 bytes. `PROJECT_STATE.md`: 7,002 / 15,360 bytes.
- BOM-safe in-memory compile: **234 tracked Python files passed**.
- Rule 22: `import core` loaded neither `tkinter` nor `UnityPy`.
- Runtime parity: `misora.__version__`, `misora._get_app_version()`, `core.mtl_engine.APP_VERSION`, `assets.splash._VERSION`, and `ui.widgets.__version__` all equal `1.5.1`.

## Tests

All commands used Python 3.12 with `PYTHONDONTWRITEBYTECODE=1` and `-B -W error::SyntaxWarning`.

- Exact 43-suite command from `.github/workflows/ci-headless.yml` Step D: **480 tests, 478 passed, 2 skipped, 0 failures, 0 errors** (exit 0).
- Live Windows Tk command covering the 9 requested modules: **72 tests, 72 passed, 0 skipped, 0 failures, 0 errors** (exit 0). This rerun includes the previous XUAT scan-count, two-process clipboard, and config-temp cleanup failures; all pass.
- Real UnityPy scratch round-trip: copied `D:\CDN\a\storydata\assetbundle\5012006.unity3d` into `tempfile.TemporaryDirectory()` only; `break_char == "\\n"`; injected multiline text; saved and reopened; segment text remained `Line 1\\nLine 2` with 0 physical LF bytes. UnityPy environments were disposed and the scratch directory was removed. The CDN source was not modified.

## N-4 and delivery

- `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py` and the same command with `--check`: **CHECK PASS** after source commit. An initial pre-commit generator invocation correctly refused dirty indexed sources (exit 2); it was rerun successfully after Commit 1.
- Commit 1 (27 Wave A tracked files): `71b5c138250ac8cf54eda65b8930dd8e343b2a3c` - `fix: harden v1.5.1 audit paths`.
- Commit 2 (symbol index only): `fd8ef8d7717605f200542cbdd42b7e124012cc59` - `docs: refresh v1.5.1 symbol index`.
- `--no-ff` merge to `main`: `add947e1f0e2bfce991225615bcb275967094cca`. Final N-4 `--check`: **CHECK PASS**.
- Pushed `origin/main`; remote ref verified at `add947e1f0e2bfce991225615bcb275967094cca`. Merged local feature branch deleted. No tag created.
- Hosted CI on the exact pushed SHA: [Pure-Python Headless CI](https://github.com/ImaterialC/Misora-Editor/actions/runs/51854889314) passed on [Windows](https://github.com/ImaterialC/Misora-Editor/actions/runs/51854889314/job/160316078521) and [Ubuntu](https://github.com/ImaterialC/Misora-Editor/actions/runs/51854889314/job/160316078865); [Publish AI Code Slices Mirror](https://github.com/ImaterialC/Misora-Editor/actions/runs/51854889666) passed.

## Commands

Exact local test commands:

```powershell
py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_bugfix_w1a_core_data_safety tests.test_bugfix_w1b_replace_undo_save_kernel tests.test_bugfix_w2a_search_engine_mixin tests.test_bugfix_w2b_mtl_concurrency_drawer tests.test_bugfix_w3a_ui_shell_codec tests.test_mod_01_ui_foundation_extract tests.test_mod_02_ui_widgets_extract tests.test_mod_03_ui_dialogs_common_extract tests.test_mod_04_ui_dialogs_mtl_extract tests.test_mod_05_ui_dialogs_xuat_extract tests.test_mod_06_ui_mixins_chrome_extract tests.test_mod_07_ui_mixins_panels_extract tests.test_mod_08_ui_mixins_side_drawer_extract tests.test_mod_09_ui_mixins_speaker_autocomplete_extract tests.test_mod_10_ui_mixins_all_script_view_extract tests.test_mod_11_ui_mixins_shell_integration_extract tests.test_mod_12_ui_mixins_mtl_drawer_extract tests.test_mod_13_ui_mixins_search_replace_extract tests.test_glossary_v4_core tests.test_script_codec tests.test_s9a_search_unicode tests.test_stab_w1_04_v2_empty_and_inject_contract tests.test_stab_w1_05_ast_voice_span tests.test_stab_w1_06_xuat_mixed_eol_safety tests.test_stab_w1_07_xuat_norm_escape_index tests.test_stab_w1_10_batch_rawbytes_mock_deepcopy tests.test_stab_w1_11_bundle_external_fingerprint tests.test_bugfix_w3b_audit_hardening tests.test_pa01_layout_helpers tests.test_pa01_layout_contract tests.test_pa02a_headless_contract tests.test_pa02b_headless_contract tests.test_pa03_headless_contract tests.test_pa04_headless_contract tests.test_pa05a_headless_contract tests.test_pa05b_headless_contract tests.test_mecab_ruby_headless_contract tests.test_glossary_desktop tests.test_glossary_desktop_preferences tests.test_story_family tests.test_story_workflow_headless_contract tests.test_sub01_subtitle_model_and_codecs tests.test_sub01_subtitle_io_and_search

py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_v15_s01_stability_remediation tests.test_v15_s06_tools_word_wrap tests.test_v15_s11b2_xuat_batch_sync tests.test_v15_s07_xuat_cleanup_archive tests.test_v15_track1_core_bugfixes tests.test_stab_w1_02_singlefile_replace_undo tests.test_stab_w1_03_speaker_paste_undo tests.test_stab_w1_08_state_undo_lifecycle_safety tests.test_p3_s12_lifecycle_security

py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
```

Static compile, Rule 22, version parity, size, icon, and PYC checks were run together using an inline Python 3.12 script with the same interpreter flags. UnityPy scratch verification was also run using an inline Python 3.12 script with the same flags.