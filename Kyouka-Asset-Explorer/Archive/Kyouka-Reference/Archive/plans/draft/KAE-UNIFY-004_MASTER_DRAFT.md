# KAE-UNIFY-004 — KYOUKA ASSET EXPLORER v2: MASTER ARCHITECTURE DRAFT

**Document ID:** KAE-UNIFY-004 (Self-Contained Master Blueprint)
**Date:** 2026-11-30
**Status:** SCOPE LOCKED — PHASE 0 VERIFICATION IN PROGRESS
**Target Game:** *Princess Connect! Re:Dive* (Japanese Server / JP CDN)
**Target Repository:** `ImaterialC/Kyouka-Asset-Explorer` (`D:\Kyouka-Asset-Explorer`)
**Prior Art Repositories:**
- `ImaterialC/priconne-asset-extractor` (upstream PAE fork — Unity 6 & 2-hash manifest reference; local: `D:\priconne-asset-extractor-main`)
- `ImaterialC/PriconneAssetExtractor` (`NewDataMiner/` package — `db_updater.py`, `resource_cross_ref.py`, `manifest_manager.py`, 49 manifests)
**Downstream Companion Tool:** `ImaterialC/Misora-Editor` (`D:\Misora-Editor`, `v1.4.15.2`, *Misora: Story Editor*)

---

## 1. Executive Vision & Strict Scope Boundaries

**Kyouka Asset Explorer v2** is a desktop **Datamine, Asset Discovery, and Context Explorer** designed to replace overlapping legacy scripts in Kyouka v1 (`OLD/`, `OLD2/`, CLI wrappers) and eliminate manual code editing required by PAE.

Its mission is to let users **discover, understand, track across updates, download, and extract** JP CDN assets through a clean visual interface, prioritizing **Text** first, **Textures** second, and **Movies/Audio** as opt-in.

### 1.1 Product Separation (Kyouka vs. Misora-Editor)
- **Kyouka v2 owns:** CDN catalog discovery, folder-tree browsing, DB-backed context identification, glossary decoding, bundle-level Delta Updates, downloading, raw extraction, and readable datamine conversion.
- **Misora-Editor owns:** Story translation, editing, XUAT synchronization, and in-place `.unity3d` binary repacking (`Ctrl+Shift+S`).
- **Handoff Unit (`C2`, `D1`):** **RAW `.unity3d` bundles ONLY**, written unmodified to a configurable handoff directory (default `workspace/handoff/`) preserving exact CDN filenames. Kyouka performs **zero** renaming or BepInEx `RedirectedResources` redirection (`C1`).

### 1.2 In-Scope Deliverables (Locked)

| Priority | Capability | Description |
| :--- | :--- | :--- |
| **P0** | **Live CDN Catalog & Virtual Tree** | Fetch live JP manifests across all pools without code edits; browse deterministic virtual folders + separate DB-assisted Smart Views; toggle Raw CDN Path view. |
| **P0** | **Bulk Selection & Dry-Run Preflight** | Tri-state folder/subtree/file checkboxes; pre-download summary showing file count, total size, already-cached size, new download bytes, and free disk space. |
| **P0** | **Context Drawer & Glossary Legend** | Collapsible right-hand panel (`Context` / `Glossary Legend` / `Raw Metadata`) showing verified DB metadata, related assets, developer codename meanings, and explicit provenance tags. |
| **P0** | **3-Scope Search (Layers 1 & 2)** | Unified search bar with `[Catalog]` (manifest/label/ID search) and `[Database -> CDN]` (FTS5 `trigram` search over `master.db` with up to 2-hop verified join rules resolving to manifest-verified CDN assets). |
| **P0** | **Master DB Updater & Safe Reader** | Check & atomically update `master.db` from `https://roboninon.win/db/download`; open strictly `mode=ro&immutable=1`; retain prior versions in `data/db/history/`. |
| **P0** | **Bundle-Level Delta Update** | Independent CDN and DB baselines; manual `acknowledged_at` baseline; silent first sync; atomic staging snapshots; `ADDED`/`MODIFIED`/`REMOVED` classification; mass-change warning; MD/CSV/JSON reports. |
| **P0** | **Decoupled Stop-Stage Pipeline** | Independent `download -> extract -> convert` stop-stage selector per asset class; `Keep Raw Originals` default ON; offline reprocessing of local files without re-downloading. |
| **P1** | **Read-Only Raw DB Export** | Export raw `master.db` tables, search hits, or DB deltas to UTF-8 BOM CSV / raw JSON / SQL for datamine reference (strictly NO `*_translation` columns, NO carry-over, NO re-inject). |
| **P1** | **Local Extracted Text Search (Layer 3)** | SQLite FTS5 search over locally downloaded & decoded story/subtitle text, plus optional "Build Local Text Index" preset (pending Phase 0 T5 size measurement). |
| **P1** | **BepInEx Guard Badge** | Ported read-only duplicate badge checking an optional user-configured `RedirectedResources` path (no patch/repack UI). |
| **P1** | **Minimal Headless CLI** | `kyouka sync`, `kyouka delta report`, `kyouka fetch --preset` calling the exact same UI-agnostic core services. |
| **P2** | **Opt-In Media (Movies & Audio)** | `.usm` -> `.mp4` and `.acb`/`.awb` -> `.wav` via user-configured external tools (`UsmToolkit`/`ffmpeg`, `vgmstream`); unchecked by default with size warning. |

