# Leave-it-to-Mimi — PR 4 Detailed Implementation Plan (Phase 4: Minigames, Arcade & Final 380-Table Capture)

**Date:** 2026-12-24  
**Author:** Lead Project AI (Tier 1, GitHub MCP)  
**Status:** Ready for Implementation (Tier 4 Smart Agent -> Tier 3 Chores Agent Verification)  
**Target Repo & Base:** `ImaterialC/Leave-it-to-Mimi` `origin/main` @ `36b481954515016faaa06975945f8a17d91459f3`  
*(Includes PR 0.5 `#26`, PR 1 `#27`, PR `#28`, PR 2 `#29`, and PR 3 `#30` — cumulative **256 tables / 361 explicit contexts**, **120 pytest passed**)*  
**Target Branch:** `feat/kyouka-v3-minigames-p4`  
**Umbrella Plan & References:**
- Umbrella Plan (Rev 2): `Mimi/Plans/2026-12-24_MIMI_380Table_And_BossDesc_Adaptation_Plan.md` (`ImaterialC/A@7cb5cac3a5c02a7255e0fe9cb23742280b25640b`)
- Owner Sign-Off: `Mimi/Reviews/2026-12-24_MIMI_380Table_And_BossDesc_Plan_Rev2_Signoff.md` (`ImaterialC/A@a6e53b4f349780e9794535bbac08f705b67e27bc`)
- PR 3 Implementation Report (flagged `nyx_drama_data`, `psy_drama`, `hatsune_present`): `Mimi/Reports/2026-12-24_MIMI_PR3_Events_And_Raids_Implementation.md` (`ImaterialC/A@d4d3e62bf0cf45ac459338565566733ca252be33`)
- Upstream Kyouka `v1.0.136` (380-table) contract: `ImaterialC/Kyouka-Asset-Explorer-Beta` `main` @ `2bb1661fd32aec85c643ddac1e0c7cc7794491d9`

---

## 1. Objective & Final 380-Table Capture Ledger

Complete Mimi's MasterDB table capture against Kyouka `v1.0.136`'s **380 materialized tables** by adding **PR 4 (Phase 4 Minigames & Arcade + the 2 verified non-bytecode drama title tables = `90` optional tables)** directly to `config/extraction_schema.json` with `"required": false`, bringing Mimi to **100% of all safe, translatable non-bytecode tables (`346 / 380`)**:

| Bucket | Tables | Status After PR 4 |
|---|---:|---|
| Baseline + PR 1 + PR 2 + PR 3 | **256** | Merged in `main` @ `36b48195` (51 baseline + 26 Phase 1 + 112 Phase 2A–2C + 67 Phase 3) |
| **PR 4 — Phase 4 Minigames & Arcade** | **88** | **Target in PR 4** (`asm_*`, `taq_*`, `bsm_*`, `srt_*` incl. string-PK `srt_action` & `srt_panel.detail_text`, `sjr_*`, `pkb_*`, `nbb_*`, `psy_*`, `cgg_*`, `fpc_*`, `obtent_*`, `nyx_*`, `omp_*`, `arcade_list`, sub-stories; ~17,682 JP cells, ~15,550 unique strings, ~25 Global overlap tables, 3 composite PKs + 1 string PK) |
| **PR 4 — Verified Non-Bytecode Drama Title Tables** | **2** | **Target in PR 4** (`nyx_drama_data`: `title`/`sub_title`, 10 rows; `psy_drama`: `title`, 11 rows — verified in PR 3 as clean UI title tables, NOT bytecode scripts) |
| **Cumulative Configured in Mimi** | **346** | **100% of safe translatable Kyouka `v1.0.136` tables** |
| Bytecode Drama Scripts (`command_id`/`param_02`) | 26 | Permanently/intentionally held (90–95% engine command parameters; incl. `travel_top_event_drama`) |
| Permanent Exclusions | 8 | Permanently excluded (`voice_group`, `voice_group_chara`, `skip_monster_data`, `taq_kanji_list`, `taq_necessary_word`, `taq_incorrect_word`, `equipment_enhance_rate`, `unique_equipment_enhance_rate`) |
| **Total Materialized in Kyouka `v1.0.136`** | **380** | (+ 5 Kyouka-quarantined tables not materialized in `master_cdb_derived.db`) |

### Activation Policy (Keep Lean — No Extra Config Toggle Overengineering)
- Per owner's directive (*complete capture*), add all verified PR 4 tables directly into `config/extraction_schema.json` with **`"required": false`** (identical to PR 1–3). When present in `master_cdb_derived.db`, Mimi extracts and exports them cleanly; when absent in older DBs or skipped by Kyouka savepoints, `PRESERVE_LAST_KNOWN` protects them automatically.

---

## 2. Strict Exclusions & Safety Invariants (Non-Negotiable)

