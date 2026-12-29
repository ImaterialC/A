# Ballot J — Canonical Spelling Conflicts, New Coinages & Homonym Decisions

- **Date:** 2026-12-29
- **Companion Census:** [2026-12-29_Glossary_v4_Gap_Census.md](2026-12-29_Glossary_v4_Gap_Census.md)
- **Purpose:** Resolve observed EN spelling drifts in `ImaterialC/PriconneRe-TL` and confirm canonical choices before executing **Waves A–D** (Glossary v4 expansion + audited translation consistency repair).
- **Fast Approval:** Reply **`Setuju semua` / `Approve all defaults`** to accept every **(Recommended)** choice below, or override specific item IDs (e.g., `J-14: Demonfolk`, `J-28: Mini-Gryphon`).

---

## Section 1 — Location Spelling Conflicts (13 Items)

| Ballot ID | JP | Observed Repo Variants | Recommended Canonical EN | `avoid` / Wave D Repair |
| :--- | :--- | :--- | :--- | :--- |
| **J-01** | フローラ湖畔 (Area 6) | `Flora Lake` vs `Flora Lakeside` | **`Flora Lake`** *(Official Global & `0_MasterDB` area)* | `avoid: ["Flora Lakeside"]` |
| **J-02** | イリス樹海 (Area 8) | `Iris Woodlands` vs `Iris Forest` | **`Iris Woodlands`** *(Official Global & `0_MasterDB` area)* | `avoid: ["Iris Forest"]` |
| **J-03** | ドロテア湿地 (Area 13) | `Dorothea Wetlands` vs `Dorothea Marsh` | **`Dorothea Wetlands`** *(Official Global & `0_MasterDB` area)* | `avoid: ["Dorothea Marsh"]` |
| **J-04** | テミス銀嶺 (Area 16) | `Themis Snowpeaks` vs `Themis Silver Ridge` | **`Themis Snowpeaks`** *(Official Global & `0_MasterDB` area)* | `avoid: ["Themis Silver Ridge"]` |
| **J-05** | プロピーナ岬 (Area 62) | `Propina Cape` vs `Propiina Cape` | **`Propina Cape`** *(fix double-i typo)* | `avoid: ["Propiina Cape"]` |
| **J-06** | シュガーブルームの三叉路 (Area 83) | `Sugarbloom Crossroads` vs `The Sugar Bloom Trident` | **`Sugarbloom Crossroads`** *(三叉路 = three-way crossroads)* | `avoid: ["The Sugar Bloom Trident"]` |
| **J-07** | エルフの森 | `Elven Forest` vs `Elf Forest` | **`Elven Forest`** *(matches `glossary_detail` & `Elvenfolk`)* | `avoid: ["Elf Forest"]` |
| **J-08** | プラノ平原 | `Prano Plains` vs `Plano Plains` | **`Prano Plains`** *(matches `0_MasterDB` `glossary_detail`)* | `avoid: ["Plano Plains"]` |
| **J-09** | マルジェン海岸 | `Marjan Coast` vs `Marugen Coast` | **`Marjan Coast`** *(matches `0_MasterDB` `glossary_detail`)* | `avoid: ["Marugen Coast"]` |
| **J-10** | 聖テレサ女学院 | `St. Teresa's Girls' Academy` vs `St. Theresa Girls' Academy` | **`St. Theresa's Girls' Academy`** *(matches `terms.json #4052` note "St. Theresa's Academy")* | `avoid: ["St. Teresa's Girls' Academy", "St. Theresa Girls' Academy"]` |
| **J-11** | ユピテル樹海 (Travel 1) | `Jupiter Forest` vs `Jupiter Tree Sea` | **`Jupiter Forest`** *(natural EN, matches `0_MasterDB`)* | `avoid: ["Jupiter Tree Sea"]` |
| **J-12** | マーキュリア湾口 (Travel 2) | `Mercuria Bay Entrance` vs `Mercuria Bay Exit` | **`Mercuria Bay Entrance`** *(湾口 = bay mouth/entrance)* | `avoid: ["Mercuria Bay Exit"]` |
| **J-13** | スカディア山脈 (Travel 3) | `Skadia Mountains` vs `Skádia Mountains` | **`Skadia Mountains`** *(clean ASCII)* | `avoid: ["Skádia Mountains"]` |

