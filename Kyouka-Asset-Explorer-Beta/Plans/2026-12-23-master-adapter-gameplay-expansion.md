# Master DB gameplay expansion

Design proposal | 2026-12-23 | [Kyouka 1.0.133 source](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/tree/5f1eed060a1473734bfa3652dc39a438e97ff158)

**Ship the text projections first.** A disposable build with the existing adapter produced 83 real tables. That covers 28 of the requested 29, three Stadium tables and one Clan Battle table on top of the current 51. Dimension's text table already works. Hold the remaining Labyrinth series because all four physical candidates agree with two different logical names. No choice of additional text samples distinguishes them on this snapshot.

The next two increments cover support data. A second disposable build reached 109 tables. Two further numeric projections would bring that to 111 after a resolver change. These counts are acceptance targets for the identified local bytes only. Production consumers must discover capabilities by table, ordered key and field.

## Evidence and limits

Remote main had zero open PRs and four successful checks, including Windows and Ubuntu. Local main at `4081ece72e758370e8eae8b380acaa377563bdbb` differed from the linked head only by an unrelated Markdown plan. The inspected code and tests match. No implementation, release, source PR or suite run is part of this design.

| Read-only input or temporary output | SHA-256 |
|---|---|
| masterdata_master_0003.cdb | `cbdde085fc62128fa3e12192463e33b26be936ce9125a7c93d7149131d3ef019` |
| decoded SQLite | `71031e77480cc43342b89dd097f58e397a88ec46d71eb2bcce6be35500228edf` |
| local master.db | `63e814c87a842bfd940687f965fc962f0a018e867113c8a410978d039f3c288e` |

Both input hashes were unchanged after inspection. Python 3.12.10, Windows. The repository reader returned partial, AES-GCM authenticated, RSA skipped by configuration. The decoded database had 2,024 v1 tables. No claim about signature verification, TruthVersion, other releases or CDN ownership follows. The existing real test fixture in `tests/test_coneshell_v3.py` starts with `6d93bf48`, a different input. Preserve that gate independently.

### How the inventory was established

1. Open the reference and temporary decode with SQLite immutable read-only URIs. Enumerate physical schemas, declared PK order and types. Compare complete ordered key/value vectors, including blanks, against named reference projections. Try composite PK permutations. Use exact equality after candidate filtering. Reference names guide offline review only.
2. Select anchors from decoded rows, then compare across copies. Use distinct populated keys and varied values where possible. The appendix records every selected key and full digest, including failed candidates. A table projection contains its ordered PK and the listed fields only. No claim of full schema parity. For example, enemy_parameter has 44 physical columns versus 45 in the reference.
3. Construct temporary TableAnchorSpec objects with optional and require_twins true, min_anchor_hits 2, explicit pk_columns and category gameplay. Supply them through build_derived_master_db(anchor_specs=...) against decoded SQLite in temporary directories. Check declared PKs and every projected row of each new table against the reference. Compare table_info and ordered contents of all 51 original tables between builds. Both expanded builds passed these comparisons with no optional misses. The data files were never installed.
4. For reproduction use the same digest functions in src/cdb_anchor_map.py, UTF-8, decimal PK components in logical order, a vertical bar between components and before the unmodified value. No trimming, normalization of text, translated values or line-ending substitution. Scalar anchors use anchor_digest_value and its canonical number formatting. Keep the reference database and TL files out of runtime and CI.

### Findings that change scope

