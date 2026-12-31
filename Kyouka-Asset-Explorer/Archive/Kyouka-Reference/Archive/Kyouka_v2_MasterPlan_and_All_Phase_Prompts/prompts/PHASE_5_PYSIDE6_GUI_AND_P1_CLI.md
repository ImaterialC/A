# CODEX EXECUTION PROMPT — PHASE 5: PYSIDE6 3-PANEL GUI & P1 DATAMINE UTILITIES

**Master Spec:** `01_MASTER_PLAN_KAE_UNIFY_004.md`  
**Verified Baseline:** `02_PHASE0_VERIFIED_BASELINE.md`  
**Shared Contracts:** `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` (ALL rules G1–G8 & DDL apply)  
**Target Workspace:** `D:\Kyouka-Asset-Explorer` (`py -3.12`, Windows 64-bit)

---

## Phase 5 Boundary & Prerequisite Check (Strict — G1)
- Prerequisite 1: Phases 1–4 tests green.
- Prerequisite 2 (**PySide6 Install Gate**): Phase 0 T7 noted `PySide6` was not yet installed in local Python 3.12.10. Check `py -3.12 -c "import PySide6"` first; if missing, run `py -3.12 -m pip install "PySide6>=6.7.0"` and record the installed version (if offline/install fails, STOP and report per G2).
- Execute **Phase 5 ONLY**: complete strictly English PySide6 3-panel desktop GUI over the UI-agnostic core, plus all P1 utilities (Read-Only Raw DB Export, Local Extracted Text FTS5 Search, Read-Only BepInEx Guard Badge, and Minimal Headless CLI).
- Do **NOT** implement P2 external Movie/Audio subprocess wrappers or Windows packaging (Phase 6).
- **CUT / PARKED Enforcement (G3):**
  - ZERO translation/CAT/repack/`reinject-db` UI.
  - Bulk "Download All Stories for Text Index" preset is **PARKED** (2.23 GB per T5) — do NOT add it.
  - ZERO SQL queries, HTTP requests, or `UnityPy` calls directly inside Qt widget classes (`ui/` calls services exclusively via `ui/workers.py`).

---

## Phase 5 Tasks

### Step 1 — P1 Core Utilities (`db/`, `context/`, `pipeline/`, `cli.py`) (Commit 1)
1. **P1 Read-Only Raw DB Export (add to `src/kyouka/db/master_db.py`):**
   - `export_raw_table(table_name, out_dir, fmt="csv"|"json"|"sql")` and `export_raw_rows(rows, out_path, fmt="csv"|"json")`.
   - UTF-8 with BOM (`utf-8-sig`) for CSV (Excel-safe JP rendering).
   - **Strict Guard:** Raw database columns ONLY — strictly ZERO `*_translation` columns, ZERO translation carry-over, ZERO re-inject.
2. **P1 Local Extracted Text FTS5 Search (`src/kyouka/pipeline/extracted_fts.py`):**
   - Indexes ONLY locally extracted/converted story `.txt` and subtitle `.json` files into `state.sqlite` `fts_extracted_text` (`trigram` tokenizer + `<3`-char `LIKE` fallback).
   - Updates incrementally via `StateStore` single-writer queue whenever `PipelineRunner` finishes converting a local text asset (plus manual "Reindex Local Extracted Folder" action).
3. **P1 Read-Only BepInEx Guard Badge (`src/kyouka/context/bepinex_guard.py`):**
   - Port read-only scanner from `git show legacy-v1-archive:modules/bepinex_guard.py` (92 lines).
   - Scans optional configured `RedirectedResources` directory and returns read-only status (`ALREADY IN PATCH` / `NEW` / `Inactive`). Zero patching, zero renaming, zero writes to BepInEx.
4. **P1 Minimal Headless CLI (`src/kyouka/cli.py` & `src/kyouka/main.py`):**
   - `src/kyouka/cli.py`: `argparse` commands calling core services directly (NEVER imports `PySide6`):
     - `kyouka sync` (runs A2 version finder + atomic manifest sync + prints snapshot summary)
     - `kyouka delta report --out <path> [--format md|csv|json]` (exports delta report from acknowledged baseline)
     - `kyouka fetch --preset <text|textures|story|delta-text> [--stop-at download|extract|convert] [--dry-run] [--handoff]`
   - `src/kyouka/main.py`: Calls `multiprocessing.freeze_support()` first; if CLI subcommand provided, dispatches `cli.py`; otherwise launches PySide6 `MainWindow`.

### Step 2 — Qt Worker Bridge & Main 3-Panel Window (`src/kyouka/ui/`) (Commit 2)
1. `workers.py`:
   - `ServiceWorker(QRunnable)` + `WorkerSignals(QObject)` (`started`, `progress`, `log`, `finished`, `error`).
   - Enforces A4: **ZERO cross-thread UI calls**; workers emit signals only; clean cooperative `cancel_event` and `QThreadPool.waitForDone()` on window close.
2. `main_window.py`:
   - English window title: `Kyouka Asset Explorer v2`.
   - **Top Toolbar:**
     - `Master DB: <version|Missing>` + `[Check / Update DB]`
     - `CDN: <TruthVersion|Not Synced>` + `[Sync CDN]`
     - `[Delta Center (N)]` toggle button
     - Unified Search Bar: Scope combo `[Catalog | DB -> CDN | Local Extracted]` + search input + `[Search]` + opt-in `[ ] Include DB-only text` (visible in `DB -> CDN` scope, default OFF)
     - `[Export Raw DB...]` (P1 read-only raw export dialog) + `[Settings]`
   - **3-Panel `QSplitter`** with default ratio **`17%` Left | `63%` Center | `20%` Right (Collapsible)** + toggle button to collapse/expand Right Context Drawer.
   - **Bottom `QDockWidget`** for Operation Queue & Logs.
   - Clean `closeEvent()` canceling active workers, flushing `StateStore` single-writer queue, closing `MasterDB`, and shutting down `ProcessPoolExecutor`.

