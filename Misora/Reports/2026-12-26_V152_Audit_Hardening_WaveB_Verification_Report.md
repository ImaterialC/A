# `v1.5.2` Audit Hardening Wave B — Final Verification Report

- **Date:** 2026-12-26
- **Repository baseline:** `ImaterialC/Misora-Editor` `main@add947e1f0e2bfce991225615bcb275967094cca`
- **Repair handoff:** [`7415f8a7`](2026-12-26_V152_Audit_Hardening_WaveB_Core_Implementation_Report.md)
- **Disposition:** All local verification gates passed; commits, no-FF merge, and push completed. Required Hosted GitHub Actions checks are green on exact pushed `main@13038ba3ebdb009d03dd098677d65d59857742c8`.

## Preflight and local gates

- Pinned `HEAD` matched `add947e1f0e2bfce991225615bcb275967094cca`; 17 tracked files modified, 0 untracked. `assets/icons/**` and `ui/mixins/shell_integration.py` diffs were empty.
- `PRE_PYC=106`; after all local tests `POST_PYC=106` (delta 0); `git ls-files '*.pyc'` returned 0. No `.pyc` files were deleted.
- Step A used Python 3.12 with `-B -W error::SyntaxWarning` and `PYTHONDONTWRITEBYTECODE=1`: BOM-safe in-memory compile passed for 234 tracked Python files. Rule 22 passed (`import core` loaded neither `UnityPy` nor `tkinter`). Runtime parity passed: `misora.__version__`, `misora._get_app_version()`, `core.mtl_engine.APP_VERSION`, `assets.splash._VERSION`, and `ui.widgets.__version__` all reported `1.5.2`.
- Step B passed: `AGENTS.md` 5,125/6,144 bytes; `PROJECT_STATE.md` 7,032/15,360 bytes; protected icon diff remained empty.

### Hosted Step D suites run locally

Command used Python 3.12, `PYTHONDONTWRITEBYTECODE=1`, bytecode disabled, and `-W error::SyntaxWarning`:

```text
py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_bugfix_w1a_core_data_safety tests.test_bugfix_w1b_replace_undo_save_kernel tests.test_bugfix_w2a_search_engine_mixin tests.test_bugfix_w2b_mtl_concurrency_drawer tests.test_bugfix_w3a_ui_shell_codec tests.test_mod_01_ui_foundation_extract tests.test_mod_02_ui_widgets_extract tests.test_mod_03_ui_dialogs_common_extract tests.test_mod_04_ui_dialogs_mtl_extract tests.test_mod_05_ui_dialogs_xuat_extract tests.test_mod_06_ui_mixins_chrome_extract tests.test_mod_07_ui_mixins_panels_extract tests.test_mod_08_ui_mixins_side_drawer_extract tests.test_mod_09_ui_mixins_speaker_autocomplete_extract tests.test_mod_10_ui_mixins_all_script_view_extract tests.test_mod_11_ui_mixins_shell_integration_extract tests.test_mod_12_ui_mixins_mtl_drawer_extract tests.test_mod_13_ui_mixins_search_replace_extract tests.test_glossary_v4_core tests.test_script_codec tests.test_s9a_search_unicode tests.test_stab_w1_04_v2_empty_and_inject_contract tests.test_stab_w1_05_ast_voice_span tests.test_stab_w1_06_xuat_mixed_eol_safety tests.test_stab_w1_07_xuat_norm_escape_index tests.test_stab_w1_10_batch_rawbytes_mock_deepcopy tests.test_stab_w1_11_bundle_external_fingerprint tests.test_bugfix_w3b_audit_hardening tests.test_pa01_layout_helpers tests.test_pa01_layout_contract tests.test_pa02a_headless_contract tests.test_pa02b_headless_contract tests.test_pa03_headless_contract tests.test_pa04_headless_contract tests.test_pa05a_headless_contract tests.test_pa05b_headless_contract tests.test_mecab_ruby_headless_contract tests.test_glossary_desktop tests.test_glossary_desktop_preferences tests.test_story_family tests.test_story_workflow_headless_contract tests.test_sub01_subtitle_model_and_codecs tests.test_sub01_subtitle_io_and_search
```

The exact 43-suite list was taken from `.github/workflows/ci-headless.yml` Step D. Result: **486 tests: 484 passed, 2 skipped, 0 failures, 0 errors**.

### Live Windows Tk batch

```text
py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_v15_track4_live_tk tests.test_v15_track5_live_tk tests.test_stab_w2_01_t03_all_script_highlight tests.test_v15_s11d_import_ux_productivity tests.test_v15_s10_all_script_quick_edit tests.test_p3_s15_selection_drawer_open tests.test_pa02b_live_tk tests.test_s8a_dialog_grab_safety tests.test_stab_w0_02_teardown_lifecycle tests.test_sub02_subtitle_workspace_ui
```

Result: **74 tests: 73 passed, 1 skipped, 0 failures, 0 errors**. The skip was `tests.test_sub02_subtitle_workspace_ui.LocalCdnTests.test_read_only_movie` because local CDN was not configured.

## Git delivery

1. Commit 1: `2dbd7624bfda4381787cf5f56e10a89cc5f4bbeb` — `fix: harden v1.5.2 audit wave B GUI selection, focus, WCAG, and regex safety` (17 Wave B files).
2. Ran `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py`, then the same command with `--check`; result `CHECK PASS`.
3. Commit 2: `a7a4e41d6a32e84e5c302aeb3b34559dd832da6d` — `docs: refresh v1.5.2 symbol index` (index only).
4. Merged to `main` with `git merge --no-ff fix/v152-audit-hardening-wave-b -m "merge: v1.5.2 audit hardening wave B"`. Merge SHA: `13038ba3ebdb009d03dd098677d65d59857742c8`.
5. Post-merge `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check`: `CHECK PASS`.
6. Pushed `origin main`; `git ls-remote origin refs/heads/main` matched `13038ba3ebdb009d03dd098677d65d59857742c8`. Deleted merged local branch `fix/v152-audit-hardening-wave-b`. No tag created.

## Hosted CI on exact pushed HEAD

- [Pure-Python Headless CI #51921493402](https://github.com/ImaterialC/Misora-Editor/actions/runs/51921493402): Ubuntu Python 3.12 **success**; Windows Python 3.12 **success**.
- [Publish AI Code Slices Mirror #51921493707](https://github.com/ImaterialC/Misora-Editor/actions/runs/51921493707): **success**.

All listed runs used `13038ba3ebdb009d03dd098677d65d59857742c8`. The Misora-Editor working tree was clean after push.
