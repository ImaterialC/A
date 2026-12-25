# Misora v1.5.0 Release Cut verification

Date 2026-12-25. Local verification PASS. Release merged and pushed. Hosted CI FAIL. Annotated tag BLOCKED.

## Baseline and environment

Windows, Python 3.12.10 via py -3.12, PYTHONDONTWRITEBYTECODE=1. Base main df257c4b5a0428217350f0a51ac72e7dee449239. Exact 21 modified allowlisted files, 0 untracked. The earlier failed live gate was superseded by this rerun after repairs.

## Gate results

| Step | Status | Evidence |
|---|---|---|
| 1 | PASS | main at expected base, 21 modified, 0 untracked |
| 2 | PASS | PRE_PYC 106, tracked .pyc 0 |
| 3 | PASS | RULE22 PASS |
| 4 | PASS | 234 tracked Python files compiled in memory |
| 5 | PASS | misora, get, mtl, splash and widgets all 1.5.0 |
| 6 | PASS | AGENTS.md 5125/6144 bytes; PROJECT_STATE.md 6947/15360 before summary, 7002 after; no icon diff |
| 7 | PASS | 43 suites, 463 tests, 461 pass, 2 skip, 0 fail, 0 error, 46.943 s |
| 8 | PASS | 9 suites, 62 tests, 62 pass, 0 skip, 0 fail, 0 error, 509.523 s |
| 9 | PASS | POST_PYC 106 equals PRE_PYC 106 |
| 10 | PASS | Updated three verification summary lines, caps confirmed |
| 11 | PASS | Created release/v1.5.0 |
| 12 | PASS | Commit 1 95b6e5cac91bcb224147b4e7682fd438296bfcb3, 21 files |
| 13 | PASS | N-4 generated and CHECK PASS |
| 14 | PASS | Commit 2 2faabfbd58fdea8c5c8491d9317be725f987bdd8, index only |
| 15 | PASS | --no-ff merge b8ee10c850d4c495176efc5db2e2dc3dfac918c8 |
| 16 | PASS | Post-merge N-4 CHECK PASS |
| 17 | PASS | Pushed main to origin |
| 18 | PASS | Clean tree, main equals origin/main, POST_PYC 106, merged local release branch deleted; ignored bytecode untouched |
| 19 | FAIL | Ubuntu headless Step D failed; Windows and AI slices passed |
| Tag | BLOCKED | No local or remote v1.5.0 tag; no tag created or pushed |

## Commands

All Python invocations used py -3.12 -B -W error::SyntaxWarning.

~~~powershell
git status -sb
git rev-parse HEAD
git ls-files '*.pyc'
py -3.12 -B -W error::SyntaxWarning -c "from pathlib import Path; print('PRE_PYC:', len(list(Path('.').rglob('*.pyc'))))"
py -3.12 -B -W error::SyntaxWarning -c "import sys, core; assert 'tkinter' not in sys.modules and 'UnityPy' not in sys.modules; print('RULE22 PASS')"
~~~

Step A extracted the exact Python heredoc under Step A in .github/workflows/ci-headless.yml, removed YAML indentation and piped it to py -3.12 -B -W error::SyntaxWarning -.

~~~powershell
py -3.12 -B -W error::SyntaxWarning -c "import misora, core.mtl_engine as mtl, assets.splash as sp, ui.widgets as w; vals = {'misora': misora.__version__, 'get': misora._get_app_version(), 'mtl': mtl.APP_VERSION, 'splash': sp._VERSION, 'widgets': w.__version__}; assert all(v == '1.5.0' for v in vals.values()), vals; print('VERSION PARITY PASS:', vals)"
Get-Item AGENTS.md,PROJECT_STATE.md | Select-Object Name,Length
git diff --name-only HEAD -- assets/icons
$workflow = Get-Content .github/workflows/ci-headless.yml -Raw
$suites = [regex]::Matches(($workflow -split 'Step D — verified headless unittest suites')[1], '(?m)^\s+(tests\.test_\w+)\s*\\?\s*$') | ForEach-Object { $_.Groups[1].Value }
if ($suites.Count -ne 43) { throw "Expected 43 suites, got $($suites.Count)" }
py -3.12 -B -W error::SyntaxWarning -m unittest -v @suites
py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_v15_s01_stability_remediation tests.test_v15_s05_speaker_console_about tests.test_v15_s08_release_gate_stress tests.test_v15_s11b_scanner_save_preview tests.test_v15_s11d_import_ux_productivity tests.test_v15_s11e_polish_splash_menu_tooltips tests.test_v15_track5_live_tk tests.test_phase4_import_export_preview tests.test_p3_s02_hygiene
py -3.12 -B -W error::SyntaxWarning -c "from pathlib import Path; print('POST_PYC:', len(list(Path('.').rglob('*.pyc'))))"
git checkout -b release/v1.5.0
git commit -m "release(v1.5.0): promote version to 1.5.0, supersede DEC-01A with DEC-30, sync docs, harden logger close"
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
git commit -m "chore(docs): regenerate N-4 symbol index for v1.5.0"
git checkout main
git merge --no-ff release/v1.5.0 -m "Merge release/v1.5.0 public desktop release"
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
git push origin main
git status -sb
git rev-parse main origin/main
git branch -d release/v1.5.0
~~~