### 1.3 Officially CUT (Binding — Do Not Reintroduce)
- All translation management features: CAT exports (Crowdin/Weblate/ParaTranz), `*_translation` CSV columns, translation carry-over, `master_patched.db` re-injector (`reinject-db`), dialogue merge-back, SRT editor, Repack/Patch UI tabs.
- Remote content search over undownloaded CDN bundles.
- Deep Unity AssetBundle object-level delta across historical versions.
- Watch-rule auto-queue (saved filter presets only).
- OCR text detection on textures, perceptual-hash image diffs, line-level story diffs, fabricated release timelines.
- Custom query DSL parsers, ABC/plugin registry ceremony, async `httpx` core, hybrid multi-language IPC runtimes, or incremental DB binary patching.
- `asset_registry.py` / BepInEx redirection renaming strategies (`auto_redirect`, `preserve_original`, `match_existing`, `custom_pattern`) inside Kyouka.

### 1.4 Parking Lot (`PARKED` — Owner Approval Required to Re-Open)
- **C# (.NET + Avalonia + `AssetsTools.NET`) rewrite:** Re-open ONLY if `UnityPy` breaks on a future Unity upgrade and `AssetsTools.NET` proves superior compatibility.
- **Downstream `master.db` text patching workflow gap (`O2`):** Logged here if no external tool currently replaces `reinject-db`; do NOT silently re-add it to Kyouka v2.
- **Full CLI feature parity** beyond minimal P1 automation commands.
- **Local bundle object inspector** (for inspecting internal Unity objects of already-downloaded `.unity3d` files).
- **Snapshot per-entry pruning policy** (default is `keep-all` since manifest text is small).

### 1.5 Strict English Language Standard (G4)
All UI labels, buttons, tooltips, dialogs, CLI output, logs, error messages, comments, docstrings, and documentation MUST be written strictly in **English**. Japanese is permitted ONLY in actual game data, `master.db` records, glossary reference values, search queries, and test fixtures.

---

## 2. Ground Truth Matrix: Verified Facts vs. Pending Phase 0 Probes

New reviewers MUST distinguish already-verified repository facts from live items currently being probed in Phase 0:

### 2.1 Verified From Source Code (`VERIFIED`)
- **Unity 6 Upgrade (`PAE commit 5542d88`):** Game migrated to Unity 6; PAE pins `UnityPy==1.25.0`, sets `UnityPy.config.FALLBACK_UNITY_VERSION = "6000.0.58f2"`, and uses `.m_Name` / `.m_Script`. Kyouka v1 still targets `2021.3.20f1`.
- **2-Hash Manifest Layout (`PAE` & `PriconneAssetExtractor/manifest/abyss2_assetmanifest`):** Observed real row format is `path, col1(32-hex), col2(16-hex), group, size, ...` (e.g., `a/abyss_abyss_logo.unity3d,647851001685980baa9f821aa153ac07,0cc1c1ae7b6f8b95,common,29137,`). PAE and `NewDataMiner` use `col2` (`parts[2]`) for CDN pool URLs and `parts[4]` for size. Kyouka v1's `cdn_bridge.py` reads `row[1]` and `row[3]` (stale P0 bug).
- **49 Official JP Manifests (`PriconneAssetExtractor/manifest/`):** CDN naturally segments assets into 49 manifests (`storydata2_assetmanifest`, `icon2_assetmanifest`, `bg2_assetmanifest`, `event2_assetmanifest`, `unit2_assetmanifest`, `movie2manifest`, `soundmanifest`, etc.).
- **Prior Art Defects to Harden in `NewDataMiner/`:**
  - `downloader.py`: Uses plain `urllib.request` with no HTTP `Range` resume, no `.tmp` + `os.replace()`, and checks size only (no hash check).
  - `db_updater.py`: Uses `unlink()` + `rename()` (non-atomic on Windows), opens `mode=ro` without `immutable=1`, keeps only a single `.bak`.
  - `resource_cross_ref.py`: `discover_unit()` assigns `CONFIRMED_MAPPING` from loose substring matches.
