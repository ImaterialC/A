# Leave-it-to-Mimi — PR 3 (Events, Story Groups & Raids) Implementation Handoff

**Date:** 2026-12-24  
**Status:** Ready for Testing & Chores (`feat/kyouka-v3-events-raids-p3`, branched cleanly from `origin/main` @ `077e46b762623abe8d660102a7191e68d786c208`; local changes uncommitted for Chores Agent verification & commit)  
**References:**
- PR 3 Plan: [2026-12-24_MIMI_PR3_Events_And_Raids_Implementation_Plan.md](../Plans/2026-12-24_MIMI_PR3_Events_And_Raids_Implementation_Plan.md) (`01ea3adef32c261450bc5d6fa6ff350a34ef95a8`)
- Umbrella Plan (Rev 2): [2026-12-24_MIMI_380Table_And_BossDesc_Adaptation_Plan.md](../Plans/2026-12-24_MIMI_380Table_And_BossDesc_Adaptation_Plan.md) (`7cb5cac3a5c02a7255e0fe9cb23742280b25640b`)
- Rev 2 Sign-off: [2026-12-24_MIMI_380Table_And_BossDesc_Plan_Rev2_Signoff.md](../Reviews/2026-12-24_MIMI_380Table_And_BossDesc_Plan_Rev2_Signoff.md) (`a6e53b4f349780e9794535bbac08f705b67e27bc` — note: prompt cited malformed SHA `a6e53b4f349780e9794535bbac08e190b3c2262124`)

---

## Changes

| Domain Bucket | Output File | Optional Tables Added | Fields Added | `decode_literal_newline=true` | Composite PKs | Global DB Overlap Tables |
|---|---|---:|---:|---:|---:|---:|
| **StoryTitles** (`story_data`, `event_story_data`, `dear_story_data`, `tower_story_data`, `story_fbs_top`, `story_psa_adv_setting`) | `0_MasterDB/StoryTitles.txt` | 6 | 6 | 3 | 0 | 4 |
| **Events** (`hatsune_*` [15], `shiori_*` [6], `seven_*` [7], `dear_*` [3], `sd_navi_comment` [1]) | `0_MasterDB/Events.txt` | 32 | 43 | 12 | 3 | 25 |
| **Raids** (`legion_*` [4], `sre_*` [7], `mre_*` [6], `kaiser_*` [1], `space_*` [2], `sekai_*` [1], `acn_*` [2], `empress_*` [2], `miroku_*` [1], `sfc_*` [3]) | `0_MasterDB/Raids.txt` | 29 | 37 | 6 | 1 | 4 |
| **Phase 3 Total Added** | — | **67** | **86** | **21** | **4** | **33** |
| **Cumulative Schema Total** | — | **256** | **361** | — | — | — |

### Modified Files & Key Functions
- **`config/extraction_schema.json`**: Appended all 67 optional Phase 3 tables (`"required": false`, `schema_version: 3`, 86 fields) with exact live PKs, omitted `record_group_column` on all 4 composite-PK tables (`dear_chara`, `seven_common_mission_data`, `seven_contents_condition`, `sre_boss_data`), strictly unique `table_order` per catalog, paired `field_order`/`context_columns`, and live-verified per-column `decode_literal_newline`.
- **`src/mimi/glossary/contexts.py`**: Added all 86 Phase 3 `(table, field)` pairs to `EXPLICIT_FIELD_CONTEXTS` (361/361 100% parity: 5 `unit_name`, 7 `dialogue`, 74 `ui`) and added the 5 standalone literal character-name fields (`dear_chara.chara_name`, `sre_announce_data.character_name`, `mre_navi_comment.character_name`, `empress_sfc_navi_comment.character_name`, `sfc_navi_comment.character_name`) to `LITERAL_NAME_FIELDS`.
- **`src/mimi/xuat/ownership.py`**:
  - Added all 5 Phase 3 speaker/character-name fields to Tier-3 `_FIELD_AUTHORITY_RANK` (`550..554`) and `"dear_chara": 550` under secondary references so speaker mentions never hijack `Units/`, `Enemies.txt`, or primary catalogs.
  - Added all 67 Phase 3 tables to `_GAMEPLAY_TABLE_AUTHORITY_RANK` with distinct priorities: Phase 3 `StoryTitles` (`172..177`), `Events` (`288..318`), `Raids` (`319..347`), `dear_chara` (`550`). Preserved `_assert_unique_section_headers()` and `0_MasterDB/GuildHouse_Shared.txt` invariants untouched.
