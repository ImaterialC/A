# Leave-it-to-Mimi — PR 5 Implementation Plan (Zero-Token Deterministic & 2-Layer `sr:` Elimination + Post-Worker BossDesc Rev 4 Formatter)

**Date:** 2026-12-25  
**Author:** Lead Project AI (Tier 1, GitHub MCP — grounded in full `ImaterialC/PriconneRe-TL` `sr:` scan [88 files] + `Leave-it-to-Mimi@8a661383` + `PriconneBossDescFixup` Rev 4 Comms `ImaterialC/A@8c77a117`)  
**Status:** Ready for Implementation (Tier 4 Smart Agent -> Tier 3 Chores Agent Verification)  
**Target Repo & Base:** `ImaterialC/Leave-it-to-Mimi` `origin/main` @ `8a661383a6b894019cf5029b34bf894d1371ab8c`  
*(Includes PR 0.5–PR 4B merged: **345 / 380** safe Kyouka `v1.0.136` tables, **490** explicit contexts, **53** active rules in `config/pattern_rules.json`, **140 pytest passed**)*  
**Target Branch:** `feat/zero-token-sr-and-bossdesc-rev4`  
**References:**
- `PriconneBossDescFixup` Rev 4 Contract Comms: `ImaterialC/A@8c77a117a8fbede6754e836e1e19b60c9a012f02`
- Upstream `PriconneRe-TL` `sr:` corpus (`a9bd4998ca7644f050c1e30944ee10e9544ac276`): `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\` (88 files containing `sr:"`)

---

## 1. Objective

Deliver two high-leverage, zero-worker-overhead upgrades in one clean PR (`PR 5`):

1. **Part A — Zero-Token Deterministic & Multi-Group / 2-Layer `sr:` Elimination:**
   Dramatically slash repetitive translator worker backlog across all 345 configured MasterDB tables by harvesting proven `sr:` and 2-layer deterministic patterns from `ImaterialC/PriconneRe-TL` (88 files scanned) and wiring them cleanly into Mimi's `config/pattern_rules.json` (with multi-group / 2-layer dictionary support in `patterns.py`) and `src/mimi/workpack/materialize.py` (for literal-only `Enemies.txt` Shadow descriptions).
2. **Part B — Post-Worker Boss Description Export Formatter & Rev 4 Alignment:**
   Keep translator worker prompts 100% lean (zero added prompt rules), while deterministically normalizing Boss Description EN RHS at export time (`exporter.py`) so in-game Monster Details render with clean NGUI ASCII word-wrapping, `[Heading]` + `►` bullets, and **exactly 1 blank line (`\n\n`)** between sections (zero 3× linebreak gaps, zero fullwidth JP CJK word-wrap breaks, JP LHS 100% untouched).

---

## 2. Part A — Zero-Token Repetitive & 2-Layer `sr:` Inventory (Scanned from `PriconneRe-TL` — Audit Against Live 345-Table `master_cdb_derived.db`)

### 2.1 Engine Upgrade: Multi-Group & 2-Layer `sr:` Dictionary Verification (`src/mimi/xuat/patterns.py`)
Today `PatternRule` only supports `requires_group1_dict: bool` (checking capture group `1` only). That blocks valid 2-layer and multi-entity `sr:` rules such as:
- `^必要Lv([0-9]+)\n「(.+)」の欠片。$` (dictionary key is **group 2**, not group 1!)
- `^(.+)(?:と|、)(.+)のシャドウが追加される。$` (dictionary keys are **group 1 AND group 2**!)
- `^(.+)、(.+)、(.+)のシャドウが追加される。$` (dictionary keys are **groups 1, 2, AND 3**!)
- **2-layer nested `sr:` chains** (e.g., `ジータ` in `Units/` -> `ジータのシャドウ` in `Enemies.txt` -> `ジータのシャドウが追加される。` in `Dimension.txt`; or base equipment name in `Equipment.txt` -> `<Equip>（欠片）` / `<Equip>の設計図` -> `必要Lv<N>\n「<Equip>」の欠片。`).

