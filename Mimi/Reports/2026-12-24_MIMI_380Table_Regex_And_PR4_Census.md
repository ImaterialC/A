# Leave-it-to-Mimi — 380-Table Regex Consolidation & PR 4 Census Report

**Date:** 2026-12-24  
**Author:** Lead Project AI (from owner local read-only census on `master_cdb_derived.db` v1.0.136 + `GlobalMasterData/20230330/redive_en_mask.db`)  
**Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `36b481954515016faaa06975945f8a17d91459f3` (256 configured tables / 361 fields; `config/pattern_rules.json`: 3 rules = 1 `sr`, 2 `r`)  
**Purpose:** Empirical input for designing a hybrid **Literal vs. Regex Consolidation** architecture across both the 256 already-registered tables and the 90 remaining PR 4 candidate tables before implementing PR 4.

---

## 1. Accounting Across All 380 Kyouka v1.0.136 Tables

- **Total materialized in `master_cdb_derived.db`:** `380`
- **Already configured (Baseline + PR 1–3):** `256`
- **Permanent exclusions:** `8` (`voice_group`, `voice_group_chara`, `skip_monster_data`, `taq_kanji_list`, `taq_necessary_word`, `taq_incorrect_word`, `equipment_enhance_rate`, `unique_equipment_enhance_rate`)
- **Bytecode drama scripts (`command_id` / `param_02`):** `26`
- **Remaining PR 4 candidates:** `90` (88 Phase 4 Minigames/Arcade + `nyx_drama_data`, `psy_drama`)

---

## 2. Part 1 — Regex & Runtime-Placeholder Audit of the 256 Registered Tables

- **Aggregate across 256 registered tables:** `71,389` unique JP strings; **`14,357` (20.1%) collapsible via numeric templates**; **`957` unique strings with runtime placeholders** (`813` in `skill_action.description`, `81` in `skill_action.level_up_disp`, `17` in `skill_data.description`, and **`46` in ordinary non-skill tables**).

### 2.1 Highest-Yield Numeric Repetition Tables (Registered 256)
| Category | Table.Field | Global | Unique | Numeric Save | Save % |
|---|---|---|---:|---:|---:|
| `StoryTitles` | `story_detail.title` | Yes | 2,756 | 2,329 | 84.5% |
| `Missions` | `stationary_mission_data.description` | Yes | 2,297 | 2,244 | 97.7% |
| `StoryTitles` | `chara_story_status.unlock_story_name` | Yes | 1,635 | 1,277 | 78.1% |
| `Quests` | `quest_data.quest_name` | Yes | 1,091 | 1,006 | 92.2% |
| `Events` | `hatsune_quest.quest_name` | Yes | 1,052 | 964 | 91.6% |
| `Events` | `shiori_quest.quest_name` | Yes | 1,012 | 927 | 91.6% |
| `Events` | `hatsune_stationary_mission_data.description` | Yes | 963 | 684 | 71.0% |
| `Talent` | `talent_quest_data.quest_name` | **No** | 500 | 495 | **99.0%** |
| `Missions` | `emblem_mission_data.description` | Yes | 1,205 | 453 | 37.6% |
| `StoryTitles` | `event_story_detail.title` | Yes | 686 | 421 | 61.4% |
| `Events` | `hatsune_special_mission_data.description` | Yes | 534 | 412 | 77.2% |
| `Items` | `item_data.item_name` | Yes | 1,400 | 330 | 23.6% |
| `Talent` | `unit_role_mastery_slot_data.name` | **No** | 320 | 288 | **90.0%** |
| `StoryTitles` | `story_detail.sub_title` | Yes | 2,977 | 259 | 8.7% |
| `Missions` | `limited_mission_detail.description` | **No** | 309 | 214 | 69.3% |
| `Enemies` | `enemy_m_parts.name` *(KEEP LITERAL — `PriconneBossDescFixup` `allowRegex=false`)* | Yes | 374 | 202 | 54.0% |
| `StoryTitles` | `tower_story_detail.title` | Yes | 179 | 177 | **98.9%** |
| `Talent` | `knight_mission_data.description` | **No** | 257 | 170 | 66.1% |
| `StoryTitles` | `seven_story_data.title` | **No** | 326 | 164 | 50.3% |
| `DawnLabyrinth` | `labyrinth_mission.description` | **No** | 155 | 119 | 76.8% |
| `BattlePass` | `battlepass_limited_mission.description` | **No** | 90 | 57 | 63.3% |
| `Events` | `seven_common_mission_data.description` | **No** | 95 | 56 | 58.9% |
| `DawnLabyrinth` | `labyrinth_relic.effect_description` | **No** | 109 | 51 | 46.8% |
| `Dimension` | `invasion_relic.effect_description` | **No** | 76 | 48 | 63.2% |
| `Raids` | `sre_mission_data.description` | **No** | 87 | 47 | 54.0% |
| `SystemUI` | `content_release_data.dialog` | Yes | 47 | 42 | 89.4% |
| `Dimension` | `zodiac_mission.description` | **No** | 72 | 39 | 54.2% |
| `Events` | `seven_quest_data.quest_name` | **No** | 47 | 39 | 83.0% |
| `Quests` | `training_quest_data.quest_name` | Yes | 40 | 38 | 95.0% |
| `Dimension` | `mirage_nemesis_quest_display.quest_name` | **No** | 35 | 31 | 88.6% |
| `Dome` | `dome_mission_data.description` | **No** | 21 | 20 | 95.2% |
| `Raids` | `legion_mission_data.description` | **No** | 29 | 20 | 69.0% |
| `Colosseum` | `colosseum_mission_data.description` | **No** | 26 | 19 | 73.1% |

