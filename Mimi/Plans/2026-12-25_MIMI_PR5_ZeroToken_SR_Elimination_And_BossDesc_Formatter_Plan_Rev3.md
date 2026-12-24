# Leave-it-to-Mimi — PR 5 Implementation Plan (Rev 3: Live-DB Tempered & Expanded)

**Date:** 2026-12-25  
**Revision:** Rev 3 (Empirically audited & expanded against live `master_cdb_derived.db`, `redive_en_mask.db`, `data/mimi.db`, `PriconneRe-TL`, and full `src/mimi/` source code)  
**Target Repo & Base:** `ImaterialC/Leave-it-to-Mimi` `origin/main` @ `8a661383a6b894019cf5029b34bf894d1371ab8c` (`345/380` tables, `53` active rules in `config/pattern_rules.json`)  
**Target Branch:** `feat/zero-token-sr-and-bossdesc-rev4`  
**Supersedes:** Rev 2 Plan (`ImaterialC/A@4414f82d44b8d7fa6f914e77c1dbb046f3373641`)  
**References:**
- `PriconneBossDescFixup` Rev 4 Contract & Mimi Reply: `ImaterialC/A@8c77a117a8fbede6754e836e1e19b60c9a012f02`, `ImaterialC/A@0aa2c10f0fc81a1d474c3ec0793ea8b69b3d637a`
- Read-Only Local Sources Audited: `master_cdb_derived.db` (`202,260` extractable rows across `342` populated tables / `490` fields), `GlobalMasterData/20230330/redive_en_mask.db`, `data/mimi.db` (`132,060` rows, snapshot 1), `PriconneRe-TL/src/BepInEx/Translation/en/Text/` (pattern discovery only)

---

## 1. Objective

Deliver two zero-worker-bloat upgrades on `feat/zero-token-sr-and-bossdesc-rev4`:
1. **Part A — Zero-Token Repetitive & Multi-Group `sr:` Elimination + Deterministic Materialization:**
   - Upgrade `src/mimi/xuat/patterns.py` to support multi-group `dict_capture_groups`, bounded 2-pass fixpoint preflight, and a **workpack-backlog translatable-literal mode** so derived entries (new 2026 Equipment Fragments/Blueprints, Event Boss Missions, Event Story Episodes, Recipes) are eliminated from AI worker packs on **Day 1** rather than wasted before their base entry is translated.
   - Add **~75+ empirically verified, zero-false-positive, zero-enemy-hit rules** to `config/pattern_rules.json` (projected **~14,500+ row-matches / ~10,000+ unique entries** eliminated from AI backlog on top of the existing 53 rules).
   - Add deterministic literal materialization in `src/mimi/workpack/materialize.py` for Shadow comments (`unit_enemy_data.comment`, **378 + 4 rows**) — plus optionally `<Unit>の絆` emblems (`emblem_data.emblem_name`, **358 rows**, avoiding global `sr:` collision with `skill_data.name` `おにぎりの絆`) — and protect deterministic v4 rows from being overwritten by `import_global_masterdb()`.
2. **Part B — Post-Worker Boss Description Formatter (`PriconneBossDescFixup` Rev 4 Alignment):**
   - Implement a pure, strictly idempotent `format_boss_description_en(en_text: str) -> str` for `unit_enemy_data.comment`, `enemy_comment_override.comment`, and enemy-only `skill_data.description` — normalizing CJK punctuation/brackets, unifying Global `- ` and JP `・`/`•` bullets to `► `, structurally spacing `[Section Header]` blocks (`\n\n` before, `\n` after), unwrapping mid-sentence prose linebreaks while preserving intentional `\n\n`, and preserving `{0}`/`{1}` + Unity/NGUI tags + JP LHS 100% verbatim.
   - Wire it cleanly across all **5 host-side boundaries** (`importer.py`, `global_masterdb.py`, `bootstrap_from_managed_tree()`, `exporter.py`, `sync_manual_edits()`) while keeping `protocol.py` / `worker.py` / `PROMPT.txt` 100% untouched.

---

## 2. Ten Concrete Flaws & Blind Spots Caught in Rev 2 (Empirical Audit)

