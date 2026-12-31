# CODEX PROMPT — PHASE 5B: PYSIDE6 3-PANEL DESKTOP GUI (`v1.3`)

**Baseline:** `KAE-UNIFY-004` (`v1.3`) + `02_PHASE0_VERIFIED_BASELINE.md` + `03_SHARED_CODEX_RULES_AND_CONTRACTS.md`
**Workspace:** `D:\Kyouka-Asset-Explorer` | **Runtime:** `py -3.12` (64-bit Windows)
**Prerequisite:** Phase 5A Exit Report PASS.
**Pre-Flight Install Gate:** Phase 0b confirmed `PySide6` is not yet installed. Before coding UI modules, verify `py -3.12 -c "import PySide6"` and if missing, install `PySide6` (`py -3.12 -m pip install "PySide6>=6.7"`) and record the exact installed version in the Exit Report.
**Scope:** Complete 3-panel English PySide6 desktop GUI (`src/kyouka/ui/*`), UI wiring for `extracted_fts.py` (conversion hook + `[Reindex Local Extracted]`), ordered `closeEvent()` teardown, and offscreen Qt smoke tests.
**Hard Stop:** Do NOT implement Phase 6 (`media_ops.py` external tools, PyInstaller packaging, `THIRD_PARTY_NOTICES.md`, or `2.0.0` version bump).

---

## 1. Implementation Requirements

### 1.1 PySide6 3-Panel Desktop GUI (`src/kyouka/ui/`) — Strictly English (`G4`)
1. **`workers.py` (`A4`):**
   - `ServiceWorker(QRunnable)` with Qt signals (`started`, `progress`, `finished`, `failed`, `cancelled`).
   - Track active worker instances in a strong-reference set on `MainWindow` until `finished`/`failed` fires (prevents Qt/Python premature GC crashes).
2. **`tree_panel.py` (Left Panel ~17%):**
   - Top section: Deterministic `QTreeView` showing **folder/group nodes ONLY** (manifest groups, virtual subfolders from `tree_rules.json`, Raw CDN Path toggle). NEVER insert 100k leaf asset rows into `QTreeView`.
   - Bottom section: Separate DB-Assisted **Smart Views** list (*New & Modified Delta*, *Database-Linked Assets* via cached `resolver.build_reverse_index()`, *Stories*, *Textures & UI*, *Movies [Opt-In]*).
3. **`asset_table.py` (Center Panel ~63%):**
   - Paginated `QTableView` (`QAbstractTableModel` implementing `canFetchMore()` / `fetchMore()`, page size from `config.ui.page_size` = 500).
   - Columns: Checkbox, Asset Name, Resolved Context (O(1) from reverse index), Class, Size, CDN Status, Local Stage, BepInEx Badge.
   - **SQL-Backed Selection Specs:** Checking a folder/group stores a selection specification (`folder/filter + explicit include/exclude sets`) rather than materializing 100k Python objects on the UI thread.
   - Includes **Dry-Run Preflight Dialog** displaying file count, verified cached bytes, new download bytes, and free disk space on both `cache_dir` and `workspace_dir` before queueing.
4. **`context_drawer.py` (Right Panel ~20%, Collapsible):**
   - 3 tabs: `Context` (verified DB records, related assets, thumbnail/text snippet for downloaded files, `First Observed` / `Last Observed`), `Glossary Legend` (searchable codenames + auto-decoded prefixes), `Raw Metadata` (exact CDN path, pool, manifest, `md5_hash`, `url_hash`, size, local paths, explicit `Provenance`).
5. **`delta_view.py`:**
   - Combined "What's New" view showing independent CDN Delta + DB Delta tabs, prominent **Mass-Change Warning** banner when triggered, selective delta queueing (Text/Textures prioritized; Movies unchecked by default), **Acknowledge Baseline** button, and Export Report + P1 Raw DB Delta Export actions.
6. **`queue_dock.py`:**
   - Bottom dock with per-job progress bars (`Download` / `Extract` / `Convert`), **Pause** (keeps `.part`), **Cancel** (deletes `.part`), **Retry Failed**, and English log pane.
7. **`settings_dialog.py`:**
   - Edits paths (`master_db`, `cache_dir`, `workspace_dir`, `handoff_dir`, `bepinex_redirect_dir`), concurrency (`download_workers`, `pipeline.max_workers`, `use_process_pool`), default `stop_at` per asset class, and external tool paths while **preserving canonical nested JSON structure** and unknown keys in `config/settings.json`.
8. **`main_window.py` (`launch_gui()` + `extracted_fts` Hook + Ordered `closeEvent()` Teardown — `A4`, `C4`):**
   - Top toolbar: DB status + `[Check/Update DB]`, CDN status + `[Sync CDN]`, `[Delta: N New]`, Unified Search Bar (`[Catalog | DB -> CDN | Extracted]` + `[ ] Include DB-only` + `[Reindex Local Extracted]`), `[Export Raw DB]`, `[Settings]`.
   - **Layer 3 Hook (`C4`):** When a `ServiceWorker` finishes a pipeline `convert` job for `story`/`subtitle` assets, schedule background indexing into `extracted_fts.py` from `MainWindow` (preserving the `pipeline/ -> db/` isolation boundary).
   - `closeEvent()` executes in exact order:
     1. Disable interactive controls and show closing status.
     2. Signal cancellation to all active workers and FTS5 builder.
     3. `QThreadPool.globalInstance().waitForDone(5000)`.
     4. Shut down `PipelineRunner` `ProcessPoolExecutor`.
     5. Wait for active `MasterDB` readers via `exclusive()` / close.
     6. Call `StateStore.close()` (closes all thread-local readers + `wal_checkpoint(TRUNCATE)`).
     7. Call `MasterDB.close()` and accept close event.
   - Verify `src/kyouka/main.py` launches `kyouka.ui.main_window:launch_gui()` cleanly when `len(sys.argv) == 1` while STILL never importing `PySide6` when CLI arguments are provided.

---

## 2. Mandatory Automated Tests (`tests/test_phase5b_gui_smoke.py`)

1. Set `os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")` at the top of the test module before importing `PySide6`.
2. Instantiate `MainWindow` against synthetic `StateStore` + synthetic `MasterDB`, verify:
   - Folder-only `QTreeView` (no 100k leaf rows) + separate Smart Views.
   - Paginated center `QTableView` (`canFetchMore`/`fetchMore`) + SQL-backed selection spec + Dry-Run preflight dialog data.
   - Context Drawer 3 tabs (`Context`, `Glossary Legend`, `Raw Metadata`).
   - Delta View (CDN + DB tabs, mass-change banner, acknowledge action).
   - Settings Dialog preserving canonical nested JSON keys and unknown keys on save.
   - Clean `closeEvent()` teardown with zero leaked handles and zero `WinError 32` when unlinking temporary SQLite files afterward.

---

## 3. Phase 5B Exit Gates & Report (`G8`)

Run in Windows PowerShell:
- `$env:QT_QPA_PLATFORM='offscreen'; py -3.12 -m pytest -v` (all Phase 1–5B tests green).
- `py -3.12 -m kyouka --help` (clean English help; zero GUI window spawned; zero `PySide6` import).
- Output standardized `G8` Exit Report (including installed `PySide6` version and Section 6 Public Interface Summary) and STOP before Phase 6.