### 2.2 Top Collapsed Templates Across Registered Tables
- `メインクエスト<N>-<N> (NORMAL)をクリアしよう`: **1,145 -> 1** (`save=1,144`)
- `クリアランクの☆を<N>個集めよう`: **510 -> 1** (`save=509`)
- `スペシャルバトルのボスのHPを<N>まで減らそう`: **309 -> 1** (`save=308`)
- `第<N>部 第<N>章 第<N>話`: **292 -> 1** (`save=291`)
- `メインクエスト<N>-<N> (HARD)をクリアしよう`: **240 -> 1** (`save=239`)
- `<N>月<N>日のストーリー<N>` / `<N>月<N>日のストーリー`: **163 + 98 -> 2** (`save=259`)
- `ルナの塔 第<N>章 第<N>話` / `オープニング`: **149 + 30 -> 2** (`save=177`)
- `第<N>章 第<N>話`: **145 -> 1** (`save=144`)
- `紅焔/蒼波/翠嵐/珀天/紫冥の深域<N>-<N>` (JP-only): **500 -> 5** (`save=495`)
- `ルナの塔<N>階をクリアしよう` / `EXクエストをクリアしよう`: **77 + 56 -> 2** (`save=131`)
- `メインクエスト<N>-<N> (VERY HARD)をクリアしよう`: **69 -> 1** (`save=68`)
- `<N>th Anniversary 第<N>話` / `<N> Year Anniversary 第<N>話`: **61 + 52 -> 2** (`save=111`)
- `ノードを<N>個強化完了しよう` (JP-only): **48 -> 1** (`save=47`)
- `<N>キャラをRANK<N>にしよう` (42), `<N>キャラ獲得しよう` (35), `プレイヤーLvを<N>にしよう` (33), `★を累計<N>個獲得しよう` (31, JP-only), `メインクエスト<N>-<N>（NORMAL）クリアで解放` (30), plus per-area `<Area> <N>-<N>` quest names (`29–30` stages each).

### 2.3 Ordinary Non-Skill Runtime Placeholders (`{0}` / `{1}` — Cannot Match as Literals In-Game!)
- `gift_message.discription`: **24** unique (e.g., `「{1}」で獲得したアイテムです。`)
- `caravan_buddy.description` (7), `effect_description1` (6), `effect_description2` (1): **14** unique (`出目の合計が{0}以上になるまで\n...`)
- `season_pack.receive_text`: **3** unique (`...{1}日目のアイテムセット`)
- `shop_item_description.description`: **2** unique
- `hatsune_unlock_unit_condition.top_description` (1), `description_2` (1): **2** unique (`残り{0}体`)
- `sd_navi_comment.description`: **1** unique (`こちらは{0}ルピで\n...`)

---

## 3. Part 2 — Audit of the 90 Remaining PR 4 Candidate Tables