- **Misora-Editor Input Contract (`ImaterialC/Misora-Editor` `v1.4.15.2`):** Opens raw `.unity3d` story bundles from any user folder (`Open File`, `Open Folder`, drag-and-drop, CLI path) and repacks in-place atomically on `Ctrl+Shift+S`. Does NOT edit or patch `master.db`.
- **Repo Hygiene Debt:** `Kyouka-Asset-Explorer` tracks `OLD/`, `OLD2/`, `master.db-shm` (32 KB), and `master.db-wal` (0 B); `.gitignore` lacks `*.db-shm` and `*.db-wal`.
- **Python 3.15 Constraint (`DECISIONS.md`):** Avoid Python 3.15 due to missing precompiled `lz4` wheels required by `UnityPy`.

### 2.2 Pending Live Verification in Phase 0 (`PENDING PHASE 0`)
- **T2:** Exact live story path template in `storydata2_assetmanifest` (`a/storydata_<id>.unity3d` vs `a/storydata_storydata_<id>.unity3d`).
- **T3:** Live HTTP `HEAD` + ranged `GET` headers and magic bytes from `https://roboninon.win/db/download` (confirming `Content-Disposition` 8-digit version behavior).
- **T4 (CRITICAL):** Live 3-pool download check proving which column (`col1` 32-hex vs `col2` 16-hex) builds the CDN URL and which column matches `MD5(downloaded_bytes)` across `AssetBundles`, `Sound`, and `Movie`; plus live Unity 6 `UnityPy 1.25.x` extraction smoke tests (`storydata` + byte-exact `story_codec` round-trip, `movie_subtitle` `recordList`, `Texture2D`/`Sprite` PNG).
- **T5:** Total file count and MB size of `storydata2_assetmanifest` + `movie_subtitle` entries (gating P1 "Build Local Text Index" preset).
- **T6 (Amendment A1):** Live verification of every `master.db` table, column, and 1-hop/2-hop join SQL rule against the real `master.db` and real manifests.
- **T7:** Local SQLite FTS5 `trigram` tokenizer check, `lz4` wheel check, and Windows `ProcessPoolExecutor` (`spawn` + `freeze_support`) sanity check.
- **T8:** Inspection of tracked `master.db-shm`/`master.db-wal` for real DB pages + creation of `legacy-v1-archive` tag & external backup zip.

---

## 3. Locked Technical Stack & Runtime Architecture

- **Interpreter:** Python `>=3.11, <3.15` (target **Python 3.12 64-bit**).
- **GUI Framework:** `PySide6` (Qt 6, LGPL — packaged as **onedir**, not one-file).
- **Unity Reader:** `UnityPy==1.25.x` with `UnityPy.config.FALLBACK_UNITY_VERSION = "6000.0.58f2"`.
- **HTTP & Concurrency:** `requests` + `ThreadPoolExecutor(max_workers=4)` (streaming writes, HTTP `Range` resume, retry/backoff, temp file + `os.replace()`, explicit User-Agent headers, zero network calls at import time).
- **Extraction Isolation:** CPU-heavy `UnityPy`/Pillow decoding runs off the GUI thread in a configurable `ProcessPoolExecutor` (`spawn` + `freeze_support` on Windows, with single-process fallback setting) so a corrupt native bundle decode never crashes the GUI.
- **Imaging:** `Pillow` (lossless `.png` output).
- **Databases & Locking Safety:**
  - `data/state.sqlite`: SQLite WAL mode + `busy_timeout` + **single-writer queue** (worker threads emit Qt signals; one dedicated writer thread performs all SQLite writes).
  - `data/db/master.db`: Opened strictly via `file:<path>?mode=ro&immutable=1` (zero `-wal`/`-shm` sidecars). Connection MUST be closed before `os.replace()` during DB updates on Windows, then reopened.
- **Code Simplicity Rule:** Plain Python modules per domain + simple dict dispatch `{asset_class: handler}`. No ABC/plugin ceremony, no async event loop mixing with Qt.

