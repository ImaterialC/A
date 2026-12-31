# CODEX EXECUTION PROMPT — PHASE 4: UNIFIED INDEPENDENT DELTA ENGINE

**Master Spec:** `01_MASTER_PLAN_KAE_UNIFY_004.md`  
**Verified Baseline:** `02_PHASE0_VERIFIED_BASELINE.md`  
**Shared Contracts:** `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` (ALL rules G1–G8 & DDL apply)  
**Target Workspace:** `D:\Kyouka-Asset-Explorer` (`py -3.12`, Windows 64-bit)

---

## Phase 4 Boundary (Strict — G1)
- Prerequisite: Phases 1–3 tests green.
- Execute **Phase 4 ONLY**: bundle-level CDN Delta Engine with manual `acknowledged_at` baseline & mass-change warning, independent `master.db` row-level Delta Engine, A7 pre-load independence verification, and Markdown/CSV/JSON delta report exporters.
- **CUT Enforcement (G3):**
  - Bundle-level delta ONLY (NO deep Unity AssetBundle internal object delta across versions).
  - NO translation carry-over or `*_translation` columns in DB delta exports.
  - NO watch-rule auto-queue.
  - NO rename inference (renames are reported honestly as `REMOVED` + `ADDED`).

---

## Phase 4 Tasks

### Step 1 — Bundle-Level CDN Delta Engine (`src/kyouka/delta/engine.py`) (Commit 1)
1. **Identity & Change Signal:**
   - Asset identity key: `(pool, logical_path)`.
   - Change signal: `md5_hash`, `url_hash`, or `size` differs between `baseline_snapshot_id` and `target_snapshot_id`.
   - Status enum (`DeltaStatus`): `ADDED`, `MODIFIED`, `REMOVED`, `UNCHANGED`.
