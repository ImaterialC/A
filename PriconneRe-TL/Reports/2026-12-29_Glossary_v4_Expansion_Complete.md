# Canonical Glossary v4 — Comprehensive Expansion & Translation Consistency Delivery Report

**Status: COMPLETE (local working tree in `ImaterialC/PriconneRe-TL` @ `b8de1bd1`, validated against `D:\A\Glossary\master_cdb_derived.db`).**

- **Date:** 2026-12-29
- **Plan Reference:** [2026-12-29_Glossary_v4_Comprehensive_Expansion_Plan.md](../Plans/2026-12-29_Glossary_v4_Comprehensive_Expansion_Plan.md)
- **Phase 1 Census:** [2026-12-29_Glossary_v4_Gap_Census.md](2026-12-29_Glossary_v4_Gap_Census.md)
- **Owner Ballot:** [2026-12-29_Ballot_J_Candidate_Review.md](2026-12-29_Ballot_J_Candidate_Review.md) (all 40 defaults `J-01`–`J-40` approved)
- **Cross-Program Handoff Notices:**
  - `Leave-it-to-Mimi`: [Mimi/Comms/2026-12-29_Glossary_v4_Expansion_Notice.md](../../Mimi/Comms/2026-12-29_Glossary_v4_Expansion_Notice.md)
  - `Misora-Editor`: [Misora/Comms/2026-12-29_Glossary_v4_Expansion_Notice.md](../../Misora/Comms/2026-12-29_Glossary_v4_Expansion_Notice.md)
  - `Yuni-s-Lexicon`: [Yuni-s-Lexicon/Comms/2026-12-29_Glossary_v4_Expansion_Notice.md](../../Yuni-s-Lexicon/Comms/2026-12-29_Glossary_v4_Expansion_Notice.md)

---

## 1. Glossary v4 Growth Summary (`docs/glossary/`)

| Domain File | Before | After | Delta | Allocated ID Range |
| :--- | ---: | ---: | ---: | :--- |
| `locations.json` | 4 | **133** | +129 (12 reclassified + 117 new) | `4001–4004`, `4023..4060` (reclassified), `4061–4177` |
| `terms.json` | 56 | **117** | +61 (-12 moved to locations + 73 new) | `4005–4058`, `4178–4250` |
| `characters.json` | 194 | **367** | +173 (+90 Named NPCs, +83 Real-World Aliases) | `1001–1367` |
| `nicknames.json` | 100 | **111** | +11 (Magical Girl/Noir personas & epithets) | `2001–2111` |
| `guilds.json` | 26 | **26** | 0 (5 dual-role location notes added) | `3001–3026` |
| `variants.json` | 62 | **62** | 0 | `5001–5062` |
| **Total Entries** | **442** | **816** | **+374 (+84.6%)** | Schema v4 (`manifest.json`), 0 breaking changes |
| **Embedded Voices** | **167** | **216** | **+49 NPC voice profiles** | Embedded on canonical NPC entries in `characters.json` |

### Key Additions
- **Locations (`133`):** All 83 Main Quest areas (`quest_area_data`), all 10 named Dungeons (`dungeon_area`), 3 Travel areas, 4 Mirage Nemesis areas, `エルピス島`, `セントールス`, `トーゴク`, `黄昏の都`, `ランドソル王城`, `ギルドハウス`, `聖テレサ女学院`, `キャッスル・オブ・パルフェ`, `glossary_detail` places, plus 12 reclassified locations from `terms.json` keeping exact published IDs.
- **Terms, Lore, Races & Mechanics (`117`):** All lore-relevant missing `glossary_detail` entries (`アストルム`, `ルピ`, `ロスト`, `ランドソル王家`, `ウィスタリア家`, `アクドーイ商会`, `ＢＢ団`, `ファントムキャッツ`, etc.), all 16 missing `unit_profile` races (`ヒューマン`, `エルフ`, `獣人族`, `魔族`, `ドラゴン族`, `鬼族`, `ウマ娘`, `機械人族`, `天使族`, `宝石兎族`, `ハーフエルフ`, `半人半竜`, `雪女`, `ダークエルフ`, `精霊`, `ゾンビ`), Arc 1–4 lore terms (`万能人形` = `Omnifork`, etc.), 8 `unit_role_type`, and `ConstText` currencies/modes.
- **NPCs & Real-World Aliases (`+173`):** 90 curated Tier 1 MainStory + Major Tier 2 Event/Bond/Recurring Named NPCs with **human-readable Story & Chapter appearances** (`Appears in: ...` inside `notes`, zero raw internal codes), 49 new NPC `voice` profiles, and 83 real-world playable character aliases (`撫瑠無` → `Wurm`, `燐人` → `Lind`, `優衣`, `咲恋`, `静流`, `鏡華`, etc.).
- **Hygiene & Tooling:**
  - `docs/glossary/rules.json`: updated `meta.updated_at` (`2026-12-29`) and added `protected_contexts` for short real-world names, homonym NPCs, and dual-role guilds; `meta.placeholder` & `TL_NOTE_LEAK` byte-for-byte unchanged.
  - `tools/glossary/audit_corpus_gaps.py`: new reusable read-only gap-audit CLI.
  - `.agent/` guide, skill, and rules updated from retired `docs/glossary/glossary.json` to v4 (`docs/glossary/manifest.json`).