### 3.1 High-Level System Diagram

    +-------------------------------------------------------------------------+
    |                   Presentation Layer (English Only)                     |
    |  +----------------------------------+  +-----------------------------+  |
    |  |   PySide6 Desktop Window (P0)    |  |    Minimal CLI (P1)         |  |
    |  | - Top Bar: DB/CDN Status, Search |  | - kyouka sync               |  |
    |  | - Left (17%): Tree + Smart Views |  | - kyouka delta report       |  |
    |  | - Center (63%): Asset List/Delta |  | - kyouka fetch --preset     |  |
    |  | - Right (20%): Context Drawer    |  |                             |  |
    |  | - Bottom: Async Queue & Logs     |  |                             |  |
    |  +----------------+-----------------+  +--------------+--------------+  |
    +-------------------|-----------------------------------|-----------------+
                        v                                   v
    +-------------------------------------------------------------------------+
    |                     Core Services Layer (UI-Agnostic)                   |
    |  +---------------------+  +----------------------+  +----------------+  |
    |  | CDN Catalog Service |  | Master DB & Context  |  | Delta Engine   |  |
    |  | - Version Discovery |  | - roboninon Updater  |  | - Snapshots DB |  |
    |  | - 2-Hash Parser     |  | - Immutable RO Open  |  | - Ack Baseline |  |
    |  | - Virtual Tree Rule |  | - FTS5 Trigram Index |  | - CDN Diff     |  |
    |  | - Catalog Search    |  | - 2-Hop A1 Resolver  |  | - DB Row Diff  |  |
    |  +---------------------+  +----------------------+  +-------+--------+  |
    |                                                             |           |
    |  +---------------------+  +---------------------------------+--------+  |
    |  | Glossary & BepInEx  |  | Streaming Downloader & Hash Cache        |  |
    |  | - Codename Dict     |  | - ThreadPoolExecutor(4) + Range Resume   |  |
    |  | - Provenance Tags   |  | - Verified Hash Check + Dry-Run Guard    |  |
    |  | - Read-Only Badge   |  | - data/cache/<pool>/<hash> (No Overwrite)|  |
    |  +---------------------+  +--------------------+---------------------+  |
    +------------------------------------------------|------------------------+
                                                     v
    +-------------------------------------------------------------------------+
    |         Decoupled Stop-Stage Pipeline (ProcessPoolExecutor)             |
    |                                                                         |
    |  [download] --> Raw CDN file in hash cache + workspace/handoff/         |
    |       |           (Primary RAW .unity3d handoff to Misora-Editor)       |
    |       +--> [extract] --> Unpacked raw payloads / Texture PNG + meta     |
    |       |                                                                 |
    |       +--> [convert] --> Readable story text (story_codec decode),      |
    |                          subtitle JSON, opt-in Movie MP4 / Audio WAV    |
    +-------------------------------------------------------------------------+

---

## 4. Detailed Subsystem Designs

### 4.1 Desktop GUI Layout (3-Panel Context-Oriented Design)
Default width proportions (all resizable; right drawer collapsible):
- **Top Toolbar:** `Master DB: v<ver>` status + `[Check/Update DB]` | `CDN: v<TruthVersion>` + `[Sync CDN]` | `[Delta: N New]` | Unified Search Bar (`[Catalog | DB -> CDN | Extracted]`) | `[Settings]`.
- **Left Panel (~17%) — Two Distinct Sections:**
  1. **CDN Catalog Tree (Deterministic):** Built strictly from the 49 official manifest names + external `config/tree_rules.json` prefix grouping (lazy-loaded on expand), with a toolbar toggle for **Raw CDN Path View**. `master.db` NEVER re-parents tree nodes so a lagging DB never breaks tree structure.
  2. **Smart Views (DB-Assisted / Dynamic):** Clearly separated virtual filters (*New & Modified Delta*, *Database-Linked Assets*, *Main / Bond / Event / Side Stories*, *Textures & UI*, *Movies [Opt-In]*).
- **Center Panel (~63%) — Primary Working Area:**
  - Sortable, filterable asset table (`Asset Name`, `Resolved Context/Label`, `Class`, `Size`, `CDN Status [New/Mod/Rem]`, `Local Stage [Raw/Ext/Conv]`, optional `BepInEx Badge`).
  - Text-first default ordering; tri-state checkboxes; filter toggles (Text, Texture, Movie, Audio, New, Modified, Downloaded, Unknown).
  - Switches seamlessly to **Delta Center ("What's New")** and **DB Search Results** views without cluttering the window with extra modal dialogs.
- **Right Panel (~20%) — Collapsible Context Drawer (3 Tabs):**
  1. **Context:** Resolved entity info (Story Title, Character/Unit, Episode, Event, Related Assets, Related DB Records, `First Observed: Snapshot X`, and schedule date ONLY if verified in `master.db` with `DATABASE` provenance). Small thumbnail preview ONLY when a downloaded texture is selected; text snippet when a decoded TextAsset is selected.
  2. **Glossary Legend:** Searchable Cygames developer codename reference (`hatsune`, `shiori`, `storydata`, `room`, `still`, `mypage`, `telop`, `tdf`, `abyss`, `spine`, etc.) plus automatic explanation of prefixes found in the selected asset.
  3. **Raw Metadata:** Exact CDN path, manifest name, pool, `col1`/`col2` hashes, byte size, `first_seen_version`/`last_seen_version`, local cache/workspace paths, and explicit **Metadata Provenance** (`DATABASE`, `GLOSSARY`, `CDN_MANIFEST`, `UNITY_METADATA`, `USER_OVERRIDE`, `UNKNOWN`).
- **Bottom Dock — Operation Queue & Logs:** Active progress bars per stage (`Download` / `Extract` / `Convert`), Pause/Cancel (cleans temp files), Retry Failed, and concise English log pane.

