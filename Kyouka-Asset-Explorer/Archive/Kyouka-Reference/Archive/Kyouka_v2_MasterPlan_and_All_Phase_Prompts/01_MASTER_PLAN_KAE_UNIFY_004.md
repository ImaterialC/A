# KAE-UNIFY-004 — KYOUKA ASSET EXPLORER v2: MASTER ARCHITECTURE & SCOPE LOCK

**Document ID:** KAE-UNIFY-004 (v1.1 — Post-Phase 0b Grounded)  
**Date:** 2026-11-30  
**Status:** SCOPE LOCKED — READY FOR FULL-SUITE AUDIT & PHASE 1 EXECUTION  
**Target Game:** *Princess Connect! Re:Dive* (Japanese Server / JP CDN)  
**Target Repository:** `ImaterialC/Kyouka-Asset-Explorer` (`D:\Kyouka-Asset-Explorer`)  
**Prior Art Repositories:**
- `ImaterialC/priconne-asset-extractor` (upstream PAE fork — Unity 6 & 2-hash manifest reference; local: `D:\priconne-asset-extractor-main`)
- `ImaterialC/PriconneAssetExtractor` (`NewDataMiner/` prior art — `db_updater.py`, `resource_cross_ref.py`, `manifest_manager.py`, 49 manifests)  
**Downstream Companion Tool:** `ImaterialC/Misora-Editor` (`D:\Misora-Editor`, `v1.4.15.2`, *Misora: Story Editor*)

---

## 1. Product Identity & Strict Scope Boundaries

**Kyouka Asset Explorer v2** is a desktop **Datamine, Asset Discovery, and Context Explorer** that replaces redundant legacy scripts in Kyouka v1 (`OLD/`, `OLD2/`, CLI menu) and eliminates manual script editing required by PAE.

Its mission is to let users **discover, understand, track across updates, download, and extract** JP CDN assets through a clean visual desktop window, prioritizing **Text** first, **Textures** second, and **Movies/Audio** as opt-in.

### 1.1 Hard Boundary: Kyouka v2 vs. Misora-Editor
- **Kyouka v2 owns:** Live CDN catalog discovery, virtual folder-tree browsing, `master.db`-backed context resolution, Cygames developer glossary decoding, bundle-level Delta Updates, streaming downloads, raw extraction, and readable datamine conversion.
- **Misora-Editor owns:** Story translation, editing, XUAT synchronization, and in-place `.unity3d` binary repacking (`Ctrl+Shift+S`).
- **Locked Handoff Contract (`C1`, `C2`, `D1`, `O1`):**
  - Handoff unit: **RAW `.unity3d` bundle ONLY** (never extracted text).
  - Destination: Configurable handoff directory (default `workspace/handoff/`).
  - Naming: Preserve exact CDN filename (e.g., `storydata_<id>.unity3d`) with **zero renaming, zero restructuring, and zero BepInEx `RedirectedResources` redirection logic**.

### 1.2 In-Scope Deliverables (Locked)

