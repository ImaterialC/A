# Batch 2 Voice and Self-Reference Evidence

**Baseline:** `ImaterialC/PriconneRe-TL` glossary at `4c47d723c25014b7df3ca2fbd90df7679500b4c2:docs/glossary/glossary.json` (read with `git show`; source repository unchanged).  
**Corpus:** `D:\A\Glossary`; story folders listed below and `master_cdb_derived.db`. DB Japanese text was decoded from raw UTF-8 bytes.
**Method:** speaker labels must exactly match the glossary Japanese name before `:`/`：`. Mechanical counts do not assert pragmatic self-reference. Introduction exclusions are applied per matching line. Counts are literal substring occurrences; pronoun top three use unique configured tokens. Samples are selected in corpus file/name order.

## Refined `self_ref_style` census

Evaluated 127 active canonical `avatar_name` character entries lacking `self_ref_style`; corpus scan covered 584 Markdown files in BondStory, MainStory, EventStory, GuildStory, ExtraStory, TowerStory.

| ID | English | Japanese speaker | total_lines | fp_lines | self_name_subject_lines | self_name_ratio | proposed bucket |
|---:|---|---|---:|---:|---:|---:|---|
| 1001 | Kyaru | キャル | 8434 | 1640 | 1 | 0.001 | `first_person` |
| 1003 | Kyouka | キョウカ | 2914 | 600 | 1 | 0.002 | `first_person` |
| 1004 | Quria | クリア | 2134 | 454 | 1 | 0.002 | `first_person` |
| 1005 | Riri | リリ | 2457 | 589 | 2 | 0.003 | `first_person` |
| 1006 | Wurm | ヴルム | 1070 | 190 | 2 | 0.010 | `first_person` |
| 1007 | Lului | ルルィ | 397 | 96 | 2 | 0.020 | `first_person` |
| 1008 | Kanon | カノン | 988 | 414 | 1 | 0.002 | `first_person` |
| 1009 | Kururu | クルル | 1037 | 171 | 33 | 0.162 | `mixed` |
| 1010 | Tia | ティア | 1428 | 240 | 1 | 0.004 | `first_person` |
| 1011 | Nebbia | ネビア | 771 | 173 | 0 | 0.000 | `first_person` |
| 1012 | Illya | イリヤ | 2716 | 973 | 6 | 0.006 | `first_person` |
| 1013 | Nephi Nela | ネフィ＝ネラ | 1360 | 315 | 4 | 0.013 | `first_person` |
| 1014 | Ho-oh | ホウオウ | 519 | 161 | 2 | 0.012 | `first_person` |
| 1015 | Lou | ルゥ | 397 | 9 | 99 | 0.917 | `third_person_name` |
| 1016 | Naana | ナーナ | 795 | 25 | 126 | 0.834 | `third_person_name` |
| 1017 | Erika | エリカ | 306 | 80 | 0 | 0.000 | `first_person` |
| 1018 | Emi | エミィ | 172 | 62 | 0 | 0.000 | `first_person` |
| 1019 | Euros | エウロス | 88 | 17 | 0 | 0.000 | `first_person` |
| 1021 | Ryuuji | リュウジ | 157 | 32 | 0 | 0.000 | `first_person` |
| 1022 | Vikala | ビカラ | 635 | 174 | 4 | 0.022 | `first_person` |
| 1023 | Sheffy | シェフィ | 4007 | 804 | 1 | 0.001 | `first_person` |
| 1024 | Lima | リマ | 1707 | 475 | 85 | 0.152 | `mixed` |
| 1025 | Ameth | アメス | 5100 | 850 | 3 | 0.004 | `first_person` |
| 1026 | Yuuki | ユウキ | 0 | 0 | 0 | 0.000 | `insufficient_data` |
| 1027 | Yuki | ユキ | 1598 | 759 | 2 | 0.003 | `first_person` |
| 1028 | Pecorine | ペコリーヌ | 9870 | 2002 | 16 | 0.008 | `first_person` |
| 1029 | Kokkoro | コッコロ | 8404 | 2041 | 17 | 0.008 | `first_person` |
| 1030 | Labyrista | ラビリスタ | 1855 | 451 | 0 | 0.000 | `first_person` |
| 1031 | Monika | モニカ | 2314 | 589 | 3 | 0.005 | `first_person` |
| 1032 | Christina | クリスティーナ | 3210 | 903 | 14 | 0.015 | `first_person` |
| 1035 | Chloe | クロエ | 2101 | 367 | 2 | 0.005 | `first_person` |
| 1036 | Ranpha | ランファ | 2019 | 371 | 2 | 0.005 | `first_person` |
| 1037 | Kariza | カリザ | 1003 | 196 | 0 | 0.000 | `first_person` |
| 1039 | Ruka | ルカ | 2294 | 515 | 1 | 0.002 | `first_person` |
| 1040 | Rei | レイ | 4091 | 969 | 0 | 0.000 | `first_person` |
| 1041 | Kaiser Insight | カイザーインサイト | 0 | 0 | 0 | 0.000 | `insufficient_data` |
| 1042 | Aira | アイラ | 960 | 213 | 4 | 0.018 | `first_person` |
| 1043 | Aoi | アオイ | 3164 | 821 | 5 | 0.006 | `first_person` |
| 1044 | Akari | アカリ | 1404 | 107 | 316 | 0.747 | `third_person_name` |
| 1045 | Akino | アキノ | 2423 | 739 | 1 | 0.001 | `first_person` |
| 1046 | Aglaia | アグライア | 398 | 111 | 0 | 0.000 | `first_person` |
| 1047 | Azold | アゾールド | 355 | 26 | 0 | 0.000 | `first_person` |
| 1048 | Anemone | アネモネ | 1377 | 151 | 1 | 0.007 | `first_person` |
| 1049 | Ayane | アヤネ | 1739 | 461 | 4 | 0.009 | `first_person` |
| 1050 | Ayumi | アユミ | 1745 | 507 | 5 | 0.010 | `first_person` |
| 1051 | Arachne | アラクネ | 435 | 173 | 1 | 0.006 | `first_person` |
| 1052 | Arisa | アリサ | 702 | 172 | 6 | 0.034 | `first_person` |
| 1053 | Alshat | アルシャト | 431 | 108 | 1 | 0.009 | `first_person` |
| 1054 | Anne | アン | 690 | 133 | 0 | 0.000 | `first_person` |
| 1055 | Anna | アンナ | 6 | 0 | 0 | 0.000 | `insufficient_data` |
| 1056 | Almond Eye | アーモンドアイ | 346 | 61 | 0 | 0.000 | `first_person` |
| 1057 | Io | イオ | 1561 | 285 | 1 | 0.003 | `first_person` |
| 1058 | Inori | イノリ | 3245 | 792 | 10 | 0.012 | `first_person` |
| 1059 | Iroha | イロハ | 642 | 20 | 107 | 0.843 | `third_person_name` |
| 1060 | Uzuki | ウヅキ | 310 | 90 | 0 | 0.000 | `first_person` |
| 1061 | Echidna | エキドナ | 303 | 93 | 0 | 0.000 | `first_person` |
| 1062 | Emilia | エミリア | 1001 | 205 | 0 | 0.000 | `first_person` |
| 1063 | Eriko | エリコ | 2229 | 670 | 17 | 0.025 | `first_person` |
| 1064 | Eris | エリス | 1552 | 368 | 0 | 0.000 | `first_person` |
| 1065 | Kaori | カオリ | 2058 | 420 | 3 | 0.007 | `first_person` |
| 1066 | Kasumi | カスミ | 3053 | 619 | 8 | 0.013 | `first_person` |
| 1067 | Kazumasa | カズマサ | 373 | 83 | 1 | 0.012 | `first_person` |
| 1068 | Kaya | カヤ | 2555 | 627 | 2 | 0.003 | `first_person` |
| 1069 | Karin | カリン | 930 | 182 | 1 | 0.005 | `first_person` |
| 1070 | Grea | グレア | 582 | 123 | 1 | 0.008 | `first_person` |
| 1071 | Grace | グレイス | 1206 | 253 | 0 | 0.000 | `first_person` |
| 1072 | Creditta | クレジッタ | 2278 | 536 | 5 | 0.009 | `first_person` |
| 1073 | Kurumi | クルミ | 1639 | 437 | 3 | 0.007 | `first_person` |
| 1074 | Croce | クローチェ | 1566 | 355 | 25 | 0.066 | `first_person` |
| 1075 | Gold Ship | ゴールドシップ | 261 | 54 | 3 | 0.053 | `first_person` |
| 1076 | Sakura | サクラ | 229 | 77 | 3 | 0.037 | `first_person` |
| 1077 | Satsuki | サツキ | 607 | 112 | 1 | 0.009 | `first_person` |
| 1078 | Saren | サレン | 3866 | 905 | 6 | 0.007 | `first_person` |
| 1079 | Shiori | シオリ | 2815 | 703 | 2 | 0.003 | `first_person` |
| 1081 | Shinatsu | シナツ | 982 | 233 | 1 | 0.004 | `first_person` |
| 1082 | Shinobu | シノブ | 1890 | 368 | 1 | 0.003 | `first_person` |
| 1083 | Djeeta | ジータ | 1252 | 266 | 1 | 0.004 | `first_person` |
| 1084 | Jun | ジュン | 2454 | 666 | 1 | 0.001 | `first_person` |
| 1086 | Suzume | スズメ | 2049 | 465 | 14 | 0.029 | `first_person` |
| 1087 | Zane | ゼーン | 368 | 53 | 0 | 0.000 | `first_person` |
| 1088 | Sono | ソノ | 747 | 132 | 2 | 0.015 | `first_person` |
| 1089 | Tamaki | タマキ | 1978 | 371 | 4 | 0.011 | `first_person` |
| 1090 | Chika | チカ | 2024 | 554 | 2 | 0.004 | `first_person` |
| 1091 | Tsumugi | ツムギ | 2594 | 581 | 2 | 0.003 | `first_person` |
| 1092 | Daring Tact | デアリングタクト | 283 | 60 | 0 | 0.000 | `first_person` |
| 1093 | Tomo | トモ | 2221 | 537 | 6 | 0.011 | `first_person` |
| 1095 | Ninon | ニノン | 2075 | 423 | 27 | 0.060 | `first_person` |
| 1096 | Nea | ネア | 1330 | 160 | 2 | 0.012 | `first_person` |
| 1097 | Neneka | ネネカ | 1604 | 426 | 2 | 0.005 | `first_person` |
| 1098 | Nozomi | ノゾミ | 2858 | 681 | 4 | 0.006 | `first_person` |
| 1100 | Hiyori | ヒヨリ | 3581 | 763 | 6 | 0.008 | `first_person` |
| 1101 | Fio | フィオ | 472 | 106 | 3 | 0.028 | `first_person` |
| 1102 | Fubuki | フブキ | 1110 | 288 | 1 | 0.003 | `first_person` |
| 1103 | Precia | プレシア | 2061 | 69 | 0 | 0.000 | `first_person` |
| 1104 | Homare | ホマレ | 2618 | 504 | 4 | 0.008 | `first_person` |
| 1105 | Makoto | マコト | 2695 | 606 | 0 | 0.000 | `first_person` |
| 1106 | Matsuri | マツリ | 2334 | 598 | 3 | 0.005 | `first_person` |
| 1107 | Mahiru | マヒル | 1982 | 548 | 5 | 0.009 | `first_person` |
| 1109 | Mio | ミオ | 292 | 51 | 0 | 0.000 | `first_person` |
| 1110 | Misaki | ミサキ | 1627 | 444 | 2 | 0.004 | `first_person` |
| 1111 | Misato | ミサト | 1645 | 251 | 0 | 0.000 | `first_person` |
| 1112 | Misogi | ミソギ | 1793 | 35 | 275 | 0.887 | `third_person_name` |
| 1113 | Misora | ミソラ | 2694 | 536 | 3 | 0.006 | `first_person` |
| 1114 | Mitsuki | ミツキ | 1845 | 396 | 3 | 0.008 | `first_person` |
| 1115 | Mifuyu | ミフユ | 1732 | 381 | 0 | 0.000 | `first_person` |
| 1116 | Miho | ミホ | 392 | 86 | 1 | 0.011 | `first_person` |
| 1119 | Muimi | ムイミ | 2062 | 568 | 2 | 0.004 | `first_person` |
| 1120 | Medusa | メドゥーサ | 649 | 151 | 5 | 0.032 | `first_person` |
| 1121 | Melissa | メリッサ | 306 | 70 | 0 | 0.000 | `first_person` |
| 1122 | Yamato | ヤマト | 843 | 169 | 1 | 0.006 | `first_person` |
| 1123 | Yui | ユイ | 4073 | 855 | 2 | 0.002 | `first_person` |
| 1124 | Yukari | ユカリ | 2104 | 428 | 6 | 0.014 | `first_person` |
| 1125 | Yukino | ユキノ | 646 | 193 | 1 | 0.005 | `first_person` |
| 1126 | Yori | ヨリ | 1618 | 358 | 9 | 0.025 | `first_person` |
| 1127 | Lyrael | ライラエル | 1908 | 430 | 2 | 0.005 | `first_person` |
| 1128 | Lucky Lilac | ラッキーライラック | 356 | 66 | 1 | 0.015 | `first_person` |
| 1129 | Ram | ラム | 737 | 16 | 112 | 0.875 | `third_person_name` |
| 1130 | Rin | リン | 2055 | 539 | 1 | 0.002 | `first_person` |
| 1131 | Lind | リンド | 810 | 143 | 0 | 0.000 | `first_person` |
| 1132 | Louise Marie | ルイズマリー | 1374 | 258 | 0 | 0.000 | `first_person` |
| 1133 | Luna | ルナ | 347 | 4 | 93 | 0.959 | `third_person_name` |
| 1134 | Rem | レム | 872 | 13 | 151 | 0.921 | `third_person_name` |
| 1135 | Wakana | ワカナ | 1059 | 229 | 2 | 0.009 | `first_person` |
| 1136 | Violet | ヴァイオレット | 1344 | 345 | 1 | 0.003 | `first_person` |
| 1137 | Vampy | ヴァンピィ | 1005 | 14 | 1 | 0.067 | `first_person` |
| 1146 | Liza Freyja | リーザ・フレイヤ | 3 | 0 | 0 | 0.000 | `insufficient_data` |
| 1147 | Liza Veda | リーザ・ヴェーダ | 0 | 0 | 0 | 0.000 | `insufficient_data` |