### 4.2 CDN Discovery, Manifest Parsing & Storage (`state.sqlite`)
- **Version Discovery Order (Amendment A2):**
  1. Single `requests.get()` (with browser User-Agent) to `https://redive.estertion.win/last_version_jp.json`.
  2. Verify manifest endpoint responds at that `TruthVersion` (Akamai pool with UnityPlayer User-Agent).
  3. Only if both fail, fall back to bounded low-concurrency probing seeded from cached `versions.json`.
  4. If no `TruthVersion` is obtainable, snapshot identity falls back to `UTC timestamp + SHA-256 of manifest set`.
- **SQLite State Schema (`data/state.sqlite` — WAL + Single Writer):**

    cdn_snapshots(
        id INTEGER PRIMARY KEY,
        truth_version TEXT NOT NULL,
        fetched_at TEXT NOT NULL,
        acknowledged_at TEXT NULL,
        manifest_set_hash TEXT NOT NULL,
        note TEXT
    )

    cdn_entries(
        snapshot_id INTEGER NOT NULL,
        pool TEXT NOT NULL,            -- AssetBundles | Sound | Movie
        manifest_name TEXT NOT NULL,   -- e.g. storydata2_assetmanifest
        logical_path TEXT NOT NULL,    -- e.g. a/storydata_...unity3d
        col1_hash TEXT NOT NULL,       -- 32-hex (verify role confirmed in Phase 0 T4)
        col2_hash TEXT NOT NULL,       -- 16-hex (CDN URL key)
        size INTEGER NOT NULL,
        asset_class TEXT NOT NULL,     -- story | subtitle | text | texture | movie | audio | other
        PRIMARY KEY (snapshot_id, pool, logical_path)
    )
    -- Indexes: (snapshot_id, manifest_name), (snapshot_id, asset_class), (pool, logical_path)

    local_inventory(
        pool TEXT NOT NULL,
        logical_path TEXT NOT NULL,
        download_hash TEXT NOT NULL,
        verify_hash TEXT,
        stage TEXT NOT NULL,           -- downloaded | extracted | converted
        cache_path TEXT NOT NULL,      -- data/cache/<pool>/<download_hash>
        output_path TEXT,
        updated_at TEXT NOT NULL,
        PRIMARY KEY (pool, logical_path, download_hash, stage)
    )

    db_versions(
        id INTEGER PRIMARY KEY,
        db_version TEXT,
        sha256 TEXT NOT NULL UNIQUE,
        etag TEXT,
        last_modified TEXT,
        size_bytes INTEGER NOT NULL,
        fetched_at TEXT NOT NULL,
        acknowledged_at TEXT NULL,
        archive_path TEXT
    )

    -- Rebuilt asynchronously per master.db sha256; never blocks startup
    fts_db_text USING fts5(
        table_name UNINDEXED,
        pk_value UNINDEXED,
        column_name UNINDEXED,
        entity_type UNINDEXED,
        entity_id UNINDEXED,
        content,
        tokenize='trigram'
    )

### 4.3 Search Architecture (3 Scopes, Zero Query DSL)
Single search box + scope toggle `[Catalog | DB -> CDN | Extracted]` + simple checkboxes:
1. **`Catalog` (P0):** SQL search over `cdn_entries` (`logical_path`, `manifest_name`), embedded IDs, glossary terms, and resolved labels.
2. **`DB -> CDN` (P0 — Primary Context Discovery):**
   - Queries `fts_db_text` (`trigram` tokenizer handles Japanese substrings without spaces; queries `< 3` characters automatically fall back to background `LIKE` over indexed text).
   - Applies a **small, fixed table of Phase-0-verified 1-hop and 2-hop join rules (Amendment A1)** — e.g.:
     - `unit_data`/`unit_profile` -> `unit_id` / 4-digit `base_id` -> bond `story_id`s + unit/icon/still bundles.
     - `story_detail` / `event_story_detail` / `shiori_event_story_detail` / `tower_story_detail` -> `story_id` -> verified `storydata` bundle path.
     - `hatsune_*` / `shiori_*` -> `event_id` -> event stories + event bundles.
     - `skill_data` -> `icon_type` -> `icon_skill_<icon_type>` bundle.
     - `unit_comments` / `room_unit_comments` -> `unit_id` -> `vo_cmn_*` / `vo_room_*` (opt-in audio).
   - **Strict A1 Gate:** Unverified rules ship `DISABLED`; no guessed SQL or loose substring `CONFIRMED` matches.
   - **Manifest Verification (Anti-404):** Every resolved candidate is checked against the active `cdn_entries` snapshot. Candidates missing from the manifest display badge `DB Reference Only` and cannot be queued. Pure DB-only hits (tables with no CDN asset) stay hidden behind an opt-in `[ ] Include DB-only text matches` checkbox (default OFF).
   - **Grouped Presentation:** Results group under the matched DB entity (e.g., `[Unit] Kyouka (103601)`), ordered **Text -> Texture -> Audio/Movie**, with provenance tags and one-click `Jump to Tree` / `Queue Download`.
