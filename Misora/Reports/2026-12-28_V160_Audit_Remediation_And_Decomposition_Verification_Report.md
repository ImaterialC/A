# v1.6.0 Checkpoint 3 — PASSED & MERGED (`v1.6.0`)

## Final verification · 2026-12-28

[PR #81](https://github.com/ImaterialC/Misora-Editor/pull/81) merged into main. Verified GitHub merge SHA and fetched `origin/main` at `56a836181a42d3d1b2bb2f7ecb017508a12494a0`. Its second parent is the exact tested head `3bd9a0fde53907d7763b6c42da9f3f03c0f6fa09`.

All three head checks reconfirmed green before merge — [Ubuntu](https://github.com/ImaterialC/Misora-Editor/actions/runs/52189409326/job/161385334183), [Windows](https://github.com/ImaterialC/Misora-Editor/actions/runs/52189409326/job/161385334372), [publish / publish](https://github.com/ImaterialC/Misora-Editor/actions/runs/52189409676/job/161385334874). Prior same-head local gate retained — 46 suites, 620 tests (614 passed, 6 skipped, 0 failures/errors), N-4 `CHECK PASS`, Step E 0 .pyc.

Fresh Windows Python 3.12.10 processes on the clean release tree with `PYTHONDONTWRITEBYTECODE=1`. Each exited 0 with zero skips, failures or errors. Recursive .pyc counts before, between and after were 0.

- `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_pa02b_live_tk` passed 7/7 in 42.938 s.
- `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_v15_track5_live_tk` passed 8/8 in 45.474 s.

The earlier seven-suite single-process ribbon width and Shift-selection failures are consistent with Windows Tk layout/focus interference. Neither reproduced alone. These runs cannot establish a sole cause. Only the CI workflow and LipSync IO test changed since `9fe1642b`.

Verified ancestry before cleanup. Removed `D:\Misora-Editor-v160` and verified the directory is absent. No checkpoint/v160-* worktree was registered. GitHub had already removed the remote release branch. Removed the local tracking ref and local release/v160-audit-remediation branch after checking its SHA against merged history. The primary checkout remained untouched on main at d9715499. Rollback would require reverting the merge against parent 1 through review.

## Historical gate records

Earlier statuses below are superseded by the final verification.

**Date:** 2026-12-28  
**Candidate:** `ImaterialC/Misora-Editor` branch `release/v160-audit-remediation` at `946ee139f69d4f84bc7ec3feca13f4f4b8b921e1`  
**Status:** BLOCKED — production-logic defect reproduced; no PR, Hosted CI run, merge, or cleanup performed.

## Blocking finding

The approved Batch A contract requires a malformed/non-object `.local/kyouka_inventory.json` cache to raise `ValueError` so inventory recovery can proceed. In the checked-out source, `core/story_config.py::_load_kyouka_inventory` calls `data.get(...)` at line 622 without validating that `data` is a dictionary. Passing a JSON list raises `AttributeError` instead of the planned `ValueError`. This is a production-logic issue in `core/`; no production code was changed. The required Smart Agent escalation could not be performed because no Smart Agent invocation tool is exposed in this session.

Reproduction command (Windows, Python 3.12):

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'; py -3.12 -B -W error::SyntaxWarning -c "from pathlib import Path; from core.story_config import _load_kyouka_inventory, ADV; _load_kyouka_inventory(Path('.'), Path('.'), ADV, data=[])"
```

Exact traceback:

```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "D:\Misora-Editor-v160\core\story_config.py", line 622, in _load_kyouka_inventory
    if data.get("cdn_root") != str(cdn_root.resolve()):
       ^^^^^^^^
AttributeError: 'list' object has no attribute 'get'
```

## Verification completed before the blocker

- Checkout precheck: repository root `D:/Misora-Editor-v160`; branch and HEAD match the requested candidate; working tree was clean before gate edits; `__version__ == "1.6.0"`; `Audit_2026-12-27/` absent.
- AST scan: 60 `ui/**/*.py` files, zero module-scope `import misora`; `core/story_worker.py` has zero `core.*` imports.
- Fresh-process Rule 22 import check passed for `core`, `core.story_config`, `core.story_web`, `core.story_dispatch`, `core.story_launcher`, `core.story_workflow`, `core.story_worker`, `core.story_dashboard`, and `core.win32_process` (no `tkinter`, `UnityPy`, or `misora` imported).
- Targeted release-gate tests passed: 210 tests run, 1 skipped, 0 failures, 0 errors. Command:

```text
py -3.12 -B -W error::SyntaxWarning -m unittest -q tests.test_story_workflow_headless_contract tests.test_s9c_workspace_safety tests.test_stab_w2_02_t08a_geometry_win64 tests.test_pa03_headless_contract tests.test_mod_04_ui_dialogs_mtl_extract tests.test_mod_05_ui_dialogs_xuat_extract tests.test_mod_06_ui_mixins_chrome_extract tests.test_mod_07_ui_mixins_panels_extract tests.test_mod_08_ui_mixins_side_drawer_extract tests.test_mod_09_ui_mixins_speaker_autocomplete_extract tests.test_mod_10_ui_mixins_all_script_view_extract tests.test_mod_11_ui_mixins_shell_integration_extract tests.test_mod_12_ui_mixins_mtl_drawer_extract tests.test_mod_13_ui_mixins_search_replace_extract tests.test_pa02a_headless_contract tests.test_pa02b_headless_contract tests.test_pa05b_headless_contract tests.test_stab_w2_03_t08b1_narrow_reachability tests.test_p3_s11_mtl_threading
```

## Not run / preserved state

The complete 46-suite local gate, live Windows Tk suites, Ruff, N-4 generation/check, bytecode census, push, PR creation, Hosted CI, merge, and branch/worktree cleanup were not performed because the production defect blocks release. The local checkout retains uncommitted test-contract/source-inspection updates and CI registration changes for review; the candidate branch and all other worktrees were left in place.

## Resumed Checkpoint 3 gate — Hosted bytecode guard failure

**Candidate:** `release/v160-audit-remediation` at `9fe1642bd81793719cf95dd365569326883af7b4` (after Commit A `0c5a164139a7833b1350ca34c307e682b4b7b885` and index-only Commit B `9fe1642bd81793719cf95dd365569326883af7b4`). The Smart Agent cache validation fix is in `dce846194176a66d620ba944c36c7c766d0d5ce8`; the non-dict Kyouka inventory probe now raises `ValueError` as required.

**Status: BLOCKED — Hosted CI failed on both operating systems at Step E; no merge or cleanup was performed.** The PR head remained exactly `9fe1642bd81793719cf95dd365569326883af7b4` during the check run. The `publish / publish` check succeeded. Both Ubuntu and Windows passed Steps A–D, including all 46 suites (`620 tests`, `6 skipped`, no test failures), then failed the post-run bytecode assertion because the runners contained 30 `.pyc` files. The full local Steps A–E gate passed on Windows Python 3.12 with `PYTHONDONTWRITEBYTECODE=1`; the seven requested local safety/live-Tk suites passed `50/50`. The final local tree remains clean on the release branch. The CI workflow's test step does not set `PYTHONDONTWRITEBYTECODE`; subprocess bytecode creation is a likely explanation, not yet validated by a rerun.

- PR: https://github.com/ImaterialC/Misora-Editor/pull/81
- Hosted run: https://github.com/ImaterialC/Misora-Editor/actions/runs/52187713280
- Ubuntu job: https://github.com/ImaterialC/Misora-Editor/actions/runs/52187713280/job/161379891520
- Windows job: https://github.com/ImaterialC/Misora-Editor/actions/runs/52187713280/job/161379891207
- Publish check: https://github.com/ImaterialC/Misora-Editor/actions/runs/52187713669/job/161379892181

### Exact Hosted Step E tracebacks

Windows:

```text
Traceback (most recent call last):
  File "<stdin>", line 4, in <module>
AssertionError: Found 30 .pyc files: [WindowsPath('D:/a/Misora-Editor/Misora-Editor/core/__pycache__/adv_commands.cpython-312.pyc'), WindowsPath('D:/a/Misora-Editor/Misora-Editor/core/__pycache__/adv_edits.cpython-312.pyc'), WindowsPath('D:/a/Misora-Editor/Misora-Editor/core/__pycache__/bundle_io.cpython-312.pyc'), WindowsPath('D:/a/Misora-Editor/Misora-Editor/core/__pycache__/continuation_box.cpython-312.pyc'), WindowsPath('D:/a/Misora-Editor/Misora-Editor/core/__pycache__/font_manager.cpython-312.pyc'), WindowsPath('D:/a/Misora-Editor/Misora-Editor/core/__pycache__/lipsync_others.cpython-312.pyc'), WindowsPath('D:/a/Misora-Editor/Misora-Editor/core/__pycache__/logger.cpython-312.pyc'), WindowsPath('D:/a/Misora-Editor/Misora-Editor/core/__pycache__/monobehaviour_io.cpython-312.pyc'), WindowsPath('D:/a/Misora-Editor/Misora-Editor/core/__pycache__/mtl_engine.cpython-312.pyc'), WindowsPath('D:/a/Misora-Editor/Misora-Editor/core/__pycache__/ngui_tags.cpython-312.pyc')]
```

Ubuntu:

```text
Traceback (most recent call last):
  File "<stdin>", line 4, in <module>
AssertionError: Found 30 .pyc files: [PosixPath('/home/runner/work/Misora-Editor/Misora-Editor/core/__pycache__/undo_journal.cpython-312.pyc'), PosixPath('/home/runner/work/Misora-Editor/Misora-Editor/core/__pycache__/logger.cpython-312.pyc'), PosixPath('/home/runner/work/Misora-Editor/Misora-Editor/core/__pycache__/subtitle_doc.cpython-312.pyc'), PosixPath('/home/runner/work/Misora-Editor/Misora-Editor/core/__pycache__/workspace.cpython-312.pyc'), PosixPath('/home/runner/work/Misora-Editor/Misora-Editor/core/__pycache__/script_codec.cpython-312.pyc'), PosixPath('/home/runner/work/Misora-Editor/Misora-Editor/core/__pycache__/ruler_tiers.cpython-312.pyc'), PosixPath('/home/runner/work/Misora-Editor/Misora-Editor/core/__pycache__/search_engine.cpython-312.pyc'), PosixPath('/home/runner/work/Misora-Editor/Misora-Editor/core/__pycache__/font_manager.cpython-312.pyc'), PosixPath('/home/runner/work/Misora-Editor/Misora-Editor/core/__pycache__/subtitle_codec.cpython-312.pyc'), PosixPath('/home/runner/work/Misora-Editor/Misora-Editor/core/__pycache__/bundle_io.cpython-312.pyc')]
```

That status recorded the original Step E failure before the follow-up remediation below.
## Bytecode-leak remediation rerun — stopped before merge

**Candidate:** `release/v160-audit-remediation` at `3bd9a0fde53907d7763b6c42da9f3f03c0f6fa09`. This commit changes only `tests/test_lipsync_others_io.py` and `.github/workflows/ci-headless.yml`: the Rule 22 child interpreter now uses `-B`, and Step D sets `PYTHONDONTWRITEBYTECODE: "1"`. Exact commit: https://github.com/ImaterialC/Misora-Editor/commit/3bd9a0fde53907d7763b6c42da9f3f03c0f6fa09

**Local core gate (Windows / Python 3.12): PASSED.** With `PYTHONDONTWRITEBYTECODE` unset, `py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_lipsync_others_io` ran 27 tests (24 passed, 3 skipped), then found 0 `.pyc` files. With the variable set to `1`, Steps A–E passed: 271 tracked Python files compiled in memory; hygiene passed; N-4 `CHECK PASS`; all 46 registered suites ran 620 tests (614 passed, 6 skipped, 0 failures, 0 errors); Step E found 0 `.pyc` files. `git diff --check` passed.

**Supplemental live-Tk run: FAILED; merge stop condition reached.** The attempted command was `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_pa05a_live_tk tests.test_pa04_live_tk tests.test_pa03_live_tk tests.test_pa02b_live_tk tests.test_pa02a_live_tk tests.test_v15_track4_live_tk tests.test_v15_track5_live_tk`. It ran 39 tests: 36 passed, 1 skipped, 2 failed. The previously recorded seven-suite `50/50` result above is historical pre-change evidence and is not the result of this supplemental run.

Exact failures:

```text
FAIL: test_03_edit_ribbon_toggle_narrow_collapse_and_row_height_hierarchy (tests.test_pa02b_live_tk.TestPA02bLiveTk.test_03_edit_ribbon_toggle_narrow_collapse_and_row_height_hierarchy)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor-v160\tests\test_pa02b_live_tk.py", line 455, in test_03_edit_ribbon_toggle_narrow_collapse_and_row_height_hierarchy
    self.assertGreaterEqual(app.btn_dual_view.winfo_width(), app.btn_dual_view.winfo_reqwidth())
AssertionError: 19 not greater than or equal to 61

======================================================================
FAIL: test_aud13_shift_click_checkbox_then_shift_down_uses_selection_cursor (tests.test_v15_track5_live_tk.Track5LiveTk.test_aud13_shift_click_checkbox_then_shift_down_uses_selection_cursor)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor-v160\tests\test_v15_track5_live_tk.py", line 240, in test_aud13_shift_click_checkbox_then_shift_down_uses_selection_cursor
    self.assertEqual((self.pointer(), app._selected_boxes), (0, {0, 1, 2}))
AssertionError: Tuples differ: (0, set()) != (0, {0, 1, 2})

First differing element 1:
set()
{0, 1, 2}

- (0, set())
+ (0, {0, 1, 2})
```

**Hosted CI on exact head `3bd9a0fde53907d7763b6c42da9f3f03c0f6fa09`: PASSED.** Ubuntu and Windows headless checks and `publish / publish` all completed successfully. Job URLs: [Ubuntu](https://github.com/ImaterialC/Misora-Editor/actions/runs/52189409326/job/161385334183), [Windows](https://github.com/ImaterialC/Misora-Editor/actions/runs/52189409326/job/161385334372), and [publish](https://github.com/ImaterialC/Misora-Editor/actions/runs/52189409676/job/161385334874).

Per the mismatch rule, PR #81 was not merged. No release worktree or branch was removed. `D:\Misora-Editor` was left untouched. The pushed release branch and temporary worktree remain available for follow-up; `origin/main` merge SHA and cleanup status are not applicable.
