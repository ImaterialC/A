# KAE-UNIFY-004 — KYOUKA ASSET EXPLORER v2: MASTER ARCHITECTURE PLAN (v1.3)

**Document ID:** `KAE-UNIFY-004`
**Revision:** `v1.4` (Final Contract-Reconciliation Release)
**Status:** LOCKED FOR PHASE 1A–6 EXECUTION AFTER OWNER PREFLIGHT
**Target Game:** *Princess Connect! Re:Dive* (Japanese Server / JP CDN)
**Target Repository:** `ImaterialC/Kyouka-Asset-Explorer` (`D:\Kyouka-Asset-Explorer`)
**Prior Art Repositories:**
- `ImaterialC/priconne-asset-extractor` (local: `D:\priconne-asset-extractor-main`) — Unity 6 & 2-hash manifest reference
- `ImaterialC/PriconneAssetExtractor` (`NewDataMiner/`) — `db_updater.py`, `resource_cross_ref.py`, `manifest_manager.py`, 49 manifests
**Downstream Companion:** `ImaterialC/Misora-Editor` (`D:\Misora-Editor`, `v1.4.15.2`, *Misora: Story Editor*)

---

## 1. Executive Vision & Locked Product Boundaries

**Kyouka Asset Explorer v2** is a Windows desktop **Datamine, Asset Discovery, Delta Tracking, and Context Explorer**. It replaces overlapping legacy scripts in Kyouka v1 (`OLD/`, `OLD2/`, root batch/CLI wrappers) and eliminates the manual code edits required by PAE.

Priority order for asset discovery and defaults: **Text first -> Textures second -> Movies/Audio strictly opt-in**.

### 1.1 Product Separation: Kyouka v2 vs. Misora-Editor (`O1 = D1`, `C1`, `C2`, `O2`)
- **Kyouka v2 owns:** Live JP CDN catalog sync, deterministic virtual folder tree, DB-backed context lookup & glossary decoding, bundle-level CDN & row-level DB Delta tracking, verified downloading, raw extraction, and readable datamine conversion.
- **Misora-Editor owns:** Story translation, editing, XUAT dictionary synchronization (`Translation\en\Text`), and atomic in-place `.unity3d` repacking (`Ctrl+Shift+S`).
- **Locked Handoff Contract (`D1`):** Kyouka exports **RAW `.unity3d` bundles ONLY** to a configurable directory (default `workspace/handoff/`), preserving exact CDN filenames (e.g., `storydata_<id>.unity3d`). Kyouka implements **zero** renaming and **zero** BepInEx `RedirectedResources` redirection logic (`C1`, `C2`).
- **Master DB Patching Ownership (`O2`):** `reinject-db` is permanently CUT from Kyouka v2. Kyouka provides P1 read-only raw DB & delta export; downstream `master.db` patching is logged in the Parking Lot as a workflow gap.

### 1.2 In-Scope Deliverables

