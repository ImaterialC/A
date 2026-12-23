# Leave-it-to-Mimi — Kyouka v1.0.136 (380-Table), Export Routing Overhaul & `PriconneBossDescFixup.dll` Rev 3 Adaptation Plan (Rev 2)

**Date:** 2026-12-24  
**Revision:** Rev 2 (incorporates owner review of `ImaterialC/A@a56b733` + empirical audit of `0_MasterDB/Z_Shared.txt` and Export Routing & Indexing Overhaul)  
**Status:** Draft for Owner Review (No source changes made in `Leave-it-to-Mimi`)  
**Baselines Verified Locally:**
- `ImaterialC/Leave-it-to-Mimi` `origin/main` @ `4eb752620a3c84baa13a59dd064bf4e812d77312` *(branch cleanly from `origin/main` @ `4eb75262`)*
- `ImaterialC/Kyouka-Asset-Explorer-Beta` `main` @ `2bb1661fd32aec85c643ddac1e0c7cc7794491d9` (`v1.0.136`, `ADAPTER_SCHEMA_VERSION = 3`, live `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` + `cdb_master_provenance.json`, `truth_version = 10071910`, `380/380` tables)
- `ImaterialC/XUAT-for-Priconne` `priconne/sandbox` @ `9bc34f339a8111babf8703d12d83ee6415f754d3` (`PriconneBossDescFixup.dll` Rev 3)
- Local Global MasterDB: `D:\Leave-it-to-Mimi\GlobalMasterData\20230330\redive_en_mask.db` + `20230220\redive_jp_mask10025900_CB36.db`
- Local `PriconneRe-TL`: `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\0_MasterDB`

---

## 1. Confirmed Decisions (Locked from Rev 1 Review)

All of the following decisions from Rev 1 are **locked in**:
- **380-table empirical triage & Option A phased rollout:** Exclude the 8 non-UI/quiz/duplicate tables (`voice_group`, `voice_group_chara`, `skip_monster_data`, `taq_kanji_list`, `taq_necessary_word`, `taq_incorrect_word`, `equipment_enhance_rate`, `unique_equipment_enhance_rate`), exclude `music_list.kana` and `srt_panel.reading`, and hold the 28 bytecode `*_drama_script` tables.
- **Phase 0 Kyouka v3 provenance & `PRESERVE_LAST_KNOWN` safeguard:** Validate `cdb_master_provenance.json` (`adapter_schema_version` 2/3, SHA-256, `optional_missing_tables`, `optional_table_issues`); preserve prior `ACTIVE` rows for provenance-skipped optional tables instead of marking them `REMOVED` (and handle `last_snapshot_id` safely in `splitter.py` — see §4.1); allow permissive fallback with warning only when sidecar is absent (synthetic/legacy fixtures).
- **Composite & string PK hardening + Global MasterDB `global_column` aliasing:** `enemy_parameter.name_jp -> name`, `actual_unit_background.unit_name_jp -> unit_name`, `ailment_data.unknown_3 -> ailment_name`.
- **`PriconneBossDescFixup.dll` Rev 3 alignment:**
  - Route enemy-only `skill_data` (plus boss extra effects & environment skills) to `0_MasterDB/Enemies.txt`.
  - Expand `【スキル{0}】` at export time using **full-width `１..４` only** (Q1 locked until live Observe proves otherwise).
  - Deterministically materialize `<UnitJP>のシャドウ` → `<DisplayEN>'s Shadow` (and `(モード1)` → `(Mode 1)`) via Glossary v4 (Q3 locked).
  - Add read-only `mimi audit-boss-coverage` diagnostic command; gate `MobsRegex.txt` / `ShadowRegex.txt` retirement on live client evidence.
- **Branch base:** Branch cleanly from `origin/main` @ `4eb75262`.

---

## 2. Export Routing & Indexing Overhaul — Live Audit & Critical Evaluation

Live inspection of `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\0_MasterDB\Z_Shared.txt` and simulation on `d:\Leave-it-to-Mimi\data\mimi.db` **100% confirmed** the owner's diagnosis and surfaced five subtle edge cases that must be designed explicitly before coding.

### 2.1 Root-Cause Evidence from Live `0_MasterDB/Z_Shared.txt`
- **Section-header thrashing (`373` headers for `926` KV lines — 1 header every 2.5 lines):**
  - `unit_profile.favorite`: **78×** repeated headers
  - `unit_profile.voice`: **76×** repeated headers
  - `unit_profile.catch_copy`: **75×** repeated headers
  - `unit_profile.self_text`: **41×** repeated headers
  - `unit_background.bg_name`: **35×** repeated headers
  - `unit_background.unit_name`: **35×** repeated headers
  - **Cause:** `ownership.py:604–612` sorts `Units/` and `Z_Shared.txt` by `(kind, field_order // 1000, record_group_key, field_order, ...)` — sorting by `record_group_key` (`unit_id`) **before** `field_order`, so every character alternates through `catch_copy` → `self_text` → `favorite` → `voice`, flushing a brand-new `// --- ... ---` header on almost every line.
