# Kyouka Option A Wave 2 Implementation Handoff

Date: 2026-12-24
Worktree: `D:\Temp\kyouka-option-a-wave2`
Branch: `feat/master-adapter-option-a-wave2` (based on `origin/main` @ `f48422a5293bd538853d6dabf06f846db58ac812`, `v1.0.134`)
Target Release: `v1.0.135` (version/doc bump deferred to Chores Agent)

## Summary

Expanded `MASTER_ADAPTER_ANCHOR_SPECS` from **352** to **380** tables (**+28** verified Wave 2 special-case tables; **5** genuinely indistinguishable tables quarantined). Every JP-bearing table in the pinned reference `master.db` (`63e814c8...`, 998 total tables -> 385 JP-bearing tables) is now accounted for: 380 resolved with 100% projected parity across both twins in `0003.cdb` (`cbdde085...`) and reference `master.db`, and 5 mathematically indistinguishable tables kept quarantined.

All 28 Wave 2 specs use `optional=True, isolate_optional=True, exact_shape=True, require_twins=True`. `ADAPTER_SCHEMA_VERSION` stays `3` (provenance structure unchanged; `adapter_contract_sha256` updates automatically to `f185b6f064bc485a...`). `DEFAULT_ANCHOR_SPECS` (39), `src/cdb_export_anchors.py`, `src/cdb_full_extract.py`, `src/cdb_wave1_data.py`, and the 352 Wave 1 / 51 legacy baseline prefix specs are untouched.

## Changes

- `src/cdb_anchor_specs.py`: Added frozen `StrKeyAnchorDigestPair(key_value: str, sha256: str)` and `TableAnchorSpec.str_column_anchors`; extended `_validate_unique_anchor_specs` to enforce `pk_arity == 1` and strict `str` `key_value` for string-PK anchors.
- `src/cdb_anchor_map.py`: Added typed length-delimited `anchor_digest_str_key` (`b"strkey:v1:{len}:{key}|{text}"`, rejects non-`str` keys with `TypeError`, no integer coercion); added primary and secondary `str_column_anchors` resolution in `_match_table_candidate` and exported `StrKeyAnchorDigestPair` / `anchor_digest_str_key`.
- `src/cdb_master_adapter.py`: Fingerprinted `str_column_anchors` in `compute_adapter_contract_sha256` (when non-empty, preserving existing contract hashes for non-string-PK specs); extended `_copy_projection` exact-shape column/type guards to validate `str_column_anchors` (strict `str` PK) and `value_column_anchors` (`int`/`float`/`str`/`None` non-PK values, rejecting `bool`/`bytes`).
- `src/cdb_wave2_data.py` *(new)*: Compact zero-JP registry containing `WAVE2_ROWS` (26 integer-PK tables), `WAVE2_VALUE_ROWS` (1 value-anchor-disambiguated table: `srt_reward`), and `WAVE2_STR_PK_ROWS` (1 string-PK table: `srt_action`).
- `src/cdb_adapter_anchors.py`: Factored `_exact_text_specs`, added `_wave2_specs()`, and appended it after `_wave1_specs()` in `_build_master_adapter_anchor_specs()` (total 380 specs).
- `src/master_db_translation.py`: Updated `_enemy_parameter_matches` to select `"name"` when present (preserving legacy semantics even if both `name` and `name_jp` exist) and alias `"name_jp" AS "name"` when `"name"` is absent. Verified `src/metadata_catalog.py` already supports `enemy_parameter.name_jp`, `actual_unit_background.unit_name_jp`, `unit_profile_display_override`, and TEXT-PK `_record_key` without changes.
- `tests/test_cdb_anchor_map.py`: Updated registry count assertion (`380`), extended zero-JP source scan to `src/cdb_wave2_data.py`, added `_validate_unique_anchor_specs` string-PK validation checks and `test_string_key_anchor_digest_collision_safety_and_resolution`.
- `tests/test_cdb_master_adapter.py`: Extended zero-JP source scan to `src/cdb_wave2_data.py` and added `test_wave2_string_pk_and_value_anchored_exact_projections`.
- `tests/test_master_db_translation.py`: Added tests covering `enemy_parameter.name_jp` -> `name` fallback aliasing and legacy `name` precedence when both columns exist.

