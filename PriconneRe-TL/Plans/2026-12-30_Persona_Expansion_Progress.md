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
| **Session 5** | 42 Non-Playable Main Cast & Antagonists (`35` stub overhauls complete; `6` Arc 4 refs confirmed 0 direct speaker lines + silent `Yuuki`) | **42** | **DONE** (`0` lint err/warn) | [2026-12-30_Session5_MainCast_Antagonists_Report.md](../Reports/2026-12-30_Session5_MainCast_Antagonists_Report.md) |
| **Session 6A** | 51 Existing Named NPC Voice Repairs (purge all `余`/`うち`/`わし`/`じゃな` corruptions & rewrite 4-word boilerplate) | **51** | **NEXT** | — |
| **Session 6B** | 41 Unvoiced Speaking Named NPCs (corpus-grounded new voices for `Toy King`, `Victor`, `Gordon`, `Hanzou`, `Keeper of Time`, `Goddess of Woe`, `Labyri-Θ`, `Martha`, `Spica`, `Faceless`, `Director Yatogami`, `Li Pucelle`, etc.) | **41** | PENDING | — |
| **Session 7** | Ballot K (new named speakers & missing factions/terms), `nicknames.json` hardening (`whiz-boy`, `お前さま`, `ちょっす～`, `隻眼の悪魔`), `AGENTS.md` + `04-character-voices.md`, Misora cap-raise notice & final ecosystem handoffs | Cross-domain | PENDING | — |

---

## Completed IDs (165 Voiced + 7 Verified Non-Speaking = **172 / 264 Solo Characters**)

- **Sessions 1–4 (130 Playables — 100%):** `1001–1017, 1020, 1022–1025, 1027–1036, 1038–1046, 1048–1052, 1054–1064, 1065–1079, 1080–1086, 1088–1118, 1119–1120, 1122–1137, 1191–1192`
- **Session 5 (35 Voiced Non-Playable Main Cast — 100%):** `1018, 1019, 1021, 1037, 1047, 1053, 1087, 1121, 1158, 1159, 1160, 1161, 1166, 1167, 1168, 1169, 1171, 1172, 1173, 1174, 1176, 1177, 1180, 1181, 1182, 1183, 1184, 1185, 1186, 1187, 1188, 1189, 1190, 1193, 1194`
- **Session 5 Verified Non-Speaking (7):** `1026` (Yuuki), `1162` (Methuselah), `1163` (Shera), `1164` (Ari), `1165` (Kaleid Phoenix), `1170` (Vee), `1175` (Lala)

## Next Session Quickstart (Session 6A — 51 Named NPC Repairs; Session 6B — 41 New NPC Voices)

- **Session 6A IDs (51 voiced NPCs to repair & upgrade):**
  `1138,1139,1195,1196,1197,1198,1216,1217,1218,1219,1220,1221,1222,1223,1224,1225,1226,1227,1228,1229,1230,1231,1232,1233,1234,1235,1236,1237,1238,1239,1240,1241,1242,1244,1245,1246,1247,1248,1249,1250,1251,1252,1253,1254,1255,1256,1257,1258,1259,1260,1261`
- **Session 6B IDs (41 unvoiced speaking NPCs):**
  `1199,1200,1201,1202,1203,1204,1205,1206,1207,1208,1209,1210,1211,1212,1213,1214,1215,1243,1262,1263,1264,1265,1266,1267,1268,1269,1270,1271,1272,1273,1274,1275,1276,1277,1278,1279,1280,1281,1282,1283,1284`

```powershell
# 1. Mine fresh corpus dossiers for Session 6A (51 voiced NPCs)
python tools/glossary/audit_voices.py --corpus D:\A\Glossary --only-ids "1138,1139,1195,1196,1197,1198,1216,1217,1218,1219,1220,1221,1222,1223,1224,1225,1226,1227,1228,1229,1230,1231,1232,1233,1234,1235,1236,1237,1238,1239,1240,1241,1242,1244,1245,1246,1247,1248,1249,1250,1251,1252,1253,1254,1255,1256,1257,1258,1259,1260,1261" --mine-out session6a_dossiers.json

# 2. Verify after editing docs/glossary/characters.json
python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\A\Glossary\master_cdb_derived.db
python tools/glossary/audit_voices.py --corpus D:\A\Glossary --lint
python -m unittest discover -s tools/glossary
python -m unittest discover -s .github/scripts
```
