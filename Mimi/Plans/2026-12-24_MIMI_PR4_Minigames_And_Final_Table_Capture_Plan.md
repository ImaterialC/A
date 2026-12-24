# Leave-it-to-Mimi — PR 4 Initial Implementation Plan (Rev 3 Draft: Hybrid Regex Consolidation + Final 380-Table Capture)

**Date:** 2026-12-24  
**Revision:** Rev 3 (Initial Draft by Lead AI for Local Smart Agent `/plan` Tempering)  
**Author:** Lead Project AI (Tier 1, GitHub MCP — remote source + owner census grounded)  
**Status:** Draft for Local Smart Agent Audit & Tempering (Do NOT code directly from this draft until tempered against local DBs & full source)  
**Target Repo & Base:** `ImaterialC/Leave-it-to-Mimi` `origin/main` @ `36b481954515016faaa06975945f8a17d91459f3`  
**Empirical Inputs & References:**
- 380-Table Regex & PR 4 Census Report: `Mimi/Reports/2026-12-24_MIMI_380Table_Regex_And_PR4_Census.md` (`ImaterialC/A@490842c41a7c36b66bbfaf6507062dce6aa700f2`)
- Umbrella Plan (Rev 2) & Sign-Off: `ImaterialC/A@7cb5cac3a5c02a7255e0fe9cb23742280b25640b`, `ImaterialC/A@a6e53b4f349780e9794535bbac08f705b67e27bc`
- Upstream Kyouka `v1.0.136` (380-table) contract: `ImaterialC/Kyouka-Asset-Explorer-Beta` `main` @ `2bb1661fd32aec85c643ddac1e0c7cc7794491d9`

---

## 1. Executive Summary & Architectural Thesis

Empirical auditing of **all 380 Kyouka `v1.0.136` tables** (`256` already registered + `90` remaining PR 4 candidates + `26` bytecode drama scripts + `8` permanent exclusions) proved that **pure literal-only expansion is wasteful and leaves real in-game bugs**, while **blanket regex conversion would hurt XUAT performance**:

1. **Massive repetitive numeric bloat across all 380 tables:**
   - Registered `256` tables (`71,389` unique JP strings): **`14,357` strings (20.1%)** collapse via numeric skeletons (e.g., `メインクエスト<N>-<N> (NORMAL)をクリアしよう` = `1,145 -> 1`; `クリアランクの☆を<N>個集めよう` = `510 -> 1`; 5 JP-only Deep Quest realms `紅焔/蒼波/翠嵐/珀天/紫冥の深域<N>-<N>` = `500 -> 5`; `スペシャルバトルのボスのHPを<N>まで減らそう` = `309 -> 1`; `story_detail.title` = `2,329` saved; `quest_data`/`hatsune_quest`/`shiori_quest` = `2,897` saved).
   - Remaining `90` PR 4 tables (`15,574` unique JP strings): **`1,899` strings** collapse via numeric skeletons, dominated by `bsm_parts_bonus.description` (**`1,547 -> 17` templates = 98.9% compression**!).
2. **Real in-game matching bug (`69` non-skill runtime `{0}`/`{1}` placeholders):**
   - `46` unique rows across registered tables (`gift_message.discription` 24, `caravan_buddy.*` 14, `season_pack.receive_text` 3, `shop_item_description.description` 2, `hatsune_unlock_unit_condition.*` 2, `sd_navi_comment.description` 1) and `23` rows across PR 4 (`srt_action.talk_text` 19/28, `cgg_gacha_info.gacha_intro` 3/3, `arcade_list.clan_chat_title` 1) contain runtime `{0}`/`{1}` placeholders that **never match as literals in-game**.
3. **True unique prose/quiz content stays `O(1)` literal:**
   - `asm_*` (`6,731` uniq, `1.9%` numeric save) and `taq_*` (`3,588` uniq, `0.5%` numeric save) are 66.3% of Phase 4 volume and consist of genuinely distinct trivia questions/answers that **must not** be turned into thousands of slow `O(N)` regexes (and require collision/wordplay triage).
   - Excluding `asm`, `taq`, `bsm`, and `srt_panel.reading`, the other **~78 PR 4 tables total only ~2,800 unique strings**.

