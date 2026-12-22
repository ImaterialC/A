# Batch 3 Ballot I Collision Evidence

- Pinned glossary: `ImaterialC/PriconneRe-TL@4c47d723c25014b7df3ca2fbd90df7679500b4c2:docs/glossary/glossary.json` (retrieved with `git show`).
- Translation tree scanned read-only: `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text`; 1978 `.txt` files, 235374 non-regex `LHS=RHS` lines.
- Corpus root: `D:\A\Glossary`; story occurrence counts cover BondStory, MainStory, EventStory, GuildStory, ExtraStory, TowerStory only. Counts are literal non-overlapping JP surface occurrences.

## 1. Ballot I existing-translation census

For each exact JP surface, translation hits are LHS keys containing that surface. RHS candidates are capitalized English token runs (including internal spaces, hyphens, and apostrophes); counts are matching lines and examples show one file. Common sentence-initial words were removed from the displayed top five. These are candidates, not definitive term alignments, because this mechanical pass does not semantically align JP and EN clauses.

| JP candidate | Story occurrences | Top RHS renderings (count; example file) | LHS hits |
|---|---:|---|---:|
| `オクトー` | 1302 | `Octo` (158; `0_MasterDB/Units/Muimi_106101.txt`), `Noemu` (24; `Event/59/59. Liberate.txt`), `Okto` (15; `Event/59/59. Liberate.txt`), `Muimi` (12; `Character/MuimiL.txt`), `Daigo` (8; `Event/59/59. Liberate.txt`) | 224 |
| `こころ` | 719 | `Kokoro` (52; `Chapter4UI.txt`), `Kokkoro` (24; `Event/47/Remember Part 1 Episode 2 This world.txt`), `Kokoro Natsume` (9; `Character/5_NamesStory.txt`), `Heart` (7; `Character/KokkoroR.txt`), `The` (6; `Event/88/SummerDreamRefrain.txt`) | 116 |
| `希留耶` | 893 | `Kiruya` (35; `Character/5_NamesStory.txt`), `Pecorine` (11; `Character/5_NamesStory.txt`), `Momochi Kiruya` (7; `Character/5_NamesStory.txt`), `Kyaru` (3; `Event/47/Remember Part 1 Episode 2 This world.txt`), `And` (3; `Story/2_/Chapter_13.txt`) | 53 |
| `ゴウシン` | 322 | `Goushin` (23; `Story/2_/Chapter_1.txt`), `Gorschin` (17; `Story/2_/Chapter_1.txt`), `Chairman Goushin` (17; `Story/2_/Chapter_3.txt`), `Chairman Gorschin` (14; `Story/2_/Chapter_1.txt`), `Creditta` (10; `Story/2_/Chapter_2.txt`) | 103 |
| `グルーヌイ` | 340 | `Grenouille` (35; `Event/99/ReBirthEventStory.txt`), `Senior Agent Grenouille` (7; `Story/3_/Arc 3 Chapter 11/ErosionOfJusticeP2.txt`), `You` (5; `Event/99/ReBirthEventStory.txt`), `Gurunui` (4; `Home Screen/Lind_HS.txt`), `Warlock` (4; `Story/3_/Arc 3 Chapter 12/Arc3Chapter12Part2.txt`) | 61 |
| `ヴォルガーノ` | 371 | `Volgano` (79; `Character/1_Names.txt`), `Wurm` (10; `Character/5_NamesStory.txt`), `Lima` (9; `Story/3_/Arc_3_Chapter_3.txt`), `Mr` (8; `Home Screen/CroceA_HS.txt`), `I'll` (8; `Story/3_/Arc_3_Chapter_1.txt`) | 93 |
| `デュラン` | 87 | `Duran` (14; `Event/103 Uma/103_UmaSp.txt`), `Princess` (3; `Story/3_/Arc 3 Chapter 11/ErosionOfJusticeP2.txt`), `And` (2; `Event/97/VillainessEvent.txt`), `Grandpa Duran` (2; `Event/97/VillainessEvent.txt`), `I'm` (2; `Story/3_/Arc 3 Chapter 12/Arc3Chapter12Part1.txt`) | 18 |
| `ミーア` | 462 | `Mia` (30; `Event/103 Uma/103_UmaSp.txt`), `Kishi` (4; `Story/Character/Naana/NanaBonds.txt`), `Gio Gehenna` (3; `Event/103 Uma/103_UmaSp.txt`), `In` (3; `Event/82/82_Title and Recab.txt`), `Miia` (3; `Event/82/82_Title and Recab.txt`) | 41 |
| `ポポおじいさん` | 79 | `Grandpa Popo` (83; `Event/102/ToBeConnectedEventStory.txt`), `Yes` (9; `Event/102/ToBeConnectedEventStory.txt`), `Thank` (8; `Story/3_/Arc_3_Chapter_4.txt`), `But` (7; `Event/102/ToBeConnectedEventStory.txt`), `Knight` (7; `Story/Character/ChroceS/SubmarineCroce.txt`) | 95 |
| `マサキ` | 356 | `Masaki` (60; `0_MasterDB/Units/Neneka_107001.txt`), `Neneka` (19; `Story/2_/Chapter_13.txt`), `Lord Masaki` (7; `Event/99/ReBirthEventStory.txt`), `Hehe` (5; `Event/64/64_7.txt`), `The` (5; `Story/2_/Chapter_10.txt`) | 78 |
| `ダイゴ` | 286 | `Daigo` (22; `Character/5_NamesStory.txt`), `Noemu` (4; `Event/59/59. Liberate.txt`), `Okto` (4; `Event/59/59. Liberate.txt`), `Rajiraji` (3; `Character/5_NamesStory.txt`), `Daigo's Memories Part` (3; `Event/59/59. Liberate.txt`) | 29 |
| `ラジラジ` | 300 | `Rajiraji` (26; `Character/5_NamesStory.txt`), `Rajraj` (10; `Story/2_/Chapter_9.txt`), `Neneka` (4; `Story/2_/Chapter_13.txt`), `Daigo` (3; `Character/5_NamesStory.txt`), `Reminiscence` (3; `Event/59/59. Liberate.txt`) | 57 |
| `ミロク` | 589 | `Miroku` (162; `Enemy/BossDesc.txt`), `Miroku's` (16; `Story/2_/Chapter_10.txt`), `And` (15; `Story/2_/Chapter_13.txt`), `Eris` (14; `Story/2_/Chapter_11.txt`), `Zane` (11; `Story/2_/Chapter_11.txt`) | 197 |
| `ミネルヴァ` | 771 | `Minerva` (284; `Event/102/ToBeConnectedEventStory.txt`), `Minerva's` (57; `Event/102/ToBeConnectedEventStory.txt`), `Lady Minerva` (42; `Event/71/71_3.txt`), `Eris` (39; `Event/71/71_2.txt`), `The` (31; `Event/71/71_3.txt`) | 466 |
| `フィオ` | 831 | `Fio` (236; `0_MasterDB/Z_Shared.txt`), `I'm` (20; `Event/71/71_1.txt`), `Ameth` (17; `Event/71/71_3.txt`), `Fio's` (14; `Event/71/71_10.txt`), `Oh` (11; `Event/71/71_5.txt`) | 295 |
| `フレイヤ` | 798 | `Freyja` (182; `Character/1_Names.txt`), `Freiya` (27; `Story/3_/Arc 3 Chapter 6/Episode 4 - Amid the Steam.txt`), `Freya` (21; `Story/3_/Arc 3 Chapter 11/ErosionOfJusticeP1.txt`), `You` (15; `Story/3_/Arc 3 Chapter 11/ErosionOfJusticeP2.txt`), `But` (14; `Story/3_/Arc 3 Chapter 12/Arc3Chapter12Part1.txt`) | 271 |
| `レジェンドオブアストルム` | 219 | `Legend` (180; `Event/102/102_pv.txt`), `Astrum` (171; `Event/102/102_pv.txt`), `The` (22; `Event/102/102_pv.txt`), `Astrum'` (16; `Story/2_/Chapter_12.txt`), `It` (10; `Story/2_/MirokuRaid.txt`) | 195 |
| `ミネルヴァの懲役` | 63 | `Minerva's Imprisonment` (29; `Story/2_/Chapter_12.txt`), `The` (12; `Story/2_/Chapter_11.txt`), `Minerva's` (6; `Event/102/ToBeConnectedEventStory.txt`), `Astrum` (6; `Story/2_/Chapter_3.txt`), `Minerva's Imprisonment'` (5; `Story/2_/Chapter_10.txt`) | 48 |
| `再構築` | 121 | `Reconstruction` (43; `Event/94/LabyrinthRebootEvent.txt`), `It` (9; `Enemy/BossDesc.txt`), `The` (8; `Event/71/71_4.txt`), `Yui` (5; `Event/71/71_10.txt`), `Before` (5; `Event/71/71_4.txt`) | 103 |
| `再々構築` | 24 | `Astrum` (4; `Story/3_/Arc 3 Chapter 12/Arc3Ch12IntXVRIV.txt`), `Reconstruction` (3; `Story/3_/Arc 3 Chapter 11/ErosionOfJusticeP2.txt`), `The` (3; `Story/3_/Arc 3 Chapter 12/Arc3Ch12IntXVRIV.txt`), `Legend` (3; `Story/3_/Arc 3 Chapter 12/Arc3Ch12IntXVRIV.txt`), `And` (2; `Event/94/LabyrinthRebootEvent.txt`) | 23 |
| `記憶の欠片` | 50 | `Collect` (110; `0_MasterDB/Items.txt`), `Summer` (12; `0_MasterDB/Items.txt`), `Halloween` (6; `0_MasterDB/Items.txt`), `Holiday` (6; `0_MasterDB/Items.txt`), `New Year` (6; `0_MasterDB/Items.txt`) | 121 |
| `動物苑` | 50 | `Menagerie` (5; `0_MasterDB/Units/Lima_105201.txt`), `What` (2; `0_MasterDB/Units/Lima_105201.txt`), `Landosol` (2; `Event/1/1_0.txt`), `Caon` (2; `Event/1/1_0.txt`), `Yeah` (2; `Event/55/UltFes_Intimacy.txt`) | 9 |
| `ギルド管理協会` | 211 | `Guild Management Association` (92; `Abyss Battle/Abyss Battle.txt`), `Karin` (15; `Caravan/Caravan_MiniGames.txt`), `If` (13; `Caravan/Caravan_Buddy.txt`), `Guild Association` (11; `Event/76/Dangerous_Vacation_Story.txt`), `This` (10; `Abyss Battle/Abyss Battle.txt`) | 129 |
| `認識の修正` | 79 | `The` (11; `Event/98/PrincessundPanzer.txt`), `Perception Correction` (8; `Event/98/PrincessundPanzer.txt`), `Legend` (7; `Event/99/ReBirthEventStory.txt`), `Astrum` (7; `Event/99/ReBirthEventStory.txt`), `And` (5; `Event/99/ReBirthEventStory.txt`) | 76 |
| `基創錬成` | 38 | `Original Transmutation` (22; `Event/100/UntouchableIslandEventStory.txt`), `ORIGINAL TRANSMUTATION` (3; `Event/79/AlkesFirstEvent.txt`), `Genesis Refinement` (2; `Character/LouiseMarie.txt`), `All` (2; `Event/86/AlcesTwilightEvent.txt`), `Then` (2; `Story/Character/NozomiAl/AlchemyNozomin.txt`) | 30 |
| `象牙の塔` | 36 | `Ivory Tower` (3; `0_MasterDB/Units/Yuni_111001.txt`), `Magic` (2; `0_MasterDB/Units/Yuni_111001.txt`), `The` (2; `0_MasterDB/Units/Yuni_111001.txt`), `Though` (2; `0_MasterDB/Units/Yuni_111001.txt`), `While` (1; `Event/37/37_0.txt`) | 6 |
| `黄泉の食卓` | 52 | `Dinner Table` (21; `Event/102/ToBeConnectedEventStory.txt`), `Netherworld` (18; `Event/102/ToBeConnectedEventStory.txt`), `Underworld` (7; `Event/91/DemonSnowStory.txt`), `The` (6; `Event/91/DemonSnowStory.txt`), `If` (5; `Event/91/DemonSnowStory.txt`) | 38 |
| `深い庭` | 40 | `Deep Garden` (29; `Event/102/ToBeConnectedEventStory.txt`), `Lului` (7; `Event/91/DemonSnowStory.txt`), `Gio Nivlhel` (6; `Event/97/VillainessEvent.txt`), `My` (5; `Event/91/DemonSnowStory.txt`), `To` (4; `Event/97/97_event.txt`) | 34 |
| `隻眼の悪魔` | 13 | `One-Eyed Devil` (9; `0_MasterDB/Units/Mitsuki_105101.txt`), `The` (4; `0_MasterDB/Units/Mitsuki_105101.txt`), `I'm` (3; `Story/3_/Arc 3 Chapter 16/PickYour PrincessScenes.txt`), `Physical` (2; `0_MasterDB/Units/Mitsuki_105101.txt`), `Her` (2; `0_MasterDB/Units/Mitsuki_105101.txt`) | 12 |
| `グランドリームパーク` | 164 | `Grand Dream Park` (128; `0_MasterDB/Units/Kururu(Christmas)_141901.txt`), `Kururu` (22; `Event/75/75_1.txt`), `Grand Dream Park'` (8; `Event/75/75_1.txt`), `Maho` (8; `Event/75/75_1.txt`), `It's` (7; `0_MasterDB/Units/Kururu(Christmas)_141901.txt`) | 144 |
| `プリンセスフォーム` | 159 | `Princess Form` (109; `GuildHouse/Kyaru_P_GH.txt`), `I'm` (13; `Home Screen/KyaruP_HS.txt`), `But` (12; `Event/47/Remember Part 2 Episode 1 The Heart Piercing Oracle.txt`), `Pecorine` (12; `Story/2_/Chapter_1.txt`), `Change` (11; `GuildHouse/Kyaru_P_GH.txt`) | 145 |
| `プリンセスナイト` | 431 | `Princess Knight` (193; `0_MasterDB/Units/Muimi_106101.txt`), `Princess Knights` (31; `Event/99/ReBirthEventStory.txt`), `You` (23; `0_MasterDB/Units/Muimi_106101.txt`), `Vision Empress` (22; `Event/93/YuivsMisora.txt`), `The` (20; `Event/102/ToBeConnectedEventStory.txt`) | 329 |
| `ソルオーブ` | 165 | `Sol Orbs` (89; `Event/71/71_10.txt`), `Sol Orb` (73; `Event/71/71_2.txt`), `Eris` (13; `Event/71/71_2.txt`), `The` (12; `Event/90/AndIWillEvent.txt`), `Miroku` (10; `Story/2_/Chapter_13.txt`) | 174 |
| `ソルの塔` | 255 | `Sol` (149; `Album/Glossary.txt`), `Tower` (147; `Album/Glossary.txt`), `Sol Tower` (45; `Event/47/Remember Part 2 Episode 2 The Resolve to Convey The Past and Present.txt`), `The` (27; `Album/Glossary.txt`), `Landosol` (15; `Album/Glossary.txt`) | 214 |
| `ルナの塔` | 23 | `Tower` (165; `0_MasterDB/Enemies.txt`), `Luna` (106; `0_MasterDB/Enemies.txt`), `Luna Chapter` (66; `en_story_titles.txt`), `Episode` (55; `en_story_titles.txt`), `The` (22; `Enemy/BossDesc.txt`) | 222 |

