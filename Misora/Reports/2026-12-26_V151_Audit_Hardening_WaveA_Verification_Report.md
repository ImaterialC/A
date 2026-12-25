# Verification Report — `v1.5.1` Audit Hardening Wave A

- **Date:** 2026-12-26
- **Source:** `ImaterialC/Misora-Editor`, local `main@bc064248a3daf9fddd31206830be6dfd473ef36f`
- **Implementation handoff:** [Wave A implementation report](https://github.com/ImaterialC/A/blob/main/Misora/Reports/2026-12-26_V151_Audit_Hardening_WaveA_Implementation_Report.md) (`4cbcc3130e063e54132af47853320200f675f7b3`)
- **Outcome:** STOPPED after the live Windows Tk gate reported four failures. UnityPy, N-4, source commits, merge, push, and hosted CI were not run.

## Preflight and changes

- Preflight HEAD: `bc064248a3daf9fddd31206830be6dfd473ef36f`; expected 26 modified tracked files and 0 untracked files.
- Final source HEAD remains `bc064248a3daf9fddd31206830be6dfd473ef36f`; 26 modified tracked files, 0 untracked files.
- `PRE_PYC == POST_PYC == 106`; `git ls-files '*.pyc'` is empty. No `.pyc` files were deleted.
- The stale `Path.read_bytes` mock in `test_04_map033_lf_dominant_bare_cr_u2028_and_unreadable_scan_error` now patches `builtins.open` and raises `PermissionError("Simulated sharing violation")` for `Locked.txt`, matching `batch_sync()`'s single-FD `open`/`fstat` path. The test still asserts `files_scanned == 2` and requires both error filenames.
- Earlier test-only fixes in the Wave A tree remain: `Record` import for added AUD tests and a truncated CP932 fixture byte. No production source changes were made during verification.

## Passed checks

Commands used Python `3.12.10`, `py -3.12 -B -W error::SyntaxWarning`, and `PYTHONDONTWRITEBYTECODE=1`.

- Focused command `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_stab_w1_06_xuat_mixed_eol_safety`: **8 passed, 0 skipped, 0 failures, 0 errors**.
- BOM-safe in-memory compile: **235 tracked Python files passed**.
- Rule 22: `import core` loaded neither `tkinter` nor `UnityPy`.
- Version parity: `misora.__version__`, `misora._get_app_version()`, `core.mtl_engine.APP_VERSION`, `assets.splash._VERSION`, and `ui.widgets.__version__` all equal `1.5.1`.
- Size caps: `AGENTS.md` 5,125 / 6,144 bytes; `PROJECT_STATE.md` 7,002 / 15,360 bytes.
- Icon diff: empty. Bytecode: 106 before and after, 0 tracked `.pyc` files.

## Hosted headless suites

Ran the exact 43-suite Step D command from `.github/workflows/ci-headless.yml`:

```powershell
py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_bugfix_w1a_core_data_safety tests.test_bugfix_w1b_replace_undo_save_kernel tests.test_bugfix_w2a_search_engine_mixin tests.test_bugfix_w2b_mtl_concurrency_drawer tests.test_bugfix_w3a_ui_shell_codec tests.test_mod_01_ui_foundation_extract tests.test_mod_02_ui_widgets_extract tests.test_mod_03_ui_dialogs_common_extract tests.test_mod_04_ui_dialogs_mtl_extract tests.test_mod_05_ui_dialogs_xuat_extract tests.test_mod_06_ui_mixins_chrome_extract tests.test_mod_07_ui_mixins_panels_extract tests.test_mod_08_ui_mixins_side_drawer_extract tests.test_mod_09_ui_mixins_speaker_autocomplete_extract tests.test_mod_10_ui_mixins_all_script_view_extract tests.test_mod_11_ui_mixins_shell_integration_extract tests.test_mod_12_ui_mixins_mtl_drawer_extract tests.test_mod_13_ui_mixins_search_replace_extract tests.test_glossary_v4_core tests.test_script_codec tests.test_s9a_search_unicode tests.test_stab_w1_04_v2_empty_and_inject_contract tests.test_stab_w1_05_ast_voice_span tests.test_stab_w1_06_xuat_mixed_eol_safety tests.test_stab_w1_07_xuat_norm_escape_index tests.test_stab_w1_10_batch_rawbytes_mock_deepcopy tests.test_stab_w1_11_bundle_external_fingerprint tests.test_bugfix_w3b_audit_hardening tests.test_pa01_layout_helpers tests.test_pa01_layout_contract tests.test_pa02a_headless_contract tests.test_pa02b_headless_contract tests.test_pa03_headless_contract tests.test_pa04_headless_contract tests.test_pa05a_headless_contract tests.test_pa05b_headless_contract tests.test_mecab_ruby_headless_contract tests.test_glossary_desktop tests.test_glossary_desktop_preferences tests.test_story_family tests.test_story_workflow_headless_contract tests.test_sub01_subtitle_model_and_codecs tests.test_sub01_subtitle_io_and_search
```

Result: **480 tests, 478 passed, 2 skipped, 0 failures, 0 errors; exit code 0**.

## Live Windows Tk gate — stopped

Ran:

```powershell
py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_v15_s01_stability_remediation tests.test_v15_s06_tools_word_wrap tests.test_v15_s11b2_xuat_batch_sync tests.test_v15_s07_xuat_cleanup_archive tests.test_v15_track1_core_bugfixes tests.test_stab_w1_02_singlefile_replace_undo tests.test_stab_w1_03_speaker_paste_undo tests.test_stab_w1_08_state_undo_lifecycle_safety tests.test_p3_s12_lifecycle_security
```

Result: **72 tests, 68 passed, 0 skipped, 4 failed, 0 errors; exit code 1**. Full failure tracebacks:

```text
FAIL: test_probe_1_strict_en_text_boundary_and_case_insensitive_exclusions (tests.test_v15_s11b2_xuat_batch_sync.TestV15S11b2XuatBatchSync.test_probe_1_strict_en_text_boundary_and_case_insensitive_exclusions)
[Probe 1 — Q-01/Q-02b Alignment + Direct .txt Roots]
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor\tests\test_v15_s11b2_xuat_batch_sync.py", line 208, in test_probe_1_strict_en_text_boundary_and_case_insensitive_exclusions
    self.assertEqual(scan_read_counts.get(self._norm(main_file), 0), 1)
AssertionError: 0 != 1

======================================================================
FAIL: test_probe_2_single_pass_batched_sync_structural_counts_and_20box_benchmark (tests.test_v15_s11b2_xuat_batch_sync.TestV15S11b2XuatBatchSync.test_probe_2_single_pass_batched_sync_structural_counts_and_20box_benchmark)
[Probe 2 — Single-Pass O(E + B + M) Structural Counts + 100-File Benchmark Telemetry]
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor\tests\test_v15_s11b2_xuat_batch_sync.py", line 344, in test_probe_2_single_pass_batched_sync_structural_counts_and_20box_benchmark
    self.assertEqual(len(scan_reads), 100, f"Expected all 100 .txt files scanned once, got {len(scan_reads)}")
AssertionError: 0 != 100 : Expected all 100 .txt files scanned once, got 0

======================================================================
FAIL: test_two_process_clipboard_uses_eager_os_unicode_text (tests.test_v15_track1_core_bugfixes.TestV15Track1CoreBugfixes.test_two_process_clipboard_uses_eager_os_unicode_text)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor\tests\test_v15_track1_core_bugfixes.py", line 297, in test_two_process_clipboard_uses_eager_os_unicode_text
    self.assertTrue(json.loads(_read_result(proc_a)), "Process A safe_clipboard_set returned False")
AssertionError: False is not true : Process A safe_clipboard_set returned False

======================================================================
FAIL: test_10_stab_extra_02_config_tmp_orphan_cleanup_and_permission_error (tests.test_stab_w1_08_state_undo_lifecycle_safety.TestStabW108PrefsExitAndDialogTeardown.test_10_stab_extra_02_config_tmp_orphan_cleanup_and_permission_error)
STAB-EXTRA-02: Orphan misora_config.json.tmp is cleaned on PermissionError, read-only bit, and startup load.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor\tests\test_stab_w1_08_state_undo_lifecycle_safety.py", line 629, in test_10_stab_extra_02_config_tmp_orphan_cleanup_and_permission_error
    app.logger.warning.assert_called()
  File "C:\Users\Cornelia\AppData\Local\Programs\Python\Python312\Lib\unittest\mock.py", line 918, in assert_called
    raise AssertionError(msg)
AssertionError: Expected 'warning' to have been called.
```

The two XUAT scan-count probes observe `Path.read_bytes`, bypassed by the Wave A single-FD `open`/`fstat` reader. The native clipboard and config warning assertions also failed. No fixes were attempted for these four remaining failures because the requested test scope was one method only. These failures need triage before delivery. Real `5012006.unity3d` scratch verification, N-4 regeneration/checks, source commits/merge/push, and hosted CI were **NOT RUN**. No Misora delivery SHA or GitHub Actions run URLs exist.
