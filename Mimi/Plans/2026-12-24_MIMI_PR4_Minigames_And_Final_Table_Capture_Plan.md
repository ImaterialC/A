# Leave-it-to-Mimi — PR 4 Detailed Implementation Plan (Rev 2: Phase 4 Minigames, Arcade & Final 380-Table Capture)

**Date:** 2026-12-24  
**Revision:** Rev 2 (critical pre-dispatch audit & revision against `Leave-it-to-Mimi@36b48195` and `Kyouka-Asset-Explorer-Beta@2bb1661f`)  
**Author:** Lead Project AI (Tier 1, GitHub MCP)  
**Status:** Ready for Implementation (Tier 4 Smart Agent -> Tier 3 Chores Agent Verification)  
**Target Repo & Base:** `ImaterialC/Leave-it-to-Mimi` `origin/main` @ `36b481954515016faaa06975945f8a17d91459f3`  
*(Includes PR 0.5 `#26`, PR 1 `#27`, PR `#28`, PR 2 `#29`, and PR 3 `#30` — cumulative **256 tables / 361 explicit contexts**, **120 pytest passed**)*  
**Target Branch:** `feat/kyouka-v3-minigames-p4`  
**Umbrella Plan & References:**
- Umbrella Plan (Rev 2): `Mimi/Plans/2026-12-24_MIMI_380Table_And_BossDesc_Adaptation_Plan.md` (`ImaterialC/A@7cb5cac3a5c02a7255e0fe9cb23742280b25640b`)
- Owner Sign-Off: `Mimi/Reviews/2026-12-24_MIMI_380Table_And_BossDesc_Plan_Rev2_Signoff.md` (`ImaterialC/A@a6e53b4f349780e9794535bbac08f705b67e27bc`)
- PR 3 Implementation & Verification Reports: `ImaterialC/A@d4d3e62bf0cf45ac459338565566733ca252be33`, `ImaterialC/A@97fd4dfcbad768bb047e935436a033ded6f3acd0`
- Upstream Kyouka `v1.0.136` (380-table) contract: `ImaterialC/Kyouka-Asset-Explorer-Beta` `main` @ `2bb1661fd32aec85c643ddac1e0c7cc7794491d9` (`src/cdb_wave1_data.py`, `src/cdb_wave2_data.py`)

---

## 1. Objective & Final 380-Table Capture Ledger

Complete Mimi's MasterDB table capture against Kyouka `v1.0.136`'s **380 materialized tables** by adding **PR 4 (up to 90 remaining optional tables: 88 Phase 4 Minigames & Arcade + 2 verified non-bytecode title tables `nyx_drama_data` and `psy_drama`)** directly to `config/extraction_schema.json` with `"required": false` — bringing Mimi to **100% of all safe, translatable non-bytecode tables (`<= 346 / 380`)** without degrading daily workpack priority or GitHub diff ergonomics.

| Bucket | Tables | Status After PR 4 |
|---|---:|---|
| Baseline + PR 1 + PR 2 + PR 3 | **256** | Merged in `main` @ `36b48195` (51 baseline + 26 Phase 1 + 112 Phase 2A–2C + 67 Phase 3) |
| **PR 4 — Phase 4 Minigames & Arcade** | **88** | **Candidate scope** (`apg_*`, `arcade_list`, `asm_*`, `bsm_*`, `cgg_*`, `fpc_*`, `nbb_*`, `nyx_*`, `obtent_*`, `omp_*`, `pkb_*`, `psy_*`, `sjr_*`, `srt_*`, `taq_*`, and any remaining non-excluded unconfigured tables; ~17,682 JP cells, ~15,550 unique strings, ~25 Global overlap tables, 3 composite PKs + 1 string PK `srt_action`) |
| **PR 4 — Verified Non-Bytecode Drama Title Tables** | **2** | **Candidate scope** (`nyx_drama_data`: `title`/`sub_title`, 10 rows; `psy_drama`: `title`, 11 rows — verified in PR 3 as clean UI title tables, NOT bytecode scripts) |
| **Cumulative Configured in Mimi** | **<= 346** | **100% of safe translatable Kyouka `v1.0.136` tables** *(never force a non-UI/wordplay-poisoning table in just to hit 346; document any empirically rejected table)* |
| Bytecode Drama Scripts (`command_id`/`param_02`) | 26 | Permanently/intentionally held (90–95% engine command parameters; incl. `travel_top_event_drama`) |
| Permanent Exclusions | 8 | Permanently excluded (`voice_group`, `voice_group_chara`, `skip_monster_data`, `taq_kanji_list`, `taq_necessary_word`, `taq_incorrect_word`, `equipment_enhance_rate`, `unique_equipment_enhance_rate`) |
| **Total Materialized in Kyouka `v1.0.136`** | **380** | (+ 5 Kyouka-quarantined tables not materialized in `master_cdb_derived.db`) |