| Priority | Capability | Locked Specification |
| :--- | :--- | :--- |
| **P0** | **Live CDN Catalog & Deterministic Tree** | Sync all 3 pools (`AssetBundles`, `Sound`, `Movie`) via verified Akamai manifest endpoints without code edits; deterministic folder-only tree built from official manifest names + `config/tree_rules.json`; separate DB-assisted Smart Views; Raw CDN Path toggle. |
| **P0** | **Selection & Dual-Path Preflight** | SQL-backed folder/subtree/file selection; Dry-Run preflight checking file count, total bytes, verified cached bytes, new download bytes, and free disk space on both `cache_dir` and `workspace_dir` (with stage expansion multipliers). |
| **P0** | **Context Drawer & Glossary Legend** | Collapsible 3-tab right drawer (`Context` / `Glossary Legend` / `Raw Metadata`) displaying verified DB records, related CDN assets, codename explanations, `First Seen` / `Last Content Change` bounds, and explicit provenance tags (`DATABASE`, `GLOSSARY`, `CDN_MANIFEST`, `UNITY_METADATA`, `USER_OVERRIDE`, `UNKNOWN`). |
| **P0** | **3-Scope Search (Layers 1 & 2)** | Unified search bar with `[Catalog]` (manifest/label/ID) and `[DB -> CDN]` (background FTS5 `trigram` + `<3`-char escaped `LIKE` fallback + dynamically loaded A1 verified 1-hop/2-hop join rules + Anti-404 manifest check). |
| **P0** | **Master DB Updater & Safe Reader** | `roboninon.win/db/download` HTTP `HEAD` + streaming updater; short-lived per-`reader()` `mode=ro&immutable=1` connections coordinated via reader-lease + `exclusive()` lock; history archive in `data/db/history/` (including first-update archiving of legacy root `master.db`); same-drive `.downloading` staging + `replace_with_retry()`. |
| **P0** | **Unified Delta Center** | Independent CDN and DB baselines (A7 pre-load safe); silent first baseline; atomic staging snapshots; manual `acknowledged_at`; mass-change warning (`>20%` or `>5,000` modified); CDN `change_kind` (`content`/`url_only`/`size_only`); NULL-safe SQLite `ATTACH` DB delta (10k-row cap/table); MD/CSV/JSON reports. |
| **P0** | **Decoupled Stop-Stage Pipeline** | Per-job `stop_at = download | extract | convert` + `Keep Raw Originals` (default ON); hash-addressed raw cache (`data/cache/<pool>/<md5_hash>`); Unity 6 `surrogateescape` binary reader; crash-isolated `ProcessPoolExecutor` with `BrokenProcessPool` single-item replay; offline reprocessing; `D1` RAW `.unity3d` handoff. |
| **P1** | **Read-Only Raw DB Export** | Export raw `master.db` tables, query hits, or DB deltas to UTF-8 BOM CSV, raw JSON, or `INSERT`-only SQL (zero `*_translation` columns, zero carry-over, zero re-inject). |
| **P1** | **Local Extracted Text Search (Layer 3)** | SQLite FTS5 search over locally decoded story/subtitle files only (`fts_extracted_text`), triggered from `cli.py` and `ui/` hooks and clearly labeled as local-only. |
| **P1** | **Read-Only BepInEx Guard Badge** | Ported read-only duplicate badge recursively scanning an optional user-configured `RedirectedResources` folder via exact case-insensitive basename match only. |
| **P1** | **Minimal Headless CLI** | `kyouka sync [--db]`, `kyouka delta report [--acknowledge]`, `kyouka fetch` (T5-guarded presets via `config/presets.json`), dispatched from `main.py` without importing `PySide6`. |
| **P2** | **Opt-In Media Converters** | `.usm` -> `.mp4` via `UsmToolkit` demux + `ffmpeg` mux; `.acb`/`.awb` -> `.wav` via `vgmstream` (temp-staged under original basenames with `.acb`/`.awb` pair co-staging and multi-subsong `-s <n>`). Unchecked by default with size guard; graceful degradation when external binaries are absent. |

### 1.3 Permanently CUT (Binding — G3)
- Translation management, CAT exports (Crowdin, Weblate, ParaTranz), `*_translation` CSV columns, translation carry-over, `reinject-db` / `master_patched.db`, dialogue merge-back, SRT editor, Repack/Patch UI tabs.
- Remote content search across undownloaded CDN bundles.
- Deep Unity AssetBundle object-level historical delta.
- Watch-rule auto-queue (saved filter presets only).
- Texture OCR, perceptual-hash image diff, line-level story diff, fabricated release dates.
- Query DSL parsers, ABC/plugin registry ceremony, async `httpx` core, hybrid multi-language IPC runtimes, incremental binary DB patching.
- `asset_registry.py` / BepInEx renaming/redirection strategies (`auto_redirect`, `preserve_original`, `match_existing`, `custom_pattern`).