## 2. Targeted `jp_exclude` false-positive candidates

Scanned 162 `mode=auto` character/nickname JP surfaces and aliases (length ≤4). Pure katakana uses the glossary `katakana_word` default/override and its katakana adjacency block; those candidates were searched in ConstText/UIText for adjoining Japanese item/UI context. `none` candidates were searched across requested story/UI files and retained only when embedded against adjacent Japanese compound text. Speaker labels and ordinary honorific/particle mentions were excluded.

| Entry ID | Surface | Suspicious containing phrase | Count | Example file |
|---:|---|---|---:|---|
| — | — | No qualifying phrase found | 0 | — |

## 3. `gender_status == unverified` dialogue evidence

Up to five JP corpus lines per entry are included when the primary surface or a listed alias appears. Existing English pronoun check searches RHS lines whose LHS contains the surface, for standalone `he/she/it/they` and inflections; absence is marked explicitly.

### 2017 — 姉貴 / Aneki

- JP `BondStory/BondStory_1233.md:194` — カリザ: 知ってんだろ、こいつは姉貴でもなんでもねー 勝手に名乗ってるだけだっ！！
- JP `BondStory/BondStory_1265.md:82` — ヴルム: 姉貴、心配しすぎ。 そんなに気になるならついてけば？
- JP `BondStory/BondStory_1265.md:316` — ヴルム: 落ち着きなって、姉貴。 そんなにウロウログルグル歩いてたら 前世のバウムクーヘンに戻るんじゃない？
- JP `BondStory/BondStory_1265.md:320` — ヴルム: ……ん。 ヴォルさん、姉貴クーヘン。あっちあっち。
- JP `BondStory/BondStory_1265.md:321` — リンド: 姉貴クーヘンっ！？
- EN pronoun `Event/102/102_last login.txt:7` (her, it): See? Kuro-san says so too.\nThink of it as some much-needed re-laxation.\nBesides, you're the one who said we could rely on her more, Sis.
- EN pronoun `Event/102/ToBeConnectedEventStory.txt:51` (They, they): My Sis and Lady Lyrael both... they're so overprotective. And so kind-hearted. They worry about me, while being so considerate...
- EN pronoun `Event/102/ToBeConnectedEventStory.txt:246` (She, her, she): The same goes for Sis. She's overly serious, weak, and a complete mess sometimes... But even so, she's just been trying to live her life!
- EN pronoun `Event/102/ToBeConnectedEventStory.txt:449` (THEY, them): MY SIS... OUR PEOPLE... THEY'RE ALL IMPORTANT TO ME!\nThe feelings that make me want to save them!\nTHEY COULDN'T POSSIBLY BE FAKE!!!
- EN pronoun `Event/102/ToBeConnectedEventStory.txt:564` (it): Ah... I can't put any strength into my wings... If I splat onto the ground like this, I wonder if it'll hurt worse than one of Sis's punches...