### Self-name subject samples

**Kururu (クルル; mixed; 33 lines)**
- `BondStory_1309.md:338` — クルル: たくさんたくさんのお客さんの笑顔が見れて、 クルルはとってもとってもしあわせです♪ ……けどけど、もしできるなら……
- `BondStory_1309.md:451` — クルル: 先手を打たれちゃったです～っ！？ じゃあじゃあじゃあ、 クルルはいったいどうすればいいんですますか～っ！
- `BondStory_1362.md:257` — クルル: ナっちゃ～～んっ！ クルルもですよぉ～～～～っっ！！

**Lou (ルゥ; third_person_name; 99 lines)**
- `BondStory_1092.md:20` — ルゥ: うぅ、ルゥは、どくしょはニガテですぅ…… 本を眺めてると、それだけでもう眠たくなっちゃうですぅ。
- `BondStory_1093.md:7` — ルゥ: はいはいはーいっ！ ルゥ、魔物料理にちょうせんしたいですぅ！
- `BondStory_1093.md:11` — ルゥ: ふっふっふ……それに関してはルゥ、『ひさく』があるですよ！

**Naana (ナーナ; third_person_name; 126 lines)**
- `BondStory_1362.md:32` — ナーナ: わ、わかったよぅ！ ナーナがんばるからぁ！
- `BondStory_1362.md:52` — ナーナ: ナーナ、もう限界…… こわれたぁ……こわれちゃったよぅ…… ぱたり……
- `BondStory_1362.md:65` — ナーナ: ……ううん。 コーチ……ナーナ、もうちょっとだけがんばりたい。

