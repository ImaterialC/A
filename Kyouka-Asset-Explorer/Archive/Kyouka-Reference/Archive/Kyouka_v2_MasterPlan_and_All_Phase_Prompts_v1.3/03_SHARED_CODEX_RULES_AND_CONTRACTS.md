# Shared Codex Rules, Amendments & System Contracts (`v1.3`)

**Scope:** Binding across ALL Phases (`PHASE_1` through `PHASE_6`, including `PHASE_5A` and `PHASE_5B`). Every phase prompt inherits every rule, schema, amendment, and boundary defined in this document.

---

## 1. Binding Guardrails (`G1–G8`)

- **G1 (Strict Phase Gating):** Implement strictly phase-by-phase. Never begin Phase `N+1` until all exit gates and tests in Phase `N` pass.
- **G2 (Stop-and-Report):** If a safety check, live probe, schema assumption, or test fails unexpectedly, STOP and report the exact command and error output. Zero silent workarounds or guessed SQL.
- **G3 (Binding CUT List):** Never implement or reintroduce any CUT feature (translation/CAT editors, `*_translation` columns, `reinject-db`, bundle repacking UI, BepInEx renaming/redirection, watch-rule auto-queue, remote bundle content search, deep Unity object delta, OCR, query DSL).
- **G4 (Strict English Standard):** All UI strings, dialogs, CLI text, logs, comments, docstrings, and docs strictly in English. Japanese permitted only in game data, `master.db` records, glossary values, search queries, and test fixtures. (Repo-level GitHub/rclone backup files `.github/` and `.gdrive-sync-filter` are outside the `G4` lint scope.)
- **G5 (Archive & User-Data Protection):** Verify `legacy-v1-archive` (`daf8ac17358c4e64d82e699be1a115a04a8c7ac7`) and external backup ZIP before deleting tracked legacy files. NEVER run `rm -rf` on user directories (`exports/`, `input/`, `output/`, `text/`, `manifests/`) or delete local `master.db`. Never rewrite git history.
- **G6 (Mandatory Automated Testing):** Every phase ships automated `pytest` tests using synthetic fixtures (zero copyrighted game files committed). Real-asset golden tests remain local/gitignored with explicit skip reporting.
- **G7 (Clean Commits & Git Hygiene):** One logical change per commit; every commit keeps tests green. Anchored `.gitignore` committed BEFORE any cleanup. Zero `.db`, `-wal`, `-shm`, `.sqlite*`, `.unity3d`, `.usm`, `.acb`, `.awb` committed.
- **G8 (Standardized Exit Report + Interface Cheat Sheet):** Every phase ends with the exact Exit Report structure in Section 6 below, including a compact Public Interface Summary so the next phase session does not waste tokens re-reading prior modules.
- **Codex Token/Quota Discipline:** NEVER read `D:\Misora-Editor\misora.py`, raw CDN manifests, or full legacy scripts (`OLD2/priconne_tool.py`) into context. Inspect targeted symbols or summarize via short Python commands.

---

## 2. Canonical SQLite DDL (`data/state.sqlite` — Single Owner in Phase 1)

`src/kyouka/core/state_store.py` initializes ALL 7 tables, indexes, and pragmas on first open in Phase 1. No later phase may redefine or alter these core tables ad-hoc.

- **Pragmas & Assertions:**
  - Assert `sqlite3.sqlite_version_info >= (3, 34, 0)` (required for FTS5 `trigram`).
  - Writer connection sets `PRAGMA journal_mode=WAL;`, `PRAGMA synchronous=NORMAL;`, `PRAGMA busy_timeout=5000;`, `PRAGMA foreign_keys=ON;`, and `PRAGMA user_version=1;` once during initialization.
  - Per-thread `threading.local()` read connections set `PRAGMA query_only=ON;` and `PRAGMA busy_timeout=5000;`. Every created read connection is registered in a thread-safe set and explicitly closed in `StateStore.close()` before running `PRAGMA wal_checkpoint(TRUNCATE);` on the writer connection (prevents Windows `WinError 32` file locks in tests and shutdown).