### 1.4 Parking Lot (`PARKED` — Owner Sign-Off Required to Re-Open)
- C# / `.NET` / Avalonia / `AssetsTools.NET` rewrite (re-open only if `UnityPy` breaks on a future Unity upgrade).
- Downstream `master.db` text patching workflow gap (`O2`).
- PAE `.cysp` → Spine `.skel` reconstruction (`cysp2skel.py`) and unit-animation skeleton workflows.
- PAE `story_deserializer.py` byte-to-JSON workflow. This differs from Kyouka's lossless ADV `.txt` codec; v2 does not claim feature parity.
- Bulk "Download All Story for Local Index" preset (`T5`: 19,441 files / 2.23 GB).
- Full CLI parity beyond minimal P1 commands.
- Local bundle object inspector.
- Snapshot pruning policy (default: keep all snapshots).

### 1.5 Strict English Standard (G4)
All UI labels, tooltips, dialogs, CLI outputs, logs, error messages, code comments, docstrings, and documentation MUST be strictly in **English**. Japanese is allowed ONLY inside actual game data, `master.db` content, glossary reference values, user search queries, and synthetic test fixtures.

---

## 2. Locked Technical Stack & Concurrency Architecture

- **Python:** `>=3.11, <3.15` (target `py -3.12` 64-bit; Python 3.15 rejected due to `lz4` wheels).
- **Desktop GUI:** `PySide6` (Qt 6, LGPL — installed through the optional `gui` extra and distributed as **onedir** PyInstaller package with `THIRD_PARTY_NOTICES.md`).
- **Unity Reader:** `UnityPy>=1.25.0,<1.26.0`, centralized in `src/kyouka/pipeline/_unity_env.py:configure_unitypy()` setting `UnityPy.config.FALLBACK_UNITY_VERSION = "6000.0.58f2"`.
- **HTTP & Downloading:** `requests` (per-thread `threading.local()` `requests.Session`, `Accept-Encoding: identity` for pool downloads, explicit `User-Agent`, zero network calls at import time) + `ThreadPoolExecutor(max_workers=4)`.
- **Extraction Isolation:** `ProcessPoolExecutor(max_workers=min(config.pipeline.max_workers, 4))` using Windows `spawn` + `multiprocessing.freeze_support()`, single-process fallback option, and `BrokenProcessPool` single-item replay isolation.
- **Imaging:** `Pillow` (lossless `.png` output).
- **SQLite Architecture:**
  - **`data/state.sqlite` (`StateStore`):** Single DDL owner initialized in Phase 1 (all 7 tables + `PRAGMA user_version=1`, `PRAGMA synchronous=NORMAL`, SQLite `>=3.34` trigram assertion). WAL mode enabled once on the single dedicated writer thread; per-thread `threading.local()` read connections with `PRAGMA query_only=ON` explicitly tracked and closed on shutdown (`PRAGMA wal_checkpoint(TRUNCATE)`).
  - **`data/db/master.db` (`MasterDB`):** Never holds a persistent thread-bound connection. Short-lived `file:<abs_uri>?mode=ro&immutable=1` connections via `with master_db.reader() as conn:`, coordinated by a `threading.Condition` reader counter and `with master_db.exclusive(timeout=30):` maintenance lock prior to DB file swap.