**Lima (リマ; mixed; 85 lines)**
- `BondStory_1052.md:23` — リマ: ん？ あぁ、私はリマっていうの。 ちょっとね、お仕事でランドソルへ向かってる途中～
- `BondStory_1052.md:150` — リマ: リマ、リマリマ？ （あれっ、もしかして迷子になっちゃった？）
- `BondStory_1052.md:152` — リマ: リマ！　リマリマ、リマ？ （あっ！ あそこを歩いてるのって、{player_name}くん？）

**Akari (アカリ; third_person_name; 316 lines)**
- `BondStory_1006.md:10` — アカリ: わあっ！　アカリ、誰か下敷きにしちゃった！？ ご、ごめんなさいっ！　大丈夫ですか？
- `BondStory_1006.md:19` — アカリ: もう！　お兄ちゃんのエッチ！ アカリ、怒っちゃいますよ！
- `BondStory_1006.md:24` — アカリ: 私、アカリって言います。 お兄ちゃんの名前も聞いていいですか？

**Iroha (イロハ; third_person_name; 107 lines)**
- `BondStory_1324.md:13` — イロハ: お守り～？　イロハ、大人ですけど。 ふふ、しょうがないわねボーヤ。イロハお姉さんが遊んであげるわ。 さあ、ついてらっしゃい。どこに行くかはヒ・ミ・ツ♪
- `BondStory_1324.md:18` — イロハ: あっでも泳ぎは得意だから安心して！　川でいっぱい泳いでたし！ よーし見せちゃおうかなイロハの華麗なバタフライ！ いっくぞ～っ！！
- `BondStory_1324.md:27` — イロハ: イロハはいいよ！　なんか面白そーだし！ おじちゃんは？

