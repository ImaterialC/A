# Skill Detail and Regex Capacity: PR and CI Verification

Date: 2026-12-31

## Outcome

The requested PR flow could not be completed. On resuming the task, `D:\Eris` was at `7e2684576ca9889ceab4d0cb294455c782e44036` on `main`, with `origin/main` at the same SHA. The commit is a direct child of the pinned base `3df2bab5c5b772612a75a712a82b2f3b1f62cadd` and contains the complete skill-detail and regex-capacity diff (31 files). No feature branch or matching PR exists. Because the feature is already on `main`, no feature branch was pushed and no PR URL is available; no merge was performed by this task.

## Local verification

| Gate | Result | Evidence |
| --- | --- | --- |
| Python compiler | PASS | `python -B -X utf8 -m pytest tests -q -p no:cacheprovider --tb=short` from `D:\Eris\compiler`: 46 passed, 1 skipped. |
| Optional `f365642` English corpus | SKIPPED | `C:\[Gacha]\PriconneRe-TL` was at the requested commit but had 211 working-tree changes, so it was not a clean checkout and was left untouched. |
| Runtime CMake configure | PASS | Debug configure with `-DERIS_BUILD_TESTS=ON` completed using Visual Studio 2022. |
| Runtime host build / CTest | FAIL / NOT RUN | Build stopped at MSVC `D8021: invalid numeric argument '/Wextra'` in `eris_core.vcxproj`; the unconditional GNU warning option is also present in the pinned base CMake file. CTest did not run. |
| Local JVM tests | DEFERRED_TO_CI | `gradle` was not installed on PATH. |
| `git diff --check` | PASS before the repo state changed | No whitespace errors were reported for the original uncommitted diff. The current Eris worktree is clean at the new commit. |

## Hosted CI on the observed SHA

The only workflow run returned for `7e2684576ca9889ceab4d0cb294455c782e44036` was [Patcher CI](https://github.com/ImaterialC/Eris/actions/runs/53003310694), triggered by a push to `main`, and it completed successfully. This was not a PR-head run.

| Requested coverage | Result | Hosted evidence |
| --- | --- | --- |
| Pack CI | NOT RUN as a separate workflow | Patcher CI's [3-Way Pack Contract](https://github.com/ImaterialC/Eris/actions/runs/53003310694/job/164115408949) job passed. |
| Runtime CI (ASan/UBSan, ARM64 and x86_64 NDK) | NOT RUN as a separate workflow | Patcher CI's [Runtime Host Core Tests](https://github.com/ImaterialC/Eris/actions/runs/53003310694/job/164114674356) and [ARM64 NDK build](https://github.com/ImaterialC/Eris/actions/runs/53003310694/job/164114674145) passed. No ASan/UBSan or x86_64 result was present. |
| Patcher CI | PASS | [Workflow run](https://github.com/ImaterialC/Eris/actions/runs/53003310694). Its [JVM Core, Game Bridge & Path 1 CLI](https://github.com/ImaterialC/Eris/actions/runs/53003310694/job/164114674045) job passed. |

## MuMu #0 QA artifacts and gate

The Patcher CI run had nine unexpired artifacts, including `liberis-arm64-v8a`, `eris-android-app-debug`, `eris-android-app-agpl-free-debug`, `eris-android-app-release-signed`, and `eris-patcher-cli`. They are available from the [Actions run](https://github.com/ImaterialC/Eris/actions/runs/53003310694). This establishes artifact availability only; live MuMu #0 verification was not performed and remains a required gate before any merge.

The same run included a successful release-named job, but the GitHub releases API still listed `pack-en-latest` and `nightly` as the newest releases (both published 2026-12-29); no release for the observed SHA was listed.

## Disposition

The pinned-base feature-branch/PR process and PR-head CI gates remain unverified because the feature commit is already present on `main`. The local MSVC host build also remains blocked by `/Wextra`. No further Eris changes were made after discovering the changed branch state. Preserve this report as the verification record; do not treat the main-push CI results as completion of the requested PR gates.
