# Leave-it-to-Mimi PR 1 — Kyouka v3 (`380`-Table) Phase 0 + Enemies/Bosses/BossDescFixup Phase 1 (Implementation Report)

**Date:** 2026-12-24  
**Branch / Base:** `feat/kyouka-v3-and-bossdesc-p1` branched cleanly from `origin/main` @ `83cabe788240e922f964033a53357e22e12e0e93` (includes PR 0.5)  
**Scope:** Phase 0 Core Engine Hardening + Phase 1 (26 Enemies/Bosses/Combat tables + `PriconneBossDescFixup.dll` Rev 3 literal alignment). Zero Phase 2/3/4 tables added; `config/default_config.json` untouched.  
**Plan / Sign-Off:** `Mimi/Plans/2026-12-24_MIMI_380Table_And_BossDesc_Adaptation_Plan.md` (`ImaterialC/A@7cb5cac`), `Mimi/Reviews/2026-12-24_MIMI_380Table_And_BossDesc_Plan_Rev2_Signoff.md` (`ImaterialC/A@a6e53b4`)

---

## Changes

### Phase 0 — Kyouka v3 Provenance, Optional-Table Preservation, PKs & Global Aliasing
- **`src/mimi/extract/readonly.py` (+193/-9):** Added `SUPPORTED_ADAPTER_SCHEMA_VERSIONS = (2, 3)`, `KyoukaProvenanceReport`, and `inspect_kyouka_provenance()` (fails closed via `DatabaseSafetyError` on corrupt sidecar, SHA-256 mismatch, unsupported `adapter_schema_version < 2`, or malformed `optional_missing_tables`/`optional_table_issues`; permissive warning fallback only when `cdb_master_provenance.json` is absent). Enriched `load_kyouka_provenance()` summary with v3 fields.
- **`src/mimi/db/readonly_snapshot.py` (+13):** Parsed `kyouka_optional_guard.preserved_optional_tables` into `WorkspaceSnapshotInfo.preserved_optional_tables`.
- **`src/mimi/extract/extractor.py` (+68/-18):**
  - Accepts `extraction_schema.json` `schema_version` `2` or `3`.
  - Runs `inspect_kyouka_provenance()` before reading tables and records `kyouka_optional_guard` in `snapshots.provenance_json` plus `ExtractResult.preserved_optional_tables`.
  - Implements table-scoped `PRESERVE_LAST_KNOWN`: excludes absent/empty optional tables from the `presence_status = 'REMOVED'` update AND preserves their `entry_unit_links` rows (while row-level deletions in materialized tables still mark `REMOVED`).
  - Uses `_as_int()` (no blind `int()` coercion) for `skill_data`/`skill_action` IDs and attaches `enemy_skill_slots`, `enemy_unit_ids` (capped at 20), and `is_enemy_only_skill` on enemy-only `skill_data` rows.
- **`src/mimi/workpack/splitter.py` (+13) & `src/mimi/workpack/materialize.py` (+242):**
  - `split_workpacks()` skips rows belonging to `snap_info.preserved_optional_tables` with a warning instead of raising `snapshot_mismatch`.
  - `materialize_v4_unit_names()` accepts/reads `preserved_optional_tables` and skips writes for preserved tables while keeping them in full `key_collapsed_sha` constraint checks.
- **`src/mimi/extract/text_utils.py` (+16/-1):** Hardened `format_record_key()` for single, composite, and string PKs (rejects empty `pk_columns`, `None`, `bool`, `bytes`, empty string, `\r`, `\n`).
- **`src/mimi/skill/provenance.py`, `src/mimi/skill/__init__.py`, `src/mimi/cli.py`:**
  - `SkillDbProvenance` records `optional_missing_tables`, `optional_table_issues`, and `partial_build`.
  - `validate_skill_derived_db()` validates `adapter_schema_version` (`>= 2`, warns if `> 3`), enriches `MISSING_RF_TABLE_OR_COLUMNS` with Kyouka savepoint stage/reason if `unit_skill_data_rf` failed, and logs non-skill `optional_table_issues` as warnings.
  - Removed dead Slice 1A interim F-01 guard (`ExtendedSkillDbExtractGuardError`, `assert_no_extended_skill_columns`, `guard_ordinary_extract_against_extended_skill_db`); retained `EXTENDED_SKILL_COLUMNS_BY_TABLE` and `detect_extended_skill_columns()` (still used by `validate_skill_derived_db()` and archived test).
