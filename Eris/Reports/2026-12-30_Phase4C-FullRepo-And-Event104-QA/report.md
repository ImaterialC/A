# Phase 4C full-repo and Event 104 QA

[PR #30](https://github.com/ImaterialC/Eris/pull/30) is open at candidate `d9a12f56da3f86d2afc98c131309906e71c8d9a8`. GitHub Actions blocked job startup. The merge and public `pack-en-latest` refresh remain gated on successful CI and MuMu #0 visual QA.

## Gate results

| Gate | Result | Evidence |
| --- | --- | --- |
| Local precheck | PASS | Head `e298c4925fff720453f77048a73430b7e0b66b42`, 50 modified and 18 untracked feature files, no `Archive/` or `Apk/` edits, and clean staged whitespace check. |
| Python pytest | PASS | Windows Python 3.12.10 and UnityPy 1.25.0. `PYTHONPATH=D:/Eris/compiler PYTHONDONTWRITEBYTECODE=1 python -m pytest -p no:cacheprovider -ra compiler scripts/ci` returned 32 passed in 5.96 s, including both tests in `test_phase4c.py`. |
| Commit, push, open PR | PASS | All 68 files committed and pushed. PR head matched the local commit and the feature worktree was clean. |
| Runtime CI | FAIL (job startup) | [PR run](https://github.com/ImaterialC/Eris/actions/runs/52784807504). Host ASan/UBSan CTest and both NDK targets remain unverified. |
| Pack CI | FAIL (job startup) | [PR run](https://github.com/ImaterialC/Eris/actions/runs/52784807486). Compiler CI and C++ contract parity remain unverified. |
| Patcher CI | FAIL (job startup) | [PR run](https://github.com/ImaterialC/Eris/actions/runs/52784807563). JVM, bridge DEX, runtime and APK acceptance remain unverified. |
| Candidate signed Patcher build | FAIL (job startup) | [Dispatch](https://github.com/ImaterialC/Eris/actions/runs/52784817561) used `publish_channel=none`. |
| Candidate full-repo pack build | FAIL (job startup) | [Dispatch](https://github.com/ImaterialC/Eris/actions/runs/52784817634) used `full_stories=true`, `skip_textures=false`, `publish_release=false`. Pack contents, index coverage, ZIP omission, build counts and artifact SHA-256 digests remain unverified. |
| MuMu #0 installation, config, repatch and atlas sync | UNVERIFIED | Candidate artifact gates failed. No device actions or config changes. |
| Quests full atlas coverage | UNVERIFIED | No candidate device run or screenshot. |
| Revival and Event 104 duplicate resolution | UNVERIFIED | No candidate device run, screenshots or texture diagnostics. |
| Tower of Luna EX and 779F Monster Details | UNVERIFIED | No candidate device run or screenshots for wrapping, bullets, recycled plates or rollback. |
| Crash buffer and config restoration | UNVERIFIED | No candidate device run or config edits. |
| Merge, clean main sync and public refresh | GATED | PR remains open and the Eris checkout remains on the clean feature branch. |

GitHub returned this annotation on Runtime and Pack checks and on jobs in the PR Patcher run and both candidate dispatches:

> The job was not started because recent account payments have failed or your spending limit needs to be increased. Please check the 'Billing & plans' section in your settings

Both candidate watches exited 1. The failure occurred before compilation or pack generation. The process-only GitHub CLI credential fallback was cleared on shell exit.

## Duplicate texture diagnostics

| Screen | Name | Scope | WxH | Chosen variant or rejection | Dist | Margin |
| --- | --- | --- | --- | --- | --- | --- |
| Revival / Event 104 | No observations | — | — | — | — | — |

No candidate `[Texture] dup` lines, remote fetch, hot-swap, AlphaSwap, UI regex, unit alias, or crash logs were collected. No screenshots or artifacts were available to attach.

Locked plans: [Opsi A](https://github.com/ImaterialC/A/commit/2ad97187fe589dd52a51b8ef741ebdf155074987), [full-repo textures and modules](https://github.com/ImaterialC/A/commit/3868493153ed51200120fbf5bb99fdf044fb053c).