### 2.1 System Architecture Diagram

    +-------------------------------------------------------------------------+
    |                   Presentation Layer (English Only)                     |
    |  +----------------------------------+  +-----------------------------+  |
    |  |   PySide6 Desktop Window (P0)    |  |    Minimal CLI (P1)         |  |
    |  | - Top Bar: DB/CDN Status, Search |  | - kyouka sync [--db]        |  |
    |  | - Left (17%): Folder Tree + Views|  | - kyouka delta report       |  |
    |  | - Center (63%): Paginated Table  |  | - kyouka fetch [T5-guarded] |  |
    |  | - Right (20%): Context Drawer    |  | (Dispatched in main.py      |  |
    |  | - Bottom: Queue Dock & Logs      |  |  WITHOUT importing PySide6) |  |
    |  +----------------+-----------------+  +--------------+--------------+  |
    +-------------------|-----------------------------------|-----------------+
                        v                                   v
    +-------------------------------------------------------------------------+
    |                     Core Services Layer (UI-Agnostic)                   |
    |  +---------------------+  +----------------------+  +----------------+  |
    |  | CDN Catalog Service |  | Master DB & Context  |  | Delta Engine   |  |
    |  | - A2 Version Finder |  | - MasterDB Lease Lock|  | - Snapshots DB |  |
    |  | - 3-Pool 2-Hash Sync|  | - roboninon Updater  |  | - Ack Baseline |  |
    |  | - Sub-Manifest Dedup|  | - Atomic FTS5 Trigram|  | - CDN Diff     |  |
    |  | - Folder-Only Tree  |  | - Dynamic A1 Resolver|  | - ATTACH DB    |  |
    |  +---------------------+  +----------------------+  +-------+--------+  |
    |                                                             |           |
    |  +---------------------+  +---------------------------------+--------+  |
    |  | Glossary & Guard    |  | Streaming Downloader & Hash Cache        |  |
    |  | - Codename Dict     |  | - Per-Thread Session + In-Flight Dedupe  |  |
    |  | - Provenance Tags   |  | - Range Resume + Exact MD5/Size Check    |  |
    |  | - Recursive Exact P1|  | - Dual-Dir Disk Preflight                |  |
    |  +---------------------+  +--------------------+---------------------+  |
    +------------------------------------------------|------------------------+
                                                     v
    +-------------------------------------------------------------------------+
    |   Decoupled Stop-Stage Pipeline (PipelineRunner + ProcessPoolExecutor)  |
    |                                                                         |
    |  [download] -> data/cache/<pool>/<md5_hash> + optional D1 handoff copy  |
    |       +-> [extract] -> workspace/extracted/<pool>/<stem>/<md5[:8]>/     |
    |       +-> [convert] -> workspace/converted/<pool>/<stem>/<md5[:8]>/     |
    |                        (story_codec decode, subtitle JSON, P2 Media)    |
    +-------------------------------------------------------------------------+

---

## 3. Subsystem Specifications

### 3.1 Desktop GUI Layout & Scale Guarantees
- **Top Toolbar:** `Master DB: v<ver>` + `[Check/Update DB]` | `CDN: v<TruthVersion>` + `[Sync CDN]` | `[Delta: N New]` | Unified Search Bar (`[Catalog | DB -> CDN | Extracted]`) | `[Settings]`.
- **Left Panel (~17%):**
  1. **CDN Catalog Tree (`QTreeView`):** Displays **folder/group nodes ONLY** (never 100k leaf asset rows). Built deterministically from official manifest names + `config/tree_rules.json`, plus Raw CDN Path toggle. `master.db` never re-parents tree nodes.
  2. **Smart Views (DB-Assisted / Dynamic):** *New & Modified Delta*, *Database-Linked Assets* (via cached `resolver.build_reverse_index()`), *Main / Bond / Event / Side Stories*, *Textures & UI*, *Movies [Opt-In]*.
- **Center Panel (~63%):** Paginated `QTableView` (`QAbstractTableModel` with `canFetchMore()` / `fetchMore()`, page size 500). Columns: Checkbox, Asset Name, Resolved Context (from cached reverse index), Class, Size, CDN Status, Local Stage, optional BepInEx Badge. Selection uses SQL-backed selection specs (folder/filter + explicit include/exclude sets) so checking a 20,000-file folder never hangs the UI.
- **Right Panel (~20%):** Collapsible Context Drawer with 3 tabs: `Context`, `Glossary Legend`, `Raw Metadata` (showing `First Seen` / `Last Content Change` from `StateStore.get_entry_observation_bounds()`, hashes, cache/workspace paths, and explicit Provenance).
- **Bottom Dock:** Queue table (Download / Extract / Convert progress bars), Pause (keeps `.part`), Cancel (deletes `.part`), Retry Failed, and English log stream.
- **Worker & Shutdown Safety:** `MainWindow` retains strong references to every active `ServiceWorker` until completion. `closeEvent()` enforces strict teardown: `disable UI -> signal cancel -> QThreadPool.waitForDone(5000) -> shutdown ProcessPoolExecutor -> wait active MasterDB readers -> StateStore.close() -> MasterDB.close()`.

