# KAE-UNIFY-004 — COMPLETE CODEX EXECUTION PROMPT SUITE (PHASES 1–6 DRAFT)

**Document ID:** KAE-UNIFY-004-PROMPTS-DRAFT
**Date:** 2026-11-30
**Status:** DRAFT FOR FULL-SEQUENCE AUDIT (Slots `{{P0_...}}` populated strictly from Phase 0 Exit Report)
**Target Runner:** Local Codex (`py -3.12`, Windows, 64-bit)
**Master Architecture Reference:** `KAE-UNIFY-004_MASTER_DRAFT.md`

---

## 0. Phase 0 Verified Slot Registry (Fill Before Phase 1 Execution)
Every prompt below references ONLY these verified outputs from Phase 0 so zero assumptions enter production code:

| Placeholder | Source Task | Value Filled From Phase 0 Exit Report |
| :--- | :--- | :--- |
| `{{P0_TRUTH_VERSION_URL_PATTERN}}` | T2 | Verified JP manifest URLs for `AssetBundles`, `Sound`, `Movie` |
| `{{P0_STORY_PATH_TEMPLATE}}` | T2 | Verified story path pattern(s) in `storydata2_assetmanifest` |
| `{{P0_ROBONINON_PROTOCOL}}` | T3 | Verified HEAD/GET headers, version regex, and magic bytes |
| `{{P0_HASH_RULES_BY_POOL}}` | T4 | Verified URL hash column (`col2`) and integrity checksum column/rule per pool |
| `{{P0_TEXT_INDEX_DECISION}}` | T5 | Owner decision (`APPROVED` or `PARKED`) for P1 "Build Local Text Index" preset |
| `{{P0_A1_VERIFIED_RULES}}` | T6 | Verified 1-hop & 2-hop SQL join rules (tables, columns, exact SQL, provenance) |
| `{{P0_CLEANUP_APPROVED}}` | T8 | Owner-approved cleanup commands (`OLD/`, `OLD2/`, `git rm --cached` `-wal`/`-shm`) |
| `{{P0_O1_HANDOFF_CONTRACT}}` | T9 | Confirmed `D1` contract (default `workspace/handoff/`, raw `.unity3d`, exact CDN filename) |
| `{{P0_O2_DB_OWNER_NOTE}}` | T9 | Downstream `master.db` patching owner note (or `PARKED` workflow gap) |

---

## Shared Codex Preamble (Prepend to Every Phase 1–6 Execution)
Apply these binding rules to EVERY phase below:

1. **Single-Phase Discipline (G1):** Execute ONLY the assigned phase. Do NOT start the next phase until all exit criteria and tests pass and the owner approves.
2. **Stop-and-Report (G2):** If any dependency, schema, or test assumption fails, STOP and report exact traceback/evidence. Zero silent workarounds.
3. **Locked Stack & Scope (G3):**
   - Python 3.12 (`>=3.11, <3.15`), `PySide6` (Qt 6, LGPL onedir), `UnityPy==1.25.x` (`FALLBACK_UNITY_VERSION = "6000.0.58f2"`), `requests`, `Pillow`, `sqlite3`.
   - Plain modules + simple dict dispatch (no ABC/plugin ceremony, no async `httpx`, no second language, no query DSL).
   - **CUT List (Never Implement):** translation editors, CAT exports (`*_translation`, Crowdin/Weblate/ParaTranz), translation carry-over, `reinject-db` (`master_patched.db`), bundle repacking UI, `asset_registry.py` / BepInEx redirection renaming, watch-rule auto-queue, deep bundle object delta, OCR, perceptual image diff, remote content search over undownloaded CDN bundles.