### 2021 — オニギリちゃん / Onigiri-chan

- JP `BondStory/BondStory_1260.md:145` — クリア: オニギリちゃんや、ハッピーちゃんもいますし。 冒険をしながら、これ以上面倒見てあげることは……
- JP `BondStory/BondStory_1392.md:9` — ペコリーヌ: わたしもミホちゃんと一緒で楽しいです！ ほら、オニギリちゃんも楽しそうですよ☆
- JP `BondStory/BondStory_1392.md:10` — オニギリちゃん: ぴっ♪　ぴっ♪　ぎゅ～♪
- JP `BondStory/BondStory_1392.md:11` — ペコリーヌ: それじゃあ、もっともっと速度をあげちゃいましょう！ オニギリちゃん！　操縦手の{player_name}くん！ お願いします☆
- JP `BondStory/BondStory_1392.md:12` — オニギリちゃん: ぴっ！
- EN pronoun `Event/103 Uma/Uma Collab Event Story & Scenario.txt:153` (she): This is my precious friend, {playername}-kun, and she is Onigiri-chan! Heyas~☆
- EN pronoun `Event/103 Uma/Uma Collab Event Story & Scenario.txt:178` (it): Of course it is☆ Then let's get on board of Onigiri-chan and~
- EN pronoun `Event/98/PrincessundPanzer.txt:574` (it): Oh, of course, it's also thanks to Onigiri-chan who pulls the car for us☆ Right, Onigiri-chan♪
- EN pronoun `Story/3_/Arc 3 Chapter 13/Arc3Chapter13Summary.txt:11` (her): In Oedo, Riri and the others care for Onigiri-chan while discussing what lies ahead. Later, {playername} is suddenly asked by Liza to look after her beloved dog Cu Sith, and readily agrees.
- EN pronoun `Story/3_/Arc 3 Chapter 13/FallingIntoAVisionCh4toSubL.txt:152` (It): Ah... Umm... It looks like Onigiri-chan's finished eating. ...Let's clean and tidy up the place.

