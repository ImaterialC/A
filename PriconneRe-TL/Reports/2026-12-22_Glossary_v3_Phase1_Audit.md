# Canonical Glossary v3 — Phase 1 Read-Only Audit

**Audit date:** 2026-12-22  **Scope:** pinned source objects plus read-only A corpus snapshot. **Status labels:** VERIFIED means directly checked against the cited object/command/corpus; UNVERIFIED means the available source does not establish the claim or requires editorial review.

## VERIFIED — Inputs and isolation

- Source repository: `ImaterialC/PriconneRe-TL`, expected local HEAD `a0c905458c3fd58ac8f047494e950ef563ea257b`; worktree glossary blob `d8f9b5a6fd05b02f4984d679579dc60dd13e14c4`. No source worktree/ref command with write effects was run. The source `git diff -- docs/glossary/glossary.json` was read-only; it shows one addition: `db_ref.unit_ids = [110601, 116001, 123101, 131001]` on glossary entry 1108 (Maho).
- Baseline object: `02d224adec8900d6fce7840e304c20439d6e0df9`; extracted with `git archive` to an external temporary directory. Extracted `glossary.json` Git blob: `a10b997a4bd9b7d0e8965a2c2fcf9a77d0ee099b` (exact expected match). Candidate object: `4c47d723c25014b7df3ca2fbd90df7679500b4c2:docs/glossary/glossary.json`. Python 3.12.10 and jsonschema 4.26.0 available.
- Corpus DB: `Glossary/master_cdb_derived.db`. Initial A main pin was `4cc0a976a6aa60be4e569a1c0feda8f9903150f1`; `git pull --ff-only origin main` reported already up to date after local main had advanced to `a8f704534cf4f620bb5ce4fc5e82d3c975f73eef`. Report is being written against that current main.

## VERIFIED — Gates and data deltas

| Input | Validator (`--require-schema --require-supported-data-checks --db`) | History vs baseline | Data counts |
| --- | --- | --- | --- |
| 02d224ad clean baseline | exit 0; `Validation PASSED: 348 entries, 27 voices, 10 honorific slots, DB checked` | baseline | 348 entries / 27 voices / 2 overrides / 12 non-playable mappings |
| dirty d8f9b5a6 blob | exit 0; same validation success line as baseline | exit 0; one review: entry 1108 `db_ref` changed | 348 entries / 27 voices / 2 overrides / 12 non-playable mappings |
| candidate 4c47d723 | exit 0; `Validation PASSED: 403 entries, 42 voices, 10 honorific slots, DB checked` | exit 0; 15 review-only findings: `voice_id` changes on IDs 1004–1011, 1014–1017, 1020, 1022, and 1023; continuity pass | 403 entries / 42 voices / 2 overrides / 12 non-playable mappings |

Baseline tool suite: `python -m unittest discover -s tools/glossary -p "test_*.py" -v` exited 0: 72 tests, 1 skipped (19 non-reference expectations are specification-only), all others passed. Validator and history CLI tests emit expected fixture diagnostics while the suite remains green.

| Comparison to baseline | Entry IDs / changes | Voice delta | Override / NPU delta |
| --- | --- | --- | --- |
| dirty worktree | 0 added, 0 removed, 1 changed (ID 1108 db_ref only) | 0 | 0 / 0 |
| 4c47d723 candidate | 55 added, 0 removed, 20 changed: 15 voice_id links + 5 avoid lists | +15 | 0 / 0 |

- Dirty-vs-candidate history check: exit 1. It reports 55 errors (`Published ID ... removed; retain a tombstone instead`) for IDs 1158–1176, 2089–2096, and 4016–4043, plus 16 review findings: 15 `voice_id` changes (IDs 1004–1011, 1014–1017, 1020, 1022, and 1023) and ID 1108 `db_ref`. Thus the dirty blob passes schema/DB validation and baseline history review, but does not retain candidate-published history when compared to 4c47d723.

Candidate additions are the 55 Ballot H entries (IDs 1158–1176, 2089–2096, 4016–4043). New voice profiles: `quria, riri, wurm, lului, kanon, kururu, tia, nebbia, ho_oh, lou, naana, erika, liza, vikala, sheffy`. Avoid expansions are on IDs 3020, 3023, 4003, 4004, and 5029; see the values below.
- ID 3020 `アルケス錬金堂` / Alces Atelier: `['Alkes Atelier']` → `['Alkes Atelier', 'Alkes Alchemy Hall', 'Alkes Alchemist Hall', 'Alces Alchemy School']`
- ID 3023 `ジオ・テオゴニア` / Gio Teogonia: `['Geo Teogonia']` → `['Geo Teogonia', 'Geo-Teogonia', 'Geo-Theogonia', 'Geo Theogonía']`
- ID 4003 `ジオ・ゲヘナ` / Gio Gehenna: `['Geo Gehenna']` → `['Geo Gehenna', 'Geo-Gehenna', 'Geo-Gehena']`
- ID 4004 `ジオ・ニヴルヘル` / Gio Nivlhel: `['Geo Nivlhel']` → `['Geo Nivlhel', 'Geo Niflhel', 'Geo Niflhell', 'Geo-Niflhel', 'Geo Niflheim']`
- ID 5029 `ジオ・ゲヘナ` / Gio Gehenna: `[]` → `['Geo Gehenna', 'Geo-Gehenna', 'Geo-Gehena']`

Candidate `unit_overrides["427101"]` does **not** exist. Unit 427101 is instead covered by `non_playable_units["427101"] = {display_en: "Skull Father (Summer)", entry_id: 1139, ...}` and by entry 1139 `db_ref.unit_ids`. The DB contains the unit and profile rows. The requested “427101 override” premise is therefore not supported; the mapping is verified through the non-playable path.

## VERIFIED — DB drift and corpus census

DB schema inspected from `sqlite_master`/`PRAGMA table_info`: relevant tables are `unit_data` (465 rows, includes `guild_id`), `unit_profile` (362 rows, includes `guild`, `unit_name`), and no DB tables named `unit_overrides` or `non_playable_units` (these are glossary-owned mappings). Candidate and baseline each have 138 explicit `db_ref` unit references; zero stale IDs. Both have two overrides and 12 non-playable mappings; every mapping ID resolves in `unit_data`. Baseline and candidate DB validation both pass.

| Coverage check | Observed corpus DB | Glossary coverage / drift |
| --- | --- | --- |
| Playable base names | All normalized `unit_profile.unit_name` bases | 0 missing active character surfaces in baseline and candidate (validator pass) |
| Seasonal/alter suffixes | All suffixes from `unit_profile` and `unit_data` unit names | 0 missing active variant surfaces in baseline and candidate (validator pass) |
| Guilds | Distinct non-placeholder `unit_profile.guild` values | 0 missing active guild surfaces in baseline and candidate (validator pass) |
| Explicit db_ref IDs | 138 baseline refs; candidate same | 0 stale/missing refs; dirty-only Maho adds four valid unit IDs |
| unit_overrides | 2 entries: 112501 and 139301 | 0 missing DB unit IDs; candidate has no added override |
| non_playable_units | 12 mappings, including 427101 | 0 missing DB unit IDs; 427101 maps to entry 1139 Skull Father (Summer) |

