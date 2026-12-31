# CODEX PROMPT — PHASE 2: CONTEXT ENGINE & MASTER DB INTEGRATION (`v1.3`)

**Baseline:** `KAE-UNIFY-004` (`v1.3`) + `02_PHASE0_VERIFIED_BASELINE.md` + `03_SHARED_CODEX_RULES_AND_CONTRACTS.md`
**Workspace:** `D:\Kyouka-Asset-Explorer` | **Runtime:** `py -3.12` (64-bit Windows)
**Prerequisite:** Phase 1 Exit Report PASS.
**Scope:** Thread-safe `MasterDB` reader-lease (`A6`), hardened `roboninon.win` atomic updater with `active_path` history archiving and `db_versions` seeding/upsert, atomic background FTS5 `trigram` indexer + escaped `<3`-char `LIKE` fallback (`A5`), dynamic first-table `A1` resolver + cached reverse index, and layered provenance `ContextAnnotator`.
**Hard Stop:** Do NOT implement Phase 3+ (`downloader`, `PipelineRunner`, `delta/engine.py`, `db_delta.py`, or `PySide6` GUI).

---

## 1. Implementation Requirements

### 1.1 `src/kyouka/db/master_db.py` (`A6` — Reader Lease & Maintenance Lock)
1. **Active DB Discovery Policy:**
   - Resolve `active_path` in strict priority order:
     1. Explicit `config.paths.master_db` if non-empty.
     2. `data/db/master.db` if it exists.
     3. Legacy repo-root `master.db` if it exists — opened strictly **read-only** without moving or modifying it.
   - Expose `master_db.active_path: Path | None`. DB updates always target the configured destination (`config.paths.master_db` or `data/db/master.db`).
2. **Thread-Safe Reader Lease (`A6`):**
   - NEVER store a single shared `sqlite3.Connection` across threads.
   - Maintain a `threading.Condition` tracking `active_readers: int` and `writer_waiting: bool` / `exclusive_held: bool`.
   - `with master_db.reader() as conn:` waits if `writer_waiting` or `exclusive_held`, increments `active_readers`, opens a short-lived connection via `Path(path).resolve().as_uri() + "?mode=ro&immutable=1"`, yields `conn`, and in `finally:` closes `conn`, decrements `active_readers`, and notifies waiters.
   - `with master_db.exclusive(timeout: float = 30.0):` sets `writer_waiting = True`, waits until `active_readers == 0` (raising `TimeoutError` if exceeded), holds exclusive access during DB swap, and releases cleanly.
3. **Startup `db_versions` Baseline Seeding:**
   - On `MasterDB` startup/attach against an existing readable `master.db`: compute SHA-256 and check `StateStore` `db_versions`.
   - If SHA-256 is absent, seed row #1 in `db_versions` (setting `acknowledged_at = UTC_NOW` if `db_versions` was previously empty) so the first real update preserves a clean `V1 -> V2` baseline.
4. **Read-Only Metadata Introspection Helpers:**
   - Table list, column metadata (`PRAGMA table_info`), primary-key discovery, text-column discovery (`TEXT`, `CHAR`, `CLOB`, `STR`), and safe parameterized single-row/batch fetchers (zero SQL string interpolation of user values).

### 1.2 `src/kyouka/db/updater.py` (Hardened `roboninon.win` Updater)
1. **`HEAD` Probe (`T3` Verified Protocol):**
   - Issue `requests.head("https://roboninon.win/db/download")` with `browser_user_agent`.
   - Extract 8-digit version from `Content-Disposition` (e.g., `PriconneMasterDatabase_10071800.db`) and `Content-Length` (gracefully handling absent `ETag`/`Last-Modified`).
   - Compare against active `db_versions` to determine `update_available`.
