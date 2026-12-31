# Shared Codex Rules, Amendments & System Contracts (`v1.3`)

**Scope:** Binding across ALL Phases (`PHASE_1` through `PHASE_6`, including `PHASE_5A` and `PHASE_5B`). Every phase prompt inherits every rule, schema, amendment, and boundary defined in this document.

---

## 1. Binding Guardrails (`G1–G8`)

- **G1 (Strict Phase Gating):** Implement strictly phase-by-phase. Never begin Phase `N+1` until all exit gates and tests in Phase `N` pass.
- **G2 (Stop-and-Report):** If a safety check, live probe, schema assumption, or test fails unexpectedly, STOP and report the exact command and error output. Zero silent workarounds or guessed SQL. If the same failure persists for three consecutive attempts, stop debugging and report the concise traceback plus one evidence-based root-cause hypothesis; do not apply speculative patches.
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
  - Per-thread `threading.local()` read connections set check_same_thread=False, PRAGMA query_only=ON, and PRAGMA busy_timeout=5000. They remain thread-confined during normal use; check_same_thread=False exists only so the owner can close tracked handles after all workers have stopped. StateStore.close() sets _closing=True, rejects late writes with StoreClosedError, closes tracked read handles under the registry lock, drains/stops the writer, then checkpoints WAL. Shutdown must quiesce workers before close.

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
    stage        TEXT NOT NULL,                  -- downloaded | extracted | converted | unavailable (terminal HTTP result)
    cache_path   TEXT NOT NULL,                  -- data/cache/<pool>/<md5_hash>
    output_path  TEXT NULL,                  -- stage output DIRECTORY relative to workspace_dir, POSIX separators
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
  - `get_entry_observation_bounds(pool: str, logical_path: str) -> tuple[str | None, str | None]`: Returns First Seen and Last Content Change. First Seen is the earliest snapshot containing the path. Last Content Change is the latest snapshot where the asset was newly added/re-added or its md5_hash differs from the immediately previous committed snapshot; url_hash/size-only changes do not count. Join both snapshot IDs to truth_version; NEVER use lexical MIN/MAX(truth_version).
  - `get_local_inventory_stages(pool: str, logical_path: str, md5_hash: str | None = None) -> list[dict]`: Returns locally recorded stages (`downloaded`, `extracted`, `converted`, `unavailable`) and paths.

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
- config/user_labels.json is optional mutable runtime state at get_runtime_root()/config/user_labels.json. It is not tracked, bundled, or required. Missing file means an empty override map. Manual format: {"schema_version": 1, "overrides": {"a/storydata_4010078.unity3d": {"label": "...", "note": "..."}}}.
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

- **A1 — Resolver Schema Verification Gate:** The first seven-column Markdown table supplies Rule ID, Status, CDN Pattern, and provenance evidence only. The Exact Join SQL cell is verification evidence and MUST NEVER be executed verbatim. Parameterized executable queries live in resolver.RULE_BINDINGS, keyed by Rule ID. A rule without a matching binding, valid pattern, or required result columns is disabled with a structured warning. Bind runtime values with ?; never interpolate user data. Zero guessed joins and zero loose substring CONFIRMED mappings.
- **A2 — Version Discovery Order & Cooldown:** Check `data/versions.json` cooldown (`>=60s`) -> single browser-UA `requests.get()` to `redive.estertion.win/last_version_jp.json` -> verify Akamai manifest availability -> only on failure run bounded `HEAD`-only probing (`step=10`, `max=20`). Never run a 30-parallel brute-force loop.
- **A3 — Atomic Download Commit, Deduplication & Pause/Cancel Cleanup:** Streaming writes to `<cache_path>.part` -> verify exact byte size AND lowercase `md5_hash` (`col1`) -> atomic `replace_with_retry()` to `data/cache/<pool>/<md5_hash>`. Per-thread `requests.Session`, in-flight `(pool, md5_hash)` deduplication, `Accept-Encoding: identity`, non-retryable `403/404/410`, one retry from byte `0` on resumed MD5 mismatch. `Pause` preserves `.part`; `Cancel` deletes `.part`.
- **A4 — Qt Threading & Single-Writer SQLite Discipline:** Never block the Qt GUI thread with HTTP, SQLite writes, FTS5 builds, or `UnityPy` extraction. All `StateStore` writes flow through one dedicated single-writer queue thread; worker threads emit Qt signals; `MainWindow` retains strong references to workers and executes ordered `closeEvent()` teardown.
- **A5 — Atomic Background FTS5 `trigram` & `<3`-Char `LIKE` Fallback:** Rebuild off the startup/GUI thread. In the first rebuild transaction, DELETE FROM fts_db_text, set db_status='building', and clear db_sha256; populate bounded chunks; publish db_sha256 then db_status='ready' only after full success. Any non-ready state returns a status result, never partial hits. Queries >=3 characters are quoted as an FTS5 phrase with embedded double quotes doubled. Queries <3 characters use escaped LIKE against fts_db_text.content only, on a worker thread, with LIMIT 500 and cancellation via conn.interrupt().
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

