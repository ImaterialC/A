# CODEX PROMPT — PHASE 4: UNIFIED DELTA CENTER (`v1.3`)

**Baseline:** `KAE-UNIFY-004` (`v1.3`) + `02_PHASE0_VERIFIED_BASELINE.md` + `03_SHARED_CODEX_RULES_AND_CONTRACTS.md`
**Workspace:** `D:\Kyouka-Asset-Explorer` | **Runtime:** `py -3.12` (64-bit Windows)
**Prerequisite:** Phase 3 Exit Report PASS.
**Scope:** Independent CDN bundle-level delta (`change_kind`, silent baseline, manual `acknowledged_at`, mass-change guard), NULL-safe SQLite `ATTACH` DB row-level delta (`db_delta.py`, 10k-row cap, no-PK fallback, `export_raw_db_delta()`), unified `build_whats_new_summary()`, and Markdown/CSV/JSON delta report exporters.
**Hard Stop:** Do NOT implement Phase 5A+ (`PySide6` GUI, `cli.py`, `extracted_fts.py`, `bepinex_guard.py`, or packaging).

---

## 1. Implementation Requirements

### 1.1 `src/kyouka/delta/engine.py` (CDN Delta + Unified What's New)
1. **Baseline & Snapshot Selection:**
   - Default baseline = latest snapshot in `cdn_snapshots` where `acknowledged_at IS NOT NULL`.
   - Allow comparing any user-selected pair `(baseline_snapshot_id, target_snapshot_id)`.
   - Silent first baseline already set on snapshot #1 (Phase 1); never flood initial setup with `ADDED`.
   - `acknowledge_cdn_baseline(snapshot_id: int)` explicitly sets `acknowledged_at = UTC_NOW` only when invoked by the user.
2. **CDN Diff Classification (`ADDED` / `MODIFIED` / `REMOVED` / `UNCHANGED`):**
   - Keyed strictly by `(pool, logical_path)`. Renames are reported as `REMOVED` + `ADDED` (no rename heuristics).
   - For `MODIFIED` items, classify `change_kind`:
     - `"content"`: `md5_hash` changed (primary content change).
     - `"url_only"`: `md5_hash` unchanged and `size` unchanged, only `url_hash` changed.
     - `"size_only"`: `md5_hash` unchanged, `size` changed (defensive anomaly marker).
   - Compute `mass_change_warning: bool` = `True` when `modified_count > config.delta.mass_change_count_threshold` (`5000`) OR `(baseline_total > 0 and (modified_count / baseline_total * 100.0) > config.delta.mass_change_percent_threshold)` (`20.0%`).
   - `REMOVED` items are reported for visibility and MUST NEVER be included in downloadable delta job lists.
3. **Unified Summary (`build_whats_new_summary()` — Lives Here, Not in Phase 2):**
   - Aggregates independent CDN Delta state + independent DB Delta state (`A7`) into a single dataclass consumed by Phase 5A CLI (`delta report`) and Phase 5B GUI (`DeltaView`).
   - Works cleanly when: (a) only CDN updated while DB lagged, (b) only DB updated while CDN lagged, (c) both updated, or (d) neither updated.

### 1.2 `src/kyouka/db/db_delta.py` (NULL-Safe SQLite `ATTACH` DB Row Diff — `C3`)
1. **Fast SQLite `ATTACH` Diff Engine:**
   - Opens an isolated in-memory/read-only connection attaching `prev_db` and `curr_db` strictly read-only (`?mode=ro&immutable=1`), creating ZERO `-wal`/`-shm` sidecars.
   - Always escape every table and column identifier with `quote_ident()` (double-quote escaping) to safely handle reserved keywords.
   - Discovers common tables, newly added tables, and removed tables.
   - For each common table, intersects common columns (handling schema evolution gracefully without crashing when Cygames adds a column) and determines primary key column(s) via `PRAGMA table_info`.
   - **Tables WITH explicit PK (`pk > 0`):**
     - `ADDED` / `REMOVED`: PK anti-join across `prev` and `curr`.
     - `MODIFIED`: PK inner join comparing common non-PK columns strictly with SQLite **`IS NOT`** (NULL-safe — NEVER `!=`, because `NULL != 'x'` evaluates to `NULL`/false in SQLite).
   - **Tables WITHOUT explicit PK (`pk == 0` for all columns):**
     - Do NOT fabricate a PK join; fall back to full-row `EXCEPT` across common columns (classifying differences as `ADDED` / `REMOVED`).
   - **Memory & Runtime Cap:** Enforce `config.db.delta_row_cap_per_table` (`10000` default) per table, returning exact `total_changed_count`, `returned_rows`, and `truncated: bool` metadata.
   - Support manual `acknowledge_db_baseline(db_version_id: int)` updating `db_versions.acknowledged_at`.