| # | Rev 2 Claim / Blind Spot | Live Empirical Reality | Rev 3 Fix |
|---|---|---|---|
| **1** | **Loophole #2 (`equipment_data.description` `必要Lv`)** assumed `^必要Lv([0-9]+)\n?「(.+)」の欠片。$` with `dict_capture_groups: [2]`. | **`0` rows** across all 345 tables contain `必要Lv` (`必要Lv` is prepended at runtime by UI code, not stored in MasterDB). Live `equipment_data.description` is literally `「<Equip>」の\n?欠片。` (**406** rows: 405 + 1 `\n`) and `「<Equip>」の\n?設計図。` (**315** rows: 289 + 26 `\n`). Live `equipment_data.equipment_name` is `<Equip>（欠片）` (**406** rows, fullwidth parens — NOT `の欠片`) and `<Equip>の設計図` (**315** rows). Global EN uses **`(Fragment)` / `Fragment.`** and **`Blueprint` / `Blueprint.`**. | Use exact live patterns `^(.+)（欠片）$`, `^(.+)の設計図$`, `^「(.+)」の\n?欠片。$`, `^「(.+)」の\n?設計図。$` with `dict_capture_groups: [1]`; include `item_data.item_name` (1 matching row) on `equip_fragment_name` so preflight has 0 FPs. |
| **2** | **Phantom / mislocated tables in Part A** (`スターライト`, `birthday_login_bonus_data.{title,description}`, Shadow sentences in `labyrinth`/`invasion`). | `item_data` has **0** Starlight Fragments and **0** Select Signs (Select Signs live in `labyrinth_summon_unit.{name,description}`, 28 guild rows). `birthday_login_bonus_data` column is `name` (**210** rows of `<Unit>「バースデーストーリー」`). Shadow add/6★/UE sentences live in **`tdf_battle_effect.description`** (**40+20+23** rows), NOT `labyrinth_*`/`invasion_*`. Pri-gurumi is katakana **`プリぐるみ（<Unit>）`** in `room_item.name` (11 rows). | Target exact verified tables/columns; zero dead/zero-match rules. |
| **3** | **Missed ~5,500+ high-yield live entries** across the 345 tables. | Live scan discovered massive uncovered families omitted by Rev 2: `story_detail.title` + `event_story_detail.title` + `seven_story_data.title` `^(.+) 第([0-9]+)話$` (**2,700+ unique**), Role Mastery across `item_data.{item_name,description}` + `unit_role_mastery_slot_data.name` + `knight_mission_data.description` (**1,040 rows**), `hatsune_stationary_mission_data.description` `<Boss>を<N>体倒そう` (**852 rows / 474 unique**), `emblem_data.emblem_name` `<Boss>(VERY HARD\|NORMAL\|HARD\|EASY\|SPECIAL)討伐！` (**292 rows**), `gacha_data.{description,description_sp}` (**250+ unique**), `album_production_list.title` (**2,794 rows**), `dear_story_detail.title` (**591 rows**), Deep Quest clear missions (**60 rows**), Sanctum/Temple/Arena/Dungeon missions. | Add all verified high-yield families with exact `target_tables`/`target_fields` verified across all 202,260 rows. |
| **4** | **Day-1 Workpack-Split vs Export `sr:` Timing Gap.** | `preflight_pattern_rules()` only trusts `known_literal_shas` (already-translated literals). For post-2023 equipment, bosses, event titles, and dishes whose base entry `X` is still `UNTRANSLATED`, `splitter.py` treats all derived rows (`X（欠片）`, `Xの設計図`, `「X」の欠片。`, `「X」の設計図。`, `<Boss>をN体倒そう`, `<Event> 第1..6話`) as **UNCOVERED** and wastes AI worker tokens translating them in the first batch. | Add `compute_pattern_translatable_literal_shas()` (`known_literal_shas` union active untranslated literal entries in `mimi.db` not skipped/preserved/pattern-covered) for **backlog planning only** (`splitter.py`, `auto_flow.py`, `cli.py status`), while keeping `ownership.py` (export) strictly on `known_literal_shas` (already-translated literals only). |
| **5** | **`emblem_data` (`^(.+)の絆$`, 358 rows) & `item_data` (`^(.+)のレシピ$`, 45 rows) Global FP Trap.** | Across all 345 tables, `^(.+)の絆$` hits `skill_data.name` (`おにぎりの絆`) and 6 story subtitles (`白翼の絆`, etc.); `^(.+)のレシピ$` hits `event_story_detail.sub_title` (`仲直りのレシピ`). `preflight_pattern_rules()` disables both — and a global XUAT `sr:` would corrupt those strings in-game. | Move `<Unit>の絆` (**358 rows**) out of regex into **deterministic literal materialization** (`materialize_v4_emblem_bonds()` in `materialize.py`). Do NOT add global `sr:` for `^(.+)のレシピ$` (keep only `item_recipe_desc`, 0 collisions). |
| **6** | **Loophole #1 wrongly wired `format_boss_description_en()` into `worker.py step` (`protocol.py`).** | `protocol.py` (`worker.py`) is a standalone stdlib worker script whose `check_answer(..., adaptive_newlines=True)` enforces `en_nl <= jp_nl + 1`. Injecting `\n\n` before 4+ `[Section Header]` lines inside `worker.py step` duplicates logic into `protocol.py` AND can trigger `Too many line breaks` rejections in `check_answer()`. | Keep `protocol.py` / `worker.py` 100% untouched. Wire `format_boss_description_en()` at the **5 host-side boundaries**: `importer.py` (after `Assignment.finish()`, before `validate_translation()`), `global_masterdb.py` (bump `GLOBAL_QUALITY_FILTER_VERSION = 8`), `skill/state.py` (`bootstrap_from_managed_tree()`), `exporter.py` (before `expand_enemy_skill_slot_placeholders()`), and `indexer.py` (`sync_manual_edits()`). |
| **7** | **Loophole #6 missed Global MasterDB's 1,169 `- ` hyphen bullets & used a brittle section-header whitelist.** | Live `redive_en_mask.db` has **1,169** bullet lines starting with **`- `** (hyphen-space) across 357 Global boss comments (0 `・` / `•`). Modern JP boss comments have **25+ dynamic section headers** (`[Triggers at 30s Remaining]`, `[Triggers at 40% HP or Below]`, `[On All Targets Break]`, `[Summon Special Effect]`, `[Battlefield Event]`, `[On Death]`, etc.) that a fixed whitelist misses. | Normalize leading `^\s*(?:・\|•\|►\|- )\s*` to `► ` (safely requiring a space after `-` so negative numbers like `-50%` are untouched). Detect section headers **structurally** (`^\[[^\[\]]+\]$` excluding NGUI tags and standalone line-1 role tags). |
| **8** | **Loophole #4 missed `V4_SHADOW_DETERMINISTIC_ORIGIN` overwrite in `global_masterdb.py`.** | `import_global_masterdb()` currently overwrites `V4_SHADOW_DETERMINISTIC_ORIGIN` rows (including existing `materialize_v4_shadow_names()`) on every sync because it only skips `is_protected_translation()` (`APPROVED`/`human`). Also `unit_enemy_data.comment` has 4 literal `<Unit>のシャドウ` rows (Kaori, Makoto, Kasumi, Maho) in addition to 378 `<Unit>の姿をした特殊な魔物` rows. | Use exact canonical Global EN phrasing (`"A peculiar monster bearing a striking resemblance to <DisplayEN>."` + `"<DisplayEN>'s Shadow"`) in `materialize_v4_shadow_comments()`, AND protect up-to-date `V4_DETERMINISTIC_ORIGINS` inside `global_masterdb.py` (including shared-key divergence checks) for **0 churn** across repeated `auto_sync()` runs. |
| **9** | **Naive `万` / `億` regex math produces malformed English commas.** | `${2}0,000` turns `250万` → `2500,000` and `1500万` → `15000,000` (broken comma grouping). Also `sre_mission_data` uses BOTH `累積` and `累計`, plus `1度のバトルで` single-battle missions, and `knight_mission_data` uses **fullwidth `１..９`** for Lv1–9 and ASCII `10` for Lv10. | Split `万` / `億` rules by digit width (`([0-9]{1,2})万`, `([0-9])([0-9]{2})万`, `([0-9]{2})([0-9]{2})万`, `([0-9]+)億([0-9]{2})([0-9]{2})万`, `([0-9])億`, `([0-9])([0-9])億`, `([0-9]{2})([0-9])億`) so every output has exact English commas. Emit ASCII digits for `knight_mission_data` fullwidth `１..９`. |
| **10** | **Greedy / cross-quote / cross-sentence regex bugs.** | Empirical simulation caught: `(.+)(EASY\|NORMAL\|HARD\|VERY HARD\|SPECIAL)` let `(.+)` eat `VERY ` before `HARD` (73 misses); `gacha_*` `(.+)` matched across `」「` on dual banners; `tdf_shadow_ue_*` `([^、]+)` matched across `。` on multi-sentence rows; `mission_unit_rank` `^(.+)をRANK` collided with `stationary_mission_data` `5キャラをRANK`. | Use non-greedy `(.+?)` + `VERY HARD` before `HARD`; `([^「」]+)` for quoted unit names; `([^、。]+)` for `tdf_shadow_*`; `^([^0-9]+)をRANK` for single-unit rank missions; negative lookahead `(?!スペシャルバトルのボス\|SPECIALのボス)` on named boss HP rules. |