2. **Atomic Windows-Safe Swap (`A6` — Legacy-Root Safe):**
   - Stream download into `target_db_path.parent / "master.db.downloading"` (same directory prevents Windows cross-drive `WinError 17`).
   - Validate BEFORE swap:
     - File starts with `b"SQLite format 3\x00"`.
     - Size `>= 1_048_576` bytes (configurable minimum for synthetic unit tests).
     - `PRAGMA quick_check` returns `ok`.
     - Table count `>= 50` (configurable for synthetic tests) and core tables (`unit_data`, `story_detail`) exist.
   - Swap sequence:
     1. Cancel and await any running background FTS5 rebuild (`fts_index.cancel_and_wait()`).
     2. Acquire `with master_db.exclusive(timeout=30.0):`.
     3. **Archive Previous Active DB (C2 Fix):** Determine `prev_source = master_db.active_path` (which may be `target_db_path` OR legacy repo-root `master.db` on the very first update). If `prev_source` exists and is readable, **COPY** it read-only (`shutil.copy2`) to `data/db/history/master_<ver_or_utc>_<sha256[:8]>.db` (never moving or mutating legacy root `master.db`) and execute `UPDATE db_versions SET archive_path = ? WHERE id = ?` on the previous row.
     4. Promote `.downloading` -> `target_db_path` via `core/fsutil.py:replace_with_retry()` and point `master_db` to `target_db_path`.
     5. Upsert the new version into `db_versions` using `INSERT ... ON CONFLICT(sha256) DO UPDATE` so re-downloading an identical DB never crashes on `UNIQUE(sha256)`.
   - Clean up `.downloading` on any validation or network error, leaving the existing DB untouched.

### 1.3 `src/kyouka/db/fts_index.py` (`A5` — Atomic Background FTS5 `trigram`)
1. **Deterministic Table & Column Scope:**
   - Index all non-empty tables in `master.db` that have at least one column whose declared type contains `TEXT`, `CHAR`, `CLOB`, or `STR`.
   - Exclude pure timestamp columns (`start_time`, `end_time`, `shop_start`, `shop_end`) from FTS indexing to keep index size compact and rebuilds fast.
2. **Atomic Rebuild Protocol:**
   - Runs in a background worker thread; never blocks app startup or GUI.
   - Exposes explicit status (`missing | building | ready`) persisted in `fts_meta` (`key='db_status'`, `key='db_sha256'`).
   - Step 1: Set `db_status='building'` and clear `db_sha256` in `fts_meta`.
   - Step 2: Read indexed text columns via `master_db.reader()` in batches; write chunks to `fts_db_text` via `StateStore` single writer, checking a cancellation event between chunks.
   - Step 3: Only after full completion, commit `db_sha256=<sha256>` and `db_status='ready'` in `fts_meta`.
3. **Search API:**
   - Queries `>= 3` characters: query `fts_db_text` with FTS5 `trigram` match.
   - Queries `< 3` characters (e.g., 1–2 Kanji): fall back to `LIKE` over indexed text columns escaping `\`, `%`, and `_` with `ESCAPE '\'`.
   - Support cancellation and optional `[ ] include_db_only` toggle (default `False`).

### 1.4 `src/kyouka/db/resolver.py` (Dynamic `A1` Resolver + Reverse Index)
1. **Dynamic First-Table Rule Loading (NO Hardcoded Counts — `B1`/`B5`):**
   - Resolve `docs/audit/resolver-rule-table.md` via `core/config.py:get_resource_path("docs/audit/resolver-rule-table.md")`.
   - Parse **ONLY the first Markdown table** whose header matches the 7 columns `Rule ID | Tables & Columns | Exact Join SQL | CDN Pattern | Status | Provenance | Live Manifest Hit` (ignore any subsequent evidence/notes tables).
   - Classify every rule deterministically from the parsed row:
     - `Status == "DISABLED"` -> `enabled = False` (never executes SQL or emits CDN candidates; e.g., `STORY-04`, `EVENT-01`, `SKILL-01`, `DIALOGUE-01`).
     - `Status == "VERIFIED"` and `CDN Pattern == "N/A"` -> `enabled = True`, `kind = "context_only"` (currently `DATE-01`; supplies DB metadata without emitting CDN download candidates).
     - `Status == "VERIFIED"` and concrete `CDN Pattern` -> `enabled = True`, `kind = "cdn_mapping"` (e.g., `UNIT-01`, `UNIT-02`, `STORY-01..03`, `EVENT-02`, `VISUAL-01`, `ITEM-01`).
