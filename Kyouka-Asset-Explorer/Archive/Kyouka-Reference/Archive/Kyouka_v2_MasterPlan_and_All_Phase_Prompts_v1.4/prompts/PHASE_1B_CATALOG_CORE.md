# CODEX PROMPT — PHASE 1B: STATE, CDN CATALOG & SELECTION CORE (v1.4)

**Workspace:** D:\Kyouka-Asset-Explorer | **Runtime:** py -3.12, Windows 64-bit
**Prerequisite:** Phase 1A G8 PASS.
**Facts You May Rely On:**
- Phase 0 verified three pools: AssetBundles (two-stage), Movie, Sound. Every row uses col1 as 32-hex MD5 and col2 as 16-hex CDN URL hash.
- AssetBundles index rows may have an optional leading manifest/ on col0. Accept both forms and persist basename only.
- Phase 0 found zero live movie-subtitle rows in the checked manifests; do not fabricate text/subtitle classification.
- Raw bundles live only in data/cache/<pool>/<md5_hash>. There is no workspace/raw stage.

**Allowed Files to Create/Modify:** src/kyouka/core/*, src/kyouka/cdn/version_finder.py, src/kyouka/cdn/manifest.py, config/settings.default.json, config/tree_rules.json, tests/test_phase1_*.py, tests/test_architecture_boundaries.py, tests/test_cut_absence.py. Do not edit DB/pipeline/UI modules.

**Hard Stop:** Do not implement Phase 2+.

## 1. Implement Phase 1 Commit 4

### Commit 4 — Core Catalog, Single-Owner `StateStore` & A2/3-Pool 2-Hash Manifest Engine
Implement the following modules cleanly (following `03_` §4 dependency boundaries):

1. **`src/kyouka/core/fsutil.py`:**
   - `replace_with_retry(src: Path, dst: Path, retries: int = 10, base_delay: float = 0.05)` retrying transient Windows `PermissionError` (`WinError 5` / `32`).
   - `sanitize_windows_filename(name: str, max_len: int = 120) -> str` stripping illegal characters (`<>:"/\|?*` and control chars) and prefixing Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1..9`, `LPT1..9`).
   - `nearest_existing_ancestor(path: Path) -> Path` and `free_disk_bytes(path: Path) -> int`.
2. **`src/kyouka/core/config.py` & `src/kyouka/core/models.py`:**
   - Expose two canonical path helpers used across all phases:
     - `get_resource_path(rel_path: str | Path) -> Path`: resolves bundled read-only resources (`config/*.default.json`, `config/glossary.json`, `config/tree_rules.json`, `config/presets.json`, `docs/audit/resolver-rule-table.md`) from `Path(sys._MEIPASS) / rel_path` when `getattr(sys, "frozen", False)` is `True`, else relative to repo root.
     - `get_runtime_root() -> Path`: resolves mutable runtime directories (`data/`, `workspace/`, `config/settings.json`) relative to `Path(sys.executable).parent` when frozen, else repo root.
   - Typed deep-merge settings loader reading `config/settings.default.json` + optional `config/settings.json` (preserving nested structure and unknown keys on save).
   - Dataclasses: `ManifestEntry`, `SnapshotInfo`, `TreeNode`, `Provenance` enum, `DiffItem`, `JobSpec`.
3. **`src/kyouka/core/state_store.py` (Single DDL Owner):**
   - Initialize ALL 7 tables from `03_` §2 (`cdn_snapshots`, `cdn_entries`, `local_inventory`, `db_versions`, `fts_meta`, `fts_db_text`, `fts_extracted_text`), indexes, and `PRAGMA user_version=1`.
   - Assert `sqlite3.sqlite_version_info >= (3, 34, 0)`.
   - Dedicated single-writer queue thread with `PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL; PRAGMA busy_timeout=5000; PRAGMA foreign_keys=ON;`.
   - Per-thread `threading.local()` read connections use check_same_thread=False only for owner-thread closure after workers are joined; each remains thread-confined during normal use. Track readers in a locked set. close() sets _closing, rejects late writes, closes read handles, then asks the writer thread to drain work, checkpoint WAL and close its writer connection on that same thread.
   - Provide `get_entry_observation_bounds(pool, logical_path)` (using `MIN/MAX(snapshot_id)` -> joined `truth_version`, NEVER lexical `MIN/MAX(truth_version)`) and `get_local_inventory_stages(pool, logical_path, md5_hash=None)`.
4. **`src/kyouka/cdn/version_finder.py` (`A2`):**
   - Check `data/versions.json` cooldown (`estertion_cooldown_seconds >= 60`, unless `force=True`).
   - Single `requests.get()` with browser `User-Agent` to `https://redive.estertion.win/last_version_jp.json`.
   - Verify Akamai manifest endpoint (`dl/Resources/{TruthVersion}/Jpn/AssetBundles/Windows/manifest/manifest_assetmanifest`) responds at returned `TruthVersion`.
   - On failure only: bounded `HEAD`-only probe using `cdn.version_probe_step` (10) and `cdn.version_probe_max` (20) seeded from cached `TruthVersion`. Never run a 30-parallel loop.
   - Persist last verified version + timestamp to `data/versions.json` atomically via `replace_with_retry()`.
5. **`src/kyouka/cdn/manifest.py`:**
   - **Verified 3-Pool Manifest Endpoints:**
     - `AssetBundles` (2-stage): fetch `{akamai_base_url}/dl/Resources/{TruthVersion}/Jpn/AssetBundles/Windows/manifest/manifest_assetmanifest`, parse sub-manifest names from `col0`, then fetch `{akamai_base_url}/dl/Resources/{TruthVersion}/Jpn/AssetBundles/Windows/manifest/{submanifest_name}`.
     - `Movie` (1-stage): `{akamai_base_url}/dl/Resources/{TruthVersion}/Jpn/Movie/PC/High/manifest/movie2manifest`.
     - `Sound` (1-stage): `{akamai_base_url}/dl/Resources/{TruthVersion}/Jpn/Sound/manifest/soundmanifest`.
   - Parse 2-hash CSV rows (`logical_path, col1, col2, group, size`): normalize `md5_hash = col1.lower()` (32-hex) and `url_hash = col2.lower()` (16-hex).
   - Classify `asset_class` (`story`, `subtitle`, `text`, `texture`, `movie`, `audio`, `other`) deterministically from pool + manifest + logical path (`a/storydata_<id>.unity3d` -> `story`).
   - **Sub-Manifest Deduplication:** Before bulk insert into `cdn_entries`, deduplicate staged rows on `(pool, logical_path)` giving specific category manifests (`storydata2_assetmanifest`, `icon2_assetmanifest`, `bg2_assetmanifest`, etc.) deterministic precedence over catch-all (`all2_assetmanifest`). Log a structured warning if overlapping entries disagree on `md5_hash`.
   - **Deterministic `manifest_set_hash` & No-Op Sync:** Compute SHA-256 over sorted `(pool, manifest_name, len(raw_bytes), raw_bytes)`. If it equals the latest committed snapshot's `manifest_set_hash`, skip inserting a duplicate snapshot and return `status="up_to_date"`.
   - **Atomic Staging & Silent First Baseline:** Write a new snapshot atomically in a single transaction only after all pools parse cleanly; if `cdn_snapshots` was empty, automatically set `acknowledged_at = fetched_at`.
   - **Deterministic Folder-Only Virtual Tree & Catalog Search:** Build folder/group hierarchy from official manifest names + `config/tree_rules.json` (plus Raw CDN Path grouping mode) and paginated SQL catalog search over `cdn_entries` + glossary codenames.

---



## 2. Additional v1.4 Implementation Locks

- Implement frozen primitives-only JobSpec and SelectionSpec in core/models.py. Add core/selection.py with paginated SQL-backed iter_entries(store, spec) and pure build_jobs(...). Required fields are defined in the shared contract. CLI/GUI must consume these APIs later.
- Prefix queries must use an indexed half-open binary range or tested indexed case-sensitive equivalent, not default case-insensitive LIKE. Test EXPLAIN QUERY PLAN.
- Tree rule order is prefix_rules first, longest prefix wins, then manifest_groups, then fallback. Stable config order breaks ties; all2 is catch-all only.
- Classify only evidence-backed live rows: Movie=>movie, Sound=>audio, verified a/storydata_<numeric-id>.unity3d path=>story except a/storydata_still_ and a/storydata_spine_still_=>texture; verified icon2/unit2 image paths=>texture; otherwise other. Preserve text/subtitle as supported future classes but do not assign unsupported live rows.
- StateStore read connections use check_same_thread=False only to allow safe owner-thread close after worker quiescence. Add _closing + StoreClosedError. The close test must join background readers, call close from owner thread, then immediately unlink the DB.
- Add architecture-boundary AST tests and CUT-absence tests now; reuse them every later phase.
- Do not implement user_labels.json as a tracked file; it is optional runtime state.

## 3. Additional Mandatory Tests
- Manifest parser test: prefixed and bare sub-manifest rows normalize to the same URL and manifest_name; skip self-reference and unsafe path forms.
- 300k-row scale test is marked slow. Assert EXPLAIN QUERY PLAN uses a suitable index; do not assert a fragile <100 ms wall-clock timing. A generous runtime ceiling may be reported, not treated as the only correctness condition.
- SelectionSpec pagination returns stable ordering without materializing the entire catalog.
- JobSpec is frozen, picklable, and built by one shared function.
- StateStore: background read + join + owner close + immediate unlink.

## 4. Exit Gates
- Run Ruff if installed and all non-slow Phase 1 tests.
- Run scale test and full Phase 1 suite at exit gate.
- Verify CLI help/version without importing PySide6.
- Output G8 report with APIs: StateStore, ManifestEntry, SelectionSpec, JobSpec, iter_entries, build_jobs, and sync entry points. Stop before Phase 2.

- Add a dedicated StateStore test for First Seen / Last Content Change: identical MD5 across snapshots does not move Last Content Change; url_hash/size-only changes do not move it; MD5 change and removal/re-add do. TruthVersion lookup is by snapshot_id, never lexical version MIN/MAX.

- Required First Seen / Last Content Change test: same MD5 repeated, url_hash-only and size-only changes do not move Last Content Change; MD5 change and removal/re-add do. Resolve truth_version by snapshot_id.

- Version finder must honor cdn.truth_version_override when estertion is unavailable and no cached verified TruthVersion exists. Verify the override by probing the exact AssetBundles base manifest before accepting it; otherwise return a clear failure. Never fabricate a TruthVersion.