Story corpus census covered 584 files and 387,083 physical lines across BondStory, MainStory, EventStory, GuildStory, ExtraStory, and TowerStory. Speaker matching uses exact glossary JP/alias surfaces against `speaker: dialogue` headers. For entries missing `self_ref_style`, counts below are speaker-matched dialogue lines, lines containing one or more configured first-person forms, and lines containing the speaker's own JP name in the body. Name-in-body is a proxy and can include third-person references; ambiguous cases remain review items.

| ID / EN | JP | Classification | Matched lines | 1st-person lines | Self-name lines | Example file(s) |
| --- | --- | --- | --- | --- | --- | --- |
| 1001 Kyaru | キャル | mixed | 8434 | 1635 | 24 | BondStory_1008.md, BondStory_1060.md |
| 1003 Kyouka | キョウカ | mixed | 2914 | 596 | 15 | BondStory_1036.md, BondStory_1111.md |
| 1004 Quria | クリア | mixed | 2134 | 453 | 9 | BondStory_1260.md, BondStory_1261.md |
| 1005 Riri | リリ | mixed | 2457 | 587 | 9 | BondStory_1258.md, BondStory_1260.md |
| 1006 Wurm | ヴルム | mixed | 1070 | 190 | 7 | BondStory_1265.md, BondStory_1277.md |
| 1007 Lului | ルルィ | mixed | 397 | 96 | 4 | BondStory_1369.md, BondStory_1389.md |
| 1008 Kanon | カノン | mixed | 988 | 412 | 7 | BondStory_1336.md, BondStory_1349.md |
| 1009 Kururu | クルル | mixed | 1037 | 170 | 52 | BondStory_1309.md, BondStory_1362.md |
| 1010 Tia | ティア | mixed | 1428 | 240 | 14 | BondStory_1258.md, BondStory_1260.md |
| 1011 Nebbia | ネビア | mixed | 771 | 172 | 6 | BondStory_1064.md, BondStory_1186.md |
| 1012 Illya | イリヤ | mixed | 2716 | 972 | 38 | BondStory_1044.md, BondStory_1117.md |
| 1013 Nephi Nela | ネフィ＝ネラ | mixed | 1361 | 87 | 9 | BondStory_1233.md, BondStory_1296.md |
| 1014 Ho-oh | ホウオウ | mixed | 519 | 161 | 5 | BondStory_1347.md, BondStory_1362.md |
| 1015 Lou | ルゥ | mixed | 397 | 8 | 146 | BondStory_1092.md, BondStory_1093.md |
| 1016 Naana | ナーナ | mixed | 795 | 22 | 200 | BondStory_1360.md, BondStory_1362.md |
| 1017 Erika | エリカ | mixed | 306 | 79 | 2 | BondStory_1392.md, BondStory_1393.md |
| 1018 Emi | エミィ | mixed | 172 | 62 | 3 | EventStory_5106.md |
| 1019 Euros | エウロス | mixed | 88 | 17 | 3 | BondStory_1409.md, EventStory_5222.md |
| 1020 Liza | リーザ | mixed | 748 | 215 | 3 | BondStory_1404.md, EventStory_5209.md |
| 1021 Ryuuji | リュウジ | first_person | 157 | 32 | 0 | EventStory_5144.md |
| 1022 Vikala | ビカラ | mixed | 635 | 172 | 9 | BondStory_1256.md, EventStory_5118.md |
| 1023 Sheffy | シェフィ | mixed | 4007 | 803 | 9 | BondStory_1064.md, BondStory_1180.md |
| 1024 Lima | リマ | mixed | 1707 | 475 | 170 | BondStory_1052.md, BondStory_1158.md |
| 1025 Ameth | アメス | mixed | 5100 | 842 | 20 | BondStory_1001.md, BondStory_1002.md |
| 1026 Yuuki | ユウキ | insufficient_data | 0 | 0 | 0 | — |
| 1027 Yuki | ユキ | mixed | 1598 | 758 | 12 | BondStory_1008.md, BondStory_1176.md |
| 1028 Pecorine | ペコリーヌ | mixed | 10015 | 2013 | 72 | BondStory_1008.md, BondStory_1058.md |
| 1029 Kokkoro | コッコロ | mixed | 8404 | 2041 | 50 | BondStory_1008.md, BondStory_1059.md |
| 1030 Labyrista | ラビリスタ | mixed | 1855 | 449 | 6 | BondStory_1067.md, BondStory_1068.md |
| 1031 Monika | モニカ | mixed | 2314 | 587 | 16 | BondStory_1008.md, BondStory_1053.md |
| 1032 Christina | クリスティーナ | mixed | 3210 | 902 | 94 | BondStory_1069.md, BondStory_1071.md |
| 1035 Chloe | クロエ | mixed | 2101 | 366 | 15 | BondStory_1108.md, BondStory_1162.md |
| 1036 Ranpha | ランファ | mixed | 2019 | 369 | 4 | BondStory_1181.md, BondStory_1233.md |
| 1037 Kariza | カリザ | mixed | 1003 | 180 | 1 | BondStory_1181.md, BondStory_1233.md |
| 1039 Ruka | ルカ | mixed | 2294 | 512 | 7 | BondStory_1056.md, BondStory_1131.md |
| 1040 Rei | レイ | mixed | 4091 | 969 | 31 | BondStory_1003.md, BondStory_1054.md |
| 1041 Kaiser Insight | カイザーインサイト | mixed | 1263 | 417 | 4 | BondStory_1069.md, BondStory_1320.md |
| 1042 Aira | アイラ | mixed | 960 | 213 | 13 | BondStory_1287.md, BondStory_1289.md |
| 1043 Aoi | アオイ | mixed | 3164 | 819 | 16 | BondStory_1040.md, BondStory_1107.md |
| 1044 Akari | アカリ | mixed | 1404 | 107 | 454 | BondStory_1006.md, BondStory_1022.md |
| 1045 Akino | アキノ | mixed | 2423 | 739 | 26 | BondStory_1032.md, BondStory_1144.md |
| 1046 Aglaia | アグライア | mixed | 398 | 110 | 3 | BondStory_1407.md, BondStory_1408.md |
| 1047 Azold | アゾールド | first_person | 355 | 26 | 0 | BondStory_1397.md, EventStory_5217.md |
| 1048 Anemone | アネモネ | mixed | 1377 | 151 | 3 | BondStory_1296.md, BondStory_1336.md |
| 1049 Ayane | アヤネ | mixed | 1739 | 458 | 14 | BondStory_1023.md, BondStory_1077.md |
| 1050 Ayumi | アユミ | mixed | 1745 | 506 | 20 | BondStory_1008.md, BondStory_1055.md |
| 1051 Arachne | アラクネ | mixed | 435 | 173 | 8 | BondStory_1360.md, EventStory_5210.md |
| 1052 Arisa | アリサ | mixed | 702 | 172 | 9 | BondStory_1063.md, ExtraStory_4010.md |
| 1053 Alshat | アルシャト | mixed | 431 | 108 | 5 | BondStory_1405.md, EventStory_5211.md |
| 1054 Anne | アン | mixed | 690 | 133 | 2 | BondStory_1092.md, BondStory_1093.md |
| 1055 Anna | アンナ | insufficient_data | 6 | 0 | 0 | MainStory_2115.md |
| 1056 Almond Eye | アーモンドアイ | mixed | 346 | 61 | 2 | BondStory_1411.md, BondStory_1412.md |
| 1057 Io | イオ | mixed | 1561 | 284 | 8 | BondStory_1018.md, BondStory_1101.md |
| 1058 Inori | イノリ | mixed | 3245 | 788 | 90 | BondStory_1066.md, BondStory_1165.md |
| 1059 Iroha | イロハ | mixed | 642 | 19 | 178 | BondStory_1324.md, BondStory_1325.md |
| 1060 Uzuki | ウヅキ | mixed | 310 | 90 | 3 | BondStory_1124.md, BondStory_1126.md |
| 1061 Echidna | エキドナ | mixed | 303 | 93 | 6 | BondStory_1320.md, EventStory_5152.md |
| 1062 Emilia | エミリア | mixed | 1001 | 205 | 1 | BondStory_1099.md, BondStory_1319.md |
| 1063 Eriko | エリコ | mixed | 2229 | 670 | 42 | BondStory_1027.md, BondStory_1090.md |
| 1064 Eris | エリス | mixed | 1552 | 368 | 2 | BondStory_1289.md, BondStory_1290.md |
| 1065 Kaori | カオリ | mixed | 2058 | 420 | 7 | BondStory_1014.md, BondStory_1017.md |
| 1066 Kasumi | カスミ | mixed | 3053 | 618 | 17 | BondStory_1014.md, BondStory_1122.md |
| 1067 Kazumasa | カズマサ | mixed | 373 | 83 | 4 | BondStory_1410.md, EventStory_5056.md |
| 1068 Kaya | カヤ | mixed | 2555 | 601 | 12 | BondStory_1065.md, BondStory_1166.md |
| 1069 Karin | カリン | mixed | 930 | 182 | 9 | BondStory_1008.md, BondStory_1185.md |
| 1070 Grea | グレア | mixed | 582 | 123 | 1 | BondStory_1092.md, BondStory_1093.md |
| 1071 Grace | グレイス | mixed | 1206 | 253 | 38 | BondStory_1330.md, BondStory_1331.md |
| 1072 Creditta | クレジッタ | mixed | 2278 | 536 | 34 | BondStory_1180.md, BondStory_1211.md |
| 1073 Kurumi | クルミ | mixed | 1639 | 435 | 11 | BondStory_1021.md, BondStory_1077.md |
| 1074 Croce | クローチェ | mixed | 1566 | 354 | 38 | BondStory_1264.md, BondStory_1265.md |
| 1075 Gold Ship | ゴールドシップ | mixed | 261 | 52 | 5 | BondStory_1410.md, EventStory_5221.md |
| 1076 Sakura | サクラ | mixed | 229 | 76 | 11 | BondStory_1361.md, ExtraStory_4014.md |
| 1077 Satsuki | サツキ | mixed | 607 | 111 | 4 | BondStory_1359.md, EventStory_5209.md |
| 1078 Saren | サレン | mixed | 3866 | 903 | 64 | BondStory_1025.md, BondStory_1028.md |
| 1079 Shiori | シオリ | mixed | 2815 | 700 | 7 | BondStory_1012.md, BondStory_1038.md |
| 1081 Shinatsu | シナツ | mixed | 982 | 233 | 6 | BondStory_1288.md, BondStory_1289.md |
| 1082 Shinobu | シノブ | mixed | 1890 | 368 | 9 | BondStory_1031.md, BondStory_1081.md |
| 1083 Djeeta | ジータ | mixed | 1252 | 263 | 9 | BondStory_1057.md, BondStory_1255.md |
| 1084 Jun | ジュン | mixed | 2454 | 666 | 16 | BondStory_1047.md, BondStory_1136.md |
| 1086 Suzume | スズメ | mixed | 2049 | 461 | 27 | BondStory_1025.md, BondStory_1077.md |
| 1087 Zane | ゼーン | first_person | 368 | 53 | 0 | BondStory_1064.md, BondStory_1398.md |
| 1088 Sono | ソノ | mixed | 747 | 132 | 11 | BondStory_1324.md, BondStory_1325.md |
| 1089 Tamaki | タマキ | mixed | 1978 | 371 | 22 | BondStory_1046.md, BondStory_1079.md |
| 1090 Chika | チカ | mixed | 2024 | 552 | 13 | BondStory_1029.md, BondStory_1042.md |
| 1091 Tsumugi | ツムギ | mixed | 2594 | 580 | 10 | BondStory_1029.md, BondStory_1054.md |
| 1092 Daring Tact | デアリングタクト | first_person | 283 | 60 | 0 | BondStory_1413.md, EventStory_5221.md |
| 1093 Tomo | トモ | mixed | 2221 | 537 | 17 | BondStory_1037.md, BondStory_1143.md |
| 1095 Ninon | ニノン | mixed | 2075 | 423 | 62 | BondStory_1008.md, BondStory_1030.md |
| 1096 Nea | ネア | mixed | 1330 | 159 | 15 | BondStory_1233.md, BondStory_1296.md |
| 1097 Neneka | ネネカ | mixed | 1604 | 426 | 8 | BondStory_1052.md, BondStory_1069.md |
| 1098 Nozomi | ノゾミ | mixed | 2858 | 672 | 23 | BondStory_1029.md, BondStory_1116.md |
| 1100 Hiyori | ヒヨリ | mixed | 3581 | 758 | 44 | BondStory_1001.md, BondStory_1087.md |
| 1101 Fio | フィオ | mixed | 472 | 106 | 7 | BondStory_1230.md, BondStory_1317.md |
| 1102 Fubuki | フブキ | mixed | 1110 | 288 | 21 | BondStory_1301.md, BondStory_1302.md |
| 1103 Precia | プレシア | mixed | 2061 | 69 | 6 | BondStory_1260.md, BondStory_1261.md |
| 1104 Homare | ホマレ | mixed | 2618 | 502 | 16 | BondStory_1064.md, BondStory_1066.md |
| 1105 Makoto | マコト | mixed | 2695 | 598 | 13 | BondStory_1002.md, BondStory_1043.md |
| 1106 Matsuri | マツリ | mixed | 2334 | 597 | 20 | BondStory_1005.md, BondStory_1141.md |
| 1107 Mahiru | マヒル | mixed | 1982 | 74 | 7 | BondStory_1033.md, BondStory_1097.md |
| 1109 Mio | ミオ | mixed | 292 | 51 | 10 | BondStory_1125.md, BondStory_1126.md |
| 1110 Misaki | ミサキ | mixed | 1627 | 441 | 10 | BondStory_1050.md, BondStory_1083.md |
| 1111 Misato | ミサト | mixed | 1645 | 251 | 9 | BondStory_1015.md, BondStory_1098.md |
| 1112 Misogi | ミソギ | mixed | 1793 | 34 | 475 | BondStory_1004.md, BondStory_1036.md |
| 1113 Misora | ミソラ | mixed | 2694 | 529 | 13 | BondStory_1181.md, BondStory_1182.md |
| 1114 Mitsuki | ミツキ | mixed | 1845 | 393 | 12 | BondStory_1051.md, BondStory_1175.md |
| 1115 Mifuyu | ミフユ | mixed | 1732 | 380 | 7 | BondStory_1034.md, BondStory_1048.md |
| 1116 Miho | ミホ | mixed | 392 | 86 | 1 | BondStory_1392.md, BondStory_1393.md |
| 1119 Muimi | ムイミ | mixed | 2062 | 567 | 13 | BondStory_1061.md, BondStory_1147.md |
| 1120 Medusa | メドゥーサ | mixed | 649 | 151 | 6 | BondStory_1332.md, BondStory_1336.md |
| 1121 Melissa | メリッサ | mixed | 306 | 70 | 13 | EventStory_5213.md, EventStory_5215.md |
| 1122 Yamato | ヤマト | mixed | 843 | 164 | 2 | BondStory_1300.md, BondStory_1302.md |
| 1123 Yui | ユイ | mixed | 4073 | 853 | 9 | BondStory_1002.md, BondStory_1043.md |
| 1124 Yukari | ユカリ | mixed | 2104 | 428 | 31 | BondStory_1034.md, BondStory_1146.md |
| 1125 Yukino | ユキノ | mixed | 646 | 8 | 5 | BondStory_1358.md, EventStory_5209.md |
| 1126 Yori | ヨリ | mixed | 1618 | 358 | 13 | BondStory_1006.md, BondStory_1022.md |
| 1127 Lyrael | ライラエル | mixed | 1908 | 430 | 9 | BondStory_1264.md, BondStory_1265.md |
| 1128 Lucky Lilac | ラッキーライラック | mixed | 356 | 65 | 1 | BondStory_1410.md, BondStory_1412.md |
| 1129 Ram | ラム | mixed | 737 | 16 | 175 | BondStory_1098.md, BondStory_1099.md |
| 1130 Rin | リン | mixed | 2055 | 535 | 22 | BondStory_1026.md, BondStory_1124.md |
| 1131 Lind | リンド | mixed | 810 | 143 | 1 | BondStory_1265.md, BondStory_1277.md |
| 1132 Louise Marie | ルイズマリー | mixed | 1374 | 258 | 16 | BondStory_1323.md, BondStory_1399.md |
| 1133 Luna | ルナ | mixed | 347 | 4 | 124 | BondStory_1114.md, ExtraStory_4010.md |
| 1134 Rem | レム | mixed | 872 | 13 | 234 | BondStory_1097.md, BondStory_1098.md |
| 1135 Wakana | ワカナ | mixed | 1059 | 229 | 5 | BondStory_1301.md, BondStory_1302.md |
| 1136 Violet | ヴァイオレット | mixed | 1344 | 344 | 7 | BondStory_1330.md, BondStory_1331.md |
| 1137 Vampy | ヴァンピィ | mixed | 1005 | 12 | 342 | BondStory_1223.md, BondStory_1402.md |
| 1138 Petelgeuse | ペテルギウス | mixed | 119 | 57 | 3 | EventStory_5017.md, EventStory_5021.md |
| 1139 Skull Father | ドクロ親父 | mixed | 600 | 170 | 2 | BondStory_1027.md, BondStory_1031.md |
| 1140 Akino&Saren | アキノ＆サレン | insufficient_data | 0 | 0 | 0 | — |
| 1141 Anne&Grea | アン＆グレア | insufficient_data | 0 | 0 | 0 | — |
| 1142 Shizuru&Rino | シズル＆リノ | insufficient_data | 0 | 0 | 0 | — |
| 1143 Hatsune&Shiori | ハツネ＆シオリ | insufficient_data | 0 | 0 | 0 | — |
| 1144 Misogi&Mimi&Kyouka | ミソギ＆ミミ＆キョウカ | insufficient_data | 0 | 0 | 0 | — |
| 1145 Nephi | ネフィ | insufficient_data | 0 | 0 | 0 | — |
| 1146 Liza Freyja | リーザ・フレイヤ | insufficient_data | 3 | 0 | 0 | MainStory_2214.md, MainStory_2215.md |
| 1147 Liza Veda | リーザ・ヴェーダ | insufficient_data | 0 | 0 | 0 | — |
| 1148 Kuuka | 空花 | mixed | 277 | 3 | 106 | BondStory_1045.md, BondStory_1095.md |
| 1149 Kuuka Tomi | 遠見空花 | insufficient_data | 0 | 0 | 0 | — |
| 1150 Nana | 斜 | mixed | 46 | 2 | 9 | BondStory_1362.md, ExtraStory_4010.md |
| 1151 Nana Kadono | 角野斜 | insufficient_data | 0 | 0 | 0 | — |
| 1152 Riri | 莉々 | first_person | 179 | 66 | 0 | BondStory_1258.md, BondStory_1316.md |
| 1153 Mana Senri | 千里真那 | insufficient_data | 0 | 0 | 0 | — |
| 1154 Yuki Nijimura | 虹村雪 | insufficient_data | 0 | 0 | 0 | — |
| 1155 Yuki | 雪 | first_person | 179 | 105 | 0 | BondStory_1008.md, BondStory_1176.md |
| 1156 Akira | 晶 | mixed | 759 | 200 | 6 | BondStory_1068.md, BondStory_1069.md |
| 1157 Protagonist | 主人公 | insufficient_data | 2 | 0 | 0 | MainStory_2103.md |
| 1158 Nova | ノヴァ | mixed | 27 | 6 | 1 | MainStory_2301.md |
| 1159 Rukbat | ルクバト | first_person | 89 | 15 | 0 | BondStory_1411.md, EventStory_5221.md |
| 1160 Shaula | シャウラ | first_person | 9 | 1 | 0 | MainStory_2301.md |
| 1161 Chiron | キロン | first_person | 36 | 2 | 0 | BondStory_1409.md, BondStory_1411.md |
| 1162 Methuselah | メトシェラ | insufficient_data | 0 | 0 | 0 | — |
| 1163 Shera | シェラ | insufficient_data | 0 | 0 | 0 | — |
| 1164 Ari | アリー | insufficient_data | 0 | 0 | 0 | — |
| 1165 Kaleid Phoenix | カレイドフェニックス | insufficient_data | 0 | 0 | 0 | — |
| 1166 HaniHani-chan | ハニハニちゃん | mixed | 139 | 19 | 7 | EventStory_5213.md |
| 1167 Yatogami | ヤトガミ | mixed | 363 | 67 | 5 | EventStory_5217.md, EventStory_5220.md |
| 1168 Roland | ロランド | mixed | 252 | 28 | 1 | EventStory_5217.md, MainStory_2203.md |
| 1169 Sumire | スミレ | third_person_name | 2 | 0 | 1 | EventStory_5215.md |
| 1170 Vee | ヴィー | insufficient_data | 0 | 0 | 0 | — |
| 1171 Kugel Golem | クーゲルゴーレム | insufficient_data | 10 | 0 | 0 | EventStory_5216.md |
| 1172 Sharkskin Fangmurai | 鮫肌牙之丞 | mixed | 39 | 10 | 1 | EventStory_5218.md, EventStory_5219.md |
| 1173 Rai-Rai | ライライ | insufficient_data | 2 | 0 | 0 | EventStory_5222.md |
| 1174 Elder Cloud | エルダークラウド | insufficient_data | 15 | 0 | 0 | EventStory_5222.md |
| 1175 Lala | ララ | insufficient_data | 0 | 0 | 0 | — |
| 1176 Shadow Golshi | シャドウゴルシ | mixed | 31 | 6 | 1 | EventStory_5221.md |