- **Representative-row hijacking (`355` playable unit names exiled to `Z_Shared.txt`):**
  - `ownership.py:216` orders SQL rows by `ORDER BY e.source_table`, then `ownership.py:486` picks `rep = eligible[0]` (alphabetically first table). So `caravan_buddy` < `dear_story_detail` < `emblem_data` < `event_navi_comment` < `unit_background` < `unit_data` < `unit_profile` hijacks `rep.source_table` AND `_determine_key_destination()` dumps the key into `Z_Shared.txt` whenever any secondary catalog table (like `emblem_data` or `event_navi_comment`) or a `90xxxx` guest row in `unit_data` shares the character's name.

### 2.2 Critical Pushback & Edge-Case Analysis (Owner's 8 Points)

> [!CAUTION]
> **Critical Architecture Rule — Decouple Entity Ownership (`relations.py`) from Export File Routing (`ownership.py`)!**
> Today, `UNIT_CONSOLIDATED_TABLES` in `relations.py` serves **two jobs**: (1) setting `owner_scope = 'SINGLE_UNIT'` and `primary_unit_id` during extraction (which drives unit-first workpack splitting, `unit_id` filters, and **speaker voice/persona attribution** in `splitter.py` and `auto_start`), AND (2) deciding which files go into `0_MasterDB/Units/<Unit>.txt` in `ownership.py`.  
> **Do NOT remove `unit_profile`, `unit_background`, or `room_unit_comments` from `relations.py`'s `UNIT_OWNED_TABLES`!** Keep `owner_scope = 'SINGLE_UNIT'` and `primary_unit_id` intact in `mimi.db` so unit-first workpacks and speaker voice guides remain 100% unchanged; move file-destination decisions strictly into `ownership.py`'s export router.

> [!WARNING]
> **Edge Case A — Playable `unit_data.unit_name` "Multi-Playable" Collisions & Sparse-Unit Folding (`Units/` vs `Z_Shared.txt`)**
> Live simulation on `data/mimi.db` found **355** playable `unit_data.unit_name` keys currently exiled to `Z_Shared.txt`, only **5** with >1 playable `unit_id`, and **20** non-playable/NPC/summon names:
> - The 5 multi-playable names are:
>   - `'ヒヨリ'`: `[100101, 900103]` (standard playable `100101` + story guest `900103`)
>   - `'ジータ'`: `[105701, 170101]` (standard playable `105701` + special `170101`)
>   - `'イノリ'`: `[106601, 906601]` (standard playable `106601` + story guest `906601`)
>   - `'カリン'`: `[118501, 190801]` (standard playable `118501` + special `190801`)
>   - `'主人公'`: `[191501, 191601, 191701]` (3 special Yuuki forms, no standard `<170000` unit)
> - **Clean Resolution:** For `unit_data.unit_name`, if multiple playable `unit_id`s share a name, check if **exactly one** is a standard roster unit (`100000 <= unit_id < 170000`). That routes `ヒヨリ` → `Hiyori_100101.txt`, `ジータ` → `Djeeta_105701.txt`, `イノリ` → `Inori_106601.txt`, and `カリン` → `Karin_118501.txt`, leaving **only** `主人公` and true non-playable NPC/summon names (`ビカラ（コラボ）`, `リリ`, `クリア`, `プレシア`, `ペテルギウス`, `ドクロ親父`, `精霊`, `アカ`, `アオ`, etc. — ~15 keys total) in `Z_Shared.txt`.
> - **Pushback on Sparse-Unit Folding (`ownership.py:576–596`):** Currently, Mimi folds any `Units/<Unit>.txt` whose *only* translated lines are `glossary_v4_deterministic` unit names back into `Z_Shared.txt` to avoid 1-line stub files. Moving `unit_profile`, `unit_background`, and `room_unit_comments` out of `Units/` leaves **17** playable units whose *only* currently-translated non-deterministic entries were in those tables (only **1** unit was `room_unit_comments`-only).  
>   - If sparse-unit folding stays enabled, those ~17 (+ any untranslated newly added) units' names will bounce back into `Z_Shared.txt`, contradicting Point 2 ("unit names stay in `Units/`").  
>   - **Recommendation:** Disable sparse-unit folding for canonical playable units (364 total files vs 359 already on disk today — only +5 files!). That guarantees every playable character has a permanent, predictable home in `Units/<Unit>_<ID>.txt` from day one and never bounces between files on export.