### 2033 — ホムちゃん / Homu-chan

- JP `EventStory/EventStory_5204.md:286` — イロハ: それじゃあいくよ、ホムちゃん！！ はああっ！！
- JP `EventStory/EventStory_5204.md:287` — ホムンホムン: 誰がホムちゃんだぁっ！！ ウオオーッ！！
- JP `EventStory/EventStory_5204.md:665` — イロハ: ホムちゃん飛んでったーっ！！
- JP `EventStory/EventStory_5204.md:670` — イロハ: ホムちゃん戻ってきたーっ！！
- JP `EventStory/EventStory_5204.md:807` — 子どもイロハ: あははっ！　ホムちゃん！！ ほらほら、こっちだよーっ！！
- EN pronoun `Event/86/86_Event.txt:43` (her): Ah! Hom-chan's escaping\nwith Grandma on her shoulder!?

### 1161 — キロン / Chiron

- JP `BondStory/BondStory_1409.md:59` — ？？？: ──ターゲット変更。 風の精エウロスを捕獲する。キロン。
- JP `BondStory/BondStory_1409.md:60` — キロン: 風圧の影響を考慮した照準補正が完了。 攻撃を開始します、ファイア。
- JP `BondStory/BondStory_1411.md:405` — キロン: 訂正します。この場で待機モードに入っていたところ、 【美食殿】およびアーモンドアイによる会話が開始。 介入のタイミングはトライ＆エラーを繰り返し、今やっと──
- JP `BondStory/BondStory_1411.md:406` — ルクバト: …………キロン、ランドソル郊外のバ場を分析して。
- JP `BondStory/BondStory_1411.md:407` — キロン: 承知しました。本日の天候は晴れ。 郊外の芝は良バ場。 ランドソルの芝は高めの含水率を示しますが、良好な排水性と──
- EN pronoun `Story/4_/Part 4 Chapter 1 Interludes.txt:127` (she): Chiron, add Shaula to the blacklist.\nI have no idea what she's thinking, she's far too dangerous.
- EN pronoun `Story/4_/Part 4 Chapter 1.txt:313` (their, they): Chiron, neutralize the enemy before they can take up their weapons.\n...I'm going to rest my eyes for a moment.
- EN pronoun `Story/4_/Part 4 Chapter 1.txt:638` (they): I've seen what they're capable of. Chiron.\nLet's finish this quickly and head home.
- EN pronoun `Story/4_/Part 4 Chapter 1.txt:668` (them): I had been wondering why Chiron defeated those monsters back then.\nBut if the reason was the points gained from killing them, then that explains everything.
- EN pronoun `Story/4_/Part 4 Chapter 1.txt:786` (his, their, they): {playername} and his companions triumphed over Rukbat and Chiron. With the time limit fast approaching, they pinned their hopes on the information held by Euros.