Missing voice priority queue, ranked by speaker-matched corpus dialogue lines after the 42 baseline+Wave 1 voice profiles. First-person column gives up to two most frequent observed pronouns by occurrence; address column gives address forms and occurrence counts. Top 40 only, as requested.

| ID / EN | JP | Dialogue lines | Top first-person forms (occurrences) | Address forms (occurrences) |
| --- | --- | --- | --- | --- |
| 1025 | Ameth | アメス | 5100 | あたし 668, 自分 129 | {player_name} 178, お姉ちゃん 17, お兄ちゃん 10, あなた 8 |
| 1040 | Rei | レイ | 4091 | 私 907, 自分 84 | {player_name} 72, あなた 71 |
| 1123 | Yui | ユイ | 4073 | わたし 853, 自分 40 | あなた 64, {player_name} 3, 主さま 1 |
| 1078 | Saren | サレン | 3866 | あたし 790, うち 80 | {player_name} 166, あなた 87, お姉ちゃん 5, お兄ちゃん 1 |
| 1100 | Hiyori | ヒヨリ | 3581 | あたし 753, 自分 28 | 騎士くん 730, あなた 24, お姉ちゃん 2, お兄ちゃん 1 |
| 1058 | Inori | イノリ | 3245 | あたし 801, うち 29 | 先輩 4, お兄ちゃん 1, あなた 1 |
| 1043 | Aoi | アオイ | 3164 | 私 851, 自分 49 | {player_name} 159, あなた 76, 先輩 11 |
| 1098 | Nozomi | ノゾミ | 2858 | 私 676, 自分 39 | {player_name} 215, あなた 33, お姉ちゃん 6, 先輩 2 |
| 1079 | Shiori | シオリ | 2815 | 私 694, 自分 32 | お姉ちゃん 315, {player_name} 208, あなた 123, おじさま 1 |
| 1113 | Misora | ミソラ | 2694 | わたし 509, 自分 42 | あなた 19, お姉ちゃん 2, お兄ちゃん 1 |
| 1104 | Homare | ホマレ | 2618 | 私 454, 自分 41 | あなた 86, {player_name} 37, お姉ちゃん 4 |
| 1091 | Tsumugi | ツムギ | 2594 | 私 559, 自分 45 | あなた 92, {player_name} 1, ご主人様 1 |
| 1068 | Kaya | カヤ | 2555 | オレ 605, 自分 40 | {player_name} 10, 騎士様 3, お兄ちゃん 1, 先輩 1 |
| 1084 | Jun | ジュン | 2454 | 私 500, 我 133 | {player_name} 25, あなた 15 |
| 1106 | Matsuri | マツリ | 2334 | 自分 598, うち 26 | {player_name} 160, 先輩 5, あなた 2, お兄ちゃん 1 |
| 1031 | Monika | モニカ | 2314 | 私 497, 我 100 | {player_name} 76, お姉ちゃん 2, あなた 1 |
| 1039 | Ruka | ルカ | 2294 | アタシ 475, うち 29 | {player_name} 21 |
| 1072 | Creditta | クレジッタ | 2278 | わたくし 504, 我 23 | あなた 95, {player_name} 2 |
| 1063 | Eriko | エリコ | 2229 | 私 681, 自分 24 | あなた 444, {player_name} 277, お姉ちゃん 1, おじさま 1 |
| 1093 | Tomo | トモ | 2221 | 私 486, 自分 52 | あなた 163, {player_name} 154, 先輩 20, お兄ちゃん 1 |
| 1124 | Yukari | ユカリ | 2104 | 私 354, 我 43 | {player_name} 99, あなた 31 |
| 1119 | Muimi | ムイミ | 2062 | アタシ 580, 自分 32 | {player_name} 62, 主さま 1 |
| 1103 | Precia | プレシア | 2061 | わたし 50, うち 16 | — |
| 1130 | Rin | リン | 2055 | あたし 457, 私 52 | {player_name} 95, お姉ちゃん 3, あなた 1 |
| 1086 | Suzume | スズメ | 2049 | 私 424, 自分 32 | {player_name} 146, あなた 50, お兄ちゃん 4, お姉ちゃん 1 |
| 1090 | Chika | チカ | 2024 | 私 543, 自分 41 | {player_name} 167, あなた 140, 先輩 2, お姉ちゃん 1 |
| 1036 | Ranpha | ランファ | 2019 | わたし 364, 自分 16 | あなた 113, {player_name} 65, 主さま 1 |
| 1107 | Mahiru | マヒル | 1982 | うち 46, 我 12 | {player_name} 71, ご主人様 5 |
| 1127 | Lyrael | ライラエル | 1908 | わたし 375, 我 60 | あなた 178, {player_name} 4, お姉ちゃん 1 |
| 1082 | Shinobu | シノブ | 1890 | 私 357, うち 12 | {player_name} 167, あなた 112 |
| 1114 | Mitsuki | ミツキ | 1845 | 私 369, 自分 24 | あなた 145, {player_name} 28 |
| 1112 | Misogi | ミソギ | 1793 | うち 17, 自分 11 | お姉ちゃん 3, お兄ちゃん 1, {player_name} 1 |
| 1117 | Mimi | ミミ | 1762 | うち 19, わたし 3 | {player_name} 1, あなた 1 |
| 1050 | Ayumi | アユミ | 1745 | 私 546, 自分 30 | 先輩 490, {player_name} 274, あなた 32 |
| 1049 | Ayane | アヤネ | 1739 | 私 470, 自分 26 | お兄ちゃん 271, お姉ちゃん 25, {player_name} 18, あなた 8 |
| 1115 | Mifuyu | ミフユ | 1732 | 私 337, 自分 25 | {player_name} 149, あなた 57, 先輩 1 |
| 1024 | Lima | リマ | 1707 | 私 482, 自分 25 | {player_name} 135, あなた 117 |
| 1111 | Misato | ミサト | 1645 | 私 217, 自分 23 | あなた 148, {player_name} 115, お兄ちゃん 1, お姉ちゃん 1 |
| 1073 | Kurumi | クルミ | 1639 | 私 414, うち 24 | お兄ちゃん 341, お姉ちゃん 54, {player_name} 21, あなた 15 |
| 1110 | Misaki | ミサキ | 1627 | アタシ 451, 自分 11 | {player_name} 37, お姉ちゃん 1 |

