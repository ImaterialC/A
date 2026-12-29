# Canonical Glossary v4 — Phase 1 Gap Census & Story Metadata Audit

- **Date:** 2026-12-29
- **Target Repo:** `ImaterialC/PriconneRe-TL` (`master` @ `093d66d40fa84049bc32a03f54d284519525586a`, read-only audit)
- **Authoritative Source:** `D:\A\Glossary\` (`master_cdb_derived.db` 2026-12-25 + 9 story corpora + `0_MasterDB/StoryTitles.txt`)
- **Companion Ballot:** [2026-12-29_Ballot_J_Candidate_Review.md](2026-12-29_Ballot_J_Candidate_Review.md)

## 1. Quantitative Summary

| Domain | Current v4 | Audited Gap / Additions | Existing `0_MasterDB` EN Coverage | Conflicts Flagged for Ballot J |
| :--- | ---: | ---: | :--- | ---: |
| **Locations** (`locations.json`) | 4 | 12 reclassified from `terms.json` + 82 new Main Quest areas + 10 Dungeons + 3 Travel + 4 Mirage + Worldmap (`エルピス島`) + 9 `glossary_detail` places + recurring landmarks (~125 total) | 83/83 Quest Areas, 11/11 Dungeons, 3/3 Travel, 4/4 Mirage | 13 location drifts |
| **Terms, Lore, Races & UI** (`terms.json`) | 56 (44 after reclass) | ~38 lore/faction/magic `glossary_detail` entries + 16 missing `unit_profile` races + 8 `unit_role_type` + 5 `talent` + Arc 1–4 `『...』` lore terms | 81/81 `glossary_detail`, 16/17 races, 8/8 roles | 12 term/race drifts |
| **Named NPCs** (`characters.json`) | ~38 NPCs | 23 Tier 1 MainStory (`freq >= 5`) + 154 major Tier 2 (`freq >= 30`, out of 374 total Tier 2) | ~75% have exact speaker TLs in repo | 15 NPC/persona drifts |
| **Real-World Playable Aliases** (`characters.json`) | 9 | 78 mapped + Bond Ep. 4 additions (`鈴`, `布武機`, `刹鬼`, `鳳子`, `倭`, `幸乃`, `スピカ`) | Verified via `BondStory` Ep. 4/8 | Collision-gated (`context_gated`/`prompt_only`) |
| **Event Personas & Epithets** (`nicknames.json`) | 100 | 4 Magical Girl personas + Noir personas + `glossary_detail` epithets (`壊し屋`, `アンネローゼ`, `伝説の吸血鬼`, `変貌大妃`) | Verified via `0_MasterDB` & Events | 2 persona formatting drifts |

## 2. Story Metadata Resolver Audit (Zero Raw Codes)

All NPC `Appears in:` strings are resolved via 8 DB tables (`story_data`, `story_detail`, `byway_story_detail`, `event_story_data`, `event_story_detail`, `seven_event_setting`, `seven_story_data`, `dear_story_data`, `dear_story_detail`, `tower_story_data`, `tower_story_detail`) + `0_MasterDB/StoryTitles.txt` (10,173 EN titles) + `UnitNameComposer`:
- Corrected folder-name traps: `TowerStory/` (`6xxx`) → **Event Trust Stories** (`dear_story_data`); `SpecialStory/` (`7xxx`) → **Tower of Luna** (`tower_story_data`); `EventStory_5201–5222` → `seven_event_setting` + `seven_story_data`.
- `tools.glossary.units.resolve(D:\A\Glossary\master_cdb_derived.db)` verified **0 `unknown_suffixes`** and **0 `unresolved_sources`** across 467 DB units.

## 3. Locations Inventory

### 3.1 Reclassified from `terms.json` (12 entries, same IDs)
`4023` 黒曜宮 (Obsidian Palace), `4029` 鬼ノ膝元 (Devil's Steps), `4030` 火聚山 (Mount Kazan), `4037` リバースタワー (Reverse Tower), `4039` R＆Aリゾート (R&A Resort), `4040` ブリザ渓谷 (Brisa Valley), `4048` 動物苑 (Menagerie), `4052` 象牙の塔 (Ivory Tower), `4054` 深い庭 (Deep Garden), `4056` グランドリームパーク (Grand Dream Park), `4059` ソルの塔 (Tower of Sol), `4060` ルナの塔 (Tower of Luna)

### 3.2 Dungeons (10 Named Dungeons — 10/10 in `0_MasterDB`)
| JP | `0_MasterDB` EN | Story Mentions |
| :--- | :--- | ---: |
| 雲海の山脈 | Cloudtop Peak | 18 |
| 密林の大樹 | Deepwood Oak | 6 |
| 断崖の遺跡 | Sheercliff Ruins | 5 |
| 蒼海の孤塔 | Tideborne Tower | 7 |
| 毒瘴の闇稜 | Darkblight Crag | 4 |
| 緑竜の骸嶺 | Jadewyrm's Roost | 6 |
| 天上の浮城 | Floating Castle in the Sky | 3 |
| 砂瀑の底都 | Sunken Capital of the Sandfall | 3 |
| 紺碧の王砦 | Azure Royal Fortress | 3 |
| 四彩の霊峰 | Spirit Peak of Four Hues | 3 |

### 3.3 Worldmap, Travel, Mirage & Major Landmarks
| Source | JP | Status | `0_MasterDB` EN | Observed Repo Variants | Mentions |
| :--- | :--- | :--- | :--- | :--- | ---: |
| worldmap | エルピス島 | Missing | Elpis Island | `{'Elpis Island': 2}` | 147 |
| travel_areas | ユピテル樹海 | Missing | Jupiter Forest | `{'[raw]1. Jupiter Forest': 1, '[raw]1. Jupiter Tree Sea': 1}` | 0 |
| travel_areas | マーキュリア湾口 | Missing | Mercuria Bay Entrance | `{'[raw]2. Mercuria Bay Entrance': 1, '[raw]2. Mercuria Bay Exit': 1}` | 0 |
| travel_areas | スカディア山脈 | Missing | Skadia Mountains | `{'[raw]3. Skadia Mountains': 1, '[raw]3. Skádia Mountains': 1}` | 0 |
| mirage_areas | 覇瞳皇帝の領域 | Missing | Kaiser Insight's Domain | `{"Kaiser Insight's\\nDomain": 1, "Kaiser Insight's Domain": 1}` | 0 |
| mirage_areas | ゼーンの領域 | Missing | Zane's Domain | `{"Zane's Domain": 2}` | 0 |
| mirage_areas | ミロクの領域 | Missing | Miroku's Domain | `{"Miroku's Domain": 2}` | 0 |
| mirage_areas | アラクネの領域 | Missing | Arachne's Domain | `{"Arachne's Domain": 2}` | 0 |
| story_landmarks | セントールス | Missing | Centaurus | `{'Centaurus': 1}` | 36 |
| story_landmarks | ランドソル王城 | Missing | — | `{}` | 11 |
| story_landmarks | ギルドハウス | Missing | Guildhouse | `{'Guildhouse': 2}` | 582 |
| story_landmarks | 聖テレサ女学院 | Missing | St. Teresa's Girls' Academy | `{"St. Teresa's Girls' Academy": 1, "St. Theresa Girls' Academy": 1}` | 161 |

### 3.4 Main Quest Areas (83 Areas — 76 Unanimous, 1 Existing `69. 鬼ノ膝元`, 6 Conflicting)
| # | JP | `0_MasterDB` EN | Conflict / Variants |
| ---: | :--- | :--- | :--- |
| 1 | ジュノー平野 | Juno Plains | Unanimous |
| 2 | パラス高原 | Pallas Peaks | Unanimous |
| 3 | ヘーベ丘陵 | Hebe Hill | Unanimous |
| 4 | ベスタ渓谷 | Vesta Valley | Unanimous |
| 5 | ケレス森林 | Ceres Forest | Unanimous |
| 6 | フローラ湖畔 | Flora Lake | **CONFLICT:** Flora Lake, Flora Lakeside |
| 7 | メティス大瀑布 | Metis Falls | Unanimous |
| 8 | イリス樹海 | Iris Woodlands | **CONFLICT:** Iris Forest, Iris Woodlands |
| 9 | フリガ雪原 | Frigga Frostplains | Unanimous |
| 10 | ロレッタ海岸 | Loretta Coast | Unanimous |
| 11 | ゲヌア砂漠 | Genua Desert | Unanimous |
| 12 | ボノニア砂丘 | Bononia Dunes | Unanimous |
| 13 | ドロテア湿地 | Dorothea Wetlands | **CONFLICT:** Dorothea Marsh, Dorothea Wetlands |
| 14 | ウジェニア熱地 | Eugenia Hotlands | Unanimous |
| 15 | タリア火山 | Thalia Volcano | Unanimous |
| 16 | テミス銀嶺 | Themis Snowpeaks | **CONFLICT:** Themis Silver Ridge, Themis Snowpeaks |
| 17 | フィデス氷原 | Fides Icefields | Unanimous |
| 18 | ファエトン原野・北部 | Phaethon Fields (North) | Unanimous |
| 19 | ファエトン原野・南部 | Phaethon Fields (South) | Unanimous |
| 20 | カスタリア樹林・西部 | Castalia Woods (West) | Unanimous |
| 21 | カスタリア樹林・東部 | Castalia Woods (East) | Unanimous |
| 22 | マティルド岩峯・南部 | Mathilde Ridges (South) | Unanimous |
| 23 | マティルド岩峯・北部 | Mathilde Ridges (North) | Unanimous |
| 24 | レディウス群峰・西麓 | Redius Rockies (West) | Unanimous |
| 25 | レディウス群峰・東麓 | Redius Rockies (East) | Unanimous |
| 26 | ペテロ大森林・西部 | Petro Forest (West) | Unanimous |
| 27 | ペテロ大森林・東部 | Petro Forest (East) | Unanimous |
| 28 | ディズタル河食岸・北部 | Diestal Ravine (North) | Unanimous |
| 29 | ディズタル河食岸・南部 | Diestal Ravine (South) | Unanimous |
| 30 | フテラ断崖・北部 | Photella Cliffs (North) | Unanimous |
| 31 | フテラ断崖・南部 | Photella Cliffs (South) | Unanimous |
| 32 | ファスキア森林・南部 | Fascia Forest (South) | Unanimous |
| 33 | ファスキア森林・東部 | Fascia Forest (East) | Unanimous |
| 34 | デクスティア岩崖・西壁 | Dexstia Cliffs - West Wall | Unanimous |
| 35 | デクスティア岩崖・東壁 | Dexstia Cliffs - East Wall | Unanimous |
| 36 | ヴェーナ湖畔道・南部 | Veena Lakeside Road - South Section | Unanimous |
| 37 | ヴェーナ湖畔道・北部 | Veena Lakeside Road - North Section | Unanimous |
| 38 | ラトゥス断崖・南部 | Ratus Cliffs - South Section | Unanimous |
| 39 | ラトゥス断崖・北部 | Ratus Cliffs - North Section | Unanimous |
| 40 | スカプ山系・西麓 | Scap Mountain Range - Western Foothills | Unanimous |
| 41 | スカプ山系・東麓 | Scap Mountain Range - Eastern Foothills | Unanimous |
| 42 | ペクトス氷峰・西壁 | Pectos Ice Peak - West Wall | Unanimous |
| 43 | ペクトス氷峰・東壁 | Pectos Ice Peak - East Wall | Unanimous |
| 44 | スクァーマ氷脈・西壁 | Squarma Ice Vein - West Wall | Unanimous |
| 45 | スクァーマ氷脈・東壁 | Squarma Ice Vein - East Wall | Unanimous |
| 46 | ラテリ連山・崖上 | Latteri Mountain Range - Cliff Top | Unanimous |
| 47 | ラテリ連山・崖下 | Latteri Mountain Range - Cliff Foot | Unanimous |
| 48 | エスタ荒野・南部 | Esta Wasteland - South Section | Unanimous |
| 49 | エスタ荒野・北部 | Esta Wasteland - North Section | Unanimous |
| 50 | ネロ岩礁・西部 | Nero Reef - West Section | Unanimous |
| 51 | ネロ岩礁・東部 | Nero Reef - East Section | Unanimous |
| 52 | ピニオン浜堤・西岸 | Pinion Beach Bank - West Shore | Unanimous |
| 53 | ピニオン浜堤・東岸 | Pinion Beach Bank - East Shore | Unanimous |
| 54 | トータティス砂岸・西部 | Totatis Sand Coast - West Section | Unanimous |
| 55 | トータティス砂岸・東部 | Totatis Sand Coast - East Section | Unanimous |
| 56 | オニュクス砂島・北部 | Onyx Sand Island - North Section | Unanimous |
| 57 | オニュクス砂島・南部 | Onyx Sand Island - South Section | Unanimous |
| 58 | クルース密林・東部 | Kruus Jungle - East Section | Unanimous |
| 59 | クルース密林・西部 | Kruus Jungle - West Section | Unanimous |
| 60 | カウダ砂浜・北部 | Kauda Sand Beach - North Section | Unanimous |
| 61 | カウダ砂浜・南部 | Kauda Sand Beach - South Section | Unanimous |
| 62 | プロピーナ岬 | Propiina Cape | **CONFLICT:** Propiina Cape, Propina Cape |
| 63 | アパレーユ街道・西側 | Apareille Road - West Side | Unanimous |
| 64 | アパレーユ街道・東側 | Apareille Road - East Side | Unanimous |
| 65 | キャッスル・オブ・パルフェ　城下町 | Castle of Parfait - Castle Town | Unanimous |
| 66 | ラモリール平原 | Lamoril Plains | Unanimous |
| 67 | 渦炎密林 | Whirling Flame Jungle | Unanimous |
| 68 | 思索樹海 | Forest of Contemplation | Unanimous |
| 69 | 鬼ノ膝元 | Devil's Steps | *(in terms.json #4029)* |
| 70 | 炎縄河 | Flame Rope River | Unanimous |
| 71 | 崩豹峠 | Fallen Leopard Pass | Unanimous |
| 72 | 怒錐ヶ岳 | Fury Awl Peak | Unanimous |
| 73 | 久遠氷河・南端 | Eternal Glacier - Southern Tip | Unanimous |
| 74 | 幽魂湿原 | Ghost-Soul Marshlands | Unanimous |
| 75 | 巨鯨城・近隣 | Giant Whale Castle - Vicinity | Unanimous |
| 76 | 忘却された町 | Forgotten Town | Unanimous |
| 77 | 黒曜に臨む丘 | Hill Overlooking Obsidian | Unanimous |
| 78 | 屍蝋の眠り城 | Castle of Sleeping Corpse Wax | Unanimous |
| 79 | はぐれ鬼の集落 | Stray Oni Settlement | Unanimous |
| 80 | 幻葬湖のほとり | Shore of Phantom Burial Lake | Unanimous |
| 81 | 影蚕の礼拝所 | Shadow Silkworm Shrine | Unanimous |
| 82 | 影の森・南西 | Shadow Forest - Southwest | Unanimous |
| 83 | シュガーブルームの三叉路 | Sugarbloom Crossroads | **CONFLICT:** Sugarbloom Crossroads, The Sugar Bloom Trident |

## 4. Official `glossary_detail` Missing Entries (54 / 81)

| DB ID | JP | `0_MasterDB` EN | Mentions | Proposed Domain |
| ---: | :--- | :--- | ---: | :--- |
| 1001 | アクドーイ商会 | Krook'd & Co. | 10 | terms.json |
| 1003 | アストルム | Astrum | 806 | terms.json |
| 1006 | アンネローゼ・フォン・シュテッヒパルム | Annerose von Stechpalm | 22 | nicknames.json (or alias) |
| 1007 | 魔瞳（イーヴィル・アイ） | Evil Eye | 0 | terms.json |
| 1010 | ウィスタリア家 | Wisteria Family | 73 | terms.json |
| 1011 | ヴェリオ火山 | Mount Verio | 11 | locations.json |
| 1012 | エステレラ街道 | Esterella Road | 10 | locations.json |
| 1013 | 深淵悠久＝翠翔裂空斬（エターナルアビス＝ディヴァイダー） | Eternal Abyss Divider | 0 | terms.json |
| 1014 | エルフ族 | Elvenfolk | 52 | terms.json |
| 1015 | エルフの森 | Elven Forest | 148 | locations.json |
| 1016 | 縁結びの花 | Matchmaking Flowers | 5 | terms.json |
| 1017 | オラル高山 | Mt. Ural | 5 | locations.json |
| 1018 | 音響盤 | Sound Record | 34 | terms.json |
| 1020 | カジノ | Casino | 389 | locations.json |
| 1022 | 盟約外典術式第666章（ギアスアポクリフォ・タイラントコード） | Geas Apocrypha: Tyrant Code | 0 | terms.json |
| 1023 | ギルド | Guild | 2639 | terms.json |
| 1025 | ギルドハウス | Guildhouse | 582 | locations.json |
| 1026 | クリスタルマウンテン | Crystal Mountain | 4 | locations.json |
| 1027 | 効率厨 | Efficiency-Oriented Person | 1 | skip (common noun/flavor) |
| 1028 | ゴーレム | Golem | 194 | terms.json |
| 1029 | 蒐集家（コレクター） | Collector | 0 | terms.json |
| 1030 | サラマンダーの血 | Salamander Blood | 1 | terms.json |
| 1032 | 熾炎戦鬼煉獄血盟暗黒団(ジ・オーダー・オブ・ゲヘナ・イモータルズ) | Order of Gehenna Immortals | 0 | terms.json |
| 1036 | あんパン | Sweet Bun | 86 | skip (common noun/flavor) |
| 1037 | ゲーム | gaming | 1450 | skip (common noun/flavor) |
| 2001 | だいじょぶマイフレンドくん１号 | My Little Buddy Mk I | 9 | terms.json |
| 2002 | 黄昏の都 | City of Twilight | 54 | locations.json |
| 2003 | 超能力 | Superpowers | 214 | terms.json |
| 2004 | 通信魔法 | Communication Magic | 229 | terms.json |
| 2007 | 壊し屋（デストロイヤー） | Destroyer | 0 | nicknames.json (or alias) |
| 2008 | 伝説の吸血鬼 | Legendary Vampire | 133 | nicknames.json (or alias) |
| 2010 | 洞窟 | Cave System | 328 | skip (common noun/flavor) |
| 2012 | トーゴク | Togoku | 255 | locations.json |
| 2015 | 馬車 | Carriage | 384 | skip (common noun/flavor) |
| 2016 | 獣人（ビースト）族 | Beastfolk | 0 | terms.json |
| 2018 | ヒューマン族 | Humanfolk | 13 | terms.json |
| 2019 | ファントムキャッツ | The Phantom Cat | 201 | terms.json |
| 2021 | プラノ平原 | Prano Plains | 14 | locations.json |
| 2024 | ＢＢ団 | BB Brigade | 146 | terms.json |
| 2025 | 防犯魔石 | Siren Amulet | 5 | terms.json |
| 2027 | ドングリ | Acorn | 89 | skip (common noun/flavor) |
| 3001 | 魔族 | Demon | 94 | terms.json |
| 3002 | 魔法具 | Magic Equipment | 32 | terms.json |
| 3003 | 魔法少女ベルルちゃん | Magical Girl Bella-Lou | 30 | terms.json |
| 3004 | 魔物 | Monsters | 10815 | terms.json |
| 3005 | 魔物討伐 | Monster Extermination | 111 | terms.json |
| 3006 | 魔除けのアミュレット | Protective Amulet | 1 | terms.json |
| 3007 | マルジェン海岸 | Marjan Coast | 56 | locations.json |
| 3009 | 幽霊 | Ghost | 807 | skip (common noun/flavor) |
| 3012 | ランドソル王家 | Landosol Royal Family | 6 | terms.json |
| 3013 | リア充 | Normies | 28 | skip (common noun/flavor) |
| 3016 | ルピ | Rupies | 411 | terms.json |
| 3017 | ロスト | Lost | 220 | terms.json |
| 3018 | 隻眼の悪魔（ワンアイドデビル） | One-Eyed Devil | 0 | nicknames.json (or alias) |

## 5. `unit_profile` Races (17), Roles (8) & Talents (5)

| JP | Units | In Glossary | `0_MasterDB` EN | Repo Variants |
| :--- | ---: | :--- | :--- | :--- |
| ヒューマン | 134 | No | humanfolk | `{'humanfolk': 1, 'Humanfolk': 1}` |
| 獣人族 | 61 | No | beastfolk | `{'beastfolk': 1, 'Beastfolk': 1}` |
| 魔族 | 52 | No | Demon | `{'Demon': 1, 'Demonfolk': 1}` |
| エルフ | 50 | No | elvenfolk | `{'elvenfolk': 1, 'Elvenfolk': 1}` |
| ドラゴン族 | 19 | No | dragonfolk | `{'dragonfolk': 1, 'Dragonfolk': 1}` |
| 妖魔人 | 9 | Yes | Monstress | `{'Monstress': 2}` |
| 鬼族 | 4 | No | demon clan | `{'demon clan': 1, 'Oni': 1}` |
| ウマ娘 | 4 | No | Umamusume | `{'Umamusume': 1, 'Uma Musume': 1}` |
| 機械人族 | 3 | No | Mechanoid | `{'Mechanoid': 1, 'Automaton': 1}` |
| 天使族 | 3 | No | Angelkin | `{'Angelkin': 1, 'Angel': 1}` |
| 宝石兎族 | 2 | No | Jewelrabbitfolk | `{'Jewelrabbitfolk': 1, 'Carbuncle': 1}` |
| ハーフエルフ | 2 | No | half elf | `{'half elf': 1, 'Half-elf': 1}` |
| 雪女 | 1 | No | Yuki-onna | `{'Yuki-onna': 1, 'Snow Woman': 1}` |
| 精霊 | 1 | No | — | `{'Spirit': 1}` |
| 半人半竜 | 1 | No | half-dragon | `{'half-dragon': 1, 'Half-human half-dragon': 1}` |
| ダークエルフ | 1 | No | Dark Elf | `{'Dark Elf': 2}` |
| ゾンビ | 1 | No | Zombie | `{'Zombie': 1, 'Zombies': 1}` |

## 6. Tier 1 Main Story Named NPCs (`MainStory freq >= 5`)

| JP | Main / Total Lines | Gender Hint | Existing Repo EN | Appears In (Human-Readable Metadata) |
| :--- | :---: | :--- | :--- | :--- |
| ハッピーちゃん | 15 / 138 | M (likely) | `{'Happy-chan': 1}` | Event "Summer Dream Refrain A Journey Beyond the Horizon" (Opening–Ending); Bond Story: Precia (Summer) (Ep. 1–Ep. 4); Bond Story: Precia (Valkyria) (Ep. 1–Ep. 4); +17 more |
| 宙 | 6 / 116 | verify | `{'Sora': 1, 'Sora Natsume': 1}` | Event "Dive Astrum The Seven Wishes and Echoes of Creation" (Ep. 1–Ending); Bond Story: Fio (Ep. 2); Main Story Arc 3 Ch. 12 (Deadly Battle in the Depths of Darkness) (Interlude ⅩⅤ) |
| オルロック伯爵 | 16 / 115 | M (likely) | `{'Count Orlok': 1}` | Event "Demon/Snow A Journey Through the Netherworld to Turn the Tide" (Opening–Ending); Event "VILLAINESS Evade Kyouka's Bizarre Doom Ending!" (Ep. 3, Ending); Main Story Arc 3 Ch. 11 (The Erosion of “Justice”) (Ep. 4, Ep. 6); +1 more |
| ゾラ | 40 / 51 | verify | `{'Zora': 1}` | Main Story Arc 2 Ch. 13 (The Captive Ameth) (Ep. 8, Ep. 10); Event "Dive Astrum The Seven Wishes and Echoes of Creation" (Ep. 4, Ep. 5) |
| キイロ | 20 / 22 | verify | `{'Kiiro': 3}` | Main Story Arc 2 Ch. 6 (A Steamy Journey Through O-Edo) (Ep. 7, Ep. 9); Main Story Arc 2 Ch. 9 (Grand Duel! [Rage Legion]) (Ep. 1, Ep. 3); Main Story Arc 2 Ch. 11 (The Game of the Void and the Demonic) (Ep. 1, Ep. 5); +6 more |
| ぺんぽこりん | 12 / 20 | verify | `{'Penpokorin': 1, 'Pempokorin': 1}` | Main Story Arc 2 Ch. 4 (Temporary Classmates) (Ep. 7, Ep. 8, Ep. 9); Event "Criminal Rookie The Angels' Paradox" (Ep. 5); Main Story Arc 2 Ch. 11 (The Game of the Void and the Demonic) (Ep. 2, Ep. 3); +2 more |
| フェイスレス | 20 / 20 | verify | `{'Faceless': 1}` | Main Story Arc 3 Ch. 1 (Reverse World) (Interlude Ⅰ); Main Story Arc 3 Ch. 13 (The Arrival of the Illusory Realm) (Ep. 6); Main Story Arc 3 Ch. 9 (Operation: Rescue Sheffy) (Interlude ⅩⅠ) |
| クー・シー | 16 / 20 | verify | `{'Cu Sith': 1}` | Main Story Arc 3 Ch. 13 (The Arrival of the Illusory Realm) (Ep. 1–Substory Ⅹ); Bond Story: Liza (Ep. 1, Ep. 3); Main Story Arc 3 Ch. 10 (The Dark Conspiracy of Gio Nivlhel) (Ep. 2, Ep. 5, Ep. 6); +1 more |
| ナイフペロリーヌ氏 | 6 / 20 | M (likely) | `{'Mr. Knife Licker': 1}` | Event "Demon/Snow A Journey Through the Netherworld to Turn the Tide" (Ep. 5, Ending); Main Story Arc 3 Ch. 11 (The Erosion of “Justice”) (Ep. 2); Event "VILLAINESS Evade Kyouka's Bizarre Doom Ending!" (Ep. 3) |
| TYPE-R | 19 / 19 | verify | `{}` | Main Story Arc 2 Ch. 15 (Overture to the Endgame) (Ep. 2–Ep. 7); Main Story Arc 2 Ch. 11 (The Game of the Void and the Demonic) (Ep. 9, Ep. 10); Main Story Arc 3 Ch. 11 (The Erosion of “Justice”) (Ep. 3) |
| 万能人形 | 16 / 18 | verify | `{'All-Purpose Doll': 1, 'Omnifork': 1}` | Main Story Arc 2 Ch. 5 (Dragons and the Crucible of Gold) (Ep. 7, Ep. 8, Ep. 10); Main Story Arc 2 Ch. 3 (The Storm Begins) (Ep. 13, Ep. 14, Ep. 16); Main Story Arc 2 Ch. 9 (Grand Duel! [Rage Legion]) (Ep. 3, Ep. 4); +2 more |
| 終炎の巨神 | 18 / 18 | verify | `{'Giant God of the Last Flame': 1}` | Main Story Arc 2 Ch. 14 (The Utopia Closes) (Ep. 4, Ep. 6); Main Story Arc 2 Ch. 16 (End World) (Ep. 1–Ep. 7); Main Story Arc 2 Ch. 15 (Overture to the Endgame) (Ep. 10) |
| エリスの使徒 | 17 / 17 | verify | `{'Apostle of Eris': 1}` | Main Story Arc 2 Ch. 13 (The Captive Ameth) (Ep. 4, Ep. 6, Ep. 7); Main Story Arc 2 Ch. 10 (The Beastfolk Nation of Centaurus) (Ep. 9); Main Story Arc 2 Ch. 15 (Overture to the Endgame) (Ep. 7) |
| ラストドラゴン | 13 / 13 | verify | `{'Last Dragon': 1, 'Lust Dragon': 1}` | Main Story Arc 3 Ch. 15 (The Guiding Young Lord) (Interlude ⅩⅩⅡ); Main Story Arc 3 Ch. 17 (Re:alize) (Ep. 4); Main Story Arc 3 Ch. 16 (Three-Way Struggle for Supremacy) (Ep. 3) |
| リ・ピュセル | 12 / 12 | verify | `{'Li Pucelle': 1}` | Main Story Arc 3 Ch. 6 (Alter Maiden vs. the Bandy Sisters) (Interlude Ⅶ); Main Story Arc 3 Ch. 8 (Princess Summit of the Four Worlds) (Interlude Ⅸ) |
| TYPE-Q | 11 / 11 | verify | `{}` | Main Story Arc 2 Ch. 15 (Overture to the Endgame) (Ep. 2–Ep. 7); Main Story Arc 2 Ch. 11 (The Game of the Void and the Demonic) (Ep. 9, Ep. 10) |
| TYPE-P | 11 / 11 | verify | `{}` | Main Story Arc 2 Ch. 15 (Overture to the Endgame) (Ep. 2–Ep. 7); Main Story Arc 2 Ch. 11 (The Game of the Void and the Demonic) (Ep. 9, Ep. 10) |
| 八斗神局長 | 10 / 10 | verify | `{'Director Yatogami': 1}` | Main Story Arc 3 Ch. 1 (Reverse World) (Interlude Ⅰ) |
| ゴーストゴウシン | 8 / 8 | verify | `{'Ghost Gorschin': 1}` | Main Story Arc 3 Ch. 10 (The Dark Conspiracy of Gio Nivlhel) (Ep. 6) |
| Ｍ３号 | 5 / 5 | verify | `{'Subject M3': 1}` | Main Story Arc 2 Ch. 11 (The Game of the Void and the Demonic) (Interlude ⅩⅠ) |
| シュテッヒバルム | 5 / 5 | verify | `{'Stechevalm': 1}` | Main Story Arc 2 Ch. 15 (Overture to the Endgame) (Ep. 2) |
| 死魔エナガ | 5 / 5 | verify | `{'Death Demon Long-tailed Tit': 1}` | Main Story Arc 3 Ch. 13 (The Arrival of the Illusory Realm) (Ep. 2); Main Story Arc 3 Ch. 10 (The Dark Conspiracy of Gio Nivlhel) (Ep. 3); Main Story Arc 3 Ch. 11 (The Erosion of “Justice”) (Ep. 5) |
| M９号 | 5 / 5 | verify | `{'M9': 1}` | Main Story Arc 3 Ch. 16 (Three-Way Struggle for Supremacy) (Interlude ⅩⅩⅧ) |

## 7. Major Tier 2 Event / Recurring Named NPCs (`Total Lines >= 40`)

| JP | Lines (Stories) | Gender Hint | Existing Repo EN | Appears In (Human-Readable Metadata) |
| :--- | :---: | :--- | :--- | :--- |
| モーラ | 685 (10) | verify | `{'Mora': 2}` | Event "Magical Girl Side Story Magical★Noirs!" (Opening–Ending); Event "Magical Admiral Lovely★Monika Let's Go! Magical Quartet!" (Ep. 1–Ending); Event "Magical Girls: The Two of Them, Misty & Purely" (Opening–Ending); +7 more |
| マリア | 406 (5) | verify | `{'Maria': 2}` | Event "The Steel Saint and the Misfits of the Sacred Academy" (Opening–Ending); Event "Midwinter's Midsummer and the Heretics of the Sacred Academy" (Opening–Ending); Bond Story: Chloe (School Festival) (Ep. 3); +2 more |
| アンチビースト | 327 (12) | verify | `{'Antibeast': 1, 'Anti-beast': 1, 'Anti-Beast': 1}` | Event "Magical Girl Side Story Magical★Noirs!" (Opening–Ep. 6); Event "Magical Admiral Lovely★Monika Let's Go! Magical Quartet!" (Ep. 1–Ep. 6); Event "Magical Girls: The Two of Them, Misty & Purely" (Opening–Ep. 6); +9 more |
| ラフィ | 321 (5) | verify | `{'Rafi': 1}` | Event "Happy Happenings The Twin Angels of Happiness and a Christmas Eve Gift" (Opening–Ending); Event "Happy Change Angels" (Opening–Ending); Special Event "5th Anniversary"; +2 more |
| スバル | 315 (6) | verify | `{'Subaru': 1}` | Event "Re:Zero — Enjoying Another World's Summer" (Opening–Ending); Event "Re:ZERO -Sharing Lunch in Another World-" (Opening, Ep. 6, Ending); Bond Story: Rem (Summer) (Ep. 4); +3 more |
| ジャック | 285 (9) | verify | `{'Jack': 1}` | Event "Halloween Sabers Scramble! Operation: Capture the Fluffies" (Ep. 3–Ending); Event "Trick or Pudding! The Promised Halloween Party" (Ep. 1–Ending); Event "Merry Plin Christmas! The Girl Who Soars Through the Sky and Her Heartfelt Sweets"; +6 more |
| カガミ | 283 (3) | verify | `{'Kagami': 1}` | Event "Favo! Love! All Together! The Supreme Festival and a Girl's Secret Fandom" (Ep. 1–Ending); Event "Steamy Year-End Tale A Toast to the First Sunrise"; Event "Vampire Folklore A Banquet of Night and Beauty" |
| 霊界の王 | 242 (8) | M (likely) | `{'King of the spirit world': 1}` | Event "Halloween Sabers Scramble! Operation: Capture the Fluffies" (Ending); Event "Merry Plin Christmas! The Girl Who Soars Through the Sky and Her Heartfelt Sweets"; Event "Sweet Tiny Stage! The Rookie Actress and the Little Lady"; +5 more |
| ラジニカーント | 235 (4) | verify | `{'Rajnikanth': 1}` | Event "Dive Astrum The Seven Wishes and Echoes of Creation" (Ep. 1, Ep. 2, Ending); Bond Story: Labyrista (Alpha) (Ep. 1); Bond Story: Labyrista (Ep. 1); +1 more |
| 鈴 | 208 (5) | F (likely) | `{'Rin': 1}` | Bond Story: Rin (Ep. 4, Ep. 8, Ep. 11); Bond Story: リン（ハロウィン） (Ep. 4); Tower of Luna Ch. 13 ("Out of Sync: Work & Rest") (Ep. 5); +2 more |
| アリス | 182 (5) | F (likely) | `{'Alice': 1}` | Event "Rino in Wonderland: Little Alice and the Book of Hope" (Ep. 1–Ending); Bond Story: Ayumi (Wonderland) (Ep. 1, Ep. 3); Special Event "5th Anniversary"; +2 more |
| クライ | 179 (2) | verify | `{'Cry': 1}` | Event "Super Steel Maiden Gigantic Roche ~Sortie in Force! 4.1 Seconds Before Landosol Explodes~" (Ep. 3–Ending); Bond Story: Aoi (Pilot) (Ep. 1–Ep. 4) |
| パック | 174 (4) | verify | `{'Pack': 1, 'Puck': 1}` | Event "Re:Zero — Enjoying Another World's Summer" (Opening–Ending); Event "Re:ZERO -Sharing Lunch in Another World-" (Opening–Ending); Bond Story: Emilia (Ep. 1–Ep. 8); +1 more |
| アサヒ | 164 (5) | verify | `{'Asahi': 2}` | Event "Misato Summer Cheer! The Midsummer Nine Chasing Their Dreams" (Opening–Ending); Bond Story: Hatsune (Summer) (Ep. 3); Special Event "5th Anniversary"; +2 more |
| ダイチ | 164 (4) | M (likely) | `{'Daichi': 2}` | Event "Misato Summer Cheer! The Midsummer Nine Chasing Their Dreams" (Opening–Ending); Bond Story: Hatsune (Summer) (Ep. 3); Special Event "5th Anniversary"; +1 more |
| キーリ | 153 (1) | verify | `{'Kiri': 1}` | Bond Story: Kasumi (Ep. 6–Ep. 12) |
| ローズメン | 150 (5) | verify | `{'Rosemen': 1, 'Roseman': 1}` | Event "Debutante Shangri-La: A Holy Night's Love Game" (Opening–Ending); Bond Story: Lyrael (Christmas) (Ep. 1); Special Event "5th Anniversary"; +2 more |
| ランプの魔神 | 148 (3) | M (likely) | `{'Genie of the Lamp': 1}` | Event "Romancing Sarasaria The Desert Bride and the Mysterious Lamp" (Ep. 5, Ep. 6, Ending); Bond Story: Saren (Salasaria) (Ep. 2, Ep. 3, Ep. 4); Bond Story: Ruka (Salasaria) (Ep. 1, Ep. 2, Ep. 3) |
| バロメッツ | 146 (3) | M (likely) | `{'Baromets': 1}` | Event "Maho Maho Miracle Journey! The Traveling Girl and the Great Tree at the World's End" (Ep. 5, Ep. 6, Ending); Event "Grand Dream Parade The Jewel Rabbit and Her Secret Friends" (Ep. 5, Ep. 6, Ending); Event "Tribal Spirits A Bridge of Swords and Pride" |
| ミラ | 143 (1) | verify | `{}` | Event "Liberate the Eden In the Future Where We Meet Again" (Ep. 3–Ending) |
| フローエ | 143 (2) | F (likely) | `{'Floe': 1}` | Event "Love & Punishment Christmas Delivered by a Devil" (Opening–Ending); Event "Happy Team M.I.C! "Special Mission": Are Adults Forbidden to "Do Their Best"!?" (Ep. 3, Ep. 6) |
| マシュー | 129 (1) | verify | `{'Matthew': 2}` | Event "Ring Out! Scream! Halloween Ghost Festival" (Ep. 1–Ending) |
| ドラモ | 122 (10) | verify | `{}` | Event "Dragon Explorers"; Event "Starlight Princess Re:M@STER!"; Event "The Angelic Foundation and the Saintly School Lycéennes"; +7 more |
| カジノ王 | 116 (1) | verify | `{'Casino King': 2}` | Event "Hand Over the Treasure! The Invisible Stealers" (Opening–Ep. 6) |
| わたあめちゃん | 107 (12) | verify | `{'Cotton candy-chan': 1}` | Event "Halloween Sabers Scramble! Operation: Capture the Fluffies" (Ep. 1–Ending); Event "Merry Plin Christmas! The Girl Who Soars Through the Sky and Her Heartfelt Sweets"; Event "Sweet Tiny Stage! The Rookie Actress and the Little Lady"; +9 more |
| モーヴ | 107 (1) | verify | `{'Mauve': 1}` | Event "Connect with Blue The Girl's Journey to the Sky" (Ep. 3–Ep. 6) |
| サンタクロース | 104 (4) | M (likely) | `{'Santa Claus': 1}` | Event "Present Panic! The Santas of Landosol" (Opening–Ending); Event "Love & Punishment Christmas Delivered by a Devil" (Ep. 2, Ep. 6, Ending); Bond Story: Miyako (Christmas) (Ep. 1, Ep. 4); +1 more |
| 織姫 | 102 (1) | verify | `{}` | Event "Tales of a Tanabata Swordsman: A Summer Love Flowing Through the Heavens" (Ep. 2–Ending) |
| ベス | 100 (4) | verify | `{'Beth': 1}` | Bond Story: Vampy (Ep. 3–Ep. 12); Event "New Year's Gio Gehenna The Snake Maiden and the Twin Swordmistresses"; Bond Story: Vampy (Summer) (Ep. 3); +1 more |
| ブラド | 100 (1) | verify | `{'Brad': 1}` | Event "Vampire Folklore A Banquet of Night and Beauty" (Opening–Ending) |
| マリステラ | 100 (1) | verify | `{'Maristella': 1}` | Event "Assemble! Alkes & Twilight The Dark Doctor and the Two Alchemists" (Ep. 1–Opening) |
| みゅ～ちゃん | 98 (1) | verify | `{'Myu~chan': 1}` | Event "Little Summer Memories: A Little Happiness Found at the Shore" (Ep. 1–Ep. 6) |
| アスラ | 94 (1) | M (likely) | `{'Asla': 1}` | Event "Liberate the Eden In the Future Where We Meet Again" (Ep. 5–Ending) |
| マッド・ジョー | 94 (1) | verify | `{'Mud Joe': 1}` | Event "Bandit Returns The Lawless Sisters of the Flame Nation" (Ep. 1–Ep. 6) |
| 森神 | 92 (1) | verify | `{'Morigami': 1}` | Event "New Year's Dreamers! — Happy New Year, Meteor!?" (Ep. 2–Ending) |
| トミヱ | 92 (1) | verify | `{'Tomie': 1}` | Event "Midwinter's Midsummer and the Heretics of the Sacred Academy" (Opening–Ending) |
| ハナ | 88 (6) | verify | `{'Hana': 2}` | Event "Little Brave Halloween Night!" (Ep. 4–Ending); Special Event "5th Anniversary"; Special Event "Raid Event" (Ep. 10, Ep. 11); +3 more |
| プチグリフォン | 82 (9) | verify | `{'Mini-Gryphon': 1, 'Petit Grifon': 1, 'Petit Griffon': 1}` | Bond Story: Mimi (Ep. 5–Ep. 12); Bond Story: Misogi&Mimi&Kyouka (Ep. 2, Ep. 3); Bond Story: Mimi (Halloween) (Ep. 1, Ep. 3); +6 more |
| ガストン | 82 (1) | M (likely) | `{}` | Event "Debutante Shangri-La: A Holy Night's Love Game" (Ep. 1–Ep. 6) |
| エディ | 80 (1) | M (likely) | `{'Eddie': 2}` | Event "Ring Out! Scream! Halloween Ghost Festival" (Ep. 1–Ending) |
| ニャット | 80 (11) | verify | `{'Nyat': 1}` | Bond Story: Shiori (Ranger) (Ep. 1–Ep. 4); Event "Dears A Promise of 'Welcome Home' and 'I'm Home'" (Opening–Ending); Event "Wizarding Aoharu Days — The Magic Academy and the Miraculous Bell"; +8 more |
| 善 | 78 (5) | M (likely) | `{'Zen': 1}` | Bond Story: シェフィ（ヴァードラッヘ） (Ep. 4); Bond Story: Sheffy (Ep. 11); Bond Story: Sheffy (New Year) (Ep. 4); +2 more |
| ロゼッタ | 72 (9) | verify | `{'Rosetta': 2}` | Bond Story: Yuni (Ep. 2–Ep. 8); Bond Story: Yuni (School Festival) (Ep. 1, Ep. 2); Event "Midwinter's Midsummer and the Heretics of the Sacred Academy" (Opening–Ending); +6 more |
| ゴーストファーザー | 70 (1) | M (likely) | `{'Ghost Father': 2}` | Event "Ring Out! Scream! Halloween Ghost Festival" (Ep. 2–Ep. 6) |
| 詠斗 | 70 (3) | verify | `{'Eito': 1}` | Bond Story: Muimi (Ep. 4, Ep. 7); Bond Story: Muimi (Liberator) (Ep. 4); Special Event "5th Anniversary" (Ep. 10) |
| アクダイカン | 69 (4) | M (likely) | `{'Evil Magistrate': 2}` | Event "Shogun's Travelogue: The White-Winged Samurai" (Ep. 4, Ep. 6); Special Event "5th Anniversary"; Special Event "Raid Event" (Ep. 19, Ep. 20); +1 more |
| トイキング | 64 (1) | verify | `{}` | Event "Mind to Mind! Aoi and the Toy Friends" (Ep. 3–Ending) |
| メガトイキング | 64 (1) | verify | `{}` | Event "Mind to Mind! Aoi and the Toy Friends" (Ep. 5, Ep. 6) |
| 監査官 | 60 (2) | verify | `{'Inspector': 1}` | Event "The Four Farming Warriors: Endeavors of a Broke Ranch" (Ep. 1, Ep. 3, Ep. 6); Event "Steamy Year-End Tale A Toast to the First Sunrise" (Ep. 6) |
| ビクター | 60 (1) | verify | `{'Victor': 2}` | Event "Ring Out! Scream! Halloween Ghost Festival" (Ep. 1–Ending) |
| 布武機 | 60 (3) | M (likely) | `{'Fubuki': 1}` | Bond Story: Fubuki (Ep. 4); Bond Story: Fubuki (Summer) (Ep. 4); Extra Story: Birthday Story |
| ゴードン | 59 (1) | M (likely) | `{}` | Event "Episode of Pirates The Cursed Treasure of Pirate Island" (Ep. 1–Ep. 5) |
| プロモーター | 58 (2) | verify | `{}` | Bond Story: Suzuna (Ep. 10, Ep. 12); Bond Story: Yori (Christmas) (Ep. 2) |
| 島クジラ | 57 (5) | M (likely) | `{'Island Whale': 2}` | Event "Ooma's Great Waterless Operation The Secretive One and the Forbidden Sea" (Ep. 5, Ep. 6); Event "Tamaki and Mifuyu's Desert Island 0-Rupie Life!" (Ep. 6); Event "Ironclad Nightmare"; +2 more |
| ハンゾウ | 57 (5) | verify | `{'Hanzo': 1, 'Hanzou': 1}` | Event "The Four Farming Warriors: Endeavors of a Broke Ranch" (Ep. 1, Ep. 3, Ep. 6); Event "Romancing Sarasaria The Desert Bride and the Mysterious Lamp" (Ep. 4, Ep. 6); Special Event "5th Anniversary"; +2 more |
| 招き猫 | 57 (3) | verify | `{'Beckoning Cat': 1}` | Event "The Cat and Dagashi Café — Welcome to Café Nachkatz" (Ep. 5, Ep. 6, Ending); Event "Grand Dream Parade The Jewel Rabbit and Her Secret Friends" (Ep. 5, Ep. 6); Event "Chilling Haunted Coast Summer Resort Thrillers" |
| 嘆きの女神 | 56 (2) | verify | `{'Goddess of Woe': 1, 'Goddess of Sorrow': 1}` | Event "Landosol's Ace Detective: The Case of the Woeful Stalker" (Ep. 3, Ep. 5, Ep. 6); Event "VILLAINESS Evade Kyouka's Bizarre Doom Ending!" (Ep. 5) |
| 時の管理人 | 56 (2) | verify | `{}` | Event "Inori SOS!! Time-Traveling Dragons" (Opening–Ep. 4); Bond Story: Homare (Ep. 6) |
| 裁判長 | 56 (2) | verify | `{'Judge': 1}` | Event "The Infernal Detective Everything Becomes W (Web)" (Opening–Ep. 5); Event "Romancing Sarasaria The Desert Bride and the Mysterious Lamp" |
| ドラゴンもどき | 55 (13) | verify | `{'Pseudo-Dragon': 1, 'Dragon-like': 1}` | Event "Dragon Explorers" (Ep. 6); Event "The Steel Saint and the Misfits of the Sacred Academy"; Event "Endless Summer Production A Midsummer Paradise for Two"; +10 more |
| 委員長 | 55 (1) | verify | `{'Student council president.': 1}` | Event "Wizarding Aoharu Days — The Magic Academy and the Miraculous Bell" (Ep. 1–Ending) |
| 飲み仲間 | 53 (2) | F (likely) | `{'Drinking Buddies': 1}` | Bond Story: Yukari (Christmas) (Ep. 1, Ep. 3); Event "Enjoy & Refresh! Bumpy Girls' Camp" (Ep. 1, Ep. 3) |
| 補佐 | 53 (1) | verify | `{'Assistance': 1}` | Event "Tribal Spirits A Bridge of Swords and Pride" (Ep. 1–Ep. 6) |
| ロイド | 52 (1) | verify | `{'Lloyd': 1}` | Event "Cinderella Lessons: Glamorous Days Taste Like Apples" (Ep. 1–Ending) |
| フレディ | 52 (1) | M (likely) | `{}` | Event "Cooly Fury Boot Camp — The Demon Instructor, the Whip, and... Candy?" (Ep. 2–Ending) |
| ダークエルフ | 52 (1) | verify | `{'Dark Elf': 2}` | Event "The Grand Revenge of Lady Kanon ~With a Side of Tsundere Pink~" (Ep. 1–Ep. 6) |
| 海の家の店主 | 52 (4) | verify | `{'Beach House Owner': 1, 'Beach house owner': 1}` | Event "Summer Dream Refrain A Journey Beyond the Horizon" (Opening–Ending); Bond Story: Kokkoro (Summer) (Ep. 8); Bond Story: Rem (Summer) (Ep. 1, Ep. 4); +1 more |
| ラビリΘ | 52 (1) | F (likely) | `{'Labyri-theta(Θ)': 1}` | Event "Labyrinth -reboot The Signposts of Overlapping Dawns" (Ep. 4, Ep. 5) |
| サーカス団の団長 | 52 (1) | verify | `{}` | Bond Story: マホ（ドリームパーク） (Ep. 1, Ep. 2, Ep. 3) |
| ウィル | 51 (1) | M (likely) | `{}` | Event "Debutante Shangri-La: A Holy Night's Love Game" (Ep. 2–Ending) |
| マイフレンドくん | 50 (5) | M (likely) | `{'My Friend-kun': 1}` | Event "Mind to Mind! Aoi and the Toy Friends" (Opening–Ending); Bond Story: アオイ（作業服） (Ep. 3, Ep. 4); Event "Enjoy & Refresh! Bumpy Girls' Camp" (Opening, Ep. 4, Ep. 5); +2 more |
| マーサ | 50 (1) | verify | `{'Martha': 1}` | Event "Cinderella Lessons: Glamorous Days Taste Like Apples" (Ep. 1–Ending) |
| 刹鬼 | 50 (2) | verify | `{'Satsuki': 1}` | Bond Story: Satsuki (Ep. 4); Extra Story: Birthday Story |
| お客さん | 48 (5) | verify | `{'Customer': 2, 'Spectators': 1}` | Bond Story: タマキ（カフェ） (Ep. 1, Ep. 2, Ep. 3); Bond Story: Ninon (Ep. 10); Bond Story: Arisa (Ep. 8); +2 more |
| 老旅人 | 47 (1) | M (likely) | `{'Old traveler': 1}` | Event "Maho Maho Miracle Journey! The Traveling Girl and the Great Tree at the World's End" (Opening–Ending) |
| ドーマウス | 47 (2) | verify | `{'Dormouse': 2}` | Event "Connect with Blue The Girl's Journey to the Sky" (Opening–Ending); Bond Story: Vikala (Ep. 1–Ep. 4) |
| 彦星 | 46 (1) | M (likely) | `{}` | Event "Tales of a Tanabata Swordsman: A Summer Love Flowing Through the Heavens" (Ep. 2–Ending) |
| ヒューズ | 46 (1) | verify | `{'Hughes': 2, 'Fuse': 1}` | Event "Ring Out! Scream! Halloween Ghost Festival" (Ep. 1–Ending) |
| 過去イノリ | 46 (1) | F (likely) | `{}` | Event "Inori SOS!! Time-Traveling Dragons" (Ep. 1–Ep. 6) |
| 優男 | 46 (2) | M (likely) | `{}` | Event "The Cat and Dagashi Café — Welcome to Café Nachkatz" (Ep. 2, Ending); Guild Story: Twilight Caravan (Ep. 1) |
| みほ | 46 (2) | verify | `{'Miho': 1}` | Event "Princess & Panzer! This Is the Plan That Connects Us!" (Opening–Ending); Bond Story: Miho (GuP) (Ep. 4) |
| スピカ | 46 (4) | verify | `{'Spica': 2}` | Bond Story: Ameth (Gunner) (Ep. 4); Bond Story: Saren (Gunner) (Ep. 4); Bond Story: Kururu (Christmas) (Ep. 4); +1 more |
| 司祭 | 45 (4) | F (likely) | `{}` | Event "New Year's Day Twinkle Crisis!" (Ep. 1, Ep. 5, Ending); Bond Story: Suzume (New Year) (Ep. 1, Ep. 2, Ep. 3); Bond Story: Yui (New Year) (Ep. 3); +1 more |
| 鳳子 | 45 (2) | verify | `{'Houko': 1}` | Bond Story: Ho-oh (Ep. 4); Extra Story: Birthday Story |
| 駄菓子屋 | 44 (1) | F (likely) | `{}` | Bond Story: Inori (New Year) (Ep. 1–Ep. 4) |
| ラーゴ | 43 (9) | verify | `{'Lago': 1}` | Bond Story: Inori (Ep. 9, Ep. 12); Bond Story: Homare (Ep. 1, Ep. 2, Ep. 3); Event "Steamy Year-End Tale A Toast to the First Sunrise" (Opening–Ep. 6); +6 more |
| ナンシー | 43 (1) | verify | `{}` | Event "Debutante Shangri-La: A Holy Night's Love Game" (Ep. 2–Ending) |
| 撮影スタッフ | 43 (2) | verify | `{}` | Bond Story: スズナ（編入生） (Ep. 1, Ep. 3, Ep. 4); Bond Story: Suzuna (Ep. 9) |
| 大柄な男 | 43 (1) | M (likely) | `{}` | Bond Story: Saren (Salasaria) (Ep. 1, Ep. 2, Ep. 3) |
| 御者 | 42 (12) | verify | `{'Cabman': 1}` | Event "Summer Dream Refrain A Journey Beyond the Horizon" (Opening); Bond Story: Sheffy (Ep. 3); Bond Story: Kasumi (Summer) (Ep. 1); +9 more |
| チュウジ | 41 (4) | verify | `{'Chuji': 1, 'Chuuji': 1}` | Event "Sweet Tiny Stage! The Rookie Actress and the Little Lady" (Ep. 5, Ep. 6); Event "Grand Dream Parade The Jewel Rabbit and Her Secret Friends" (Ep. 5, Ep. 6, Ending); Special Event "5th Anniversary"; +1 more |
| ブローカー | 41 (2) | M (likely) | `{}` | Event "Little Summer Memories: A Little Happiness Found at the Shore" (Ep. 3, Ep. 4); Bond Story: Ayumi (Phantom Thief) (Ep. 3) |
| 大人ソノ | 41 (5) | verify | `{'Adult Sono': 3}` | Event "Assemble! Alkes & Twilight The Dark Doctor and the Two Alchemists" (Ep. 6); Extra Story; Event "Nozomi's One-Day Manager Diary Welcome to Alces Atelier" (Ep. 4); +2 more |
| ひったくり | 41 (3) | M (likely) | `{}` | Bond Story: Nanaka (Ep. 2); Bond Story: Ninon (Ep. 9); Bond Story: リン（ハロウィン） (Ep. 2) |
| 変貌大妃 | 40 (3) | verify | `{'Metamorph Regnant': 1, 'Metamorph Monarch': 1}` | Event "Liberate the Eden In the Future Where We Meet Again"; Event "I Wish These Hands I Clasp"; Event "Dive Astrum The Seven Wishes and Echoes of Creation" (Opening) |
| ヴァンパイアハンター | 40 (1) | M (likely) | `{'Vampire Hunter': 1}` | Bond Story: Vampy (Ep. 12) |
| オーマの老婆 | 40 (1) | F (likely) | `{}` | Bond Story: Akino (Summer) (Ep. 1, Ep. 2, Ep. 3) |
| 倭 | 40 (2) | F (likely) | `{'Yamato': 1}` | Bond Story: Yamato (Ep. 4); Extra Story: Birthday Story |
| 幸乃 | 40 (2) | F (likely) | `{'Yukino': 1}` | Bond Story: Yukino (Ep. 4); Extra Story: Birthday Story |

## 8. Missing Real-World Playable Character Aliases (Top 40 by Frequency)

| Real-World JP | Canonical Avatar | Entity ID | Total Lines | Appears In |
| :--- | :--- | ---: | ---: | :--- |
| 優衣 | Yui (ユイ) | 1123 | 556 | Bond Story: Yui (New Year) (Ep. 4, Ep. 7); Bond Story: Yui (Princess) (Ep. 4); +14 more |
| 怜 | Rei (レイ) | 1040 | 517 | Bond Story: Rei (New Year) (Ep. 4, Ep. 7); Bond Story: Rei (Ep. 4, Ep. 8, Ep. 11); +14 more |
| 咲恋 | Saren (サレン) | 1078 | 517 | Bond Story: Saren (Ep. 4, Ep. 8, Ep. 11); Bond Story: Saren (Salasaria) (Ep. 4); +13 more |
| かすみ | Kasumi (カスミ) | 1066 | 463 | Bond Story: Kasumi (Ep. 4, Ep. 8, Ep. 11); Bond Story: Kasumi (Summer) (Ep. 4); +11 more |
| ひより | Hiyori (ヒヨリ) | 1100 | 457 | Bond Story: Hiyori (Ep. 4, Ep. 8, Ep. 11); Bond Story: Hiyori (New Year) (Ep. 4, Ep. 7); +11 more |
| 似々花 | Neneka (ネネカ) | 1097 | 389 | Event "Dive Astrum The Seven Wishes and Echoes of Creation" (Ep. 1–Ending); Bond Story: Neneka (Alpha) (Ep. 1, Ep. 2); +8 more |
| 恵理子 | Eriko (エリコ) | 1063 | 366 | Bond Story: Eriko (Ep. 4, Ep. 8, Ep. 11); Bond Story: Eriko (Summer) (Ep. 4); +6 more |
| 静流 | Shizuru (シズル) | 1080 | 359 | Bond Story: Shizuru (Ep. 4, Ep. 8, Ep. 11); Bond Story: Shizuru (Summer) (Ep. 4); +8 more |
| 栞 | Shiori (シオリ) | 1079 | 344 | Bond Story: Shiori (Ep. 4, Ep. 8, Ep. 11); Bond Story: Shiori (Ranger) (Ep. 4); +8 more |
| たまき | Tamaki (タマキ) | 1089 | 333 | Bond Story: Tamaki (Ep. 4, Ep. 8, Ep. 11); Bond Story: タマキ（カフェ） (Ep. 4); +6 more |
| 鏡華 | Kyouka (キョウカ) | 1003 | 330 | Bond Story: Kyouka (Ep. 4, Ep. 8, Ep. 11); Bond Story: Kyouka (Summer) (Ep. 4); +8 more |
| 深月 | Mitsuki (ミツキ) | 1114 | 321 | Bond Story: Mitsuki (Ep. 4, Ep. 8, Ep. 11); Bond Story: ミツキ（オーエド） (Ep. 4); +6 more |
| 望 | Nozomi (ノゾミ) | 1098 | 312 | Bond Story: Nozomi (Ep. 4, Ep. 8, Ep. 11); Bond Story: Nozomi (Summer) (Ep. 4); +6 more |
| 真歩 | Maho (マホ) | 1108 | 309 | Bond Story: Maho (Ep. 4, Ep. 8, Ep. 11); Bond Story: マホ（ドリームパーク） (Ep. 4); +5 more |
| 碧 | Aoi (アオイ) | 1043 | 308 | Bond Story: Aoi (Ep. 4, Ep. 8, Ep. 11); Bond Story: アオイ（作業服） (Ep. 4); +5 more |
| まひる | Mahiru (マヒル) | 1107 | 301 | Bond Story: Mahiru (Ep. 4, Ep. 8, Ep. 11); Bond Story: Mahiru (Christmas) (Ep. 4); +4 more |
| 璃乃 | Rino (リノ) | 1038 | 292 | Bond Story: Rino (Ep. 4, Ep. 8, Ep. 11); Bond Story: Rino (Wonderland) (Ep. 4); +7 more |
| 紫布菜 | Sheffy (シェフィ) | 1023 | 290 | Bond Story: Sheffy (Ep. 4, Ep. 10, Ep. 11); Bond Story: Sheffy (New Year) (Ep. 4); +9 more |
| 嘉夜 | Kaya (カヤ) | 1068 | 283 | Bond Story: Kaya (Ep. 4, Ep. 8, Ep. 11); Tower of Luna Ch. 25 ("Fierce Battle! The Clash of Dragon-Beast Fists") (Ep. 5); +5 more |
| 茉莉 | Matsuri (マツリ) | 1106 | 283 | Bond Story: Matsuri (Ep. 4, Ep. 8, Ep. 11); Bond Story: Matsuri (Wild) (Ep. 4); +4 more |
| ゆかり | Yukari (ユカリ) | 1124 | 282 | Bond Story: Yukari (Ep. 4, Ep. 8, Ep. 11); Bond Story: Yukari (Summer) (Ep. 4); +4 more |
| 秋乃 | Akino (アキノ) | 1045 | 280 | Bond Story: Akino (Ep. 4, Ep. 8, Ep. 11); Bond Story: Akino (Summer) (Ep. 4); +8 more |
| しのぶ | Shinobu (シノブ) | 1082 | 278 | Bond Story: Shinobu (Ep. 4, Ep. 8, Ep. 11); Bond Story: シノブ（パイレーツ） (Ep. 4); +4 more |
| つむぎ | Tsumugi (ツムギ) | 1091 | 276 | Bond Story: Tsumugi (Ep. 4, Ep. 8, Ep. 11); Tower of Luna Ch. 5 ("Haunted House, Hidden Hearts") (Ep. 5); +4 more |
| 鈴奈 | Suzuna (スズナ) | 1085 | 272 | Bond Story: Suzuna (Ep. 4, Ep. 8, Ep. 11); Bond Story: Suzuna (Halloween) (Ep. 4); +5 more |
| 智 | Tomo (トモ) | 1093 | 269 | Bond Story: Tomo (Ep. 4, Ep. 8, Ep. 11); Bond Story: Tomo (Magical) (Ep. 4); +4 more |
| すずめ | Suzume (スズメ) | 1086 | 257 | Bond Story: Suzume (Ep. 4, Ep. 8, Ep. 11); Bond Story: Suzume (Spring) (Ep. 4); +5 more |
| 真琴 | Makoto (マコト) | 1105 | 254 | Bond Story: Makoto (Ep. 4, Ep. 8, Ep. 11); Bond Story: Makoto (Commander) (Ep. 4); +9 more |
| 祈梨 | Inori (イノリ) | 1058 | 251 | Bond Story: Inori (Ep. 4, Ep. 8, Ep. 11); Tower of Luna Ch. 27 ("A Grand Adventure of Villains") (Ep. 5); +5 more |
| 伊緒 | Io (イオ) | 1057 | 243 | Bond Story: Io (Ep. 4, Ep. 8, Ep. 11); Bond Story: Io (Noir) (Ep. 4); +8 more |
| 流夏 | Ruka (ルカ) | 1039 | 242 | Bond Story: Ruka (Ep. 4, Ep. 8, Ep. 11); Bond Story: Ruka (Salasaria) (Ep. 4); +5 more |
| みそぎ | Misogi (ミソギ) | 1112 | 239 | Bond Story: Misogi (Ep. 4, Ep. 8, Ep. 11); Bond Story: Misogi (Halloween) (Ep. 4); +6 more |
| 真那 | Kaiser Insight (カイザーインサイト) | 1041 | 237 | Event "Dive Astrum The Seven Wishes and Echoes of Creation" (Ep. 1–Ending); Bond Story: Kaiser Insight (Ep. 4); +6 more |
| 美里 | Misato (ミサト) | 1111 | 234 | Bond Story: Misato (Ep. 4, Ep. 8, Ep. 11); Bond Story: Misato (New Year) (Ep. 4); +4 more |
| より | Yori (ヨリ) | 1126 | 233 | Bond Story: Yori (Ep. 4, Ep. 8, Ep. 11); Bond Story: Yori (Christmas) (Ep. 4); +4 more |
| 美咲 | Misaki (ミサキ) | 1110 | 233 | Bond Story: Misaki (Ep. 4, Ep. 8, Ep. 11); Bond Story: Misaki (Stage) (Ep. 4); +3 more |
| 美冬 | Mifuyu (ミフユ) | 1115 | 231 | Bond Story: Mifuyu (Ep. 4, Ep. 8, Ep. 11); Bond Story: ミフユ（作業服） (Ep. 4); +5 more |
| 帆稀 | Homare (ホマレ) | 1104 | 216 | Bond Story: Homare (Ep. 4, Ep. 8); Bond Story: Homare (New Year) (Ep. 4); +4 more |
| 純 | Jun (ジュン) | 1084 | 213 | Bond Story: Jun (Ep. 4, Ep. 8, Ep. 11); Bond Story: Jun (Christmas) (Ep. 4); +4 more |
| 宮子 | Miyako (ミヤコ) | 1118 | 213 | Bond Story: Miyako (Ep. 4, Ep. 8, Ep. 11); Bond Story: Miyako (Halloween) (Ep. 4); +4 more |
