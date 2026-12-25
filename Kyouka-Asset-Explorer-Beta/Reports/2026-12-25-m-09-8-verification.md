# M-09.8 Verification Report

Date: 2026-12-25
Project: Kyouka-Asset-Explorer-Beta
Branch: `refactor/m-09-8-download-delta-ui`
Base: `71084b0f596d18374f8d96adcb91344a7c079084` (`v1.0.139`)
Verified source commit: `2ea61e67f7308abac6ee5327bb69bede6d38cfd5` (`v1.0.140`)
Verdict: PASS

## Prechecks

- Confirmed the requested worktree and branch, with HEAD at the specified base before verification.
- Confirmed the primary `D:\Kyouka-Asset-Explorer-Beta` checkout remained untouched.
- Confirmed the listed forbidden files had no changes.
- Kept unrelated pre-existing changes in `D:\A` out of the report commit.

## Focused verification

Command: `py -3.12 -m unittest -v tests.test_download_tab tests.test_delta_review_dialog tests.test_preset_capabilities_and_ui tests.test_scroll_helper tests.test_startup_probe tests.test_gui_settings_and_presets tests.test_download_handoff tests.test_delta_update tests.test_explorer_tab tests.test_completion_popup_and_tray tests.test_gui_localization`

Result: 214 tests passed; 0 failures and 0 errors.

Two test-harness adjustments were made during the single mechanical pass: focus the native dialog before dispatching Escape, and provide the mocked root expected by the extracted GUI scheduling path in a rootless fixture. Focused suites passed on rerun.

## Native Tk smoke

Executed against native Windows Tk. Set requested Tk scaling to 2.0; Tk reported an effective scaling of `1.99803343166` after OS scaling reconciliation. At a `980x680` window size, the DownloadTab action footer stayed inside the viewport.

- `DownloadTab`: checked preset tags and selection, `sync_scroll()` top reset, responsive footer wrapping, the `⚠️` danger tooltip on `btn_delete_preset`, and `dispose()`.
- `PreviewTab`: inserted 1,200 rows in batches of 200, then `clear()` cancelled stale pending batch callbacks.
- `DeltaReviewDialog`: exercised 270 targets, pagination, cross-field search, `tree.bbox(iid, '#1')`, toggling the first row with count and byte updates, full-set Select All and Select No, and Escape close. Escape closed the dialog without dispatching the selection callback.

No display-related skips.

## Static hygiene and quality gates

- Ruff: compared with the pinned base, 0 added findings. The current 52 findings are all pre-existing; all five new Python files have 0 Ruff findings. Removed two unused imports exposed by the extraction.
- Added-line / new-file raw Japanese scan: 0 matches. Edited documentation/source scan: 0 matches.
- `py -3.12 -c "import UnityPy; from src.config import HAS_UNITYPY; assert HAS_UNITYPY; print('UnityPy import OK')"`: passed.
- `py -3.12 -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py`: passed.
- `py -3.12 -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon"`: passed.
- Full suite: `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__ py -3.12 -m unittest discover -s tests -v` — 1,050 tests ran: 1,024 passed, 26 skipped, 0 failures/errors. Skips were environment-dependent optional fixtures/resources.
- `git diff --check`: passed.

## Version and documentation

Synchronized the version to `1.0.140` in `src/__init__.py`, `README.md`, and `LEDGER.md`; added the M-09.8 ledger entry and corrected the M-09.7 anchor slug. `docs/ledger/DELTA_AND_GUI.md` now records ownership and M-09.8 behavior for `DownloadTab`, `PreviewTab`, and `DeltaReviewDialog`.

## Delivery

The verified source commit was pushed to `origin/refactor/m-09-8-download-delta-ui`. No PR was opened and no merge was performed; PR creation, exact-head audit, and CI are for the Lead Web AI.

## CI Failure Triage & Resolution

Target: GitHub Actions run `51779457508`, job `160075252953` (`Validate (windows-latest)`), PR #195, head `2ea61e67f7308abac6ee5327bb69bede6d38cfd5`.

### Exact diagnostics

The requested command, `gh run view 51779457508 --repo ImaterialC/Kyouka-Asset-Explorer-Beta --job 160075252953 --log-failed`, could not retrieve the job log. Exact CLI response:

```text
To get started with GitHub CLI, please run:  gh auth login
Alternatively, populate the GH_TOKEN environment variable with an access token.
```

The unauthenticated fallback request to `GET /repos/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/jobs/160075252953/logs` returned HTTP `403 Forbidden`. The connected PR diagnostics route also reported: `The selected GitHub connection changed or is unavailable. Reopen Code Review.` No test name or CI traceback was available from these sources.

### Classification and outcome

Classification: **UNVERIFIED — CI log access blocker.** The actual job failure and root cause cannot be determined without its log; it cannot be safely classified as test-harness/Tk-runner fragility or as a production defect. No source or test files were changed, no verification gates were rerun, and the PR branch was not committed or pushed. Escalate to Smart Agent with authenticated access to the specified Actions job log before making a code change.

Outcome: **ESCALATE TO SMART**. The PR remains unmerged and at the supplied head as far as the local worktree check established.