Unmapped recurring speaker headers absent from candidate character surfaces, ranked by file spread then header count. Common narration/unknown labels are retained because they recur and are not canonical character entries.

| Distinct files | Speaker lines | Speaker header |
| --- | --- | --- |
| 535 | 9298 | ナレーション |
| 363 | 2999 | ？？？ |
| 254 | 1661 | 魔物 |
| 149 | 878 | 女性 |
| 141 | 1111 | 男性 |
| 107 | 838 | 女の子 |
| 92 | 263 | みんな |
| 89 | 444 | ３人 |
| 87 | 681 | 男の子 |
| 85 | 357 | 魔物たち |
| 73 | 451 | 男性１ |
| 73 | 315 | 男性２ |
| 71 | 308 | 店員 |
| 70 | 301 | 二人 |
| 61 | 317 | 女性１ |
| 59 | 232 | 女性２ |
| 44 | 335 | 少女 |
| 42 | 401 | 少年 |
| 41 | 161 | 母親 |
| 40 | 336 | 店主 |
| 39 | 95 | 全員 |
| 38 | 106 | 子どもたち |
| 35 | 366 | 老婆 |
| 35 | 354 | おばあさん |
| 34 | 265 | 老人 |
| 30 | 290 | 店長 |
| 30 | 129 | おばさん |
| 29 | 69 | 観客たち |
| 27 | 242 | 王宮騎士 |
| 26 | 159 | スタッフ |
| 26 | 148 | 子ども |
| 25 | 600 | こころ |
| 23 | 146 | 青年 |
| 22 | 825 | オクトー |
| 22 | 325 | 貴族 |
| 21 | 149 | おじさん |
| 21 | 69 | 男性３ |
| 21 | 55 | 一同 |
| 21 | 54 | 猫 |
| 20 | 739 | 希留耶 |

