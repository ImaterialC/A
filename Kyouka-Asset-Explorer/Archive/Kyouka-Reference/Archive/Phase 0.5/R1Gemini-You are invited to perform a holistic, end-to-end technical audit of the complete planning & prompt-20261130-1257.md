**Created:** 11/30/2026 12:39:43  
**Updated:** 11/30/2026 12:39:43  
**Exported:** 11/30/2026 12:57:54  

## Gemini:

Overall architecture, scope discipline, and Phase 0/0b empirical grounding are strong — **zero CUT features** (translation editors, CAT `*_translation`, carry-over, `reinject-db`, repack UI, or BepInEx redirection) leaked into the prompts, and the locked stack (`Python 3.12 + PySide6 + UnityPy 1.25.x + requests + Pillow + sqlite3`) is respected throughout. However, the audit identified **5 blockers**, **7 contract mismatches**, and **8 concurrency/Windows edge-case gaps** that will cause Phase 1–6 execution stalls, live CDN sync failures, or Windows runtime errors if executed verbatim.

---

## BLOCKER

### B-1. `cdn_entries` Primary Key Collision Across Overlapping JP Sub-Manifests (Live Sync Rollback)
* **Files & Sections:** `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §2 (`cdn_entries`); `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` Step 4 item 2 (`manifest.py`).
* **Defect:** `cdn_entries` enforces `PRIMARY KEY (snapshot_id, pool, logical_path)`, while Phase 1 instructs Codex to fetch `manifest_assetmanifest` and *all* listed sub-manifests and bulk-insert them in one atomic transaction. In live *Princess Connect! Re:Dive* JP manifests, aggregate/overlapping manifests (such as `all2_assetmanifest` alongside `storydata2_assetmanifest` or `icon2_assetmanifest`) can contain identical `(pool, logical_path)` rows. An un-deduplicated `INSERT` will trigger `sqlite3.IntegrityError` and roll back the entire sync; a naive `INSERT OR REPLACE` will let fetch order decide `manifest_name`, randomly breaking virtual folder grouping and `asset_class` classification.
* **Copy-Pasteable Fix** (add to `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` Step 4 item 2 under **Atomic Staging Sync**):
`​`​`markdown
- **Sub-Manifest Index & Deterministic Deduplication:**
  - Parse `manifest_assetmanifest` rows to extract sub-manifest names (stripping any leading `manifest/` prefix) and skip aggregate/redundant index entries such as `all2_assetmanifest` when specific category sub-manifests are present (or assign catch-all manifests lowest precedence).
  - Deduplicate staged rows in memory by `(pool, logical_path)` before bulk insert: specific category manifests (e.g., `storydata2_assetmanifest`, `icon2_assetmanifest`, `bg2_assetmanifest`) take precedence over generic/catch-all manifests (`all2_assetmanifest`, `common`), sorted deterministically by `manifest_name`. If duplicate rows disagree on `(md5_hash, url_hash, size)`, log an English warning and keep the higher-precedence entry.