| Priority | Capability | Locked Behavior |
| :--- | :--- | :--- |
| **P0** | **Live CDN Catalog & Virtual Tree** | Discover live `TruthVersion`, parse 2-hash manifests across all 3 pools, browse deterministic virtual folders (`49` official manifests + `config/tree_rules.json`) with a Raw CDN Path view toggle, plus separate DB-assisted Smart Views. |
| **P0** | **Bulk Selection & Dry-Run Preflight** | Tri-state folder/subtree/file checkboxes; pre-download Dry-Run modal showing selected count, already-cached count/bytes, new download count/bytes, and free disk space check. |
| **P0** | **Context Drawer & Glossary Legend** | Collapsible right-hand drawer (`Context` / `Glossary Legend` / `Raw Metadata`) showing verified DB metadata, related assets, developer codename meanings, and explicit provenance tags. |
| **P0** | **3-Scope Search (Layers 1 & 2)** | Unified search bar with `[Catalog]` (manifest/ID/glossary SQL search) and `[DB -> CDN]` (background FTS5 `trigram` + `<3`-char `LIKE` fallback + Phase-0b-verified A1 join rules + Anti-404 manifest check). |
| **P0** | **Master DB Updater & Immutable Reader** | Lightweight `HEAD` check on `https://roboninon.win/db/download` (8-digit version from `Content-Disposition`, fallback `Content-Length`), streamed download, SQLite magic-byte & `PRAGMA quick_check` validation, close-before-`os.replace()`, archive to `data/db/history/`, open strictly `mode=ro&immutable=1`. |
| **P0** | **Bundle-Level Delta Update** | Independent CDN and DB baselines (A7); silent first sync; atomic staging snapshots; manual `acknowledged_at` baseline; `ADDED`/`MODIFIED`/`REMOVED`/`UNCHANGED`; mass-change warning (`>5,000` or `>20%` modified); MD/CSV/JSON reports. |
| **P0** | **Decoupled Stop-Stage Pipeline** | Per-job `stop_at = download | extract | convert` selector (configurable per asset class) + `Keep Raw Originals` (default ON); MD5 content-addressed raw cache; crash-isolated `ProcessPoolExecutor` extraction; offline reprocessing without re-downloading. |
| **P1** | **Read-Only Raw DB Export** | Export raw `master.db` tables, search hits, or DB deltas to UTF-8 BOM `.csv`, raw `.json`, or `.sql` (strictly NO `*_translation` columns, NO carry-over, NO re-inject). |
| **P1** | **Local Extracted Text Search (Layer 3)** | SQLite FTS5 search strictly over locally downloaded & decoded story/subtitle text. Bulk "Download All Stories for Index" preset is **PARKED** (2.23 GB confirmed in Phase 0 T5). |
| **P1** | **BepInEx Guard Badge** | Ported read-only duplicate badge checking an optional user-configured `RedirectedResources` folder (no patch/repack UI). |
| **P1** | **Minimal Headless CLI** | `kyouka sync`, `kyouka delta report --out <path>`, `kyouka fetch --preset <name>` wrapping the exact same UI-agnostic core services. |
| **P2** | **Opt-In Media (Movies & Audio)** | `.usm` -> `.mp4` and `.acb`/`.awb` -> `.wav` via user-configured external binaries (`UsmToolkit`/`ffmpeg`, `vgmstream`); unchecked by default with size warning; graceful disable if binary is missing. |

### 1.3 Officially CUT (Binding — Never Implement in v2)
- All translation workflows: CAT tool formats (Crowdin/Weblate/ParaTranz), `*_translation` CSV columns, translation carry-over, `reinject-db` (`master_patched.db`), dialogue merge-back, SRT editor, Repack/Patch UI tabs.
- Remote content search across undownloaded CDN bundles.
- Deep Unity AssetBundle object-level delta across historical versions.
- Watch-rule auto-queue (saved filter presets only).
- OCR on textures, perceptual-hash image diffs, line-level story diffs, fabricated release timelines.
- Custom query DSL parsers, ABC/plugin registry ceremony, async `httpx` core, multi-language/hybrid IPC runtimes, incremental DB binary patching.
- `asset_registry.py` / BepInEx redirection renaming strategies (`auto_redirect`, `preserve_original`, `match_existing`, `custom_pattern`) inside Kyouka.

### 1.4 Parking Lot (`PARKED` — Owner Approval Required to Re-Open)
- **C# (.NET + Avalonia + `AssetsTools.NET`) rewrite:** Re-open ONLY if `UnityPy` breaks on a future Unity upgrade and `AssetsTools.NET` proves superior compatibility.
- **Downstream `master.db` text patching (`O2`):** Confirmed workflow gap (Misora edits `.unity3d` story bundles and XUAT `.txt`, not `master.db`). Logged here; do NOT re-add `reinject-db` to Kyouka v2.
- **Bulk "Download All Story Bundles for Local Text Index" preset (`T5`):** Measured at 19,441 files / 2.23 GB — parked due to bandwidth/storage cost.
- **Full CLI feature parity** beyond minimal P1 automation commands.
- **Local bundle object inspector** (inspecting Unity objects inside already-downloaded `.unity3d` files).
- **Snapshot per-entry pruning policy** (default is `keep-all`).

### 1.5 Strict English Language Standard (G4)
All GUI strings, dialogs, tooltips, CLI output, logs, error messages, comments, docstrings, and documentation MUST be strictly in **English**. Japanese is permitted ONLY in actual game data, `master.db` records, glossary reference entries, search queries, and test fixtures.

---

## 2. Locked Technical Stack & Concurrency Model