Unmapped recurring terms from bracketed story forms `【…】` and `『…』`, excluding exact canonical JP/alias surfaces. “Spread” is number of story files; totals are occurrences. Brackets can contain generic phrases, so these are candidate review terms, not asserted lore entities.

| File spread | Occurrences | Term |
| --- | --- | --- |
| 54 | 134 | あっち |
| 53 | 109 | こっち |
| 47 | 205 | 現実 |
| 38 | 79 | レジェンドオブアストルム |
| 29 | 59 | ミネルヴァの懲役 |
| 25 | 55 | 懲役 |
| 24 | 67 | 再構築 |
| 21 | 37 | 記憶の欠片 |
| 20 | 74 | 陛下 |
| 20 | 44 | ………… |
| 19 | 43 | 動物苑 |
| 19 | 35 | こちら |
| 18 | 38 | あちら |
| 17 | 46 | 彼女 |
| 16 | 36 | ギルド管理協会 |
| 15 | 24 | 願い |
| 14 | 35 | 端末 |
| 13 | 37 | ロスト |
| 13 | 28 | 認識の修正 |
| 12 | 31 | 牧場 |
| 12 | 25 | 長老 |
| 12 | 22 | アレ |
| 11 | 27 | mimi |
| 11 | 15 | この世界 |
| 11 | 14 | 本物 |
| 10 | 78 | 王宮 |
| 10 | 49 | 好き |
| 10 | 37 | 基創錬成 |
| 10 | 30 | 願い竹 |
| 10 | 28 | 裏世界 |
| 10 | 27 | 怠惰 |
| 10 | 27 | 象牙の塔 |
| 10 | 22 | 黄泉の食卓 |
| 10 | 12 | 向こう |
| 9 | 30 | 暴食 |
| 9 | 19 | 私たち |
| 9 | 18 | 壊し屋 |
| 9 | 10 | ありがとう |
| 9 | 9 | ん祭り |
| 9 | 9 | 当たり |
| 8 | 40 | 深い庭 |
| 8 | 38 | わたし |
| 8 | 26 | 正義 |
| 8 | 11 | 誰か |
| 8 | 11 | 隻眼の悪魔 |
| 8 | 9 | 管理者 |
| 8 | 8 | これ |
| 8 | 8 | 唱えよ── |
| 7 | 110 | グランドリームパーク |
| 7 | 26 | ガイド役 |