3. **`Local Extracted` (P1):** SQLite FTS5 search strictly over locally extracted/converted story scripts and subtitles, clearly labeled in the UI as covering downloaded files only (never claims to search remote undownloaded bundles).

### 4.4 Decoupled Stop-Stage Pipeline & Misora Handoff
Per-job selector `stop_at = download | extract | convert` (defaults configurable per asset class) + `Keep Raw Originals` (default ON):

| Asset Class | `download` | `extract` (No Convert) | `convert` (Datamine Readable) |
| :--- | :--- | :--- | :--- |
| **Story (`storydata`)** | Raw `.unity3d` in hash cache (+ optional copy to Misora handoff dir) | Raw `TextAsset` binary (`.bytes`) | Readable decoded text via ported `story_codec` library (decode path; encode retained in library only for round-trip characterization tests, no UI) |
| **Movie Subtitles** | Raw `.unity3d` | Raw `MonoBehaviour` dump | Structured `.json` (`recordList`: `startTime`, `endTime`, `text`) |
| **Other `TextAsset`** | Raw `.unity3d` | Raw payload (`.bytes`/`.txt`) | UTF-8 normalized text where applicable |
| **Textures & UI** | Raw `.unity3d` | Lossless `.png` + `.meta.json` (format, dimensions, `path_id`, `m_Name`) | *(Same as extract — no redundant stage)* |
| **Movies (`.usm`) [P2]** | Raw `.usm` | *(Not a Unity bundle)* | `.mp4` via external `UsmToolkit` / `ffmpeg` |
| **Audio (`.acb`/`.awb`) [P2]** | Raw `.acb`/`.awb` | *(Not a Unity bundle)* | `.wav` via external `vgmstream` |

- **No-Overwrite Guarantee for `MODIFIED` Bundles:** Raw downloads are stored by hash (`data/cache/<pool>/<download_hash>`), so updating a modified bundle never destroys an earlier raw copy.
- **Misora Handoff Export (`D1`):** Copies unmodified raw `.unity3d` bundles into configurable `workspace/handoff/` preserving exact CDN filenames. Zero renaming, zero redirection.
- **Offline Reprocessing:** Users can trigger `Extract` or `Convert` on any locally cached/downloaded asset without touching the network.

### 4.5 Master DB Updater & Independent Delta Engine
- **Master DB Updater (`roboninon.win`):** Ported & hardened from `NewDataMiner/db_updater.py`:
  1. `HEAD` probe (browser UA) -> extract 8-digit version from `Content-Disposition`, plus `ETag` / `Last-Modified` / `Content-Length`.
  2. Stream download to `data/db/master.db.downloading` -> validate magic bytes, size (`>= 1 MB`), `PRAGMA quick_check`, table count (`>= 50`), and core tables (`unit_data`, `story_detail`).
  3. Explicitly close active `master.db` connection -> move previous DB to `data/db/history/master_<ver_or_utc>.db` -> atomic `os.replace()` -> reopen with `mode=ro&immutable=1` -> rebuild background FTS5 index.
- **Independent Delta Engine (Amendment A7):**
  - **Pre-Load Independence:** CDN sync and DB update never block each other. New CDN assets arriving before `master.db` updates still produce a full CDN Delta (unresolved labels simply show `UNKNOWN` until DB catches up).
  - **CDN Delta Identity:** `(pool, logical_path)`; change signal = `col2_hash` / `col1_hash` / `size`. States: `ADDED`, `MODIFIED`, `REMOVED`, `UNCHANGED` (renames reported as `REMOVED` + `ADDED`).
  - **Silent First Baseline:** First manifest sync auto-sets `acknowledged_at` so initial setup does not flag 100k+ files as `ADDED`.
  - **Atomic Staging Snapshot:** Sync writes into staging first and commits only when all manifest pools succeed.
  - **Acknowledged Baseline:** Baseline advances ONLY when the user clicks **Acknowledge Baseline**, accumulating changes safely across skipped game patches.
  - **Mass-Change Warning:** Displays a prominent banner before bulk queueing if `> 20%` or `> 5,000` bundles flip to `MODIFIED` in one sync.
  - **DB Row-Level Delta:** Compares `previous_master.db` vs `current_master.db` per table by primary key (`CATEGORY_RULES` + newly added tables) to surface added/changed/removed rows in the combined "What's New" view.
  - **Reports:** Export delta summaries as Markdown, CSV, or JSON (`REMOVED` items reported, never queued).

---