## 7. v1.4 Binding Clarifications — Supersede Conflicting Earlier Wording

### 7.1 Codex Context and Phase Discipline
- Each phase prompt contains Facts You May Rely On and Allowed Files to Create/Modify. Load only this shared contract, the current prompt, and the previous G8 Public Interface Summary. Do not load the full master plan, Phase 0 baseline, traceability matrix, other phase prompts, or legacy scripts during implementation.
- During iteration run Ruff when installed, then py -3.12 -m pytest -m "not slow" -q --tb=short. Mark 300k-row scale tests, process-crash tests, and frozen executable tests as slow; run them at the phase exit gate.
- Every phase runs architecture-boundary and CUT-absence tests. Repeated identical failure three times is a mandatory G2 stop.

### 7.2 Selection and Job Ownership (Phase 1B)
- JobSpec is a frozen, picklable dataclass of primitives only: pool, logical_path, md5_hash, url_hash, size, asset_class, stop_at, keep_raw, handoff.
- SelectionSpec is a frozen input model containing snapshot_id, optional pools, manifest_names, path_prefix, glob, asset_classes, and explicit include/exclude identifiers.
- core/selection.py owns paginated SQL-backed iter_entries(store, spec) and pure build_jobs(entries, stop_at_by_class, keep_raw, handoff). CLI and GUI MUST use this builder; never materialize the full catalog in the UI.
- Phase 4 exposes delta/jobs.py:iter_delta_entries(...); it delegates actual job creation to core/selection.py. By default only ADDED and MODIFIED with change_kind='content' are queueable. REMOVED, url_only, and size_only are not queueable.
- Prefix queries use indexed binary range predicates or a proven case-sensitive indexed equivalent, never default ASCII case-insensitive LIKE 'prefix%'. Verify EXPLAIN QUERY PLAN; do not toggle global case_sensitive_like.

### 7.3 Manifest, Tree, and Asset Classification
- Normalize AssetBundles index col0: trim whitespace, strip leading slash, remove one optional leading manifest/ prefix, then require a safe basename ending _assetmanifest. Skip empty rows and self-reference. Reject traversal, URL schemes, and arbitrary subdirectories. Store only the normalized basename.
- Test both manifest/storydata2_assetmanifest and storydata2_assetmanifest producing the exact same URL and stored manifest_name.
- Tree resolution order: prefix_rules before manifest_groups; longest matching prefix wins; configuration order breaks equal-length ties; fallback_group is last. all2_assetmanifest is catch-all and never overrides a specific prefix.
- Evidence-based asset classes only: Movie pool -> movie; Sound pool -> audio; verified a/storydata_<numeric-id>.unity3d path -> story except a/storydata_still_ and a/storydata_spine_still_ -> texture; verified icon2/unit2 image paths -> texture. Unproven rows -> other. Keep subtitle/text supported but do not assign live rows without evidence; Phase 0 found zero live movie-subtitle rows in checked manifests.

### 7.4 Resolver Binding Contract
- Markdown Exact Join SQL cells are verification samples only. Runtime SQL exists only in an explicit resolver.RULE_BINDINGS map. ITEM-01 uses two independent statements, one for item_data and one for equipment_data.
- Normalize CDN patterns by stripping backticks, splitting on semicolons and literal separator ' and ', and trimming. Supported placeholders are <column> and <column//N> where N is a positive integer literal; evaluate with Python integer floor division. No other expression grammar is allowed.
- A concrete pattern contains only [a-z0-9_/.] after placeholder substitution and ends in .unity3d. Prose, wildcard *, spaces, unresolved notes, or malformed placeholders never emit a candidate.
- NULL/non-integer placeholder values produce no candidate and a structured diagnostic. VERIFIED rules without a binding or parity match are disabled for the run. DATE-01 is context-only and does not infer time zones or release dates.
- build_reverse_index() returns dict[(pool, logical_path), list[ResolvedContext]] and preserves many-to-one matches. Active snapshot means latest committed snapshot. Build/rebuild on a worker thread after DB swap or snapshot change.

### 7.5 FTS5 Stored-Content Contract
- Index only sqlite_master objects with type='table' and name not LIKE 'sqlite_%'; exclude views and SQLite internal tables. Quote all table and column identifiers with quote_ident().
- fts_db_text.pk_value is a JSON array of PK values in PK order; tables without PK use ["rowid", rowid]. Leave entity_type/entity_id empty at index time; resolver enriches hits at query time.
- <3-char LIKE is a scan of the FTS content table, not a trigram-index lookup. It runs on a worker, searches fts_db_text.content only, caps at 500 results, and supports conn.interrupt(). If index is not ready, return status without hits.