4. **English-Only Standard (G4):** All UI strings, dialogs, tooltips, logs, CLI output, comments, docstrings, and docs strictly in English. Japanese allowed ONLY in game data/test fixtures.
5. **Quota & Context Discipline:** Read only the files explicitly scoped to the current phase. Never dump raw manifests, `master.db`, or `D:\Misora-Editor\misora.py` into context.
6. **Git Hygiene (G7):** One logical change per commit; NEVER commit `master.db`, `.unity3d`, `.usm`, `.acb`, `.awb`, `-wal`/`-shm`, `data/`, `workspace/`, or `tools/`.
7. **Exit Report Format (G8):** End every phase with: (a) files created/modified, (b) exact test command & pass/fail counts, (c) deviations from spec (must be zero or approved), (d) blockers/open items.

---

## PHASE 1 PROMPT — Repo Cleanup, Clean Scaffold & CDN Catalog Core

### Objective
Execute owner-approved cleanup of `D:\Kyouka-Asset-Explorer` (after verifying Phase 0 archive tag `legacy-v1-archive` and external zip exist), scaffold the clean `src/kyouka/` package, and implement the complete offline/online **CDN Catalog Core** (version discovery, verified 2-hash manifest parsing, atomic staging snapshots, virtual folder tree, and Catalog Search).

### Prerequisites (Gate Check)
- Verify `git tag -l legacy-v1-archive` exists AND external zip backup is present before deleting anything (G5).
- Inputs injected from Phase 0: `{{P0_CLEANUP_APPROVED}}`, `{{P0_TRUTH_VERSION_URL_PATTERN}}`, `{{P0_HASH_RULES_BY_POOL}}`, `{{P0_STORY_PATH_TEMPLATE}}`.

### Tasks
1. **Repo Cleanup & Hygiene (Separate First Commit):**
   - Harden `.gitignore` first: block `*.db`, `*.db-shm`, `*.db-wal`, `*.sqlite*`, `*.unity3d`, `*.usm`, `*.acb`, `*.awb`, `data/`, `workspace/`, `tools/`, `dist/`, `build/`.
   - Execute owner-approved `{{P0_CLEANUP_APPROVED}}`: remove `OLD/`, `OLD2/`, legacy root batch/entry scripts, and untrack `master.db-shm`/`master.db-wal` via `git rm --cached` (do NOT rewrite git history).
2. **Project Scaffold:**
   - Create `pyproject.toml` (Python `>=3.11,<3.15`, deps: `PySide6`, `UnityPy>=1.25.0,<1.26.0`, `requests`, `Pillow`), `launch_kyouka.bat` (`py -3.12`), and `src/kyouka/__init__.py` (single `__version__ = "2.0.0-dev"` source).
   - Create default config files: `config/settings.default.json`, `config/tree_rules.json` (deterministic filename/prefix rules for flat `a/` paths), `config/glossary.json` (ported from legacy `modules/glossary.py`), `config/user_labels.json` (empty template).
3. **Core Models & State Store (`src/kyouka/core/`):**
   - `config.py`: Typed settings loader with configurable workspace/data/handoff/tool paths.
   - `models.py`: Dataclasses for `ManifestEntry`, `SnapshotInfo`, `TreeNode`, `Provenance` (`DATABASE`, `GLOSSARY`, `CDN_MANIFEST`, `UNITY_METADATA`, `USER_OVERRIDE`, `UNKNOWN`).
   - `state_store.py`: SQLite `data/state.sqlite` configured with `PRAGMA journal_mode=WAL`, `PRAGMA busy_timeout=10000`, and a **single-writer queue** abstraction so all writes execute serially on one dedicated writer thread. Create tables `cdn_snapshots`, `cdn_entries` (with indexes on `(snapshot_id, manifest_name)`, `(snapshot_id, asset_class)`, `(pool, logical_path)`), `local_inventory`, and `db_versions`.