## 5. Proposed Clean Repository Structure

    Kyouka-Asset-Explorer/
    ├── .gitignore                    # Blocks *.db, *.db-shm, *.db-wal, *.unity3d, *.usm, *.acb, *.awb, data/, workspace/, tools/
    ├── LICENSE
    ├── README.md                     # English setup, usage, and architecture overview
    ├── pyproject.toml                # Python >=3.11,<3.15, PySide6, UnityPy==1.25.x, requests, Pillow
    ├── launch_kyouka.bat             # Windows GUI launcher (py -3.12)
    ├── config/
    │   ├── settings.default.json     # Endpoints, paths, concurrency=4, default stop_at, external tool paths
    │   ├── glossary.json             # Cygames developer codename definitions & ID decoder rules
    │   ├── tree_rules.json           # External prefix/regex virtual folder grouping rules
    │   └── user_labels.json          # Optional user label overrides
    ├── docs/
    │   ├── audit/
    │   │   └── overlap-matrix.md     # Phase 0 3-repo audit matrix
    │   ├── ARCHITECTURE.md           # English technical architecture & verified Phase 0 findings
    │   └── DEVELOPER_GLOSSARY.md     # English Cygames internal naming reference
    ├── src/
    │   └── kyouka/
    │       ├── __init__.py           # Single __version__ source
    │       ├── main.py               # GUI entrypoint + ProcessPoolExecutor freeze_support()
    │       ├── cli.py                # Minimal P1 headless CLI (sync, delta report, fetch)
    │       ├── core/
    │       │   ├── config.py         # Typed settings loader & workspace paths
    │       │   ├── models.py         # Dataclasses (ManifestEntry, DiffItem, Job, Provenance)
    │       │   └── state_store.py    # WAL SQLite + single-writer queue + snapshot/inventory queries
    │       ├── cdn/
    │       │   ├── version_finder.py # A2 order: estertion single request -> verify -> bounded fallback
    │       │   ├── manifest.py       # Verified 2-hash parser + atomic staging sync + virtual tree builder
    │       │   └── downloader.py     # ThreadPoolExecutor(4), streaming, Range resume, hash verify, cache
    │       ├── db/
    │       │   ├── master_db.py      # Immutable RO reader, schema discovery, P1 raw CSV/JSON/SQL export
    │       │   ├── updater.py        # Hardened roboninon.win HEAD probe, quick_check, close->os.replace
    │       │   ├── fts_index.py      # Background FTS5 trigram builder + <3-char LIKE fallback
    │       │   ├── resolver.py       # A1 verified 1-hop & 2-hop DB -> CDN join rules + manifest check
    │       │   └── db_delta.py       # Row-level master.db diff by primary key
    │       ├── context/
    │       │   ├── glossary.py       # Codename glossary + Story/Unit ID decoders
    │       │   ├── annotator.py      # Layered label resolution with provenance tags
    │       │   └── bepinex_guard.py  # Ported read-only RedirectedResources duplicate badge (P1)
    │       ├── delta/
    │       │   ├── engine.py         # Bundle-level diff, acknowledged baseline, mass-change guard
    │       │   └── reports.py        # Markdown / CSV / JSON delta report exporters
    │       ├── pipeline/
    │       │   ├── runner.py         # Stop-stage orchestrator + ProcessPoolExecutor isolation
    │       │   ├── unity_ops.py      # UnityPy 1.25.x (6000.0.58f2) raw extract + Texture2D/Sprite PNG
    │       │   ├── story_codec.py    # Ported lossless ADV codec (decode for UI; encode for tests only)
    │       │   ├── subtitle_ops.py   # MonoBehaviour recordList JSON decoder
    │       │   ├── media_ops.py      # Opt-in P2 external UsmToolkit/ffmpeg & vgmstream runners
    │       │   └── handoff.py        # D1 RAW .unity3d export to workspace/handoff/
    │       └── ui/
    │           ├── main_window.py    # 3-panel PySide6 window + top toolbar + bottom queue dock
    │           ├── workers.py        # Qt signal bridge (no cross-thread UI calls)
    │           ├── tree_panel.py     # Lazy-loaded Catalog Tree + separate Smart Views
    │           ├── asset_table.py    # Center list, filters, tri-state selection, dry-run dialog
    │           ├── context_drawer.py # Collapsible 3-tab drawer (Context / Glossary / Raw Metadata)
    │           ├── delta_view.py     # Combined "What's New" (CDN + DB delta) & acknowledge controls
    │           ├── queue_dock.py     # Download/Extract/Convert progress, cancel, retry, English logs
    │           └── settings_dialog.py
    └── tests/                        # Synthetic fixtures only (no copyrighted game data committed)

---

## 6. Phased Execution Plan & Binding Guardrails (G1–G8)