```sql
CREATE TABLE IF NOT EXISTS cdn_snapshots (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    truth_version     TEXT    NOT NULL,
    fetched_at        TEXT    NOT NULL,          -- ISO-8601 UTC
    acknowledged_at   TEXT    NULL,              -- ISO-8601 UTC or NULL
    manifest_set_hash TEXT    NOT NULL,          -- SHA-256 of sorted raw manifests
    note              TEXT    NULL
);

CREATE TABLE IF NOT EXISTS cdn_entries (
    snapshot_id   INTEGER NOT NULL REFERENCES cdn_snapshots(id) ON DELETE CASCADE,
    pool          TEXT    NOT NULL,              -- AssetBundles | Sound | Movie
    manifest_name TEXT    NOT NULL,              -- e.g. storydata2_assetmanifest
    logical_path  TEXT    NOT NULL,              -- e.g. a/storydata_4010078.unity3d
    md5_hash      TEXT    NOT NULL,              -- col1 lowercase 32-hex (integrity & cache key)
    url_hash      TEXT    NOT NULL,              -- col2 lowercase 16-hex (CDN URL key)
    size          INTEGER NOT NULL,
    asset_class   TEXT    NOT NULL,              -- story | subtitle | text | texture | movie | audio | other
    PRIMARY KEY (snapshot_id, pool, logical_path)
);
CREATE INDEX IF NOT EXISTS idx_cdn_entries_snap_manifest ON cdn_entries(snapshot_id, manifest_name);
CREATE INDEX IF NOT EXISTS idx_cdn_entries_snap_class    ON cdn_entries(snapshot_id, asset_class);
CREATE INDEX IF NOT EXISTS idx_cdn_entries_pool_path     ON cdn_entries(pool, logical_path);

CREATE TABLE IF NOT EXISTS local_inventory (
    pool         TEXT NOT NULL,
    logical_path TEXT NOT NULL,
    md5_hash     TEXT NOT NULL,                  -- lowercase 32-hex
    url_hash     TEXT NOT NULL,                  -- lowercase 16-hex
    stage        TEXT NOT NULL,                  -- downloaded | extracted | converted
    cache_path   TEXT NOT NULL,                  -- data/cache/<pool>/<md5_hash>
    output_path  TEXT NULL,
    updated_at   TEXT NOT NULL,                  -- ISO-8601 UTC
    PRIMARY KEY (pool, logical_path, md5_hash, stage)
);
CREATE INDEX IF NOT EXISTS idx_local_inv_lookup ON local_inventory(pool, logical_path, stage);

CREATE TABLE IF NOT EXISTS db_versions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    db_version      TEXT    NULL,                -- 8-digit Content-Disposition version or NULL
    sha256          TEXT    NOT NULL UNIQUE,
    etag            TEXT    NULL,
    last_modified   TEXT    NULL,
    size_bytes      INTEGER NOT NULL,
    fetched_at      TEXT    NOT NULL,            -- ISO-8601 UTC
    acknowledged_at TEXT    NULL,
    archive_path    TEXT    NULL                 -- data/db/history/master_<ver>_<sha8>.db
);

CREATE TABLE IF NOT EXISTS fts_meta (
    key   TEXT PRIMARY KEY,                      -- e.g. 'db_sha256', 'db_status', 'extracted_version'
    value TEXT NOT NULL
);

CREATE VIRTUAL TABLE IF NOT EXISTS fts_db_text USING fts5(
    table_name  UNINDEXED,
    pk_value    UNINDEXED,
    column_name UNINDEXED,
    entity_type UNINDEXED,
    entity_id   UNINDEXED,
    content,
    tokenize='trigram'
);

CREATE VIRTUAL TABLE IF NOT EXISTS fts_extracted_text USING fts5(
    logical_path UNINDEXED,
    md5_hash     UNINDEXED,
    source_kind  UNINDEXED,                      -- story | subtitle | text
    output_path  UNINDEXED,
    content,
    tokenize='trigram'
);
```

