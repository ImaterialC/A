# Wave 4B (`1.0.108`) Execution Report — Issue #149 Part 2B / Point #14

**Date:** 2026-12-07  
**Repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta` (`D:\Kyouka-Asset-Explorer-Beta`)  
**Branch:** `feat/wave4b-cdb-master-provider-1.0.108` (pushed to `origin`; **not merged** — ready for Draft PR & cross-AI review)  
**Base (`origin/main` `1.0.107`):** `706287899d1d4ed404479ffb022872457ceb02e9`  
**Pushed Commit SHA (`1.0.108`):** `a09360116dbecb1519354c392f9e80987e9dd81b`  
**Adjudicated Locks Satisfied:** `149-F7` (Default Provider Promotion & Non-Destructive Config) and `149-F8` (Derived Read-Only Real-Table `0003.cdb` SQLite Cache Adapter & Fail-Safe Delta/Validation Guards)

---

## 1. Git Diff Summary (`origin/main..HEAD`)

```text
 IMPLEMENTATION_STATUS.md               |    6 +-
 LEDGER.md                              |    2 +-
 README.md                              |    2 +-
 docs/ledger/MASTER_DB.md               |   14 +-
 src/__init__.py                        |    2 +-
 src/cdb_anchor_map.py                  |  954 ++++++++++++++++++++++++++++-
 src/cdb_master_adapter.py              |  623 +++++++++++++++++++
 src/config.py                          |   46 +-
 src/dataminer.py                       |   23 +-
 src/db_updater.py                      |  433 +++++++++++++-
 src/delta_update.py                    |   55 +-
 src/gui.py                             |  225 +++++--
 tests/test_cdb_master_adapter.py       | 1032 ++++++++++++++++++++++++++++++++
 tests/test_config_migration.py         |    2 +-
 tests/test_db_updater.py               |   12 +-
 tests/test_gui_settings_and_presets.py |    2 +-
 16 files changed, 3324 insertions(+), 109 deletions(-)
```

Version triad bumped synchronously from `1.0.107` to `1.0.108` in `src/__init__.py`, `README.md`, and `LEDGER.md`. Scope stayed strictly locked to Point `#14` (`#146` Stage 3 Explorer tab untouched for Wave 4C; zero CDB writer/repacker code; `0004.cdb`/`.sig` remain unsupported).

---

## 2. Implemented Architecture Summary

1. **`src/cdb_master_adapter.py` (`149-F8`, zero GUI/Tkinter/UnityPy imports):**
   - Accepts either raw Coneshell V3 `0003.cdb` (decoded via `inspect_cdb_v3(..., skip_signature=...)` into a cleaned temporary directory) or an already-decoded `.sqlite` file.
   - Verifies input SHA-256 before and after build (strictly read-only `?mode=ro&immutable=1` + `PRAGMA query_only = ON` + bounded `set_progress_handler`).
   - Resolves obfuscated `v1_<hash>` twin pairs via `MASTER_ADAPTER_ANCHOR_SPECS` (`src/cdb_anchor_map.py`), selecting canonical `sorted(matched)[0]` so zero rows are duplicated.
   - Materializes **real SQLite tables** (`CREATE TABLE "<logical>" (..., PRIMARY KEY (...))` — zero SQLite `VIEW`s) in a staged temp file (`*.tmp`), validates via `PRAGMA quick_check` and `DatabaseUpdater.validate_database_file()`, atomically promotes to `<output_dir>/master_cdb_derived.db`, and atomically writes `cdb_master_provenance.json`.
   - Preserves honest distinct cryptographic provenance fields (`rsa_signature_status`: `"skipped_by_config"` vs `"verified"`; `aes_gcm_status`: `"authenticated"`). Supports verified SHA-256 reuse when the derived cache, provenance sidecar, and input hashes match; fails closed without clobbering an existing healthy derived DB on anchor/validation errors.