### 3.2 CDN Discovery, 3-Pool Manifests, Deduplication & Snapshot Semantics
- **Version Discovery (`A2`):**
  1. Check `data/versions.json` cooldown (`>= 60s` since last `estertion` query unless forced).
  2. Single `requests.get()` with browser `User-Agent` to `https://redive.estertion.win/last_version_jp.json`.
  3. Verify manifest pool availability at returned `TruthVersion`.
  4. Only on failure: bounded `HEAD`-only probing (`cdn.version_probe_step`, default `10`; `cdn.version_probe_max`, default `20`) seeded from cached `TruthVersion`.
  5. Fallback identity if `TruthVersion` unavailable: `UTC timestamp + manifest_set_hash`.
- **Verified 3-Pool Manifest URLs:**
  - `AssetBundles`: fetch `dl/Resources/{TruthVersion}/Jpn/AssetBundles/Windows/manifest/manifest_assetmanifest`, then fetch each listed sub-manifest at `dl/Resources/{TruthVersion}/Jpn/AssetBundles/Windows/manifest/{submanifest_name}`.
  - `Movie`: fetch `dl/Resources/{TruthVersion}/Jpn/Movie/PC/High/manifest/movie2manifest`.
  - `Sound`: fetch `dl/Resources/{TruthVersion}/Jpn/Sound/manifest/soundmanifest`.
- **2-Hash Parsing (`T4` Verified):** Rows parse `logical_path, col1, col2, group, size`. Normalize `md5_hash = col1.lower()` (32-hex integrity & cache key) and `url_hash = col2.lower()` (16-hex CDN URL key: `dl/pool/{Pool}/{url_hash[:2]}/{url_hash}`).
- **Sub-Manifest Deduplication & No-Op Sync:**
  - Before bulk insert into `cdn_entries`, deduplicate staged rows on `(pool, logical_path)`: specific category manifests (`storydata2_assetmanifest`, `icon2_assetmanifest`, `bg2_assetmanifest`, etc.) override catch-all (`all2_assetmanifest`) in deterministic sort order; log a warning if overlapping entries disagree on `md5_hash`.
  - Compute deterministic `manifest_set_hash = sha256` over sorted `(pool, manifest_name, len(raw_bytes), raw_bytes)`. If it equals the latest committed snapshot's `manifest_set_hash`, skip creating a duplicate snapshot and report `up_to_date`.

### 3.3 Master DB Lifecycle, FTS5 Indexing & Dynamic A1 Resolver
- **Legacy Root Discovery:** Resolve active DB path in order: explicit `paths.master_db` if configured -> `data/db/master.db` if exists -> repo-root `master.db` opened strictly read-only without moving/mutating it. Updates always write to configured `data/db/master.db`.
- **Startup Seeding & Update Swap:**
  - On `MasterDB` open/startup: if active DB's SHA-256 is missing from `db_versions`, seed row #1 (setting `acknowledged_at = UTC_NOW` if `db_versions` was empty) so the first real update captures `V1 -> V2` delta cleanly.
  - On `roboninon.win/db/download` update: `HEAD` probe -> stream to `target_db_path.parent / "master.db.downloading"` (same-drive atomic safety) -> validate SQLite magic bytes (`SQLite format 3\x00`), size (`>= 1 MB`), `PRAGMA quick_check`, table count (`>= 50`), and core tables (`unit_data`, `story_detail`) -> cancel & await FTS5 builder -> acquire `MasterDB.exclusive(timeout=30)` -> if `master_db.active_path` exists and is readable (including legacy root `master.db`), copy it read-only to `data/db/history/master_<ver_or_utc>_<sha256[:8]>.db` and update the previous row's `archive_path` -> promote via `core/fsutil.py:replace_with_retry()` -> upsert `db_versions` via `INSERT ... ON CONFLICT(sha256) DO UPDATE` -> trigger background FTS5 rebuild.
