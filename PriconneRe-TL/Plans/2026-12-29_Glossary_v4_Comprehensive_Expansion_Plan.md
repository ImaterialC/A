# Canonical Glossary v4 — Comprehensive Expansion Plan v2 (Zero-Gap Blueprint)

- **Date:** 2026-12-29
- **Revision:** v2 (incorporates all 5 owner approvals + zero-code human-readable Story/Chapter NPC metadata + translation consistency repair wave + full cross-program handoff documentation + 8 newly audited blind-spot mitigations)
- **Target Repository:** `ImaterialC/PriconneRe-TL` (`master` @ `093d66d40fa84049bc32a03f54d284519525586a`)
- **Authoritative Game Corpus:** `D:\A\Glossary\` (`ImaterialC/A/Glossary`: `master_cdb_derived.db` snapshot `2026-12-25` + 9 story folders + `ConstText`/`UIText` + CSVs)
- **Status:** **READY FOR FINAL GO** *(Source repository `PriconneRe-TL` remains strictly read-only until execution approval)*

---

## Goal Description

Auditing `docs/glossary/` (Canonical Glossary v4) against `D:\A\Glossary\` and `src/BepInEx/Translation/en/Text/0_MasterDB/` confirmed major coverage gaps across **Locations**, **Terms/Lore/Races/UI**, and **NPCs & Character Real-World Aliases**:

| Domain | Current `docs/glossary/` | Authoritative Gap in `D:\A\Glossary` | Free ID Capacity |
| :--- | ---: | :--- | ---: |
| **Locations** (`locations.json`) | **4** (`4001–4004`) | **83** Main Quest areas (`quest_area_data`, 83/83 already in `0_MasterDB`), **10** named Dungeons (`dungeon_area`, 11/11 in `0_MasterDB`), **3** Travel areas, **4** Mirage Nemesis areas, **7** Worldmaps (incl. `エルピス島`), ~15 `glossary_detail` places, recurring Arc 1–4 landmarks, plus **12** existing locations misfiled in `terms.json` | `939` (`4061–4999`, shared w/ terms) |
| **Terms, Lore, Races & UI** (`terms.json`) | **56** (`4005–4060`, incl. 12 locations) | **54 / 81 (67%)** missing official `glossary_detail` entries (81/81 already in `0_MasterDB`), **10+** missing `unit_profile` races (`ドラゴン族`, `鬼族`, `機械人族`, `天使族`, `宝石兎族`, `ハーフエルフ`, `半人半竜`, `ダークエルフ`, etc.), **8** `unit_role_type` roles, **5** `talent` elements, **117** high-frequency `『...』` story lore terms (`freq ≥ 10`), and core `ConstText` currencies/systems | `939` (`4061–4999`, shared w/ locations) |
| **NPCs, Real-World Names & Personas** (`characters.json`, `nicknames.json`) | **194** (`1001–1194`) + **100** (`2001–2100`) | **93** non-generic `MainStory` speakers (`freq ≥ 10`) & **196** non-generic `EventStory` speakers (`freq ≥ 20`) missing — covering major recurring NPCs (`モーラ` 685, `マリア` 406, `アンチビースト` 327, `ラフィ` 321, `スバル` 315, `ジャック` 285, `カガミ` 283, `霊界の王` 242, `ラジニカーント` 235, `ユースティアナ` 143, `オルロック伯爵` 115, etc.), dozens of real-world character names (`優衣`, `咲恋`, `怜`, `静流`, `鏡華`, `深月`, `撫瑠無`, `燐人`, etc.), and recurring event personas (`ラブリー★モニカ`, `ミスティ★カスミ`, `イオ・ノワール`, etc.) | `805` chars (`1195–1999`), `899` nicknames (`2101–2999`) |

`tools/glossary/worker.py` is **strictly line-scoped** (`payload()` includes only entries matched on lines in the active batch), and `tools/glossary/test_*.py` contains **zero hardcoded entry/voice counts**—so expanding coverage will not break existing tests or inflate per-line AI prompt costs.

---

## Locked Owner Decisions

1. **Reclassify 12 misfiled locations** (`4023`, `4029`, `4030`, `4037`, `4039`, `4040`, `4048`, `4052`, `4054`, `4056`, `4059`, `4060`) from `terms.json` → `locations.json` by adding `"subtype": "location"` while keeping exact published IDs (`3023` `ジオ・テオゴニア` stays in `guilds.json`).
2. **Tiered NPC scope with human-readable Story & Chapter metadata (NO raw codes):**
   - Include all named `MainStory` NPCs (`freq ≥ 5`), all named `EventStory`/`BondStory`/`GuildStory`/`TowerStory`/`SpecialStory`/`ExtraStory` NPCs (`freq ≥ 15` or appearing across ≥2 stories), all real-world names of playable characters, and recurring event personas.
   - Every NPC entry records human-readable story & chapter/episode appearances resolved from DB metadata + `StoryTitles.txt` (never raw IDs like `MainStory_2030` or `EventStory_5012`).
3. **Permanent & recurring locations scope:** All `worldmap`, 83 `quest_area_data`, 10 named `dungeon_area`, 3 `travel_area_data`, 4 `mirage_nemesis_area`, `glossary_detail` places, and recurring Arc 1–4 landmarks; one-off event areas only when mentioned `≥ 10` times in story text.
4. **NPC `voice` profiles:** Embedded `voice` block for major recurring NPCs (`freq ≥ 50` or Arc 1–4 key cast); identity + structured `notes` for minor NPCs.
5. **Ballot J + Active Inconsistency Repair:** Entries with 100% consistent `0_MasterDB` + story EN precedent proceed cleanly; conflicting or untranslated items go through a concise **Ballot J**, followed by an audited consistency-repair pass on `src/BepInEx/Translation/en/Text/` where widespread drift exists.
6. **Cross-Program Handoff Documentation:** Dedicated, self-contained handoff notices in `ImaterialC/A` for every affected ecosystem program (`Mimi`, `Misora`, `Yuni-s-Lexicon`, plus broadcast summary for `Kyouka`, `Quria`, `Precia`, `Eris`, `XUAT-for-Priconne`).

---

## Blind-Spot Audit (8 Mitigated Traps)

1. **Misleading Folder Names in `D:\A\Glossary\`:**
   - `TowerStory/` (`6xxx`) is **NOT** Tower of Luna — it is **`dear_story_data` / `dear_story_detail`** (Trust / Event Side Stories).
   - `SpecialStory/` (`7xxx`) **IS** Tower of Luna (`tower_story_data` / `tower_story_detail`).
   - `EventStory_5201..5222` (22 newer events) live in **`seven_event_setting` + `seven_story_data`**, not `event_story_data`.
   - **Mitigation:** Use an 8-table Story Metadata Resolver + `0_MasterDB/StoryTitles.txt` (10,173 EN titles) so every `Appears in:` note outputs accurate human-readable Story Type, Title, and Chapter/Episode.
2. **Closed Schema (`additionalProperties: false`) for NPC Appearance Metadata:**
   - Store human-readable appearances in `"notes"` using a consistent, machine-parseable prefix (`Appears in: Main Story Arc 2 Ch. 5 (Ep. 1–4); Event "Little Lyrical Adventures" (Ep. 1–6). <role>`), keeping v3/v4 schema 100% unbroken for all consumers.
3. **Dual-Role Entities (Guild AND Location):**
   - Retain `3004`, `3013`, `3015`, `3016`, `3023` in `guilds.json` (never duplicate exact `jp` into `locations.json`); annotate dual role in `notes` and add only distinct standalone facility surfaces with `jp_exclude` guards.
4. **Homonym NPCs & Cross-Story Identity Collisions:**
   - Group candidates **per story** and inspect context before merging (`マリア`, `アリス`, `スバル`, `ジャック`, etc.); split distinct people instead of conflating them.
5. **Common Japanese Word / Substring Collisions:**
   - Protect short real-world names (`望`, `純`, `より`, `怜`, `智`, `碧`, `宙`, `光`) and lore words (`アストルム`, `ロスト`, `王宮`, `ルピ`) via `mode: "context_gated"`/`"prompt_only"`, `jp_exclude`, and `rules.json` `protected_contexts`.
6. **Honorific Suffix False-Stripping (`honorifics.json`):**
   - Scan all new entries for words naturally ending in `さん`/`くん`/`ちゃん`/`さま`/`殿` and append only needed `suffix_lexeme_excludes` (keeping the 10 fixed honorific slots unchanged).
7. **Working-Tree Isolation (`ImaterialC/PriconneRe-TL`):**
   - Keep commits/branches cleanly separated from pre-existing uncommitted `Wyrm` → `Wurm` edits and unrelated user dirty files (`storydata_5222000.unity3d`, `Happy Team M.I.C. Event.txt`, untracked assets).
8. **Ongoing Drift Prevention:**
   - Add a reusable read-only `tools/glossary/audit_corpus_gaps.py` CLI so future DB/story updates can be audited in seconds.

---

## Execution Phases & Waves

### Phase 1: Deterministic Census, Story Metadata Resolver & Ballot J (Read-Only)
- Publish `PriconneRe-TL/Reports/2026-12-29_Glossary_v4_Gap_Census.md` and `PriconneRe-TL/Reports/2026-12-29_Ballot_J_Candidate_Review.md` covering Locations, Terms/Lore/Races/UI, Tiered NPCs with human-readable Story & Chapter metadata, Homonym checks, and Collision lists.

### Wave A: Locations, Official `glossary_detail`, Races & Core Terms
- Reclassify 12 location entries (`4023`–`4060`) into `docs/glossary/locations.json` (`subtype: "location"`, same IDs).
- Add `4061+` locations (world regions, 10 named dungeons, 83 stripped Main Quest areas, travel/mirage areas, `glossary_detail` places, recurring Arc 1–4 & high-frequency event locations).
- Add verified missing `glossary_detail` lore terms, 10+ missing `unit_profile` races, Arc 1–4 cosmology terms, and core UI/battle mechanics (`unit_role_type`, `talent`, `ConstText`) to `docs/glossary/terms.json`.

### Wave B: Named NPCs, NPC Voices, Real-World Names & Event Personas
- Add verified Named NPCs (`1195+`, `subtype: "npc_name"`) to `docs/glossary/characters.json` with `Appears in:` human-readable Story & Chapter notes and embedded `voice` blocks for major recurring NPCs (`freq ≥ 50` or Arc 1–4 key cast).
- Add missing real-world names of playable characters (`entity_id` + `surface_role: "alias"`, e.g. `撫瑠無` → `1006` Wurm, `燐人` → `1027` Lind, `優衣`, `咲恋`, `怜`, etc.) and event personas.
- Add verified canonical epithets & stage codenames to `docs/glossary/nicknames.json` (`2101+`).

### Wave C: Guardrails, Honorifics, Reusable Audit Tool & `.agent/` Hygiene
- Update `docs/glossary/rules.json` (`meta.updated_at`, `protected_contexts`; keep `meta.placeholder` & `TL_NOTE_LEAK` byte-for-byte unchanged), `honorifics.json` (if needed), `guilds.json` (dual-role notes), add `tools/glossary/audit_corpus_gaps.py`, and update stale `.agent/` references to Glossary v4.

### Wave D: Audited Translation Consistency Repair (`src/BepInEx/Translation/en/Text/`)
- Scan `0_MasterDB/` and story/event files via JP-LHS-anchored matching against the newly locked canonical Locations, Terms, and NPCs; report all drifts and apply surgical RHS-only fixes with `0` LHS/XUnity violations.

### Phase 5: Cross-Program Handoff Documentation (`ImaterialC/A`)
- Publish master changelog (`PriconneRe-TL/Reports/2026-12-XX_Glossary_v4_Expansion_Complete.md`) plus dedicated consumer handoffs:
  - `Mimi/Comms/2026-12-XX_Glossary_v4_Expansion_Notice.md`
  - `Misora/Comms/2026-12-XX_Glossary_v4_Expansion_Notice.md`
  - `Yuni-s-Lexicon/Comms/2026-12-XX_Glossary_v4_Expansion_Notice.md`
  - Ecosystem notes for `Kyouka-Asset-Explorer-Beta`, `Quria`, `Precia`, `Eris`, and `XUAT-for-Priconne`.

---

## Verification Plan

```powershell
python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\A\Glossary\master_cdb_derived.db
python tools/glossary/validate_glossary_history.py --base <head_glossary_dir> --candidate docs/glossary
python -m unittest discover -s tools/glossary
python -m unittest discover -s .github/scripts
python -m tools.glossary.measure_context D:\A\Glossary\master_cdb_derived.db
```

Plus worker replay smoke tests (verifying zero false-positive masking, compact per-line payloads, and zero raw story codes in NPC `notes`) and strict XUnity invariance checks on every Wave D file edit.
