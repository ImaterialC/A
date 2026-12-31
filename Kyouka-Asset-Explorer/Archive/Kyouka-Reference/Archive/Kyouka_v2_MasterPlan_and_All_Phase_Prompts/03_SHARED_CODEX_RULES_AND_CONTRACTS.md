# Shared Codex Guardrails, Schemas & Inter-Phase Contracts

Every Phase 1–6 prompt inherits ALL rules and data contracts defined in this file. No phase may silently rename columns, tables, config keys, or module paths without updating this contract.

---

## 1. Binding Execution Guardrails (G1–G8)
- **G1 (Strict Phase Gating):** Execute ONLY the assigned phase. Never start Phase N+1 until Phase N compile checks, automated tests, and Exit Report are approved.
- **G2 (Stop-and-Report):** On any unexpected dependency, schema, or test failure, STOP and report exact traceback/evidence. Zero silent workarounds, zero guessed SQL.
- **G3 (Binding Scope & Stack):** Single runtime (`Python 3.12`, `PySide6`, `UnityPy>=1.25.0,<1.26.0`, `FALLBACK_UNITY_VERSION = "6000.0.58f2"`, `requests`, `Pillow`, `sqlite3`). Plain modules + dict dispatch. Every item on the CUT list (`01_MASTER_PLAN_KAE_UNIFY_004.md` §1.3) is strictly forbidden.
- **G4 (English-Only Standard):** All UI labels, tooltips, dialogs, CLI output, logs, comments, docstrings, and docs strictly in English. Japanese allowed ONLY in game data, `master.db`, glossary reference values, and synthetic test fixtures.
- **G5 (Cleanup Safety):** Never delete legacy files until verifying `legacy-v1-archive` tag and external zip exist. Never delete untracked local `master.db`. Never rewrite git history.
- **G6 (Mandatory Synthetic Tests):** Every phase ships passing `unittest` suites using synthetic fixtures only (no real copyrighted game assets or `master.db` committed).
- **G7 (Git & Quota Hygiene):** One logical change per commit; never commit `*.db`, `*-wal`, `*-shm`, `.unity3d`, `.usm`, `.acb`, `.awb`, `data/`, `workspace/`, `tools/`, `dist/`, `build/`. Never dump full raw manifests, `master.db`, or `D:\Misora-Editor\misora.py` into model context.
- **G8 (Uniform Exit Report):** Every phase concludes with: (1) commits & files changed, (2) exact `compileall` and `unittest` command outputs, (3) spec deviations (`0` or explicitly flagged), (4) blockers/open items.

---

## 2. Canonical `data/state.sqlite` Schema Contract (Owned by `core/state_store.py`)

Configured on every connection with:
- `PRAGMA journal_mode=WAL;`
- `PRAGMA foreign_keys=ON;`
- `PRAGMA busy_timeout=10000;`
- All write transactions execute strictly through `StateStore`'s **single-writer queue** (one dedicated writer thread; `close()` flushes queue cleanly).