4. **CDN Version Discovery & Manifest Sync (`src/kyouka/cdn/`):**
   - `version_finder.py` (Amendment A2):
     1. Single `requests.get()` with browser User-Agent to `https://redive.estertion.win/last_version_jp.json`.
     2. Verify manifest endpoint responds at that `TruthVersion` (Akamai host, UnityPlayer User-Agent).
     3. Only if both fail, run bounded low-concurrency probing seeded from cached `versions.json`.
     4. If no `TruthVersion` is obtainable, fall back snapshot identity to `UTC timestamp + SHA-256 of manifest set`.
   - `manifest.py`:
     - Parse verified 2-hash manifest layout using `{{P0_HASH_RULES_BY_POOL}}` and classify asset classes (`story`, `subtitle`, `text`, `texture`, `movie`, `audio`, `other`) using `{{P0_STORY_PATH_TEMPLATE}}` and manifest names.
     - Implement **atomic staging sync**: parse all fetched manifests into staging rows and commit the new `cdn_snapshots` row ONLY when all pools succeed (partial failure rolls back cleanly).
     - Implement **silent first baseline**: if `cdn_snapshots` is empty, automatically set `acknowledged_at = fetched_at` on snapshot #1.
     - Support manual local manifest CSV import as an offline fallback.
     - Build **lazy-loadable virtual tree queries** strictly from official manifest names + `config/tree_rules.json` (plus raw path mode). `master.db` MUST NOT re-parent tree nodes.
     - Implement **Catalog Search** (Layer 1): indexed SQL search over `logical_path`, `manifest_name`, embedded IDs, and glossary terms.

### Mandatory Tests (`tests/test_phase1_*.py` — Synthetic Fixtures Only)
- `test_manifest_parser`: validates 2-hash column parsing, malformed row handling, asset class tagging, and path traversal rejection (`../`).
- `test_atomic_staging_and_first_baseline`: verifies first sync auto-acknowledges; simulated mid-sync failure leaves zero partial snapshot rows; second sync leaves `acknowledged_at IS NULL`.
- `test_virtual_tree_and_catalog_search`: verifies deterministic grouping via `tree_rules.json`, raw-path toggle parity, and Catalog Search over synthetic 10,000-row fixture (< 100 ms query check).
- `test_state_store_single_writer`: verifies concurrent worker write submissions complete cleanly with zero `database is locked` errors.

### Exit Criteria
- Clean git tree (zero `OLD/`, `OLD2/`, `-wal`/`-shm`); all Phase 1 unit tests pass; `py -3.12 -m compileall -q src tests` exits 0; Phase 1 Exit Report delivered.

---

## PHASE 2 PROMPT — Master DB Integration, FTS5 Trigram & A1 Context Engine

### Objective
Implement safe immutable `master.db` reading, the hardened `roboninon.win` updater, background SQLite FTS5 `trigram` indexing, the Phase-0-verified 1-hop/2-hop **DB -> CDN Resolver (Search Layer 2)**, glossary annotator, and the UI-agnostic data provider for the **Context Drawer**.

### Prerequisites (Gate Check)
- Phase 1 exit criteria green.
- Inputs injected from Phase 0: `{{P0_ROBONINON_PROTOCOL}}`, `{{P0_A1_VERIFIED_RULES}}`, `{{P0_STORY_PATH_TEMPLATE}}`.

### Tasks
1. **Immutable Master DB Reader (`src/kyouka/db/master_db.py`):**
   - Port schema discovery and `CATEGORY_RULES` from legacy `modules/db_explorer.py` (strip out `*_translation` CSV logic and `reinject_json_translations` completely).
   - Open `data/db/master.db` strictly via `file:<path>?mode=ro&immutable=1`. Provide explicit `close()` and `reopen()` methods for Windows atomic swaps.
   - Confirm zero `-wal`/`-shm` sidecars are ever created next to `master.db`.
2. **Hardened `roboninon.win` Updater (`src/kyouka/db/updater.py`):**
   - Port and harden `NewDataMiner/db_updater.py` using verified `{{P0_ROBONINON_PROTOCOL}}`:
     - Lightweight `HEAD` check (browser UA) extracting remote version, `ETag`, `Last-Modified`, `Content-Length` without downloading the DB.
     - Streamed download to `data/db/master.db.downloading` -> validate magic bytes, minimum size, `PRAGMA quick_check`, table count (`>= 50`), and core tables (`unit_data`, `story_detail`).
     - Close active `master_db` connection -> move old DB to `data/db/history/master_<ver_or_utc>.db` -> atomic `os.replace()` -> record in `state.sqlite` `db_versions` -> reopen `master_db` (`immutable=1`).
     - Keep `master.db` update lifecycle 100% independent from CDN sync (A7).
