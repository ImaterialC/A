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

Executed the 43 suites pinned in `.github/workflows/ci-headless.yml` using:

```text
py -3.12 -B -W error::SyntaxWarning -m unittest -v [the workflow's exact 43 module arguments]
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

All five preferred foreground values fail on this background because the fallback is `#14141a` (reported ratio 4.478089453577214).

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

## Remaining work and conditional delivery state

- Live Windows Tk suites: **NOT RUN**.
- N-4 symbol-index regeneration and parity: **NOT RUN**.
- PRE/POST `.pyc` comparison: post-run count and tracked state have not yet been recorded; no cleanup was performed.
- Commits, merge to `main`, push to `origin main`, and Hosted GitHub Actions on an exact pushed HEAD: **NOT RUN**.
- Resume only after resolving the regex and contrast defects and repairing the two added fixtures. Re-run the full prescribed verification sequence from the pinned baseline/worktree state; this report does not claim a passing release.
