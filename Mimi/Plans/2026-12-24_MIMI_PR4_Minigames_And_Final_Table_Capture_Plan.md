# Leave-it-to-Mimi — PR 4 Implementation Plan (Rev 4 Finalized: Hybrid Regex Consolidation + Final 380-Table Capture)

**Date:** 2026-12-24  
**Revision:** Rev 4 (Finalized & Implementation-Ready — Locally Audited & Tempered against Live Codebase + Read-Only MasterDBs)  
**Author:** Local Smart Agent (auditing & tempering Lead AI Rev 3 draft `ImaterialC/A@db860fe533fe2e7c41d46b94f599ad2177ffdd53`)  
**Status:** Finalized Plan Ready for Owner Approval & Execution (Zero source-project edits performed during `/plan`)  
**Verified Target Repo & Base:** `ImaterialC/Leave-it-to-Mimi` `main` @ `3aa97757bd7a3a1fb164e347303cbff766fd40ac` (Merge PR #31 on top of `36b481954515016faaa06975945f8a17d91459f3`)  
**Local Empirical Inputs Audited (Read-Only):**
- `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (380 tables) + `cdb_master_provenance.json`
- `D:\Leave-it-to-Mimi\GlobalMasterData\20230330\redive_en_mask.db` + `20230220\redive_jp_mask10025900_CB36.db`
- `D:\Leave-it-to-Mimi\data\mimi.db` (`132,060` active entries; `36,207` Global + `25,923` Agent + `6,990` deterministic v4)
- `C:\[Gacha]\PriconneRe-TL\docs\glossary\` (`terms.json`, `locations.json`, `characters.json`, etc.) & legacy `src/BepInEx/Translation/en/Text1/` precedent
- Census Report: `Mimi/Reports/2026-12-24_MIMI_380Table_Regex_And_PR4_Census.md` (`ImaterialC/A@490842c41a7c36b66bbfaf6507062dce6aa700f2`)

---

## 1. Executive Summary & Tempered Architectural Verdict

Local source-code and MasterDB verification **validates Lead AI's core two-PR hybrid thesis (`PR 4A` -> `PR 4B`)**, while exposing **9 concrete codebase bugs, empirical traps, and Rev 3 blind spots** that would have caused silent rule disabling, wrong Global EN imports, broken quiz mechanics, cold-reset data loss, or misleading `effective-map` output if implemented directly from Rev 3.

### Headline Outcomes (380 / 380 Tables 100% Accounted For)
- **Table Accounting:** `256` already configured + **`89` admitted PR 4 tables** = **`345` configured** + **`9` permanent exclusions** (+`ysn_story_data`) + **`26` bytecode drama scripts** = **`380 / 380`**.
- **Regex Consolidation Yield (`config/pattern_rules.json`):**
  - **PR 4A (256-table baseline):** Existing `3` rules (`~1,806` rows) + `~35` newly curated, empirically verified `r:`/`sr:` rules collapse **`~6,300–6,800` additional unique strings** (`~8,100+` total covered across 256 tables) with 0 AI tokens and zero `Enemies.txt` exposure.
  - **PR 4B (89 Phase 4 tables):** `2` `sr:` rules on `bsm_parts_bonus.description` (**`1,547 -> 2` = 99.87% compression!**) + `~5` cross-minigame score/archive rules collapse **`~1,610+` additional strings** (`~9,700+` total covered across all 345 tables).
- **Runtime Placeholder Bugfix (`template_regex`):** Compiles all **`46` registered + `23` Phase 4 = `69` translatable non-skill `{0}`/`{1}`/`{2}` rows** into `.NET`-verified `r:`/`sr:` rules (with explicit schema opt-in, per-slot capture precision, specificity-first ordering, and `// mimi:tr=` cold-reset bootstrap continuity).

---

## 2. User Review Required (2 Crisp Confirmation Items)

> [!IMPORTANT]
> Only **2 small product/style decisions** benefit from your explicit sign-off; recommended defaults are pre-selected so implementation can proceed immediately upon approval.

1. **`taq_data.assist_detail` (`1,164` unique strings) — Exclude (Recommended) vs. Admit:**
   - `taq_data.word` (`1,122` uniq) and `taq_data.chunk` (`149` uniq) are **definitely excluded** (empirically confirmed truncated 5-char JP tile-board fragments like `してやるの`, `フェニクス`, `ハトトリク`).
   - `taq_data.detail` (`46` uniq) and `taq_data.detail_2` (`1,085` uniq) are **definitely admitted** (question prompt + clue).
   - `taq_data.assist_detail` (`1,164` uniq) holds the full answer-reveal string (e.g., `プリンにしてやるの`, `ランドソル杯`, `AR＝かくちょう現実`, `=45000`), overlapping `122` core skill/item/music keys.
   - **Recommended default:** **Exclude `taq_data.assist_detail`** (saves `1,164` lines of JP-kana-puzzle trivia answers while keeping TAQ questions & clues readable; easily added later with zero schema churn if Archive-answer translation is desired).
2. **Deep Quest 5 Realm Names (`talent_quest_data.quest_name`, `500` JP-only rows -> `5` `r:` rules):**
   - Not yet in Glossary v4 `terms.json`/`locations.json`, **but established precedent exists in `PriconneRe-TL/src/BepInEx/Translation/en/Text1/PrincessKnight/Talent.txt`**:
     - `紅焔の深域` -> `Crimson Flame Depths`
     - `蒼波の深域` -> `Azure Wave Depths`
     - `翠嵐の深域` -> `Jade Storm Depths`
     - `珀天の深域` -> `Amber Sky Depths`
     - `紫冥の深域` -> `Violet Abyss Depths`
   - **Recommended default:** Adopt these exact 5 established `PriconneRe-TL` Fan-TL realm names (let us know if you prefer `"Deep Quest"` or a different naming scheme).

---

## 3. Resolution of All 7 Open Questions (Rev 3 Section 4) + Blind Spots Caught

### Q1. `auto_flow.py` / `store.py` / `cli.py` `pattern_rules` Wiring
- **Confirmed Gaps (3 concrete bugs found locally):**
  1. `compute_ordinary_mimi_delta()` (`src/mimi/db/store.py:372`, called by `auto_sync()` for the `mimi.bat` launcher banner) **does not accept or exclude `covered_entry_ids`**. Expanding `pattern_rules.json` would leave `~8,000–9,700` pattern-covered entries falsely stuck in `pending` on the dashboard forever, even though `splitter.py` skips them.
  2. `WorkspaceStore.get_status_summary()` (`src/mimi/db/store.py:297`, called by `mimi status`) similarly ignores `pattern_rules.json`. *(Note: `mimi units` cited in Rev 3 does not exist in `src/mimi/cli.py`.)*
  3. **Drift/status mismatch on `requires_group1_dict: true`:** `splitter.py:469` builds `known_shas` from `t.status IN ('SEEDED','DRAFT','REVIEWED','APPROVED')` without checking `t.source_sha256 = e.source_sha256`, while `ownership.py:854` requires `tl_status in allowed_set` (`REVIEWED`/`APPROVED` at export) and `not _is_drifted(r)`. A `DRAFT` or drifted group-1 dictionary entry would cause `splitter` to skip rows that `export` does not cover.
- **Additional `preflight_pattern_rules()` Blind Spots Caught (`src/mimi/xuat/patterns.py`):**
  - `preflight_pattern_rules()` disables a rule if **any** active entry outside `rule.target_tables` matches `rule.compiled.search(...)`. Many real skeletons span 2–3 tables (e.g., `メインクエスト<N>-<N> (NORMAL)をクリアしよう` spans `stationary_mission_data` + `limited_mission_detail`; `プレイヤーLvを<N>にしよう` spans `campaign_mission_data` + `emblem_mission_data` + `stationary_mission_data`; `メインクエスト<N>-<N>（NORMAL）クリアで解放` spans `content_release_data` + `limited_mission_move_view`). Every matching table MUST be listed in `target_tables`, and optional `target_fields` is needed where sibling columns shouldn't be scanned.
  - **Hard-enforce `Enemies.txt` red line in code:** `preflight_pattern_rules()` MUST unconditionally reject/disable any `PatternRule` whose `target_tables` includes an enemy table OR whose regex matches any row in `_ENEMY_TABLES` or enemy-only `skill_data`.
  - **Keep curated `PatternRule`s in `0_MasterDB/Z_Shared.txt` (reject Rev 3's optional `target_file` scatter):** In Kevga XUAT 5.2, files load in descending ASCII order (`Z_Shared.txt` loads **first**). Keeping all curated `PatternRule`s in `Z_Shared.txt` avoids multi-file regex scatter, preserves single-file auditing, and guarantees deterministic global regex precedence (while XUAT literal lookups always run before regexes).

### Q2. Quest Stage `<AreaName> <N>-<N>` (`quest_data`, `hatsune_quest`, `shiori_quest`)
- **Empirical Proof (Critical Discovery):**
  - **`quest_data.quest_name` (`1,091` uniq): `0 / 1,031` match `quest_area_data.area_name`!** `quest_area_data.area_name` includes numbered prefixes (`1.ジュノー平野`, `2.パラス高原`), whereas `quest_data.quest_name` omits them (`ジュノー平野 1-1`), and `60` later rows omit the space (`はぐれ鬼の集落79-1`).
  - **`hatsune_quest.quest_name` (`1,052` uniq) & `shiori_quest.quest_name` (`1,012` uniq):** **`1,037 / 1,052` (98.6%)** and **`997 / 1,012` (98.5%)** match `hatsune_quest_area.area_name` / `shiori_quest_area.area_name` verbatim with ASCII space `' '` (`15` missing in each are `ランドソル　繁華街`, cleanly kept as literals). Global EN exact parity: `745 / 755` on `hatsune_quest` (only 10 punctuation diffs), `40 / 40` on `shiori_quest`.
  - **Zero out-of-target false positives** across all 256 registered tables (and all 89 PR 4 tables).
- **Resolution:** Add ONE `sr:` rule `quest_stage_area_num` (`^(.+) ([0-9]+)-([0-9]+)$` -> `$1 ${2}-${3}`, `requires_group1_dict: true`) with `target_tables: ["hatsune_quest", "shiori_quest", "quest_data"]` and `target_fields: ["hatsune_quest.quest_name", "shiori_quest.quest_name", "quest_data.quest_name"]`.
  - Including `quest_data` in `target_tables` prevents `preflight_pattern_rules()` from rejecting the rule as an out-of-target false positive, while `requires_group1_dict: true` automatically covers `~2,034` `hatsune_quest`/`shiori_quest` rows + overlapping `quest_data` areas (`フローラ湖畔`, `イリス樹海`, `テミス銀嶺`), and leaves all non-matching `quest_data` rows safely as literals (with Global EN coverage)!

### Q3. `bsm_parts_bonus.description` (`1,547` rows)
- **Empirical Proof:** **`1,547 / 1,547` (100.0%)** match strictly two templates:
  1. `^(.+)に<1>HP\+([0-9]+)%$` (`1,092` rows) -> `$1: <1>HP +${2}%`
  2. `^(.+)に<0>攻撃力\+([0-9]+)%$` (`455` rows) -> `$1: <0>ATK +${2}%`
  - **`17 / 17` (100.0%)** of part names match `bsm_parts.name` verbatim; `<0>` / `<1>` are in-game stat icon markers and MUST be preserved verbatim.
- **Resolution:** Use **2 `sr:` rules** (`requires_group1_dict: true`, `target_tables: ["bsm_parts_bonus"]`) in PR 4B instead of 17 `r:` rules (**99.87% compression**, future-proofs new BSM parts automatically).

### Q4. All `69` Translatable Non-Skill `{0}`/`{1}`/`{2}` Rows (`template_regex`)
- **Empirical Audit Across All 380 Tables:**
  - **Registered 256 tables (`46` rows across 6 tables / 9 fields):**
    - Numeric-only **`r:`** (`capture: "number"` -> `([0-9,]+)`):
      - `caravan_buddy.{description, effect_description1, effect_description2}` (`14` uniq)
      - `hatsune_unlock_unit_condition.{top_description, description_2}` (`2` uniq; NGUI tags `[FFBB00,CE4F00]{0}[-]` escape cleanly via `dotnet_regex_escape`)
      - `sd_navi_comment.description` (`1` uniq)
      - `season_pack.receive_text` (`3` uniq; uses `{1}` without `{0}` -> compiler MUST map arbitrary `{N}` indices via `idx_to_group`, never assuming 0-based contiguous slots!)
      - `shop_item_description.description` (`2` uniq; NGUI tags)
    - Mixed text + numeric **`sr:`** (`capture: "auto"` -> `([0-9,]+)` before JP numeric counters `位|日|ピリオド|周|回|体|枚|個|ルピ|月`, else `(.+?)`):
      - `gift_message.discription` (`24` uniq — uses `sr:` so captured Japanese event/boss/character/item names like `イベントボス「{1}」` and `{0}のお返し` are ALSO translated by XUAT's dictionary!)
  - **PR 4 tables (`23` translatable rows across 3 tables + `1` quarantined):**
    - `cgg_gacha_info.gacha_intro` (`3` uniq, `decode_literal_newline: true`): numeric **`r:`**.
    - `arcade_list.clan_chat_title` (`1` of `4` uniq has `{0}`, `decode_literal_newline: true`): text **`sr:`** (other 3 rows fall back to `literal`).
    - `srt_action.talk_text` (`19` of `28` uniq have `{0}`/`{1}`, `decode_literal_newline: true`, string PK `action_name: TEXT`): **MUST be `r:` (NOT `sr:`), `capture: "text"` (`(.+?)`)!** Because JP Shiritori is played with Japanese words and kana, translating `{0}`/`{1}` via `sr:` would break the kana-matching gameplay; `r:` translates the dialogue frame while keeping the JP word and next-kana cue intact.
    - `pkb_batter_condition.name` has 1 row literally `'{0}'` -> already quarantined by `is_translatable_field_value()`, AND the `template_regex` compiler MUST explicitly refuse placeholder-only strings with zero literal characters.
- **Cold-Reset & Ordering Invariants Caught:**
  1. **First-Match-Wins Regex Ordering Bug (`ownership.py:1203`):** Kevga XUAT evaluates regexes **top-to-bottom, first-match-wins**. `ownership.py:1203` currently sorts regexes by ascending `len(decoded_jp)` (general before specific!), which would let `「{0}」で獲得したアイテムです。` or `「{0}」{1}日目で獲得したアイテムです。` shadow `「イベントログインボーナス」{1}日目で獲得したアイテムです。`. Fix: sort `template_regex` and `pattern_rule` items by **descending specificity** (`-len(non_placeholder_literal_chars)`, `-len(pattern)`, `pattern`).
  2. **Cold-Reset Continuity (`bootstrap_from_managed_tree()` in `state.py`):** Currently ignores all non-skill regexes during cold reset! Fix: emit a stamp comment `// mimi:tr=<entry_id_prefix16>:<source_sha16>` above each exported `template_regex` line in its owning catalog file (`Caravan.txt`, `SystemUI.txt`, `Events.txt`, `BattlePass.txt`, `Minigames.txt`) and teach `bootstrap_from_managed_tree()` to restore `template_regex` entries (reversing `$1`/`${1}` -> `{0}` via `idx_to_group` and validating through `validate_translation` / `validate_global_translation`).
  3. **`sync_manual_edits()` (`indexer.py`):** Already treats `parsed.kind == "regex"` as immutable (`manual regex edit blocked`), which safely protects both `pattern_rule` and `template_regex` lines.

### Q5. Empirical Triage of `taq_*`, `asm_*`, `ysn_story_data`, `srt_*`, and All 90 PR 4 Tables
1. **`ysn_story_data` (`135` rows) — PERMANENTLY EXCLUDE:** `135 / 135` rows are internal developer IDs (`前半_アオイ`..`後半_ハツネ`, 0 rows without `_`). Brings permanent exclusions from `8` -> `9`, admitted PR 4 tables to **`89`** (`345 / 380` total).
2. **`taq_data` (`5` columns) — STRICT COLUMN TRIAGE:**
   - Admit `taq_data.detail` (`46` uniq) and `taq_data.detail_2` (`1,085` uniq, `decode_literal_newline: true`).
   - **Strictly exclude `taq_data.word` (`1,122` uniq)** (truncated 5-char JP tile-board fragments like `してやるの`, `フェニクス`, `ハトトリク`; 48 core overlaps) and **`taq_data.chunk` (`149` uniq)** (internal kana matching keys; 15 core overlaps).
   - **Recommend exclude `taq_data.assist_detail` (`1,164` uniq)** (see Section 2).
3. **`asm_*` (`6` tables) — TWO CRITICAL FIXES:**
   - **`asm_data.detail` (`2,047` uniq):** Confirmed `6` rows with literal `\n` and `4` rows with raw LF `\n`. Setting `"decode_literal_newline": true` normalizes **all 10** cleanly via `decode_db_text()`.
   - **`asm_4_choice_data` & `asm_many_answers_data` 1-char Japanese puzzle choices (XUAT Poisoning Catch!):** Confirmed `44` rows in `asm_many_answers_data` and `98` rows in `asm_4_choice_data` have single-kanji/single-kana answers (`ま`, `ば`, `た`, `さ`, `一`, `二`, `三`, `四`, `火`, `水`, `木`, `金`, `土`, `月`, `不`, `非`, `無`, `未`, `花`, `口`) for Japanese kanji-radical / pronunciation questions! Translating them breaks the quiz AND creates global 1-character XUAT collisions.
   - **Fix:** Add optional schema field flag `"exclude_single_char_jp": true` in `extraction_schema.json` (enforced in `extractor.py` -> quarantine reason `"single_char_quiz_choice"` when `len(decoded.strip()) <= 1`) on `asm_4_choice_data.choice_1..4` and `asm_many_answers_data.choice_1..4`.
4. **`srt_panel.detail_text` (`735` uniq) — GLOBAL MASTERDB EXCLUSION CATCH!**
   - Confirmed Crunchyroll rewrote Shiritori (`srt_panel`) for English letters on `read_type=2` (`154` rows) and `read_type=3` (`153` rows) (e.g., JP `アップル` -> EN `fruit`; JP `きんだんのかじつ` -> EN `Metamorph Apple`), while `redive_jp_mask10025900_CB36.db` has identical JP to live DB so drift detection would NOT block it!
   - **Fix:** Add `"srt_panel.detail_text"` to `DEFAULT_GLOBAL_EXCLUDE_FIELDS` in `src/mimi/config.py` and bump `GLOBAL_QUALITY_FILTER_VERSION = 7`. Keep `srt_action.talk_text`, `srt_top_talk.talk_text`, `srt_reward.mission_detail` eligible for Global import (verified accurate).
5. **String PK (`srt_action.action_name: TEXT`) & Composite PKs (`asm_memory_gauge`, `nbb_score_reward`, `pkb_pitcher_ball_type`):**
   - Verified locally: `_group_sort_key()` in `ownership.py:517` and `splitter.py:113`, `format_record_key()` in `text_utils.py:53`, `extractor.py:256`, and `global_masterdb.py:433` **all handle string PKs and composite PKs with zero `int`/`str` comparison errors**. Add an explicit end-to-end unit test pinning `srt_action` string PK.

### Q6. PR 4A + PR 4B Split Verdict
- **Confirmed Optimal:** Keep the clean two-PR split (`PR 4A` -> `PR 4B`):
  - **PR 4A** modifies zero table counts (`256` tables / `361` fields intact -> zero churn in `test_pr2`/`test_pr3`), hardens the regex + `template_regex` engine, fixes `auto_flow`/`store`/`state`/`simulator` wiring, and proves consolidation + placeholder compilation on the live 256-table corpus.
  - **PR 4B** adds the `89` verified Phase 4 tables (`345 / 380`), tail-priority workpack ordering, `exclude_single_char_jp`, `GLOBAL_QUALITY_FILTER_VERSION = 7`, Phase 4 `pattern_rules.json` (`bsm_parts_bonus` 2 `sr:` rules + minigame score/archive rules), and updates `test_pr2`/`test_pr3` + adds `test_pr4`.

### Q7. Global MasterDB, `effective-map --staged`, and `undo` Impact
- **`global_masterdb.py`:** No suppression needed during import — `ownership.py` excludes `pf.covered_entry_ids` before literal emission so covered Global rows never emit duplicate literals while remaining intact as safe DB fallbacks if a rule is ever toggled off.
- **`effective-map --staged` (`src/mimi/xuat/simulator.py`) — Blind Spot Fixed:**
  - Currently `diff_effective_maps()` flags every retired literal absent from `after.collapsed_map` as `removed_keys`, making regex consolidation look like thousands of lost translations!
  - **Fix:** Check `before` keys missing from `after.collapsed_map` against compiled `after.registered_regexes`: count matches under a new `covered_by_regex_keys` (and `covered_by_regex_samples`) metric while keeping `removed_keys` strictly for truly uncovered removals (expected: `0`).
- **`undo_run()`:** Already snapshots every modified/removed file in `prev_managed/` and `removed_managed/` before write; LIFO rollback restores pre-consolidation files cleanly.

---

## 4. Hard Invariants & Red Lines (Code-Enforced)

1. **`PriconneBossDescFixup.dll` Rev 3 Literal-Only Boundary (`0_MasterDB/Enemies.txt`):**
   - Code-enforced in **both** `preflight_pattern_rules()` (rejects any rule targeting or matching `_ENEMY_TABLES` or enemy-only `skill_data`) and `extractor.py`/`ownership.py` (raises `ValueError` if `export_mode == "template_regex"` is configured on any enemy or `skill_data`/`skill_action` field).
   - `expand_enemy_skill_slot_placeholders()` (`【スキル{0}】` -> `【スキル１】..【スキル４】`) stays 100% untouched.
2. **Zero Global Short-String Regex Poisoning & Singular/Plural Safety:**
   - Every curated `PatternRule` MUST be full-line anchored (`^...$`), use ASCII digits `[0-9]+` (preventing full-width numeral leaks), and have unambiguous surrounding JP context.
   - Any numeric mission/template where `1` appears in live data MUST use `([2-9]|[1-9][0-9]+)` so singular `1` stays a grammatically natural literal (`1 player`, `1 node`, `1 time`).
3. **Excluded Tables & Columns:**
   - All **26 bytecode drama scripts** (`command_id` + `param_02`), all **9 permanent exclusions** (`voice_group`, `voice_group_chara`, `skip_monster_data`, `taq_kanji_list`, `taq_necessary_word`, `taq_incorrect_word`, `equipment_enhance_rate`, `unique_equipment_enhance_rate`, `ysn_story_data`), the **5 Kyouka-quarantined tables**, `srt_panel.reading`, `taq_data.{word, chunk}` (and `assist_detail` per Section 2 default), and 1-char JP choices in `asm_4_choice_data`/`asm_many_answers_data`.
4. **Core Mimi Invariants:**
   - Python 3.12 stdlib-only; SQLite `SCHEMA_VERSION = "2"`; `config/extraction_schema.json` `schema_version = 3`; `config/default_config.json` safety defaults untouched (`ops.pilot_verified_modes = []`, `ops.agent_jobs_dir = null`); `BOSS_DESC_NEWLINE_PROTECTED_FIELDS`, `GuildHouse_Shared.txt`, and `_assert_unique_section_headers()` intact.

---

## 5. Detailed Implementation Plan — PR 4A (Engine + 256-Table Consolidation & `template_regex`)

```mermaid
flowchart LR
    DB["master_cdb_derived.db"] --> EXT["extractor.py<br/>(template_regex opt-in;<br/>fallback to literal if no {N})"]
    EXT --> STORE["mimi.db<br/>entries + translations"]
    PR["config/pattern_rules.json"] --> PF["patterns.py<br/>preflight_pattern_rules()<br/>(enemy block + target_fields)"]
    STORE --> PF
    PF --> DELTA["store.py / auto_flow.py<br/>compute_ordinary_mimi_delta()<br/>(excludes covered_entry_ids)"]
    PF --> SPLIT["splitter.py<br/>(shared known_literal_shas)"]
    PF --> OWN["ownership.py<br/>(specificity-first sort;<br/>literal / pattern_rule / template_regex)"]
    OWN --> EXP["exporter.py<br/>(Z_Shared.txt curated rules;<br/>catalog // mimi:tr= stamps)"]
    EXP --> BOOT["state.py<br/>bootstrap_from_managed_tree()<br/>(restores template_regex)"]
    EXP --> SIM["simulator.py<br/>diff_effective_maps()<br/>(covered_by_regex_keys)"]
```

### 5.1 `src/mimi/xuat/patterns.py`
- Extend `PatternRule` with optional `target_fields: tuple[str, ...] = ()` (backward-compatible with `config/pattern_rules.json` `schema_version: 1`).
- Add `compute_pattern_known_literal_shas(conn, *, allowed_statuses=("REVIEWED", "APPROVED"), newline_strip=None) -> set[str]` so `splitter.py`, `ownership.py`, `auto_flow.py`, and `cli.py status` compute identical group-1 dictionary coverage (requiring `t.source_sha256 = e.source_sha256` and non-empty `en_text`, plus unmanaged unscoped corpus keys).
- Harden `preflight_pattern_rules()`:
  - Accept optional `enemy_tables: frozenset[str]` (defaulting to `_ENEMY_TABLES | {"skill_data", "skill_action"}`) and **unconditionally disable** any rule that targets or matches any enemy table or enemy-only `skill_data` row (`context_json` `"is_enemy_only_skill": true`).
  - When `rule.target_fields` is non-empty, scope coverage to `(source_table, field_path)` pairs in `target_fields` while still running out-of-target false-positive checks against all non-target entries (using `fullmatch`/`search`).
  - Keep `requires_group1_dict: true` partial fallback quiet when expected (summary warning only).
- Add **`build_template_regex(jp, en, *, kind="r", capture_mode="auto", verify_dotnet=False) -> tuple[str, str, list[str]] | None`** (returns `(xuat_line, compiled_pattern, slot_order)`):
  - Rejects templates with zero `{N}` placeholders OR zero non-placeholder literal characters (protects against bare `'{0}'`).
  - Preserves exact newlines (`\n` -> `\\n` inside pattern & replacement; does **not** strip `\u3000` or `\n` like `build_skill_action_regex`).
  - Uses `dotnet_regex_escape()` for literal chunks.
  - Capture class per `{N}` slot:
    - `capture_mode == "number"`: `([0-9,]+)`
    - `capture_mode == "text"`: `(.+?)`
    - `capture_mode == "auto"`: `([0-9,]+)` if the literal immediately following `{N}` starts with one of `("位", "日", "ピリオド", "周", "回", "体", "枚", "個", "ルピ", "月")`, else `(.+?)`.
  - Handles arbitrary slot indices (`{1}` without `{0}`, repeated `{0}` via `\g` backreference), escapes literal `$` -> `$$` in EN, emits `$g` or `${g}` when followed by ASCII digit, verifies Python `re.fullmatch()` on synthetic sample (and optional `.NET` compile via `verify_dotnet_regex()`), and round-trips through `format_xuat_regex_line(kind, pattern, rep)`.
- Add **`template_regex_replacement_to_en(replacement: str, slot_order: Sequence[str]) -> str`** (exact inverse mapping `$1`/`${1}` -> `{slot_order[0]}` and `$$` -> `$`, used by `bootstrap_from_managed_tree()`).

### 5.2 `config/extraction_schema.json` & `src/mimi/extract/extractor.py`
- Mark the **9 registered non-skill placeholder fields** with `"export_mode": "template_regex"` plus explicit `"template_regex_kind"` and `"template_regex_capture"`:
  - `caravan_buddy.{description, effect_description1, effect_description2}`: `"r"`, `"number"`
  - `hatsune_unlock_unit_condition.{top_description, description_2}`: `"r"`, `"number"`
  - `sd_navi_comment.description`: `"r"`, `"number"`
  - `season_pack.receive_text`: `"r"`, `"number"`
  - `shop_item_description.description`: `"r"`, `"number"`
  - `gift_message.discription`: `"sr"`, `"auto"`
- In `extractor.py`:
  - Hard-fail (`SchemaDriftError` / `ValueError`) if `"export_mode": "template_regex"` is ever declared on `_ENEMY_TABLES`, `skill_data`, or `skill_action`.
  - Mirror line 324: if `export_mode == "template_regex"` and `not any(re.fullmatch(r"\{\d+\}", p) for p in placeholders)`, downgrade row's `export_mode = "literal"`.
  - Store `template_regex_kind` and `template_regex_capture` in `ctx` (or read from schema/field registry at export/bootstrap time — **better: keep `TEMPLATE_REGEX_FIELD_SPECS` / schema lookup without polluting `context_json`**, so `binding_sha256` and existing snapshots stay clean!).

### 5.3 `src/mimi/xuat/ownership.py` & `src/mimi/xuat/exporter.py`
- In `ownership.py`:
  - Support `RoutedItem.kind == "template_regex"` (alongside `"literal"`, `"pattern_rule"`, `"skill_action_regex"`).
  - Route `template_regex` rows to their normal catalog destination (`Caravan.txt`, `SystemUI.txt`, `Events.txt`, `BattlePass.txt`, `Minigames.txt`) via `_determine_key_destination()`, checking EN divergence conflicts identically to `literal` / `skill_action_regex` (including `protected_human_conflict`).
  - Refuse any `template_regex` item whose resolved `rel_path == ENEMIES_REL_PATH` (`ExportConflictError` / `ValueError`).
  - **Fix first-match-wins regex ordering:** Sort `pattern_rule` and `template_regex` items by **descending literal specificity** (`-len(fixed_literal_chars)`, `-len(pattern)`, `pattern`) so specific rules always precede general rules!
  - In `Z_Shared.txt` (curated `pattern_rule`s): sort by `(0 if literal, 1 if pattern_rule, 2 if template_regex, 3 if skill_action_regex)` and descending specificity within regex kinds.
- In `exporter.py`:
  - Emit `template_regex` items inside their owning catalog file under a single section header `// --- <table>.<field> (template regex) ---` (sorted strictly by `(source_table, field_path)` so `_assert_unique_section_headers()` always holds!).
  - Emit `// mimi:tr=<rep_entry_id[:16]>:<source_sha256[:16]>` immediately above each `template_regex` rule line (and `// (<global_source_tag>)` if all eligible rows are `global_masterdb`), then validate RHS via `_check_item_validation_json()` and `_check_output_guards()`.
  - Update `config/extraction_schema.json` field spec loader helper so `exporter.py` gets `(kind, capture_mode)` deterministically.

### 5.4 `src/mimi/db/store.py`, `src/mimi/ops/auto_flow.py`, `src/mimi/workpack/splitter.py`, `src/mimi/cli.py`
- `store.py`:
  - Add `covered_entry_ids: set[str] | None = None` parameter to `compute_ordinary_mimi_delta()`; skip covered IDs from `pending` and return `"pattern_covered": pattern_covered_count` in the delta dict.
  - Add optional `covered_entry_ids: set[str] | None = None` to `WorkspaceStore.get_status_summary()` so `mimi status` reports `pattern_covered` accurately.
- `auto_flow.py`:
  - In `auto_sync()`, compute `pf = preflight_pattern_rules(...)` using `compute_pattern_known_literal_shas(ro)` and pass `covered_entry_ids=set(pf.covered_entry_ids)` to `compute_ordinary_mimi_delta()`; show `(+N via pattern rules)` in `_print_banner()` when `pattern_covered > 0`.
- `splitter.py`:
  - Replace inline `known_shas` SQL query (lines 461–475) with `compute_pattern_known_literal_shas(store.conn, allowed_statuses=("REVIEWED", "APPROVED"))` so `splitter.py`, `ownership.py`, and `auto_sync()` agree 100% on `requires_group1_dict` coverage!
- `cli.py`:
  - In `mimi status`, load `cfg.pattern_rules_path`, run `preflight_pattern_rules()`, and pass `covered_entry_ids` to `store.get_status_summary()`.

### 5.5 `src/mimi/skill/state.py` (`bootstrap_from_managed_tree()`) & `src/mimi/xuat/simulator.py`
- `state.py`:
  - Add `TEMPLATE_STAMP_RE = re.compile(r"^//\s*mimi:tr=([0-9a-f]{16}):([0-9a-f]{16})\s*$")`.
  - Pre-index active `export_mode = 'template_regex'` entries by `(entry_id[:16], source_sha256[:16])` and by compiled regex pattern.
  - On `parsed.kind == "regex"` when a `mimi:tr` stamp (or compiled `template_regex` pattern) matches, reverse the replacement via `template_regex_replacement_to_en()`, validate through `validate_global_translation` (if under `active_global_tag`) or `validate_translation` (otherwise), and restore into `translations` as `REVIEWED`!
- `simulator.py`:
  - In `diff_effective_maps()`, compile `after.registered_regexes` patterns; when a `before.collapsed_map` key is absent from `after.collapsed_map`, check if any `after` regex matches `jp_key`:
    - If matched: increment `covered_by_regex_keys` (and append up to 25 to `covered_by_regex_samples`).
    - Otherwise: increment `removed_keys` (truly uncovered removals only).

### 5.6 Curated `config/pattern_rules.json` Expansion (PR 4A — Verified 256-Table Rules)
All patterns verified empirically on `master_cdb_derived.db` (zero `Enemies.txt` matches, zero cross-table false positives, ASCII digits only, Global EN / PriconneRe-TL phrasing aligned, singular `1` guarded with `([2-9]|[1-9][0-9]+)` wherever `1` occurs):

| Rule ID | Kind | Pattern (`^...$`) | Replacement | Verified `target_tables` | Est. Uniq Saved |
|---|---|---|---|---|---:|
| *(existing 3)* | `sr`/`r` | `chara_story_episode`, `tower_story_episode`, `tower_story_opening` | *(keep intact)* | `chara_story_status`, `tower_story_detail` | ~1,806 |
| `quest_stage_area_num` | `sr` | `^(.+) ([0-9]+)-([0-9]+)$` (`requires_group1_dict: true`) | `$1 ${2}-${3}` | `hatsune_quest`, `shiori_quest`, `quest_data` (`quest_name`) | ~2,034+ |
| `mission_main_quest_clear` | `r` | `^メインクエスト([0-9]+)-([0-9]+) \((NORMAL\|HARD\|VERY HARD)\)をクリアしよう$` | `Clear Main Quest ${1}-${2} (${3})` | `stationary_mission_data`, `limited_mission_detail` | 1,372 |
| `mission_clear_rank_stars` | `r` | `^クリアランクの☆を([0-9]+)個集めよう$` | `Gather ${1} clear rank stars` | `stationary_mission_data` | 509 |
| `talent_deep_fire` | `r` | `^紅焔の深域([0-9]+)-([0-9]+)$` | `Crimson Flame Depths ${1}-${2}` | `talent_quest_data` | 99 |
| `talent_deep_water` | `r` | `^蒼波の深域([0-9]+)-([0-9]+)$` | `Azure Wave Depths ${1}-${2}` | `talent_quest_data` | 99 |
| `talent_deep_wind` | `r` | `^翠嵐の深域([0-9]+)-([0-9]+)$` | `Jade Storm Depths ${1}-${2}` | `talent_quest_data` | 99 |
| `talent_deep_light` | `r` | `^珀天の深域([0-9]+)-([0-9]+)$` | `Amber Sky Depths ${1}-${2}` | `talent_quest_data` | 99 |
| `talent_deep_dark` | `r` | `^紫冥の深域([0-9]+)-([0-9]+)$` | `Violet Abyss Depths ${1}-${2}` | `talent_quest_data` | 99 |
| `mission_sp_boss_hp` | `r` | `^スペシャルバトルのボスのHPを([0-9]+)まで減らそう$` | `Reduce the Special Battle boss's HP to ${1}` | `hatsune_special_mission_data` | 308 |
| `mission_sp_boss_hp_en` | `r` | `^SPECIALのボスのHPを([0-9]+)まで減らそう$` | `Reduce the SPECIAL boss's HP to ${1}` | `hatsune_special_mission_data` | 25 |
| `story_part_ch_ep` | `r` | `^第([0-9]+)部 第([0-9]+)章 第([0-9]+)話$` | `Part ${1} Chapter ${2} Episode ${3}` | `story_detail` (`title`) | 290 |
| `story_ch_ep` | `r` | `^第([0-9]+)章 第([0-9]+)話$` | `Chapter ${1} Episode ${2}` | `story_detail` (`title`) | 144 |
| `story_part_ch_interlude` | `r` | `^第([0-9]+)部 第([0-9]+)章 幕間$` | `Part ${1} Chapter ${2} Interlude` | `story_detail` (`title`) | 26 |
| `story_date_num` | `r` | `^([0-9]+)月([0-9]+)日のストーリー([0-9]+)$` | `${1}/${2} Story ${3}` | `story_detail` (`sub_title`) | 162 |
| `story_date_plain` | `r` | `^([0-9]+)月([0-9]+)日のストーリー$` | `${1}/${2} Story` | `story_detail` (`sub_title`) | 97 |
| `story_anniv_ordinal` | `r` | `^([0-9]+)(st\|nd\|rd\|th) Anniversary 第([0-9]+)話$` | `${1}${2} Anniversary Episode ${3}` | `story_detail` (`title`) | 77 |
| `story_anniv_half` | `r` | `^([0-9]+\.[0-9]+) Year Anniversary 第([0-9]+)話$` | `${1} Year Anniversary Episode ${2}` | `story_detail` (`title`) | 51 |
| `story_elysion_ep` | `r` | `^終炎のエリュシオン 第([0-9]+)話$` | `Elysion of the Final Flame Episode ${1}` | `story_detail` (`title`) | 25 |
| `story_dungeon_ep` | `r` | `^ダンジョン 第([0-9]+)話$` | `Dungeon Episode ${1}` | `story_detail` (`title`) | 19 |
| `mission_luna_floor` | `r` | `^ルナの塔([0-9]+)階をクリアしよう$` | `Clear Floor ${1} of the Tower of Luna` | `stationary_mission_data` | 76 |
| `mission_luna_floor_ex` | `r` | `^ルナの塔([0-9]+)階EXクエストをクリアしよう$` | `Clear Floor ${1}'s EX Quest in the Tower of Luna` | `stationary_mission_data` | 55 |
| `mission_pk_nodes` | `r` | `^ノードを([0-9]+)個強化完了しよう$` | `Finish enhancing ${1} nodes` | `knight_mission_data` | 47 |
| `mission_pk_elem_fire`..`dark` (5 rules) | `r` | `^(火\|水\|風\|光\|闇)属性の属性レベルを([0-9]+)まで上げよう$` (5 separate rules for clean EN element names) | `Raise Fire/Water/Wind/Light/Dark Attribute Level to ${1}` | `knight_mission_data` | 110 |
| `mission_pk_rank` | `r` | `^プリンセスナイトRANK([0-9]+)を達成しよう$` | `Reach Princess Knight Rank ${1}` | `knight_mission_data` | 13 |
| `mission_chara_rank` | `r` | `^([0-9]+)キャラをRANK([0-9]+)にしよう$` | `Raise ${1} characters to Rank ${2}` | `stationary_mission_data` | 41 |
| `mission_chara_recruit` | `r` | `^([0-9]+)キャラ獲得しよう$` | `Recruit a total of ${1} characters` | `stationary_mission_data` | 34 |
| `mission_player_lv` | `r` | `^プレイヤーLvを([0-9]+)にしよう$` | `Reach Player Level ${1}` | `campaign_mission_data`, `emblem_mission_data`, `stationary_mission_data` | 32 |
| `content_release_main_normal` | `r` | `^メインクエスト([0-9]+)-([0-9]+)（NORMAL）クリアで解放$` | `To unlock, clear Main Quest ${1}-${2} (NORMAL)` | `content_release_data`, `limited_mission_move_view` | 29 |
| `mission_main_story_part_ch` | `r` | `^メインストーリー第([0-9]+)部第([0-9]+)章をすべて閲覧しよう$` | `Read all of Main Story Part ${1} Chapter ${2}` | `limited_mission_detail` | 24 |
| `mission_main_story_ch` | `r` | `^メインストーリー第([0-9]+)章をすべて閲覧しよう$` | `Read all of Main Story Chapter ${1}` | `limited_mission_detail` | 14 |
| `mission_stars_total` | `r` | `^★を累計([0-9]+)個獲得しよう$` | `Collect a total of ${1} ★` | `dome_mission_data`, `hunt_mission_data` | 20 |
| `mission_coop_players` | `r` | `^([2-9]\|[1-9][0-9]+)人のプレイヤーと共闘をクリアしよう$` *(plural-safe!)* | `Clear a Co-op Quest with ${1} players` | `stationary_mission_data` | 18 |
| `training_mana_lv` / `training_exp_lv` | `r` | `^マナクエストLv([0-9]+)$` / `^経験値クエストLv([0-9]+)$` | `Mana Quest Lv. ${1}` / `EXP Quest Lv. ${1}` | `training_quest_data` | 38 |
| `mission_event_quest_normal` (+ pre/post variants, 3 rules) | `r` | `^イベントクエスト([0-9]+)-([0-9]+) (?:\(NORMAL\)\|（NORMAL）)(?:(前編\|後編))?をクリアしよう$` *(split into plain / Part 1 / Part 2)* | `Clear Event Quest ${1}-${2} (NORMAL)` (+ `Part 1`/`Part 2`) | `hatsune_stationary_mission_data`, `shiori_stationary_mission_data` | ~75 |
| `mission_seven_quest_normal` (3 rules) | `r` | `^イベント(?:前編\|後編)?クエスト N-([0-9]+)をクリアしよう$` | `Clear Event (Part 1/2) Quest N-${1}` | `seven_common_mission_data` | ~27 |

*(Deliberately skipped from `pattern_rules.json`: `unit_role_mastery_slot_data.name` [32 low-yield 10-row prefixes — cleaner as literals], `event_story_detail.title`/`seven_story_data.title` [only 232/686 and 8/327 match parent table titles — keep literal], `labyrinth_relic`/`invasion_relic` [prose variety], `item_data` [low-yield mixed prose].)*

---

## 6. Detailed Implementation Plan — PR 4B (Final Phase 4 Capture: 89 Tables -> 345 / 380)

### 6.1 Final 380-Table Accounting & Catalog Routing
- **Admitted in PR 4B (`89` tables, all `required: false`, `schema_version: 3`):**
  1. **`0_MasterDB/Minigames.txt` (Category: `Minigames`, `80` tables):**
     - **Arcade (`3`):** `arcade_list` (`clan_chat_title` = `template_regex` `sr:`/`text`), `arcade_description`, `arcade_story_list`
     - **BSM (`8`):** `bsm_background`, `bsm_chara`, `bsm_default_machines`, `bsm_mission`, `bsm_navi_comment`, `bsm_parts`, `bsm_parts_bonus` (**collapsed `1,547 -> 2` `sr:` rules!**), `bsm_solo_mode`
     - **SRT (`4`):** `srt_action` (string PK `["action_name"]`, `talk_text` = `template_regex` `r:`/`text`), `srt_panel` (**`detail_text` ONLY; `reading` STRICTLY EXCLUDED**), `srt_reward`, `srt_top_talk`
     - **Other Minigames (`34`):** `apg_attraction_data`, `cgg_completion_data`, `cgg_gacha_info` (`gacha_intro` = `template_regex` `r:`/`number`), `cgg_goods_data`, `fke_happening_list`, `fke_reward`, `kmk_navi_comment`, `kmk_reward`, `nbb_emblem`, `nbb_face_icon_action_data`, `nbb_navi_comment`, `nbb_score_reward` (composite PK `["id", "nbb_chara_type"]`), `nyx_drama_data`, `nyx_phase_data`, `nyx_story_data`, `obtent_deco_list`, `obtent_navi_comment`, `obtent_object_list`, `obtent_tutorial`, `pct_reward`, `pkb_batter_condition`, `pkb_navi_comment`, `pkb_pitcher_ball_type` (composite PK `["pitcher_id", "ball_type"]`), `pkb_reward`, `psy_drama`, `psy_note`, `psy_reward`, `sjr_chara`, `sjr_emblem`, `sjr_name_former`, `sjr_name_later`, `sjr_reward`, `sjr_ub_data`, `ttk_navi_comment`, `ttk_reward`, `ttk_story`, `ttk_weapon`, `uek_boss`, `uek_mission` *(39 tables above; + 3 Arcade + 8 BSM + 4 SRT = 54)*
     - **Sub-Story Titles (`26`):** `abd_story_data`, `ais_story_data`, `alces_story`, `asb_story_data`, `bmy_story_data`, `dsb_story_data`, `dvs_story_data`, `fpc_story_data`, `lss_story_data`, `lsv_story_data`, `lto_story_data`, `mhp_story_data`, `mme_story_data`, `nyd_story_data`, `omp_story_data`, `rag_story_data`, `ske_story_data`, `ssp_story_data`, `svd_story_data`, `tpr_story_data`, `won_story_data`, `wtm_story_data`, `wts_story_data`, `xac_story_data`, `xeh_story_data` *(25 sub-story tables + 54 above + wait: let's verify exact count: 3 + 8 + 4 + 39 + 25 = `79` `Minigames` tables + `10` `Minigames_Quiz` tables = **`89` admitted tables**!)*
  2. **`0_MasterDB/Minigames_Quiz.txt` (Category: `Minigames_Quiz`, `10` tables):**
     - **`asm_*` (`6`):** `asm_data` (`detail`, `decode_literal_newline: true`), `asm_4_choice_data` (`choice_1..4`, **`exclude_single_char_jp: true`**), `asm_many_answers_data` (`choice_1..4`, **`exclude_single_char_jp: true`**), `asm_reaction_data` (`message`, `decode_literal_newline: true`), `asm_memory_gauge` (composite PK `["trigger_score", "gauge_id"]`), `asm_archive_completion_reward`
     - **`taq_*` (`4`):** `taq_data` (**`detail` + `detail_2` (`decode_literal_newline: true`) ONLY**; `word` + `chunk` permanently excluded; `assist_detail` excluded by default per Section 2), `taq_genre`, `taq_rewards`, `taq_completion_rewards`
- **Permanently Excluded (`9` tables):** `voice_group`, `voice_group_chara`, `skip_monster_data`, `taq_kanji_list`, `taq_necessary_word`, `taq_incorrect_word`, `equipment_enhance_rate`, `unique_equipment_enhance_rate`, **`ysn_story_data`** (135 internal `前半_*`/`後半_*` IDs).
- **Bytecode Drama Scripts (`26` tables):** Excluded (`command_id`/`param_02`).

### 6.2 Module-Level Changes for PR 4B
1. **`config/extraction_schema.json` & `src/mimi/extract/extractor.py`:**
   - Add the `89` verified Phase 4 tables (`required: false`, `schema_version: 3`), omitting `record_group_column` on all 3 composite-PK tables (`asm_memory_gauge`, `nbb_score_reward`, `pkb_pitcher_ball_type`).
   - Set `"decode_literal_newline": true` on all empirically verified `\n`-bearing columns: `ais_story_data.title`, `apg_attraction_data.detail_description`, `arcade_description.description`, `arcade_list.{clan_chat_title, description, title}`, `asm_data.detail`, `asm_reaction_data.message`, `bmy_story_data.title`, `bsm_chara.effect_description`, `bsm_navi_comment.description`, `cgg_completion_data.receive_description`, `cgg_gacha_info.{gacha_description, gacha_intro}`, `cgg_goods_data.description`, `dsb_story_data.{article_text, effect_text}`, `dvs_story_data.{detail_description, sub_title}`, `kmk_navi_comment.description`, `nbb_face_icon_action_data.{text_1, text_2}`, `nbb_navi_comment.description`, `obtent_tutorial.description`, `pkb_navi_comment.description`, `psy_note.{flavor_1, flavor_2, flavor_3}`, `srt_action.talk_text`, `srt_panel.detail_text`, `taq_data.detail_2`, `ttk_navi_comment.description`, `wtm_story_data.title`.
   - Set `"export_mode": "template_regex"` on `srt_action.talk_text` (`r`, `text`), `cgg_gacha_info.gacha_intro` (`r`, `number`), `arcade_list.clan_chat_title` (`sr`, `text`).
   - Add `"exclude_single_char_jp": true` handling in `extractor.py` (quarantine with reason `"single_char_quiz_choice"` when `len(decoded.strip()) <= 1`) for `asm_4_choice_data.choice_1..4` and `asm_many_answers_data.choice_1..4`.
2. **`config/pattern_rules.json` (PR 4B additions):**
   - `bsm_parts_bonus_hp`: `sr`, `^(.+)に<1>HP\+([0-9]+)%$` -> `$1: <1>HP +${2}%` (`requires_group1_dict: true`, `target_tables: ["bsm_parts_bonus"]`) — **1,092 -> 1**
   - `bsm_parts_bonus_atk`: `sr`, `^(.+)に<0>攻撃力\+([0-9]+)%$` -> `$1: <0>ATK +${2}%` (`requires_group1_dict: true`, `target_tables: ["bsm_parts_bonus"]`) — **455 -> 1**
   - `minigame_total_score_pt`: `r`, `^累計スコアを([0-9]+)pt 獲得しよう$` -> `Earn a total score of ${1} pt` (`target_tables: ["asm_memory_gauge", "nbb_score_reward", "taq_rewards"]`) — **37 -> 1**
   - `minigame_total_score_plain`: `r`, `^スコアを累計で([0-9]+)獲得しよう$` -> `Achieve a total score of ${1}` (`target_tables: ["sjr_reward", "ttk_reward", "srt_reward", "pkb_reward", "kmk_reward"]`) — **20 -> 1**
   - `minigame_archive_unlock`: `r`, `^アーカイブを([0-9]+)%（([0-9]+)問）解放しよう$` -> `Unlock ${1}% of the Archive (${2} questions)` (`target_tables: ["asm_archive_completion_reward", "taq_completion_rewards"]`) — **6 -> 1**
   - `bsm_mission_bp_total`: `r`, `^バトルポイントを累計([0-9]+)pt獲得しよう$` -> `Earn a total of ${1} Battle Points` (`target_tables: ["bsm_mission"]`) — **~20 -> 1**
3. **`src/mimi/glossary/contexts.py`:**
   - Add explicit `EXPLICIT_FIELD_CONTEXTS` entries for 100% of new PR 4 fields:
     - `"unit_name"` + `LITERAL_NAME_FIELDS`: `bsm_chara.name`, `bsm_navi_comment.character_name`, `kmk_navi_comment.character_name`, `nbb_navi_comment.character_name`, `obtent_navi_comment.character_name`, `pkb_batter_condition.name`, `pkb_navi_comment.character_name`, `ttk_navi_comment.character_name`.
     - `"dialogue"`: `asm_reaction_data.message`, `bsm_navi_comment.description`, `kmk_navi_comment.description`, `nbb_face_icon_action_data.{text_1, text_2}`, `nbb_navi_comment.description`, `pkb_navi_comment.description`, `srt_action.talk_text`, `srt_top_talk.talk_text`, `ttk_navi_comment.description`.
     - `"ui"`: all remaining minigame/quiz/sub-story fields.
   - Add `"Minigames_Quiz": "ui"` to `_FALLBACK_CATEGORY_CONTEXTS`.
4. **`src/mimi/xuat/ownership.py`:**
   - Assign all `79` `Minigames` tables to `_GAMEPLAY_TABLE_AUTHORITY_RANK` in **`350..428`** and all `10` `Minigames_Quiz` tables in **`430..439`** (strictly `> 347` and `< 500`, keeping `Minigames` above `Minigames_Quiz` and keeping `Enemies.txt` [60–85] strictly above `uek_boss`!).
   - Assign the `8` Phase 4 character/speaker-name fields to Tier-3 `_FIELD_AUTHORITY_RANK` **`555..562`**.
5. **`src/mimi/workpack/splitter.py`:**
   - Demote `_LOW_PRIORITY_CATEGORIES = frozenset({"Minigames", "Minigames_Quiz"})` to the tail of `_group_bucket_sort_key()` (both when `unit_first=True` and when `unit_first=False`), so `~10k` minigame/quiz entries never starve `Missions`, `Quests`, `Raids`, `StoryTitles`, or `SystemUI` in `auto-start`, while explicit `--category Minigames` / `--category Minigames_Quiz` packs them immediately.
6. **`src/mimi/config.py` & `src/mimi/extract/global_masterdb.py`:**
   - Add the `8` Phase 4 character-name fields **plus `"srt_panel.detail_text"`** (Crunchyroll English-Shiritori rewrite exclusion) to `DEFAULT_GLOBAL_EXCLUDE_FIELDS`.
   - Add `arcade_list.description`, `bsm_navi_comment.description`, `kmk_navi_comment.description`, `nbb_navi_comment.description`, `pkb_navi_comment.description`, `ttk_navi_comment.description`, `srt_action.talk_text`, `asm_reaction_data.message` to `_GLOBAL_POPUP_NEWLINE_REQUIRED_FIELDS`.
   - Bump `GLOBAL_QUALITY_FILTER_VERSION = 7`.
7. **Test Updates (PR 4B Chores Pass):**
   - Update `tests/test_pr2_gameplay_domains.py` (lines 48–50) and `tests/test_pr3_events_and_raids.py` (lines 41–50) to assert true architectural invariants (26 bytecode drama scripts excluded, 9 permanent exclusions absent, `EXPLICIT_FIELD_CONTEXTS` parity, `schema_version == 3`) instead of brittle `[-67:]` tail slicing or banning `bsm_`/`arcade_`/`psy_drama`.

---

## 7. Verification Plan

### PR 4A Verification (Automated Tests + Live Dry-Run)
1. **New unit tests (`tests/test_pr4a_regex_and_templates.py`):**
   - `preflight_pattern_rules()` enemy-table hard block (`Enemies.txt` / enemy-only `skill_data` rejected).
   - `preflight_pattern_rules()` `target_fields` scoping + shared `compute_pattern_known_literal_shas()` parity across `splitter.py`, `ownership.py`, and `compute_ordinary_mimi_delta()`.
   - `build_template_regex()` covering: numeric `r:`, mixed `sr:` (`gift_message`), arbitrary `{1}` without `{0}` (`season_pack`), repeated `{0}`, NGUI tags (`[FFBB00,CE4F00]{0}[-]`), embedded `\n`, literal `$` escaping, bare `'{0}'` refusal, and `.NET` regex compilation via `verify_dotnet_regex(..., use_powershell=True)` on Windows.
   - First-match-wins descending specificity sort in `ownership.py` (`gift_message` specific rule emitted before general rule).
   - Cold-reset `bootstrap_from_managed_tree()` round-trip for `// mimi:tr=` `template_regex` rules (both ordinary and Global-tagged).
   - `diff_effective_maps()` reporting `covered_by_regex_keys > 0` and `removed_keys == 0` when retiring literals into `pattern_rules.json`.
2. **Run suite:** `pytest -q` (full suite green on 256-table baseline).
3. **Live read-only verification on `data/mimi.db`:**
   - Confirm `0` disabled rules in `config/pattern_rules.json` against live `master_cdb_derived.db` (zero out-of-target false positives, zero `Enemies.txt` hits).
   - Confirm `mimi export --stage` + `mimi effective-map --staged` reports `removed_keys == 0`, `managed_regexes_blocked_count == 0`, and `covered_by_regex_keys` matching retired literals.

### PR 4B Verification (Automated Tests + Live Extraction/Export Dry-Run)
1. **Updated `tests/test_pr2_gameplay_domains.py`, `tests/test_pr3_events_and_raids.py`, and new `tests/test_pr4b_minigames_and_final_capture.py`:**
   - Assert exact `345 / 380` table accounting (all 89 admitted `required: false`, all 26 bytecode + 9 permanent exclusions absent, `srt_panel.reading` & `taq_data.{word,chunk}` absent, `EXPLICIT_FIELD_CONTEXTS` 100% parity).
   - Assert `exclude_single_char_jp` quarantines 1-char kanji/kana choices in `asm_4_choice_data`/`asm_many_answers_data` while preserving multi-char choices.
   - Assert `srt_action` string PK (`action_name: TEXT`) end-to-end across extract -> Global import -> split -> `template_regex` `r:` export (confirming `r:`, NOT `sr:`).
   - Assert `srt_panel.detail_text` is in `DEFAULT_GLOBAL_EXCLUDE_FIELDS` and `GLOBAL_QUALITY_FILTER_VERSION >= 7`.
   - Assert `bsm_parts_bonus` collapses `1,547 -> 2` `sr:` rules with `<0>`/`<1>` preserved.
   - Assert `_LOW_PRIORITY_CATEGORIES` places `Minigames` and `Minigames_Quiz` strictly at the tail of default `split_workpacks()` order while explicit `--category Minigames` packs them directly.
   - Assert Tier-2 ownership precedence (`Enemies` > `uek_boss`; `Minigames` > `Minigames_Quiz`; `Units` > Phase 4 `character_name`).
2. **Run suite:** `pytest -q` + live `mimi export --dry-run` / `--stage` + `mimi effective-map --staged` check on a read-only copy.
