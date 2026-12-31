# T1 | Global metadata census

| VERIFIED - audit metadata | Value |
| --- | --- |
| Timestamp | 2026-12-13T23:11:24+07:00 (Bangkok) |
| Agent / model | Codex / GPT-6 |
| Scope | Phase 1 T1 research only, Issue #11 context, no T1 PR |
| Mimi branch | `main` |
| Mimi base SHA | `7393a2f8099c5e0ff36628ba15a94ae41280c68f` |
| Mimi exact head SHA | `7393a2f8099c5e0ff36628ba15a94ae41280c68f` (unchanged) |
| CI on Mimi head | Push run `49050096154` SUCCESS, Validate (ubuntu-latest) and Validate (windows-latest) both SUCCESS. Private data measurements were verified locally. |
| Explorer head | `feat/explorer-ux-stage3-1.0.115` at `8f4fdce8da260341c0b401a6a17a7ca6e6bf257c`, same commit as local `main` |
| Reference delivery base | `main` at `378ea093093230fc41ad6a621a96723207be3968` |
| Verification | 3/3 source hashes stable, 2/2 isolated DBs integrity OK, 34/34 named-key sets equal, 76,954/76,954 projected IDs and raw/decoded pairs agree |
| Evidence boundary | VERIFIED covers measured data, code or manifest contents. HYPOTHESIS covers proposed rules. UNRESOLVED marks missing evidence. Labels apply to the entire paragraph, table or named section until superseded. |

## VERIFIED | Snapshot identity

**One master snapshot, two locations.** Both main files have exactly the same bytes by SHA-256. There are zero schema differences between them. M below represents both base images. D is a distinct, narrower database. The [crosswalk proposal](2026-12-13_report_t1-identity-crosswalk-proposal.md) separates record identity from ownership and text selection.

| Source | Bytes | SHA-256 before and after | Sidecars observed before and after |
| --- | --- | --- | --- |
| R `D:\Kyouka-Reference\sample\master.db` | 52,756,480 | `63e814c87a842bfd940687f965fc962f0a018e867113c8a410978d039f3c288e` | None in checkout |
| B `D:\Kyouka-Asset-Explorer-Beta\master.db` | 52,756,480 | `63e814c87a842bfd940687f965fc962f0a018e867113c8a410978d039f3c288e` | WAL 0 bytes, SHM 32,768 bytes |
| D `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` | 8,785,920 | `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c` | None |

