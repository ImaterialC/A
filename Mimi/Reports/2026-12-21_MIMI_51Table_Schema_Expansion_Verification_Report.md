# Mimi 51-Table MasterDB Expansion — Verification Report

- **Date:** 2026-12-21
- **Repository:** `ImaterialC/Leave-it-to-Mimi` (`main` @ `046058ea0022c9a11ff38319e43212657977f2d5` + uncommitted local edits & `tests/test_schema_51_tables.py`)
- **Coding Handoff:** [2026-12-21_MIMI_51Table_Schema_Expansion_Coding_Handoff.md](https://github.com/ImaterialC/A/blob/c6acc4b1d9af9fe0f68d8d1771100efdc37f87f7/Mimi/Reports/2026-12-21_MIMI_51Table_Schema_Expansion_Coding_Handoff.md)
- **Live DB Verified Against:** `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (`truth_version=10071810`, `app=1.0.133`, 51 tables)
- **Global MasterDB Dry-Run Verified Against:** `GlobalMasterData/20230330/redive_en_mask.db` + `20230220/redive_jp_mask10025900_CB36.db`

---

## Verification Summary

| Check | Result |
|---|---|
| Baseline `pytest -q` | **361 passed** in 54.45s |
| New regression tests (`tests/test_schema_51_tables.py`) | **2 added, 2 passed** |
| Full `pytest -q` after additions | **363 passed** in 48.93s |
| `ruff check` on all changed & added files | **All checks passed!** |
| Repo-wide `ruff check src tests` | Only pre-existing issues outside our diff (10× `B023` in `src/mimi/xuat/exporter.py`, 3× `F401` in `tests/test_global_masterdb_import.py`) |
| Live read-only `validate_skill_derived_db()` | **PASS** (`warnings=[]`) |
| Live read-only `extract_derived_db()` (`v3-safe-external-1`) | **PASS** (`tables_processed=48`, `total_extracted=94,735`, `units=465`, `quarantined=1,189`, `warnings=0`) |
| Live `import_global_masterdb(..., dry_run=True)` | **PASS** (`pk_candidates=14,972`, `imported_pk=14,731`, `propagated=5,630`, `skipped_drift=184`, `skipped_conflict=15`, `skipped_v3=11`, `skipped_tech=0`) |
| Live `export_translations(..., dry_run=True)` | **PASS** (`files_planned=0`, `entries_exported=0`, `warnings=1` — fresh temp DB with no committed translations) |

---

## Added Regression Tests (`tests/test_schema_51_tables.py`)
1. `test_extract_route_and_validate_51_tables`:
   - Extracts all 17 newly exposed optional Kyouka v1.0.133 tables in a synthetic DB.
   - Verifies composite PK `record_key` and `record_group_key` for `unit_role_mastery_slot_data` (`slot_level=1, mastery_id=10101` → `unit_role_mastery_slot_data|10101`).
   - Verifies literal `\n` decoding and `{0}`/`{1}` placeholder extraction on `caravan_buddy`.
   - Verifies `caravan_buddy` `entry_unit_links` resolution (`buddy_direct` for valid `unit_id=103601`, clean no-link skip for missing `unit_id=999999`, `owner_scope='GLOBAL'`).
   - Verifies `caravan_rival_bonus` skips empty `label_text`.
   - Verifies `0_MasterDB/` routing to `Talent.txt`, `Abyss.txt`, `Caravan.txt`, `Enemies.txt`, and `Z_Shared.txt` (shared `effect_name` overlap).
   - Verifies Gate 6 skips dialogue warnings on non-dialogue Caravan tables (`caravan_buddy.description`) while keeping `TOO_MANY_LINES` + `LINE_TOO_LONG` on `caravan_navi_comment.description`.
2. `test_global_exclude_blocks_caravan_buddy_name_and_skips_absent_tables`:
   - Verifies `caravan_buddy.name` is in `DEFAULT_GLOBAL_EXCLUDE_FIELDS` and mapped to `unit_name` in `EXPLICIT_FIELD_CONTEXTS`.
   - Verifies `import_global_masterdb` gracefully skips absent optional tables (16/17 missing), blocks `caravan_buddy.name`, and imports `caravan_buddy.{description,effect_description1,effect_description2}`.

---

## Live 51-Table Smoke Test Details (Temp Workspace Only)

- **Extracted counts for the 17 new tables (20,086 entries total):**
  - `talent`: 5, `unit_role_type`: 8, `unit_role_mastery_slot_data`: 320, `talent_quest_data`: 500, `talent_quest_battle_effect`: 6,974, `knight_mission_data`: 267, `talent_quest_enemy_parameter`: 2,568
  - `abyss_schedule`: 30, `abyss_quest_data`: 90, `abyss_battle_effect`: 6,126, `tdf_battle_effect`: 1,228, `abyss_enemy_parameter`: 1,462
  - `caravan_buddy`: 257, `caravan_buff_disp`: 156, `caravan_treasure`: 72, `caravan_event_effect`: 11, `caravan_rival_bonus`: 12
- **`caravan_buddy` links:** 257 entries linked across 96 distinct playable units (`buddy_direct`).
- **v3 non-name exposure (new 17 tables):** `{'caravan_buddy.name': 96}` (all 96 buddy character names tracked under v3 shared-key protection).
- **Global 2023 dry-run shared-key propagation:** `talent_quest_enemy_parameter.name`: **1,830**, `abyss_enemy_parameter.name`: **455**; `skipped_technical_error = 0`.
- **Untouched safety:** No live workspace DB, no `PriconneRe-TL` files, and no untracked local files were modified.

---

## Ready For Commit / PR
All local changes in `ImaterialC/Leave-it-to-Mimi` are clean and verified:
- `config/extraction_schema.json`
- `src/mimi/config.py`
- `src/mimi/extract/glossary_v3_matcher.py`
- `src/mimi/extract/relations.py`
- `src/mimi/workpack/validator.py`
- `tests/test_glossary_v3_matcher.py`
- `tests/test_schema_51_tables.py` (new)
