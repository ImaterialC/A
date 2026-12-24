# Leave-it-to-Mimi PR 2 — Detailed Implementation Plan (Phase 2A–2C Live Gameplay Domains)

**Date:** 2026-12-24  
**Status:** Ready for Implementation (Tier 4 Smart Agent -> Tier 3 Chores Agent Verification)  
**Target Repo & Base:** `ImaterialC/Leave-it-to-Mimi` `origin/main` @ `7644b255e717c5548ea7028a8eac7fe3b22bc995`  
*(Includes PR 0.5 `#26` Export Routing Overhaul @ `83cabe78`, PR 1 `#27` Kyouka v3 Provenance + 26 Phase 1 Enemy/Combat Tables + BossDescFixup Rev 3 @ `0de27ef0`, and PR `#28` Worker Loop Efficiency @ `7644b255`)*  
**Target Branch:** `feat/kyouka-v3-gameplay-p2`  
**Umbrella Plan & Sign-Off:**
- `Mimi/Plans/2026-12-24_MIMI_380Table_And_BossDesc_Adaptation_Plan.md` (`ImaterialC/A@7cb5cac3a5c02a7255e0fe9cb23742280b25640b`)
- `Mimi/Reviews/2026-12-24_MIMI_380Table_And_BossDesc_Plan_Rev2_Signoff.md` (`ImaterialC/A@a6e53b4f349780e9794535bbac08e190b3c2262124`)
- Upstream Kyouka v1.0.136 (380-table) contract: `ImaterialC/Kyouka-Asset-Explorer-Beta` `main` @ `2bb1661fd32aec85c643ddac1e0c7cc7794491d9` (`src/cdb_wave1_data.py`, `src/cdb_wave2_data.py`, `src/cdb_adapter_anchors.py`)

---

## 1. Objective & Scope Boundary

Expand `Leave-it-to-Mimi` from the current **77** schema tables (`51` baseline + `26` PR 1 Phase 1 tables) to cover the **~112 verified Phase 2A–2C live gameplay tables** materialized in Kyouka `v1.0.136`'s 380-table `master_cdb_derived.db`, preserving:
1. All **PR 0.5** export-indexing invariants (authoritative 3-tier precedence, canonical playable units in `Units/`, dedicated `VoiceActors.txt` / `Profiles.txt` / `Locations.txt` / `Skills_Shared.txt` / `GuildHouse_Shared.txt`, lean `Z_Shared.txt`, and **zero repeated `// --- ... ---` section headers**).
2. All **PR 1** Kyouka v3 safety invariants (`ADAPTER_SCHEMA_VERSION = 3`, `required: false` optional tables, `PRESERVE_LAST_KNOWN`, composite/string PK safety, `global_column` aliasing, and `BOSS_DESC_NEWLINE_PROTECTED_FIELDS`).
3. High Global MasterDB (`20230330/redive_en_mask.db`) canonical reuse across the ~46 overlapping Phase 2B/2C tables without breaking Glossary v4 character/real-world name rules.

### Strict Non-Goals (Do NOT Pull Into PR 2)
- **Phase 3 (67 tables):** Event archive & seasonal raid tables (`hatsune_*`, `shiori_*`, `seven_*`, `dear_*`, `story_data`, `event_story_data`, `tower_story_data`, `legion_*`, `sre_*`, `mre_*`, `kaiser_*`, `space_*`, `sekai_*`, `acn_*`, `empress_*`, `miroku_*`, `sfc_*`, `sd_navi_comment`).
- **Phase 4 (88 tables):** Minigames & arcade tables (`asm_*`, `taq_*`, `bsm_*` minigame data, `srt_*` incl. `srt_action`/`srt_panel`, `sjr_*`, `pkb_*`, `nbb_*`, `psy_*`, `cgg_*`, `fpc_*`, `obtent_*`, `nyx_*`, `omp_*`, sub-stories).
- **28 Bytecode Drama Script tables (`*_drama_script`, `*_drama`):** Strictly held—including `travel_top_event_drama` (whose `param_01`/`param_02` mix command parameters with dialogue).
- **8 Permanent Exclusions:** `voice_group`, `voice_group_chara`, `skip_monster_data`, `taq_kanji_list`, `taq_necessary_word`, `taq_incorrect_word`, `equipment_enhance_rate`, `unique_equipment_enhance_rate`.
- **5 Kyouka-Quarantined tables:** `labyrinth_relic_mark_series`, `invasion_relic_mark_series`, `hunt_challenge_data`, `zodiac_challenge_data`, `talent_quest_area_data`.
- **Untouched invariants:** `SCHEMA_VERSION = "2"` in SQLite `mimi.db`, `config/default_config.json` safety defaults (`ops.pilot_verified_modes = []`, `ops.agent_jobs_dir = null`), and zero mutations to live `data/mimi.db`, `C:\[Gacha]\PriconneRe-TL`, or source DBs.

