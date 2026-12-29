# Canonical Glossary v4 — Comprehensive Expansion Plan (Terms, Locations & NPCs)

- **Date:** 2026-12-29
- **Target Repository:** `ImaterialC/PriconneRe-TL` (`master` @ `093d66d40fa84049bc32a03f54d284519525586a`, plus local uncommitted `Wyrm` → `Wurm` working tree)
- **Authoritative Corpus:** `D:\A\Glossary\` (`ImaterialC/A/Glossary`: `master_cdb_derived.db` + 9 story directories + `ConstText`/`UIText` + CSVs)
- **Status:** **PROPOSED PLAN (awaiting owner approval; no source files modified)**

## Goal Description

Auditing `docs/glossary/` (Canonical Glossary v4) against the authoritative extracted game corpus in `D:\A\Glossary\` (`master_cdb_derived.db` + 9 story directories + `ConstText`/`UIText` + CSVs) confirms severe coverage gaps across **Locations**, **Terms/Lore**, and **NPCs**:

| Domain | Current `docs/glossary/` | Authoritative Gap in `D:\A\Glossary` | Remaining ID Capacity |
| :--- | ---: | :--- | ---: |
| **Locations** (`locations.json`) | **4** (`4001–4004`) | **83** Main Quest areas (`quest_area_data`), **11** Dungeons (`dungeon_area`), **3** Travel areas (`travel_area_data`), **4** Mirage Nemesis areas, **7** Worldmaps (incl. `エルピス島`), **10+** `glossary_detail` places (`ヴェリオ火山`, `エルフの森`, `黄昏の都`, `トーゴク`, etc.), plus **12** existing location entries currently misfiled in `terms.json` without `subtype: "location"` | `939` free (`4061–4999`, shared with terms) |
| **Terms & Lore** (`terms.json`) | **56** (`4005–4060`, incl. 12 locations) | **54 / 81 (67%)** of official in-game `glossary_detail` entries are missing (including core lore: `アストルム`, `エルフ族`, `ヒューマン族`, `魔族`, `獣人（ビースト）族`, `ルピ`, `ロスト`, `ランドソル王家`, `アクドーイ商会`, `ウィスタリア家`), plus **117** high-frequency `『...』` story lore terms (`freq ≥ 10`) and core UI/battle mechanics (`ConstText`, `talent`, `ailment_data`) | `939` free (`4061–4999`, shared with locations) |
| **NPCs & Aliases** (`characters.json`) | **194** (`1001–1194`, only **3** tagged `npc_*` + ~35 Ballot H/I NPCs + **9** real-world names) | **93** non-generic `MainStory` speakers (`freq ≥ 10`) and **196** non-generic `EventStory` speakers (`freq ≥ 20`) are missing — comprising: (a) major recurring named NPCs (`モーラ` 685 lines, `マリア` 406, `アンチビースト` 327, `ラフィ` 321, `スバル` 315, `ジャック` 285, `カガミ` 283, `ラジニカーント` 235, `霊界の王` 242, `ユースティアナ` 143, `オルロック伯爵` 115, `ゾラ` 51, `クレア` 188, etc.), (b) dozens of real-world names of playable characters (`優衣`, `咲恋`, `怜`, `静流`, `鏡華`, `深月`, `栞`, `撫瑠無`, `燐人`, `真軌`, `魅空`, etc.), and (c) recurring event personas (`ラブリー★モニカ`, `ミスティ★カスミ`, `イオ・ノワール`, etc.) | `805` free (`1195–1999`) |

`tools/glossary/worker.py` is **strictly line-scoped** (`payload()` only serializes entries matched in the current batch), so expanding coverage will not inflate per-line AI prompt token budgets when matching modes (`prompt_only` vs `context_gated` vs `auto`), `jp_exclude` guards, and candidate-conflict checks are applied cleanly.

Cross-checking `src/BepInEx/Translation/en/Text/0_MasterDB/` confirms that **81/81** `glossary_detail` titles, **11/11** `dungeon_area` names, and **83/83** `quest_area_data` names already have existing English translations in the repo (with minor inconsistencies such as `Flora Lake` vs `Flora Lakeside` and `Iris Woodlands` vs `Iris Forest`).

---

## Hard Invariants (Non-Negotiable)

1. **Published IDs are immutable:** No existing ID may be deleted or reassigned. Reclassification preserves integer IDs.
2. **Schema v4 & `CONTRACT.md` stay untouched:** No changes to `glossary.schema.json`, `meta.placeholder`, `TL_NOTE_LEAK`, or `tools/glossary/glossary_placeholder.py` reference semantics.
3. **Zero false-positive masking:** New locations, lore terms, and ambiguous short NPC/real-world names default to **`mode: "prompt_only"`** (or **`"context_gated"`** for verified real-world names/NPCs), never blindly `"auto"`, unless collision-audited across the full corpus with `gender_status: "verified"`.
4. **Zero generic speaker bloat:** Generic/unnamed speaker labels (`ナレーション`, `？？？`, `男性１`, `女性`, `店主`, `魔物`, `王宮騎士`, composite labels like `ペコリーヌ・コッコロ`) are excluded from `characters.json`.
5. **Preserve dirty local files:** Pre-existing local changes in `PriconneRe-TL` remain isolated and untouched.

---

## Open Decisions Requiring Owner Approval

1. **Reclassify 12 locations currently in `terms.json`** (`4023`, `4029`, `4030`, `4037`, `4039`, `4040`, `4048`, `4052`, `4054`, `4056`, `4059`, `4060`) into `locations.json` by adding `"subtype": "location"` while keeping their exact IDs (`3023` `ジオ・テオゴニア` stays in `guilds.json`).
2. **NPC inclusion threshold:**
   - **Option A (Recommended):** All named `MainStory` NPCs (`freq ≥ 5`), all named `EventStory`/`BondStory`/`GuildStory`/`TowerStory` NPCs (`freq ≥ 15` or appearing across ≥2 stories), plus all real-world names of playable characters and recurring event personas.
   - **Option B (Ultra-comprehensive):** Lower threshold to `freq ≥ 5` across all stories (~400–600 NPC entries, longer review).
3. **Event location scope:** Include all permanent/recurring locations (`worldmap`, 83 `quest_area_data`, 11 `dungeon_area`, 3 `travel_area_data`, 4 `mirage_nemesis_area`, ~15 `glossary_detail` locations, recurring Arc 1–4 landmarks); include one-off event areas only if mentioned `≥ 10` times in story text.
4. **NPC `voice` profiles:** Add embedded `voice` blocks only for major recurring NPCs (`freq ≥ 50` or Arc 1–4 main cast); keep minor NPCs as identity + `notes`.
5. **Conflict resolution (Ballot J):** Auto-queue entries with 100% consistent `0_MasterDB` + story EN precedent; present only conflicting or untranslated candidates in a concise **Ballot J** report in `ImaterialC/A` before applying to `docs/glossary/`.

---

## Execution Waves

### Phase 1: Deterministic Corpus Mining & Evidence Census (Read-Only)
- Run read-only Python miners across `D:\A\Glossary\` and `src/BepInEx/Translation/en/Text/` and publish `PriconneRe-TL/Reports/2026-12-29_Glossary_v4_Gap_Census.md` (+ Ballot J for conflicts/new coinages):
  - Full location inventory (83 quest areas, 11 dungeons, 3 travel areas, 4 mirage areas, 7 worldmaps, `glossary_detail`, story landmarks).
  - Full 54-row missing `glossary_detail` audit + high-frequency `『...』` story terms + core UI/mechanic terms (`ConstText`, `talent`, `unit_role_type`, `ailment_data`).
  - Partition of 3,896 unmatched speakers into Named NPCs, Real-World Playable Aliases, Event Personas, and Excluded Generics.
  - Substring/overlap collision audit (`jp_exclude` requirements against all 442 existing entries).

### Wave A: Locations & Official In-Game Glossary (`docs/glossary/locations.json`, `docs/glossary/terms.json`)
- Move the 12 approved location entries (`4023`–`4060`) to `locations.json` with `"subtype": "location"` (same IDs).
- Add new locations (`4061+`) covering world regions, 10 named dungeons, 83 stripped Main Quest areas, travel/mirage areas, `glossary_detail` places, and recurring Arc 1–4 landmarks.
- Add verified missing `glossary_detail` lore, four races, noble houses/factions/organizations, Arc 1–4 cosmology terms, and core UI/battle mechanics to `terms.json`.

### Wave B: Named NPCs, Real-World Names & Event Personas (`docs/glossary/characters.json`, `docs/glossary/nicknames.json`)
- Add verified Named NPCs (`1195+`, `subtype: "npc_name"`) with corpus-verified `gender`/`pronoun`/`gender_status` and embedded `voice` profiles for major recurring NPCs.
- Add missing real-world names of playable characters (`subtype: "real_world_given_name"` / `"real_world_full_name"`, `entity_id`, `surface_role: "alias"`, e.g. `撫瑠無` → `1006` Wurm, `燐人` → `1027` Lind, `優衣`, `咲恋`, `怜`, etc.) with collision-safe modes and `jp_exclude`.
- Add recurring event/alter personas and missing canonical epithets/titles in `nicknames.json` (`2101+`).

### Wave C: Guardrails, Metadata & Optional Hygiene (`docs/glossary/rules.json`, `docs/glossary/guilds.json`, `.agent/`)
- Update `rules.json` (`meta.updated_at` + new `protected_contexts` bullets; keep `meta.placeholder` and `TL_NOTE_LEAK` byte-for-byte unchanged).
- Optional follow-up: update stale `.agent/` references from retired `docs/glossary/glossary.json` to v4 (`docs/glossary/manifest.json`).

---

## Verification Plan

Run after every wave from `ImaterialC/PriconneRe-TL` root:

```powershell
python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\A\Glossary\master_cdb_derived.db
python tools/glossary/validate_glossary_history.py --base <head_glossary_dir> --candidate docs/glossary
python -m unittest discover -s tools/glossary
python -m unittest discover -s .github/scripts
python -m tools.glossary.measure_context D:\A\Glossary\master_cdb_derived.db
```

Plus a worker replay smoke test over sample `MainStory`, `EventStory`, and `0_MasterDB` lines verifying zero false-positive masking and compact per-line `Assignment.payload()` budgets, followed by a consumer alignment report for `Leave-it-to-Mimi`, `Misora-Editor`, and `Yuni-s-Lexicon`.
