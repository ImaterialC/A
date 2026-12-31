# CODEX EXECUTION PROMPT — PHASE 2: MASTER DB, FTS5 TRIGRAM & A1 CONTEXT ENGINE

**Master Spec:** `01_MASTER_PLAN_KAE_UNIFY_004.md`  
**Verified Baseline:** `02_PHASE0_VERIFIED_BASELINE.md`  
**Shared Contracts:** `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` (ALL rules G1–G8 & DDL apply)  
**Target Workspace:** `D:\Kyouka-Asset-Explorer` (`py -3.12`, Windows 64-bit)

---

## Phase 2 Boundary (Strict — G1)
- Prerequisite: Phase 1 tests green and clean `src/kyouka/` scaffold in place.
- Execute **Phase 2 ONLY**: immutable `master.db` reader, hardened `roboninon.win` updater, background FTS5 `trigram` indexer, A1 verified 1-hop/2-hop `DB -> CDN` Resolver (Search Layer 2), glossary loader/ID decoders, and Context Drawer data provider.
- Do **NOT** implement CDN file downloading, `UnityPy` extraction, Delta Engine, P1 raw DB export UI, or PySide6 windows yet.
- **CUT Enforcement (G3):** Do NOT port `*_translation` CSV columns, translation carry-over, or `reinject_json_translations` (`master_patched.db`).

---

## Verified Phase 0 / 0b Inputs (Authoritative)
1. **Robo Ninon Protocol (`T3`):**
   - URL: `https://roboninon.win/db/download` (browser UA)
   - `HEAD` returns `200 OK` with `Content-Disposition: attachment; filename="PriconneMasterDatabase_<8-digit-ver>.db"` and `Content-Length` (~52.7 MB); `ETag`/`Last-Modified` may be absent.
   - Payload is uncompressed raw SQLite (`SQLite format 3\x00`).
2. **A1 Resolver Source of Truth (`T6`):**
   - Read `D:\Kyouka-Asset-Explorer\docs\audit\resolver-rule-table.md` directly from disk.
   - Implement **ONLY** the **7 `VERIFIED`** rules documented there. Every rule marked **`DISABLED`** (skill icon, dialogue voice, Hatsune event filename, absent `shiori_event_story_detail`, etc.) MUST remain disabled with zero guessed SQL.
3. **Reference Legacy Files (Read via `git show` Only If Needed):**
   - `git show legacy-v1-archive:modules/db_explorer.py` (for `CATEGORY_RULES` and PK discovery only; strip all translation/reinject code).

---

## Phase 2 Tasks

### Step 1 — Immutable Master DB Reader (`src/kyouka/db/master_db.py`) (Commit 1)
1. Open `master.db` strictly via SQLite URI `file:{abs_posix_path}?mode=ro&immutable=1`.
2. Verify zero `-wal`/`-shm` sidecars are ever created next to `master.db`.
3. Provide explicit lifecycle methods: `open()`, `close()`, `reopen()`, `is_available()`, `compute_sha256()`.
4. Port schema discovery (`sqlite_master` + `PRAGMA table_info()` + exact composite PK / `rowid` fallback + `CATEGORY_RULES` with `99_uncategorized_text` fallback) strictly as a read-only metadata inspector.
5. Support safe read-only parameterized `query(sql, params)` helper (reject non-`SELECT`/`PRAGMA` statements).

### Step 2 — Hardened `roboninon.win` Updater (`src/kyouka/db/updater.py`) (Commit 2)
Port and harden `NewDataMiner/db_updater.py` fixing all documented Phase 0 defects:
1. **`check_for_updates()`:** Lightweight HTTP `HEAD` request (browser UA) to `https://roboninon.win/db/download`.
   - Extract 8-digit version from `Content-Disposition` filename regex `(\d{8})`, plus `Content-Length`, `ETag`, `Last-Modified`.
   - Compare against latest record in `state.sqlite` `db_versions` (primary: 8-digit version; fallback: `Content-Length` vs local file size). Never download the 50 MB DB just to check.
