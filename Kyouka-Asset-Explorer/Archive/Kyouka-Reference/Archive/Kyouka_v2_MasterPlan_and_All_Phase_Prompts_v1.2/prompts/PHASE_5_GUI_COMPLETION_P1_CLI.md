# CODEX PROMPT — PHASE 5: PYSIDE6 DESKTOP GUI, P1 UTILITIES & CLI (`v1.2`)

**Baseline:** `KAE-UNIFY-004` (`v1.2`) + `02_PHASE0_VERIFIED_BASELINE.md` + `03_SHARED_CODEX_RULES_AND_CONTRACTS.md`
**Workspace:** `D:\Kyouka-Asset-Explorer` | **Runtime:** `py -3.12` (64-bit Windows)
**Prerequisite:** Phase 4 Exit Report PASS.
**Pre-Flight Install Gate:** Phase 0b confirmed `PySide6` is not yet installed. Before coding UI modules, verify `py -3.12 -c "import PySide6"` and if missing, install `PySide6` (`py -3.12 -m pip install "PySide6>=6.7"`) and record the exact installed version in the Exit Report.
**Scope:** Complete 3-panel English PySide6 GUI, ordered `closeEvent()` teardown, P1 read-only raw DB export (`export_raw_rows()`), P1 local extracted FTS5 (`extracted_fts.py`), P1 read-only BepInEx guard (`bepinex_guard.py`), and P1 headless CLI (`cli.py` + `main.py` dispatch).
**Hard Stop:** Do NOT implement Phase 6 (`media_ops.py` external tools, PyInstaller packaging, `THIRD_PARTY_NOTICES.md`, or `2.0.0` version bump).

---

## 1. Implementation Requirements

### 1.1 P1 Core Utilities (Complete Before GUI Wiring)
1. **`src/kyouka/db/master_db.py` — P1 Read-Only Raw DB Export (`export_raw_rows()`):**
   - Export arbitrary `master.db` table rows or query results to **UTF-8 BOM CSV**, **raw JSON**, or **raw `INSERT`-only SQL** (strictly NO `*_translation` columns, NO carry-over, NO `reinject-db`).
2. **`src/kyouka/db/extracted_fts.py` — P1 Local Extracted Text Search (Layer 3):**
   - Index locally decoded story/subtitle files into `fts_extracted_text` via `StateStore` single writer.
   - **Deduplication Rule:** Before inserting `(logical_path, md5_hash, source_kind, output_path, content)`, delete any pre-existing row in `fts_extracted_text` matching `(logical_path, md5_hash)` so re-running extraction/conversion never creates duplicate hits.
   - Support FTS5 `trigram` search (`>= 3` chars) + escaped `LIKE` fallback (`< 3` chars). Clearly label scope as local downloaded files only.
3. **`src/kyouka/context/bepinex_guard.py` — P1 Read-Only Duplicate Badge:**
   - Scan optional user-configured `config.paths.bepinex_redirect_dir` (read-only; no-op if unconfigured or missing).
   - Match ONLY via **exact case-insensitive basename** (e.g., `storydata_4010078.unity3d`). NO fuzzy suffix matching and NO renaming/redirection actions.

### 1.2 `src/kyouka/main.py` & `src/kyouka/cli.py` (CLI-First Dispatch Without `PySide6`)
1. **`src/kyouka/main.py`:**
   - Call `multiprocessing.freeze_support()` FIRST at entry.
   - If `len(sys.argv) > 1` (including `--help`, `-h`, `--version`, `sync`, `delta`, `fetch`), dispatch directly to `kyouka.cli:run_cli(sys.argv[1:])` **WITHOUT importing `PySide6`**.
   - Only when `len(sys.argv) == 1` (no CLI arguments), lazy-import `kyouka.ui.main_window` and launch the PySide6 desktop GUI.
2. **`src/kyouka/cli.py` (Minimal P1 Headless CLI):**
   - `kyouka sync [--db] [--force]`: Syncs CDN catalog (and optionally checks/updates `master.db` when `--db` is passed).
   - `kyouka delta report [--format md|csv|json] [--out <path>] [--acknowledge]`: Prints/exports unified delta report and optionally acknowledges baseline when `--acknowledge` is explicitly passed.
   - `kyouka fetch [--preset <name> | --filter <pattern>] [--stop-at download|extract|convert] [--handoff] [--dry-run] [--allow-bulk] [--yes]`:
     - Loads named presets strictly from `config/presets.json` (`delta-text`, `delta-textures`, `delta-handoff` — NO whole-catalog `story` preset per `T5`).
     - **T5 Bulk Guard:** If selected new/total download exceeds `500 MB`, abort with an English warning unless BOTH `--allow-bulk` AND `--yes` are explicitly provided (or `--dry-run` is passed).

### 1.3 PySide6 3-Panel Desktop GUI (`src/kyouka/ui/`) — Strictly English (`G4`)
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
8. **`main_window.py` (Ordered `closeEvent()` Teardown — `A4`):**
   - Top toolbar: DB status + `[Check/Update DB]`, CDN status + `[Sync CDN]`, `[Delta: N New]`, Unified Search Bar (`[Catalog | DB -> CDN | Extracted]` + `[ ] Include DB-only`), `[Export Raw DB]`, `[Settings]`.
   - `closeEvent()` executes in exact order:
     1. Disable interactive controls and show closing status.
     2. Signal cancellation to all active workers and FTS5 builder.
     3. `QThreadPool.globalInstance().waitForDone(5000)`.
     4. Shut down `PipelineRunner` `ProcessPoolExecutor`.
     5. Wait for active `MasterDB` readers via `exclusive()` / close.
     6. Call `StateStore.close()` (closes all thread-local readers + `wal_checkpoint(TRUNCATE)`).
     7. Call `MasterDB.close()` and accept close event.

---

## 2. Mandatory Automated Tests (`tests/test_phase5_*.py`)

1. `test_phase5_p1_utils.py`:
   - `export_raw_rows()` outputs valid UTF-8 BOM CSV, raw JSON, and `INSERT`-only SQL (zero `*_translation` columns).
   - `extracted_fts.py` deduplicates `(logical_path, md5_hash)` on re-index and matches JP substrings + `<3`-char escaped `LIKE`.
   - `bepinex_guard.py` matches exact case-insensitive basename ONLY and rejects fuzzy suffix/partial matches.
2. `test_phase5_cli.py`:
   - Subprocess check verifying `py -3.12 -m kyouka --help` and `--version` succeed WITHOUT importing `PySide6` (assert `"PySide6" not in sys.modules` in in-process dispatch test).
   - Verify `kyouka sync --db`, `kyouka delta report --acknowledge`, and `kyouka fetch` T5 `>500 MB` bulk refusal without `--allow-bulk --yes` (and pass with `--dry-run`).
3. `test_phase5_gui_smoke.py`:
   - Set `os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")` at top of test module before importing `PySide6`.
   - Instantiate `MainWindow` against synthetic `StateStore` + synthetic `MasterDB`, verify folder-only tree, paginated center table (`canFetchMore`/`fetchMore`), Context Drawer 3 tabs, Delta view, Settings dialog preserving nested JSON keys, and clean `closeEvent()` teardown with zero leaked handles.

---

## 3. Phase 5 Exit Gates & Report (`G8`)

Run in Windows PowerShell:
- `$env:QT_QPA_PLATFORM='offscreen'; py -3.12 -m pytest -v` (all Phase 1–5 tests green).
- `py -3.12 -m kyouka --help` (clean English help; zero GUI window spawned).
- Output standardized `G8` Exit Report (including installed `PySide6` version) and STOP before Phase 6.
