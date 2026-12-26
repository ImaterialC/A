# `v1.5.2` Audit Hardening Wave B — Verification Stop Report

- **Date:** 2026-12-26
- **Repository baseline:** `ImaterialC/Misora-Editor` `main@add947e1f0e2bfce991225615bcb275967094cca`
- **Approved plan:** [`82ec7339`](../Plans/2026-12-26_V152_Audit_Hardening_WaveB_Final_Plan.md)
- **Core handoff:** [`56a91f8d`](2026-12-26_V152_Audit_Hardening_WaveB_Core_Implementation_Report.md)
- **Disposition:** STOPPED at Hosted CI Step D after reproducing production-logic defects. No merge, push to `Misora-Editor`, or Hosted CI dispatch occurred. Live Tk and N-4 were not run.

## Work completed before stop

- Authored regression coverage in the five requested test modules and fixed the Track 4 `txt_box0_summary` fixture typo.
- Updated `CHANGELOG.md`, `PROJECT_STATE.md`, and `docs/project/MILESTONES.md` with concise `v1.5.1` and `v1.5.2` entries.
- Step A passed: BOM-safe in-memory compile of 234 tracked Python files; Rule 22 import guard; all five runtime version surfaces reported `1.5.2`.
- Step B passed: `AGENTS.md` 5,125/6,144 bytes; `PROJECT_STATE.md` 7,032/15,360 bytes; `assets/icons/**` diff empty.
- Pre-run bytecode state was 106 `.pyc` files and zero tracked `.pyc` files. The test process used Python 3.12 with `-B -W error::SyntaxWarning` and `PYTHONDONTWRITEBYTECODE=1`.

## Step D result

Executed the 43 suites pinned in `.github/workflows/ci-headless.yml` using `py -3.12 -B -W error::SyntaxWarning -m unittest -v` with these exact 43 module arguments:

```text
tests.test_bugfix_w1a_core_data_safety tests.test_bugfix_w1b_replace_undo_save_kernel tests.test_bugfix_w2a_search_engine_mixin tests.test_bugfix_w2b_mtl_concurrency_drawer tests.test_bugfix_w3a_ui_shell_codec tests.test_mod_01_ui_foundation_extract tests.test_mod_02_ui_widgets_extract tests.test_mod_03_ui_dialogs_common_extract tests.test_mod_04_ui_dialogs_mtl_extract tests.test_mod_05_ui_dialogs_xuat_extract tests.test_mod_06_ui_mixins_chrome_extract tests.test_mod_07_ui_mixins_panels_extract tests.test_mod_08_ui_mixins_side_drawer_extract tests.test_mod_09_ui_mixins_speaker_autocomplete_extract tests.test_mod_10_ui_mixins_all_script_view_extract tests.test_mod_11_ui_mixins_shell_integration_extract tests.test_mod_12_ui_mixins_mtl_drawer_extract tests.test_mod_13_ui_mixins_search_replace_extract tests.test_glossary_v4_core tests.test_script_codec tests.test_s9a_search_unicode tests.test_stab_w1_04_v2_empty_and_inject_contract tests.test_stab_w1_05_ast_voice_span tests.test_stab_w1_06_xuat_mixed_eol_safety tests.test_stab_w1_07_xuat_norm_escape_index tests.test_stab_w1_10_batch_rawbytes_mock_deepcopy tests.test_stab_w1_11_bundle_external_fingerprint tests.test_bugfix_w3b_audit_hardening tests.test_pa01_layout_helpers tests.test_pa01_layout_contract tests.test_pa02a_headless_contract tests.test_pa02b_headless_contract tests.test_pa03_headless_contract tests.test_pa04_headless_contract tests.test_pa05a_headless_contract tests.test_pa05b_headless_contract tests.test_mecab_ruby_headless_contract tests.test_glossary_desktop tests.test_glossary_desktop_preferences tests.test_story_family tests.test_story_workflow_headless_contract tests.test_sub01_subtitle_model_and_codecs tests.test_sub01_subtitle_io_and_search
```

Result: **486 tests, 7 failures, 2 errors, 2 skipped** (32.248 seconds). Since the run exposed production defects, subsequent gates were stopped. The complete captured console log was `$env:TEMP\misora-v152-step-d-headless.log` on the workstation; the relevant full tracebacks follow.

### Production defect: regex safety validator accepts overlapping quantified alternatives