### Lean Hybrid Strategy (Reuse Existing Mimi Infrastructure — Zero Overengineering)
Instead of inventing a complex auto-regex discovery system, combine **three small, proven mechanisms** delivered in **two cleanly verifiable PRs (`PR 4A` -> `PR 4B`)**:
- **Mechanism A — Curated `config/pattern_rules.json` Expansion:** Reuse Mimi's existing `PatternRule` + `preflight_pattern_rules()` pipeline (already wired into `splitter.py` & `ownership.py`, currently holding only 3 rules) to collapse ~8,000–13,000 mechanical numeric lines into ~40–70 fast anchored `r:`/`sr:` rules with **0 AI tokens** and automatic future-proofing for new Cygames stages/missions.
- **Mechanism B — Lightweight Non-Skill `{0}`/`{1}` `template_regex` Export Mode:** Reuse `dotnet_regex_escape()` / placeholder compilation in `src/mimi/xuat/patterns.py` to export the `69` non-enemy runtime `{0}`/`{1}` templates as valid `.NET` `r:"^...$"=` rules so they actually match in-game.
- **Mechanism C — Final Phase 4 Table Capture (`<= 346 / 380`):** Admit all verified safe Phase 4 tables (`required: false`) with bounded catalog sizing (`Minigames.txt` + `Minigames_Quiz.txt`), tail-priority workpack ordering in `splitter.py`, strict `350..449` authority ranks, and empirically audited exclusions.

---

## 2. Hard Invariants & Red Lines (Non-Negotiable)

1. **`PriconneBossDescFixup.dll` Rev 3 Literal-Only Boundary (`0_MasterDB/Enemies.txt`):**
   - `PriconneBossDescFixup.dll` queries XUAT with `allowRegex=false, allowToken=false`.
   - **NEVER** apply `PatternRule` or `template_regex` to any table routed to `0_MasterDB/Enemies.txt` (`unit_enemy_data`, `enemy_comment_override`, `enemy_parameter`, `enemy_m_parts`, `*_enemy_parameter`, `secret_dungeon_enemy_info`, enemy-only `skill_data` — keep `【スキル{0}】` -> `【スキル１】..【スキル４】` literal expansion untouched).
2. **Zero Global Short-String Regex Poisoning:**
   - Never generalize bare short numeric strings (`<N>人`, `<N>本`, `<N>番`, single kanji/kana) into global regexes. Every curated regex MUST have unambiguous surrounding JP context and full-line `^...$` anchors.
3. **Strict Table & Column Exclusions:**
   - Exclude all **26 bytecode drama scripts** (`command_id`/`param_02`, incl. `travel_top_event_drama`), all **8 permanent exclusions** (`voice_group`, `voice_group_chara`, `skip_monster_data`, `taq_kanji_list`, `taq_necessary_word`, `taq_incorrect_word`, `equipment_enhance_rate`, `unique_equipment_enhance_rate`), the **5 Kyouka-quarantined tables**, and **`srt_panel.reading`** (727 uniq Shiritori kana keys).
   - Never force a non-UI or XUAT-poisoning column/table in just to hit 346 (specifically audit `taq_data.{word,assist_detail,chunk}`, `asm_*` short choices, and `ysn_story_data.title` locally).
4. **Core Mimi Invariants:**
   - Python 3.12 stdlib-only; SQLite `SCHEMA_VERSION = "2"`; `config/extraction_schema.json` `schema_version = 3`; `config/default_config.json` safety defaults untouched (`ops.pilot_verified_modes = []`, `ops.agent_jobs_dir = null`); `BOSS_DESC_NEWLINE_PROTECTED_FIELDS`, `0_MasterDB/GuildHouse_Shared.txt`, and `_assert_unique_section_headers()` intact.

---

## 3. Recommended Two-PR Split (`PR 4A` -> `PR 4B`)

Splitting into **PR 4A (Engine + 256-Table Regex/Placeholder Rollout)** and **PR 4B (Phase 4 Final Table Capture)** isolates risk: PR 4A can be validated against the known 256-table corpus and `effective-map --staged` before adding 90 new tables in PR 4B. *(Smart Agent: push back if you believe a single unified PR is strictly cleaner after inspecting local files.)*

