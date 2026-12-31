# CODEX EXECUTION PROMPT — PHASE 1: CLEANUP, SCAFFOLD & CDN CATALOG CORE

**Master Spec:** `01_MASTER_PLAN_KAE_UNIFY_004.md`  
**Verified Baseline:** `02_PHASE0_VERIFIED_BASELINE.md`  
**Shared Contracts:** `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` (ALL rules G1–G8 & DDL apply)  
**Target Workspace:** `D:\Kyouka-Asset-Explorer` (`py -3.12`, Windows 64-bit)

---

## Phase 1 Boundary (Strict — G1)
- Execute **Phase 1 ONLY**: safety-gated repo cleanup, clean package scaffold, external JSON configs, single-writer `state.sqlite`, A2 version discovery, verified 2-hash manifest parser, atomic staging snapshots with silent first baseline, deterministic virtual tree builder, and Catalog Search (Layer 1).
- Do **NOT** implement `master.db` reading, `roboninon.win` updating, FTS5 DB indexing, DB resolver, CDN asset downloading, or PySide6 GUI windows in this phase.
- Do **NOT** delete or move the user's untracked local `D:\Kyouka-Asset-Explorer\master.db`, `docs/audit/`, or `tests/`.

---

## Step 1 — Safety Gate, Preserve Ported Artifacts & Clean Repo (Commit 1)
1. **Verify Archive Gate (G5):** Confirm `git tag -l legacy-v1-archive` returns `legacy-v1-archive` AND `D:\Kyouka-Asset-Explorer_ARCHIVE_2026-11-30.zip` exists. If either check fails, **STOP immediately**.
2. **Preserve Needed Logic Before Deleting `modules/`:**
   - Read `modules/glossary.py` and convert its codename entries into `config/glossary.json`.
   - Port `modules/story_codec.py` cleanly into `src/kyouka/pipeline/story_codec.py`:
     - Update `UnityPy.config.FALLBACK_UNITY_VERSION = "6000.0.58f2"`.
     - Retain `decode` (for Phase 3 datamine reading) and `encode` (strictly in library for byte-exact characterization tests; no repack UI).
   - Update `tests/test_story_codec_characterization.py` to import from `kyouka.pipeline.story_codec`.
3. **Harden `.gitignore` FIRST:**
   - Ensure `.gitignore` blocks: `*.db`, `*.db-shm`, `*.db-wal`, `*-wal`, `*-shm`, `*.sqlite`, `*.sqlite3`, `*.unity3d`, `*.usm`, `*.acb`, `*.awb`, `data/`, `workspace/`, `tools/`, `dist/`, `build/`, `*.egg-info/`, `__pycache__/`, `*.py[cod]`, `.venv/`, `venv/`.
4. **Execute Owner-Approved Cleanup (`T8`):**
   - Run `git rm --cached master.db-shm master.db-wal` (also remove local `-shm`/`-wal` sidecars if present; NEVER touch `master.db`).
   - Remove redundant/legacy working-tree files & folders: `OLD/`, `OLD2/`, `modules/`, `Kyouka-Asset-Explorer.py`, `Kyouka-Asset-Explorer.bat`, `docs/TUTORIAL_ID.md`, `docs/TUTORIAL_EN.md`, `exports/`, `input/`, `output/`, `text/`, `manifests/`, `requirements.txt`.
   - Keep `LICENSE`, `docs/audit/overlap-matrix.md`, `docs/audit/resolver-rule-table.md`, and `tests/`.
5. Create **Commit 1** (cleanup + `.gitignore` + preserved `story_codec` & `glossary.json`).

---

## Step 2 — Clean Package Scaffold & Configs (Commit 2)
1. Create `pyproject.toml`:
   - `name = "kyouka-asset-explorer"`, `requires-python = ">=3.11,<3.15"`, `src/` layout.
   - Dependencies: `PySide6>=6.7.0`, `UnityPy>=1.25.0,<1.26.0`, `requests>=2.31.0`, `Pillow>=10.0.0`.
   - Entrypoint script: `kyouka = "kyouka.main:main"`.
   - Run `py -3.12 -m pip install -e . --no-deps --no-build-isolation` (or add a clean `tests/__init__.py` / `PYTHONPATH=src` fallback if editable install fails; report exact method).