> [!WARNING]
> **Edge Case B — `unit_background.unit_name` (52 Real-World IRL Names) & `unit_profile` Numeric Columns**
> 1. **52 Real-World Names (`春咲 ひより`, `草野 優衣`, etc.):** In `unit_background.unit_name`, a character's IRL name is shared across all costume variants (e.g., Hiyori Base/NY/Princess/Astral all share `春咲 ひより`), so it has >1 unit owner. If not given a dedicated home, all 52 IRL names end up as the single biggest bucket in `Z_Shared.txt`.  
>    - **Recommendation:** Route multi-unit `unit_background.unit_name` (and later Phase 2C `actual_unit_background.unit_name_jp`) into **`0_MasterDB/Profiles.txt`** (section `// --- unit_background.unit_name ---`), NOT `Locations.txt` and NOT `Z_Shared.txt`.
> 2. **Numeric `unit_profile` columns (`height`, `birth_month`, `birth_day`):** `extraction_schema.json` intentionally extracts only the 10 text/mixed `unit_profile` fields (`unit_name`, `catch_copy`, `self_text`, `favorite`, `guild`, `race`, `voice`, `age`, `weight`, `blood_type`), omitting `height`, `birth_month`, `birth_day` because their values are pure ASCII digits (`156`, `3`, `31`). `Profiles.txt` will consolidate the 8 profile metadata/bio fields (`catch_copy` [136 uniq], `self_text` [49 uniq], `favorite` [129 uniq], `guild` [28 uniq], `race` [25 uniq], `age` [28 uniq], `weight` [41 uniq], `blood_type` [7 uniq]) + the 52 IRL `unit_background.unit_name` entries = **~495 unique entries** cleanly grouped by field.
> 3. **Cross-table `unit_profile.guild` vs Phase 2C `guild.guild_name`:** When Phase 2C adds `guild.guild_name` (25 rows), it overlaps 100% with `unit_profile.guild` (28 uniq). Explicit precedence keeps all guild names cleanly in `Profiles.txt` (never leaking into `Z_Shared.txt`).

> [!WARNING]
> **Edge Case C — `GuildHouse.txt` (`room_unit_comments.description`) Size vs Ergonomics Pushback**
> Empirical numbers on live `master_cdb_derived.db` vs existing `0_MasterDB/*.txt` files:
> - Current largest files in `0_MasterDB/`: `Enemies.txt` (256 KB / 1,388 lines), `Furniture.txt` (199 KB / 3,253 lines), `Equipment.txt` (130 KB / 1,565 lines), `StoryTitles.txt` (109 KB / 3,857 lines), `Z_Shared.txt` (89 KB / 2,004 lines). `Units/*.txt` = 359 files totaling 3.19 MB (~9 KB/file).
> - `room_unit_comments.description` has **`9,421` rows / `9,083` unique lines** (`757.1 KB` JP-only → **`~1.5–1.7 MB`** and **`~9,200+` lines** once translated to EN). Only **`338` of `9,083` (3.7%)** are shared across >1 unit; `8,745` (96.3%) are single-unit lines.
> - **Technical safety check (all 4 points requested):**
>   - `bootstrap_from_managed_tree()` (`src/mimi/skill/state.py:870`): **100% safe** — walks all `.txt` files under `0_MasterDB/` and matches purely by `key_collapsed_sha` (path-agnostic).
>   - `sync_manual_edits()` (`src/mimi/xuat/indexer.py:315`): **100% safe** — matches by `key_collapsed_sha` across `managed_files` (~80–120 ms re-parse on edit).
>   - `managed_files` orphan pruning on upgrade: **100% safe** — `compute_managed_orphans()` removes empty old paths and updates modified `Units/*.txt` in one atomic `--apply`.
>   - Sparse-unit impact: **Negligible** — only **1** unit out of 363 had `room_unit_comments` as its sole non-deterministic translation.
>   - Workpack splitting & speaker voice attribution: **100% safe** once `relations.py`'s `UNIT_OWNED_TABLES` is decoupled from export routing.
> - **Honest Pushback / Tradeoff:** Putting all 9,083 GuildHouse lines into ONE `0_MasterDB/GuildHouse.txt` makes it **~6–10× larger** than every other catalog file in `0_MasterDB/` (~1.6 MB, exceeding GitHub web diff truncation thresholds) and splits a character's spoken lines across two files.
>   - **Option G1 (Unified `0_MasterDB/GuildHouse.txt`):** All 9,083 `room_unit_comments.description` lines in one file, sorted by `(primary_unit_id, record_group_key)` under 1 header. Best if you want `Units/*.txt` strictly focused on Names + HomeScreen + UE + Skills and don't mind a ~1.6 MB `GuildHouse.txt`.
>   - **Option G2 (Recommended for GitHub diff readability):** Route ONLY the **338** multi-unit/shared `room_unit_comments.description` lines into `0_MasterDB/GuildHouse.txt` while keeping the 8,745 single-unit lines inside each character's `Units/<Unit>_<ID>.txt` (under a single `// --- room_unit_comments.description ---` header). Keeps every file <300 KB and keeps all spoken voice lines per character together for proofreading.
>   - **Option G3 (Per-unit folder `0_MasterDB/GuildHouse/<Unit>_<ID>.txt`):** Separates GuildHouse cleanly from `Units/` with zero 1.6 MB monolith (adds ~360 small files).  
>   *Please confirm your preference (G1, G2, or G3) in §3.*

### 2.3 Target Export File Map & Resulting Lean `Z_Shared.txt`

Under the new **Authoritative Precedence + Dedicated Domain Files** model (measured on live `data/mimi.db` + `data/skill_effects/state.json`):

