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

### Smart Agent CI Log Retrieval & Root-Cause Classification (Resolved)

Retrieved the full `Run unit tests` log for `Validate (windows-latest)` (run `51779457508`, job `160075252953`, head `2ea61e67f7308abac6ee5327bb69bede6d38cfd5`). `Validate (ubuntu-latest)` (job `160075253249`) passed completely.

- **Result on `windows-latest`:** `Ran 1050 tests in 165.424s — FAILED (failures=1, skipped=26)`.
- **All M-09.8 tests passed** (`test_download_tab`, `test_delta_review_dialog`, `test_preset_capabilities_and_ui`, `test_scroll_helper`, `test_startup_probe`, `test_gui_settings_and_presets`, `test_download_handoff`, `test_delta_update`, `test_explorer_tab`, `test_completion_popup_and_tray`, `test_gui_localization`).
- **Sole failing test (unrelated to M-09.8):**
  `test_download_and_install_serializes_processes_and_keeps_db_metadata_paired (test_db_updater.DatabaseUpdaterTests.test_download_and_install_serializes_processes_and_keeps_db_metadata_paired)`

```text
Process SpawnProcess-7:
Traceback (most recent call last):
  File "...\tests\test_db_updater.py", line 177, in _master_db_download_process
    updater.download_and_install(remote=remote)
  File "...\src\db_updater.py", line 1475, in download_and_install
    return self._download_and_install_locked(...)
  File "...\src\db_updater.py", line 1546, in _download_and_install_locked
    raise DatabaseUpdateError(
src.db_updater.DatabaseUpdateError: Downloaded master.db failed validation: SQLite validation failed: invalid uri authority: %3F
```

- **Root cause:** Pre-existing intermittent Windows-only bug in `src/db_updater.py:569` (`DatabaseUpdater.validate_database_file`), untouched by PR #195:
  ```python
  uri_path = quote(db_path.resolve().as_posix(), safe="/:")
  conn = sqlite3.connect(f"file:{uri_path}?mode=ro", uri=True)
  ```
  When `Path.resolve()` on Windows retains an extended-length prefix (`\\?\C:\...`), `.as_posix()` produces `//?/C:/...`, `quote(..., safe="/:")` encodes `?` to `%3F` (`//%3F/C:/...`), and SQLite parses `%3F` as a `file://` URI authority and rejects it with `invalid uri authority: %3F`. (The sibling process in the same test and all other `test_db_updater` tests passed; local rerun also passes.)
- **Classification:** **UNRELATED PRE-EXISTING BACKEND DEFECT (WINDOWS EXTENDED-PATH SQLITE URI) — ZERO M-09.8 REGRESSION.**
- **Action taken & recommendation:** Kept `refactor/m-09-8-download-delta-ui` (`2ea61e67`) strictly within M-09.8 GUI scope (no backend edits).
  1. **Unblock PR #195:** Re-run the failed `Validate (windows-latest)` job on `2ea61e67`; once green, PR #195 is ready to squash-merge as `v1.0.140`.
  2. **Follow-up fix:** Open a small dedicated fix PR to strip leading `\\?\` / `//?/` (and handle `\\?\UNC\`) before building SQLite `file:` URIs in `src/db_updater.py` (and audit the sibling `_sqlite*_uri` helpers in `src/alias_catalog.py`, `src/cdb_*.py`, `src/coneshell_v3.py`, `src/delta_update.py`, `src/intent_resolver.py`, `src/mdb.py`).

### Windows CI rerun result

At the user's request, reran the failed Windows job without changing the PR branch. GitHub Actions attempt `#2` completed successfully on the same head `2ea61e67f7308abac6ee5327bb69bede6d38cfd5`:

- Run: [51779457508](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/51779457508)
- Windows job: [160087335544](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/51779457508/job/160087335544) — passed.
- Ubuntu job: `160087337666` — passed.
- Workflow result: **Success**, 2/2 jobs, 2m46s. Only annotation was the existing Node.js 20 deprecation warning for `actions/checkout@v4` and `actions/setup-python@v5`.

The original Windows failure excerpt was:

```text
FAIL: test_download_and_install_serializes_processes_and_keeps_db_metadata_paired (test_db_updater.DatabaseUpdaterTests.test_download_and_install_serializes_processes_and_keeps_db_metadata_paired)
  File "D:\a\Kyouka-Asset-Explorer-Beta\Kyouka-Asset-Explorer-Beta\tests\test_db_updater.py", line 882, in test_download_and_install_serializes_processes_and_keeps_db_metadata_paired
    self.assertEqual(process.exitcode, 0)
AssertionError: 1 != 0
Ran 1050 tests in 165.424s
FAILED ( failures=1, skipped=26)
```

The worker traceback and SQLite error are recorded in the preceding section. The affected test was also rerun locally on the same HEAD and passed (`Ran 1 test in 2.631s; OK`). The successful CI retry confirms the failure is intermittent; it does not disprove the recorded Windows extended-path SQLite URI defect. **No source/test changes were made and no commit was pushed to the PR branch.** Root cause remains classified as a pre-existing `src/db_updater.py` defect for a dedicated follow-up fix; rerun outcome is **PASSED**.

### Final PR and post-merge outcome

After the Windows rerun and the PR checks passed, PR #195 was squash-merged to `main`:

- PR: https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/195
- Merge commit: [`8483ee68112a36f24abc4d7b301a3bc6cf303053`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/commit/8483ee68112a36f24abc4d7b301a3bc6cf303053)
- Post-merge Python quality workflow: [run 51783931877](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/51783931877) — **passed** on the merge commit.
- Publish AI Code Slices Mirror on the push to `main`: [run 51783932326](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/51783932326) — **passed**.
- Publish AI Code Slices Mirror on the PR-close event: [run 51783932208](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/51783932208) — **failed** after PR closure. The corresponding push-to-`main` mirror run passed; this PR-close workflow failure is separate from Python quality validation.

Final disposition: PR #195 is merged, and the rerun plus post-merge Python quality validation passed. No source/test fix was made for the intermittent SQLite Windows extended-path issue; retain it for a dedicated follow-up fix in `src/db_updater.py`.