```text
FAIL: test_07_aud21_rejects_backtracking_and_keeps_translator_patterns (tests.test_s9a_search_unicode.TestS9aSearchUnicode.test_07_aud21_rejects_backtracking_and_keeps_translator_patterns) (pattern='(a|A)+$')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor\tests\test_s9a_search_unicode.py", line 147, in test_07_aud21_rejects_backtracking_and_keeps_translator_patterns
    with self.assertRaises(re.error):
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: error not raised

FAIL: test_07_aud21_rejects_backtracking_and_keeps_translator_patterns (tests.test_s9a_search_unicode.TestS9aSearchUnicode.test_07_aud21_rejects_backtracking_and_keeps_translator_patterns) (pattern='(\\w|[a-z])+$')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor\tests\test_s9a_search_unicode.py", line 147, in test_07_aud21_rejects_backtracking_and_keeps_translator_patterns
    with self.assertRaises(re.error):
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: error not raised
```

### Production defect: WCAG fallback misses the required ratio on `#777777`

All five preferred foreground values fail on this background. `_ensure_wcag_fg` returns the `best_contrast_fg` resolver result without validating that result; the selected candidate (likely white, with `#14141a` as the other candidate) has reported ratio 4.478089453577214.

```text
FAIL: test_aud07_custom_theme_foregrounds_meet_wcag_and_presets_keep_identity (tests.test_pa02b_headless_contract.TestPA02BHeadlessContract.test_aud07_custom_theme_foregrounds_meet_wcag_and_presets_keep_identity) (preferred='#888888', background='#777777')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor\tests\test_pa02b_headless_contract.py", line 57, in test_aud07_custom_theme_foregrounds_meet_wcag_and_presets_keep_identity
    self.assertGreaterEqual(wcag_contrast_ratio(chosen, bg), 4.5)
AssertionError: 4.478089453577214 not greater than or equal to 4.5

FAIL: test_aud07_custom_theme_foregrounds_meet_wcag_and_presets_keep_identity (tests.test_pa02b_headless_contract.TestPA02BHeadlessContract.test_aud07_custom_theme_foregrounds_meet_wcag_and_presets_keep_identity) (preferred='#777777', background='#777777')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor\tests\test_pa02b_headless_contract.py", line 57, in test_aud07_custom_theme_foregrounds_meet_wcag_and_presets_keep_identity
    self.assertGreaterEqual(wcag_contrast_ratio(chosen, bg), 4.5)
AssertionError: 4.478089453577214 not greater than or equal to 4.5

FAIL: test_aud07_custom_theme_foregrounds_meet_wcag_and_presets_keep_identity (tests.test_pa02b_headless_contract.TestPA02BHeadlessContract.test_aud07_custom_theme_foregrounds_meet_wcag_and_presets_keep_identity) (preferred='#9a9a9a', background='#777777')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor\tests\test_pa02b_headless_contract.py", line 57, in test_aud07_custom_theme_foregrounds_meet_wcag_and_presets_keep_identity
    self.assertGreaterEqual(wcag_contrast_ratio(chosen, bg), 4.5)
AssertionError: 4.478089453577214 not greater than or equal to 4.5

FAIL: test_aud07_custom_theme_foregrounds_meet_wcag_and_presets_keep_identity (tests.test_pa02b_headless_contract.TestPA02BHeadlessContract.test_aud07_custom_theme_foregrounds_meet_wcag_and_presets_keep_identity) (preferred='#111111', background='#777777')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor\tests\test_pa02b_headless_contract.py", line 57, in test_aud07_custom_theme_foregrounds_meet_wcag_and_presets_keep_identity
    self.assertGreaterEqual(wcag_contrast_ratio(chosen, bg), 4.5)
AssertionError: 4.478089453577214 not greater than or equal to 4.5

FAIL: test_aud07_custom_theme_foregrounds_meet_wcag_and_presets_keep_identity (tests.test_pa02b_headless_contract.TestPA02BHeadlessContract.test_aud07_custom_theme_foregrounds_meet_wcag_and_presets_keep_identity) (preferred='#eeeeee', background='#777777')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor\tests\test_pa02b_headless_contract.py", line 57, in test_aud07_custom_theme_foregrounds_meet_wcag_and_presets_keep_identity
    self.assertGreaterEqual(wcag_contrast_ratio(chosen, bg), 4.5)
AssertionError: 4.478089453577214 not greater than or equal to 4.5
```