2. **Raw Read-Only DB Delta Exporter (`export_raw_db_delta()`):**
   - Export DB delta results to:
     - **UTF-8 BOM CSV** (`utf-8-sig`) with raw columns + `delta_status` (`ADDED`/`MODIFIED`/`REMOVED`) — strictly NO `*_translation` columns and NO translation carry-over (`G3`).
     - **Raw JSON** (metadata summary + per-table diff entries).
     - **Raw `INSERT`-only SQL** (for `ADDED`/`MODIFIED` raw rows as read-only reference; NO `UPDATE` patch script and NO `reinject-db`).

### 1.3 `src/kyouka/delta/reports.py`
- Export unified or CDN-only delta summaries to:
  - **Markdown (`.md`):** TruthVersion/snapshot identity (`First Observed` labeling — never fabricated release dates), mass-change banner if triggered, counts by class, and itemized changes.
  - **CSV (`.csv`, UTF-8 BOM):** Machine-readable itemized CDN delta (`pool`, `manifest_name`, `logical_path`, `status`, `change_kind`, `asset_class`, `old_size`, `new_size`, `md5_hash`, `url_hash`).
  - **JSON (`.json`):** Full structured payload including CDN + DB summaries.

---

## 2. Mandatory Automated Tests (`tests/test_phase4_*.py`)

1. `test_phase4_cdn_delta.py`:
   - Multi-patch accumulation across 3 snapshots while baseline remains unacknowledged; verify manual `acknowledge_cdn_baseline()` advances baseline cleanly.
   - Verify `ADDED`, `MODIFIED` (`content`, `url_only`, `size_only`), `REMOVED`, and `UNCHANGED` classification.
   - Verify `mass_change_warning` triggers on both `>20%` and `>5000` thresholds.
   - Verify `REMOVED` items are excluded from queueable job builder.
2. `test_phase4_db_delta.py`:
   - Synthetic `prev.db` vs `curr.db` including: added table, removed table, evolved table with a new column, added/modified/removed rows, **NULL -> non-NULL and non-NULL -> NULL modification** (verifying `IS NOT`), **composite primary keys**, **table without explicit PK** (verifying full-row `EXCEPT` fallback), and zero `-wal`/`-shm` sidecars created.
   - Verify `delta_row_cap_per_table` truncation flag works accurately (test with cap=5 on 12 changed rows).
   - Verify `export_raw_db_delta()` outputs valid UTF-8 BOM CSV, raw JSON, and `INSERT`-only SQL with zero `*_translation` columns (`G3`).
3. `test_phase4_preload_a7.py`:
   - Explicit `A7` pre-load independence tests:
     1. New CDN snapshot synced while `master.db` stays on old version -> full CDN delta succeeds, unknown IDs resolve to `UNKNOWN`, `build_whats_new_summary()` succeeds.
     2. New `master.db` swapped while CDN stays offline/unchanged -> full DB delta succeeds, `build_whats_new_summary()` succeeds.
4. `test_phase4_reports.py`: Verify Markdown, CSV (UTF-8 BOM), and JSON report generation and schema integrity.

---

## 3. Phase 4 Exit Gates & Report (`G8`)

- Run `py -3.12 -m pytest -v` (all Phase 1–4 tests green).
- Confirm `03_` §4 dependency boundaries (`delta/` imports `core/` and `db/` only).
- Output standardized `G8` Exit Report (including Section 6 Public Interface Summary) and STOP before Phase 5A.