---

## 3. Open Owner Decisions Before Implementation

1. **Global Boss Comments Bullet Unification (`- ` → `► `):** Recommended **Yes** (unifies all 1,169 Global `- ` bullets with post-2023 AI bosses and Rev 4 `ShadowBulletSymbol = ►`).
2. **`emblem_data.emblem_name` (`<Unit>の絆`, 358 rows) Deterministic Materialization Wording:**
   - **Option A (Recommended):** `"<DisplayEN> Fan"` (100% parity with Global MasterDB pre-2023 emblems + Glossary v4 spellings).
   - **Option B:** `"<DisplayEN>'s Bond"` (literal Fan-TL).
   - **Option C:** Skip emblem bond materialization in PR 5.
3. **Execution Mode:** Direct implementation by Smart Agent on `feat/zero-token-sr-and-bossdesc-rev4` (stop-after-coding + `py_compile` + read-only 345-table live-DB verification + report to `ImaterialC/A`, leaving tests/ruff/pytest/commit to Chores Agent) vs. prompt handoff only.

---

## 4. Target Architecture & File-by-File Changes

### 4.1 Multi-Group, Bounded 2-Pass & Backlog-Aware Pattern Engine
- **`src/mimi/xuat/patterns.py`:**
  - Add `dict_capture_groups: tuple[int, ...] = ()` to `PatternRule` & `load_pattern_rules()` (backward-compatible with `requires_group1_dict: true` → `(1,)`, validated against `1 <= g <= compiled.groups`).
  - Add `compute_pattern_translatable_literal_shas(...)` returning `known_literal_shas` union active untranslated literal entries in `entries` (excluding `skill_action_regex`, `template_regex`, skipped `skill_action` literals, `preserved_optional_tables`, and any entry that itself matches an enabled `sr:` rule's target pattern so cycles are impossible).
  - Upgrade `preflight_pattern_rules()` with multi-group dict validation and bounded **2-pass fixpoint** (Pass 2 only promotes entries actively covered in Pass 1; max 2 passes). Preserve `ENEMY_LITERAL_ONLY_TABLES` and enemy-only `skill_data` hard blocks verbatim. Update Rev 3 → Rev 4 comments.
- **`src/mimi/workpack/splitter.py`, `src/mimi/ops/auto_flow.py`, `src/mimi/cli.py`:**
  - Pass `compute_pattern_translatable_literal_shas(...)` to `preflight_pattern_rules()` for backlog planning (`split_workpacks`, `auto_sync` delta, `status`). Keep `src/mimi/xuat/ownership.py` strictly on `compute_pattern_known_literal_shas(...)` (translated literals only).

### 4.2 Curated Pattern Rules (`config/pattern_rules.json`)
Add ~75–85 empirically verified zero-FP rules (every rule verified against all 202,260 live rows across 345 tables + PowerShell `.NET` regex engine; `0` disabled rules, `0` out-of-target FPs, `0` `Enemies.txt` hits):
- Unit Memory Shards / Pure Shards / Dedicated Rings / Growspheres / Tickets / Caravan Coins / Recipe Descriptions (~1,900+ rows)
- Role Mastery (`item_data.{item_name,description}`, `unit_role_mastery_slot_data.name`, `knight_mission_data.description` with exact ASCII output for fullwidth `１..９` — 1,040 rows)
- Equipment Fragments & Blueprints (`equipment_data.{equipment_name,description}` with `\n?` and `item_data.item_name` — 1,443 rows)
- Story Titles (`story_detail.title`, `event_story_detail.title`, `seven_story_data.title`, `tower_story_detail.title`), Intimacy Stories (`dear_story_detail.title`), Ascension Quests (`rarity_6_quest_data.quest_name`), Album Bond Rank Scenes (`album_production_list.title`) (~6,000+ rows)
- Emblems & Missions (`emblem_boss_defeat` with `VERY HARD` before `HARD`, `emblem_mission_star`, `emblem_mission_recruit`, `emblem_mission_guild_bond` — 1,485 rows)
- Event Boss Defeat & HP Missions, Event Quest HARD, Deep Quest Clears, Sanctum/Temple/Arena/Dungeon, Limited Unit Missions, Labyrinth Guild Clears & Select Signs, Raid Damage (`万`/`億` exact digit-width comma rules), BSM numeric families (~1,800+ rows)
- `tdf_battle_effect.description` 1..4-unit Shadow add/6★/UE multi-group `sr:` rules (`([^、。]+)`), Birthday Titles (`birthday_login_bonus_data.name`), Pri-gurumi (`room_item.name`), Gacha banners (`([^「」]+)`), Content Release / Move View, Numbered Sub-Stories (`asb`, `lsv`, `svd`, `ske`, `bmy`, `nyd`, `mme`) (~650+ rows)

### 4.3 Deterministic Materialization & Global Protection
- **`src/mimi/workpack/materialize.py`:**
  - Extract `_build_v4_avatar_jp_to_en(rows)` shared by `materialize_v4_shadow_names()`, new `materialize_v4_shadow_comments()` (378 `<Unit>の姿をした特殊な魔物` → `"A peculiar monster bearing a striking resemblance to <DisplayEN>."` + 4 `<Unit>のシャドウ` in `unit_enemy_data.comment`), and optional `materialize_v4_emblem_bonds()` (358 `<Unit>の絆` in `emblem_data.emblem_name`).
  - Export `V4_DETERMINISTIC_ORIGINS`.
- **`src/mimi/ops/auto_flow.py` & `src/mimi/cli.py`:** Wire `materialize_v4_shadow_comments()` (and optional `materialize_v4_emblem_bonds()`) into `auto_sync()` and `materialize-names`.
- **`src/mimi/extract/global_masterdb.py`:** Protect up-to-date `V4_DETERMINISTIC_ORIGINS` rows (per-row and shared-key divergence checks) from Global overwrite so repeated `auto_sync()` has 0 churn.

### 4.4 Post-Worker Boss Description Formatter (`PriconneBossDescFixup` Rev 4 Alignment)
- **`src/mimi/xuat/boss_desc.py` (new, re-exported by `exporter.py`):**
  - `is_boss_description_entry(...)` matching `unit_enemy_data.comment`, `enemy_comment_override.comment`, and enemy-only `skill_data.description`.
  - Pure, strictly idempotent `format_boss_description_en(en_text: str) -> str`:
    - Protected-span split preserving `{0}`/`{1}`, Unity tags, and NGUI tags verbatim.
    - Non-CJK ASCII punctuation/bracket/digit/letter normalization outside protected spans.
    - Bullet unification (`・`, `•`, `►`, and `- ` if approved → `► `).
    - Structural section header detection (`^\[[^\[\]]+\]$`, excluding NGUI tags and standalone line-1 role tags), keeping line-1 role tags inline, enforcing exact `\n\n` before non-first headers and single `\n` after headers and between consecutive bullets, unwrapping single `\n` prose while preserving intentional `\n\n` and `:` intro lines.
- **5-Boundary Host-Side Wiring (`protocol.py` / `worker.py` untouched):**
  1. `src/mimi/workpack/importer.py`: apply after `Assignment.finish()`, before `validate_translation()`.
  2. `src/mimi/extract/global_masterdb.py`: bump `GLOBAL_QUALITY_FILTER_VERSION = 8`; apply after `apply_best_effort_glossary_swap()`, before `validate_global_translation()`.
  3. `src/mimi/skill/state.py` (`bootstrap_from_managed_tree()`): apply on boss-desc entries before validation/upsert.
  4. `src/mimi/xuat/exporter.py`: apply idempotently on `base_en` BEFORE `expand_enemy_skill_slot_placeholders()`; update Rev 3 → Rev 4 docstring.
  5. `src/mimi/xuat/indexer.py` (`sync_manual_edits()`): compare `format_boss_description_en(cand_en) == cleaned_val` for untouched detection and normalize edited boss-desc rows on save.
- **Rev 3 → Rev 4 doc/comment updates** in `config.py`, `patterns.py`, `exporter.py`, and `boss_coverage.py`.

---

## 5. Verification Gates

- **Smart Agent (stop-after-coding):** `py -3.12 -m py_compile` + read-only 345-table live-DB verification (0 disabled rules, 0 FPs, 0 enemy hits, exact eliminated counts, Shadow/Global zero-churn check, `format_boss_description_en()` idempotence across all 633 Global boss comments + modern multi-section samples) + publish `Mimi/Reports/2026-12-25_MIMI_PR5_ZeroToken_SR_And_BossDesc_Implementation.md` to `ImaterialC/A`. Zero mutations to `config/default_config.json`, live `data/mimi.db`, `out/xuat`, `reports/`, or `PriconneRe-TL`.
- **Chores Agent:** Author `tests/test_pr5_zero_token_sr_and_bossdesc.py`, run PowerShell `.NET` compile on 100% of pattern/template regexes, run disposable live 380-table sync + staged export + `effective-map` in `tempfile.TemporaryDirectory()`, run scoped `ruff`, full `pytest` (clean temp overlay preserving local `config/default_config.json`), `git diff --cached --check`, commit/push `feat/zero-token-sr-and-bossdesc-rev4`, and publish verification report to `ImaterialC/A`.