---

### PR 4A — Curated Regex Consolidation & Non-Skill `{0}`/`{1}` Template Compiler (256-Table Baseline)

#### 4A.1 Hardening `config/pattern_rules.json` & Pipeline Wiring
Files to inspect & update: `config/pattern_rules.json`, `src/mimi/xuat/patterns.py`, `src/mimi/xuat/ownership.py`, `src/mimi/xuat/exporter.py`, `src/mimi/workpack/splitter.py`, `src/mimi/ops/auto_flow.py`, `src/mimi/db/store.py` *(verify exact call sites locally)*.

1. **Verify & close any `pattern_rules` wiring gaps in `auto_flow.py` / `store.py`:**
   - Confirm that `mimi.bat` / `auto_sync()` / `auto_start()` / `auto_collect_apply()` / `mimi status` / `mimi units` all account for `preflight_pattern_rules()` (`covered_entry_ids`) consistently so pattern-covered entries never show up as "pending" in the launcher dashboard or get packed into Agent/ZIP workpacks.
   - *(UNVERIFIED remotely — Smart Agent MUST inspect `src/mimi/ops/auto_flow.py` and `src/mimi/db/store.py` directly.)*
2. **Optional schema extensions on `PatternRule` (`src/mimi/xuat/patterns.py`):**
   - Add optional `target_fields: tuple[str, ...] = ()` (e.g. `["stationary_mission_data.description"]`) alongside `target_tables` so a rule can target a specific column without touching sibling columns in the same table.
   - Evaluate optional `target_file: str = ""` (defaulting to `0_MasterDB/Z_Shared.txt` as today, or routing domain-specific rules to their catalog file e.g. `0_MasterDB/Missions.txt`, `0_MasterDB/StoryTitles.txt`, `0_MasterDB/Talent.txt` under a single `// --- Pattern Rules (Curated) ---` section while keeping `_assert_unique_section_headers()` intact).
   - Ensure full-width vs ASCII digit safety: either restrict captures to ASCII `[0-9]+` (preventing full-width numeral leaks into EN, matching existing `chara_story_episode` / `tower_story_*`) or verify empirically whether any target table uses full-width digits.