*(Also flagged for Wave D MasterDB repair: `0_MasterDB` worldmap still has `Geo-Gehenna` / `Geo-Niflhel` instead of already-locked `Gio Gehenna` / `Gio Nivlhel`.)*

---

## Section 2 — Races, Factions & Lore Terms Conflicts (12 Items)

| Ballot ID | JP | Observed Repo Variants | Recommended Canonical EN | Notes / `avoid` |
| :--- | :--- | :--- | :--- | :--- |
| **J-14** | 魔族 | `Demon` vs `Demonfolk` | **`Demon`** *(Official Global & `0_MasterDB` `glossary_detail`; keep `Demonfolk` advisory/variant or standardize to `Demon`)* | Standardize profile & lore |
| **J-15** | 鬼族 | `demon clan` vs `Oni` | **`Oni`** *(prevents collision with `魔族` Demon!)* | `avoid: ["demon clan"]` |
| **J-16** | 機械人族 | `Mechanoid` vs `Automaton` | **`Mechanoid`** *(matches `0_MasterDB` `unit_profile`)* | `avoid: ["Automaton"]` (race field) |
| **J-17** | 天使族 | `Angelkin` vs `Angel` | **`Angelkin`** *(matches `0_MasterDB` `unit_profile`, distinct from generic "angel")* | `prompt_only` |
| **J-18** | 宝石兎族 | `Jewelrabbitfolk` vs `Carbuncle` | **`Jewel Rabbitfolk`** *(or `Jewelrabbitfolk` — matches Arc 3 Ch. 3 "The Jewel Rabbit")* | Avoid `Carbuncle` on `宝石兎族` |
| **J-19** | ウマ娘 | `Umamusume` vs `Uma Musume` | **`Umamusume`** *(official Cygames EN spelling)* | `avoid: ["Uma Musume"]` |
| **J-20** | ハーフエルフ | `half elf` vs `Half-elf` | **`Half-Elf`** *(clean Title Case hyphenated)* | — |
| **J-21** | 半人半竜 | `half-dragon` vs `Half-human half-dragon` | **`Half-Dragon`** *(concise; matches `0_MasterDB`)* | — |
| **J-22** | 雪女 | `Yuki-onna` vs `Snow Woman` | **`Yuki-onna`** *(Fan-TL JP folklore preservation)* | — |
| **J-23** | ウィスタリア家 | `Wisteria Family` vs `Wisterian family` | **`Wisteria Family`** *(matches `0_MasterDB` `glossary_detail`)* | `avoid: ["Wisterian family"]` |
| **J-24** | ファントムキャッツ | `The Phantom Cat` vs `Phantom Cat` | **`Phantom Cats`** *(or `The Phantom Cat` if keeping Official Global singular — please confirm; default: **`The Phantom Cat`** matching `0_MasterDB`)* | — |
| **J-25** | 万能人形 | `Omnifork` vs `All-Purpose Doll` | **`Omnifork`** *(Arc 2 established Fan-TL term, plural `Omniforks`)* | `avoid: ["All-Purpose Doll"]` |

---

## Section 3 — NPC, Persona & Title Conflicts (15 Items)

