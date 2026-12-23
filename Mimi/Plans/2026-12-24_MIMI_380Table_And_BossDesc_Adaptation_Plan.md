# Leave-it-to-Mimi — Kyouka v1.0.136 (380-Table) & `PriconneBossDescFixup.dll` Rev 3 Adaptation Plan

**Date:** 2026-12-24  
**Status:** Draft for Owner Review (No source changes made in `Leave-it-to-Mimi`)  
**Baselines Verified Locally:**
- `ImaterialC/Leave-it-to-Mimi` `origin/main` @ `4eb752620a3c84baa13a59dd064bf4e812d77312` *(note: local checkout currently at `4d42b4b`, 1 commit behind `origin/main` — PR #24)*
- `ImaterialC/Kyouka-Asset-Explorer-Beta` `main` @ `2bb1661fd32aec85c643ddac1e0c7cc7794491d9` (`v1.0.136`, `ADAPTER_SCHEMA_VERSION = 3`, live `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` + `cdb_master_provenance.json`, `truth_version = 10071910`, `380/380` tables)
- `ImaterialC/XUAT-for-Priconne` `priconne/sandbox` @ `9bc34f339a8111babf8703d12d83ee6415f754d3` (`PriconneBossDescFixup.dll` Rev 3)
- Local Global MasterDB: `D:\Leave-it-to-Mimi\GlobalMasterData\20230330\redive_en_mask.db` + `20230220\redive_jp_mask10025900_CB36.db`
- Local `PriconneRe-TL`: `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text`

---

## 1. Goal Description

Adapt `Leave-it-to-Mimi` to consume Kyouka `v1.0.136`'s expanded **380-table** `master_cdb_derived.db` safely and incrementally, while aligning Mimi's literal enemy, boss description, Shadow name, and enemy skill exports with **`PriconneBossDescFixup.dll` Rev 3**'s synchronous two-layer literal cache lookup (`allowRegex=false`, `allowToken=false`) so boss descriptions and enemy skills work natively without `MobsRegex.txt` or `ShadowRegex.txt`.

Specifically, this plan addresses five coupled engineering problems discovered during static + live-DB inspection:

1. **Kyouka v3 Provenance & Optional-Table Removal Safeguard (P0 — Safety Blocker):**  
   In Kyouka `v1.0.136` (`ADAPTER_SCHEMA_VERSION = 3`), all 329 Wave 1/2 tables **plus 11 baseline tables** (`enemy_comment_override`, `item_data`, `equipment_data`, `unique_equipment_data`, `room_item`, `room_item_detail`, `emblem_data`, `tips`, `quest_data`, `quest_area_data`, `daily_mission_data`) are `optional=True` and may be skipped via per-projection savepoints on future anchor drift, recorded in `cdb_master_provenance.json` (`optional_missing_tables`, `optional_table_issues`). Today, `extractor.py` unconditionally marks all entries from any absent table as `presence_status = 'REMOVED'`, which causes `exporter.py` to drop translated lines and prune `0_MasterDB/<Category>.txt` files.
2. **Schema Scaling, Composite/String PKs, and Context Governance:**  
   Expanding beyond 51 tables introduces **16 new composite-PK tables** (18 total) and **1 string-PK table** (`srt_action.action_name: TEXT`), plus requires scaling `config/extraction_schema.json` and `src/mimi/glossary/contexts.py` (`EXPLICIT_FIELD_CONTEXTS`) without breaking existing single-unit routing or introducing non-UI noise.
3. **Global MasterDB Column Aliasing (`name_jp -> name`, etc.):**  
   Live-DB comparison against `redive_en_mask.db` revealed schema name divergences where Kyouka's derived DB uses different column names than Global MasterDB:
   - `enemy_parameter.name_jp` (25,625 rows; **5,540 PK hits** in Global `enemy_parameter.name`)
   - `actual_unit_background.unit_name_jp` (342 rows vs Global `unit_name`)
   - `ailment_data.unknown_3` (67 rows vs Global `ailment_name`)
   Without explicit `global_column` aliasing in `extraction_schema.json` + `global_masterdb.py`, Mimi would miss thousands of free canonical Global translations.
4. **Phased, Evidence-Based Table Triage (Not Blind 380-Table Ingestion):**  
   Empirical sampling of all 329 new tables proved that **36 tables should NOT be blindly ingested**: 6 are non-UI/dev comments or Japanese kanji-quiz internals (`voice_group`, `voice_group_chara`, `skip_monster_data`, `taq_kanji_list`, `taq_necessary_word`, `taq_incorrect_word`), 2 duplicate existing tables (`equipment_enhance_rate`, `unique_equipment_enhance_rate`), and 28 are bytecode `*_drama_script` tables where ~90–95% of rows are numeric IDs/asset keys.
5. **`PriconneBossDescFixup.dll` Rev 3 Literal Export Alignment (Critical `{0}` Discovery):**  
   Live inspection of `skill_data` + `unit_skill_data` revealed a **silent runtime trap**: modern multi-plate bosses (e.g., `unit_id=301101` Mad Bear, `3166`, `3264`, etc.) store their base description in `unit_enemy_data.comment` (or `enemy_comment_override.comment`) and their skill plates in enemy-owned `skill_data.description` — and **38 enemy `skill_data.description` rows contain runtime format placeholder `【スキル{0}】`** (`main_skill_1..4`).  
   Because `PriconneBossDescFixup.dll` queries XUAT with `allowRegex=false, allowToken=false` and `TemplateAllNumberAway=False`, an unexpanded literal `【スキル{0}】` will **never match** runtime `【スキル１】`..`【スキル４】`, causing **Layer 2's strict all-or-nothing lookup to abort and leave the entire boss panel in Japanese**. In addition, enemy `skill_data` currently routes to `Z_Shared.txt` instead of `Enemies.txt`, and **358 of 378 unique Shadow enemy names** (`<UnitJP>のシャドウ`) can be deterministically materialized from Glossary v4 to retire `ShadowRegex.txt` Rule 1 with zero LLM cost.

---

## 2. Critical Opinions, Recommendations & Alternative Approaches

> [!IMPORTANT]
> **Opinion 1 — Do NOT ingest all 329 new tables in one shot (and permanently exclude non-UI/quiz/duplicate tables).**
> Adding 329 tables indiscriminately would inject ~43,000 unique JP strings (plus ~45,000 junk quarantine rows from bytecode drama scripts) into Mimi's backlog at once, polluting workpacks and risking global XUAT collisions (e.g., `taq_kanji_list` single kanji or `srt_panel.reading` kana). Instead, **ship Phase 0 (Engine & Safeguards) + Phase 1 (Enemies/Bosses/Combat: 26 tables, only ~2,303 unique strings across 36,970 rows) first**, then roll out Phases 2A–2C and Phase 3 as clean, independently verifiable PRs while keeping Phase 4 minigames opt-in and bytecode drama scripts deferred.

> [!IMPORTANT]
> **Opinion 2 — Treat Kyouka provenance-skipped optional tables as `PRESERVE_LAST_KNOWN`, NOT `REMOVED`.**
> **Alternative A (Strict Fail-Closed):** Abort the entire `extract_derived_db()` run whenever `optional_missing_tables` or `optional_table_issues` is non-empty for any Mimi-configured table.  
> **Alternative B (Recommended — Table-Scoped Preservation):** Validate provenance integrity strictly (hash + contract + `adapter_schema_version`), fail closed on *required* tables or *provenance corruption/mismatch*, and for *optional* tables explicitly listed in `optional_missing_tables` or `optional_table_issues`:
> 1. Do **not** mark prior `ACTIVE` entries from that table as `REMOVED` — preserve their existing `ACTIVE` rows and translations intact so `0_MasterDB/*.txt` never suffers silent data loss.
> 2. Record `skipped_optional_tables` in `snapshots.provenance_json` and `ExtractResult.warnings`, surface a prominent warning in CLI / `auto_sync` / dashboard, and block `auto_start` from dispatching brand-new packs for a skipped table.
> 3. If a table is absent from the DB *without* being accounted for in `optional_missing_tables` / `optional_table_issues` (unexpected schema drift on a non-legacy provenance), emit a hard `SchemaDriftError` (or explicit escape hatch for synthetic unit tests).  
> **Why B beats A:** Kyouka v1.0.136 specifically introduced savepoint isolation so a single CDB table edit (like the `10071910` `seven_navi_comment` edit) doesn't brick the entire pipeline. Alternative A would undo that resilience; Alternative B preserves resilience *without* allowing silent translation deletion.

> [!WARNING]
> **Opinion 3 — Clean up the dead interim F-01 guard (`guard_ordinary_extract_against_extended_skill_db`) and align `skill/provenance.py` for v3.**
> In `src/mimi/skill/provenance.py`, `assert_no_extended_skill_columns` / `guard_ordinary_extract_against_extended_skill_db` is a leftover Slice 1A guard that is no longer called by `cli.py` or `auto_flow.py` (only imported & caught in `cli.py:54,1260`). Meanwhile `validate_skill_derived_db()` records `adapter_schema_version` as an unchecked `int | None` and ignores `optional_table_issues` (even if `unit_skill_data_rf` failed via savepoint). We should:
> - Enforce `adapter_schema_version in (2, 3)` (preferring `>= 2` with explicit `v3` support) and surface `optional_table_issues` in `SkillDbProvenance` (still failing closed if `unit_skill_data_rf` is missing/errored, since M-SKILL-01 requires RF completeness).
> - Remove or deprecate the dead `ExtendedSkillDbExtractGuardError` path (confirming whether any legacy test still imports it) so the codebase has one clear provenance authority.

> [!TIP]
> **Opinion 4 — `PriconneBossDescFixup.dll` Rev 3 alignment should rely on Layer 2 plate literals + `{0}` slot expansion FIRST, rather than trying to synthesize combinatorial multi-plate Layer 1 blocks.**
> **Alternative A (Synthesize whole-block Layer 1 entries):** Attempt to reconstruct the game's exact `List<string>` plate assembly order (comment + UB + main skills + mode transitions) from MasterDB and export giant pre-joined multi-plate strings. *Criticism:* Fragile! Assembly order varies by boss archetype (MODE1/2/3, summoned creatures, overrides, hidden passive slots) and we do not have live Observe traces for every archetype yet.  
> **Alternative B (Recommended — Exact Per-Plate Literals + Slot-Expanded `{0}` + Whole-Comment Literals):**
> - Every `unit_enemy_data.comment` (1,724 unique) and `enemy_comment_override.comment` (140 unique) is exported as a whole-block literal with `\n` / `\n\n` preserved (NEVER in `newline_strip`), matching both single-plate Layer 1 and Plate-0 Layer 2.
> - Every enemy-owned `skill_data.description` (including the 38 `【スキル{0}】` rows) is routed to `0_MasterDB/Enemies.txt` (unless shared with a playable unit -> `Z_Shared.txt`) and **deterministically expanded at export time** for each observed `unit_skill_data` slot (`main_skill_k` -> full-width `１`..`４` on JP LHS, ASCII `1`..`4` on EN RHS). Workers still translate only **1** `{0}` template row in `mimi.db`.
> - **Shadow names:** Deterministically materialize `<UnitJP>のシャドウ` -> `<DisplayEN>'s Shadow` (358/378 unique Shadow names; optionally 370/378 with `(モード1)` -> `(Mode 1)`) from Glossary v4 `resolved_units` as literals in `0_MasterDB/Enemies.txt`, replacing `ShadowRegex.txt` Rule 1 with zero LLM spend.
> - **Gated Regex Retirement:** Do NOT delete `MobsRegex.txt` or `ShadowRegex.txt` inside this Mimi PR; instead, add a read-only `mimi audit-boss-coverage` diagnostic command that measures exact literal coverage against `unit_enemy_data`, `enemy_comment_override`, enemy `skill_data`, Shadow names, and `Enemy/BossDesc.txt` conflicts (such as the 17 monster-name conflicts cited in BossDescFixup Rev 3) so retirement is strictly evidence-gated after live Observe client traces.

> [!NOTE]
> **Opinion 5 — Re-evaluate `enemy_m_parts.name` carefully before exporting it blindly.**
> Live inspection showed `enemy_m_parts.name` contains 1,267 rows (374 unique), e.g., `401021505: 'ツインピッグス 1段階目'`, `925012101: '1月深淵討伐戦ゴブリンライダー'`, `105810301: 'ティタノタートル メインクエストEX'`. Global MasterDB *did* translate 42 of them (`'Twin Pigs (Stage 1)'`), meaning they can appear in multi-target boss/Clan Battle UI, **not** as body-part labels (actual body-part names live in `enemy_parameter.name_jp` via `child_enemy_parameter_1..5`). Include `enemy_m_parts.name` in Phase 1 (`Enemies`, `ui` context rather than strict `unit_name` because of suffixes like `1段階目` / `4部HELL-2`), and **do not** add it to playable `LITERAL_NAME_FIELDS`.

---

## 3. User Review Required & Open Questions

> [!IMPORTANT]
> Please review and confirm the following design decisions before implementation begins:

1. **Q1 — `【スキル{0}】` Digit Width Expansion (Until Live Observe Trace):**  
   `PriconneRe-TL` (`BossDesc.txt` & `MobsRegex.txt`) exclusively shows full-width numerals (`【スキル１】`..`【スキル５】`). Should Mimi's export-time `{0}` expansion emit **full-width `１..４` only** (recommended, cleaner `Enemies.txt`), or emit **both full-width `１..４` and ASCII `1..4`** until a live `PriconneBossDescFixup` Observe trace confirms whether any boss uses ASCII digits?
2. **Q2 — Enemy-Only `skill_data` Routing (`Enemies.txt` vs `Z_Shared.txt`):**  
   Currently all enemy-only `skill_data` rows (55 descriptions, 32 names) route to `0_MasterDB/Z_Shared.txt` because `relations.py` ignores `unit_enemy_data` owners. Do you approve routing enemy-only `skill_data` entries (and `hatsune_boss_extra_effect`, `seven_boss_extra_effect`, `environment_skill_detail`, `labyrinth_skill_action_replace`) into **`0_MasterDB/Enemies.txt`** (keeping all boss-panel literals co-located)?
3. **Q3 — Deterministic Shadow Name Materialization (`<UnitJP>のシャドウ`):**  
   358 of 378 unique Shadow enemy names match `<unit_data.unit_name>のシャドウ` exactly (+12 with `(モード1)`). Should we add `materialize_v4_shadow_names()` alongside `materialize_v4_unit_names()` to auto-materialize `<DisplayEN>'s Shadow` as `REVIEWED` (same deterministic origin & safeguard model as playable names), or leave them for Global MasterDB + AI workpacks?
4. **Q4 — Scope of Initial PR(s):**  
   Do you prefer:
   - **Option A (Recommended — Multi-PR Phased Rollout):**  
     - **PR 1:** Phase 0 (v3 Provenance & Optional-Table Preservation + Composite/String PK hardening + Global Column Aliasing + Context/Schema Registry) + Phase 1 (Enemies/Bosses/Combat 26 tables + `PriconneBossDescFixup` Rev 3 export alignment + `audit-boss-coverage`).  
     - **PR 2:** Phase 2A–2C (Endgame modes: Dawn Labyrinth, Invasion, Mirage/Dimension, Zodiac, Hunt, Dungeon, Clan Battle, Stadium/Colosseum, Missions/BattlePass, Gacha/Shop/Core UI).  
     - **PR 3 (Later):** Phase 3 (Events/Stories/Raids) & optional Phase 4 (Minigames/Arcade).
   - **Option B (Single PR):** Phase 0 + Phase 1 + Phase 2 together.
5. **Q5 — Unprovenanced / Legacy DB Extraction Policy:**  
   When `cdb_master_provenance.json` is *absent* next to `derived_db_path` (e.g., synthetic test fixtures or legacy snapshots), should `extract_derived_db()` default to permissive fallback with a warning while strictly enforcing provenance hash + optional-skip preservation whenever `cdb_master_provenance.json` **is** present?
6. **Q6 — Local `Leave-it-to-Mimi` Checkout Baseline:**  
   Local `d:\Leave-it-to-Mimi` is currently on `4d42b4b` while `origin/main` is at `4eb75262` (PR #24). Implementation will branch cleanly from `4eb75262` (`origin/main`).

---

## 4. Empirical Audit of All 380 Tables (Live Kyouka `v1.0.136` Snapshot)

Verified read-only against `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (`truth_version = 10071910`, `ADAPTER_SCHEMA_VERSION = 3`, `optional_missing_tables = []`, `optional_table_issues = {}`):

- **Existing Mimi Baseline (`config/extraction_schema.json`):** `51 / 51` tables present in DB (48 text-extractable + 3 `relation_only`: `unit_skill_data`, `unit_skill_data_rf`, `still`).
- **New Materialized Tables in Kyouka `v1.0.136`:** `329` tables — **all 329 contain JP text** (`0` zero-JP tables), including **16 composite-PK tables** and **1 string-PK table** (`srt_action.action_name: TEXT`).
- **Global MasterDB (`redive_en_mask.db`) Overlap:** `120 / 329` new tables exist in Global MasterDB.

### 4.1 Complete Domain Triage & Phasing Matrix

| Phase | Domain Bucket | Tables | JP Cells | Unique Strings (per-col sum) | Global DB Tables | Composite / Str PKs | Disposition |
|---|---|---:|---:|---:|---:|---:|---|
| **P1** | **Enemies, Bosses & Combat** | **26** | **36,970** | **2,303** | **5** | 1 / 0 | **Ship First** (with Phase 0 + BossDescFixup alignment) |
| **P2A** | **Endgame Live Modes** (Dawn Labyrinth, Invasion, Mirage/Dimension, Zodiac, Hunt, Dome, Trial, Byway) | **37** | **6,687** | **1,690** | 0 | 3 / 0 | **Ship Next** (highest JP-only live gameplay ROI) |
| **P2B** | **Dungeon, Clan Battle, Colosseum/Stadium, Travel, Training/6★** | **12** | **785** | **248** | **6** | 1 / 0 | **Ship Next** (tiny backlog, 50% Global overlap) |
| **P2C** | **Core Systems, Missions, BattlePass, Gacha, Shop, Profile, Music, Notifs** | **63** | **26,210** | **12,011** | **40** | 4 / 0 | **Ship Next** (split 2C-1 Core/Missions/Gacha & 2C-2 Album/Music/Notifs; high Global yield) |
| **P3** | **Events, Story Groups & Raids** (Hatsune, Shiori, Seven, Dear, Tower, Legion, SRE/MRE, Kaiser, Space, Sekai, ACN, Empress, Miroku) | **67** | **21,656** | **6,661** | **33** | 4 / 0 | **Later PR** (event archive & seasonal raid catalog) |
| **P4** | **Minigames & Arcade** (ASM, TAQ, BSM, SRT incl. `srt_action`, SJR, PKB, NBB, PSY, CGG, FPC, OBTENT, NYX, OMP, sub-stories) | **88** | **17,682** | **15,550** | **25** | 3 / 1 | **Opt-In / Deferred** (low urgency, high unique count; exclude `srt_panel.reading`) |
| **DEFER** | **Bytecode Drama Scripts** (`*_drama_script`, `*_drama`) | **28** | **3,656** | **3,615** | 6 | 0 / 0 | **Hold** (90–95% non-JP command params; needs predicate filter before ingestion) |
| **EXCL** | **Duplicate Enhance Tables** (`equipment_enhance_rate`, `unique_equipment_enhance_rate`) | **2** | **1,818** | **1,082** | 2 | 0 / 0 | **Exclude** (duplicates `equipment_data` / `unique_equipment_data` + weapon-type metadata) |
| **EXCL** | **Non-UI Dev Comments & Kanji Quiz Internals** (`voice_group`, `voice_group_chara`, `skip_monster_data`, `taq_kanji_list`, `taq_necessary_word`, `taq_incorrect_word`) | **6** | **9,258** | **3,922** | 3 | 0 / 0 | **Exclude** (dev labels, internal quest tags, single-kanji quiz keys that would poison XUAT) |
| | **Total New Tables** | **329** | **124,722** | **47,082** | **120** | **16 / 1** | **+ 51 Baseline = 380 Tables** |

### 4.2 Column-Level Exclusions Inside Admitted Tables
- `music_list.kana` (523 rows): hiragana sort key (`ろすとぷりんせす`), never shown as translatable UI. Admit `music_list.list_name` only.
- `srt_panel.reading` (Phase 4, 753 rows): Shiritori kana reading (`リンゴ`, `アップル`); translating breaks the kana-chain mechanic and collides globally. Admit `srt_panel.detail_text` only.
- `unit_profile_display_override` (`unknown_3`, `unknown_4`): hold for Phase 2C-2 manual spot-check so unnamed Kyouka columns are verified before exposing to workers.

### 4.3 Global MasterDB Column-Aliasing Findings (Verified Against `redive_en_mask.db`)
| Derived DB Table | Derived Column | Global MasterDB Column | Derived Rows | Global PK Hits | Notes |
|---|---|---|---:|---:|---|
| `enemy_parameter` | `name_jp` | `name` | 25,625 | **5,540 (21.6%)** | Kyouka Wave 2 stores `name_jp` only; high free EN yield + shared-key propagation |
| `actual_unit_background` | `unit_name_jp` | `unit_name` | 342 | Present | Real-world character names; keep excluded from Global import under Glossary v4 name rules |
| `ailment_data` | `unknown_3` | `ailment_name` | 67 | Present | Status effect names (`スロウ`, `ヘイスト`, `麻痺`); Glossary v4 swap applies |
| `gacha_data` | `pick_up_chara_text`, `tab_name` | *(absent in 2023 Global)* | 827 / 80 | 0 | Other 4 cols (`gacha_name`, `description`, `description_2`, `description_sp`) match Global directly |
| `arcade_list` | `clan_chat_title` | *(absent in 2023 Global)* | 4 | 0 | `title`, `description` match Global directly |
| `room_item_get_announcement` | `room_announcement_name` | *(absent in 2023 Global)* | 1 | 0 | JP-only column |

---

## 5. Architecture & Dataflow Overview

```mermaid
flowchart TD
    CDB["master_cdb_derived.db (380 tables, v3)"] --> PROV["readonly.py: inspect_kyouka_provenance()"]
    SIDECAR["cdb_master_provenance.json (v3)"] --> PROV
    PROV -->|"Hash/Contract mismatch or Required missing"| FAIL["Fail-Closed (SchemaDriftError / ProvenanceError)"]
    PROV -->|"Valid; optional_missing / optional_table_issues"| EXT["extractor.py: extract_derived_db()"]
    EXT -->|"Present tables"| UPSERT["Upsert ACTIVE entries + links (Composite & Str PK safe)"]
    EXT -->|"Provenance-skipped optional tables"| PRESERVE["Preserve prior ACTIVE entries (DO NOT mark REMOVED)"]
    EXT -->|"Unaccounted missing rows in present tables"| REMOVE["Mark truly absent rows REMOVED"]
    UPSERT --> REL["relations.py: Playable + Enemy Skill Slot Graph"]
    REL --> GM["global_masterdb.py: Column-Aliased Global Import (name_jp -> name)"]
    REL --> MAT["materialize.py: v4 Unit Names + Deterministic Shadow Names"]
    UPSERT --> OWN["ownership.py: Route Enemy Skills -> Enemies.txt"]
    OWN --> EXP["exporter.py: Expand Enemy Skill {0} -> １..４ Literals"]
    EXP --> OUT["0_MasterDB/Enemies.txt (+ Domain Catalogs)"]
    OUT --> FIXUP["PriconneBossDescFixup.dll Rev 3 (Layer 1 & Layer 2, allowRegex=false)"]
```

---

## 6. Proposed Changes (By Component & Phase)

---

### Phase 0 — Core Engine Hardening (Kyouka v3 Provenance, Optional-Skip Preservation, Composite/String PKs, Global Aliasing)

#### [MODIFY] `src/mimi/extract/readonly.py`
- Add a structured `KyoukaProvenanceReport` dataclass and `inspect_kyouka_provenance(db_path: Path, *, actual_sha256: str | None = None) -> KyoukaProvenanceReport` built on `load_full_kyouka_provenance()`:
  - Parses and validates `adapter_schema_version` (supporting `2` and `3`), `adapter_contract_sha256`, `derived_db_sha256`, `truth_version`, `application_version`, `table_count`, `resolved_tables`, `optional_missing_tables`, `optional_table_issues`, and `warnings`.
  - Computes `hash_verified: bool`, `skipped_optional_tables: dict[str, dict[str, str]]` (unifying `optional_missing_tables` and `optional_table_issues` with stage & reason), and `is_partial: bool` (`bool(skipped_optional_tables)`).
  - Fails closed (`DatabaseSafetyError`) if `cdb_master_provenance.json` exists and is corrupt/unreadable or its `derived_db_sha256` disagrees with the on-disk DB SHA-256.
- Enrich `load_kyouka_provenance()` summary to include `adapter_schema_version`, `adapter_contract_sha256`, `optional_missing_tables`, `optional_table_issues`, and `partial_build`.

#### [MODIFY] `src/mimi/extract/extractor.py`
- **Provenance validation & optional-table preservation:**
  - Call `inspect_kyouka_provenance(derived_db_path, actual_sha256=db_sha)` at the start of `extract_derived_db()`.
  - Partition absent schema tables into:
    1. `required=True` -> raise `SchemaDriftError` (always fail closed).
    2. `required=False` AND present in `prov.skipped_optional_tables` -> add to `preserved_optional_tables: set[str]`, emit explicit warning (`"Preserved prior ACTIVE entries for Kyouka-skipped optional table '<tbl>' (stage=..., reason=...)"`).
    3. `required=False` AND absent from the DB contract (e.g., running Mimi against an older 51-table DB with an expanded schema) -> preserve prior entries and warn clearly (`"Optional table absent from derived DB: <tbl> (prior entries preserved)"`).
  - **CRITICAL SAFEGUARD CHANGE to the `REMOVED` update:**
    ```python
    # Only mark prior ACTIVE entries as REMOVED if their source_table was actually
    # processed (or explicitly retired from extraction_schema.json). Never mass-remove
    # entries from an optional table that Kyouka skipped via savepoint isolation or
    # that is absent in an older adapter build.
    preserved_tables = set(absent_optional_tables)
    removed_ids = [
        (eid,)
        for eid, (src_tbl, _sha, status) in prior_map.items()
        if eid not in seen_ids
        and status == "ACTIVE"
        and src_tbl not in preserved_tables
    ]
    ```
  - Record `skipped_optional_tables` and `preserved_optional_tables` in `snapshot_provenance["kyouka_optional_guard"]` and add `preserved_optional_tables: list[str]` to `ExtractResult`.
- **Composite & String PK extraction hardening:**
  - Preserve declared canonical `pk_columns` order in `ORDER BY` and `format_record_key()`.
  - Guard against `None` PK values or PK values containing `\r`/`\n`.
  - Ensure string PKs (`srt_action.action_name`) never assume integer coercion in `extractor.py`, `ownership.py`, `splitter.py`, or `global_masterdb.py`.
- **Schema v3 support (`global_column`, explicit `context`):**
  - Bump `config/extraction_schema.json` `schema_version` to `3` (backward-compatible reader for `2` and `3`).

#### [MODIFY] `src/mimi/skill/provenance.py` & `src/mimi/cli.py`
- Update `SkillDbProvenance` to record `optional_missing_tables`, `optional_table_issues`, and `partial_build`.
- In `validate_skill_derived_db()`:
  - Explicitly accept `adapter_schema_version in (2, 3)` (warn if `> 3`, fail if `< 2`).
  - Include Kyouka `optional_table_issues["unit_skill_data_rf"]` stage/reason when `unit_skill_data_rf` fails the RF-completeness gate.
  - Surface unrelated `optional_table_issues` as informational warnings without blocking `mimi skill`.
- Clean up the unused interim F-01 guard (`guard_ordinary_extract_against_extended_skill_db` / `assert_no_extended_skill_columns`).

#### [MODIFY] `src/mimi/extract/global_masterdb.py`
- **Column Aliasing Support (`global_column`):**
  - In `_load_source_table_map()`, resolve each schema field `fname` against `src_col = fname if fname in cols else str(fspec.get("global_column") or fname)` when querying both Global EN (`en_conn`) and Archive JP (`ajp_conn`), storing values under the canonical derived field key `fname`.
  - Bump `GLOBAL_QUALITY_FILTER_VERSION` to `4` (or include resolved alias map in `compute_global_import_fingerprint()`) so `auto_sync()` refreshes Global imports once new tables & aliases land.
- **Exclusion policy:**
  - Allow `enemy_parameter.name_jp`, `tower_enemy_parameter.name`, `enemy_m_parts.name`, and `ailment_data.unknown_3` (with Glossary v4 avoid-swap applied automatically).
  - Add `actual_unit_background.unit_name_jp` and `unlock_unit_condition.unit_name` to `DEFAULT_GLOBAL_EXCLUDE_FIELDS` (real-world character names governed by Glossary v4).

#### [MODIFY] `src/mimi/glossary/contexts.py`
- Keep `EXPLICIT_FIELD_CONTEXTS` synchronized with 100% of non-`relation_only` `(table, field)` pairs in `config/extraction_schema.json` (or support explicit per-field `"context"` in `extraction_schema.json` validated against `ALLOWED_CONTEXTS` with a strict pytest coverage gate).
- Add `_FALLBACK_CATEGORY_CONTEXTS` entries for new categories (`DawnLabyrinth`, `ClanBattle`, `Dungeon`, `Colosseum`, `Dimension`, `BattlePass`, `Gacha`, `Guild`, `SystemUI`, `Music`, `Profile`, `Minigames`).
- Keep `LITERAL_NAME_FIELDS` strictly restricted to standalone playable/character name fields.

---

### Phase 1 — Enemies, Bosses, Combat & `PriconneBossDescFixup.dll` Rev 3 Export Alignment

#### 6.1 Enemy Skill Graph & `{0}` Slot Resolution

#### [MODIFY] `src/mimi/extract/relations.py`
- Extend `RelationGraph` with enemy skill ownership tracking (strictly separate from playable `skill_owners` so `Units/*.txt` consolidation is unchanged):
  ```python
  enemy_skill_owners: dict[int, set[int]] = field(default_factory=lambda: defaultdict(set))
  enemy_skill_slots: dict[int, list[str]] = field(default_factory=lambda: defaultdict(list))
  ```
- During `_ingest_unit_skill_table()`: ingest `uid in graph.enemy_unit_ids` (not in `playable_unit_ids`) into `enemy_skill_owners` and `enemy_skill_slots`.
- In `extractor.py`: attach `ctx["enemy_skill_slots"]`, `ctx["enemy_unit_ids"]` (capped preview), and `ctx["is_enemy_only_skill"] = True` for enemy-only `skill_data` rows.

#### [MODIFY] `src/mimi/xuat/ownership.py`
- Route `skill_data` literal keys whose occurrences are exclusively `is_enemy_only_skill == True` to **`0_MasterDB/Enemies.txt`** (`category="Enemies"`) instead of `0_MasterDB/Z_Shared.txt`.
- Keep playable-shared skills (e.g., Shadow clones sharing playable skill descriptions) in `Z_Shared.txt`.

#### [MODIFY] `src/mimi/xuat/exporter.py`
- **Deterministic Export-Time `{0}` Slot Expansion for Enemy `skill_data.description` (`PriconneBossDescFixup` Rev 3 Compatibility):**
  - For any literal `RoutedItem` where `source_table == "skill_data"`, `field_path == "description"`, `"{0}" in export_jp`, and `"{0}" in export_en`, with observed `main_skill_<N>` / `sp_skill_<N>` slots in `enemy_skill_slots`:
    - Expand `{0}` for each observed slot index `N`:
      - JP LHS: `{0}` -> full-width digit `１..４` (and optionally ASCII `1..4` per Q1).
      - EN RHS: `{0}` -> ASCII digit `1..4`.
    - Validate every expanded line through `escape_xuat_field`, `seen_literal_shas`, `_check_output_guards()`, and codec round-trip checks.
    - Omit the unreachable raw `{0}` template line once expanded; warn and retain raw `{0}` only if no slot index is found in `unit_skill_data`.
  - **Newline Safety Invariant:** Assert `unit_enemy_data.comment`, `enemy_comment_override.comment`, and `skill_data.description` are never in `newline_strip.lhs_fields` or `newline_strip.rhs_fields`.

#### 6.2 Deterministic Shadow Enemy Name Materialization (`ShadowRegex.txt` Replacement)

#### [MODIFY] `src/mimi/workpack/materialize.py`
- Add `materialize_v4_shadow_names(store: WorkspaceStore, *, snapshot_id: int)` (if Q3 approved):
  - Matches active enemy-name rows whose `decoded_jp` equals `<avatar_jp>のシャドウ` (or `<avatar_jp>のシャドウ(モード1)`) where `avatar_jp` uniquely resolves in Glossary v4 `resolved_units` with no `display_issue`.
  - Materializes `f"{disp}'s Shadow"` (and `f"{disp}'s Shadow (Mode 1)"`) with `status = 'REVIEWED'`, `origin = 'glossary_v4_shadow_deterministic'`, respecting protected `APPROVED`/human rows.
  - Deterministically covers **358–370 of 378 unique Shadow enemy names** with zero LLM cost.

#### 6.3 Phase 1 Table Additions (`config/extraction_schema.json`)

Add the **26 Phase 1 Enemies / Bosses / Combat tables** (all `required: false`):

| Table | PK | Fields | `decode_literal_newline` | Category / File Stem | Glossary Context | Global Alias / Notes |
|---|---|---|---|---|---|---|
| `enemy_parameter` | `["enemy_id"]` | `name_jp` | `false` | `Enemies` | `unit_name` | `global_column: "name"` (5,540 Global PK hits) |
| `enemy_m_parts` | `["enemy_id"]` | `name` | `false` | `Enemies` | `ui` | Multi-target boss stage/instance labels (42 Global hits) |
| `enemy_tag_setting` | `["tag_id"]` | `name` | `false` | `Enemies` | `ui` | Enemy trait tags (`物理`, `魔法`, `アタッカー`) |
| `tower_enemy_parameter` | `["enemy_id"]` | `name` | `false` | `Enemies` | `unit_name` | 4,717 rows / 190 uniq (2,211 Global PK hits) |
| `seven_enemy_parameter` | `["enemy_id"]` | `name` | `false` | `Enemies` | `unit_name` | 685 rows / 127 uniq |
| `labyrinth_enemy_parameter` | `["enemy_id"]` | `name` | `false` | `Enemies` | `unit_name` | 2,385 rows / 133 uniq |
| `invasion_enemy_parameter` | `["enemy_id"]` | `name` | `false` | `Enemies` | `unit_name` | 293 rows / 27 uniq |
| `hunt_enemy_parameter` | `["enemy_id"]` | `name` | `false` | `Enemies` | `unit_name` | 264 rows / 122 uniq |
| `zodiac_enemy_parameter` | `["enemy_id"]` | `name` | `false` | `Enemies` | `unit_name` | 108 rows / 62 uniq |
| `mirage_enemy_parameter` | `["enemy_id"]` | `name` | `false` | `Enemies` | `unit_name` | 119 rows / 25 uniq |
| `sre_enemy_parameter` | `["enemy_id"]` | `name` | `false` | `Enemies` | `unit_name` | 139 rows / 61 uniq |
| `mre_enemy_parameter` | `["enemy_id"]` | `name` | `false` | `Enemies` | `unit_name` | 12 rows / 3 uniq |
| `acn_enemy_parameter` | `["enemy_id"]` | `name` | `false` | `Enemies` | `unit_name` | 13 rows / 11 uniq |
| `empress_enemy_parameter` | `["enemy_id"]` | `name` | `false` | `Enemies` | `unit_name` | 2 rows / 1 uniq |
| `sekai_enemy_parameter` | `["sekai_enemy_id"]` | `name` | `false` | `Enemies` | `unit_name` | 6 rows / 3 uniq |
| `secret_dungeon_enemy_info` | `["floor_num", "dungeon_area_id"]` | `enemy_name` | `false` | `Enemies` | `unit_name` | Composite PK; 85 rows / 41 uniq |
| `hatsune_boss_extra_effect` | `["id"]` | `detail` | `true` | `Enemies` | `ui` | 389 rows / 39 uniq (literal `\n`) |
| `seven_boss_extra_effect` | `["id"]` | `detail` | `true` | `Enemies` | `ui` | 486 rows / 19 uniq (literal `\n`) |
| `environment_skill_detail` | `["id"]` | `name`, `description` | `false`, `true` | `Enemies` | `ui` | 14 rows / 13 + 14 uniq |
| `labyrinth_skill_action_replace` | `["action_id"]` | `description` | `true` | `Enemies` | `ui` | 5 rows / 2 uniq |
| `spskill_label_data` | `["unit_id"]` | `normal_label_text`, `sp_label_text` | `false`, `false` | `Skills` | `ui` | 64 rows / 1 + 12 uniq |
| `quest_guide_skill_description` | `["id"]` | `description` | `true` | `Skills` | `ui` | 3 rows / 3 uniq |
| `ailment_data` | `["ailment_id"]` | `unknown_3` | `false` | `Skills` | `ui` | `global_column: "ailment_name"`; 67 rows / 57 uniq |
| `param_type` | `["parameter_type"]` | `parameter_name` | `false` | `Skills` | `ui` | 26 rows / 26 uniq |
| `team_skill_title` | `["title_id"]` | `title_text` | `false` | `Skills` | `ui` | 25 rows / 25 uniq |
| `talent_skill_title` | `["title_id"]` | `title_text` | `false` | `Skills` | `ui` | 22 rows / 22 uniq |

#### 6.4 Boss Coverage & Regex-Retirement Diagnostic Tool

#### [NEW] `src/mimi/audit/boss_coverage.py` & [MODIFY] `src/mimi/cli.py`
- Add read-only command `mimi audit-boss-coverage [--json]` emitting `reports/boss_desc_coverage.{json,md}`:
  - Reports exact translated vs pending unique literal counts for `unit_enemy_data.comment`, `enemy_comment_override.comment`, enemy `skill_data.description` (including `{0}` slot-expanded keys), enemy/Shadow names, and boss extra effects.
  - Cross-checks `0_MasterDB/Enemies.txt` against unmanaged `Enemy/BossDesc.txt`, `Enemy/MobsRegex.txt`, and `Enemy/ShadowRegex.txt` to report cross-file conflicts, non-splitter literals needing disposition, and any boss translation exceeding `MaxCharactersPerTranslation` (`2000`).

---

### Phase 2 — High-Value Live Gameplay Domains (PR 2)

Add the **112 Phase 2 tables** across dedicated `0_MasterDB/<Category>.txt` catalogs:
- **Phase 2A — Endgame Live Modes (`37` tables, `1,690` unique strings):** `DawnLabyrinth` (12 tables), `Dimension` (Invasion/Mirage/Zodiac/Hunt: 18 tables), `Dome`/`TrialBattle`/`Byway` (7 tables).
- **Phase 2B — Dungeon, Clan Battle, Stadium/Colosseum & Travel (`12` tables, `248` unique strings):** `Dungeon` (3), `ClanBattle` (`clan_battle_period` composite PK), `Colosseum` (1), `Quests` (7).
- **Phase 2C — Core Systems, Missions, BattlePass, Gacha, Shop, Profile & Music (`63` tables, `12,011` unique strings, 40 Global DB tables):** `Missions` (11), `BattlePass` (3), `Gacha` (6), `SystemUI` (23), `Profile` (18), `Music` (2, excluding `music_list.kana`).

### Phase 3 & Phase 4 — Events/Raids & Minigames (PR 3 / Opt-In)
- **Phase 3 (`67` tables):** Events (`hatsune_*`, `shiori_*`, `seven_*`, `dear_*`, `story_data`, `event_story_data`, `tower_story_data`) and Raids (`legion_*`, `sre_*`, `mre_*`, `kaiser_*`, `space_*`, `sekai_*`, `acn_*`, `empress_*`, `miroku_*`, `sfc_*`, `sd_navi_comment`).
- **Phase 4 (`88` tables, opt-in):** Arcade/Minigames including **`srt_action`** (`action_name: TEXT` string PK) and `srt_panel.detail_text` (excluding `srt_panel.reading`).
- **Permanent Exclusions (`8` tables) & Held Drama Bytecode (`28` tables):** Recorded explicitly in schema ledger so future audits never re-add them accidentally.

---

## 7. Verification Plan

### Automated Tests (Synthetic Fixtures — Zero Real JP Text Committed)
1. **`tests/test_kyouka_v3_provenance_and_pks.py` [NEW]:**
   - `inspect_kyouka_provenance()` for `adapter_schema_version = 3`, SHA-256 verification, `optional_missing_tables`, `optional_table_issues`, and fail-closed errors.
   - Optional-skip preservation vs true row-level `REMOVED` regression tests.
   - Composite PK (`secret_dungeon_enemy_info`, `clan_battle_period`) and string PK (`srt_action`) end-to-end extract -> Global import -> split -> import -> export -> `exclude_entries` tests.
   - Global MasterDB column aliasing (`enemy_parameter.name_jp -> name`, `ailment_data.unknown_3 -> ailment_name`).
   - `EXPLICIT_FIELD_CONTEXTS` 100% coverage & BossDescFixup newline-preservation invariant tests.
2. **`tests/test_boss_desc_alignment.py` [NEW]:**
   - Enemy-only `skill_data` routing to `0_MasterDB/Enemies.txt` vs playable-shared `Z_Shared.txt` vs single-unit `Units/*.txt`.
   - Export-time `{0}` slot expansion (`main_skill_1..4` -> `１..４` / `1..4`) with zero raw `{0}` leaks and codec round-trip verification.
   - Deterministic Shadow name materialization (`<UnitJP>のシャドウ` -> `<DisplayEN>'s Shadow`) respecting protected `APPROVED`/human rows.
   - `audit-boss-coverage` report generation on synthetic conflicts and length checks.
3. **Regression & Lint:**
   - `pytest -q`, `python -m compileall -q src tests`, `ruff check src tests`.

### Manual & Disposable Real-DB Verification (Read-Only on Live DBs & `PriconneRe-TL`)
1. Run disposable workspace sync against `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (380 tables, v1.0.136) + `GlobalMasterData/20230330/redive_en_mask.db` + `C:\[Gacha]\PriconneRe-TL\docs\glossary`:
   - Confirm clean extraction (`adapter_schema_version = 3`, `preserved_optional_tables = []`), Global alias hits (`enemy_parameter` ~5,540 PK hits, `tower_enemy_parameter` ~2,211), Shadow materialization (~358–370 names), staged `0_MasterDB/Enemies.txt` with expanded `【スキル１】`..`【スキル４】` literals, and `mimi audit-boss-coverage` output.
2. **Client Verification Gate (Outside Mimi):**
   - Run `PriconneBossDescFixup.dll` Rev 3 in `Observe` mode on a modern boss to confirm plate boundaries and `{0}` digit width, then validate active mode with staged `0_MasterDB/Enemies.txt` before retiring `MobsRegex.txt` or `ShadowRegex.txt`.