3. **Background FTS5 `trigram` Index (`src/kyouka/db/fts_index.py`):**
   - Build `fts_db_text` inside `state.sqlite` keyed by `master.db` SHA-256.
   - Runs asynchronously in a cancellable background worker with progress callbacks; rebuilds ONLY when `master.db` SHA-256 changes; never blocks app startup.
   - Search helper automatically uses FTS5 `trigram` for queries `>= 3` characters and falls back to background `LIKE` for queries `< 3` characters (e.g., 1–2 Kanji characters).
4. **Verified 1-Hop & 2-Hop DB -> CDN Resolver (`src/kyouka/db/resolver.py`):**
   - Implement ONLY the verified rules from `{{P0_A1_VERIFIED_RULES}}` as a small, declarative rule table (no graph engine; any unverified rule stays `DISABLED`).
   - Tighten `NewDataMiner/resource_cross_ref.py`: NEVER assign `CONFIRMED` from loose substring matching. Tag every fact with explicit provenance (`DATABASE`, `GLOSSARY`, `CDN_MANIFEST`, `USER_OVERRIDE`, `UNKNOWN`).
   - **Anti-404 Manifest Verification:** Cross-check every resolved CDN candidate against the active `cdn_entries` snapshot in `state.sqlite`. Missing candidates receive badge `DB Reference Only` and `queueable = False`.
   - Hide pure DB-only hits (tables with no CDN link) behind `include_db_only: bool = False`.
   - Group results by DB entity (`[Unit] Name (ID)`), ordered **Text -> Texture -> Audio/Movie**.
5. **Context & Glossary Engine (`src/kyouka/context/`):**
   - `glossary.py`: Load `config/glossary.json` + 6-digit Unit / 7-digit Story ID decoders.
   - `annotator.py`: Build the structured **Context Drawer payload** (3 sections: `Context`, `Glossary Legend`, `Raw Metadata`) for any selected CDN asset. Display `First Observed: Snapshot <ver>` (never fabricate release dates; show schedule dates ONLY if verified in `{{P0_A1_VERIFIED_RULES}}` and tagged `DATABASE`).

### Mandatory Tests (`tests/test_phase2_*.py` — Synthetic Fixtures Only)
- `test_master_db_immutable`: opens synthetic SQLite DB with `mode=ro&immutable=1`, runs queries, asserts zero `-wal`/`-shm` files created.
- `test_db_updater_atomic_swap`: mocked `roboninon.win` HEAD + streamed GET; verifies corrupted download is rejected without touching active DB, and valid download closes connection -> archives old DB to `history/` -> `os.replace()` succeeds cleanly on Windows.
- `test_fts5_trigram_japanese`: builds FTS5 index on synthetic mini-DB with Japanese strings (`ペコリーヌ`, `キョウカ`, 2-char Kanji `鏡華`); verifies both `>=3`-char FTS5 and `<3`-char `LIKE` fallback return exact hits.
- `test_resolver_a1_and_anti404`: tests verified 1-hop & 2-hop join rules against synthetic mini-DB + synthetic manifest snapshot; verifies manifest-present items are queueable, missing items are tagged `DB Reference Only` (`queueable=False`), and `include_db_only=False` suppresses non-CDN table noise.

### Exit Criteria
- All Phase 1 + Phase 2 tests pass; zero guessed SQL; `compileall` exits 0; Phase 2 Exit Report delivered.

---

## PHASE 3 PROMPT — Streaming Downloader, Decoupled Pipeline & Misora Handoff

### Objective
Build the hardened concurrent CDN downloader with hash-addressed raw cache, Dry-Run preflight, decoupled **Stop-Stage processing pipeline** (`download` / `extract` / `convert`) with crash-isolated extraction workers, offline reprocessing, and the verified `D1` **Misora-Editor RAW `.unity3d` handoff**.

