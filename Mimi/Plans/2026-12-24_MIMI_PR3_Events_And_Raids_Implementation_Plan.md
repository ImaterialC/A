# Leave-it-to-Mimi — PR 3 Implementation Plan (Phase 3: Events, Story Groups & Raids)

**Date:** 2026-12-24  
**Author:** Lead Project AI (Tier 1, GitHub MCP)  
**Target Repo:** `ImaterialC/Leave-it-to-Mimi` (`main` @ `077e46b762623abe8d660102a7191e68d786c208`)  
**Scope:** Phase 3 optional Kyouka `v1.0.136` tables (`67` tables: Events, Story Groups & Raids)

---

## 1. Objective & Baseline Contract

Phase 2A–2C (`PR 2`, merged to `main` @ `077e46b762623abe8d660102a7191e68d786c208`) brought `ImaterialC/Leave-it-to-Mimi` to **189 schema tables / 275 explicit contexts** (`schema_version = 3`).

PR 3 extends the schema and routing layer to **Phase 3 (67 optional tables)** from Kyouka `v1.0.136`'s 380-table `master_cdb_derived.db`, while preserving:
- Python 3.12 stdlib-only runtime.
- `SCHEMA_VERSION = "2"` and `config/default_config.json` safety defaults (`ops.pilot_verified_modes = []`, `ops.agent_jobs_dir = null`).
- PR 0.5 export routing & single-header-per-section invariants (`_assert_unique_section_headers()`, `0_MasterDB/GuildHouse_Shared.txt`).
- PR 1 Kyouka v3 provenance/PK guards and `BOSS_DESC_NEWLINE_PROTECTED_FIELDS`.
- PR 2 gameplay ownership/precedence invariants and 100% `EXPLICIT_FIELD_CONTEXTS` parity in `src/mimi/glossary/contexts.py`.

---

## 2. Phase 3 Table Scope (67 Optional Tables)

All 67 tables MUST be added to `config/extraction_schema.json` with `"required": false`.

### 2.1 Domain Buckets & Output Targets
- **Events (`0_MasterDB/Events.txt`):** Event metadata, event shops/missions/bosses, `hatsune_*`, `shiori_*`, `seven_*`, `dear_*`, and event navi/commentary tables (`sd_navi_comment` where applicable).
- **Story Groups / Titles (`0_MasterDB/StoryTitles.txt` or existing story routing):** `story_data`, `event_story_data`, `tower_story_data`, and related story group/chapter tables.
- **Raids / Special Campaigns (`0_MasterDB/Raids.txt` or domain catalog):** `legion_*`, `sre_*`, `mre_*`, `kaiser_*`, `space_*`, `sekai_*`, `acn_*`, `empress_*`, `miroku_*`, `sfc_*`.

### 2.2 Empirical Live-DB Checks Required During Implementation
Before finalizing schema entries, inspect `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` and `D:\Leave-it-to-Mimi\GlobalMasterData\20230330\redive_en_mask.db` (read-only):
1. Confirm exact PK columns for all 67 tables, including the **4 composite PKs** (e.g., `dear_chara`, `seven_contents_condition`, etc.) and `decode_literal_newline` per column.
2. Identify the ~33 tables overlapping Global MasterDB and verify any `global_column` aliases needed without re-importing excluded name fields.
3. Separate non-UI/internal/ID columns from translatable JP text columns.

---

## 3. Strict Exclusions (Anti-Leakage Guard)

Do **NOT** admit any of the following into PR 3:
- **Phase 4 Minigames & Arcade (88 tables):** e.g., `srt_action`, `bsm_mission`, `arcade_list`, `srt_panel.reading`.
- **Bytecode Drama Scripts (28 tables):** `*_drama_script`, `*_drama` (including `travel_top_event_drama`).
- **Permanent Exclusions (8 tables):** `voice_group`, `voice_group_chara`, `skip_monster_data`, `taq_kanji_list`, `taq_necessary_word`, `taq_incorrect_word`, `equipment_enhance_rate`, `unique_equipment_enhance_rate`.
- **Kyouka-Quarantined Tables (5 tables):** Not materialized in `master_cdb_derived.db`.

---

## 4. Module-Level Change Contract

1. **`config/extraction_schema.json`:** Add the 67 Phase 3 tables (`"required": false`), keeping `schema_version: 3`.
2. **`src/mimi/glossary/contexts.py`:** Maintain 100% parity between `EXPLICIT_FIELD_CONTEXTS` and schema fields (`dialogue` for spoken navi/event commentary, `unit_name` for speaker/character names such as `dear_chara.chara_name`, `ui` for titles/missions/raid labels).
3. **`src/mimi/xuat/ownership.py`:** Extend authority ranks / routing rules so event and raid speaker/mention fields never hijack playable unit names or core catalog owners and never violate `_assert_unique_section_headers()`.
4. **`src/mimi/extract/global_masterdb.py` & `src/mimi/config.py`:** Add any verified Global name exclusions, popup newline guards, or `global_column` aliases; bump `GLOBAL_QUALITY_FILTER_VERSION` (`6`) if exclusion/guard logic changes.
5. **`src/mimi/workpack/validator.py`:** Exempt non-dialogue Phase 3 `Events` tables (missions, shops, boss labels, raid titles) from dialogue line-count warnings so mixed catalogs do not emit false-positive warnings.

---

## 5. Handoff & Verification Gates

- **Tier 4 (Smart Agent, `Tidak perlu Plan`, stop-after-coding):** Branch `feat/kyouka-v3-events-raids-p3` from `origin/main` @ `077e46b762623abe8d660102a7191e68d786c208`, implement PR 3, run `py_compile` + JSON/context/live-DB parity checks, stop, and publish `Mimi/Reports/2026-12-24_MIMI_PR3_Events_And_Raids_Implementation.md` to `ImaterialC/A`.
- **Tier 3 (Chores Agent):** Author lean `tests/test_pr3_events_and_raids.py`, run disposable live 380-table sync (`extract -> materialize -> import-global -> staged export`) in `tempfile.TemporaryDirectory()`, verify 0 conflicts / 0 duplicate headers / exact Global hits across overlapping Phase 3 tables, run scoped `ruff --no-cache` (0 errors on touched/new files) + `pytest -q --tb=short --ignore=tests/archive` + `git diff --check`, push `feat/kyouka-v3-events-raids-p3`, and publish `Mimi/Reports/2026-12-24_MIMI_PR3_Events_And_Raids_Verification.md` to `ImaterialC/A`.
- **Tier 1 (Lead AI):** Audit exact-head diff and squash-merge PR 3 once Hard Gate passes.