**Clean, Minimal Engine Extension:**
1. Add optional `dict_capture_groups: tuple[int, ...] = ()` to `PatternRule` and `load_pattern_rules()`:
   - Backward-compatible: if `dict_capture_groups` is omitted and `requires_group1_dict: true`, treat effective required dict groups as `(1,)`.
   - In `preflight_pattern_rules()`, when `dict_groups` is non-empty, verify that EVERY capture group index `g in dict_groups` (when matched and non-empty) has its `compute_four_forms(m.group(g)).trimmed_collapsed_sha` present in `known_literal_shas` (or matches a lower-layer active `PatternRule` in a bounded 2-pass fixpoint if nested!).
   - Keep `preflight_pattern_rules()` fast and deterministic: **max 2 passes** (`Pass 1`: literal `known_literal_shas`; `Pass 2`: also recognize entries covered by Pass 1 rules as valid inner-layer translations for 2-layer `sr:` rules — e.g., if `ジータのシャドウ` is already materialized as a literal in `Enemies.txt`, Pass 1 covers `^(.+)のシャドウが追加される。$` directly via group 1 `ジータ` OR `^(.+)が追加される。$` via group 1 `ジータのシャドウ`!).
2. Keep the hard `ENEMY_LITERAL_ONLY_TABLES` / `Enemies.txt` block in `preflight_pattern_rules()` **100% intact** (so `0_MasterDB/Enemies.txt` remains 100% `O(1)` literal, while Shadow comments & Shadow names are materialized deterministically via `materialize.py` with **0 AI tokens**!).

### 2.2 Deterministic Literal Materialization for `Enemies.txt` Shadow Comments (`src/mimi/workpack/materialize.py`)
Mimi already has `materialize_v4_shadow_names()` (0 AI tokens, literal `O(1)` in `0_MasterDB/Enemies.txt`, covering `<Unit>のシャドウ` and `<Unit>のシャドウ(モードN)`).
- Add **`materialize_v4_shadow_comments()`** (called right after `materialize_v4_shadow_names()` in `auto_flow.py` and `cli.py materialize-names`):
  - Empirically inspect all `unit_enemy_data.comment` (and `enemy_comment_override.comment`) rows matching `^(.+)の姿をした特殊な魔物(?:。)?$` (and any exact fixed-suffix variants like `\n...` if verified deterministic on live `master_cdb_derived.db`).
  - Materialize unambiguous Glossary v4 matches to `"A peculiar monster bearing a striking resemblance to <DisplayEN>."` (matching `PriconneRe-TL/Enemy/ShadowRegex.txt` precedent; check exact live Global EN wording in `redive_en_mask.db` first and prefer canonical Global phrasing if consistent!) with `origin = "glossary_v4_shadow_deterministic"`, `status = "REVIEWED"`, strictly respecting protected `APPROVED`/human/worker rows and `preserved_optional_tables`.
  - **Result:** Hundreds of Shadow enemy descriptions become **0 AI tokens** AND stay **100% `O(1)` literal** in `0_MasterDB/Enemies.txt` under `PriconneBossDescFixup` Rev 4!

