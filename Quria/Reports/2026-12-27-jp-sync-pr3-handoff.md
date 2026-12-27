# Quria JP sync PR 3 handoff

[Approved plan](../Plans/2026-12-26-kyouka-jp-sync.md) · `feat/jp-sync-gui` in `D:\Quria-Texture-Studio-jp-sync-gui` · [origin/main at d796dd97](https://github.com/ImaterialC/Quria-Texture-Studio/commit/d796dd97a63bbc574a1a63f1fe3d1b3d7ebb682f) (v0.1.9).

Source changes are uncommitted. Include the new untracked `jp_sources.py` when staging. The original dirty checkout and automated version files were left alone.

## Changes

- `src/quria/gui/main_window.py` starts `JPChecker` after first show when Kyouka is configured. Local work remains available. Settings edits invalidate the check snapshot, including edits reverted before completion. Use **Check JP sources** after editing.
- `src/quria/gui/jp_sources.py` adds launcher settings, versions, coverage, warnings and **Update JP sources**. Only a DB update, missing bundles or a confirmed corrupt PNG exposes the action. Unresolved entries alone remain informational.
- `gui/main_window.py` and `gui/workers.py` serialize sync with GUI jobs and preflight through `QThread.finished`. Even an interrupted sync can change the DB or textures, so `_finish_jp_sync` refreshes active preflight and clears both families’ in-memory reviews and gallery links. **Run Pipeline** stays manual because it clears drafts. Closing waits for running workers and discards their UI results. A slow Kyouka request can delay exit.
- `gui/widgets.py`, `core/recolor.py` and `core/jp_sync.py` expose preview failures, the offending header path and shared `valid_png` validation. Only an implicated canonical JP source is offered for repair. The same sync also covers DB updates and ordinary gaps. Core and CLI remain Qt-free.

## Test Focus and Remaining Verification

One `py -3.12 -m py_compile` invocation across all six files passed (exit 0). Runtime behavior is unverified.

1. [ ] On Windows, use disposable Kyouka 1.0.148+ data, DB, config, JP root and outputs. Compare GUI and CLI versions and counts. Remove one Serif variant in the copy, update once, then recheck. Expect 0/0 missing and no update prompt for `unit_chara_serif_108401png.unity3d` alone.
2. [ ] Exercise a real DB advance and a competing reader. Check both modes for stale previews, QC and galleries. Compare draft, QC and active EN hashes **before** manually running the pipeline. Confirm the new unit appears without restarting.
3. [ ] Exercise a Name header failure, Serif `INVALID_PNG` and a failed QC snapshot preview. Verify only the damaged source is repaired. Check healthy, locked, redirected and changed files, plus sibling hashes.
4. [ ] Extend `tests/test_serif_plugin_and_gui_smoke.py` with lean offscreen cases (`QT_QPA_PLATFORM=offscreen`, `PYTHONPATH=src`). Cover delayed and offline checks, edits including A→B→A, close during work, launcher save/reload, double-clicks, blocked DB reads and control recovery after success, partial, error, exception and cancellation.

## Remaining Chores

Run the checklist, existing suites and scoped lint. Update GUI usage docs, include all six source files in the reviewed change, open the PR and verify CI on its head. Leave the version and bump ledger to automation.

## SourcePickerRow follow-up

- **Changes** — In the same uncommitted worktree, `gui/widgets.py` routes local and CDN edits through `_on_text_changed(str)`, which emits the zero-argument `changed()`. Programmatic population still blocks signals. In `gui/main_window.py`, settings edits now explicitly mark JP sources unchecked while preserving a relevant repair.
- **Test Focus** — Recheck the [reported failure](2026-12-27-jp-sync-pr3-verification-merge.md) in `test_jp_sync_gui_lifecycle_and_recovery` offscreen. Confirm A→B→A discards the delayed result, then check local, CDN and launcher edits. If call counts race, wait for entry into the mock before asserting counts. Worker allocation precedes thread execution.
- **Remaining Chores** — Python 3.12 py_compile passed once for both edited modules. Runtime remains unverified after this fix. Preserve the existing README and smoke test edits, rerun targeted and full verification, review lint and docs, then resume PR and CI work.
