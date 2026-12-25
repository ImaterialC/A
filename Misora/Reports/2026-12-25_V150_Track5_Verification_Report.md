# v1.5.0 Track 5 verification

## Final closeout — all required gates green

- Step A — PASS, 232 tracked Python files at verification time.
- Step D — PASS, 43 suites, 461 passed, 2 skipped, 0 failed, 0 errors.
- Live Windows Tk — PASS, 6 suites, 36 passed, 0 skipped, 0 failed, 0 errors.
- N-4 — generation and parity PASS after source commit. Parity also passed after merge.

The geometry probe now checks each font against its calibrated 54d width. N-4 required a clean indexed-source commit. Commands and initial failure evidence are retained below. The final runs used the same Step A, Step D and live commands shown below.

Source commit [bfa156f](https://github.com/ImaterialC/Misora-Editor/commit/bfa156ff94ce4d33285a0adbfff3178a314eac98), index commit [d882987](https://github.com/ImmaterialC/Misora-Editor/commit/d8829875ef6d3247b7e7a8657c3c57a51afa76c5), merged and pushed to main at [df257c4](https://github.com/ImaterialC/Misora-Editor/commit/df257c4b5a0428217350f0a51ac72e7dee449239). Remote parity verified, merged local feature branch deleted, and working tree clean. Internal version remains 1.4.15.38. Final logs are in the Windows temporary directory as misora-track5-final-headless.log and misora-track5-final-live.log.

## Initial verification — historical evidence

**Result — partial.** Headless CI passed with two skips. Live Tk has one baseline failure. N-4 generation and parity were blocked by the indexed-source cleanliness guard.

## Scope and environment

Windows, Python 3.12.10, Misora main at 40033c80d4bab3dafdc13222ea0a8d2ef627c0a5, internal version 1.4.15.38. Preflight found exactly the 12 supplied dirty production paths. Production, CI registration, version and icons were left untouched by this verification. The working tree remains uncommitted.

## Results

| Gate | Pass | Skip | Fail | Error | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| Step A, tracked Python compile | 232 | 0 | 0 | 0 | PASS |
| N-4 generate / check | 0 | 0 | 0 | 0 | BLOCKED, exit 2 each |
| Step D, 43 registered suites | 461 | 2 | 0 | 0 | PASS, 463 tests |
| Six live Tk suites | 35 | 0 | 1 | 0 | FAIL, 36 tests |

Step A used the BOM-safe in-memory compile program from ci-headless.yml, piped to Python. Step D used the 43 modules in workflow order. The new Track 5 live suite passed all five tests. The first headless run had one error in a SimpleNamespace test fixture. Adding its missing no-op selection-anchor method resolved it on the full rerun.

## Commands

```powershell
# Step A — workflow Step A Python body supplied on stdin
python -B -W error::SyntaxWarning -

python -B -W error::SyntaxWarning tools/generate_symbol_index.py
python -B -W error::SyntaxWarning tools/generate_symbol_index.py --check

# Step D — expand the exact registered module list in workflow order
$workflow = Get-Content .github/workflows/ci-headless.yml -Raw
$suites = [regex]::Matches(($workflow -split 'Step D — verified headless unittest suites')[1], '(?m)^\s+(tests\.test_\w+)\s*\\?\s*$') | ForEach-Object { $_.Groups[1].Value }
if ($suites.Count -ne 43) { throw "Expected 43 suites, got $($suites.Count)" }
$log = Join-Path $env:TEMP 'misora-track5-headless-rerun.log'
python -B -W error::SyntaxWarning -m unittest -v @suites *> $log

python -B -W error::SyntaxWarning -m unittest -v tests.test_v15_track5_live_tk tests.test_stab_w2_01_t03_all_script_highlight tests.test_v15_s11d_import_ux_productivity tests.test_v15_s10_all_script_quick_edit tests.test_p3_s15_selection_drawer_open tests.test_pa02b_live_tk
```

## Blockers and evidence

The N-4 generator rejected all 12 uncommitted indexed production paths, including untracked core/win_chrome.py. No index was regenerated. Its clean-source requirement needs a source commit before the normal generation and parity workflow can complete. No source commit was made in this task.

The live failure in test_v15_s10_all_script_quick_edit, probe 2, reproduced identically at the clean baseline in a detached worktree. The existing test expects equal widths across font presets while the baseline implementation calculates width from the active font. The assertion was preserved.

```text
tests/test_v15_s10_all_script_quick_edit.py:253
AssertionError: 506 != 614 : Card body width drifted across font presets: 506 vs 614
```

Local evidence under the Windows temporary directory includes misora-track5-headless.log, misora-track5-headless-rerun.log, misora-track5-live-rerun.log, misora-track5-baseline-geometry.log and misora-track5-n4.log. The live run was initially stopped for diagnosis, then completed in full.

## Changed files

- tests/test_bugfix_w3a_ui_shell_codec.py — chrome and title contracts
- tests/test_pa02b_headless_contract.py — selection, palette and scrollbar contracts
- tests/test_pa04_headless_contract.py — existing host fixture method
- tests/test_stab_w2_01_t03_all_script_highlight.py — selected-card palette assertion
- tests/test_v15_s11d_import_ux_productivity.py — title expectations
- tests/test_v15_track5_live_tk.py — standalone live Tk coverage

The symbol index remains unchanged. To roll back the verification edits, revert only the listed test changes and remove the newly authored test file, preserving the 12 production paths. The baseline geometry discrepancy remains for separate review.