`​`​`

---

### B-2. Missing `src/kyouka/__main__.py` Breaks `launch_kyouka.bat` (`py -3.12 -m kyouka`)
* **Files & Sections:** `01_MASTER_PLAN_KAE_UNIFY_004.md` §5; `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` Step 2 item 2; `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` Step 1 item 4.
* **Defect:** `launch_kyouka.bat` executes `py -3.12 -m kyouka %*`, which requires `src/kyouka/__main__.py`. Neither the master repo layout nor any Phase 1–6 prompt creates `__main__.py`, guaranteeing `No module named kyouka.__main__; 'kyouka' is a package and cannot be directly executed`.
* **Copy-Pasteable Fix** (add to `01_MASTER_PLAN_KAE_UNIFY_004.md` §5 and `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` Step 2 item 2):
`​`​`markdown
- `src/kyouka/__main__.py` (thin module delegating `from kyouka.main import main; raise SystemExit(main())` so `py -3.12 -m kyouka` works; in Phase 1 stub `src/kyouka/main.py` with a minimal placeholder `main()` returning 0 until Phase 5 wires CLI/GUI dispatch).
`​`​`

---

### B-3. Internal Contradiction in `resolver-rule-table.md` Rule Counts (Guaranteed Phase 2 G2 Stall)
* **Files & Sections:** `02_PHASE0_VERIFIED_BASELINE.md` §5; `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` Verified Phase 0/0b Inputs item 2, Step 4 item 1, and Step 6 item 4.
* **Defect:** `02_PHASE0_VERIFIED_BASELINE.md` §5 states `docs/audit/resolver-rule-table.md` contains **7 `VERIFIED` and 6 `DISABLED`** rules, yet its own bullet summary immediately underneath enumerates **9** verified categories (`unit asset naming`, `unit-to-bond-story 2-hop`, `story_detail`, `event_story_detail`, `tower_story_detail`, `still`, `item/equipment icons`, `Shiori event naming`, `start_time/end_time`) and only **4** disabled categories (`skill icon`, `dialogue voice`, `Hatsune event filename`, `shiori_event_story_detail`). Meanwhile, `PHASE_2` hardcodes `"the 7 VERIFIED rules"` and `"the 6 DISABLED rules"` in three places. When Codex reads the actual on-disk table and finds a different count (or finds a rule marked `VERIFIED` for DB columns only with an `unresolved` CDN pattern), Guardrail G2 will force an immediate stall or cause Codex to arbitrarily drop/enable rules.
* **Copy-Pasteable Fix:**
  1. Reconcile `02_PHASE0_VERIFIED_BASELINE.md` §5 with the exact Rule IDs in `D:\Kyouka-Asset-Explorer\docs\audit\resolver-rule-table.md`.
  2. Replace the hardcoded counts in `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` (Verified Inputs item 2, Step 4 item 1, Step 6 item 4) with:
`​`​`markdown
- Read `D:\Kyouka-Asset-Explorer\docs\audit\resolver-rule-table.md` directly from disk as the single source of truth (do not hardcode an expected rule count).
- Encode EVERY row with `Status == VERIFIED` and a concrete CDN pattern into `VERIFIED_CDN_RULES`, and EVERY row with `Status == VERIFIED` and `CDN Pattern == N/A` (e.g., `DATE-01`) into `VERIFIED_METADATA_RULES`.
- Every row with `Status == DISABLED` OR an `unresolved` CDN pattern MUST be registered with `enabled=False` and never executed (zero guessed SQL).
- In `tests/test_phase2_resolver.py`, parse `docs/audit/resolver-rule-table.md` and assert exact 1:1 Rule ID and enabled/disabled parity between the markdown ledger and `resolver.py`.
`​`​`

---

### B-4. `db_versions.archive_path` Ownership Bug, Lost First DB Delta, and `UNIQUE(sha256)` Crash
* **Files & Sections:** `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §2 (`db_versions`); `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` Step 2 item 2; `prompts/PHASE_4_DELTA_ENGINE_REPORTS.md` Step 2.
* **Defect:** Three interacting bugs in the `db_versions` lifecycle:
  1. When `updater.py` moves the *previous* active `master.db` (`V1`) to `data/db/history/master_<prev>.db` and inserts a row for the *new* active DB (`V2`), the prompt never instructs updating `V1`'s row with `archive_path`. Phase 4 (`db_delta.py`) needs the baseline row's `archive_path` to locate the old DB file — which will be `NULL` (or mistakenly stored on `V2`'s row).
  2. If the user already has a local `master.db` (`db_versions` is initially empty) and runs their first update (`V1 -> V2`), `PHASE_2` sets `acknowledged_at` on the newly inserted `V2` row as the silent baseline, erasing the `V1 -> V2` delta.
  3. `sha256 TEXT NOT NULL UNIQUE` will raise `sqlite3.IntegrityError` if a user re-downloads or restores a previously seen DB file.
* **Copy-Pasteable Fix** (replace item 4 under **Windows-Safe Atomic Swap** in `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` Step 2 item 2):
`​`​`markdown
   1. If `db_versions` is empty AND an active `master.db` already exists on disk, seed it first as row #1 (`sha256 = current_sha256`, `acknowledged_at = UTC_NOW`, `archive_path = NULL`) so the pre-existing DB is the silent baseline (A7).
   2. Explicitly call `master_db.close()` so Windows releases the file handle.
   3. If active `master.db` exists, move/copy it to `data/db/history/master_<prev_ver_or_utc>.db` and record that exact path as `prev_archive_path`.
   4. Atomically activate the staged file via `os.replace(temp_path, target_db_path)`.
   5. In one `StateStore` single-writer transaction: (a) `UPDATE db_versions SET archive_path = prev_archive_path WHERE id = prev_row_id` (if a previous row existed), and (b) `INSERT INTO db_versions (...) VALUES (..., archive_path=NULL) ON CONFLICT(sha256) DO UPDATE SET fetched_at=excluded.fetched_at, db_version=COALESCE(excluded.db_version, db_versions.db_version), archive_path=NULL` (setting `acknowledged_at = UTC_NOW` ONLY if `db_versions` was empty before step 1).
   6. Call `master_db.reopen()` (`mode=ro&immutable=1`).
`​`​`

---

### B-5. Windows Cross-Drive `os.replace()` Failure (`WinError 17`) in `updater.py` and `handoff.py`
* **Files & Sections:** `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §3 (`paths.master_db`, `paths.handoff_dir`); `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` Step 2 item 2; `prompts/PHASE_3_DOWNLOADER_PIPELINE_HANDOFF.md` Step 4.
* **Defect:** `PHASE_2` hardcodes the staging file to `data/db/master.db.downloading`, even though `paths.master_db` is user-configurable and may reside on another drive (e.g., `E:\` vs `D:\`) or at repo root. On Windows, `os.replace()` across volumes raises `OSError: [WinError 17] The system cannot move the file to a different disk drive`. Likewise, `PHASE_3` `handoff.py` says "atomic `.tmp` + `os.replace()`" without constraining `.tmp` to live inside `handoff_dir` (if Codex uses `tempfile.NamedTemporaryFile()`, it defaults to `C:\Users\...\Temp` and fails `os.replace()` to `D:\`). Also, the fallback semantics when `data/db/master.db` is missing and legacy root `master.db` exists are ambiguous for writes.
* **Copy-Pasteable Fix:**
  * In `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` Step 2 item 2:
`​`​`markdown
- Stream download in 64 KB chunks to `target_db_path.parent / f".{target_db_path.name}.downloading"` (same directory/volume as `target_db_path` so Windows `os.replace()` never hits `WinError 17`).
- Fallback rule: if configured `paths.master_db` (`data/db/master.db`) does not exist but legacy root `master.db` exists, `MasterDB` may open legacy root `master.db` read-only (`mode=ro&immutable=1`), while `updater.py` ALWAYS writes updates to the configured `paths.master_db` (default `data/db/master.db`) and NEVER mutates or moves legacy root `master.db`.
`​`​`
  * In `prompts/PHASE_3_DOWNLOADER_PIPELINE_HANDOFF.md` Step 4 item 1:
`​`​`markdown
- Write bytes to `Path(handoff_dir) / f".{filename}.tmp"` (same directory/volume as destination) before calling `os.replace(tmp_path, dest_path)`.
`​`​`

---

## CONTRACT MISMATCH

### CM-1. Phase 1 Commit 1 Leaves `test_story_codec_characterization.py` Broken Until Commit 2
* **Files & Sections:** `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` Step 1 items 2 & 5 vs Step 2 items 1–3.
* **Defect:** Step 1 (Commit 1) deletes `modules/`, moves `story_codec.py` into `src/kyouka/pipeline/story_codec.py`, and rewrites `tests/test_story_codec_characterization.py` to import `kyouka.pipeline.story_codec`, but `src/kyouka/__init__.py`, `src/kyouka/pipeline/__init__.py`, and `pyproject.toml` are not created until Step 2 (Commit 2). Additionally, `config/glossary.json` is instructed to be created in *both* Step 1 item 2 and Step 2 item 3.
* **Copy-Pasteable Fix** (update `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` Step 1 item 2 & Step 2 item 3):
`​`​`markdown
- In Step 1 item 2: Create minimal `src/kyouka/__init__.py` (`__version__ = "2.0.0-dev"`) and `src/kyouka/pipeline/__init__.py` alongside `src/kyouka/pipeline/story_codec.py` so `kyouka.pipeline.story_codec` is a valid package in Commit 1. Also finalize `config/glossary.json` in Commit 1 (remove duplicate creation bullet from Step 2 item 3, keeping only `settings.default.json`, `tree_rules.json`, and `user_labels.json` in Commit 2).
`​`​`

---

### CM-2. Missing Canonical JSON Schemas for `glossary.json`, `tree_rules.json`, and `user_labels.json`
* **Files & Sections:** `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §3; `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` Step 2 item 3 & Step 4 item 2; `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` Step 5 item 1.
* **Defect:** `PHASE_1` instructs Codex to create `glossary.json`, `tree_rules.json`, and `user_labels.json` "per `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §3", but §3 only defines `settings.default.json`. Because Phase 1 (`cdn/manifest.py` Catalog Search + `VirtualTreeBuilder`) and Phase 2 (`context/glossary.py`) both consume `glossary.json`, leaving its schema unspecified invites format drift and duplicate JSON loaders.
* **Copy-Pasteable Fix** (append to `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §3):
`​`​`markdown
### 3.1 Auxiliary Config Schemas (`config/`)
- `config/glossary.json`: `{"version": 1, "entries": [{"code": "hatsune", "scope": "event", "meaning": "Story Event", "notes": "Standard limited-time story event prefix."}]}`
- `config/tree_rules.json`: `{"version": 1, "fallback_group": "other", "rules": [{"group": "storydata", "label": "Story Scripts", "pool": "AssetBundles", "prefixes": ["a/storydata_"]}]}` (evaluated in listed order; first prefix match wins; `pool` optional).
- `config/user_labels.json`: `{"version": 1, "overrides": {"a/storydata_4010078.unity3d": "Custom English Label"}}`
- Provide shared JSON loaders in `core/config.py` so `cdn/` (Phase 1) and `context/` (Phase 2) share one parser with zero circular imports.
`​`​`

---

### CM-3. Phase 2 Depends on `first_seen`/`last_seen` (Specified in Phase 4) + Lexicographic `MIN/MAX(truth_version)` Bug
* **Files & Sections:** `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §4; `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` Step 3 item 3; `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` Step 5 item 2; `prompts/PHASE_4_DELTA_ENGINE_REPORTS.md` Step 1 item 4.
* **Defect:** Two linked issues:
  1. Phase 2 (`context/annotator.py`) requires `first_seen_version`, `last_seen_version`, and `local_inventory` stages, yet Phase 1 (`core/state_store.py`) does not define readers for either, and `first_seen`/`last_seen` is only specified in Phase 4 (`delta/engine.py`). Under §4, `context/` cannot import `delta/` (`delta/` already imports `context/`).
  2. Phase 4 computes `first_seen_version` as `MIN(snapshot.truth_version)` and `last_seen_version` as `MAX(snapshot.truth_version)` on a `TEXT` column. Lexicographic `MIN/MAX` breaks whenever numeric versions vary in length (`"9999999" > "10071800"`) or mix with fallback identities (`"utc:2026-..." > "10071800"` even if a newer numeric version follows).
* **Copy-Pasteable Fix** (add to `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` Step 3 item 3 and update `prompts/PHASE_4_DELTA_ENGINE_REPORTS.md` Step 1 item 4):
`​`​`markdown
- In `core/state_store.py` (Phase 1), implement:
  - `get_entry_observation_bounds(pool: str, logical_path: str) -> tuple[str | None, str | None]`: returns `(first_seen_version, last_seen_version)` by selecting `s.truth_version` from the rows with `MIN(e.snapshot_id)` and `MAX(e.snapshot_id)` (ordered by monotonically increasing `cdn_snapshots.id`, NEVER `MIN/MAX(s.truth_version)`).
  - `get_local_inventory_stages(pool: str, logical_path: str, md5_hash: str) -> list[dict]`: returns all recorded `local_inventory` rows for that asset/hash.
- Both Phase 2 (`context/annotator.py`) and Phase 4 (`delta/engine.py`) call these `StateStore` helpers directly.
`​`​`

---

### CM-4. Circular Dependency (`db/db_delta.py` <-> `delta/`) and Undocumented `pipeline/` -> `cdn/` Import
* **Files & Sections:** `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §4; `prompts/PHASE_3_DOWNLOADER_PIPELINE_HANDOFF.md` Step 3 item 2; `prompts/PHASE_4_DELTA_ENGINE_REPORTS.md` Step 2 item 3.
* **Defect:**
  1. `PHASE_4` Step 2 places `build_whats_new_summary()` inside `src/kyouka/db/db_delta.py` to join `CdnDeltaResult` + `DbDeltaResult`, creating a circular dependency (`db/` <-> `delta/`) and violating `03_` §4 (`db/` may only import `core/`, `requests`, `sqlite3`).
  2. `PHASE_3` `pipeline/runner.py` invokes `cdn/downloader.py`, which is omitted from `03_` §4 (`pipeline/ -> imports core/, UnityPy, Pillow`).
* **Copy-Pasteable Fix:**
  * Move `build_whats_new_summary()` from `PHASE_4` Step 2 (`src/kyouka/db/db_delta.py`) to `PHASE_4` Step 1 (`src/kyouka/delta/engine.py`).
  * Update `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §4 line for `pipeline/` to:
`​`​`markdown
- `pipeline/` -> imports `core/`, `cdn/` (for `runner.py` download stage only), `UnityPy`, `Pillow` (lazy/isolated inside worker functions; never imported at package top level).
`​`​`

---

### CM-5. CLI `--preset` Unspecified & `--preset story` Conflicts With Parked `T5` (2.23 GB Bulk Story Preset)
* **Files & Sections:** `01_MASTER_PLAN_KAE_UNIFY_004.md` §1.2 & §1.4; `02_PHASE0_VERIFIED_BASELINE.md` §4; `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` Boundary & Step 1 item 4.
* **Defect:** Phase 5 Boundary explicitly bans adding the parked 2.23 GB bulk story download preset (`T5`), yet Step 1 item 4 adds `kyouka fetch --preset <text|textures|story|delta-text>` with no formal definition of what each preset selects and no safeguard against downloading 19,441 story bundles (2.23 GB) or all textures (multi-GB).
* **Copy-Pasteable Fix** (replace the `kyouka fetch` line in `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` Step 1 item 4):
`​`​`markdown
  - `kyouka fetch --preset <delta-text|delta-textures|delta-default|text|textures|story> [--filter <substring>] [--stop-at download|extract|convert] [--dry-run] [--handoff] [--allow-bulk]`
    - Preset class mappings: `delta-text` = unacknowledged delta (`story`, `subtitle`, `text`); `delta-textures` = unacknowledged delta (`texture`); `delta-default` = unacknowledged delta (`story`, `subtitle`, `text`, `texture`); `text` / `textures` / `story` = active catalog filtered to those classes.
    - **T5 Safety Guard:** Catalog-wide presets (`text`, `textures`, `story`) MUST require `--filter <substring>`, `--dry-run`, or explicit `--allow-bulk`; otherwise print the Dry-Run size warning and exit non-zero without downloading.
`​`​`

---

### CM-6. Missing `export_raw_db_delta()` Function Contract Between Phase 4 and Phase 5
* **Files & Sections:** `prompts/PHASE_4_DELTA_ENGINE_REPORTS.md` Step 3; `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` Step 1 item 1 & Step 3 item 4.
* **Defect:** `PHASE_5` `delta_view.py` requires a `[Export Raw DB Delta (Read-Only)]` button, but `PHASE_4` `delta/reports.py` CSV export only defines CDN delta columns (`status, pool, manifest_name, logical_path, ...`), and `PHASE_5` Step 1 only defines `export_raw_table()` / `export_raw_rows()` on `MasterDB`.
* **Copy-Pasteable Fix** (add item 4 to `prompts/PHASE_4_DELTA_ENGINE_REPORTS.md` Step 3):
`​`​`markdown
4. **Raw DB Delta Exporter (`export_raw_db_delta(db_delta, out_path, fmt="csv"|"json")`):**
   - Exports `DbDeltaResult` row changes using UTF-8 BOM (`utf-8-sig`) for CSV and UTF-8 JSON with strictly raw columns (`status`, `table_name`, `pk_value`, `column_name`, `old_value`, `new_value`) — zero `*_translation` columns, zero carry-over. Wired directly to Phase 5 `[Export Raw DB Delta (Read-Only)]`.
`​`​`

---

### CM-7. `main.py` Dispatch Rule Breaks `KyoukaAssetExplorer.exe --help` in Phase 6
* **Files & Sections:** `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` Step 1 item 4; `prompts/PHASE_6_MEDIA_PACKAGING_QA.md` Step 2 item 3.
* **Defect:** Phase 5 specifies "if CLI subcommand provided, dispatches `cli.py`; otherwise launches PySide6 `MainWindow`", while Phase 6 verifies `dist/KyoukaAssetExplorer/KyoukaAssetExplorer.exe --help` exits 0. Because `--help` / `-h` / `--version` are flags rather than subcommands, a literal subcommand check will launch the GUI instead of printing help and exiting 0.
* **Copy-Pasteable Fix** (replace `src/kyouka/main.py` bullet in `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` Step 1 item 4):
`​`​`markdown
- `src/kyouka/main.py`: Calls `multiprocessing.freeze_support()` first. If `len(sys.argv) > 1` (covering `--help`, `-h`, `--version`, `sync`, `delta`, `fetch`), dispatches `cli.main(sys.argv[1:])` without importing `PySide6`. Only when `len(sys.argv) == 1` (or explicit `gui` argument) imports and launches PySide6 `MainWindow`.
`​`​`

---

## EDGE-CASE GAP

### EG-1. Shared `requests.Session()` Across Threads + Concurrent Same-MD5 `.part` Race
* **Files & Sections:** `01_MASTER_PLAN_KAE_UNIFY_004.md` §2; `prompts/PHASE_3_DOWNLOADER_PIPELINE_HANDOFF.md` Step 1 item 2.
* **Gap:** (a) `requests.Session` is not thread-safe when shared across `ThreadPoolExecutor(max_workers=4)`. (b) If two queued entries in the same batch share an identical `(pool, md5_hash)`, two threads will concurrently write/replace the same `data/cache/{pool}/{md5_hash}.part`, causing Windows `PermissionError` or checksum corruption.
* **Copy-Pasteable Fix** (add to `prompts/PHASE_3_DOWNLOADER_PIPELINE_HANDOFF.md` Step 1 item 2):
`​`​`markdown
- Use `threading.local()` so each worker thread owns a dedicated `requests.Session()` (closed cleanly when `AssetDownloader.close()` runs) rather than sharing one `Session` across threads.
- Deduplicate queued entries by `(pool, md5_hash)` before submitting to `ThreadPoolExecutor` so each unique file is downloaded once to `.part`, then record `local_inventory` rows for all matching `logical_path` entries sharing that hash.
`​`​`

---

### EG-2. Windows SQLite Handle Leaks (`WinError 32`), Reader `WAL` Contention, and Partial FTS5 Cancel State
* **Files & Sections:** `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §2; `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` Step 3 item 3; `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` Step 3.
* **Gap:**
  1. In Python `sqlite3`, `with sqlite3.connect(...) as conn:` commits/rolls back on exit but **does not close the connection**, frequently triggering Windows `PermissionError: [WinError 32]` during `TemporaryDirectory` test teardown.
  2. Executing `PRAGMA journal_mode=WAL` on every read connection causes unnecessary write-header contention; `WAL` persists in the DB file header and should only be set once on the writer connection.
  3. Rebuilding `fts_db_text` across 998 tables in one queue item blocks all other `StateStore` writes; if cancelled midway without first clearing `fts_meta`, subsequent runs can treat a half-built index as complete. Also, search behavior while indexing is still running is unspecified.
* **Copy-Pasteable Fix:**
  * In `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §2:
`​`​`markdown
- Set `PRAGMA journal_mode=WAL;` once on the dedicated writer connection during `StateStore.__init__()`. Configure short-lived read connections with `PRAGMA busy_timeout=10000;` and `PRAGMA query_only=ON;`, and always close them explicitly (`contextlib.closing(conn)` or `try/finally: conn.close()`) to prevent Windows `WinError 32` handle locks. Implement context manager (`__enter__`/`__exit__`) on both `StateStore` and `MasterDB`.
`​`​`
  * In `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` Step 3 item 2:
`​`​`markdown
- Rebuild protocol: (a) Batch 0 deletes `fts_meta` row `'fts_db_text'` and clears `fts_db_text` via `submit_write()`; (b) stream table text in chunks (e.g., 2,000 rows per `submit_write()` call), checking `cancel_event` between chunks so other `StateStore` writes are never starved; (c) write `fts_meta(source_key=master_db_sha256)` ONLY in the final batch after 100% completion. Expose `is_building` / progress state so `search_db_text()` returns an explicit `"Index building"` status rather than silent empty results.
`​`​`

---

### EG-3. Uncapped `ProcessPoolExecutor` Workers, Windows `spawn` Pickling, & PySide6 Worker Lifetime / Teardown Order
* **Files & Sections:** `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §3; `prompts/PHASE_3_DOWNLOADER_PIPELINE_HANDOFF.md` Step 3 item 3; `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` Step 2 items 1–2.
* **Gap:**
  1. `settings.default.json` defines `download.max_workers` but not `pipeline.max_workers`; Python's default `ProcessPoolExecutor()` spawns `os.cpu_count()` processes (16–24+ `UnityPy` processes on modern Windows desktops).
  2. Under Windows `spawn`, passing `Config`, `StateStore`, or `threading.Event` into worker functions fails with `PicklingError`.
  3. In PySide6, `QRunnable` instances without strong Python references can be garbage-collected mid-run (`Internal C++ object already deleted`), and closing `StateStore`/`MasterDB` before `QThreadPool.waitForDone()` crashes active background threads.
* **Copy-Pasteable Fix:**
  * Add `"pipeline.max_workers": 4` (capped at `min(config.pipeline.max_workers, os.cpu_count() or 2)`) to `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §3.
  * Add to `prompts/PHASE_3_DOWNLOADER_PIPELINE_HANDOFF.md` Step 3 item 3: `Pass ONLY plain picklable primitives (str/Path/dict) to the top-level worker function — never StateStore, Config, or threading primitives.`
  * Add to `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` Step 2 items 1–2:
`​`​`markdown
- Track active `ServiceWorker` instances in a `set` on `MainWindow` (discarding on `finished`/`error`) to prevent premature PySide6 GC.
- Enforce exact `closeEvent()` teardown order: (1) set all active `cancel_event`s -> (2) `QThreadPool.globalInstance().waitForDone()` -> (3) shut down `ProcessPoolExecutor` (`cancel_futures=True`) -> (4) `StateStore.close()` -> (5) `MasterDB.close()`.
`​`​`

---

### EG-4. `shutil.disk_usage()` Raises `FileNotFoundError` on Lazy Uncreated Directories on Windows
* **Files & Sections:** `prompts/PHASE_3_DOWNLOADER_PIPELINE_HANDOFF.md` Step 1 item 1 (`calculate_dry_run`).
* **Gap:** Because `core/config.py` creates runtime directories lazily, `data/cache` and `workspace/` do not exist on a fresh checkout; calling `shutil.disk_usage(cache_dir)` directly raises `FileNotFoundError` on Windows.
* **Copy-Pasteable Fix** (add to `prompts/PHASE_3_DOWNLOADER_PIPELINE_HANDOFF.md` Step 1 item 1):
`​`​`markdown
- Resolve the nearest existing ancestor directory (falling back to `path.resolve().anchor`) before calling `shutil.disk_usage()` so Dry-Run never fails when `cache_dir` or `workspace_dir` has not been created yet.
`​`​`

---

### EG-5. Duplicate 113k-Row Snapshots on No-Op `[Sync CDN]` Clicks
* **Files & Sections:** `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` Step 4 item 2 (`Atomic Staging Sync`).
* **Gap:** Clicking `[Sync CDN]` twice when the game has not updated inserts another ~113,000 duplicate `cdn_entries` rows into `state.sqlite` every time.
* **Copy-Pasteable Fix** (add to `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` Step 4 item 2):
`​`​`markdown
- Before writing a new snapshot, compare `(truth_version, manifest_set_hash)` against `StateStore.get_latest_snapshot()`. If both match (and `force=False`), skip inserting duplicate rows and return `(latest_snapshot, changed=False)`.
`​`​`

---

### EG-6. `fts_extracted_text` Duplicate Hits on Reprocess/Reindex + `<3`-Char `LIKE` Wildcard Escaping
* **Files & Sections:** `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` Step 3 item 3; `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` Step 1 item 2.
* **Gap:** (a) SQLite FTS5 tables do not enforce uniqueness, so offline reprocessing or manual reindexing will insert duplicate search hits unless old rows are deleted first. Also, manual folder reindexing needs a deterministic fallback when scanning files on disk without `local_inventory` rows. (b) In `<3`-char `LIKE '%query%' ESCAPE '\'`, unescaped `%`, `_`, or `\` in `query` act as SQL wildcards.
* **Copy-Pasteable Fix:**
  * In `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` Step 3 item 3: `Escape \, %, and _ in query before wrapping with %...% for LIKE ... ESCAPE '\'.`
  * In `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` Step 1 item 2: `On incremental update, DELETE FROM fts_extracted_text WHERE output_path = ? before INSERT; on manual "Reindex Local Extracted Folder", clear fts_extracted_text first and join metadata from local_inventory (falling back to pool="AssetBundles", md5_hash="", logical_path=relative_path for untracked local files).`

---

### EG-7. Left `QTreeView` Lazy Tri-State Checkboxes vs 100k Leaf-Node Performance Trap
* **Files & Sections:** `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` Step 3 item 1 (`tree_panel.py`).
* **Gap:** Without clarifying tree granularity, Codex may attempt to populate 113,000 leaf file items inside `QTreeView` when expanding or checking a parent folder, freezing Qt.
* **Copy-Pasteable Fix** (add to `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` Step 3 item 1):
`​`​`markdown
- `QTreeView` displays folder/group nodes ONLY (`Pool -> Manifest -> tree_rules.json prefix group`, ~hundreds of nodes — NEVER 100k leaf file rows; files live exclusively in the Center `QAbstractTableModel`). Checking a folder/group node stores a folder-level selection spec `(pool, manifest_name, prefix_group)` plus optional per-file exclusions from the center table, resolved via indexed SQL on a background worker before opening Dry-Run.
`​`​`

---

### EG-8. Editable Install Fallback Must Persist Across Phases 2–6
* **Files & Sections:** `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` Step 2 item 1.
* **Gap:** If `setuptools` is absent in Python 3.12.10, `pip install -e . --no-deps --no-build-isolation` will fail; if Codex uses a shell-only `PYTHONPATH=src` workaround in Phase 1, bare `py -3.12 -m unittest discover -s tests -v` in Phases 2–6 will fail with `ModuleNotFoundError: No module named 'kyouka'`.
* **Copy-Pasteable Fix** (update `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` Step 2 item 1):
`​`​`markdown
- Pin `[build-system] requires = ["setuptools>=68"]`, `build-backend = "setuptools.build_meta"`, and `version = "2.0.0-dev"` in `pyproject.toml`.
- Run `py -3.12 -m pip install -e . --no-deps --no-build-isolation`. If editable install fails due to a missing local build backend, add a permanent `src/` `sys.path` bootstrap in `tests/__init__.py` AND set `PYTHONPATH=%~dp0src` in `launch_kyouka.bat` so bare `py -3.12 -m unittest discover -s tests -v` succeeds across Phases 1–6.
`​`​`

---

## MINOR POLISH

### MP-1. `ManifestEntry.pool_url` Should Accept `base_url` Instead of Hardcoding Host
* **Files & Sections:** `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` Step 3 item 2.
* **Fix:** Define `build_pool_url(self, base_url: str = "[https://prd-priconne-redive.akamaized.net](https://prd-priconne-redive.akamaized.net)") -> str` (with `pool_url` property delegating to the default host) so `config.cdn.host` and Phase 3's local `http.server` tests work cleanly without monkey-patching globals.

### MP-2. Initialize All 7 `state.sqlite` Tables Idempotently in Phase 1
* **Files & Sections:** `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §2; `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` Step 3 item 3.
* **Fix:** Have `StateStore` execute the complete §2 DDL (all 7 tables including empty `fts_db_text` and `fts_extracted_text`) in Phase 1 so schema initialization is owned in one place rather than patched incrementally in Phases 2 and 5.

### MP-3. Word-Boundary Regex in Phase 6 English-Only Hygiene Test
* **Files & Sections:** `prompts/PHASE_6_MEDIA_PACKAGING_QA.md` Step 4 item 2 (`test_phase6_english_and_hygiene.py`).
* **Fix:** Specify case-insensitive **word-boundary** regex (`\b(saya|anda|silakan|terjemahan|unduh|folder\s+lama)\b`) so common English words like `"standard"` or `"expandable"` do not false-positive on `"anda"`.

### MP-4. Clarify `convert` No-Op Stage Accounting (`texture`/`other`) & Lazy `UnityPy` Import in `story_codec.py`
* **Files & Sections:** `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` Step 1 item 2; `prompts/PHASE_3_DOWNLOADER_PIPELINE_HANDOFF.md` Step 2 item 2 & Step 3 item 2.
* **Fix:**
  * In Phase 1 Step 1 item 2: state explicitly that `story_codec.py` must keep `import UnityPy` lazy inside bundle functions (never top-level).
  * In Phase 3 Step 3 item 2: state explicitly that when `stop_at="convert"` runs on a class with no convert step (`texture`, `other`), `PipelineRunner` treats Stage 3 as a clean no-op, leaves `local_inventory` at `stage="extracted"`, and does not emit an error or fake `converted` row.

### MP-5. Spec Alignment Polish (`01_MASTER_PLAN` §4 Toolbar, `03_` §3 Unity UA Note, `PHASE_5` GUI Smoke Coverage)
* **Files & Sections:** `01_MASTER_PLAN_KAE_UNIFY_004.md` §4; `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §3; `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` Step 4 item 5.
* **Fix:**
  * Add `[Export Raw DB...]` and opt-in `[ ] Include DB-only text` to `01_MASTER_PLAN_KAE_UNIFY_004.md` §4 Top Toolbar to match `PHASE_5`.
  * Annotate `cdn.unity_user_agent` in `03_` §3 with `(Phase 0b verified HTTP 200 on Akamai CDN — do not modify without live re-probe)`.
  * Add explicit assertions for **Smart Views** and **Raw CDN Path toggle** in `test_phase5_gui_smoke.py` to close 100% test traceability on Master Acceptance Criterion #2.

---

## Verdict: `REVISE BEFORE PHASE 1`

The architecture is sound and ready to build once the targeted contract and prompt patches below are applied. None require re-opening any owner decision or re-running Phase 0.

### Exact Patch List Before Starting Phase 1
1. **`01_MASTER_PLAN_KAE_UNIFY_004.md`**: Add `src/kyouka/__main__.py` to §5 (`B-2`); add `[Export Raw DB...]` & `[ ] Include DB-only text` to §4 (`MP-5`).
2. **`02_PHASE0_VERIFIED_BASELINE.md`**: Reconcile §5 Rule IDs and verified/disabled counts against the on-disk `docs/audit/resolver-rule-table.md` (`B-3`).
3. **`03_SHARED_CODEX_RULES_AND_CONTRACTS.md`**:
   * §2: Clarify writer-only `WAL`, `query_only=ON` + explicit close on read connections, and Phase 1 creation of all 7 tables (`EG-2`, `MP-2`).
   * §3: Add `"pipeline.max_workers": 4` (`EG-3`), §3.1 schemas for `glossary.json`/`tree_rules.json`/`user_labels.json` (`CM-2`), and Phase 0b UA note (`MP-5`).
   * §4: Allow `pipeline/` -> `cdn/` for `runner.py` (`CM-4`).
4. **`prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md`**:
   * Step 1: Create `src/kyouka/__init__.py` & `src/kyouka/pipeline/__init__.py` in Commit 1, finalize `config/glossary.json` in Commit 1, keep `UnityPy` lazy in `story_codec.py` (`CM-1`, `MP-4`).
   * Step 2: Add `src/kyouka/__main__.py` + stub `main.py` (`B-2`), pin `setuptools` + `version = "2.0.0-dev"` + persistent `tests/__init__.py` fallback (`EG-8`).
   * Step 3: Add `build_pool_url()` (`MP-1`), `get_entry_observation_bounds()` (by `snapshot_id`), and `get_local_inventory_stages()` (`CM-3`).
   * Step 4: Add sub-manifest deduplication + precedence rule (`B-1`) and no-op sync check on identical `(truth_version, manifest_set_hash)` (`EG-5`).
5. **`prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md`**:
   * Step 2: Fix `db_versions` pre-existing baseline seeding, superseded `archive_path` update, `ON CONFLICT(sha256)` handling (`B-4`), and same-directory `.downloading` staging + legacy root fallback rule (`B-5`).
   * Step 3: Specify chunked FTS5 rebuild (`fts_meta` cleared in batch 0, written in final batch), `is_building` search status (`EG-2`), and `LIKE` wildcard escaping (`EG-6`).
   * Verified Inputs / Step 4 / Step 6: Replace hardcoded `7`/`6` rule counts with direct `resolver-rule-table.md` parity rules (`B-3`).
6. **`prompts/PHASE_3_DOWNLOADER_PIPELINE_HANDOFF.md`**:
   * Step 1: Ancestor-safe `shutil.disk_usage()` (`EG-4`), `threading.local()` sessions, and `(pool, md5_hash)` download deduplication (`EG-1`).
   * Step 3: Primitive-only `spawn` worker args + `pipeline.max_workers` cap (`EG-3`) and `convert` no-op accounting (`MP-4`).
   * Step 4: Stage handoff `.tmp` inside `handoff_dir` (`B-5`).
7. **`prompts/PHASE_4_DELTA_ENGINE_REPORTS.md`**:
   * Step 1 & Step 2: Use `StateStore.get_entry_observation_bounds()` (`CM-3`) and move `build_whats_new_summary()` into `src/kyouka/delta/engine.py` (`CM-4`).
   * Step 3: Add `export_raw_db_delta()` (`CM-6`).
8. **`prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md`**:
   * Step 1: Deduplicate `fts_extracted_text` before insert/reindex (`EG-6`), define CLI `--preset` mappings + `T5` bulk guard (`CM-5`), and dispatch any `len(sys.argv) > 1` to `cli.py` (`CM-7`).
   * Step 2 & Step 3: Strong `ServiceWorker` refs + exact `closeEvent()` teardown order (`EG-3`), folder-only `QTreeView` selection specs (`EG-7`), and Smart Views / Raw CDN toggle assertions in `test_phase5_gui_smoke.py` (`MP-5`).
9. **`prompts/PHASE_6_MEDIA_PACKAGING_QA.md`**:
   * Step 4: Use `\b` word-boundary regex in `test_phase6_english_and_hygiene.py` (`MP-3`).

Powered by Gemini Exporter (https://www.ai-chat-exporter.com)