## UNVERIFIED — Editorial and collision review

### Gender status

| ID | JP / EN | Corpus evidence | Assessment |
| --- | --- | --- | --- |
| 2017 | 姉貴 / Aneki | 0 speaker lines; mentions at no exact speaker-header match; no gender inference from this alone | Older-sister address; do not blindly replace unrelated generic family words. |
| 2021 | オニギリちゃん / Onigiri-chan | 79 speaker lines; mentions at BondStory_1392.md:10, BondStory_1392.md:12; no gender inference from this alone | Mascot target identity pending. |
| 2033 | ホムちゃん / Homu-chan | 0 speaker lines; mentions at no exact speaker-header match; no gender inference from this alone | No explanatory note; remains unverified |
| 1161 | キロン / Chiron | 36 speaker lines; mentions at BondStory_1409.md:60, BondStory_1411.md:405; no gender inference from this alone | Rukbat's robot partner in Arc 4; gender unverified. |
| 1162 | メトシェラ / Methuselah | 0 speaker lines; mentions at no exact speaker-header match; no gender inference from this alone | No explanatory note; remains unverified |
| 1163 | シェラ / Shera | 0 speaker lines; mentions at no exact speaker-header match; no gender inference from this alone | Arc 4 Interludes mention; do not confuse with Methuselah (メトシェラ). |
| 1164 | アリー / Ari | 0 speaker lines; mentions at no exact speaker-header match; no gender inference from this alone | No explanatory note; remains unverified |
| 1165 | カレイドフェニックス / Kaleid Phoenix | 0 speaker lines; mentions at no exact speaker-header match; no gender inference from this alone | No explanatory note; remains unverified |
| 1166 | ハニハニちゃん / HaniHani-chan | 139 speaker lines; mentions at EventStory_5213.md:64, EventStory_5213.md:66; no gender inference from this alone | No explanatory note; remains unverified |
| 1170 | ヴィー / Vee | 0 speaker lines; mentions at no exact speaker-header match; no gender inference from this alone | No explanatory note; remains unverified |
| 1172 | 鮫肌牙之丞 / Sharkskin Fangmurai | 39 speaker lines; mentions at EventStory_5218.md:532, EventStory_5218.md:534; no gender inference from this alone | No explanatory note; remains unverified |