- **Aggregate across 90 candidates:** `15,574` unique JP strings; **`1,899` collapsible via numeric templates**; **`23` unique runtime placeholders**.
- **Top-heavy concentration:** Just **4 families** account for **13,643 / 15,574 (87.6%)** of all Phase 4 strings:
  1. **`asm` (6 tables, 6,731 uniq, 1.9% numeric save, Global=False):** Trivia quiz (`asm_data.detail` 2,047 questions; `asm_4_choice_data` 3,258 choices; `asm_many_answers_data` 900 choices; `asm_reaction_data.message` 511 dialogues; `asm_memory_gauge` 12 -> 1; `asm_archive_completion_reward` 3 -> 1).
  2. **`taq` (4 tables, 3,588 uniq, 0.5% numeric save, Global=False):** Word/Kanji trivia (`taq_data`: `assist_detail` 1,164, `word` 1,122, `detail_2` 1,085, `chunk` 149, `detail` 46; `taq_rewards` 13 -> 1; `taq_genre` 6; `taq_completion_rewards` 3 -> 1). **High collision/wordplay risk** on `taq_data.word` / `assist_detail` / `chunk` and short `asm_*` choices (`<N>人`, `<N>本`).
  3. **`bsm` (8 tables, 1,788 uniq, 89.9% numeric save = 1,608 saved!, Global=False):**
     - `bsm_parts_bonus.description`: **1,547 -> 17 numeric skeletons** (`<Part>に<<N>>HP+<N>%` / `攻撃力+<N>%`, 91 rows each = **98.9% compression!**).
     - `bsm_mission.description`: **43 -> 6** (`save=37`).
     - `bsm_chara.effect_description`: **62 -> 21** (`save=41`).
  4. **`srt` (4 tables, 1,536 uniq, 0% numeric save, 19 runtime placeholders, Global=True):**
     - `srt_panel.reading` (**727 uniq — EXCLUDED**).
     - `srt_panel.detail_text` (**735 uniq**, Global=True).
     - `srt_top_talk.talk_text` (**45 uniq**, Global=True).
     - `srt_action.talk_text` (**28 uniq, string PK `action_name: TEXT`, 19/28 have `{0}`/`{1}`** -> MUST be regex to match in-game!).
  5. **All other 68 tables combined (incl. `nyx_drama_data`, `psy_drama`, `arcade_*`, `sjr_*`, `psy_*`, `obtent_*`, `cgg_*`, `ysn_*`, `fpc_*`, `nbb_*`, `pkb_*`, sub-stories):** Only **~1,931 unique strings total**!
     - Notable regex/placeholder items in this group:
       - `cgg_gacha_info.gacha_intro`: **3/3** have `{0}` (`1回メダル{0}枚！\n...`).
       - `arcade_list.clan_chat_title`: **1/4** has placeholder.
       - `累計スコアを<N>pt 獲得しよう` (**37 -> 1** across `asm_memory_gauge`, `nbb_score_reward`, `taq_rewards`).
       - `スコアを累計で<N>獲得しよう` (**15+ -> 1** across `sjr_reward`, `ttk_reward`, `srt_reward`, `pkb_reward`, `kmk_reward`).
       - `lsv_story_data.title` (15 -> 1), `asb_story_data.title` (22 -> 3), `obtent_deco_list`/`obtent_object_list` (`<Name> <N>品目`), `ske_story_data`, `svd_story_data`, `mhp_story_data`, `xac_story_data`.
     - **Suspicious/non-UI column to verify empirically:** `ysn_story_data.title` (135 rows, sample `前半_アオイ`, `後半_ハツネ` — confirm whether displayed in UI or internal key).

---

## 4. Key Architectural Constraints for Design Evaluation

1. **`PriconneBossDescFixup.dll` Rev 3 hard constraint:** Queries XUAT with `allowRegex=false, allowToken=false`. Therefore **all `0_MasterDB/Enemies.txt` entries** (enemy/boss names, `enemy_m_parts`, boss comments, enemy skill plates) MUST remain **100% literal** — never convert enemy/boss text to `r:` regex.
2. **XUAT runtime performance:** Literal lookups are `O(1)` hash checks; `r:` / `sr:` regexes run linearly `O(N)` on cache miss. Regex consolidation is a massive win when **~50–150 high-yield anchored regexes replace ~10,000–15,000 repetitive rows** (or fix ~69 unmatchable `{0}`/`{1}` runtime templates), and a net loss if applied to unique prose/quiz sentences (`asm_*`, `taq_*`).
3. **No global false-match hazards:** Never generalize bare short numeric strings like `<N>人`, `<N>本`, or `<N>番` into global regexes without unambiguous surrounding context.
4. **Compatibility with existing Mimi flows:** Any regex-compiled entries must remain clean and deterministic across `splitter.py` (workpack dedup/translation), `validator.py` (placeholder + `.NET` regex check), `ownership.py` / `exporter.py` (single-header invariant, `Z_Shared.txt` vs catalog placement, no duplicate/conflicting regexes), `global_masterdb.py`, `bootstrap_from_managed_tree()`, `sync_manual_edits()`, and `undo`.