- **Interpreter:** Python `>=3.11, <3.15` (target **Python 3.12 64-bit**; Python 3.15 unsupported due to `lz4` wheel issues). Verified local baseline: Python `3.12.10` 64-bit, SQLite `3.49.1`, `UnityPy 1.25.0`, `requests 2.34.2`, `Pillow 13.0.0`, `lz4 4.4.5`. *(Install `PySide6` before Phase 5.)*
- **GUI Framework:** `PySide6` (Qt 6, LGPL — packaged as **onedir**, never one-file).
- **Unity Reader:** `UnityPy>=1.25.0,<1.26.0` with `UnityPy.config.FALLBACK_UNITY_VERSION = "6000.0.58f2"`.
- **Networking:** `requests.Session()` + `ThreadPoolExecutor(max_workers=4)` + streaming `.part` writes + HTTP `Range` resume + exponential retry/backoff + verified MD5/size check + atomic `os.replace()`. Zero network calls at import time.
- **Extraction Worker Isolation:** CPU-heavy `UnityPy` / `Pillow` extraction runs off the GUI thread via configurable `ProcessPoolExecutor` (`spawn` + `multiprocessing.freeze_support()` on Windows, with `use_process_pool = false` fallback setting) so a corrupt native bundle decode never crashes the GUI.
- **Database Concurrency:**
  - `data/state.sqlite`: `PRAGMA journal_mode=WAL`, `PRAGMA busy_timeout=10000`, `PRAGMA foreign_keys=ON`, and a **single-writer queue** (all mutations execute serially on one dedicated writer thread; Qt UI receives updates strictly via Qt signals).
  - `data/db/master.db`: Opened strictly via `file:<absolute_posix_path>?mode=ro&immutable=1` (zero `-wal`/`-shm` sidecars). Explicitly closed before `os.replace()` during updates on Windows, then reopened.
- **Architecture Style:** Plain Python modules per domain + simple dict dispatch `{asset_class: handler}`. No ABC/plugin boilerplate, no async event loops mixed with Qt.

---

## 3. High-Level System Diagram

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
    |  | - A2 Version Finder |  | - roboninon Updater  |  | - Snapshots DB |  |
    |  | - 2-Hash Parser     |  | - Immutable RO Open  |  | - Ack Baseline |  |
    |  | - Virtual Tree Rule |  | - FTS5 Trigram Index |  | - CDN Diff     |  |
    |  | - Catalog Search    |  | - A1 Verified Join   |  | - DB Row Diff  |  |
    |  +---------------------+  +----------------------+  +-------+--------+  |
    |                                                             |           |
    |  +---------------------+  +---------------------------------+--------+  |
    |  | Glossary & BepInEx  |  | Streaming Downloader & MD5 Cache         |  |
    |  | - Codename Dict     |  | - ThreadPoolExecutor(4) + Range Resume   |  |
    |  | - Provenance Tags   |  | - col2 URL + col1 MD5 + Exact Size Check |  |
    |  | - Read-Only Badge   |  | - data/cache/<pool>/<md5_hash>           |  |
    |  +---------------------+  +--------------------+---------------------+  |
    +------------------------------------------------|------------------------+
                                                     v
    +-------------------------------------------------------------------------+
    |         Decoupled Stop-Stage Pipeline (ProcessPoolExecutor)             |
    |                                                                         |
    |  [download] --> Raw CDN file in MD5 cache + optional D1 handoff copy    |
    |       |           (workspace/handoff/<exact_cdn_filename>.unity3d)      |
    |       +--> [extract] --> Unpacked raw payloads / Texture PNG + meta     |
    |       |                                                                 |
    |       +--> [convert] --> Readable story text (story_codec decode),      |
    |                          defensive subtitle JSON, opt-in Movie/Audio    |
    +-------------------------------------------------------------------------+

---

## 4. Desktop GUI Specification (3-Panel Context-Oriented Layout)

Default width proportions (all resizable via `QSplitter`; right Context Drawer collapsible):

- **Top Toolbar:**
  - `Master DB: v<version>` status badge + `[Check / Update DB]`
  - `CDN: v<TruthVersion>` status badge + `[Sync CDN]`
  - `[Delta Center (N)]` button
  - Unified Search Bar: `[Scope: Catalog | DB -> CDN | Local Extracted]` + search input + `[Search]`
  - `[Settings]`
- **Left Panel (~17%) — Two Clearly Separated Sections:**
  1. **CDN Catalog Tree (Deterministic):** Lazy-loaded `QTreeView` built strictly from Pool -> 49 official manifest names -> `config/tree_rules.json` prefix groups, with a toolbar toggle for **Raw CDN Path View**. `master.db` NEVER re-parents tree nodes.
  2. **Smart Views (Dynamic / DB-Assisted):** Clearly labeled virtual filters (*New & Modified Delta*, *Database-Linked Assets*, *Stories*, *Textures & UI*, *Movies [Opt-In]*, *Audio [Opt-In]*).