The gender-neutral/ambiguous status is preserved as unverified; corpus presence alone does not justify changing it. See each entry’s source evidence in its named Bond/Main/Event story files and counts above where self-reference was absent.

### Auto surface collision scan

Scanned 174 short auto surfaces lacking `jp_exclude`; 173 had at least one match in A text/CSV corpus. Counts are raw substring hits and require boundary/context review. Highest-hit examples:

| Entry | Surface | Raw hits | Example paths |
| --- | --- | --- | --- |
| 1028 Pecorine | ペコリーヌ | 13749 | BondStory/BondStory_1058.md (808), BondStory/BondStory_1075.md (396), EventStory/EventStory_5132.md (353) |
| 1001 Kyaru | キャル | 13242 | EventStory/EventStory_5126.md (684), BondStory/BondStory_1060.md (607), BondStory/BondStory_1078.md (384) |
| 1029 Kokkoro | コッコロ | 11911 | BondStory/BondStory_1059.md (540), EventStory/EventStory_5058.md (383), BondStory/BondStory_1076.md (376) |
| 1126 Yori | ヨリ | 8045 | EventStory/EventStory_5048.md (569), BondStory/BondStory_1022.md (562), BondStory/BondStory_1001.md (486) |
| 1023 Sheffy | シェフィ | 6751 | BondStory/BondStory_1064.md (588), EventStory/EventStory_5082.md (461), EventStory/EventStory_5206.md (301) |
| 1123 Yui | ユイ | 6427 | BondStory/BondStory_1088.md (471), BondStory/BondStory_1002.md (462), EventStory/EventStory_5211.md (448) |
| 1078 Saren | サレン | 6230 | BondStory/BondStory_1028.md (605), EventStory/EventStory_5128.md (506), EventStory/EventStory_5054.md (412) |
| 1025 Ameth | アメス | 6090 | EventStory/EventStory_5150.md (433), BondStory/BondStory_1317.md (254), BondStory/BondStory_1408.md (245) |
| 1100 Hiyori | ヒヨリ | 5339 | BondStory/BondStory_1001.md (486), EventStory/EventStory_5096.md (405), BondStory/BondStory_1087.md (378) |
| 1058 Inori | イノリ | 5086 | EventStory/EventStory_5066.md (659), BondStory/BondStory_1066.md (656), EventStory/EventStory_5090.md (468) |
| 1057 Io | イオ | 4853 | BondStory/BondStory_1018.md (387), EventStory/EventStory_5158.md (380), BondStory/BondStory_1190.md (347) |
| 1079 Shiori | シオリ | 4813 | BondStory/BondStory_1038.md (619), EventStory/EventStory_5116.md (520), EventStory/EventStory_5033.md (368) |
| 1043 Aoi | アオイ | 4611 | EventStory/EventStory_5068.md (576), BondStory/BondStory_1040.md (549), EventStory/EventStory_5203.md (541) |
| 1066 Kasumi | カスミ | 4588 | BondStory/BondStory_1014.md (686), EventStory/EventStory_5092.md (476), EventStory/EventStory_5033.md (410) |
| 1003 Kyouka | キョウカ | 4308 | BondStory/BondStory_1036.md (532), EventStory/EventStory_5215.md (350), BondStory/BondStory_1227.md (349) |
| 1031 Monika | モニカ | 4033 | BondStory/BondStory_1053.md (602), EventStory/EventStory_5052.md (599), EventStory/EventStory_5160.md (391) |
| 1098 Nozomi | ノゾミ | 4033 | BondStory/BondStory_1029.md (528), EventStory/EventStory_5072.md (467), EventStory/EventStory_5154.md (444) |
| 1038 Rino | リノ | 4011 | BondStory/BondStory_1011.md (531), EventStory/EventStory_5042.md (410), EventStory/EventStory_5212.md (350) |
| 1068 Kaya | カヤ | 3999 | BondStory/BondStory_1065.md (679), EventStory/EventStory_5066.md (429), BondStory/BondStory_1249.md (269) |
| 1005 Riri | リリ | 3920 | EventStory/EventStory_5148.md (353), EventStory/EventStory_5130.md (353), BondStory/BondStory_1316.md (298) |
| 1113 Misora | ミソラ | 3893 | EventStory/EventStory_5148.md (569), EventStory/EventStory_5211.md (394), BondStory/BondStory_1312.md (310) |
| 1080 Shizuru | シズル | 3831 | BondStory/BondStory_1049.md (682), EventStory/EventStory_5070.md (375), EventStory/EventStory_5212.md (253) |
| 1012 Illya | イリヤ | 3801 | BondStory/BondStory_1044.md (594), EventStory/EventStory_5120.md (552), BondStory/BondStory_1262.md (384) |
| 1045 Akino | アキノ | 3727 | BondStory/BondStory_1032.md (545), EventStory/EventStory_5054.md (395), BondStory/BondStory_1267.md (276) |
| 1091 Tsumugi | ツムギ | 3698 | BondStory/BondStory_1054.md (757), EventStory/EventStory_5050.md (384), EventStory/EventStory_5072.md (322) |
| 1105 Makoto | マコト | 3690 | BondStory/BondStory_1043.md (659), EventStory/EventStory_5142.md (354), BondStory/BondStory_1159.md (316) |
| 1104 Homare | ホマレ | 3672 | BondStory/BondStory_1067.md (476), EventStory/EventStory_5108.md (420), EventStory/EventStory_5150.md (306) |
| 1072 Creditta | クレジッタ | 3578 | EventStory/EventStory_5132.md (709), BondStory/BondStory_1180.md (447), BondStory/BondStory_1280.md (301) |
| 1084 Jun | ジュン | 3539 | BondStory/BondStory_1047.md (664), EventStory/EventStory_5094.md (273), EventStory/EventStory_5006.md (245) |
| 1063 Eriko | エリコ | 3485 | BondStory/BondStory_1027.md (559), EventStory/EventStory_5142.md (513), EventStory/EventStory_5070.md (450) |
| 1112 Misogi | ミソギ | 3380 | BondStory/BondStory_1004.md (587), EventStory/EventStory_5002.md (387), BondStory/BondStory_1228.md (289) |
| 1117 Mimi | ミミ | 3360 | BondStory/BondStory_1020.md (690), BondStory/BondStory_1229.md (267), BondStory/BondStory_1113.md (246) |
| 1118 Miyako | ミヤコ | 3359 | BondStory/BondStory_1007.md (573), EventStory/EventStory_5080.md (554), EventStory/EventStory_5007.md (396) |
| 1106 Matsuri | マツリ | 3340 | BondStory/BondStory_1005.md (701), EventStory/EventStory_5104.md (520), BondStory/BondStory_1239.md (268) |
| 1002 Kuuka | クウカ | 3278 | BondStory/BondStory_1045.md (750), BondStory/BondStory_1191.md (389), EventStory/EventStory_5078.md (290) |
| 1039 Ruka | ルカ | 3230 | BondStory/BondStory_1056.md (713), EventStory/EventStory_5128.md (361), EventStory/EventStory_5044.md (287) |
| 1086 Suzume | スズメ | 3212 | BondStory/BondStory_1025.md (616), EventStory/EventStory_5144.md (400), BondStory/BondStory_1308.md (235) |
| 1085 Suzuna | スズナ | 3207 | BondStory/BondStory_1016.md (549), EventStory/EventStory_5019.md (369), EventStory/EventStory_5126.md (307) |
| 1090 Chika | チカ | 3180 | BondStory/BondStory_1042.md (561), EventStory/EventStory_5202.md (339), EventStory/EventStory_5072.md (308) |
| 2001 Aruji-sama | 主さま | 3171 | BondStory/BondStory_1059.md (289), BondStory/BondStory_1076.md (191), EventStory/EventStory_5116.md (132) |