### Activation & Scope Discipline (Zero Overengineering)
- Add all verified PR 4 tables directly into `config/extraction_schema.json` with **`"required": false`** (no extra config toggle). When present, Mimi extracts and exports them cleanly; when absent or skipped by Kyouka savepoints, `PRESERVE_LAST_KNOWN` protects prior entries automatically.
- Keep unrelated PR 3 Global prose tweaks (e.g., `hatsune_present` `"Holiday Gift"`) **out of PR 4** to preserve clean scope isolation.

---

## 2. Critical Risks Identified in Pre-Dispatch Audit (Must Be Addressed in PR 4)

### Risk 1 — Guaranteed Breakage in Existing PR 2 & PR 3 Tests
Directly verified in `main` @ `36b48195`:
- `tests/test_pr2_gameplay_domains.py` (lines 48–49) asserts:
  - `not any(table.endswith(("_drama", "_drama_script")) for table, _ in fields)` -> breaks on `psy_drama`.
  - `not any(table.startswith(("bsm_", "arcade_")) for table, _ in fields)` -> breaks on `bsm_*` and `arcade_list`.
- `tests/test_pr3_events_and_raids.py` (lines 42–49) uses a brittle tail slice `list(schema["tables"])[-67:]`, hardcoded `len(fields) == 361`, and `forbidden = ("drama", "bsm_", "arcade_", "minigame")`.
- **Required Fix (Chores Agent / test pass):** Update those brittle PR 2/PR 3 assertions to test their actual invariants (e.g., explicit PR 3 table membership instead of `[-67:]`, `EXPLICIT_FIELD_CONTEXTS` parity without hardcoding `361`, and explicit exclusion of the 26 bytecode drama scripts + 8 permanent exclusions instead of banning `bsm_`/`arcade_`/`psy_drama`).

### Risk 2 — Output Monolith Bloat (`~15,550` Unique Strings in One `Minigames.txt`)
- Umbrella Rev 2 (Edge Case C) rejected a `~9,083`-line (`~1.6 MB`) single-file `GuildHouse.txt` because >1 MB files break GitHub web diffs and review ergonomics.
- Dumping all `~15,550` Phase 4 unique strings (`~2.5–3 MB` translated) into a single `0_MasterDB/Minigames.txt` would create an even bigger monolith — especially if `taq_*` (trivia Q&A) accounts for a massive share of those strings.
- **Required Design:** Measure live unique-string counts & estimated sizes per minigame family on `master_cdb_derived.db` first.
  - Keep the catalog layout **compact and bounded (max 2–3 files, never 15 tiny files)**:
    - If `taq_*` (or any single family) alone exceeds ~2,500–3,000 unique strings, split it into a dedicated catalog (e.g., `0_MasterDB/Minigames_Quiz.txt` for `taq_*` trivia vs `0_MasterDB/Minigames.txt` for all other minigames & `arcade_list`).
    - If total unique strings across non-quiz minigames still exceed ~4,000, evaluate at most one more clean split (e.g., `Minigames_Stories.txt` or `Minigames_Shiritori.txt`), or keep a single `Minigames.txt` if the non-quiz remainder is comfortably <2,500–3,000 lines.
    - Keep minigame sub-story title tables (`fpc_story_data`, `nyx_drama_data`, `psy_drama`, etc.) inside the Minigames catalog (matching `byway_story_detail` in `Byway.txt` and `mre_story_data` in `Raids.txt`) so `StoryTitles.txt` does not churn.
    - Register any new category name in `src/mimi/glossary/contexts.py` (`_FALLBACK_CATEGORY_CONTEXTS`).