| Ballot ID | JP | Observed Repo Variants | Recommended Canonical EN | Context / Appears In |
| :--- | :--- | :--- | :--- | :--- |
| **J-26** | 変貌大妃 | `Metamorph Regnant` vs `Metamorph Monarch` | **`Metamorph Regnant`** *(established Fan-TL Seven Crowns title for Neneka)* | `avoid: ["Metamorph Monarch"]` |
| **J-27** | アンチビースト | `Antibeast` vs `Anti-beast` vs `Anti-Beast` | **`Anti-Beast`** *(327 lines across 12 Magical Girl stories)* | `avoid: ["Antibeast", "Anti-beast"]` |
| **J-28** | プチグリフォン | `Petit Griffon` vs `Petit Grifon` vs `Mini-Gryphon` | **`Petit Griffon`** *(82 lines across 9 Bond/Little Lyrical stories)* | `avoid: ["Petit Grifon", "Mini-Gryphon"]` |
| **J-29** | パック | `Puck` vs `Pack` | **`Puck`** *(Re:Zero official franchise spelling!)* | `avoid: ["Pack"]` |
| **J-30** | ぺんぽこりん | `Penpokorin` vs `Pempokorin` | **`Penpokorin`** *(Main Story Arc 2 Ch. 4 & Event Criminal Rookie)* | `avoid: ["Pempokorin"]` |
| **J-31** | ラストドラゴン | `Last Dragon` vs `Lust Dragon` | **`Last Dragon`** *(Arc 3 Ch. 15/17 — `Lust Dragon` is an MTL error!)* | `avoid: ["Lust Dragon"]` |
| **J-32** | ローズメン | `Rosemen` vs `Roseman` | **`Rosemen`** *(Event "Debutante Shangri-La" + Bond Stories)* | `avoid: ["Roseman"]` |
| **J-33** | マッド・ジョー | `Mud Joe` vs `Mad Joe` | **`Mad Joe`** *(Event "Bandit Returns" — マッド = Mad, not Mud!)* | `avoid: ["Mud Joe"]` |
| **J-34** | ゴーストゴウシン | `Ghost Gorschin` / `DoppelGorschin` | **`Ghost Goushin`** *(must match canonical `Goushin` #1180!)* | `avoid: ["Ghost Gorschin", "DoppelGorschin"]` |
| **J-35** | シュテッヒバルム | `Stechevalm` | **`Stechpalm`** *(matches `Annerose von Stechpalm` in `glossary_detail`!)* | `avoid: ["Stechevalm"]` |
| **J-36** | ヒューズ | `Hughes` vs `Fuse` | **`Hughes`** *(Event "Halloween Ghost Festival")* | `avoid: ["Fuse"]` |
| **J-37** | ハンゾウ | `Hanzo` vs `Hanzou` | **`Hanzou`** *(follows Fan-TL long-vowel `ou` convention like `Kyouka`/`Goushin`)* | `avoid: ["Hanzo"]` |
| **J-38** | チュウジ | `Chuji` vs `Chuuji` | **`Chuuji`** *(follows Fan-TL long-vowel `uu` convention like `Kuuka`/`Yuuki`)* | `avoid: ["Chuji"]` |
| **J-39** | アメきち | `Candy` vs `Rain Spirit` | **`Amekichi`** *(Event "Suzuna's Rainbow Stage!" — proper mascot name, not "Candy"!)* | `avoid: ["Candy"]` (context-only) |
| **J-40** | ラブリー★モニカ / ミスティ★カスミ / ピュアリー★シオリ / シャイニー★トモ | Mixed spacing (`Misty★Kasumi` vs `Misty ★ Kasumi`) + typo `Purey ★ Shiori` | **`Lovely★Monika`**, **`Misty★Kasumi`**, **`Purely★Shiori`**, **`Shiny★Tomo`** *(tight star, fix `Purey` typo)* | `avoid: ["Purey ★ Shiori", "Purey★Shiori"]` |

---

## Section 4 — Homonym & Disambiguation Verification (Pre-Wave B Check)

Before Wave B assigns entity IDs, the following multi-story NPC names will be verified per story to confirm whether they are the **same individual** or **distinct homonyms**:
- `マリア` (406 lines, 5 stories — Sacred Academy arc; check if same Maria across all 5)
- `アリス` (182 lines, 5 stories — Wonderland event & Bond stories; check for distinct Alices)
- `ジャック` (285 lines, 9 stories — Halloween events; check if recurring Jack-o'-Lantern spirit vs human Jack)
- `ハナ` (88 lines, 6 stories — check if same Hana or distinct background kids)
- `ドラモ` (122 lines, 10 stories — Dragon Explorers / recurring creature mascot)
- `わたあめちゃん` (107 lines, 12 stories — recurring fluffy mascot; confirm `Wataame-chan` vs `Cotton Candy-chan`)