3. **Curated High-Yield Rules for the 256 Registered Tables (`config/pattern_rules.json`):**
   Smart Agent to verify exact live strings, Global EN phrasing conventions, and zero cross-rule overlap on `master_cdb_derived.db` for these top cohorts:
   - **Missions (`Missions` / `Events` / `Talent` / `DawnLabyrinth` / `BattlePass` / `Raids` / `Dimension` / `Dome` / `Colosseum`):**
     - `メインクエスト([0-9]+)-([0-9]+) \((NORMAL|HARD|VERY HARD)\)をクリアしよう` (`1,454` rows -> `1` rule; check exact spacing/parens in DB)
     - `クリアランクの☆を([0-9]+)個集めよう` (`510` -> `1`)
     - `スペシャルバトルのボスのHPを([0-9]+)まで減らそう` (`309` -> `1`)
     - `ルナの塔([0-9]+)階をクリアしよう` (`77` -> `1`) & `ルナの塔([0-9]+)階EXクエストをクリアしよう` (`56` -> `1`)
     - `ノードを([0-9]+)個強化完了しよう` (`48` -> `1`, JP-only)
     - `([0-9]+)キャラをRANK([0-9]+)にしよう` (`42` -> `1`), `([0-9]+)キャラ獲得しよう` (`35` -> `1`), `プレイヤーLvを([0-9]+)にしよう` (`33` -> `1`)
     - `★を累計([0-9]+)個獲得しよう` (`31` -> `1`, JP-only)
     - Additional empirically verified mission templates (`hatsune_stationary_mission_data`, `limited_mission_detail`, `labyrinth_mission`, `knight_mission_data`, `emblem_mission_data`, `sre_mission_data`, `zodiac_mission`, `battlepass_limited_mission`, `seven_common_mission_data`) where 1 rule cleanly replaces `>= 10–15` rows with zero grammar ambiguity (watch singular/plural `1` vs `N`!).
   - **Story Titles (`StoryTitles`):**
     - Existing 3 rules (`chara_story_episode`, `tower_story_episode`, `tower_story_opening`) stay intact.
     - `第([0-9]+)部 第([0-9]+)章 第([0-9]+)話` (`292` -> `1`), `第([0-9]+)章 第([0-9]+)話` (`145` -> `1`)
     - `([0-9]+)月([0-9]+)日のストーリー([0-9]+)` & `([0-9]+)月([0-9]+)日のストーリー` (`261` -> `2`, verify date format e.g. `MM/DD Story N` vs month names)
     - `([0-9]+)th Anniversary 第([0-9]+)話` & `([0-9]+(?:\.[0-9]+)?) Year Anniversary 第([0-9]+)話` (`113` -> `2`)
     - Check `event_story_detail.title` (`421` saved) and `seven_story_data.title` (`164` saved) on live DB for clean numeric patterns.
   - **Quests & Progression (`Talent`, `Quests`, `SystemUI`):**
     - 5 JP-only Deep Quest realms in `talent_quest_data.quest_name`: `紅焔/蒼波/翠嵐/珀天/紫冥の深域([0-9]+)-([0-9]+)` (**`500` -> `5` rules** — check canonical Glossary v4 English realm names!).
     - `content_release_data.dialog`: `メインクエスト([0-9]+)-([0-9]+)（NORMAL）クリアで解放` (`30` -> `1`).
     - `training_quest_data.quest_name` (`38` saved), `unit_role_mastery_slot_data.name` (`288` saved, JP-only), `mirage_nemesis_quest_display.quest_name` (`31` saved) — verify exact live patterns.
     - **Explicit local evaluation item (`quest_data`, `hatsune_quest`, `shiori_quest` — `2,897` saved):** Check whether a single `sr:` rule `^(.+)[ 　]([0-9]+)-([0-9]+)$` with `requires_group1_dict: true` (backed by `quest_area_data` / `hatsune_quest_area` / `shiori_quest_area` literal translations) safely covers all ~2,897 stage names — OR whether area-name mismatches or `H`/`VH` suffixes make literal Global reuse safer for those 3 tables.
4. **Interaction with `global_masterdb.py`, `bootstrap_from_managed_tree()`, and `sync_manual_edits()`:**
   - Ensure `preflight_pattern_rules()` + `export --apply` cleanly retire previously exported literal keys that are now superseded by a curated rule (zero duplicate literal + regex bloat).
   - Ensure `import_global_masterdb()` skips or tolerates pattern-covered entries without generating noisy warnings or conflicts.
   - Keep `mimi effective-map --staged` verifying zero `REGEX_EXACT_DUPLICATE_BLOCKED` and zero unmanaged regex shadowing.

#### 4A.2 Lightweight Non-Skill `{0}`/`{1}` Runtime Placeholder Compiler (`template_regex`)
Files to inspect & update: `config/extraction_schema.json`, `src/mimi/xuat/patterns.py`, `src/mimi/xuat/ownership.py`, `src/mimi/xuat/exporter.py`, `src/mimi/workpack/validator.py`, `src/mimi/skill/state.py` (`bootstrap_from_managed_tree`).

1. **Inspect all `46` registered + `23` Phase 4 runtime-placeholder rows on live `master_cdb_derived.db`:**
   - Registered (`46`): `gift_message.discription` (24), `caravan_buddy.{description,effect_description1,effect_description2}` (14), `season_pack.receive_text` (3), `shop_item_description.description` (2), `hatsune_unlock_unit_condition.{top_description,description_2}` (2), `sd_navi_comment.description` (1).
   - Phase 4 (`23`): `srt_action.talk_text` (19), `cgg_gacha_info.gacha_intro` (3), `arcade_list.clan_chat_title` (1).