### 1162 — メトシェラ / Methuselah

- JP `MainStory/MainStory_2301.md:1008` — ノヴァ: アァ、ソウダッタ、ダガ心配ハナイ。 イザトイウトキハ、メトシェラガテヲカス。
- JP `MainStory/MainStory_2301.md:1009` — ルクバト: そう、メトシェラが…… またシャウラが戻ってきたら面倒だし、あっちで話そう。
- Existing EN pronoun evidence in matching LHS lines: none found.

### 1163 — シェラ / Shera

- JP `MainStory/MainStory_2301.md:1005` — ？？？: ……ちがう。 敵の情報聞きに来た。 シェラお姉ちゃんに『おつかい』頼まれたから。
- JP `MainStory/MainStory_2301.md:1008` — ノヴァ: アァ、ソウダッタ、ダガ心配ハナイ。 イザトイウトキハ、メトシェラガテヲカス。
- JP `MainStory/MainStory_2301.md:1009` — ルクバト: そう、メトシェラが…… またシャウラが戻ってきたら面倒だし、あっちで話そう。
- Existing EN pronoun evidence in matching LHS lines: none found.

### 1164 — アリー / Ari

- JP `BondStory/BondStory_1001.md:358` — [Outline] 夢の中でチアリーディングの部活中にケガをしたひよりは{0}に応援される。夢の中でお互いに応援しあったことを覚えていたヒヨリは、現実でも応援しあう関係になろうと話すのだった。
- JP `BondStory/BondStory_1123.md:50` — ピュアリー★シオリ: …………
- JP `BondStory/BondStory_1123.md:51` — ピュアリー★シオリ: ……あ、あれ？　この格好……
- JP `BondStory/BondStory_1123.md:52` — ピュアリー★シオリ: ……やった、やりました！ 私、魔法少女になれました！
- JP `BondStory/BondStory_1123.md:53` — ピュアリー★シオリ: でも、どうして急にできたんだろう…… さっきまで全然ダメだったのに、あの人を助けようと必死に……
- EN pronoun `0_MasterDB/Furniture.txt:3053` (her, it): A bow imbued with love and hope, said to appear when a certain magical incantation is chanted. Resonating with Shiori's pure and innocent feelings, it transforms her into Magical Huntress Purely★Shiori. All together now: "My arrows of love 
- EN pronoun `0_MasterDB/Items.txt:436` (it): A special currency that can only be earned in the arena. You can use it at the arena shop.
- EN pronoun `0_MasterDB/Items.txt:439` (it): A special currency that can only be earned in the Princess Arena. You can use it in the Princess Arena shop.
- EN pronoun `Arena.txt:112` (their): Defeat an opponent and you will take their place in the rankings. You will face opponents of similar or higher rank than your own. Work your way up the ranking, and win Arena Coins and Jewels!
- EN pronoun `Event/89/SummerAnemosSummerQualia.txt:331` (it): We're offering a beach baseball experience! Come and sweat it out with us in this youthful atmosphere☆ Oh, cheerleaders are also welcome!