## Admitted vs. Quarantined Breakdown (33-Table Wave 2 Universe)

### Admitted (28 tables — all 100% twin + reference `master.db` projected parity)

| Cohort | Table | Physical Shape (vs. Ref) | Ordered PK | Projected Fields | Rows | Notes |
|---|---|---|---|---|---:|---|
| `READY_DRIFT` | `enemy_parameter` | `(44, 43, 1)` vs `(45, 43, 2)` | `enemy_id` | `name_jp` | 25,576 | 25,576/25,576 parity; `name_jp` aliased as `name` in `master_db_translation.py` (73/261 override joins matched) |
| `READY_DRIFT` | `actual_unit_background` | `(4, 3, 1)` vs `(5, 3, 2)` | `unit_id` | `unit_name_jp` | 340 | Same drift pattern as `enemy_parameter` (340/340 vs 39/340 for `unit_name`) |
| Alt-shape | `acn_quest_data` | `(30, 18, 3)` vs `(29, 18, 2)` | `quest_id` | `name` | 5 | 2-table bucket; 5/5 parity |
| Alt-shape | `apg_attraction_data` | `(3, 1, 2)` vs `(2, 1, 1)` | `attraction_id` | `detail_description` | 4 | 4/4 parity |
| Alt-shape | `bsm_default_machines` | `(15, 14, 1)` vs `(2, 1, 1)` | `machine_id` | `machine_name` | 3 | 3/3 parity |
| Alt-shape | `dungeon_area_data` | `(28, 24, 4)` vs `(23, 19, 4)` | `dungeon_area_id` | `dungeon_name`, `description` | 7 | 2-table bucket; zero overlap with `dungeon_area` `(15, 13, 2)` |
| Alt-shape | `fpc_story_data` | `(12, 11, 1)` vs `(7, 6, 1)` | `sub_story_id` | `title` | 362 | 362/362 parity |
| Alt-shape | `gacha_data` | `(42, 25, 17)` vs `(40, 23, 17)` | `gacha_id` | `gacha_name`, `description`, `pick_up_chara_text`, `description_2`, `tab_name`, `description_sp` | 1,504 | All 6 JP columns individually verified 1,504/1,504; `end_time` (2/1,504 drift) omitted |
| Alt-shape | `invasion_quest_data` | `(11, 8, 3)` vs `(10, 7, 3)` | `quest_id` | `quest_name` | 165 | 165/165 parity |
| Alt-shape | `labyrinth_event_choice` | `(8, 5, 3)` vs `(7, 4, 3)` | `choice_id` | `description`, `unit_comment` | 81 | 81/81 parity on both JP columns |
| Alt-shape | `labyrinth_summon_unit` | `(12, 10, 2)` vs `(6, 4, 2)` | `item_id` | `name`, `description` | 43 | 43/43 parity on both JP columns |
| Alt-shape | `preset_party_inactive_reason` | `(3, 2, 1)` vs `(2, 1, 1)` | `id` | `message` | 6 | 6/6 parity |
| Alt-shape | `seven_event_setting` | `(13, 10, 3)` vs `(12, 9, 3)` | `event_id` | `title` | 22 | 22/22 parity |
| Composite PK | `asm_memory_gauge` | `(7, 6, 1)` | `trigger_score, gauge_id` | `completion_detail` | 24 | Unique PK permutation & 24/24 parity |
| Composite PK | `clan_battle_period` | `(20, 11, 9)` | `period, clan_battle_id` | `period_detail`, `period_detail_s` | 106 | Unique PK permutation & 106/106 parity |
| Composite PK | `dear_chara` | `(11, 10, 1)` | `chara_index, event_id` | `chara_name` | 80 | Unique PK permutation & 80/80 parity |
| Composite PK | `secret_dungeon_enemy_info` | `(3, 2, 1)` | `floor_num, dungeon_area_id` | `enemy_name` | 85 | Unique PK permutation & 85/85 parity |
| Composite PK | `seven_contents_condition` | `(6, 5, 1)` | `contents_type, event_id` | `contents_name` | 11 | Unique PK permutation & 11/11 parity |
| Composite PK | `unit_profile_display_override` | `(5, 3, 2)` | `unknown_1, unit_id` | `unknown_3`, `unknown_4` | 32 | Unique PK permutation & 32/32 parity |
| Re-evaluated | `training_quest_data` | `(38, 29, 9)` | `quest_id` | `quest_name` | 40 | Wave 1 auto-deferred; unique in 2-table bucket `(38, 29, 9)` (no `skip_monster_data` collision) |
| Re-evaluated | `zodiac_area_setting` | `(10, 5, 5)` | `area_id` | `chapter_name` | 1 | Wave 1 auto-deferred; `chapter_name` unique across `(10, 5, 5)`; `area_name`/`area_display_name` identical on sole row & omitted |
| Disambiguated | `season_pack_overwrite` | `(7, 3, 4)` | `season_pack_id` | `name` | 1 | Unique in `(7, 3, 4)` bucket (separated from `season_pack` `(16, 14, 2)`) |
| Disambiguated | `unique_equipment_enhance_rate` | `(21, 2, 2)` | `equipment_id` | `equipment_name`, `description` | 150 | Unique in `(21, 2, 2)` bucket (separated from `unique_equipment_data` `(27, 7, 3)`) |
| Disambiguated | `shiori_unlock_unit_condition` | `(7, 4, 3)` | `id` | `description_1`, `description_2`, `top_description` | 40 | Disambiguated from 88-row `hatsune_unlock_unit_condition` in same bucket via unique key `id=23` |
| Disambiguated | `talent_skill_title` | `(2, 1, 1)` | `title_id` | `title_text` | 22 | Disambiguated from `team_skill_title` via differing keys `100`, `101` |
| Disambiguated | `team_skill_title` | `(2, 1, 1)` | `title_id` | `title_text` | 25 | Disambiguated from `talent_skill_title` via unique key `50` + differing keys `100`, `101` |
| Value-anchored | `srt_reward` | `(18, 17, 1)` | `id` | `reward_id_1`, `mission_detail` | 1 | Disambiguated from 15-row `sjr_reward` (same shape & identical `mission_detail` at `id=15`) via primary `value_column_anchors` `reward_id_1=11001039` |
| `NON_INTEGER_PK` | `srt_action` | `(8, 1, 7)` | `action_name` (`TEXT`) | `talk_text` | 41 | Typed length-delimited `str_column_anchors`; 2-table bucket; 41/41 parity |

