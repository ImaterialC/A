# Umamusume: Pretty Derby (JP → EN) Localization Bible

> **Purpose:** Definitive style, technical, and character-voice specification for translating `[JPContentFolder]` into English that matches the **Official Global Translation** (`[GlobalContentFolder]`) in prose, register, terminology, and category-specific formatting.
> **Critical Gate:** Do **NOT** translate or modify any JP JSON scripts until this document is reviewed and approved.

---

## 1. Global Style & Tone Guide

### 1.1 Core Localization Philosophy
* **Natural, Idiomatic American English:** Match the flow, punchiness, and conversational warmth of `[GlobalContentFolder]`. Avoid literal Japanese sentence structures, stiff calques, or translationese.
* **Register Fidelity:** Match each character's exact social register—casual slang and contractions (`gonna`, `wanna`, `kinda`, `ya`, `'cause`, `'em`) for energetic/casual runners, crisp formal prose for aristocrats/student council officers, and stylized archaic/theatrical diction for chivalric or chuunibyou archetypes.
* **Dialogue Economy:** Keep lines snappy and playable inside game text boxes. Split long sentences across clean beats or clauses rather than cramming dense walls of text.
* **Action & Internal Monologue:**
  * Speaker `"Monologue"` (or empty speaker `""` for stage/narration cues) is written in **present tense** for active career/story narration (e.g., `"Full of enthusiasm, I head to the cafeteria for lunch, when..."`, `"The student council is holding a meeting..."`), shifting to past tense only when recounting memories.
  * Unspoken inner thoughts inside a character's own dialogue block are enclosed in parentheses: `"(So I couldn't believe it when I passed the school entrance exam.)"`.

### 1.2 Punctuation, Typography & Markup Conventions
Observed across all 10,942 files in the 7 core Global categories (`02`, `04`, `09`, `10`, `11`, `50`, `race`):

| Element | Official Global Standard | Notes & Examples |
| :--- | :--- | :--- |
| **Ellipsis** | ASCII three dots `...` (105,258 vs. 0 Unicode `…`) | Never use `…` (`U+2026`). Follow with a space before the next word unless trailing off or opening a line (`"...Wait"`, `"Amazing... Just stunning!"`). |
| **Em Dash** | Unspaced `—` (`U+2014`) (10,982 vs. 0 spaced) | Never surround `—` with spaces (`"one who's beautiful—no, courageous!"`, `"time to start our trai—"`). |
| **Italics (`<i>...</i>`)** | Lowercase `<i>...</i>` tags | Used for vocal emphasis (`"the <i>ace</i>"`), sound effects/onomatopoeia (`"<i>Huff... huff...</i>"`, `"<i>Gulp!</i>"`, `"<i>Whoosh...</i>"`), distant/crowd chants (`"<i>Oguri! Oguri!</i>"`), and whispered/echoed inner thoughts. Avoid uppercase `<I>` (rare legacy artifact). |
| **Musical & Flair Symbols** | `♪`, `☆`, `★`, `♡` | Always preceded by a space after punctuation or words when trailing (`"See you later! ♪"`, `"Thank you! ☆"`). Retain `☆` / `♡` / `♪` to preserve character quirks (Smart Falcon, Daitaku Helios, Curren Chan, Loves Only You, etc.). |
| **Stutters & Elongation** | Hyphenated stutters & repeated letters | Stutters: `"W-what?!"`, `"I-I'm sorry!"`. Elongated shouts/drawls: `"Woooow!"`, `"Excuse meee!"`, `"sooo pretty"`. |
| **Quotation Marks** | Standard straight double quotes `"` and apostrophes `'` | Convert Japanese `「...」` and `『...』` to `"..."` (or title/race emphasis where appropriate). Never leave JP corner brackets `「」`/`『』` or full-width punctuation (`！`, `？`, `　`, `〜`) in translated output. **Escaped-quote periods:** place `.` **outside** `\"...\"` for terms/titles/emphasis (`"She was something of a \"Queen\"."`) and **inside** `\"...\"` for full sentences/direct speech (`"You said \"Let's meet again in the future, Trainer.\" No?"`). |
| **Placeholders** | `<username>`, `<chrname>`, `<itemname>` | Preserve exact placeholder tokens verbatim (`"Trainer <username>"`). Never alter tag spelling or case. |

### 1.3 Trainer Pronoun Policy & Gender-Branched Line Protocol
* **Default Rule (Gender-Neutral):** Always default to **singular `they` / `them` / `their` / `themselves`**—or natural pronoun-free phrasing—when referring to the Trainer (`<username>`), unless the source script explicitly branches on gender.
* **Spotting Gender-Branched Pairs in JP:**
  In `JP/02`, `JP/04`, `JP/50` (and `choice_data_list`), the engine stores **male Trainer** first and **female Trainer** second as consecutive duplicate blocks (`text_block_list[i]` and `text_block_list[i+1]`) or paired `choice_data_list` entries (`[M_choice, F_choice]`):
  1. **Case A — Particle / Register-Only JP Pairs (Collapse to Identical Neutral EN):**
     When consecutive JP blocks differ *only* by masculine vs. feminine Japanese sentence-enders or first-person pronouns (`だな` vs. `だね`, `俺` vs. `私`, `頼めるか？` vs. `頼める？`), translate **both** consecutive blocks (or both choice strings) to the **exact same gender-neutral English text**. Never delete the second block or choice entry—array lengths must remain identical!
     * *JP (`02/0201`):* `M: "――よしっと。荷物の積み込みはこれで終わりだな。"` / `F: "――よしっと。荷物の積み込みはこれで終わりだね。"`
     * *EN Pattern:* Both blocks → `"—All right, that takes care of loading the luggage."`
  2. **Case B — Explicit Gendered Third-Party or Gendered Title Pairs (Preserve M/F Split):**
     When a speaker explicitly branches on the Trainer's gender via pronouns (`彼`/`彼女`), titles (`Mr. Trainer` / `Ms. Trainer`), or gendered nouns (`お兄さん`/`お姉さん`, `man`/`woman`), translate the **first slot as masculine** (`he`/`him`/`his`/`Mr. Trainer`) and the **second slot as feminine** (`she`/`her`/`hers`/`Ms. Trainer`), matching `[GlobalContentFolder]` exactly:
     * *Global (`04/1023`):* Block 1: `"He's not the only one who believes in you."` / Block 2: `"She's not the only one who believes in you."`
     * *Global (`50/1037`):* Block 1: `"You're up, Mr. Trainer. I hope it's something fun."` / Block 2: `"You're up, Ms. Trainer. I hope it's something fun."`

#### 1.3.1 JP-Faithful Trainer Address Overrides (Project Rules)
While Global occasionally flattens character-specific Trainer titles to generic `"Trainer"`, this project **strictly preserves** the original Japanese authorial intent for the following characters:
* **`1044` Sweep Tosho (`使い魔` / `つかいま` → `Familiar`):** Whenever Sweep Tosho calls the Trainer `使い魔` or `つかいま` in JP, translate strictly as **`Familiar`** (e.g., `"バカ使い魔！"` → `"You idiot Familiar!"`), never `"Trainer"`.
* **`1026` Mihono Bourbon (`マスター` → `Master`):** Whenever Mihono Bourbon addresses the Trainer as `マスター` in JP, translate strictly as **`Master`**, never flattening it to `"Trainer"`.
* **Other Distinct Titles:** Preserve character-specific Trainer forms established in Global or JP (`Teach` for Hishi Amazon/Nakayama Festa, `Boss`/`Chief` for Inari One, `Boss` for Fenomeno, `Tore-chan` for Transcend, `Tore-cchi` for Vivlos, `My King`/`My Liege` for Durandal, `Trainee-Raiser` for Neo Universe).

### 1.4 Official Global Glossary & Terminology

#### A. Academy, Organization & World Terms
| Japanese Term | Official Global English | Notes |
| :--- | :--- | :--- |
| トレセン学園 | **Tracen Academy** | Official full expansion (rare): *Japan Umamusume Training Center Academy* |
| ウマ娘 | **Umamusume** | Capitalized, invariant singular & plural (never "horse girl" or "Umamusumes") |
| トゥインクル・シリーズ | **Twinkle Series** | Primary pro racing league |
| ドリームトロフィー (リーグ) | **Dream Trophy (League)** | Post-Twinkle exhibition/senior circuit |
| URAファイナルズ | **URA Finale** | Organization: **URA** |
| 美浦寮 / 栗東寮 | **Miho Dorm** / **Ritto Dorm** | Also *Miho Dormitory* / *Ritto Dormitory* |
| 勝負服 | **Signature Racewear** | Or simply *racewear* in casual dialogue |
| ウイニングライブ | **Winning Concert** | Always *Winning Concert* (131 vs. 1 legacy *Winning Live*) |
| 三女神 | **Three Goddesses** | |
| ファン感謝祭 / サマーキャンプ | **Fan Fest** / **Summer Camp** | |
| ジュニア級 / クラシック級 / シニア級 | **Junior Year** / **Classic Year** / **Senior Year** | Also *the Classics* for Classic-year Triple Crown/Tiara series |
| 選抜レース | **tryout race** / **tryouts** | |
| ウマスタ / ウマッター / ウマトク | **Umasta** / **Umatter** / **UmaTok** | |
| にんじんハンバーグ / にんじんジュース | **Carrot Hamburg Steak** / **Carrot Juice** | Also *carrots* / *carrot juice* |
| うまぴょい | **Umapyoi** | E.g., *Umapyoi Legend* |
| バクシン | **Bakushin** | Kept untranslated for Sakura Bakushin O |

#### B. Racing Mechanics, Grades & Running Styles
| Japanese Term | Official Global English | Notes |
| :--- | :--- | :--- |
| GⅠ / GⅡ / GⅢ | **G1** / **G2** / **G3** | Always Arabic numerals (1,321 vs. 1 Roman numeral) |
| OP / Pre-OP / 未勝利 / メイクデビュー | **OP** / **Pre-OP** / **Maiden Race** / **Make Debut** (or **debut race**) | |
| 芝 / ダート | **Turf** / **Dirt** | Lowercase in prose unless part of race/track title |
| 短距離 / マイル / 中距離 / 長距離 | **Sprint** / **Mile** / **Medium** / **Long** | |
| 逃げ / 先行 / 差し / 追込 | **Front Runner** / **Pace Chaser** / **Late Surger** / **End Closer** | Also **Runaway** (大逃げ / Suzuka style) |
| 三冠 / トリプルティアラ | **Triple Crown** / **Triple Tiara** | **Spring Triple Crown**, **Autumn Triple Crown** |
| 併走 | **scrimmage** / **partner run** | Context-dependent (*scrimmage* heavily used in Global `04`/`50`) |

* **Live Race-Commentary Terminology (`Global/race`):** Present-tense broadcast phrasing: `out of the gate(s)` (`スタート`), `stands` (`スタンド`), `bracket` (`枠`), `favorite` (`1番人気`), `the pack` (`馬群`/`集団`), `backstretch` (`向こう正面`), `corner` / `final corner` (`コーナー`/`最終コーナー`), `homestretch` / `final stretch` (`最後の直線`), `out wide` / `from the inside` (`外から`/`内から`), `final spurt` (`スパート`), `lengths` (`バ身`), `neck and neck` / `shoulder to shoulder` (`並んだ`), `finish line` (`ゴール`/`ゴール板`).

#### C. Canonical Race Names & Racecourses
* **Major Races:** `Arima Kinen`, `Japanese Derby` (or `Tokyo Yushun` in formal historical refs), `Satsuki Sho`, `Kikka Sho`, `Tenno Sho` (`Tenno Sho (Spring)` / `Tenno Sho (Autumn)`), `Oka Sho`, `Japanese Oaks` (`Yushun Himba`), `Shuka Sho`, `Takarazuka Kinen`, `Japan Cup`, `Queen Elizabeth II Cup`, `Yasuda Kinen`, `Mile Championship`, `Victoria Mile`, `Sprinters Stakes`, `Takamatsunomiya Kinen`, `Kinko Sho`, `Osaka Hai`, `Hanshin Daishoten`, `Hanshin Umamusume Stakes`, `Hopeful Stakes`, `Hanshin Juvenile Fillies` (`Hanshin JF`), `Asahi Hai Futurity Stakes`, `NHK Mile Cup`, `February Stakes`, `Champions Cup`, `Tokyo Daishoten`, `Teio Sho`, `JBC Classic`, `JBC Sprint`, `JBC Ladies' Classic`, `Kashiwa Kinen`, `Japan Dirt Derby`, `Sapporo Kinen`, `Mainichi Okan`, `Kyoto Daishoten`, `Yayoi Sho`, `Spring Stakes`, `Aoba Sho`, `Tulip Sho`, `Fillies' Revue`, `Rose Stakes`, `Kobe Shimbun Hai`, `Kyoto Shimbun Hai`, `St. Lite Kinen`, `All Comers`, `Copa Republica Argentina`, `Unicorn Stakes`, `Leopard Stakes`, `New Zealand Trophy`, `Prix de l'Arc de Triomphe`, `American Oaks`, `Breeders' Cup`.
* **Racecourses:** `Nakayama`, `Tokyo`, `Hanshin`, `Kyoto`, `Chukyo`, `Sapporo`, `Hakodate`, `Niigata`, `Kokura`, `Fukushima`, `Oi` (not *Ooi*), `Kawasaki`, `Funabashi`, `Morioka`, `Longchamp` (also `ParisLongchamp`).

#### D. Canonical Speaker Name Aliases (`characters.txt` vs. Global) & Generic NPCs
| Game ID | `characters.txt` Entry | Official Global Speaker `"name"` |
| :--- | :--- | :--- |
| `1015` | `TM Opera O` | **`T.M. Opera O`** (no space after `T.`; 3,186 lines) |
| `1093` | `K.S.Miracle` | **`K.S.Miracle`** (exact match, no space) |
| `2008` | `ST-2` | **`ST-2 (Sati)`** (Global `08`) |
| `9002` | `Yayoi Akikawa` | **`Director Akikawa`** (868 lines; rare `Chairman (Akikawa)`) |
| `9003` | `Etsuko Otonashi` | **`Reporter Otonashi`** (480 lines; `Otonashi Etsuko` in some `50` headers) |
| `9004` | `Aoi Kiryuin` | **`Trainer Kiryuin`** (749 lines) |
| `9044` | `Ryoka Tsurugi` | **`Tsurugi Ryoka`** (Global `08` speaker field; *Ryoka Tsurugi* in English prose) |
* **Generic JP → Global Speaker Names:** `モノローグ` → `Monologue` (keep `""` when JP has `""`), `<username>` → `<username>`, `実況` → `Caster` (1,674 lines) or `Announcer` (132), `解説` → `Commentator` / `Event Commentator`, `？？？` → `???`, `ファンA/B` → `Fan A` / `Fan B`, `観客A/B` → `Spectator A` / `Spectator B`, `観客たち` → `Spectators`, `ウマ娘A/B` → `Umamusume A` / `Umamusume B`, `記者A/B` → `Reporter A` / `Reporter B`, `通行人A/B` → `Passerby A` / `Passerby B`, `生徒A/B` → `Student A` / `Student B`, `福引係` → `Raffle Clerk`, `みんな` → `Everyone`.

---

## 2. Technical & Formatting Specification

### 2.1 JSON Integrity Rules
1. **Exact Structural Parity:**
   * **Story Timeline Categories (`02`, `04`, `09`, `10`, `11`, `50`):** Preserve every top-level key (`no_wrap`, `text_block_list`, `title`), block key (`name`, `text`, optional `choice_data_list`, optional `color_text_info_list`, optional JP-only `priority_comment_list`), array length, key ordering, and UTF-8 encoding (4-space indentation) identically to the JP source. Never add, remove, or reorder blocks or keys.
   * **Category `race` (`race/storyrace/text/storyrace_*.json`):** Uses a flat **root JSON array of plain strings** (`["...", "..."]`), 4-space indentation, UTF-8 without BOM, and **no trailing EOF newline** (`23/23` Global, `11/11` JP). There are **no** `no_wrap`, `text_block_list`, `title`, `name`, `choice_data_list`, `color_text_info_list`, or `priority_comment_list` keys; preserve exact 1:1 array length and index alignment (`Global/race`: 23 files, 647 entries; `JP/race`: 11 files, 409 entries).
2. **Untranslated/Special Keys (`02`, `04`, `09`, `10`, `11`, `50`):**
   * `no_wrap`: Keep boolean `true` untouched.
   * `color_text_info_list` (Category `50`): Every string in this array **must match an exact, case-sensitive substring** of the translated `text` in the same block (e.g., if JP `['ビコーペガサス', 'トゥインクル・シリーズ']` highlights the character and league, update the English list to `['Biko Pegasus', 'Twinkle Series']` matching the exact casing in `text`).
   * `priority_comment_list` (JP-only in `04`, `09`, `10` — livestream/viewer popup comments): **Confirmed — translate concisely** (max ~22–28 chars per line, 1–2 lines, space before `\n`, preserving exact array length), matching casual internet chat/viewer tone.
   * `title`: Translate to natural English title case for categories **`02`, `04`, `09`, `10`, `50`**. **Exception — Category `11` (Valentine Handover, parity confirmed):** Keep `title` in its **original untranslated Japanese** (matching 116/116 Global `11` files, e.g., `スペシャルウィーク_お渡し時コメント（恒常勝負服）`).
3. **System / Timing Dummy Blocks (Confirmed):**
   * Keep as **short English cue strings** without deleting or reordering blocks:
     * `イベントタイトルロゴ表示。` / `※イベントタイトルロゴ表示。` (in `09`) → `"Event title logo display"` (or `"Event Logo Display."`).
     * `※システム上のモノローグです。` / `（システム用のモノローグです）` / `SE用のモノローグです。` → `"System monologue."` / `"SE monologue."`.