| Target File under `0_MasterDB/` | Owns | Expected Unique Keys (Current 51-table) | Section Structure |
|---|---|---:|---|
| `Units/<Unit>_<ID>.txt` | Canonical playable `unit_data.unit_name`, `unit_data.comment`, `unit_comments.description`, `unique_equipment_data.*`, single-unit `skill_data.*`, single-unit `skill_effects` (+ single-unit `room_unit_comments` if Option G2) | ~363–364 files | Strict single header per section (`unit_data.unit_name` → `unit_data.comment` → `unique_equipment_data.*` → `unit_comments.description` → `skill_data.*` → `Skill Effects`) |
| `VoiceActors.txt` **[NEW]** | ALL `unit_profile.voice` | **124** | 1 header: `// --- unit_profile.voice ---` |
| `Profiles.txt` **[NEW]** | ALL `unit_profile.{catch_copy,self_text,favorite,guild,race,age,weight,blood_type}` + multi-unit `unit_background.unit_name` (IRL names) | **~495** | 1 header per field, sorted cleanly in `field_order` |
| `Locations.txt` **[NEW]** | ALL `unit_background.bg_name` *(Phase 2C may add `worldmap.name` / `content_map_data.name` per Q-R3)* | **128** | 1 header: `// --- unit_background.bg_name ---` |
| `Skills_Shared.txt` **[NEW]** | Shared playable `skill_data.name`, shared playable `skill_data.description`, shared whole-popup `skill_effects` regexes | **~561** (201 names + 281 descs + 79 regexes) | Strictly 3 headers (`skill_data.name`, `skill_data.description`, `Skill Effects (Whole-Popup Regex)`) |
| `GuildHouse.txt` **[NEW]** *(per G1/G2)* | `room_unit_comments.description` (all 9,083 if G1, or 338 shared if G2) | **9,083** (G1) / **338** (G2) | 1 header: `// --- room_unit_comments.description ---` |
| `Enemies.txt` | All enemy/boss names, comments, overrides, enemy-only `skill_data` (with `{0}` → `１..４` expansion), Shadow names, boss extra effects | ~2,300+ (after Phase 1) | 1 header per table/section |
| Domain Catalogs (`Items.txt`, `Equipment.txt`, `ExEquipment.txt`, `Furniture.txt`, `Quests.txt`, `Missions.txt`, `Emblems.txt`, `Tips.txt`, `StoryTitles.txt`, `Events.txt`, `Caravan.txt`, `Talent.txt`, `Abyss.txt`, + Phase 2/3 domains) | Single-domain catalog keys (with authoritative precedence preventing minor cross-refs from pulling them into `Z_Shared.txt`) | ~30,000+ | 1 header per table |
| **`Z_Shared.txt`** *(Lean Residual)* | **ONLY** genuinely cross-domain residual keys (~15 NPC/summon `unit_data.unit_name`, ~37 cross-mode battle effects shared by Abyss/Talent/TDF, ~20 genuine cross-category phrases) + curated `pattern_rules.json` | **~90–96** *(down from 926 lines & 373 headers!)* | 1 header per authoritative section + 1 `Pattern Rules (Curated)` section |

### 2.4 Authoritative Precedence & Single-Header-Per-Section Rules

1. **Deterministic Table/Field Authority Rank (`AUTHORITY_RANK` in `ownership.py`):**
   Replace alphabetical `rep = eligible[0]` with `rep = min(eligible, key=_authority_sort_key)`:
   - **Tier 1 (Highest — Authoritative Entity Definitions):**
     `unit_data.unit_name` (10) → `unit_data.comment` (12) → `unit_profile.voice` (15) → `unit_profile.*` (20) → `unit_background.bg_name` (25) → `unit_background.unit_name` (26) → `unique_equipment_data.*` (30) → `unit_comments.description` (35) → `room_unit_comments.description` (40) → `skill_data.*` (50) → `unit_enemy_data.*` (60) → `enemy_comment_override.*` (62) → `enemy_parameter.name_jp` (64) → `equipment_data.*` (70) → `ex_equipment_data.*` (72) → `item_data.*` (75).
   - **Tier 2 (Standard Domain Catalogs):**
     `quest_area_data`, `quest_data`, `dungeon_area*`, `labyrinth_*`, `abyss_*`, `talent_*`, `gacha_*`, `guild`, `room_item*`, `caravan_*`, `story_detail*`, `*_mission_data`, etc. (100–200).
   - **Tier 3 (Lowest — Secondary References / Derived Mentions):**
     `emblem_data` (500), `tips` (510), `dear_story_detail` (520), `event_navi_comment.character_name` (530), `seven_navi_comment.character_name` (531), `caravan_navi_comment.character_name` (532), `caravan_buddy.name` (535).
2. **Guaranteed Single Header Per Section (`ownership.py` + `exporter.py`):**
   - Fix the sort key in `ownership.py:600–622` so **section identity ALWAYS comes BEFORE `record_group_key`**:
     - For `Units/*.txt`, `Profiles.txt`, `VoiceActors.txt`, `Locations.txt`, `Skills_Shared.txt`, `GuildHouse.txt`, and `Z_Shared.txt`:
       sort by `(kind_rank, field_order // 1000, field_order % 1000, source_table, field_path, _group_sort_key(record_group_key), len(decoded_jp), decoded_jp)`.
     - For multi-field entity catalogs (`Equipment.txt`, `Items.txt`, `Caravan.txt`, `Enemies.txt`, `StoryTitles.txt`, etc.):
       section header is `item.source_table`, so sorting by `(kind_rank, table_order, source_table, _group_sort_key(record_group_key), field_order, decoded_jp)` guarantees 1 header per table AND preserves adjacent `name` + `description` pairing per item.
   - Add an explicit export invariant asserting no `// --- ... ---` header repeats within any emitted `ExportFilePlan`.

