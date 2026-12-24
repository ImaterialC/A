# Leave-it-to-Mimi — PR 5 Implementation Plan (Rev 2 Tempered: Zero-Token Deterministic & 2-Layer `sr:` Elimination + Post-Worker BossDesc Rev 4 Formatter)

**Date:** 2026-12-25  
**Revision:** Rev 2 (Adversarially tempered by Lead AI against live source `indexer.py`, `exporter.py`, `ownership.py`, `patterns.py`, `global_masterdb.py`, `state.py`, and `PriconneRe-TL` `sr:` bugs before Smart Agent execution)  
**Author:** Lead Project AI (Tier 1, GitHub MCP)  
**Status:** Tempered Baseline Plan — Smart Agent is explicitly invited to critique, refine, and extend this plan empirically against live local DBs while executing PR 5  
**Target Repo & Base:** `ImaterialC/Leave-it-to-Mimi` `origin/main` @ `8a661383a6b894019cf5029b34bf894d1371ab8c`  
*(Includes PR 0.5–PR 4B merged: **345 / 380** safe Kyouka `v1.0.136` tables, **490** explicit contexts, **53** active rules in `config/pattern_rules.json`, **140 pytest passed**)*  
**Target Branch:** `feat/zero-token-sr-and-bossdesc-rev4`  
**References:**
- `PriconneBossDescFixup` Rev 4 Contract & Mimi Reply: `ImaterialC/A@8c77a117a8fbede6754e836e1e19b60c9a012f02`, `ImaterialC/A@0aa2c10f0fc81a1d474c3ec0793ea8b69b3d637a`
- Upstream `PriconneRe-TL` `sr:` corpus (`a9bd4998ca7644f050c1e30944ee10e9544ac276`, 88 files scanned — pattern inspiration ONLY; see Loophole #7)

---

## 1. Objective

Deliver two high-leverage, zero-worker-overhead upgrades in one clean PR (`PR 5`):
1. **Part A — Zero-Token Repetitive & Multi-Group / 2-Layer `sr:` Elimination:** Slash repetitive translator worker backlog across all 345 configured MasterDB tables using multi-group / 2-layer `sr:` rules in `config/pattern_rules.json` + deterministic Shadow comment materialization in `src/mimi/workpack/materialize.py`.
2. **Part B — Post-Worker Boss Description Formatter & Rev 4 Alignment:** Keep translator worker prompts 100% lean (zero added worker rules), while deterministically normalizing Boss Description EN RHS (non-CJK ASCII punctuation/brackets, clean prose unwrap, exact `\n\n` before `[Section Header]`, `0` blank lines between `[Header]` and first `►` bullet, JP LHS 100% verbatim).

---

## 2. Seven Critical Loopholes Caught During Tempering (Must Be Solved in Code)

### Loophole 1 — `sync_manual_edits()` False-Promotion & Gate-5 Block Trap on Export-Only Boss Formatting
- **Verified in `src/mimi/xuat/indexer.py:567–590`:** `sync_manual_edits()` compares every parsed line on disk against `translations.en_text` in `mimi.db`. If `format_boss_description_en()` runs **only** inside `exporter.py` without normalizing stored `en_text`, then `Enemies.txt` on disk will permanently diverge from `mimi.db`. The next time the owner edits 1 line in `Enemies.txt` and runs `mimi sync-edits`, Mimi will treat every untouched formatted boss row as "edited", run 7-gate validation on Global rows (potentially blocking the file on Gate 5 warnings!), and falsely promote untouched rows to `status='APPROVED', origin='human'`.
- **Required Fix (Idempotent Normalization Across Storage + Export + Sync):**
  1. Make `format_boss_description_en(en_text: str) -> str` strictly **idempotent** (`f(f(x)) == f(x)`).
  2. Apply it cleanly at **ingestion** (inside `worker.py step` / `importer.py` on incoming boss-desc fields AND inside `global_masterdb.py` on Global boss-desc rows, bumping `GLOBAL_QUALITY_FILTER_VERSION = 8` so existing Global boss rows refresh cleanly in `mimi.db` — mirroring how `collapse_rhs_newlines()` already works in `global_masterdb.py`!).
  3. Also apply it as an idempotent safety net in `exporter.py` (for any legacy pre-PR-5 `mimi.db` rows before re-sync), AND ensure `sync_manual_edits()` does not false-promote an untouched row whose `format_boss_description_en(cand_en) == cleaned_val`.

### Loophole 2 — `equipment_data.description` `DEFAULT_LHS_NEWLINE_STRIP_FIELDS` Dual-Screen `\n` Trap
- **Verified in `src/mimi/config.py` & `PriconneRe-TL` (`Item/Equipment.txt` vs `Item/EquipmentDesc.txt`):**
  - `equipment_data.description` is in `DEFAULT_LHS_NEWLINE_STRIP_FIELDS` (so literal exports strip `\n`), yet `decoded_jp` in `mimi.db` contains `\n` (`必要Lv100\n「...」の欠片。`).
  - Empirical `PriconneRe-TL` evidence proves **both forms appear in-game** on different screens (`Item/Equipment.txt` uses `必要Lv(\d+)\n「...」`, while `Item/EquipmentDesc.txt` matches `\n`-stripped `必要Lv(\d+)...`).
- **Required Fix:** Any curated `PatternRule` targeting `equipment_data.description` MUST use optional newline **`\n?`** (e.g., `^必要Lv([0-9]+)\n?「(.+)」の欠片。$`) so it matches BOTH `decoded_jp` in `preflight_pattern_rules()` AND both `\n`-present / `\n`-stripped strings at runtime in-game! Also verify `Shard` vs `Piece` against live Global `redive_en_mask.db` `equipment_data` so terminology stays consistent.

### Loophole 3 — Kevga XUAT `sr:` Recursion Depth vs. 1-Layer Direct Unit Capture
- **Technical reality in Kevga XUAT 5.2:** Every `sr:` match recursively invokes `Translate()` on captured substrings. Deeply nested 2-layer `sr:` chains risk hitting XUAT recursion limits or subtle ordering traps when an outer `sr:` depends on an inner `sr:` that hasn't fired yet.
- **Required Design:**
  - **Prefer 1-layer `sr:` backed by literal dictionaries whenever possible!** Specifically:
    - `^(.+)のシャドウが追加される。$` -> `Adds $1's Shadow.` (`dict_capture_groups: [1]`, where `$1` is `ジータ` = literal in `Units/` — **1-layer**, works for every playable unit even before a Shadow enemy exists!).
    - `^(.+)(?:と|、)(.+)のシャドウが追加される。$` (`dict_capture_groups: [1, 2]`) and `^(.+)、(.+)、(.+)のシャドウが追加される。$` (`dict_capture_groups: [1, 2, 3]`).
    - `^(.+)のメモリーピース$` / `^(.+)のピュアメモリーピース$` (`dict_capture_groups: [1]` = literal unit name in `Units/`).
    - `^必要Lv([0-9]+)\n?「(.+)」の欠片。$` (`dict_capture_groups: [2]` = literal base equipment name in `Equipment.txt`).
  - **Bounded 2-pass fixpoint in `preflight_pattern_rules()` ONLY for true 2-layer cases** (where an outer `sr:` genuinely captures a string covered by a Pass-1 active rule, e.g., an item/quest mission capturing `<Equip>の設計図` or `<Unit>のメモリーピース`): Pass 2 may ONLY treat a Pass-1 covered entry as a known inner translation when that Pass-1 rule is **actually active and covered** (never when its base dictionary keys are missing!), and cap at 2 passes max.

### Loophole 4 — `auto_sync()` Execution Order: `import_global_masterdb()` Overwrites `materialize_v4_shadow_*`!
- **Verified in `src/mimi/ops/auto_flow.py` & `src/mimi/extract/global_masterdb.py`:**
  - In `auto_sync()`, `materialize_v4_unit_names()` + `materialize_v4_shadow_names()` run **BEFORE** `import_global_masterdb()`.
  - `import_global_masterdb()` only skips `is_protected_translation()` (`APPROVED` or `origin == 'human'`), NOT `glossary_v4_shadow_deterministic` (`REVIEWED`)!
  - Therefore, if `materialize_v4_shadow_comments()` uses a Fan-TL string that differs from Global EN's wording for pre-2023 Shadows, `import_global_masterdb()` will overwrite pre-2023 Shadow comments on every sync (creating inconsistent pre-2023 vs post-2023 Shadow phrasing and unnecessary `translation_history` churn).
- **Required Fix:**
  1. Inspect live `D:\Leave-it-to-Mimi\GlobalMasterData\20230330\redive_en_mask.db` `unit_enemy_data.comment` for Shadow rows (`の姿をした特殊な魔物`) FIRST and adopt the **exact canonical Global EN phrasing** (with Glossary v4 `<DisplayEN>`) in `materialize_v4_shadow_comments()` — or verify if `global_masterdb.py` should exclude Shadow comments / preserve `glossary_v4_shadow_deterministic` so zero churn occurs across repeated `auto_sync()` runs.

### Loophole 5 — 345-Table Out-of-Target False-Positive Disabling in `preflight_pattern_rules()`
- **Verified in `src/mimi/xuat/patterns.py:307–333`:** `preflight_pattern_rules()` **disables an entire rule** if even **1** active row outside `target_tables`/`target_fields` matches `rule.compiled.search(jp_text)`, OR if any row in `ENEMY_LITERAL_ONLY_TABLES` / enemy-only `skill_data` matches.
- **Required Discipline:** Before committing `config/pattern_rules.json`, Smart Agent MUST scan **every single candidate rule against all 345 live tables** (`200,796` active rows) to list EVERY legitimate matching `table.field` in `target_tables`/`target_fields` and confirm `disabled_rules == []` and `0` enemy matches.

### Loophole 6 — `format_boss_description_en()` Subtle Traps (NGUI Tags, `{0}` Expansion Order, Role Tags vs Headers, Paragraph Breaks)
- **Four exact edge cases to get right on day 1:**
  1. **Order vs `expand_enemy_skill_slot_placeholders()`:** Run `format_boss_description_en()` **BEFORE** `expand_enemy_skill_slot_placeholders()`, and protect `{0}`/`{1}` placeholders + NGUI/Unity tags (`[RRGGBB]`, `[RRGGBB,RRGGBB]`, `[-]`, `[b]`, `[/b]`, `<color=...>`, `</color>`) so `【スキル{0}】` becomes `[Skill {0}]` and then cleanly expands to `[Skill 1]`..`[Skill 4]`.
  2. **Role tags vs `[Section Header]` lines:** Do NOT misclassify a line-1 role tag (`[Physical]`, `[Magic]`, `[Support]`, `[Healer]`, `[Tank]`, `[Summon]`, `[Range]`, `[Area]`, `[Obstruction]`, `[Mid-range]`, `[Long-range]`) as a section header — keep it inline with the opening lore sentence (`[Physical] An evolved Petit Gryphon...`). Only treat actual section headings (`[Special Effects]`, `[Union Burst]`, `[Skill 1..5]`, `[Skill {0}]`, `[Normal Attack]`, `[Mode 1..3]`, `[Summoned Creature ...]`, `[Enhanced State: ...]`, `[EX Skill]`, `[Passive]`, etc.) as block headers getting `\n\n` before (when not line 1) and single `\n` after.
  3. **Safe prose unwrap:** Only unwrap **single `\n`** between consecutive non-header, non-bullet, non-separator prose lines; **NEVER** erase an intentional `\n\n` paragraph break.
  4. **Validation & bullet parity:** Normalize leading `・` / `•` bullets to `►` (matching owner's Monster Details screenshots & Rev 4 `ShadowBulletSymbol`) and verify formatted output passes both `validate_translation()` and `validate_global_translation()` cleanly (zero errors, zero spurious warnings).

### Loophole 7 — Known Bugs & Broken English in `PriconneRe-TL` `sr:` Snippets (DO NOT Copy Blindly!)
Verified directly from `ImaterialC/PriconneRe-TL@a9bd4998`:
- `Item/Memory Shard.txt` has broken regex syntax `ピース$ ?` (trailing space after `$`!).
- `Mission/Special.txt` has a **10× math bug** (`$300000` for `万` = 5 zeros instead of 4 zeros `0,000`!).
- `Item/Other.txt`, `Mission/Title.txt`, and `Character/4_Birthday.txt` contain broken English (`Dedicated $1$2's Ring`, `total bond level of $3 $2`, `from $1's Celebrate`).
- **Rule:** Use `PriconneRe-TL` solely to discover which Japanese templates exist in-game. Always write clean, `.NET`-valid regexes using `(.+)` + `dict_capture_groups` (avoiding brittle katakana-only `[べ-ヺ]` ranges that miss kanji/English unit names like `主人公`, `アメス`, `リリ（フォールン）`), verify English phrasing against Global MasterDB (`redive_en_mask.db`) + Glossary v4, guard plural-`1` with `([2-9]|[1-9][0-9]+)`, and verify `万` (`10,000`) / `億` (`100,000,000`) math explicitly!

---

## 3. Target Engineering Scope (PR 5)

### Part A — Zero-Token Multi-Group / 2-Layer `sr:` + Deterministic Shadow Comments
1. **`src/mimi/xuat/patterns.py`:**
   - Add optional `dict_capture_groups: tuple[int, ...] = ()` to `PatternRule` & `load_pattern_rules()` (backward-compatible with `requires_group1_dict: true` -> `(1,)`).
   - Upgrade `preflight_pattern_rules()` to verify all indices in `dict_groups` against `known_literal_shas`, with an optional bounded **2-pass** fixpoint for true 2-layer `sr:` chains (only promoting entries actively covered in Pass 1). Keep `ENEMY_LITERAL_ONLY_TABLES` / enemy-only `skill_data` hard block 100% intact.
   - Update Rev 3 comments -> Rev 4 (`ImaterialC/A@8c77a117`).
2. **`src/mimi/workpack/materialize.py`, `src/mimi/ops/auto_flow.py`, `src/mimi/cli.py`:**
   - Add `materialize_v4_shadow_comments()` (matching `unit_enemy_data.comment` / `enemy_comment_override.comment` Shadow patterns verified on live DB, aligned with canonical Global EN phrasing and protecting `APPROVED`/human/worker rows + `preserved_optional_tables`), wired into `auto_sync()` and `cli.py materialize-names`.
3. **`config/pattern_rules.json`:**
   - Empirically scan all 345 configured tables in live `master_cdb_derived.db` + `redive_en_mask.db` + `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\` and add all clean, high-yield, zero-false-positive rules across:
     - **Unit Memory Shards & Pure Memory Shards** (`item_data.{item_name, description}`).
     - **Equipment Shards, Blueprints & Descriptions** (`equipment_data.{equipment_name, description}` with `\n?` for dual-screen safety and `dict_capture_groups: [2]` on descriptions).
     - **Unit Exclusive Items** (Growspheres + descriptions, Dedicated Rings, Recipes + descriptions, Starlight Fragments, Role Mastery Materials, Labyrinth Select Signs, Pri-gurumi furniture).
     - **Shadow Sentences in Dimension / Labyrinth / Invasion** (1-, 2-, and 3-unit `<Unit>のシャドウが追加される。` using `dict_capture_groups: [1]`, `[1, 2]`, `[1, 2, 3]`).
     - **Formulaic Birthday Notices/Gifts/Titles, Character Unlocks, Emblems, Missions, Sub-Stories & Raids** (e.g., `birthday_login_bonus_data`, `gift_message`, `emblem_data` `の絆`, `rarity_6_quest_data` `の解放クエスト`, `を仲間にしよう`, `を★[1-6]にしよう`, `合計絆ランク`, `をLv/RANK/絆ランク/専用装備`, `labyrinth_mission`, `mhp_story_data`, remaining 3 `bsm_mission` numeric families, numbered sub-stories `asb`/`lsv`/`svd`/`xac`/`ske`, etc. — keeping unique character birthday dialogue with AI!).

### Part B — Post-Worker Boss Description Formatter & Rev 4 Alignment
1. **`src/mimi/xuat/exporter.py` (shared helper imported by `global_masterdb.py`, `importer.py` / `protocol.py`, `indexer.py`):**
   - Implement pure, idempotent `format_boss_description_en(en_text: str) -> str` handling all 4 edge cases in Loophole #6 (protected tags/`{N}`, non-CJK ASCII punctuation/brackets, leading `・`/`•` -> `►`, line-1 role tag inline, exact `\n\n` before `[Section Header]`, `0` blank lines after `[Section Header]`, safe single-`\n` prose unwrap, JP LHS 100% untouched).
   - Wire into Boss Description ingestion (`global_masterdb.py` + `GLOBAL_QUALITY_FILTER_VERSION = 8`, `importer.py` / `protocol.py`), export (`exporter.py` BEFORE `expand_enemy_skill_slot_placeholders()`), and `sync_manual_edits()` comparison (`indexer.py`) so `mimi.db` and `Enemies.txt` stay 100% in sync with zero worker prompt bloat.
2. **Rev 3 -> Rev 4 contract comments** in `config.py`, `patterns.py`, `exporter.py`, and `boss_coverage.py`.

---

## 4. Verification & Acceptance Gates

- **Smart Agent (`Tidak perlu Plan`, stop-after-coding):** Implement PR 5 on `feat/zero-token-sr-and-bossdesc-rev4` (from `origin/main` @ `8a661383`), critique/extend this plan empirically against live DBs as you go, run `py_compile` + read-only 345-table live-DB parity/preflight/formatter checks, and publish `Mimi/Reports/2026-12-25_MIMI_PR5_ZeroToken_SR_And_BossDesc_Implementation.md` to `ImaterialC/A`.
- **Chores Agent:** Author lean `tests/test_pr5_zero_token_sr_and_bossdesc.py`, run disposable live 380-table sync + staged export + `effective-map` + PowerShell `.NET` compile on ALL `config/pattern_rules.json` rules & `template_regex` patterns strictly inside `tempfile.TemporaryDirectory()`, run scoped `ruff`, full `pytest` (clean temp overlay if local `config/default_config.json` is dirty), `git diff --cached --check`, commit/push ONLY `feat/zero-token-sr-and-bossdesc-rev4`, and publish `Mimi/Reports/2026-12-25_MIMI_PR5_ZeroToken_SR_And_BossDesc_Verification.md` to `ImaterialC/A`.
- **Lead AI:** Exact-head source audit & squash-merge PR 5 into `main`.