2. **`src/cdb_anchor_map.py`:**
   - Added `value_column_anchors` to `TableAnchorSpec` (`required_hits = max(spec.min_anchor_hits, len(anchor_map))`), `anchor_digest_value`, schema column type capture (`column_types` in `resolved_tables`), and `MASTER_ADAPTER_ANCHOR_SPECS` (34 logical tables covering all downstream Master DB consumers while keeping existing `DEFAULT_ANCHOR_SPECS` unchanged at 21 tables).
   - Zero raw Japanese literals: every anchor uses deterministic SHA-256 digests computed offline from local `10071800` `0003.cdb`.

3. **Provider Allowlist, Updater Integration & Default Promotion (`src/config.py`, `src/db_updater.py`, `src/dataminer.py`, `src/gui.py`, `149-F7`):**
   - Added `MASTER_DB_SOURCE_OFFICIAL_CDB = "official_cdb"`, `MASTER_DB_SOURCE_ROBO_NINON = "robo_ninon"`, `MASTER_DB_SOURCE_CUSTOM = "custom"`, `VALID_MASTER_DB_SOURCES`, and isolated path helpers (`master_cdb_derived.db` vs `master.db` via `get_master_db_path()`).
   - Promoted `RuntimeSettings.master_db_source` default to `"official_cdb"` for new/unconfigured installations while preserving existing `kyouka_config.json` configs explicitly specifying `"robo_ninon"` or `"custom"` non-destructively.
   - Extended `DatabaseUpdater.for_settings()`, `check_for_update()`, `inspect_remote()`, and update installation to inspect JP `TruthVersion` / `masterdata_assetmanifest` for `masterdata_master_0003.cdb` (matching manifest size and field-2 MD5, reusing verified local `0003.cdb` when present, otherwise downloading cleanly via Stage A verification and building `master_cdb_derived.db`). Kept `MIN_EXPECTED_TABLES = 50` for full provider/custom/adopted `master.db` files and introduced `MIN_DERIVED_TABLES = 15` as `validate_database_file()` default alongside required schema/column checks.
   - Updated GUI Settings `Master DB Source -> Provider` combobox to `("Official Direct CDN (0003.cdb)", "Robo Ninon", "Custom URL")`, updated tooltips, hooked `Dataminer.reset_database_cache()` + unit picker cache clears on provider switches in `_save_settings_from_tab()`, updated Delta Update & Metadata signature checks to use active provider path, and surfaced honest provenance on the Master DB status badge/tooltip (`OK (0003.cdb, partial/GCM)` / `OK (0003.cdb, RSA/GCM)` / `OK (Robo Ninon)` / `OK (Custom URL)`).

4. **Delta Update Fail-Safe Guard (`src/delta_update.py`):**
   - Added invalid/corrupt/unanchored derived Master DB guard (`_is_invalid_derived_master_db`, `PRAGMA quick_check`), returning `master_snapshot_available=False`, emitting a visible warning in `DeltaPlan.warnings`, refusing empty `{"__snapshot_meta__": ...}` baseline commits, and preserving prior `old_master` snapshots.

---

## 3. Downstream Schema Parity Matrix & Real `0003.cdb` Verification

Verified locally against Windows JP `TruthVersion 10071800` `D:\Kyouka-Reference\sample\masterdata_master_0003.cdb`:
- **Source `.cdb` SHA-256:** `6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473` (verified byte-identical post-run)
- **Decoded SQLite SHA-256:** `e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d`
- **Derived SQLite SHA-256:** `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`
- **Provenance Statuses:** `rsa_signature_status = "skipped_by_config"`, `aes_gcm_status = "authenticated"`, `optional_missing_tables = []`
- **Subsystem Checks:**
  - `DatabaseUpdater.validate_database_file()`: `valid=True`, `table_count=34` (`PRAGMA quick_check` ok, Spine dependencies, core metadata tables present)
  - `MetadataCatalog(mdb).audit()`: `is_complete=True`, `missing_required=()`
  - `MetadataCatalog(mdb).list_units()`: `465` units (`465` `unit_data` rows)
  - `MetadataCatalog.search()` verified non-empty across `"Homescreen dialogue"`, `"Guildhouse chibi chirps"`, `"Monster descriptions"`, `"Story metadata"`, `"Caravan / event navigation comments"`, `"Unit skills"`, and `"Specific Unit (ID)"` (`unit_id=103601`)
  - `AliasCatalog.from_mdb(mdb).resolve("kyouka")`: `resolved_unit_ids=[103601, 111101, 120601, 122701, 130701, 139001, 903601]`
  - `Cysp2Skel(root, mdb)`: `2947` combined `unit_data` + `unit_enemy_data` entries; unit `103601` -> `motion_type='7'`, `prefab_id='103601'`, `prefab_id_battle='0'`
  - `build_master_record_snapshot(derived_db)`: deterministic across repeated runs across `20` anchored snapshot tables with **`0` `row:` positional fallback keys**