### Test fixture errors

These errors are distinct from the two production defects. They are included in full because Step D did not pass.

```text
ERROR: test_17_aud03_selection_uid_remap_and_subtitle_structural_guards (tests.test_bugfix_w1b_replace_undo_save_kernel.TestBugfixW1BReplaceUndoSaveKernel.test_17_aud03_selection_uid_remap_and_subtitle_structural_guards)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor\tests\test_bugfix_w1b_replace_undo_save_kernel.py", line 979, in test_17_aud03_selection_uid_remap_and_subtitle_structural_guards
    app.current_doc.insert_box(0, "Inserted", "new")
  File "D:\Misora-Editor\core\story_ast.py", line 812, in insert_box
    new_records, target_kind, target_sp = self._records_from_snapshot(snap)
                                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Misora-Editor\core\story_ast.py", line 753, in _records_from_snapshot
    norm_sp = PLAYER_PLACEHOLDER_RE.sub("{0}", snap.speaker) if snap.speaker else ""
                                                                ^^^^^^^^^^^^
AttributeError: 'str' object has no attribute 'speaker'

ERROR: test_18_aud23d_teardown_cancels_pending_dnd_after_job (tests.test_bugfix_w1b_replace_undo_save_kernel.TestBugfixW1BReplaceUndoSaveKernel.test_18_aud23d_teardown_cancels_pending_dnd_after_job)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor\tests\test_bugfix_w1b_replace_undo_save_kernel.py", line 1001, in test_18_aud23d_teardown_cancels_pending_dnd_after_job
    app._teardown_app_resources()
  File "D:\Misora-Editor\misora.py", line 1377, in _teardown_app_resources
    modal = getattr(self, "_options_modal", None)
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Cornelia\AppData\Local\Programs\Python\Python312\Lib\tkinter\__init__.py", line 2433, in __getattr__
    return getattr(self.tk, attr)
           ^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Cornelia\AppData\Local\Programs\Python\Python312\Lib\tkinter\__init__.py", line 2433, in __getattr__
    return getattr(self.tk, attr)
           ^^^^^^^^^^^^^^^^^^^^^^
  [Previous line repeated 980 more times]
RecursionError: maximum recursion depth exceeded
```

## Follow-up: the two test-fixture errors

After the full-suite stop, the test setup was corrected to pass a `BoxSnapshot` to `StoryDocument.insert_box()` and to call teardown on a lightweight `SimpleNamespace` host (avoiding Tk `__getattr__` recursion). The two affected test methods were rerun once with:

```text
py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_bugfix_w1b_replace_undo_save_kernel.TestBugfixW1BReplaceUndoSaveKernel.test_17_aud03_selection_uid_remap_and_subtitle_structural_guards tests.test_bugfix_w1b_replace_undo_save_kernel.TestBugfixW1BReplaceUndoSaveKernel.test_18_aud23d_teardown_cancels_pending_dnd_after_job
```

Result: **2 tests, 0 failures, 0 errors** (0.007 seconds). This focused retry does not change the failed full-suite result above or authorize resuming the stopped release gates.
## Remaining work and conditional delivery state

- Live Windows Tk suites: **NOT RUN**.
- N-4 symbol-index regeneration and parity: **NOT RUN**.
- Post-run bytecode state: `POST_PYC=106` (`PRE_PYC=106`, delta 0); `git ls-files '*.pyc'` returned 0. No cleanup was performed.
- Commits, merge to `main`, push to `origin main`, and Hosted GitHub Actions on an exact pushed HEAD: **NOT RUN**.
- Read-only Smart Agent diagnosis: regex rejection failure is in quantified `BRANCH` overlap classification (case-insensitive literals and `CATEGORY_WORD` signatures); contrast fallback output needs a post-resolver ratio check and compliant fallback. No source edits or tests were performed by the agent. Resume only after resolving these defects and repairing the two added fixtures. Re-run the full prescribed verification sequence from the pinned baseline/worktree state; this report does not claim a passing release.

## Resumed verification run: Live Windows Tk stop

This addendum supersedes the earlier “Live Windows Tk suites: NOT RUN” status above. Verification resumed from the requested dirty worktree at `D:\Misora-Editor`, with HEAD `add947e1f0e2bfce991225615bcb275967094cca` on `main`, 17 expected modified tracked files, 0 untracked files, `PRE_PYC=106`, 0 tracked `.pyc`, and empty diffs for `assets/icons/**` and `ui/mixins/shell_integration.py`.