### 2.5 Recommended PR Phasing (PR 0.5 vs Inside PR 1)

> [!TIP]
> **Recommendation: Ship Export Routing & Indexing Overhaul as a Small Standalone PR 0.5 (Right Before PR 1)!**
> - **Exact 100% Key-Parity Proof:** Because PR 0.5 stays on the exact 51-table baseline, we can assert `exported_key_value_map(before) == exported_key_value_map(after)` — proving **zero keys dropped, zero values altered** while cleaning up `Z_Shared.txt` and establishing `VoiceActors.txt`, `Profiles.txt`, `Locations.txt`, `Skills_Shared.txt`, `GuildHouse.txt`, and `Units/*.txt`.
> - **Clean `PriconneRe-TL` Migration Commit:** Running `mimi export --apply` after PR 0.5 produces a pure reorganization diff in `PriconneRe-TL` before PR 1 adds Kyouka v3 provenance + 26 Enemy/Boss/Combat tables + `PriconneBossDescFixup` `{0}` expansion on top of the new `AUTHORITY_RANK` + `DEDICATED_FIELD_FILES` router.
> - **Small PR 0.5 blast radius:** Touches only `relations.py`, `ownership.py`, `exporter.py`, and `tests/test_export_routing_and_indexing.py`.

---

## 3. Open Questions Requiring Final Owner Sign-Off

> [!IMPORTANT]
> Only **4 concise decisions** remain before implementation starts:

1. **Q-R1 (`GuildHouse.txt` — `room_unit_comments.description`):** Given the empirical size (`9,083` unique lines / `~1.6 MB`, 96.3% single-unit, 3.7% shared), do you want:
   - **G1:** Unified `0_MasterDB/GuildHouse.txt` (all 9,083 lines in one file, sorted by unit_id)?
   - **G2 (Recommended for GitHub diff readability):** `0_MasterDB/GuildHouse.txt` for the **338** shared/multi-unit lines + keep the 8,745 single-unit lines in `Units/<Unit>_<ID>.txt` (under one single `// --- room_unit_comments.description ---` header per unit)?
   - **G3:** Separate per-unit folder `0_MasterDB/GuildHouse/<Unit>_<ID>.txt`?
2. **Q-R2 (Sparse-Unit Folding vs Playable Unit Names in `Units/`):** Confirm disabling sparse-unit folding for canonical playable units (so all ~364 playable units permanently keep their `unit_data.unit_name` in `Units/<Unit>_<ID>.txt` instead of bouncing ~17 units back into `Z_Shared.txt` when profiles/GuildHouse move out)?
3. **Q-R3 (`Locations.txt` Future Scope):** Confirm `Locations.txt` starts with `unit_background.bg_name` (128 uniq) in PR 0.5, and whether Phase 2C `worldmap.name` (7) / `content_map_data.name` (5) should also route to `Locations.txt` (while quest/dungeon/travel areas remain in `Quests.txt` / `Dungeon.txt`)?
4. **Q-R4 (PR 0.5 Split):** Confirm shipping **PR 0.5 (Export Routing & Indexing Overhaul)** first as a small standalone PR with 100% key-parity proof, followed immediately by **PR 1 (Phase 0 Kyouka v3 Provenance/PK/Aliasing + Phase 1 Enemies/Bosses/Combat 26 tables + `PriconneBossDescFixup` Rev 3 alignment)**, then **PR 2 (Phase 2A–2C)**, then **PR 3 (Phase 3)**?

---

## 4. Detailed Implementation Plan (Ordered by PR)

### PR 0.5 — Export Routing & Indexing Overhaul (51-Table Parity Baseline)

#### [MODIFY] `src/mimi/extract/relations.py`
- Rename/document `UNIT_CONSOLIDATED_TABLES` as `UNIT_OWNED_TABLES` (keeping `UNIT_CONSOLIDATED_TABLES = UNIT_OWNED_TABLES` as a backward-compatible alias) so DB-level `owner_scope = 'SINGLE_UNIT'` and `primary_unit_id` stay **100% unchanged** for all 8 unit tables (`unit_data`, `unit_profile`, `unit_background`, `unique_equipment_data`, `unit_comments`, `room_unit_comments`, `skill_data`, `skill_action`). This guarantees zero regression in `splitter.py` unit-first workpacks and speaker voice attribution.