2. **Design the simplest safe compilation contract:**
   - Workers continue translating ordinary entries normally with `{0}`, `{1}` verbatim (zero worker protocol changes; existing Gate 1 placeholder validation already enforces `{0}`/`{1}` parity!).
   - At export time (`exporter.py`), for non-enemy ordinary literal entries containing `{N}` (either triggered by schema `"export_mode": "template_regex"` on specific fields or automatic for any non-enemy literal row with `{\d+}` — Smart Agent to pick the cleaner option):
     - Compile JP `{N}` -> `.NET` capture group using `dotnet_regex_escape()`, and map EN `{N}` -> `${g}` (with backreference `\g` if the same `{N}` repeats in JP, and escaping literal `$` in EN).
     - **Capture class decision (CRITICAL — verify on live rows):**
       - Numeric-only slots (e.g., `残り{0}体`, `{0}ルピ`, `メダル{0}枚`, `{1}日目`, dice totals `{0}`): capture `([0-9,]+)` or `(\d+(?:,\d+)*)` so the regex cannot over-match prose.
       - Text/name slots (e.g., `「{1}」で獲得したアイテムです。`, Shiritori `「{0}」か\n「{1}」で始まるのは…`): use bounded/non-greedy `(.+?)` (or `sr:` if the inner `{1}` itself needs dictionary translation — Smart Agent to evaluate `r:` vs `sr:` carefully on `gift_message` and `srt_action`!).
     - Handle embedded `\n` cleanly in single-line XUAT `r:"^...$"=` format (escaped `\n` inside pattern & replacement, matching Kevga XUAT 5.2 codec).
     - Verify `bootstrap_from_managed_tree()` and `sync_manual_edits()` handle these emitted `r:` lines cleanly (or keep a lightweight comment stamp / ignore non-skill `r:` lines cleanly during literal edit sync).
     - Validate every compiled `template_regex` rule via Python `re` + `.NET` regex smoke check (reusing `src/mimi/skill/dotnet.py` or `verify_dotnet_regex`).

---

### PR 4B — Final Phase 4 Table Capture (`<= 90` Remaining Tables -> `<= 346 / 380`)

#### 4B.1 Empirical Live-DB Triage of the 90 Remaining Candidates
Before adding entries to `config/extraction_schema.json`, Smart Agent MUST inspect live `master_cdb_derived.db` + Global `redive_en_mask.db` on all 90 remaining non-bytecode tables:

1. **Core Minigames, Arcade & Verified Non-Bytecode Sub-Stories (~80 tables -> `0_MasterDB/Minigames.txt`, category `Minigames`):**
   - **`bsm_*` (8 tables):** `bsm_parts_bonus.description` (1,547 rows -> collapse via **PR 4B `config/pattern_rules.json` rules** into `2` `sr:` or `17` `r:` rules after verifying `<0>`/`<1>` tags on live DB!), `bsm_mission` (43 -> ~6 via pattern rules or literal), `bsm_chara`, `bsm_parts`, `bsm_solo_mode`, `bsm_navi_comment`, `bsm_default_machines`, `bsm_background`.
   - **`srt_*` (4 tables, Global=True):**
     - `srt_panel`: admit `detail_text` (735 uniq) ONLY; **STRICTLY EXCLUDE `srt_panel.reading`** (727 uniq).
     - `srt_action`: **string PK `["action_name"]` (`TEXT`)**; `talk_text` (28 uniq, 19 with `{0}`/`{1}` -> compiled via Mechanism B `template_regex`!). Verify `_group_sort_key()`, `format_record_key()`, `global_masterdb.py`, `splitter.py`, and `exporter.py` handle string PKs cleanly with zero `int`/`str` comparison bugs, and audit Global EN `srt_action` / `srt_panel.detail_text` for English-letter Shiritori hacks.
     - `srt_top_talk`, `srt_reward`.
   - **Other Minigames, Arcade & Non-Bytecode Drama Titles (~68 tables, ~1,931 uniq total):**
     - `arcade_list` (incl. `clan_chat_title` placeholder), `arcade_description`, `arcade_story_list`, `sjr_*` (6), `psy_*` (3, incl. `psy_drama`), `nyx_*` (3, incl. `nyx_drama_data`), `obtent_*` (4), `cgg_*` (3, incl. `cgg_gacha_info.gacha_intro` `{0}`), `nbb_*` (4, composite PK `nbb_score_reward`), `pkb_*` (4, composite PK `pkb_pitcher_ball_type`), `ttk_*` (4), `kmk_*` (2), `fke_*` (2), `uek_*` (2), `apg_attraction_data`, `pct_reward`, and all sub-story tables (`fpc_story_data`, `dvs_story_data`, `dsb_story_data`, `mme_story_data`, `mhp_story_data`, `alces_story`, `won_story_data`, `asb_story_data`, `svd_story_data`, `bmy_story_data`, `xac_story_data`, `ais_story_data`, `tpr_story_data`, `wtm_story_data`, `xeh_story_data`, `ssp_story_data`, `lss_story_data`, `nyd_story_data`, `rag_story_data`, `wts_story_data`, `omp_story_data`, `abd_story_data`, `lsv_story_data`, `ske_story_data`, `lto_story_data`).
     - **Explicit local inspection required on `ysn_story_data.title`** (135 rows, sample `前半_アオイ`, `後半_ハツネ`): verify whether it is displayed in UI or an internal identifier; exclude if non-UI.
     - Add curated Phase 4 `pattern_rules.json` rules for cross-minigame score missions (`累計スコアを([0-9]+)pt 獲得しよう`, `スコアを累計で([0-9]+)獲得しよう`, `アーカイブを([0-9]+)%（([0-9]+)問）解放しよう`, plus repetitive numbered sub-stories if clean).

