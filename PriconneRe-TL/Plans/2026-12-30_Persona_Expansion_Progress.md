# Canonical Glossary v4 — Multi-Session Persona Expansion Progress Ledger

- **Master Plan:** [2026-12-30_Glossary_v4_Persona_Strength_Expansion_Plan.md](2026-12-30_Glossary_v4_Persona_Strength_Expansion_Plan.md)
- **Approved Architecture:** **Strategy A — Front-Loaded Rich Persona** (`calls_yuuki ≤ 45`, `tone`: `115–165c` w/ opening clause `≤ 100c`, `tl_guidance`: `220–340c` w/ 2 contrasting `“...”` quotes & `Avoid:`, `first_person_jp`: `1–4`, `speech_markers_jp`: `6–8` verified `>0` corpus hits, `worker.py` wire payload untouched).
- **Linter & Miner Tool:** `tools/glossary/audit_voices.py` (uses `D:\A\Glossary\` + `master_cdb_derived.db`).

---

## Session Tracker

| Session | Scope | Target Count | Status | Report |
| :--- | :--- | ---: | :--- | :--- |
| **Session 1** | Tooling `audit_voices.py` + 8 Core Playable Guilds | **27** | **DONE** (`0` lint err/warn) | [2026-12-30_Session1_Persona_Benchmark_Report.md](../Reports/2026-12-30_Session1_Persona_Benchmark_Report.md) |
| **Session 2** | 8 Classic Arc 1 Guilds | **33** | **DONE** (`0` lint err/warn) | [2026-12-30_Session2_Classic_Guilds_Report.md](../Reports/2026-12-30_Session2_Classic_Guilds_Report.md) |
| **Session 3** | Arc 2–4 Guilds + 18 Solo Arc 1–4 Playables (incl. `Nephi Nela`, `Ameth`, `Kaiser Insight`, `Neneka`, `Muimi`, `Eris`) | **35** | **DONE** (`0` lint err/warn) | [2026-12-30_Session3_Arc2to4_Playables_Report.md](../Reports/2026-12-30_Session3_Arc2to4_Playables_Report.md) |
| **Session 4** | Remaining 15 Arc 3–4 Solo + 20 Collab Playables (**`130/130` Playable Milestone!**) | **35** | **DONE** (`0` lint err/warn) | [2026-12-30_Session4_Playable_100Pct_Milestone_Report.md](../Reports/2026-12-30_Session4_Playable_100Pct_Milestone_Report.md) |
| **Session 5** | 42 Non-Playable Main Cast & Antagonists (`35` overhauls + `7` confirmed 0-line/silent) | **42** | **DONE** (`0` lint err/warn) | [2026-12-30_Session5_MainCast_Antagonists_Report.md](../Reports/2026-12-30_Session5_MainCast_Antagonists_Report.md) |
| **Session 6A + 6B** | All **92 Named NPCs** (`51` corruption/boilerplate repairs + `41` newly authored NPC voices → **`257/257` 100% Speaking Characters at Grade A!**) | **92** | **DONE** (`0` global lint errors) | [2026-12-30_Session6_Named_NPCs_100Pct_Report.md](../Reports/2026-12-30_Session6_Named_NPCs_100Pct_Report.md) |
| **Session 7 (FINAL)** | Ballot K (newly discovered named speakers & missing factions/terms), `nicknames.json` hardening (`whiz-boy`, `お前さま`, `ちょっす～`, `隻眼の悪魔`), `AGENTS.md` + `04-character-voices.md`, Misora cap-raise notice & final ecosystem handoffs | Cross-domain + Final QA | **NEXT (FINAL)** | — |

---

## Completed Voices (**257 / 257 Speaking Canonical Solo Characters — 100%!**)

- **Sessions 1–4:** `130 / 130` Solo Playables (`100%`)
- **Session 5:** `35 / 35` Speaking Non-Playable Main Cast (`100%`) + `7` verified `0`-line/silent (`1026, 1162–1165, 1170, 1175`)
- **Session 6A + 6B:** `92 / 92` Named NPCs (`51` repaired + `41` newly voiced; total `257` voices in `docs/glossary/characters.json`)

## Next Session Quickstart (Session 7 — Final Cross-Domain Polish, Ballot K & Handoffs)

1. Present concise **Ballot K** for owner sign-off on:
   - Missing `【...】` factions (`【アマルガム貿易】` = Amalgam Trading, `【エターナル・ソサエティ】` = Eternal Society)
   - Newly discovered high-frequency named speakers & real-world aliases (`澄花` = Sumika, `真軌` = Masaki/Maki, `夜雲`/`黒土夜雲` = Yakumo / Arachne real-world alias, `闇のお姉ちゃん` = Dark Onee-chan / Shizuru Noir, `エージェントV/Q`, `なかよしＸ`, `うえきちゃん`, `記憶の大精霊フォギー`, `黒い風の精`, `トイキングJr.`)
   - `nicknames.json` hardening (`whiz-boy` avoid on `2008 ヒデサイ`, Mitsuki's `隻眼の悪魔（ワンアイドデビル）`, `お前さま`, `ちょっす～`, `もにカワ`, `[2052] 騎士` audit)
2. Update `AGENTS.md` (retire stale `glossary.json` link) and `.agent/rules/04-character-voices.md`.
3. Run final full verification suite (`validate_glossary.py`, `validate_glossary_history.py`, `audit_voices.py --lint`, `audit_corpus_gaps.py`, `unittest`) and publish final master report + consumer notices (`Mimi`, `Misora` incl. `40/100/160 → 60/180/350` cap-raise notice, `Yuni-s-Lexicon`).
