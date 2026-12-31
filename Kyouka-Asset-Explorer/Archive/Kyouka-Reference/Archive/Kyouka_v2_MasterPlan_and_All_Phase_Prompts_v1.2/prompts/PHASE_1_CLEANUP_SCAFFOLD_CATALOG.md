# CODEX PROMPT — PHASE 1: CLEANUP, SCAFFOLD & CATALOG CORE (`v1.2`)

**Baseline:** `KAE-UNIFY-004` (`v1.2`) + `02_PHASE0_VERIFIED_BASELINE.md` + `03_SHARED_CODEX_RULES_AND_CONTRACTS.md`
**Workspace:** `D:\Kyouka-Asset-Explorer` | **Runtime:** `py -3.12` (64-bit Windows)
**Scope:** Archive verification, safe tracked-only legacy cleanup, clean `src/kyouka/` package scaffold, single-owner `StateStore` (all 7 SQLite tables), `A2` version discovery, verified 2-hash manifest sync with sub-manifest deduplication, deterministic folder-only virtual tree, and Catalog Search.
**Hard Stop:** Do NOT implement Phase 2+ (`master_db`, `updater`, `fts_index`, `resolver`, `downloader`, `pipeline` runner, `delta`, or `PySide6` GUI) in this phase.

---

## 1. Required Ordered Commits (Every Commit Must Stay Green)

### Commit 1 — Archive Gate, Anchored `.gitignore`, `pyproject.toml` & Package Skeleton
1. **Archive Gate (`G5` — Mandatory Pre-Check):**
   - Verify `git rev-parse legacy-v1-archive^{commit}` equals `daf8ac17358c4e64d82e699be1a115a04a8c7ac7`.
   - Verify `D:\Kyouka-Asset-Explorer_ARCHIVE_2026-11-30.zip` exists, `zipfile.ZipFile(...).testzip() is None`, and its namelist contains `OLD/` and `modules/story_codec.py`.
   - If ANY check fails, STOP immediately and report (`G2`).
2. **Anchored `.gitignore` (`G7`):**
   - Add anchored runtime/output ignores: `/data/`, `/workspace/`, `/tools/`, `/dist/`, `/build/`, `/config/settings.json`, plus `*.db`, `*.db-shm`, `*.db-wal`, `*-wal`, `*-shm`, `*.sqlite*`, `*.unity3d`, `*.usm`, `*.acb`, `*.awb`, `__pycache__/`, `.pytest_cache/`, `*.egg-info/`.