### Step A and B

Executed with `PYTHONDONTWRITEBYTECODE=1 py -3.12 -B -W error::SyntaxWarning`:

- BOM-safe in-memory compile of all tracked Python files: **235 passed**.
- Rule 22 check (core imports neither `tkinter` nor `UnityPy`): **PASS**.
- Runtime version parity across `misora.__version__`, `misora._get_app_version()`, `core.mtl_engine.APP_VERSION`, `assets.splash._VERSION`, and `ui.widgets.__version__`: **5/5 = 1.5.2**.
- Size caps: `AGENTS.md` **5125/6144 bytes**; `PROJECT_STATE.md` **7032/15360 bytes**. Icon diff remained empty.

### Hosted CI Step D headless suites

Ran the exact 43 suite modules extracted from `.github/workflows/ci-headless.yml`:

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'; py -3.12 -B -W error::SyntaxWarning -m unittest -v @modules
```

Result: **43/43 suites; 486 tests; 0 failures; 0 errors; 2 skipped; OK** (78.329s). Captured log: `%TEMP%\misora-v152-step-d-headless-resume.log`.

### Live Windows Tk suites — STOP

Ran the ten requested modules in one batch:

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'; py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_v15_track4_live_tk tests.test_v15_track5_live_tk tests.test_stab_w2_01_t03_all_script_highlight tests.test_v15_s11d_import_ux_productivity tests.test_v15_s10_all_script_quick_edit tests.test_p3_s15_selection_drawer_open tests.test_pa02b_live_tk tests.test_s8a_dialog_grab_safety tests.test_stab_w0_02_teardown_lifecycle tests.test_sub02_subtitle_workspace_ui
```

Result: **74 tests; 2 failures; 0 errors; 1 skipped** (359.270s). Captured log: `%TEMP%\misora-v152-live-tk-resume.log`.

Complete failure tracebacks:

```text
FAIL: test_workspace_drop_choices_and_replace_undo (tests.test_v15_track4_live_tk.Track4LiveTk.test_workspace_drop_choices_and_replace_undo)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor\tests\test_v15_track4_live_tk.py", line 190, in test_workspace_drop_choices_and_replace_undo
    self.assertTrue(app._is_point_in_editor_workspace(center(app.v_paned)))
AssertionError: False is not true

FAIL: test_aud13_shift_click_checkbox_then_shift_down_uses_selection_cursor (tests.test_v15_track5_live_tk.Track5LiveTk.test_aud13_shift_click_checkbox_then_shift_down_uses_selection_cursor)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor\tests\test_v15_track5_live_tk.py", line 250, in test_aud13_shift_click_checkbox_then_shift_down_uses_selection_cursor
    self.assertEqual(app._selected_boxes, {3, 4})
AssertionError: Items in the first set but not the second:
0
1
2
5

----------------------------------------------------------------------
Ran 74 tests in 359.270s

FAILED (failures=2, skipped=1)
```

Read-only triage classified the first failure as a likely production regression in `misora.py::_is_point_in_editor_workspace`: the normal `v_paned` center coordinate is rejected because the new `saw_v_paned` ancestry requirement is too strict for the actual Tk hit result. The exact hit widget chain was not captured, so this remains a likely diagnosis rather than a proven root cause. This is a genuine-logic gate failure under the task’s mismatch rule; stop conditional source delivery.

The second failure is an added test expectation beyond the approved AUD-13 behavior. The test focuses card 3 and expects a new `{3,4}` selection without re-anchoring or clearing the existing selection. `focus_force()` does not move the logical pointer or clear `_selected_boxes`; the implementation preserves selected items outside the shift range. Triage recommends removing that extra assertion or specifying the scenario separately. No changes were made after the failed batch.

Post-run state: `POST_PYC=106` (delta 0); `git ls-files '*.pyc'` returned 0. No `.pyc` files were deleted.

### Delivery status

N-4 index generation/check, source commits, merge, push to `origin main`, and Hosted GitHub Actions on the pushed source HEAD were **NOT RUN**. No Misora source commit, branch creation, merge, or push was made. Resume only after the workspace hit-test production failure is repaired and the out-of-contract test expectation is corrected, then rerun the full prescribed sequence from the pinned baseline.