### 2.3 High-Yield `sr:` & `r:` Families Harvested from `ImaterialC/PriconneRe-TL` (Audit Locally Against All 345 Live Tables)
Smart Agent MUST inspect all 345 configured tables in read-only `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (and check canonical English phrasing in `redive_en_mask.db` + `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\`) and add every empirically verified, zero-false-positive rule to `config/pattern_rules.json`:

| Family | `PriconneRe-TL` Source Precedent | Target MasterDB Table(s) to Verify | Candidate Pattern(s) (`sr:` / `r:`) | Notes & Constraints |
|---|---|---|---|---|
| **1. Unit Memory Shards & Pure Memory Shards** | `Item/Memory Shard.txt` | `item_data.{item_name, description}` | `^(.+)のメモリーピース$` -> `$1's Memory Shard`<br>`^(.+)のピュアメモリーピース$` -> `$1's Pure Memory Shard`<br>`^(.+)の記憶の欠片が封印されたアイテム。一定数集めると、キャラの秘められた力を解き放つ。$` -> *(verify exact Global EN wording)*<br>`^(.+)の純真なる記憶の断片が封印されたアイテム。一定数集めると、キャラの最奥に秘められた真の力を解き放つ。$` -> *(verify exact Global EN wording)* | Group 1 = full playable unit name (`キャラ` + optional `(Variant)`) directly in `Units/` literal dict (`dict_capture_groups: [1]`). No brittle katakana range `[べ-ヺ]` needed — `(.+)` + `dict_capture_groups: [1]` safely handles kanji/hiragana/English/symbol names (`主人公`, `アメス`, `リリ（フォールン）`, etc.)! |
| **2. Unit Exclusive Items (Growspheres, Rings, Select Signs, Recipes, Starlight, Mastery Materials)** | `Item/Growsphere.txt`, `Item/Other.txt`, `Item/Recipe.txt`, `Item/Item.txt`, `Chapter4UI.txt`, `DawnLabyrinth/LabyrinthUI.txt` | `item_data`, `labyrinth_summon_unit`, `room_item` | `^(.+)専用スフィア / Lv([0-9]+)$`<br>`^(.+)専用のグロウスフィア。キャラのステータスをLv([0-9]+)/RANK([0-9]+)まで強化できる。$`<br>`^(.+)専用リング$`<br>`^(.+)のレシピ$` & `^料理のレシピ。「(.+)」がマイルショップに並ぶようになる。$`<br>`^(.+)の星彩片$`<br>`^(.+)ロールのマスタリー強化用素材。(.+)(?:アップ)?の強化に使用できる。$`<br>`^【(.+)】のセレクトサイン$`<br>`^プリぐるみ（(.+)）$` (`room_item`) | Verify exact live strings, spaces, and Global EN phrasing on `master_cdb_derived.db` + `redive_en_mask.db`. |
| **3. Equipment Shards, Blueprints & Descriptions (2-Layer!)** | `Item/Equipment.txt`, `Item/EquipmentDesc.txt` | `equipment_data.{equipment_name, description}` | `^(.+)（欠片）$` -> `$1 (Shard)` *(verify `Shard` vs `Piece` in Global EN `equipment_data`!)*<br>`^(.+)の設計図$` -> `$1 Blueprint`<br>`^必要Lv([0-9]+)\n「(.+)」の欠片。$` (`dict_capture_groups: [2]`)<br>`^必要Lv([0-9]+)\n「(.+)」の設計図。$` (`dict_capture_groups: [2]`) | Check exact `\n` vs `newline_strip` interaction on `equipment_data.description` (`equipment_data.description` is in `DEFAULT_LHS_NEWLINE_STRIP_FIELDS`!). Verify how `preflight_pattern_rules()` and `exporter.py` handle stripped LHS `\n` so the regex matches the actual in-game runtime string! |
| **4. 2-Layer Nested Shadow Sentences (Dimension / Labyrinth / Invasion)** | `Dimension/Dimension.txt` | `labyrinth_event`, `labyrinth_event_choice`, `invasion_*`, `mirage_*`, `zodiac_*`, `hunt_*` (scan all 345 tables for `のシャドウが追加される` / `のシャドウ`) | `^(.+)のシャドウが追加される。$` -> `Adds $1's Shadow.` (`dict_capture_groups: [1]`)<br>`^(.+)(?:と|、)(.+)のシャドウが追加される。$` -> `Adds $1 and $2's Shadows.` (`dict_capture_groups: [1, 2]`)<br>`^(.+)、(.+)、(.+)のシャドウが追加される。$` -> `Adds $1, $2, and $3's Shadows.` (`dict_capture_groups: [1, 2, 3]`) | Directly covers the user's `ジータのシャドウが追加される。` 2-layer example! Check whether `dict_capture_groups` covers `unit_data.unit_name` cleanly (zero false positives on `Enemies.txt`). |
| **5. Birthday, Character Unlocks, Emblems & Progression Missions** | `Character/4_Birthday.txt`, `Mission/Title.txt`, `Mission/Event.txt`, `Mission/Normal.txt`, `Mission/Special.txt`, `Mission/PK-Mission.txt`, `Title.txt`, `World names.txt`, `Story/1.txt`, `Story/Character.txt`, `Story/Seasonal/7.5Limited Mission.txt`, `Event/42.Mitsuki's Examination Room.txt`, `Event/83/83_Seven.txt`, `RaidBattle.txt`, `Story/Seasonal/202608 5th Raid/Raid5th.txt` | `birthday_login_bonus_data`, `gift_message`, `emblem_data`, `emblem_mission_data`, `emblem_condition_description`, `rarity_6_quest_data`, `limited_mission_detail`, `stationary_mission_data`, `hatsune_stationary_mission_data`, `shiori_stationary_mission_data`, `sre_mission_data`, `labyrinth_mission`, `mhp_story_data`, `story_detail`, `chara_story_status`, etc. | Scan all live MasterDB rows matching:<br>- Birthday notices/titles/gifts (`birthday_login_bonus_data.name`, `gift_message`, `emblem_data` birthday titles, `unit_comments` if any formulaic rows exist — keep unique character birthday dialogue with AI!)<br>- `^(.+)の絆$` (`emblem_data`)<br>- `^(.+)の解放クエスト$` (`rarity_6_quest_data`)<br>- `^(.+)を仲間にしよう$` / `^(.+)を★([1-6])にしよう$` / `^(.+)の合計絆ランクを([0-9]+)にしよう$`<br>- `^(.+)をLv([0-9]+)にしよう$` / `^(.+)をRANK([0-9]+)にしよう$` / `^(.+)の絆ランクを([0-9]+)にしよう$` / `^(.+)の専用装備([12])を装備しよう$`<br>- `^(.+)を([0-9]+)回倒そう$` / `^(.+)を([0-9]+)体倒そう...$` / `^(.+)に累計([0-9]+)万ダメージ与えよう$` (and `億` variants)<br>- `^(.+)のカルテ　その([１２３0-9]+)$` (`mhp_story_data`)<br>- `^【(.+)】難易度([0-9]+)(以上)?で([0-9]+)回クリアしよう$` (`labyrinth_mission`)<br>- Plus any additional high-yield (`>= 10` live rows) repetitive templates discovered during the live 345-table scan (`bsm_mission` remaining 3 numeric families, `obtent_*`, `asb_story_data`, `lsv_story_data`, `svd_story_data`, `xac_story_data`, `ske_story_data`, `unit_role_mastery_slot_data`, etc.)! | Every single added rule MUST be empirically verified against live `master_cdb_derived.db` (actual `covered_rows >= 5`, `0` out-of-target false positives, `0` `Enemies.txt` hits, plural-`1` guarded where applicable, ASCII digits unless fullwidth verified, and `.NET` regex verified!). |