Commit 1 staged only the 21 allowlisted files. Commit 2 staged only docs/architecture/MISORA_SYMBOL_INDEX.md. N-4 indexed source revision 95b6e5ca. No ZIP/EXE binaries were created.

## Hosted CI

[Pure-Python Headless CI](https://github.com/ImaterialC/Misora-Editor/actions/runs/51816502690) on merge b8ee10c850d4c495176efc5db2e2dc3dfac918c8. Windows Python 3.12 PASS, 461 pass / 2 skip / 0 fail / 0 error. Ubuntu Python 3.12 FAIL, 455 pass / 7 skip / 0 fail / 1 error, 463 tests. [Ubuntu job](https://github.com/ImaterialC/Misora-Editor/actions/runs/51816502690/job/160193340623) failed Step D in test_setup_wizard_gating_matrix_and_path_validation. The traceback reached core/setup_wizard.py _discover_glossary_v4_dir and raised PermissionError: [Errno 13] Permission denied: '/tmp/snap-private-tmp/manifest.json'.

[Publish AI Code Slices Mirror](https://github.com/ImaterialC/Misora-Editor/actions/runs/51816503448) PASS. Tag creation and push were withheld because the required Ubuntu job failed. Final main and origin/main b8ee10c850d4c495176efc5db2e2dc3dfac918c8.

## Evidence logs

Local logs remain in %TEMP%\misora-v150-release-cut-20261225\step-d-headless.log and live-tk.log.

## Unclosed manual QA

MANUAL_QA.md remains open for Track 5 native 125% title bars, scrollbars and card palettes, Track 4 native DPI and Explorer drops, Desktop Glossary v4 native DPI, Issue #46 native DPI, PA-05a native DPI and NTFS symlink, T-08b M-1/M-2, T-16 reproduction, legacy Ribbon Cut and Paste Box, S11c Undo, S11d Q-08 and Q-11, Import from XUAT, Q-04.1.2/1.3 confirmation, and SUB-02 live client playback. No manual sign-off was inferred.

## Next action

Address the Ubuntu permission error in setup-wizard discovery or its test environment under a separate authorized change. Require a green exact-head hosted run before tagging. No release tag was created.

## Green closeout — setup discovery fix and v1.5.0 tag

The Ubuntu permission error recorded above was resolved by skipping unreadable directory and manifest probes during Glossary v4 discovery. The regression test verifies that a denied manifest probe does not prevent discovery of a valid sibling.

- Baseline main b8ee10c850d4c495176efc5db2e2dc3dfac918c8. PRE_PYC 106, tracked .pyc 0.
- Step A 234 tracked Python files PASS, Rule 22 PASS. Exact 43-suite Step D 462 PASS / 2 SKIP / 0 FAIL / 0 ERROR (464 tests, 55.133 s). POST_PYC 106, tracked .pyc 0, icons unchanged.
- Commit 1 e6c6a5a5fbc14dfb3c83f35ca694fa1d48c98114 — setup discovery guard and one regression test.
- N-4 generated and CHECK PASS. Commit 2 bc064248a3daf9fddd31206830be6dfd473ef36f — index only. Pushed main and post-push CHECK PASS. Bytecode remained 106.
- [Pure-Python Headless CI](https://github.com/ImaterialC/Misora-Editor/actions/runs/51831022508) passed on this exact HEAD. Windows 462 PASS / 2 SKIP, Ubuntu 457 PASS / 7 SKIP, both 0 FAIL / 0 ERROR. Both compiled 234 files and passed N-4.
- [Publish AI Code Slices Mirror](https://github.com/ImaterialC/Misora-Editor/actions/runs/51831023234) passed on the same HEAD.
- Annotated tag v1.5.0 created and pushed. Tag object 13151169044bbbb08462b4577bcc2cefdd48c9f3, peeled target bc064248a3daf9fddd31206830be6dfd473ef36f. git ls-remote verified both remote refs.

Commands used for delivery included git commit with the requested messages, py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py and --check, git push origin main, git tag -a v1.5.0 -m "Misora: Story Editor v1.5.0", and git push origin v1.5.0. The local Step D log is in %TEMP%\misora-v150-setup-discovery-step-d.log. Manual QA remains open as listed above.