- **`src/mimi/extract/global_masterdb.py` (+22/-8) & `src/mimi/config.py` (+21):**
  - Added `global_column` aliasing in `_load_source_table_map()` (maps `enemy_parameter.name_jp -> name`, `ailment_data.unknown_3 -> ailment_name`, and future `actual_unit_background.unit_name_jp -> unit_name` under canonical derived field keys for both `en_conn` and `ajp_conn`).
  - Bumped `GLOBAL_QUALITY_FILTER_VERSION = 4` so `auto_sync()` refreshes Global imports automatically.
  - Added `actual_unit_background.unit_name_jp` and `unlock_unit_condition.unit_name` to `DEFAULT_GLOBAL_EXCLUDE_FIELDS`.
  - Added `BOSS_DESC_NEWLINE_PROTECTED_FIELDS` (`unit_enemy_data.comment`, `enemy_comment_override.comment`, `skill_data.description`) enforced in `NewlineStripConfig.__post_init__()`.
- **`config/extraction_schema.json` (+490/-1) & `src/mimi/glossary/contexts.py` (+53/-4):**
  - Bumped `schema_version` to `3` and added all 26 Phase 1 tables (`required: false`, total `77` tables, `115` non-`relation_only` field pairs).
  - Updated `EXPLICIT_FIELD_CONTEXTS` to 100% coverage (`24 unit_name + 13 profile + 5 dialogue + 73 ui`) and added `_FALLBACK_CATEGORY_CONTEXTS` for PR 0.5 and planned Phase 2–4 categories.

### Phase 1 — Enemies/Bosses/Combat & `PriconneBossDescFixup.dll` Rev 3 Alignment
- **`src/mimi/extract/relations.py` (+19/-8):** Added `enemy_skill_owners` and `enemy_skill_slots` on `RelationGraph`, populated strictly for `unit_enemy_data` units (separate from playable `skill_owners`).
- **`src/mimi/xuat/ownership.py` (+105/-7):**
  - Added `ENEMIES_REL_PATH`, `_ENEMY_TABLES`, `_TABLE_AUTHORITY_RANK` entries for all 26 Phase 1 tables, `_is_enemy_only_skill_row()`, `_collect_enemy_skill_slots()`, and `RoutedItem.enemy_skill_slots`.
  - Routes enemy-only `skill_data` literals to `0_MasterDB/Enemies.txt` (`category="Enemies"`), keeping shared playable/mixed skills in `0_MasterDB/Skills_Shared.txt`.
  - Non-unit combat metadata tables (`spskill_label_data`, `quest_guide_skill_description`, `ailment_data`, `param_type`, `team_skill_title`, `talent_skill_title`) route to `0_MasterDB/Skills.txt` (keeps `Skills_Shared.txt` clean at its 3 dedicated sections).
- **`src/mimi/xuat/exporter.py` (+82/-29):** Added `expand_enemy_skill_slot_placeholders()` to deterministically expand `【スキル{0}】` enemy `skill_data.description` literals using observed `main_skill_N` / `sp_skill_N` slots (JP full-width `１..４`, EN ASCII `1..4`), omitting the unreachable raw `{0}` template once expanded (warning & retaining raw template if unmapped or EN lacks `{0}`). Preserves PR 0.5 `_assert_unique_section_headers()`.
- **`src/mimi/workpack/materialize.py`, `src/mimi/ops/auto_flow.py` (+21/-5), `src/mimi/cli.py`:** Added `materialize_v4_shadow_names()` (`V4_SHADOW_DETERMINISTIC_ORIGIN = "glossary_v4_shadow_deterministic"`) covering `<UnitJP>のシャドウ` and `<UnitJP>のシャドウ(モードN)` across all 17 enemy-name tables, respecting protected `APPROVED`/human/worker-owned rows, divergent non-shadow `REVIEWED` siblings, v4 name constraints, and preserved optional tables; wired into `auto_sync` and `materialize-names`.
- **`src/mimi/audit/boss_coverage.py` [NEW], `src/mimi/audit/__init__.py`, `src/mimi/cli.py`:** Added read-only `mimi audit-boss-coverage [--out-dir PATH] [--json]` emitting `reports/boss_desc_coverage.{json,md}` (exact unique literal coverage, `{0}` expanded key counts, Shadow name backlog, `0_MasterDB/Enemies.txt` vs `Enemy/BossDesc.txt` conflict report, `MobsRegex.txt`/`ShadowRegex.txt` inventory, and `MaxCharactersPerTranslation` 2,000-char ceiling check).

