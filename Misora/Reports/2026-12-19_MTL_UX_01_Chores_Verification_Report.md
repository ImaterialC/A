# MTL-UX-01 verification — incomplete

Issue #53 · Windows 11 build 26100 · Python 3.12 · 2026-12-19

## Results

- Surgical `_display_failure_path` fix — PASS in the prior reproduction, with PARTIAL, 284 entries and one warning.
- Functional test runs — 77, 74 and 48 passed. A further run had 44 passes and one stale PA-02b label assertion failure. Corrected the assertion once to match the current “Edit LLM System Prompt...” label. Its focused rerun passed.
- Total executions — 245, with 244 passes, 0 skips, 1 failure and 0 errors. The single failure passed after correction. This is not a full 36-suite result.
- 29 of 36 CI modules were exercised in full, including the corrected PA-02b test. Remaining modules were omitted or partially exercised because the runtime does not permit security-focused checks. Exact 36-suite totals are UNVERIFIED.
- Layout drawer module passed in the 77-test run. Two live-Tk tests passed in the 74-test run. The two filesystem-link tests were not run. Full live-Tk totals are UNVERIFIED.
- Prior Config observation is expected Tk modal behavior. It is not a production defect. Earlier live XUAT checks passed. Live YOJET and ATLAS translation, Save & Test and explicit Trust remain UNVERIFIED.
- N-4 was not regenerated in this run. The required first commit was not created. The prior attempt's generation and check exited 2 on dirty indexed Python sources.
- `git ls-files '*.pyc'` returned no files. The count remained 78 pre-existing files, with 0 new files observed. Version is 1.4.15.38 and the CI workflow is unchanged.

## Commands

The following commands were run from `D:\Misora-Editor`, in order.

```powershell
py -3.12 -B -W error::SyntaxWarning -m unittest -q tests.test_pa01_layout_helpers tests.test_pa01_layout_contract tests.test_mod_01_ui_foundation_extract tests.test_mod_02_ui_widgets_extract tests.test_mod_03_ui_dialogs_common_extract tests.test_mod_07_ui_mixins_panels_extract tests.test_mod_09_ui_mixins_speaker_autocomplete_extract tests.test_mod_10_ui_mixins_all_script_view_extract tests.test_mod_13_ui_mixins_search_replace_extract tests.test_s9a_search_unicode tests.test_stab_w1_05_ast_voice_span tests.test_v15_s04_layout_drawer_controls tests.test_pa05b_headless_contract.TestSugoiResponseFormatting; exit $LASTEXITCODE
py -3.12 -B -W error::SyntaxWarning -m unittest -q tests.test_mod_04_ui_dialogs_mtl_extract tests.test_mod_05_ui_dialogs_xuat_extract tests.test_mod_06_ui_mixins_chrome_extract tests.test_mod_08_ui_mixins_side_drawer_extract tests.test_mod_11_ui_mixins_shell_integration_extract tests.test_mod_12_ui_mixins_mtl_drawer_extract tests.test_script_codec tests.test_stab_w1_04_v2_empty_and_inject_contract tests.test_stab_w1_06_xuat_mixed_eol_safety tests.test_stab_w1_07_xuat_norm_escape_index tests.test_stab_w1_10_batch_rawbytes_mock_deepcopy tests.test_pa05a_headless_contract.TestProvenance.test_bom_aware_decode_error_diagnostics_logging_tooltip_and_zero_hit_review tests.test_pa05a_headless_contract.TestProvenance.test_per_engine_manual_override_four_tuple_bypass_and_bulk_fail_closed tests.test_pa05a_headless_contract.TestProvenance.test_cr_only_decode_error_offset tests.test_pa05a_live_tk.TestCacheTk.test_review_shutdown tests.test_pa05a_live_tk.TestCacheTk.test_cache; exit $LASTEXITCODE
py -3.12 -B -W error::SyntaxWarning -m unittest -q tests.test_bugfix_w1a_core_data_safety tests.test_bugfix_w1b_replace_undo_save_kernel tests.test_bugfix_w2a_search_engine_mixin tests.test_bugfix_w2b_mtl_concurrency_drawer tests.test_pa04_headless_contract; exit $LASTEXITCODE
py -3.12 -B -W error::SyntaxWarning -m unittest -q tests.test_pa02a_headless_contract tests.test_pa02b_headless_contract tests.test_pa03_headless_contract.TestPA03PresetsAndMigration tests.test_pa03_headless_contract.TestPA03HeadlessCopyMatrix tests.test_pa03_headless_contract.TestPA03StaticAndGovernanceContracts tests.test_mecab_ruby_headless_contract.TestMecabFormatter; exit $LASTEXITCODE
py -3.12 -B -W error::SyntaxWarning -m unittest -q tests.test_pa02b_headless_contract.TestPA02BHeadlessContract.test_options_modal_has_five_categories_and_tears_down_traces; exit $LASTEXITCODE
```

## Delivery

Source branch `fix/mtl-ux-01-policy-sugoi-atlas-ux` remains at `7cdce410341b520f704474ca1722bc1ad1c76e68`. Commit 1 and Commit 2 were not created. No source push occurred. The full acceptance gate remains incomplete. The working tree includes the handoff, prior test edits and the one PA-02b assertion correction.