### Still Quarantined (5 tables — genuinely indistinguishable on this snapshot)

1. `labyrinth_relic_mark_series` (`(4, 1, 3)`, 5 rows) — 4 physical tables match 100% identically with `invasion_relic_mark_series`.
2. `invasion_relic_mark_series` (`(4, 1, 3)`, 5 rows) — exact twin of `labyrinth_relic_mark_series`.
3. `hunt_challenge_data` (`(4, 3, 1)`, 96 rows) — all 4 physical tables share identical canonical row multiset hash (`de2b4deb422b3879`) across all 96 rows and all 4 columns with `zodiac_challenge_data`.
4. `zodiac_challenge_data` (`(4, 3, 1)`, 96 rows) — exact twin of `hunt_challenge_data`.
5. `talent_quest_area_data` (`(6, 2, 4)`, 5 rows) — Wave 1 auto-deferred; both JP columns (`area_name` and `area_display_name`) have identical values on all 5 rows, so neither physical column can be uniquely attributed without risking silent column swaps on future drift.

## Verification Status

- **Completed:**
  - `python -m py_compile` on all 9 modified/added `.py` files: PASS.
  - Import & registry sanity (`len(MASTER_ADAPTER_ANCHOR_SPECS) == 380`, `len(DEFAULT_ANCHOR_SPECS) == 39`, `ADAPTER_SCHEMA_VERSION == 3`, `adapter_contract_sha256 == f185b6f064bc485a...`): PASS.
  - Zero-JP diff + `src/cdb_wave2_data.py` scan and `git diff --check`: PASS.
  - Disposable real-data check against read-only `0003.cdb` (`cbdde085...`) + reference `master.db` (`63e814c8...`): `380/380` tables resolved (`optional_missing_tables=[]`, `optional_table_issues={}`) in `3.791s` (decoded SQLite input), 28/28 Wave 2 tables 100% row-for-row / PK-order equal to `master.db`, `Monster descriptions` matched 73/261 `enemy_comment_override` rows via `enemy_parameter.name_jp` -> `name` alias.