- **Required Phase 1 `StateStore` Helpers (Prevents Phase 2 -> Phase 4 Coupling):**
  - `get_entry_observation_bounds(pool: str, logical_path: str) -> tuple[str | None, str | None]`: Resolves `MIN(snapshot_id)` and `MAX(snapshot_id)` for `(pool, logical_path)` and joins back to `cdn_snapshots.truth_version` (NEVER uses lexical `MIN/MAX(truth_version)`).
  - `get_local_inventory_stages(pool: str, logical_path: str, md5_hash: str | None = None) -> list[dict]`: Returns locally recorded stages (`downloaded`, `extracted`, `converted`) and paths.

---

## 3. Canonical JSON Configuration Schemas & Path Resolution (§3)

Read-only bundled resources (`config/*.default.json`, `config/glossary.json`, `config/tree_rules.json`, `config/presets.json`, `docs/audit/resolver-rule-table.md`) MUST be resolved via `core/config.py:get_resource_path(rel_path)` (uses `Path(sys._MEIPASS) / rel_path` when frozen, or repo root in dev). Mutable runtime state (`data/`, `workspace/`, `config/settings.json`) MUST resolve relative to `core/config.py:get_runtime_root()` (uses `Path(sys.executable).parent` when frozen, or repo root in dev).

### 3.1 `config/settings.default.json`
```json
{
  "paths": {
    "data_dir": "data",
    "cache_dir": "data/cache",
    "db_dir": "data/db",
    "master_db": "",
    "workspace_dir": "workspace",
    "handoff_dir": "workspace/handoff",
    "bepinex_redirect_dir": ""
  },
  "cdn": {
    "version_url": "https://redive.estertion.win/last_version_jp.json",
    "akamai_base_url": "https://prd-priconne-redive.akamaized.net",
    "browser_user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "unity_user_agent": "UnityPlayer/6000.0.58f2 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
    "estertion_cooldown_seconds": 60,
    "version_probe_step": 10,
    "version_probe_max": 20,
    "download_workers": 4,
    "request_timeout_seconds": 30,
    "max_retries": 3
  },
  "db": {
    "download_url": "https://roboninon.win/db/download",
    "delta_row_cap_per_table": 10000
  },
  "pipeline": {
    "max_workers": 4,
    "use_process_pool": true,
    "keep_raw_originals": true,
    "default_stop_at": {
      "story": "convert",
      "subtitle": "convert",
      "text": "extract",
      "texture": "extract",
      "movie": "download",
      "audio": "download",
      "other": "download"
    }
  },
  "delta": {
    "mass_change_percent_threshold": 20.0,
    "mass_change_count_threshold": 5000
  },
  "tools": {
    "usm_toolkit_path": "",
    "ffmpeg_path": "",
    "vgmstream_path": ""
  },
  "ui": {
    "page_size": 500,
    "include_db_only_default": false
  }
}
```

### 3.2 `config/glossary.json`
```json
{
  "schema_version": 1,
  "codenames": {
    "hatsune": {
      "label": "Story Event",
      "category": "event",
      "description": "Cygames internal codename for limited-time Story Events (named after the first event featuring Hatsune)."
    },
    "shiori": {
      "label": "Side Story",
      "category": "event",
      "description": "Permanent archived Story Events accessible in Side Stories."
    },
    "storydata": {
      "label": "ADV Story Script",
      "category": "story",
      "description": "Binary ADV dialogue bundle (verified live pattern: a/storydata_<id>.unity3d)."
    }
  },
  "id_patterns": [
    {
      "name": "story_bundle",
      "regex": "^a/storydata_(\\d+)\\.unity3d$",
      "entity_type": "story",
      "example": "a/storydata_4010078.unity3d"
    }
  ]
}
```

