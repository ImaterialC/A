# CODEX PROMPT — PHASE 5B-1: GUI Shell, Toolbar, Catalog and Queue

**Prerequisite:** Phase 5A G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_5B1.md, this prompt and Phase 5A G8 only.

**Allowed files:** pyproject.toml gui extra only; src/kyouka/ui/workers.py, main_window.py, tree_panel.py, asset_table.py, queue_dock.py; tests/test_phase5b1_*.py. Do not implement Context Drawer, Delta View or Settings dialog yet.

## Tasks

1. Install optional PySide6 if missing and record exact version.
2. Implement MainWindow with injected AppServices-compatible service; test mode must never touch production paths.
3. Implement 3-panel shell and toolbar: DB status/update, CDN status/sync, Delta badge, search scope Catalog|DB→CDN|Extracted, Settings and Export placeholders.
4. Implement folder-only tree, Raw CDN Path toggle, verified Smart Views and paginated table.
5. Use SelectionSpec/AppServices; never materialize whole catalog.
6. Implement ServiceWorker, active-worker strong references and dedicated QThreadPool(self).
7. Implement queue progress, pause/cancel/retry and logs.
8. Implement deferred close: _pending_close, close event ignored while worker remains, automatic second close after final worker completes. Do not close AppServices early.
9. GUI logging must work if stdout/stderr are None.

## Exit tests

Offscreen QApplication, DI, toolbar/panels, folder-only tree, Raw CDN Path toggle, Smart Views labels, table pagination, selection, dry-run, queue lifecycle, deferred close auto-finalization, no early DB close and stdout/stderr None. G8. Stop before Phase 5B-2.