**Important Guard on `equipment_data.description` & `newline_strip`:**
- Remember `equipment_data.description` is in `DEFAULT_LHS_NEWLINE_STRIP_FIELDS` (meaning exported literal keys strip `\n`). Before adding a `PatternRule` for `equipment_data.description`, check live in-game / `EquipmentDesc.txt` whether XUAT sees `\n` in `必要Lv100\n「...」の欠片。` (notice `Equipment.txt` in `PriconneRe-TL` explicitly uses `\n` in `^必要Lv(\d+)\n「(.+)...」...$`). Verify empirically whether `\n?` (optional newline) makes the rule match both raw DB and runtime safely!

---

## 3. Part B — Post-Worker Boss Description Formatter & `PriconneBossDescFixup` Rev 4 Alignment

### 3.1 Contract Update (Rev 3 -> Rev 4)
Update stale Rev 3 comments/docstrings (`allowRegex=false, allowToken=false`) in `src/mimi/config.py`, `src/mimi/xuat/patterns.py`, `src/mimi/xuat/exporter.py`, and `src/mimi/audit/boss_coverage.py` to reference **`PriconneBossDescFixup` Rev 4** (`ImaterialC/A@8c77a117`: upstream MasterDB 1:1 capture rendered via native `UILabel.set_text`; `0_MasterDB/Enemies.txt` intentionally stays 100% literal-only for `O(1)` lookup, `BOSS_DESC_NEWLINE_PROTECTED_FIELDS`, and `expand_enemy_skill_slot_placeholders()`).

### 3.2 Deterministic Post-Worker Boss Description Formatter (`src/mimi/xuat/exporter.py`)
**Zero worker prompt changes** — keep `PROMPT.txt` and `BATCH_RULE` untouched so translator workers carry zero extra formatting burden. Apply a small, pure, deterministic post-formatter `format_boss_description_en(en_text: str) -> str` at export time ONLY to EN RHS of:
- `unit_enemy_data.comment`
- `enemy_comment_override.comment`
- Enemy-only `skill_data.description` (where `is_enemy_only_skill` / routed to `0_MasterDB/Enemies.txt`)

