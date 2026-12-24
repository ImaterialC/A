# Mimi PR 5B · Deterministic literal materializer

25 December 2026 · [Approved v3](../Plans/2026-12-25_MIMI_PR5B_Deterministic_Literal_Materializer_Plan.md) · [Original draft](https://github.com/ImaterialC/A/blob/5736038dc4e7c3b079e21a9f96d1ab9151d141e1/Mimi/Plans/2026-12-25_MIMI_PR5B_Deterministic_Literal_Materializer_Plan.md)

[HANDOFF: READY FOR TESTING & CHORES]

## Changes

Local uncommitted branch `feat/deterministic-literal-materializer-p5b` from `5c764ea0d4cfbb7ed20895ea5a40d737297c9c1b`. Include the new untracked module when staging.

- `src/mimi/workpack/deterministic_rules.py` scopes match_literal by table and field. Python recognizes finite inputs offline. XUAT receives ordinary literal keys via the existing exporter. Runtime template placeholders stay intact.
- `workpack/materialize.py` indexes active rows once per MaterializationContext. Shared row updates make earlier writes visible to subsequent phases. Guard both stored and effective keys. Resolve only unambiguous, validated current bases, excluding seeds and recursive finite output. BSM requires bsm_parts.name. Numbered quest areas require matching ID and prefix. Uncertain recipes and names remain pending.
- `extract/global_masterdb.py` uses centralized protection for writes, clearing and sibling conflicts, including current V4_AUTHORITATIVE_ORIGINS. Order in `ops/auto_flow.py` is v4 names and shadows (including comments and emblems), Global, finite literals. Revisit finite dependents after clean worker collection.
- `workpack/splitter.py` limits automatic dispatch before binding, then defers a derivative only for a selected direct base. Manual splitting and pending status remain available. `cli.py` integrates materialization and validation. `xuat/ownership.py` recognizes deterministic ownership.
- Correction to draft estimates — `config/pattern_rules.json` contained **53** rules (49 r, 4 sr). Migrated all 53, retained **0** in the version 1 registry. The derived field census covers 18,437 matches and 9,801 distinct JP strings. It cannot establish coverage of UI text outside MasterDB. No nested preflight, synthetic status exclusions, schema change or exporter rewrite.

## Disposable audit

Used live derived DB, copied glossary and 20230330 redive_en_mask.db with Global enabled and no JP reference. Created an isolated workspace, reports, cache and staging paths. The existing live workspace was inspected read-only. Its snapshot lacks BSM. The local modified default_config.json fails BossDescFixup newline validation for skill_data.description and unit_enemy_data.comment. Left it untouched and used HEAD configuration overrides for the audit.

| Metric | Cold | Warm |
|---|---:|---:|
| Active |200796|200796|
| Global PK / propagated |30300 / 28267|0 / 0 (cached)|
| Materialized |20725|0|
| Already current deterministic |0|20725|
| Waiting for base |7712|7712|
| Existing or protected |14546|14546|
| Manual v4 skips |18|18|
| Invalid / stale |0 / 0|0 / 0|
| Ordinary pending |107987|107987|
| History rows |0|0|

1,111 names + 6,619 shadow-origin rows (5,879 names, 382 comments, 358 emblems) + 12,995 finite rows. Independent validation of reviewed deterministic output across 11,120 distinct effective keys found **0 technical failures**, including inline // checks. **0 divergent current REVIEWED/APPROVED groups** across stored and effective keys. The 18 skipped unit candidates are manual reservations. No export or runtime performance claim. Warm auto_sync skipped extraction and showed zero translation churn.

One Python 3.12 py_compile passed on all seven changed modules. The audit preceded final tightening of current v4 self-write protection and dispatch handling for linked bases and numbered areas. These final edits have syntax coverage only. Recheck with the final tree.

## Test Focus

- `tests/test_pr4a_regex_and_templates.py` — change test_plural_one_stays_literal to assert field-scoped match_literal singular/plural output. Give test_dotnet_regex_utf8_stdin a standalone Japanese positive .NET regex and preserve the negative Python named-group case.
- `tests/test_pr4b_minigames_and_final_capture.py` — retain version 8 and Global quality checks in test_global_quality_and_rules. Assert empty runtime registry and exercise migrated minigame and BSM tokens directly. In test_bsm_bonus_rules_require_literal_name_dictionary cover absent, wrong-field and accepted bsm_parts.name. Retain independent sr fixture coverage.
- Add `tests/test_pr5b_deterministic_materializer.py` covering the ledger, wrong fields, singular/plural, VERY HARD precedence, quoted recipes, ambiguous/missing/stale bases, numbered area ID and prefix mismatch, exact unit and multi-unit resolution, shadows and emblems. Reject JP, placeholder/tag drift, codec hazards and inline comments.
- Exercise protected APPROVED, human, current worker drafts, both v4 origins, preserved tables, Global force/clear and precedence, finite refresh and stale transitions, conflicting shared stored/effective keys, warm idempotence and one context scan. Verify automatic cap before binding, linked BSM and numbered areas, empty batches, out-of-dispatch and manual fallback, pending visibility and post-collection unlock.

## Remaining Chores

Chores Agent owns all test edits, scoped Ruff, full pytest, disposable end-to-end sync, staged export and effective-map comparison, .NET template checks, docs and source publication after gates. Check configuration separately and exclude the existing local edit. No tests, lint, source commit, merge or push performed.

## Per-family ledger

Every r/sr row migrated. A dash identifies a family outside the original registry. Raw counts precede precedence and protection. Waiting means waiting_for_base. Other combines existing/protected and manual skips.

| Family | Old | Raw rows | Unique JP | Matched | Written | Waiting | Other |
|---|---|---:|---:|---:|---:|---:|---:|
|chara_story_episode|sr|1635|1635|1635|1007|3|625|
|tower_story_episode|r|149|149|149|94|0|55|
|tower_story_opening|r|30|30|30|19|0|11|
|quest_stage_area_num|sr|6286|2083|6286|117|3205|2964|
|mission_main_quest_clear|r|1463|1373|1463|844|0|619|
|mission_clear_rank_stars|r|510|510|510|369|0|141|
|talent_deep_fire|r|100|100|100|100|0|0|
|talent_deep_water|r|100|100|100|100|0|0|
|talent_deep_wind|r|100|100|100|100|0|0|
|talent_deep_light|r|100|100|100|100|0|0|
|talent_deep_dark|r|100|100|100|100|0|0|
|mission_sp_boss_hp|r|394|309|394|343|0|51|
|mission_sp_boss_hp_en|r|28|26|28|28|0|0|
|story_part_ch_ep|r|291|291|291|272|0|19|
|story_ch_ep|r|145|145|145|0|0|145|
|story_part_ch_interlude|r|32|27|32|32|0|0|
|story_date_num|r|163|163|163|163|0|0|
|story_date_plain|r|98|98|98|98|0|0|
|story_anniv_ordinal|r|78|78|78|78|0|0|
|story_anniv_half|r|52|52|52|52|0|0|
|story_elysion_ep|r|26|26|26|26|0|0|
|story_dungeon_ep|r|20|20|20|8|0|12|
|mission_luna_floor|r|77|77|77|36|0|41|
|mission_luna_floor_ex|r|56|56|56|36|0|20|
|mission_pk_nodes|r|58|48|58|58|0|0|
|mission_pk_elem_fire|r|23|23|23|23|0|0|
|mission_pk_elem_water|r|23|23|23|23|0|0|
|mission_pk_elem_wind|r|23|23|23|23|0|0|
|mission_pk_elem_light|r|23|23|23|23|0|0|
|mission_pk_elem_dark|r|23|23|23|23|0|0|
|mission_pk_rank|r|14|14|14|14|0|0|
|mission_chara_rank|r|42|42|42|25|0|17|
|mission_chara_recruit|r|35|35|35|24|0|11|
|mission_player_lv|r|37|33|37|17|0|20|
|content_release_main_normal|r|43|30|43|26|0|17|
|mission_main_story_part_ch|r|25|25|25|25|0|0|
|mission_main_story_ch|r|15|15|15|15|0|0|
|mission_stars_total|r|529|21|529|529|0|0|
|mission_coop_players|r|19|19|20|20|0|0|
|training_mana_lv|r|20|20|20|11|0|9|
|training_exp_lv|r|20|20|20|11|0|9|
|mission_event_quest_normal|r|3260|30|3260|830|0|2430|
|mission_event_quest_normal_part1|r|202|25|202|20|0|182|
|mission_event_quest_normal_part2|r|202|25|202|20|0|182|
|mission_seven_quest_normal|r|50|10|50|50|0|0|
|mission_seven_quest_normal_part1|r|37|10|37|37|0|0|
|mission_seven_quest_normal_part2|r|37|10|37|37|0|0|
|bsm_parts_bonus_hp|sr|1092|1092|1092|0|1092|0|
|bsm_parts_bonus_atk|sr|455|455|455|91|364|0|
|minigame_total_score_pt|r|61|25|61|61|0|0|
|minigame_total_score_plain|r|20|18|20|17|0|3|
|minigame_archive_unlock|r|6|6|6|6|0|0|
|bsm_mission_bp_total|r|10|10|10|10|0|0|
|unit_name|–|–|–|1129|1111|0|18|
|shadow_name|–|–|–|5879|5879|0|0|
|bond_emblem|–|–|–|358|358|0|0|
|shadow_comment|–|–|–|382|382|0|0|
|album_unlock|–|–|–|358|0|0|358|
|album_bond|–|–|–|2794|0|0|2794|
|album_star|–|–|–|72|0|0|72|
|asb_story|–|–|–|14|14|0|0|
|birthday|–|–|–|210|191|3|16|
|bmy_story|–|–|–|3|3|0|0|
|intimacy|–|–|–|591|327|4|260|
|boss_emblem|–|–|–|292|4|236|52|
|arena|–|–|–|26|0|0|26|
|unit_recruit|–|–|–|358|246|1|111|
|unit_stars|–|–|–|814|571|0|243|
|fragment_desc|–|–|–|406|0|292|114|
|blueprint_desc|–|–|–|315|0|188|127|
|fragment|–|–|–|407|0|293|114|
|blueprint|–|–|–|315|0|188|127|
|episode|–|–|–|2697|1379|526|792|
|gacha|–|–|–|208|160|0|48|
|gacha_rate|–|–|–|26|26|0|0|
|boss_hp|–|–|–|70|12|50|8|
|event_hard|–|–|–|1150|315|0|835|
|event_reset|–|–|–|735|575|0|160|
|boss_kills|–|–|–|1673|103|1135|435|
|sphere_desc|–|–|–|26|26|0|0|
|memory_desc|–|–|–|358|247|0|111|
|pure_memory_desc|–|–|–|75|63|0|12|
|ring_desc|–|–|–|359|358|1|0|
|recipe|–|–|–|44|0|44|0|
|mastery_desc|–|–|–|320|320|0|0|
|sphere|–|–|–|26|26|0|0|
|memory_ticket|–|–|–|21|21|0|0|
|memory|–|–|–|358|250|1|107|
|pure_memory|–|–|–|75|63|0|12|
|ring|–|–|–|358|358|0|0|
|mastery_all|–|–|–|10|10|0|0|
|mastery_item|–|–|–|320|320|0|0|
|mastery_mission|–|–|–|80|80|0|0|
|labyrinth_guild|–|–|–|112|104|8|0|
|role_sign|–|–|–|8|8|0|0|
|guild_sign|–|–|–|14|13|1|0|
|raid_damage|–|–|–|93|30|63|0|
|unit_level|–|–|–|10|6|4|0|
|unit_rank|–|–|–|6|6|0|0|
|unit_bond|–|–|–|4|4|0|0|
|lsv_story|–|–|–|15|15|0|0|
|mme_story|–|–|–|5|5|0|0|
|first_dream|–|–|–|7|7|0|0|
|ascension|–|–|–|72|60|0|12|
|plush|–|–|–|11|4|0|7|
|ske_story|–|–|–|11|11|0|0|
|dungeon|–|–|–|10|0|4|6|
|sanctum|–|–|–|10|8|0|2|
|temple|–|–|–|5|3|0|2|
|deep_clear|–|–|–|50|50|0|0|
|svd_story|–|–|–|8|8|0|0|
|shadow_effect|–|–|–|80|74|6|0|
|mastery_slot|–|–|–|320|320|0|0|


## Chores verification update

- Added `tests/test_pr5b_deterministic_materializer.py` for finite rule parsing, protected owners, exact-field matching and linked/numbered dependencies. Updated the PR4A/PR4B tests and isolated test configuration handling in `tests/conftest.py`.
- Scoped Ruff passed on the implementation and changed tests. Targeted tests passed (**31 passed**). Active full suite passed (**175 passed**) with `tests/archive` excluded. The requested unfiltered full pytest command failed during collection: **23 archived v2/v3 modules** import removed legacy APIs (`mimi.extract.glossary_sync`, `glossary_v3`, and related modules). No active test failure was reported.
- Repeated a cold/warm `auto_sync()` in a temporary workspace using the live derived DB, copied glossary and Global source DB. The source inputs and normal workspace stayed read-only. Cold materialized 7,730 canonical v4 names/shadows plus the finite literal output; warm materialized **0** and kept ordinary pending at **69,469**. Warm reported no Global re-import.
- Independent technical validation covered **59,017** reviewed/approved deterministic and Global rows: **0 errors**, **0** divergent shared-key groups. Materializer family counters showed **0 invalid** and **0 stale**; updated linked-base matching reduced waiting-for-base to **7,661**.
- Preserved the pre-existing local `config/default_config.json` edit. The audit used the repository HEAD config with isolated newline-field overrides.

The full pytest gate is not green because legacy archive tests are still collected by the repository's current pytest configuration. Source changes remain uncommitted and unmerged; do not merge until the collection blocker is explicitly resolved and the required full pytest gate passes.