- **Center Panel (~63%) — Primary Working Area:**
  - Switches cleanly between **Asset Table**, **Delta Center ("What's New")**, and **DB -> CDN Search Results**.
  - Asset Table columns: `Checkbox | Asset Name | Resolved Context | Class | Size | CDN Status | Local Stage | [Optional] BepInEx`.
  - Text-first default ordering; tri-state folder/subtree selection; quick filter toggles (`Text`, `Texture`, `Movie`, `Audio`, `New`, `Modified`, `Downloaded`, `Unknown`).
  - Context menu: `Download Only`, `Download & Extract`, `Download, Extract & Convert`, `Export Raw to Misora Handoff`, `Reprocess Local (Extract / Convert)`, `Open Containing Folder`.
- **Right Panel (~20%) — Collapsible Context Drawer (3 Tabs):**
  1. **Context:** Resolved entity details (Story Title, Unit/Character, Event, Related Assets, Related DB Records, `First Observed: Snapshot <ver>`, and verified DB `start_time`/`end_time` tagged `DATABASE` with no inferred timezone/semantics). Small thumbnail preview ONLY when a downloaded texture is selected; text snippet when a decoded TextAsset is selected.
  2. **Glossary Legend:** Searchable Cygames developer codename table (`hatsune`, `shiori`, `storydata`, `room`, `still`, `mypage`, `telop`, `tdf`, `abyss`, `spine`, etc.) plus auto-highlighted codenames found in the currently selected asset.
  3. **Raw Metadata:** Exact `logical_path`, `manifest_name`, `pool`, `md5_hash` (`col1`), `url_hash` (`col2`), byte size, `first_seen_version`, `last_seen_version`, local cache/workspace paths, and explicit **Provenance** (`DATABASE`, `GLOSSARY`, `CDN_MANIFEST`, `UNITY_METADATA`, `USER_OVERRIDE`, `UNKNOWN`).
- **Bottom Dock — Operation Queue & Logs:**
  - Per-stage progress bars (`Download` / `Extract` / `Convert`), Pause/Cancel (cleans `.part` temp files), Retry Failed, and concise English log viewer.

---