### 3.3 `config/tree_rules.json`
```json
{
  "schema_version": 1,
  "manifest_groups": [
    {"id": "story", "label": "Story Scripts", "manifests": ["storydata2_assetmanifest"], "priority": 10},
    {"id": "textures_ui", "label": "Textures & UI", "manifests": ["icon2_assetmanifest", "bg2_assetmanifest", "unit2_assetmanifest", "still2_assetmanifest"], "priority": 20},
    {"id": "events", "label": "Events & Side Stories", "manifests": ["event2_assetmanifest"], "priority": 30},
    {"id": "movies", "label": "Movies [Opt-In]", "manifests": ["movie2manifest"], "priority": 90, "opt_in": true},
    {"id": "sound", "label": "Sound [Opt-In]", "manifests": ["soundmanifest"], "priority": 95, "opt_in": true}
  ],
  "prefix_rules": [
    {"prefix": "a/storydata_", "group": "story", "subfolder": "ADV Stories"},
    {"prefix": "a/icon_icon_unit_", "group": "textures_ui", "subfolder": "Unit Icons"},
    {"prefix": "a/icon_unit_", "group": "textures_ui", "subfolder": "Unit Icons"},
    {"prefix": "a/icon_icon_item_", "group": "textures_ui", "subfolder": "Item Icons"},
    {"prefix": "a/icon_icon_equipment_", "group": "textures_ui", "subfolder": "Equipment Icons"},
    {"prefix": "a/bg_", "group": "textures_ui", "subfolder": "Backgrounds"}
  ],
  "fallback_group": "other"
}
```

### 3.4 `config/user_labels.json` & `config/presets.json`
- `config/user_labels.json`: `{"schema_version": 1, "overrides": {"a/storydata_4010078.unity3d": {"label": "...", "note": "..."}}}`
- `config/presets.json`:
```json
{
  "schema_version": 1,
  "presets": {
    "delta-text": {
      "description": "Unacknowledged ADDED/MODIFIED story, subtitle, and text bundles.",
      "source": "delta",
      "asset_classes": ["story", "subtitle", "text"],
      "stop_at": "convert",
      "allow_bulk_required": false
    },
    "delta-textures": {
      "description": "Unacknowledged ADDED/MODIFIED texture and UI bundles.",
      "source": "delta",
      "asset_classes": ["texture"],
      "stop_at": "extract",
      "allow_bulk_required": false
    },
    "delta-handoff": {
      "description": "Unacknowledged ADDED/MODIFIED story bundles copied raw to Misora handoff.",
      "source": "delta",
      "asset_classes": ["story"],
      "stop_at": "download",
      "handoff": true,
      "allow_bulk_required": false
    }
  }
}
```
*(Note: No whole-catalog `story` preset exists — complies with `T5` PARKED decision.)*

---

## 4. Module Dependency Boundaries (Acyclic Graph)

Allowed import directions ONLY (strictly enforced):

| Layer / Package | May Import From | MUST NEVER Import From |
| :--- | :--- | :--- |
| `kyouka.core` (`config`, `fsutil`, `models`, `state_store`) | stdlib only | `cdn`, `db`, `context`, `delta`, `pipeline`, `ui`, `PySide6`, `UnityPy` |
| `kyouka.cdn` (`version_finder`, `manifest`, `downloader`) | `core`, `requests` | `db`, `context`, `delta`, `pipeline`, `ui`, `PySide6`, `UnityPy` |
| `kyouka.db` (`master_db`, `updater`, `fts_index`, `extracted_fts`, `resolver`, `db_delta`) | `core`, `requests` (updater only) | `cdn`, `delta`, `pipeline`, `ui`, `PySide6`, `UnityPy` |
| `kyouka.context` (`glossary`, `annotator`, `bepinex_guard`) | `core`, `db` | `cdn`, `delta`, `pipeline`, `ui`, `PySide6`, `UnityPy` |
| `kyouka.delta` (`engine`, `reports`) | `core`, `db` | `cdn`, `pipeline`, `ui`, `PySide6`, `UnityPy` |
| `kyouka.pipeline` (`_unity_env`, `runner`, `unity_ops`, `story_codec`, `subtitle_ops`, `media_ops`, `handoff`) | `core`, `cdn`, `UnityPy` (NEVER inside `story_codec.py`), `Pillow` | `db`, `delta`, `ui`, `PySide6` |
| `kyouka.cli` | `core`, `cdn`, `db`, `context`, `delta`, `pipeline` | `ui`, `PySide6` |
| `kyouka.ui` | All core service packages + `PySide6` | — |
| `kyouka.main` | stdlib (`multiprocessing`, `sys`); lazy-imports `cli` OR `ui` | Never eagerly imports `PySide6` when `len(sys.argv) > 1` |

---

## 5. Binding Technical Amendments (`A1–A7`)