- **`src/mimi/config.py`**: Added the 5 Phase 3 literal character-name fields to `DEFAULT_GLOBAL_EXCLUDE_FIELDS`. Kept `BOSS_DESC_NEWLINE_PROTECTED_FIELDS`, `DEFAULT_LHS_NEWLINE_STRIP_FIELDS`, `DEFAULT_RHS_NEWLINE_STRIP_FIELDS`, `config/default_config.json` safety defaults, and `SCHEMA_VERSION = "2"` untouched.
- **`src/mimi/extract/global_masterdb.py`**: Bumped `GLOBAL_QUALITY_FILTER_VERSION = 6` and added all 5 Phase 3 popup/navi dialogue fields (`sd_navi_comment.description`, `mre_navi_comment.description`, `empress_sfc_navi_comment.description`, `sfc_navi_comment.description`, `sre_announce_data.comment`) to `_GLOBAL_POPUP_NEWLINE_REQUIRED_FIELDS`.
- **`src/mimi/workpack/validator.py`**: Replaced hardcoded `_DIALOGUE_CATEGORIES` / `_NON_DIALOGUE_CARAVAN_TABLES` lists with `is_dialogue = occ_context == "dialogue"` in `validate_translation()`, automatically exempting all non-dialogue `Events`, `Raids`, `Caravan`, and `StoryTitles` UI/name fields from dialogue line-count warnings while checking all spoken dialogue fields across every catalog.

---

## Live-DB Findings, Trade-Offs & Flagged Edge Cases

1. **Composite PKs & Reversed Global PK Ordering (`dear_chara`):**
   - Verified all 4 composite PKs against `master_cdb_derived.db` (Kyouka `v1.0.136`, `adapter_schema_version = 3`, `truth_version = 10071910`): `dear_chara` (`["chara_index", "event_id"]`), `seven_common_mission_data` (`["mission_group_id", "mission_id"]`), `seven_contents_condition` (`["contents_type", "event_id"]`), and `sre_boss_data` (`["sre_boss_id", "sre_id"]`).
   - Global EN `redive_en_mask.db` stores `dear_chara` with reversed PK order `["event_id", "chara_index"]` (like `clan_battle_period` in PR 2); `global_masterdb.py` keys by schema `pk_columns` order cleanly, and `dear_chara.chara_name` is excluded via `DEFAULT_GLOBAL_EXCLUDE_FIELDS`.
   - `dear_chara.chara_name` contains a live JP typo: `'ぺコリーヌ'` (hiragana `ぺ`, 1/80 rows). `sre_announce_data.character_name` contains 103 standalone character names including 1 non-`unit_data` NPC (`'ノウェム'`).
2. **Non-UI Columns & Non-JP Sentinels:**
   - Omitted `shiori_boss.wave_bgm_que_id_1` (249 rows of BGM cue IDs like `bgm_M47`, 0 JP).
   - `hatsune_boss.quest_name` has 326 sentinel `'0'` rows, `story_data.title` has 11 ASCII anniversary strings, `mre_story_data.sub_title` has 1 ASCII string (`'Re:Start SAGA'`), and `seven_event_setting.title` has 1 ASCII title (`'Summer Anemos, \nSummer Qualia'`); default `non_jp_policy = "require_jp_or_fullwidth"` quarantines them cleanly while retaining fullwidth `'？？？'` in `sfc_group_name.group_name`.
   - `hatsune_unlock_unit_condition` / `shiori_unlock_unit_condition` NGUI tags (including unclosed `[3C404E]` in `description_2`) verified `validate_rich_tag_nesting(..., source_text=d).ok == True`.
3. **Global MasterDB Quality Audit (33 Overlapping Tables, 0 New `global_column` Aliases Needed):**
   - **Confirmed popup newline loss (`sd_navi_comment.description`):** 4 of 7 Global EN rows stripped all `\n` breaks (and row `1005001` localized Shiritori 「ん」 to `"X"`). Adding `sd_navi_comment.description` (+ 4 Phase 3 raid/event navi fields) to `_GLOBAL_POPUP_NEWLINE_REQUIRED_FIELDS` and bumping `GLOBAL_QUALITY_FILTER_VERSION = 6` blocks flattened rows cleanly.
   - **Confirmed American 12h/UTC timestamps (`sekai_top_data.description`):** 12 of 22 Global EN rows contain `11:59 p.m. (UTC)`, already blocked by `_GLOBAL_AMERICAN_TIME_RE`.
   - **Confirmed untranslated JP in Global EN (`hatsune_relay_data.sub_title`):** 48 of 48 Global EN rows remain JP, already blocked by Gate 4 `JP_LEAK`.
   - **`story_data.title` (155 Global EN matches = 112 unit names + 43 chapters/guilds/modes):** Intentionally NOT excluded from Global import — existing `glossary_v4_name` shared-key constraints protect all 112 playable unit names against `Karyl`/`Kuka`/`Kyoka` leaks while importing the 43 canonical main story/guild group titles.
   - **Flagged for awareness (`hatsune_present`):** 2 Global EN Christmas rows (`クリスマスプレゼント獲得` → `'A Holiday Gift'`, `dialog_text` → `'Obtained the following as a special holiday gift.'`). Existing `_GLOBAL_VARIANTS` only rewrites parenthetical `(Holiday)` → `(Christmas)`; left untouched in PR 3 to avoid unrelated global heuristic churn, but flagged if the owner wants `hatsune_present` excluded or normalized.
