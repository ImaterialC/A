# Canonical Glossary v4 — Multi-Session Persona Expansion Progress Ledger

- **Master Plan:** [2026-12-30_Glossary_v4_Persona_Strength_Expansion_Plan.md](2026-12-30_Glossary_v4_Persona_Strength_Expansion_Plan.md)
- **Approved Architecture:** **Strategy A — Front-Loaded Rich Persona** (`calls_yuuki ≤ 45`, `tone`: `115–165c` w/ opening clause `≤ 100c`, `tl_guidance`: `220–340c` w/ 2 contrasting `“...”` quotes & `Avoid:`, `first_person_jp`: `1–4`, `speech_markers_jp`: `6–8` verified `>0` corpus hits, `worker.py` wire payload untouched).
- **Linter & Miner Tool:** `tools/glossary/audit_voices.py` (uses `D:\A\Glossary\` + `master_cdb_derived.db`).

---

## Session Tracker

| Session | Scope | Target Count | Status | Report |
| :--- | :--- | ---: | :--- | :--- |
| **Session 1** | Tooling `audit_voices.py` + 8 Core Playable Guilds (Gourmet Guild, Twinkle Wish, Little Lyrical, Sarendia, Caon, Labyrinth, Nakayoshi-bu, Lucent) | **27** | **DONE** (`0` lint err/warn) | [2026-12-30_Session1_Persona_Benchmark_Report.md](../Reports/2026-12-30_Session1_Persona_Benchmark_Report.md) |
| **Session 2** | 8 Classic Arc 1 Guilds (Weissflügel, Diabolos, Twilight Caravan, NIGHTMARE, Mercurius, Elizabeth Park, Forestier, Carmina) | **33** | **DONE** (`0` lint err/warn) | [2026-12-30_Session2_Classic_Guilds_Report.md](../Reports/2026-12-30_Session2_Classic_Guilds_Report.md) |
| **Session 3** | Arc 2–4 Guilds (Alter Maiden, Rage Legion, Dragon's Nest, Alces, Bandy Sisters, Richmond, Geo Theogonia) + 18 Solo Arc 1–4 Playables (incl. `Nephi Nela`, `Ameth`, `Kaiser Insight`, `Neneka`, `Muimi`, `Eris`) | **35** | **DONE** (`0` lint err/warn) | [2026-12-30_Session3_Arc2to4_Playables_Report.md](../Reports/2026-12-30_Session3_Arc2to4_Playables_Report.md) |
| **Session 4** | Remaining 15 Arc 3–4 Solo + 20 Collab Playables (**`130/130` Playable Milestone!**) | **35** | **DONE** (`0` lint err/warn) | [2026-12-30_Session4_Playable_100Pct_Milestone_Report.md](../Reports/2026-12-30_Session4_Playable_100Pct_Milestone_Report.md) |
| **Session 5** | 42 Non-Playable Main Cast & Antagonists (`35` stub overhauls + `7` unvoiced cast triage, excl. silent `Yuuki`) | **42** | **NEXT** | — |
| **Session 6** | 92 Named NPCs (`51` corrupted/boilerplate repairs + `41` unvoiced speaking NPCs) | **92** | PENDING | — |
| **Session 7** | Ballot K (new named speakers & missing factions/terms), `nicknames.json` hardening (`whiz-boy`, `お前さま`, `ちょっす～`, `隻眼の悪魔`), `AGENTS.md` + `04-character-voices.md`, Misora cap-raise notice & final ecosystem handoffs | Cross-domain | PENDING | — |

---

## Completed IDs (130 / 264 Solo Characters; **130 / 130 Playables — 100%!**)

- **Session 1 (27):** `1001, 1003, 1023, 1028, 1029, 1030, 1033, 1034, 1035, 1038, 1040, 1049, 1057, 1065, 1066, 1073, 1078, 1080, 1085, 1086, 1100, 1105, 1108, 1110, 1112, 1117, 1123`
- **Session 2 (33):** `1002, 1012, 1024, 1027, 1031, 1032, 1039, 1043, 1044, 1045, 1050, 1055, 1063, 1079, 1082, 1084, 1089, 1090, 1091, 1093, 1094, 1095, 1098, 1099, 1106, 1107, 1111, 1114, 1115, 1118, 1124, 1126, 1130`
- **Session 3 (35):** `1004, 1005, 1006, 1007, 1008, 1009, 1010, 1011, 1013, 1014, 1015, 1016, 1017, 1020, 1025, 1036, 1041, 1058, 1059, 1064, 1068, 1069, 1072, 1088, 1096, 1097, 1101, 1102, 1103, 1104, 1113, 1119, 1122, 1132, 1135`
- **Session 4 (35):** `1022, 1042, 1046, 1048, 1051, 1052, 1054, 1056, 1060, 1061, 1062, 1067, 1070, 1071, 1074, 1075, 1076, 1077, 1081, 1083, 1092, 1109, 1116, 1120, 1125, 1127, 1128, 1129, 1131, 1133, 1134, 1136, 1137, 1191, 1192`

## Next Session Quickstart (Session 5 — 42 Non-Playable Main Cast & Antagonists)

- **Session 5 IDs (42; 35 voiced stubs + 6 unvoiced story cast + `1026` silent Yuuki):**
  `1018,1019,1021,1026,1037,1047,1053,1087,1121,1158,1159,1160,1161,1162,1163,1164,1165,1166,1167,1168,1169,1170,1171,1172,1173,1174,1175,1176,1177,1180,1181,1182,1183,1184,1185,1186,1187,1188,1189,1190,1193,1194`

```powershell
# 1. Mine fresh corpus dossiers for Session 5 (42 non-playable main cast)
python tools/glossary/audit_voices.py --corpus D:\A\Glossary --only-ids "1018,1019,1021,1037,1047,1053,1087,1121,1158,1159,1160,1161,1162,1163,1164,1165,1166,1167,1168,1169,1170,1171,1172,1173,1174,1175,1176,1177,1180,1181,1182,1183,1184,1185,1186,1187,1188,1189,1190,1193,1194" --mine-out session5_dossiers.json

# 2. Verify after editing docs/glossary/characters.json
python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\A\Glossary\master_cdb_derived.db
python tools/glossary/audit_voices.py --corpus D:\A\Glossary --lint --only-ids "1018,1019,1021,1037,1047,1053,1087,1121,1158,1159,1160,1161,1162,1163,1164,1165,1166,1167,1168,1169,1170,1171,1172,1173,1174,1175,1176,1177,1180,1181,1182,1183,1184,1185,1186,1187,1188,1189,1190,1193,1194"
python -m unittest discover -s tools/glossary
python -m unittest discover -s .github/scripts
```
