# PR #159 / Wave 4B (`1.0.108`) Audit & Remediation Plan

- **Date:** 2026-12-08
- **Repository:** `D:\Kyouka-Asset-Explorer-Beta`
- **Target Branch / Commit Audited:** `feat/wave4b-cdb-master-provider-1.0.108` (`a09360116dbecb1519354c392f9e80987e9dd81b`, parent `main` `706287899d1d4ed404479ffb022872457ceb02e9`)
- **Working Tree Preflight Note:** Local workspace is currently checked out on `main` (`706287899d1d4ed404479ffb022872457ceb02e9`, clean tracked status; no `user_aliases.json` / `user_aliases.json.lock` present). Switch to `feat/wave4b-cdb-master-provider-1.0.108` before applying the polish commit. `gh` CLI is unauthenticated in this shell, so Draft PR #159 CI rollup could not be queried via `gh`.
- **Version Policy:** Keep `1.0.108` unchanged (PR #159 is still an unmerged Draft PR).
- **Mode:** Read-only audit and `/plan` — zero repository files modified and zero commits created.

---

## 1. Verification Table

| # | Severity | Scope / Finding | Status | Exact File Paths & Symbols | Verified Reproduction / Evidence |
|---|---|---|---|---|---|
| 1 | **P1** | Stale `cdb_master_provenance.json` misclassifies non-CDB `master.db` (and `.bak` baselines) as invalid derived DB | **Confirmed** | `src/delta_update.py::_is_invalid_derived_master_db`<br>`src/cdb_master_adapter.py::build_derived_master_db`<br>`src/gui.py::_start_delta_update` | `src/delta_update.py:348` sets `is_derived_target = path.name == "master_cdb_derived.db" or prov_path.is_file()`. Because `master.db`, `master.db.bak`, `master_cdb_derived.db`, `master_cdb_derived.db.bak`, and `cdb_master_provenance.json` share `APP_ROOT`, switching from `official_cdb` to `robo_ninon`/`custom` makes `prov_path.is_file()` true for `APP_ROOT/master.db`. Its SHA-256 mismatches `master_cdb_derived.db`'s `derived_db_sha256`, forcing `build_master_record_snapshot()` to return `{}` and `prepare_delta_plan()` to set `master_snapshot_available=False` with a false validation warning. The same bug rejects `previous_master_db_path` (`master.db.bak` / `master_cdb_derived.db.bak`) passed by `src/gui.py:7007,7097`. Conversely, if `master_cdb_derived.db` exists without `cdb_master_provenance.json`, `_is_invalid_derived_master_db()` currently skips the provenance check instead of failing closed. |
| 2 | **P2** | Unsanitized source column types interpolated into `CREATE TABLE` DDL | **Confirmed** | `src/cdb_master_adapter.py::_copy_resolved_tables_to_derived`<br>`src/cdb_anchor_map.py::_load_v1_schemas` | `src/cdb_anchor_map.py:843` captures raw `PRAGMA table_info` declared type strings (`r[2]`) verbatim, and `src/cdb_master_adapter.py:306-315` formats `f"{_quote_ident(col)} {col_types.get(col) or 'TEXT'}"` directly into `CREATE TABLE (...)`. A source column declared with extra clauses/constraints or malformed tokens (e.g. `INTEGER PRIMARY KEY`, `TEXT, extra INT`, `TEXT CHECK(...)`, `VARCHAR(255) NOT NULL`) can fail DDL execution (`table has more than one primary key`) or alter the derived table schema. |
| 3 | **P2** | Provenance badge fabricates `"authenticated"` / `"partial/GCM"` when metadata fields are missing | **Confirmed** | `src/gui.py::KyoukaAssetExplorerApp._format_master_db_badge_status`<br>`src/gui.py::KyoukaAssetExplorerApp._refresh_master_db_status` | `src/gui.py:3742-3752` defaults missing `aes_gcm_status` to `"authenticated"` and missing `rsa_signature_status` to `"skipped_by_config"`, then unconditionally returns `"OK (0003.cdb, partial/GCM)"` for all non-`verified+authenticated` states — even when `metadata` is `{}` or `aes_gcm_status` is `"not_applicable"`, `"unknown"`, or `"failed"`. In addition, `_refresh_master_db_status()` (`src/gui.py:3810`) only reads `.meta.json` and never falls back to sibling `cdb_master_provenance.json` when `.meta.json` lacks provenance fields. |
| 4a | **P2** | `build_derived_master_db()` skips `expected_size` / `expected_md5` checks on cache hit & `_can_reuse_existing()` misses provenance fields | **Confirmed** | `src/cdb_master_adapter.py::build_derived_master_db`<br>`src/cdb_master_adapter.py::_can_reuse_existing` | `build_derived_master_db()` (`src/cdb_master_adapter.py:390-412`) checks `expected_sha256` before `_can_reuse_existing()`, but defers `expected_size` and `expected_md5` to `inspect_cdb_v3()` (after reuse returns early, and never checked for `decoded_sqlite`). A stale `.cdb` matching a prior build's SHA-256 can wrongly reuse the cache despite failing `expected_size`/`expected_md5`. `_can_reuse_existing()` also ignores empty-to-nonempty `truth_version`, `source_kind`, `derived_db_filename`, `decoded_sqlite_sha256` format, and `aes_gcm_status == "authenticated"` on `cdb_v3` reuse. |
| 4b | **P2** | `DatabaseUpdater` ignores missing/corrupt `cdb_master_provenance.json` in `_needs_update()` and lacks metadata rollback in `_download_and_install_official_cdb_locked()` | **Confirmed** | `src/db_updater.py::DatabaseUpdater._needs_update`<br>`src/db_updater.py::DatabaseUpdater._download_and_install_official_cdb_locked`<br>`src/db_updater.py::DatabaseUpdater._find_verified_local_cdb` | `_needs_update()` (`src/db_updater.py:835-856`) checks `master_cdb_derived.db.meta.json` and DB SHA-256, but never verifies sibling `cdb_master_provenance.json` or whether configured `certificate_path`/`tally_path` requires RSA upgrade from `skipped_by_config` to `verified`. Deleting/corrupting `cdb_master_provenance.json` leaves `ensure_latest()` reporting "current" while Delta rejects the DB. In `_download_and_install_official_cdb_locked()` (`src/db_updater.py:1130-1160`), if `os.replace(meta_temp, self.meta_path)` fails (or cancellation fires after `build_derived_master_db()` already replaced `self.db_path`), neither `self.db_path` nor `cdb_master_provenance.json` is rolled back — unlike `_download_and_install_locked()`. Also `_find_verified_local_cdb()` does not skip symlinks before hashing. |
| 4c | **Info** | `149-F7` non-destructive `kyouka_config.json` migration & Robo Ninon `master.db` isolation | **Not Reproduced (Verified Clean)** | `src/config.py::RuntimeSettings.load`<br>`src/config.py::get_master_db_path`<br>`src/db_updater.py::DatabaseUpdater._ensure_latest_locked` | New/unconfigured setups default to `"official_cdb"`; existing configs explicitly specifying `"robo_ninon"` or `"custom"` load untouched without rewriting. `official_cdb` uses `master_cdb_derived.db` and disables `legacy_candidates` adoption, leaving Robo Ninon `master.db` untouched. |
| 4d | **P1/P2** | GUI "Reset to Defaults" switches provider back to `official_cdb` without resetting DB/Unit caches | **New Finding** | `src/gui.py::KyoukaAssetExplorerApp._reset_settings_to_default` | `src/gui.py:6108-6125` resets `self.settings = RuntimeSettings()` (`official_cdb`) and sets `self._dm = None`, **but never calls `Dataminer.reset_database_cache()` and never clears `_metadata_units_cache_signature`, `_metadata_units`, or `_metadata_units_by_label`**. If the user was on `robo_ninon`/`custom`, class-level `Dataminer._mdb`, `MetadataCatalog._japanese_fields_cache_by_database`, `Cysp2Skel._unit_class_data`, and GUI unit caches remain pinned to `master.db`. |
| 4e | **P2** | `Dataminer._mdb` class singleton can silently serve the previous provider's DB across `settings` reassignment or distinct `Dataminer` instances | **New Finding** | `src/dataminer.py::Dataminer.settings`<br>`src/dataminer.py::Dataminer.mdb`<br>`src/mdb.py::MDB` | `MDB` does not expose its resolved file path (`src/mdb.py:11`). `Dataminer.settings` setter (`src/dataminer.py:756-758`) does not call `Dataminer.reset_database_cache()` when the resolved DB path changes, and `Dataminer.mdb` (`src/dataminer.py:807`) returns the cached `Dataminer._mdb` without checking whether its path matches `self.get_master_db_path()`. |
| 4f | **P2** | CLI `--resolve-alias` hardcodes `APP_ROOT / "master.db"` instead of active provider DB | **New Finding** | `src/cli.py::_run_noninteractive` | `src/cli.py:995` checks `default_db = APP_ROOT / "master.db"`, missing `master_cdb_derived.db` on default `official_cdb` setups even though `settings` is already passed into `_run_noninteractive()`. |
| 5a | **Info** | Repo hygiene & guardrails (`G-01..G-12`): zero added JP literals, zero binary assets, English-only UI/logs/docs, GUI safety rules, zero CDB writer/signer/`0004.cdb` | **Not Reproduced (Verified Clean)** | All 16 files in `main..a093601` (`src/cdb_master_adapter.py`, `src/cdb_anchor_map.py`, `src/gui.py`, `tests/test_cdb_master_adapter.py`, etc.) | Automated diff scan confirmed 0 added Hiragana/Katakana/CJK characters, 0 binary files, 0 `pack()`/`grid()` mixing, 0 tuple `pady` on `tk.Label`, 0 worker-thread Tkinter calls, and 0 `tkinter`/`UnityPy`/writer/signer/`0004.cdb` imports or code in `src/cdb_master_adapter.py`. |
| 5b | **P2** | `.gitignore` missing Wave 4B runtime artifacts (`master_cdb_derived.db`, `cdb_master_provenance.json`, `cdb_cache/`) | **New Finding** | `.gitignore` | `.gitignore` ignores `/master.db*` and `*.update.lock`, but omits `/master_cdb_derived.db`, `/master_cdb_derived.db.meta.json`, `/master_cdb_derived.db.bak`, `/cdb_master_provenance.json`, and `/cdb_cache/`. Running Kyouka with the new default `official_cdb` provider in the repo root leaves derived game text SQLite and raw `masterdata_master_0003.cdb` untracked and vulnerable to accidental commit. |

---

## 2. Minimal Patch Plan (Single Polish Commit on `feat/wave4b-cdb-master-provider-1.0.108`)

Before editing:
1. Switch branch: `git switch feat/wave4b-cdb-master-provider-1.0.108` and confirm `HEAD == a09360116dbecb1519354c392f9e80987e9dd81b`.
2. Verify/discard any stray local runtime edits (`user_aliases.json`, `user_aliases.json.lock`, etc.) so `git status` contains only the scoped polish files.

### File-by-File Patch Specification

#### 1. `src/cdb_master_adapter.py`
- **Add canonical SQLite affinity sanitizer (Scope #2):**
  - Define:
    - `_CANONICAL_SQLITE_AFFINITIES = frozenset({"INTEGER", "TEXT", "BLOB", "REAL", "NUMERIC"})`
    - `_DDL_CONSTRAINT_KEYWORDS = frozenset({"PRIMARY", "NOT", "NULL", "UNIQUE", "CHECK", "DEFAULT", "COLLATE", "REFERENCES", "GENERATED", "CONSTRAINT", "AS"})`
    - `_normalize_sqlite_type_affinity(declared_type: str | None) -> str`:
      1. Uppercase and strip `declared_type`; if empty, return `"TEXT"`.
      2. Take the leading segment before any SQL punctuation (`re.split(r"[^A-Z0-9_\s]+", token, maxsplit=1)[0]`) and drop everything from the first token in `_DDL_CONSTRAINT_KEYWORDS` onward.
      3. If no leading type tokens remain, return `"TEXT"`.
      4. Apply SQLite Section 3.1 affinity rules over the joined leading type tokens:
         - `"INT"` in head -> `"INTEGER"`
         - any of `("CHAR", "CLOB", "TEXT")` in head -> `"TEXT"`
         - `"BLOB"` in head -> `"BLOB"`
         - any of `("REAL", "FLOA", "DOUB")` in head -> `"REAL"`
         - otherwise -> `"NUMERIC"`
      5. Never interpolate any substring of `declared_type`; only return a hardcoded literal from `_CANONICAL_SQLITE_AFFINITIES`.
  - In `_copy_resolved_tables_to_derived()` (line 307): replace `col_types.get(col) or 'TEXT'` with `_normalize_sqlite_type_affinity(col_types.get(col))`.
  - Keep existing real-table `CREATE TABLE ... PRIMARY KEY (...)`, zero `VIEW`s, `?mode=ro&immutable=1`, `PRAGMA query_only = ON`, and bounded `set_progress_handler` intact.
- **Bind provenance to derived filename & tighten reuse/input checks (Scope #1 & #4a):**
  - Add helper `_md5_file(path: Path) -> str` (using `hashlib.md5(usedforsecurity=False)`).
  - In `build_derived_master_db()`:
    - Immediately after `_detect_input_kind(source)` and `input_sha256_before = _sha256_file(source)`, validate `expected_size` (against `source.stat().st_size`) and `expected_md5` (normalized lowercase 32-hex against `_md5_file(source)`) **before** calling `_can_reuse_existing()`, raising `CdbMasterAdapterError(..., stage="manifest_integrity")` on mismatch.
    - Add `"derived_db_filename": target_db.name` to the `provenance` dict written to `cdb_master_provenance.json`.
  - In `_can_reuse_existing()`:
    - Verify `prov.get("source_kind") == source_kind`.
    - Verify `recorded_filename = str(prov.get("derived_db_filename") or "").strip()`: if present and `!= target_db.name`, return `None`.
    - Verify `decoded_sqlite_sha256` is a valid 64-char hex string (`len == 64` and hex chars).
    - For `source_kind == "cdb_v3"`:
      - Require `prov.get("aes_gcm_status") == "authenticated"`.
      - If `skip_signature`: require `prov.get("rsa_signature_status") in {"verified", "skipped_by_config"}`; else require `prov.get("rsa_signature_status") == "verified"`.
    - For `truth_version`: when `truth_version is not None and str(truth_version).strip()`, require `recorded_tv == str(truth_version).strip()` (do not allow empty `recorded_tv` to match a non-empty requested `truth_version`).
    - Validate `expected_derived_sha` is 64 lowercase hex characters before hashing `target_db`.

#### 2. `src/delta_update.py`
- **Fix `_is_invalid_derived_master_db(path: Path)` (Scope #1):**
  - Import/use `MASTER_CDB_DERIVED_FILENAME`, `MASTER_DB_SOURCE_OFFICIAL_CDB` from `.config` and `MASTER_CDB_PROVENANCE_FILENAME` from `.cdb_master_adapter` (or use module constants cleanly without circular imports).
  - Determine derived target identity strictly:
    1. `prov_path = path.with_name("cdb_master_provenance.json")`
    2. `is_canonical_derived = path.name == MASTER_CDB_DERIVED_FILENAME`
    3. Load `prov` (if `prov_path.is_file()`): parse JSON safely into `prov_data` (or `None` on `OSError`/`JSONDecodeError`/non-`Mapping`).
    4. `prov_claims_path = isinstance(prov_data, Mapping) and str(prov_data.get("derived_db_filename") or "").strip() == path.name`
    5. `if not is_canonical_derived and not prov_claims_path: return False`
       - Guarantees `APP_ROOT/master.db`, `APP_ROOT/master.db.bak`, and `APP_ROOT/master_cdb_derived.db.bak` are **never** misclassified as derived targets even when a stale or corrupted `cdb_master_provenance.json` sits beside them.
    6. For a confirmed derived target (`is_canonical_derived` or `prov_claims_path`):
       - Fail closed (`return True`) if `prov_data is None` (missing or corrupt `cdb_master_provenance.json`).
       - Fail closed if `prov_data.get("provider") != MASTER_DB_SOURCE_OFFICIAL_CDB`.
       - If `prov_data.get("derived_db_filename")` is non-empty and `!= path.name`: return `True`.
       - Validate `expected_sha = str(prov_data.get("derived_db_sha256") or "").strip().casefold()` is 64 hex chars (`all(c in "0123456789abcdef" for c in expected_sha)`).
       - Stream SHA-256 of `path`; if mismatch or `OSError`, return `True`.
       - Validate `DatabaseUpdater.validate_database_file(path, min_tables=MIN_DERIVED_TABLES).valid`.

#### 3. `src/gui.py`
- **Fix honest provenance badge fallback (Scope #3):**
  - In `KyoukaAssetExplorerApp._format_master_db_badge_status(source, metadata)`:
    - Normalize missing/blank fields to `"unknown"`:
      - `rsa_status = str(metadata.get("rsa_signature_status") or "").strip() or "unknown"`
      - `aes_status = str(metadata.get("aes_gcm_status") or "").strip() or "unknown"`
    - Branch honestly for `MASTER_DB_SOURCE_OFFICIAL_CDB`:
      - `rsa_status == "verified" and aes_status == "authenticated"` -> `("OK (0003.cdb, RSA/GCM)", "RSA-2048 signature verified; AES-128-GCM authenticated")`
      - `aes_status == "authenticated"` -> `("OK (0003.cdb, partial/GCM)", f"RSA signature: {rsa_status} (partial); AES-GCM: {aes_status}")`
      - `rsa_status == "not_applicable" and aes_status == "not_applicable"` -> `("OK (0003.cdb, local SQLite)", "Derived from local decoded SQLite (RSA/AES-GCM not applicable)")`
      - else -> `("OK (0003.cdb, unverified)", f"RSA signature: {rsa_status}; AES-GCM: {aes_status}")`
  - Add small static helper `_read_official_cdb_provenance_fallback(db_path: Path) -> dict[str, Any]` (lightweight JSON read of `db_path.with_name("cdb_master_provenance.json")`, verifying `isinstance(raw, dict)`, `raw.get("provider") == MASTER_DB_SOURCE_OFFICIAL_CDB`, and `raw.get("derived_db_filename") in (None, "", db_path.name)`).
  - In `_refresh_master_db_status()`: when `active_source == MASTER_DB_SOURCE_OFFICIAL_CDB`, if `metadata` lacks `rsa_signature_status`, `aes_gcm_status`, or `version`, fill missing keys from `_read_official_cdb_provenance_fallback(active_db)` (mapping `truth_version` -> `version` if missing), never hashing on the UI thread and still falling back to `"unknown"` when absent in both.
- **Reset DB & Unit caches on "Reset to Defaults" (Scope #4d):**
  - In `KyoukaAssetExplorerApp._reset_settings_to_default()` (lines 6116–6124): call `Dataminer.reset_database_cache()` and reset `_metadata_units_cache_signature = None`, `_metadata_units = []`, `_metadata_units_by_label = {}` (matching `_save_settings_from_tab()`).

#### 4. `src/db_updater.py`
- **Tighten `_needs_update()` for `official_cdb` (Scope #4b):**
  - Validate `expected_sha256` is 64 hex characters (matching Robo Ninon branch).
  - Verify sibling `cdb_master_provenance.json` exists, parses as a JSON `dict`, has `provider == MASTER_DB_SOURCE_OFFICIAL_CDB`, optional `derived_db_filename` matching `self.db_path.name`, and `str(prov.get("derived_db_sha256") or "").strip().casefold() == expected_sha256`. Return `True` if missing, corrupt, or mismatched.
  - If `self.certificate_path is not None or self.tally_path is not None` and `metadata.get("rsa_signature_status") != "verified"`, return `True`.
- **Add atomic sidecar rollback in `_download_and_install_official_cdb_locked()` (Scope #4b):**
  - Before invoking `build_derived_master_db()`, snapshot existing `self.db_path` (unique staging `.rollback_src` backup + existing valid `self.backup_path` logic) and existing `cdb_master_provenance.json` (unique staging `.prov.bak` if present).
  - Write `meta_temp` completely and promote via `os.replace(meta_temp, self.meta_path)` (remove the post-promotion `_raise_if_cancelled` gap between `build_derived_master_db` and `meta_temp` promotion, or roll back on any exception/cancellation).
  - If promoting `self.meta_path` fails, atomically restore previous `self.db_path` and `cdb_master_provenance.json` from the staged backups (or unlink them if neither existed before), clean up all unique temp files in `finally`, and raise `DatabaseUpdateError` — matching `_download_and_install_locked()`.
- **Symlink guard in `_find_verified_local_cdb()` (Scope #4b):**
  - Skip any candidate where `candidate.is_symlink()` before resolving/hashing.

#### 5. `src/mdb.py` & `src/dataminer.py`
- **`src/mdb.py::MDB` (Scope #4e):**
  - Add `"_path"` to `__slots__`, set `self._path = resolved_path` in `__init__`, and expose `@property def path(self) -> Path: return self._path`.
- **`src/dataminer.py::Dataminer` (Scope #4e):**
  - In `settings.setter`: if `get_master_db_path(value) != get_master_db_path(self._settings)`, call `Dataminer.reset_database_cache()`.
  - In `mdb` property: if `Dataminer._mdb is not None and Dataminer._mdb.path != self.get_master_db_path().resolve()`, call `Dataminer.reset_database_cache()` before opening the active provider's DB.

#### 6. `src/cli.py`
- **Use active provider DB in `--resolve-alias` (Scope #4f):**
  - At `src/cli.py:995`, replace `default_db = APP_ROOT / "master.db"` with `default_db = get_master_db_path(settings, app_root=APP_ROOT)`.

#### 7. `.gitignore`
- **Ignore Wave 4B runtime artifacts (Scope #5b):**
  - Under `# Downloaded game master database and update artifacts`, add:
    ```gitignore
    /master_cdb_derived.db
    /master_cdb_derived.db.meta.json
    /master_cdb_derived.db.bak
    /cdb_master_provenance.json
    /cdb_cache/
    ```

---

## 3. Targeted Regression Tests (Windows + Ubuntu Headless CI Safe)

All tests below use synthetic temporary directories (`tempfile.TemporaryDirectory()`), zero network calls, zero local game samples, zero Tkinter root windows (`object.__new__(KyoukaAssetExplorerApp)`), and zero raw Japanese dialogue literals.

### A. `tests/test_cdb_master_adapter.py`
1. `test_stale_or_corrupt_cdb_provenance_does_not_invalidate_non_cdb_master_db` **(Scope #1)**
   - Create a valid derived `master_cdb_derived.db` + `cdb_master_provenance.json` in `root`, alongside a separate valid Robo Ninon/Custom `root / "master.db"` and backup `root / "master.db.bak"` and `root / "master_cdb_derived.db.bak"`.
   - Assert `build_master_record_snapshot(root / "master.db")` returns populated tables and `prepare_delta_plan(..., master_db_path=root / "master.db")` reports `master_snapshot_available=True` and `warnings == []`.
   - Corrupt `cdb_master_provenance.json` with invalid JSON and assert `root / "master.db"` STILL snapshots cleanly.
   - Assert `master_cdb_derived.db.bak` snapshots cleanly as `previous_master_db_path` even when `cdb_master_provenance.json` holds a newer derived DB's SHA-256.
   - Assert tampering with `master_cdb_derived.db`, deleting `cdb_master_provenance.json`, or tampering with a custom-named derived DB bound via `derived_db_filename` STILL fails closed (`build_master_record_snapshot() == {}`, `master_snapshot_available=False`, non-empty `warnings`).
2. `test_create_table_ddl_sanitizes_column_types_to_canonical_sqlite_affinities` **(Scope #2)**
   - Unit-test `_normalize_sqlite_type_affinity()` across: `"INTEGER PRIMARY KEY"`, `"INT NOT NULL"`, `"BIGINT"`, `"VARCHAR(255)"`, `"NVARCHAR(64) COLLATE NOCASE"`, `"TEXT, injected INT"`, `"TEXT CHECK(1=0)"`, `"DOUBLE PRECISION"`, `"FLOAT"`, `"BLOB"`, `"DECIMAL(10,2)"`, `""`, `None`, `"$$$"` — asserting every output is in `{"INTEGER", "TEXT", "BLOB", "REAL", "NUMERIC"}`.
   - Build a synthetic obfuscated SQLite source containing exotic/adversarial column declarations (`VARCHAR(255)`, `INTEGER PRIMARY KEY`, `TEXT, extra INT` via quoted type or patched `column_types`), run `build_derived_master_db()`, and assert:
     - Build succeeds without `OperationalError`.
     - Every column type reported by `PRAGMA table_info` in the derived DB is strictly one of `{"INTEGER", "TEXT", "BLOB", "REAL", "NUMERIC"}`.
     - Real tables with declared `PRIMARY KEY`s exist, zero `VIEW`s exist, and input SHA-256 is unchanged.
3. `test_badge_status_fallback_never_fabricates_authenticated_or_rsa` **(Scope #3)**
   - Test `KyoukaAssetExplorerApp._format_master_db_badge_status(MASTER_DB_SOURCE_OFFICIAL_CDB, ...)` with:
     - `{}` (empty metadata) -> `("OK (0003.cdb, unverified)", "RSA signature: unknown; AES-GCM: unknown")` (assert `"authenticated"` not in note and `"RSA/GCM"` not in short).
     - `{"rsa_signature_status": "verified"}` (missing `aes_gcm_status`) -> `"OK (0003.cdb, unverified)"`, `"AES-GCM: unknown"`.
     - `{"rsa_signature_status": "skipped_by_config", "aes_gcm_status": "authenticated"}` -> `"OK (0003.cdb, partial/GCM)"`, contains `"skipped_by_config"` and never claims RSA verified.
     - `{"rsa_signature_status": "not_applicable", "aes_gcm_status": "not_applicable"}` -> `"OK (0003.cdb, local SQLite)"`.
     - `{"rsa_signature_status": "verified", "aes_gcm_status": "authenticated"}` -> `"OK (0003.cdb, RSA/GCM)"`.
   - Test `_refresh_master_db_status()` reads sibling `cdb_master_provenance.json` when `.meta.json` is absent, and falls back to `"unverified"` / `"unknown"` when both `.meta.json` and `cdb_master_provenance.json` are absent.
4. `test_adapter_reuse_checks_expected_size_md5_truth_version_and_provenance_completeness` **(Scope #4a)**
   - Build derived DB from synthetic source (`truth_version=""`).
   - Re-calling with mismatched `expected_size` or `expected_md5` raises `CdbMasterAdapterError` (`stage="manifest_integrity"`) instead of silently reusing cache.
   - Re-calling with non-empty `truth_version="10071800"` rebuilds (`reused=False`) and records `"truth_version": "10071800"` and `"derived_db_filename"`.
   - Tampering `cdb_master_provenance.json` (`aes_gcm_status="unknown"` or `source_kind` mismatch) forces rebuild (`reused=False`).
5. `test_database_updater_official_cdb_rebuilds_on_missing_provenance_and_rolls_back_on_meta_failure` **(Scope #4b)**
   - After a valid `official_cdb` install, delete/corrupt `cdb_master_provenance.json` and assert `updater._needs_update(remote, local_validation)` returns `True` (and `ensure_latest()` repairs provenance).
   - Configure `certificate_path` on an updater whose local metadata has `rsa_signature_status="skipped_by_config"` and assert `_needs_update()` returns `True`.
   - Simulate `os.replace` failure when promoting `self.meta_path` during `_download_and_install_official_cdb_locked()` and assert `DatabaseUpdateError` is raised AND previous `master_cdb_derived.db` + `cdb_master_provenance.json` bytes are restored intact.
6. `test_reset_settings_and_dataminer_provider_switch_invalidate_cached_mdb` **(Scope #4d & #4e)**
   - Populate `Dataminer._mdb`, `Cysp2Skel._unit_class_data`, `MetadataCatalog._japanese_fields_cache_by_database`, and GUI `_metadata_units*` caches, then invoke `KyoukaAssetExplorerApp._reset_settings_to_default(app)` (with mocked `SETTINGS_PATH`) and assert every cache is cleared and `app.settings.master_db_source == MASTER_DB_SOURCE_OFFICIAL_CDB`.
   - Open `Dataminer._mdb` on one provider path, then mutate `dm.settings = RuntimeSettings(master_db_source=...)` AND instantiate a second `Dataminer` with the opposite provider; assert `Dataminer._mdb` is closed/invalidated and `dm.mdb.path` matches the active provider's DB path.
7. `test_cli_resolve_alias_uses_active_provider_master_db` **(Scope #4f)**
   - With `APP_ROOT` patched to a temp dir containing only `master_cdb_derived.db` (and no `master.db`), invoke `_run_noninteractive(args, RuntimeSettings(master_db_source="official_cdb"))` with `resolve_alias="kyouka"` and `alias_db=None`, asserting exit code `0` and unit ID resolved from `master_cdb_derived.db`.

### B. Validation Commands to Run After Applying the Polish Commit
1. Compile check:
   `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py`
2. Focused Wave 4B & Master DB suite:
   `python -m unittest tests.test_cdb_master_adapter tests.test_db_updater tests.test_delta_update tests.test_config_migration tests.test_gui_settings_and_presets tests.test_alias_catalog -v`
3. Full test suite:
   `python -m unittest discover -s tests -v`
4. Hygiene check:
   Confirm `git status --short` has zero stray runtime files (`user_aliases.json*`, `master_cdb_derived.db*`, `cdb_master_provenance.json`, `cdb_cache/`), zero added Japanese literals, and version triad stays at `1.0.108`.
