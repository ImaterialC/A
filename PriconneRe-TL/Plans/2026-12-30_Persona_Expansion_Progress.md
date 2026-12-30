# Canonical Glossary v4 — Multi-Session Persona Expansion Progress Ledger

- **Master Plan:** [2026-12-30_Glossary_v4_Persona_Strength_Expansion_Plan.md](2026-12-30_Glossary_v4_Persona_Strength_Expansion_Plan.md)
- **Approved Architecture:** **Strategy A — Front-Loaded Rich Persona** (`calls_yuuki ≤ 45`, `tone`: `115–165c` w/ opening clause `≤ 100c`, `tl_guidance`: `220–340c` w/ 2 contrasting `“...”` quotes & `Avoid:`, `first_person_jp`: `1–4`, `speech_markers_jp`: `6–8` verified `>0` corpus hits, `worker.py` wire payload untouched).
- **Linter & Miner Tool:** `tools/glossary/audit_voices.py` (uses `D:\A\Glossary\` + `master_cdb_derived.db`).

---

## Session Tracker

| Session | Scope | Target Count | Status | Report |
| :--- | :--- | ---: | :--- | :--- |
| **Session 1** | Tooling `audit_voices.py` + 8 Core Playable Guilds (Gourmet Guild, Twinkle Wish, Little Lyrical, Sarendia, Caon, Labyrinth, Nakayoshi-bu, Lucent) | **27** | **DONE** (`0` lint err/warn) | [2026-12-30_Session1_Persona_Benchmark_Report.md](../Reports/2026-12-30_Session1_Persona_Benchmark_Report.md) |
| **Session 2** | 8 Classic Arc 1 Guilds (Weissflügel, Diabolos, Twilight Caravan, NIGHTMARE, Mercurius, Elizabeth Park, Forestier, Carmina) | **33** | **NEXT** | — |
| **Session 3** | Arc 2–4 Guilds (Alter Maiden, Rage Legion, Dragon's Nest, Alces, Bandy Sisters, Richmond, Geo Theogonia) + 18 Solo Arc 1–4 Playables (incl. `Nephi Nela`, `Ameth`, `Kaiser Insight`, `Neneka`, `Muimi`, `Eris`) | **35** | PENDING | — |
| **Session 4** | Remaining 15 Arc 3–4 Solo + 20 Collab Playables (`130/130` Playable Milestone) | **35** | PENDING | — |
| **Session 5** | 42 Non-Playable Main Cast & Antagonists (`35` stub overhauls + `7` new voices) | **42** | PENDING | — |
| **Session 6** | 92 Named NPCs (`51` corrupted/boilerplate repairs + `41` unvoiced speaking NPCs) | **92** | PENDING | — |
| **Session 7** | Ballot K (new named speakers & missing factions/terms), `nicknames.json` hardening (`whiz-boy`, `お前さま`, `ちょっす～`, `隻眼の悪魔`), `AGENTS.md` + `04-character-voices.md`, Misora cap-raise notice & final ecosystem handoffs | Cross-domain | PENDING | — |

---

## Completed IDs (27 / 264 Solo Characters)

- **Session 1 (27):** `1001, 1003, 1023, 1028, 1029, 1030, 1033, 1034, 1035, 1038, 1040, 1049, 1057, 1065, 1066, 1073, 1078, 1080, 1085, 1086, 1100, 1105, 1108, 1110, 1112, 1117, 1123`

## Next Session Quickstart (Session 2 — 33 Classic Guild Playables)

```powershell
# 1. Mine fresh corpus dossiers for Session 2 IDs
python tools/glossary/audit_voices.py --corpus D:\A\Glossary --only-ids "1002,1012,1024,1027,1031,1032,1039,1043,1044,1045,1050,1055,1063,1079,1082,1084,1089,1090,1091,1093,1094,1095,1098,1099,1106,1107,1111,1114,1115,1118,1124,1126,1130" --mine-out session2_dossiers.json

# 2. Verify after editing docs/glossary/characters.json
python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\A\Glossary\master_cdb_derived.db
python tools/glossary/audit_voices.py --corpus D:\A\Glossary --lint --only-ids "1001,1002,1003,1012,1023,1024,1027,1028,1029,1030,1031,1032,1033,1034,1035,1038,1039,1040,1043,1044,1045,1049,1050,1055,1057,1063,1065,1066,1073,1078,1079,1080,1082,1084,1085,1086,1089,1090,1091,1093,1094,1095,1098,1099,1100,1105,1106,1107,1108,1110,1111,1112,1114,1115,1117,1118,1123,1124,1126,1130"
python -m unittest discover -s tools/glossary
python -m unittest discover -s .github/scripts
```
