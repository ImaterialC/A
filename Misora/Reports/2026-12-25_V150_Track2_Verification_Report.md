# v1.5.0 Track 2 Verification Report

- **Date:** 2026-12-25
- **Source repository:** `ImaterialC/Misora-Editor`
- **Source baseline:** `main@66a91bfd0a2b2aec5779e9a295bdd7f10dc430af`
- **Feature branch:** `feat/v150-track2-pa04-ruler-autowrap`
- **Outcome:** Track 2 verification and delivery completed; `main` pushed to `origin`.

## Verification

- **Hosted CI Step D:** All 43 listed suites were invoked with `py -3.12 -B -W error::SyntaxWarning -m unittest -v` and all 43 modules completed: **441 tests, 439 PASS / 2 SKIP / 0 FAIL / 0 ERROR**.
- **Live Windows Tk:** **8/8 suites passed**. The combined run of the seven suites other than `tests.test_v15_track1_core_bugfixes` passed **55/55**. The direct rerun of `tests.test_v15_track1_core_bugfixes` passed **8/8** in 56.661s, including `test_select_all_copy_paste_round_trips_editor_text` and `test_two_process_clipboard_uses_eager_os_unicode_text`. The first combined attempt encountered transient Windows clipboard contention; both tests passed on the direct rerun.
- **BOM-safe compile:** **226 Python files, 0 errors**, using `py -3.12 -B -W error::SyntaxWarning` and UTF-8 BOM-safe in-memory compilation.
- **Rule 22:** Importing `core` loaded neither `tkinter` nor `UnityPy`.
- **N-4 symbol index:** After the source commit, `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py` wrote `docs/architecture/MISORA_SYMBOL_INDEX.md`. `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check` returned `CHECK PASS` on the feature branch and again on merged `main`.
- **Bytecode preservation:** `.pyc` snapshot was **105 before / 105 after / delta 0**; `git ls-files "*.pyc"` returned no tracked files. The pre-existing ignored files were preserved.
- **DEC-04 icons:** `git diff --name-only 66a91bfd0a2b2aec5779e9a295bdd7f10dc430af..HEAD -- assets/icons` returned no paths.
- **Version and project state:** `__version__ = "1.4.15.38"`; `PROJECT_STATE.md` was 6,096 bytes (limit 15,360).

### Headless command

```powershell
py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_bugfix_w1a_core_data_safety tests.test_bugfix_w1b_replace_undo_save_kernel tests.test_bugfix_w2a_search_engine_mixin tests.test_bugfix_w2b_mtl_concurrency_drawer tests.test_bugfix_w3a_ui_shell_codec tests.test_mod_01_ui_foundation_extract tests.test_mod_02_ui_widgets_extract tests.test_mod_03_ui_dialogs_common_extract tests.test_mod_04_ui_dialogs_mtl_extract tests.test_mod_05_ui_dialogs_xuat_extract tests.test_mod_06_ui_mixins_chrome_extract tests.test_mod_07_ui_mixins_panels_extract tests.test_mod_08_ui_mixins_side_drawer_extract tests.test_mod_09_ui_mixins_speaker_autocomplete_extract tests.test_mod_10_ui_mixins_all_script_view_extract tests.test_mod_11_ui_mixins_shell_integration_extract tests.test_mod_12_ui_mixins_mtl_drawer_extract tests.test_mod_13_ui_mixins_search_replace_extract tests.test_glossary_v4_core tests.test_script_codec tests.test_s9a_search_unicode tests.test_stab_w1_04_v2_empty_and_inject_contract tests.test_stab_w1_05_ast_voice_span tests.test_stab_w1_06_xuat_mixed_eol_safety tests.test_stab_w1_07_xuat_norm_escape_index tests.test_stab_w1_10_batch_rawbytes_mock_deepcopy tests.test_stab_w1_11_bundle_external_fingerprint tests.test_bugfix_w3b_audit_hardening tests.test_pa01_layout_helpers tests.test_pa01_layout_contract tests.test_pa02a_headless_contract tests.test_pa02b_headless_contract tests.test_pa03_headless_contract tests.test_pa04_headless_contract tests.test_pa05a_headless_contract tests.test_pa05b_headless_contract tests.test_mecab_ruby_headless_contract tests.test_glossary_desktop tests.test_glossary_desktop_preferences tests.test_story_family tests.test_story_workflow_headless_contract tests.test_sub01_subtitle_model_and_codecs tests.test_sub01_subtitle_io_and_search
```

### Live Tk command

```powershell
py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_pa04_live_tk tests.test_v15_s02_fonts_ruler_metrics tests.test_v15_s09_core_fixes_54d tests.test_t04_overflow_line4_numerator tests.test_v15_s06_tools_word_wrap tests.test_p3_s17_pixel_rulers tests.test_stab_w2_03_t08b1_narrow_reachability tests.test_v15_track1_core_bugfixes
```

The direct rerun was:

```powershell
py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_v15_track1_core_bugfixes
```

## Git delivery

- Feature commit: `e8d9c6fb78bab7ee3590a51badef263a214cd567` — `feat(v1.5.0): Track 2 PA-04 graduation, artificial-box delete, multi-tier ruler & smart auto word wrap`
- Symbol-index commit: `4b26e281fe017f37d27fd553f337c04e7d3a2477` — `chore(docs): regenerate symbol index for v1.5.0 Track 2`
- Merge commit on `main`: `5d6df2ad47b5ad4a0d073d7645da95850f5bd793`
- Push: **PASS** — `origin/main` points to `5d6df2ad47b5ad4a0d073d7645da95850f5bd793`; source worktree was clean and tracking `origin/main` after push.
