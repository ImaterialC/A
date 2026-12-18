# Quria Serif Part 1 final acceptance

Date: 2026-12-18  
Assignment: [final acceptance check](https://github.com/ImaterialC/A/blob/e39ad2d4dc12477f5181578a519a2bcec8fe9a2a/Quria/Comms/2026-12-18-serif-part-1-final-acceptance.md)

## Verdicts

- **Final code regression: FAIL.** The assigned full suite found a remaining hash-suffixed Serif collision case; details below. No source or test files were changed during acceptance.
- **Actual deployment coverage: UNAVAILABLE.** Per the assignment's stop condition, the deployment scan was not run after pytest failed. A bounded existence check found the configured `C:/[Gacha]/PriconneRe-TL/src/BepInEx/Translation/en/Other/Alpha/Serif` directory, but the expected `C:/[Gacha]/PriconneRe-TL/src/BepInEx/plugins/AlphaSwap` directory was absent. No AlphaSwap DLL hash, ExtraFolders roots, collision count, effective installed language, or complete deployment-root coverage was verified.

## Baseline and preservation

- Quria branch: `codex/name-calibration-experiment`; HEAD: `f3ec447bce2c2afa12ab091a9901b9e207274fd1`, equal to fetched `origin/main`; version: `0.1.6`.
- Pre-run and post-run `git status --short` each reported **1,673 entries**, with the same branch, leading modified/deleted `_work/quria_serif` examples, and trailing untracked calibration files. Existing dirty and untracked work was preserved.
- The local tree differs materially from prior acceptance evidence: it includes uncommitted calibration source/test work and broad Serif changes. Relative to HEAD, `src/quria/core/validator.py` has 110 additions/8 deletions and `tests/test_serif_module.py` has 126 additions/6 deletions. The suite collected 97 tests here; prior evidence was from a different tree.
- SHA-256: `src/quria/core/validator.py` = `5036424079026E98802E7BDFE2CDE5591496AA20AF8B83392D79A67DC54F458C`; `tests/test_serif_module.py` = `E97D557D0654D1A3B440125D806BE4DF97F26EC4F05ED6E73248B20D178652D4`.

## Full test run

Command: with `QT_QPA_PLATFORM=offscreen` and `PYTHONPATH=src`, `python -m pytest -v`  
Environment: Python 3.12.10, pytest 9.2.0  
Result: **exit 1; 97 passed, 1 failed, 49 subtests passed**.

Failure: `tests/test_serif_module.py::TestSerifModule::test_zero_duplicate_validation_consistent_with_alphaswap_scope`, subtest for `Re_Image/Pecorine/chara_serif_105801_03 [deadbeef].png`. At line 395, `assertRaisesRegex(RuntimeError, "Duplicate active texture filenames detected")` failed because no `RuntimeError` was raised. The dedicated `test_serif_alphaswap_keys_match_ordinal_recursive_loader_scope` regression test passed. No retry or corrective edit was made, as instructed.

## Coverage limits and next gate

The deployment scan, including exact collision enumeration, remains unverified because the assignment directs stopping after a failed full suite. GitHub CLI authentication and hosted CI were not repeated, as directed. No migration, promotion, rendering, configuration changes, source publication, PR, or version change was performed.

[HANDOFF: BLOCKED]
- Changes: Acceptance-only review and one full pytest run; no source/test edits.
- Test Focus: Rejection of hash-suffixed aliases in the exact AlphaSwap Serif collision scope.
- Remaining Chores: Resolve the failing regression in a separately authorized task, rerun acceptance, then perform the bounded deployment scan.
- Report: https://github.com/ImaterialC/A/blob/main/Quria/Reports/2026-12-18-serif-part-1-final-acceptance.md