**Misogi (ミソギ; third_person_name; 275 lines)**
- `BondStory_1004.md:11` — ミソギ: あ、そうだ！ その人、ミソギのお兄ちゃんだもん！ これなら関係あるよね？
- `BondStory_1004.md:13` — ミソギ: そうなの？ じゃあ、ミソギがにいちゃんの代わりに お金払ってあげるよ！
- `BondStory_1004.md:20` — ミソギ: え、そう？ ミソギはよく煙幕使うから、なれてるけど……

**Ram (ラム; third_person_name; 112 lines)**
- `BondStory_1098.md:21` — ラム: 危険な連中かもしれない、 そう警戒していたラムが馬鹿らしく思えてくるわね。
- `BondStory_1098.md:29` — ラム: ラムはあなたたちを尾行していたのよ。
- `BondStory_1098.md:36` — ラム: これはあくまで、 ラムの独断で行ったことよ。 レムやエミリア様とは無関係に、ね。

**Luna (ルナ; third_person_name; 93 lines)**
- `BondStory_1114.md:17` — ルナ: ……おにいさん、何しに来たの。 ルナ、知らない人……嫌い。
- `BondStory_1114.md:19` — ルナ: 魔物？ ……ルナ、魔物嫌い。
- `BondStory_1114.md:23` — ルナ: ルナ、おともだちが欲しいの。

**Rem (レム; third_person_name; 151 lines)**
- `BondStory_1097.md:13` — レム: ご立派な考えですね、レムは感服しました。
- `BondStory_1097.md:18` — レム: いえ、とても立派です。 レムも見習わなくてはいけません。
- `BondStory_1097.md:37` — レム: もちろん、 レムは誠心誠意、務めさせていただきます。

## Wave 2 `character_voices` evidence

Address counts cover exact listed forms across all six story folders; `{player_name}` counts bare and listed suffix forms separately. Pronoun counts are literal occurrences in speaker-matched lines across all six story folders. Samples come only from BondStory/MainStory.

### 1025 Ameth（アメス）

- **DB unit IDs:** 123001, 131701, 140801.
- **Other units with same JP base name:** none observed by exact shared `kana` among matched base-name rows. No additional same-base unit observed; no exclusion indicated by this check.
- **Top 3 first-person forms:** `あたし` 668, `自分` 129, `うち` 40.
- **Protagonist address forms:** `主さま` 4, `お兄ちゃん` 10, `お兄さん` 1, `先輩` 1, `少年` 1, `助手くん` 1, `あなた` 8, `あんた` 1542, `君` 8, `{player_name}` 178, `{player_name}さん` 1.
- **LipSync_gacha intro:** `海の果てだろうと、導いてあげる` (DB-derived gacha header `gacha_1230`).
- **Bond/Main sample dialogue:**
  - `BondStory_1001.md:192` — アメス: はい、お疲れさま。
  - `BondStory_1001.md:193` — アメス: あんたが今、見てたのは夢みたいなものよ。 目覚めたらすぐに忘れちゃうと思うし、 今はあんまり気にしなくてもいいわ。
  - `BondStory_1001.md:194` — アメス: にしても、迷子になっちゃうなんて、 ヒヨリって集中すると周りが見えなくなるのね。
  - `BondStory_1001.md:195` — アメス: たかがオウム一匹、って思わない？ それなのに、学校のみんなが悲しむからって、 道に迷うくらい必死に探すなんてさ……
  - `BondStory_1001.md:196` — アメス: あの子って、自分のことより、 他の人が困ることを嫌がるからねぇ。 他人優先っていうか……大変そうな性格よね？
  - `BondStory_1001.md:197` — アメス: ああ、あんたも同類か。 それなら通じ合うものもあるのかもね。
### 1040 Rei（レイ）