### 7.6 StateStore and Mutable User Labels
- Read connections use check_same_thread=False only to allow owner-thread closure after worker shutdown; never share a connection concurrently. close() is idempotent, sets _closing, rejects late writes, stops/joins writer, closes tracked read handles, then checkpoints.
- user_labels.json is optional runtime state at get_runtime_root()/config/user_labels.json. It is not tracked, generated as a live default, resolved through get_resource_path(), or bundled. Missing file means {}. Add /config/user_labels.json to .gitignore.

### 7.7 Pipeline, Inventory, and Cache
- local_inventory.output_path always stores the stage output DIRECTORY relative to workspace_dir with POSIX / separators. reindex_workspace() resolves full identity by matching output_path against local_inventory; never rebuild a full MD5 from the abbreviated md5[:8] folder.
- All local_inventory writes use ON CONFLICT(pool,logical_path,md5_hash,stage) DO UPDATE for url_hash, cache_path, output_path, updated_at.
- Export both Sprite and Texture2D objects with explicit type suffixes and metadata; do not silently discard one. A zero-object extraction is status empty, not a fake output or exception.
- Terminal HTTP 403/404/410 records stage='unavailable', output_path NULL, expected cache_path, and reason in the task result/log. It is not a decoder failure. A manual retry first deletes the matching unavailable sentinel; a changed MD5 naturally has a distinct inventory identity.
- If .part size >= expected size, verify exact size and MD5. If invalid, delete and restart from byte zero. ENOSPC is terminal and clearly reported.
- data/cache/<pool>/<md5_hash> is the only raw store; workspace/raw does not exist. If keep_raw_originals=False, prune only after requested processing succeeds and no handoff is pending; never prune when stop_at=download. When pruning, remove the downloaded-stage local_inventory row so the UI does not claim the raw file still exists. A later offline reprocess reports raw unavailable; a later handoff request must re-download and verify the raw bundle first.
- Do not add task timeouts that depend on private ProcessPoolExecutor internals or imply a hung native decoder can be safely interrupted. Document this limitation; replay all unfinished tasks after BrokenProcessPool using a completed-task set.

### 7.8 Delta and Master DB Update Safety
- mass_change_warning counts only change_kind='content'; report url_only and size_only separately and never count them toward the banner.
- If downloaded master.db SHA-256 equals the active DB AND target_db_path already is that active path, delete staging and return up_to_date before FTS cancellation, exclusive lock, history copy, or swap. Update only fetched_at and non-null version metadata. If active_path is the legacy root and target_db_path is absent/different, treat this as a path migration: archive the old active DB at most once, promote the verified download to target_db_path, and preserve the existing acknowledgement.
- Same-SHA upserts preserve existing acknowledged_at and archive_path; never replace them with NULL. If version token is missing or incomparable, download and hash before deciding; baseline ETag/Last-Modified are absent.
- db_delta holds MasterDB.lease() for current DB while attaching/diffing; archived previous DB needs no lease. Use sqlite3.connect(':memory:', uri=True), Path.resolve().as_uri() + '?mode=ro&immutable=1', and bound ATTACH filename parameters. Missing archive baseline returns a graceful no-baseline result.

### 7.9 CLI, GUI, and Packaging
- fetch --filter is a case-sensitive glob over logical_path in the active snapshot only. It never bypasses Movie/Sound opt-in or the T5 bulk guard.
- delta report --acknowledge {all,cdn,db}; bare --acknowledge means all. Acknowledge only exact target IDs in the report and print those IDs.
- MainWindow owns QThreadPool(self), never QThreadPool.globalInstance(). If workers remain after the timed wait, ignore/defer close and keep DB resources alive until they finish. Check cancellation per network chunk and use short connect/read timeouts.
- PySide6 is optional gui extra; Ruff/pytest are dev; PyInstaller is build. Pin PySide6 only after the tested Phase 5B version is recorded.
- CLI executable uses dedicated cli_entry.py, calls multiprocessing.freeze_support() first, then dispatches sys.argv[1:] or ['--help']; it never launches GUI. Frozen GUI may have sys.stdout/sys.stderr=None; use file/UI logging.
- Capture actual pip freeze and pip show UnityPy; collect native extension packages supported by that evidence, not speculative ASTC dependencies.

### 7.11 Exact Runtime SQL Examples
The Phase 2 binding registry MUST implement the following parameterized query shapes. Bind IDs with ?; never embed IDs from FTS or user input in SQL.