### Prerequisites (Gate Check)
- Phase 2 exit criteria green.
- Inputs injected from Phase 0: `{{P0_HASH_RULES_BY_POOL}}`, `{{P0_O1_HANDOFF_CONTRACT}}`.

### Tasks
1. **Hardened Streaming Downloader (`src/kyouka/cdn/downloader.py`):**
   - Port & harden `NewDataMiner/downloader.py` using `requests.Session()` + `ThreadPoolExecutor(max_workers=4)`:
     - Explicit UnityPlayer User-Agent, retry with exponential backoff, configurable timeouts.
     - Streaming writes to `.part` temp file with HTTP `Range` resume support on interrupted transfers.
     - Verify integrity per `{{P0_HASH_RULES_BY_POOL}}` and exact byte size before atomic `os.replace()` into hash-addressed cache `data/cache/<pool>/<download_hash>`.
     - Clean up `.part` files cleanly on cancel/shutdown (A4).
     - Content-addressed deduplication: skip network fetch when verified cached file already exists; never overwrite older raw versions when a bundle is `MODIFIED`.
   - **Dry-Run Preflight Calculator:** Given selected entries, return exact `selected_count`, `already_cached_count`, `new_download_count`, `total_bytes`, `new_download_bytes`, `free_disk_bytes`, and `insufficient_disk_warning`.
2. **Decoupled Stop-Stage Pipeline (`src/kyouka/pipeline/`):**
   - `story_codec.py`: Port Kyouka v1's lossless ADV story codec (`modules/story_codec.py`) upgraded to `UnityPy==1.25.x` / `FALLBACK_UNITY_VERSION = "6000.0.58f2"`. Expose `decode` for datamine reading/search; keep `encode` in library strictly for byte-exact round-trip characterization tests (NO repack UI).
   - `subtitle_ops.py`: Extract `MonoBehaviour` `recordList` to structured `.json` (`startTime`, `endTime`, `text`).
   - `unity_ops.py`:
     - `extract` stage (no convert): unpack raw `TextAsset` bytes / raw `MonoBehaviour` dump; for `Texture2D`/`Sprite`, export lossless `.png` + `.meta.json` sidecar (format, dimensions, `path_id`, `m_Name`).
     - `convert` stage: run `story_codec` decode -> readable `.txt` or `subtitle_ops` -> `.json`.
   - `runner.py`:
     - Single per-job selector `stop_at = download | extract | convert` (configurable per asset class) + `keep_raw_originals: bool = True`.
     - Run CPU-heavy Unity/Pillow extraction inside a configurable `ProcessPoolExecutor` (`spawn` + `freeze_support()` safe on Windows, with a `use_process_pool: bool` fallback setting) so a native decoder crash on a corrupt bundle reports a failed job without terminating the GUI process.
     - Support **offline reprocessing**: run `extract` or `convert` directly on existing cached/local files with zero network requests.
     - Record every stage completion in `state.sqlite` `local_inventory` via the single-writer queue.
   - `handoff.py`: Implement `{{P0_O1_HANDOFF_CONTRACT}}` (`D1`) — copy/export unmodified RAW `.unity3d` bundles from hash cache to configurable `workspace/handoff/` preserving exact CDN filenames. Zero renaming, zero redirection logic (`C1`, `C2`).

### Mandatory Tests (`tests/test_phase3_*.py` — Synthetic Fixtures Only)
- `test_downloader_resume_and_hash`: local mock HTTP server testing Range resume after partial `.part`, checksum mismatch rejection, retry backoff, cache hit skip, and cancel temp-file cleanup.
- `test_dry_run_preflight`: verifies accurate cached vs new byte calculation and low-disk warning.
- `test_stop_stage_and_offline_reprocess`: verifies `download` -> `extract` -> `convert` independently, confirms raw cache file is never modified/overwritten on `MODIFIED` hash update, and verifies offline extract/convert makes zero HTTP calls.
- `test_story_codec_roundtrip`: byte-exact characterization test on synthetic ADV binary records.
- `test_handoff_d1`: verifies raw `.unity3d` bytes are copied unmodified with exact CDN filename and zero redirection prefixes.

