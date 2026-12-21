# Mimi 51-Table MasterDB Expansion — Core Implementation Handoff

- **Date:** 2026-12-21
- **Repository:** `ImaterialC/Leave-it-to-Mimi` (`main` @ `046058ea0022c9a11ff38319e43212657977f2d5`, uncommitted local edits ready for Chores Agent)
- **Source Contract:** `ImaterialC/Kyouka-Asset-Explorer-Beta` v1.0.133 (`4081ece72e758370e8eae8b380acaa377563bdbb`) — live `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (`truth_version=10071810`, `adapter_schema_version=2`, `table_count=51`)
- **Invariants Preserved:** Python 3.12 stdlib-only, `SCHEMA_VERSION = "2"`, `config/default_config.json` untouched (`glossary_profile = "v2"`, `ops.pilot_verified_modes = []`, `ops.agent_jobs_dir = null`), all untracked local files untouched.

---

## Empirical Findings from Live 51-Table `master_cdb_derived.db`

### 1. Audit of Existing 34 Tables (Omitted TEXT Columns)
All 6 omitted `TEXT`-typed columns across the original 34 tables were audited and **deliberately excluded** (0 columns added to the 34 existing tables):
- `ex_equipment_category.category_base`: 19 rows, 3 distinct ASCII tokens (`red`, `blue`, `yellow`) — internal UI color/tier metadata, 0 JP.
- `ex_equipment_category.outline`: 19 rows, 3 distinct hex colors (`#D23232`, `#476FD8`, `#E5681E`) — internal UI outline color, 0 JP.
- `unit_data.kana`: 465 rows, 152 distinct hiragana readings — internal phonetic sort key (already kept in `context_columns`), not UI display text.
- `unit_profile.birth_day` (358), `unit_profile.birth_month` (358), `unit_profile.height` (362): pure ASCII digits / `-` / `?` / `???` (0 JP, 0 fullwidth).

### 2. Newly Exposed 17 Optional Tables (`required: false`)

| Table | PK | Rows | Added Field(s) | Distinct | Literal `\n` Rows | Placeholders | Routing (`0_MasterDB/`) | v3 Context |
|---|---|---:|---|---:|---:|---|---|---|
| `talent` | `talent_id` | 5 | `talent_name` | 5 | 0 | — | `Talent.txt` | `ui` |
| `unit_role_type` | `unit_role_id` | 8 | `unit_role_name` | 8 | 0 | — | `Talent.txt` | `ui` |
| `unit_role_mastery_slot_data` | `slot_level, mastery_id` | 320 | `name` | 320 | 0 | — | `Talent.txt` (grouped by `mastery_id`, 32 × 10 levels) | `ui` |
| `talent_quest_data` | `quest_id` | 500 | `quest_name` | 500 | 0 | — | `Talent.txt` | `ui` |
| `talent_quest_battle_effect` | `id` | 3,487 | `effect_name`, `description` | 47 / 95 | 0 / **205** | — | `Talent.txt` (shared w/ Abyss/Skills → `Z_Shared.txt`) | `ui` / `ui` |
| `knight_mission_data` | `mission_id` | 267 | `description` | 257 | 0 | — | `Talent.txt` | `ui` |
| `talent_quest_enemy_parameter` | `enemy_id` | 2,568 | `name` | 306 | 0 | — | `Enemies.txt` (`table_order=30`) | `unit_name` |
| `abyss_schedule` | `abyss_id` | 30 | `title` | 5 | 0 | — | `Abyss.txt` | `ui` |
| `abyss_quest_data` | `quest_id` | 90 | `quest_name` | 1 | 0 | — | `Abyss.txt` | `ui` |
| `abyss_battle_effect` | `id` | 3,063 | `effect_name`, `description` | 13 / 25 | 0 / **452** | — | `Abyss.txt` (shared w/ Talent/Skills → `Z_Shared.txt`) | `ui` / `ui` |
| `tdf_battle_effect` | `id` | 614 | `effect_name`, `description` | 50 / 152 | 0 / **16** | — | `Abyss.txt` (shared w/ Talent/Skills → `Z_Shared.txt`) | `ui` / `ui` |
| `abyss_enemy_parameter` | `enemy_id` | 1,462 | `name` | 193 | 0 | — | `Enemies.txt` (`table_order=40`) | `unit_name` |
| `caravan_buddy` | `buddy_id` | 96 | `name`, `description`, `effect_description1`, `effect_description2` | 96 / 20 / 7 / 1 | 0 / **33** / **50** / **14** | `{0}`, `{1}` | `Caravan.txt` (`name` → `Z_Shared.txt`) | `unit_name` / `ui`×3 |
| `caravan_buff_disp` | `id` | 156 | `description` | 53 | **21** | — | `Caravan.txt` | `ui` |
| `caravan_treasure` | `id` | 24 | `name`, `new_line_name`, `description` | 24 / 24 / 5 | 0 / **3** / 0 | — | `Caravan.txt` | `ui`×3 |
| `caravan_event_effect` | `event_id` | 11 | `description` | 9 | 0 | — | `Caravan.txt` | `ui` |
| `caravan_rival_bonus` | `id` | 36 (12 non-empty) | `label_text` | 1 (`ワカナの施し`) | 0 | — | `Caravan.txt` | `ui` |