| Table (`34 / 34` resolved) | Consumer Coverage | Rows | Derived Columns | Declared `PRIMARY KEY` |
|---|---|---:|---:|---|
| `unit_data` | Validator, MetadataCatalog, AliasCatalog, Cysp2Skel, Delta | 465 | 12 | `['unit_id']` |
| `unit_enemy_data` | Validator, MetadataCatalog, Cysp2Skel, Delta | 2,482 | 8 | `['unit_id']` |
| `unit_profile` | MetadataCatalog, Delta | 362 | 14 | `['unit_id']` |
| `unit_comments` | MetadataCatalog, Delta | 4,659 | 6 | `['id']` |
| `unit_skill_data` | Validator, MetadataCatalog | 2,782 | 15 | `['unit_id']` |
| `unit_skill_data_rf` | MetadataCatalog | 72 | 5 | `['id']` |
| `unit_background` | MetadataCatalog | 356 | 4 | `['unit_id']` |
| `skill_data` | Validator, MetadataCatalog, Delta | 8,192 | 15 | `['skill_id']` |
| `skill_action` | Validator, MetadataCatalog, Delta | 24,925 | 17 | `['action_id']` |
| `room_unit_comments` | Validator, MetadataCatalog, Delta | 9,373 | 7 | `['unit_id', 'trigger', 'voice_id', 'time']` |
| `room_item` | MetadataCatalog, Delta | 464 | 2 | `['id']` |
| `room_item_detail` | MetadataCatalog, Delta | 620 | 3 | `['room_item_id', 'level']` |
| `enemy_comment_override` | MetadataCatalog, Delta | 261 | 2 | `['enemy_id']` |
| `item_data` | Validator, MetadataCatalog, Delta | 1,817 | 3 | `['item_id']` |
| `equipment_data` | Validator, MetadataCatalog, Delta | 1,485 | 3 | `['equipment_id']` |
| `unique_equipment_data` | Validator, MetadataCatalog, Delta | 372 | 3 | `['equipment_id']` |
| `ex_equipment_data` | Validator, MetadataCatalog, Delta | 300 | 3 | `['ex_equipment_id']` |
| `ex_equipment_category` | Validator, MetadataCatalog, Delta | 19 | 4 | `['category']` |
| `caravan_dish` | Validator, MetadataCatalog, Delta | 47 | 6 | `['dish_id']` |
| `caravan_navi_comment` | MetadataCatalog, Delta | 57 | 5 | `['comment_id']` |
| `event_navi_comment` | MetadataCatalog, Delta | 6,313 | 6 | `['comment_id']` |
| `seven_navi_comment` | MetadataCatalog, Delta | 87 | 6 | `['comment_id']` |
| `story_detail` | Validator, MetadataCatalog, Delta | 3,051 | 7 | `['story_id']` |
| `event_story_detail` | Validator, MetadataCatalog, Delta | 712 | 4 | `['story_id']` |
| `seven_story_data` | MetadataCatalog, Delta | 355 | 4 | `['story_id']` |
| `dear_story_detail` | Validator, MetadataCatalog, Delta | 591 | 4 | `['story_id']` |
| `tower_story_detail` | MetadataCatalog, Delta | 179 | 4 | `['story_id']` |
| `chara_story_status` | MetadataCatalog | 1,629 | 3 | `['story_id']` |
| `still` | MetadataCatalog | 2,905 | 4 | `['still_id']` |
| `emblem_data` | MetadataCatalog, Delta | 1,657 | 2 | `['emblem_id']` |
| `tips` | MetadataCatalog, Delta | 191 | 2 | `['id']` |
| `quest_data` | Validator, MetadataCatalog, Delta | 1,385 | 2 | `['quest_id']` |
| `quest_area_data` | Validator, MetadataCatalog, Delta | 187 | 3 | `['area_id']` |
| `daily_mission_data` | MetadataCatalog, Delta | 164 | 2 | `['daily_mission_id']` |