### Exit Criteria
- All Phase 1–3 tests pass; `compileall` exits 0; Phase 3 Exit Report delivered.

---

## PHASE 4 PROMPT — Unified Independent Delta Engine (CDN + Master DB)

### Objective
Implement the flagship **Bundle-Level Delta Engine** with manual **Acknowledged Baseline**, **Mass-Change Warning**, independent **Master DB Row-Level Delta**, and exportable Markdown/CSV/JSON changelogs.

### Prerequisites (Gate Check)
- Phase 3 exit criteria green.

### Tasks
1. **CDN Bundle-Level Delta (`src/kyouka/delta/engine.py`):**
   - Identity key: `(pool, logical_path)`. Change signal: verified hashes + `size`.
   - Compare any `target_snapshot` (default: latest) against `baseline_snapshot` (default: latest snapshot where `acknowledged_at IS NOT NULL`, or user-selected historical snapshot).
   - Classify strictly as `ADDED`, `MODIFIED`, `REMOVED`, `UNCHANGED` (renames reported honestly as `REMOVED` + `ADDED`).
   - Compute derived `first_seen_version` / `last_seen_version` from retained full snapshots (default retention: keep-all).
   - **Acknowledge Baseline:** Explicit `acknowledge_snapshot(snapshot_id)` updates `acknowledged_at`; syncing a new snapshot NEVER auto-advances baseline (except silent first sync in Phase 1).
   - **Mass-Change Warning:** Flag `mass_change_warning = True` when `modified_count > 5000` or `modified_ratio > 0.20` (e.g., Unity engine rebuild).
   - **Selective Queue Helper:** Filter delta by asset class (Text-first; Movies unchecked by default), exclude `REMOVED` items from download queues, and feed directly into Phase 3 Dry-Run Preflight.
2. **Master DB Row-Level Delta (`src/kyouka/db/db_delta.py`):**
   - Compare `previous_master.db` (from `data/db/history/`) vs active `master.db` (both opened `mode=ro&immutable=1`) across all text-bearing tables using discovered primary keys.
   - Report: `new_tables`, `removed_tables`, and per-table `added_rows`, `modified_rows` (old JP vs new JP), and `removed_rows`.
   - Maintain independent `acknowledged_at` in `db_versions` so CDN and DB deltas never block each other (A7).
   - Link added/modified DB entities to CDN delta items via Phase 2 A1 Resolver when a verified rule exists (optional display enrichment only, never a hard dependency).
3. **Delta Reports (`src/kyouka/delta/reports.py`):**
   - Export combined or separate CDN/DB delta summaries to `workspace/reports/delta_<from>_to_<to>.{md,csv,json}` with provenance, counts, total sizes, and `REMOVED` section.

### Mandatory Tests (`tests/test_phase4_*.py` — Synthetic Fixtures Only)
- `test_cdn_delta_and_skipped_patches`: simulates Snapshots V1 (baseline) -> V2 (unacknowledged) -> V3 (latest); confirms V1->V3 aggregates all changes, `REMOVED` is never queued, and manual `acknowledge(V3)` clears pending delta.
- `test_mass_change_warning`: verifies warning triggers when >20% or >5,000 entries flip `MODIFIED`.
- `test_db_row_delta`: compares two synthetic mini-DBs with added table, added row, edited text cell, and deleted row; verifies exact PK-based diff and zero `-wal`/`-shm`.
- `test_preload_independence_a7`: explicitly tests (a) new CDN snapshot while DB unchanged -> CDN delta succeeds with `UNKNOWN` labels; (b) new DB while CDN unchanged -> DB delta succeeds; neither blocks the other.
- `test_delta_report_exports`: validates generated `.md`, `.csv` (UTF-8 BOM), and `.json` reports.

### Exit Criteria
- All Phase 1–4 tests pass; A7 pre-load acceptance test passes; `compileall` exits 0; Phase 4 Exit Report delivered.

---