- **Zero rich-text tags, zero `=` characters, zero real `\n` bytes, and zero non-JP ASCII values** were found across all 25 new text fields.
- **Literal `\n` decoding** (`decode_literal_newline: true`) was enabled on every field containing literal `\n` (`talent_quest_battle_effect.description`, `abyss_battle_effect.description`, `tdf_battle_effect.description`, `caravan_buddy.{description,effect_description1,effect_description2}`, `caravan_buff_disp.description`, `caravan_treasure.{new_line_name,description}`).
- **`caravan_buddy` character-name & relation findings:**
  - All 96/96 `caravan_buddy.unit_id` rows directly match playable `unit_data`/`unit_profile` units, and all 96/96 `caravan_buddy.name` values match `unit_data.unit_name` verbatim.
  - All 96/96 `caravan_buddy.name` values already overlap `emblem_data.emblem_name` or `*_navi_comment.character_name` (so keeping `caravan_buddy` catalog-scoped causes **0 churn** on `Units/*.txt`, while automatically sharing keys in `Z_Shared.txt` and inheriting v3 `key_collapsed_sha` reserved-name / manual-review enforcement).
  - 9 strings overlap between `caravan_buddy.description` and `caravan_buff_disp.description`, so catalog routing keeps them cleanly inside `Caravan.txt`.

### 3. `provenance.py` & `global_masterdb.py` Audit
- **`src/mimi/skill/provenance.py`:** Zero hardcoded 34-table assumptions; inspects only `skill_data`, `skill_action`, `unit_skill_data`, and `unit_skill_data_rf` by name. Verified read-only via `validate_skill_derived_db()` against the live 51-table DB → passed with `warnings=[]`. No edit required.
- **`src/mimi/extract/global_masterdb.py`:** `_load_source_table_map()` skips absent tables cleanly (`tname not in present_tables`) and handles composite PKs via `format_record_key()`. Inspected `GlobalMasterData/20230330/redive_en_mask.db` and `20230220/redive_jp_mask10025900_CB36.db` — 0 of the 17 new tables exist in those 2023 Global snapshots, while shared enemy names (`talent_quest_enemy_parameter.name`, `abyss_enemy_parameter.name`) cleanly benefit from `propagate_shared_keys`. Added `caravan_buddy.name` to `DEFAULT_GLOBAL_EXCLUDE_FIELDS` in `src/mimi/config.py`.

---

## Naming / Routing Trade-Offs Flagged

1. **`talent_quest_enemy_parameter` & `abyss_enemy_parameter` → `Enemies.txt` (chosen) vs `Talent.txt` / `Abyss.txt`:**
   - 278/306 (91%) Talent Quest enemy names and 133/193 (69%) Abyss enemy names already exist in `unit_enemy_data.unit_name` (`Enemies.txt`), and 141 overlap between Talent and Abyss. Routing them to `Enemies.txt` (`table_order` 30 & 40) avoids evicting 278+ existing enemies out of `Enemies.txt` into `Z_Shared.txt` and keeps v3 context consistent (`unit_name`).
2. **`knight_mission_data` → `Talent.txt` (chosen) vs `Missions.txt`:**
   - 0 string overlap with `daily_mission_data`; grouped into `Talent.txt` (`table_order=60`) to mirror Kyouka's `talent_knight` category while keeping `Missions.txt` untouched. Trivially movable to `Missions.txt` (`table_order=20`) if preferred.
3. **`caravan_buddy` catalog routing (`Caravan.txt`, `owner_scope="GLOBAL"`, `entry_unit_links` populated) vs `UNIT_CONSOLIDATED_TABLES`:**
   - `description` (96→20 distinct), `effect_description1` (51→7 distinct), and `effect_description2` (14→1 distinct) are shared Caravan gameplay strings (9 overlapping `caravan_buff_disp`). Catalog routing keeps Caravan strings in `Caravan.txt` and unit links in `entry_unit_links` (same pattern as `caravan_navi_comment`), with 0 `Units/*.txt` churn.
