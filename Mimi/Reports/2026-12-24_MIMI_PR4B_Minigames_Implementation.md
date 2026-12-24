# Leave-it-to-Mimi — PR 4B Implementation Report (Minigames & Final 345/380 Table Capture)

**Date:** 2026-12-24  
**Branch:** `feat/kyouka-v3-minigames-p4b` (branched from `origin/main` @ `ff0382e274f7c9a77c30ee725bdee5124fef6db2`)  
**Plan Reference:** `Mimi/Plans/2026-12-24_MIMI_PR4_Minigames_And_Final_Table_Capture_Plan.md` (Rev 4 Section 6 @ `d5ddb9ae3feb3953221eae5fede7f85781d7c197`)  
**Scope:** Core PR 4B production changes across `config/` and `src/mimi/` + `py_compile` + read-only parity/sanity checks against `master_cdb_derived.db`; stopped immediately for Chores Agent handoff (tests, `ruff`, live disposable sync, commit/push/PR).

---

## Changes

- **`config/extraction_schema.json`** (`schema_version = 3`, `256 -> 345` tables, `361 -> 490` non-relation fields)
  - Appended all **89 verified Phase 4B tables** (`required: false` on every addition):
    - **`Minigames` (`79` tables -> `0_MasterDB/Minigames.txt`):** Arcade (`3`), BSM (`8`), SRT (`4`), Other Minigames (`39`), and Sub-Story Titles (`25`).
    - **`Minigames_Quiz` (`10` tables -> `0_MasterDB/Minigames_Quiz.txt`):** `asm_*` (`6`) and `taq_*` (`4`).
  - Strictly excluded all **26 bytecode drama scripts** (`command_id`/`param_02`), all **9 permanent exclusions** (including `ysn_story_data`), the **5 Kyouka-quarantined tables**, `srt_panel.reading`, and `taq_data.{word, chunk, assist_detail}` (`taq_data` admits `detail` + `detail_2` only).
  - Omitted `record_group_column` on all **3 composite-PK tables**: `asm_memory_gauge` (`["trigger_score", "gauge_id"]`), `nbb_score_reward` (`["id", "nbb_chara_type"]`), and `pkb_pitcher_ball_type` (`["pitcher_id", "ball_type"]`).
  - Configured `"export_mode": "template_regex"` on `srt_action.talk_text` (`r`, `text`, string PK `["action_name"]`), `cgg_gacha_info.gacha_intro` (`r`, `number`), and `arcade_list.clan_chat_title` (`sr`, `text`).
  - Set `"decode_literal_newline": true` on all 33 empirically verified `\n`-bearing Phase 4B columns (including `asm_data.detail`, which normalizes both literal `\n` and raw LF `\n`).
  - Set `"exclude_single_char_jp": true` on `asm_4_choice_data.choice_1..4` and `asm_many_answers_data.choice_1..4`.
- **`config/pattern_rules.json`** (`47 -> 53` enabled rules)
  - Added 6 Phase 4B rules: `bsm_parts_bonus_hp` (`sr`, `requires_group1_dict: true`), `bsm_parts_bonus_atk` (`sr`, `requires_group1_dict: true`), `minigame_total_score_pt` (`r`), `minigame_total_score_plain` (`r`), `minigame_archive_unlock` (`r`, plural-`1` guarded on group 2 `([2-9]|[1-9][0-9]+)問`), and `bsm_mission_bp_total` (`r`, plural-`1` guarded `([2-9]|[1-9][0-9]+)pt`).
- **`src/mimi/extract/extractor.py`**
  - Enforced `"exclude_single_char_jp": true` immediately after `is_translatable_field_value()`, quarantining 1-character JP/full-width choices (`len(decoded.strip()) <= 1`) under reason `"single_char_quiz_choice"`.
