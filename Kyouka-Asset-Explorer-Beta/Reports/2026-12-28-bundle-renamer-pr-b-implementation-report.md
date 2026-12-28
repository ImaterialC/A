# PR B implementation handoff | Bundle names | 2026-12-28

[Rev 3.1](../Plans/2026-12-28-bundle-renamer-pr-b-gui-plan.md) at `883ee511` and [Rev 4 §3](../Plans/2026-12-28-canonical-bundle-renamer-and-dedup-plan.md) at `4af7b1dc`. Source work is **uncommitted** in `D:\Kyouka-renamer-b` on `feat/bundle-renamer-options-dialog`, based on `73a9214d5a6a23e2a17b13499da42e41299ae4f9` (v1.0.152, #207). All three baseline push runs succeeded. No PR B CI yet.

## Changes

- New `src/ui/bundle_renamer_dialog.py` owns a transient, non-grabbing window, frozen requests, preview validity, confirmations, filtering and disposal. Only local imports are palette and tooltips.
- Modified `src/gui.py` adds Options index 5, singleton open/focus, busy locking, `_BundleRenameOutcome`, `_format_bundle_rename_rows`, `_resolve_bundle_inventory_root` and `_run_bundle_rename_job`. The shared worker imports PR A lazily with Log switching and pipeline mode off. The done handler trusts the worker outcome on late Cancel. App shutdown closes the dialog through its Destroy cleanup.
- Only check run was `py -3.12 -m py_compile src/ui/bundle_renamer_dialog.py src/gui.py` **PASS** (exit 0). No source delivery, tests, lint, version or source doc changes.

## Dialog contract

```python
BundleRenamerDialog(parent, *, root_dir, on_rename, on_revert, on_invalidate,
                    on_closed, on_cancel=None, confirm_action=None, colors=COLORS)
BundleRenameDialogRequest(root_dir, mode, apply=False)
BundleRevertDialogRequest(root_dir, apply=False)

current_mode()
preview_rename()
preview_revert()
apply_rename()
apply_revert()
set_app_busy(busy)
set_running(label)
set_preview_result(*, action, root_dir, mode, actionable_count, skipped_count=0,
                   summary, rows, batch_id=None, diagnostics=(), total_count=None)
set_execution_result(*, summary, rows, diagnostics=(), status="Finished", total_count=None)
set_cancelled(*, summary="Operation cancelled.", rows=(), diagnostics=(), total_count=None)
set_error(message)
set_rows(rows, *, total_count=None)
close()
dispose()
```

`on_rename(request)` and `on_revert(request)` receive the corresponding frozen request. Other callbacks take no arguments except `confirm_action(title, message) -> bool`. Only explicit True dispatches Apply. Actions are `rename` and `revert`. Both previews use the selected family code (`auto`, `storydata`, `lipsyncothers`) for input matching. Revert also requires the batch ID. `is_disposed` is a property.

- `win`, `root_var/root_entry`, `btn_browse`, `mode_label_var/mode_combo`, `btn_preview_rename`, `btn_preview_revert`.
- `summary_var/summary_label`, `diagnostics_var/diagnostics_label`, `filter_var/filter_entry`, `status_filter_var/status_filter_combo`, `tree` with `(current, target, family, status, notes)` string rows and both scrollbars. Revert swaps source and destination. Filters debounce 100 ms. Rendering uses 200-row batches and caps display at 20,000. Confirmation covers the full operation.
- Pinned `action_row`, `status_var/status_label`, `btn_cancel`, `btn_apply_rename`, `btn_apply_revert`, `btn_close`. Eight direct 90 ms tooltips. Escape closes without cancelling work.

## Test Focus

- The global busy walk descends into Toplevels. It now skips only this window. Local state keeps Close available and limits Cancel to this worker. Check unrelated jobs and preview restoration.
- Raw string edits invalidate both caches immediately, even if undone. Confirmation rechecks preview identity after nested Tk events. Inventory selection freezes at preview. A broken configured output path leaves standalone browsing available.
- PR A compares the rename plan on Apply. Revert accepts only the validated root and exact previewed batch ID, then rechecks eligibility. Files eligible at execution may differ from preview. Confirmation explains this. No extra hash pass.
- Check early raised cancellation, returned cancellation after moves, late Cancel, partial journal failure, inventory warnings, preview drift and corrupt journals. Closed windows must receive no results. Log and stage still report outcomes, including batch IDs in Log.

## Remaining Chores and verification checklist

All items below are **UNVERIFIED** for PR B.

- [ ] Author `tests/test_bundle_renamer_dialog.py`. Cover the cases above, temporary-folder round trips, preview read-only behavior, no settings/failed-task/completion side effects, filter replacement, timer and trace disposal.
- [ ] Extend the busy mock and assertions in `test_gui_settings_and_presets.py`. In `test_completion_popup_and_tray.py` extend imports **and** fix existing menu/tooltip assertions around lines 504–518. Preserve 0/1/3, assert Normalize 5, Output 6, separator 7, Exit 8. Extend `test_preset_capabilities_and_ui.py::test_tooltip_modules_stay_light_and_localized`.
- [ ] Run focused tests and native Windows Tk at 980×680, scaling 2.0. Check long diagnostics, pinned buttons, tree reachability, resize, close/reopen and tooltip cleanup. Geometry was reviewed statically only.
- [ ] Run Ruff, G-09 AST and zero-Japanese checks, compileall and full discovery with `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`.
- [ ] Recalculate next patch from live main. Sync `src/__init__.py`, README, LEDGER and owning GUI/architecture ledger docs. Include the untracked dialog in delivery. Commit, push, open PR, verify exact-head Windows/Ubuntu/publish checks, squash-merge on green and verify new main CI.

[HANDOFF: READY FOR TESTING & CHORES]