---

## 2. Phase 2A–2C Domain Architecture & Catalog Routing

Smart Agent MUST inspect all remaining unconfigured tables in live read-only `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (cross-checked with `src/cdb_wave1_data.py` & `src/cdb_wave2_data.py`) to confirm exact PK columns, composite PK ordering, translatable JP text columns, and `decode_literal_newline` (`\\n` vs literal LF) for every Phase 2A–2C table before writing `config/extraction_schema.json`.

| Sub-Phase | Domain Bucket | Target Count | Target `0_MasterDB/` File(s) | Verified Anchor / Special-Case Members & Routing Notes |
|---|---|---:|---|---|
| **2A** | **Dawn Labyrinth (Labyrinth Beta)** | ~12 | `DawnLabyrinth.txt` (`category="DawnLabyrinth"`) | Includes `labyrinth_difficulty_effect`, `labyrinth_enhance_information`, `labyrinth_event`, `labyrinth_event_choice` (`description`, `unit_comment`), `labyrinth_ex_quest_data_display`, `labyrinth_mission`, `labyrinth_quest_data_display`, `labyrinth_relic` (`name`, `description`, `effect_description`), `labyrinth_relic_mark_effect` (composite PK `["relic_mark_id", "trigger_count"]`), `labyrinth_summon_unit` (`name`, `description`), plus any remaining `labyrinth_*` text tables not already in PR 1 (`labyrinth_enemy_parameter`, `labyrinth_skill_action_replace` are already in PR 1). |
| **2A** | **Dimension / Endgame Modes** (Invasion, Mirage, Zodiac, Hunt) | ~18 | `Dimension.txt` (`category="Dimension"`) | Includes `invasion_quest_data`, `zodiac_area_setting` (`chapter_name`), plus verified `invasion_*`, `mirage_*`, `zodiac_*`, `hunt_*`, `tdf_*` gameplay text tables not already in baseline/PR 1 (`tdf_battle_effect` stays in `Abyss.txt`; `*_enemy_parameter` stay in `Enemies.txt`). |
| **2A** | **Dome (Battle Stadium V2), TrialBattle, Byway** | ~7 | `Dome.txt` (`category="Dome"`), `TrialBattle.txt` (`category="TrialBattle"`), `Byway.txt` (`category="Byway"`) | Includes `dome_battle_effect` (`effect_name`, `description`), `dome_mission_data`, `dome_quest_challenge_data`, plus verified `trial_*` / `byway_*` text tables. |
| **2B** | **Dungeon** | ~3 | `Dungeon.txt` (`category="Dungeon"`) | Includes `dungeon_area` (`dungeon_name`, `description`), `dungeon_area_data` (`dungeon_name`, `description`), plus any remaining dungeon text table (`secret_dungeon_enemy_info` already in PR 1). |
| **2B** | **Clan Battle** | ~1 | `ClanBattle.txt` (`category="ClanBattle"`) | `clan_battle_period` (composite PK `["period", "clan_battle_id"]`; fields `period_detail`, `period_detail_s`). |
| **2B** | **Colosseum / Battle Stadium** | ~1 | `Colosseum.txt` (`category="Colosseum"`) | Verified Colosseum/Arena/Stadium text table(s). |
| **2B** | **Travel / Expedition & Training / 6★ Quests** | ~7 | `Quests.txt` (`category="Quests"`) | Includes `travel_area_data`, `travel_ex_event_data`, `travel_quest_data`, `training_quest_data`, plus verified quest/6★ text tables. **Exclude** `travel_top_event_drama` (drama bytecode). |
| **2C** | **Missions** | ~11 | `Missions.txt` (`category="Missions"`) | Includes `limited_mission_category` (`name`, `short_name`), `limited_mission_detail`, `limited_mission_group` (`name`, `notification`), `limited_mission_label_setting`, `limited_mission_move_view`, `limited_mission_step`, plus verified mission tables (check empirically whether `bsm_mission` belongs here or Phase 4). |
| **2C** | **BattlePass / Season Pass** | ~3 | `BattlePass.txt` (`category="BattlePass"`) | Includes `battlepass_mission`, `battlepass_limited_mission`, `season_pack_overwrite` (or route `season_pack*` consistently under `BattlePass` / `SystemUI`). |
| **2C** | **Gacha** | ~6 | `Gacha.txt` (`category="Gacha"`) | Includes `gacha_data` (6 verified JP columns: `gacha_name`, `description`, `pick_up_chara_text`, `description_2`, `tab_name`, `description_sp`) + remaining verified `gacha_*` text tables. |
| **2C** | **Locations** *(Locked Q-R3)* | ~2 | `Locations.txt` (`category="Locations"`) | Add `worldmap.name` and `content_map_data.name` to `0_MasterDB/Locations.txt` alongside existing `unit_background.bg_name`. Keep quest/dungeon/travel area names in `Quests.txt` / `Dungeon.txt`. |
| **2C** | **Profiles & Guilds** | ~18 | `Profiles.txt` (`category="Profiles"`) | Includes `guild.guild_name` (must resolve cleanly into `Profiles.txt` alongside `unit_profile.guild`, NEVER leaking into `Z_Shared.txt`), `actual_unit_background.unit_name_jp` (`global_column: "unit_name"`, excluded from Global import), `unlock_unit_condition` (`unit_name` excluded from Global import), and remaining profile/album/title tables. **Spot-check `unit_profile_display_override` (`unknown_3`, `unknown_4`) empirically on live DB**—admit only if confirmed translatable UI text, otherwise explicitly defer with rationale in handoff report. |
| **2C** | **Core SystemUI, Shop, Notifications** | ~23 | `SystemUI.txt` (`category="SystemUI"`) | Includes `preset_party_inactive_reason`, `room_item_get_announcement`, `arcade_list` (verify UI vs minigame boundary), shop/system/notification tables. |
| **2C** | **Music / Jukebox** | ~2 | `Music.txt` (`category="Music"`) | Admit `music_list.list_name` (and any companion title/album text table); **strictly exclude `music_list.kana`** (hiragana sort key). |

---

## 3. File-by-File Engineering Contract

### 3.1 `config/extraction_schema.json` (`schema_version = 3`)
- Add all verified Phase 2A–2C tables with **`"required": false`**.
- Declare exact canonical `pk_columns` matching Kyouka's SQLite `PRIMARY KEY` order for every single-PK and composite-PK table (e.g., `["relic_mark_id", "trigger_count"]`, `["period", "clan_battle_id"]`).
- Inspect actual values in `master_cdb_derived.db` to set `"decode_literal_newline": true` iff the column stores literal backslash-`n` (`\\n`) line breaks (otherwise `false`).
- Assign deterministic `table_order` and `field_order` so every catalog file sorts cleanly and maintains adjacent field pairing (`name` + `description`) within each table.
- Set `"global_column"` on every field whose derived column name diverges from `GlobalMasterData/20230330/redive_en_mask.db` (empirically verify all ~46 Global-overlapping Phase 2B/2C tables against `redive_en_mask.db`, not just `actual_unit_background.unit_name_jp -> unit_name`).
- **Column-level hygiene:** Exclude `music_list.kana`, any pure numeric/timestamp/asset-path/sort-key columns, and any non-UI/ambiguous columns found during live inspection (record every deliberate column exclusion in the handoff report).

### 3.2 `src/mimi/glossary/contexts.py`
- Update `EXPLICIT_FIELD_CONTEXTS` to maintain **100% deterministic parity** with every non-`relation_only` `(source_table, field_path)` pair in `config/extraction_schema.json` (verified by `tests/test_kyouka_v3_provenance_and_pks.py`).
- Context classification rules:
  - `"unit_name"`: standalone character/NPC/summon/unit names (e.g., `actual_unit_background.unit_name_jp`, `unlock_unit_condition.unit_name`, `labyrinth_summon_unit.name` if character names—verify empirically).
  - `"profile"`: character bio/profile/guild/album description fields (e.g., `guild.guild_name`, character-profile metadata).
  - `"dialogue"`: spoken character lines (e.g., `labyrinth_event_choice.unit_comment` if spoken dialogue—verify empirically; spoken event commentary).
  - `"ui"`: all system, mission, battle effect, relic, quest, dungeon, gacha, shop, battlepass, and music labels/descriptions.
- Keep `LITERAL_NAME_FIELDS` strictly limited to standalone playable/character name fields (do NOT add noisy multi-word UI titles).
- Verify `_FALLBACK_CATEGORY_CONTEXTS` covers every category emitted by PR 2 (`DawnLabyrinth`, `Dimension`, `Dome`, `TrialBattle`, `Byway`, `Dungeon`, `ClanBattle`, `Colosseum`, `BattlePass`, `Gacha`, `SystemUI`, `Profiles`, `Locations`, `Music`, etc.).

### 3.3 `src/mimi/xuat/ownership.py` (PR 0.5 Precedence & Zero-Leak Routing)
- **Locations consolidation (`Q-R3`):** Expand `_LOCATION_FIELDS` (replacing single `_LOCATION_FIELD`) to include `("unit_background", "bg_name")`, `("worldmap", "name")`, and `("content_map_data", "name")` -> `0_MasterDB/Locations.txt`, and update `_row_matches_destination()` accordingly.
- **Profiles & Guild consolidation:** Ensure `("guild", "guild_name")` (and multi-unit/unowned `actual_unit_background.unit_name_jp`) route cleanly to `0_MasterDB/Profiles.txt` with higher authority than Tier-3 secondary references (`emblem_data`, `tips`, `dear_story_detail`), so shared guild names between `unit_profile.guild` and `guild.guild_name` never spill into `Z_Shared.txt`.
- **Authority ranks (`_TABLE_AUTHORITY_RANK` / `_FIELD_AUTHORITY_RANK`):** Register explicit Tier-2 ranks (`105–290`) for all Phase 2A–2C tables (and Tier-3 `>= 500` for any pure secondary-reference/notification mention table if discovered during live inspection), ensuring primary domain definitions outrank secondary mentions and preventing unnecessary `Z_Shared.txt` bloat.
- **Single-header-per-section guarantee:** Keep `is_field_sectioned_path()` aligned with dedicated field files (`Profiles.txt`, `Locations.txt`, `VoiceActors.txt`, `Skills_Shared.txt`, `GuildHouse_Shared.txt`, `Z_Shared.txt`, `Units/*.txt`) and ensure all new table-sectioned catalogs pass `_assert_unique_section_headers()` with zero repeated headers.
- **Check cross-category key overlaps on live DB:** Identify any keys shared across two Phase 2 catalogs (e.g., `dungeon_area` vs `dungeon_area_data`, `limited_mission_category.short_name` vs `limited_mission_label_setting.label`, `labyrinth_event` vs `Dimension`) and confirm they either belong cleanly to the same catalog file or resolve via deterministic precedence without introducing `ExportConflictError`.

### 3.4 `src/mimi/extract/global_masterdb.py` & `src/mimi/config.py`
- Verify all ~46 Global-overlapping Phase 2B/2C tables against `GlobalMasterData/20230330/redive_en_mask.db` (and `20230220/redive_jp_mask10025900_CB36.db` for drift checks):
  - Confirm `DEFAULT_GLOBAL_EXCLUDE_FIELDS` blocks any newly added character/real-world name column governed by Glossary v4 (`actual_unit_background.unit_name_jp` and `unlock_unit_condition.unit_name` are already excluded in `src/mimi/config.py`).
  - Check whether any Phase 2C Global table contains known defective Global copy (e.g., American 12h/UTC times in `gacha_data` or mission notifications — already caught by `check_global_quality_exclusion()`, verify empirically!).
  - Bump `GLOBAL_QUALITY_FILTER_VERSION = 5` if `DEFAULT_GLOBAL_EXCLUDE_FIELDS` or Global exclusion/aliasing rules change so `auto_sync()` refreshes Global imports cleanly.
- Verify `NewlineStripConfig` (`BOSS_DESC_NEWLINE_PROTECTED_FIELDS` untouched) does not unexpectedly corrupt structured multi-line Phase 2 descriptions.

### 3.5 `src/mimi/workpack/validator.py` (Only If Needed)
- Check `_DIALOGUE_CATEGORIES` / line-count warning rules in `validator.py`: ensure none of the new non-dialogue UI categories (such as `DawnLabyrinth`, `Dimension`, `Gacha`, `SystemUI`) accidentally trigger dialogue-only line-count warnings. (If any new category contains multi-line UI descriptions or spoken `unit_comment` lines, confirm validation behaves sensibly.)

---

## 4. Verification & Acceptance Plan

### Smart Agent Hard-Stop Checks (Before Handoff)
1. `py -3.12 -m py_compile` on every modified Python file: **PASS (exit 0)**.
2. Read-only validation script checking `config/extraction_schema.json`:
   - Valid JSON, `schema_version == 3`, all new tables have `required: false`.
   - 100% parity between `config/extraction_schema.json` non-`relation_only` `(table, field)` pairs and `EXPLICIT_FIELD_CONTEXTS` in `src/mimi/glossary/contexts.py`.
   - Every declared table and PK/field column exists verbatim in read-only `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`.
3. Publish concise handoff report to `ImaterialC/A` (`Mimi/Reports/2026-12-24_MIMI_PR2_Gameplay_Domains_Implementation.md`) with exact table/field counts per phase (2A/2B/2C), excluded/deferred columns (incl. `unit_profile_display_override` decision), Global aliases found, and Remaining Verification checklist.

### Chores Agent Verification Gates (Follow-Up Pass)
1. **Disposable Live 380-Table Sync + Global Import + Staged Export (`tempfile.TemporaryDirectory()`):**
   - Run full `extract` -> `materialize` -> `import-global` -> `export --stage` against copies of `master_cdb_derived.db` (`v1.0.136`, 380 tables), `redive_en_mask.db` (`20230330`), `redive_jp_mask10025900_CB36.db`, and `docs/glossary`.
   - Assert:
     - `adapter_schema_version == 3`, `preserved_optional_tables == []`, 0 schema/PK errors.
     - 0 `ExportConflictError`, 0 codec skips, **0 duplicate `// --- ... ---` section headers** across every emitted `0_MasterDB/` file.
     - `worldmap.name` & `content_map_data.name` land in `Locations.txt`; `guild.guild_name` lands in `Profiles.txt`; `Z_Shared.txt` remains lean (no mass leakage of Phase 2 domains).
     - Record exact counts: total tables processed, extracted entries, Global PK hits & propagated siblings across Phase 2B/2C, and emitted files/entries per new catalog.
2. **Lean Automated Regression Tests (`tests/test_pr2_gameplay_domains.py`):**
   - `EXPLICIT_FIELD_CONTEXTS` 100% schema parity + zero permanent-exclusion/bytecode-drama/music-kana leakage.
   - Composite PK extraction & Global import (`labyrinth_relic_mark_effect`, `clan_battle_period`).
   - Routing tests: `Locations.txt` (`worldmap.name` + `content_map_data.name`), `Profiles.txt` (`guild.guild_name` + `unit_profile.guild` precedence, `actual_unit_background.unit_name_jp` Global exclusion), and single-header-per-section invariants across new catalogs.
3. **Final Static & Suite Gates:**
   - `py -3.12 -m ruff check --no-cache` on all PR 2 modified/new files: **PASS (exit 0)**.
   - `PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 PYTEST_ADDOPTS="-p no:cacheprovider" py -3.12 -m pytest -q --tb=short --ignore=tests/archive`: **PASS (exit 0)**.
   - `git diff --check`: **PASS (exit 0)**.
