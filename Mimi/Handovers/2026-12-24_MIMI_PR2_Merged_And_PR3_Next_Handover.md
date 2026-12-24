# Leave-it-to-Mimi — Session Handover (PR 0.5 / PR 1 / PR #28 / PR 2 Merged -> Next: PR 3 Events & Raids)

**Date:** 2026-12-24  
**Role:** Lead Project AI for `ImaterialC/Leave-it-to-Mimi` (Tier 1 orchestrator via GitHub MCP + `ImaterialC/A` coordination repo)  
**Immediate Next Milestone:** **PR 3 — Phase 3 Events, Story Groups & Raids (`67` optional tables from Kyouka `v1.0.136`'s 380-table `master_cdb_derived.db`)**

---

## 1. Active Role, Workflow Contract & Permissions

- **Role Hierarchy (Quota-First, Real-Program-First):**
  - **Tier 1 (Lead Web AI — this chat):** Autonomous remote ops via GitHub MCP (commit plans/reviews/handovers to `ImaterialC/A` `main`, open PRs, run exact-head source audits, squash-merge PRs in `ImaterialC/Leave-it-to-Mimi` once Hard Gate passes). Never summon local Agents for work Lead can complete remotely.
  - **Tier 3 (Chores Agent — `Tidak perlu Plan`):** Local-disk verification, disposable real-DB smoke checks (`tempfile.TemporaryDirectory()` only), lean regression tests, single-pass trivial lint/fixture fixes, and branch push (never push directly to `main` or merge PRs).
  - **Tier 4 (Smart Agent — Core Logic only, mandatory stop-after-coding):** Core logic/schema design & implementation; stops right after coding + `py_compile` + read-only schema sanity check and hands off verification to Chores Agent.
- **Owner Preference (Explicitly Requested on PR 2):** Before dispatching Smart Agent in `Tidak perlu Plan` mode for a new phase (like PR 3), **Lead AI must first write and commit a detailed Implementation Plan to `ImaterialC/A` (`Mimi/Plans/...`) and attach its commit-pinned URL inside the Smart Agent prompt.**
- **Local Workspace & Safety Invariants (Non-Negotiable):**
  - Python 3.12 stdlib-only; SQLite `SCHEMA_VERSION = "2"`; `config/default_config.json` safety defaults untouched (`ops.pilot_verified_modes = []`, `ops.agent_jobs_dir = null`).
  - Preserve all untracked/gitignored local files (`local_config.json`, `GlobalMasterData/`, `data/`, etc.) and never mutate live `data/mimi.db`, `C:\[Gacha]\PriconneRe-TL`, or source DBs during verification. Never use `rm -rf` or `mktemp`.
  - Pre-existing repo-wide Ruff caveat: `Leave-it-to-Mimi` has **28 pre-existing Ruff findings** in untouched files (`src/mimi/glossary/*`, `src/mimi/workpack/*`, `tests/archive/v2v3_legacy`). Gate PRs on **scoped `ruff check --no-cache` on all touched/new files = 0 errors**, plus `pytest -q --tb=short --ignore=tests/archive` and `git diff --check`.

---

## 2. Exact Pinned Repository & Local State

| Component / Repo | Branch / Ref | Exact Pinned SHA / Version | Notes |
|---|---|---|---|
| `ImaterialC/Leave-it-to-Mimi` | `main` | `077e46b762623abe8d660102a7191e68d786c208` | **189 schema tables / 275 explicit contexts** (`schema_version = 3`), **115 pytest passed**. |
| `ImaterialC/Kyouka-Asset-Explorer-Beta` | `main` | `2bb1661fd32aec85c643ddac1e0c7cc7794491d9` | **`v1.0.136`**, **380 materialized tables** (`51` baseline + `301` Wave 1 + `28` Wave 2; `5` quarantined), `ADAPTER_SCHEMA_VERSION = 3`, `truth_version = 10071910`. |
| `ImaterialC/XUAT-for-Priconne` | `priconne/sandbox` | `9bc34f339a8111babf8703d12d83ee6415f754d3` | `PriconneBossDescFixup.dll` Rev 3 (Release build + 12 xUnit tests PASS; synchronous 2-layer literal lookup, `allowRegex=false`, `allowToken=false`). |
| Local Mimi workspace | `D:\Leave-it-to-Mimi` | *(Owner to `git checkout main && git pull` after PR #29)* | Remember to instruct Smart Agent to branch cleanly from `origin/main` @ `077e46b762623abe8d660102a7191e68d786c208`. |
| Local Kyouka derived DB | `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` | `v1.0.136` (`de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d`) | Adjacent `cdb_master_provenance.json` (`adapter_schema_version = 3`, `380/380` tables, `optional_missing_tables = []`). |
| Local Global MasterDBs | `D:\Leave-it-to-Mimi\GlobalMasterData\` | `20230330\redive_en_mask.db` + `20230220\redive_jp_mask10025900_CB36.db` | Read-only reference inputs for Global import & JP semantic-drift detection. |
| Local `PriconneRe-TL` | `C:\[Gacha]\PriconneRe-TL` | Glossary v4 at `docs\glossary`; TL root at `src\BepInEx\Translation\en\Text` | Read-only during all dev/test passes. |

### Key Pinned `ImaterialC/A` Reference Artifacts
- Umbrella Rev 2 Plan: `ImaterialC/A@7cb5cac3a5c02a7255e0fe9cb23742280b25640b` (`Mimi/Plans/2026-12-24_MIMI_380Table_And_BossDesc_Adaptation_Plan.md`)
- Owner Rev 2 Sign-Off: `ImaterialC/A@a6e53b4f349780e9794535bbac08f705b67e27bc` (`Mimi/Reviews/2026-12-24_MIMI_380Table_And_BossDesc_Plan_Rev2_Signoff.md`)
- BossDesc DLL Split Note: `ImaterialC/A@27c3e96a234297551f3828bcaf666c5817fb4d21` (`Mimi/Plans/2026-12-23_Boss_Description_Plugin_Split_And_Credits.md`)
- PR 2 Detailed Plan (template for PR 3): `ImaterialC/A@2276587a28c7cdf8d2b581dc1048d25398b5e144` (`Mimi/Plans/2026-12-24_MIMI_PR2_Gameplay_Domains_Implementation_Plan.md`)
- PR 2 Implementation & Verification: `ImaterialC/A@8409f137439ab91fc13bf11bb445e9eeb95964bf` (`Mimi/Reports/2026-12-24_MIMI_PR2_Gameplay_Domains_Implementation.md`) and `ImaterialC/A@3db69c3f4e3dc6ef6045973c42b11b625f179132` (`Mimi/Reports/2026-12-24_MIMI_PR2_Gameplay_Domains_Verification.md`)

---

## 3. Completed Milestones (Do NOT Repeat)

1. **PR 0.5 (`#26`, merged -> `83cabe78`):** Export Routing & Indexing Overhaul on 51-table baseline (`ImaterialC/A@ea454f70`).
   - Decoupled DB entity ownership (`UNIT_OWNED_TABLES` in `relations.py`) from export routing (`ownership.py`).
   - Replaced alphabetical tie-breaking with 3-tier authoritative table/field precedence (`_FIELD_AUTHORITY_RANK`, `_TABLE_AUTHORITY_RANK`, destination matching).
   - Canonical playable `unit_data.unit_name` (incl. `100000..169999` standard roster tie-break and ex-NPC promotion) permanently live in `0_MasterDB/Units/<Unit>_<ID>.txt`; sparse-unit folding disabled.
   - Dedicated domain files: `VoiceActors.txt`, `Profiles.txt`, `Locations.txt`, `Skills_Shared.txt` (incl. shared `skill_effects`), and **`GuildHouse_Shared.txt`** (Option G2: shared/unowned `room_unit_comments` only; costume-specific lines stay in `Units/`).
   - Enforced `_assert_unique_section_headers()` across all emitted files (`Z_Shared.txt` 1,999/372 -> 37/7; `Furniture.txt` 3,253/812 -> 1,633/2; 100% live key/value parity across 20,635 literals + 1,372 skill regexes).
2. **PR 1 (`#27`, merged -> `0de27ef0`):** Phase 0 Kyouka v3 Hardening + Phase 1 26 Enemies/Bosses/Combat Tables & `PriconneBossDescFixup.dll` Rev 3 Alignment (`ImaterialC/A@5ad9f7ff`).
   - `inspect_kyouka_provenance()` (`adapter_schema_version` 2/3, fail-closed hash/corrupt guards, absent-sidecar fallback), table-scoped `PRESERVE_LAST_KNOWN` + `last_snapshot_id` safety in `splitter.py`/`materialize.py`, composite/string PK hardening, `global_column` aliasing (`enemy_parameter.name_jp -> name`, `ailment_data.unknown_3 -> ailment_name`), retired dead Slice 1A F-01 guard.
   - 26 Enemy/Boss/Combat tables, enemy-only `skill_data` -> `Enemies.txt`, export-time `【スキル{0}】` -> `【スキル１】..【スキル４】` expansion (38/38 expanded, 0 raw `{0}` leaks), `BOSS_DESC_NEWLINE_PROTECTED_FIELDS`, `materialize_v4_shadow_names()` (378/378 unique Shadow names), and `mimi audit-boss-coverage`.
3. **PR `#28` (merged -> `7644b255`):** Worker Loop Efficiency & Resilience (`ImaterialC/A@d09a633a`).
   - Auto-unlink eligible temp `_out.json` after successful `worker.py step`, actionable stale-batch token error, slim `skill_effects` `act` wire payload (restores 14-skill windows), post-compaction 1-command recovery + silent-loop guidance, `line:col` + sanitized snippet on malformed JSON, combined missing/unexpected placeholder errors, and automatic `$N`/`${N}` -> `{N}` skill normalization.
4. **PR 2 (`#29`, merged -> `077e46b7`):** Phase 2A–2C Live Gameplay Domains (`ImaterialC/A@3db69c3f`).
   - Added **112 optional tables / 160 fields** (`2A: 37/54`, `2B: 12/16`, `2C: 63/90`) -> **189 schema tables / 275 explicit contexts** (`100%` parity in `contexts.py`).
   - `ownership.py`: `_LOCATION_FIELDS` (`worldmap`, `content_map_data`), `_PROFILE_DEDICATED_FIELDS` (`guild.guild_name`, `actual_unit_background.unit_name_jp`), `_GAMEPLAY_TABLE_AUTHORITY_RANK`, unified Tier-3 `>= 500` check, core-owner preservation & deterministic gameplay collision resolution.
   - `config.py` (+5 Global name exclusions), `global_masterdb.py` (`GLOBAL_QUALITY_FILTER_VERSION = 5` + login/navi popup newline guard), `validator.py` (dialogue checks on spoken fields in mixed catalogs + Caravan non-dialogue exemptions).
   - Live 380-table disposable sync PASS: 186 tables, 165,219 entries, 27,804 Global PK imports + 23,956 siblings, 396 files / 15,732 entries, 0 codec skips/conflicts/duplicate headers, 115 pytest passed.

---

## 4. Schema Ledger — What Remains Out of 380 Kyouka Tables

| Bucket | Tables | Status |
|---|---:|---|
| Baseline + PR 1 + PR 2 | **189** | **Merged in `main` @ `077e46b7`** (51 baseline + 26 Phase 1 + 112 Phase 2A–2C) |
| **Phase 3 (Events, Story Groups & Raids)** | **67** | **NEXT — PR 3** (`hatsune_*`, `shiori_*`, `seven_*`, `dear_*`, `story_data`, `event_story_data`, `tower_story_data`, `legion_*`, `sre_*`, `mre_*`, `kaiser_*`, `space_*`, `sekai_*`, `acn_*`, `empress_*`, `miroku_*`, `sfc_*`, `sd_navi_comment`; 33 overlap Global MasterDB; 4 composite PKs; ~6,661 unique strings) |
| Phase 4 (Minigames & Arcade, opt-in) | 88 | Deferred (incl. `srt_action` string PK, `bsm_mission`, `arcade_list`; exclude `srt_panel.reading`) |
| Bytecode Drama Scripts (`*_drama_script`, `*_drama`) | 28 | Held (incl. `travel_top_event_drama` — 90–95% command params; needs predicate filter) |
| Permanent Exclusions | 8 | Permanently excluded (`voice_group`, `voice_group_chara`, `skip_monster_data`, `taq_kanji_list`, `taq_necessary_word`, `taq_incorrect_word`, `equipment_enhance_rate`, `unique_equipment_enhance_rate`) |
| **Total Materialized in Kyouka v1.0.136** | **380** | (+ 5 Kyouka-quarantined tables not materialized in `master_cdb_derived.db`) |

---

## 5. Immediate Next Actions (PR 3 Execution Sequence)

1. **Draft & Commit Detailed PR 3 Implementation Plan (Lead AI, Tier 1):**
   - Create `Mimi/Plans/2026-12-24_MIMI_PR3_Events_And_Raids_Implementation_Plan.md` in `ImaterialC/A` `main` (following the structure of PR 2's plan `ImaterialC/A@2276587a`), covering:
     - Exact Phase 3 scope (`67` optional tables across `Events.txt`, `StoryTitles.txt`, and `Raids.txt` — e.g. `hatsune_*`, `shiori_*`, `seven_*`, `dear_*`, `story_data`, `event_story_data`, `tower_story_data`, `legion_*`, `sre_*`, `mre_*`, `kaiser_*`, `space_*`, `sekai_*`, `acn_*`, `empress_*`, `miroku_*`, `sfc_*`, `sd_navi_comment`).
     - Strict exclusions: keep Phase 4 Minigames (`88`), 28 bytecode drama scripts, 8 permanent exclusions, and 5 quarantined tables strictly out of PR 3.
     - Empirical live-DB checks required during implementation:
       - Exact PK columns (incl. 4 composite PKs such as `dear_chara`, `seven_contents_condition`, etc.) & `decode_literal_newline` per column.
       - Context classification in `contexts.py` (`dialogue` for spoken navi/raid commentary like `sd_navi_comment` / event navi lines; `unit_name` for speaker/character names like `dear_chara.chara_name`; `ui` for titles/missions/raid UI) + Global name exclusions & popup newline guards in `config.py` / `global_masterdb.py` (`GLOBAL_QUALITY_FILTER_VERSION = 6` if Global exclusions/guards expand).
       - `ownership.py` authority ranks (`_GAMEPLAY_TABLE_AUTHORITY_RANK` / Tier-3 `>= 500` for speaker/secondary mentions like `dear_chara.chara_name` or `sd_navi_comment.character_name`) so event/raid tables never hijack playable unit names or core catalog owners and never violate `_assert_unique_section_headers()`.
       - `validator.py` dialogue-category check (`Events` is in `_DIALOGUE_CATEGORIES` — ensure non-dialogue Phase 3 `Events` tables like mission/shop/boss-info labels are exempted from dialogue line-count warnings, mirroring `_NON_DIALOGUE_CARAVAN_TABLES` or context-driven `occ_context == "dialogue"`).
2. **Dispatch Tier 4 (Smart Agent, `Tidak perlu Plan`, stop-after-coding):**
   - Branch `feat/kyouka-v3-events-raids-p3` from `origin/main` @ `077e46b762623abe8d660102a7191e68d786c208`, attach the commit-pinned PR 3 plan URL, stop after coding + `py_compile` + read-only schema/context/live-DB column parity check, and publish handoff report to `ImaterialC/A`.
3. **Dispatch Tier 3 (Chores Agent):**
   - Author lean `tests/test_pr3_events_and_raids.py`, run disposable live 380-table sync (`extract -> materialize -> import-global -> staged export`), verify 0 conflicts / 0 duplicate headers / exact Global hits across the ~33 overlapping Phase 3 tables, run scoped `ruff` + `pytest`, commit/push `feat/kyouka-v3-events-raids-p3`, and publish verification report to `ImaterialC/A`.
4. **Lead Audit & Squash-Merge PR 3.**

---

## 6. Deferred / Unverified Items Outside PR 3 (Track, Do Not Block PR 3)

- **PC-Client Live Verification of `PriconneBossDescFixup.dll` Rev 3:** Run `Observe` mode then active mode in-game against staged `0_MasterDB/Enemies.txt` before retiring `Enemy/MobsRegex.txt` and `Enemy/ShadowRegex.txt`.
- **Owner Local Production Rollout (0% AI quota):** Once ready, run `git pull`, `.\mimi.bat auto-sync`, `.\mimi.bat auto-collect-apply`, and `mimi audit-boss-coverage` to materialize the new layout & Global imports into `PriconneRe-TL/0_MasterDB/`.
- **Optional Future Tracks:** Phase 4 Minigames (`88` tables, opt-in) and Kyouka Unity `.consttext.json` / `.uitext.json` ingestion if the owner later wants Mimi to automate static UI menus/labels outside `master.db`.