---

## 2. Wave D — Audited Translation Consistency Repairs (`src/BepInEx/Translation/en/Text/`)

Applied **256 net surgical RHS-only repairs across 90 files** (strictly JP-LHS-anchored; `0` LHS edits, `0` XUnity invariant errors; `OLD_MasterDB/` and user's dirty `Happy Team M.I.C. Event.txt` untouched):
- **Locations:** `St. Theresa's Girls' Academy` (42), `Elven Forest` (20), `Themis Snowpeaks` (10), `Flora Lake` (9), `Prano Plains` (7), `Iris Woodlands` (4), `Gio Nivlhel` (4), `Gio Gehenna` (3), plus `Dorothea Wetlands`, `Propina Cape`, `Sugarbloom Crossroads`, `Marjan Coast`, `Jupiter Forest`, `Mercuria Bay Entrance`, `Skadia Mountains`.
- **Terms & Races:** `Omnifork` (18), `Umamusume` (12), `Oni` (1), `Wisteria Family` (1).
- **NPCs, Personas & Titles:** `Metamorph Regnant` (24), `Anti-Beast` (22), `Penpokorin` (21), `Petit Griffon` (13), `Hanzou` (10), `Chuuji` (6), `Last Dragon` (6), `Puck` (5 verified Re:ZERO lines; 114 shop/UI `Pack` false positives caught & reverted, and `#1221 パック` scoped to `contexts: ["dialogue"]`), `Shiny★Tomo` (4), `Lovely★Monika` (3), `Goddess of Woe` (3), `Ghost Goushin` (3), `Purely★Shiori` (2), `Rosemen` (2), `Hughes` (1), `Mad Joe` (1), `Misty★Kasumi` (1), `Stechpalm` (1).

---

## 3. Verification Results

| Gate | Result | Exact Output |
| :--- | :--- | :--- |
| `python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:/A/Glossary/master_cdb_derived.db` | **PASS** | `Validation PASSED: 816 entries, 216 voices, 10 honorific slots, DB checked (master_cdb_derived.db).` |
| `python tools/glossary/validate_glossary_history.py --base <HEAD> --candidate docs/glossary` | **PASS** | Exit 0; 12 expected `REVIEW:` findings for the 12 reclassified location IDs (`4023`–`4060`). |
| `python -m unittest discover -s tools/glossary` | **PASS** | `Ran 89 tests` / `OK (skipped=1)` |
| `python -m unittest discover -s .github/scripts` | **PASS** | `Ran 22 tests` / `OK` |
| `python tools/glossary/audit_corpus_gaps.py --db D:/A/Glossary/master_cdb_derived.db --corpus D:/A/Glossary` | **PASS** | `0 missing` on `dungeon_area`, `quest_area_data`, `travel_area_data`, `mirage_nemesis_area`, `unit_profile_races`, `unit_role_type`. |
| Worker replay smoke test (`tools.glossary.worker.Assignment`) | **PASS** | `gaps: {}`, `681` bytes payload, `0` flags on UI `Daily Jewel Pack Effect` & dialogue `Anti-Beast`/`Mora`. |
| Raw story code check in new `characters.json` / `nicknames.json` `notes` | **PASS** | `0` raw codes in all 184 newly added Wave B entries. |

---

## 4. Ecosystem Compatibility Notes (Other Sibling Programs)

- **`Kyouka-Asset-Explorer-Beta`:** Note the verified 8-table story metadata mapping documented in [2026-12-29_Glossary_v4_Gap_Census.md](2026-12-29_Glossary_v4_Gap_Census.md) (`TowerStory/` = `dear_story_data`, `SpecialStory/` = `tower_story_data`, `EventStory_52xx` = `seven_event_setting` + `seven_story_data`).
- **`XUAT-for-Priconne`:** `Other/unit_names.txt` search-alias contracts (`PriconneTLFixup.dll`) were not altered.
- **`Quria` / `Precia` / `Eris`:** No schema or manifest breaking changes; `manifest.json` v4 layout is unchanged.

---

[HANDOFF: READY FOR TESTING & CHORES]
- Changes: `docs/glossary/{locations,terms,characters,nicknames,guilds,rules}.json`, `tools/glossary/audit_corpus_gaps.py`, `.agent/{PROOFREADER_GUIDE.md,skills/priconne-proofreader/SKILL.md,rules/02-04*.md}`, and 90 `src/BepInEx/Translation/en/Text/*.txt` files (256 surgical RHS repairs).
- Test Focus: Commit/PR separation from pre-existing local working-tree edits in `ImaterialC/PriconneRe-TL`; consumer pin refresh in `Mimi`, `Misora`, and `Yuni-s-Lexicon`.
- Remaining Chores: Stage & commit glossary + Wave D changes cleanly in `ImaterialC/PriconneRe-TL` (excluding unrelated local edits), then notify consumer leads with the final merged SHA.