2. Create package skeletons:
   - `src/kyouka/__init__.py` (`__version__ = "2.0.0-dev"`, single source of truth)
   - `src/kyouka/core/__init__.py`, `src/kyouka/cdn/__init__.py`, `src/kyouka/pipeline/__init__.py`
   - `launch_kyouka.bat` (`py -3.12 -m kyouka %*`)
3. Create external JSON configs per `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §3:
   - `config/settings.default.json`
   - `config/glossary.json` (clean English meanings & notes)
   - `config/tree_rules.json` (deterministic virtual prefix grouping for flat `a/` paths: `storydata`, `still`, `bg`, `icon`, `banner`, `unit`, `event`, `room`, `spine`, `prefab`, `comic`, `ui`, plus fallback `other`)
   - `config/user_labels.json` (`{"overrides": {}}`)

---

## Step 3 — Core Config, Models & Single-Writer `state.sqlite` (Commit 3)
Implement under `src/kyouka/core/` (stdlib only; zero network calls at import time):
1. `config.py`: Typed dataclass settings loader merging `config/settings.default.json` with optional `config/settings.json`; resolves paths lazily without creating runtime dirs on import.
2. `models.py`: Dataclasses & enums:
   - `PoolType`: `ASSET_BUNDLES = "AssetBundles"`, `SOUND = "Sound"`, `MOVIE = "Movie"`
   - `AssetClass`: `story`, `subtitle`, `text`, `texture`, `movie`, `audio`, `other`
   - `Provenance`: `DATABASE`, `GLOSSARY`, `CDN_MANIFEST`, `UNITY_METADATA`, `USER_OVERRIDE`, `UNKNOWN`
   - `ManifestEntry(pool, manifest_name, logical_path, md5_hash, url_hash, size, asset_class)` with computed `name` (`Path(logical_path).name`) and `pool_url` (`https://{host}/dl/pool/{pool}/{url_hash[:2]}/{url_hash}`)
   - `SnapshotInfo`, `TreeNode`, `CatalogSearchResult`
3. `state_store.py`:
   - Manages `data/state.sqlite` with exact canonical DDL from `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §2 (`cdn_snapshots`, `cdn_entries`, `local_inventory`, `db_versions`, `fts_meta`).
   - Enforces `PRAGMA journal_mode=WAL`, `PRAGMA foreign_keys=ON`, `PRAGMA busy_timeout=10000`.
   - Implements a **single-writer queue** (`queue.Queue` + one dedicated daemon writer thread + `submit_write(fn)` returning a `concurrent.futures.Future` + `close()` flush/join) so all concurrent writes serialize with zero `database is locked`.
   - Provides read helpers (using read connections): `get_latest_snapshot()`, `get_acknowledged_baseline()`, `list_snapshots()`, `get_entry()`, `query_tree_children()`, `search_catalog()`.

---

## Step 4 — A2 Version Finder, Verified 2-Hash Parser, Atomic Snapshots & Virtual Tree (Commit 4)
Implement under `src/kyouka/cdn/`:
1. `version_finder.py` (Amendment A2):
   - Step 1: Single `requests.get()` with browser UA to `https://redive.estertion.win/last_version_jp.json` -> parse `TruthVersion`. Never hit `estertion.win` twice in one sync.
   - Step 2: Verify `manifest_assetmanifest` returns HTTP 200 at that `TruthVersion` on Akamai CDN (UnityPlayer UA).
   - Step 3: Only if Step 1 or 2 fails, run bounded low-concurrency probing (`max_workers=4`, strict upper step limit) seeded from cached `data/versions.json` or last `cdn_snapshots.truth_version`.
   - Step 4: If all discovery fails, return fallback identity helper `utc:<ISO8601>_<manifest_set_hash[:12]>`.