2. **Baseline Resolution & Skipped Patches:**
   - Default `baseline_snapshot`: latest snapshot in `cdn_snapshots` where `acknowledged_at IS NOT NULL`.
   - Default `target_snapshot`: latest snapshot in `cdn_snapshots`.
   - Also allow explicit comparison between any two historical snapshots `(from_snapshot_id, to_snapshot_id)` (full snapshots retained; default retention = keep-all).
   - Because syncing new snapshots does NOT auto-set `acknowledged_at` (except snapshot #1's silent first baseline from Phase 1), skipping 2–3 game patches automatically aggregates all unreviewed changes from baseline -> latest.
3. **Explicit Acknowledge Action:**
   - `acknowledge_cdn_snapshot(snapshot_id)` sets `acknowledged_at = UTC_NOW` via `StateStore` single-writer queue.
4. **Derived `first_seen` / `last_seen`:**
   - Compute `first_seen_version` (`MIN(snapshot.truth_version)`) and `last_seen_version` (`MAX(snapshot.truth_version)`) from `cdn_entries` joined with `cdn_snapshots` when requested (honestly labeled `First Observed`, never release date).
5. **Mass-Change Warning:**
   - Compute `modified_count` and `modified_ratio = modified_count / max(baseline_count, 1)`.
   - Set `mass_change_warning = True` when `modified_count > config.download.mass_change_count_threshold` (default `5000`) OR `modified_ratio > config.download.mass_change_ratio_threshold` (default `0.20`), with a clear English warning message explaining possible engine/repack rebuilds.
6. **Selective Delta Queue Builder:**
   - `select_delta_for_download(delta_result, include_classes=("story", "subtitle", "text", "texture"), include_modified=True)`:
     - Strictly excludes `REMOVED` and `UNCHANGED` items (never queues `REMOVED`).
     - Excludes `movie` and `audio` by default unless explicitly opted in.
     - Feeds seamlessly into Phase 3 `calculate_dry_run()` and `PipelineRunner`.

### Step 2 — Independent Master DB Row-Level Delta (`src/kyouka/db/db_delta.py`) (Commit 2)
1. Compare `baseline_db_path` (from `data/db/history/` or user-selected historical DB) vs `target_db_path` (active `master.db`):
   - Open BOTH databases strictly with `mode=ro&immutable=1` (zero `-wal`/`-shm` sidecars).
   - Discover all text-bearing tables and their exact primary keys (including composite PKs; fallback `rowid`) via `MasterDB` schema inspector.
2. Produce `DbDeltaResult`:
   - `new_tables`: tables present in target but not baseline.
   - `removed_tables`: tables present in baseline but not target.
   - Per-table `added_rows`, `modified_rows` (PK, changed column name, `old_value`, `new_value` — raw datamine diff ONLY, zero translation carry-over), and `removed_rows`.
   - Maintain independent `acknowledge_db_version(db_version_id)` in `state.sqlite` `db_versions` (A7).
3. **Optional Combined "What's New" View Helper (`build_whats_new_summary`):**
   - Joins CDN Delta + DB Delta side-by-side when BOTH exist, and degrades gracefully when only CDN updated OR only DB updated (A7 pre-load independence).
   - Optionally attaches A1-verified CDN links to added/modified DB entities strictly as read-only display enrichment (never blocks delta computation if DB or CDN lags).

### Step 3 — Delta Report Exporters (`src/kyouka/delta/reports.py`) (Commit 3)
Export `CdnDeltaResult` and optional `DbDeltaResult` to `workspace/reports/delta_<from>_to_<to>.{md,csv,json}`:
1. **Markdown (`.md`):** Executive summary counts & byte sizes, mass-change warning banner (if triggered), breakdown by `asset_class` (Text first, Textures second, Movies/Audio opt-in), `ADDED`/`MODIFIED`/`REMOVED` sections, and DB delta summary (new tables & changed row counts).
2. **CSV (`.csv`):** UTF-8 with BOM (`utf-8-sig`) for clean Excel opening; raw datamine columns (`status`, `pool`, `manifest_name`, `logical_path`, `asset_class`, `size`, `old_md5`, `new_md5`, `resolved_label`, `provenance`) — zero `*_translation` columns.
3. **JSON (`.json`):** Deterministic UTF-8 structured report including snapshot metadata (`truth_version`, `fetched_at`, `manifest_set_hash`), DB version metadata, provenance, and categorized items.

---

## Step 4 — Mandatory Synthetic Tests (`tests/test_phase4_*.py`) (Commit 4)
1. `tests/test_phase4_delta_engine.py`:
   - Simulates Snapshots `V1` (silent baseline) -> `V2` (unacknowledged) -> `V3` (latest); verifies `V1 -> V3` aggregates all `ADDED`/`MODIFIED`/`REMOVED` across skipped patches; verifies renames appear as `REMOVED` + `ADDED`; verifies `select_delta_for_download()` never includes `REMOVED` and excludes `movie`/`audio` by default; verifies `acknowledge_cdn_snapshot(V3)` advances baseline and clears pending delta.
   - Verifies mass-change warning triggers above ratio threshold (`> 20%`) and count threshold (`> 5000`).
2. `tests/test_phase4_db_delta.py`:
   - Compares two synthetic mini-DBs covering: 1 new table, 1 removed table, added row, edited text column (`old_value` vs `new_value`), deleted row, and composite PK table. Asserts zero `-wal`/`-shm` files created.
3. `tests/test_phase4_preload_independence.py` (Amendment A7 Acceptance Test):
   - Scenario A: New CDN snapshot synced while `master.db` is absent or unchanged -> CDN delta succeeds cleanly with `UNKNOWN` labels where DB is missing.
   - Scenario B: New `master.db` updated while CDN snapshot is unchanged -> DB delta succeeds cleanly.
   - Scenario C: Combined "What's New" works when both are present, and neither blocks the other.
4. `tests/test_phase4_reports.py`:
   - Validates generated `.md`, `.csv` (UTF-8 BOM check, zero `*_translation` columns), and `.json` reports including `REMOVED` entries and mass-change banner.

---

## Exit Gate & Report (G8)
Run and report exact outputs of:
1. `py -3.12 -m compileall -q src tests` (exit 0).
2. `py -3.12 -m unittest discover -s tests -v` (100% PASS across Phases 1–4, including A7 pre-load tests).
3. `git status` confirming zero runtime/game artifacts tracked.

STOP after delivering the English Phase 4 Exit Report.
