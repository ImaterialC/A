# Canonical Glossary v4 — Persona Strength & Cross-Domain Expansion (Final Master Report)

- **Date:** `2026-12-30`
- **Repository:** `ImaterialC/PriconneRe-TL` (`docs/glossary/`)
- **Authoritative Corpus:** `D:\A\Glossary\` (`master_cdb_derived.db` + 9 story folders + CSVs)
- **Master Plan:** [2026-12-30_Glossary_v4_Persona_Strength_Expansion_Plan.md](../Plans/2026-12-30_Glossary_v4_Persona_Strength_Expansion_Plan.md)
- **Progress Ledger:** [2026-12-30_Persona_Expansion_Progress.md](../Plans/2026-12-30_Persona_Expansion_Progress.md)
- **Status:** **7 / 7 SESSIONS COMPLETE — ALL VALIDATION GATES PASS**

---

## 1. Executive Summary

Across 7 checkpointed sessions, the entire `ImaterialC/PriconneRe-TL` Canonical Glossary v4 voice database and supporting cross-domain files have been audited against the complete datamined Japanese story corpus (`D:\A\Glossary\`) and upgraded under **Strategy A (Front-Loaded Rich Persona)**:

- **Before:** `816` entries, `216` voices (many 1-line boilerplate descriptions, regex-corrupted pronouns like `余`/`うち`/`わし`/`オラ`, missing 41 speaking NPCs, missing key lore factions/real-world names/catchphrases, stale `AGENTS.md` and `04-character-voices.md`).
- **After:** **`835` active entries, `261` Grade-A character voices (`100%` of speaking canonical solo characters)**, **`0` schema/DB validation errors, `0` global persona lint errors, `0` history-continuity errors**, and `111 / 111` unit tests passing (`89` glossary + `22` GitHub scripts).
- **Zero Consumer Breakage:** `glossary.schema.json` (v3 closed projection), `tools/glossary/worker.py` wire contract, `meta.placeholder`, and `TL_NOTE_LEAK` remain strictly compatible.

---

## 2. Session 7 (FINAL) Changes — Ballot K, Cross-Domain Hardening & Doc Sync

All Ballot-K EN renderings were verified against established translations in `src/BepInEx/Translation/en/Text/` and `D:\A\Glossary\` before application:

### A. `docs/glossary/characters.json` (`367 → 376` entries; `257 → 261` voices)
- **Canon Voice Fix — `[1185]` Masaki (`マサキ`):** Replaced erroneous rogue framing with canon-verified voice: Neneka's fiercely loyal, theatrical Princess Knight (`我が主`, `ネネカさま`, `☆`) who collapses into panicked keigo when scolded and speaks with calm, measured Public Security officer poise in the real world (`真軌`).
- **Quote Alignment — `[1193]` Friendbot X Mk. II:** Replaced `Nakayoshi-bu` in audition quote with canonical `Friendship Club` (`3016`).
- **Added 9 Ballot-K Entries (`1368–1376`):**
  - `[1368]` **Sumika (`澄花`)** — `npc_name`, `context_gated`, **new Strategy A voice `sumika`** (105 lines in `EventStory_5201`, Ameth's original real-world player).
  - `[1369]` **Sumika Yukisame (`幸雨澄花`)** — `real_world_full_name` alias (`entity_id: 1368`, `auto`).
  - `[1370]` **Masaki Kuramazaki (`狂真咲真軌`)** — `real_world_full_name` alias (`entity_id: 1185`, `auto`).
  - `[1371]` **Masaki (`真軌`)** — `real_world_given_name` alias (`entity_id: 1185`, `context_gated`, 113 lines in Arc 3).
  - `[1372]` **Yakumo Kurotsuchi (`黒土夜雲`)** — `real_world_full_name` alias (`entity_id: 1051` Arachne, `auto`).
  - `[1373]` **Yakumo (`夜雲`)** — `real_world_given_name` alias (`entity_id: 1051` Arachne, `context_gated`, 38 lines).
  - `[1374]` **Friendbot X (`なかよしＸ`, alias `なかよしX`)** — `npc_name`, `prompt_only`, **new Strategy A voice `friendbot_x`** (83 corpus lines; chaotic trash-talking giant Friendship Club robot, distinct from `1193` Mk. II).
  - `[1375]` **Agent V (`エージェントV`, alias `エージェントＶ`)** — `npc_name`, `prompt_only`, **new Strategy A voice `agent_v`** (51 lines in `EventStory_5132`; deadpan `我々` MiB-style operative).
  - `[1376]` **Agent Q (`エージェントQ`, alias `エージェントＱ`)** — `npc_name`, `prompt_only`, **new Strategy A voice `agent_q`** (42 lines in `EventStory_5132`; smooth `僕` MiB-style partner).

### B. `docs/glossary/terms.json` (`117 → 123` entries)
- **Updated `[4055]` One-Eyed Devil (`隻眼の悪魔`):** Added `aliases_jp: ["隻眼の悪魔（ワンアイドデビル）"]` (closing the last canon-lore `glossary_detail` gap).
- **Added 6 Ballot-K `prompt_only` Entries (`4251–4256`):**
  - `[4251]` **Amalgam Trading (`アマルガム貿易`)** — `faction`, `warning`, `avoid: ["Amalgam Trade"]` (39 Arc 2 mentions).
  - `[4252]` **Eternal Society (`エターナル・ソサエティ`)** — `faction`, `warning`.
  - `[4253]` **Foggy, the Great Evoker Spirit (`記憶の大精霊フォギー`, alias `フォギー`)** — `world`, `advisory`.
  - `[4254]` **Black Wind Spirit (`黒い風の精`, alias `黒い風の精霊`)** — `world`, `advisory` (66 mentions).
  - `[4255]` **Ueki-chan (`うえきちゃん`)** — `world`, `warning`, `avoid: ["Uekichan"]` (84 mentions).
  - `[4256]` **Toy King Jr. (`トイキングJr.`)** — `world`, `advisory` (41 mentions).

### C. `docs/glossary/nicknames.json` (`111 → 115` entries)
- **Hardened `[2008]` Hide-sai (`ヒデサイ`):** Added `"whiz-boy"` and `"Whiz-boy"` to `avoid` to block Crunchyroll localization drift.
- **Annotated `[2042]` Kishi-dono (`騎士殿`):** Documented Nephi Nela's vocative `騎士殿や`.
- **Added 4 Ballot-K `prompt_only` Entries (`2112–2115`):**
  - `[2112]` **Dark Onee-chan (`闇のお姉ちゃん`)** — `persona` alias of `1080` Shizuru.
  - `[2113]` **Chosu~ (`ちょす`, aliases `ちょっす`, `ちょす～`, `ちょす〜`)** — `catchphrase` (`Suzuna`).
  - `[2114]` **Moni-kawa (`もにカワ`)** — `catchphrase` (`Suzuna`).
  - `[2115]` **Thou (`お前さま`)** — `catchphrase` (`Nephi Nela`, 160 corpus hits).

### D. `docs/glossary/rules.json` & Repo Proofreader Docs
- `docs/glossary/rules.json`: Bumped `meta.updated_at` to `"2026-12-30"` (guardrails & placeholder schema untouched).
- `AGENTS.md`: Replaced stale `docs/glossary/glossary.json` link with `docs/glossary/manifest.json`.
- `.agent/rules/04-character-voices.md`: Updated Quick Reference Matrix (fixed Pecorine, Kasumi, Suzuna markers; added Nephi Nela, Neneka, Ameth, Sheffy; expanded dual-mode register guidance).

---

## 3. Cumulative Tooling & Session Rollup

- **New Read-Only Corpus Miner & Linter:** `tools/glossary/audit_voices.py` (boundary-safe Japanese pronoun/marker verification against `D:\A\Glossary\` + automated Strategy A persona-strength linter).
- **Session Reports:**
  - [Session 1 — Benchmark & 8 Core Guilds (27)](2026-12-30_Session1_Persona_Benchmark_Report.md)
  - [Session 2 — 8 Classic Arc 1 Guilds (33)](2026-12-30_Session2_Classic_Guilds_Report.md)
  - [Session 3 — Arc 2–4 Guilds & Story-Heavy Solos (35)](2026-12-30_Session3_Arc2to4_Playables_Report.md)
  - [Session 4 — Remaining Arc 3–4 Solos & Collabs — 130/130 Playables (35)](2026-12-30_Session4_Playable_100Pct_Milestone_Report.md)
  - [Session 5 — Non-Playable Main Cast & Antagonists (35 + 7 silent)](2026-12-30_Session5_MainCast_Antagonists_Report.md)
  - [Session 6 — All 92 Named NPCs (51 repairs + 41 new voices)](2026-12-30_Session6_Named_NPCs_100Pct_Report.md)

---

## 4. Final End-to-End Verification Evidence

| Gate | Command | Result |
| :--- | :--- | :--- |
| **Schema + Supported-Data + DB** | `python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:/A/Glossary/master_cdb_derived.db` | **PASS** (`835 entries, 261 voices, 10 honorific slots, DB checked`, `0` err, `0` warn) |
| **Global Persona Strength Lint** | `python tools/glossary/audit_voices.py --corpus D:/A/Glossary --lint` | **PASS** (`268 chars: 261 voiced, 7 unvoiced` — **`0 error(s)`**, `6` info warnings solely for confirmed 0-line entries `1162–1165, 1170, 1175`) |
| **Published ID Continuity** | `validate_glossary_history.py` (`HEAD` vs current `catalog.rule_view`) | **PASS** (`RC 0`, `0` errors, `42` expected review notices: `41` new `voice_id` links + `1` `aliases_jp` on `4055`) |
| **Corpus Gap Census** | `python tools/glossary/audit_corpus_gaps.py --db D:/A/Glossary/master_cdb_derived.db --corpus D:/A/Glossary` | **PASS** (`885` JP surfaces; `0` dungeon/quest/travel/race/role gaps; `glossary_detail` `10 → 9` generic nouns; unmatched speakers `>=50` `151 → 147`) |
| **Glossary Unit Tests** | `python -m unittest discover -s tools/glossary` | **PASS** (`Ran 89 tests — OK (skipped=1)`) |
| **CI/Repo Script Unit Tests** | `python -m unittest discover -s .github/scripts` | **PASS** (`Ran 22 tests — OK`) |
| **Worker Engine Smoke Replay** | `GlossaryPlaceholderEngine.from_file('docs/glossary')` (`substitute` + `verify_and_restore` across 9 voices) | **PASS** (`835` entries / `261` voices projected cleanly) |

---

## 5. Ecosystem Handoff Notices Published

- **Leave-it-to-Mimi:** [Mimi/Comms/2026-12-30_Glossary_v4_Persona_Expansion_Notice.md](../../Mimi/Comms/2026-12-30_Glossary_v4_Persona_Expansion_Notice.md)
- **Misora-Editor:** [Misora/Comms/2026-12-30_Glossary_v4_Persona_Expansion_Notice.md](../../Misora/Comms/2026-12-30_Glossary_v4_Persona_Expansion_Notice.md)
- **Yuni-s-Lexicon:** [Yuni-s-Lexicon/Comms/2026-12-30_Glossary_v4_Persona_Expansion_Notice.md](../../Yuni-s-Lexicon/Comms/2026-12-30_Glossary_v4_Persona_Expansion_Notice.md)

---

[HANDOFF: READY FOR TESTING & CHORES]
- Changes: `docs/glossary/characters.json` (`261` Strategy A voices, `+9` Ballot-K entries `1368–1376`, `1185` Masaki fix), `docs/glossary/terms.json` (`+6` Ballot-K entries `4251–4256`, `4055` alias), `docs/glossary/nicknames.json` (`+4` Ballot-K entries `2112–2115`, `2008` `whiz-boy` avoid, `2042` note), `docs/glossary/rules.json` (`meta.updated_at: 2026-12-30`), `tools/glossary/audit_voices.py` (new corpus miner/linter), `AGENTS.md`, `.agent/rules/04-character-voices.md`.
- Test Focus: Real-world prompt-injection A/B checks in `Leave-it-to-Mimi` and `Misora-Editor` (especially contrasting voices like Kyaru / Suzuna / Nephi Nela / Masaki / Friendbot X / Agent V & Q), plus optional Misora `prompt_builder.py` cap raise (`40/100/160` → `60/180/350` + 8 markers).
- Remaining Chores: Review and commit local changes in `ImaterialC/PriconneRe-TL` (note: pre-existing local edits in `tools/glossary/test_unit_name_composer.py` and `tools/glossary/test_validate_glossary.py` were intentionally left untouched), and sync downstream consumer repos (`Leave-it-to-Mimi`, `Misora-Editor`, `Yuni-s-Lexicon`).
- Report: https://github.com/ImaterialC/A/blob/main/PriconneRe-TL/Reports/2026-12-30_Glossary_v4_Persona_Expansion_Complete.md