- **Atomic Background FTS5 (`A5`):** Rebuilds `fts_db_text` in background chunks over all non-empty tables containing `TEXT`/`CHAR`/`CLOB`/`STR` columns (excluding pure `start_time`/`end_time` columns) via `StateStore` single writer: clears `fts_meta` first, populates chunks, writes `fts_meta(key='db_sha256')` last. Exposes explicit index state (`missing | building | ready`). Queries `< 3` characters fall back to escaped `LIKE` (`ESCAPE '\'` escaping `\`, `%`, `_`).
- **Dynamic A1 Resolver & Reverse Index:**
  - Loads rules from the first 7-column Markdown table in `docs/audit/resolver-rule-table.md` via `core/config.py:get_resource_path("docs/audit/resolver-rule-table.md")` (single source of truth; no hardcoded counts).
  - Classifies `Status == "VERIFIED"` + `CDN Pattern == "N/A"` as `kind = "context_only"` (currently `DATE-01`; supplies DB metadata without emitting CDN paths); `Status == "VERIFIED"` with concrete pattern as `kind = "cdn_mapping"` (including `EVENT-02`; emits candidate CDN paths checked against active `cdn_entries`, marking absent paths `DB_REFERENCE_ONLY`); `Status == "DISABLED"` as `enabled = False` (including `EVENT-01`).
  - Exposes `resolver.build_reverse_index()` cached in memory (rebuilt on DB or snapshot change) mapping `(pool, logical_path) -> ResolvedContext` for the Center Asset Table and "Database-Linked Assets" Smart View.

### 3.4 Downloader, Stop-Stage Pipeline & Output Namespacing
- **Downloader Hardening (`A3`):** Per-thread `requests.Session`, in-flight `(pool, md5_hash)` Future/lock deduplication, `Accept-Encoding: identity`, HTTP `Range` resume via `.part` files, terminal non-retry on `403`/`404`/`410`, single retry from byte `0` if resumed `.part` fails MD5 verification, and cache-hit validation verifying **both** byte size and MD5.
- **Dual-Directory Preflight:** Checks free space on nearest existing ancestor of both `cache_dir` and `workspace_dir`, applying stage multipliers (`download=1.15x`, `extract=4.0x`, `convert=5.0x`).
- **Unity 6 (`UnityPy 1.25.0`) Extraction Contract:** Read `TextAsset` payloads using `val.encode("utf-8", "surrogateescape") if isinstance(val, str) else bytes(val)`, object names via `getattr(data, "m_Name", "")`, and guard `container` access defensively.
- **Output Path Isolation & Windows Filename Safety:**
  - Raw cache: `data/cache/<pool>/<md5_hash>` (never overwritten on `MODIFIED`).
  - Workspace stages: `workspace/{extracted,converted}/<pool>/<logical_path_without_ext>/<md5_hash[:8]>/`.
  - Extracted filenames: `<sanitized_m_Name>__<path_id>.<ext>`, rejecting/prefixing Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1..9`, `LPT1..9`) and clamping total path length `<= 240` chars.
  - Misora Handoff (`D1`): Stages `.tmp` inside `handoff_dir` -> `replace_with_retry()` to `handoff_dir / Path(logical_path).name` (RAW `.unity3d` only, exact CDN filename).
- **Crash-Isolated `PipelineRunner`:** Runs `UnityPy`/`Pillow` in `ProcessPoolExecutor` passing plain picklable primitives only; parent process writes all `StateStore` updates. On `BrokenProcessPool`, shuts down pool and replays affected tasks one-by-one in throwaway 1-worker pools so only the crashing bundle fails.
- **Pure `story_codec.py`:** Contains pure byte-level ADV codec functions only (`UnityPy` strictly excluded; `unity_ops.py` handles bundle I/O). Decode used for datamine conversion; encode retained in library strictly for round-trip characterization tests.

