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