2. **1-Hop & 2-Hop Resolution + Anti-404 Manifest Verification:**
   - Given `DB -> CDN` search hits, expand verified 1-hop / 2-hop relations (e.g., unit -> bond stories via `story_detail.story_group_id = unit_data.unit_id // 100`, verified in Phase 0b).
   - Verify every emitted candidate path against the active snapshot in `StateStore` (`cdn_entries`):
     - Found in active manifest -> attach live `ManifestEntry` (size, hashes, pool, manifest_name) with `status = "IN_MANIFEST"`.
     - Absent from active manifest -> mark `status = "DB_REFERENCE_ONLY"` (never queueable for download).
   - Group results by matched DB entity and order CDN files **Text -> Texture -> Audio/Movie**.
3. **Cached Reverse Index (`build_reverse_index()`):**
   - Build an in-memory map `(pool, logical_path) -> ResolvedContext` from enabled `cdn_mapping` rules + active `master.db` so the Center Asset Table ("Resolved Context" column) and "Database-Linked Assets" Smart View operate in O(1) without per-row SQL queries. Invalidate and rebuild on DB swap or snapshot change.

### 1.5 `src/kyouka/context/annotator.py`
- Implement layered label resolution with explicit `Provenance` priority:
  1. `USER_OVERRIDE` (`config/user_labels.json`)
  2. `DATABASE` (verified `resolver` / `master.db` record)
  3. `GLOSSARY` (`config/glossary.json` codenames + ID decoder)
  4. `UNITY_METADATA` (when available from local extraction)
  5. `CDN_MANIFEST` / `UNKNOWN` (never fabricate meanings).
- Assemble full Context Drawer payload using `StateStore.get_entry_observation_bounds()` and `StateStore.get_local_inventory_stages()` (zero dependency on Phase 4 `delta/`).

---

## 2. Mandatory Automated Tests (`tests/test_phase2_*.py`)

1. `test_phase2_master_db.py`: Multi-threaded concurrent `reader()` calls + `exclusive()` lock waiting for active readers to drain; verify ZERO `-wal`/`-shm` sidecars created; verify legacy root read-only fallback; verify startup `db_versions` seeding & silent first baseline.
2. `test_phase2_updater.py`: Mocked `roboninon.win` `HEAD` + streaming download; validation rejects corrupt/truncated SQLite; same-drive `.downloading` staging; **first-update archive test** verifying legacy root `master.db` is copied (not moved) to `data/db/history/` and row #1 `archive_path` is updated even when `data/db/master.db` did not exist yet; re-downloading identical SHA-256 succeeds via `ON CONFLICT(sha256) DO UPDATE`; failed download leaves existing DB intact.
3. `test_phase2_fts.py`: Atomic rebuild state transitions (`missing -> building -> ready`), timestamp columns excluded from FTS, cancellation mid-rebuild leaves status non-ready, JP `trigram` substring search (`ペコリーヌ`, `キョウカ`), and `<3`-char `LIKE` search properly escaping `%`, `_`, and `\`.
4. `test_phase2_resolver.py`:
   - **1:1 Parity Assertion:** Dynamically parses the first 7-column table in `docs/audit/resolver-rule-table.md` and asserts every rule ID, `VERIFIED`/`DISABLED` enabled flag, and `cdn_mapping`/`context_only` kind matches the runtime registry 1:1 (including `EVENT-02` = `cdn_mapping`, `EVENT-01` = `DISABLED`, `DATE-01` = `context_only`, zero hardcoded counts).
   - Synthetic mini-DB test for 1-hop & 2-hop resolution, Anti-404 `DB_REFERENCE_ONLY` tagging, `context_only` emitting zero CDN candidates, `build_reverse_index()` lookup, and `ContextAnnotator` provenance ordering.

---

## 3. Phase 2 Exit Gates & Report (`G8`)

- Run `py -3.12 -m pytest -v` (all Phase 1 + Phase 2 tests green).
- Confirm zero Phase 2 -> Phase 4 imports (`03_` §4 check).
- Confirm `git status --short` clean with zero DB/sidecar files tracked.
- Output standardized `G8` Exit Report (including Section 6 Public Interface Summary) and STOP before Phase 3.