2. **Quiz Banks (`asm_*` 6 tables = 6,731 uniq; `taq_*` 4 tables = 3,588 uniq -> `0_MasterDB/Minigames_Quiz.txt`, category `Minigames_Quiz`):**
   - Keep separate from `0_MasterDB/Minigames.txt` so `Minigames.txt` stays compact (<3,000 lines) and reviewable.
   - **Mandatory wordplay & XUAT-collision audit on `taq_data` & `asm_*`:**
     - Inspect all 5 columns of `taq_data` (`detail`, `detail_2`, `word`, `assist_detail`, `chunk`): verify whether `word` / `assist_detail` / `chunk` are Japanese kanji/reading puzzle answers whose translation would break the quiz mechanic or collide globally with short UI nouns (just like `taq_kanji_list` / `taq_necessary_word` / `taq_incorrect_word`). Exclude any column empirically confirmed to break mechanics or poison XUAT.
     - Inspect `asm_4_choice_data` (`choice_1..4`) and `asm_many_answers_data` (`choice_1..4`) for dangerous 1-char / short generic collisions (e.g., `0人`, `10番`, `クモ`) — remember Tier-2 authority ranks (`350..449`) ensure core/gameplay tables always own shared keys, while `asm_memory_gauge` (composite PK `["trigger_score", "gauge_id"]`), `asm_archive_completion_reward`, `taq_rewards`, and `taq_completion_rewards` collapse cleanly via `pattern_rules.json`.

#### 4B.2 Module-Level Changes for PR 4B
1. **`config/extraction_schema.json`:** Append verified PR 4 tables (`required: false`, `schema_version: 3`), omit `record_group_column` on all 3 composite-PK tables (`asm_memory_gauge`, `nbb_score_reward`, `pkb_pitcher_ball_type`), set `export_mode: "template_regex"` (or auto mode per PR 4A design) on runtime-placeholder fields, and verify exact `decode_literal_newline` per column (note `asm_data.detail` has both literal `\n` [6] and raw LF [4]!).
2. **`src/mimi/glossary/contexts.py`:** Maintain 100% `EXPLICIT_FIELD_CONTEXTS` parity; add `"Minigames_Quiz": "ui"` to `_FALLBACK_CATEGORY_CONTEXTS`; add standalone Phase 4 speaker/character-name fields (`pkb_navi_comment.character_name`, `nbb_navi_comment.character_name`, `bsm_navi_comment.character_name`, `ttk_navi_comment.character_name`, `kmk_navi_comment.character_name`, `obtent_navi_comment.character_name`, `bsm_chara.name`, `pkb_batter_condition.name` — verify empirically) to `LITERAL_NAME_FIELDS`.
3. **`src/mimi/xuat/ownership.py`:**
   - Assign primary PR 4 tables to `_GAMEPLAY_TABLE_AUTHORITY_RANK` in **`350..449`** (strictly `> 347` from PR 3 and `< 500` Tier-3 cutoff), placing `Minigames` above `Minigames_Quiz` so quiz choices never hijack regular minigame labels.
   - Assign Phase 4 speaker/character-name fields to Tier-3 `_FIELD_AUTHORITY_RANK` **`>= 555`** (and pure speaker-mention tables if any to `>= 555`).
   - Verify `_group_sort_key()` handles string PK `srt_action.action_name` with zero `int`/`str` comparison errors.