## PHASE 5 PROMPT — PySide6 3-Panel Desktop GUI & P1 Datamine Utilities

### Objective
Build the strictly English **PySide6 3-Panel Desktop Window** over the UI-agnostic core, plus all **P1 utilities**: Read-Only Raw DB Export, Local Extracted Text FTS5 Search, Read-Only BepInEx Guard Badge, and Minimal Headless CLI.

### Prerequisites (Gate Check)
- Phase 4 exit criteria green.
- Input from Phase 0: `{{P0_TEXT_INDEX_DECISION}}`.

### Tasks
1. **PySide6 3-Panel Main Window (`src/kyouka/ui/`):**
   - `workers.py`: Strict Qt signal/slot bridge (`QThreadPool` / `QObject` signals). ZERO cross-thread GUI calls (A4).
   - `main_window.py`:
     - Top Toolbar: DB status/version + `[Check/Update DB]`, CDN status/version + `[Sync CDN]`, `[Delta Center (N)]`, Unified Search Bar (`[Catalog | DB -> CDN | Local Extracted]`), `[Settings]`.
     - Resizable 3-panel splitter (`~17%` Left | `~63%` Center | `~20%` Collapsible Right Context Drawer) + Bottom Queue/Log Dock.
   - `tree_panel.py`: Lazy-loaded `QTreeView` with **Catalog Tree** (49 manifests + `tree_rules.json` + Raw CDN Path toggle) and separate **Smart Views** section (*Delta*, *DB-Linked*, *Stories*, *Textures*, *Movies [Opt-In]*). Tri-state checkboxes.
   - `asset_table.py`: High-performance table model (`QAbstractTableModel`), text-first default sorting, filter toggles, Dry-Run confirmation dialog before queueing downloads, context menu (*Download Only*, *Extract*, *Convert*, *Export Raw to Misora Handoff*, *Reprocess Local*, *Open Folder*).
   - `context_drawer.py`: Collapsible 3-tab drawer (**Context** / **Glossary Legend** / **Raw Metadata**) with explicit provenance badges. Small thumbnail preview ONLY when a downloaded texture is selected; text snippet for decoded TextAssets. Never an oversized image gallery.
   - `delta_view.py`: Combined "What's New" view (CDN Delta + DB Delta side-by-side), Mass-Change Warning banner, one-click *"Queue Text & Texture Delta"* (Movies unchecked by default), *"Acknowledge Baseline"*, and *"Export Report"*.
   - `queue_dock.py`: Per-job progress (`Download` / `Extract` / `Convert`), Pause/Cancel, Retry Failed, and English log viewer.
   - `settings_dialog.py`: Paths (workspace, Misora handoff dir, optional BepInEx dir, optional external media tools), concurrency (`max_workers`), default `stop_at` per asset class, `Keep Raw Originals`, `ProcessPoolExecutor` toggle.
2. **P1 Utilities:**
   - **Read-Only Raw DB Export** (in `db/master_db.py` + DB menu/search view): Export raw table, search results, or DB delta rows to UTF-8 BOM `.csv`, raw `.json`, or `.sql`. Label UI strictly `"Export Raw Data (Read-Only)"`. Strictly ZERO `*_translation` columns, ZERO carry-over, ZERO re-inject.
   - **Local Extracted Text Search (Layer 3):** SQLite FTS5 index over locally converted story/subtitle text with clear UI notice *"Searches locally downloaded & extracted text only"*. If `{{P0_TEXT_INDEX_DECISION}} == APPROVED`, add the opt-in *"Build Local Story/Subtitle Text Index"* preset with Dry-Run size confirmation.
   - **BepInEx Guard Badge (`src/kyouka/context/bepinex_guard.py`):** Port read-only duplicate scanner from legacy `modules/bepinex_guard.py` and surface as an optional column badge in `asset_table.py` (NO patch/repack UI).
   - **Minimal Headless CLI (`src/kyouka/cli.py`):** Implement `kyouka sync`, `kyouka delta report --out <path>`, and `kyouka fetch --preset <name>` calling the exact same core services; `src/kyouka/main.py` launches GUI by default and calls `multiprocessing.freeze_support()`.

