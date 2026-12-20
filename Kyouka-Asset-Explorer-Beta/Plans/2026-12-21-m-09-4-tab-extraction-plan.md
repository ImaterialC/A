# Kyouka M-09.4 and M-09.5 GUI tab extraction

**The owner chose two PRs.** M-09.4 groups Spine and Failed in separate modules. M-09.5 extracts Log on its own. A user who starts a Spine download should see the same Log output, the same locked controls and the same refreshed Failed list at completion.

## In scope

Preserve the [notebook order](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L1503-L1514), captions, layout, tooltips, validation, and job outcomes. Follow the [decomposition plan](../Reports/2026-12-20-m-09-decomposition-plan.md) and [checkpoint](../Reviews/2026-12-21-m-09-checkpoint-review.md). This is a design review. No source edits, manual Tk checks or local test runs were performed.

[Remote main](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/tree/e71abdf44bed680ef6e94bd4284c143d5a12dbc2) and the checked-out branch HEAD matched `e71abdf` (1.0.127). [Windows and Ubuntu validation](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50670461080) passed there. [Draft PR 183](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/183) concerns CDB. The local `codex/m-09-4-simple-leaf-tabs` tree already has uncommitted work on all three tabs. Treat that as a candidate, separate from the verified baseline. Preserve it and establish pre-move behavior from the clean commit.

## Agreed review sequence

1. **M-09.4 covers Spine and Failed.** Both views send user actions to the app. Keep the existing Log implementation in place for this review. The PR must build and pass its checks without the draft Log module or any test imports of it.
2. **M-09.5 covers Log.** Review the shared activity display separately because every foreground job can exercise it. Repeat the Spine and Failed integration checks with the extracted Log in place.

## Proposed ownership

| Review | Flat module under `src/ui/` | What stays in `src/gui.py` |
| --- | --- | --- |
| 1a · [Spine](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L2609-L2664) | `spine_tab.py` owns the entry, trace, hint and warning. Each valid click sends one integer through its own callback. | [Download and Build](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L10608-L10657) still dispatch distinct jobs and handle completion. |
| 1b · [Failed](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L2552-L2604) | `failed_tab.py` owns the six columns, row rendering, count and recovery display. Expose Retry, Reload and Clear callbacks. | [Load, clear, retry](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L10553-L10603), formatting policy, dialogs, error logging and refresh timing. |
| 2 · [Log](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L1537-L1594) | `log_tab.py` owns widgets, tags, bounded append, clear and reading visible text. | [Busy policy](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L8448-L8504), [selection](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L8566-L8576), event queues, [Save dialog and UTF-8 write](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L10833-L10862). |

