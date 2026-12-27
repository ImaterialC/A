# M-08B Converter Atlas UI Verification Report

**Verdict:** PASS — merged
**Verified:** 2026-12-28
**Baseline:** `origin/main` `0ab21fde9f8616cd544ae3841bebe92522453e3d` (`v1.0.149`)
**Feature commit:** `28b2aa8aedb878588bb2304d5d6cf1ed4b909bc9`
**Pull request:** [ImaterialC/Kyouka-Asset-Explorer-Beta#206](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/206)
**Merge commit / verified `main` head:** `f423619fe8f9991e23f5ee60c198223f91878c52`

## Local verification

- Focused suites: 120 tests passed.
- Full suite: 1,161 tests run, 29 skipped, 0 failures, with `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`.
- UnityPy import, `compileall`, GUI and visual-asset imports passed.
- Native Windows Tk full-app smoke passed at 980x680 and Tk scaling 2.0. Offline Files and Atlas were verified; Atlas Slice, Compare and Rebuild each kept Run visible. Busy-state locking, long paths, cancellation signaling and disposal were exercised. The 956x331 shell simulation verified scrolling and pinned Run behavior.
- Disposable copy of `AtlasCommon.json` / `AtlasCommon.png`: partial rebuild of `common_broadcast_banner` returned `pages=1, replaced=1, supplied_unchanged=0, omitted=627`. GUI and CLI counts matched and decoded RGBA output pixels were identical. Original files remained unchanged:
  - `AtlasCommon.json`: `5d8a0c9b09f2275d36ec03317ae853555b3b5e69ea482d52b3584e040e861272`
  - `AtlasCommon.png`: `c63adfefcba47ec52334e45591ebffaa65f8e5308efb7b74e7edf5234b0d197e`
- Ruff reported zero added findings versus the baseline and zero `F401`, `F821`, or `F841`; 44 existing findings remained versus 49 at baseline. G-09 AST scan found zero added violations across `src/ui/*.py` and zero in `src/ui/atlas_tab.py`. Added-line and new-file raw Japanese scan found zero.
- Forbidden out-of-scope source files were unchanged. The separate `D:\Kyouka-Asset-Explorer-Beta` checkout was not modified.

## Hosted verification

All required checks passed on feature head `28b2aa8aedb878588bb2304d5d6cf1ed4b909bc9`:

- `Validate (windows-latest)` — pass
- `Validate (ubuntu-latest)` — pass
- `publish / publish` — pass

After squash merge, `Python quality checks` and `Publish AI Code Slices Mirror` also passed on `main` head `f423619fe8f9991e23f5ee60c198223f91878c52`.

An additional `pull_request`-event `publish / publish` run ([52148087637](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52148087637)) started at 17:52:48Z, three seconds after the PR merged, and failed at `Publish or tear down AI slices`. Its exact error was `GITHUB_REF does not match the validated pull request number.` The earlier pre-merge PR publish run passed on the feature head, and the post-merge `push` publish run passed on the merged `main` head. This later event-specific failure is disclosed separately; no rerun was performed.
