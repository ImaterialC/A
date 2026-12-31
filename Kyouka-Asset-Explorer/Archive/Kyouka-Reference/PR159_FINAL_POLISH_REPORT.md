# PR #159 Final Polish Report (`feat/wave4b-cdb-master-provider-1.0.108`)

- **Date:** 2026-12-08
- **Repository:** `D:\Kyouka-Asset-Explorer-Beta`
- **Branch:** `feat/wave4b-cdb-master-provider-1.0.108`
- **Previous HEAD:** `a09360116dbecb1519354c392f9e80987e9dd81b`
- **New HEAD SHA:** `5c185a7b29202afc9c80f28241ef5b527bc6cd81`
- **Version:** `1.0.108` (kept synchronized across `src/__init__.py`, `README.md`, and `LEDGER.md`; PR not merged)
- **Push Target:** `origin/feat/wave4b-cdb-master-provider-1.0.108`
- **Working Tree (`git status --short`):** Clean (empty)

---

## 1. Changes Applied (`11 files changed, +1265 / -111`)

### 1. `src/delta_update.py` — Scoped Provenance Matching & Fail-Closed Missing Provenance (P1)
- Updated `_is_invalid_derived_master_db(path)` to classify `path` as a derived CDB target strictly when `path.name == MASTER_CDB_DERIVED_FILENAME` (`"master_cdb_derived.db"`) OR a sibling `cdb_master_provenance.json` parses as a `Mapping` with `derived_db_filename == path.name`.
- Non-CDB `master.db`, `master.db.bak`, and `master_cdb_derived.db.bak` now return `False` even when a stale or corrupted `cdb_master_provenance.json` sits beside them in `APP_ROOT`.
- Confirmed derived targets fail closed (`return True`) when `cdb_master_provenance.json` is missing, unreadable, malformed JSON, wrong `provider`, mismatched `derived_db_filename`, invalid/mismatched 64-hex `derived_db_sha256`, or fails `DatabaseUpdater.validate_database_file(path, min_tables=MIN_DERIVED_TABLES)`.

### 2. `src/cdb_master_adapter.py` — Pre-Resolve Symlink Guard, Path Aliasing Guard, DDL Affinity Sanitizer & Tightened Reuse (P1 + P2)
- **Pre-resolve symlink/reparse rejection (P1):** Checked `raw_source`, `raw_target_db`, and `raw_prov_path` (`os.path.abspath`, pre-`.resolve()`) with `_reject_link_components()` before any `.resolve()` canonicalization, wrapping `CdbError` into `CdbMasterAdapterError`.
- **Pairwise path-aliasing rejection (P1):** Enforced `_paths_alias()` checks across all three pairs (`source == target_db`, `source == provenance`, `target_db == provenance`, including case-insensitive/samefile aliases on Windows) before staging or writing any file.
- **Canonical SQLite DDL affinity sanitizer (P2):** Added `_normalize_sqlite_type_affinity()` returning only hardcoded literals from `{"INTEGER", "TEXT", "BLOB", "REAL", "NUMERIC"}` (stripping SQL punctuation and column-constraint keywords before applying SQLite affinity rules) and applied it in `_copy_resolved_tables_to_derived()`. Preserved real tables with declared `PRIMARY KEY`s, zero SQLite `VIEW`s, `?mode=ro&immutable=1`, `PRAGMA query_only = ON`, and bounded `set_progress_handler`.
- **Input integrity & cache reuse hardening (P2):** Validated `expected_size` and `expected_md5` against the input file before `_can_reuse_existing()` (raising `CdbMasterAdapterError(..., stage="manifest_integrity")` on mismatch). Recorded `"derived_db_filename": target_db.name` in `cdb_master_provenance.json`. Tightened `_can_reuse_existing()` to enforce `source_kind`, `derived_db_filename` (if present), 64-hex `decoded_sqlite_sha256` & `derived_db_sha256`, `aes_gcm_status == "authenticated"` + RSA policy for `cdb_v3`, and exact non-empty `truth_version` match.

### 3. `src/cdb_anchor_map.py` — Fail Closed on Divergent Twin Tables (P2)
- Added `_hash_mapped_table_content()` computing a deterministic SHA-256 digest over each matched twin's mapped logical columns ordered deterministically by logical PK columns.
- In `resolve_cdb_anchor_map()`, when `len(matched_entries) > 1`, identical twins (matching row count + matching mapped-column content digest) remain interchangeable (`content_consistent: True`), while divergent twins (row-count mismatch OR content-digest mismatch) fail closed (`unresolved_tables[name]["reason"] = "divergent_twins"`, `table_statuses[name] = "failed"`, excluded from `resolved_tables`).

### 4. `src/gui.py` — Honest Provenance Badge & Reset-to-Defaults Cache Invalidation (P1 + P2)
- Updated `_format_master_db_badge_status()` to default missing/blank `rsa_signature_status` and `aes_gcm_status` to `"unknown"` (never fabricating `"authenticated"` or `"OK"` when unverified):
  - `rsa == "verified"` & `aes == "authenticated"` -> `"OK (0003.cdb, RSA/GCM)"`
  - `aes == "authenticated"` (e.g. `rsa == "skipped_by_config"`) -> `"OK (0003.cdb, partial/GCM)"`
  - `rsa == "not_applicable"` & `aes == "not_applicable"` -> `"OK (0003.cdb, local SQLite)"`
  - Otherwise -> `"Unverified (0003.cdb)"` with `f"RSA signature: {rsa_status}; AES-GCM: {aes_status}"`.