Use [Converter](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/ui/local_converter_tab.py#L215-L236) as the model for passing values and [Quick Guide](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/ui/quick_guide_dialog.py#L78-L89) for narrow callbacks. Give Tk variables an explicit master. Keep the app’s builder methods. Avoid an app reference, generic tab framework or extra request class for one ID.

Keep Spine and Failed in independently reversible commits. Leave retry policy and queue storage unchanged. Failed displays persistent retry records, while Log displays disposable session text. Clearing one must leave the other intact apart from the existing log entry that confirms the failed list was cleared.

## Risks in the local draft

- **Two implementations can pass the wrong tests.** Leave the draft’s `hasattr` fallback branches out of both PRs. Keep one path per operation. Change incomplete test fixtures to exercise the real renderer or inject a small view double. The [recovery fixture](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/tests/test_gui_settings_and_presets.py#L1521-L1552) builds no tab. The [Converter harness](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/tests/test_local_converter_tab.py#L115-L130) supplies a stand-in Log.
- **Preserve timing and identity.** Clear old rows before loading, including on failure. Retain the actual `log_tab`, `log_text` and `btn_save_log` objects where callers use them. The busy exemption compares identity. No equivalent external need surfaced for the Spine variables or buttons.
- **Preserve existing coverage.** The draft reuses `source` in the tab loop, so [legacy label checks](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/tests/test_gui_localization.py#L30-L47) stop checking `gui.py`. Use distinct names. Preserve the direct 90 ms Log tips and Failed Clear warning. The current Retry caption differs from its tooltip lookup key. Keep that wording issue separate.

## Execution plans

The following steps are proposals for later execution. They assume an implementation request that includes tests and release chores or uses `[ALLOW_FULL]`. Approving the design alone leaves the source untouched.

### Protect the existing draft

Record the starting branch, HEAD, tracked diff and hashes of the three untracked tab files. Leave that worktree intact. Fetch and check `origin/main`, open PRs and CI before each PR. The local `main` ref was behind at inspection. If the base has changed, review the affected builders and tests again before using these steps.

Use a clean worktree for each PR. Port only the relevant hunks. The draft `src/gui.py` and three shared tests already reference Log. Copying them wholesale could make PR 1 depend on an untracked file. Verify each final commit in a checkout containing only its tracked project files.

### PR 1 · M-09.4 · Spine and Failed

Start `codex/m-09-4-spine-failed` from verified `origin/main`. Limit production changes to `src/gui.py`, `src/ui/spine_tab.py` and `src/ui/failed_tab.py`. Keep the current Log, worker code and retry engine intact.

1. **Capture both builders.** Add `tests/test_spine_tab.py` and `tests/test_failed_tab.py` against the existing app methods. Run them before importing any new tab module. Exercise both Spine buttons with a delayed fake worker. For Failed, change the stored records between display and Retry to prove it reads again.
2. **Extract Spine.** Keep `_build_tab_spine` as the notebook adapter. Move the entry, hint trace and validation into `SpineTab`. Strip the string, preserve `isdigit()` and the six-character check, and pass the string to `decode_unit_id` for the hint. Let `_start_download_spine_deps(uid)` and `_start_build_skel(uid)` receive the captured integer. Add callback-only tests and the Spine guard changes below. Rerun the builder tests.
3. **Extract Failed.** Keep `_build_tab_retry` as the adapter. Have `_refresh_failed_table` call `clear_rows()` before loading, then `show_records(records, _format_bytes)` or `show_recovery_error()` on `RuntimeError`. Leave error logging, dialogs, explicit clear and retry in the app. Update the recovery fixture in `tests/test_gui_settings_and_presets.py` to use the real renderer with its existing doubles or a real Tk tree. Retain the recovery assertions. Add callback-only tests and the Failed guard changes. Rerun both suites.
4. **Review the combined diff and promote.** Check for any new `src.ui.log_tab` dependency, including in tests. Verify that a completed Spine dependency run with reported failures refreshes Failed. A worker exception follows the separate error path. Apply the shared release checks below. Keep the two moves separate so a reviewer can isolate a regression in either one.

**Worker checks.** Run the captured task with fake callbacks, cancellation event and dataminer. Dependencies and Retry must copy settings, pass the event and callbacks, show Log and use `pipeline_mode=True` with `_on_pipeline_finished`. Build must call `get_skel(uid, on_log=cb.on_log)` and preserve its own progress, stage and path-or-None dialogs.

**Retry checks.** Preserve both reads. The GUI checks the saved queue on click. The worker calls `retry_failed` with settings, callbacks and cancellation only. That method loads the full records again. Change the queue between click and worker start to catch any accidental use of cached rows. In an isolated local retry case, capture the actual [conversion inputs](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/dataminer.py#L2477-L2494) for distinct filters, literal flags and a non-default `asset_content_profile`. The [telemetry case](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/tests/test_progress_telemetry.py#L1239-L1289) supplies inputs but checks progress. Keep the new assertions in `test_failed_tab.py` and use the existing reliability suite for unresolved records and raw-file retention.

### PR 2 · M-09.5 · Log

Start `codex/m-09-5-log` from verified merged PR 1 on `origin/main`. Limit production changes to `src/gui.py` and `src/ui/log_tab.py`. Keep the Spine and Failed adapters, polling, queues, busy rules and worker lifecycle unchanged.

1. **Capture the original Log.** Add `tests/test_log_tab.py` using `_build_tab_log`, real buttons and temporary destinations. Record the saved text, line boundaries, selection and state transitions before moving anything. Reuse PR 1’s tests unchanged.
2. **Extract Log.** Let `_build_tab_log` register `LogTab` once. Bind its buttons to `_clear_log` and `_save_log`. Delegate display work from `_append_log` and keep the busy check in `_clear_log` before view access. Read `get("1.0", "end")` through the view. Preserve Tk’s trailing newline and write before appending success. Keep the actual frame, text and Save button accessible to existing app code. Add standalone view tests and only the Log guard changes.
3. **Exercise the integrated lifecycle.** Use the real three views with controlled events. Test the 81-message case below, busy Save, a direct busy Clear, cancellation, error and normal completion. Confirm that the app releases busy state before the completion callback refreshes Failed. Recheck the PR 1 scenarios with the new Log and apply the release checks.

### Shared test changes

Use a withdrawn Tk root, a notebook and a small app harness. Build Failed, Spine and Log in their normal relative order before the first Failed refresh. Keep the app in charge of adding each page once. Invoke controls by caption so the same assertions survive each move. Stub external calls, use temporary storage and destroy the root on teardown. Never use the live CDN or the user’s retry file.

Update these files in the commit that adds each module. PR 1 registers only Spine and Failed. PR 2 adds only Log.

- `tests/test_preset_capabilities_and_ui.py` already [scans flat UI files](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/tests/test_preset_capabilities_and_ui.py#L623-L661). Extend the explicit lightweight and language checks. Check direct imports of GUI, config and dataminer statically, including relative imports and aliases. [Package initialization](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/__init__.py#L1-L5) already loads config and dataminer.
- `tests/test_completion_popup_and_tray.py` should [import the new views in a fresh process](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/tests/test_completion_popup_and_tray.py#L190-L216) before checking that `src.gui`, PIL and pystray remain unloaded.
- `tests/test_gui_localization.py` should check moved labels in per-module subtests using `tab_source`. Keep all existing `source` assertions on `gui.py`.

## Acceptance checks

| Area | Evidence required before promotion |
| --- | --- |
| Spine | Default `100111`, live hint, whitespace, invalid lengths and non-digits. Both invalid clicks warn without dispatch. `000000` reaches the correct callback once as integer zero. Editing the entry after submit leaves the pending job unchanged. |
| Failed | Initial `0 failed files` becomes `N failed tasks` on load. Verify name, source (default `cdn`), kind, stage (default `download`), formatted size and error in order. Check [Startup](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L605-L613), Reload, [pipeline completion](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L9948-L9954), explicit Clear and partial retry with unrelated failures still present. |
| Failed recovery | Start with stale rows. A corrupt read empties the table, displays recovery and logs the error. Retry shows the error and preserves the original bytes. Empty Retry shows information. Neither dispatches work. Clear refreshes and logs once. Clearing Log never clears Failed. |
| Log display | Check `[HH:MM:SS]`, all five tags (`info`, `success`, `skip`, `warn`, `error`), unknown fallback to `info`, autoscroll and disabled state after append and clear. Compare single and multiline output just below, at and above line 5,000 using Tk’s `end-1c`. Count the implicit newline. |
| Log controls | Check foreground selection and `show_log=False`. While busy, Save stays usable and Clear is inert even by direct call. Compare the UTF-8 file to the pre-success snapshot. Cancel writes nothing. A write error cannot log success. Verify state restoration after success, error and cancellation. |
| Polling | With 81 logs and one completion queued, [one poll](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L8904-L8965) handles 80 logs then completion. The last log waits for the next poll. Check the 20-control cap separately. Preserve queued logs when purging stale progress, defer the overflow warning until activity drains and reschedule after a handler error even if Log is gone. The 5,000-event queue and the displayed line limit are independent. |
| Integration | Verify order, captions, layout, idempotent tooltip installation and busy controls. Run Spine dependencies, Build and Retry with controlled outcomes. Verify which completions refresh Failed and which only update status and dialogs. Repeat after PR 2. |

## Checks and promotion for each PR

1. **Run focused checks.** Use Python 3.12 with the project requirements. Run `python -m unittest discover -s tests -p "test_spine_tab.py" -v`, then repeat by filename for `test_failed_tab.py` and, in PR 2, `test_log_tab.py`. Include the three shared tests above, `test_gui_settings_and_presets.py`, `test_local_converter_tab.py`, `test_quick_guide_dialog.py`, `test_progress_telemetry.py` and `test_download_reliability.py`.
2. **Prepare the promotion commit.** Update `docs/ledger/DELTA_AND_GUI.md` for that PR’s ownership changes. Recalculate one patch increment from live main in `src/__init__.py`, the `README.md` header and `LEDGER.md` preamble. Recheck scope and `git diff --check` against the base. Repeat the focused checks on the final SHA.
3. **Run the [quality workflow](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/.github/workflows/quality.yml) checks** on the clean final checkout.

```powershell
python -c "import UnityPy; from src.config import HAS_UNITYPY; assert HAS_UNITYPY; print('UnityPy import OK')"
python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py
python -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon"
python -m unittest discover -s tests -v
```

4. **Verify delivery.** Open a draft PR targeting `main` when authorized. A `codex/**` push alone does not trigger the workflow. Verify Windows and Ubuntu for the current PR head and again for merged main. Record the base and head SHAs, commands, results, skips and run links. A Tk skip leaves that behavior unverified. Obtain a display-backed run of the focused Tk cases.
5. **Stop promotion on a failed check.** Preserve the failing SHA and output. Mark unrun checks unverified. Isolate the affected move and rerun on the corrected head. If a regression surfaces after merge, use a focused follow-up or revert PR. Keep the original draft intact.

After both merges, perform the checkpoint’s single combined visual pass on native Windows. Check the notebook, sizing, hints, tooltips, Log selection, busy Save and Clear, recovery display, Converter and F1. Record the exact build and observed results separately from automated checks.