- **Enemy and Boss.** Only name_jp matched both complete keyed vectors. It has 25,576 Japanese-bearing rows versus 18,761 in reference name. Keep enemy_parameter(enemy_id, name_jp) and enemy_m_parts(enemy_id, name). Keep existing unit_enemy_data and enemy_comment_override separate. Only 73 override rows join by enemy_id on this snapshot. Preserve unmatched overrides and never infer unit_id or level from IDs.
- **Dungeon.** Sampling shared early keys matched four candidates, including the seven-row dungeon_area_data. The three appendix IDs are absent from that table and resolve only the 27-row pair. Keep this as a regression fixture.
- **Labyrinth.** labyrinth_relic_mark_series and invasion_relic_mark_series have identical five keys and all three text vectors. Four distinct physical tables satisfy the whole projection. The resolver correctly returned ambiguous_mapping. Keep the spec in offline evidence only, even if a later snapshot happens to have two copies. Require independent attribution, distinct keyed evidence and a negative Invasion test before enabling. Never select by physical prefix, pair order or first matching row. The separate mark effect resolves with both key parts.
- **Abyss.** The 7,424-row pair 448156b5/e286cf79 matches skip_monster_data(quest_id, quest_name) completely. Its five columns cannot meet the existing 15-column Abyss minimum. The real abyss_quest_data pair 7a93613b/e83035c7 has 90 rows and the derived projection agrees with the reference. Shared quest labels can mislead a text-only census. No duplicate spec or rename. Keep skip_monster_data outside this request.
- **Stadium V2.** Exact unique Japanese literal left sides in BattleStadiumV2.txt yielded 44/58, split 22 effect names and 22 descriptions in dome_battle_effect. The two other dome text tables are independently verified family members. The TL scan alone does not establish their UI usage. bsm_mission stays under Missions. Do not expand all bsm tables based on initials.
- **Dimension.** Dimension/*.txt yielded 43/85 exact keys across the database. The existing Option A tdf_battle_effect has 614 rows, twins 4de6e023/871d078f and exact id, effect_name and description parity. It matched 26 name keys and nine description keys. Other hits span shared vocabulary in enemy, skill and other effect tables. Counts by field can overlap. Preserve its existing abyss_deep export placement. Both TL probes ignored comments and r:/sr: rules and measure literal presence only. No Expedition addition from the supplied 0/20 lead.
- **Clan Battle.** Use (period, clan_battle_id) in that order. The 106 period_detail rows have only two distinct values and period_detail_s has one. Verify both fields and both copies. Date columns share values and are unnecessary for this projection. The two 525-row boss variants differ in only 11 result_boss_position_y rows and one scale_ratio row in the reference. The support anchors deliberately use distinguishing positions. Never relax those scalar hits to a majority.
- **Sparse fields.** limited_mission_group.notification has only two Japanese-bearing keys. Both are mandatory for this projection. Keep travel_top_event_drama.param_01 and param_02 as raw parameters with command_id. Mixed command data needs downstream filtering. Do not classify every parameter as dialogue. Omit unknown_14 from limited_mission_category pending semantics.

## Delivery sequence

| PR | Scope and exit on the local input | Tables |
|---|---|---:|
| 1 | Add adapter-only omission policy, provenance and the two enemy tables. Verify override context and Kyouka category discovery. | 53 |
| 2 | Add 12 Labyrinth, one Dungeon and four Travel tables. Gate on Dungeon decoy rejection and composite mark keys. | 70 |
| 3 | Add nine Mission/BattlePass, three dome text and one Clan period. Deliver the complete text contract to Mimi. | 83 |
| 4 | Add the five dome, five tdf and 16 Clan support projections in Appendix B. Verify scalar discrimination and join coverage separately from translation. | 109 |
| 5 | Extend composite scalar resolution and add the two Appendix C projections after distinct-permutation acceptance. | 111 |

Prefer these review boundaries over one large PR. Combining 2 and 3 saves a rebuild if release cadence is the constraint. Keep policy and composite scalar changes independently reviewable. The 53 and 70 intermediates are proposed gates, not measured builds. Recalculate one patch from live main at each promotion, update src/__init__.py, README and LEDGER preamble together, update docs/ledger/MASTER_DB.md and applicable implementation status, then check both platforms on the exact head and post-merge main. Do not reserve versions now.

The supplemental scope accounts for all eight dome and seven tdf reference tables, including the existing effect table. Of 21 clan_battle tables, 18 have projections across these phases. The reference has zero rows for clan_battle_battle_mission_data, clan_battle_param_adjust and clan_battle_s_param_adjust. No keyed attribution is possible from that evidence. Support projections are deliberately partial. In particular odds_csv_1 is a discriminator only, reward quantities alone cannot identify a reward, and missing slots must stay unknown. Do not calculate complete reward sets or odds from these slices.

### Module and consumer contracts

- Preserve the flat split. Put frozen tuples in src/cdb_enemy_anchors.py, cdb_labyrinth_anchors.py, cdb_travel_anchors.py (including Dungeon), cdb_mission_anchors.py and cdb_battle_anchors.py. Separate the larger support sets by domain in cdb_dome_support_anchors.py, cdb_tdf_support_anchors.py and cdb_clan_support_anchors.py. Import declarations from cdb_anchor_specs only. Move tiny shared pair constructors there if needed. Keep numeric keys and complete lowercase hashes in source. No generated runtime file loader.
- In cdb_adapter_anchors._build_master_adapter_anchor_specs preserve the existing enriched, additional and Option A order and caravan_navi_comment ownership. Append fixed tuples after that merge. Validate the combined set with _validate_unique_anchor_specs. Reject new collisions explicitly, including case-insensitive SQLite names, duplicate keys, malformed digests, missing primary anchors and invalid PK arity. Never let the existing Option A name filter silently shadow a new spec.
- Leave DEFAULT_ANCHOR_SPECS, cdb_export_anchors, the 39-spec standalone registry, 38 text tables, 12 categories and cdb_full_extract discovery/dedup scopes alone. Adapter evidence and raw export deduplication answer different questions. Keep cdb_master_adapter responsible for staged real tables, ordered PKs, affinity, validation and promotion. No views, runtime reference lookup, raw database modification or automatic download.
- In metadata_catalog.py register the text groups in METADATA_GROUPS and CATEGORY_TABLES, expose only available tables, and verify GUI category choices plus search and category export. Retain Monster descriptions as its existing two-table category. Add Enemy names separately. In master_db_translation._enemy_parameter_matches select name when that legacy column exists and project name_jp as name when only name_jp is available. Preserve legacy semantics when both exist. Keep the source column explicit in provenance. No second physical name column or duplicate Japanese cell. Verify All Japanese text and downstream diffs by ordered PK so an unavailable optional table never looks like a mass deletion.
- Mimi needs a separate config/extraction_schema.json change and matching src/mimi/glossary/contexts.py entries. It already lists tdf_battle_effect. Bind enemy names as unit_name, map UI fields explicitly, and review drama fields before admission. Use ordered composite IDs, preserve raw placeholders, and skip unavailable fields with a reason. Support tables are relation-only. No automatic ingestion, translation, plugin edits or application in Kyouka.

### Failure policy

Today resolve_cdb_anchor_map can return optional_missing for no match, warn for a single copy unless require_twins, and fail the entire build for ambiguity or divergent copies even on optional specs. An optional secondary miss can coexist with a surviving candidate. build_derived_master_db aborts on a failed map. Preserve those defaults for existing specs and standalone callers.

Introduce an explicit adapter-only policy for the new independent specs. Resolve in one schema scan. Record a per-spec structured result before aggregating status. Avoid catching arbitrary exceptions or replaying the whole resolver for each failure.

| Condition | Decision |
|---|---|
| Two distinct copies, one injective mapping per copy, equal ordered logical PKs, compatible types, counts and mapped content | Copy one deterministic canonical projection. |
| New optional absent, one copy, secondary miss, ambiguous column or PK order, more than two matches, or unequal twins | Omit the entire affected projection, warn and record a bounded reason code. Do not use a surviving partial candidate. |
| Physical table claimed by two names | Quarantine both new claimants. Preserve a uniquely verified legacy owner. Fail for conflicting required owners. |
| Required or explicitly requested strict table fails, malformed spec, corruption, source change, progress limit, cancellation, SQL, validation or promotion failure | Abort, clean staging, retain the healthy DB and sidecar. Preserve existing strict skill and zero-column census rules. |

Require strict mode for snapshot acceptance so skips cannot make a regression green. Every configured name must occur exactly once in resolved or missing sets. Keep optional_missing_tables for compatibility and add optional_table_issues with stable codes, counts and bounded identifiers. Present a partial-coverage summary and added/lost names in update results, including cache hits. Treat absence as unknown in delta comparison. Never combine previous-version rows with current data. Reuse a valid partial result for the same source and contract until explicit retry, changed bytes or changed contract. No recurring redownload loop.

Use schema version 3 for the new policy and provenance semantics. Include the effective per-spec policy and any new composite scalar declarations in compute_adapter_contract_sha256. Existing fields already fingerprint anchor pairs, optionality, require_twins and ordered PKs. Subsequent tuple-only additions need a new contract hash, without repeated schema bumps. Test _can_reuse_existing, DatabaseUpdater metadata and delta_update together. On the same TruthVersion rebuild from verified local 0003 bytes offline. If unavailable, report stale coverage and retain the last valid artifacts. Keep legacy providers isolated.

### Rebuild measurements

Three forced warm runs per registry on temporary decoded SQLite, sequential on one Windows host. Includes source hashing, resolution, copy, validation and promotion. Excludes network, decode, GUI and the proposed new policy.

| Registry | Seconds | Median | DB bytes |
|---|---|---:|---:|
| 51 | 2.201 / 2.287 / 2.282 | 2.282 | 10,825,728 |
| 83 | 2.667 / 2.659 / 2.724 | 2.667 | 12,271,616 |
| 109 | 3.293 / 3.501 / 3.328 | 3.328 | 12,611,584 |

The text increment adds 36,059 rows and about 17% median time. Support adds 8,012 more rows. Keep full staged rebuilds and streaming twin hashes. Profile schema filtering, indexed key probes, ordered twin hashing and copy separately if the 109-table median exceeds 1.6 times a paired baseline. Cache compatible schema lists by minima and PK arity first. Retain ReadLimits, bounded batches and progress cancellation. Avoid per-table connections, unbounded futures, row-count identity and physical-name caches. Measure cold end-to-end and unchanged cache reuse separately before setting a user-facing budget.

### Acceptance gates

1. Extend tests/test_cdb_anchor_map.py and tests/test_cdb_master_adapter.py. Pin explicit logical sets per phase, required 27 unchanged, current optional 24 plus additions. Keep strict optional ambiguity tests. Test new policy independently for 0/1/2/3/4 copies, swapped composite order, repeated key components, identical-key wrong text, decoy tables, lost secondary, shared physical claims, same-count divergent data and required overrides. Mutate one and two text anchors separately. Verify all scalar keys are required.
2. Use synthetic ASCII fixtures in CI. Keep zero-JP scans on declarations, reports, warnings, exception details, fixtures and sidecars, including escaped code points. Original local text belongs in the derived data and explicit user exports. Never log cell samples or commit databases. Test cleanup after cancellation, progress exhaustion, disk failure and the second replace failing. Close connections before Windows cleanup.
3. Keep the prior pinned real fixture and its original 51-table assertions as a baseline subset with independent row checks. Add a separate hash-gated local fixture for these bytes. Require exact phase membership, no unexpected omissions, two independent copies, declared PK order, no views, full keyed projection equality, unchanged original data, database validation and before/after input hashes. Verify actual CDB-to-derived, offline contract drift, stale cache rejection and warm reuse. Report missing fixtures as unverified.
4. Exercise tests/test_master_db_translation.py, metadata search, category export, delta and updater tests, including both enemy name shapes and missing tables. Check standalone exports remain unchanged. Run focused tests, then full discovery, compile/import and platform CI. Require a separate read-only Mimi schema/context and extraction smoke before claiming downstream adoption.

## Reading the evidence

The following tables are the proposed field allowlist. Shape is minimum total / integer / text columns observed on the physical source. PK order is logical. Prefixes omit v1_ and are for inspection only. The primary field drives candidate selection. All listed secondary fields are mandatory for a successful projection. Each digest line gives logical table, field, ordered decimal key tuple and complete SHA-256. The appendix is ASCII and contains no source strings.

## A. Text projections

Use column_anchors for single keys and composite_column_anchors for the two multi-part keys. Set export_fields to the listed fields for these adapter specs only.

| Table | Rows | Ordered PK | Shape | Primary | Fields | Copies |
|---|---:|---|---|---|---|---|
| battlepass_limited_mission | 507 | mission_id | 12/9/3 | description | description | b2572bc3 / ec15f3e0 |
| battlepass_mission | 155 | mission_id | 10/9/1 | description | description | 4cca6a53 / a24df668 |
| bsm_mission | 43 | mission_id | 10/9/1 | description | description | 0d268cdc / 7a004f89 |
| clan_battle_period | 106 | period, clan_battle_id | 20/11/9 | period_detail | period_detail, period_detail_s | 565eafdc / f55fa37d |
| dome_battle_effect | 29 | battle_effect_id | 4/1/3 | description | description, effect_name | 936d6855 / ea149192 |
| dome_mission_data | 459 | mission_id | 9/8/1 | description | description | 3e2a2ddf / ceda48af |
| dome_quest_challenge_data | 17 | challenge_id | 4/3/1 | description | description | 3004d0a5 / 54a8849d |
| dungeon_area | 27 | dungeon_area_id | 15/13/2 | dungeon_name | description, dungeon_name | 2420c8a8 / e09b413e |
| enemy_m_parts | 1,267 | enemy_id | 7/6/1 | name | name | 03bccfdf / 465d038f |
| enemy_parameter | 25,576 | enemy_id | 44/43/1 | name_jp | name_jp | 8be145ad / c887f444 |
| labyrinth_difficulty_effect | 88 | id | 5/2/3 | description | description, effect_name | 34d1dcfd / 834ea006 |
| labyrinth_enemy_parameter | 2,385 | enemy_id | 44/43/1 | name | name | 260be8fc / 3a23a2e4 |
| labyrinth_enhance_information | 81 | information_id | 3/1/2 | description | description, title | 1ab51457 / bb1ee25d |
| labyrinth_event | 42 | event_id | 7/6/1 | event_text | event_text | be2bb08d / d1ef0989 |
| labyrinth_event_choice | 81 | choice_id | 8/5/3 | description | description, unit_comment | 6e75096d / d20aa78c |
| labyrinth_ex_quest_data_display | 95 | quest_id | 25/16/3 | quest_name | quest_name | 3739ab11 / 3a7bfd7a |
| labyrinth_mission | 155 | mission_id | 11/10/1 | description | description | 149dc573 / 559e073a |
| labyrinth_quest_data_display | 1,508 | quest_id | 20/14/1 | quest_name | quest_name | 62dc196a / d7dacff4 |
| labyrinth_relic | 109 | relic_id | 11/8/3 | name | description, effect_description, name | 79a1be0b / c615698b |
| labyrinth_relic_mark_effect | 15 | relic_mark_id, trigger_count | 4/3/1 | description | description | 94f841fc / aaa24182 |
| labyrinth_skill_action_replace | 5 | action_id | 20/12/1 | description | description | 2173de7c / a2566e37 |
| labyrinth_summon_unit | 43 | item_id | 12/10/2 | name | description, name | 150d0c98 / 27532777 |
| limited_mission_category | 9 | category_id | 15/9/6 | name | name, short_name | 8ff0ecb0 / a0af36d7 |
| limited_mission_detail | 417 | mission_id | 12/11/1 | description | description | 75db7660 / 7e35ccf1 |
| limited_mission_group | 10 | group_id | 6/4/2 | name | name, notification | 01da4834 / a40d50fb |
| limited_mission_label_setting | 8 | label_type | 5/1/4 | label | label | 657e0cc6 / c83e8c02 |
| limited_mission_move_view | 76 | mission_condition | 3/2/1 | notification | notification | 1281b464 / 81680057 |
| limited_mission_step | 32 | step_id | 4/3/1 | name | name | 5270abfc / f4545728 |
| travel_area_data | 3 | travel_area_id | 9/6/3 | travel_area_name | travel_area_name | 160aab63 / 199e9369 |
| travel_ex_event_data | 31 | still_id | 3/2/1 | title | title | e8097225 / fe794c3b |
| travel_quest_data | 14 | travel_quest_id | 17/16/1 | travel_quest_name | travel_quest_name | 6962c444 / 88650c6f |
| travel_top_event_drama | 2,666 | command_id | 11/3/8 | param_02 | param_01, param_02 | 1bd2c161 / a57aea58 |

## B. Support projections

Use value_column_anchors with all three hits. The exception is clan_battle_odds_data, which uses composite_column_anchors for a CSV string. Leave export_fields empty.

| Table | Rows | Ordered PK | Shape | Primary | Fields | Copies |
|---|---:|---|---|---|---|---|
| clan_battle_2_boss_data | 525 | boss_id | 22/16/1 | result_boss_position_y | result_boss_position_y, clan_battle_id, scale_ratio, order_num, boss_thumb_id | 0018cafa / ceb81760 |
| clan_battle_2_map_data | 512 | id | 39/33/0 | wave_group_id_5 | wave_group_id_5, wave_group_id_4, wave_group_id_3, wave_group_id_2, wave_group_id_1, clan_battle_id, boss_id_5, boss_id_4, boss_id_3, boss_id_2, boss_id_1, phase | a10959ce / f06f1461 |
| clan_battle_archive_clan_rank | 14 | id | 3/3/0 | rank_to | rank_to, rank_from | 6f5e01d1 / 900278bd |
| clan_battle_archive_person_rank | 6 | id | 3/3/0 | rank_to | rank_to, rank_from | 2c26c943 / c4c454d6 |
| clan_battle_boss_fix_reward | 40 | fix_reward_id | 16/16/0 | reward_num_2 | reward_num_2, reward_num_1, reward_num_3 | 5445e35f / 6ef85673 |
| clan_battle_last_attack_reward | 3 | last_attack_reward_id | 16/16/0 | reward_num_1 | reward_num_1 | 471e7660 / 498078cd |
| clan_battle_odds_data | 24 | team_level_to, odds_group_id, team_level_from | 13/3/10 | odds_csv_1 | odds_csv_1 | 2e53488f / 3ab6e282 |
| clan_battle_period_lap_reward | 591 | id | 21/21/0 | clan_battle_id | clan_battle_id, reward_num_2, reward_num_1 | afbbf191 / f5ebd3c8 |
| clan_battle_period_rank_reward | 1,139 | id | 21/21/0 | clan_battle_id | clan_battle_id, rank_to, rank_from | 44698d79 / 7cf52dd7 |
| clan_battle_recommend_data | 9 | level_id | 6/6/0 | level_to | level_to, level_from, recommend_group | 767ea4d9 / c28ff804 |
| clan_battle_s_boss_data | 525 | boss_id | 22/16/1 | result_boss_position_y | result_boss_position_y, clan_battle_id, scale_ratio, order_num, boss_thumb_id | 5978c391 / d930e62a |
| clan_battle_s_boss_fix_reward | 1,422 | fix_reward_id | 16/16/0 | reward_num_1 | reward_num_1, reward_id_3, reward_num_2 | 7bc1f4e6 / 828cab32 |
| clan_battle_s_map_data | 402 | id | 44/38/0 | wave_group_id_5 | wave_group_id_5, wave_group_id_4, wave_group_id_3, wave_group_id_2, wave_group_id_1, clan_battle_id, boss_id_5, boss_id_4, boss_id_3, boss_id_2, boss_id_1, phase | 093db486 / 0ef3cf7a |
| clan_battle_schedule | 106 | clan_battle_id | 13/7/6 | start_time | start_time, mode_change_start_time, mode_change_remind_time | 16cbc4ad / 7fc210c7 |
| clan_battle_training_data | 296 | id | 5/5/0 | map_data_id | map_data_id, training_id, phase | 3e125a3a / f39f562b |
| clan_battle_training_schedule | 68 | training_id | 6/2/4 | interval_start_time | interval_start_time, interval_end_time, clan_battle_id | 23fe65b2 / a6f7c298 |
| dome_mission_reward_data | 793 | id | 5/5/0 | mission_reward_id | mission_reward_id, reward_num, reward_id | 09402cd3 / d894a4c7 |
| dome_quest_data | 459 | quest_id | 28/27/1 | display_unit_id | display_unit_id, schedule_id, battle_effect_id_2, battle_effect_id_3, battle_effect_id_1, challenge_id_2, challenge_id_1, challenge_id_3, battle_effect_id_4 | 1e4c9ef5 / b6cf9674 |
| dome_quest_reward | 459 | quest_id | 16/16/0 | reward_id_5 | reward_id_5, reward_num_5, reward_num_4 | 05b2186e / 2bc9ccfc |
| dome_schedule_data | 25 | schedule_id | 5/1/4 | start_time | start_time, end_time, count_start_time | cc6c199f / f6672153 |
| dome_unit_enhance_data | 123 | unit_enhance_id | 12/12/0 | unit_level | unit_level, promotion_level, unique_equipment_level_1 | a1146cbc / ee845b6a |
| tdf_difficulty_icon_data | 5 | difficulty | 3/2/1 | icon_name | icon_name, effect_id | 101b97c9 / f04eeff4 |
| tdf_quest_data | 226 | quest_id | 35/29/1 | wave_group_id | wave_group_id, reward_group_id, reward_image_3 | 13bcc78e / e3dc2da0 |
| tdf_schedule | 9 | schedule_id | 6/2/4 | start_time | start_time, recovery_disable_time, end_time | 1c2301f4 / fb197b23 |
| tdf_top_offset | 5 | slot_id | 3/3/0 | position_x | position_x, position_y | 0bd3866d / 4a7383d8 |
| tdf_wave_group_data | 226 | wave_group_id | 6/6/0 | enemy_id_1 | enemy_id_1, enemy_id_2, enemy_id_3, enemy_id_4, enemy_id_5 | 4aa2b1bb / 9a0aad4c |

## C. Composite numeric candidates

Evidence only. Complete vectors agree on both copies. Existing composite matching accepts strings. Add a separate composite_value_column_anchors mapping, canonical scalar encoding after the ordered integer tuple, full-hit matching across bounded PK permutations and contract serialization. Reject non-unique permutations and mismatched storage types. Test decoys with identical key sets. These integer digests are provisional pending resolver and derived acceptance.

| Table | Rows | Ordered PK | Shape | Primary | Fields | Copies |
|---|---:|---|---|---|---|---|
| clan_battle_boss_damage_rank | 160 | damage_rank_id, ranking_from, ranking_to | 20/20/0 | id | id, odds_group_id | 28dbd3e9 / c1a67a81 |
| tdf_phase_data | 45 | phase_num, schedule_id | 18/18/0 | reward_id_5 | reward_id_5, reward_num_5 | 0bac925f / 96e78d1c |

## D. Quarantined series

Negative fixture only. All four physical candidates match every listed field. Do not register this spec.

| Table | Rows | Ordered PK | Shape | Primary | Fields | Copies |
|---|---:|---|---|---|---|---|
| labyrinth_relic_mark_series | 5 | relic_mark_id | 4/1/3 | relic_mark_series_name | relic_mark_series_name, relic_mark_title, series_description | 287a34a9 / 510a3891 / 8df4fbf5 / 91c50ce8 |

## Full anchor inventory

### A. Text projections

131 fingerprints

```text
battlepass_limited_mission.description 260312001 6e9ac30fdbe0d0707367704ba0644d5472db433f0360ba2b6173c51a1f6dcff1
battlepass_limited_mission.description 260712050 53db61765618fb765aca1ab5591fe11d89536280094b1075a6773ffba7ae3837
battlepass_limited_mission.description 260312002 6c44c2d2271bb3b1b55df747526b5a63916a7aa1b092056dac2ce94e091397de
battlepass_mission.description 260311020 3a95522ce7eb74031ec743f5dec7a5ea7b386e3bbecc524d903af80d3dd6c946
battlepass_mission.description 260811003 6345c162219ee7d38299042dd5bc972468857aad56b6c9e5e656e2dc919eac67
battlepass_mission.description 261211016 3feb6d16f88bf460e66b75d39dc35218e2a24a04ef40ce64ab31ddeb82449912
bsm_mission.description 10000 c0bd6ca3b03fe913eca1662974246c0f3d4f334017142877ae62b6315103d340
bsm_mission.description 30001 083967b076dd64b45554c8ced20447d9acba71b9f2c83a860c549ec5d4052e7d
bsm_mission.description 70001 213dec9f909d31b9b9f11dc3079a284882d72de76b08fadecbffd218975d1225
clan_battle_period.period_detail 1,1001 d98c85eea0ce4b99e99e6c9d2a31ea7bc445a50922fd661977c9a1ac0c91e951
clan_battle_period.period_detail 1,1054 e5acfdb6bb5feaefa99a0662d495f44ade36a3b9ba7b3a0720200971c653a6e9
clan_battle_period.period_detail 1,1107 ccc0b3d7229d4c61dae62f4509ec1b074364693591ae8ce188dfdfbe83c2e375
clan_battle_period.period_detail_s 1,1001 76d58490ce7aa79f2d4bc09f539ea46717f2c1b381813dd960d13d4e8fdff017
clan_battle_period.period_detail_s 1,1054 c5c906dbab71c976ded4a4799a478e95f72dec8d55c32db4372f5457624a9668
clan_battle_period.period_detail_s 1,1107 5c12676564fc2634246878059a0dac4f1e1d6054926f96dc5685612dea7a7c15
dome_battle_effect.description 1 26583f3dced8c51960e12ffbcba122e234534511377a161b3e2eeb43021360d8
dome_battle_effect.description 15 9e906ca2567a658e50b3d780974be3e11e3d218e43d8ebe61222e4a0a395de41
dome_battle_effect.description 30 73097985b234a24ee4c46b2e15728e0e8fec48a31427c9ae5bef4d18b7285fe7
dome_battle_effect.effect_name 1 b0e9e193a930159ccbc06552c97c7899371bdd1afa2c547fd8f19928d48fa526
dome_battle_effect.effect_name 15 0a5e91552d92373ec133896a42fbb2ff8dda5bf7e9306442d4e7f6ad798130c5
dome_battle_effect.effect_name 30 fb9bf3ba6269022d1fe77a432b6dda3b6f6aaa4e0739dfa2a6213a72441097d9
dome_mission_data.description 100000001 947bcf7b8bced4bfc622a95ee8f64029d6433f2edd2a1a7d67756a9171011c39
dome_mission_data.description 101300014 919fc663b2d151325dc8f275418bb8253081fbe2173134685da5b905a9c1be49
dome_mission_data.description 102500021 d298a5e47b46eff5eefbe93f20e8dbb1eb864e9d11bb16b296fa333c15357bd9
dome_quest_challenge_data.description 100101 12193b0d10024b88b22484fb542b7ff169937d039982d7f393f0bbc6f88ccb0a
dome_quest_challenge_data.description 100206 8d7ee15f8f1f0ea83e721dd685592f5a2f9aac4ae20fcb48923e29bafc0fb166
dome_quest_challenge_data.description 100307 ff8d5be699b91bf260df8b4e886ac6abeb18fa1fa8d50ba1e0abf94bea2f68ee
dungeon_area.description 31008 d2f4c4bfba8c5b56e7d8e2070af115ce30ce4c8a7fd0b8d7b07ae57a5e2bf5b4
dungeon_area.description 32008 1c70d0a8a775eaa7c696e9aeb90864255b3f3b5066894a9f2ff03a4ae90cfb01
dungeon_area.description 31009 40abbc18bbcc9c04ebd58115d321e7d040a52675484b4a8e8340ee94cc54cf04
dungeon_area.dungeon_name 31008 f20e67c06b3289c7b9d20b94cd18fae5982a012f5d3cd7b0f7c7f45616faa816
dungeon_area.dungeon_name 32008 551c090dfde97d2ad07a3dbb64791c5a9dfa6c5ab277742cfb284b7adebeffff
dungeon_area.dungeon_name 31009 4edbd9a925b53a81cc863ad202bd18e3c19bf3df70795470f311da98f638c6b2
enemy_m_parts.name 105800201 abbb317522d55a5f4366cf7b19f790389a1c718fe8e63c722126e46fd01452b3
enemy_m_parts.name 401904102 01b376498c51cedcaa678aea9c73c33ceedc90f575f9273fc784e6d93f4a9ef0
enemy_m_parts.name 925012401 c1133bcd91c618eae9afade65ad3fc250bdaedc015a8205819d965152edb7e2b
enemy_parameter.name_jp 100000001 18ba51fd5f457e4e00037fed624a3ff22a52185e3e7d413a0ddace7abcacdcda
enemy_parameter.name_jp 201011102 671c2993ac70be025afb7354193415a0ff905d50f6ab251831a18ddfcdd6e4ad
enemy_parameter.name_jp 1100000409 49611ab98bdb5fd98c7c69cc5c668c602f72adf1f0112e790a58200e3e489e27
labyrinth_difficulty_effect.description 10101 9ac555a00663a126972d368dcdaff93eb3cf3356e1db51ec1524de4342018398
labyrinth_difficulty_effect.description 10705 f776f7cf9c13b11fa4ea58fe01ccd26956a5792fa1061b3d48895bc147ef75fd
labyrinth_difficulty_effect.description 11013 06efbb39a38e0a705a9cfb86f30390f05949584f5c90ab9eabe5dd6680481fe0
labyrinth_difficulty_effect.effect_name 10101 4795b351c847a4384f094c6a83b0cb0bb304eda2125f9e7b2a2d51183f8f2d83
labyrinth_difficulty_effect.effect_name 10705 9110e4cccc364360b443b6643c00ed2a6c7d0849d974649cc6a9211ddf585dba
labyrinth_difficulty_effect.effect_name 11013 f06ef1503c69044d8dc95fccae2301f53aa5c77588834fa6ce6d0e181b1b2ece
labyrinth_enemy_parameter.name 770110101 437357d7d2fe77d6629ca953f62975b7337bfaea8d6d9824f489f6898cd090e0
labyrinth_enemy_parameter.name 770322202 a57279c93b646f4c5e28c3dada2347340d17748882ffe21f66356549f14faebb
labyrinth_enemy_parameter.name 770999901 943c11b3669aab6152e1533c8bbf09f29d72ea3db464045133acd80ebac5a345
labyrinth_enhance_information.description 1 a096cfcb021ee413895f33b968fa69ae40af10e24f06150d8579485ae7432f6d
labyrinth_enhance_information.description 41 42faa13b2ac5e1eb489b4274e05af4cf9cafbe29e470771a974cb37a9cca2b88
labyrinth_enhance_information.description 81 f238a74fb514e332932ea8b93611eb6585825af7f9e0fd1d06bbaaf0e44507ca
labyrinth_enhance_information.title 1 e7be6d545b523a8ed1362d8a2937778d903d5484332e00d85111c264215bcea6
labyrinth_enhance_information.title 41 befdf2634b824d5a6d56426a5d9abc7e0b5d0bc78ce8e9063f2b051c7617b614
labyrinth_enhance_information.title 81 8c94d3b496ed67dea883b09b825bd713659d6807898e71213918acd5e2822ca4
labyrinth_event.event_text 1101 8e7295fab209a132de9bfe3d83e3a2d7c5f988badc6a22a04387b5f734c2cd3b
labyrinth_event.event_text 1126 f6e776281e484d7011a96ad38b34c006d27c1abd583104a2ba406d9ccda41704
labyrinth_event.event_text 3316 9fceb38fc1ee6ae0170e52e0b16da7e863da5191619e3a2b378c4c95192702a2
labyrinth_event_choice.description 11011 34e3b595f5e6866334f17323c5a49e8df8d4f71ab62d2541ae59871b498e63e1
labyrinth_event_choice.description 11241 318974d03628415f341a42260ab9b21fef1d17aa6b3aff62b16a0e06ec904e34
labyrinth_event_choice.description 33162 83e59dc91b7bfd8efd071303147952994c51b4f41d4b5d4ddd95aac7dc51881d
labyrinth_event_choice.unit_comment 11011 725212145976fa47bc37089d649f3e58ed460ef7f4fbd633ca6ee4dfc504d046
labyrinth_event_choice.unit_comment 11241 e0474871a2874fd3153440526cc93329b2c7575ade37d660fee5bf5217b5d13e
labyrinth_event_choice.unit_comment 33162 08855774a65fac7e9631716632ef71e38814a66ef61fecde00ce282dfa314c5c
labyrinth_ex_quest_data_display.quest_name 770330101 0831606c4539c8a34a2d030dae7f5c4ba49373490028cf8e26b99233b959729c
labyrinth_ex_quest_data_display.quest_name 770334301 22a79bd854b9423044cbea1291a183fcc7f795d7aedf2eaf66c7c48f8516f372
labyrinth_ex_quest_data_display.quest_name 770534501 a8c38b99767efbf5b848ef9ae51b22bce6f2b3177668c83bc154e9de5dcaafa9
labyrinth_mission.description 1 62c334bb77e6bb1aecad15921c3ebc7b975d245af6837925abf5d1d52e050482
labyrinth_mission.description 78 c76b28dd1c363ec0e43d521881d64b133277bc7bf6daf45ae018ec737716a856
labyrinth_mission.description 155 003e545e0757707d77cafaa0a739a535b37a33d0ae17ce8260a6cc1e4198e1da
labyrinth_quest_data_display.quest_name 770110101 6a30ce1442a898ad5e7a7a9bebe29a10835ab9ed7cc4dab94a846d558180f4d2
labyrinth_quest_data_display.quest_name 770523010 d381ccfecb760b68a5c8e65ca7f7893750dc6a537fa1e98952901a1e0ccf0cf9
labyrinth_quest_data_display.quest_name 770120101 55c2f4fdaed2ece9d0d3626adf8fa9a8b39057d1aace6ee20386a23447ec239b
labyrinth_relic.description 11001 ed5b1247822a8fa9e8561ae9f59cb697e81382336a86dca3867f7921ac046592
labyrinth_relic.description 31004 e7120ca71e9272b3654c77610d18918d981803b6265b7742f169e092d045586c
labyrinth_relic.description 50014 f0a34fa82e9e4a918d4435eaf16fa76bdce3a9cd2f517ada4430b656eb1696e1
labyrinth_relic.effect_description 11001 da29beebdb532dbc3772b92bd7be1d9abae834af433033cd895b79e9de06b11d
labyrinth_relic.effect_description 31004 21ce5229e968efca4e1b52923868158ed89f83a7177960334bcc645211a106ff
labyrinth_relic.effect_description 50014 2a34492ec529c6e9e73467e22d6b0a10323deefd4f85d6dd33766f981acdb552
labyrinth_relic.name 11001 a07202de04ef591c4a5f4ffad8fa25aa92bf560787a685c33c38432eb0ff29e6
labyrinth_relic.name 31004 d99e8cb97979342d2409cd9f98a8296c7eb95f8bd7ee49a441037241ea62e11a
labyrinth_relic.name 50014 1f05af4e169ce1ff998b4c07cc27b8af127feb263723c37d4e25adb3a69388fa
labyrinth_relic_mark_effect.description 1,4 f25e2d0a0b77cf55faf99099b840e6471869f02743d6a79e650842051557f9b9
labyrinth_relic_mark_effect.description 3,9 c7e03760366231b2c83ed7535cf44cb1f295b1a4c53629b73c7fd421b05fc990
labyrinth_relic_mark_effect.description 5,15 de7a3157e68568f43727092ff180a2a87f51e8182f043889cfc4b8600116da0f
labyrinth_skill_action_replace.description 109000301 23f47aab7e4b511d757f3e0697bdd06de5de55c28522dce11fdd37e1909b9b39
labyrinth_skill_action_replace.description 111401201 d7e793bf6caebf8d8e25ed4dcfcbd60ec8cef8617e48866b558713fafe03c54b
labyrinth_skill_action_replace.description 111421201 2a65945bd8849bdfc23f2c619a2e5da34be76bc2075109542dc11c95ae0549a9
labyrinth_summon_unit.description 11000000 5f1863e501855de96245d53fa7d3ce4337e0f88e8b445eee6676c9506d0a089f
labyrinth_summon_unit.description 13000012 e781cb09fa091bfdeab74114b4772910f4d30ff2416148d3cd376749f277d746
labyrinth_summon_unit.description 31500000 10c8be1ea32b8feff78af65b1733fcc2dec7fa1f96c70f8a559659ca3bd97223
labyrinth_summon_unit.name 11000000 e43a35e20ed7097eaa5f8fc297ff7ab88f8183832f692fb0b232c907e824e0da
labyrinth_summon_unit.name 13000012 fdc0db7602af0792384179366dd0a22c5a17b74647cbd2327aabb176a6857f61
labyrinth_summon_unit.name 31500000 1ed6c9024273e50ab12bc26739499538ccbeca69ee4a09b2497bb912421acfa8
limited_mission_category.name 1 6b3aedb027e0687515b8a8f9208e09ec1c0796a38066b6625796a2adaeeca589
limited_mission_category.name 5 b7fdd32053262ad44afa61f3ebd1efb0ea07025d280ac3d6b556104c90dc2196
limited_mission_category.name 1028 5cabca20d23373c03c928d451000d422dcd7caf3b38c72d780f60a666c8896e0
limited_mission_category.short_name 1 f472428af4cb16c4ee965a9ef8be8758055a8c747e526dec9e913af234a6ee13
limited_mission_category.short_name 5 ac5dfa2bf0cbb1c77b8542b443fbd736735ae88b05b1b5b3f69492721dbf042d
limited_mission_category.short_name 1028 5cabca20d23373c03c928d451000d422dcd7caf3b38c72d780f60a666c8896e0
limited_mission_detail.description 10101001 c5e5de146610ce71f061c33cffd9c1ce1ca20a3c30cc4cd24b4a313cbd39004b
limited_mission_detail.description 20101004 ccc3d2fdbbc7d7159ad64e98d8d5e81df7848e642202e9a014ba6f38bb238ef8
limited_mission_detail.description 30204016 be029b54b0cc8e86b7b3ec4f1d81975128e9dbbfbd5ee06cc4a8249af5e25152
limited_mission_group.name 101 f2cad2b40f0940ea90d6972a6c37cebc0b51025f2c35c9d0535f7ec49b9f3d1c
limited_mission_group.name 203 84b50266b5f8acb60b16a31a490e918091747352edad145a5b952d78f9976960
limited_mission_group.name 302 de1fb1583c5a2006d21f44c571e02920b1d3b4dbffe222848194e816ac9b3dd6
limited_mission_group.notification 102 9f98f7b0d5b3e0d804a17a4534fcdbcfe4152cc3b01f1a114f8509307dd86f2a
limited_mission_group.notification 103 c029bd426d270728bcb272b1ccba6d76df3e17c9b548ec10a38e5db086f86564
limited_mission_label_setting.label 1 f472428af4cb16c4ee965a9ef8be8758055a8c747e526dec9e913af234a6ee13
limited_mission_label_setting.label 5 8e3db09519188fcd40e76e1af8849339c6006a1623bfba0f208adc40e70332e3
limited_mission_label_setting.label 301 f33e9667e1a99e7c2897dbfebc92976454dcdb7ef5a9094fbe5704ee9b514966
limited_mission_move_view.notification 17 64f109dfcc6784e3aaef2b0709d3f6d513ff0aaef95f1131ad807be48a53d15c
limited_mission_move_view.notification 51 0ba2904a4c55be1a79a7b110a5a3b1fdff1e8d9afc375f8bb50828740ce8ad4c
limited_mission_move_view.notification 95 000d68b0977a7be43212c4e7e02d8efe02aac7920ad30be5b6153beaf4af4d2f
limited_mission_step.name 10101 4817b6e3df9b0854367a0c36d77ecf99cc346bf5d1adfa4b963a933e0cfb910d
limited_mission_step.name 10303 f77de4d46bab26fe3fccc4b0158cb1b095b0ed9e48e00c9e25d601eeb73a92c9
limited_mission_step.name 30204 647acb4882c9836e0dc3f28fb32fc59630a2508f5c806a63135ee3986e220782
travel_area_data.travel_area_name 11001 fc7499296d294ed995db8e03f105f2d232fde4161cdb9098ab1b7688427438e2
travel_area_data.travel_area_name 11002 75efd0d763b941477a24c3fef38bf73c1e6ee064226a70a0cb04b4dafcf78b4f
travel_area_data.travel_area_name 11003 97fab5dba3081f046b588b5ecd3a920fe44b41d4ddd8054479d0f96aebef8a24
travel_ex_event_data.title 8000000 a6f2308fdd0de4b845a96ae0e23d52b89639e901af5fe6d5c6032295fe2f68d9
travel_ex_event_data.title 8000015 81a8572d803320aa3be0d62c38700283e52f793071858ae1ab799a180b641491
travel_ex_event_data.title 8000030 1a2bd41545daa6b302d574b04944ec543e49c6754ff69461f7ce585e07fd7a0c
travel_quest_data.travel_quest_name 11001001 1d293dce08a291dfa9876c648feeb9e76c6393d12b717363118614671ceb004f
travel_quest_data.travel_quest_name 11002003 9eb391f2842ebd583ce39e5c0f6e4202482b99baca10d516d43537ce756cf59a
travel_quest_data.travel_quest_name 11003004 5b0b7d4fdaf2dbb0d176a132b34402ab41f66cc227bb0ffd7215a7bfb12002cf
travel_top_event_drama.param_01 1400720071 d57efb475ba2deeac7a45c994b3cbaa48415ba068a35385b3799e1de82440812
travel_top_event_drama.param_01 1400920030 0b9eabe15333f97026d7dd8e91f60c1e29bdb088de932c4901f4c6daa6096868
travel_top_event_drama.param_01 1400920031 9e753617379d3b67defc500ea5e0f7a9e0af35002b32a0d9c5b94166e5e89638
travel_top_event_drama.param_02 1200120005 fc13768d9fc607a3eb0a60eb439cb226249646667d3091d8b7279ef081ba879f
travel_top_event_drama.param_02 1201420010 c66d88191318c92b54fd305cefc606abf3c71e83f56692185ed901e34624222b
travel_top_event_drama.param_02 1202820015 e921ecd972e557114393b7c61a3c6326832917dc171ec68dea953cb07fc5ca55
```

### B. Support projections

300 fingerprints

```text
clan_battle_2_boss_data.result_boss_position_y 10170101 de182e4f3fdaebc643c771a1c07ce833c60cdaeac616fe169c7a96136b835f41
clan_battle_2_boss_data.result_boss_position_y 10170102 dd68770eb992f071ca636fc48fe73b5dacfd015b6f4deed26fa663717cea9701
clan_battle_2_boss_data.result_boss_position_y 10170103 c4590ee3bec463a4308752cc73137d94b2fb32b17f353227feab6e7875cd983f
clan_battle_2_boss_data.clan_battle_id 10010101 0fb32f45fca121c450e7b7dd72e748ae795725079a881221baf75c1afd0c1313
clan_battle_2_boss_data.clan_battle_id 10530103 7f68548c658e5b6f546e89224d2e02cdcba7a7537e153453cad1af0d226844b7
clan_battle_2_boss_data.clan_battle_id 11060105 54cf007a45bfdf7e5f380f69fbb4526dd6c014c9049546c141888408b9dbdaff
clan_battle_2_boss_data.scale_ratio 10010101 c0950c67be1b53bdf98543ff012cc6827c9cd847ea8b6b597257f23dd9dc663d
clan_battle_2_boss_data.scale_ratio 10530103 e81aec30c5cdb5ef20316d8c0a5978c834c44c819bea4701c39070a273e8368d
clan_battle_2_boss_data.scale_ratio 11060105 268ab7e75a8024232de6d7dd54f85212caf76d95bfa07b482e79d8caf910528c
clan_battle_2_boss_data.order_num 10010101 9d1c8e0db853571a7269f1dc7d7773548e573ed41d739991cadd0e212ae57606
clan_battle_2_boss_data.order_num 11000104 96ba75457dd6d2752fcb20d8f0cea568dc47df8c643d0ab536115486d5f5f921
clan_battle_2_boss_data.order_num 11060105 bae4d33d3bef214952d22b079c3cad24878e657a604c5693446aa7aa38b37a50
clan_battle_2_boss_data.boss_thumb_id 10010101 9d1c8e0db853571a7269f1dc7d7773548e573ed41d739991cadd0e212ae57606
clan_battle_2_boss_data.boss_thumb_id 10530103 0d35fd6fb15d6e5565441d9b4c44274fe170c39fc76e3effd6d6ebe7ac063965
clan_battle_2_boss_data.boss_thumb_id 11060105 bae4d33d3bef214952d22b079c3cad24878e657a604c5693446aa7aa38b37a50
clan_battle_2_map_data.wave_group_id_5 1 f639f693fd6bd62a047be6d044dfbbf103d11c0c7ef5f39b8e25d1d1591af935
clan_battle_2_map_data.wave_group_id_5 257 bfb2a3a618395ecfdd8ae98dd865b40b4219cdb6a7e8559b9f6efb7b9240f22f
clan_battle_2_map_data.wave_group_id_5 512 7bd5d4511468c95d9b19eaee0fbb1d1c8e4cc8348551ba42afb79f03d20b0a44
clan_battle_2_map_data.wave_group_id_4 1 a0de8f3953bcb32b5b5d61edb9d3989fa995ba2ddbf019cb207033b01ba9bf27
clan_battle_2_map_data.wave_group_id_4 257 1a60745eba1dbb71d6f2ab682f9ffb89a49cdda1da6042736438596fabb9cc37
clan_battle_2_map_data.wave_group_id_4 512 d1c82163168c0de7e2cf04fc5583846c4a3bfa5a08985c7fabed0e16f0c9ccf0
clan_battle_2_map_data.wave_group_id_3 1 35559221f691b34f14a7446d6d958d45668105e4a205fb81bbc7744051ce28ed
clan_battle_2_map_data.wave_group_id_3 257 66e83e94a00580828bac826accd73823636a9530e029e399e9894e00c7979ac8
clan_battle_2_map_data.wave_group_id_3 512 1e7e09edef5f38af419099c61d87e534358c9a6a602738bdae3fc2e6df010b3c
clan_battle_2_map_data.wave_group_id_2 1 90ff9d95c6b49f7f74f020d095f40b36a1076ed04ed795f07b792a61751b0a11
clan_battle_2_map_data.wave_group_id_2 257 b0be788af09326353606249a03bf5340ec2c4572969fef425e1bd1961e1afb30
clan_battle_2_map_data.wave_group_id_2 512 84708aae84ddd6ed05e1c2b588591c072c1ef440473566710cf7ca29e7280782
clan_battle_2_map_data.wave_group_id_1 1 ceeba3c398736a6edd0ff7150b298541f4a48a939e4417796336f95868356308
clan_battle_2_map_data.wave_group_id_1 257 942ca1b54e9c54b216b8536faa4fab5f3f9b0eee16f9759cf5366fa7fb2edc7f
clan_battle_2_map_data.wave_group_id_1 512 9d9dbc9ce9a8b8877a648f3423b9435052d2f58e6777acf86f59d5ffa6b5a46f
clan_battle_2_map_data.clan_battle_id 1 2715a301903d57fc759797e655fc1bd2e02b3b895874fa87ea5a6f4f65f0eb72
clan_battle_2_map_data.clan_battle_id 257 920261990953fd60e302780d002fec015f1d9ba7472fcd92b29882661e2f75f3
clan_battle_2_map_data.clan_battle_id 512 907d5a37fa783ab0275e69dee4b6510a5b8b8feaf703b6ef46e24d45ef22e2cb
clan_battle_2_map_data.boss_id_5 1 69f7a6334c0e5b6dd678b2df7d32d568cdc8f366ef6831bdd84fc9f2f6eaeb49
clan_battle_2_map_data.boss_id_5 257 6fd61f716c391f8c3ec9075376cfe48bf3b30288da0a64653386d4e4123e681b
clan_battle_2_map_data.boss_id_5 512 612bf4c6d073fedfe9257217ccdb093d7c8a5bf0beed2d9891145b6b34546ddb
clan_battle_2_map_data.boss_id_4 1 75bb77efdf826f7762559112c4cfd1c17f2fd0e11d2cdeaa9c4e887c72be6efc
clan_battle_2_map_data.boss_id_4 257 00e3866a67709da0e955c2f357a2163b6571eb81de6622f2b6338b6cc203efe0
clan_battle_2_map_data.boss_id_4 512 aed05facf8bf15ea5d9375a92ffe219be4b5bc5b890abdcdbee16f2653186566
clan_battle_2_map_data.boss_id_3 1 cf1785ee4ce68bdbe49c01d64c318814ef5d48c054ab40610d9aa21865ddf506
clan_battle_2_map_data.boss_id_3 257 931acb786f98aaa0bee6bf730a2b1502fad733c7f11b307066ffe1021a263df6
clan_battle_2_map_data.boss_id_3 512 b4836d4845b6113bfe13b115adce7335ec2c5eff605ed17a60eedbb24746c570
clan_battle_2_map_data.boss_id_2 1 14b35cc99d66d265197eb03bb0635cdb101700c49c3d4151419916c3435e55c2
clan_battle_2_map_data.boss_id_2 257 f0e6e758d5a2f3990207c1595460ac417695d9026452ba8d898cd0da1d368d06
clan_battle_2_map_data.boss_id_2 512 5c2eda9a9343bf25874118815ae9a56ef299989ce2f2186f0dc0be2b9f37aee5
clan_battle_2_map_data.boss_id_1 1 acf9b8efaa53e92fa2e38ec20226e1d22aae7a790c066e5da3a8bd3cd0e2035d
clan_battle_2_map_data.boss_id_1 257 2896451e2d0c504b58a79cd26502dbfed09fdf0d143c6106e0d9cdfe26b7a097
clan_battle_2_map_data.boss_id_1 512 80507ccc073bbd59c53a31a8c1d2476a0f4c5e054190a8f247235c349f29fe5b
clan_battle_2_map_data.phase 1 3f22d6d875f4e1635c6b9f02ac6ef85c76fa33ca7a7593ea6bed1ef2c9997414
clan_battle_2_map_data.phase 257 8acba4dbd962f10b998aa6bff7439ee3bc617af95a05cc3ebaf934d89081b6f9
clan_battle_2_map_data.phase 512 1c38fe7d410f49cff38f075b9a4d75effd4179a34224a37ce6a5f09b2687e148
clan_battle_archive_clan_rank.rank_to 1 3f22d6d875f4e1635c6b9f02ac6ef85c76fa33ca7a7593ea6bed1ef2c9997414
clan_battle_archive_clan_rank.rank_to 8 44c9290864511d2bb184b1389d2d0ee0a6823b9e6dca22abce47a8640cf50163
clan_battle_archive_clan_rank.rank_to 14 33468ce01e3c0d56976d6f91ee83e2c2b352de5e74001cb8d3e549b349bdedec
clan_battle_archive_clan_rank.rank_from 1 3f22d6d875f4e1635c6b9f02ac6ef85c76fa33ca7a7593ea6bed1ef2c9997414
clan_battle_archive_clan_rank.rank_from 8 edd4ae7054dd4df29fcfaa199df1f10f74ae0865b5c3bb2c5733b3f5d430e12a
clan_battle_archive_clan_rank.rank_from 14 b7db8be7a5d386d2a01de3080fda62845152fa4ca4d5c61517aaf3cbae7b79a5
clan_battle_archive_person_rank.rank_to 1 3f22d6d875f4e1635c6b9f02ac6ef85c76fa33ca7a7593ea6bed1ef2c9997414
clan_battle_archive_person_rank.rank_to 4 ce17c2097404593e0dc50e0f54096ee2126fa3115a5f671e05e8c71e484464f9
clan_battle_archive_person_rank.rank_to 6 f84903d0a0ad199148fa3f095efa9d449c3a83176d9789318d02ed8b11adc456
clan_battle_archive_person_rank.rank_from 1 3f22d6d875f4e1635c6b9f02ac6ef85c76fa33ca7a7593ea6bed1ef2c9997414
clan_battle_archive_person_rank.rank_from 4 498eabc74a83b1359a5b783eba4bee53ef5e030b98d46eb519fbcd49abce1d69
clan_battle_archive_person_rank.rank_from 6 5645aec3d9660fb7017a93d006046ae08d6f6016cf9366d4892e50000339797a
clan_battle_boss_fix_reward.reward_num_2 1001101 0de8a18c75eb423d5c00b020f4e83646d84b857ef023c76c1158676c631bf1be
clan_battle_boss_fix_reward.reward_num_2 1003101 d35b3c9405a81dc58dfbaddf647ecf1f979e1f60ee587d55524f56c685bd6127
clan_battle_boss_fix_reward.reward_num_2 1004110 67d8d6d03988dd7167e77d1f5b670ee8e4915b70653c272851d17c4bdbee5e26
clan_battle_boss_fix_reward.reward_num_1 1001101 0de8a18c75eb423d5c00b020f4e83646d84b857ef023c76c1158676c631bf1be
clan_battle_boss_fix_reward.reward_num_1 1001102 7a459e4867278d6edbc3afe08e61f58745a41de02919d25dcf03cd08f3604a41
clan_battle_boss_fix_reward.reward_num_1 1004110 757be1c2297db6a4c468116ae7277e8a3daadc7e5219e83ed6bdfb2ddced5f4a
clan_battle_boss_fix_reward.reward_num_3 1001101 4e78f42f8984b554ea9b1b7c3dc1ef72a0c19685cf5c9a1a847b298b46c4871b
clan_battle_boss_fix_reward.reward_num_3 1003101 dccb1ec4b6f0806738478241f76374e67b7469c0c636cc0486c5de1f2b678a77
clan_battle_boss_fix_reward.reward_num_3 1004110 536ccafd80efe2a663511e585a27da8b3a0f7ce990d34a979eb2d53bd075c15d
clan_battle_last_attack_reward.reward_num_1 1001301 1e25117a81370278a782898abb88b5fcf96a898bd023ec138380c4468f68ae61
clan_battle_last_attack_reward.reward_num_1 1001302 948f58e3ce6de7e48387b9476ff72436563cfbfcdc5da235e374d0d35f46d62e
clan_battle_last_attack_reward.reward_num_1 1001303 240cd968d34e9ce2fb14fc72b8475296b0e4d29ded048f4af86f6b1d8bd2f9aa
clan_battle_odds_data.odds_csv_1 -1,3100101,60 479993b134b5048c99b7beda40e597473125b6a159c9521188a05d5ccece74cb
clan_battle_odds_data.odds_csv_1 59,3100104,30 5a3f579c8b18afc489f3990196aac976846f1fe549308d6bb667d03c54ad65fe
clan_battle_odds_data.odds_csv_1 389,3100201,380 d2d4ce7a9ee3d06956676fd46a1b762875ddc0e70777254116a3dae34e6312a0
clan_battle_period_lap_reward.clan_battle_id 1 2715a301903d57fc759797e655fc1bd2e02b3b895874fa87ea5a6f4f65f0eb72
clan_battle_period_lap_reward.clan_battle_id 296 ca9de7a72ec717002e3ddb3759a3b2ca3077c0b0ddb860de1142c4802592ad66
clan_battle_period_lap_reward.clan_battle_id 591 b6d9c895d77e673d39673026cc3f3dfc75ad1861cdea17d5c3bbae2fc53364de
clan_battle_period_lap_reward.reward_num_2 1 7a2b2542815a1b10fcdcd8e08ca437092e77e065aeb00a2d7e9c1330527188f7
clan_battle_period_lap_reward.reward_num_2 296 d3afc79ad4f6447d4767908ec6f195f0bec8ed9c0c2afae18e631e2a05227f4b
clan_battle_period_lap_reward.reward_num_2 591 79cc1731638e840fa6ef6e01f71a8ecd6f5021c14375d08475d0eef22546fbd5
clan_battle_period_lap_reward.reward_num_1 1 7a2b2542815a1b10fcdcd8e08ca437092e77e065aeb00a2d7e9c1330527188f7
clan_battle_period_lap_reward.reward_num_1 296 ab452505d77e8979a82fab9a277c420f98e2310b6f6c337dcc28cf13d25e5bca
clan_battle_period_lap_reward.reward_num_1 591 c9814a0c27c4200ca15b563808da71d5b481180974d1e65d0df053761b25166a
clan_battle_period_rank_reward.clan_battle_id 1 2715a301903d57fc759797e655fc1bd2e02b3b895874fa87ea5a6f4f65f0eb72
clan_battle_period_rank_reward.clan_battle_id 574 d51c0810cd0b5dcfccb8f81f372e1440130ed857caedeb6a0ee548d02b418256
clan_battle_period_rank_reward.clan_battle_id 1143 b985b6860747516a188ffbe455d9b729cf7d0b85dad134d9d2a38d671b906c30
clan_battle_period_rank_reward.rank_to 1 b10f6285b7a31102d191a7f4ea6812baab6f313d257a92154487a5988ac05cae
clan_battle_period_rank_reward.rank_to 574 db29b6939583ada4d16ae370a6832985827d2e0f4d81372b75578874e7df6a7f
clan_battle_period_rank_reward.rank_to 1143 a038861e7788f9bb96a55219142ecd5d8e6f1a375b1865eba532eaa175280ca4
clan_battle_period_rank_reward.rank_from 1 3f22d6d875f4e1635c6b9f02ac6ef85c76fa33ca7a7593ea6bed1ef2c9997414
clan_battle_period_rank_reward.rank_from 574 9fc9b40d72f3b97a38dd1fd158a944c340a47c6fe63ed6e77f685d03bd760cb3
clan_battle_period_rank_reward.rank_from 1143 17e8dc93ffeccddfe1afcd75696fba28a3e5441f4b47efc69d5681a1209558a6
clan_battle_recommend_data.level_to 1 f1f5fcfaef9af88a746d6506027c4333cce6cbb6b3ea61eedd4486427be6867b
clan_battle_recommend_data.level_to 5 4698056b892d891f5fc9770b2250512cf6581e79b30656ac5ca81e35d0e99be4
clan_battle_recommend_data.level_to 9 2a2af2c6977e4cccc3f33ae1451e693b3749f80be2e543e57432b7ffe1c01d22
clan_battle_recommend_data.level_from 1 ac2264c2b181687108b48c7bfb689f5d490f461f9e40ab8a3d5c6b65cf586cd8
clan_battle_recommend_data.level_from 5 8bcfe68be77bcf1a96fd65035c08344085fa5fb4b80fd7c555e6ac0b9884e69f
clan_battle_recommend_data.level_from 9 95f6c7066e9e82d7bafc3d53d1978aa01e20fc6451f12274e652acafb81f029c
clan_battle_recommend_data.recommend_group 1 3f22d6d875f4e1635c6b9f02ac6ef85c76fa33ca7a7593ea6bed1ef2c9997414
clan_battle_recommend_data.recommend_group 5 8623917150fab739f5dbc1fad86c89266d22e52a99a35d61703c24e2c45daccb
clan_battle_recommend_data.recommend_group 9 dd621f222e02c15f35f3fc84617933187b68de36c60f599d6b4d3d930d53143a
clan_battle_s_boss_data.result_boss_position_y 10170101 72798c7a8f192ee6d978b4a26e7622c954ad789b20c6aa5f9cd8e566a1e79ec3
clan_battle_s_boss_data.result_boss_position_y 10170102 509a016f83c1bcc3a2966a5480f4027504091af3a24afc0beb489485bad855b1
clan_battle_s_boss_data.result_boss_position_y 10170103 07d172ebf0d8fbaa7a0af097b69f263fc9228c3a735dfb40e4d02e5478424627
clan_battle_s_boss_data.clan_battle_id 10010101 0fb32f45fca121c450e7b7dd72e748ae795725079a881221baf75c1afd0c1313
clan_battle_s_boss_data.clan_battle_id 10530103 7f68548c658e5b6f546e89224d2e02cdcba7a7537e153453cad1af0d226844b7
clan_battle_s_boss_data.clan_battle_id 11060105 54cf007a45bfdf7e5f380f69fbb4526dd6c014c9049546c141888408b9dbdaff
clan_battle_s_boss_data.scale_ratio 10010101 c0950c67be1b53bdf98543ff012cc6827c9cd847ea8b6b597257f23dd9dc663d
clan_battle_s_boss_data.scale_ratio 10530103 e81aec30c5cdb5ef20316d8c0a5978c834c44c819bea4701c39070a273e8368d
clan_battle_s_boss_data.scale_ratio 11060105 268ab7e75a8024232de6d7dd54f85212caf76d95bfa07b482e79d8caf910528c
clan_battle_s_boss_data.order_num 10010101 9d1c8e0db853571a7269f1dc7d7773548e573ed41d739991cadd0e212ae57606
clan_battle_s_boss_data.order_num 11000104 96ba75457dd6d2752fcb20d8f0cea568dc47df8c643d0ab536115486d5f5f921
clan_battle_s_boss_data.order_num 11060105 bae4d33d3bef214952d22b079c3cad24878e657a604c5693446aa7aa38b37a50
clan_battle_s_boss_data.boss_thumb_id 10010101 9d1c8e0db853571a7269f1dc7d7773548e573ed41d739991cadd0e212ae57606
clan_battle_s_boss_data.boss_thumb_id 10530103 0d35fd6fb15d6e5565441d9b4c44274fe170c39fc76e3effd6d6ebe7ac063965
clan_battle_s_boss_data.boss_thumb_id 11060105 bae4d33d3bef214952d22b079c3cad24878e657a604c5693446aa7aa38b37a50
clan_battle_s_boss_fix_reward.reward_num_1 1001101 0de8a18c75eb423d5c00b020f4e83646d84b857ef023c76c1158676c631bf1be
clan_battle_s_boss_fix_reward.reward_num_1 1061110 dc6355710e555604e8e7edbd5ca5a78ed87c2eabdc3f68bfe200be627493069d
clan_battle_s_boss_fix_reward.reward_num_1 1106116 e795c7adbda423a05d989f2a8f7d896afec214691470d02f3be1a7d54867e3c6
clan_battle_s_boss_fix_reward.reward_id_3 1001101 c72a6958af2ca3c0e7ff575d5dcde74ff000c883c6b7719ac19906e0a460e084
clan_battle_s_boss_fix_reward.reward_id_3 1061110 48579b78e7c9463b6a2009ec060ca3a9647f835d19652e8c82900d00b05191c7
clan_battle_s_boss_fix_reward.reward_id_3 1106116 18b9c3bcc4dbcd36592dccd08ec3202328510574212f621d537b77f888e2600b
clan_battle_s_boss_fix_reward.reward_num_2 1001101 0de8a18c75eb423d5c00b020f4e83646d84b857ef023c76c1158676c631bf1be
clan_battle_s_boss_fix_reward.reward_num_2 1061110 91b4573d40107fa49c9cf0bb583f11c46094c3fc22793bd3afcef97ecff353f3
clan_battle_s_boss_fix_reward.reward_num_2 1106116 18b9c3bcc4dbcd36592dccd08ec3202328510574212f621d537b77f888e2600b
clan_battle_s_map_data.wave_group_id_5 1 f639f693fd6bd62a047be6d044dfbbf103d11c0c7ef5f39b8e25d1d1591af935
clan_battle_s_map_data.wave_group_id_5 203 12a203b718e9b02782eeb6c552728af377960d6ca0513a8ac25b5d96d14d097f
clan_battle_s_map_data.wave_group_id_5 403 50e8c7cb755cfc3a9f53e92b664fffff1870d5e824bb9d33984663feeb12b522
clan_battle_s_map_data.wave_group_id_4 1 a0de8f3953bcb32b5b5d61edb9d3989fa995ba2ddbf019cb207033b01ba9bf27
clan_battle_s_map_data.wave_group_id_4 203 171339c5a0c1dfcd34d6b48e2a88fa0b8b92652fc9297e9497cdac998ce799e5
clan_battle_s_map_data.wave_group_id_4 403 8a9a63cf69a2439abbd577d12c2e9d1f6ddda65ddf932775768698cb58292b4e
clan_battle_s_map_data.wave_group_id_3 1 35559221f691b34f14a7446d6d958d45668105e4a205fb81bbc7744051ce28ed
clan_battle_s_map_data.wave_group_id_3 203 2f4198543b7b671d40114add94c1d0ac78a7c77d8021ba1b1df3f6347188870e
clan_battle_s_map_data.wave_group_id_3 403 1f4b5a465f55b85bd3c3fc58029f9e2e8a4e3e8796e6fea0234465d1320202fc
clan_battle_s_map_data.wave_group_id_2 1 90ff9d95c6b49f7f74f020d095f40b36a1076ed04ed795f07b792a61751b0a11
clan_battle_s_map_data.wave_group_id_2 203 fde5934c9432f7d236d2e22b9faf124ea082dcef8c7c7cad1aaf9a5908f3ed17
clan_battle_s_map_data.wave_group_id_2 403 fbe68ea4918d5e199a17cb660ea9c80e0a7fbc23f2f48f19dc04cef8f09fb410
clan_battle_s_map_data.wave_group_id_1 1 ceeba3c398736a6edd0ff7150b298541f4a48a939e4417796336f95868356308
clan_battle_s_map_data.wave_group_id_1 203 ad19d9fcc5bca1522968a6f4b0bb9176d3837fead603338b7ebde84f28dac5a1
clan_battle_s_map_data.wave_group_id_1 403 d767a30ff174ec57bb641d47a5805d2867c2fc993732c6de18b8327eacce2053
clan_battle_s_map_data.clan_battle_id 1 2715a301903d57fc759797e655fc1bd2e02b3b895874fa87ea5a6f4f65f0eb72
clan_battle_s_map_data.clan_battle_id 203 5f9db387a2a532956307a013da2fca4231f29c3d9d8a360f6901fdc9279ae5fa
clan_battle_s_map_data.clan_battle_id 403 1b3168bb404f8712e9e64d0c934d96dccd9f89317111cf1d06a849ff091fc091
clan_battle_s_map_data.boss_id_5 1 69f7a6334c0e5b6dd678b2df7d32d568cdc8f366ef6831bdd84fc9f2f6eaeb49
clan_battle_s_map_data.boss_id_5 203 51d89e87e74ba66b51c30834499ac9eb5724605f98b33f0c788a1c3b38b7dfc6
clan_battle_s_map_data.boss_id_5 403 a718c69493b514abc976c35bb965ab1b098e73dbd5e171792b82f956d959164d
clan_battle_s_map_data.boss_id_4 1 75bb77efdf826f7762559112c4cfd1c17f2fd0e11d2cdeaa9c4e887c72be6efc
clan_battle_s_map_data.boss_id_4 203 f1a4554684e09c624f2d80995e7991c6478fe66b8171d5022dd014150e60ad1c
clan_battle_s_map_data.boss_id_4 403 921e508d7f84180a4b4accf0a8180fc563a45faa980cf721a63abfdb7f809ae7
clan_battle_s_map_data.boss_id_3 1 cf1785ee4ce68bdbe49c01d64c318814ef5d48c054ab40610d9aa21865ddf506
clan_battle_s_map_data.boss_id_3 203 088c574d66f5b990861d9b8628babcb6cabf8ea3f2adcf3437221b6a1eabcd43
clan_battle_s_map_data.boss_id_3 403 1ca579e0b35058749675c1a8326a91b6993da359055880fef4ef5daf5db0b354
clan_battle_s_map_data.boss_id_2 1 14b35cc99d66d265197eb03bb0635cdb101700c49c3d4151419916c3435e55c2
clan_battle_s_map_data.boss_id_2 203 80beba4b82847294eac7305f0586bf73f58c9b79da638413dd304f5d3971be1b
clan_battle_s_map_data.boss_id_2 403 4fe06a49c8a799f9b619242f4c8a082ff666dd2bb696dcaca5b4e789cdecb344
clan_battle_s_map_data.boss_id_1 1 acf9b8efaa53e92fa2e38ec20226e1d22aae7a790c066e5da3a8bd3cd0e2035d
clan_battle_s_map_data.boss_id_1 203 b8907c5970fbb9602e240ebc814e5ead0828ab518151cd60fb57cfcc85becfe6
clan_battle_s_map_data.boss_id_1 403 87f0844ba320eca8b1f858d19ab1ddf7d2dac6b10141017d0a2b8c1db1d5b827
clan_battle_s_map_data.phase 1 3f22d6d875f4e1635c6b9f02ac6ef85c76fa33ca7a7593ea6bed1ef2c9997414
clan_battle_s_map_data.phase 203 75b82b7cb5ee10e2ce20fb12151883039c304de079dd3a5d545480841d97e60b
clan_battle_s_map_data.phase 403 fe9a4274db9ccbcd7cb3a596b9e4fc379868b748cf09492fde37f4d4bea0f1b3
clan_battle_schedule.start_time 1001 78bec857b2038313d6cbad372fc7393d695806c26c1db546038ae46639a219f2
clan_battle_schedule.start_time 1054 f78a771a8605f9500c40c647a9fd7fa61008e53159bee3013b293e60d17d69e7
clan_battle_schedule.start_time 1107 0224c0c80ce0d235c70700d77e628f10dd771fed25031c7a4b899ac1e79d3c0e
clan_battle_schedule.mode_change_start_time 1001 1297575ff95c2ffc6e1d9712e725c2d11671b7359922a511d24323b1fb121cbc
clan_battle_schedule.mode_change_start_time 1054 60fb8ae4676794dc23b2f40a85cc8ac49c3394e0589ccee4ecd6f20c27d66487
clan_battle_schedule.mode_change_start_time 1107 7fd6b361b270220f03048a420c2544b0723da6cb8fc723a88e1d93557c6f393a
clan_battle_schedule.mode_change_remind_time 1001 783e8d29bd5867f1bf66f9a7b806905e7400cff0083ac06041ca5a4c7c324d06
clan_battle_schedule.mode_change_remind_time 1054 7775bcde976fa4c7444191a627e5e528533e1bdd76df3226aad74c05084fc956
clan_battle_schedule.mode_change_remind_time 1107 acacfae997d651d0f0e4a2e79c1bbb00bb3c96b2abc4bfa73bce1a0ae801b3f3
clan_battle_training_data.map_data_id 1 b7e14985090fb4653d1fe1a56341a72eaf3722c098dce487716373657c9f7688
clan_battle_training_data.map_data_id 149 3c580131a8ca3073c61bd16c2ddda25ce54b63b1a293ed9c3a6f5891fd9f2e35
clan_battle_training_data.map_data_id 296 d87af8bbcf76415a909bcc49d3f2d9e9fd1b0d91b4ff95637cff92f79029eaa4
clan_battle_training_data.training_id 1 ed8b2719f9c418ce911a3996330d282e660f26316dc930840d3f8515417a455e
clan_battle_training_data.training_id 149 468bf44bef69b46d46f4d4dcc7873c1b5880b1b8ee7698b44b6368affbbf8185
clan_battle_training_data.training_id 296 a64497e12fa4d7c2edcfaaca002395ae377ecb1585f2cad391e0b181ec806c37
clan_battle_training_data.phase 1 3f22d6d875f4e1635c6b9f02ac6ef85c76fa33ca7a7593ea6bed1ef2c9997414
clan_battle_training_data.phase 149 908775cff3574ae965c28c7a93fc9dc5ff89686f1de9ba9dbde5b3c3fba36bad
clan_battle_training_data.phase 296 01c4b2600f6cd6123cc52374e67e26784cae84be58325fc726901d4d49d96419
clan_battle_training_schedule.interval_start_time 1038 48984d16f6128b931950508617508612f32cf140d66bf486ebb689ed5ae7c408
clan_battle_training_schedule.interval_start_time 1073 594498097ea235101f34568ba71eb8e834c055d7d7ba64a10ffbd2b575d92f94
clan_battle_training_schedule.interval_start_time 1106 5090dc7685a6e0920476bae3073367922130d0ee6b9538e841d6a53589d11762
clan_battle_training_schedule.interval_end_time 1038 a7e05abcf37dfd6a40a35c81d5c21b4d48a8b28d5c45c943731f508bb616cbb7
clan_battle_training_schedule.interval_end_time 1073 1a7bb1e512eeb8473a4ac02430ebff4b5b4be835e0a1fa563e50aea3ee1dd090
clan_battle_training_schedule.interval_end_time 1106 de38632163573899e68b327897a64a1a83c667660b4eb6b3a12bc326bb1b9b13
clan_battle_training_schedule.clan_battle_id 1038 643d5d01c65646c8489e3623f4eb903406ddd1b2af5d010c9e46fb6d591fd31c
clan_battle_training_schedule.clan_battle_id 1073 853d56c99bcefc935af6bb4c4e1612a97be39adc1005d61ba7b4765d49ebbb26
clan_battle_training_schedule.clan_battle_id 1106 75c35a7a00da8a2f83c3305d327bb7e9b03605ebfe1378e4987f2c95ee3f3676
dome_mission_reward_data.mission_reward_id 1 b5a07ca2170c76837b090b51e9a1443ce2c58b7a070ec905646e53cec3e0aad3
dome_mission_reward_data.mission_reward_id 397 2da2391cb991cd34f3d5bcae34aabdf176828ab487d863194b36ca17d9bbdda0
dome_mission_reward_data.mission_reward_id 793 a3ca7c70c574e8abcc92fabaf3482481d22e805374efa2bdd4ee07ae74ca3d50
dome_mission_reward_data.reward_num 1 88aff565ef73e089a3a9d94a88b5b6b20a4c6fefc8a4c02fed6b02d7a959e2f2
dome_mission_reward_data.reward_num 397 359cb9f2194c7c939fad6a772533e2c90c9cfe901f518f306c21faf031e1b25f
dome_mission_reward_data.reward_num 793 306682f6ed25db824156aa7f7cb15f729f9faab56af04b1d1c758247a83c9e5c
dome_mission_reward_data.reward_id 1 ea3bb927d01e16174f49c8af53338f4002a122028365ad828a0ab72886c8e852
dome_mission_reward_data.reward_id 397 dfbc21e304a63a94e76eac58272a325bdc2bdc15f2838ea532b241aa1d263855
dome_mission_reward_data.reward_id 793 bbe70ec996b7e5e2037ef5efa659a18b059966927d02581fad6bf23f71745311
dome_quest_data.display_unit_id 1001001 5de99355556e123726ffaf4a3975fa26859867217460eac9284cad2615025d6c
dome_quest_data.display_unit_id 1013014 9fb79f10406ccadc6fd5d2fad230dbc50b8571456931f0b4332bc96d663bc2a4
dome_quest_data.display_unit_id 1025021 54116fc83a4c99423c8d0cd774761c1fbaa11d30a44b4671a8b804eb381257d9
dome_quest_data.schedule_id 1001001 25726fae762a8770ecea360446fd6bc2dae11b28c959bdb01414a8cb10120d52
dome_quest_data.schedule_id 1013014 ff037d54a4a1d0378d0516c3ea60412e91ecf4575bafeda09b2844f2296bcbdd
dome_quest_data.schedule_id 1025021 77217ce731ee0ffeb48fff14a1a7eb22e69957db5660b0463f19b1658a2c7548
dome_quest_data.battle_effect_id_2 1001001 14f1f53c1db90b28ea3d7c5b0ef81d1bb11ef0c0f682d6239e6c2a4735f5d1c0
dome_quest_data.battle_effect_id_2 1013014 65063dd37a693fc67743918235999867bce2d3b08c9a4dc81eb139edcbf80bcb
dome_quest_data.battle_effect_id_2 1025021 f9a86f2d73c39032aebbe1b9d3c85c4b4218d1791f98d02afc1d0fd542549d9b
dome_quest_data.battle_effect_id_3 1001001 14f1f53c1db90b28ea3d7c5b0ef81d1bb11ef0c0f682d6239e6c2a4735f5d1c0
dome_quest_data.battle_effect_id_3 1001010 cf5d112b7ed42fb45a3e9110a0a66b37e1c27bad7672cac1aa91c91a6a5bc1ad
dome_quest_data.battle_effect_id_3 1025021 7439ff56afd09a8658f2a477818846f62fa42d36cc55c9ad85550beb37fdbcfd
dome_quest_data.battle_effect_id_1 1001001 806eece1d1fdeb28913f2ecb3ceec024fee9ace504610ed47231e8dd1d081e25
dome_quest_data.battle_effect_id_1 1013014 c0e9f48e3889f012c134eb436aa9076ab60dfc487c7bd3bb6984724bb4be6cff
dome_quest_data.battle_effect_id_1 1025021 1400c6a70a043e671df7a837c8f9bc0aed044068b59081b2c3458c0eb9f07bb3
dome_quest_data.challenge_id_2 1001001 9682672c45bfe836e76d832b7e98d2852aeef410ba2195bf91c4225bfae24350
dome_quest_data.challenge_id_2 1013014 09e5e11dac2330432fb9c1a1480e22b6476909212b751089918eb6c736476e81
dome_quest_data.challenge_id_2 1025021 da9089f71f2e41d937460b3bde3b4c318e0668c45e0327fb90a5d8e5198b351c
dome_quest_data.challenge_id_1 1001001 34fe9333bb861f9d0117de27166d35799223771ca70339ec8665539f24cce2bd
dome_quest_data.challenge_id_1 1013014 0832132f650c4d0812cd8da6ca58674a47269a4d7c8d41b74786791c65ee65f7
dome_quest_data.challenge_id_1 1025021 d9492e26ba6fc85b534e0f94757bd0948c48c7378018b6319c1a737ce807fd29
dome_quest_data.challenge_id_3 1001001 810a6359988b1a1ab99d263553bbe585570294c0a868888f8e31d70d19aaef81
dome_quest_data.challenge_id_3 1013014 1090e3468fb3c8632aefb6a59930b52709e0d9258a02ff705d353666d22957c2
dome_quest_data.challenge_id_3 1025021 fbc8e3829617b9b4f67af199282d128ec1a9b87a0b4e40668ef2e01c3d4c4545
dome_quest_data.battle_effect_id_4 1001001 14f1f53c1db90b28ea3d7c5b0ef81d1bb11ef0c0f682d6239e6c2a4735f5d1c0
dome_quest_data.battle_effect_id_4 1001016 467c2c811283e592b1c45be4adea9b8c820fb7629e59f7ac00c0a49e6f7bbbae
dome_quest_data.battle_effect_id_4 1025021 7439ff56afd09a8658f2a477818846f62fa42d36cc55c9ad85550beb37fdbcfd
dome_quest_reward.reward_id_5 1001001 a4f03dbb1c144a2646072a4445f3dc4ec213907ccf2703e68fc5f7478d64f0bf
dome_quest_reward.reward_id_5 1013014 786905a65c2ee4c96fe872f6f7bb500b2bca18797cf51303bbbfa18ff06ae53e
dome_quest_reward.reward_id_5 1025021 7439ff56afd09a8658f2a477818846f62fa42d36cc55c9ad85550beb37fdbcfd
dome_quest_reward.reward_num_5 1001001 0d8a3a901c95a7376205191277f15fa89b74fd31f40dc5a783fde56f75b46146
dome_quest_reward.reward_num_5 1013014 fdd9a94c5425c77e4f71118cd382e4aa2b0def8cd8d9c7a2133b6976fd7e76f4
dome_quest_reward.reward_num_5 1025021 7439ff56afd09a8658f2a477818846f62fa42d36cc55c9ad85550beb37fdbcfd
dome_quest_reward.reward_num_4 1001001 59e45dfc1aac7c3765a95a20c9d05cbae41c275dbf6966c7596758f072a0b690
dome_quest_reward.reward_num_4 1013014 622a5bfa7f0dfb6d09ec1e173a58232af57651b73c6c62566f4f5f2374843624
dome_quest_reward.reward_num_4 1025021 cf8df691bca6cd2a1e4f622caaae7a509d950560abe46106d60d44e918de5a66
dome_schedule_data.start_time 1001 2d1d0eaa15413a212e7ac7a07edb930f8437c5cbd57527e3e733a80bd4800b66
dome_schedule_data.start_time 1013 4f738bdb2b1c5580e21e54a01eebd2351ba5ff406f635524bbf6b7b4a006561c
dome_schedule_data.start_time 1025 4966d529373e00869c6ba8ca20e89706d74fededb870e437ebbb918ce3fedca8
dome_schedule_data.end_time 1001 93f73403b7a83b15621b5c97ff65f6b2a7cceafa8aeb09b6c900fa719e4d9e33
dome_schedule_data.end_time 1013 de1b2dbcd335ca0c0d495c7c6ae715f6a74ae838592285e25a973471c8c0b560
dome_schedule_data.end_time 1025 97869faf08ae30be099d3e299467f9f8c8d746611a50cb00258804569ac01878
dome_schedule_data.count_start_time 1001 e71048862e625df7ed792ced765bad633760dc016c5c291260a72fad7247d829
dome_schedule_data.count_start_time 1013 5c66e980d3e149e33f3d0eb350f94106607dc36630d13d205ea9cb223568ba8f
dome_schedule_data.count_start_time 1025 9848a370835037bff366428b1d4894cb90045839fefe979f047e82b72760f8f5
dome_unit_enhance_data.unit_level 100101 7acfb1fb3b3caeff3f3dd615217dde9105948384059a2fb0d51c9ddb890d64ca
dome_unit_enhance_data.unit_level 101705 751666dfe4c6d2c4d3798ae4b5a0ebfa9ee8bf14ca79efd1de2a60490d6a337c
dome_unit_enhance_data.unit_level 112106 03be479a98327efde811ff91307674b76cc723987f917e9f96196f59be9e913e
dome_unit_enhance_data.promotion_level 100101 e488bfd84d0362428c728a69b707a7924642ba2d3f972e0bb3c1cba3a6dad92a
dome_unit_enhance_data.promotion_level 101705 22cf18f166fe05066496249999b5735e5a38bd5f31f63b417cc146d293ddc494
dome_unit_enhance_data.promotion_level 112106 c140893e87bd350e1efac31c15daf6b3bca697ad44f69aa17198e97f28cdc9aa
dome_unit_enhance_data.unique_equipment_level_1 100101 0e2bee31749c0831bd95f6d25a500021ac16dc9a95fe97d28827e6df5a1938f3
dome_unit_enhance_data.unique_equipment_level_1 101705 46d125c117c2ea36edc748b81b30d3447039a2758c8a3172383dd42b57c2a838
dome_unit_enhance_data.unique_equipment_level_1 112106 36fecc3962b3aad5b802f564dc81331fe95212658987a19eec795bd3f6095b85
tdf_difficulty_icon_data.icon_name 1 0dd3816130da1f814f7fdf139e18735b749ca9743ed2cfd95a7a7c5101e65fb1
tdf_difficulty_icon_data.icon_name 3 5ff9ac49eb93806229720077f7cbcf7d4930b529c00361d03eeaad44379f95de
tdf_difficulty_icon_data.icon_name 5 42f70589ce69bc4122764063b21d4b5ce2b7de39a71b0cd5f22f022630be5147
tdf_difficulty_icon_data.effect_id 1 3f22d6d875f4e1635c6b9f02ac6ef85c76fa33ca7a7593ea6bed1ef2c9997414
tdf_difficulty_icon_data.effect_id 3 81e96b53ef6b10d23617ec3286caaefa081820565aae60315ccab78733478d71
tdf_difficulty_icon_data.effect_id 5 8623917150fab739f5dbc1fad86c89266d22e52a99a35d61703c24e2c45daccb
tdf_quest_data.wave_group_id 74001101 8961e2e46151e3a2d47ea920283ccabeca25abcb9eae4f763ada708fbb43302e
tdf_quest_data.wave_group_id 74005303 8fd4e3e2dc327662e027d2a1ff7748253e9e6d60246192b997067f8e63f76bb9
tdf_quest_data.wave_group_id 74009505 4b620f6b91421edb78ac96fd38a5f0c9fcee47694221569686e36760f1a8861d
tdf_quest_data.reward_group_id 74001101 2768ad39dcdfd2b07ba5bb725b7290465d09c581930718e352ec65b2c39ab05f
tdf_quest_data.reward_group_id 74005303 a4d7b04f0f0b19da3960dec6f9ef1b873ce92cde9084dbe4eb893e37d7a86ea2
tdf_quest_data.reward_group_id 74009505 fb3edc88792fc6b4bc226d10ea5334879066a6c0a5f4c972d917dccec887943c
tdf_quest_data.reward_image_3 74001101 e3fb8656fe922e97709ac3ffc3b2b323197fc82bbfc4228c57e452c7774efbcb
tdf_quest_data.reward_image_3 74005303 2b077460a43b36b4cad5455bc1288aa089138fdf39ac90cc0480a2751843ea21
tdf_quest_data.reward_image_3 74009505 0dd12bc7663cb54ef44be5970f382433fee2b8fbfb7ff19792627101b6f58e17
tdf_schedule.start_time 1001 1372517d90981182ee8463d08cb8aac6ceb75082ea0cd1a344aa85c6914edd3f
tdf_schedule.start_time 1005 14f03a6497cdd288cfec4f3ecca162335f68b56a63be8128bf7d3e76c901e624
tdf_schedule.start_time 1009 ab21b8f3efcbcc7bbd341adebb1d9135a1b1a0452ae6375588a3b9a223280609
tdf_schedule.recovery_disable_time 1001 e73c440e145b87b38687228ebba59d16ff4aaf8a39f34998871652e581d703f7
tdf_schedule.recovery_disable_time 1005 68e9ae391ec3294efbf91b9abddf4c5ff9b53b0c3cdfad1defb6c85312484521
tdf_schedule.recovery_disable_time 1009 d142634adc64f9bae567298a5ec6d00fe70a787bae10249f942b8eab8af52cbc
tdf_schedule.end_time 1001 cf213a61a37ee91e9b50cd64d6017e1a247a54901fc078bb82e8180c20fa9078
tdf_schedule.end_time 1005 ec999597aefab880967ce0bb026c404b050a368fcf52f3874ddc20b17f7c3272
tdf_schedule.end_time 1009 1e4651a7a3d5c5899f1de487beaac84834d26848136c8eafc74aca3d42c95519
tdf_top_offset.position_x 1 ec354556d0ee93c0306d84334f2798beac9c25c13d3b7645b832e86b66e63bea
tdf_top_offset.position_x 3 c9226a37c1ba42003a51810d7acebac2fda031b0829a271c15422f93a448d559
tdf_top_offset.position_x 5 d68f6a437ca981f203a571e9b8d9d5a64500039a92a8a35efa5249976aeaaf22
tdf_top_offset.position_y 1 4ff9d532cf4ed0e772be85c7f1ad998fc9668e3452d8728570d6dc7fa84f802f
tdf_top_offset.position_y 3 ab7d152d63e78d3835e994d604efa3b4000c724efe9b1c46e45883a02680858f
tdf_top_offset.position_y 5 36572b8a6aa64a0bdbdfa45d6d7ac204ea2bb49df35d7df1733119b5581a55f4
tdf_wave_group_data.enemy_id_1 74001101 7c88896f4dc1dd09444b0e6e89aab75961c5606406a0a496333140cd76186522
tdf_wave_group_data.enemy_id_1 74005303 56e6037e060d06322ac666937f2872bc32bc86a749f3a3869ec052d72ea0858b
tdf_wave_group_data.enemy_id_1 74009505 6d4e5d12f83bbad109408f76ce039796531626307862a7d54a6cc4cf2ee9d2c5
tdf_wave_group_data.enemy_id_2 74001101 e1d0c11cc74eb4a6771079f1dcf1192c36ea3e2d2ae8242f811e7da5204c5425
tdf_wave_group_data.enemy_id_2 74005303 ed4546998767d2da236ed80a72a9ace30c566b033aceef88de9911fd3076d406
tdf_wave_group_data.enemy_id_2 74009505 a701ffc62beda179d169e8aa827d852a01975a534fc5101f025ed3ea6d068b26
tdf_wave_group_data.enemy_id_3 74001101 17c49a2c6ee1d3c64284ad72792553677b95c22ab3028f622b240c123e33305a
tdf_wave_group_data.enemy_id_3 74005303 f98f5aaba5b868c4e2806a4d7b3a360cfc3db72294baa0fe7960a43cd4b6c3db
tdf_wave_group_data.enemy_id_3 74009505 607c9a366b883f2887a01100218eb180e60ac9afb301aa304808225eeed6d750
tdf_wave_group_data.enemy_id_4 74001101 e5aa4e041e9158f75741ae9f4caa97f6ab996a416546828c824fc2b9909889a6
tdf_wave_group_data.enemy_id_4 74005303 ad6101ff36972187a62efbed12e5f11cda4204631e7e9bb43dbb2488da712706
tdf_wave_group_data.enemy_id_4 74009505 dfbc20f1068c3dbad029bf86ab495a67d818a7f616e0674a0a1a24a7a3ce7551
tdf_wave_group_data.enemy_id_5 74001101 b9eead7b617a05b6788605c97be963fdccf9f9b3cc167c57ee8b216ca71e4e35
tdf_wave_group_data.enemy_id_5 74005303 ad6101ff36972187a62efbed12e5f11cda4204631e7e9bb43dbb2488da712706
tdf_wave_group_data.enemy_id_5 74009505 b3449b820946ada2a0e674dab68bdc5a83367c6b2d95fbfd4f6920d7c781cc95
```

### C. Composite numeric candidates

12 fingerprints

```text
clan_battle_boss_damage_rank.id 1001201,1,1 bf6fe18844ee807d0944b14ed692fc2189b171974c251f49f1acf3218757d7a2
clan_battle_boss_damage_rank.id 1003201,1,1 456acbfeed8506f6a6087c4cc583da26e0e9f366cd4072b529bb7ccf2e0e2097
clan_battle_boss_damage_rank.id 1004210,11,30 b2bbe37a0474f94bdfc91c482009bd59d89704d3f18c9fa878d246e539d864b2
clan_battle_boss_damage_rank.odds_group_id 1001201,1,1 ae7bbc440ef84df9a3403f2fde4c625e952bb256966f638169fb7c1746c1773e
clan_battle_boss_damage_rank.odds_group_id 1003201,1,1 e588dff08ddfaea5884b3e3e69e991f9b06af39aba281b054699f04c7169e0e9
clan_battle_boss_damage_rank.odds_group_id 1004210,11,30 1b621d7bd30cfce161c1f72483500496ef339d908165254eea31205073737a77
tdf_phase_data.reward_id_5 1,1001 4a4cf35e1c2cce66a6eaf2edd0dd5906738b1ef12c5499181069e50237811ea1
tdf_phase_data.reward_id_5 3,1005 f61a103eaebea2e92ab4deb6f25b872aabd3e5eb5c763c358889058934c9d52a
tdf_phase_data.reward_id_5 5,1009 476a3976be668f5408cf6f24e52fb6f8e59d96bce34e2ead2b88eb61282d3372
tdf_phase_data.reward_num_5 1,1001 b46fb4ffd8f0e0abe8ac31406f1911968089241044dc5835dfb21eb8f09f0993
tdf_phase_data.reward_num_5 3,1005 f61a103eaebea2e92ab4deb6f25b872aabd3e5eb5c763c358889058934c9d52a
tdf_phase_data.reward_num_5 5,1009 509e71067aba6ce65cf41af135d44971907fc7346b1722b8856efd71b2054bd0
```

### D. Quarantined series

9 fingerprints

```text
labyrinth_relic_mark_series.relic_mark_series_name 1 64d484c34555649ab9c04ff96ef352a28b8c4b3bfc19b6038ad10ea6a19d5647
labyrinth_relic_mark_series.relic_mark_series_name 3 81e76cdf70b7795d80c73c4bf3bfd5e2247f9c60bc4957765f76e9ec47f26aec
labyrinth_relic_mark_series.relic_mark_series_name 5 32dc0963c6f15ee38e27b8cafe5d7639110bc33589619897a51f16268a31f7b1
labyrinth_relic_mark_series.relic_mark_title 1 1d0d82e644f9fe65d088699a422a296aebcd92b93f5486f6516363fe7dd100d8
labyrinth_relic_mark_series.relic_mark_title 3 160a74c2d0e900737f71f20a2f7061946901d15ec5d056b4c6255a490df4d6e6
labyrinth_relic_mark_series.relic_mark_title 5 4658dc25f16a19843c6575a9c3988a254e71e3d6802c3cf5534fad49d30b83f1
labyrinth_relic_mark_series.series_description 1 f7503dae22a24832027065f9fd8564cee1e8a071fb5809a783fe18083041d4ff
labyrinth_relic_mark_series.series_description 3 989f23266170ce323d7c49a42ba0c06948fdece2e28c2c686d59d65c09652f8e
labyrinth_relic_mark_series.series_description 5 b91a579c4e178d78092acc365ef4413464585d65f2a6d9780bd2d4c583801fb6
```