### Step 3 — Panels, Views & Dialogs (`src/kyouka/ui/`) (Commit 3)
1. `tree_panel.py`:
   - Lazy-loaded `QTreeView` with tri-state folder/subtree checkboxes.
   - Two clearly labeled sections: **Catalog Tree** (Pool -> Official Manifest -> `tree_rules.json` prefix group, with toolbar toggle `[Raw CDN Path View]`) and **Smart Views** (*New & Modified Delta*, *Database-Linked Assets*, *Stories*, *Textures & UI*, *Movies [Opt-In]*, *Audio [Opt-In]*).
   - Displays per-node file count and total size.
2. `asset_table.py`:
   - `QAbstractTableModel` + sort/filter proxy for smooth handling of 100k+ entries (default text-first ordering).
   - Columns: `Select | Asset Name | Resolved Context | Class | Size | CDN Status | Local Stage | BepInEx`.
   - Quick filter bar (`Text`, `Texture`, `Movie`, `Audio`, `New`, `Modified`, `Downloaded`, `Unknown`).
   - **Dry-Run Preflight Dialog:** Always shown before queueing downloads (`selected_count`, `already_cached`, `new_download_bytes`, `free_disk_bytes`, low-disk warning, `stop_at` selector, `[ ] Also export RAW .unity3d to Misora handoff`).
   - Context menu: `Download Only`, `Download & Extract`, `Download, Extract & Convert`, `Export Raw to Misora Handoff`, `Reprocess Local (Extract / Convert)`, `Open Output Folder`.
   - In `DB -> CDN` Search Results mode: displays entity-grouped hits (`[Unit] ...`, `[Story] ...`) with `DB Reference Only` non-queueable badges and one-click `Jump to Tree` / `Queue Download`.
   - In `Local Extracted` mode: displays clear banner *"Searches locally downloaded & extracted text only."*
3. `context_drawer.py`:
   - Collapsible 3-tab `QTabWidget`:
     - **Context:** Resolved DB metadata, related CDN assets (clickable to jump), `First Observed: Snapshot <ver>`, verified DB schedule fields (tagged `DATABASE`), provenance badges, small thumbnail preview ONLY if downloaded texture exists, or short text preview if locally decoded.
     - **Glossary Legend:** Searchable codename table (`config/glossary.json`) + matched prefixes for selected asset.
     - **Raw Metadata:** `logical_path`, `manifest_name`, `pool`, `md5_hash`, `url_hash`, `size`, `first_seen_version`, `last_seen_version`, local cache/workspace paths, and provenance list.
4. `delta_view.py`:
   - Combined **"What's New"** view (CDN Delta tab/pane + Master DB Row Delta tab/pane, fully independent per A7).
   - Prominent **Mass-Change Warning Banner** when triggered.
   - One-click actions: `[Queue Text & Texture Delta]` (Movies/Audio unchecked by default, runs Dry-Run modal), `[Acknowledge CDN Baseline]`, `[Acknowledge DB Baseline]`, `[Export Delta Report (MD/CSV/JSON)]`, and `[Export Raw DB Delta (Read-Only)]`.
5. `queue_dock.py`:
   - Live job table with per-stage progress (`Download` / `Extract` / `Convert`), `[Pause/Cancel]`, `[Retry Failed]`, and scrollable English log output.
6. `settings_dialog.py`:
   - Editable paths (`workspace_dir`, `handoff_dir`, `master_db`, optional `bepinex_dir`, optional P2 `usmtoolkit_exe`/`ffmpeg_exe`/`vgmstream_exe`), `max_workers`, default `stop_at` per asset class, `Keep Raw Originals`, and `Use ProcessPoolExecutor` toggle. Saves to `config/settings.json`.

---

## Step 4 — Mandatory Tests (`tests/test_phase5_*.py`) (Commit 4)
1. `tests/test_phase5_raw_db_export.py`: Verifies raw CSV (UTF-8 BOM), JSON, and SQL exports contain raw DB columns ONLY and explicitly asserts zero `*_translation` headers.
2. `tests/test_phase5_local_extracted_fts.py`: Verifies Layer 3 FTS5 indexes ONLY locally extracted/converted text files and matches both `>=3`-char Japanese trigram and `<3`-char `LIKE` fallback.
3. `tests/test_phase5_bepinex_guard.py`: Tests read-only `RedirectedResources` detection without writing any files to the BepInEx directory.
4. `tests/test_phase5_cli_minimal.py`: Tests `kyouka sync`, `kyouka delta report`, and `kyouka fetch --preset --dry-run` against mocked services and verifies `cli.py` imports zero `PySide6` modules.
5. `tests/test_phase5_gui_smoke.py`: Runs headless (`QT_QPA_PLATFORM=offscreen`): instantiates `MainWindow` with synthetic catalog + delta + DB resolver fixtures, verifies 3-panel layout, Context Drawer 3 tabs, Delta view mass-change banner, Dry-Run modal calculation, and clean `close()` teardown with zero leaked threads or exceptions.

---

## Exit Gate & Report (G8)
Run and report exact outputs of:
1. `py -3.12 -m compileall -q src tests` (exit 0).
2. `QT_QPA_PLATFORM=offscreen py -3.12 -m unittest discover -s tests -v` (100% PASS across Phases 1–5).
3. `git status` confirming zero runtime/game artifacts tracked.

STOP after delivering the English Phase 5 Exit Report.