**Exact Formatting Rules (Matching Owner's Screenshots `Wild Gryphon` & `Venom Salamandra` Without the 3× Linebreak Bug):**
1. **Eliminate CJK/Fullwidth Triggers in EN RHS (Prevents NGUI Mid-Word English Breaks per Lead XUAT Rev 4):**
   - Outside protected NGUI/Unity tags (`[RRGGBB]`, `[-]`, `<color=...>`, `{0}`):
     - Convert `【...】` -> `[...]`
     - Convert `《...》` -> `<...>` (or ASCII brackets)
     - Convert fullwidth `（` / `）` -> `(` / `)`, `：` -> `:`, `／` -> `/`, `％` -> `%`, `＋` -> `+`, fullwidth digits `０-９` -> `0-9`, fullwidth space `\u3000` -> `" "`
     - Convert leading line bullet `・` (or `•` / `- ` if preceded by a `[Heading]` block? Keep existing `►` and normalize leading `・` / `•` to `►`) so bullet lines render cleanly as `►...` (matching owner's screenshots: `►Ignores flight effects.`, `►Deals M.DMG to the five enemies in front.`).
2. **Exact Vertical Spacing (Fixes the 3× Linebreak Gap):**
   - Collapse any `3+` consecutive newlines (`\n{3,}`) down to `\n\n`.
   - Never leave a blank line between a `[Section Header]` line (e.g. `[Special Effects]`, `[Union Burst]`, `[Skill 1]`..`[Skill 5]`, `[Normal Attack]`, `[Summoned Creature ...]`, `[Enhanced State: ...]`, `[Mode 1]`..`[Mode 3]`) and its first bullet/body line (`[Special Effects]\n\n►` -> `[Special Effects]\n►`).
   - Ensure **exactly one blank line (`\n\n`)** before any `[Section Header]` line that follows a previous paragraph or bullet block (never `\n\n\n` and never jammed directly onto the prior bullet).
   - Inside the top prose lore paragraph (lines before the first `[Section Header]` or `►` bullet), unwrap hard mid-sentence linebreaks into single spaces so NGUI word-wraps the English lore cleanly (while keeping `[Physical]` / `[Magic]` inline at the start of the lore paragraph, exactly as in the screenshots: `[Physical] An evolved Petit Gryphon that has adapted to harsh environments...`).
   - Preserve JP LHS **100% verbatim** (including every MasterDB `\n` and Cygames-baked `\n\u3000`).
3. **Bootstrap / Sync Safety:**
   - Ensure `bootstrap_from_managed_tree()` / `sync_manual_edits()` still validate and round-trip formatted Boss Description EN cleanly with zero validation errors.

---

## 4. Verification & Acceptance Gates

- **Tier 4 (Smart Agent, `Tidak perlu Plan`, stop-after-coding):**
  - Branch `feat/zero-token-sr-and-bossdesc-rev4` cleanly from `origin/main` @ `8a661383a6b894019cf5029b34bf894d1371ab8c`.
  - Inspect all 345 configured tables on read-only `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` + `GlobalMasterData/20230330/redive_en_mask.db` + `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\`.
  - Implement Part A (`dict_capture_groups` + 2-layer fixpoint in `patterns.py`, `materialize_v4_shadow_comments()` in `materialize.py` + `auto_flow.py`/`cli.py`, and all verified `config/pattern_rules.json` additions) and Part B (`format_boss_description_en()` in `exporter.py` + Rev 4 contract comments).
  - Run `py -3.12 -m py_compile` + read-only live-DB sanity check (confirming 0 disabled rules across ALL `config/pattern_rules.json` rules, exact total rows eliminated from AI worker backlog, exact Shadow comments materialized, and before/after formatting samples on real boss comments).
  - Stop after coding/checks and publish `Mimi/Reports/2026-12-25_MIMI_PR5_ZeroToken_SR_And_BossDesc_Implementation.md` to `ImaterialC/A`.
- **Tier 3 (Chores Agent):**
  - Author lean `tests/test_pr5_zero_token_sr_and_bossdesc.py` (multi-group & 2-layer `sr:` preflight, `materialize_v4_shadow_comments()`, `format_boss_description_en()` non-CJK + exact `\n\n` + lore unwrap + LHS preservation, plural-`1` & `Enemies.txt` guards).
  - Run disposable live 380-table workflow strictly inside `tempfile.TemporaryDirectory()` (extract -> materialize unit+shadow names+shadow comments -> import-global -> staged export -> `diff_effective_maps()` -> PowerShell `.NET` compile on ALL `config/pattern_rules.json` rules + emitted `template_regex`), plus scoped `ruff`, full `pytest` (using clean committed `config/default_config.json` if local working tree still has an unstaged override), and `git diff --cached --check`.
  - Commit & push `origin feat/zero-token-sr-and-bossdesc-rev4` and publish `Mimi/Reports/2026-12-25_MIMI_PR5_ZeroToken_SR_And_BossDesc_Verification.md` to `ImaterialC/A`.
- **Tier 1 (Lead AI):** Exact-head audit & squash-merge PR 5 into `main`.