### Mandatory Tests (`tests/test_phase5_*.py`)
- Headless Qt smoke tests (`QT_QPA_PLATFORM=offscreen`): construct `MainWindow`, populate synthetic catalog + delta + DB resolver hits, verify 3-panel layout, Context Drawer tabs, Dry-Run trigger, and clean app shutdown with zero lingering threads/errors.
- `test_raw_db_export`: verifies exported CSV/JSON contains raw columns ONLY (asserts zero `*_translation` headers).
- `test_local_extracted_fts`: verifies Layer 3 search indexes only local extracted text.
- `test_cli_minimal`: tests `sync`, `delta report`, and `fetch --preset` against mocked services.

### Exit Criteria
- All Phase 1–5 tests pass; user workflow verified (browse CDN folders, DB->CDN search, and Delta -> download in <= 3 clicks without editing code); `compileall` exits 0; Phase 5 Exit Report delivered.

---

## PHASE 6 PROMPT — Opt-In P2 Media, Onedir Packaging, English Docs & Final QA

### Objective
Wire optional P2 Movie/Audio external converters with graceful degradation, configure LGPL-compliant **PySide6 onedir** Windows packaging, write final English documentation, run an English-only compliance audit, and execute the full Master Acceptance Checklist.

### Prerequisites (Gate Check)
- Phase 5 exit criteria green.
- Input from Phase 0: `{{P0_O2_DB_OWNER_NOTE}}`.

### Tasks
1. **Opt-In P2 Media Converters (`src/kyouka/pipeline/media_ops.py`):**
   - Safe `subprocess.run()` wrappers (no `shell=True`, captured stderr, timeout/cancel handling) for user-configured external `UsmToolkit`/`ffmpeg` (`.usm` -> `.mp4`) and `vgmstream` (`.acb`/`.awb` -> `.wav`).
   - If a configured binary is missing, disable ONLY that converter, display a clear English status message in Settings/Queue, and allow `Download Only` to keep working normally.
   - Ensure Movies and Audio remain unchecked by default in all default presets with explicit size warnings.
2. **Windows Onedir Packaging:**
   - Add PyInstaller (or Nuitka) **onedir** build spec/script (`scripts/build_windows_onedir.py`) compliant with PySide6 LGPL requirements (include `LICENSE` + third-party notices for PySide6/PAE attribution). Never bundle copyrighted game data, `master.db`, or external media `.exe` binaries.
   - Verify `freeze_support()` works in the packaged build when `ProcessPoolExecutor` is enabled.
3. **Final English Documentation (`README.md`, `docs/`):**
   - Write clean English `README.md` (overview, Kyouka vs Misora-Editor boundary, setup on Python 3.12, quickstart, legal notice, attribution to `lskyset/priconne-asset-extractor`).
   - Write `docs/ARCHITECTURE.md` (recording verified Phase 0 findings, `state.sqlite` schema, `D1` Misora handoff, and `{{P0_O2_DB_OWNER_NOTE}}` Parking Lot note) and update `docs/DEVELOPER_GLOSSARY.md`.
   - Remove any leftover Indonesian docs from `main` (e.g., legacy `docs/TUTORIAL_ID.md`, already safely archived in `legacy-v1-archive`).
4. **QA & Compliance Audit:**
   - Run an automated English-only check across `src/kyouka/` UI strings, comments, logs, and `docs/` (excluding test fixtures & glossary Japanese reference strings).
   - Run full automated test suite (`py -3.12 -m unittest discover -s tests -v`) + `py -3.12 -m compileall -q src tests`.
   - Verify `git status` and `git ls-files` contain ZERO `.db`, `-wal`, `-shm`, `.unity3d`, `.usm`, `.acb`, `.awb`, or cache/workspace artifacts.

### Exit Criteria
- All 12 items of the `KAE-UNIFY-004` Master Acceptance Checklist verified PASS; full test suite green; clean English docs; onedir build verified; Final Phase 6 Release Report delivered.