**VERIFIED** The Reference checkout was on `codex/pr12-final-report` at `d8b372e9845b88b03128e135be9f46b809031097`. Both sidecars were already deleted in the working tree. Reference `main` tracks both, including the empty WAL blob. The local R file matches the `main` Git blob `14b74cae250fbfb15455156f772e752c051943a6`. B sidecar SHA-256 values stayed `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (WAL) and `fd4c9fda9cd3f9ae7c962b0ddf37232294d55580e1aa165aa06129b8549389eb` (SHM). No rollback journals were present.

**VERIFIED** Only ordinary byte reads touched the sources. Preflight rejected reparse components, checked presence and regular-file status and recorded sizes, mtimes and hashes. Only R and D were copied to new isolated files outside the repositories. B was never opened by SQLite. Its base schema follows from the identical file hash. All source files and sidecar states were rechecked after copying and analysis. No sidecar was removed, replayed or checkpointed. No source bundle contents were committed.

**VERIFIED** Python 3.12.10 / SQLite 3.49.1, bytecode writes disabled. Mimi `open_master_readonly` on the two verified copies used `mode=ro&immutable=1`, `query_only=ON`, sidecar refusal and post-close checks. The survey used `trusted_schema=OFF` and a bounded 500,000,000 instruction budget per research connection. Both returned `ok` for `integrity_check` and zero rows from `foreign_key_check`. Neither schema declares any foreign key parts. Join coverage below is empirical.

**VERIFIED** Explorer's matching `.meta.json` files both report version `10071800`. B reports Robo Ninon. D reports official CDB. `cdb_master_provenance.json` binds the D hash, version, builder `1.0.112`, 34 resolved tables and zero warnings. Its decryption outcome is `partial`. The D manifest reports authenticated AES-GCM and RSA signature verification skipped by configuration.

**UNRESOLVED** No evidence here authenticates an official Global localization, identifies the translator, proves continuous writer inactivity, or establishes a second release for longitudinal testing. An empty WAL contains no frames at the measured instants. This does not establish the safety of ignoring future sidecars.

## VERIFIED | Physical scope and contract

| Metric | M | D |
| --- | ---: | ---: |
| SQLite tables including internal | 1,000 | 34 |
| Application tables / views / indexes (all indexes) | 998 / 0 / 672 | 34 / 0 / 2 |
| Application rows | 513,479 | 78,516 |
| Application columns | 11,063 | 191 |
| Declared TEXT columns / nonblank string cells | 1,526 / 724,070 | 68 / 77,419 |
| Tables in contract / rows / columns | 34 / 78,516 / 682 | 34 / 78,516 / 191 |
| Declared TEXT columns within those tables | 113 | 68 |
| Configured fields / emitted entries | 67 / 76,954 | 67 / 76,954 |

M also has `sqlite_stat1` (1,148 rows) and `sqlite_stat4` (10,044). These are the only tables with no declared PK. The [schema and counts file](2026-12-13_report_t1-schema-counts.json) lists every object in the table/view census, columns in physical order, declared types, ordered PKs, row counts and counts of nonblank TEXT cells. Nonblank means Mimi's `is_extractable_text`. These counts include timestamps and other metadata.

Mimi `src/mimi/masterio/schema_probe.py` fingerprints application tables with ordered column name, declared type, NOT NULL flag and PK ordinal. M `c9c32273aa4e8046b0fc61f451102d87a779d37fa072eddb579f565e1cea4b1c`, D `23a48972bd96d5563a260be3424c5268f934895ea3ecdf492e43b24fab26f090`. The current `config/adapters_derived_v1.json` has 7 required and 27 optional tables. D passes with no warnings. M fails `SCHEMA_ANCHOR_MISMATCH` with two PK order mismatches, one required and one optional, zero missing required tables and zero required-column failures. The census tested M independently. No check was bypassed for ingest.

All 191 D columns exist in M under the same table and name with matching declared type. There are 491 M-only columns in those 34 tables. Of the shared columns, 187 have `notnull=1` only in M and four have `0` in both. This is the PRAGMA flag, independent of PK semantics. Only `enemy_comment_override` and `unit_skill_data_rf` have identical column sets. The latter has a different physical order. All 38 contract PK components are declared INTEGER in both.

## VERIFIED | Names, forms and domains

| M display field with a parallel `_jp` field | Rows | Nonblank display | ASCII with A-Z or a-z | Different from paired field |
| --- | ---: | ---: | ---: | ---: |
| unit_data.unit_name | 465 | 465 | 422 | 422 |
| unit_profile.unit_name | 362 | 362 | 358 | 358 |
| actual_unit_background.unit_name | 340 | 340 | 283 | 301 |
| enemy_parameter.name | 25,576 | 25,576 | 6,815 | 6,815 |
| skill_data.name | 8,192 | 2,886 | 1,813 | 1,887 |
| skill_data.description | 8,192 | 2,935 | 2,028 | 2,019 |

**VERIFIED** These are all six `_jp` columns. An application column-name search found no `_en` or `_eng` suffix or `english`, `global`, `costume`, `variant`, `alias` or `bond` substring. The ASCII test measures script only. For `unit_data`, 422/465 (90.75%) pass, with 361 distinct labels among them. The two alias spellings raised for T1 occur in 10 versus 0 unit display rows and 7 versus 0 profile display rows (case-insensitive substring, community spelling first). Across 361 exact profile joins, four display pairs differ and four JP pairs differ.

**VERIFIED** `unit_data.unit_id` identifies 465 forms. The `<label> (<suffix>)` pattern occurs in 250 ASCII labels. `original_unit_id` is zero for 454 rows. The remaining 11 link to five existing units and none of those 11 have that pattern. `prefab_id` has 457 distinct values. `is_limited` is 1 on 250 rows and `is_collab` on 17. `unit_conversion` has one row joining both ends. `chara_identity` links 367 units, with 128 primary `chara_type` values, 92 shared across forms, five positive second slots and one positive third slot. Of 250 suffixed labels, 231 join this table. `unit_role_data` links all 382 rows to units and eight possible `unit_role_type` rows. `unit_talent` links 382/382 to units.

**HYPOTHESIS** Use `chara_identity` as a candidate grouping relation with ordinal roles. Keep form, type, prefab, conversion and original IDs separate. Treat suffixes as display hints. No single measured column justifies a universal costume or base-character rule.

## VERIFIED | Joins and classification evidence

All direct unit tests use equality to `unit_data.unit_id`. Counts are source rows with an existing destination unless stated otherwise.

| Path | Hits / tested | Domain evidence and boundaries |
| --- | ---: | --- |
| unit_profile.unit_id | 361 / 362 | One orphan holds 13 eligible fields. Display overrides cover 32 rows on four units. |
| unit_background.unit_id | 356 / 356 | bg_id and unit_name coexist with face_type and position in M. |
| unit_comments.unit_id | 2,150 / 4,659 | 784 distinct source IDs. use_type 1/2 counts 3,935/724. all_comments_flag always 0. Of 88 positive target_unit_id values, 72 join. |
| room_unit_comments.unit_id | 8,332 / 9,373 | 408 distinct source IDs. trigger 1/2/3 counts 2,896/3,711/2,766. time 0/1/2/3 counts 8,158/405/405/405. beloved_step 1/4/8/12 counts 7,621/720/888/144. |
| actual_unit_background.unit_id / mypage_character_movie.skin_id | 0 / 340 and 0 / 272 | The first has 331 IDs ending in 31 and nine in 32. All movie IDs end in 31. |
| navi_comment.character_id / album_voice_list.unit_id | 97 / 107 and 1,591 / 3,182 | navi_comment has 38 where_type values. Both tables are absent from D. |
| love_rankup.unit_id / effect_unit_id | 81 / 81 and 39 / 81 | 12 distinct source units. love_chara has 12 levels. character_love_rankup_text has 42 rows with three serif and voice slots. |
| chara_story_status.story_id -> story_detail.story_id | 1,625 / 1,629 | On all matches chara_id_1 equals story_group_id. 1,624 matches have positive love_level. |
| story_detail.story_group_id -> story_data.story_group_id | 3,051 / 3,051 | 1,677 detail rows have positive love_level. story_data has 453 groups and five story_type values. |
| still.story_id -> story_detail.story_id | 1,906 / 2,905 | 2,479 rows have positive my_page_flag. 1,126 have multiple positive unit slots. Zero of 4,891 positive slots match unit_data directly. |
| unit_rarity / unlock_rarity_6 by unit_id | 2,044 / 2,059 and 1,359 / 1,374 | 79 rarity rows at level 6. |
| unit_unique_equipment.unit_id and equip_id -> unique_equipment_data.equipment_id | 372 / 372 each | 303 distinct units. Keep equip_slot. |
| unit_skill_data.unit_id | 410 / 2,782 | Other 2,372 join unit_enemy_data. The two unit ID sets are disjoint. |

**VERIFIED** Diagnostic integer transforms, evaluated separately from the crosswalk. Replacing the last two digits with `01` finds 4,659/4,659 comment rows, 9,342/9,373 room rows, 340/340 actual backgrounds and 272/272 movies. Comments split into suffixes `01/31/61` with 2,150/2,149/360 rows. All 360 ending in `61` find a rarity-6 row after subtracting 60. Of the `31` rows, 1,997 match an actual background exactly. The remaining 31 room failures involve three IDs already ending in `01`. The transform `chara_id * 100 + 1` joins all 42 rank-up rows and 6,259 positive character slots in `chara_story_status`, where 1,505 rows have multiple slots. D keeps only `chara_id_1` and `still.unit_id_1` from those families.

**HYPOTHESIS** Candidate domains include home comments, room interactions, profile, bond progression, story unlocks, navigation, backgrounds, skills, actions and enemy metadata. Keep `target_unit_id` separate from speaker and keep all character roles. Use exact typed joins first. Record arithmetic candidates for review with their original IDs.

**UNRESOLVED** Actual UI surfaces, `use_type` semantics, suffix meaning, missing owners, room step thresholds and which bond records produce visible strings require producer or runtime evidence. A matching numeric ID alone does not establish the relationship.

## VERIFIED | Skill, action and RF graph

| Structural test | M | D |
| --- | ---: | ---: |
| Skill slots on unit_skill_data including bursts | 36 | 14 |
| Positive slot occurrences / distinct skill IDs | 13,617 / 7,565 | 11,442 / 6,314 |
| Missing referenced skill IDs | 0 | 0 |
| Positive slots on exact unit_data owners | 2,548 | 2,461 |
| action_N and depend_action_N slots | 20 + 20 | 5 + 2 |
| Positive action references / distinct IDs | 30,463 / 24,837 | 23,940 / 21,916 |
| Missing action occurrences across all skills | 28 | 20 |
| Positive action references from graph-owned skills / missing | 11,201 / 0 | 7,485 / 0 |
| RF rows with both skill endpoints / with propagated owners | 72 / 72 | 72 / 68 |

**VERIFIED** Slot counts use positive values across all physical skill and burst columns. Ownership separately uses Mimi's `RelationGraph.from_connection` without changing the profile. M exceeds the configuration's known matching columns by 14 skill slots and 20 action slots. The additional `sp_skill_revolution_1/2` columns are outside the current skill regex families. The first has four positive values, two for unit_data owners. D also omits `action_value_4` through `action_value_7`. The [proposal](2026-12-13_report_t1-identity-crosswalk-proposal.md) measures graph differences in eligible text entries.

**VERIFIED** Join each skill slot to `skill_data.skill_id`, then each positive action or dependency slot to `skill_action.action_id`. `unit_skill_data_rf` links `skill_id` to `rf_skill_id`. There are 72 unique sources and 72 unique destinations, no overlap between the two sets. The `(min_lv,max_lv)` pairs are `(261,-1)` on 60 rows and `(301,-1)` on 12. Mimi propagates owners along RF edges with a visited set. The graph query reads the two skill IDs without the level bounds.

**UNRESOLVED** Runtime precedence, the sentinel meaning of `-1`, out-of-graph action references and exact semantics of extra slot families need independent validation.

## VERIFIED | Text storage

The 67 allowlisted fields span 31 tables. All 129,253 cells per side were returned as strings. Exactly 52,299 were empty and 76,954 were nonblank. The three support tables have no emitted fields. D also includes 465 nonblank `unit_data.kana` values outside the allowlist. The four parallel JP fields in M have the same population masks as the display columns. With those four selected, all emitted raw and decoded values match D exactly.

`src/mimi/extract/db_text.py` unifies CRLF and CR to LF, then changes the two-character sequence backslash + n only if enabled. The policy is on for 30 fields and off for 37. On both sides 20,967 entries contain literal `\n`, 20,417 change on decode and 550 retain it. Two `room_item_detail.item_detail` entries contain physical LF. No physical CR or double-backslash followed by n was observed in emitted fields. Counts below measure cells containing each form. M uses the projected source fields and D their logical counterparts.

| Logical field with a newline form | Decode literal | Nonblank each | Literal each | LF each |
| --- | --- | --- | --- | --- |
| `unit_data.comment` | yes | 361 | 360 | 0 |
| `unit_profile.self_text` | yes | 182 | 168 | 0 |
| `unit_comments.description` | yes | 4,659 | 4,659 | 0 |
| `room_unit_comments.description` | yes | 9,373 | 9,341 | 0 |
| `skill_data.description` | yes | 2,935 | 52 | 0 |
| `skill_action.description` | yes | 8,414 | 8 | 0 |
| `caravan_dish.new_line_name` | yes | 47 | 44 | 0 |
| `caravan_dish.description` | yes | 47 | 47 | 0 |
| `caravan_dish.effect_description` | yes | 47 | 1 | 0 |
| `caravan_navi_comment.description` | yes | 57 | 57 | 0 |
| `dear_story_detail.sub_title` | yes | 591 | 202 | 0 |
| `enemy_comment_override.comment` | yes | 261 | 261 | 0 |
| `equipment_data.description` | yes | 1,485 | 782 | 0 |
| `event_navi_comment.description` | yes | 1,919 | 1,919 | 0 |
| `event_story_detail.title` | no | 710 | 220 | 0 |
| `ex_equipment_data.description` | yes | 300 | 300 | 0 |
| `quest_area_data.area_display_name` | no | 187 | 100 | 0 |
| `room_item_detail.item_detail` | yes | 620 | 0 | 2 |
| `seven_navi_comment.description` | yes | 87 | 87 | 0 |
| `seven_story_data.title` | no | 355 | 229 | 0 |
| `story_detail.title` | no | 2,790 | 1 | 0 |
| `story_detail.sub_title` | yes | 3,050 | 1 | 0 |
| `unique_equipment_data.description` | yes | 372 | 370 | 0 |
| `unit_enemy_data.comment` | yes | 2,185 | 1,758 | 0 |

**UNRESOLVED** Runtime decoding for the 550 retained literals and exact UI budgets require loader or in-game evidence. Storage parity alone cannot validate a change to the codec.

## VERIFIED | Contract inventory

M and D row counts are equal per table. Rq means required, Op optional. PKs show declared ordinal order. Column lists preserve each source's order within its list. I = INTEGER, T = TEXT, R = REAL. D columns plus the M-only list give M's full set. The JSON preserves full physical order for both databases.

| Table | Gate | Rows each | M PK | D PK | D columns also in M | M only |
| --- | --- | --- | --- | --- | --- | --- |
| `unit_data` | Rq | 465 | `unit_id` | `unit_id` | unit_id I, atk_type I, comment T, guild_id I, kana T, motion_type I, move_speed I, prefab_id I, prefab_id_battle I, rarity I, search_area_width I, unit_name T | start_time T, original_unit_id I, se_type I, cutin_2 I, exskill_display I, only_disp_owned I, end_time T, is_limited I, cutin_1 I, cutin2_star6 I, normal_atk_cast_time R, cutin1_star6 I, is_collab I, unit_name_jp T |
| `unit_profile` | Rq | 362 | `unit_id` | `unit_id` | unit_id I, age T, birth_day T, birth_month T, blood_type T, catch_copy T, favorite T, guild T, height T, race T, self_text T, unit_name T, voice T, weight T | guild_id T, voice_id I, unit_name_jp T |
| `unit_comments` | Rq | 4,659 | `id` | `id` | id I, description T, target_unit_id I, unit_id I, use_type I, voice_id I | change_time R, change_face I, change_face_2 I, change_time_2 R, change_face_3 I, face_id_2 I, change_time_3 R, face_id I, all_comments_flag I, face_id_3 I |
| `room_unit_comments` | Rq | 9,373 | `voice_id, time, trigger, unit_id` | `unit_id, trigger, voice_id, time` | unit_id I, trigger I, voice_id I, time I, description T, face_id I, id I | insert_word_type I, beloved_step I |
| `unit_skill_data` | Rq | 2,782 | `unit_id` | `unit_id` | unit_id I, ex_skill_1 I, ex_skill_evolution_1 I, main_skill_1 I, main_skill_2 I, main_skill_3 I, main_skill_4 I, main_skill_evolution_1 I, main_skill_revolution_1 I, sp_skill_1 I, sp_skill_2 I, sp_skill_evolution_1 I, sp_union_burst I, union_burst I, union_burst_evolution I | main_skill_9 I, main_skill_revolution_2 I, main_skill_10 I, main_skill_8 I, ex_skill_evolution_2 I, ex_skill_5 I, sp_skill_revolution_1 I, sp_skill_5 I, ex_skill_evolution_3 I, sp_skill_3 I, main_skill_5 I, sp_skill_evolution_2 I, main_skill_7 I, sp_skill_4 I, ex_skill_2 I, ex_skill_evolution_4 I, main_skill_evolution_2 I, ex_skill_4 I, sp_skill_revolution_2 I, ex_skill_evolution_5 I, main_skill_6 I, ex_skill_3 I |
| `skill_data` | Rq | 8,192 | `skill_id` | `skill_id` | skill_id I, action_1 I, action_2 I, action_3 I, action_4 I, action_5 I, boss_ub_cool_time R, depend_action_1 I, depend_action_2 I, description T, icon_type I, name T, skill_area_width I, skill_cast_time R, skill_type I | action_7 I, action_20 I, action_18 I, depend_action_4 I, action_8 I, depend_action_16 I, depend_action_5 I, depend_action_17 I, action_12 I, depend_action_19 I, depend_action_14 I, depend_action_9 I, depend_action_12 I, action_6 I, depend_action_7 I, action_19 I, depend_action_18 I, action_15 I, depend_action_20 I, depend_action_15 I, depend_action_11 I, action_9 I, action_13 I, depend_action_3 I, action_10 I, action_14 I, depend_action_6 I, depend_action_8 I, action_11 I, action_16 I, depend_action_10 I, action_17 I, depend_action_13 I, name_jp T, description_jp T |
| `skill_action` | Rq | 24,925 | `action_id` | `action_id` | action_id I, action_detail_1 I, action_detail_2 I, action_detail_3 I, action_type I, action_value_1 R, action_value_2 R, action_value_3 R, class_id I, description T, level_up_disp T, target_area I, target_assignment I, target_count I, target_number I, target_range I, target_type I | action_value_4 R, action_value_6 R, action_value_7 R, action_value_5 R |
| `unit_skill_data_rf` | Op | 72 | `id` | `id` | id I, max_lv I, min_lv I, rf_skill_id I, skill_id I | - |
| `caravan_dish` | Op | 47 | `dish_id` | `dish_id` | dish_id I, description T, effect_description T, name T, new_line_name T, sub_effect_description T | effect_times I, sold_price I, prefab_id I, disable_category I, recipe_id I, effect_turn I, sub_effect_value I, sub_effect_type I, effect_value I, category I, effect_type I |
| `caravan_navi_comment` | Op | 57 | `comment_id` | `comment_id` | comment_id I, character_id I, character_name T, description T, voice_id I | face_type I, start_time T, end_time T, change_face_type I, where_type I, pos_x R, season_id I, change_face_time R, pos_y R |
| `chara_story_status` | Op | 1,629 | `story_id` | `story_id` | story_id I, chara_id_1 I, unlock_story_name T | chara_id_5 I, chara_id_4 I, chara_id_3 I, status_rate_3 I, chara_id_8 I, chara_id_10 I, chara_id_17 I, status_type_4 I, chara_id_18 I, chara_id_2 I, status_type_2 I, chara_id_15 I, chara_id_11 I, chara_id_16 I, status_type_1 I, chara_id_12 I, status_rate_5 I, status_type_5 I, status_rate_4 I, status_rate_2 I, chara_id_19 I, chara_id_14 I, chara_id_6 I, chara_id_13 I, chara_id_7 I, chara_id_20 I, status_type_3 I, chara_id_9 I, status_rate_1 I |
| `daily_mission_data` | Op | 164 | `daily_mission_id` | `daily_mission_id` | daily_mission_id I, description T | disp_group I, max_level I, end_time T, system_id I, mission_reward_id I, visible_flag I, condition_value_1 I, category_icon I, min_level I, condition_num I, condition_value_2 I, mission_condition I, title_color_id I, condition_value_3 I, start_time T |
| `dear_story_detail` | Op | 591 | `story_id` | `story_id` | story_id I, story_group_id I, sub_title T, title T | lock_all_text I, reward_value_3 I, reward_value_1 I, visible_type I, requirement_id I, reward_type_1 I, chara_index I, end_time T, love_level I, unlock_quest_id I, condition_event_quest_id I, reward_id_1 I, story_end I, condition_event_boss_id I, reward_id_3 I, reward_id_2 I, start_time T, story_quest_id I, reward_value_2 I, pre_story_id I, reward_type_2 I, reward_type_3 I |
| `emblem_data` | Op | 1,657 | `emblem_id` | `emblem_id` | emblem_id I, emblem_name T | description_mission_id I, end_time T, type I, start_time T, event_emblem I, disp_oder I |
| `enemy_comment_override` | Op | 261 | `enemy_id` | `enemy_id` | enemy_id I, comment T | - |
| `equipment_data` | Op | 1,485 | `equipment_id` | `equipment_id` | equipment_id I, description T, equipment_name T | magic_str R, item_type I, atk R, hp_recovery_rate R, equipment_type I, original_equipment_id I, craft_flg I, magic_def R, life_steal R, accuracy R, equipment_enhance_point I, physical_penetrate R, display_item I, magic_critical R, wave_hp_recovery R, sale_price I, dodge R, equipment_category I, hp R, energy_reduce_rate R, promotion_level I, energy_recovery_rate R, enable_donation I, physical_critical R, magic_penetrate R, def R, wave_energy_recovery R, require_level I |
| `event_navi_comment` | Op | 6,313 | `comment_id` | `comment_id` | comment_id I, character_id I, character_name T, description T, event_id I, voice_id I | end_time T, change_face_time R, change_face_type I, start_time T, where_type I, face_type I, pos_y R, pos_x R |
| `event_story_detail` | Op | 712 | `story_id` | `story_id` | story_id I, story_group_id I, sub_title T, title T | reward_id_1 I, lock_all_text I, unlock_quest_id I, love_level I, start_time T, visible_type I, reward_type_2 I, reward_value_3 I, can_bookmark I, story_quest_id I, reward_value_1 I, reward_type_1 I, requirement_id I, pre_story_id I, end_time T, reward_value_2 I, reward_id_3 I, story_end I, pre_story_id_2 I, reward_type_3 I, reward_id_2 I |
| `ex_equipment_category` | Op | 19 | `category` | `category` | category I, category_base T, category_name T, outline T | recycle_item_id I |
| `ex_equipment_data` | Op | 300 | `ex_equipment_id` | `ex_equipment_id` | ex_equipment_id I, description T, name T | max_magic_def I, default_magic_critical I, default_def I, default_wave_energy_recovery I, passive_skill_id_1 I, passive_skill_id_2 I, max_magic_critical I, max_hp I, max_energy_recovery_rate I, clan_battle_equip_flag I, max_dodge I, equip_type I, default_accuracy I, default_hp_recovery_rate I, max_wave_hp_recovery I, max_accuracy I, default_dodge I, default_physical_penetrate I, max_hp_recovery_rate I, category I, max_rank_flag I, default_life_steal I, rarity I, max_wave_energy_recovery I, default_energy_recovery_rate I, max_magic_penetrate I, default_magic_def I, default_magic_str I, max_magic_str I, restriction_id I, default_wave_hp_recovery I, is_force_protected I, max_life_steal I, talent_id I, max_physical_critical I, default_atk I, default_physical_critical I, max_def I, default_magic_penetrate I, default_hp I, max_energy_reduce_rate I, max_atk I, default_energy_reduce_rate I, passive_skill_power I, max_physical_penetrate I |
| `item_data` | Op | 1,817 | `item_id` | `item_id` | item_id I, description T, item_name T | sell_check_disp I, promotion_level I, item_type I, value I, start_time T, limit_num I, end_time T, gojuon_order I, price I |
| `quest_area_data` | Op | 187 | `area_id` | `area_id` | area_id I, area_display_name T, area_name T | que_id T, sheet_id T, start_time T, map_type I, end_time T |
| `quest_data` | Op | 1,385 | `quest_id` | `quest_id` | quest_id I, quest_name T | wave_group_id_2 I, love I, unit_exp I, end_time T, camera_size_1 R, wave_bgm_que_id_1 T, story_id_waveend_3 I, team_exp I, icon_id I, wave_bgm_que_id_3 T, quest_detail_bg_position I, position_x I, reward_image_1 I, rank_reward_group I, background_3 I, enemy_image_3 I, wave_group_id_1 I, limit_team_level I, wave_bgm_sheet_id_2 T, stamina_start I, reward_image_5 I, clear_reward_group I, wave_bgm_que_id_2 T, daily_limit I, reward_image_4 I, story_id_wavestart_3 I, story_id_waveend_1 I, stamina I, story_id_wavestart_1 I, quest_detail_bg_id I, enemy_image_1 I, story_id_waveend_2 I, enemy_image_4 I, background_2 I, wave_group_id_3 I, add_treasure_num I, camera_size_2 R, background_1 I, reward_image_2 I, story_id_wavestart_2 I, position_y I, wave_bgm_sheet_id_3 T, enemy_image_5 I, lv_reward_flag I, area_id I, wave_bgm_sheet_id_1 T, reward_image_3 I, camera_size_3 R, start_time T, limit_time I, enemy_image_2 I |
| `room_item` | Op | 464 | `id` | `id` | id I, name T | condition_quest_id I, category I, cost_item_num I, sort I, category_action_type I, shop_open_type I, shop_end T, shop_new_disp_end T, shop_start T, shop_open_value I, effect_id_1 I, shop_open_id I, item_type I, enable_remove I, max_possession_num I, max_level I, sold_price I |
| `room_item_detail` | Op | 620 | `level, room_item_id` | `room_item_id, level` | room_item_id I, level I, item_detail T | lvup_trigger_id I, lvup_trigger_type_2 I, lvup_trigger_type I, lvup_item1_num I, lvup_trigger_value I, lvup_trigger_id_2 I, lvup_item1_id I, lvup_time I, lvup_item1_type I, lvup_trigger_value_2 I |
| `seven_navi_comment` | Op | 87 | `comment_id` | `comment_id` | comment_id I, character_id I, character_name T, description T, event_id I, voice_id I | change_face_type I, end_time T, pos_x R, face_type I, start_time T, pos_y R, change_face_time R, where_type I |
| `seven_story_data` | Op | 355 | `story_id` | `story_id` | story_id I, event_id I, sub_title T, title T | reward_type_3 I, can_bookmark I, contents_type I, reward_type_2 I, reward_value_3 I, story_index I, reward_type_1 I, reward_id_1 I, reward_id_3 I, reward_value_1 I, reward_id_2 I, lock_all_text I, reward_value_2 I, skip_type I, direction_type I, story_type I |
| `still` | Op | 2,905 | `still_id` | `still_id` | still_id I, my_page_flag I, story_id I, unit_id_1 I | unit_id_3 I, facial_id I, story_group_id I, scroll_direction I, vertical_still_flg I, unit_id_6 I, position_y I, still_group_id I, unit_id_10 I, unit_id_4 I, unit_id_2 I, unit_id_9 I, unit_id_8 I, unit_id_7 I, album_ignore I, unit_id_5 I |
| `story_detail` | Op | 3,051 | `story_id` | `story_id` | story_id I, love_level I, pre_story_id I, requirement_id I, story_group_id I, sub_title T, title T | start_time T, read_process_flag I, unlock_quest_id I, reward_value_3 I, end_time T, reward_type_1 I, story_end I, force_unlock_time_2 T, reward_type_2 I, pre_story_id_2 I, reward_value_2 I, can_bookmark I, story_quest_id I, reward_id_1 I, visible_type I, force_unlock_time T, reward_value_1 I, lock_all_text I, reward_id_3 I, reward_id_2 I, reward_type_3 I, skip_type I |
| `tips` | Op | 191 | `id` | `id` | id I, title T | tips_index I, value I |
| `tower_story_detail` | Op | 179 | `story_id` | `story_id` | story_id I, requirement_id I, story_group_id I, sub_title T, title T | reward_id_1 I, reward_id_3 I, reward_value_2 I, reward_value_1 I, visible_type I, reward_id_2 I, end_time T, reward_type_1 I, unlock_quest_id I, pre_story_id I, reward_type_2 I, love_level I, start_time T, reward_value_3 I, story_quest_id I, can_bookmark I, story_end I, reward_type_3 I, lock_all_text I |
| `unique_equipment_data` | Op | 372 | `equipment_id` | `equipment_id` | equipment_id I, description T, equipment_name T | hp_recovery_rate R, accuracy R, hp R, atk R, magic_str R, energy_recovery_rate R, physical_penetrate R, promotion_level I, require_level I, physical_critical R, def R, sale_price I, life_steal R, wave_energy_recovery R, equipment_enhance_point I, release_time T, energy_reduce_rate R, magic_critical R, magic_def R, enable_donation I, dodge R, magic_penetrate R, wave_hp_recovery R, craft_flg I |
| `unit_background` | Op | 356 | `unit_id` | `unit_id` | unit_id I, bg_id I, bg_name T, unit_name T | face_type I, position R |
| `unit_enemy_data` | Op | 2,482 | `unit_id` | `unit_id` | unit_id I, atk_type I, comment T, motion_type I, move_speed I, prefab_id I, search_area_width I, unit_name T | se_type I, normal_atk_cast_time R, cutin I, cutin_star6 I, visual_change_flag I |

## VERIFIED | Additional M-only domain tables

Selected adjacent structures. All remaining tables, including empty ones, are in the JSON. No text values are included.

| Table | Rows | Declared PK | Columns |
| --- | --- | --- | --- |
| `chara_identity` | 367 | `unit_id` | chara_type_2 I, chara_type_3 I, chara_type I, unit_id I |
| `reference_chara_type_group` | 0 | `target_id` | target_id I, group_id I, chara_type I |
| `unit_conversion` | 1 | `original_unit_id` | unit_id I, original_unit_id I |
| `unit_profile_display_override` | 32 | `unknown_1, unit_id` | unknown_1 I, unknown_2 I, unknown_3 T, unknown_4 T, unit_id I |
| `actual_unit_background` | 340 | `unit_id` | unit_name T, unit_id I, face_type I, bg_id I, unit_name_jp T |
| `mypage_character_movie` | 272 | `skin_id` | seek_time R, skin_id I |
| `unit_mypage_pos` | 36 | `id` | id I, pos_y R, pos_x R, scale R |
| `unit_pos_adjustment` | 6 | `unit_id` | home_1_clip I, profile_2_depth I, profile_2_pos_y I, home_2_pos_x I, profile_2_scale R, profile_3_depth I, home_2_depth I, home_3_depth I, actual_2_clip I, profile_3_scale R, actual_3_pos_x I, actual_2_pos_x I, home_1_depth I, actual_2_depth I, home_2_pos_y I, actual_1_clip I, profile_3_pos_y I, id_1 I, home_3_pos_y I, actual_3_depth I, profile_1_pos_x I, profile_1_depth I, profile_1_clip I, profile_1_scale R, actual_2_pos_y I, id_3 I, is_myprofile_image I, profile_3_pos_x I, home_1_pos_y I, actual_3_pos_y I, friend_pos_x I, profile_1_pos_y I, profile_2_clip I, home_1_pos_x I, actual_1_pos_y I, profile_3_clip I, actual_id3 I, skip_position_x I, actual_1_pos_x I, home_3_clip I, actual_3_clip I, profile_2_pos_x I, actual_id1 I, actual_id2 I, home_3_pos_x I, id_2 I, actual_1_depth I, home_2_clip I, unit_id I |
| `unit_role_data` | 382 | `unit_id` | unit_role_id I, unit_id I |
| `unit_role_type` | 8 | `unit_role_id` | unit_role_name T, unit_role_id I |
| `unit_talent` | 382 | `setting_id` | setting_id I, unit_id I, talent_id I |
| `unit_rarity` | 2,059 | `unit_id, rarity` | physical_critical R, physical_critical_growth R, wave_hp_recovery_growth R, magic_penetrate_growth R, magic_critical R, accuracy R, magic_def R, dodge_growth R, unit_material_id I, wave_hp_recovery R, magic_critical_growth R, energy_recovery_rate_growth R, def_growth R, energy_reduce_rate R, life_steal_growth R, magic_def_growth R, energy_reduce_rate_growth R, unit_id I, consume_gold I, atk_growth R, wave_energy_recovery_growth R, physical_penetrate R, magic_str R, life_steal R, magic_penetrate R, hp_recovery_rate R, magic_str_growth R, def R, dodge R, energy_recovery_rate R, accuracy_growth R, hp R, hp_recovery_rate_growth R, rarity I, consume_num I, atk R, physical_penetrate_growth R, wave_energy_recovery R, hp_growth R |
| `unlock_rarity_6` | 1,374 | `unit_id, unlock_level, slot_id` | accuracy I, magic_critical I, physical_penetrate I, consume_gold I, unit_id I, material_count I, energy_recovery_rate I, material_id I, magic_penetrate I, hp I, wave_hp_recovery I, wave_energy_recovery I, energy_reduce_rate I, physical_critical I, def I, atk I, life_steal I, hp_recovery_rate I, magic_str I, material_type I, magic_def I, unlock_level I, unlock_flag I, slot_id I, dodge I |
| `unit_unique_equipment` | 372 | `equip_slot, unit_id` | equip_id I, equip_slot I, unit_id I |
| `unit_attack_pattern` | 3,128 | `pattern_id` | atk_pattern_17 I, atk_pattern_16 I, atk_pattern_20 I, atk_pattern_3 I, atk_pattern_2 I, atk_pattern_6 I, atk_pattern_13 I, atk_pattern_11 I, unit_id I, atk_pattern_9 I, atk_pattern_1 I, pattern_id I, loop_start I, atk_pattern_15 I, atk_pattern_5 I, atk_pattern_12 I, atk_pattern_4 I, atk_pattern_18 I, atk_pattern_14 I, atk_pattern_7 I, loop_end I, atk_pattern_10 I, atk_pattern_8 I, atk_pattern_19 I |
| `unit_motion_list` | 368 | `unit_id` | unit_id I, sp_motion I |
| `room_replace_unit` | 1 | `unit_id` | replace_unit_id I, unit_id I |
| `room_character_personality` | 363 | `character_id` | personality_id I, character_id I |
| `navi_comment` | 107 | `comment_id` | character_id I, character_name T, pos_y R, description T, end_time T, start_time T, face_type I, voice_id I, change_face_type I, comment_id I, where_type I, event_id I, change_face_time R, unlock_story_id I, pos_x R |
| `love_chara` | 12 | `love_level` | love_level I, rarity I, unlocked_class I, total_love I |
| `love_rankup` | 81 | `love_rank, unit_id` | love_rank I, unit_id I, effect_unit_id I |
| `character_love_rankup_text` | 42 | `chara_id` | voice_id_1 I, serif_1 T, face_1 I, voice_id_3 I, name T, face_3 I, love_level I, serif_3 T, position_y I, chara_id I, voice_id_2 I, face_2 I, position_x I, scale R, serif_2 T |
| `story_data` | 453 | `story_group_id` | value I, end_time T, story_type I, gojuon_order I, disp_order I, condition_free_flag I, order I, story_group_id I, start_time T, thumbnail_id I, title T |
| `story_character_mask` | 1,403 | `chara_id` | size R, chara_id I, softness R, offset R |
| `dear_chara` | 80 | `chara_index, event_id` | episode_unlock_offset_y I, chara_name T, episode_unlock_offset_x I, max_dear_point I, dear_point_up_offset_x I, dear_point_up_offset_y I, reference_type I, chara_index I, reference_id I, event_id I, condition_story_id I |
| `voice_group_chara` | 393 | `group_unit_id` | unit_id_04 I, unit_id_03 I, unit_id_09 I, unit_id_05 I, group_unit_id_comment T, unit_id_02 I, unit_id_06 I, unit_id_08 I, unit_id_01 I, unit_id_07 I, group_unit_id I, unit_id_10 I |
| `album_voice_list` | 3,182 | `id` | unit_id I, title T, voice_id T, description T, id I, sheet_id T |
| `enemy_parameter` | 25,576 | `enemy_id` | physical_critical I, accuracy I, unit_id I, ex_skill_lv_1 I, level I, life_steal I, main_skill_lv_3 I, wave_energy_recovery I, def I, resist_status_id I, physical_penetrate I, main_skill_lv_7 I, main_skill_lv_6 I, resist_variation_id I, energy_recovery_rate I, dodge I, main_skill_lv_8 I, wave_hp_recovery I, union_burst_level I, magic_critical I, ex_skill_lv_4 I, virtual_hp I, rarity I, magic_def I, magic_penetrate I, main_skill_lv_1 I, ex_skill_lv_3 I, enemy_id I, unique_equipment_flag_1 I, ex_skill_lv_5 I, main_skill_lv_5 I, main_skill_lv_9 I, name T, hp_recovery_rate I, energy_reduce_rate I, main_skill_lv_2 I, hp I, main_skill_lv_10 I, main_skill_lv_4 I, promotion_level I, break_durability I, magic_str I, atk I, ex_skill_lv_2 I, name_jp T |