### Risk 3 — Daily Translation Queue Hijacking (`Minigames` Sorting Ahead of Live Gameplay Modes!)
- Directly verified in `src/mimi/workpack/splitter.py` (`ORDER BY e.category, ...`) and `src/mimi/ops/auto_flow.py`: after unit-owned packs finish, non-unit catalogs sort **alphabetically by `category`**.
- Because `"Minigames"` starts with **`M`**, adding ~15,550 pending minigame/quiz strings would push `Minigames` **ahead of** `Missions`, `Music`, `Profiles`, `Quests`, `Raids`, `Skills`, `StoryTitles`, `SystemUI`, `Talent`, and `Tips` in default `auto-start` — burning Agent quota on obscure seasonal minigames and trivia before core live UI!
- **Required Fix (Lean, Zero-Config):** Place low-priority minigame categories (`Minigames`, and `Minigames_Quiz` if split) strictly **at the tail** of default non-unit workpack ordering in `src/mimi/workpack/splitter.py` (using a tiny explicit category-tier sort key, e.g., `category in _LOW_PRIORITY_CATEGORIES` = `1` vs `0` for all other categories), while still allowing explicit `--category Minigames` / `--category Minigames_Quiz` targeting at any time.

### Risk 4 — Global XUAT Poisoning & JP Wordplay Breakage Beyond `srt_panel.reading`
- `srt_panel.reading` (753 rows) is already strictly excluded, **but it is not the only wordplay/quiz hazard**.
- Smart Agent MUST empirically inspect every column of `srt_*`, `taq_*`, and all other candidate tables on live `master_cdb_derived.db` + Global `redive_en_mask.db`:
  - **`srt_*` (Shiritori):** Verify `srt_panel` columns (`reading` MUST be excluded; verify whether `panel_name`/`detail_text` or any other column contains kana-chain keys that could break Shiritori or collide globally), `srt_action.talk_text`, `srt_reward.mission_detail`, and `srt_top_talk`. Check Global EN rows for localized English-letter Shiritori hacks (like `sd_navi_comment`'s `"X"` found in PR 3).
  - **`taq_*` (Trivia / Kanji Quiz):** Verify every remaining `taq_*` table (`taq_data`, `taq_genre`, etc.) for single-character/short-word kanji/kana quiz answers or stroke-count/reading-only prompts that would poison global XUAT literal lookup. Document any column/table that must be excluded or guarded.
  - **Non-UI columns across all 90 tables:** Exclude any BGM/cue IDs, asset paths, kana sort keys, pure numeric/flag columns, or internal dev labels (consistent with `music_list.kana`, `mirage_*_bgm_*`, and `shiori_boss.wave_bgm_que_id_1`).

### Risk 5 — Authority Rank Ceiling (`< 500`) & Tier-3 Speaker Isolation
- Verified in `src/mimi/xuat/ownership.py`:
  - `_is_secondary_ref_row()` checks `_row_authority_rank(row) >= 500`.
  - PR 3 ends at **`347`** (`sfc_navi_comment: 347`).
  - Tier-3 field ranks currently end at **`554`** (`sfc_navi_comment.character_name: 554`), and Tier-3 table ranks end at **`550`** (`dear_chara: 550`).
- **Required Design:**
  - Place all primary Phase 4 tables in `_GAMEPLAY_TABLE_AUTHORITY_RANK` at **`350..449`** (strictly `> 347` and strictly `< 500`, leaving headroom and ensuring PR 0.5/1/2/3 domains always outrank Minigames on shared keys).
  - Place any Phase 4 character/speaker-name columns in Tier-3 `_FIELD_AUTHORITY_RANK` at **`>= 555`**, in `LITERAL_NAME_FIELDS`, and in `DEFAULT_GLOBAL_EXCLUDE_FIELDS` (and place any pure speaker-mention table at `>= 555` in `_GAMEPLAY_TABLE_AUTHORITY_RANK`).

### Risk 6 — String PK (`srt_action.action_name: TEXT`) & Composite PK Pipeline Verification
- Verified in `Kyouka-Asset-Explorer-Beta@d5e510d9` (`src/cdb_wave2_data.py`): `srt_action` uses `pk=('action_name',)` with text column `'talk_text'` (sample keys `'ENEMY_FIRST'`, `'INFEVER'`, `'WIN_HP'`), and Wave 2 also includes composite-PK `asm_memory_gauge` (`('trigger_score', 'gauge_id')`) plus `apg_attraction_data`, `bsm_default_machines`, `fpc_story_data`, and `srt_reward`.
- **Required Checks During Coding:**
  - Verify ALL `srt_action.action_name` values on live `master_cdb_derived.db` pass `format_record_key()` (no `None`, empty, `\r`, `\n`, and check `,`/`=` safety for `exclude_entries`).
  - Verify `ownership.py._group_sort_key()`, `extractor.py`, `splitter.py`, `global_masterdb.py`, and `exporter.py` handle string `record_group_key` cleanly with zero `int`/`str` comparison `TypeError`s or numeric assumptions.
  - Omit `record_group_column` on all composite-PK tables (matching PR 1–3).

---

## 3. Strict Exclusions & Core Safety Invariants (Non-Negotiable)

Do **NOT** admit any of the following into PR 4:
1. **26 Bytecode Drama Scripts:** All `*_drama_script` / `*_drama` tables containing bytecode command columns (`command_id`/`param_01`/`param_02`), including `travel_top_event_drama`. (Only verified non-bytecode title tables `nyx_drama_data` and `psy_drama` are admitted.)
2. **8 Permanent Exclusions:** `voice_group`, `voice_group_chara`, `skip_monster_data`, `taq_kanji_list`, `taq_necessary_word`, `taq_incorrect_word`, `equipment_enhance_rate`, `unique_equipment_enhance_rate`.
3. **5 Kyouka-Quarantined Tables:** Not materialized in `master_cdb_derived.db`.
4. **Column-Level Exclusions:** `srt_panel.reading` (753 rows), `music_list.kana`, `shiori_boss.wave_bgm_que_id_1`, plus any additional kana/BGM/asset/quiz-poisoning columns identified empirically.
5. **Core Invariants:**
   - Python 3.12 stdlib-only; `SCHEMA_VERSION = "2"`; `schema_version = 3` in `config/extraction_schema.json`.
   - `config/default_config.json` safety defaults untouched (`ops.pilot_verified_modes = []`, `ops.agent_jobs_dir = null`).
   - Preserve `BOSS_DESC_NEWLINE_PROTECTED_FIELDS`, `0_MasterDB/GuildHouse_Shared.txt`, `_assert_unique_section_headers()`, and zero mutations to live `data/mimi.db`, `C:\[Gacha]\PriconneRe-TL`, or source DBs.

---

## 4. Module-Level Engineering Contract

1. **`config/extraction_schema.json`:** Append all verified PR 4 tables (`"required": false`, `schema_version = 3`) with exact live PKs, omitted `record_group_column` on composite-PK tables, empirically verified `decode_literal_newline`, unique `table_order` per catalog, paired `field_order`/`context_columns`, and verified `global_column` aliases (if any).
2. **`src/mimi/glossary/contexts.py`:** Maintain **100% parity** in `EXPLICIT_FIELD_CONTEXTS` (`unit_name`, `dialogue`, `ui`), add standalone character/speaker-name fields to `LITERAL_NAME_FIELDS`, and ensure `_FALLBACK_CATEGORY_CONTEXTS` covers every category emitted by PR 4.
3. **`src/mimi/xuat/ownership.py`:** Add PR 4 tables to `_GAMEPLAY_TABLE_AUTHORITY_RANK` (`350..449`, `< 500`), add Tier-3 speaker ranks (`>= 555`) to `_FIELD_AUTHORITY_RANK`, confirm `_group_sort_key()` is string-PK safe, and preserve `_assert_unique_section_headers()`.
4. **`src/mimi/workpack/splitter.py`:** Demote `Minigames` (and `Minigames_Quiz` if split) to the tail of default non-unit pack ordering so ~15,550 minigame/trivia strings never starve core gameplay/event/raid workpacks, while preserving explicit `--category` filtering.
5. **`src/mimi/config.py` & `src/mimi/extract/global_masterdb.py`:** Add any verified PR 4 character-name fields to `DEFAULT_GLOBAL_EXCLUDE_FIELDS` and any multi-line popup/navi dialogue fields to `_GLOBAL_POPUP_NEWLINE_REQUIRED_FIELDS`; bump `GLOBAL_QUALITY_FILTER_VERSION = 7` if Global exclusion/popup logic changes.
6. **`src/mimi/workpack/validator.py`:** Already context-driven (`is_dialogue = occ_context == "dialogue"` from PR 3); verify no changes are needed unless an unexpected edge case appears.

---

## 5. Handoff & Verification Gates

- **Tier 4 (Smart Agent, `Tidak perlu Plan`, stop-after-coding):**
  - Branch `feat/kyouka-v3-minigames-p4` cleanly from `origin/main` @ `36b481954515016faaa06975945f8a17d91459f3`.
  - Inspect all 90 remaining candidate tables in read-only `master_cdb_derived.db` + Global DBs; apply production changes across `config/extraction_schema.json` and affected `src/mimi/` modules (leave test authoring/updates, `ruff`/`pytest`, and disposable live 380-table sync to Chores Agent).
  - Run `py -3.12 -m py_compile` on all modified Python files + read-only Python parity/invariant checks (table accounting, 100% `EXPLICIT_FIELD_CONTEXTS` parity, `srt_action` string-PK & `_group_sort_key()` check, composite PKs, authority rank bounds `< 500` vs `>= 555`, 0 exclusion leaks, unique `table_order`, and `git diff --check`).
  - Stop immediately after coding/checks and publish `Mimi/Reports/2026-12-24_MIMI_PR4_Minigames_Implementation.md` to `ImaterialC/A` with exact counts, per-family string sizes & split rationale, any omitted columns/tables, and Remaining Verification checklist.
- **Tier 3 (Chores Agent):**
  - Update brittle assertions in `tests/test_pr2_gameplay_domains.py` and `tests/test_pr3_events_and_raids.py`, and author lean `tests/test_pr4_minigames_and_final_capture.py` (346/380 accounting, context parity, exclusion guards, composite PKs + `srt_action` string-PK round-trip, ownership precedence, splitter tail-ordering for Minigames, Global guards, and `_assert_unique_section_headers()`).
  - Run disposable live 380-table sync (`extract -> materialize -> import-global -> staged export`) strictly inside `tempfile.TemporaryDirectory()` using a generated temp config that overrides **every** writable path (`workspace_db_path`, `staging_dir`, `reports_dir`, `archive_dir`, `workpack_dir`, `responses_dir`) so repo-root `out/xuat`, `reports/`, and `data/` are **never touched**.
  - Run scoped `ruff check --no-cache` on all touched/new files (0 errors), `pytest -q --tb=short --ignore=tests/archive`, and `git diff --check`.
  - Commit & push `feat/kyouka-v3-minigames-p4` and publish `Mimi/Reports/2026-12-24_MIMI_PR4_Minigames_Verification.md` to `ImaterialC/A`.
- **Tier 1 (Lead AI):** Exact-head source audit and squash-merge PR 4 into `main`.