- **A1 — Resolver Schema Verification Gate:** Every DB -> CDN SQL join rule MUST come from the first 7-column Markdown table in `docs/audit/resolver-rule-table.md` loaded dynamically via `get_resource_path()`. Rules split deterministically into `kind="cdn_mapping"` (`VERIFIED` + concrete CDN pattern) vs `kind="context_only"` (`VERIFIED` + `CDN Pattern == "N/A"`). `DISABLED` rules stay `enabled=False`. Zero guessed SQL and zero loose substring `CONFIRMED` mappings.
- **A2 — Version Discovery Order & Cooldown:** Check `data/versions.json` cooldown (`>=60s`) -> single browser-UA `requests.get()` to `redive.estertion.win/last_version_jp.json` -> verify Akamai manifest availability -> only on failure run bounded `HEAD`-only probing (`step=10`, `max=20`). Never run a 30-parallel brute-force loop.
- **A3 — Atomic Download Commit, Deduplication & Pause/Cancel Cleanup:** Streaming writes to `<cache_path>.part` -> verify exact byte size AND lowercase `md5_hash` (`col1`) -> atomic `replace_with_retry()` to `data/cache/<pool>/<md5_hash>`. Per-thread `requests.Session`, in-flight `(pool, md5_hash)` deduplication, `Accept-Encoding: identity`, non-retryable `403/404/410`, one retry from byte `0` on resumed MD5 mismatch. `Pause` preserves `.part`; `Cancel` deletes `.part`.
- **A4 — Qt Threading & Single-Writer SQLite Discipline:** Never block the Qt GUI thread with HTTP, SQLite writes, FTS5 builds, or `UnityPy` extraction. All `StateStore` writes flow through one dedicated single-writer queue thread; worker threads emit Qt signals; `MainWindow` retains strong references to workers and executes ordered `closeEvent()` teardown.
- **A5 — Atomic Background FTS5 `trigram` & `<3`-Char `LIKE` Fallback:** Rebuild `fts_db_text` off the startup/GUI thread in chunks: clear `fts_meta` first, insert chunks, commit `fts_meta` last; expose `missing | building | ready` status. Queries `< 3` characters fall back to background `LIKE` with `\`, `%`, `_` escaped via `ESCAPE '\'`.
- **A6 — Immutable `MasterDB` Reader Lease & Windows Maintenance Swap:** Never hold a persistent thread-bound connection to `master.db`. Open short-lived `mode=ro&immutable=1` connections inside `reader()` guarded by a `threading.Condition` reader counter. Before swapping DB: cancel/await FTS5 builder -> acquire `exclusive(timeout=30)` -> copy `master_db.active_path` (including legacy root `master.db`) to `data/db/history/` -> stage download in `target_db_path.parent` -> promote with `replace_with_retry()`.
- **A7 — Pre-Load Independence (CDN vs. DB):** CDN manifest sync and `master.db` update are 100% independent. New CDN assets arriving before `master.db` updates still compute full CDN deltas (displaying `UNKNOWN` provenance where DB lags), and DB updates work even when offline from the CDN.

---

## 6. Standardized Phase Exit Report Template (`G8`)

Every Codex phase MUST terminate with ONE structured English report using these exact sections:

```markdown
# Phase N Exit Report — <Phase Title>

## 1. Status & Commit Log
- Verdict: PASS | BLOCKED
- Commits created (SHA + one-line summary):
  - <sha> <message>

## 2. Artifacts Created / Modified
- <path> — <concise purpose>

## 3. Verification & Test Commands Executed
| Check / Test Command | Result | Notes |
| :--- | :--- | :--- |
| `py -3.12 -m pytest ...` | PASS / FAIL | <count passed, skipped> |

## 4. Contract & Guardrail Compliance
- G3 (Zero CUT leakage): PASS
- G4 (English-only check): PASS
- G7 (Git status / zero tracked data or sidecars): PASS
- Amendments verified in this phase: <list>

## 5. Deviations & Open Questions
- Deviations from spec: NONE (or exact list requiring owner sign-off)
- Blockers / Open questions: NONE (or exact details)

## 6. Public Interface Summary (For Next-Phase Context)
- `<module>`: `ClassName(args)`, `method_name(args) -> ReturnType` (keep compact, <= 30 lines total)
```