```sql
CREATE TABLE IF NOT EXISTS cdn_snapshots (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    truth_version     TEXT NOT NULL,
    fetched_at        TEXT NOT NULL,          -- ISO-8601 UTC
    acknowledged_at   TEXT NULL,              -- NULL until acknowledged; auto-set on snapshot #1
    manifest_set_hash TEXT NOT NULL,          -- SHA-256 of sorted manifest payloads
    note              TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS cdn_entries (
    snapshot_id       INTEGER NOT NULL REFERENCES cdn_snapshots(id) ON DELETE CASCADE,
    pool              TEXT NOT NULL,          -- 'AssetBundles' | 'Sound' | 'Movie'
    manifest_name     TEXT NOT NULL,          -- e.g. 'storydata2_assetmanifest'
    logical_path      TEXT NOT NULL,          -- e.g. 'a/storydata_4010078.unity3d'
    md5_hash          TEXT NOT NULL,          -- col1 (32-hex MD5 integrity checksum)
    url_hash          TEXT NOT NULL,          -- col2 (16-hex CDN pool URL key)
    size              INTEGER NOT NULL,       -- col4 exact byte size
    asset_class       TEXT NOT NULL,          -- 'story'|'subtitle'|'text'|'texture'|'movie'|'audio'|'other'
    PRIMARY KEY (snapshot_id, pool, logical_path)
);
CREATE INDEX IF NOT EXISTS idx_cdn_entries_snap_manifest ON cdn_entries(snapshot_id, manifest_name);
CREATE INDEX IF NOT EXISTS idx_cdn_entries_snap_class    ON cdn_entries(snapshot_id, asset_class);
CREATE INDEX IF NOT EXISTS idx_cdn_entries_identity      ON cdn_entries(pool, logical_path);
CREATE INDEX IF NOT EXISTS idx_cdn_entries_md5           ON cdn_entries(md5_hash);

CREATE TABLE IF NOT EXISTS local_inventory (
    pool              TEXT NOT NULL,
    logical_path      TEXT NOT NULL,
    md5_hash          TEXT NOT NULL,          -- col1 (32-hex content key)
    url_hash          TEXT NOT NULL,          -- col2 (16-hex URL key)
    stage             TEXT NOT NULL,          -- 'downloaded' | 'extracted' | 'converted'
    cache_path        TEXT NOT NULL,          -- data/cache/<pool>/<md5_hash>
    output_path       TEXT NULL,
    updated_at        TEXT NOT NULL,          -- ISO-8601 UTC
    PRIMARY KEY (pool, logical_path, md5_hash, stage)
);

CREATE TABLE IF NOT EXISTS db_versions (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    db_version        TEXT NULL,              -- 8-digit version from Content-Disposition if available
    sha256            TEXT NOT NULL UNIQUE,
    content_length    INTEGER NOT NULL,
    etag              TEXT NULL,
    last_modified     TEXT NULL,
    fetched_at        TEXT NOT NULL,          -- ISO-8601 UTC
    acknowledged_at   TEXT NULL,              -- Independent from cdn_snapshots.acknowledged_at (A7)
    archive_path      TEXT NULL               -- Path in data/db/history/
);

CREATE TABLE IF NOT EXISTS fts_meta (
    index_name        TEXT PRIMARY KEY,       -- 'fts_db_text' | 'fts_extracted_text'
    source_key        TEXT NOT NULL,          -- master.db sha256 or schema version
    built_at          TEXT NOT NULL
);

-- Built in Phase 2 (keyed by master.db sha256 in fts_meta)
CREATE VIRTUAL TABLE IF NOT EXISTS fts_db_text USING fts5(
    table_name  UNINDEXED,
    pk_value    UNINDEXED,
    column_name UNINDEXED,
    entity_type UNINDEXED,
    entity_id   UNINDEXED,
    content,
    tokenize='trigram'
);

-- Built in Phase 5 (Layer 3: local downloaded/extracted story & subtitle text ONLY)
CREATE VIRTUAL TABLE IF NOT EXISTS fts_extracted_text USING fts5(
    pool         UNINDEXED,
    logical_path UNINDEXED,
    md5_hash     UNINDEXED,
    output_path  UNINDEXED,
    content,
    tokenize='trigram'
);
```

---

## 3. Canonical `config/settings.default.json` Contract
All paths resolve relative to project root unless absolute:
- `cdn.host`: `"prd-priconne-redive.akamaized.net"`
- `cdn.version_url`: `"https://redive.estertion.win/last_version_jp.json"`
- `cdn.browser_user_agent`: `"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"`
- `cdn.unity_user_agent`: `"UnityPlayer/2021.3.20f1 (UnityWebRequest/1.0, libcurl/7.84.0-DEV)"`
- `db.update_url`: `"https://roboninon.win/db/download"`
- `paths.data_dir`: `"data"`
- `paths.state_db`: `"data/state.sqlite"`
- `paths.master_db`: `"data/db/master.db"` (Note: if `data/db/master.db` does not exist but legacy root `master.db` exists, detect cleanly or allow configuring path in Settings without moving the user's file silently.)
- `paths.db_history_dir`: `"data/db/history"`
- `paths.cache_dir`: `"data/cache"`
- `paths.workspace_dir`: `"workspace"`
- `paths.handoff_dir`: `"workspace/handoff"`
- `paths.reports_dir`: `"workspace/reports"`
- `paths.bepinex_dir`: `""` (optional)
- `paths.usmtoolkit_exe`: `""` (optional P2)
- `paths.ffmpeg_exe`: `""` (optional P2)
- `paths.vgmstream_exe`: `""` (optional P2)
- `download.max_workers`: `4`
- `download.timeout_sec`: `30`
- `download.retries`: `3`
- `download.mass_change_count_threshold`: `5000`
- `download.mass_change_ratio_threshold`: `0.20`
- `pipeline.keep_raw_originals`: `true`
- `pipeline.use_process_pool`: `true`
- `pipeline.default_stop_at`: `{"story": "convert", "subtitle": "convert", "text": "extract", "texture": "extract", "movie": "download", "audio": "download", "other": "download"}`

---

## 4. Module Ownership & Dependency Direction (No Circular Imports)
- `core/` -> stdlib only (`config`, `models`, `state_store`). Never imports `cdn/`, `db/`, `pipeline/`, or `ui/`.
- `cdn/` -> imports `core/`, `requests`.
- `db/` -> imports `core/`, `requests`, `sqlite3`.
- `context/` -> imports `core/`, `db/`.
- `delta/` -> imports `core/`, `db/`, `context/`.
- `pipeline/` -> imports `core/`, `UnityPy`, `Pillow` (lazy/isolated inside worker functions where appropriate).
- `cli.py` -> imports `core/`, `cdn/`, `db/`, `delta/`, `pipeline/`. Never imports `PySide6`.
- `ui/` -> imports `PySide6` + services via `ui/workers.py`. Zero SQL queries, HTTP calls, or `UnityPy` calls directly inside widget classes.