### Guardrails
- **G1:** Implement strictly phase-by-phase (0 to 6). Do not start Phase N+1 until Phase N exit criteria pass.
- **G2:** Stop and report on any live probe/smoke/schema failure. Zero silent workarounds.
- **G3:** The CUT list (Section 1.3) is binding. No scope creep.
- **G4:** Strict English-only UI, comments, docstrings, logs, and docs.
- **G5:** Safety archive (`git tag legacy-v1-archive` + verified external `.zip`) MUST exist before deleting `OLD/` or `OLD2/`. Never rewrite git history without explicit owner approval.
- **G6:** Mandatory automated tests per phase using synthetic fixtures (manifest parser, delta snapshots + pre-load independence, `story_codec` byte-exact round-trip, resolver SQL on synthetic mini-DB, DB atomic swap). Real-asset golden tests stay local/gitignored with explicit skip reporting.
- **G7:** One logical change per commit; hardened `.gitignore` before any cleanup commit; zero game data or DB files committed.
- **G8:** Every phase ends with a structured Exit Report: built artifacts, test results, deviations (zero or approved), and open questions.

### Phase Roadmap
- **Phase 0 (In Progress):** Prior-art 3-repo audit (`overlap-matrix.md`), live probes (`estertion`, `roboninon.win`, 2-hash 3-pool check, story path template, text-subset size), Unity 6 `UnityPy 1.25.x` smoke tests, A1 DB schema verification, FTS5/Windows worker checks, non-destructive safety archive (`legacy-v1-archive` + zip), and Misora handoff cross-check.
- **Phase 1 — Clean Scaffold & Catalog Core:** Execute owner-approved repo cleanup (`OLD/`, `OLD2/`, `git rm --cached master.db-shm master.db-wal`), initialize `src/kyouka/`, implement A2 version discovery, verified 2-hash manifest parser, `state.sqlite` WAL + single-writer queue, atomic staging snapshots, virtual tree + Smart Views, and Catalog Search.
- **Phase 2 — Context Engine & DB Integration:** Implement immutable `master.db` reader, hardened `roboninon.win` updater (close -> backup -> `os.replace()` -> reopen), background FTS5 `trigram` indexer, A1 verified 1-hop/2-hop DB -> CDN resolver with manifest verification, glossary annotator, and Context Drawer data layer.
- **Phase 3 — Downloader & Decoupled Pipeline:** Implement `ThreadPoolExecutor(4)` streaming downloader with Range resume, verified hash check, hash-addressed cache, Dry-Run preflight, Stop-Stage runner (`download`/`extract`/`convert`), crash-isolated `ProcessPoolExecutor` extraction (`story_codec` decode, subtitle JSON, lossless PNG), offline reprocessing, and `D1` Misora RAW `.unity3d` handoff.
- **Phase 4 — Unified Delta Center:** Implement silent first baseline, manual `acknowledged_at`, mass-change warning, independent CDN + DB row-level delta (with A7 pre-load tests), selective delta queueing, and MD/CSV/JSON changelog reports.
- **Phase 5 — PySide6 Desktop GUI Completion & P1 Utilities:** Complete 3-panel window, Context Drawer, Delta Center, Queue dock, P1 read-only raw DB export, P1 Local Extracted Text FTS5 search, P1 read-only BepInEx badge, and P1 minimal CLI (`sync`, `delta report`, `fetch --preset`).
- **Phase 6 — Opt-In Media, Packaging & QA:** Wire optional external Movie/Audio converters, PySide6 **onedir** Windows build, English `README.md` / `docs/`, English-only CI grep check, and full acceptance verification.

---

## 7. Master Acceptance Checklist
- [ ] Zero code editing required to browse, search, select, or download CDN assets.
- [ ] Deterministic virtual folder tree + separate DB-assisted Smart Views + Raw CDN Path toggle.
- [ ] Text-first discovery; Textures secondary; Movies/Audio strictly opt-in (unchecked by default with size guard).
- [ ] `DB -> CDN` search resolves verified JP/EN `master.db` metadata (1-hop & 2-hop) to manifest-verified CDN bundles in <= 3 clicks; missing CDN entries marked `DB Reference Only`.
- [ ] Context Drawer displays verified metadata + Glossary Legend + Raw Metadata with explicit provenance tags; nothing fabricated.
- [ ] Stop-stage pipeline (`download` / `extract` / `convert`) runs independently; offline reprocessing works without re-downloading; raw originals are never overwritten (`data/cache/<pool>/<hash>`).
- [ ] `D1` handoff outputs unmodified RAW `.unity3d` bundles preserving exact CDN filenames (zero renaming/redirection).
- [ ] `master.db` opened `mode=ro&immutable=1` (zero `-wal`/`-shm` sidecars); updates close connection before atomic `os.replace()` and retain history.
- [ ] Independent CDN and DB updates pass A7 pre-load test (neither blocks the other).
- [ ] Delta uses silent first baseline, atomic staging snapshots, manual `acknowledged_at`, and mass-change warning.
- [ ] Zero translation/CAT/repack/`reinject-db` UI exists; P1 raw DB export is read-only raw data only.
- [ ] Single runtime (`Python 3.12 + PySide6 + UnityPy 1.25.x`); all UI, logs, comments, and docs strictly in English.