```sql
-- UNIT-01
SELECT u.unit_id, u.prefab_id, u.prefab_id_battle, p.unit_name, p.voice_id
FROM unit_data AS u LEFT JOIN unit_profile AS p ON p.unit_id = u.unit_id
WHERE u.unit_id = ?;

-- UNIT-02
SELECT u.unit_id, s.story_id, s.story_group_id
FROM unit_data AS u JOIN story_detail AS s ON s.story_group_id = (u.unit_id / 100)
WHERE u.unit_id = ?;

-- STORY-01 / STORY-02 / STORY-03 (use the respective allowlisted table)
SELECT story_id, story_group_id FROM story_detail WHERE story_id = ?;
SELECT story_id, story_group_id FROM event_story_detail WHERE story_id = ?;
SELECT story_id, story_group_id FROM tower_story_detail WHERE story_id = ?;

-- EVENT-02
SELECT event_id, start_time, end_time FROM shiori_event_list WHERE event_id = ?;

-- VISUAL-01
SELECT still_id, story_id, story_group_id FROM still WHERE still_id = ?;

-- ITEM-01 consists of two independently allowlisted lookups
SELECT item_id FROM item_data WHERE item_id = ?;
SELECT equipment_id FROM equipment_data WHERE equipment_id = ?;
```

DATE-01 must use a static allowlist mapping each listed table to its permitted date columns and primary-key column. Resolve only the row already identified by a DB hit, using a bound PK value; do not build a dynamic join and do not infer release semantics or timezone.

### 7.12 MasterDB Lease and StateStore Shutdown Ownership
- MasterDB exposes reader() for a short-lived read-only SQLite connection and lease() for a path-only read lease. Both increment the same active-reader counter and block while writer_waiting/exclusive_held. lease() yields the resolved active_path and prevents it from being swapped until context exit.
- exclusive(timeout=30) sets writer_waiting before waiting for active readers/leases to drain; new readers wait until exclusive release. On timeout raise TimeoutError without modifying the DB.
- db_delta enters master_db.lease() for the current active DB for the full ATTACH/diff duration. Do not open current active_path outside the lease.
- StateStore.close() is called only after GUI/CLI workers are quiescent. It sets _closing, rejects new/queued writes, closes tracked read connections (created with check_same_thread=False only for this owner-thread close), then asks the writer thread to drain queued work, checkpoint WAL, close its writer connection on the writer thread, and exit; owner joins it. close() is idempotent. Never close the writer connection from a foreign thread.

### 7.13 Tree Prefix Configuration Detail
- Add the more specific prefixes a/storydata_still_ and a/storydata_spine_still_ to the texture/story-art group before the general a/storydata_ prefix. Longest-prefix matching must classify these as texture rather than ADV story. Keep the exact group naming consistent with config/tree_rules.json.

### 7.14 TruthVersion Override
- If the estertion version endpoint fails and there is no cached verified TruthVersion, the resolver must use cdn.truth_version_override from settings or return a clear blocked status asking the user for a version. The Phase 5A CLI exposes --truth-version N and passes that value into the sync/version-finder service. Never invent a TruthVersion or a timestamp/hash-based pseudo-version.

### 7.15 Selection Composition and TruthVersion Input
- SelectionSpec.snapshot_id is required. Each supplied base filter (pools, manifest_names, path_prefix, asset_classes) intersects with the others. Explicit include entries are unioned with base-filter matches; explicit excludes are subtracted last and always win. An entry identity is the pair (pool, logical_path). Pagination uses deterministic (pool, logical_path) ordering and keyset pagination.
- path_prefix applies only to ASCII CDN logical paths and uses a binary half-open range. glob is case-sensitive fnmatchcase applied incrementally to paginated logical_path values; it must never materialize the complete catalog. Movie/Sound opt-in policies are applied after filtering and cannot be bypassed by explicit include or glob.
- Build JobSpec only after all selection and safety filters are resolved. JobSpec must not contain sqlite Row objects, Path objects, Qt objects, sessions, futures, or mutable config dictionaries.
- The Phase 1B version finder supports cdn.truth_version_override as the highest-priority explicit owner override after cached verified version fallback is unavailable. Phase 5A adds --truth-version N and passes it to the same service. No synthetic version IDs.

### 7.16 Compact, Text-First Explorer Presentation
- Default Smart View ordering and context emphasis prioritize story, subtitle, and text assets plus their DB/glossary provenance and local processing stage. Texture and image previews remain available but compact and secondary; do not redesign the main surface as an image-first gallery or large preview canvas. Movie/audio remain opt-in.

### 7.17 Observation Bounds Test Contract
- StateStore tests must create ordered snapshots with: initial asset, same MD5 repeated, url_hash-only change, size-only change, MD5 change, removal, and re-add. First Seen remains the initial snapshot; Last Content Change advances only on new/re-added path or MD5 change. Compare snapshot IDs and join to truth_version; version strings are never lexically sorted.