#### [MODIFY] `src/mimi/xuat/ownership.py`
- Add explicit routing constants: `VOICE_ACTORS_REL_PATH`, `PROFILES_REL_PATH`, `LOCATIONS_REL_PATH`, `SKILLS_SHARED_REL_PATH`, `GUILDHOUSE_REL_PATH`.
- Add `AUTHORITY_RANK` + `_select_authoritative_rep(rows)` replacing alphabetical `rep = eligible[0]`.
- Rewrite `_determine_key_destination()` with deterministic precedence:
  1. Dedicated field destinations (`unit_profile.voice` → `VoiceActors.txt`, `unit_background.bg_name` → `Locations.txt`, `unit_profile.{8 profile fields}` → `Profiles.txt`, `room_unit_comments.description` → `GuildHouse.txt` per G1/G2/G3).
  2. Canonical playable `unit_data.unit_name` (unique playable owner or unique standard roster `100000 <= uid < 170000`) → `Units/<stem>.txt` regardless of Tier-3 secondary mentions or `90xxxx` guest duplicates.
  3. Multi-unit IRL character names (`unit_background.unit_name`) → `Profiles.txt`.
  4. Unit-file tables (`unit_data.comment`, `unit_comments.description`, `unique_equipment_data.*`, single-unit `skill_data.*`, + single-unit `room_unit_comments.description` if G2) → `Units/<stem>.txt`; shared playable `skill_data.*` → `Skills_Shared.txt`.
  5. Single-category catalog keys → `0_MasterDB/<Category>.txt` (Tier-1/Tier-2 beats Tier-3).
  6. Genuine cross-domain residuals + curated pattern rules → `Z_Shared.txt`.
- Remove sparse-unit folding for canonical playable units (per Q-R2).
- Fix per-file sorting so section identity precedes `record_group_key`, guaranteeing 1 header per section.

#### [MODIFY] `src/mimi/xuat/exporter.py`
- Route shared whole-popup `skill_effects` (line 599) to `SKILLS_SHARED_REL_PATH` (`0_MasterDB/Skills_Shared.txt`) instead of `Z_Shared.txt`.
- Treat dedicated field files (`Profiles.txt`, `VoiceActors.txt`, `Locations.txt`, `Skills_Shared.txt`, `GuildHouse.txt`) as `table.field`-sectioned files with single-header-per-section flushing.
- Add export assertion preventing duplicate `// --- ... ---` section headers within any `ExportFilePlan`.

---

### PR 1 — Phase 0 (Kyouka v3 Provenance, Optional-Skip Preservation, Composite/String PKs, Global Aliasing) + Phase 1 (26 Enemies/Bosses/Combat Tables & `PriconneBossDescFixup` Rev 3 Alignment)

#### 4.1 Phase 0 Core Engine Hardening

#### [MODIFY] `src/mimi/extract/readonly.py`
- Add `KyoukaProvenanceReport` + `inspect_kyouka_provenance(db_path, actual_sha256=...)` validating `adapter_schema_version in (2, 3)`, `derived_db_sha256`, `adapter_contract_sha256`, `optional_missing_tables`, and `optional_table_issues`. Fail closed on corrupt sidecar or hash mismatch; permissive warning fallback only when sidecar is absent.
- Enrich `load_kyouka_provenance()` summary with `adapter_schema_version`, `adapter_contract_sha256`, `optional_missing_tables`, `optional_table_issues`, and `partial_build`.

#### [MODIFY] `src/mimi/extract/extractor.py`, `src/mimi/workpack/splitter.py`, `src/mimi/workpack/materialize.py`
- **Optional-Table `PRESERVE_LAST_KNOWN` Safeguard:**
  - `required=True` absent table → raise `SchemaDriftError`.
  - `required=False` absent table (listed in `optional_missing_tables`/`optional_table_issues` or absent in an older adapter build) → add to `preserved_optional_tables`, emit warning, and exclude `src_tbl in preserved_optional_tables` from the `presence_status = 'REMOVED'` update.
  - Record `kyouka_optional_guard: {skipped_optional_tables, preserved_optional_tables}` in `snapshots.provenance_json` and `ExtractResult.preserved_optional_tables`.
  - **`last_snapshot_id` Compatibility Fix (`splitter.py:405` & `materialize.py:118`):** Read `preserved_optional_tables` from the active snapshot's `provenance_json` and skip those entries with a warning instead of raising `GlossaryV4Error(code="snapshot_mismatch")`, while keeping existing translated rows exportable in `ownership.py`/`exporter.py`.
- **Composite & String PK Hardening:** Enforce declared canonical `pk_columns` order in `ORDER BY` and `format_record_key()`, reject `None` or `\r`/`\n` in PK values, and ensure string PKs (`srt_action.action_name: TEXT`) never assume integer coercion.
- **Schema v3:** Support `schema_version: 3` in `config/extraction_schema.json` with optional `global_column` and `context` metadata.

#### [MODIFY] `src/mimi/skill/provenance.py` & `src/mimi/cli.py`
- Update `SkillDbProvenance` and `validate_skill_derived_db()` to accept `adapter_schema_version in (2, 3)`, record `optional_missing_tables` / `optional_table_issues` / `partial_build`, surface Kyouka savepoint reason when `unit_skill_data_rf` fails, and remove the dead Slice 1A F-01 guard (`guard_ordinary_extract_against_extended_skill_db` / `assert_no_extended_skill_columns`).