> **SQLite Object Type Check:** Zero `sqlite_master WHERE type='view'` rows exist; all 34 objects are materialized `type='table'` entries with declared `PRIMARY KEY` constraints (`room_unit_comments` preserves the exact 4-column `0003.cdb` PK declaration `['unit_id', 'trigger', 'voice_id', 'time']`, and `room_item_detail` preserves `['room_item_id', 'level']`).

---

## 4. Verification & Binding Lock Confirmation

### Executed Checks (post-final edit)
1. **Compile Check:** `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> **PASS (`0`)**.
2. **GUI Import Check:** `python -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon; print('GUI_IMPORT_OK')"` -> **`GUI_IMPORT_OK` (`0`)**.
3. **Zero-JP Source & Diff Scan:** Regex `[\u3040-\u309f\u30a0-\u30ff\u4e00-\u9fff\uff66-\uff9f]` over `src/cdb_anchor_map.py`, `src/cdb_master_adapter.py`, `tests/test_cdb_master_adapter.py`, `src/db_updater.py`, `src/config.py`, and added lines of `git diff origin/main -- src/ tests/` -> **`0` JP characters / `0` added JP lines**.
4. **Focused Wave 4B Suite (`10` modules):**
   `python -m unittest tests.test_cdb_master_adapter tests.test_cdb_anchor_map tests.test_db_updater tests.test_config_migration tests.test_metadata_catalog tests.test_delta_update tests.test_alias_catalog tests.test_gui_settings_and_presets tests.test_gui_localization tests.test_preset_capabilities_and_ui -v`
   -> **`Ran 227 tests in 57.700s — OK`** (includes real local `0003.cdb` parity test + `tests.test_cdb_master_adapter`).
5. **Full Repository Discovery Suite (CI-equivalent external fixture skip):**
   `$env:KYOUKA_STORY_SAMPLE_DIR = "D:\__nonexistent_ci_skip__"; python -m unittest discover -s tests`
   -> **`Ran 701 tests in 62.310s — OK (skipped=25)`**.
   - Separate isolated rerun of `tests.test_download_reliability`: **`Ran 38 tests in 18.053s — OK`** (verified after observing a single transient Windows mtime collision under heavy full-suite load on `test_successful_movie_conversion_promotes_staged_output`; unrelated local disk fixture `D:\Kyouka-Reference\sample\0000011.unity3d` also has a pre-existing hash mismatch against `ADDITIONAL_STORY_SAMPLES` when local Story samples are enabled).

### Binding Lock Confirmation
- **`149-F7` Confirmed:** `"official_cdb"` is promoted as default `RuntimeSettings.master_db_source`; allowlist preserves `"official_cdb"`, `"robo_ninon"`, and `"custom"` non-destructively (verified against legacy `kyouka_config.json` migrations); derived cache (`master_cdb_derived.db`) is isolated from Robo Ninon (`master.db`); GUI provider switch triggers `Dataminer.reset_database_cache()` and displays honest provenance badges (`OK (0003.cdb, partial/GCM)` when `skip_signature=True`).
- **`149-F8` Confirmed:** Derived DB creates strictly REAL SQLite tables with declared `PRIMARY KEY`s (zero `VIEW`s); all source `.cdb` and decoded `.sqlite` accesses remain strictly read-only (`?mode=ro&immutable=1` + `PRAGMA query_only = ON`) with unchanged SHA-256; failed anchor resolution / corrupt derived DBs never overwrite healthy caches and force Delta Update into `master_snapshot_available=False` with a visible warning.