4. **Routing Trade-Offs & Cleaner Alternatives Implemented:**
   - **StoryTitles canonical priority (`172..177`):** `event_story_data.title` (52 keys) and `dear_story_data.title` (29 keys) heavily overlap PR 2 `event_gacha_data` (`265`), `music_list`/`music_content` (`261..262`), and `mypage_frame` (`196`). Placing Phase 3 `StoryTitles` tables at `172..177` inside `_GAMEPLAY_TABLE_AUTHORITY_RANK` keeps all event story titles canonically in `0_MasterDB/StoryTitles.txt` while STILL yielding to Step 1 (`Units/`), Step 2 (`Profiles.txt`/`Locations.txt`), and all core tables (`Enemies.txt`, `story_detail`, etc.).
   - **`mre_story_data` routing:** Placed in `0_MasterDB/Raids.txt` alongside the other 5 `mre_*` tables (matching PR 2's `byway_story_detail` in `Byway.txt`).
   - **PR 2 non-churn for `Events`/`Raids` (`288..347`):** Placed below PR 2 ranks (`185..287`), so PR 2 `Missions.txt` (`limited_mission_detail`, `254`) keeps the 155+18 shared generic event missions, core `Enemies.txt` retains all overlapping Raid boss names, and `hatsune_*` deterministically outranks `shiori_*` across 1,230+ shared Side Story keys in `0_MasterDB/Events.txt`.
   - **Cleaner `validator.py` Gate 6 logic:** Driving `is_dialogue` directly from `occ_context == "dialogue"` eliminates maintaining parallel non-dialogue exemption sets for `Events`/`Caravan`/`Raids`.
5. **Exclusion Ledger Observation (`nyx_drama_data`, `psy_drama`):**
   - Strictly excluded all 88 Phase 4 minigames, 28 drama tables, 8 permanent exclusions, and 5 quarantined tables.
   - Note for future Phase 4 triage: of the umbrella plan's 28 held drama tables (`"drama" in table`), **26** are `command_id`/`param_02` bytecode scripts while **2** (`nyx_drama_data`: `drama_id`, `title`/`sub_title`, 10 rows; `psy_drama`: `drama_id`, `title`, 11 rows) are small non-bytecode title tables. Both remain excluded here per the PR 3 hard constraint.

---

## Checks Completed (Smart Agent Scope)

- **PASS** · `py -3.12 -m py_compile src/mimi/glossary/contexts.py src/mimi/xuat/ownership.py src/mimi/config.py src/mimi/extract/global_masterdb.py src/mimi/workpack/validator.py` (exit 0).
- **PASS** · Read-only Python 3.12 parity & invariant check against `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`, `cdb_master_provenance.json`, and `D:\Leave-it-to-Mimi\GlobalMasterData\20230330\redive_en_mask.db` (exit 0):
  - `schema_version = 3`, `SCHEMA_VERSION = "2"`, `GLOBAL_QUALITY_FILTER_VERSION = 6`, `config/default_config.json` safety defaults & `BOSS_DESC_NEWLINE_PROTECTED_FIELDS` intact.
  - 256/256 tables exist in live DB (+67 optional Phase 3 tables, all `required: false`), 361/361 `EXPLICIT_FIELD_CONTEXTS` parity, 0 missing PK/field/context columns, 0 PK order mismatches, strictly unique `table_order` per Phase 3 catalog, strictly unique ranks in `_GAMEPLAY_TABLE_AUTHORITY_RANK`.
  - 0 leaked Phase 4 / drama / permanent-exclusion / `shiori_boss.wave_bgm_que_id_1` entries.
  - Spot-checked routing precedence (`Units/` > speaker mentions; `Enemies.txt` > `Raids`; `Profiles.txt` > `sfc_group_name`/`story_data`; `StoryTitles.txt` > `Gacha`/`Music`/`MypageFrame`; `Missions.txt` > `hatsune_daily_mission_data`; `Events.txt` Hatsune > Shiori; `Raids.txt` primary > Tier-3 speaker) and Global quality filters (`sd_navi_comment`, `sre_announce_data`, `sekai_top_data`).
- **PASS** · `git diff --check` (exit 0, clean CRLF matching working tree).

**Unverified (left to Chores Agent):** Unit tests (`tests/test_pr3_events_and_raids.py`), full `pytest` suite, scoped `ruff`, and end-to-end disposable live 380-table sync (`extract -> materialize -> import-global -> staged export`).

---

## Test Focus

- Schema/context 100% parity (256 tables / 361 contexts), Phase 3 `"required": false`, strict exclusion of Phase 4 (88), drama (28), permanent exclusions (8), and `shiori_boss.wave_bgm_que_id_1`.
- All 4 composite PKs (`dear_chara`, `seven_common_mission_data`, `seven_contents_condition`, `sre_boss_data`), including reversed Global EN PK order on `dear_chara`.
- Ownership precedence: `unit_data.unit_name` > `dear_chara`/`story_data`/`sre_announce_data`; `unit_enemy_data` > Raid boss tables; `guild.guild_name` > `sfc_group_name`/`story_data`; `event_story_data`/`dear_story_data` > `event_gacha_data`/`music_list`/`mypage_frame`; `limited_mission_detail` > `hatsune_daily_mission_data`; `hatsune_*` > `shiori_*`; `acn_quest_data` > Tier-3 `sre_announce_data.character_name`; `_assert_unique_section_headers()` across all exported catalogs.
- Global exclusions & quality filters (`GLOBAL_QUALITY_FILTER_VERSION >= 6`, 5 new `DEFAULT_GLOBAL_EXCLUDE_FIELDS`, `sd_navi_comment.description` & `sre_announce_data.comment` popup newline guards, `sekai_top_data.description` American time filter, `hatsune_relay_data.sub_title` JP leak filter, `story_data.title` v4 unit-name preservation).
- `validator.py` Gate 6: dialogue line-count warnings fire on `sd_navi_comment.description`, `sre_announce_data.comment`, `hatsune_diary_script.diary_text`, `story_psa_adv_setting.choice_text`, `caravan_navi_comment.description` and do NOT fire on non-dialogue `Events`/`Raids`/`Caravan` UI fields (e.g., `hatsune_description.description`, `seven_tutorial_data.tutorial_text`, `sre_tutorial_data.tutorial_text`, `caravan_rival.name`).

---

## Remaining Chores (Remaining Verification — Chores Agent)

- [ ] Author lean `tests/test_pr3_events_and_raids.py` covering all Test Focus scenarios above.
- [ ] Run disposable live 380-table sync (`extract -> materialize -> import-global -> staged export`) inside `tempfile.TemporaryDirectory()` using copies of `master_cdb_derived.db`, `cdb_master_provenance.json`, Global EN `20230330` + JP `20230220` DBs, and `C:\[Gacha]\PriconneRe-TL\docs\glossary`. Verify:
  - `adapter_schema_version = 3`, 0 preserved optional tables, 0 schema errors, 0 `ExportConflictError`, 0 codec skips, 0 duplicate section headers (`_assert_unique_section_headers()`).
  - Exact processed table count (253 extractable + 3 relation_only = 256), extracted entry count, quarantined non-JP counts (incl. `hatsune_boss.quest_name = '0'`), Global PK hits & propagated siblings across the 33 overlapping Phase 3 tables, `sd_navi_comment` / `sekai_top_data` / `hatsune_relay_data` quality skips, and staged output breakdown for `0_MasterDB/Events.txt`, `0_MasterDB/StoryTitles.txt`, `0_MasterDB/Raids.txt`, `0_MasterDB/Units/`, `0_MasterDB/Enemies.txt`, `0_MasterDB/Profiles.txt`, `0_MasterDB/GuildHouse_Shared.txt`, and `0_MasterDB/Z_Shared.txt`.
- [ ] Run scoped `py -3.12 -m ruff check --no-cache` on all touched/new Python files (0 errors), full `py -3.12 -m pytest -q --tb=short --ignore=tests/archive`, and `git diff --check`.
- [ ] Commit and push `feat/kyouka-v3-events-raids-p3`, then publish `Mimi/Reports/2026-12-24_MIMI_PR3_Events_And_Raids_Verification.md` to `ImaterialC/A`.