Do **NOT** admit any of the following into PR 4:
1. **26 Bytecode Drama Scripts:** All `*_drama_script` / `*_drama` tables containing bytecode command columns (`command_id`/`param_01`/`param_02`), including `travel_top_event_drama`. (Only the 2 verified non-bytecode title tables `nyx_drama_data` and `psy_drama` are admitted.)
2. **8 Permanent Exclusions:** `voice_group`, `voice_group_chara`, `skip_monster_data`, `taq_kanji_list`, `taq_necessary_word`, `taq_incorrect_word`, `equipment_enhance_rate`, `unique_equipment_enhance_rate`.
3. **5 Kyouka-Quarantined Tables:** Not materialized in `master_cdb_derived.db`.
4. **Column-Level Exclusions:**
   - **`srt_panel.reading` (CRITICAL — 753 rows):** Shiritori kana reading (`リンゴ`, `アップル`). Translating breaks the Shiritori kana-chain mechanic and collides globally in XUAT. Admit `srt_panel.detail_text` (and any other verified non-reading UI column) only.
   - Retain all prior column exclusions (`music_list.kana`, `shiori_boss.wave_bgm_que_id_1`).
   - Exclude any pure asset paths, BGM/cue IDs, kana sort keys, numeric-only columns, or dev/internal labels discovered during live DB inspection (document every deliberate column exclusion in the handoff report).
5. **Core Invariants:**
   - Python 3.12 stdlib-only; `SCHEMA_VERSION = "2"`; `schema_version = 3` in `config/extraction_schema.json`.
   - `config/default_config.json` safety defaults untouched (`ops.pilot_verified_modes = []`, `ops.agent_jobs_dir = null`).
   - Preserve `BOSS_DESC_NEWLINE_PROTECTED_FIELDS`, `0_MasterDB/GuildHouse_Shared.txt`, `_assert_unique_section_headers()`, and zero mutations to live `data/mimi.db`, `C:\[Gacha]\PriconneRe-TL`, or source DBs.

---

## 3. Empirical Live-DB Inspection Checklist (Mandatory Before Finalizing Schema)