### 1165 — カレイドフェニックス / Kaleid Phoenix

- JP `BondStory/BondStory_1347.md:124` — 村人: ああ、あの庭園なら── 少し前に暴走したカレイドフェニックスが燃やしていったよ。 あとかたもなく。
- JP `BondStory/BondStory_1347.md:203` — 荒くれ男: 知ってるとも。六凶の一柱、カレイドフェニックスだろ？
- JP `BondStory/BondStory_1347.md:233` — 荒くれ男: うわっ！？　なんだ今の炎は！？ カレイドフェニックスが放ったのか！？
- JP `BondStory/BondStory_1347.md:265` — 荒くれ女: かないっこない……人間ワザじゃないよ…… やっぱりあの子は、『六凶』の一柱、 カレイドフェニックスなんだ……！
- JP `BondStory/BondStory_1360.md:127` — 驚安店の店員: さぁ、今からタイムサービスだぁぁぁっ！ 数量限定！　早い者勝ち！　もってけ泥棒！ さらには超レアな『カレイドフェニックスのエリクサー』が緊急入荷だ！
- EN pronoun `Event/92/GreatDetectiveofPurgatory.txt:1150` (it): There's no way that this land of Gio Gehenna will be shaken by a little bit of natural development! This is the same land that withstood the rampaging flames that the former "me", the Purgatory Phoenix, unleashed upon it.
- EN pronoun `Event/95/95_Sub.txt:169` (It, it): It may not rival the Kaleid Phoenix, but capturing and eating it is no small feat.\nThat said, the nourishment it provides is guaranteed.\nThink of it as training alongside a meal.
- EN pronoun `Story/3_/Arc 3 Chapter 5/Arc3_Chapter5.txt:217` (it): Could it be that the flame-spreading bird monster is trying to burn Gio Gehenna to the ground?\nIf I remember correctly, it's called 'Kaleid Phoenix'...
- EN pronoun `Story/3_/Arc 3 Chapter 5/Arc3_Chapter5.txt:222` (them): That was one of them from earlier. \nKaleid Phoenix, the “Incandescent Phoenix'.
- EN pronoun `Story/3_/Arc 3 Chapter 5/Arc3_Chapter5.txt:265` (her, their, they): Against the 'Kaleid Phoenix', one of the Six Calamities, who is threatening to burn this world to ashes, {playername}'s group has risen up to the challenge. Having finalized their strategy, they seek cooperation from Nea and her allies. And