- **DB unit IDs:** 100301, 108901, 114001, 122501, 128801, 130601, 180301, 900302.
- **Other units with same JP base name:** none observed by exact shared `kana` among matched base-name rows. No additional same-base unit observed; no exclusion indicated by this check.
- **Top 3 first-person forms:** `私` 907, `自分` 84, `我` 62.
- **Protagonist address forms:** `少年` 3, `あなた` 71, `君` 9, `キミ` 596, `オマエ` 1, `{player_name}` 72, `{player_name}くん` 3.
- **LipSync_gacha intro:** `キミとなら、一緒に強くなれそうだ これからよろしく` (DB-derived gacha header `gacha_1003`).
- **Bond/Main sample dialogue:**
  - `BondStory_1003.md:6` — レイ: せいっ！
  - `BondStory_1003.md:8` — レイ: この程度なら、腕ならしにはちょうどいいか……
  - `BondStory_1003.md:10` — レイ: 魔物の声が……あれ？
  - `BondStory_1003.md:11` — レイ: 声がした方に誰かいる…… あの後ろ姿は……！
  - `BondStory_1003.md:12` — レイ: やあ、やっぱりキミだったか。 こんなところで何をしているの？
  - `BondStory_1003.md:14` — レイ: キミだけで……？ たしかにこの辺りの魔物は、そこまで凶暴じゃないけど…… まぁ、一人でもなんとかなるか。
### 1123 Yui（ユイ）

- **DB unit IDs:** 100201, 108801, 115601, 122601, 128901, 136401, 180201, 900201, 900202.
- **Other units with same JP base name:** none observed by exact shared `kana` among matched base-name rows. No additional same-base unit observed; no exclusion indicated by this check.
- **Top 3 first-person forms:** `わたし` 853, `自分` 40, `うち` 28.
- **Protagonist address forms:** `主さま` 1, `騎士クン` 952, `お兄さん` 1, `あなた` 64, `{player_name}` 3, `{player_name}くん` 2.
- **LipSync_gacha intro:** `わたしでよかったら、力になりたいな… これからよろしくね。騎士クン` (DB-derived gacha header `gacha_1002`).
- **Bond/Main sample dialogue:**
  - `BondStory_1002.md:5` — ユイ: まだ倒れないなんて……！
  - `BondStory_1002.md:7` — ユイ: だめっ！　避けられない……！
  - `BondStory_1002.md:10` — ユイ: 騎士クン……！！ 今のうちにっ──！
  - `BondStory_1002.md:12` — ユイ: 騎士クン、大丈夫！？　すぐに回復するね！
  - `BondStory_1002.md:13` — ユイ: ……庇ってくれてありがとう。 ……わたしね。騎士クンが傷つかなくていいように、 いつかきっと……
  - `BondStory_1002.md:14` — ユイ: 今度はきっと、騎士クンを守れるようになるから……
### 1078 Saren（サレン）

- **DB unit IDs:** 102801, 110301, 114501, 121801, 127501, 133501, 140701.
- **Other units with same JP base name:** none observed by exact shared `kana` among matched base-name rows. No additional same-base unit observed; no exclusion indicated by this check.
- **Top 3 first-person forms:** `あたし` 790, `うち` 80, `自分` 56.
- **Protagonist address forms:** `お兄ちゃん` 1, `少年` 1, `あなた` 87, `あんた` 462, `君` 1, `{player_name}` 166, `{player_name}様` 2.
- **LipSync_gacha intro:** `少しでも安く物を買う！ それがあたしのモットーよ` (DB-derived gacha header `gacha_1028`).
- **Bond/Main sample dialogue:**
  - `BondStory_1025.md:440` — サレン: スズメッ？
  - `BondStory_1025.md:441` — サレン: あ……{player_name}か。 ごめん、ちょっと今立て込んでて。 スズメが……
  - `BondStory_1025.md:443` — サレン: え？ あの子今、【美食殿】のギルドハウスにいるの？
  - `BondStory_1025.md:444` — サレン: ……そう。よく考えてみれば、そうよね。 スズメが頼りそうなのはあんたくらいだったわ。
  - `BondStory_1025.md:445` — サレン: 今すぐ連れ戻しに……と言いたいところだけど、 {player_name}の所にいるなら、そうね……
  - `BondStory_1025.md:446` — サレン: スズメのこと、そのまま預かっててもらえないかしら。
### 1100 Hiyori（ヒヨリ）

- **DB unit IDs:** 100101, 108701, 122401, 128701, 135701, 180101, 900102, 900103, 908701.
- **Other units with same JP base name:** none observed by exact shared `kana` among matched base-name rows. No additional same-base unit observed; no exclusion indicated by this check.
- **Top 3 first-person forms:** `あたし` 753, `自分` 28, `うち` 27.
- **Protagonist address forms:** `騎士くん` 730, `お兄ちゃん` 1, `お兄さん` 6, `あなた` 24, `キミ` 13.
- **LipSync_gacha intro:** `みんなが笑顔でいられるように！ ヒヨリ、頑張りまーっす！　いぇい！` (DB-derived gacha header `gacha_1001`).
- **Bond/Main sample dialogue:**
  - `BondStory_1001.md:6` — ヒヨリ: とりゃーっ！！
  - `BondStory_1001.md:8` — ヒヨリ: ……はぁーっ…… まずは一匹っと！
  - `BondStory_1001.md:9` — ヒヨリ: 人通りのある場所なのに、魔物が出るようになるなんて…… 誰かが襲われる前に、パパッと退治しなきゃ！
  - `BondStory_1001.md:11` — ヒヨリ: さっそくもう一匹！？ あっちから聞こえたけど……
  - `BondStory_1001.md:12` — ヒヨリ: って誰か襲われてる！！　助けに行かなきゃっ！
  - `BondStory_1001.md:14` — ヒヨリ: 大丈夫ですか！？ 助けに来ました──