- **`src/mimi/glossary/contexts.py`**
  - Added all **129 new Phase 4B fields** to `EXPLICIT_FIELD_CONTEXTS` (`8` `unit_name`, `10` `dialogue`, `111` `ui`), maintaining `490 / 490` (100%) parity with `config/extraction_schema.json`.
  - Added the 8 Phase 4B character/speaker-name fields to `LITERAL_NAME_FIELDS` and `"Minigames_Quiz": "ui"` to `_FALLBACK_CATEGORY_CONTEXTS`.
- **`src/mimi/xuat/ownership.py`**
  - Added all `79` `Minigames` tables to `_GAMEPLAY_TABLE_AUTHORITY_RANK` in `350..428` and all `10` `Minigames_Quiz` tables in `430..439` (strictly in `350..449`, `Minigames` above `Minigames_Quiz`, `< 500`, keeping `Enemies.txt` [`60..85`] strictly above `uek_boss` [`402`]).
  - Added the 8 Phase 4B character/speaker-name fields to Tier-3 `_FIELD_AUTHORITY_RANK` in `555..562`.
- **`src/mimi/workpack/splitter.py`**
  - Added `_LOW_PRIORITY_CATEGORIES = frozenset({"Minigames", "Minigames_Quiz"})` and demoted both categories to the tail of `_group_bucket_sort_key()` (for both `unit_first=True` and `unit_first=False`) while preserving explicit `--category` filtering.
- **`src/mimi/config.py`** & **`src/mimi/extract/global_masterdb.py`**
  - Added the 8 Phase 4B character-name fields plus `"srt_panel.detail_text"` (Crunchyroll English-Shiritori rewrite exclusion) to `DEFAULT_GLOBAL_EXCLUDE_FIELDS`.
  - Added the 8 Phase 4B popup/navi fields (`arcade_list.description`, `bsm_navi_comment.description`, `kmk_navi_comment.description`, `nbb_navi_comment.description`, `pkb_navi_comment.description`, `ttk_navi_comment.description`, `srt_action.talk_text`, `asm_reaction_data.message`) to `_GLOBAL_POPUP_NEWLINE_REQUIRED_FIELDS`.
  - Bumped `GLOBAL_QUALITY_FILTER_VERSION = 7`.
- **Preserved Invariants:** `SCHEMA_VERSION = "2"`, `config/default_config.json` untouched (pre-existing local edit preserved), `BOSS_DESC_NEWLINE_PROTECTED_FIELDS`, `0_MasterDB/GuildHouse_Shared.txt`, `_assert_unique_section_headers()`, and `Enemies.txt` literal-only boundaries all intact.

---

## Verification Performed (Syntax + Read-Only Parity/Sanity Only)