- **Unverified / Deferred to Chores Agent:** Full unittest suites, cold `0003.cdb` end-to-end rebuild benchmark & 51/352 baseline parity comparison, cache invalidation smoke (`v1.0.134/352 -> v1.0.135/380`), Ruff check, version/doc sync (`1.0.135`), commit, and branch push.

## Test Focus

- Typed string-PK anchor digest collision safety (`("a|b", "c") != ("a", "b|c")`), integer-rejection (`TypeError`), non-coercion against `anchor_digest`, and `_copy_projection` savepoint rollback on bad string-PK types.
- `srt_reward` value-column primary anchor disambiguation vs `sjr_reward` decoy + exact-shape value-column type guard.
- `enemy_parameter.name_jp` fallback aliasing when `name` is absent vs legacy `name` precedence when both exist.
- 51-table legacy baseline & 352-table Wave 1 parity unchanged; 380/380 cold `0003.cdb` rebuild; contract-hash cache invalidation from `v1.0.134` (352 tables) to `v1.0.135` (380 tables).

## Remaining Chores

- Run focused unittest suites (`test_cdb_anchor_map`, `test_cdb_master_adapter`, `test_db_updater`, `test_delta_update`, `test_master_db_translation`, `test_metadata_catalog`) and full discovery (`py -3.12 -m unittest discover -s tests` with `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`).
- Run cold real-input `D:\CDN\a\masterdata_master_0003.cdb` (`cbdde085...`) rebuild benchmark (`380/380`, `optional_missing_tables=[]`, `optional_table_issues={}`), 51/51 & 352/352 baseline parity check, warm reuse check, `v1.0.134 -> v1.0.135` cache invalidation smoke, and before/after SHA-256 verification.
- Run `py -3.12 -m compileall -q src tests`, `ruff check` (0 added findings vs baseline), `git diff --check`, and full zero-JP scan.
- Bump version to `1.0.135` in `src/__init__.py`, `README.md`, `LEDGER.md`, and update `docs/ledger/MASTER_DB.md` / `IMPLEMENTATION_STATUS.md`.
- Commit and push `feat/master-adapter-option-a-wave2`, then hand off to Lead Web AI for PR & hosted Windows/Ubuntu CI.

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: src/cdb_anchor_specs.py, src/cdb_anchor_map.py, src/cdb_master_adapter.py, src/cdb_wave2_data.py, src/cdb_adapter_anchors.py, src/master_db_translation.py, tests/test_cdb_anchor_map.py, tests/test_cdb_master_adapter.py, tests/test_master_db_translation.py
- Test Focus: typed string-PK anchors & savepoint isolation, value-anchored exact-shape projections (srt_reward), enemy_parameter.name_jp legacy fallback alias, 380/380 real 0003.cdb parity & v1.0.134->v1.0.135 contract cache invalidation
- Remaining Chores: focused + full unittest suites, cold 0003.cdb benchmark + 51/352 baseline parity, Ruff & compileall, 1.0.135 version/doc sync, commit & push feat/master-adapter-option-a-wave2
```