### 1058 Inori（イノリ）

- **DB unit IDs:** 106601, 116501, 121601, 128301, 906601.
- **Other units with same JP base name:** none observed by exact shared `kana` among matched base-name rows. No additional same-base unit observed; no exclusion indicated by this check.
- **Top 3 first-person forms:** `あたし` 801, `うち` 29, `自分` 28.
- **Protagonist address forms:** `お兄ちゃん` 1, `お兄さん` 372, `先輩` 4, `あなた` 1, `あんた` 1, `君` 6.
- **LipSync_gacha intro:** `あ、あたしだってやる時はやるです！ ドラゴン族の力、思い知りやがれです～！` (DB-derived gacha header `gacha_1066`).
- **Bond/Main sample dialogue:**
  - `BondStory_1066.md:48` — イノリ: はぁ？　このあたりであたしのことを知らないとは…… おまえ、さてはモグリですね？
  - `BondStory_1066.md:49` — イノリ: しょうがないから教えてやるです。 あたしはイノリ。ランドソルの最強ギャングを陰から操る 【ドラゴンズネスト】の大幹部さまです。とっとと敬えです！
  - `BondStory_1066.md:52` — イノリ: きー！　黙るですよ！ ボスとカヤぴぃが幹部なんだからあたしも幹部なんですよ！
  - `BondStory_1066.md:54` — イノリ: な～に言ってやがるです！ こいつのせいで危うく【王宮騎士団（NIGHTMARE）】に 突き出されるところだったです！
  - `BondStory_1066.md:57` — イノリ: こんなヤツに礼なんかいらないです！ そもそも、あたしのウソの道を教えるという華麗な機転があったから……
  - `BondStory_1066.md:60` — イノリ: は？　行き止まり……？ え？　あれ？　なんであたしのせいみたいな空気になってるです？
### 1043 Aoi（アオイ）

- **DB unit IDs:** 104001, 110701, 116701, 122101, 134601.
- **Other units with same JP base name:** none observed by exact shared `kana` among matched base-name rows. No additional same-base unit observed; no exclusion indicated by this check.
- **Top 3 first-person forms:** `私` 851, `自分` 49, `我` 16.
- **Protagonist address forms:** `先輩` 11, `あなた` 76, `{player_name}` 159, `{player_name}さん` 158.
- **LipSync_gacha intro:** `私、友達がほしくて…よかったら お手伝いしてもらえると嬉しいです…` (DB-derived gacha header `gacha_1040`).
- **Bond/Main sample dialogue:**
  - `BondStory_1040.md:24` — アオイ: {player_name}さんと言う名前なんですか…… あの、私、アオイといいます…… この森に住んでる、エルフです。
  - `BondStory_1040.md:25` — アオイ: え？　出口の場所がわからないから 聞いただけだった？　そ、そうだったんですか…… すみません、逃げてしまって……
  - `BondStory_1040.md:26` — アオイ: この森の出口だったら、知ってますので、 私がご案内します！
  - `BondStory_1040.md:27` — アオイ: あ……す、すみません…… さ、さしでがましい真似でした……よね……？
  - `BondStory_1040.md:28` — アオイ: 友達でもないのに、一緒に歩こうとするなんて、 ずうずうしいのずうすけさんですよね……
  - `BondStory_1040.md:30` — アオイ: 私、この森に住んでて、 動物や植物とはお話できるんですけど……
### 1098 Nozomi（ノゾミ）

- **DB unit IDs:** 102901, 111601, 117201, 124801, 132201.
- **Other units with same JP base name:** none observed by exact shared `kana` among matched base-name rows. No additional same-base unit observed; no exclusion indicated by this check.
- **Top 3 first-person forms:** `私` 676, `自分` 39, `我` 14.
- **Protagonist address forms:** `先輩` 2, `あなた` 33, `君` 3, `キミ` 166, `オマエ` 1, `プロデューサー` 83, `{player_name}` 215, `{player_name}くん` 211, `{player_name}君` 1.
- **LipSync_gacha intro:** `おまたせ～！ ファンのコールには応えないとね！` (DB-derived gacha header `gacha_1029`).
- **Bond/Main sample dialogue:**
  - `BondStory_1029.md:8` — ノゾミ: はぁ……はぁ…… も、もう逃げ場が……どうしたら？
  - `BondStory_1029.md:10` — ノゾミ: きゃっ？　キ、キミ、なんなの？ ……後ろに隠れてろって？ そんな、急に言われても……
  - `BondStory_1029.md:11` — ノゾミ: ま、待って！　どうして武器を出してるのよ！？ ……あの人たちと戦うため？
  - `BondStory_1029.md:12` — ノゾミ: ダメダメ！　いい人たちなんだから、乱暴にしないでっ！ たしかに追われていたけど、あの人たちは、悪人じゃなくて……
  - `BondStory_1029.md:14` — ノゾミ: いい人たちなんだけど、時として愛情は牙になるというか…… もう、ややこしいなぁ～
  - `BondStory_1029.md:15` — ノゾミ: ち、ちがうわよ！　なんでそうなっちゃうかなぁ？ いい？　世の中には正義と悪では……
### 1079 Shiori（シオリ）