### 3.5 Unified Delta Engine (`A7`)
- **CDN Delta:** Compares baseline (`acknowledged_at` or user-selected snapshot) vs target snapshot on `(pool, logical_path)`. Classifies `ADDED`, `MODIFIED` (with `change_kind = content | url_only | size_only`), `REMOVED`, `UNCHANGED`. Triggers Mass-Change Warning if `>20%` or `>5,000` bundles are `MODIFIED`.
- **DB Row-Level Delta (`db_delta.py`):** Uses SQLite `ATTACH DATABASE` (`mode=ro&immutable=1`) with NULL-safe `IS NOT` comparisons, `quote_ident()` escaping, and full-row `EXCEPT` fallback for tables without explicit primary keys, capping detailed diffs at 10,000 rows per table with explicit truncation metadata. Supports `export_raw_db_delta()` (UTF-8 BOM CSV, raw JSON, `INSERT`-only SQL).
- **Combined Summary:** `delta/engine.py:build_whats_new_summary()` aggregates independent CDN + DB delta states without coupling their update cycles.

---

## 4. Target Repository Structure (v1.3)

    Kyouka-Asset-Explorer/
    ├── .gitignore                      # Anchored runtime/data ignores + *.db, *-wal, *-shm, media/bundle files
    ├── LICENSE
    ├── THIRD_PARTY_NOTICES.md          # PySide6 LGPL-3.0, UnityPy MIT, Pillow, requests, lz4 notices
    ├── README.md                       # English setup, usage, and architecture documentation
    ├── pyproject.toml                  # setuptools, dynamic version attr="kyouka.__version__", pytest pythonpath=["src"]
    ├── launch_kyouka.bat               # Windows launcher: py -3.12 -m kyouka %*
    ├── config/
    │   ├── settings.default.json       # Canonical nested config schema
    │   ├── presets.json                # Named fetch/filter presets (T5-safe)
    │   ├── glossary.json               # Cygames developer codenames & ID patterns (verified storydata_<id>)
    │   ├── tree_rules.json             # External deterministic virtual folder rules (verified icon_icon_* prefixes)
    │   └── user_labels.json            # Optional user label overrides
    ├── docs/
    │   ├── audit/
    │   │   ├── overlap-matrix.md       # Phase 0 3-repo audit
    │   │   └── resolver-rule-table.md  # Phase 0b A1 single source of truth (single clean 7-col table)
    │   ├── ARCHITECTURE.md
    │   └── DEVELOPER_GLOSSARY.md
    ├── packaging/
    │   └── kyouka.spec                 # PyInstaller dual-EXE onedir spec (GUI + CLI)
    ├── src/
    │   └── kyouka/
    │       ├── __init__.py             # __version__ = "2.0.0-dev" (bumped to "2.0.0" in Phase 6)
    │       ├── __main__.py             # Delegates to kyouka.main:main
    │       ├── main.py                 # freeze_support() + argv CLI dispatch (no PySide6 import on CLI)
    │       ├── cli.py                  # Minimal P1 CLI (sync, delta report, fetch + extracted_fts hook)
    │       ├── core/
    │       │   ├── config.py           # Nested settings loader + get_resource_path() + get_runtime_root()
    │       │   ├── fsutil.py           # replace_with_retry(), Windows-safe filename sanitizer, ancestor disk space
    │       │   ├── models.py           # Dataclasses (ManifestEntry, DiffItem, JobSpec, Provenance, etc.)
    │       │   └── state_store.py      # Single DDL owner (7 tables), WAL single-writer, threading.local readers
    │       ├── cdn/
    │       │   ├── version_finder.py   # A2 order + 60s estertion cooldown + bounded HEAD probe
    │       │   ├── manifest.py         # 3-pool fetcher, 2-hash parser, sub-manifest dedupe, manifest_set_hash, tree
    │       │   └── downloader.py       # Per-thread Session, in-flight dedupe, Range resume, MD5/size verify
    │       ├── db/
    │       │   ├── master_db.py        # Reader-lease + exclusive() lock, immutable=1, P1 raw CSV/JSON/SQL export
    │       │   ├── updater.py          # roboninon.win HEAD + same-drive staging + active_path history copy + upsert
    │       │   ├── fts_index.py        # Atomic background FTS5 trigram + escaped <3-char LIKE
    │       │   ├── extracted_fts.py    # P1 local extracted text FTS5 indexer & search
    │       │   ├── resolver.py         # Dynamic A1 first-table loader + 1/2-hop search + cached reverse index
    │       │   └── db_delta.py         # NULL-safe SQLite ATTACH EXCEPT/JOIN diff (10k cap) + export_raw_db_delta()
    │       ├── context/
    │       │   ├── glossary.py         # Codename glossary & Story/Unit ID decoders
    │       │   ├── annotator.py        # Layered provenance annotator
    │       │   └── bepinex_guard.py    # P1 read-only recursive exact case-insensitive basename duplicate badge
    │       ├── delta/
    │       │   ├── engine.py           # CDN delta (change_kind), ack baseline, mass-change guard, What's New
    │       │   └── reports.py          # Markdown / CSV / JSON delta report exporters
    │       ├── pipeline/
    │       │   ├── _unity_env.py       # Centralized configure_unitypy() ("6000.0.58f2")
    │       │   ├── runner.py           # PipelineRunner + ProcessPoolExecutor + BrokenProcessPool replay
    │       │   ├── unity_ops.py        # Unity 6 TextAsset surrogateescape + Texture2D/Sprite PNG + safe filenames
    │       │   ├── story_codec.py      # Pure ADV byte codec ONLY (zero UnityPy imports)
    │       │   ├── subtitle_ops.py     # Defensive MonoBehaviour recordList JSON decoder
    │       │   ├── media_ops.py        # P2 USM (UsmToolkit + ffmpeg) & Audio (vgmstream + .acb/.awb staging)
    │       │   └── handoff.py          # D1 RAW .unity3d atomic copy to workspace/handoff/
    │       └── ui/
    │           ├── main_window.py      # 3-panel window + ordered closeEvent() teardown + extracted_fts hook
    │           ├── workers.py          # QThreadPool ServiceWorker with strong reference tracking
    │           ├── tree_panel.py       # Folder-only QTreeView + separate Smart Views
    │           ├── asset_table.py      # Paginated QTableView + SQL selection specs + Dry-Run dialog
    │           ├── context_drawer.py   # Collapsible 3-tab drawer (Context / Glossary / Raw Metadata)
    │           ├── delta_view.py       # Combined "What's New" + acknowledge + mass-change banner
    │           ├── queue_dock.py       # Progress bars, Pause/Cancel, Retry, English log view
    │           └── settings_dialog.py  # Nested-key-preserving settings editor
    └── tests/                          # Synthetic fixtures only (no copyrighted game data committed)


## v1.4 Binding Overlay

Use the v1.4 Shared Codex Rules and per-phase prompts as the implementation authority. This master plan preserves the agreed product vision; its former v1.3 implementation details are superseded where they conflict with v1.4 contracts. Raw bundle storage is only data/cache; workspace contains extracted and converted directories. The resolver Markdown SQL column is evidence, not executable SQL. Phase 1 and Phase 5B are split into smaller sessions. A no-op manifest sync cannot update a Last Observed field, so UI labels are First Seen and Last Content Change. No synthetic TruthVersion is permitted: require a cached value or explicit cdn.truth_version_override / --truth-version.

### Observation Labels (v1.4)
Use First Seen and Last Content Change. Last Content Change means the snapshot where the current MD5 content version first appeared after a different or absent version. Do not call this Last Observed: no-op syncs intentionally do not create snapshots and cannot update observation time.

### Text-First Explorer Priority
The default workflow and Smart Views prioritize story, subtitle, and text discovery, DB/glossary context, and local stages. Texture/image previews are compact and secondary, not the dominant surface; there is no image-first gallery redesign. Movie/audio remain opt-in.