## 5. Clean Target Repository Structure

    Kyouka-Asset-Explorer/
    ├── .gitignore                    # Blocks *.db, *.db-shm, *.db-wal, *-wal, *-shm, *.sqlite*, *.unity3d, *.usm, *.acb, *.awb, data/, workspace/, tools/, dist/, build/
    ├── LICENSE
    ├── README.md                     # Final English setup, scope boundary, quickstart, legal & PAE attribution
    ├── pyproject.toml                # Python >=3.11,<3.15; PySide6, UnityPy>=1.25.0,<1.26.0, requests, Pillow
    ├── launch_kyouka.bat             # Windows GUI launcher (py -3.12 -m kyouka)
    ├── config/
    │   ├── settings.default.json     # Endpoints, User-Agents, concurrency=4, paths, default stop_at, external tools
    │   ├── glossary.json             # Cygames codename dictionary & ID decoder metadata
    │   ├── tree_rules.json           # Deterministic virtual folder prefix rules for flat a/ paths
    │   └── user_labels.json          # Optional user-defined label overrides
    ├── docs/
    │   ├── audit/
    │   │   ├── overlap-matrix.md     # Preserved Phase 0 3-repo audit
    │   │   └── resolver-rule-table.md# Preserved Phase 0b A1 verified rule ledger (7 VERIFIED / 6 DISABLED)
    │   ├── ARCHITECTURE.md           # English technical architecture & verified Phase 0/0b specs
    │   └── DEVELOPER_GLOSSARY.md     # English Cygames internal naming reference
    ├── scripts/
    │   └── build_windows_onedir.py   # Phase 6 LGPL-compliant PySide6 onedir build script
    ├── src/
    │   └── kyouka/
    │       ├── __init__.py           # Single __version__ source
    │       ├── main.py               # Entrypoint (multiprocessing.freeze_support(), GUI default, CLI dispatch)
    │       ├── cli.py                # Minimal P1 headless CLI (sync, delta report, fetch)
    │       ├── core/
    │       │   ├── config.py         # Typed settings loader & lazy directory creation
    │       │   ├── models.py         # Shared dataclasses & enums (PoolType, AssetClass, Provenance, etc.)
    │       │   └── state_store.py    # WAL SQLite + single-writer queue + snapshot/inventory queries
    │       ├── cdn/
    │       │   ├── version_finder.py # A2: 1x estertion (browser UA) -> Akamai verify -> bounded fallback -> UTC+hash
    │       │   ├── manifest.py       # Verified 2-hash parser, atomic staging, silent first baseline, virtual tree, Catalog Search
    │       │   └── downloader.py     # ThreadPoolExecutor(4), streaming .part + Range resume, col1 MD5 verify, MD5 cache, Dry-Run
    │       ├── db/
    │       │   ├── master_db.py      # mode=ro&immutable=1 reader, schema discovery, P1 raw CSV/JSON/SQL export
    │       │   ├── updater.py        # Hardened roboninon.win HEAD/GET, quick_check, close->history->os.replace->reopen
    │       │   ├── fts_index.py      # Background FTS5 trigram builder + <3-char LIKE fallback
    │       │   ├── resolver.py       # A1 verified rules ONLY (from resolver-rule-table.md) + Anti-404 manifest verification
    │       │   └── db_delta.py       # Independent row-level master.db diff by primary key
    │       ├── context/
    │       │   ├── glossary.py       # Glossary loader + 6-digit Unit / 7-digit Story ID decoders
    │       │   ├── annotator.py      # Layered label & Context Drawer payload builder with provenance
    │       │   └── bepinex_guard.py  # Ported read-only RedirectedResources duplicate badge (P1)
    │       ├── delta/
    │       │   ├── engine.py         # Bundle-level diff, acknowledged baseline, mass-change warning (>5000 or >20%)
    │       │   └── reports.py        # Markdown / CSV / JSON delta report exporters
    │       ├── pipeline/
    │       │   ├── runner.py         # Stop-stage orchestrator + ProcessPoolExecutor isolation + offline reprocessing
    │       │   ├── unity_ops.py      # UnityPy 1.25.x (6000.0.58f2) raw extract + Texture2D/Sprite PNG + .meta.json
    │       │   ├── story_codec.py    # Ported lossless ADV codec (decode for datamine; encode kept in lib for tests only)
    │       │   ├── subtitle_ops.py   # Defensive MonoBehaviour recordList JSON decoder
    │       │   ├── media_ops.py      # Opt-in P2 external UsmToolkit/ffmpeg & vgmstream subprocess wrappers
    │       │   └── handoff.py        # Locked D1 RAW .unity3d export to workspace/handoff/
    │       └── ui/
    │           ├── main_window.py    # 3-panel PySide6 window + top toolbar + bottom queue dock
    │           ├── workers.py        # Qt signal/slot bridge (zero cross-thread UI calls)
    │           ├── tree_panel.py     # Lazy Catalog Tree + separate Smart Views + Raw CDN toggle
    │           ├── asset_table.py    # Center QAbstractTableModel, filters, tri-state selection, Dry-Run modal
    │           ├── context_drawer.py # Collapsible 3-tab drawer (Context / Glossary Legend / Raw Metadata)
    │           ├── delta_view.py     # Combined "What's New" (CDN + DB delta), mass-change banner, acknowledge controls
    │           ├── queue_dock.py     # Per-stage progress, pause/cancel, retry failed, English log pane
    │           └── settings_dialog.py
    └── tests/                        # Synthetic fixtures ONLY (no copyrighted game data committed)

---

## 6. Master Acceptance Checklist (12 Binding Criteria)
1. Zero code editing required to browse, search, select, or download CDN assets.
2. Deterministic virtual folder tree + separate DB-assisted Smart Views + Raw CDN Path toggle.
3. Text-first discovery; Textures secondary; Movies/Audio strictly opt-in (unchecked by default with size guard).
4. `DB -> CDN` search resolves verified `master.db` metadata to manifest-verified CDN bundles in `<= 3` clicks; candidates absent from active manifest display `DB Reference Only` and are non-queueable.
5. Context Drawer displays verified metadata + Glossary Legend + Raw Metadata with explicit provenance tags; nothing fabricated.
6. Stop-stage pipeline (`download` / `extract` / `convert`) runs independently; offline reprocessing works without network; MD5-keyed raw cache never overwrites older raw bundles on `MODIFIED`.
7. `D1` handoff outputs unmodified RAW `.unity3d` bundles preserving exact CDN filenames (zero renaming/redirection).
8. `master.db` opened strictly `mode=ro&immutable=1` (zero `-wal`/`-shm` sidecars); updates close connection before atomic `os.replace()` and archive prior copies to `data/db/history/`.
9. Independent CDN and DB updates pass A7 pre-load tests (neither blocks the other).
10. Delta uses silent first baseline, atomic staging snapshots, manual `acknowledged_at`, and mass-change warning (`>5,000` or `>20%` modified).
11. Zero translation/CAT/repack/`reinject-db` UI exists; P1 raw DB export is strictly read-only raw data (zero `*_translation` columns).
12. Single runtime (`Python 3.12 + PySide6 + UnityPy 1.25.x`); LGPL-compliant onedir Windows packaging; all UI, logs, comments, and docs strictly in English.