2. **`download_and_apply_update(master_db, state_store, progress_cb=None, cancel_event=None)`:**
   - Stream download in 64 KB chunks to `data/db/master.db.downloading` while computing SHA-256 (clean up `.downloading` on cancel or error).
   - Validate staged file BEFORE touching active DB:
     1. First 16 bytes == `b"SQLite format 3\x00"` and size `>= 1 MB`.
     2. Open staged file with `mode=ro&immutable=1` -> run `PRAGMA quick_check` (`ok`), table count `>= 50`, and required tables (`unit_data`, `story_detail`) present -> close validation connection.
   - **Windows-Safe Atomic Swap:**
     1. Explicitly call `master_db.close()` so Windows releases the file handle.
     2. If active `master.db` exists, copy/move it into `data/db/history/master_<prev_ver_or_utc>.db`.
     3. Atomically activate staged file via `os.replace(temp_path, target_db_path)` (NEVER `unlink()` then `rename()`).
     4. Record new row in `state.sqlite` `db_versions` via single-writer queue (independent `acknowledged_at = NULL`, except silent first baseline if `db_versions` was empty — A7).
     5. Call `master_db.reopen()` (`mode=ro&immutable=1`).

### Step 3 — Background FTS5 `trigram` Indexer (`src/kyouka/db/fts_index.py`) (Commit 3)
1. Build and query `fts_db_text` inside `data/state.sqlite` (DDL in `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §2).
2. Key index freshness to `fts_meta(index_name='fts_db_text', source_key=<master_db_sha256>)`:
   - Skip rebuild if `source_key` already matches active `master.db` SHA-256.
   - Rebuild ONLY when `master.db` SHA-256 changes; accept `cancel_event` and `progress_cb(tables_done, tables_total)` so indexing runs asynchronously in background and NEVER blocks startup.
   - Batch-commit via `StateStore` single-writer queue.
3. **Japanese-Safe Search Helper (`search_db_text(query, limit=200)`):**
   - If `len(query.strip()) >= 3`: query `fts_db_text` using FTS5 `trigram` `MATCH` (properly quoting special FTS5 characters).
   - If `1 <= len(query.strip()) < 3` (e.g., 1–2 Kanji characters): automatically fall back to parameterized `LIKE '%query%' ESCAPE '\'` over `fts_db_text` (or indexed tables) on the background worker thread.

### Step 4 — A1 Verified `DB -> CDN` Resolver (`src/kyouka/db/resolver.py`) (Commit 4)
1. Read `docs/audit/resolver-rule-table.md` and encode ONLY the **7 `VERIFIED`** rules into a small declarative rule registry (`VERIFIED_RULES`); explicitly list the **6 `DISABLED`** rules with `enabled=False` (never executed).
2. Tighten status logic (fixing `NewDataMiner/resource_cross_ref.py`'s loose substring bug):
   - NEVER assign `CONFIRMED` from loose substring matching.
   - Tag every resolved attribute with explicit `Provenance` (`DATABASE`, `GLOSSARY`, `CDN_MANIFEST`, `USER_OVERRIDE`, `UNKNOWN`).
3. **Anti-404 Manifest Verification:**
   - Cross-check EVERY resolved CDN candidate path against the active snapshot's `cdn_entries` in `state.sqlite`.
   - Present in active manifest -> `in_manifest = True`, `queueable = True`, includes exact `size`, `asset_class`, `md5_hash`, `url_hash`.
   - Absent from active manifest -> `in_manifest = False`, `queueable = False`, `status_badge = "DB Reference Only"`.
4. **Noise Control & Grouped Output:**
   - Default `include_db_only = False` suppresses pure DB-only table hits that have no verified CDN mapping rule; when `True`, returns them clearly badged `DB-ONLY` (`queueable = False`).
   - Group results by matched DB entity (e.g., `[Unit] <name> (<id>)`, `[Story] <title> (<id>)`), ordering resolved CDN files **Text (`story`/`subtitle`/`text`) -> Texture -> Other -> Audio/Movie**.

### Step 5 — Context & Glossary Engine (`src/kyouka/context/`) (Commit 5)
1. `src/kyouka/context/glossary.py`:
   - Loads `config/glossary.json` + `config/user_labels.json`.
   - Implements deterministic 6-digit Unit ID and 7-digit Story ID decoders (`Provenance.GLOSSARY`).
   - Provides `search_glossary(keyword)` and `explain_path(logical_path)`.
2. `src/kyouka/context/annotator.py`:
   - Builds the 3-tab **Context Drawer payload** (`ContextPayload`) for any selected `ManifestEntry`:
     - **Tab 1 (`context`):** Entity type/ID, DB-resolved title/unit/event (via A1 verified rules ONLY), related CDN assets, `first_observed_version` (honestly labeled `"First Observed: Snapshot <ver>"`), and raw `start_time`/`end_time` ONLY when present in verified DB columns (tagged `DATABASE`; never invent release dates or infer timezones).
     - **Tab 2 (`glossary`):** Matched developer codenames & ID explanations for this path.
     - **Tab 3 (`raw_metadata`):** `logical_path`, `manifest_name`, `pool`, `md5_hash`, `url_hash`, `size`, `first_seen_version`, `last_seen_version`, local inventory stages, and provenance list.
   - Priority order for display label: `USER_OVERRIDE` -> `DATABASE` -> `GLOSSARY` -> `UNITY_METADATA` -> `UNKNOWN` (never fabricated).

---

## Step 6 — Mandatory Synthetic Tests (`tests/test_phase2_*.py`) (Commit 6)
Build synthetic mini-SQLite DB fixtures matching ONLY the verified schema subset from `docs/audit/resolver-rule-table.md` (zero copyrighted game data):
1. `tests/test_phase2_master_db_immutable.py`: Opens synthetic DB via `mode=ro&immutable=1`, runs reads, verifies zero `-wal`/`-shm` sidecars created, and verifies non-`SELECT` queries are rejected.
2. `tests/test_phase2_db_updater.py`: Mocked `roboninon.win` `HEAD` + streamed `GET`; verifies (a) version & size change detection, (b) corrupted/non-SQLite download rejected leaving active DB untouched, (c) valid update closes active connection -> archives old DB to `data/db/history/` -> atomic `os.replace()` succeeds on Windows -> reopens cleanly.
3. `tests/test_phase2_fts5_trigram.py`: Tests background build, SHA-256 skip-when-unchanged, cancellation, Japanese `>=3`-char FTS5 trigram hits (`ペコリーヌ`, `キョウカ`), and `<3`-char `LIKE` fallback (`鏡華`).
4. `tests/test_phase2_resolver.py`: Tests all 7 `VERIFIED` A1 rules against synthetic mini-DB + synthetic manifest snapshot; verifies `DISABLED` rules do not run; verifies Anti-404 (`DB Reference Only`, `queueable=False`), `include_db_only` toggle, entity grouping, and text-first sorting.
5. `tests/test_phase2_context_annotator.py`: Tests 3-tab Context Drawer payload generation, provenance priority (`USER_OVERRIDE` > `DATABASE` > `GLOSSARY` > `UNKNOWN`), and honest `First Observed` labeling.

---

## Exit Gate & Report (G8)
Run and report exact outputs of:
1. `py -3.12 -m compileall -q src tests` (exit 0).
2. `py -3.12 -m unittest discover -s tests -v` (100% PASS across Phase 1 + Phase 2).
3. `git status` confirming zero `master.db`, `-wal`, `-shm`, or runtime artifacts tracked.

STOP after delivering the English Phase 2 Exit Report.