- `py -3.12 -m py_compile` on all 6 modified `.py` files: **PASS**.
- `git diff --check`: **PASS** (0 whitespace or line-ending errors; `config/default_config.json` untouched by PR 4B).
- Read-only in-memory 380-table parity & sanity verification against `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (zero mutations to live `data/mimi.db`, `out/xuat`, `reports/`, `PriconneRe-TL`, or source DBs): **PASS**:
  - **Table Accounting:** `345` configured (`256` baseline + `89` PR 4B, all `required: false`) + `26` bytecode drama scripts + `9` permanent exclusions = **`380 / 380`**. All 89 tables' `pk_columns`, `fields`, and `context_columns` match live `PRAGMA table_info` 100%.
  - **Context Parity:** `490 / 490` exact set equality between `config/extraction_schema.json` non-relation fields and `EXPLICIT_FIELD_CONTEXTS`.
  - **Phase 4B Extraction Volume:** `13,921` rows (`Minigames`: `5,031` rows [`4,352` uniq]; `Minigames_Quiz`: `8,890` rows [`7,096` uniq]).
  - **`exclude_single_char_jp`:** **`404`** single-char JP/full-width choices quarantined (`single_char_quiz_choice`: `272` in `asm_4_choice_data` [`choice_1=70`, `choice_2=72`, `choice_3=63`, `choice_4=67`] + `132` in `asm_many_answers_data` [`choice_1=34`, `choice_2=38`, `choice_3=29`, `choice_4=31`]); **`3,936`** multi-char choices preserved.
  - **`template_regex` Round-Trip:** **`185 / 185` OK** (`0` failures across all 12 configured fields, including `srt_action.talk_text` `r:`/`text` with string PK `action_name: TEXT`, `cgg_gacha_info.gacha_intro` `r:`/`number`, and `arcade_list.clan_chat_title` `sr:`/`text`).
  - **`config/pattern_rules.json` Preflight (All 345 Tables):** **`53 / 53` active, `0` disabled**, **`17,104` total covered rows** (`0` enemy hits, `0` cross-table false positives; plural-`1` probes rejected on `minigame_archive_unlock` and `bsm_mission_bp_total`):
    - `bsm_parts_bonus_hp`: `1,092` rows (`1,092 -> 1`, 100% `bsm_parts.name` dict match)
    - `bsm_parts_bonus_atk`: `455` rows (`455 -> 1`, 100% `bsm_parts.name` dict match)
    - `minigame_total_score_pt`: `61` rows (`37` uniq across `asm_memory_gauge`, `nbb_score_reward`, `taq_rewards`)
    - `minigame_total_score_plain`: `20` rows (`20` uniq across `sjr_reward`, `ttk_reward`, `srt_reward`, `pkb_reward`, `kmk_reward`)
    - `minigame_archive_unlock`: `6` rows (`6` uniq across `asm_archive_completion_reward`, `taq_completion_rewards`)
    - `bsm_mission_bp_total`: `10` rows (`10` uniq in `bsm_mission`)
  - **Authority Ranks & Routing:** Verified `Minigames` (`350..428`) > `Minigames_Quiz` (`430..439`) < `500`, `Enemies` (`unit_enemy_data`) > `uek_boss`, `Units` (`unit_data.unit_name`) > `bsm_chara.name`, and Tier-3 character names in `555..562`.
- **Unverified (deferred to Chores Agent):** Test updates (`test_pr2_gameplay_domains.py`, `test_pr3_events_and_raids.py`), new `tests/test_pr4b_minigames_and_final_capture.py`, scoped `ruff`, full `pytest`, disposable live 380-table sync + `mimi export --stage` / `mimi effective-map --staged`, and git commit/push/PR on `ImaterialC/Leave-it-to-Mimi`.

---

## Live-DB Edge Cases & Notes

1. **`bsm_mission.description` count & optional future rules:** Live DB has `10` rows matching `bsm_mission_bp_total` (`100pt..1000pt`, vs. Plan Rev 4's `~20` estimate). The remaining `33` rows include 3 other clean numeric families (`パーツを(20..50)個獲得しよう` [7], `総戦力を(1500..10000)以上にしよう` [13], `フブキから(5..50)個パーツを獲得しよう` [10]) — kept literal to stay strictly within Plan Rev 4's 6-rule scope, easy to consolidate later if desired.
2. **Proactive plural-`1` guards:** Applied `([2-9]|[1-9][0-9]+)` to `minigame_archive_unlock` group 2 (`questions`) and `bsm_mission_bp_total` group 1 (`Battle Points`); `0` live rows currently have `1`, and the guard prevents `"1 questions"` / `"1 Battle Points"` on future game updates.
3. **`srt_action.talk_text` trailing whitespace (`TIMEUP` / `TIMEUP2`):** Live `TIMEUP2` contains a trailing ASCII space immediately before `\n` (`'じ、時間切れですか！？油断したです… \n「{0}」があったです…'`). `compile_template_regex_pattern()` preserves literal spaces verbatim so the compiled `r:` pattern matches the runtime string cleanly.
4. **`pkb_batter_condition.name` mixed rows:** Contains 3 names (`アヤネ`, `アサヒ`, `部員3`), 1 bare `{0}` (auto-quarantined as `non_jp_ascii`), and 5 `'選手名鑑 おまけページ'` rows. Keeping the field in `unit_name` / `LITERAL_NAME_FIELDS` / `DEFAULT_GLOBAL_EXCLUDE_FIELDS` / Tier-3 `560` matches Plan Rev 4 safely (`LITERAL_NAME_FIELDS` only triggers on surgical `fix_name()`).
5. **Single-char non-quiz & ASCII-only rows:** `sjr_name_later.name` has 1 valid single-kanji title suffix (`id=32`: `'魚'`) and intentionally does **not** set `exclude_single_char_jp`. `ais_story_data.title` has 3 ASCII code titles (`NO.HP1895L14`, `NO.HT1963PM`, `NO.UNKNOWN`) and `dvs_story_data` (`sub_story_id=5118600`) has `'0'` — all cleanly quarantined by existing `require_jp_or_fullwidth` rules.
6. **Global EN newline strip confirmed:** `arcade_list.description` has `2 / 4` overlapping rows in `redive_en_mask.db` (`20230330`) with stripped `\n` breaks, immediately guarded by `_GLOBAL_POPUP_NEWLINE_REQUIRED_FIELDS` + `GLOBAL_QUALITY_FILTER_VERSION = 7`.

---

## Test Focus

1. **Schema & 380-table accounting:** Update `tests/test_pr2_gameplay_domains.py` (line 48–49 banning `bsm_`/`arcade_`/`_drama`) and `tests/test_pr3_events_and_raids.py` (lines 41–50 `[-67:]` tail slice, `len(fields) == 361`, and `forbidden` check) to assert true architectural invariants (26 bytecode drama scripts excluded, 9 permanent exclusions absent, `EXPLICIT_FIELD_CONTEXTS` 100% parity, `schema_version == 3`, `required: false` on optional tables).
2. **`exclude_single_char_jp`:** Verify 1-char kanji/kana choices in `asm_4_choice_data` and `asm_many_answers_data` quarantine with `"single_char_quiz_choice"` while multi-char choices extract normally.
3. **`srt_action` string PK + `template_regex`:** End-to-end test covering extract -> Global import -> split -> `template_regex` export verifying `r:` (NOT `sr:`) on `srt_action.talk_text`, `r:`/`number` on `cgg_gacha_info.gacha_intro`, `sr:`/`text` on `arcade_list.clan_chat_title`, and literal fallback for non-placeholder rows.
4. **Global MasterDB exclusions & quality filter:** Verify `srt_panel.detail_text` + all 8 Phase 4B character-name fields in `DEFAULT_GLOBAL_EXCLUDE_FIELDS`, `GLOBAL_QUALITY_FILTER_VERSION == 7`, and `missing_popup_newlines` on `arcade_list.description` / Phase 4B navi fields.
5. **Phase 4B pattern rules:** Verify `bsm_parts_bonus_hp`/`bsm_parts_bonus_atk` collapse `1,547 -> 2` `sr:` rules preserving `<0>`/`<1>`, zero disabled rules across all 53 rules, and plural-`1` guards on `minigame_archive_unlock` and `bsm_mission_bp_total`.
6. **Tail workpack ordering & ownership precedence:** Verify `_LOW_PRIORITY_CATEGORIES` places `Minigames` and `Minigames_Quiz` at the tail of `split_workpacks()` for both `unit_first=True` and `unit_first=False` while `--category Minigames` / `--category Minigames_Quiz` packs them immediately; verify `Enemies` > `uek_boss`, `Minigames` > `Minigames_Quiz`, and `Units` > Phase 4B character names.

---

## Remaining Chores

- Update `tests/test_pr2_gameplay_domains.py` and `tests/test_pr3_events_and_raids.py` (remove brittle tail-slice / pre-PR4B prefix bans).
- Author `tests/test_pr4b_minigames_and_final_capture.py` covering all Test Focus items above.
- Run scoped `ruff check` on all modified/new files and full `pytest -q` suite.
- Run disposable live 380-table sync + `mimi export --stage` + `mimi effective-map --staged` check on a temporary workspace copy (never mutating live `data/mimi.db` or `out/xuat`).
- Stage only PR 4B files (keeping local `config/default_config.json` unstaged/untouched), commit on `feat/kyouka-v3-minigames-p4b`, push, and open PR 4B.
