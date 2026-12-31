# Kyouka Stage 4 for v1.0.116

Show the current transfer beside overall progress, flag risky actions and report actual download size. Keep raw files by default. **Only a standard Filter run can use the deletion checkbox, and it resets after every run. Download Queue always keeps raw files.**

This plan carries forward the [four deferred workstreams](./RELEASE_1.0.113_PLAN.md) onto [Beta v1.0.115 at cd97ae0a](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/tree/cd97ae0a71ccf49f789fbb42ab6d36f48358e6c8) after [PR #168](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/168). The [Windows and Ubuntu quality checks](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/49155895754) passed on that baseline. All boxes below describe future work for **one Beta PR targeting 1.0.116**.

## In scope

| Workstream | What the user should see | Checklist |
| --- | --- | --- |
| Progress | Total, DL and Conv share the same left and right edges. Only DL follows one file. | [4](#4-align-the-footer-and-track-one-transfer) |
| Raw retention | “Delete raw file after conversion” applies once, only to eligible fresh downloads. | [2](#2-prove-cleanup-is-safe-before-exposing-it) and [3](#3-wire-one-run-of-consent) |
| Warnings | A red ⚠️ tooltip names what can be lost, replaced or bypassed. | [5](#5-warn-at-the-control-that-causes-the-risk) |
| Completion | Six Little Lyrical counters including Total Size. Randomly show the smoother or compact version of the supplied animation. | [1](#1-count-committed-download-bytes), [6](#6-prepare-and-select-the-two-gifs) and [7](#7-build-the-compact-completion-dialog) |

## Implementation checklist

Use the sections as proposed commit boundaries. Start with the download result because cleanup and Total Size need the same evidence. Steps 4 and 6 can proceed independently after baseline checks. Wire warnings after the new controls exist. Finish the dialog after byte accounting and animation selection.

### 0. Pin the baseline and protect current behavior

- [ ] Read `AGENTS.md` and `AI_INDEX.md`. Fetch Beta `origin/main`, inspect branch, HEAD, open PRs and exact commit checks. Create a focused branch from the verified main revision. If main has advanced, recheck the hooks and patch allocation before promotion.
- [ ] Record baseline results for the focused tests below. Use temporary files, synthetic transfers and stubbed workers. Do not pull live CDN batches or touch real user settings, queues or downloads.
- [ ] Keep Tk out of `src/progress_telemetry.py`. Pass callbacks, variables and data into `src/ui/`. Use only `grid()` and `grid_remove()` for the changed layouts. Add import and geometry assertions for the affected builders.
- [ ] Preserve bounded worker pools, queue backpressure, event coalescing, HTTP shutdown and UnityPy release on every exit. Reuse current summary and mailbox paths.

### 1. Count committed download bytes

- [ ] Append `downloaded_bytes: int = 0` to `DatamineSummary` in `src/dataminer.py` to preserve positional callers. Count once per successful target in `_handle_download_result()`, alongside `summary.downloaded += 1`, before filtering, conversion or cleanup.
- [ ] Use the committed file's actual byte length. Read `obj.path.stat().st_size` once if the downloader supplies no confirmed size. On a stat error, keep the download outcome, warn that the byte count is incomplete and exclude the uncertain file from cleanup. Never substitute manifest estimates or live transfer counters.
- [ ] Sum the field in both `retry_failed()`'s nested `merge_summary()` and `src/gui.py::_merge_download_summaries()`. Keep retry identities, cancellation and failure lists intact. Include successful CDB downloads without enabling CDB conversion or cleanup.
- [ ] Test two committed files of 1,024 and 2,048 bytes plus a cached skip, failed transfer and partial cancellation. Expect 3,072 bytes. Reconcile duplicate queue identities once per actual download. Conversion failure, successful cleanup and local-only retries must leave the credited bytes unchanged.
- [ ] Test `format_total_download_size()` in `src/ui/completion_dialog.py`. Missing, zero or negative input yields `0.00 MB`. Divide by 1,024², switch to GB strictly above 1,000 MB and format two decimals. Check 1,000 MB, one byte above that threshold and 1,024 MB.

### 2. Prove cleanup is safe before exposing it

| Entry point | Can this option delete a raw file? |
| --- | --- |
| Standard Filter download with enabled, supported conversion | Only with a fresh opt-in and all checks below passing. |
| Explorer or Metadata Download Queue | Never, even when the standard panel is visible and conversion succeeds. |
| Delta, CDB, detached signatures, offline Local Converter, CLI, retries and other direct callers | Never. The existing processing and retry paths keep their normal behavior. |

- [ ] Add a keyword-only `delete_raw_after_convert: bool = False` to `Dataminer.datamine()` and `_run_pipeline()`. Pass it explicitly only on the standard GUI path. Enforce eligible kinds in the backend. Keep `download_cdn_assets()`, `convert_local_files()` and both retry passes outside the opt-in.
- [ ] Register only current-run `downloaded` results. The existing `was_downloaded_now` test covers bundles only. Track sound and movie eligibility explicitly too. Require a supported converter, an unchanged regular file under the intended output root and unambiguous target ownership. Exclude skipped or cached files, CDB, signatures, links, shared paths and inputs still needed for retry.
- [ ] In `_process_conversion_result()`, collect compact candidate metadata, never unlink. Require positive `converted`, no worker errors and evidence that a derivative was actually written. The current `_convert_target_worker()` returns counts, errors and logs. Where necessary, have the writer report bounded confirmation of a successful output distinct from the raw path. Keep raw on missing or ambiguous evidence. Do not parse logs or retain Unity objects.
- [ ] Carry preview `asset_inventory_failures` into the cleanup decision alongside `content_scan_failures`. Cover `scan_failed_item_ids`, inventory open failure during active content filtering, inspection errors and index save failures, including warning-only paths. An inventory that was never required is fine. Keep the existing content-profile exclusion policy separate.
- [ ] Wait for clean completion of all workers, resource shutdown, index save, failure-record flush and final cancellation checks. A worker error, broken pool, failed required inventory or scan, failed run or cancellation vetoes the entire cleanup pass. Never delete from a worker, a `finally` block or a progress callback.
- [ ] Serialize the final decision with `_request_cancel()` and cancel-on-close. A cancellation accepted before cleanup must leave every original intact. Commit success before the first irreversible removal, disallow late cancellation of that completed run and let close wait for cleanup. Keep Tk responsive. Recheck file identity and digest immediately before removal. On a changed path or Windows lock, keep the file and warn without reclassifying conversion success.
- [ ] Test opt-in off, clean positive output, zero output, disabled conversions, partial output plus errors, `BrokenProcessPool`, missing output, inventory and scan failures, stale digest, path replacement, late cancellation, shutdown and `OSError`. Inject cancellation after one successful worker and before cleanup. Assert zero unlinks and byte-for-byte retention. Preserve unrelated failures and the original File Filter, literal flag and content profile.

### 3. Wire one run of consent

- [ ] Add the checkbox and a transient false `BooleanVar` to `DownloadRightPanelWidgets` and `build_download_right_panel()` in `src/ui/download_right_panel.py`. Use the free row after the filename prefix control. Bind references in `src/gui.py`. Keep the checkbox separate from the quick settings save callback.
- [ ] Use `_render_download_workspace()` and `apply_capability(..., queue_mode_active=queued)`. Require Filter mode, a standard capability and an enabled supported converter. Update `_update_quick_conv_state()` when conversion options change. Hide and clear the option in Queue, Delta and CDB. Clear it when eligibility is lost, a target changes or a saved preset is applied. Highlighting a preset alone does not apply it.
- [ ] Keep consent out of `RuntimeSettings`, `_push_quick_settings()`, `_save_current_preset()` and failed-task records. Ignore any stray true flag. Check `_sync_settings_to_widgets()`, `_apply_saved_settings()` and `_apply_saved_preset()` cannot arm it. Preserve legacy `user_presets.json` defaults and ordinary filter round trips. No new persisted boolean or migration in `src/config.py` or `src/preset_store.py` is needed.
- [ ] After validation and confirmation in `_start_download()`, verify the active mode and sanitized `_settings_for_current_target()`. Capture the choice locally and clear the widget on the Tk thread before `_run_in_background()`. Pass that immutable value to the one worker call. Never read Tk state from a worker.
- [ ] Preserve G-12. Guard direct callbacks during busy state. Both success and error paths unlock through `_set_busy(False)` before their callbacks. Re-render current availability without restoring consent, losing focus in a hidden panel or parking the queue prematurely.
- [ ] Preserve G-07 and `src/preset_capabilities.py` sanitization. Keep `_download_metadata_queue()` on all bundle content. Let `reconcile_queue_after_run()` drop resolved selections and retain unresolved identities. Keep `_download_delta_selection()` and `_start_local_convert()` isolated. A stale settings object must never override these boundaries.
- [ ] Run two fresh standard downloads of the same target. Opt in only for the first. Check that only the first can delete. Repeat after failed startup, cancellation, worker error, preset reload and restart. Switch from checked Filter to Queue, convert two targets and return. Verify both raw files remain, resolved entries leave the queue and Filter is unchecked. Repeat with mixed failures and a parked queue.

### 4. Align the footer and track one transfer

- [ ] In `src/progress_telemetry.py`, append defaulted `dl_active_name`, `dl_active_bytes_written` and `dl_active_bytes_expected` fields to `TelemetrySnapshot`. Keep aggregate byte counters, the fixed `n_dl + n_proc` work denominator, `_max_total_fraction` and Conv semantics. Remove only the batch DL watermark and obsolete fraction math.
- [ ] In `PipelineTelemetryState.snapshot()`, keep existing target matching and deduplication. Choose the lowest token among matched, unsettled transfers. Use that same transfer for the name, bytes and fraction. Ignore stale run tokens and unrelated manifest traffic. Use positive transfer length first, then target size.
- [ ] For known sizes clamp written / expected to [0, 1]. For unknown sizes show `?` and use `min(0.95, written / (written + 65536))` with nonnegative bytes. Clear active details and set DL to zero between files, on cancel, failure or no download targets. A clean terminal snapshot with downloads shows 100%. Keep Total honest on cancellation.
- [ ] In `src/ui/progress_telemetry.py`, build one shared five-column grid. Span the status row across it. Give only the bar column expansion weight. Keep the same horizontal padding on all bars and bound detail widths. Replace the side-by-side `subbars_row` with grouped widgets. Update constructor fixtures and use `grid_remove()` / `grid()` for both secondary rows together.

| Label | Shared bar column | Detail | Action | Action |
| --- | --- | --- | --- | --- |
| Total | 14 px | 42.50% | Minimize | Cancel |
| DL | 6 px | `…intro.usm · 2 MB/8 MB (+2)` across the last three columns | | |
| Conv | 6 px | `4/12` across the last three columns | | |

- [ ] In `apply_snapshot()`, truncate the name before dropping byte information. Show `(+N)` for additional matched transfers only. Preserve batch counts when idle, `Done` on clean completion, `Local only` and `Disabled / Raw only`. Update the DL tooltip and remove the per-file percent from the pipeline prefix in `_handle_ui_event()`. Retain the separate legacy batch fallback.
- [ ] Replace old byte-weighted DL expectations in `test_progress_telemetry.py` while keeping the Total and mailbox assertions. Reverse transfer order, settle the primary, retry from zero and test unknown size, overflow, zero-byte, skipped, failed and local-only cases. Verify no jitter, timer leak or new canvas items on repeated updates. Single-bar and idle transitions must leave no blank secondary rows.

### 5. Warn at the control that causes the risk

- [ ] Centralize classification in `src/gui.py` at `HoverTooltip._show()`. Use a pure helper that accepts an explicit danger flag or a leading ⚠ after whitespace, with or without the emoji variation selector. Display one ⚠️ prefix and plain consequence text. Keep normal tips unchanged. Reuse `_bind_tooltip_provider()` and `_register_widget_tooltip()` without duplicate bindings or imports from GUI into UI modules.
- [ ] Use a red border such as `#DC2626`, text `#991B1B` and background `#FFF5F5` for danger tips. The proposed text contrast is **7.77:1**. Check rendered colors using WCAG relative luminance and require at least **4.5:1**. Keep wrapping, screen clamping and popup teardown. Use `grid()` for the popup label.
- [ ] Audit explicit providers and fallback text by widget identity. Verify both the icon and the consequence even after a label changes. Use the following coverage list.

| Surface | Controls and message |
| --- | --- |
| Download and Settings | Cover `quick_mode_combo`, `set_mode_combo`, its label and the deletion checkbox. Explain Skip Any bypass, verified replacement and permanent loss of the original after successful conversion. |
| Dedicated CDB panel | Cover `cdb_mode_combo`, `cdb_skip_signature_check` and `cdb_overwrite_check`. Correct the current CDB tooltip. The pipeline downgrades Skip Any to verified Skip. Keep raw checks distinct from optional signature bypass and export overwrite. |
| Local Converter and saved state | Cover overwrite, Clear List, Reset to Defaults, Delete Preset and Clear Failed List. Say which outputs, settings, recipes, selections or retry records are affected. |
| Queue, log and footer | Cover active and parked Queue clear actions, Clear Log and Cancel. Clearing a list or history leaves files intact. Cancel requests a safe stop. |

- [ ] Test normal, dynamic, danger, whitespace and repeated binding cases. Assert that ordinary preview, browse and help controls retain their normal style. Keep existing CDB and Settings tooltip coverage. Pair the CDB tooltip assertion with a download test that verifies Skip Any still checks size and MD5.

### 6. Prepare and select the two GIFs

**Use the supplied animation for both variants.** Optimize a copy of [the full 52-frame Done1.gif](./Done1.gif) for smoother playback in Beta. Keep `assets/Done2.gif` byte-for-byte unchanged as the compact variant. Each completion dialog randomly selects one of these two versions of the same scene.

At v1.0.115 the two Beta assets are byte-identical. All 26 frames of Done2 closely match alternate frames of the reference at a common size. Preserve the 6.24-second loop and judge the new version by its motion and image quality.

| Input | Dimensions | Frames | Bytes | Intended use |
| --- | --- | --- | --- | --- |
| Reference `Done1.gif` | 498×270 | 52 | 3,649,488 | Keep original untouched. Optimize a copy. |
| Beta `assets/Done2.gif` | 240×130 | 26 | 429,614 | Preserve unchanged as the compact variant. |
| Optimized Beta `assets/Done1.gif` | 240×130 | Aim for 30–40 | ≤512,000 | Retain more distinct motion where the budget permits. |

- [ ] Verify the reference SHA-256 is `5e320391e96c34a23b17250fac392862a025312776d6a8cf23b222d60b978616`. Work outside the Beta tree until a candidate passes. Preserve the aspect ratio, composited frames, loop and total duration. Try motion-aware sampling, palette reduction and optimized frame differences. Add omitted delays to retained frames. Avoid another straight every-other-frame copy.
- [ ] Review the loop at display size for dropped action, banding, trails and flicker. Compare with Done2 at matched times. Record the recipe, resulting byte count, frame count and duration in the PR. If 30–40 frames exceed the budget, try fewer frames with better timing. Keep the best in-budget version of the supplied clip. Report any remaining playback limitation in the PR.
- [ ] Extend `test_completion_popup_and_tray.py` to require 2–40 frames, 240×130, infinite looping, 6,240 ms total duration and ≤512,000 bytes per asset. Assert Done1 differs from Done2 and Done2 retains SHA-256 `d17eeb77d2d5fe771ed0f0b844228052955cc8b578a1827d75186f0e9d5dbf16`. Confirm motion quality by viewing both loops.
- [ ] In `src/ui/completion_dialog.py`, retain `DEFAULT_DONE_GIF_PATH` compatibility and define the two bundled paths explicitly. Choose a first candidate uniformly once per dialog with an injectable chooser. On missing, corrupt or empty decode, discard partial frames and try the other path once. If both fail, use `_show_static_banner()`. An explicit `gif_path` bypasses randomness and falls back directly to the static banner on failure.
- [ ] Keep `MAX_GIF_FRAMES = 40`, `MAX_GIF_SIZE = (420, 200)` and `compute_gif_budget()` for runtime DPI and CDB constraints. Never upscale or preload both animations. Verify both forced orders, one or two bad inputs, explicit overrides, native size, frame disposal, timer cancellation and repeated close. Avoid statistical tests.

### 7. Build the compact completion dialog

- [ ] In `DownloadCompleteDialog._build_contents()`, use one fixed two-row, three-column grid with equal column weights. Keep counts comma-formatted, use the Little Lyrical palette and mute zero failures. Keep positive `content_filtered_bundles` on the duration line. Preserve success, warning and cancellation headers.

| Left | Center | Right |
| --- | --- | --- |
| Downloaded · purple | Converted · pink | Total Size · amber |
| Skipped · slate | Failed DL · red | Failed Conv · orange |

- [ ] Migrate body, actions, banner, labels, cards, CDB detail and scrollbar to `grid()`. Center the banner at its intrinsic size with about 6 px padding. Replace the 480/440 px width floors in `_position_window()` with measured content constrained to the actual screen and margins. Reserve a nonshrinking action row. Allow long CDB text to scroll and shrink the banner first on short screens.
- [ ] Update `test_completion_popup_and_tray.py` fakes for row sizing and grid metadata. Replace the old `pack_info()` and `"pack"` assertions with mapped bounds, row order and `"grid"` checks. Keep Open Output, Explore Again, tray restoration, explicit missing-path fallback and single close notification covered.

## Release checks

### 8. Validate the integrated branch

- [ ] Run focused tests after each matching step. Find these files under `tests/`. For example, run `python -m unittest discover -s tests -p "test_progress_telemetry.py" -v` from the Beta root. Verify each run discovers tests.

| Steps | Focused test files |
| --- | --- |
| 1–2 | `test_pipelined_dataminer.py`, `test_download_reliability.py`, `test_asset_inventory.py`, `test_bundle_content_filter.py`, `test_worker_policy.py` |
| 2–3 | `test_download_handoff.py`, `test_config_migration.py`, `test_preset_store.py`, `test_delta_update.py`, `test_cdb_acquisition.py`, `test_cli_exit_codes.py` |
| 3–5 | `test_gui_settings_and_presets.py`, `test_preset_capabilities_and_ui.py`, `test_explorer_tab.py`, `test_progress_telemetry.py` |
| 1, 6–7 | `test_completion_popup_and_tray.py` |

- [ ] Run real Tk at **980×680** with normal scaling and **150% DPI** (`tk scaling 2.0` in the existing harness). Restore the prior scale. Measure mapped bar edges within one pixel after layout settles. Check long filenames, large counters, signal animation, action buttons, focus, scrolling and no clipped warnings. Verify the Explorer pane retains its existing minimum usable height.
- [ ] Exercise Filter → Queue → Filter, parked Queue, mixed Explorer/CDB, busy version refresh, cancellation, retry, local conversion and both GIFs with short and long CDB reports. Record screenshots or geometry assertions. Report any skipped display tests separately and run them in a display-capable environment before sign-off.
- [ ] Run the [Beta quality workflow](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/cd97ae0a71ccf49f789fbb42ab6d36f48358e6c8/.github/workflows/quality.yml) checks on Python 3.12 with repository dependencies installed. Record the tested SHA, totals, failures and skips.

```powershell
python -c "import UnityPy; from src.config import HAS_UNITYPY; assert HAS_UNITYPY"
python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py
python -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon"
python -m unittest discover -s tests -v
git diff --check
```

### 9. Document and promote v1.0.116

- [ ] Verify live main still allocates **1.0.116** as the next patch. If another PR consumes it, flag the conflict before promotion. Keep all four workstreams in one focused Beta PR. This reference plan consumes no version.
- [ ] Set `src/__init__.py`, the `README.md` version header and the `LEDGER.md` revision preamble to **1.0.116** together. Explain the default and one-run deletion exception briefly in README. Update the relevant capability rows in `IMPLEMENTATION_STATUS.md` only after verifying behavior.
- [ ] Update `docs/ledger/DELTA_AND_GUI.md` for the 1.0.116 footer, controls, busy state, dialog and animation contracts. Put 1.0.116 byte accounting, cleanup conditions and retry boundaries in `docs/ledger/DOWNLOAD_PIPELINE.md`. Preserve historical version references and leave archived plans unchanged.
- [ ] Review the complete diff against main. Exclude original large GIFs, temporary outputs, user data and unrelated changes. Include validation results, failure-path evidence, DPI checks and GIF measurements in the draft PR. Re-run affected tests after any edits. Verify Windows and Ubuntu checks on the exact PR head before merge and on the new main SHA after merge.

## Open questions

None remain.
