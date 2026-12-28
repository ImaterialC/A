# Marathon Track 1 of 3 — Wishlist PR B · 2026-12-28

[PR B Rev 3.1](../Plans/2026-12-28-bundle-renamer-pr-b-gui-plan.md) (`883ee511`) and [Marathon Rev 2.1](../Plans/2026-12-28-marathon-pr-b-m01-m02-plan.md) (`7b7bfaa5`). This supersedes the standalone handoff. Continue Track 2 in `D:\Kyouka-marathon` on `feat/marathon-renamer-m01-m02`.

**Local checkpoint** `7a94846ae1b318f49e5b833c25590c956d5f9920` — `checkpoint(1/3): Wishlist PR B BundleRenamerDialog`. Clean worktree, direct parent `73a9214d5a6a23e2a17b13499da42e41299ae4f9` (v1.0.152, #207). All three push workflows passed on the parent only. No source push, PR or checkpoint CI.

## Changes and audit findings

- New `src/ui/bundle_renamer_dialog.py` owns the transient, non-grabbing window, frozen requests, confirmation, filters, tooltips and cleanup. Its only project imports are palette and tooltips.
- Modified `src/gui.py` wires Options → Normalize Existing Bundle Names... at 5, singleton focus, menu tooltip, busy lock, shutdown and lazy PR A calls via `_run_in_background(show_log=False, pipeline_mode=False)`. The busy walk descends into Toplevels, so it skips only this window. Unrelated work blocks dispatch without enabling local Cancel.
- Raw folder or family edits clear both caches without filesystem calls. Confirmation checks preview identity again after nested Tk events. The worker freezes inventory routing at preview. Normalize supplies the cached plan. Revert takes only a batch ID, so the worker re-previews that exact batch and rejects drift before execution. This costs another hash pass. The comparison and backend execution are separate operations, so concurrent changes remain possible.
- Raised cancellation and returned cancelled reports both reach the cancellation path. Returned rows and batch IDs survive partial work. Late Cancel cannot override a completed outcome. Closing leaves work running, with stage and Log updates including counts, batch, warnings and journal errors. Shutdown disposes the dialog.

## Dialog API and widgets

```python
BundleRenamerDialog(parent, *, on_rename, on_revert, on_invalidate, on_closed,
                    on_cancel=None, root_dir="", confirm_action=None, pick_directory=None,
                    register_tooltip=None, colors=COLORS)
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

`on_rename(request)` and `on_revert(request)` receive the corresponding frozen request. Invalidate, closed and cancel callbacks take no arguments. `confirm_action(title, message)` must return `True` to apply. Optional hooks are `pick_directory(parent=..., title=..., initialdir=..., mustexist=True)` and `register_tooltip(widget, text)`. Both actions (`rename`, `revert`) require matching folder and selected mode (`auto`, `storydata`, `lipsyncothers`) and a positive actionable count. Revert also requires a batch ID. `is_disposed` is a property.

- `win`, `root_var/root_entry`, `btn_browse`, `mode_label_var/mode_combo`, `btn_preview_rename`, `btn_preview_revert`. Eight local 90 ms tooltips.
- `summary_var/summary_label`, `diagnostics_var/diagnostics_label`, `filter_var/filter_entry`, `status_filter_var/status_filter_combo`, `tree` with both scrollbars and string rows `(current, target, family, status, notes)`. Revert swaps paths. Filters debounce 100 ms. Rendering uses 200-row batches and caps display at 20,000. Confirmation covers the full preview.
- Pinned `action_row`, `status_var/status_label`, `btn_cancel`, `btn_apply_rename`, `btn_apply_revert`, `btn_close`. Escape closes. Disposal cancels timers and removes traces once.

## Verification deferred until after Track 3

**PASS** (exit 0) for the only check, `py -3.12 -m py_compile src/ui/bundle_renamer_dialog.py src/gui.py`. Tests, native Tk, lint, import and language guards, versioning, source docs and release remain **UNVERIFIED**. No Track 2 or 3 work started.

Chores should cover drift, partial moves, cancellation, close/reopen, tooltip and timer cleanup, unrelated busy jobs, settings isolation and 980×680 at scaling 2.0. Extend the busy mock in `test_gui_settings_and_presets.py` and menu/tooltip expectations in `test_completion_popup_and_tray.py` (keep 0/1/3, Normalize 5, Output 6, separator 7, Exit 8). Include the new module in import and localization guards.

[HANDOFF: READY FOR TRACK 2 (M-01) — TESTS DEFERRED]