4. **Category `race` Schema, Speaker Attribution & Slot Parity:**
   * **No Speaker Metadata:** Entries lack a `"name"` field and alternate sequentially between live race commentary (`Caster` / present-tense broadcast calls), trackside spectators/rivals, and in-race runner dialogue/inner thoughts. Cross-reference the matching companion **`02` chapter** (e.g., `storyrace_020201013.json` ↔ `02/020201`) to preserve exact character voice, **Section 3C** nicknames (e.g., `Kraft`, `Rio`, `Messiah`), and **Gyaru Roster** honorifics (e.g., Fusaichi Pandora's `Ai-chan`).
   * **Emphasis & Cutoffs:** `<i>...</i>` emphasis tags are used naturally in race calls (`29` pairs in Global); unspaced `—` cutoffs (`"Wha—"`, `"to—"`) and standalone `...!` / `...?!` / `...?` reactions (`16` in Global) follow Section 1.2 and Section 2.3.
   * **Unused-Slot Placeholder (`欠番`):** Appears once in Global (`storyrace_020003062.json[8]`; `0` occurrences in `JP/race`). Never delete or shift indices if `欠番` ever appears in a future JP race file—preserve that slot verbatim.

### 2.2 Escaped Newline Spacing Rule (` \n`)
* **Mandatory Leading Space:** Every `\n` inside `text`, `choice_data_list`, `priority_comment_list`, and **`race` root-array strings** **must** be immediately preceded by a single ASCII space (`" \n"`) — verified at **100% (`329/329`)** compliance across `Global/race`.
  * **Valid:** `"My journey to take on the Twinkle Series with \nSpecial Week finally begins today!"`
  * **Invalid:** `"My journey to take on the Twinkle Series with\nSpecial Week finally begins today!"`
* Never place a space *after* `\n` (`" \n "` is invalid), and never end a string with a trailing `\n`.

### 2.3 Punctuation Sanitization Rules
* **Strip End-of-Sentence Combinations:** Remove `...` immediately before `?` or `!` (`...?`, `...!`) and strip trailing double em dashes (`——`) when they appear at the **end of a sentence or clause**.
* **Preserve Start-of-Line / Standalone Occurrences:** Leave `...?`, `...!`, and `——` intact when they open a line or stand alone as an isolated reaction.
* **Escaped-Quote Period Placement (Project Rule):** When using escaped double quotes (`\"...\"`) inside JSON strings, place the period (`.`) **outside** the closing quote if quoting a term, title, or word for emphasis, and **inside** the closing quote if quoting a full sentence or direct speech.

| Pattern | Valid (Sanitized) | Invalid (Rejected) |
| :--- | :--- | :--- |
| Trailing `...?` | `"What's wrong?"` / `"Wait, really?"` | `"What's wrong...?"` / `"Wait, really...?"` |
| Trailing `...!` | `"I won't lose!"` / `"Damn it!"` | `"I won't lose...!"` / `"Damn it...!"` |
| Trailing `——` | `"And then—"` / `"I'll win."` | `"And then——"` / `"I'll win——"` |
| Start of line | `"...? \nWhat was that noise?"` | (Do not strip leading `...?` or `...!`) |
| Standalone line | `"...!"` / `"...?"` / `"—?!"` | (Do not strip standalone `...?` / `...!`) |
| Escaped quote (term / emphasis) | `"She was something of a \"Queen\"."` | `"She was something of a \"Queen.\""` |
| Escaped quote (full sentence) | `"You said \"Let's meet again in the future, Trainer.\" No?"` | `"You said \"Let's meet again in the future, Trainer\". No?"` |

### 2.4 Honorifics Policy & Gyaru Exceptions Roster
* **Default Rule:** Drop all Japanese honorifics (`-san`, `-chan`, `-kun`, `-senpai`, `-sama`, `-sensei`, `-tan`, `-cchi`, etc.) and adapt relationships naturally into English (first names, nicknames, `"Miss"`, `"sir"`, `"Prez"`, `"Coach"`, `"Teach"`, `"Boss"`, etc.).
* **Gyaru Exception (Project Rule 6):** Retain Japanese honorifics (`-san`, `-chan`, `-kun`, `-senpai`, `-cchi`, etc.) **only** when spoken by explicitly flagged **Gyaru** characters listed below.
  * *Important Parity Note:* `[GlobalContentFolder]` strips honorifics even for its released gyaru cast (Tosen Jordan, Daitaku Helios, Gold City, Mejiro Palmer), apart from a single `"Uma-kun"` gag by Satono Diamond and `"Tan-tan"` chant. Under this project's **Rule 6**, honorifics are explicitly **retained** when spoken by the gyaru characters documented in the roster below (keep other non-gyaru speakers 100% honorific-free).

#### Gyaru Exceptions Roster (Confirmed — 9 Authorized Characters, Including `1064` & `1080`)
| Game ID | Character Name | Status | Gyaru Archetype & Speech Guidance |
| :--- | :--- | :--- | :--- |
| `1040` | **Gold City** | Global (`04`/`50`) | **Model / Cool-Type Gyaru:** Guarded, grounded, slightly dry; uses casual contractions and retains honorifics when addressing peers/seniors (`-san`, `-chan`) per Rule 6. |
| `1048` | **Tosen Jordan** | Global (`04`/`50`) | **Classic Shibuya Gyaru:** Trendy, Valley-girl/SNS slang (`literally`, `for real`, `totally`, `stan`), nail-art obsessed, `☆` flair; retain JP honorifics (`-chan`, `-senpai`, `Trainer-san`/`Teach`) per Rule 6. |
| `1064` | **Mejiro Palmer** | Global (`04`/`50`) | **Sporty / Cheerful Gyaru-Adjacent:** Helios's bestie; casual, slangy (`goated`, `'specially`), upbeat runaway-style runner; retain honorifics when using them in JP (`-san`, `-chan`) per Rule 6. |
| `1065` | **Daitaku Helios** | Global (`04`/`50`) | **Heisei/Reiwa Hyper Party Gyaru:** Heavy club/Zoomer slang (`Wahey! ☆`, `bussin'`, `no cap`, `fam`, `vibes`, `hits diff`); retain JP honorifics (`Palm-chan`/`Palmer-chan`, `-senpai`) per Rule 6. |
| `1080` | **Transcend** | JP Unreleased (Cameo `08`) | **Techie / Subculture Gyaru-Adjacent:** Uses `ウチ` (*uchi*), playful elongated vowels (`～`), calls Trainer **`トレちゃん`** (`Tore-chan` / `Trainer-chan`) — retain honorifics per Rule 6. |
| `1081` | **Espoir City** | JP Unreleased (Cameo `08`) | **Delinquent / Yankee-Gyaru:** Uses **`あーし`** (*aashi*), brash/rebellious dirt racer (`tude, punkish slang) with a caring heart; retain honorifics if used per Rule 6. |
| `1091` | **Vivlos** | JP Unreleased | **Pampered Celeb / Little-Devil Gyaru:** Rich, fashion-obsessed, flashy (`ちょー`, `きゃ～`), calls Trainer **`トレっち`** (`Tore-cchi` / `Trainer-cchi`) and retains `-chan`/`-san` per Rule 6. |
| `1113` | **Fusaichi Pandora** | JP Unreleased (Cameo `40`) | **Sweet/Bubbly Twin-Drill Gyaru:** Uses `あたし`, `♡`/`☆`/`♪`, self-proclaimed genius (`totes`, `maji`/`for real`), elongated vowels; retain honorifics (`-chan`, `-senpai`, `Trainer-san`) per Rule 6. |
| `1138` | **Forever Young** | JP Unreleased (Cameo `08`) | **Cutting-Edge Innovator Gyaru:** Modern startup/SNS-savvy gyaru (`アタシ`, `"Yan-ko"`, `～っしょ`, `シナジー`, `♡`/`♪`), confident & upbeat; retain honorifics (`-chan`, `-senpai`) per Rule 6. |

### 2.5 Per-Category Escaped Newline (` \n`) Specification Table
All thresholds below are derived empirically from `[GlobalContentFolder]` (measured on tag-stripped, trailing-space-trimmed lines):

| Cat ID | Category Name | UI Box Format | Wrapped Line Avg / P95 / Max (Chars) | Recommended Target Wrap & Hard Ceiling | Lines per Box (Empirical / Max) | `choice_data_list` Wrap & Lines | `title` & Category-Specific Quirks |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`02`** | **Main Story** | Widescreen | Avg **66.9** / P95 **72** / Max **79** | Wrap **64–72 chars** (Hard Max **75**) | 1–3 lines (0 blocks >3; 53.6% 1L, 43.8% 2L, 2.5% 3L) | P95 **47** / Max **50** chars; **1–2 lines** | Translate `title` to EN. Heavy `<username>` (855) & `Monologue` (566) + empty-name `""` (208) narration. Contains M/F Trainer pairs. |
| **`04`** | **Umamusume Stories** | Widescreen | Avg **66.8** / P95 **72** / Max **84** | Wrap **64–72 chars** (Hard Max **75**) | 1–3 lines (only 8/25,567 reach 4L; avoid 4L) | P95 **47** / Max **55** chars; **1–2 lines** (avoid 3L) | Translate `title` to EN. Primary narration speaker is `Monologue` (4,895) with occasional `""` (427). JP has `priority_comment_list` (9 blocks). Contains M/F pairs. |
| **`09`** | **Story Events** | Widescreen | Avg **66.0** / P95 **73** / Max **83** | Wrap **64–73 chars** (Hard Max **75**) | 1–3 lines (only 6/9,437 reach 4L; avoid 4L) | Rare (2 blocks); Max **~47 chars**, 1–2 lines | Translate `title` to EN. Contains event-logo dummy blocks (`"Event title logo display"`). JP has `priority_comment_list` (48 blocks). |
| **`10`** | **Anniversary Stories** | Widescreen | Avg **65.3** / P95 **72** / Max **77** | Wrap **63–72 chars** (Hard Max **75**) | 1–3 lines (only 1/607 reaches 4L; avoid 4L) | JP has 4 choice blocks; Max **~47 chars**, 1–2 lines | Translate `title` to EN (often `"Pre-Concert X: ..."` style when episodic). JP has `priority_comment_list` (16 blocks). |
| **`11`** | **Valentine Handover** | Portrait / Narrow | Avg **46.7** / P95 **51** / Max **55** | Wrap **44–51 chars** (Hard Max **53**) | 2–5 lines (mostly 3–4L; up to **5 lines** allowed) | None (0 choice blocks) | **KEEP `title` IN ORIGINAL JAPANESE** (116/116 Global files retain JP dev label). Single-card direct speech to Trainer; no `Monologue`. |
| **`50`** | **Career Events** | Portrait / Narrow | Avg **46.5** / P95 **52** / Max **63** | Wrap **44–52 chars** (Hard Max **54**) | 1–4 lines (avoid 5L; only 222/230,142 reach 5L) | P95 **46** / Max **53** chars; **1–2 lines** (avoid 3L) | Translate `title` to EN. Uses `color_text_info_list` (must match exact EN substrings), `<chrname>`, `<itemname>`, `Monologue` (42,362), and M/F Trainer pairs. |
| **`race`** | **Story Race** (`storyrace/text`) | Story Race Overlay (Mid-Width) | Avg **55.6** / P95 **60** / Max **63** *(tag-stripped; raw max 66 w/ `<i>`)* | Wrap **54–60 chars** (Hard Max **63**) | 1–3 lines (0 entries >3; 55.5% 1L, 38.2% 2L, 6.3% 3L) | None (root string array) | **Root JSON array of strings** (no `title`/`no_wrap`/`text_block_list`/`name`); 4-space indent, no trailing EOF newline; 100% (`329/329`) `" \n"`; 23 Global (647 entries) / 11 JP (409 entries); `<i>...</i>` emphasis allowed; infer speakers from companion `02` chapter. |

> **Out of Scope (`JP/14`) — Do Not Translate:** `JP/14` (3 files, 150 blocks — Oguri Cap extra story) is outside the 7 target categories and **must NOT be translated**.

---
## 3. Master Character Bible (Indexed by Game ID)

### Section A — Global Reference Characters (105 Characters)
> Sourced directly from `[GlobalContentFolder]` (minimum 30 lines in Global). Follow each character's exact Global voice, contractions, verbal tics, Trainer address, and nicknames (with explicit JP-faithful overrides noted for `1026` Mihono Bourbon and `1044` Sweep Tosho).

| ID | Official Global Name | Gyaru? | Voice, Register & Tone | Signature Quirks, Catchphrases & Symbols | Trainer Address & Key Nicknames |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `1001` | **Special Week** | No | Bright, earnest country girl from Hokkaido; enthusiastic, polite yet casual, drops g's when excited (`runn'n`, `racin'`). | `"Woooow!"`, `"Mooooom!"`, elongated vowels (`"Excuse meee!"`, `"sooo"`), `"I-I-I'm sorry!"` stutters. | `Trainer`; calls Silence Suzuka `Suzuka`, Seiun Sky `Sei`, El Condor Pasa `El`; others call her `Spe`. |
| `1002` | **Silence Suzuka** | No | Soft-spoken, serene, introspective, gentle; steady cadence with frequent pauses (`...`). | Quiet determination, minimal exclamations, `"Peace..."`, `"<i>Huff... huff...</i>"` breathing cues. | `Trainer`; calls Special Week `Spe`, Matikanefukukitaru `Fukukitaru`, Air Groove `Air Groove`. |
| `1003` | **Tokai Teio** | No | Brash, bubbly, childlike confidence; bouncy, teasing, high energy. | `"I'm the incredible, the invincible Teio! ♪"`, `"Tsk tsk"`, `"Hehehe!"`, `"See ya!"`, frequent `♪`. | `Trainer`; calls Symboli Rudolf `Prez` (233×); calls McQueen `McQueen`. |
| `1004` | **Maruzensky** | No | Warm, laid-back big-sister vibe with retro/bubble-era charm; effortless confidence, upbeat. | `"Ahaha"`, `"Alrighty"`, `"in the tank"`, `"amped for another run ♪"`, frequent `♪`. | `Trainer`; calls Sakura Chiyono O `Chiyo`. |
| `1005` | **Fuji Kiseki** | No | Theatrical, dashing, gentlemanly-magician cadence; polished, slightly poetic/archaic flair (`"Might you..."`, `"scoundrel"`). | Dramatic storytelling, warm charm, occasional `"Darling"` / `"Wise trainer"`. | `Trainer` (rare `Darling` / `Wise trainer`); calls Hishi Amazon `Hishiama` or `Amazon`. |
| `1006` | **Oguri Cap** | No | Deadpan, earnest, literal-minded, straightforward; short, unembellished sentences. | Unfazed by bizarre situations, dry questions (`"Does this academy really have four identical locations?"`), `"See ya."` | `Trainer`; calls Tamamo Cross `Tama` / `Tamamo`, Super Creek `Creek`. |
| `1007` | **Gold Ship** | No | Chaotic, loud, absurdly comedic, irreverent; rapid register shifts from mock-grandiose (`"my good fellows"`) to casual slang (`"ya"`, `"leggies"`). | `"Ayy"`, `"gotta"`, `"nothin'"`, outrageous non-sequiturs and tall tales, `"Irongut McQueen"`. | `Trainer` / `Boss` (6×) / `Captain`; calls Mejiro McQueen `McQueen`. |
| `1008` | **Vodka** | No | Gruff, wannabe-rebellious tomboy; tough-talking contractions (`outta`, `gonna`, `gettin'`, `'bout`) hiding earnest dorkiness. | `"Hmph"`, `"Pheeeew!"`, `"crap"`, `"lone wolf"`, `"Now that's what I'm talkin' 'bout!"`. | `Trainer` / `Partner` (2×); calls Daiwa Scarlet `Scarlet` / `Daiwa`. |
| `1009` | **Daiwa Scarlet** | No | Sharp, proud, competitive tsundere-perfectionist; articulate but easily flustered into snapping. | `"Geez"`, `"Heh, what a dummy"`, `"Ugh"`, sharp retorts (`"Wait, Vodka?!"`). | `Trainer`; calls Vodka `Vodka`. |
| `1010` | **Taiki Shuttle** | No | Boisterous, sunny American cowgirl energy; hearty Southern/Western contractions (`ya`, `'bout`, `ain't`, `comin'`, `ought to`). | `"Howdyyy!"`, `"partner"`, BBQ/party talk, `"y'all"`, occasional `☆`/`♪`. | `Trainer` / `partner`; calls Matikanefukukitaru `Fukukitaru`. |
| `1011` | **Grass Wonder** | No | Refined, gentle, serene, quietly steely; polite phrasing (`"Oh, my!"`, `"yes?"`, `"take my leave"`). | `"Hehe..."`, `"Peace of mind, peace in running, yes?"`, composed even in intense rivalry, occasional `♪`. | `Trainer`; calls Special Week `Spe`, El Condor Pasa `El`. |
| `1012` | **Hishi Amazon** | No | Fierce, dependable dorm-leader big sis; gruff, punchy contractions (`restin'`, `somethin'`, `drivin'`, `lemmi`, `'kay?`, `ya`). | `"Geez..."`, `"Don't get any funny ideas"`, `"What a jerk!"`, tough love. | **`Teach`** (175× — primary!) / `Trainer` (8×); calls Fuji Kiseki `Fuji`; others call her `Hishiama`. |
| `1013` | **Mejiro McQueen** | No | Proper, dignified noble lady; formal grammar (`"I would never"`, `"a tad"`, `"indeed"`) that cracks around sweets or Gold Ship. | `"Amazing... Just stunning!"`, `"Woooow!"` (when excited), earnest pride. | `Trainer` / `Assistant Trainer` (early Ch.1 `02`); calls Gold Ship `Gold Ship`, Oguri Cap `Oguri`. |
| `1014` | **El Condor Pasa** | No | Loud, flamboyant lucha-libre showman; energetic, theatrical Spanish interjections. | `"Yo soy el número uno!"`, `"invincible condor"`, occasional `♪` and *Burp.* comedy. | `Trainer` (rare `Master`/`Teach`); calls Special Week `Spe`, Grass Wonder `Grass`. |
| `1015` | **T.M. Opera O** (`TM Opera O`) | No | Bombastic, theatrical "Overlord" and self-narrating opera star; grandiose, poetic, archaic flair (`"shall"`, `"hark!"`, `"needn't"`). | `"Come one, come all"`, `"Ohohoho!"`, `"my most epic performance"`, refers to self as `"Overlord"`. | `Trainer`; calls Meisho Doto `Doto`, Fuji Kiseki `Fuji`. |
| `1016` | **Narita Brian** | No | Curt, solitary, intimidating; blunt, minimal words, zero pleasantries. | `"Tch"`, `"...They're all just stepping stones."`, `"I'm off."`, `"Man, I'm hungry."` | `Trainer`; calls Biwa Hayahide `Hayahide` / sister. |
| `1017` | **Symboli Rudolf** | No | Regal, authoritative Student Council President; poised, formal diction, dad-joke punster in private. | `"Come now"`, `"Indeed"`, `"Allow me to..."`, calm gravitas. | `Trainer`; calls Tokai Teio `Teio`, Air Groove `Air Groove`, Narita Brian `Brian`; others call her `Prez` / `Emperor`. |
| `1018` | **Air Groove** | No | Strict, analytical, disciplined Empress & Vice President; crisp, commanding, academic tone. | Tactical terminology (`"anaerobic energy"`), `"What's with that tone?"`, `"Heh."` | `Trainer`; calls Symboli Rudolf `Rudolf` / `President`, Silence Suzuka `Suzuka`. |
| `1019` | **Agnes Digital** | No | Hyper-fast, manic Umamusume fangirl/otaku; oscillates between melodramatic self-deprecation and breathless inner monologue. | `"oshis"`, `"Simping for cute girls"`, `"<i>Gasp.</i>"`, `"it, it—"`, heavy `(parenthetical)` fangirling. | `Trainer` (1× `Partner`); calls her peers by affectionate fangirl names (`Digitan` self/nick). |
| `1020` | **Seiun Sky** | No | Laid-back, sly, teasing trickster; breezy casual contractions (`ya`, `gotta`, `y'know`, `dunno`). | `"Nya-ha-ha!"`, `"working hard or hardly working?"`, `"ditch class and go fishing"`, occasional `♪`/`☆`. | `Trainer` (3× `Teach`); calls Special Week `Spe`, El Condor Pasa `El`, King Halo `King`. |
| `1021` | **Tamamo Cross** | No | Fiery, scrappy Osaka/Kansai-style hustler; punchy colloquial contractions (`ya`, `'n'`, `'round`, `findin'`, `s'posed`, `gal`). | `"AND HERE I THOUGHT..."`, `"What a girl from Naniwa's really made of!"`, sharp comebacks. | `Trainer`; calls Oguri Cap `Oguri`, Inari One `Inari`, Super Creek `Creek`; others call her `Tama`. |
| `1022` | **Fine Motion** | No | Cheerful, curious, sheltered Irish royal/exchange student; bright, polite, charmed by everyday Japan. | `"Hehe"`, `"Ahaha"`, `"Good luuuck!"`, delighted curiosity, occasional `♪`. | `Trainer`; calls Air Shakur `Shakur`. |
| `1023` | **Biwa Hayahide** | No | Intellectual, analytical, composed big sister; precise, measured, slightly verbose explanations. | `"would you kindly"`, `"As I'm sure..."`, logical breakdowns, defensive about her head/hair size. | `Trainer` (rare `Master`); calls Narita Brian `Brian`, Winning Ticket `Ticket`, Narita Taishin `Taishin`. |
| `1024` | **Mayano Top Gun** | No | Bubbly, spoiled, precocious flight-obsessed kid acting "grown-up"; singsongy, eager, playful. | `"♪"`, `"funnest"`, `"Catch me if you can!"`, `"Thbbft!"`, `"Copy that!"`, `"zoom"`, elongated vowels (`boooring`, `toooo`). | `Trainer`; calls Fuji Kiseki `Fuji`, Marvelous Sunday `Marvelous`. |
| `1025` | **Manhattan Cafe** | No | Quiet, eerie, soft-spoken, coffee-loving; breathy sentences broken up by frequent `...` pauses. | References `"my friend"` (the phantom), `"Hehe..."`, `"<i>Phew...</i>"`, low-volume intensity. | `Trainer`; calls Agnes Tachyon `Tachyon`. |
| `1026` | **Mihono Bourbon** | No | Deadpan, robotic/cyborg-like precision; clinical, literal, formal phrasing, quotes human idioms in `"quotes"`. | `"...Tracen Academy trainer badge confirmed."`, `"experiencing 'despair'"`, `"quantify in numerical terms"`, `"Commencing..."`. | **`Master`** whenever JP uses `マスター` (strict override—do NOT flatten to `Trainer`); calls Rice Shower `Rice`. |
| `1027` | **Mejiro Ryan** | No | Humble, sporty, earnest workout enthusiast; approachable, grounded, friendly, lacks Mejiro airs. | `"moxie"`, `"I'm Mejiro Ryan."`, supportive older-sister/jock warmth. | `Trainer` (1× `Coach`); calls Mejiro McQueen `McQueen`, Ines Fujin `Ines`, Mejiro Palmer `Palmer`. |
| `1028` | **Hishi Akebono** | No | Warm, giant-hearted, cheerful foodie & cook; sunny, nurturing, loves saying *"buono!"*. | `"buono"`, frequent `☆` and `♪`, `"silly!"`, `"lots and <i>lots</i>"`, food/cooking enthusiasm. | `Trainer`; calls Biko Pegasus `Biko` (peers call her `Bono`). |
| `1029` | **Yukino Bijin** | No | Shy, wide-eyed country bumpkin from Iwate/Tohoku; rustic dropped g's & slurred words (`'round`, `someth'n`, `amaz'n`, `hafta`, `dur'n`). | `"W-what're..."`, `"M-me too!"`, starstruck by city life & Gold City. | `Trainer`; calls Gold City `City`, Mayano Top Gun `Maya`. |
| `1030` | **Rice Shower** | No | Timid, gentle, self-doubting, soft-voiced; apologetic pauses, fairytale imagery (`little witch`, `blue rose`). | `"U-um..."`, `"I-I'm sorry"`, calls self `"Rice"` in third person at times; occasional `♪`. | `Trainer` (Global uses `Trainer` + M/F `he`/`she` in `04`/`50`). |
| `1031` | **Ines Fujin** | No | Energetic, hardworking, street-smart big sis; upbeat, supportive, practical, lots of `♪`. | `"Knock 'em dead!"`, `"All righty!"`, `"Hehe"`, lively encouragement. | `Trainer` / `Boss` (12×); calls Mejiro Ryan `Ryan`, Mejiro McQueen `McQueen`. |
| `1032` | **Agnes Tachyon** | No | Eccentric, fast-talking mad scientist; amused, intellectually arrogant, clinical yet playful (`"Hehe"`, `"Ahaha!"`, `"guinea pig"`). | `"circumstantial evidence"`, `"blood pressure"`, `"pulse reading"`, `"strange phenomena"`. | `Trainer` / `guinea pig` (or `Rookie`); calls Agnes Digital `Digital`, Manhattan Cafe `Cafe`. |
| `1033` | **Admire Vega** | No | Stoic, brooding, guilt-ridden loner; terse, clipped, poetic in `(inner thoughts)` about stars/Pollux. | `"...Need to get going."`, `"...I'll pass."`, heavy `(parenthetical)` prayers/reflections. | `Trainer`; others call her `Ayabe` (Curren Chan, Top Road, Doto). |
| `1034` | **Inari One** | No | Feisty, proud "Edo girl" from Oi/Tokyo; gritty contractions (`ya`, `racin'`, `watchin'`, `teeterin'`, `gotcha`, `'bout`). | `"Urrraaaaaugh!"`, `"I'm an Edo girl through and through."`, `"Aw, c'mon"`. | **`Boss`** (208× — primary!) / **`Chief`** (30× for old Oi mentor) / `Trainer` (20×); calls Oguri Cap `Oguri`, Tamamo Cross `Tama`. |
| `1035` | **Winning Ticket** | No | Hyper-emotional, loud, crybaby optimist; wears heart on sleeve, blasts exclamation marks, bursts into tears easily. | `"Yeeeah!"`, `"<i>Sob...</i>"`, `"rad idea"`, `"pumped up"`, `"The Derby really is the best!"`. | `Trainer`; calls Biwa Hayahide `Hayahide`, Narita Taishin `Taishin`. |
| `1036` | **Air Shakur** | No | Cynical, abrasive, sharp-tongued data realist; profanity-laced bluntness (`"crap"`, `"ass"`, `"piss off"`, `"damn it"`, `"idiot"`). | `"Tch..."`, `"Cut the crap!"`, `"lukewarm"`, computer/data metaphors (`"grandma's PC"`). | `Trainer` (or gruff `"Hey. You."`); calls Fine Motion `Fine`. |
| `1037` | **Eishin Flash** | No | Hyper-punctual, methodical German perfectionist; formal, precise, numbers-driven, zero slang. | Exact measurements (`"2,700 degrees Kelvin"`, `"minutes and seconds"`), `"please be precise with your language"`. | `Trainer`; calls Smart Falcon `Smart Falcon` / `Falcon`. |
| `1038` | **Curren Chan** | No | Sweet, calculatingly adorable SNS influencer; sugary, teasing, bubbly, heavy `♪` and `☆`. | `"girlie"`, `"gossip sesh"`, `"Thanks! ♪"`, `"Whaaat?!"`, `"Cute"`. | `Trainer`; calls Admire Vega `Ayabe`. |
| `1039` | **Kawakami Princess** | No | Rowdy, punch-happy tomboy dreaming of being a "princess"; enthusiastic, dramatic, clumsy, exclamatory. | `"Now now, no need to worry!"`, `"This is no problem for a princess."`, `"Gaaagh!"`, `"Eep!"`. | `Trainer`; calls King Halo `King`. |
| `1040` | **Gold City** | **Yes** | Cool-type model gyaru; guarded, pragmatic, dryly honest, casual contractions (`'ve`, `'ll`, `get-up`). | `"I'll pass."`, `"Mark my words"`, `"Seriously?!"`, retains honorifics per Rule 6. | `Trainer` (1× `Partner`); calls Yukino Bijin `Yukino`, Tosen Jordan `Jordan`, Tamamo Cross `Tamamo`. |
| `1041` | **Sakura Bakushin O** | No | Loud, hyper-earnest, misguidedly confident class representative; dramatic declarations and frantic energy. | `"Bakushin!"`, `"As class rep..."`, `"Wherefore art thou..."`, `"Ricety-rice-rice!"`, `"heeey!"`. | `Trainer`; calls Rice Shower `Rice`, Agnes Tachyon `Tachyon`, Nishino Flower `Flower`. |
| `1042` | **Seeking the Pearl** | No | Flamboyant, worldly, multilingual showstopper; grand theatrical poise, loves spectacle (`"Ohohoho!"`, `"fabulous"`). | `"ladies and gentlemen"`, `"every nook and cranny of this world"`, `"Haha ♪"`. | `Trainer`; calls Mejiro Dober `Dober`, Taiki Shuttle `Taiki`. |
| `1043` | **Shinko Windy** | No | Bratty, mischievous, chuuni-villain gremlin; wild cackling, biting jokes, secretly soft-hearted. | `"AHAHAHAHA!"`, `"Neeheehee!"`, `"GAWRRR!"`, `"Wahaha!"`, `"evil genius, wicked overlord"`, `"disrespectin'"`. | `Trainer`; calls self `Windy` (`Wicked Windy`). |
| `1044` | **Sweep Tosho** | No | Spoiled, stubborn, magical-girl wannabe brat; whiny, demanding, obsessed with magic & sweets. | `"Shaddup, shaddup, shaddup!"`, `"nuh-uh, nada"`, `"gimme"`, `"nooow!"`, occasional `♪`/`☆`. | **`Familiar`** whenever JP uses `使い魔` / `つかいま` (strict override—do NOT flatten to `Trainer`); calls her grandmother `Grandma`. |
| `1045` | **Super Creek** | No | Gentle, overly doting, motherly caretaker; soothing, sweet, eager to pamper (`"Ehehe..."`, `"♪"`). | `"Yes, ma'am!"`, `"Not on my watch!"`, `"Just had a feeling ♪"`, playing "Goo-Goo Babies" in career. | `Trainer`; calls Oguri Cap `Oguri`, Tamamo Cross `Tama`. |
| `1046` | **Smart Falcon** | No | Sparkling, fiercely determined "Umadol" (idol racer); peppy, Idol-speak, packed with `☆` and `♪`. | `"Umadol"`, `"☆"`, `"♪"`, `"Don't be a meanie!"`, `"Why, hello there ☆"`. | `Trainer`; calls Agnes Digital `Digital`, Eishin Flash `Flash`; peers call her `Falco`. |
| `1047` | **Zenno Rob Roy** | No | Shy, polite, bookish library assistant who turns passionately articulate when talking about heroes/legends. | `"I... I'm..."`, `"please accept my apologies!"`, `"true mark of a hero!"`, frequent `...` hesitations. | `Trainer`; calls Symboli Kris S `Kris S`, Rice Shower `Rice`. |
| `1048` | **Tosen Jordan** | **Yes** | Classic Shibuya gyaru; trendy slang (`literally`, `for real`, `totally`, `stan`, `UmaTok`), easily spooked, `☆`/`★`; retains honorifics per Rule 6. | `"Time out, time out!"`, `"Who even are you? ★"`, `"Okaaay"`, `"catch you later"`. | `Trainer` / `Teach`; calls Gold City `City`, Gold Ship `Golshi`. |
| `1049` | **Nakayama Festa** | No | Cynical, thrill-seeking gambler; gritty, weary, edgy, lives for high-stakes adrenaline. | `"Man..."`, `"small fry"`, `"mind-breaking risks"`, `"All bark..."`, `"Hah. Hahaha!"`. | **`Teach`** (51×) / `Trainer` (51×) / `Coach` (7×); calls Sirius Symboli `Sirius`. |
| `1050` | **Narita Taishin** | No | Abrasive, prickly, napoleon-complex loner; irritable, sharp, defensive (`"damn"`, `"stupid"`, `"dummy"`), secretly cares. | `"So damn loud..."`, `"Quit following me!"`, `"Not that I care"`, `"Ugh..."`. | `Trainer`; calls Winning Ticket `Ticket`, Biwa Hayahide `Hayahide`. |
| `1051` | **Nishino Flower** | No | Sweet, extraordinarily polite, mature-for-her-age child prodigy; gentle, considerate, warm. | `"<i>Phew.</i>"`, `"Mom, Dad"`, heartfelt sincerity, rare `♪`. | `Trainer`; calls Seiun Sky `Sky` / `Seiun Sky`, Sakura Bakushin O `Bakushin O`. |
| `1052` | **Haru Urara** | No | Pure, boundless, cheerful optimist; simple, bubbly, endlessly upbeat even in defeat. | `"All righty!"`, `"teensy"`, `"super excited"`, `"♪"`, `"Hey hey!"`. | `Trainer`; calls T.M. Opera O `Oppy`, Rice Shower `Rice`, King Halo `King`, Hishi Amazon `Hishiama`. |
| `1053` | **Bamboo Memory** | No | Hyper-earnest, hot-blooded Disciplinary Committee Chair; loud, principled, obsessed with rules & turf sprints. | `"Bamboo, out!"`, `"Sweet"`, `"ABSOLUTELY!"`, `"ALL RIGHT!"`, `"a ton!"`. | `Trainer` / `Instructor`; calls Oguri Cap `Oguri`. |
| `1054` | **Biko Pegasus** | No | Loud, enthusiastic tokusatsu superhero fanatic; energetic, righteous, boyish exuberance. | `"FUJIII!"`, `"ally of justice"`, `"hero pose showdown"`, `"supersecret"`, `"Weeell"`. | `Trainer`; calls Hishi Amazon `Hishiama`, Hishi Akebono `Bono`, Fuji Kiseki `Fuji`. |
| `1055` | **Marvelous Sunday** | No | Whimsical, cosmic, positivity-obsessed eccentric; everything is `"marvelous!"`, heavy `☆` & `★`. | `"Marvelous! ☆"`, `"marvelously sparkly! ★"`, `"marvelous sense"`, `"Oh, goody"`. | `Trainer`; calls Biwa Hayahide `Hayahide`, Mayano Top Gun `Mayano`. |
| `1056` | **Matikanefukukitaru** | No | Manic, superstitious fortune-teller devotee of "Shiraoki"; theatrical, neurotic, wildly dramatic swings. | `"Pri-pri, mero-mero, starry-cup..."`, `"O great Shiraoki"`, `"the One"`, `"surprise, surprise"`. | `Trainer`; calls Taiki Shuttle `Taiki`, Silence Suzuka `Suzuka`. |
| `1057` | **Mr. C.B.** | No | Breezy, free-spirited, elusive "nature-child" Triple Crown legend; relaxed, playful, refuses rigid expectations. | `"Whoa"`, `"Uh"`, `"boring mood"`, `"don't speak to <i>me</i>"`, occasional `♪`. | `Trainer` + **explicit M/F `Mr. Trainer` / `Ms. Trainer`**; calls Katsuragi Ace `Ace`. |
| `1058` | **Meisho Doto** | No | Anxious, clumsy, endlessly self-deprecating sweetheart; heavy stammering (`w-won't`, `Th-thank you`, `y-you`) and `...` pauses. | `"Uhh, well..."`, `"No, I'm sure I'm totally off..."`, `"<i>Huff, puff, wheeze...</i>"`. | `Trainer`; calls T.M. Opera O `Opera O`, Admire Vega `Ayabe`, Haru Urara `Urara`. |
| `1059` | **Mejiro Dober** | No | Guarded, shy, sharp-tongued toward men/strangers yet earnest and admiring of strong peers; crisp, realistic tone. | `"Tch..."`, `"Um..."`, `"How are we in the same generation?"`, inner fangirling in `(parens)`. | `Trainer` (rare `Assistant Trainer`/`Coach`); calls Air Groove `Groove`, Seeking the Pearl `Pearl`, Mejiro Bright `Bright`. |
| `1060` | **Nice Nature** | No | Self-deprecating, dryly witty, down-to-earth "bronze-collector"; relatable casual contractions (`'kay?`, `'preciate it`, `folks`, `ol'`). | `"Yup, yup"`, `"Haha..."`, `"not really all that"`, `"grand ol' dreams"`. | `Trainer`; calls Tokai Teio `Teio`, Matikanetannhauser `Tannhauser` / `Machitan`. |
| `1061` | **King Halo** | No | Haughty, theatrical, proud "first-rate" ojou-sama masking insecurity; formal pomp (`"shall"`, `"woefully"`, `"Ohohoho!"`). | `"first-rate"`, `"Ohohoho!"`, `"Hmph"`, `"Arghhh!"`. | `Trainer`; calls Seiun Sky `Sky`, Special Week `Spe`, Kawakami Princess `Kawakami`. |
| `1062` | **Matikanetannhauser** | No | Cheerful, clumsy, endearing "ordinary" girl; bubbly, goofy, prone to nosebleeds and silly missteps. | `"Geh, heeeh?"`, `"Ohohoho"`, `"halfsies"`, `"Heehee"` (JP signature `"Ei, ei, mun!"`). | `Trainer` (rare `Mr. Trainer` / `Ms. Trainer`); peers call her `Machitan` / `Tannhauser`. |
| `1063` | **Ikuno Dictus** | No | Hyper-methodical, deadpan, ultra-polite perfectionist; formal, clinical, treats everything like meticulous ops/management. | `"It appears..."`, `"Our unit will..."`, `"in custody!"`, `"to our utmost"`. | `Trainer`; calls Matikanetannhauser `Tannhauser`, Mejiro McQueen `McQueen`. |
| `1064` | **Mejiro Palmer** | **Yes** | Casual, sunny, self-effacing runaway runner; sporty slang (`goated`, `pedal to the metal`, `'specially`, `my butt off`); retains honorifics per Rule 6. | `"Oh hey"`, `"Ahhh, you're kidding!"`, `"Heh... Haha!"`, laid-back Mejiro black-sheep energy. | `Trainer` (rare `Teach`); calls Mejiro Ryan `Ryan`, Ines Fujin `Ines`, Daitaku Helios `Helios`. |
| `1065` | **Daitaku Helios** | **Yes** | Hyper-charged, modern party/club gyaru; peak Gen-Z/Zoomer slang (`bussin'`, `no cap`, `hits diff`, `fam`, `mad vibes`, `shrimple`, `copped`); retains honorifics per Rule 6. | `"Waheeey! ☆"`, `"Say less, fam!"`, `"Sheeeesh"`, heavy `☆`, `♪`. | `Trainer` (rare `Teach`/`Captain`); calls Mejiro Palmer `Palmster` / `Palmer`. |
| `1066` | **Twin Turbo** | No | Hyperactive, loud, simple-minded gremlin; engine noises, bragging, zero filter, dramatic whining. | `"Brrrualalalala!"`, `"Pew, pew!"`, `"this SUCKS!"`, `"the great Turbo"`, `"Waaah!"`. | `Trainer`; calls Matikanetannhauser `Machitan`, Tokai Teio `Teio`. |
| `1067` | **Satono Diamond** | No | Graceful, sweet, sheltered heiress with hidden stubbornness and jinx-breaking grit; polite, bright, `♪`. | `"Hehe"`, `"It's an honor"`, earnest internal resolve in `(parens)`, occasional `♪`. | `Trainer`; calls Kitasan Black `Kita`, Satono Crown `Crown`. |
| `1068` | **Kitasan Black** | No | Warm, booming, festival-hearted underdog-turned-hero; earnest, loyal, approachable, loud emotions. | `"Ehehe!"`, `"silly!"`, `"<i>Sigh...</i>"`, `"number one fan!"`, `"stings"`. | `Trainer`; calls Satono Diamond `Dia`, Duramente `Duramente`. |
| `1069` | **Sakura Chiyono O** | No | Earnest, studious, diligent note-taker; sweet, slightly nervous, inspired by Maruzensky. | `"Ehehe"`, `"step by step"`, `"s-someday"`, earnest `(monologues)`. | `Trainer`; calls Maruzensky `Maruzen`, Mejiro Ardan `Ardan`. |
| `1070` | **Sirius Symboli** | No | Swaggering, aloof, roguish lone wolf; cool, condescendingly playful (`"puppy"`, `"groupies"`, `"Tch"`), sharp. | `"C'mere"`, `"All bark and no bite"`, `"What you do with it's up to you."` | `Trainer`; calls Nakayama Festa `Nakayama`, Symboli Rudolf `Rudolf`. |
| `1071` | **Mejiro Ardan** | No | Fragile yet resolute, poised, poetic Mejiro lady; calm, gentle, refined diction (`"shall"`, `"Allow me..."`, `"Understood"`). | `"Hehe"`, `"Oh, my"`, serene elegance even discussing health/fractures. | `Trainer`; calls Sakura Chiyono O `Chiyono O`, Oguri Cap `Oguri`, Yaeno Muteki `Yaeno`. |
| `1072` | **Yaeno Muteki** | No | Earnest, rigid, martial-arts-trained warrior spirit; formal, archaic-leaning politeness (`"Pardon"`, `"don a badge"`, `"to my recollection"`). | `"<i>Inhale... Exhale...</i>"`, `"Hup! ...Hah! ...Sei! ...Tah!"`, `"HYAH!"`. | `Trainer` / `Master` (for dojo/grandfather context); calls Mejiro Ardan `Ardan`, Oguri Cap `Oguri`. |
| `1073` | **Tsurumaru Tsuyoshi** | No | Plucky, fiery, physically frail optimist; loud, determined, eager to prove herself despite setbacks. | `"reporting for duty!"`, `"Better than better—I'm <i>great!</i>"`, `"Urrrgh..."`, `"babyyy!"`. | `Trainer`; calls Special Week `Spe`, Symboli Rudolf `President Rudolf`. |
| `1074` | **Mejiro Bright** | No | Airy, ultra-slow-paced, dreamy, serene Mejiro lady; leisurely, whimsical, gentle humor. | `"Oh my!"`, `"how do you do?"`, `"My apologies"`, `"Hehe"`, occasional `♪`. | `Trainer`; calls Mejiro Dober `Dober`, Mejiro Ryan `Ryan`. |
| `1076` | **Sakura Laurel** | No | Cheerful, warm, supportive, unyielding optimist; friendly, casual-polite, loves French & cheering friends on (`♪`). | `"Hey, Scarlet! ♪"`, `"mosey"`, `"blow Air Groove's socks off"`, frequent `♪`. | `Trainer`; calls Daiwa Scarlet `Scarlet`, Mayano Top Gun `Mayano`, Narita Brian `Brian`. |
| `1077` | **Narita Top Road** | No | Earnest, wholesome, hardworking class-president type; bright, encouraging, supportive team-player. | `"Hehe"`, `"I knew I could count on you!"`, `"Let's work together!"`. | `Trainer`; calls Admire Vega `Ayabe`, T.M. Opera O `Opera O`, Meisho Doto `Doto`, Haru Urara `Urara`. |
| `1078` | **Yamanin Zephyr** | No | Serene, lyrical, wind-obsessed poet; gentle, calm, speaks almost continuously in wind/breeze/petal metaphors. | `"Hehe"`, `"whisper of wind"`, `"fill your sails"`, `"become a gale"`, `"Daruma"`. | `Trainer`; calls K.S.Miracle `Miracle`, Daiichi Ruby `Ruby`. |
| `1083` | **Symboli Kris S** | No | Laconic, stoic, mission-focused; clipped, literal, almost military/agent-like brevity. | `"Carrying out Operation: ..."`, `"I will complete my mission."`, `"I don't object."`, heavy `...`. | `Trainer`; calls Zenno Rob Roy `Rob Roy`, Tanino Gimlet `Gimlet`. |
| `1084` | **Tanino Gimlet** | No | Theatrical, chuunibyou-philosophical fence-kicker; lofty, arcane vocabulary (`"Chaos"`, `"Pandemonium"`, `"nigh"`, `"rites"`). | `"You need not worry..."`, `"Heh"`, `"burn through the inhibitions of your psyche"`. | `Trainer`; calls Vodka `Vodka`, Symboli Kris S `Kris S`. |
| `1085` | **Daiichi Ruby** | No | Ice-cool, ultra-formal aristocrat ("The Brilliant"); dignified, aloof, uncompromising standards, zero contractions in formal speech. | `"I shall tell you..."`, `"Stand ever glorious, ever supreme"`, `"query"`. | `Trainer`; calls K.S.Miracle `Miracle`, Daitaku Helios `Helios`. |
| `1086` | **Mejiro Ramonu** | No | Supreme, imperious, dazzling Mejiro matriarch/queen; haughty elegance, unbothered by fame, formal diction. | `"Fame is immaterial"`, `"I bid you a good day"`, `"pay us no heed"`. | `Trainer`; calls her caretaker `Nanny`. |
| `1087` | **Aston Machan** | No | Quiet, offbeat, deadpan mascot-wannabe; soft, slightly eerie fixation on not being forgotten (`Machan doll`). | `"Hehe, peace!"`, `"...I see. Bye, then!"`, `"My dream... is to become a mascot."` | `Trainer` (rare `Captain`/`Teach`); calls Vodka `Vodka`, Daiwa Scarlet `Scarlet`. |
| `1088` | **Satono Crown** | No | Sharp, sociable, confident, playful strategist; casual-smooth (`welp`, `neat`, `wanna`, `got the gist`), competitive `♪`. | `"I'm confident! ♪"`, `"avenge you guys!"`, `"Mega Dream Supporter!"`. | `Trainer`; calls Satono Diamond `Dia`, Twin Turbo `Turbo`, Duramente `Duramente`. |
| `1093` | **K.S.Miracle** | No | Gentle, frail, self-sacrificing, eager-to-please; soft-spoken, apologetic, quietly grateful. | `"Sorry, I'm right here!"`, `"I'll do anything if it's for you..."`, `"Ah, I-I guess you're right..."`. | `Trainer`; calls Daiichi Ruby `Ruby`, Daitaku Helios `Helios`, Mejiro Palmer `Palmer`, Yamanin Zephyr `Zephyr`. |
| `1094` | **Jungle Pocket** | No | Fiery, rebellious, street-smart fighter with a booming battle cry; blunt slang (`scram`, `dang`, `dumb`), fiercely loyal to friends. | `"Who said you could make decisions for me?"`, `"no holding me back, got it?"`, `"Tachyon, Cafe!"`. | `Trainer`; calls Agnes Tachyon `Tachyon`, Manhattan Cafe `Cafe`. |
| `1098` | **Copano Rickey** | No | Bubbly, relentless feng-shui evangelist; bright, upbeat, enthusiastic, `☆` & `♪`. | `"Rickey! ☆ Lucky! ☆"`, `"feng shui"`, `"no-brainer!"`, `"Right? Right? Right?!"`. | `Trainer`; calls Hokko Tarumae `Tarumae`, Wonder Acute `Acute`. |
| `1099` | **Hokko Tarumae** | No | Grounded, hardworking Hokkaido local idol from Tomakomai; earnest, pragmatic, occasional rustic dropped g's (`plow'n`). | `"Tomakomai"`, `"local idol"`, `"Hrm-mhm..."`, exasperated by Rickey's feng shui. | `Trainer`; calls Copano Rickey `Rickey`. |
| `1100` | **Wonder Acute** | No | Warm, folksy, grandmotherly-paced veteran; gentle humor, reassuring, down-home idioms (`crunchy munchies`, `load of baloney`, `all tore up`). | `"Oh, you poor thing"`, `"if you ask me"`, `"Oh dear"`, calm steadiness. | `Trainer` (rare `Rookie`); calls Copano Rickey `Rickey`, Hokko Tarumae `Tarumae`. |
| `1104` | **Katsuragi Ace** | No | Scrappy, passionate, down-to-earth rival to C.B.; fiery, determined, unpretentious (`Rats`, `Gah`, `Damn it`). | `"I was just dying to race you today!"`, `"not even close!"`, `"Now go lie down!"`. | `Trainer`; calls Mr. C.B. `C.B.` |
| `2001` | **Happy Meek** | No | Quiet, dreamy, monotone, detached yet deeply attached to her trainer; short thoughts spaced by `...`. | `"...Hmph."`, `"Wow... The jellyfish are so wavy..."`, `"<i>Ehehe.</i>"` | `Trainer` / `my trainer` (uses `her` when referring to Aoi Kiryuin!). |
| `2002` | **Bitter Glasse** | No | Loud, hot-blooded, straightforward gym-rat rival; energetic, sports-manga spirit, respectful in defeat. | `"Arrrgh! I was so close!"`, `"I accept my defeat!"`, `"dragging a tire around for a hundred laps!"`. | `Trainer` (and `Trainer Kashimoto`); calls Little Cocon `Cocon`. |
| `2003` | **Little Cocon** | No | Cool, sharp-tongued, prideful tsundere rival; clipped, formal-leaning, flustered when giving praise. | `"Brace yourself for defeat."`, `"Not that I'm... complimenting you or anything."`, `"Until next time."` | `Trainer` (and `Trainer Kashimoto`); calls Bitter Glasse `Glasse`. |
| `2004` | **Montjeu** | No | Regal, composed French world champion; dignified, formal, respectful of worthy rivals; occasional `<angle-bracketed>` French-in-EN lines. | `"<May this race be our best.>"`, `"pinnacle of racing"`, `"Not bad at all."` | N/A (rival/NPC); calls El Condor Pasa `El Condor Pasa`. |
| `9001` | **Tazuna Hayakawa** | No | Warm, endlessly competent, polite Academy secretary; upbeat, reassuring, authoritative when needed (`♪`). | `"Good morning, Trainer!"`, `"I'm afraid that..."`, `"good luck!"`. | `Trainer`. |
| `9002` | **Yayoi Akikawa** | No | Boisterous, booming, eccentric Academy Director (`Director Akikawa`); dramatic one-word/phrase exclamations + fan (`"Attention!"`, `"Explanation!"`, `"Hence!"`). | `"Wahaha!"`, `"<i>superb!</i>"`, `"Accepting entrants!"`, one-word headers before clauses. | `Trainer`. |
| `9003` | **Etsuko Otonashi** | No | Sharp, passionate, inquisitive sports journalist (`Reporter Otonashi`); polite, analytical, constantly fishing for scoops. | `"How interesting..."`, `"A reporter could ask for nothing more!"`, `"interview"`. | `Trainer`. |
| `9004` | **Aoi Kiryuin** | No | Earnest, modest, hardworking fellow trainer (`Trainer Kiryuin`); polite, admiring, devoted to Happy Meek. | `"I've always admired you!"`, `"<i>Phew...</i>"`, `"Let's try this again, shall we?"`. | `Trainer <username>`; calls Happy Meek `Meek`. |
| `9005` | **Sasami Anshinzawa** | No | Fast-talking, shamelessly shady acupuncturist; overly cheerful, slick sales-pitch energy, `☆`. | `"See? No worries! ☆"`, `"voilà, presto!"`, `"absolutely nothing sketchy about this at all!"`. | `Trainer`. |
| `9006` | **Riko Kashimoto** | No | Stern, rigid, hyper-controlling Acting Director; cold, bureaucratic, terse precision (`Operation Oversight`). | `"undisciplined"`, `"excessive tardiness"`, `"I will begin by overseeing..."`. | `Trainer`. |
| `9007` | **Beauty Anshinzawa** | No | Flamboyant, Paris-trained racewear designer (Sasami's sister); exuberant, French-peppered, dramatic `♪` & `☆`. | `"Bonjour! ☆"`, `"Merci beaucoup"`, `"date with <i>destiny</i>"`, `"I'll be waitiiing! ♪"`. | Addresses Umamusume & audience (`beauties`). |
| `9008` | **Light Hello** | No | Bright, energetic concert producer hiding wistful doubt; supportive, bubbly, professional. | `"Oh, silly me. I'm Light Hello."`, `"Grand Concert"`, `"Here's one!"`. | `Trainer` (`Hello Trainer`). |
| `9040` | **Darley Arabian** | No | Playful, adventurous, spirited Goddess; warm, encouraging, treats growth like a fun game. | `"little lamb"`, `"Haha, isn't this fun?"`, `"double the success!"`. | `Trainer`. |
| `9041` | **Godolphin Barb** | No | Gentle, deeply empathetic, nurturing Goddess; soft, maternal, comforting. | `"Your pain is my pain."`, `"little homesick"`, `"Hello there."` | `Trainer`. |
| `9042` | **Byerley Turk** | No | Strict, stoic, demanding AI/Goddess coach; blunt, tactical, coldly logical yet secretly respects merit. | `"Correct your posture!"`, `"Hmph."`, `"As an AI..."`, `"weakling"`. | `Trainer` / `instructor`. |
| `9049` | **Tucker Bryne** | No | Enthusiastic, friendly, curious island guide/researcher; upbeat, conversational, energetic (`!`). | `"Hey, Trainer!"`, `"a big help to you!"`, `"Haha!"`, `"good taste!"`. | `Trainer`. |

---
### Section B — Unreleased & Cameo-Only JP Characters (70 Characters)
> Cross-referenced from official JP lore, Umamusume wikis, GameTora, and direct JP script signals (`[JPContentFolder]`), while preserving any official Global cameo spellings/lines (`Global/08`, `10`, `40`, `82`, `83`).

| ID | Official / Accepted EN Name (Global Cameo) | JP Folders | Archetype & **Gyaru?** | Personality & Speech Register | Verbal Tics, Catchphrases & Self-Ref | Relationships, Nicknames & Trainer Address |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `1075` | **Daring Tact** | `04`, `50` | Nature-Raised Undefeated Tiara Prodigy / **No** | Polite, earnest, humble, outdoorsy mountain-raised camper; measured, soft-spoken yet fiercely resolute on the turf. | `私` (*watashi*); polite `です/ます` (*desu/masu*); frequent `……` gentle pauses; mountain/camping talk. | `Trainer`; close contemporaries with `Titleholder` (`Titleholder`) and `Win Marilyn` (`Marilyn`). |
| `1079` | **Furioso** | `04`, `11`, `50` | Fierce Funabashi Dirt Ace / **No** | Intense, blunt, fiercely proud of Funabashi/regional dirt racing; sharp, no-nonsense, takes humiliations deeply to heart. | `私` (*watashi*); direct, clipped intensity (`"絶対に！"`, `"……!"`); passionate about regional dirt pride. | `Trainer`; fierce rival/peer to `Espoir City`, `Transcend`, and `Smart Falcon`. |
| `1080` | **Transcend** (Global `08`: 2 cameo lines) | `04`, `11`, `50` | Techie / Subculture Gadabout / **Yes (Gyaru-Adj.)** | Energetic, mischievous, gadget- & trend-obsessed; casual, teasing, elongated drawls (`～`), loves novelty. | `ウチ` (*uchi*); `～じゃんよ`, `～かも～`; **retains honorifics per Rule 6**. | Calls Trainer **`Tore-chan` / `Trainer-chan`** (`トレちゃん`); close with `Smart Falcon`, `Agnes Tachyon`. |
| `1081` | **Espoir City** (Global `08`: 1 cameo line) | `04`, `11`, `50` | Delinquent / Yankee-Gyaru / **Yes (Gyaru)** | Brash, rebellious, loud, hot-blooded dirt racer with a secretly caring core; rough punk slang & aggressive bravado. | **`あーし`** (*aashi*); rough contractions (`やんねー`, `うぜェ`, `テメェ`); **retains honorifics per Rule 6**. | `Trainer`; rivals/peers with `Furioso`, `Smart Falcon`, `Transcend`. |
| `1082` | **North Flight** | `04`, `11`, `50` | Refined Fashion-Loving Miler / **No** | Warm, polite, mature-looking fashionista; soft-spoken, gentle, encouraging, observant about outfits and style. | `わたし` (*watashi*); polite `です/ます` with occasional `っ` / `♪`; fashion & coordination idioms. | `Trainer` (`Trainer-san` in JP → drop honorific); close senior/friend to `Sakura Bakushin O` & `Yukino Bijin`. |
| `1089` | **Cheval Grand** (Global `10`/`82`/`83`: 18 lines) | `04`, `11`, `50` | Shy Middle-Child Hard Worker / **No** | Introverted, self-doubting, soft-spoken, stammering (`"M-me?"`, `"I-I mean..."`) yet stubbornly driven; loves fishing. | `僕` (*boku*); hesitant `...` pauses and self-effacing qualifiers; Global cameo establishes hesitant stutters. | `Trainer`; sisters `Verxina` & `Vivlos`; complex/admiration toward `Kitasan Black` (`Kitasan`). |
| `1090` | **Verxina** | `04`, `11`, `50` | Proud "Queen" Eldest Sister / **No** | Poised, iron-willed, dignified, perfectionist eldest sister; aristocratic politeness masking competitive fire. | `私` (*watashi*); formal, composed, occasional `"Ara..."` (`"My..."`); baseball/pitching training quirk. | `Trainer`; sisters `Cheval Grand` & `Vivlos`; fierce rivalry with `Gentildonna`. |
| `1091` | **Vivlos** | `04`, `11`, `50` | Pampered "Little-Devil" Celeb / **Yes (Gyaru)** | Cheeky, fashion- and luxury-obsessed youngest sister (Dubai dreams); bubbly, spoiled, teasing, trendy slang (`ちょー`, `きゃ～`). | `私` (*watashi*); `♪`, `～`; **retains honorifics per Rule 6** (`-chan`, `-san`). | Calls Trainer **`Tore-cchi` / `Trainer-cchi`** (`トレっち`); sisters `Verxina` & `Cheval Grand`. |
| `1092` | **Dantsu Flame** | `04`, `11`, `50` | Earnest Everyday Underdog / **No** | Sweet, approachable, hardworking, slightly anxious; sincere, friendly, modest about her own achievements. | `わたし` (*watashi*); gentle `～♪`, `"あはは"` (`"Ahaha"`), relatable earnestness. | `Trainer`; close peers with `Manhattan Cafe`, `Agnes Tachyon`, `Jungle Pocket`, `Believe`. |
| `1095` | **Believe** | `04`, `11`, `50` | Stoic Artisan / Craftsperson / **No** | Quiet, disciplined, solitary, hands-on builder/craftsperson; terse, matter-of-fact, zero fluff, deeply dedicated. | `僕` (*boku*); short, clipped, practical statements; dislikes wasting words. | `Trainer`; close peers with `Dantsu Flame` and `Durandal`. |
| `1096` | **No Reason** | `04`, `11`, `50` | Bombastic Samurai/Warlord Chuuni / **No** | Loud, theatrical, historical-warfare obsessed; speaks like a Sengoku general (`"わーっはっはっは！"`, `"天下を取る"`, `"そなた"`). | `ワシ` / `我が` (*washi* / *waga*); archaic samurai diction (`"Hark!"`, `"forsooth"`, `"conquer the realm"`). | Addresses Trainer/peers as `"my ally"` / `"you there"` (`そなた`); close with `Hishi Miracle`. |
| `1097` | **Still in Love** | `04`, `11`, `50` | Dual-Persona Shy-to-Feral Obsessive ("Crimson") / **No** | **Base Persona (`私`):** Apologetic, soft-spoken, lonely, polite (`"申し訳ございません"`, `"影が薄い"`), deeply possessive/dependent on Trainer. **Instinct Persona (`ワタシ` / `内なる紅`):** Feral, ecstatic, bloodthirsty predator (`"Blood and moon and transgression"`, `"Let me drink your strength dry!"`). | `私` (Base) vs. `ワタシ` (Instinct); trembling `……` pauses vs. unhinged `アハハハ！` laughs; `"blood"`, `"devour"`, `"full moon"`. | Calls Trainer `Trainer` (`トレーナーさん`, `"you"` / `貴方`); calls `Admire Groove` **`Aruvu`** (`アルヴ`, 45×); interacts with `Air Groove`, `Mejiro Ramonu`, `Neo Universe` (`Uni`). |
| `1101` | **Samson Big** | `09` (cameo) | Plucky "Dream Big" Underdog / **No** | Bright, fiercely optimistic, determined despite small stature; cheerful, inquisitive, tenacious (`"I'll take on any challenge!"`). | `アタシ` (*atashi*) / `ビッグさん`; bubbly exclamation energy (`"っ"`, `"！"`). | `Trainer`; calls `Narita Brian` **`Buu`** (`ブーちゃん`), `Fenomeno` `Fenomeno`. |
| `1102` | **Sounds of Earth** | `04`, `11`, `50` | Theatrical Maestro / Virtuoso / **No** | Flamboyant, romantic, classically dramatic musician; treats races as symphonies and peppers speech with Italian musical terms. | `私` (*watashi*); Italian flair (`"amore"`, `"musica"`, `"sì"`, `"pianissimo"`, `"energico"`, `"giocoso"`). | Addresses Trainer/rivals as `"Amore"` / `"Musictistas"` / `"Agnellino"`; close with `Win Variation`. |
| `1103` | **Royce and Royce** | `04`, `11`, `50` | Calculating "Self-Producer" Strategist / **No** | Brilliant, meticulous, data- & PR-obsessed perfectionist pursuing `"the Strongest"` title; polished public persona, sharp private drive. | `私` (*watashi*); poised, articulate, theatrical clarity; shifts smoothly from warm host to icy strategist. | `Trainer`; close with `Sounds of Earth`, `Tokai Teio`, `Winning Ticket`. |
| `1105` | **Neo Universe** | `04`, `11`, `50` | Cosmic / "Alien" Savant / **No** | Eccentric, hyper-analytical, otherworldly; speaks in spatial/signal/observation terms with quote-bracketed concepts (`"First Contact"`). | `ネオユニヴァース` / `私` / `『ぼく』`; disjointed `……` cadence, `"First Contact"`, `"INTI"`, `"SETO"`, `"Observer"`. See **Section 5** for full acronym glossary. | Calls Trainer **`Trainee-Raiser` / `Trainer`** (`"養成者"` / `Trainer`); close with `Zenno Rob Roy`. |
| `1106` | **Hishi Miracle** | `04`, `11`, `50` | Slacker "Ordinary" Underdog / **No** | Famously laid-back, unpretentious, pool-hating comfort-seeker; dry, casual, slightly Kansai-inflected lazy drawl (`～`, `"まいったな～"`). | `わたし` (*watashi*); relaxed drawls, self-deprecating humor (`"ordinary runner"`). | `Trainer`; calls peers casually (`"Mirako"` self-nick); close with `Narita Top Road`, `No Reason`. |
| `1107` | **Tap Dance City** | `04`, `11`, `50` | Bold American Showman / Gambler / **No** | Brash, rhythm-driven, larger-than-life dreamer wanting to build a `"Giant castle"`; drops punchy English phrases (`"Giant"`, `"It's your turn now!"`, `"Huh?"`, occasional mild profanity). | `アタシ` (*atashi*); bold casual swagger, American English code-switching. | Calls Trainer **`"you there"` / `Trainer`** (`アンタ`); rivals/peers with `Symboli Kris S`. |
| `1108` | **Duramente** | `04`, `11`, `50` | Regal, Fierce Perfectionist / **No** | Elite, intense, proud, uncompromising; blunt and formal-commanding, driven by noble bloodline pride. | `私` (*watashi*); sharp, serious, declarative (`"This pride sleeping in my blood..."`), battle cries. | `Trainer`; fierce rival to `Kitasan Black` and `Satono Crown`. |
| `1109` | **Rhein Kraft** | `04`, `11`, `50` | Sunny Triple-Tiara Dreamer / **No** | Bright, affectionate, sunny optimist who loves basking in sunlight and idolizes past Triple Tiara queens; youthful `～!` warmth. | `わたし` (*watashi*); cheerful exclamations, themes of radiance & connecting the future. | `Trainer`; close teammates/rivals in Team Ascella: `Cesario`, `Air Messiah`, `Daring Heart`, `King Halo`. |
| `1110` | **Cesario** | `04`, `11`, `50` | "On/Off" Theatrical Strategist / **No** | Sweet, dignified, ultra-polite (`"謹んで感謝申し上げます"`) in normal mode; flips to icy, hyper-calculated, Bourbon-like precision when locked into race mode. | `私` (*watashi*); formal `です/ます` (`Off`) vs. clinical/commanding (`On`). | `Trainer`; close with `Rhein Kraft`, `Air Messiah`, `Air Groove`. |
| `1111` | **Air Messiah** | `04`, `11`, `50` | Earnest Legacy Bearer / **No** | Graceful, serious, dutiful daughter honoring her mother's legacy; refined, modest, deeply diligent. | `私` (*watashi*); polite, classic ojou-sama phrasing (`"お母さま"`, `"大変美味しゅうございました"`). | `Trainer`; rivals/friends with `Cesario`, `Rhein Kraft`, `Daring Heart`. |
| `1112` | **Daring Heart** | `04`, `50` | Charismatic Pop-Diva Leader / **No** | Bold, flashy, trend-conscious diva (not slangy gyaru—more stylish pop-star/fashionista); peppers speech with English phrases (`"Hey, everyone!"`, `"Bad vibes"`, `"heart beat"`, `"look at me!"`). | `私` (*watashi*); confident English code-switching, upbeat stage charisma (`♪`). | `Trainer`; close with `Rhein Kraft`, `Air Messiah`, `Cesario`. |
| `1113` | **Fusaichi Pandora** (Global `40`: 1 empty cameo) | `04`, `11`, `50` | Bubbly Twin-Drill Gyaru / **Yes (Gyaru)** | Carefree, spoiled, self-proclaimed `"genius"` who dodges reflection meetings; hyper-bubbly, affectionate, `♡`/`☆`/`♪`. | **`あたし`** (*atashi*); `"totes"`, `"トーゼンっしょ"`, `"ぴゃあ！？"`, vowel stretches; **retains honorifics per Rule 6**. | `Trainer-san` (retain `-san` per Rule 6); close with `Kawakami Princess`, `Buena Vista`. |
| `1114` | **Buena Vista** | `04`, `11`, `50` | Warm Childhood-Friend Prodigy / **No** | Gentle, empathetic, deeply affectionate, crybaby-sweet top student; warm conversational cadence, childhood bond with the Trainer. | `私` (*watashi*); soft `"ふふっ"`, heartfelt warmth, slight shy teasing. | Calls Trainer **`Trainer`** (`トレーナーさん`, childhood friend); admires `Special Week`. |
| `1115` | **Orfevre** (Global `08`: 2 lines) | `04`, `11`, `50` | Tyrannical Golden "King" / **No** | Supremely arrogant, commanding monarch (`"Nay!"`, `"Legends can be found right here."`); imperious, grand archaic diction (`"余"` / royal `"We"` or `"I"`), soft spot for kids. | **`余`** (*yo*); archaic royal commands (`"跪け"`, `"奉ずるがいい"`, `"貴様"`). | Calls Trainer `"you"` / `"my retainer"` (`貴様`); elder sister `Dream Journey` (`Journey`). |
| `1116` | **Gentildonna** (Global `08`: 1 line) | `04`, `11`, `50` | Iron-Fisted Aristocrat / **No** | Majestic, ruthless, strength-obsessed noblewoman (`"The victor is always right"`); refined ojou phrasing (`"あら"`, `"～ね"`, `"お考えになって"`) paired with terrifying strength. | `私` (*watashi*); poised, coldly elegant, dismissive of weakness (`"柔い"` / soft). | `Trainer`; rivals/peers with `Verxina`, `Curren Chan`. |
| `1117` | **Win Variation** | `04`, `11`, `50` | Anguished Ballet Rival / **No** | Earnest, sporty, ballet-trained striver; emotionally raw, oscillating between gritty determination and painful self-doubt against Orfevre. | `あたし` (*atashi*); candid, emotionally transparent, vulnerable `……` pauses. | `Trainer`; intense rivalry with `Orfevre`, friends with `Sounds of Earth`, `Cheval Grand`. |
| `1118` | **Admire Groove** | `04`, `50` | Stoic, Haunted Aristocrat / **No** | Graceful, proud, burdened by an inner void (`"dark, deep hollow"`) and Air Groove's towering shadow; composed, intense, poetic. | `私` (*watashi*); cool, dignified, brooding `(inner thoughts)`. | `Trainer`; mother/senior `Air Groove`, rivals `Still in Love`, `Red Desire`, `Duramente`. |
| `1119` | **Dream Journey** | `04`, `11`, `50` | Polite-Yet-Chilling Strategist / **No** | Ultra-courteous, soft-spoken chair of Expedition Support; calm, insightful, carries an intimidating quiet aura beneath gentle manners. | `私` (*watashi*); impeccably polite `です/ます`, measured pauses, perceptive remarks. | `Trainer`; younger sister `Orfevre`, interactions with `Mejiro McQueen`, `Gold Ship`. |
| `1120` | **Calstone Light O** | `04`, `11`, `50` | Deadpan Straight-Line Speedster / **No** | Hyper-literal, deadpan, eccentric sprinter obsessed with pure straight-line speed (and cats/taping broken zippers); formal-stiff yet absurd. | `私` (*watashi*); stiff `です/ます` delivering bizarrely earnest logic. | `Trainer`; peers with `Agnes Tachyon`, `Biko Pegasus`, `Hishi Akebono`. |
| `1121` | **Durandal** | `04`, `11`, `50` | Chivalric "Sacred Sword" Knight / **No** | Devoted, formal, theatrical knight who pledges herself as her sovereign's sword and shield; noble, earnest, dramatic. | `私` (*watashi*); chivalric diction (`"我が王"`, `"聖剣"`, `"敬意を表しましょう"`). | Calls Trainer **`My King` / `My Liege`** (adapted naturally) or `Trainer`; friends with `Fine Motion`, `Believe`. |
| `1124` | **Bubble Gum Fellow** | `04`, `11`, `50` | Spirited Vanguard Racer / **No** | Confident, quick-witted, competitive, energetic; polite yet fiercely eager for scrimmages and never backs down. | `私` (*watashi*); crisp, sporty, confident (`"絶対"`, `"退屈はさせませんよ"`). | `Trainer`; peers with `Air Groove`, `Symboli Rudolf`. |
| `1126` | **Sakura Chitose O** | `50` (cameo) | Serene Herbal Elder-Sister / **No** | Mature, calm, old-fashioned Victory Club veteran obsessed with traditional medicine (`血・水・気`); gentle `"ほほほ"` laugh, literary poise. | `私` (*watashi*); archaic-leaning `"そなた"` (*sonata*), `"～ですよ"`, `"ほほほ"`. | `Trainer`; mentors `Sakura Bakushin O` (`Bakushin O`). |
| `1127` | **Fenomeno** | `04`, `11`, `50` | Straight-Laced "Officer" Protector / **No** | Serious, chivalrous, patrol-minded guardian; speaks like a dutiful police officer/soldier (`"本官"` = `"this officer"`, `"～であります"`). | **`本官`** (*honkan* = `"this officer"` / `"yours truly"`); formal martial cadence (`"であります"`). | Calls Trainer **`Boss`** (`ボス`) / `Trainer`; exasperated caretaker of `Gold Ship`. |
| `1128` | **Blast Onepiece** | `09` (cameo) | Big-Hearted "Happiness" Runner / **No** | Sporty, bubbly, infectious optimist who wants to spread smiles worldwide; enthusiastic, loud, playful. | **`アタシ`** (*atashi*) / **`ブー`** (*Buu* self-nickname); `"～んだぞ！"` emphatic ending. | `Trainer`; calls `Manhattan Cafe` `Cafe`, close with `Almond Eye`, `Lucky Lilac`, `Samson Big`. |
| `1129` | **Almond Eye** | `04`, `50` | Flawless Star Ace / **No** | Graceful, confident model student with a razor-sharp competitive edge; poised, assured, hates losing, pushes past limits. | `わたし` (*watashi*); cool feminine elegance (`"～わね"`, `"ふふっ"`), fiercely self-assured. | Calls Trainer `Trainer` / `Instructor` (`教官` in flashbacks); rivals `Lucky Lilac`, `Blast Onepiece`, `Gran Alegria`. |
| `1130` | **Lucky Lilac** | `04`, `50` | Spunky Kansai-Dialect Lady / **No** | Elegant on the surface but fiery, theatrical, and sharp-tongued in Kansai-ben (`うち`, `～やんか`, `～やで`, manzai-duo banter). | **`うち`** (*uchi*); warm Kansai contractions/cadence matching Global's `Tamamo Cross` style. | `Trainer`; admires `Orfevre`, rivals `Almond Eye`, `Loves Only You`. |
| `1131` | **Gran Alegria** | `04`, `11`, `50` | Free-Spirited Mile Prodigy / **No** | Cheerful, hyper-instinctive, upbeat genius who marches to her own rhythm (`"Oha-mile!"`, `"My-rules"`, watches Diet broadcasts to relax). | `アタシ` (*atashi*); breezy, punny (`"マイルール"`), bright `♪`. | `Trainer`; close with `Loves Only You`, `Chrono Genesis`, `Curren Bouquetd'or`. |
| `1132` | **Loves Only You** (Global `08`: 1 line) | `04`, `11`, `50` | Affectionate Livestreams / Love Idol / **No** | Bubbly, ultra-affectionate net-idol streamer (`"Love me♡ Love you♡"`), loves spreading love to fans & Trainer; secretly a fighting-game fiend. | `私` (*watashi*); heavy `♡` and `♪`, streamer banter (`"コメント"`, `"動画"`). | `Trainer`; close with `Gran Alegria`, `Marche Lorraine`, `Lucky Lilac`. |
| `1133` | **Chrono Genesis** | `04`, `11`, `50` | Shy Racing-History Chronicler / **No** | Quiet, modest, camera-toting PR committee nerd; timid (`"あ……"`, `"一応……"`) until triggered by racing history, turning passionate. | `私` (*watashi*); hesitant stammers, humble disclaimers, poetic about racing history. | `Trainer`; peers with `Almond Eye`, `Buena Vista`, `Curren Bouquetd'or`. |
| `1134` | **Curren Bouquetd'or** | `04`, `50` | Gentle Florist Peacemaker / **No** | Soft-spoken, nurturing, self-effacing flower lover; gentle, poetic floral imagery, puts others before herself. | `私` (*watashi*); calm `……` cadence, `"ふふ"`, botanical metaphors. | `Trainer`; close with `Gran Alegria`, `Loves Only You`, `Chrono Genesis`. |
| `1135` | **Stay Gold** | `04`, `11`, `50` | Restless Wanderer Legend / **No** | Breezy, tough, travel-loving, sharp-edged veteran; laid-back slang (`"あ～"`, `"もんさ"`, `"～だな"`) hiding fierce unyielding grit. | `私` (*watashi*) with rough, masculine-leaning casual endings; cynical warmth. | `Trainer`; mentors/interacts with `Mejiro McQueen`, `Gold Ship`, `Orfevre`, `Dream Journey`. |
| `1136` | **Red Desire** (Global `08`: 1 line) | `04`, `50` | Dramatic "Saint" Chuunibyou / **No** | Theatrical, earnest, chivalrous-fantasy-style `"Saint Red Desire"` (`"mana"`, `"trials"`, `"evil"`); polite yet dramatic. | `私` (*watashi*); dramatic religious/fantasy phrasing (`"聖女"`, `"天よ、地よ"`, `"試練"`). | `Trainer`; fierce rival to `Vodka`, `Buena Vista`, `Admire Groove`. |
| `1137` | **Kiseki** | `04`, `11`, `50` | Shonen-Manga Hotblood Protagonist / **No** | Passionate, loud, dramatic, views her life as a serialized shonen manga (`"物語"`, `"打ち切り"`, `"必殺"`), wildly expressive. | `あたし` (*atashi*); manga/anime battle tropes, `"Ura-ura-uraaa!"` battle cries. | `Trainer`; peers with `Satono Crown`, `Satono Diamond`. |
| `1138` | **Forever Young** (Global `08`: 1 line) | `10` (cameo) | Innovator / Startup-Savvy Gyaru / **Yes (Gyaru)** | Confident, cutting-edge, boundary-breaking dirt star; modern gyaru + tech/business slang (`"シナジー"`, `"サブスク"`, `"～じゃん？"`, `♡`/`♪`). | **`アタシ`** (*atashi*); calls self `"Yan-ko"` (`ヤン子`), `"Hi, everyone!"`; **retains honorifics per Rule 6**. | `Trainer` / `Direct`; Global `08` line: `"I'm gonna rewrite the rules myself!"`. |
| `1139` | **Casino Drive** (Global `08`: 10 lines) | (None in 6 cats) | Cool High-Stakes Showrunner / **No** | Stylish, poised, worldly American-scene guide; confident gambling/poker metaphors (`"buy-in chip"`, `"high-stakes gamble"`). | Refined, smooth, encouraging mentor tone (established across 10 Global `08` lines). | Addresses `Director` / `Trainer` (`you and I`). |
| `1140` | **Marche Lorraine** (Global `08`: 1 line) | `04`, `10` (cameo) | Soft-Spoken Hat-Wearing Artist / **No** | Gentle, sweet, introspective; sketches cool outfits, loves pancakes (`♪`), close bestie with Loves Only You (`"Maru-chan"` / `"Love-chan"`). | `わたし` (*watashi*); warm, slightly shy (`"う、うん……"`), affectionate. | `Trainer`; calls `Loves Only You` `Love` (or `Love-chan` in JP). |
| `1141` | **Epiphaneia** | `04`, `50` | Destiny-Driven Passionate Romantic / **No** | Bold, fearless, dramatic believer in fate (`"愛されてる"`, `"運命"`); commanding, poetic, bursts straight into action. | **`アタシ`** (*atashi*); confident `"キミ"` (*kimi*) / `"問題ない！"`, dramatic declarations. | Calls Trainer `"You"` (`キミ`); close with `Cesario`, `Win Variation`, `Symboli Kris S`. |
| `1142` | **Logotype** | `10` (cameo) | Down-to-Earth Craftsman Daughter / **No** | Earnest, humble, slightly dry/deadpan hardworking miler; grounded family-shop sensibility (`"お父さん"`, `"自分"`), unpretentious. | `自分` (*jibun* = `"myself"`); relaxed, modest (`"まぁ"`, `"うーん"`). | `Trainer`; respects `Epiphaneia` (`Epi`). |
| `1143` | **Victoire Pisa** | `04`, `50` | Graceful World-Stage Lady / **No** | Poised, polite, refined, cosmopolitan competitor; gentle `"まあ！"` (*Oh, my!*) and `"ふふ"` (*Hehe*) warmth, occasional `♪`. | `私` (*watashi*); courteous `です/ます` with quiet competitive pride. | `Trainer`; peers with `Rose Kingdom` (`Rose`), `Rulership` (`Ruler`). |
| `1144` | **Rose Kingdom** | `04`, `50` | Imperious Rose-House Sovereign / **No** | Regal, haughty, commanding aristocratic heir (`"薔薇の王国"`, `"許す"`, `"汝"`); crisp, exacting training standards yet slightly aloof. | `私` (*watashi*); formal commands (`"掲げよう"`, `"一任する"`), addresses inferiors as `"汝"` / `"君"`. | Calls Trainer `"You"` (`君` / `汝`); rivals `Rulership`, `Victoire Pisa`, `Eishin Flash`. |
| `1145` | **Rulership** | `04`, `50` | Swaggering-Yet-Flustered Prodigy / **No** | Cool, arrogant, `"オレ"`-speaking prodigy (`dominare`) who hilariously panics when embarrassed (`"……帰る"`, `"最悪だ！"`). | **`オレ`** (*ore*); casual-cocky bravado that cracks into comedic fluster. | Calls Trainer `"You"` (`君`), `Air Groove` `Air Groove`; mother/senior `Air Groove`. |
| `1146` | **Efforia** | `10`, `50` (cameo) | Stoic, Duty-Bound Perfectionist / **No** | Ultra-disciplined, polite, intense (`"勝利のために尽くす"`); formal military/noble duty mindset with unintentional comedic literalness. | `私` (*watashi*); formal `です/ます` (`"承知しました"`). | `Trainer`; looks up to `Epiphaneia`. |
| `1148` | **Titleholder** | `04`, `10` (cameo) | Gruff, Nature-Forged Martial Artist / **No** | Stoic, laconic, ex-MMA/wilderness-training powerhouse; blunt, grounded, deeply respectful of genuine growth. | Clipped, unadorned sentences; nature & combat training imagery. | `Trainer`; close rival/mentor figure to `Daring Tact` (`Tact`). |
| `1149` | **Phalaenopsis** | `04`, `50` | Classic Martial-Arts Lady / **No** | Composed, strict, traditional budo/martial-arts practitioner; speaks in stately, archaic-tinted discipline (`"そなた"`, `"肝要だ"`). | `私` (*watashi*); formal, stern wisdom (`"己の心を御し"`). | Addresses Trainer as `"you"` (`そなた`); interacts with `Seiun Sky`, `Special Week`, `Tsurumaru Tsuyoshi`. |
| `1153` | **Win Marilyn** | `50` (cameo) | Silver-Screen Diva / Sukeban Switch / **No** | Normally poised, glamorous actress (`"Silver Screen Star"`, `"ふふ"`, `"～かしら"`); flips into fierce *sukeban* (delinquent) grit during races (`アタイ`). | `私` (normal) / `アタイ` (race-mode); theatrical cinema metaphors (`"Chapter Two"`). | `Trainer`; fierce contemporary rival to `Daring Tact` (`Tact`). |
| `2005` | **Venus Paques** (Global `08`: 1 line) | (None in 6 cats) | Proud French Prodigy / **No** | Brilliant, undefeated French ace with sloppy private habits; proud, regal, peppers dialogue with French (`"D'accord!"`). | Elegant, proud; Global `08` line: `"My victory shall serve as a beacon of courage."` | Rival/disciple to `Montjeu` (`Master`). |
| `2006` | **Rigantona** (Global `08`: 1 line) | (None in 6 cats) | Majestic "World's Strongest" Legend / **No** | Imposing, regal icon (King Halo's sire motif) who gets tongue-tied when excited; formal, grand cadence. | Dignified; Global `08` line: `"Let us engage in a contest that makes the heart leap."` | Connected to `King Halo`. |
| `2007` | **Sonon Elfie** (Global `08`: 13 lines) | (None in 6 cats) | Hyper-Energetic Athlete Umatuber / **No** | Boundlessly enthusiastic U.A.F. host & fitness influencer; loud, motivational, punchy sports-hype energy. | `"My glistening sweat connects the world!"`, `"witness the gushing sweat and passion!"`. | Calls `Ryoka Tsurugi` `Ryoka`. |
| `2008` | **ST-2** (Global `08`: 4 lines as `ST-2 (Sati)`) | (None in 6 cats) | Full-Dive Mecha Proxy / **No** | Clinical, concise, objective robotic interface piloted by Sugar Lights (`"Consciousness transfer complete."`). | System/diagnostic phrasing (`"I am now in control of ST-2."`), *Pant, pant...* | Controlled by `Sugar Lights`. |
| `9043` | **Mei Satake** (Global `08`: 9 lines) | (None in 6 cats) | Romantic Global-Stage Producer / **No** | Warm, passionate, visionary Project L'Arc manager; eloquent, inspiring, calm confidence (`"I've always been a romantic at heart."`). | Global `08` established voice: `"Unleash the desire burning within you."` | `Trainer`; close friend to `Director Akikawa`. |
| `9044` | **Ryoka Tsurugi** (Global `08`: 8 lines as `Tsurugi Ryoka`) | (None in 6 cats) | Authoritative U.A.F. Event Producer / **No** | Visionary, poised, formal event director; commanding announcements (`"I hereby make this declaration."`). | Crisp, ceremonial, motivational rhetoric (`"dawn of a new form of entertainment"`). | Works with `Sonon Elfie`. |
| `9045` | **Sugar Lights** (Global `08`: 4 lines) | (None in 6 cats) | Exhausted Genius Robotics Scientist / **No** | Analytical, polite, earnest wheelchair-using inventor of ST-2; quiet passion hiding deep longing for the track. | Global `08` established voice: `"I intend to fulfill a deeply personal dream."` | `Trainer`; pilots `ST-2`. |
| `9046` | **St Lite** | `50` (cameo) | Archaic Noble First Triple Crown / **No** | Regal, wise, British-nobility-raised pioneer legend; stately, archaic elegance (`"卿"` = `"Sir/Milord"` or `"ye"`), teasing warmth. | `わたくし` / `私`; archaic formal (`"ですわね"`, `"しかと聞き届けました"`, `"卿"`). | Addresses Trainer/students as `"my friend"` / `"ye"` / `"noble traveler"`. |
| `9047` | **Speed Symboli** (Global `08`: 2 lines) | (None in 6 cats) | Visionary Overseas Trailblazer / **No** | Dignified, sweeping, inspiring elder Symboli stateswoman; grand, philosophical, forward-looking. | Global `08` established voice: `"And so, I looked toward the future."` | Symboli senior to `Symboli Rudolf`. |
| `9048` | **Haiseiko** (Global `08`: 2 lines) | (None in 6 cats) | Humble National Idol "Monster" / **No** | Sincere, innocent, down-to-earth yet iconic pioneer; calm, reflective, deeply loved by the public. | Global `08` established voice: `"The day all of Japan became captivated by racing..."` | Peers with `St Lite`, `Speed Symboli`. |
| `9050` | **Kiyoko Hoshina** (Global `08`: 2 lines) | (None in 6 cats) | Serene Onsen Proprietress / **No** | Warm, maternal, soothing Yukoma Inn proprietress (former trainer); unhurried, deeply caring about health & rest. | Global `08` established voice: `"Heh... Take all the time you need to rest."` | Mentors `Yunohana Bloom`. |
| `9051` | **Yunohana Bloom** (Global `08`: 4 lines) | (None in 6 cats) | Cozy Onsen Apprentice / **No** | Cheerful, relaxed, polite hot-spring attendant (`♪`, `"My, are you heading to the bath already?"`); playful chant energy. | Global `08` established voice: warm, hospitable, `♪`. | Apprenticed to `Kiyoko Hoshina`. |
| `9052` | **Azuma** | (None in 6 cats) | Enigmatic Ancient Shrine Maiden / **No** | Wise, serene, ageless shrine maiden presiding over the 12-year festival (`"Lady Azuma"`); formal, poetic, deeply knowledgeable about Umamusume history. | Archaic/ceremonial shrine-maiden cadence; calls Trainer **`Trainer-sama`** in JP → adapt naturally to formal `"Trainer"` or `"honored Trainer"` (non-gyaru). | Revered as `"Lady Azuma"` (`吾妻様`). |

---

### Section C — Master Inter-Character Nickname Matrix ("Who Calls Who What")
> Use these exact English renderings whenever an Umamusume addresses or refers to another character by a nickname, shortened name, or special title. Non-gyaru speakers drop Japanese honorific suffixes (`-chan`, `-san`, `-senpai`) per Rule 6, while **Gyaru Roster speakers retain them**.

#### Table 3C.1 — Global-Verified Inter-Character Nicknames (`[GlobalContentFolder]`)
| Target ID | Target Character | JP Source Term | Canonical Global EN Rendering | Used By (Primary Speakers Observed in Global) | Context / Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `1001` | **Special Week** | スペ / スペちゃん | **`Spe`** | `Silence Suzuka`, `Seiun Sky`, `El Condor Pasa`, `Grass Wonder`, `Maruzensky`, `Tsurumaru Tsuyoshi` | Universal short name in Global (705×). |
| `1002` | **Silence Suzuka** | スズカ / スズカさん | **`Suzuka`** | `Special Week`, `Air Groove`, `Taiki Shuttle`, `El Condor Pasa`, `Matikanefukukitaru`, `Smart Falcon` | Universal short name (687×). |
| `1003` | **Tokai Teio** | テイオー | **`Teio`** | `Nice Nature`, `Twin Turbo`, `Kitasan Black`, `Symboli Rudolf`, `Yamanin Zephyr`, self | Universal short name (827×). |
| `1004` | **Maruzensky** | マルゼン / マルゼンスキー | **`Maruzen`** | `Sakura Chiyono O` (169×), `Special Week`, `Mr. C.B.`, `Grass Wonder`, `Yaeno Muteki` | Standard short name (305×). |
| `1005` | **Fuji Kiseki** | フジ / フジキセキ | **`Fuji`** | `Hishi Amazon`, `Mayano Top Gun`, `Zenno Rob Roy`, `Curren Chan`, self | Standard short name (277×). |
| `1006` | **Oguri Cap** | オグリ | **`Oguri`** | `Tamamo Cross` (165×), `Bamboo Memory`, `Yaeno Muteki`, `Inari One`, `Super Creek`, `Mejiro Ryan` | Universal short name (1,018×). |
| `1007` | **Gold Ship** | ゴルシ | **`Golshi`** | `Tosen Jordan`, `Nakayama Festa`, `Kitasan Black`, `Eishin Flash`, `Satono Diamond`, self | Standard nickname (248×). |
| `1009` | **Daiwa Scarlet** | スカーレット / ダスカ | **`Scarlet`** | `Vodka` (115×), `Aston Machan`, `Air Groove`, `Fine Motion`, `Tokai Teio` | Note: Global uses `Scarlet` (not *Dasca*). |
| `1010` | **Taiki Shuttle** | タイキ | **`Taiki`** | `Seeking the Pearl` (102×), `Silence Suzuka`, `Matikanefukukitaru`, `Hishi Akebono`, `Mejiro Dober` | Standard short name (357×). |
| `1011` | **Grass Wonder** | グラス | **`Grass`** | `El Condor Pasa` (151×), `Special Week`, `Seiun Sky`, `Maruzensky`, `King Halo` | Standard short name (515×). |
| `1012` | **Hishi Amazon** | ヒシアマ | **`Hishiama`** | `Fuji Kiseki`, `Shinko Windy`, `Mayano Top Gun`, `Yukino Bijin`, `Biko Pegasus`, self | Universal short name (206×). |
| `1013` | **Mejiro McQueen** | マックイーン / 鉄の胃袋マックイーン | **`McQueen`** / **`Irongut McQueen`** | `Mejiro Ryan`, `Satono Diamond`, `Tokai Teio`, `Mejiro Palmer`, `Gold Ship` (`Irongut McQueen` gag) | Standard `McQueen` (825×). |
| `1014` | **El Condor Pasa** | エル / パサー | **`El`** / **`Pasa`** | `El`: `Grass Wonder`, `Special Week`, `Nakayama Festa` (624×); `Pasa`: `Reporter A`, `King Halo`, `Montjeu` (121×) | `El` among close friends; `Pasa` in press/formal refs. |
| `1015` | **T.M. Opera O** | オペラオー / 覇王 / オペちゃん | **`Opera O`** / **`Overlord`** / **`Oppy`** | `Opera O`: `Meisho Doto`, `Narita Top Road`; `Overlord`: self, `Meisho Doto`; **`Oppy`**: `Haru Urara` | Always keep `Haru Urara` calling her **`Oppy`**. |
| `1016` | **Narita Brian** | ブライアン | **`Brian`** | `Biwa Hayahide` (124×), `Hishi Amazon`, `Symboli Rudolf`, `Mayano Top Gun`, `Air Groove` | Standard short name (763×). |
| `1017` | **Symboli Rudolf** | 会長 / 皇帝 / ルドルフ | **`Prez`** / **`Emperor`** / **`Rudolf`** | **`Prez`**: `Tokai Teio` (261×); **`Emperor`**: `Sirius Symboli`, `Yamanin Zephyr`, self; **`Rudolf`**: `Mr. C.B.`, `Air Groove`, `Maruzensky` | `Teio` consistently calls her **`Prez`**. |
| `1018` | **Air Groove** | グルーヴ / 女帝 | **`Groove`** / **`Empress`** | `Groove`: `Mejiro Dober` (123×), `Symboli Rudolf` (84×), `Fine Motion`, `Silence Suzuka`; `Empress`: `Mejiro Dober`, `Narita Brian`, self | Standard `Groove` (562×). |
| `1019` | **Agnes Digital** | デジたん | **`Digitan`** | `Agnes Digital` (self, 30×), spectators | Retain **`Digitan`** as her signature nickname. |
| `1020` | **Seiun Sky** | セイ / セイちゃん / スカイ | **`Sei`** / **`Sky`** | **`Sei`**: `Special Week` (108×), `Grass Wonder` (32×), `El Condor Pasa`; **`Sky`**: `King Halo`, `Nishino Flower` | `Spe`/`Grass`/`El` use **`Sei`**; `King Halo` uses **`Sky`**. |
| `1021` | **Tamamo Cross** | タマ | **`Tama`** | `Oguri Cap` (139×), `Inari One` (37×), family | Standard short name (218×). |
| `1022` | **Fine Motion** | ファイン | **`Fine`** | `Air Shakur` (30×), `Narita Brian`, `Daiwa Scarlet`, `Air Groove`, `Narita Taishin` | Standard short name (459×). |
| `1023` | **Biwa Hayahide** | ハヤヒデ | **`Hayahide`** | `Winning Ticket` (117×), `Narita Taishin` (59×), `Tokai Teio` | Standard short name (328×). |
| `1024` | **Mayano Top Gun** | マヤ / マヤちゃん | **`Maya`** | `Hishi Akebono`, `Yukino Bijin`, `Sakura Laurel`, `Maruzensky`, self | Standard short name (86×). |
| `1025` | **Manhattan Cafe** | カフェ | **`Cafe`** | `Agnes Tachyon` (91×), `Yukino Bijin`, `Jungle Pocket`, `Meisho Doto`, `Air Shakur` | Standard short name (217×). |
| `1027` | **Mejiro Ryan** | ライアン | **`Ryan`** | `Mejiro Bright` (114×), `Ines Fujin` (105×), `Mejiro McQueen` (102×), `Mejiro Dober`, `Mejiro Palmer` | Standard short name (648×). |
| `1028` | **Hishi Akebono** | ボノ | **`Bono`** | `Biko Pegasus` (65×), `Mayano Top Gun` (15×), fans, self | Standard nickname (125×). |
| `1031` | **Ines Fujin** | アイネス | **`Ines`** | `Mejiro Ryan` (85×), `Daitaku Helios`, `Mejiro Palmer`, coworkers | Standard short name (251×). |
| `1032` | **Agnes Tachyon** | タキオン | **`Tachyon`** | `Manhattan Cafe` (49×), `Agnes Digital`, `Smart Falcon`, `Daiwa Scarlet` | Standard short name (254×). |
| `1033` | **Admire Vega** | アヤベ / アヤベさん | **`Ayabe`** | `Meisho Doto` (80×), `Narita Top Road` (78×), `T.M. Opera O` (77×), `Curren Chan` (32×), `Haru Urara` | Universal nickname (364×). |
| `1034` | **Inari One** | イナリ | **`Inari`** | `Tamamo Cross`, `Oguri Cap`, `Super Creek`, `Chief`, self | Standard short name (362×). |
| `1035` | **Winning Ticket** | チケゾー / チケット | **`Ticket`** | `Biwa Hayahide` (141×), `Narita Taishin` (59×), `Matikanetannhauser` | Note: Global uses `Ticket` (not *Tickezo*). |
| `1036` | **Air Shakur** | シャカール | **`Shakur`** | `Fine Motion` (96×), `Meisho Doto` (35×), `Agnes Tachyon`, `Agnes Digital` | Standard short name (257×). |
| `1037` | **Eishin Flash** | フラッシュ | **`Flash`** | `Smart Falcon`, `Gold Ship`, `Tosen Jordan`, `Mihono Bourbon`, parents | Standard short name (172×). |
| `1038` | **Curren Chan** | カレン | **`Curren`** | `Yukino Bijin`, `Gold City`, `Fine Motion`, `Admire Vega`, self | Standard short name (291×). |
| `1039` | **Kawakami Princess** | カワカミ | **`Kawakami`** | `King Halo`, `Sweep Tosho`, `Fine Motion`, `Daiwa Scarlet`, `Seeking the Pearl` | Standard short name (243×). |
| `1040` | **Gold City** | シチー | **`City`** | `Yukino Bijin` (101×), `Tosen Jordan` (47×), `Tamamo Cross`, `Curren Chan`, manager | Standard short name (429×). |
| `1041` | **Sakura Bakushin O** | バクシンオー / バクちゃん | **`Bakushin`** / **`Bakushin O`** | `Kitasan Black`, `Nishino Flower`, `Curren Chan`, `Yamanin Zephyr`, self | See `3C.2` for Sakura Laurel's `Baku`. |
| `1042` | **Seeking the Pearl** | パール | **`Pearl`** | `Taiki Shuttle`, `Mejiro Dober`, `El Condor Pasa`, `Kawakami Princess`, `King Halo` | Standard short name (182×). |
| `1043` | **Shinko Windy** | ウインディ | **`Windy`** | `Biko Pegasus` (50×), `Meisho Doto`, `Smart Falcon`, `Mejiro Palmer`, self | Standard short name (321×). |
| `1044` | **Sweep Tosho** | スイープ | **`Sweep`** | `Zenno Rob Roy` (43×), `Kitasan Black`, `Kawakami Princess`, `Daiwa Scarlet` | Standard short name (222×). |
| `1045` | **Super Creek** | クリーク | **`Creek`** | `Tamamo Cross` (82×), `Inari One` (51×), `Oguri Cap` (42×), `Mejiro Ardan`, `Nishino Flower` | Standard short name (340×). |
| `1046` | **Smart Falcon** | ファル子 / ファルコン | **`Falco`** | `Hokko Tarumae` (59×), `Wonder Acute` (58×), `Copano Rickey`, `Agnes Digital`, self | Standard nickname (317×). |
| `1047` | **Zenno Rob Roy** | ロブロイ | **`Rob Roy`** | `Sweep Tosho`, `Symboli Kris S`, `Rice Shower`, `Taiki Shuttle`, self | Standard short name (309×). |
| `1048` | **Tosen Jordan** | ジョーダン | **`Jordan`** | `Gold Ship`, `Daitaku Helios`, `Gold City`, `Eishin Flash`, `Nakayama Festa` | Standard short name (251×). |
| `1049` | **Nakayama Festa** | フェスタ | **`Festa`** | `Nakayama's Old Homeroom Teacher`, `Nakayama's Mentor`, reporters | `Sirius Symboli` calls her `Nakayama`. |
| `1050` | **Narita Taishin** | タイシン | **`Taishin`** | `Winning Ticket` (169×), `Biwa Hayahide` (113×), `Super Creek` | Standard short name (420×). |
| `1051` | **Nishino Flower** | フラワー | **`Flower`** | `Sakura Bakushin O` (38×), `Mihono Bourbon`, `Seiun Sky`, `Yamanin Zephyr`, `Mayano Top Gun` | Standard short name (259×). |
| `1052` | **Haru Urara** | ウララ | **`Urara`** | `Rice Shower` (60×), `Special Week`, `Matikanefukukitaru`, `King Halo`, self | Standard short name (305×). |
| `1053` | **Bamboo Memory** | バンブー | **`Bamboo`** | `Yaeno Muteki` (44×), `Sakura Chiyono O`, `Mejiro Ardan`, `Oguri Cap`, `Gold City` | Standard short name (232×). |
| `1054` | **Biko Pegasus** | ビコー | **`Biko`** | `Hishi Akebono` (91×), `Shinko Windy` (26×), `Curren Chan`, `Ines Fujin`, `Nishino Flower` | Standard short name (210×). |
| `1057` | **Mr. C.B.** | シービー | **`C.B.`** | `Katsuragi Ace`, `Symboli Rudolf`, peers | Standard short name. |
| `1058` | **Meisho Doto** | ドトウ | **`Doto`** | `T.M. Opera O` (181×), `Agnes Digital` (81×), `Matikanefukukitaru`, `Admire Vega`, `Air Shakur` | Standard short name (548×). |
| `1059` | **Mejiro Dober** | ドーベル | **`Dober`** | `Mejiro Bright` (95×), `Air Groove` (68×), `Mejiro Ryan`, `Seeking the Pearl`, `Taiki Shuttle` | Standard short name (449×). |
| `1060` | **Nice Nature** | ネイチャ | **`Nature`** | `Twin Turbo` (66×), `Matikanetannhauser`, `Tokai Teio`, `Marvelous Sunday`, `Daitaku Helios` | Standard short name (334×). |
| `1061` | **King Halo** | キング | **`King`** | `Kawakami Princess` (83×), `Seiun Sky` (81×), `Agnes Digital`, `Special Week`, `Haru Urara` | See `3C.2` for Pandora's `Kuuchan-senpai`. |
| `1062` | **Matikanetannhauser** | マチタン / タンタン | **`Machitan`** / **`Tannhauser`** / **`Tan-tan`** | **`Machitan`**: `Twin Turbo` (26×), self; **`Tannhauser`**: `Ikuno Dictus`, `Nice Nature`; **`Tan-tan`**: `Machitan & Turbo` | Both `Machitan` (57×) and `Tannhauser` appear in Global. |
| `1063` | **Ikuno Dictus** | イクノ | **`Ikuno`** | `Twin Turbo`, `Nice Nature`, `Matikanetannhauser`, `Mejiro McQueen`, `Daitaku Helios`, `Curren Chan` | Standard short name (122×). |
| `1064` | **Mejiro Palmer** | パーマー / パーマーちん | **`Palmer`** / **`Palmster`** | **`Palmer`**: `Mejiro Ryan`, `Tosen Jordan`, `Daitaku Helios`; **`Palmster`**: **`Daitaku Helios`** (113×) | Keep `Helios`'s signature **`Palmster`** (or `Palmer-chan` when retaining gyaru honorifics per Rule 6). |
| `1065` | **Daitaku Helios** | ヘリオス | **`Helios`** | `Mejiro Palmer` (119×), `K.S.Miracle`, `Bamboo Memory`, `Tosen Jordan`, `Daiichi Ruby` | Standard short name (376×). |
| `1066` | **Twin Turbo** | ターボ | **`Turbo`** | `Nice Nature` (68×), `Ikuno Dictus` (43×), `Matikanetannhauser`, `Inari One`, `Daitaku Helios`, self | Standard short name (415×). |
| `1067` | **Satono Diamond** | ダイヤ / ダイヤちゃん | **`Dia`** | `Kitasan Black` (227×), `Tokai Teio`, `Copano Rickey`, father | `Kitasan Black` consistently calls her **`Dia`**. |
| `1068` | **Kitasan Black** | キタ / キタちゃん | **`Kita`** | `Satono Diamond` (229×), `Tokai Teio` (37×), `Copano Rickey`, `Mejiro McQueen` | `Satono Diamond` consistently calls her **`Kita`**. |
| `1069` | **Sakura Chiyono O** | チヨ / チヨちゃん | **`Chiyo`** | `Maruzensky` (90×), parents, `Winning Ticket`, `Oguri Cap` | `Maruzensky` calls her **`Chiyo`**. |
| `1071` | **Mejiro Ardan** | アルダン | **`Ardan`** | `Yaeno Muteki` (88×), `Sakura Chiyono O` (81×), `Bamboo Memory`, `Mejiro Palmer`, `Nanny` | Standard short name (376×). |
| `1072` | **Yaeno Muteki** | ヤエノ | **`Yaeno`** | `Sakura Chiyono O` (93×), `Bamboo Memory` (80×), `Mejiro Ardan` (62×), grandfather, `Oguri Cap` | Standard short name (370×). |
| `1073` | **Tsurumaru Tsuyoshi** | ツヨシ / ツルちゃん | **`Tsuyoshi`** | `Symboli Rudolf` (`Tsuyoshi`), self; see `3C.2` for `Tsuru` (`ツルちゃん`) | `Spe`/`Teio`/`Bright`/`Sky` use `ツルちゃん` in JP → `Tsuru`. |
| `1074` | **Mejiro Bright** | ブライト | **`Bright`** | `Mejiro Dober` (124×), `Mejiro Ryan` (85×), `Mejiro McQueen` (38×), `Matikanefukukitaru`, `Silence Suzuka` | Standard short name (448×). |
| `1076` | **Sakura Laurel** | ローレル | **`Laurel`** | `Air Groove`, `Daiwa Scarlet`, `Sakura Chiyono O`, `Mayano Top Gun`, `Zenno Rob Roy` | Standard short name (35×). |
| `1077` | **Narita Top Road** | トップロード / トプロ | **`Top Road`** | `Admire Vega` (17×), `T.M. Opera O` (13×), `Meisho Doto`, `Air Shakur` | Global consistently renders `Top Road` (74×). |
| `1078` | **Yamanin Zephyr** | ゼファー | **`Zephyr`** | `Nishino Flower` (56×), `Tokai Teio`, `Twin Turbo`, `K.S.Miracle`, `Sakura Bakushin O` | Standard short name (169×). |
| `1083` | **Symboli Kris S** | クリスエス | **`Kris S`** | `Zenno Rob Roy` (67×), `Symboli Rudolf`, `Satono Crown` | Standard short name (122×). |
| `1084` | **Tanino Gimlet** | ギムレット / ギム先輩 | **`Gimlet`** | `Zenno Rob Roy`, `Symboli Kris S`, `Daiwa Scarlet`, `Vodka` (drops `-senpai`) | Standard short name. |
| `1085` | **Daiichi Ruby** | ルビー | **`Ruby`** | `K.S.Miracle` (39×), `Daitaku Helios` (24×), `Mejiro Palmer` (19×), `Yamanin Zephyr` | Standard short name (128×). |
| `1086` | **Mejiro Ramonu** | ラモーヌ / ラモーヌ様 | **`Ramonu`** | `Mejiro Dober` (22×), `Mejiro Ardan` (12×), `Symboli Rudolf`, fans | `Ardan` & `Ramonu` call their caretaker **`Nanny`** (`ばあや`). |
| `1087` | **Aston Machan** | マーチャン | **`Machan`** | `Daiwa Scarlet`, `Vodka`, `Hishi Amazon`, self (216×) | Standard nickname (336×). |
| `1088` | **Satono Crown** | クラウン / クラちゃん | **`Crown`** | `Tokai Teio`, `Mihono Bourbon`, `Symboli Rudolf`, `Fuji Kiseki`, `Satono Diamond` | In JP `Dia` & `Kita` call her `クラちゃん` (`Crown` / `Cro-chan` in JP → `Crown` per Global parity). |
| `1093` | **K.S.Miracle** | ミラクル / ケイちゃん | **`Miracle`** / **`Kei`** | **`Miracle`**: `Daitaku Helios`, `Daiichi Ruby`, `Mejiro Palmer`, `Yamanin Zephyr`; **`Kei`**: mother, nurse, `Calstone Light O` (to distinguish from `Hishi Miracle`) | Global uses `Miracle`; use **`Kei`** when JP specifically uses `ケイちゃん` to disambiguate the two Miracles. |
| `1094` | **Jungle Pocket** | ポッケ / ポッケちゃん | **`Pokke`** | `Agnes Tachyon`, `Manhattan Cafe`, `Fuji Kiseki`, `Dantsu Flame` (JP `ポッケちゃん` → `Pokke`) | Established Global nickname (`Pokke`, 16×). |
| `1098` | **Copano Rickey** | リッキー | **`Rickey`** | `Hokko Tarumae` (89×), `Wonder Acute` (48×), `Smart Falcon` (28×), self | Standard short name (272×). |
| `1099` | **Hokko Tarumae** | タルマエ | **`Tarumae`** | `Copano Rickey` (171×), `Wonder Acute` (56×), `Smart Falcon` (47×), self | Standard short name (442×). |
| `1100` | **Wonder Acute** | アキュート | **`Acute`** | `Copano Rickey` (78×), `Hokko Tarumae` (72×), `Smart Falcon` (28×), `T.M. Opera O` | Standard short name (262×). |
| `1104` | **Katsuragi Ace** | エース / エスっち | **`Ace`** / **`Esucchi`** | **`Ace`**: `Mr. C.B.` (49×), peers; **`Esucchi`**: childhood friend (`赤リボンのウマ娘`, 36× in JP) | Keep **`Ace`** generally; render **`Esucchi`** when spoken by her childhood friend. |
| `2001` | **Happy Meek** | ミーク | **`Meek`** | `Trainer Kiryuin` (117×), `Godolphin Barb` | Standard short name (135×). |
| `2002` | **Bitter Glasse** | グラッセ | **`Glasse`** | `Riko Kashimoto` (36×), `Byerley Turk`, `Little Cocon` | Standard short name (43×). |
| `2003` | **Little Cocon** | ココン | **`Cocon`** | `Riko Kashimoto` (34×), `Bitter Glasse` (13×), `Darley Arabian` | Standard short name (57×). |

#### Table 3C.2 — Unreleased JP & Cross-Referenced Inter-Character Nicknames (`[JPContentFolder]` + Online Lore)
| Target ID | Target Character | JP Nickname / Form | Canonical EN Rendering | Used By (Speakers Observed in JP / Lore) | Honorific & Context Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `1015` | **T.M. Opera O** | オペ | **`Ope`** | `Admire Vega`, `Jungle Pocket`, `Almond Eye` | Shortened casual ref when `オペ` (not `オペラオー`) is used. |
| `1016` | **Narita Brian** | ブーちゃん | **`Buu`** | `Samson Big` (`JP/09`, 4×) | Childhood pet name used by `Samson Big` (drop `-chan` as non-gyaru). |
| `1018` | **Air Groove** | グル姉 / エアグルーヴサン | **`Sis Groove`** (or `Big Sis Groove`) / `Air Groove` | **`グル姉`**: `Duramente` (71×); **`エアグルーヴサン`**: `Rulership` | `Duramente` uses `Sis Groove`; `Rulership`'s odd katakana `-サン` drops honorific to `Air Groove` (or `Ms. Air Groove` if stiff). |
| `1033` | **Admire Vega** | アヤベさん / アヤベっち | **`Ayabe`** | `Curren Chan`, `Narita Top Road`, `Meisho Doto`, `T.M. Opera O` | Matches Global `Ayabe`. |
| `1041` | **Sakura Bakushin O** | バクちゃん | **`Baku`** | `Sakura Laurel` (37×) | Affectionate childhood/peer diminutive used by `Sakura Laurel`. |
| `1055` | **Marvelous Sunday** | マベちゃん | **`Mabe`** | `Sakura Laurel` (43×) | Affectionate diminutive used by `Sakura Laurel`. |
| `1061` | **King Halo** | くーちゃん先輩 / くーちゃん | **`Kuuchan-senpai`** / **`Kuuchan`** | **`Fusaichi Pandora`** (89× `くーちゃんセンパイ`, 3× `くーちゃん`) | **MANDATORY GYARU RETENTION:** Pandora is on the Gyaru Roster, so keep `-senpai` intact! |
| `1073` | **Tsurumaru Tsuyoshi** | ツルちゃん | **`Tsuru`** | `Special Week` (43×), `Tokai Teio` (34×), `Mejiro Bright` (28×), `Seiun Sky` (14×) | Shortened pet name among peers (drop `-chan` for non-gyaru speakers). |
| `1080` | **Transcend** | トラン | **`Tran`** | `Buena Vista` (30×), `Furioso`, `Espoir City`, `Wonder Acute`, `Victoire Pisa` | Note: Transcend herself calls the Trainer **`Tore-chan` / `Trainer-chan`** (`トレちゃん`). |
| `1081` | **Espoir City** | エスポ | **`Espo`** | `Transcend` (41×), `Copano Rickey` (34×), `Smart Falcon` (33×), `Furioso` (30×) | Standard dirt-group short name. |
| `1082` | **North Flight** | フーちゃん / フライト | **`Fuu`** (or `Fuu-chan` by sis) / **`Flight`** | **`フーちゃん`**: Elder sister `『お姉ちゃん』` (13×), self (4×); **`フライト`**: `Sakura Bakushin O` (90×), `Yukino Bijin` | Use **`Fuu`** for `フーちゃん` (non-gyaru). |
| `1089` | **Cheval Grand** | シュヴァち / シュヴァル | **`Shuuvachi`** (or **`Chevy`**) / **`Cheval`** | **`シュヴァち`**: **`Vivlos`** (194× — Gyaru, retain `-chi` style as `Shuuvachi`); **`シュヴァル`**: `Verxina` (100×), `Satono Crown`, `Kitasan Black` | Keep **`Shuuvachi`** exclusively for `Vivlos` to capture her gyaru sister teasing. |
| `1090` | **Verxina** | お姉ちゃん / 姉さん | **`Big Sis`** / **`Sis`** | `Vivlos` (`お姉ちゃん`, 387×); `Cheval Grand` (`姉さん`, 144×) | Use natural English sibling terms (`Big Sis` / `Sis` / `Verxina`). |
| `1091` | **Vivlos** | ヴィブ | **`Viv`** | `Sounds of Earth`, classmates, self (7×) | Note: Vivlos calls the Trainer **`Tore-cchi` / `Trainer-cchi`** (`トレっち`). |
| `1092` | **Dantsu Flame** | ダンツ | **`Dantsu`** | `Jungle Pocket` (65×), `Hishi Miracle`, `Believe`, `No Reason` | Standard short name. |
| `1096` | **No Reason** | リーズン / ノーリーズン殿 | **`Reason`** | `Hishi Miracle` (54×), `Furioso`, `Dantsu Flame`, `Yaeno Muteki` | Standard short name. |
| `1097` | **Still in Love** | スティル | **`Still`** | `Admire Groove` (37×), `Neo Universe` (22×), `Zenno Rob Roy`, `No Reason` | Standard short name. |
| `1102` | **Sounds of Earth** | アース | **`Earth`** | `Neo Universe` (30×), `Satono Crown`, fans | Standard short name. |
| `1103` | **Royce and Royce** | ロイス | **`Royce`** | `Nice Nature`, `Winning Ticket`, `Twin Turbo`, `Ikuno Dictus`, self | Standard short name. |
| `1105` | **Neo Universe** | ユニ | **`Uni`** | `Zenno Rob Roy` (156×), `Sounds of Earth`, `Victoire Pisa`, `Hishi Miracle`, `Still in Love`, self | Universal short name (930×). |
| `1106` | **Hishi Miracle** | ミラ子 / クーちゃん | **`Mirako`** / **`Kuu`** | **`ミラ子`**: `No Reason` (75×), `Narita Top Road` (27×), `Dantsu Flame` (20×); **`クーちゃん`**: `Calstone Light O`, `K.S.Miracle` (`JP/09/0047`) | Use **`Mirako`** normally and **`Kuu`** in the `09/0047` choir event where Light O names `K.S.Miracle` `Kei` and `Hishi Miracle` `Kuu`. |
| `1107` | **Tap Dance City** | タップ | **`Tap`** | `Symboli Kris S`, `Hishi Miracle`, `Katsuragi Ace` | Standard short name. |
| `1108` | **Duramente** | ドゥラ | **`Dura`** | `Satono Crown` (83×), `Kitasan Black` (78×), `Air Groove` (54×), `Cheval Grand`, `Admire Groove` | Universal short name (667×). |
| `1109` | **Rhein Kraft** | クラフト / ライン | **`Kraft`** | `Cesario` (222×), `Daring Heart` (188×), `Air Messiah` (96×), `King Halo` (22×) | Team Ascella & Tiara peers call her **`Kraft`**. |
| `1110` | **Cesario** | リオ | **`Rio`** | `Rhein Kraft` (213×), `Air Messiah` (67×), `Daring Heart` (53×), `Transcend` (39×) | Universal nickname among Tiara peers (**`Rio`**, 705×). |
| `1111` | **Air Messiah** | メサイア / メッちゃん | **`Messiah`** / **`Mecchan`** | **`メサイア`**: `Rhein Kraft` (115×), `Cesario` (81×), `Daring Heart` (56×); **`メッちゃん`**: `Vivlos` (13×), family | Keep **`Mecchan`** for `Vivlos` (gyaru) and her family (`Mecchan` / `Messiah`). |
| `1112` | **Daring Heart** | ハート / ハートちゃん | **`Heart`** / **`Heart-chan`** | `Rhein Kraft` (160×), `Daring Tact` (79×), `Air Messiah` (50×), `Cesario` (34×), `Fusaichi Pandora` (`Heart-chan`!) | Drop `-chan` for non-gyaru speakers; keep `Heart-chan` for gyaru `Fusaichi Pandora`. |
| `1113` | **Fusaichi Pandora** | パンドラ | **`Pandora`** | `Rhein Kraft` (79×), `Almond Eye` (38×), `Daring Heart` | Standard short name (367×). |
| `1114` | **Buena Vista** | ブエナ | **`Buena`** | `Red Desire` (96×), `Special Week` (46×), `Transcend` (27×), fans | Universal short name (710×). |
| `1115` | **Orfevre** | オルフェ / オルフェーヴル様 | **`Orphe`** (or **`Orfe`**) / **`Lord Orfevre`** | `Win Variation` (72×), `Lucky Lilac` (57×), `Fenomeno` (40×), retainers (`様`) | Prefer **`Orfe`** (matching `Orfevre` spelling) among peers; `Lady/Lord Orfevre` for retainers. |
| `1116` | **Gentildonna** | ジェンティル | **`Gentil`** | `Verxina` (68×), `Buena Vista` (26×), `Gran Alegria`, `Vivlos` | Standard short name (391×). |
| `1117` | **Win Variation** | シオン | **`Shion`** | `Verxina` (28×), `Cheval Grand` (19×), `Sounds of Earth` (17×), `Satono Crown` | Universal nickname (**`Shion`**, 196×). |
| `1118` | **Admire Groove** | アルヴ / アルヴ先輩 | **`Aruvu`** / **`Aruvu-senpai`** | **`アルヴ`**: `Air Groove` (70×), `Still in Love` (45×), `Duramente` (30×), `Red Desire` (21×), `Rulership` (18×); **`アルヴ先輩`**: **`Fusaichi Pandora`** (9×) | **Canonical rendering: `Aruvu`** (retain `-senpai` as **`Aruvu-senpai`** only when spoken by gyaru `Fusaichi Pandora`; drop `-senpai` for `Duramente` → `Aruvu`). |
| `1119` | **Dream Journey** | ドリジャ / ジャニーさん | **`Journey`** | Fans, `Orfevre`, `Fenomeno` (`ジャニーさん` → `Journey`) | Standard short name `Journey`. |
| `1120` | **Calstone Light O** | カルストン / ライトオさん | **`Light O`** / **`Calstone`** | `Durandal`, `Sakura Bakushin O`, commentators | `Durandal` uses `Light O`. |
| `1121` | **Durandal** | デュラン | **`Duran`** | `Calstone Light O` (69×), `Fine Motion` (55×), `Believe` (39×) | Standard short name (325×). |
| `1124` | **Bubble Gum Fellow** | バブル | **`Bubble`** | `Fuji Kiseki` (23×), `Sakura Laurel` (22×), `Air Groove` (19×), peers | Standard short name (321×). |
| `1127` | **Fenomeno** | メノ | **`Meno`** | `Gold Ship` (19×), `Nakayama Festa` (14×), `Dream Journey` (10×), `Verxina` | Standard nickname (264×). |
| `1128` | **Blast Onepiece** | ブー / ブーちゃん / ブラスト | **`Buu`** / **`Blast`** | **`ブー` / `ブーちゃん`**: Self (`ブー`), `Samson Big` (4×); **`ブラスト`**: `Almond Eye`, `Loves Only You`, `Lucky Lilac` | Self-ref `Buu` (`Samson Big` calls both `Narita Brian` and `Blast Onepiece` `Buu` in `JP/09/0056`). |
| `1129` | **Almond Eye** | アーモンド / アイちゃん / アイ先輩 / アイさん | **`Almond`** / **`Ai`** (`Ai-chan` / `Ai-senpai`) | **`アイちゃん`**: **`Fusaichi Pandora`** (115× — retain `-chan`), `Kiseki` (78× → `Ai`); **`アイ先輩`**: `Gran Alegria` (74× → `Ai`), `Daring Tact` (30× → `Ai`) | Use **`Ai`** (and **`Ai-chan`** for gyaru `Fusaichi Pandora`). |
| `1130` | **Lucky Lilac** | ラッキー / ララ / ララちゃん | **`Lucky`** / **`Lala`** | **`ララちゃん`**: `Kiseki` (16×), `Buena Vista` (9×), fans | Standard **`Lucky`** or affectionate **`Lala`**. |
| `1131` | **Gran Alegria** | グラン / グランちゃん | **`Gran`** | `Chrono Genesis` (125×), `Loves Only You` (99×), `Taiki Shuttle`, `Sweep Tosho` | Standard short name (694×). |
| `1132` | **Loves Only You** | ラヴちゃん / ラヴズちゃん | **`Love`** / **`Loves`** | `Chrono Genesis` (91×), `Gran Alegria` (32×), `Marche Lorraine` (17×), `Lucky Lilac` | Use **`Love`** for `ラヴちゃん` and **`Loves`** for `ラヴズちゃん`. |
| `1133` | **Chrono Genesis** | クロノ / クロノちゃん | **`Chrono`** | `Loves Only You` (91×), `Curren Bouquetd'or` (45×), `Gran Alegria` (42×) | Standard short name (332×). |
| `1134` | **Curren Bouquetd'or** | ブーケ / ブーケちゃん | **`Bouquet`** | `Chrono Genesis` (33×), `Curren Chan` (24×), `Loves Only You` (19×), `Almond Eye` (18×), `Gran Alegria` (18×) | Distinguishes her from `Curren Chan` (`Curren`). |
| `1135` | **Stay Gold** | ステゴ / ステゴ先輩 | **`Stego`** | `Matikanefukukitaru`, `Special Week`, `Silence Suzuka` (`ステゴ先輩` → `Stego`), `Fenomeno` | Universal nickname (204×). |
| `1136` | **Red Desire** | デザ / ディザイアちゃん | **`Desire`** (or **`Deza`**) | `North Flight`, `Satono Crown`, `Beauty Anshinzawa`, `Buena Vista` (`ディザイアちゃん` → `Desire`) | Use **`Deza`** when shortened `デザ` appears, `Desire` for `ディザイアちゃん`. |
| `1138` | **Forever Young** | ヤン子 | **`Yan-ko`** | Self-intro (`"ヤン子こと、フォーエバーヤングでーす♪"`), `Victoire Pisa`, `Loves Only You`, `Buena Vista` | Self-nickname (`Yan-ko`). |
| `1140` | **Marche Lorraine** | マルちゃん | **`Maru`** | `Loves Only You` (16×), `Narita Top Road`, `Dantsu Flame` | Affectionate short name (`Maru`). |
| `1141` | **Epiphaneia** | エピ / エピさん | **`Epi`** | `Cesario` (30×), `Daring Tact` (25×), `Logotype` (24×) | Universal short name (295×). |
| `1142` | **Logotype** | ロゴ / ロゴ先輩 | **`Logo`** | `Epiphaneia` (44×), `Hishi Miracle`, `North Flight`, `Titleholder` | Standard short name (83×). |
| `1143` | **Victoire Pisa** | ピサ / ピサちゃん | **`Pisa`** | `Rose Kingdom` (53×), `Rulership` (49×), `Eishin Flash` (19×), `Buena Vista`, `Transcend` (`ピサちゃん` → `Pisa` or `Pisa-chan` if gyaru) | Standard short name (305×). |
| `1144` | **Rose Kingdom** | ローズ / ローズ様 | **`Rose`** / **`Lady Rose`** | `Victoire Pisa` (53×), `Rulership` (41×), `Eishin Flash` (13×), retainers (`ローズ様` → `Lady Rose`) | Standard `Rose` (313×). |
| `1145` | **Rulership** | ルーラー / ルーラーさん | **`Ruler`** | `Rose Kingdom` (38×), `Victoire Pisa` (31×), `Kiseki` (28×), `Air Groove` (24×), `Epiphaneia` | Standard short name (242×). |
| `1146` | **Efforia** | エフ / エフさん | **`Eff`** | `Titleholder` | Shortened nickname (`Eff`). |
| `1148` | **Titleholder** | タイホ / タイちゃん | **`Taiho`** / **`Tai`** | **`タイちゃん`**: `Daring Tact` (26×); **`タイホ`**: `Daitaku Helios`, `Transcend`, `Duramente`, `Epiphaneia`, `Efforia` | Use **`Tai`** for `Daring Tact`'s `タイちゃん` and **`Taiho`** for `タイホ`. |
| `1149` | **Phalaenopsis** | ファレノ / ファレノちゃん | **`Phaleno`** | `Tsurumaru Tsuyoshi` (10×), `Samson Big` (8×), `Seiun Sky` (5×) | Standard short name (28×). |

---

## 4. QA & Pre-Commit Checklist

Run these automated and editorial checks on **every** translated JSON file before committing:

1. **Scope Gate (`JP/14` Excluded):** Confirm **`JP/14` is completely untouched** (Out of Scope — Do Not Translate).
2. **Valid UTF-8 & JSON Syntax:** File parses cleanly with `json.loads()` as UTF-8 (no BOM), preserving 4-space indentation and original key order (no trailing EOF newline for `race` files).
3. **1:1 Structural Parity:**
   * **Story Timeline (`02`, `04`, `09`, `10`, `11`, `50`):** Top-level keys match source JP (`no_wrap`, `text_block_list`, `title`), `len(text_block_list)` matches source JP identically (never collapse M/F duplicate slots), and every block preserves identical keys (`name`, `text`, `choice_data_list`, `color_text_info_list`, `priority_comment_list`) and array lengths.
   * **Story Race (`race`):** Root type is a JSON `list` of `str` with `len(en) == len(jp)` identically (no added wrapper keys; preserve `欠番` slot verbatim if present in source).
4. **`no_wrap` & `title` Compliance (`02`, `04`, `09`, `10`, `11`, `50`; N/A for `race` root-array files):**
   * `no_wrap` remains boolean `true`.
   * `title` is translated for `02`, `04`, `09`, `10`, `50` — and **left in original Japanese** for `11`.
5. **No Untranslated Japanese Leakage:** Zero hiragana/katakana/kanji (`[\u3040-\u30ff\u4e00-\u9fff]`) or full-width punctuation (`！`, `？`, `　`, `「`, `」`, `『`, `』`, `…`) in any translated `name`, `text`, `choice_data_list`, `color_text_info_list`, `priority_comment_list`, `race` root-array string (excluding `欠番` if present in source), or `02/04/09/10/50` `title`.
6. **Mandatory Space Before `\n`:** Regex check `(?<! )\n` across all `text`, `choice_data_list`, `priority_comment_list`, and `race` root-array strings must return **0 matches**. Also verify 0 `" \n "` (trailing space after newline) and 0 trailing `\n` at end of string.
7. **Per-Category Line-Length & Line-Count Validation:**
   * Categories `02`, `04`, `09`, `10`: target 63–73 chars per line (hard ceiling **75** tag-stripped), max **3 lines** per box; choices max **47–50 chars**, **1–2 lines**.
   * Category `11`: target 44–51 chars per line (hard ceiling **53** tag-stripped), **2–5 lines** per box.
   * Category `50`: target 44–52 chars per line (hard ceiling **54** tag-stripped), **1–4 lines** per box; choices max **46–50 chars**, **1–2 lines**.
   * Category `race`: target **54–60 chars** per line (hard ceiling **63** tag-stripped), **1–3 lines** per entry (`0` entries > 3).
   * `priority_comment_list` (`04`, `09`, `10`): concise viewer-chat length (~22–28 chars/line, 1–2 lines, space before `\n`).
8. **Punctuation Sanitization Audit:**
   * Non-start-of-line/non-standalone `...?`, `...!`, `...!!`, `...?!` must be **0 matches** (hardened regex: `[^\s\n\"'(\[]\.\.\.[?!]+`), and `——` must be **0 matches**.
   * Verify start-of-line/standalone `...?` and `...!` were **preserved** where present in source.
   * Ellipses use 3-dot ASCII `...` (0 Unicode `…`, 0 4+ dot `\.{4,}`), em dashes use unspaced `—` (0 `" — "`, 0 colliding `\.\.\.—|—\.\.\.`, 0 word-attached `[^\s\n\"'(\[]—[?!]+`), and 0 markdown `*` SFX asterisks (`<i>Cough...</i>`, never `<i>*cough*</i>`).
   * Escaped double quotes (`\"...\"`) follow logical period placement: `.` **outside** quotes for terms/titles/emphasis (`"She was something of a \"Queen\"."`) and `.` **inside** quotes for full sentences/direct speech (`"You said \"Let's meet again in the future, Trainer.\" No?"`).
9. **`color_text_info_list` Exact-Substring Check (`50`):** Every string in `color_text_info_list` appears verbatim (case-sensitive) inside the block's translated `text` (never split a highlighted term across ` \n`).
10. **Trainer Pronoun, Gender-Branch & JP-Faithful Title Overrides:**
    * Default Trainer references use gender-neutral `they`/`them`/`their` (or pronoun-free phrasing).
    * Consecutive duplicate M/F blocks differing only by JP particle register are identical in EN; explicit third-party gendered pairs (`he`/`she`, `Mr. Trainer`/`Ms. Trainer`) preserve M-first / F-second order.
    * **`1044` Sweep Tosho:** Every source `使い魔` / `つかいま` is rendered **`Familiar`** (0 occurrences flattened to `Trainer`).
    * **`1026` Mihono Bourbon:** Every source `マスター` is rendered **`Master`** (0 occurrences flattened to `Trainer`).
11. **Honorifics, Inter-Character Nicknames & Canonical Glossary Audit:**
    * Regex check for `-(san|chan|kun|senpai|sama|sensei|cchi|tan|pyon)` outside speakers on the **Gyaru Exceptions Roster** (`1040`, `1048`, `1064`, `1065`, `1080`, `1081`, `1091`, `1113`, `1138`) returns **0 matches** (for `race` files, which have no `"name"` field, verify gyaru honorifics and non-gyaru exclusions against the companion `02` chapter speaker context).
    * Inter-character nicknames match **Section 3C** (`アルヴ` → `Aruvu`, `くーちゃん先輩` → `Kuuchan-senpai` by Pandora, `ミラ子` → `Mirako`, `グル姉` → `Sis Groove`, etc.).
    * Speaker `"name"` fields match canonical Global names (`T.M. Opera O`, `K.S.Miracle`, `Director Akikawa`, `Reporter Otonashi`, `Trainer Kiryuin`, `Monologue`, `Caster`, etc.), and placeholders (`<username>`, `<chrname>`, `<itemname>`) are intact.

---

## 5. Character-Specific Glossary — Neo Universe (`1105`) Acronym Dictionary

Reference glossary of Neo Universe's (`1105`) acronyms and coded terms (**214** assigned entries, **7** context-only codes).

### 5.1 Assigned Acronyms (214 Entries)

| Acronym | Meaning / Notes |
| :--- | :--- |
| `ABSS` | Abyss |
| `ACPM` | accompaniment |
| `ACTI` | activity / active |
| `AGET` | akin to one more time |
| `AUHN` | aaaah (as in to react to something cute) |
| `ALPH` | alpha star |
| `ALRM` | alarm |
| `AMRT` | Amarti = love / I love you |
| `ANLZ` | analyse |
| `ANOI` | another |
| `APPR` | Approve |
| `ART` | right / alright |
| `ASEM` | assemble |
| `AWAK` | awake / to look around |
| `BREX` | courage / energy / vitality |
| `BRGT` | bright |
| `BRKN` | broken |
| `BTHDY` | birthday |
| `CACC` | component of cacao / cacao |
| `CEBR` | acceptance |
| `CETI` | Communication with ExtraTerrestrial Intelligence |
| `CMIN` | communication |
| `COTT` | concentration |
| `COMF` | comfy |
| `CONT` | continue / continuity |
| `CNVY` | convey |
| `CNT` | connect / connection |
| `CUTT` | cut off / disconnected |
| `CRRCT` | correct |
| `DAZT` | presence on the other side of a wall |
| `DBER` | akin to double |
| `DCOMF` | discomfort |
| `DEDU` | dangerous habit |
| `DENY` | desire to avoid / deny |
| `DEON` | destination |
| `DGZN` | danger zone |
| `DIFF` | different |
| `DNWY` | don't worry |
| `DPSE` | deep space |
| `DROC` | low rank / low position |
| `DSN` | deep space network |
| `EBE` | extraterrestrial biological entity |
| `EDFA` | additional orders |
| `EMGY` | emergency |
| `EMPT` | empty |
| `ENJI` | enjoy |
| `ETNL` | eternal |
| `EVEU` | forever |
| `EVLT` | evolution |
| `EXAL` | extraterrestrial life |
| `EXDFF` | Extremely Difficult |
| `EXIT` | external input |
| `FELT` | feel / sense |
| `FELTIE` | the full range of feeling or sensation |
| `FLM` / `FULM` | full moon |
| `FLOR` | reference to Agnes Flora |
| `FLUC` | fluctuate |
| `FOBN` | forbidden / lost |
| `FOTX` | forty (a reference to the number of shares of Neo Universe's ownership) |
| `FTL` | faster than light |
| `FTR` | future |
| `FUNV` | resurface / resurgence |
| `GATC` | base pairings of DNA |
| `GATE` | a barrier / difficult challenge; door that leads to them facing destiny |
| `GDAE` | violin (reference to the four strings of one) |
| `GENY` | akin to gentle |
| `GIVU` | give |
| `GRAV` | gravity |
| `GRSS` | great success |
| `HAF` | half |
| `HEMD` | handmade |
| `HOBB` | hobby |
| `HOL` | whole |
| `HPED` | happy ending |
| `HPNS` | happiness |
| `IDE` | integrated development / ideal |
| `IKNW` | I know |
| `INTI` | intimate / initiate / intelligence |
| `INZY` | potential within bloodline |
| `IRST` | interest |
| `ITNA` | Italiana = Italy |
| `JAM` | just a moment |
| `JST` | just in time / a good time |
| `JUCY` | juicy |
| `JYVE` | optimal |
| `KELT` | KELT-9b = the hottest known exoplanet |
| `KICS` | dimensional leaping |
| `LIDAR` | an acronym of light detection and ranging |
| `LMT` | limit |
| `LUZIF` | to reacquire or retrace something |
| `LODI` | long distance |
| `LOS` | loss of signal |
| `LSLE` | less sleep |
| `LUNA` | lunar / moon |
| `LYBL` | akin to seesaw or scale swinging side-to-side |
| `MABTE` | maybe true |
| `MAZN` | a lot / abundant |
| `MAZY` | large variety / diverse |
| `MDST` | modest |
| `METI` | Messaging ExtraTerrestrial Intelligence (also noted as: happy / feeling joy) |
| `MIP` | mission impossible |
| `MISM` | mission failure |
| `MOLT` | molting / excited |
| `MOOM` | an instant |
| `MORT` | must do / most important / high priority |
| `MSIC` | music |
| `MSTR` | mystery |
| `MTHRSHP` | mothership (commonly read as the trainer's office, Tracen Academy, or a home base) |
| `MTO` | Made To Order |
| `MTRSI` | mitarashi dango |
| `MUTX` | matrix / multiple people |
| `musa pp` | banana |
| `MYS` | mystery |
| `NAV` | navigate |
| `Neutrino` | don't mind / don't worry / weak presence |
| `NEBX` | nebula |
| `NIQU` | unique |
| `NIZR` | disappear / vanish |
| `NLDG` | now loading |
| `NMBS` | nimbus |
| `NOST` | not to be found / missing |
| `NPB` | no problem |
| `NUUK` | just as expected |
| `NVEM` | nevermind |
| `OOP` | hungry |
| `OZSR` | oji-san |
| `PATH` | path |
| `PERS` | initiative / proactive |
| `PONR` | point of no return |
| `PREV` | preview / cause-and-effect |
| `PRSP` | prosperity / perspective *(alternate reading in `501143111` alongside `EITOR`)* |
| `PRIVE` | private |
| `PSYC` | physical / psychic |
| `QOAX` | critically important |
| `QTR` | quarter |
| `RADA` | safety / security / peace of mind |
| `RCOL` | race records |
| `REEN` | to spread / unravel threads |
| `REQU` | requirements |
| `REVE` | to reconnect |
| `RETY` | retry |
| `REVS` | revision / evolution |
| `RXIL` | akin to relax |
| `SALD` | sadness / sorrow |
| `SASA` | equal |
| `SEEY` | reference to Neo Uni's superficial digital flexor tendinitis and a hairline fracture of the fetlock in the right foreleg |
| `SERF` | unique constitution |
| `SERR` | a good memory that leads to growth |
| `SETO` | Tsutomu Setoguchi |
| `SETI` | Search for ExtraTerrestrial Intelligence |
| `SILS` | software in loop simulation |
| `SIM` | simulation |
| `SIPT` | singular point |
| `SISR` | the greatest or ultimate happiness |
| `SITL` | someone close to me |
| `SKC` | sky clear |
| `SLCT` | select |
| `SMLA` | simulation |
| `SMOK` | smoke |
| `SND` | sandwich |
| `SNST` | synastry astrological compatibility |
| `SOND` | sound |
| `STBL` | stable |
| `STDA` | stand alone |
| `STIN` | sustainable |
| `STRC` | spacetime resonance communication |
| `STRK` | continuation / survival / persistence |
| `SWTS` | sweets |
| `TACS` | tactics |
| `TERY` | Theory |
| `THIS` | this |
| `THNK` | thanks / think |
| `THRF` | therefore |
| `TIFY` | reason / motive |
| `TIPS` | fragments |
| `TNDR` | tender |
| `TRBL` | trouble |
| `TRYK` | teriyaki |
| `TRYS` | interdimensional drive or journey |
| `TRGDY` | tragedy |
| `TWMN` | tsuwamono soldier |
| `UAP` | Unidentified Anomalous Phenomena |
| `UMBR` | umbrella |
| `UNBL` | unbelievable |
| `UNIV` | universe |
| `USF` | Unidentified Space Food |
| `VETM` | variable |
| `VOTX` | vortex |
| `WARG` | to observe / to survey |
| `WCOM` | welcome |
| `WEDN` | weakness |
| `WENH` | sleeping together |
| `WORR` | worry |
| `XACF` | fate / destiny |
| `YKMY` | yakiimoya (a roast sweet potato shop) |
| `ZDAL` | powerful rival / Admire Groove (likely reference to the Zeddaan sireline the Air Groove line descends from) |
| `ZEER` | close friend |
| `ACVE` | specific leg tendon fiber (paired with `SEEY` in *One Single Weakness* / `たったひとつの弱点`, `501105117`; references the real-life horse's superficial digital flexor tendonitis) |
| `AVG` | *(JP corpus)* melody cue (`501118702`: `“旋律”は“AVG”`) |
| `CFP` | *(JP corpus)* campfire (likely; paired with `STNE` for stone-roasted sweet potatoes in `501043800`) |
| `CHER` | *(JP corpus)* cheer (likely; `090051005`: `“CHER”を、送りたい`) |
| `CONG` | *(JP corpus)* congrats / congratulations (likely; `501118117`) |
| `DIGG` | dig / cool / groovy (slang meaning awesome or hitting the right vibe after reviving; `501105117`, `501105317`) |
| `EITOR` | *(pronounced エイター / "Eighter")* unconscious mission / dream-state objective (`501105717`; also appears in Victoire Pisa's `501143111` paired with `PRSP` / perspective) |
| `JEM` | *(JP corpus)* "I believe" (glossed as `『信じてる』` in `501143706`; also used in `501010805`) |
| `KELG` | hypersensitive nerve reaction / sensory overload felt during training (`501105117`) |
| `KERB` | indivisible / inseparable bond (used alongside `分かち難い` / "inseparable"; `501105117`, `501105317`) |
| `LCC` | *(JP corpus)* location (likely; `501118706`: `“LCC”……ふたりは、『どこ』？`) |
| `LOST` | *(JP corpus)* signal lost / lost (`041118003`, `501118100`) |
| `OOL` | *(JP corpus)* hungry (variant/typo of `OOP`; glossed as `『空腹』` in `501143520`) |
| `OVWL` | *(JP corpus)* overwhelm (likely; `090051006`: `『想い』の“OVWL”`) |
| `PABL` | probably (`"それはPABL…"`; `501105100`) |
| `PYSC` | *(JP corpus)* physical / psychic (JP script typo/variant of `PSYC`; `090038001`, `005`, `006`) |
| `STNE` | *(JP corpus)* stone (likely; paired with `CFP` for stone-roasted sweet potatoes in `501043800`) |

### 5.2 Unconfirmed / Context-Only Codes (7 Entries — Keep Verbatim)

Deliberate "alien static" codes kept verbatim in JP and understood strictly from surrounding context rather than decoded into English words:

| Code | Context Note |
| :--- | :--- |
| `LARB` | Contrasting internal body/nerve state or pathway in the *One Single Weakness* medical check (`501105117`; active sensation rather than `LOB`). |
| `LOB` | Contrasting internal body/nerve state or pathway paired against `LARB` in `501105117`. |
| `SRIV` | Borderline/marginal physical reading (`マージナル`) in the `501105117` status check. |
| `BIBB` | Floating/drifting state (`揺蕩っている`), leading to mental/sensory tangle (`錯雑`) past the two-hour mark (`501105117`). |
| `ELNKL` | Signal/noise fragment heard inside `"jamming"` alongside `PABL` (`501105100`). |
| `CUDZ` | Standalone retrospective descriptor in event `501105326`. |
| `ACU` | Anomalous encounter signal tied to `"Gliese"` (`グリーゼ`), referencing exoplanet Gliese / cosmic contact (`501043800`). |