- **DB unit IDs:** 103801, 112301, 118401, 125401, 138801, 903801.
- **Other units with same JP base name:** none observed by exact shared `kana` among matched base-name rows. No additional same-base unit observed; no exclusion indicated by this check.
- **Top 3 first-person forms:** `私` 694, `自分` 32, `我` 30.
- **Protagonist address forms:** `お兄さん` 1, `少年` 1, `あなた` 123, `プロデューサー` 1, `{player_name}` 208, `{player_name}さん` 208.
- **LipSync_gacha intro:** `ゴホッゴホッ…病弱な私で、ごめんなさい でも、一緒にいられるよう、がんばります！` (DB-derived gacha header `gacha_1038`).
- **Bond/Main sample dialogue:**
  - `BondStory_1012.md:185` — シオリ: お姉ちゃん……来てくれたの？ ありがとう！
  - `BondStory_1012.md:186` — シオリ: 会うのは久しぶりだよね！ うれしいな～☆
  - `BondStory_1012.md:190` — シオリ: そうなんだ…… {player_name}さん、ありがとうございました。 お姉ちゃんまでご迷惑をかけてしまったんですね……
  - `BondStory_1012.md:193` — シオリ: うん。 私も、{player_name}さんには、 いつもいろいろ助けてもらってるの。
  - `BondStory_1012.md:195` — シオリ: 納得って……？ お姉ちゃん、どうかしたの？
  - `BondStory_1012.md:316` — シオリ: うん、見つかったよ。 「眠り姫」……前から読みたかったんだ。
### 1113 Misora（ミソラ）

- **DB unit IDs:** 118201, 131201, 136301.
- **Other units with same JP base name:** none observed by exact shared `kana` among matched base-name rows. No additional same-base unit observed; no exclusion indicated by this check.
- **Top 3 first-person forms:** `わたし` 509, `自分` 42, `うち` 16.
- **Protagonist address forms:** `騎士クン` 8, `お兄ちゃん` 1, `お兄さん` 1, `あなた` 19.
- **LipSync_gacha intro:** `これからずっと一緒ですよー★　ぎゅっ★` (DB-derived gacha header `gacha_1182`).
- **Bond/Main sample dialogue:**
  - `BondStory_1181.md:10` — ミソラ: んもう、ランファさーん？ ちゃんとひざまくらしてあげないと、 騎士さんの頭が地面にぶつかっちゃいますってー
  - `BondStory_1181.md:12` — ミソラ: ランファさんたらー ちゃんと打ち合わせ、しましたよね？
  - `BondStory_1181.md:15` — ミソラ: はい★ ユイさんもいなくなって、騎士さんも抵抗できなくなっちゃって。 とってもイイ感じだと思います♪
  - `BondStory_1181.md:17` — ミソラ: それでー 次はどうすればいいんでしたっけ？
  - `BondStory_1181.md:23` — ミソラ: そうですそうです♪ いっぱい騎士さんと仲良しして、 オトモダチになっちゃいましょう★
  - `BondStory_1181.md:26` — ミソラ: だいじょーぶだいじょーぶ！ ランファさんのおひざなら、寝心地良いに決まってますって♪ ささ、どーんと行ってみましょう★
### 1104 Homare（ホマレ）

- **DB unit IDs:** 106701, 124501, 131801.
- **Other units with same JP base name:** none observed by exact shared `kana` among matched base-name rows. No additional same-base unit observed; no exclusion indicated by this check.
- **Top 3 first-person forms:** `私` 454, `自分` 41, `うち` 30.
- **Protagonist address forms:** `お兄さん` 8, `あなた` 86, `君` 189, `{player_name}` 37, `{player_name}くん` 36.
- **LipSync_gacha intro:** `君となら強敵と、きっと楽しく戦える…！ これまでもこれからも、末長くよろしくね♪` (DB-derived gacha header `gacha_1067`).
- **Bond/Main sample dialogue:**
  - `BondStory_1064.md:631` — ホマレ: シェフィちゃん、おはよ～♪ 早速だけど……はい、次の原稿だよ☆
  - `BondStory_1064.md:633` — ホマレ: うん、お願い☆ シェフィちゃんも、職人として板についてきたよね～ このままアシスタントとして雇いたいぐらいだよ～♪
  - `BondStory_1064.md:638` — ホマレ: …………
  - `BondStory_1064.md:639` — ホマレ: 作戦について少しだけお話ししようかな。 成功させるためにはいくつか条件があって、その一つが──
  - `BondStory_1064.md:640` — ホマレ: シェフィちゃんが『覚醒』することなんだ♪
  - `BondStory_1064.md:642` — ホマレ: そういうこと～♪ エリスは覇瞳皇帝暗殺のために管理者権限を利用して、 シェフィちゃんのアバターを強化してたみたいなの。
### 1091 Tsumugi（ツムギ）

