# Mimi PR 2 gameplay domains — implementation handoff

**2026-12-24 · Ready for testing and chores.** Local changes on `feat/kyouka-v3-gameplay-p2` from [origin/main at 7644b255](https://github.com/ImaterialC/Leave-it-to-Mimi/commit/7644b255e717c5548ea7028a8eac7fe3b22bc995). Source remains uncommitted. The [implementation plan](../Plans/2026-12-24_MIMI_PR2_Gameplay_Domains_Implementation_Plan.md) cites a malformed sign-off SHA. I used the [named Rev 2 review at its file commit](https://github.com/ImaterialC/A/blob/a6e53b4f349780e9794535bbac08f705b67e27bc/Mimi/Reviews/2026-12-24_MIMI_380Table_And_BossDesc_Plan_Rev2_Signoff.md).

## Changes

| Phase | Optional tables added | Fields added | Fields decoding literal `\n` | Global tables |
|---|---:|---:|---:|---:|
| 2A · Dawn Labyrinth, Dimension, Dome, Trial Battle, Byway | 37 | 54 | 13 | 0 |
| 2B · Dungeon, Clan Battle, Colosseum, Quests | 12 | 16 | 3 | 6 |
| 2C · Missions, Battle Pass, Gacha, Locations, Profiles, Music, System UI, Caravan | 63 | 90 | 22 | 40 |
| **Total added** | **112** | **160** | **38** | **46** |

- `config/extraction_schema.json` uses ordered live PKs, complete composite grouping, paired field order and per-column newline handling. All additions use `required: false`.
- `src/mimi/glossary/contexts.py` maps each field. Summon signs are items. Pickup names are characters. Login message speakers include group labels, so that field stays outside literal name fixes.
- `src/mimi/xuat/ownership.py` expands Locations and Profiles. After playable and dedicated destinations, established primary owners retain shared keys such as items repeated in gacha odds. Explicit ranks decide gameplay collisions such as Labyrinth and Invasion relics. Conflict checks retain full membership. Section grouping and the duplicate-header gate are unchanged.
- `src/mimi/config.py` and `src/mimi/extract/global_masterdb.py` exclude five additional name fields from Global, protect login and navi popups from flattened copy and raise the quality fingerprint to 5. Boss newline protections, safety defaults and SQLite schema 2 remain unchanged.
- `src/mimi/workpack/validator.py` applies dialogue warnings to spoken fields in mixed catalogs and exempts Caravan rival labels.

## Live input decisions

- Kyouka v1.0.136, adapter 3, truth 10071910. Admitted `unit_profile_display_override.unknown_3` and `unknown_4` as profile labels and values after inspecting height, birthday, hobby and voice credits. Limited mission `unknown_14` is a rewards prompt and reminder `unknown_2` is spoken.
- `story_quest_data` supplies battle labels. `event_gacha_data` and `event_reminder` supply gacha and reminder UI. Both season pack tables join BattlePass. The single `caravan_rival_minigame_list.title` is a Caravan menu label alongside `caravan_rival.name`. This scope matches the umbrella phase totals.
- Deferred `bsm_mission` stage objectives and `arcade_list` game listings to Phase 4. Excluded all 67 Phase 3 and 88 Phase 4 tables, 28 drama tables including `travel_top_event_drama`, eight permanent exclusions and five quarantined tables. Omitted `music_list.kana` sorting data, `mirage_floor_quest_display.bgm_que_id` and `mirage_nemesis_quest_display.bgm_sheet_id` asset identifiers, and non-text metadata.
- Compared Global EN 20230330 and JP 20230220. The sole new `global_column` alias is `actual_unit_background.unit_name_jp` → `unit_name`, still excluded alongside `unlock_unit_condition.unit_name`. No EN equivalents for `gacha_data.tab_name`, `gacha_data.pick_up_chara_text` or `room_item_get_announcement.room_announcement_name`. No American time or timezone hits observed. Overlap counts measure table availability only.

## Checks completed

- **PASS** · `py -3.12 -m py_compile` on the five Python files above, exit 0.
- **PASS** · Read-only Python 3.12 validation, exit 0. Valid schema 3 JSON, 112 optional additions, 275/275 explicit field contexts, all 189 tables present in the immutable 380-table input, zero missing PK or field columns and zero PK order mismatches.

## Remaining Verification — Chores Agent

- [ ] Add `tests/test_pr2_gameplay_domains.py` covering scope, contexts, composite PKs including reversed Global Clan Battle ordering, name exclusions, popup safeguards, dialogue warnings, ownership precedence and unique headers.
- [ ] In `tempfile.TemporaryDirectory()`, use copies of the derived DB, provenance, both Global DBs and glossary for extract → materialize → import-global → staged export. Require adapter 3, no preserved optional tables, schema errors, export conflicts, codec skips or duplicate section headers.
- [ ] Verify Units, Locations, guilds and real-world names in Profiles, shared skills, GuildHouse, voice credits and Z_Shared. Record processed tables, extracted entries, Global PK hits, propagated siblings, exclusions, and files and entries per catalog.
- [ ] Run scoped `py -3.12 -m ruff check --no-cache`, `py -3.12 -m pytest -q --tb=short --ignore=tests/archive` with UTF-8, bytecode and pytest cache writes disabled, and `git diff --check`. These gates and runtime behavior remain unverified.