4. **Gate 6 dialogue check on non-dialogue Caravan tables (`src/mimi/workpack/validator.py`):**
   - Added `_NON_DIALOGUE_CARAVAN_TABLES` so UI descriptions (`caravan_dish`, `caravan_buddy`, `caravan_buff_disp`, `caravan_treasure`, `caravan_event_effect`, `caravan_rival_bonus`) are checked as UI text instead of triggering 65-char dialogue warnings, while `caravan_navi_comment.description` retains dialogue checks.

---

## Quick Verification Run (Coding Phase Only)
- `py -3.12 -m py_compile` on all 5 changed `.py` files: **PASS**
- `config/extraction_schema.json` JSON parse + 51-table DB column/PK parity + 87-field `EXPLICIT_FIELD_CONTEXTS` 1:1 parity + `SCHEMA_VERSION == "2"`: **PASS**
- Read-only `validate_skill_derived_db()` against live 51-table `master_cdb_derived.db`: **PASS**
- **Unverified (left for Chores Agent):** Full `pytest` suite, new regression tests for the 17 optional tables / composite PK / backward-compat 34-table DB skip / `caravan_buddy` links & exclusions / `import-global` / live extract + dry-run export smoke test, and `ruff` lint.

---

## [HANDOFF: READY FOR TESTING & CHORES]

- **Changes:**
  - `config/extraction_schema.json` — Added all 17 optional (`required: false`) Kyouka v1.0.133 tables (25 new fields; 51 tables / 87 fields total), composite PK `["slot_level", "mastery_id"]` grouped by `mastery_id` for `unit_role_mastery_slot_data`, `owner_column: "unit_id"` for `caravan_buddy`, and verified `decode_literal_newline` flags.
  - `src/mimi/extract/relations.py` — Added `caravan_buddy` unit relation resolution in `RelationGraph.resolve_entry_owners()` (records `buddy_<rel>` link in `entry_unit_links`, keeps catalog `GLOBAL` scope).
  - `src/mimi/extract/glossary_v3_matcher.py` — Expanded `EXPLICIT_FIELD_CONTEXTS` from 62 to 87 entries (100% schema coverage: `10 unit_name + 13 profile + 5 dialogue + 59 ui`).
  - `src/mimi/config.py` — Added `"caravan_buddy.name"` to `DEFAULT_GLOBAL_EXCLUDE_FIELDS`.
  - `src/mimi/workpack/validator.py` — Added `_NON_DIALOGUE_CARAVAN_TABLES` exclusion in Gate 6 so Caravan UI item/buff/buddy descriptions are not penalized by 65-char dialogue rules while preserving `caravan_navi_comment` dialogue checks.
  - `tests/test_glossary_v3_matcher.py` — Minimal 2-line update of pinned `62` → `87` count in `test_explicit_field_contexts_covers_100_percent_of_extraction_schema`.
- **Test Focus:**
  - Full existing `pytest` suite passes cleanly (including backward compatibility on synthetic / 34-table DBs with all 17 new tables absent).
  - Regression tests covering:
    1. Extraction of all 17 new tables (including composite PK `unit_role_mastery_slot_data` `record_key` & `record_group_key`, literal `\n` decoding, `{0}`/`{1}` placeholder extraction on `caravan_buddy`).
    2. Graceful skip of missing optional tables during both `extract_derived_db` and `import_global_masterdb` (34-table DB & Global 2023 DB).
    3. `caravan_buddy` `entry_unit_links` resolution (`buddy_direct`, missing `unit_id` safety), `DEFAULT_GLOBAL_EXCLUDE_FIELDS` blocking `caravan_buddy.name`, and v3 `key_collapsed_sha` name protection.
    4. `0_MasterDB/` routing (`Talent.txt`, `Abyss.txt`, `Caravan.txt`, `Enemies.txt`, and `Z_Shared.txt` for cross-category overlaps) + Gate 6 non-dialogue Caravan validation.
    5. Live read-only extract + `import-global --dry-run` + `export --dry-run` + `mimi skill` provenance smoke test against `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` into a temp workspace DB (never touching live workspace/TL files).
- **Remaining Chores:**
  - Author the regression tests above, run full `pytest` and `ruff check`, verify live smoke test against the 51-table DB, update any source-project docs if desired, and commit/open PR on `ImaterialC/Leave-it-to-Mimi`.
