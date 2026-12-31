# CODEX PROMPT — PHASE 5B-1: GUI CORE, WORKERS & QUEUE (v1.4)

**Workspace:** D:\Kyouka-Asset-Explorer | **Runtime:** py -3.12, Windows 64-bit
**Prerequisite:** Phase 5A G8 PASS.
**Facts You May Rely On:**
- PySide6 is an optional dependency; install it as the gui extra and record the exact version.
- The GUI must never block its event thread on network, SQLite writes, FTS build, or Unity extraction.
- The catalog can have hundreds of thousands of rows; the tree shows folders only and the table is paginated.

**Allowed Files to Create/Modify:** pyproject.toml (gui extra only), src/kyouka/ui/workers.py, main_window.py, tree_panel.py, asset_table.py, queue_dock.py, tests/test_phase5b1_gui_core.py. Do not create context_drawer.py, delta_view.py, settings_dialog.py in this phase.

## 1. Scope

1. Install the optional gui extra only if PySide6 is not available; record exact version.
2. Implement ServiceWorker(QRunnable) with started/progress/finished/failed/cancelled signals and strong-reference tracking until completion.
3. Implement folder-only QTreeView and separate Smart Views. No asset-leaf explosion in the tree.
4. Implement paginated QTableView using canFetchMore/fetchMore and page size 500. Store selection as SelectionSpec, not Python object lists. Use core/selection.py for all job generation.
5. Implement dry-run disk preflight and queue dock with per-job Download/Extract/Convert states, Pause (preserve .part), Cancel (delete .part), Retry Failed, and logs.
6. MainWindow owns QThreadPool(self), never QThreadPool.globalInstance().
7. Shutdown: disable UI, request cancellation, wait for active workers. If waitForDone(5000) returns False, ignore/defer close and keep StateStore/MasterDB alive; close resources only after workers have actually completed. StateStore._closing is a final guard, not a replacement for worker quiescence. Use short HTTP connect/read timeouts and check cancellation per chunk.

## 2. Mandatory Tests

- Set QT_QPA_PLATFORM=offscreen before importing PySide6.
- Test folder-only tree, paginated fetchMore, SQL-backed SelectionSpec, and dry-run data.
- Test QThreadPool isolation and closeEvent defers while a worker is active; no DB handle is closed early.
- Reuse QApplication.instance() or create one; close window and process events before deleting temporary DB.
- Mark any external-process test slow.

## 3. Exit Gates

- Run Ruff if installed and non-slow tests.
- Run full offscreen GUI tests at exit gate.
- Confirm CLI --help still works without importing PySide6 in CLI mode.
- G8 report + Public Interface Summary; stop before Phase 5B-2.