Inspect all remaining unconfigured tables in read-only `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (`v1.0.136`, `truth_version = 10071910`) and `D:\Leave-it-to-Mimi\GlobalMasterData\20230330\redive_en_mask.db` (+ `20230220\redive_jp_mask10025900_CB36.db`):

1. **Exact Remaining Table Accounting:** Confirm `380 - 256 (configured) - 26 (bytecode drama) - 8 (permanent exclusions) = 90` tables. Verify every one of the 90 tables has translatable JP UI/gameplay text; if any table turns out to be pure non-UI/internal/bytecode/0-JP, flag and exclude it with empirical proof.
2. **Primary Keys (`3` Composite PKs + `1` String PK `srt_action.action_name: TEXT`):**
   - Verify exact SQLite `PRIMARY KEY` column names & order for all 90 tables.
   - Omit `record_group_column` on composite-PK tables (consistent with PR 1–3).
   - Verify `srt_action.action_name` (`TEXT` PK) works end-to-end without integer-coercion bugs across `extractor.py`, `global_masterdb.py`, `ownership.py`, `splitter.py`, and `exporter.py`, and check whether any PK values contain `\r`, `\n`, `=`, or control characters.
3. **Newlines & Rich Text:** Empirically inspect `\n` (`\\n` literal vs raw LF) per column to set `decode_literal_newline` accurately, and check any NGUI rich-text tags against `validate_rich_tag_nesting()`.
4. **Global MasterDB Overlap (~25 Tables):**
   - Check all ~25 Global-overlapping Phase 4 tables against `redive_en_mask.db` for:
     - Any `global_column` aliases (also confirm `arcade_list.clan_chat_title` and any JP-only columns absent in Global).
     - Any standalone character/speaker name columns -> add to `LITERAL_NAME_FIELDS`, `DEFAULT_GLOBAL_EXCLUDE_FIELDS`, and Tier-3 `_FIELD_AUTHORITY_RANK`.
     - Any spoken multi-line popup/navi columns where Global strips `\n` -> classify as `"dialogue"` and add to `_GLOBAL_POPUP_NEWLINE_REQUIRED_FIELDS`.
     - Any quiz/wordplay or JP-only mechanic columns (e.g., `taq_*`, `srt_*`) where Global EN has defective placeholders, American 12h/UTC times, or JP leaks.
   - Optional hygiene note from PR 3 (`hatsune_present` 2 Christmas rows using Global `'A Holiday Gift'`): inspect whether a tiny clean fix is appropriate or better left untouched to avoid prose heuristics; document decision cleanly.

---

## 4. Module-Level Engineering Contract

1. **`config/extraction_schema.json`:**
   - Append all verified PR 4 tables (`"required": false`, `schema_version = 3`), targeting `category: "Minigames"`, `folder: "Minigames"`, `file_stem: "Minigames"` (Smart Agent may route `arcade_list` or `nyx_drama_data`/`psy_drama` under `Minigames`—or flag if a better catalog fits `arcade_list`—with strictly unique `table_order` per catalog and clean `field_order`/`context_columns`).
2. **`src/mimi/glossary/contexts.py`:**
   - Maintain **100% parity** between `EXPLICIT_FIELD_CONTEXTS` and all non-`relation_only` schema `(table, field)` pairs (`unit_name` for standalone character/speaker names, `dialogue` for spoken lines, `ui` for minigame/arcade UI, quiz, mission, and item text).
   - Add any standalone literal character/speaker name fields to `LITERAL_NAME_FIELDS`.
   - Confirm `"Minigames": "ui"` is registered in `_FALLBACK_CATEGORY_CONTEXTS`.
3. **`src/mimi/xuat/ownership.py`:**
   - Add distinct `_GAMEPLAY_TABLE_AUTHORITY_RANK` entries for all PR 4 tables placed strictly **below** PR 1–3 gameplay/event/raid ranks (e.g., `350..449`, below `Raids` `319..347` and above Tier-3 `500+`), plus Tier-3 `_FIELD_AUTHORITY_RANK` (`>= 555`) for any Phase 4 speaker/character-name fields.
   - Guarantee Phase 4 minigame tables **never hijack** `Units/`, `Profiles.txt`, `Locations.txt`, `Enemies.txt`, `Items.txt`, `Equipment.txt`, `Missions.txt`, `StoryTitles.txt`, `Events.txt`, or `Raids.txt`, and never violate `_assert_unique_section_headers()`.
   - Verify string-PK (`srt_action.action_name`) sorting in `_group_sort_key()` and export ordering is deterministic and crash-free.
4. **`src/mimi/config.py` & `src/mimi/extract/global_masterdb.py`:**
   - Add any verified Phase 4 character-name fields to `DEFAULT_GLOBAL_EXCLUDE_FIELDS` and any multi-line popup/navi dialogue fields to `_GLOBAL_POPUP_NEWLINE_REQUIRED_FIELDS`.
   - Bump `GLOBAL_QUALITY_FILTER_VERSION = 7` if exclusions or popup newline guards change so `auto_sync()` refreshes Global imports cleanly.
5. **`src/mimi/workpack/validator.py`:**
   - Already context-driven (`is_dialogue = occ_context == "dialogue"` from PR 3); verify no adjustments are needed for `Minigames` UI vs spoken dialogue fields.

---

## 5. Handoff & Verification Gates

- **Tier 4 (Smart Agent, `Tidak perlu Plan`, stop-after-coding):**
  - Branch `feat/kyouka-v3-minigames-p4` cleanly from `origin/main` @ `36b481954515016faaa06975945f8a17d91459f3`.
  - Implement PR 4 across `config/extraction_schema.json` and affected `src/mimi/` modules.
  - Run `py -3.12 -m py_compile` on all modified Python files + read-only Python parity check against `master_cdb_derived.db`, `cdb_master_provenance.json`, and `redive_en_mask.db` (verifying 346/380 table accounting, 100% `EXPLICIT_FIELD_CONTEXTS` parity, `srt_action` string PK handling, composite PKs, 0 exclusion leaks, unique `table_order` & authority ranks, and `git diff --check`).
  - Stop immediately after coding/checks and publish `Mimi/Reports/2026-12-24_MIMI_PR4_Minigames_Implementation.md` to `ImaterialC/A` with exact counts, any omitted columns/tables, and Remaining Verification checklist.
- **Tier 3 (Chores Agent):**
  - Author lean `tests/test_pr4_minigames_and_final_capture.py` (schema/context parity, 346/380 accounting, `srt_panel.reading` / 26 bytecode drama / 8 permanent exclusions guard, composite PKs + `srt_action` string PK round-trip, ownership precedence so Minigames never hijacks core/gameplay/event/raid catalogs, Global guards, and `_assert_unique_section_headers()`).
  - Run disposable live 380-table sync (`extract -> materialize -> import-global -> staged export`) strictly inside `tempfile.TemporaryDirectory()` (explicitly pointing DB, staging, and reports paths into the temp dir so gitignored `out/xuat` and `data/` are never touched).
  - Run scoped `ruff check --no-cache` on all touched/new files (0 errors), `pytest -q --tb=short --ignore=tests/archive`, and `git diff --check`.
  - Commit & push `feat/kyouka-v3-minigames-p4` and publish `Mimi/Reports/2026-12-24_MIMI_PR4_Minigames_Verification.md` to `ImaterialC/A`.
- **Tier 1 (Lead AI):** Exact-head source audit and squash-merge PR 4 into `main`.