Missing `notes` counts: context_gated=10, scoped=62, prompt_only=38. IDs grouped by mode:
- `context_gated`: 1108, 1130, 2033, 1160, 1169, 1173, 1174, 2093, 2094, 2095
- `scoped`: 5001, 5002, 5003, 5004, 5005, 5006, 5007, 5008, 5009, 5010, 5011, 5012, 5013, 5014, 5015, 5016, 5017, 5018, 5019, 5020, 5021, 5022, 5023, 5024, 5025, 5026, 5027, 5028, 5029, 5030, 5031, 5032, 5033, 5034, 5035, 5036, 5037, 5038, 5039, 5040, 5041, 5042, 5043, 5044, 5045, 5046, 5047, 5048, 5049, 5050, 5051, 5052, 5053, 5054, 5055, 5056, 5057, 5058, 5059, 5060, 5061, 5062
- `prompt_only`: 1162, 1164, 1165, 1166, 1170, 1171, 1172, 1176, 2089, 2091, 2092, 4016, 4017, 4018, 4020, 4021, 4022, 4023, 4024, 4025, 4026, 4027, 4028, 4029, 4030, 4031, 4032, 4033, 4034, 4035, 4036, 4037, 4038, 4039, 4040, 4041, 4042, 4043

This is a documentation gap rather than a failed validator gate. Some entries may be self-explanatory by subtype/context, but the corpus evidence does not establish why an entry must be context-gated, prompt-only, or scoped when its note is absent.

| New voice | Entity ID | exclude_unit_ids | Collision evidence |
| --- | --- | --- | --- |
| quria | 1004 | absent | No exclusion list supplied; explicitly review DB shared-name/collaboration units before treating profile as globally applicable |
| riri | 1005 | absent | No exclusion list supplied; explicitly review DB shared-name/collaboration units before treating profile as globally applicable |
| wurm | 1006 | absent | No exclusion list supplied; explicitly review DB shared-name/collaboration units before treating profile as globally applicable |
| lului | 1007 | absent | No exclusion list supplied; explicitly review DB shared-name/collaboration units before treating profile as globally applicable |
| kanon | 1008 | absent | No exclusion list supplied; explicitly review DB shared-name/collaboration units before treating profile as globally applicable |
| kururu | 1009 | absent | No exclusion list supplied; explicitly review DB shared-name/collaboration units before treating profile as globally applicable |
| tia | 1010 | absent | No exclusion list supplied; explicitly review DB shared-name/collaboration units before treating profile as globally applicable |
| nebbia | 1011 | absent | No exclusion list supplied; explicitly review DB shared-name/collaboration units before treating profile as globally applicable |
| ho_oh | 1014 | absent | No exclusion list supplied; explicitly review DB shared-name/collaboration units before treating profile as globally applicable |
| lou | 1015 | absent | No exclusion list supplied; explicitly review DB shared-name/collaboration units before treating profile as globally applicable |
| naana | 1016 | absent | No exclusion list supplied; explicitly review DB shared-name/collaboration units before treating profile as globally applicable |
| erika | 1017 | absent | No exclusion list supplied; explicitly review DB shared-name/collaboration units before treating profile as globally applicable |
| liza | 1020 | absent | No exclusion list supplied; explicitly review DB shared-name/collaboration units before treating profile as globally applicable |
| vikala | 1022 | absent | No exclusion list supplied; explicitly review DB shared-name/collaboration units before treating profile as globally applicable |
| sheffy | 1023 | absent | No exclusion list supplied; explicitly review DB shared-name/collaboration units before treating profile as globally applicable |

The 15 new voice profiles all omit `exclude_unit_ids`. The validator accepts this. A profile-level exclusion should be added only where DB/corpus evidence confirms a distinct same-name or collaboration unit needs a separate voice treatment; this audit flags the omission for review and does not infer exclusions from name similarity alone.

## UNVERIFIED — Limits

- Speaker/self-reference counts are mechanical corpus evidence, not a human voice adjudication. Name-in-body counts can include quoted or third-person use; address forms are raw substring counts and may occur outside direct address.
- Bracketed term and short-surface rankings are candidate queues. They do not prove translation errors or that every recurring token should become a canonical glossary entry.
- The DB is the checked A corpus snapshot at the recorded report-repository main. No claim is made about later DB/corpus revisions.

## Reproduction

The source worktree was not modified. Commands run against the external extracted baseline:
```powershell
python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\A\Glossary\master_cdb_derived.db
python -m unittest discover -s tools/glossary -p "test_*.py" -v
python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\A\Glossary\master_cdb_derived.db --glossary <external>\glossary-4c47d723.json
python tools/glossary/validate_glossary_history.py --base <external>\baseline\docs\glossary\glossary.json --candidate <external>\glossary-4c47d723.json
python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\A\Glossary\master_cdb_derived.db --glossary <external>\glossary-dirty.json
python tools/glossary/validate_glossary_history.py --base <external>\baseline\docs\glossary\glossary.json --candidate <external>\glossary-dirty.json
```

**Conclusion:** The pinned clean baseline and unmerged candidate pass structural, supported-data, and DB gates. The candidate history gate exits 0 with 15 review-only voice-link findings. The dirty local glossary also passes and differs from baseline only by four valid Maho unit IDs; it is not the 4c47d723 candidate. Corpus-derived voice, surface, and term queues remain editorial review evidence.