### 1166 — ハニハニちゃん / HaniHani-chan

- JP `BondStory/BondStory_1383.md:305` — ペコリーヌ: ……メリッサさん。 あなたにとっての食卓は、ハニハニちゃんと共にあったんですね。
- JP `EventStory/EventStory_5213.md:3` — [Outline] ペコリーヌの体調を危惧したクレジッタは、謎の生物ハニハニちゃんの提案でランドソル万博を開催。他世界の王女らも招かれ活気づくが、ペコリーヌは王家の装備の反動と罪悪感から、未だ食欲を失っていた。
- JP `EventStory/EventStory_5213.md:64` — ハニハニちゃん: あたしの名前はハニハニちゃん。ハニかみ屋さんの憎いヤツ。 好きな数字は82。好きな構造はハニカム構造。 好きな言葉は「歯には歯を」好きな古代遺物は、はにわハニ～♪
- JP `EventStory/EventStory_5213.md:66` — ハニハニちゃん: えええ……初対面の相手に気持ち悪いっていってきたこの人…… ハニだけに、ハニ衣着せぬ毒舌猫娘たまハニ……
- JP `EventStory/EventStory_5213.md:68` — ハニハニちゃん: むっ！　ちょっとそこのドラゴン少女たまっ！ ハニハニちゃんは着ぐるみじゃないハニよっ！ 生まれた時からこの姿！　中には誰もおらんハニっ！
- EN pronoun `Event/95/95_Event.txt:4` (her): Concerned about Pecorine’s condition, Creditta accepted a proposal from the mysterious creature HaniHani-chan and held the Landsol Expo. Princesses from other worlds were invited, filling the city with energy, but Pecorine—burdened by the b
- EN pronoun `Event/95/95_Event.txt:7` (it, their): Just as the cooking showdown began, traps had been set within the food at the venue. Audience members and judges who tasted it lost their reason amid an abnormal surge of exhilaration. The mastermind behind the chaos was Melissa the Hellish
- EN pronoun `Event/95/95_Event.txt:32` (her, it, she): Hani-Hani explains that, in order to be utterly ruthless, Melissa had been drinking poison herself. Though the awakened Melissa denies it, eating the onigiri given by {playername} lifts the poison’s effects, and she returns to her true, gen
- EN pronoun `Event/95/GrandCruRoyalEventStoryFULL.txt:620` (She, she): Mm! Hey, dragon girl over there! Honey Honey-chan isn't a plush costume! She's been like this since she was born! There's no one inside, honey!
- EN pronoun `Event/95/GrandCruRoyalEventStoryFULL.txt:624` (she): Honeyney?! Sorry for that, reasonably handsome Knight-tama! Honey Honey was in the middle of introducing herself, wasn't she?! Well then, let me try that again... Ahem! ...GUFUEEEEH?!

### 1170 — ヴィー / Vee