## Edge Cases & Design Notes

1. **Cross-file `0_MasterDB/Skills.txt` vs `0_MasterDB/Skills_Shared.txt`:** Phase 1 non-unit combat metadata tables (`ailment_data`, `param_type`, `spskill_label_data`, etc.) target `file_stem: "Skills"` rather than `Skills_Shared` so `Skills_Shared.txt` keeps its strict 3-section layout (`skill_data.name`, `skill_data.description`, `Skill Effects (Whole-Popup Regex)`).
2. **`GlobalMasterData` + `materialize_v4_shadow_names` interaction:** In `auto_sync`, `materialize_v4_shadow_names()` runs before `import_global_masterdb()`. Both share `REVIEWED` status and Glossary v4 alignment, and `materialize_v4_shadow_names` skips divergent non-shadow `REVIEWED` siblings to avoid `ExportConflictError`. Verify exact counts on disposable live 380-table run (expected `enemy_parameter` ~5,540 Global PK hits, `tower_enemy_parameter` ~2,211, Shadow materialization ~358–371 names).
3. **`skill_data` `{0}` live check confirmed:** All 38 `{0}` rows in live `master_cdb_derived.db` (17 unique description templates) bind exclusively to `main_skill_1..4` with 0 unmapped rows and 0 playable-unit owners.
4. **Syntax note:** `py -3.12 -m py_compile` ran cleanly across all 18 Python files; `config/extraction_schema.json` parsed with `schema_version=3, tables=77`.

## Verification Run (Hard Stop)

- `py -3.12 -m py_compile` on all 18 modified/new Python files: **PASS (exit 0)**.
- `config/extraction_schema.json` parse check (`schema_version=3, tables=77`): **PASS**.
- **Unverified:** Unit/regression tests, `pytest`, `ruff`, disposable live 380-table sync + Global MasterDB alias import + Shadow materialization + staged `Enemies.txt` export + `mimi audit-boss-coverage` were NOT run (left to Chores Agent per hard stop).

---

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: src/mimi/extract/{readonly,text_utils,relations,extractor,global_masterdb}.py, src/mimi/db/readonly_snapshot.py, src/mimi/config.py, config/extraction_schema.json (v3, 77 tables), src/mimi/glossary/contexts.py (115 pairs), src/mimi/skill/{provenance,__init__}.py, src/mimi/workpack/{splitter,materialize}.py, src/mimi/xuat/{ownership,exporter}.py, src/mimi/ops/auto_flow.py, src/mimi/audit/{boss_coverage,__init__}.py, src/mimi/cli.py
- Test Focus:
  1. Disposable live 380-table sync (D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db + GlobalMasterData\20230330\redive_en_mask.db + C:\[Gacha]\PriconneRe-TL\docs\glossary): verify schema_version=3 / adapter_schema_version=3 extraction, preserved_optional_tables=[], enemy_parameter.name_jp -> name (~5,540 PK hits), tower_enemy_parameter (~2,211), Shadow materialization (~358-371), staged 0_MasterDB/Enemies.txt with expanded 【スキル１】..【スキル４】 literals (0 raw {0} leaks, 0 duplicate headers), and mimi audit-boss-coverage output.
  2. New unit tests: tests/test_kyouka_v3_provenance_and_pks.py (v3 provenance, hash mismatch/corrupt fail-closed, absent-sidecar fallback, optional-skip PRESERVE_LAST_KNOWN + entry_unit_links preservation + true row deletion, splitter/materialize with older last_snapshot_id, composite PK secret_dungeon_enemy_info & string PK srt_action full round-trip, global_column aliasing, EXPLICIT_FIELD_CONTEXTS 100% parity with extraction_schema.json, BOSS_DESC_NEWLINE_PROTECTED_FIELDS invariant) and tests/test_boss_desc_alignment.py (enemy-only skill_data -> Enemies.txt vs Skills_Shared.txt vs Units/, {0} expansion & unmapped fallback warning, materialize_v4_shadow_names plain+mode+protected/divergent guards, audit-boss-coverage JSON/MD + 2,000-char ceiling).
- Remaining Chores: author PR 1 test suites, run disposable live 380-table sync & audit-boss-coverage first, run full pytest & ruff check src tests (updating test_skill_constant_folding.py only if needed for v3), commit/push PR 1 branch.
```