4. **`src/mimi/workpack/splitter.py`:**
   - Demote `_LOW_PRIORITY_CATEGORIES = frozenset({"Minigames", "Minigames_Quiz"})` to the tail of default non-unit workpack ordering (so ~10k+ minigame/quiz lines never starve `Missions`, `Quests`, `Raids`, `StoryTitles`, or `SystemUI` in `auto-start`, while explicit `--category Minigames` / `--category Minigames_Quiz` works directly).
5. **`src/mimi/config.py` & `src/mimi/extract/global_masterdb.py`:**
   - Add verified Phase 4 character-name fields to `DEFAULT_GLOBAL_EXCLUDE_FIELDS` and multi-line navi/popup fields (`pkb_navi_comment.description`, `nbb_navi_comment.description`, `bsm_navi_comment.description`, `ttk_navi_comment.description`, `kmk_navi_comment.description`, `srt_top_talk.talk_text`, `srt_action.talk_text`, `asm_reaction_data.message` — verify empirically) to `_GLOBAL_POPUP_NEWLINE_REQUIRED_FIELDS`; bump `GLOBAL_QUALITY_FILTER_VERSION = 7`.
6. **Existing Test Updates (Chores Pass):**
   - Update brittle assertions in `tests/test_pr2_gameplay_domains.py` (lines 48–49) and `tests/test_pr3_events_and_raids.py` (lines 42–49) to assert true invariants (26 bytecode drama scripts + 8 permanent exclusions + `EXPLICIT_FIELD_CONTEXTS` parity) rather than `[-67:]` tail slicing or banning `bsm_`/`arcade_`/`psy_drama`.

---

## 4. Open Questions & Verification Items for Local Smart Agent (`/plan` Tempering)

Because this initial plan was drafted remotely by Lead AI, **Smart Agent MUST inspect local code and read-only DBs directly** to resolve and challenge these concrete points before finalizing the plan:

1. **`auto_flow.py` / `store.py` `pattern_rules` integration:** Confirm whether `auto_sync`, `auto_start`, `mimi status`, and `mimi units` currently honor `config/pattern_rules.json` `covered_entry_ids`, or whether wiring is missing.
2. **Quest stage `<AreaName> <N>-<N>` (`2,897` rows across `quest_data`, `hatsune_quest`, `shiori_quest`):** Check empirically whether 1 `sr:` rule with `requires_group1_dict: true` covers them cleanly, or whether literal Global reuse is safer due to area-name mismatches.
3. **`bsm_parts_bonus.description` (`1,547` rows):** Inspect actual `<0>` / `<1>` tokens and stat suffixes on live DB to decide between `17` plain `r:` rules vs `2` `sr:` rules (backed by `bsm_parts.name`).
4. **All `69` non-skill `{0}`/`{1}` rows:** Inspect exact strings in `gift_message`, `caravan_buddy`, `season_pack`, `shop_item_description`, `hatsune_unlock_unit_condition`, `sd_navi_comment`, `srt_action`, `cgg_gacha_info`, and `arcade_list` to verify numeric vs string capture types, `r:` vs `sr:`, and how they behave in `bootstrap_from_managed_tree()` and `sync_manual_edits()`.
5. **`taq_data`, `asm_*`, and `ysn_story_data.title` empirical audit:** Inspect real rows to confirm which columns are safe UI text vs wordplay/internal keys that must be excluded, and check `asm_data.detail`'s mixed literal `\n` vs raw LF.
6. **PR 4A + PR 4B split vs single PR:** Confirm whether splitting into PR 4A (Regex Consolidation + `{0}`/`{1}` Compiler on 256 tables) then PR 4B (Phase 4 Final Capture) is optimal, or propose a cleaner boundary.
7. **Global MasterDB & `effective-map` impact:** Verify how retiring existing Global literals in favor of new curated `pattern_rules.json` rules behaves on `mimi export --apply`, `effective-map --staged`, and `undo`.