3. **`pyproject.toml` & Entrypoints:**
   - Configure `[build-system]` using `setuptools>=68` (`build-backend = "setuptools.build_meta"`), `requires-python = ">=3.11,<3.15"`, `dynamic = ["version"]`, `[tool.setuptools.dynamic] version = {attr = "kyouka.__version__"}`, and dependencies (`UnityPy>=1.25.0,<1.26.0`, `requests>=2.31`, `Pillow>=10.0`, `PySide6>=6.7`).
   - Add `[project.scripts] kyouka = "kyouka.main:main"`.
   - Create `src/kyouka/__init__.py` (`__version__ = "2.0.0-dev"`), `src/kyouka/__main__.py` (calls `raise SystemExit(main())`), `src/kyouka/main.py` (minimal stub supporting `--version` / `--help` with zero `PySide6` import), `launch_kyouka.bat` (`py -3.12 -m kyouka %*`), and empty `__init__.py` files for subpackages (`core`, `cdn`, `db`, `context`, `delta`, `pipeline`, `ui`).
   - Create `config/settings.default.json`, `config/tree_rules.json`, `config/user_labels.json`, and `config/presets.json` matching `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §3.

### Commit 2 — Pure `story_codec.py` Port, `config/glossary.json` & Migrated Tests
1. **Pure `story_codec.py` Whitelist (`src/kyouka/pipeline/story_codec.py`):**
   - Port ONLY the pure byte-level ADV codec functions from legacy `modules/story_codec.py` (e.g., bit-invert/Base64 arg decode/encode, `parse_story`, `decode_arg`, `story_to_text`, `text_to_recs`, `build_story_bytes`, command table constants).
   - **STRICT EXCLUSION:** Strip `load_unity_bundle()`, `extract_bundle()`, `repack_bundle()`, `env.file.save()`, and ALL `UnityPy` imports. Assert `story_codec.py` imports stdlib only.
2. **Glossary Extraction (`config/glossary.json` & `src/kyouka/context/glossary.py`):**
   - Extract Cygames developer codename definitions and ID patterns from legacy `modules/glossary.py` into `config/glossary.json` (English-only descriptions).
   - Fix any obsolete `a/storydata_storydata_<id>.unity3d` example to the verified live pattern **`a/storydata_<id>.unity3d`**.
3. **Migrate Characterization Tests:**
   - Update `tests/test_story_codec_characterization.py` to import from `kyouka.pipeline.story_codec`, add an AST/import test asserting `UnityPy` is NOT imported by `story_codec.py`, and confirm `py -3.12 -m pytest` passes before Commit 3.

### Commit 3 — Safe Tracked-Only Legacy Cleanup (`G5`)
1. **Untracked User-Data Protection Guard (MANDATORY):**
   - Run `git status --ignored --short`.
   - NEVER run `rm -rf` on `exports/`, `input/`, `output/`, `text/`, `manifests/`, or any untracked user folder. If untracked user files exist inside paths scheduled for removal, STOP and report (`G2`).
   - Verify local `master.db-wal` is `0` bytes before touching local sidecars; NEVER delete or move local `master.db`.
2. **Tracked-Only Cleanup:**
   - Use `git rm` ONLY on tracked legacy files: `OLD/`, `OLD2/`, legacy `modules/`, legacy root scripts/batch files, `docs/TUTORIAL_ID.md`, and `git rm --cached master.db-shm master.db-wal` (no git history rewrite).
   - Retain `.github/`, `CONTRIBUTING.md`, `.gdrive-sync-filter`, `LICENSE`, and `docs/audit/*`.
   - Replace v1 `README.md` with a concise English v2-WIP stub.
   - Verify `py -3.12 -m pytest` remains green after cleanup.

### Commit 4 — Core Catalog, Single-Owner `StateStore` & A2/2-Hash Manifest Engine
Implement the following modules cleanly (following `03_` §4 dependency boundaries):

1. **`src/kyouka/core/fsutil.py`:**
   - `replace_with_retry(src: Path, dst: Path, retries: int = 10, base_delay: float = 0.05)` retrying transient Windows `PermissionError` (`WinError 5` / `32`).
   - `sanitize_windows_filename(name: str, max_len: int = 120) -> str` stripping illegal characters (`<>:"/\|?*` and control chars) and prefixing Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1..9`, `LPT1..9`).
   - `nearest_existing_ancestor(path: Path) -> Path` and `free_disk_bytes(path: Path) -> int`.
2. **`src/kyouka/core/config.py` & `src/kyouka/core/models.py`:**
   - Typed deep-merge settings loader reading `config/settings.default.json` + optional `config/settings.json` (preserving nested structure and unknown keys on save).
   - Support frozen PyInstaller bundle config resolution via `getattr(sys, "frozen", False)` (`Path(sys._MEIPASS) / "config"` or `_internal/config`).
   - Dataclasses: `ManifestEntry`, `SnapshotInfo`, `TreeNode`, `Provenance` enum, `DiffItem`, `JobSpec`.
3. **`src/kyouka/core/state_store.py` (Single DDL Owner):**
   - Initialize ALL 7 tables from `03_` §2 (`cdn_snapshots`, `cdn_entries`, `local_inventory`, `db_versions`, `fts_meta`, `fts_db_text`, `fts_extracted_text`), indexes, and `PRAGMA user_version=1`.
   - Assert `sqlite3.sqlite_version_info >= (3, 34, 0)`.
   - Dedicated single-writer queue thread with `PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL; PRAGMA busy_timeout=5000; PRAGMA foreign_keys=ON;`.
   - Per-thread `threading.local()` read connections with `PRAGMA query_only=ON;` registered in a locked set; `close()` closes all read connections, drains/stops the writer thread, and executes `PRAGMA wal_checkpoint(TRUNCATE);`.
   - Provide `get_entry_observation_bounds(pool, logical_path)` (using `MIN/MAX(snapshot_id)` -> joined `truth_version`, NEVER lexical `MIN/MAX(truth_version)`) and `get_local_inventory_stages(pool, logical_path, md5_hash=None)`.
4. **`src/kyouka/cdn/version_finder.py` (`A2`):**
   - Check `data/versions.json` cooldown (`estertion_cooldown_seconds >= 60`, unless `force=True`).
   - Single `requests.get()` with browser `User-Agent` to `https://redive.estertion.win/last_version_jp.json`.
   - Verify Akamai manifest endpoint responds at returned `TruthVersion`.
   - On failure only: bounded `HEAD`-only probe using `cdn.version_probe_step` (10) and `cdn.version_probe_max` (20) seeded from cached `TruthVersion`. Never run a 30-parallel loop.
   - Persist last verified version + timestamp to `data/versions.json` atomically via `replace_with_retry()`.
5. **`src/kyouka/cdn/manifest.py`:**
   - Parse 2-hash CSV rows (`logical_path, col1, col2, group, size`): normalize `md5_hash = col1.lower()` (32-hex) and `url_hash = col2.lower()` (16-hex).
   - Classify `asset_class` (`story`, `subtitle`, `text`, `texture`, `movie`, `audio`, `other`) deterministically from pool + manifest + logical path (`a/storydata_<id>.unity3d` -> `story`).
   - **Sub-Manifest Deduplication:** Before bulk insert into `cdn_entries`, deduplicate staged rows on `(pool, logical_path)` giving specific category manifests (`storydata2_assetmanifest`, `icon2_assetmanifest`, `bg2_assetmanifest`, etc.) deterministic precedence over catch-all (`all2_assetmanifest`). Log a structured warning if overlapping entries disagree on `md5_hash`.
   - **Deterministic `manifest_set_hash` & No-Op Sync:** Compute SHA-256 over sorted `(pool, manifest_name, len(raw_bytes), raw_bytes)`. If it equals the latest committed snapshot's `manifest_set_hash`, skip inserting a duplicate snapshot and return `status="up_to_date"`.
   - **Atomic Staging & Silent First Baseline:** Write a new snapshot atomically in a single transaction only after all pools parse cleanly; if `cdn_snapshots` was empty, automatically set `acknowledged_at = fetched_at`.
   - **Deterministic Folder-Only Virtual Tree & Catalog Search:** Build folder/group hierarchy from official manifest names + `config/tree_rules.json` (plus Raw CDN Path grouping mode) and paginated SQL catalog search over `cdn_entries` + glossary codenames.

---

## 2. Mandatory Automated Tests (`tests/test_phase1_*.py`)

1. `test_story_codec_characterization.py`: Byte-exact round-trip + AST check proving zero `UnityPy` import in `story_codec.py`.
2. `test_phase1_state_store.py`: All 7 tables created, `user_version == 1`, concurrent multi-thread reads + single-writer writes, `get_entry_observation_bounds()` non-lexical snapshot ordering (`9999999` vs `10071800`), clean Windows `close()` allowing immediate `unlink()` of DB file.
3. `test_phase1_version_finder.py`: Mocked `estertion` 200 OK, 403 fallback to bounded `HEAD`-only probe capped at `version_probe_max=20`, and 60s cooldown enforcement in `data/versions.json`.
4. `test_phase1_manifest.py`: Verified 2-hash lowercase normalization, overlapping `all2_assetmanifest` vs `storydata2_assetmanifest` deduplication + MD5 conflict warning, no-op sync skipping duplicate snapshot on identical `manifest_set_hash`, silent first baseline (`acknowledged_at IS NOT NULL`), failed sync leaving zero partial snapshot, folder tree & catalog search.
5. `test_phase1_scale.py`: Insert 300,000 synthetic `cdn_entries` rows (3 snapshots x 100k), assert indexed catalog/tree queries complete well under 100 ms, and verify `EXPLAIN QUERY PLAN` uses indexes (no full table scan on indexed filters).
6. CLI entrypoint sanity: `py -3.12 -m kyouka --version` and `py -3.12 -m kyouka --help` exit 0 without importing `PySide6`.

---

## 3. Phase 1 Exit Gates & Report (`G8`)

Run and report:
- `py -3.12 -m pytest -v` (100% pass, zero warnings on leaked connections).
- `py -3.12 -m kyouka --version` (returns `2.0.0-dev`).
- `git status --short` (clean working tree; zero tracked `.db`, `-wal`, `-shm`, or media files).
- Output the standardized `G8` Exit Report from `03_` §6 and STOP before Phase 2.