#### [MODIFY] `src/mimi/extract/global_masterdb.py`
- Add `global_column` aliasing in `_load_source_table_map()` for both `en_conn` and `ajp_conn` (`enemy_parameter.name_jp -> name`, `actual_unit_background.unit_name_jp -> unit_name`, `ailment_data.unknown_3 -> ailment_name`).
- Bump `GLOBAL_QUALITY_FILTER_VERSION = 4` so `auto_sync()` refreshes Global imports automatically.
- Exclude `actual_unit_background.unit_name_jp` and `unlock_unit_condition.unit_name` in `DEFAULT_GLOBAL_EXCLUDE_FIELDS`.

#### [MODIFY] `src/mimi/glossary/contexts.py`
- Synchronize `EXPLICIT_FIELD_CONTEXTS` (plus optional per-field `"context"` validation from `extraction_schema.json`) with 100% coverage of all schema fields; add `_FALLBACK_CATEGORY_CONTEXTS` for new domains; keep `LITERAL_NAME_FIELDS` strictly restricted to standalone playable/character names.

#### 4.2 Phase 1 — Enemies, Bosses, Combat (26 Tables) & `PriconneBossDescFixup` Rev 3 Alignment

#### [MODIFY] `src/mimi/extract/relations.py`
- Add `enemy_skill_owners` and `enemy_skill_slots` on `RelationGraph` (separate from playable `skill_owners`), populated from `unit_skill_data` for `unit_enemy_data` units; attach `enemy_skill_slots`, `enemy_unit_ids`, and `is_enemy_only_skill` in `extractor.py`.

#### [MODIFY] `src/mimi/xuat/ownership.py` & `src/mimi/xuat/exporter.py`
- Route enemy-only `skill_data` literals to **`0_MasterDB/Enemies.txt`** (while playable-shared skills route to `0_MasterDB/Skills_Shared.txt`).
- **Export-Time `【スキル{0}】` Slot Expansion:** For enemy `skill_data.description` entries containing `{0}`, expand `{0}` deterministically for each observed `main_skill_<N>` / `sp_skill_<N>` slot (`１..４` full-width on JP LHS, `1..4` ASCII on EN RHS), omit the unreachable raw `{0}` key once expanded, validate through codec + `_check_output_guards()`, and warn if no slot is found.
- Assert `unit_enemy_data.comment`, `enemy_comment_override.comment`, and `skill_data.description` are never in `newline_strip.lhs_fields` or `rhs_fields`.

#### [MODIFY] `src/mimi/workpack/materialize.py`
- Add `materialize_v4_shadow_names()` (invoked alongside `materialize_v4_unit_names()` in `auto_sync` & `materialize-names`): deterministically materializes `<avatar_jp>のシャドウ` → `<DisplayEN>'s Shadow` and `<avatar_jp>のシャドウ(モード1)` → `<DisplayEN>'s Shadow (Mode 1)` (`origin = 'glossary_v4_shadow_deterministic'`, `status = 'REVIEWED'`, respecting protected `APPROVED`/human rows) — covering 358–370 of 378 unique Shadow names with zero LLM spend.

#### [MODIFY] `config/extraction_schema.json`
Add the **26 Phase 1 tables** (`required: false`):
- Enemy parameters & parts (16): `enemy_parameter` (`name_jp`, `global_column: "name"`), `enemy_m_parts` (`name`, context=`ui`), `enemy_tag_setting` (`name`), `tower_enemy_parameter`, `seven_enemy_parameter`, `labyrinth_enemy_parameter`, `invasion_enemy_parameter`, `hunt_enemy_parameter`, `zodiac_enemy_parameter`, `mirage_enemy_parameter`, `sre_enemy_parameter`, `mre_enemy_parameter`, `acn_enemy_parameter`, `empress_enemy_parameter`, `sekai_enemy_parameter`, `secret_dungeon_enemy_info` (composite PK `["floor_num", "dungeon_area_id"]`).
- Boss extra effects & combat/skill metadata (10): `hatsune_boss_extra_effect` (`detail`, `decode_literal_newline: true`), `seven_boss_extra_effect` (`detail`, `decode_literal_newline: true`), `environment_skill_detail` (`name`, `description`), `labyrinth_skill_action_replace` (`description`), `spskill_label_data` (`normal_label_text`, `sp_label_text`), `quest_guide_skill_description` (`description`), `ailment_data` (`unknown_3`, `global_column: "ailment_name"`), `param_type` (`parameter_name`), `team_skill_title` (`title_text`), `talent_skill_title` (`title_text`).

#### [NEW] `src/mimi/audit/boss_coverage.py` & `src/mimi/cli.py`
- Read-only `mimi audit-boss-coverage [--json]` command emitting `reports/boss_desc_coverage.{json,md}`: exact literal coverage for boss comments/overrides/enemy skills/Shadow names, cross-file conflict report (`Enemies.txt` vs `Enemy/BossDesc.txt`), remaining `MobsRegex.txt`/`ShadowRegex.txt` disposition checklist, and `MaxCharactersPerTranslation` (2000) safety audit.

---

### PR 2 & PR 3 — Remaining Verified Gameplay Domains