- **DB unit IDs:** 105401, 113901, 117401, 134801.
- **Other units with same JP base name:** none observed by exact shared `kana` among matched base-name rows. No additional same-base unit observed; no exclusion indicated by this check.
- **Top 3 first-person forms:** `私` 559, `自分` 45, `余` 19.
- **Protagonist address forms:** `あなた` 92, `プロデューサー` 17, `{player_name}` 1, `{player_name}さん` 1.
- **LipSync_gacha intro:** `レイ様に近づく男は、私が排除します！` (DB-derived gacha header `gacha_1054`).
- **Bond/Main sample dialogue:**
  - `BondStory_1029.md:551` — ツムギ: さっきから何うんうん頭抱えてるんですか、ノゾミさん？
  - `BondStory_1029.md:555` — ツムギ: たしかに。音響盤の売り上げやライブの動員数だけじゃなくて、 写真集の売り上げだってトップクラスですし。 これより上となると、ランドソルの外にまで目を向けなきゃですね。
  - `BondStory_1029.md:556` — ツムギ: うん、いいと思いますよ。 私の作った衣装がもっと多くの人たちに見てもらえるんですから。 チカさんもそう思いませんか？
  - `BondStory_1029.md:578` — ツムギ: ちょ、ちょっとほめすぎじゃないでしょうか……？
  - `BondStory_1029.md:585` — ツムギ: ですよね。うれしいけどいきなりすぎてどうしたらいいでしょうか。 それに私たち、カルミナ以外の活動もありますしね。
  - `BondStory_1029.md:592` — ツムギ: ノゾミさん！？　本気ですか？
### 1068 Kaya（カヤ）

- **DB unit IDs:** 106501, 116601, 124901, 125901.
- **Other units with same JP base name:** none observed by exact shared `kana` among matched base-name rows. No additional same-base unit observed; no exclusion indicated by this check.
- **Top 3 first-person forms:** `オレ` 605, `自分` 40, `オラ` 36.
- **Protagonist address forms:** `お兄ちゃん` 1, `先輩` 1, `キミ` 234, `{player_name}` 10.
- **LipSync_gacha intro:** `そのケンカ、オレが買おうか？ …ああ、いい返事だ！` (DB-derived gacha header `gacha_1065`).
- **Bond/Main sample dialogue:**
  - `BondStory_1065.md:7` — カヤ: 当然だ！　オレ様は喧嘩屋だからな！ ケンカだったら誰にも負けねぇぜ！
  - `BondStory_1065.md:8` — カヤ: そろそろ終わりにするか！　オラァ！
  - `BondStory_1065.md:9` — カヤ: ──っと危ねぇっ！？　おいテメェ！　ケンカの邪魔だ！ さっさとどきやがれっ！！
  - `BondStory_1065.md:11` — カヤ: おう！　どきゃあいいんだ、気にすんな！
  - `BondStory_1065.md:12` — カヤ: ケガしたくなきゃさっさとどっか行け！
  - `BondStory_1065.md:14` — カヤ: うおっ！　何しやがる！ テメェ！　無関係なやつを巻き込むんじゃねぇ！
### 1084 Jun（ジュン）

- **DB unit IDs:** 104701, 113601, 123401, 124201.
- **Other units with same JP base name:** none observed by exact shared `kana` among matched base-name rows. No additional same-base unit observed; no exclusion indicated by this check.
- **Top 3 first-person forms:** `私` 500, `我` 133, `余` 42.
- **Protagonist address forms:** `少年` 257, `あなた` 15, `君` 254, `キミ` 3, `{player_name}` 25, `{player_name}くん` 9, `{player_name}君` 1.
- **LipSync_gacha intro:** `君と一緒ならば、バカンスもいいものだね` (DB-derived gacha header `gacha_1047`).
- **Bond/Main sample dialogue:**
  - `BondStory_1047.md:5` — ジュン: …………
  - `BondStory_1047.md:6` — ジュン: ……私に何か用か、少年。
  - `BondStory_1047.md:7` — ジュン: あぁ、すまん。 驚かせてしまったか。
  - `BondStory_1047.md:8` — ジュン: 私は常にこのランドソル王宮の正門前で仁王立ちして、 微動だにしないからな。
  - `BondStory_1047.md:9` — ジュン: どうも銅像とか、 置物のように勘違いされることがある。
  - `BondStory_1047.md:10` — ジュン: たまに観光客などが、 私と肩を組んで写真撮影とかするぞ。
### 1106 Matsuri（マツリ）

- **DB unit IDs:** 100501, 114101, 123901.
- **Other units with same JP base name:** none observed by exact shared `kana` among matched base-name rows. No additional same-base unit observed; no exclusion indicated by this check.
- **Top 3 first-person forms:** `自分` 598, `うち` 26, `我` 9.
- **Protagonist address forms:** `お兄ちゃん` 1, `先輩` 5, `あなた` 2, `あんた` 68, `君` 3, `{player_name}` 160, `{player_name}さん` 158.
- **LipSync_gacha intro:** `天下無敵のヒーロー、トラタイガーを目指す マツリッス。お呼びに応えて参上したッス！` (DB-derived gacha header `gacha_1005`).
- **Bond/Main sample dialogue:**
  - `BondStory_1005.md:5` — マツリ: じゃんじゃじゃ～ん！
  - `BondStory_1005.md:6` — マツリ: ついに登場！ 天下御免のスーパーヒーロー！ トラタイガー……☆
  - `BondStory_1005.md:7` — マツリ: 西に困っているひとがいれば颯爽と駆けつけ、 巧みな手腕でトラブル解決！ 東に悪党の魔の手がのびれば、……んのわっ！？
  - `BondStory_1005.md:8` — マツリ: あ、あぁビックリしたッス！ 急に茂みのなかから飛びだしてこないでほしいッス、 心臓に悪いッスよ～！
  - `BondStory_1005.md:9` — マツリ: まったくもう、 寿命が縮んだッス！
  - `BondStory_1005.md:10` — マツリ: 立派な『正義の味方』になる前に、 驚きすぎて心臓が止まる～ っていう間抜けな死にかたをするところだったッス！