- Added lightweight `_read_official_cdb_provenance_fallback(db_path)` (JSON read only; zero file hashing on UI thread) in `_refresh_master_db_status()` to supplement missing `.meta.json` provenance fields from sibling `cdb_master_provenance.json`.
- Updated `_reset_settings_to_default()` to call `Dataminer.reset_database_cache()` and clear `_metadata_units_cache_signature`, `_metadata_units`, and `_metadata_units_by_label`.

### 5. `src/db_updater.py`, `src/mdb.py`, `src/dataminer.py`, `src/cli.py`, `.gitignore` (P2)
- **`src/db_updater.py`:** Tightened `_needs_update()` for `official_cdb` (64-hex `sha256`, sibling `cdb_master_provenance.json` existence/provider/filename/SHA-256 verification, and RSA upgrade trigger when `certificate_path`/`tally_path` is configured); added atomic rollback of both `self.db_path` and `cdb_master_provenance.json` in `_download_and_install_official_cdb_locked()` on `.meta.json` promotion failure or post-promotion cancellation; skipped symlinks in `_find_verified_local_cdb()`.
- **`src/mdb.py` & `src/dataminer.py`:** Exposed read-only `MDB.path`; automatically reset `Dataminer._mdb` on provider path change in `Dataminer.settings` setter and `Dataminer.mdb` property.
- **`src/cli.py`:** Updated `--resolve-alias` default DB lookup from hardcoded `APP_ROOT / "master.db"` to `get_master_db_path(settings, app_root=APP_ROOT)`.
- **`.gitignore`:** Added `/master_cdb_derived.db`, `/master_cdb_derived.db.meta.json`, `/master_cdb_derived.db.bak`, `/cdb_master_provenance.json`, and `/cdb_cache/`.

### 6. Regression Tests (`tests/test_cdb_master_adapter.py`, `tests/test_cdb_anchor_map.py`)
- Updated `tests/test_cdb_anchor_map.py::test_diverging_twin_row_counts_fails_closed_without_guessing` to assert the fail-closed `divergent_twins` contract.
- Expanded `tests/test_cdb_master_adapter.py::test_sources_and_adapter_contain_zero_japanese_dialogue` across all 10 Wave 4B source & test files (`src/cdb_master_adapter.py`, `src/cdb_anchor_map.py`, `src/db_updater.py`, `src/delta_update.py`, `src/config.py`, `src/dataminer.py`, `src/mdb.py`, `src/cli.py`, `src/gui.py`, `tests/test_cdb_master_adapter.py`) and added NUL-byte/binary-extension checks.
- Added 10 new headless-safe regression tests in `tests/test_cdb_master_adapter.py`:
  1. `test_stale_or_corrupt_cdb_provenance_does_not_invalidate_non_cdb_master_db`
  2. `test_symlink_rejection_runs_before_resolve_on_target_and_provenance`
  3. `test_input_output_and_provenance_path_aliasing_rejected_without_mutation`
  4. `test_create_table_ddl_sanitizes_column_types_to_canonical_sqlite_affinities`
  5. `test_divergent_twin_tables_fail_closed_for_row_count_and_content_mismatch`
  6. `test_badge_status_fallback_never_fabricates_authenticated_or_rsa`
  7. `test_adapter_reuse_checks_expected_size_md5_truth_version_and_provenance_completeness`
  8. `test_database_updater_official_cdb_rebuilds_on_missing_provenance_and_rolls_back_on_meta_failure`
  9. `test_reset_settings_and_dataminer_provider_switch_invalidate_cached_mdb`
  10. `test_cli_resolve_alias_uses_active_provider_master_db`

---

## 2. Validation Results

1. **Compile Check:**
   `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> **Passed** (`exit 0`).

2. **Focused Wave 4B & Master DB Suite:**
   `python -m unittest tests.test_cdb_master_adapter tests.test_cdb_anchor_map tests.test_db_updater tests.test_delta_update tests.test_config_migration tests.test_gui_settings_and_presets tests.test_alias_catalog -v`
   -> **Ran 181 tests in 54.963s — OK (181 passed, 0 failed, 0 skipped)**.

3. **Real `0003.cdb` Local Parity Verification:**
   `python -m unittest tests.test_cdb_master_adapter.CdbMasterAdapterTests.test_real_0003_cdb_full_parity -v`
   -> **Ran 1 test in 15.305s — OK**
   - **Local Sample Path:** `D:\Kyouka-Reference\sample\masterdata_master_0003.cdb` (untracked/external; never committed)
   - **Input SHA-256 (Before):** `6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473`
   - **Input SHA-256 (After):** `6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473` (`input_preserved=True`)
   - **Decoded SQLite SHA-256:** `e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d`
   - **Derived SQLite SHA-256:** `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`
   - **Provenance:** `derived_db_filename="master_cdb_derived.db"`, `rsa_signature_status="skipped_by_config"`, `aes_gcm_status="authenticated"`, `optional_missing_tables=[]`
   - **Schema & Twin Parity:** `table_count=34` (`DatabaseUpdater.validate_database_file().valid=True`, `views=0`, canonical SQLite affinities `['INTEGER', 'REAL', 'TEXT']`, all 34 twin pairs passed row-count + mapped-content SHA-256 equality checks, MetadataCatalog/AliasCatalog/Cysp2Skel/Delta snapshot checks passed with `0` `row:` fallback keys).

4. **Full Test Suite:**
   `python -m unittest discover -s tests -v`
   -> **Ran 711 tests in 133.667s — 705 passed, 5 skipped, 1 failure**:
   - The sole failure is the known pre-existing local-only external fixture mismatch in `test_story_sample_acceptance.RealStorySampleAcceptanceTests.test_nine_additional_story_prefix_samples_parse_without_modification (sample='0000011.unity3d')` (`28ca3161... != 4c6e682d...` on local `D:\Kyouka-Reference\sample\0000011.unity3d`).