2. `manifest.py`:
   - **Verified 2-Hash Parser:** Parses `logical_path, col1(32-hex), col2(16-hex), group, size[, ...]`, mapping `md5_hash = col1`, `url_hash = col2`. Rejects malformed lines, invalid hex lengths, negative sizes, and **path traversal** (`..`, leading `/` or `\`, Windows drive letters, null bytes).
   - **Asset Classification:** Classifies `story` (`a/storydata_<id>.unity3d` / `storydata2_assetmanifest`), `subtitle` (`movie_subtitle`), `texture` (`icon2_`, `bg2_`, `banner2_`, `comic2_`, `atlasngui2_`, `still`), `movie` (`Movie` pool / `.usm`), `audio` (`Sound` pool / `.acb`/`.awb`), `text` (`consttext2_`, `resourcedefine2_`), and `other`.
   - **Atomic Staging Sync:** Fetch `manifest_assetmanifest` -> fetch all listed sub-manifests + `soundmanifest` + `movie2manifest` -> parse into staging list -> compute `manifest_set_hash` -> commit `cdn_snapshots` + bulk `cdn_entries` in **ONE atomic transaction** via `StateStore` single-writer queue ONLY if all pools succeed. Any failure leaves zero partial rows.
   - **Silent First Baseline:** If `cdn_snapshots` has zero prior rows, set `acknowledged_at = fetched_at` on snapshot #1; subsequent snapshots set `acknowledged_at = NULL`.
   - **Offline Fallback:** `import_local_manifests(manifest_dir, truth_version=None)` feeds local manifest files through the exact same atomic staging + silent-first-baseline path.
   - **Deterministic Virtual Tree (`VirtualTreeBuilder`):**
     - **Grouped Virtual View:** `Pool -> Official Manifest Name -> tree_rules.json prefix group` (lazy-loaded per expanded node, returning `file_count` and `total_size` via indexed SQL).
     - **Raw CDN Path View:** Lazy traversal over original slash-delimited `logical_path` segments.
     - `master.db` NEVER re-parents tree nodes.
   - **Catalog Search (Layer 1):** Indexed SQL search over active snapshot `cdn_entries` (`logical_path`, `manifest_name`), embedded IDs, and matching `config/glossary.json` codenames, with optional filters (`asset_class`, `pool`, `manifest_name`) and text-first default ordering (`story`, `subtitle`, `text`, `texture`, `other`, `audio`, `movie`).

---

## Step 5 — Synthetic Unit Tests (Commit 5)
Update `tests/test_manifest_parser_fixture.py` to exercise `kyouka.cdn.manifest` and add:
1. `tests/test_phase1_manifest_parser.py`: Validates 2-hash parsing (`url_hash=col2`, `md5_hash=col1`), `pool_url` construction across all 3 pools, `a/storydata_<id>.unity3d` classification, malformed row skipping, and path traversal rejection.
2. `tests/test_phase1_state_and_snapshots.py`: Validates WAL + single-writer queue under 8 concurrent writer threads (zero `database is locked`), atomic rollback on mid-sync failure (zero partial rows), silent first baseline (`#1` acknowledged, `#2` unacknowledged), and local manifest import.
3. `tests/test_phase1_tree_and_catalog_search.py`: Validates lazy virtual tree grouping (`tree_rules.json`), Raw CDN Path view parity, and Catalog Search latency (`< 100 ms`) & text-first ordering over a synthetic 10,000-row snapshot.
4. `tests/test_phase1_version_finder.py`: Mocked HTTP tests verifying A2 order (single `estertion.win` call -> Akamai verify -> bounded fallback -> UTC+hash fallback) and zero network calls on import.
5. Verify `tests/test_story_codec_characterization.py` passes against `kyouka.pipeline.story_codec`.

---

## Exit Gate & Report (G8)
Run and report exact outputs of:
1. `py -3.12 -m compileall -q src tests` (exit 0).
2. `py -3.12 -m unittest discover -s tests -v` (100% PASS).
3. `git status` and `git ls-files` confirming zero `OLD/`, `OLD2/`, `master.db`, `-wal`, `-shm`, or game assets tracked, and confirming local `master.db` was untouched.

STOP after delivering the English Phase 1 Exit Report.