| PR | Phase | Tables | JP Cells | Unique Strings | Global DB Tables | Key New Catalog Files |
|---|---|---:|---:|---:|---:|---|
| **PR 2** | **2A Endgame Live Modes** | 37 | 6,687 | 1,690 | 0 | `DawnLabyrinth.txt`, `Dimension.txt`, `Dome.txt`, `TrialBattle.txt`, `Byway.txt` |
| **PR 2** | **2B Dungeon / Clan / Colosseum / Travel** | 12 | 785 | 248 | 6 | `Dungeon.txt`, `ClanBattle.txt`, `Colosseum.txt`, `Quests.txt` |
| **PR 2** | **2C Core Systems / Missions / Pass / Gacha / Profile / Music** | 63 | 26,210 | 12,011 | 40 | `Missions.txt`, `BattlePass.txt`, `Gacha.txt`, `SystemUI.txt`, `Profiles.txt`, `Music.txt` (excl. `kana`) |
| **PR 3** | **3 Events, Story Groups & Raids** | 67 | 21,656 | 6,661 | 33 | `Events.txt`, `StoryTitles.txt`, `Raids.txt` |
| **Opt-in** | **4 Minigames & Arcade** (incl. `srt_action` string PK; excl. `srt_panel.reading`) | 88 | 17,682 | 15,550 | 25 | `Minigames.txt` |
| **Excluded / Held** | 8 Permanent Exclusions + 28 Drama Bytecode Scripts | 36 | 14,732 | 8,619 | 11 | Intentionally omitted (documented in schema ledger) |

---

## 5. Verification Plan

### PR 0.5 Automated & Real-DB Verification
1. **`tests/test_export_routing_and_indexing.py` [NEW]:**
   - Authoritative table precedence (`unit_data` beats `emblem_data`/`unit_background`/`caravan_buddy`; `skill_data` beats minor refs).
   - Playable `unit_data.unit_name` stays in `Units/<Unit>_<ID>.txt` even with `90xxxx` guest duplicates (`100101` + `900103`), while true multi-unit/NPC names (`主人公`, summons) stay in `Z_Shared.txt`.
   - Dedicated routing for `VoiceActors.txt`, `Profiles.txt` (+ multi-unit `unit_background.unit_name`), `Locations.txt`, `Skills_Shared.txt` (including shared `skill_effects`), and `GuildHouse.txt` (per G1/G2/G3).
   - **Zero duplicate `// --- ... ---` section headers** invariant across every emitted file.
   - **Workpack & Speaker Attribution Regression:** Assert `room_unit_comments`, `unit_profile`, and `unit_background` retain `owner_scope = 'SINGLE_UNIT'` and `primary_unit_id` in `mimi.db`, so `split_workpacks(unit_first=True)` is 100% unaffected.
   - **Cold-Reset & Upgrade Migration Test:** Simulate exporting old layout → upgrading to new layout (`compute_managed_orphans()` cleans old files cleanly) → deleting `mimi.db` → running `bootstrap_from_managed_tree()` → assert 100% ordinary & skill restoration, plus `sync_manual_edits()` on a dedicated file (`Profiles.txt` / `VoiceActors.txt`).
2. **Disposable Live Key-Parity Check:** Stage export on a disposable copy of `data/mimi.db` before vs after PR 0.5 and assert **exact 100% key/value set equality** across `0_MasterDB/` (`Z_Shared.txt` drops from 926 lines / 373 headers to ~90–96 lines / <15 headers).

### PR 1 Automated & Real-DB Verification
1. **`tests/test_kyouka_v3_provenance_and_pks.py` [NEW]:**
   - `inspect_kyouka_provenance()` for v3, SHA-256 mismatch fail-closed, corrupt JSON fail-closed, permissive absent-sidecar fallback.
   - Optional-table `PRESERVE_LAST_KNOWN` vs true row-level `REMOVED`, **plus `split_workpacks()` & `materialize_v4_unit_names()` non-crash verification when preserved rows have older `last_snapshot_id`**.
   - Composite PK (`secret_dungeon_enemy_info`, `clan_battle_period`) & string PK (`srt_action`) full pipeline round-trip + `exclude_entries` matching.
   - Global MasterDB `global_column` aliasing (`enemy_parameter.name_jp -> name`, `ailment_data.unknown_3 -> ailment_name`).
   - `EXPLICIT_FIELD_CONTEXTS` 100% coverage & BossDescFixup newline-preservation invariants.
2. **`tests/test_boss_desc_alignment.py` [NEW]:**
   - Enemy-only `skill_data` → `Enemies.txt` vs playable-shared → `Skills_Shared.txt` vs single-unit playable → `Units/<Unit>.txt`.
   - Export-time `【スキル{0}】` → `【スキル１】..【スキル４】` slot expansion with zero raw `{0}` leaks.
   - Deterministic Shadow name materialization (`<UnitJP>のシャドウ` → `<DisplayEN>'s Shadow`) respecting protected `APPROVED`/human rows.
   - `audit-boss-coverage` report & 2,000-char ceiling check.
3. **Regression & Disposable Live Sync:**
   - `pytest -q`, `python -m compileall -q src tests`, `ruff check src tests`.
   - Disposable sync against live `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (380 tables, v1.0.136) + `GlobalMasterData/20230330/redive_en_mask.db` + `C:\[Gacha]\PriconneRe-TL\docs\glossary`, verifying staged `Enemies.txt` and `mimi audit-boss-coverage` before any live client `PriconneBossDescFixup` Observe/Active run.