- JP `BondStory/BondStory_1009.md:193` — 杏奈: ではさらばだ！ 「我ら煉獄に舞いし一陣の疾風」！ アウフ・ヴィーダーゼーエン！
- JP `BondStory/BondStory_1325.md:181` — ソノ: へー、ズッカの冷製ポタージュにイカのグラティナーティアッレエルベ。 メインは牛のボリートネルヴィーノじゃん。 へいシェフ。ここのやつ全部くださる？
- JP `BondStory/BondStory_1405.md:23` — アルシャト: わ……すごぉい♡ AIでも、そんな悲しそうな顔ができるなんて。 ヴィーちゃんのプログラム、本当にすごいです……♡
- JP `MainStory/MainStory_2213.md:770` — 幻境竜后: 『ヴィーちゃん』、と呼んでもいいですよ。
- JP `MainStory/MainStory_2213.md:894` — 幻境竜后: 私がこの地球にしようとしているのは、それと似たようなものです。 惑星のカスタマイズ、『テラフォーミング』── いえ、『ヴィーちゃんフォーミング』とでも言えばいいのかしら？
- EN pronoun `Event/102/ToBeConnectedEventStory.txt:233` (It): It's not out of nowhere at all~? You heard from Vee-chan's Princess Knight that you're all "artificial dolls", right?
- EN pronoun `Event/102/ToBeConnectedEventStory.txt:237` (it): See, it creates complicated feelings in a creator, you know~? Things like copyright issues~ Or being reminded of something you now consider an embarrassing part of your past~ But now that Vee-chan's disappeared, there's nobody left to compl
- EN pronoun `Event/102/ToBeConnectedEventStory.txt:397` (it): Ufu♡... A loving egg that Vee-chan went through so much trouble to bring into the world. I wonder how delicious it'll be when I take a big bite with my mouth up here♡
- EN pronoun `Event/102/ToBeConnectedEventStory.txt:399` (It): Ahh...♡ This taste... It's overflowing with Vee-chan's magical power...♡ So sweet, so rich and gooey... I can feel the power welling up inside me...♡
- EN pronoun `Event/102/ToBeConnectedEventStory.txt:427` (It): Hmm... I see, I see. It seems that the goat girl who was Vee-chan's current Princess Knight was up to something naughty behind the scenes, huh...? ...Hah...

### 1172 — 鮫肌牙之丞 / Sharkskin Fangmurai

- JP `EventStory/EventStory_5218.md:531` — 鮫の魔物: えーと…… ル・イ・ズ・マ・リー……十三画か。 で……俺が鮫肌、牙之丞、三十六画だから……
- JP `EventStory/EventStory_5218.md:532` — 鮫肌牙之丞: なっ！！　相性95％だと！？ や……やはりこれは運命の出会い……！！
- JP `EventStory/EventStory_5218.md:534` — 鮫肌牙之丞: 交際しよう、ルイズマリー
- JP `EventStory/EventStory_5218.md:536` — ナレーション: 鮫の名は、『鮫肌牙之丞』。 恋に恋い焦がれ恋に泣く、海の主── 彼女いない歴＝年齢の海の主である。
- JP `EventStory/EventStory_5218.md:541` — ナレーション: リゾートに現れた巨大な魔物・『鮫肌牙之丞』。 突然ルイズマリーに告白したのだが、果たして──
- EN pronoun `Event/100/UntouchableIslandEventStory.txt:535` (his): The shark's name was Sharkskin Fangmurai. A sovereign of the sea who longed for love, yearned for love, and suffered for love... the great Lord of the Ocean... whose years spent without a girlfriend happened to equal his actual age.
- EN pronoun `Event/100/UntouchableIslandEventStory.txt:550` (He, his): A giant monster appeared right before the resort was about to open, his name Sharkskin Fangmurai. He suddenly confessed to Louise Marie, but as expected...
- EN pronoun `Event/101/101_Event.txt:9` (It, him, his, it, she): Fubuki is love at first sight for the mighty sea monster, Ganosuke. Despite his passionate advances, she successfully seals him away again using a risqué book she found on the beach. It was practically an accident caught on camera, but it s
- EN pronoun `Story/Character/CredittaS/FubukiVampyEventMain.txt:386` (He, It, he): It's "Sharkskin Fangmurai, the Sealed Sovereign of the Sea"♪ He's just been sealed away, so he can't be summoned yet!
- EN pronoun `Story/Character/CredittaS/FubukiVampyEventMain.txt:397` (it): Got anything to say... Fangmurai-kun (lol)? *Poke, poke*♡ Ihihihi, lol. How does it feel now that I'm doing whatever I want to you? Lol.

## Coverage notes

- Story files read: 584; translation files read: 1978.
- No corpus mutation or translation-repository mutation was performed.
- Missing/unreadable requested paths: none observed.

