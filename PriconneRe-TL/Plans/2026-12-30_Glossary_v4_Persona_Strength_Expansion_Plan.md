# Canonical Glossary v4 — Deep Persona Strength & Full-Domain Expansion Plan (v2)

- **Date:** 2026-12-30 (v2 — Deep Research Revision)
- **Target Repository:** `ImaterialC/PriconneRe-TL` (`docs/glossary/`)
- **Authoritative Corpus:** `D:\A\Glossary\` (`master_cdb_derived.db` + 9 story folders + `homescreen.csv`, `guildhouse.csv`, `profile_ui.csv`)
- **Prior Context Reviewed:** `D:\A\PriconneRe-TL\Reports\2026-12-22_Glossary_v3_{English_Voice_Audit,Voice_Evidence,Tone_Direction,English_Delivery,Voice_Consistency}.md`, `2026-12-29_Glossary_v4_Expansion_Complete.md`, and consumer notices in `D:\A\{Mimi,Misora,Yuni-s-Lexicon}\Comms\`.
- **Status:** **AWAITING APPROVAL** *(Read-only deep audit complete; source repository untouched)*

---

## Goal Description

A deep, corpus-wide audit of all **9 domain files** in `docs/glossary/` against all **411,000+ story lines** and **14,100+ unit/room comments** in `D:\A\Glossary\` revealed that **0 out of 264 canonical solo characters (`0%`)** currently have a strong, multi-register, error-free persona profile.

### Complete Deep Audit Scorecard (`docs/glossary/` vs. `D:\A\Glossary\`)

| Scope / Category | Total | Grade A (Strong) | Grade B (Moderate) | Grade C (Weak / Corrupted) | Grade D (Unvoiced) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Playable Solo Roster** (`units.references`) | 130 | **0** | 33 | **97** | 0 |
| **Non-Playable Main Cast & Antagonists** | 42 | **0** | 0 | **35** | **7** |
| **Named NPCs** (`subtype: "npc_name"`) | 92 | **0** | 0 | **51** | **41** |
| **Total Canonical Solo Characters** | **264** | **0 (0%)** | **33 (12.5%)** | **183 (69.3%)** | **48 (18.2%)** |

*(Corpus volume distribution across the 264 solo characters: **95** have `1,000+` story lines, **60** have `200–999`, **65** have `50–199`, **27** have `10–49`, **8** have `1–9`, **9** have `0`.)*

### Root Causes Uncovered by Deep Research

1. **Single-Scene Micro-Stubs (`171 / 216` voices have `tone < 45` chars):**
   The Dec 22 voice pass (`2026-12-22_Glossary_v3_Tone_Direction.md`) generated 106 profiles by inspecting only *one exploratory line per character* and compressing `tone` to 2–4 words (`Kyaru` = `"Classic tsundere. Defensive swerve."`, `Neneka` = `"Polite conscription."`, `Monika` = `"Parade-ground introduction."`, `Muimi` = `"Reluctant leadership."`, `Yuki` = `"Delighted vanity."`, `Sheffy` = `"Calm. Understated liking."`, `Rajiraji` = `"Courteous doubt."`, `Miroku` = `"Detached self-assessment."`).
2. **Hard Consumer Truncation Constraint Discovered (`Misora-Editor` `40 / 100 / 160`):**
   Auditing `2026-12-22_Glossary_v3_English_Voice_Audit.md` revealed that `Misora-Editor` (`core/glossary_plugin/prompt_builder.py:270-322`) currently bounds voice prompt projection to:
   - `calls_yuuki`: **40 chars**
   - `tone`: **100 chars**
   - `tl_guidance`: **160 chars**
   - `first_person_jp`: **4 items × 16 chars**
   - `speech_markers_jp`: **6 items × 20 chars**
   Meanwhile, `Leave-it-to-Mimi` (`src/mimi/ops/manifest.py:274-318`) and `tools/glossary/worker.py` project `calls_yuuki`, `tone`, `tl_guidance` (without the JP cue arrays!) and impose **no** 100/160 char truncation.
   > **Architectural consequence:** Naively writing 350-char prose without front-loading or coordinating Misora's cap would cause Misora to silently chop off every persona mid-sentence!
3. **45 / 130 Solo Playable Characters Have Empty `calls_yuuki` (`""`) — 88 / 216 Total:**
   DB verification proves major omissions: `Akari` (`お兄ちゃん` 53×), `Ayane` (`お兄ちゃん` 31×), `Kurumi` (`お兄ちゃん` 26×), `Ayumi` (`先輩` 57×), `Creditta` (`貴方` 8× / `少年` 6×), `Neneka` (`貴方` 21×), `Ruka` (`お前` 26×), `Yukari` (`キミ` 23×), `Mitsuki` (`君`/`キミ` 20×), `Chika` (`あなた` 25×), `Ranpha` (`あなた` 21×), `Tomo` (`あなた` 20×), `Misato` (`あなた` 18×), `Yori` (`アンタ` 18×), `Lima` (`あなた` 15×), `Rin` (`あんた` 15×), `Yuki` (`キミ` 13×), `Misaki` (`アンタ` 12×), `Suzume` (`あなた` 11×), `Lucky Lilac` / `Daring Tact` (`騎士さん`), plus collab cast (`Anne`, `Grea`, `Djeeta`, `Arisa`, `Echidna`, `Emilia`, `Rem`, `Ram`, `Uzuki`, `Mio`, `Medusa`, `Vampy`, `Luna`, `Miho`, `Maho (GuP)`, etc.).
4. **17 Major Characters Have Zero-Hit (Hallucinated / Wrong-Form) `speech_markers_jp`:**
   - `Suzuna` (`2,285` lines): `センパイ` (**0 hits**; real address is `ヒデサイ` 536× + `ちょす～` 36× + `もにカワ` 62× + `おに〜` 48×)
   - `Pecorine` (`11,045` lines): `〜ですわ` (**0 hits**)
   - `Kyaru` (`9,462` lines): `バッカじゃないの` (**0 hits**; real hits: `ぶっ殺すぞ` 60×, `なによ` 126×, `ちょっと` 409×, `ふふんっ♪` 59×)
   - `Illya` (`2,864` lines): kanji `妾` (**0 hits**; always hiragana `わらわ`)
   - Plus zero-hit markers on `Hiyori` (`いぇい`), `Kyouka` (`優等生`), `Shiori` (`ゴホッ`), `Rino` (`ことわざ`), `Yuni` (`〜ですな`), `Lily` (`〜ですわ`), `Labyrista` (`世界の真実`), `Hatsune` (`キラ〜ン` wrong tilde), `Nanaka` (`スペック`), `Miyako` (`恨めしや`, `呪うなの`), `Naana` (`ぴえぇ～`), `Ho-oh` (`我が名は`), `Maho (GuP)`.
5. **Widespread Regex-Mining Corruption Across Voices:**
   - **55 characters** (including `Muimi`, `Ranpha`, `Eris`, `Yuki`, `Lima`, `Ruka`, `Ayane`, `Ayumi`, `Arisa`, `Anne`, `Io`, `Iroha`, `Aira`, `Anemone`, `Echidna`) have corrupted **`"じゃな"`** sliced out of `〜じゃない`.
   - **133 / 216** voiced characters have **empty (`59`)** or **generic-copula-only (`74`: `だよ`, `ですね`, `でしょう`)** `speech_markers_jp`.
   - **~20 NPCs** have false-positive `first_person_jp` (`"余"` from `余裕`, `"うち"` from `〜のうち`, `"わし"` from `かわし`, `"オラ"`), e.g., `Rajnikanth`, `Casino King`, `Mad Joe`, `Mauve`, `Maria`, `Puck`, `Kagami`, `Subaru`, `Mora`, `Count Orlok`, `Asahi`, `Daichi`, `Maristella`, `Tomie`, `Rafi`, `Rosemen`, `Anti-Beast`, `Eito`.
   - **49 / 51 voiced NPCs** use 4-word boilerplate with zero markers and zero dialogue examples.
6. **Uncovered High-Frequency Lore Entities, Factions, Nicknames & Named Speakers:**
   - **Missing Factions/Guilds (`【...】`):** `【アマルガム貿易】` (39× in Arc 2 MainStory), `【エターナル・ソサエティ】` (5× in MainStory), plus short guild reference notes (`【王宮騎士団】`, `【自警団】`, `【牧場】`).
   - **Missing High-Frequency Named Speakers & Real-World Forms:** `澄花` (105× — Ameth's real-world player!), `真軌` (113× — Arc 3 MainStory), `夜雲` / `黒土夜雲` (38× — Arachne `136001`'s real-world name!), `闇のお姉ちゃん` (38× — Shizuru Noir `120001`), `なかよしＸ` (63×), `エージェントV` (51×), `エージェントQ` (42×), `うえきちゃん` (42×), `トイキングJr.` (22×), `記憶の大精霊フォギー` (13×), `黒い風の精` / `黒い風の精霊`, plus recurring parents (`希留耶の母` 53×, `キョウカの母` 50×, `マツリの母` 48×, `サレンの父親` 38×) and alt-time forms (`過去イノリ` 46×, `大人ソノ` 41×).
   - **Missing `nicknames.json` Guards & Epithets:** `[2008] ヒデサイ` lacks Crunchyroll drift `"whiz-boy"` in `avoid`; Mitsuki's `glossary_detail` epithet `隻眼の悪魔（ワンアイドデビル）` (`One-Eyed Devil`) is missing; Nephi Nela's `お前さま` / `騎士殿や`, Suzuna's `ちょっす～` / `もにカワ`, and `[2052] 騎士` `speaker_hint` wiring need tightening.
   - **Units Sanity Check Confirmed Clean:** All 89 unresolved DB units in `units.resolve()` have **0 dialogue lines** in `unit_comments`/`room_unit_comments` (enemy/boss/no-variant DB stubs), so `units.json` & `variants.json` have zero urgent dialogue gaps.

---

## User Review Required

> [!IMPORTANT]
> **Critical Architecture Decision — Field Length Budget vs. `Misora-Editor` (`40 / 100 / 160` Limit)**
> Because `Misora-Editor`'s current `prompt_builder.py` truncates `calls_yuuki` at **40 chars**, `tone` at **100 chars**, `tl_guidance` at **160 chars**, `first_person_jp` at **4 items**, and `speech_markers_jp` at **6 items**, please choose your preferred strategy:
> - **Strategy A — Front-Loaded Rich Persona + Misora Cap-Raise Handoff *(Recommended)*:**
>   - Write high-voltage personas targeting `calls_yuuki ≤ 45`, `tone`: **120–160 chars**, `tl_guidance`: **240–320 chars**, `speech_markers_jp`: **6–8 items** (most distinctive 6 first!).
>   - **Front-load** the core identity & primary English diction + baseline audition beat inside the first `100 / 160` chars (so un-updated Misora still gets a complete, razor-sharp persona!), and place the secondary mode-switch + `Avoid:` + contrasting 2nd quote in the tail (fully read by Mimi, `worker.py`, direct AI agents, and Misora once updated).
>   - Publish a coordinated `Misora/Comms` handoff notice recommending bumping `prompt_builder.py` caps to `60 / 180 / 340` (and 8 markers).
> - **Strategy B — Strict Zero-Truncation (`≤ 40 / ≤ 100 / ≤ 160`, max 4 `first_person_jp`, max 6 `speech_markers_jp`):**
>   - Guarantees 0% truncation even in legacy Misora with zero consumer code changes, while still achieving dramatic contrast via ultra-dense phrasing and 1 punchy audition quote per character. (Leaves less room for dual-mode 2nd quotes & detailed `Avoid:` lists.)

> [!WARNING]
> **Why This Requires Multiple Sessions (7 Focused Sessions Recommended)**
> Crafting genuinely distinct, corpus-verified personas for **264+ canonical solo characters** plus cross-domain lore expansion **cannot** be done at high quality in 1 single session — cramming 264 characters into one context window is exactly what causes LLMs to fall back to generic templates.
>
> Our plan splits execution into **7 focused, independently validated sessions (~25–45 characters per session)** tracked by a persistent progress ledger in `D:\A\PriconneRe-TL\Plans\2026-12-30_Persona_Expansion_Progress.md`. Every session reads pre-mined multi-scene corpus dossiers from `D:\A\Glossary\`, writes handcrafted personas with sibling-archetype contrast, passes all schema/history/unit/lint gates, and commits cleanly before handing off to the next session.

> [!NOTE]
> **Additional Decisions to Confirm**
> 1. **`tools/glossary/worker.py`:** Keep wire payload untouched (`en`, `pronoun`, `self_ref_style`, `tone`, `calls_yuuki`, `tl_guidance` — zero breaking changes for Mimi/Misora/tests) and keep `tone` + `tl_guidance` 100% self-contained without needing the JP cue arrays? *(Recommended: Yes.)*
> 2. **Ballot K Scope (Session 7):** Include the newly discovered named speakers (`澄花`, `真軌`, `夜雲`, `闇のお姉ちゃん`, `エージェントV/Q`, `なかよしＸ`, `うえきちゃん`, `記憶の大精霊フォギー`, `黒い風の精`, `トイキングJr.`, recurring family NPCs) and missing `【...】` factions (`【アマルガム貿易】`, `【エターナル・ソサエティ】`) via a concise owner approval ballot in Session 7? *(Recommended: Yes.)*

---

## Multi-Session Execution Roadmap (7 Checkpointed Sessions)

```mermaid
flowchart LR
    S1["Session 1\nTooling + Dossiers +\n27 Core Guild Playables"] --> S2["Session 2\n33 Arc 1 Classic Guild\nPlayables"]
    S2 --> S3["Session 3\n35 Arc 2-4 Guilds &\nStory-Heavy Playables"]
    S3 --> S4["Session 4\n35 Remaining Solo &\nCollab Playables"]
    S4 --> S5["Session 5\n42 Non-Playable Main\nCast & Antagonists"]
    S5 --> S6["Session 6\n92 Named NPCs\n(51 Repairs + 41 New)"]
    S6 --> S7["Session 7\nBallot K, Cross-Domain,\nDocs & Consumer Handoffs"]
```

### Session 1 — Foundation Tooling, Corpus Dossiers & Pilot Benchmark (27 Core Playable Chars)
- **Tooling:** Create `tools/glossary/audit_voices.py` (boundary-safe corpus miner over `D:\A\Glossary\` + automated persona-strength linter) and generate cached per-character multi-scene evidence dossiers in `D:\A\PriconneRe-TL\Reports\VoiceDossiers\`.
- **Pilot Roster (27 flagship playables across 8 core guilds):**
  - Gourmet Guild (4): `Pecorine`, `Kokkoro`, `Kyaru`, `Sheffy`
  - Twinkle Wish (3): `Yui`, `Hiyori`, `Rei`
  - Little Lyrical (3): `Kyouka`, `Mimi`, `Misogi`
  - Sarendia Orphanage (4): `Saren`, `Suzume`, `Ayane`, `Kurumi`
  - Caon (4): `Maho`, `Makoto`, `Kasumi`, `Kaori`
  - Labyrinth (3): `Labyrista`, `Shizuru`, `Rino`
  - Nakayoshi-bu (3): `Yuni`, `Chieru`, `Chloe`
  - Lucent Academy (3): `Io`, `Suzuna`, `Misaki`
- **Deliverable:** Working linter + all 264 raw corpus dossiers + 27 gold-standard benchmark personas (including `Kyaru` & `Suzuna`) for immediate owner quality check before scaling across Sessions 2–6.

### Session 2 — Arc 1 Classic Guild Roster (33 Playable Chars)
- Weissflügel (5): `Monika`, `Kuuka`, `Yuki`, `Ninon`, `Ayumi`
- Diabolos (5): `Illya`, `Akari`, `Yori`, `Shinobu`, `Miyako`
- Twilight Caravan (5): `Ruka`, `Anna`, `Eriko`, `Nanaka`, `Mitsuki`
- NIGHTMARE (4): `Jun`, `Christina`, `Tomo`, `Matsuri`
- Mercurius Foundation (4): `Akino`, `Yukari`, `Tamaki`, `Mifuyu`
- Elizabeth Park (4): `Mahiru`, `Shiori`, `Rin`, `Lima`
- Forestier (3): `Misato`, `Hatsune`, `Aoi`
- Carmina (3): `Nozomi`, `Chika`, `Tsumugi`
- **Focus:** Eliminate all single-scene stubs (`Monika`, `Yuki`, `Mitsuki`, `Ruka`, `Yukari`, `Tomo`, etc.), fill all missing `calls_yuuki` (`Akari`, `Ayumi`, `Yori`, `Rin`, `Lima`, `Chika`, `Misato`, `Mitsuki`, `Yukari`, `Tomo`, `Ruka`, `Monika`, `Yuki`), and enforce sharp guildmate contrast.

### Session 3 — Arc 2–4 Guilds & Story-Heavy Solo Playables (35 Playable Chars)
- Alter Maiden (3): `Quria`, `Lily`, `Precia`
- Rage Legion (3): `Ranpha`, `Misora`, `Nea`
- Dragon's Nest (3): `Homare`, `Inori`, `Kaya`
- Alces Atelier (3): `Iroha`, `Sono`, `Louise Marie`
- Bandy Sisters (3): `Fubuki`, `Yamato`, `Wakana`
- Richmond (1): `Creditta` · Geo Theogonia (1): `Kururu`
- Key Arc 1–4 Solo Playables (18): **`Nephi Nela`**, `Ameth`, `Kaiser Insight`, `Neneka`, `Muimi`, `Eris`, `Karin`, `Fio`, `Wurm`, `Lului`, `Kanon`, `Tia`, `Nebbia`, `Ho-oh`, `Lou`, `Naana`, `Erika`, `Liza`
- **Focus:** Deep multi-register handling (`Nephi Nela`'s kuruwa-kotoba + hiragana loanwords + `お前さま`; `Kaiser Insight` vs `Mana Senri`; `Neneka`'s deadpan scientist; `Muimi`'s brash esper; `Eris`'s soft obsessive devotion; `Precia`'s fragmented speech; `Ho-oh`'s cracking divinity).

### Session 4 — Remaining Arc 3–4 Solo & All Collab Playables (35 Playable Chars)
- Remaining Arc 3–4 Solo Playables (15): `Aira`, `Aglaia`, `Anemone`, `Arachne`, `Grace`, `Croce`, `Sakura`, `Satsuki`, `Shinatsu`, `Yukino`, `Lyrael`, `Lind`, `Violet`, `Kazumasa`, `Vikala`
- Collab Playables (20):
  - New Generations (3): `Uzuki`, `Mio`, `Rin (Deremas)`
  - Re:ZERO (4): `Emilia`, `Rem`, `Ram`, `Echidna`
  - Cygames Fantasy (7): `Djeeta`, `Arisa`, `Anne`, `Grea`, `Luna`, `Vampy`, `Medusa`
  - Umamusume (4): `Gold Ship`, `Almond Eye`, `Daring Tact`, `Lucky Lilac`
  - Girls und Panzer (2): `Miho`, `Maho (GuP)`
- **Milestone:** **130 / 130 (100%) Playable Roster at Grade A**, `0` missing playable `calls_yuuki`, `0` `"じゃな"` corruptions, `0` zero-hit markers!

### Session 5 — Non-Playable Main Story Cast & Antagonists (42 Chars)
- Overhaul all **35** existing 2-word stubs (`Zane`, `Azold`, `Kariza`, `Alshat`, `Rajiraji`, `Miroku`, `Minerva`, `Freyja`, `Nova`, `Shaula`, `Chiron`, `Masaki`, `Daigo`, `Melissa`, `Emi`, `Euros`, `Ryuuji`, `Duran`, `Sumire`, `Kugel Golem`, `Sharkskin Fangmurai`, `Rai-Rai`, `Happy-chan`, `Sora Natsume`, `Count Orlok`, `Zora`, etc.).
- Author canon-verified voices for the **7** unvoiced speaking story cast (`Shera`, `Methuselah`, `Vee`, `Lala`, `Kaleid Phoenix`, `Liza Freyja`, `Liza Veda` where corpus dialogue exists; keep silent protagonist `Yuuki` explicitly documented).

### Session 6 — Named NPC Cleanup, Overhaul & Unvoiced NPC Expansion (92 NPCs)
*(May split into 6A: 51 repairs + 6B: 41 new voices to keep quality uncompromising.)*
- Purge all ~20 corrupted regex-mined `first_person_jp` entries (`"余"`, `"うち"`, `"わし"`, `"オラ"`).
- Rewrite all **51** existing boilerplate NPC voices with real corpus speech markers, verified `calls_yuuki`, distinct voice traits, and audition quotes.
- Add corpus-grounded voices for all remaining speaking NPCs among the **41** unvoiced `npc_name` entries (`Toy King`, `Mega Toy King`, `Victor`, `Gordon`, `Hanzou`, `Beckoning Cat`, `Island Whale`, `Keeper of Time`, `Goddess of Woe`, `Pseudo-Dragon`, `Labyri-Θ`, `Freddy`, `Lloyd`, `Will`, `Martha`, `My Friend-kun`, `Dormouse`, `Spica`, `Hughes`, `Hikoboshi`, `Nancy`, `Lago`, `Chuuji`, `Amekichi`, `Kiiro`, `Penpokorin`, `Faceless`, `Cu Sith`, `Mr. Knife Licker`, `TYPE-R/Q/P`, `Giant God of the Last Flame`, `Apostle of Eris`, `Last Dragon`, `Li Pucelle`, `Director Yatogami`, `Ghost Goushin`, etc.).

### Session 7 — Cross-Domain Expansion, Ballot K, Docs & Consumer Handoffs
- Present concise **Ballot K** for newly discovered high-frequency named speakers (`澄花`, `真軌`, `夜雲`, `闇のお姉ちゃん`, `エージェントV`, `エージェントQ`, `なかよしＸ`, `うえきちゃん`, `記憶の大精霊フォギー`, `黒い風の精`, `トイキングJr.`, recurring parents, alt-time forms) & missing factions/terms (`【アマルガム貿易】`, `【エターナル・ソサエティ】`, `隻眼の悪魔（ワンアイドデビル）`, Arc 3–4 `『...』` terms).
- Apply approved Ballot K additions to `characters.json`, `guilds.json`, `terms.json`, `nicknames.json`, `rules.json`.
- Tighten `nicknames.json` (`whiz-boy` avoid on `2008 ヒデサイ`, missing protagonist addresses/catchphrases like `お前さま`, `ちょっす～`, `もにカワ`, `[2052] 騎士` wiring check).
- Update `AGENTS.md` (fix retired `docs/glossary/glossary.json` link) and `.agent/rules/04-character-voices.md` (sync quick-reference matrix with new high-contrast voices).
- Run full end-to-end verification suite and publish final master report + cross-program handoffs to `ImaterialC/A` (`PriconneRe-TL/Reports/`, `Mimi/Comms/`, `Misora/Comms/` incl. cap-bump recommendation if Strategy A chosen, `Yuni-s-Lexicon/Comms/`).

---

## Proposed Changes (Files Touched Across Sessions 1–7)

### Tooling & Audit
#### [NEW] `tools/glossary/audit_voices.py`
- Boundary-safe Japanese corpus miner (no substring false positives on `余`/`うち`/`わし`/`じゃな`) generating reproducible per-character dossiers from `D:\A\Glossary\`.
- Automated `--lint` quality gate checking:
  - Minimum persona depth & length compliance with chosen Misora strategy (Strategy A front-load or Strategy B strict `40/100/160`).
  - Zero `"じゃな"` / false `"余"` / generic-copula-only `speech_markers_jp`.
  - Zero unverified/zero-hit `speech_markers_jp` against `D:\A\Glossary\`.
  - Zero empty `calls_yuuki` for characters with verified Yuuki address lines.
  - Mandatory `“...”` audition quote(s) on every voice (automatically cross-checked by `validate_voice_wording`).
  - Sibling-uniqueness check (flags duplicate/template `tone` or `tl_guidance` wording).

### Canonical Glossary Data (`docs/glossary/`)
#### [MODIFY] `docs/glossary/characters.json`
- Sessions 1–6: Upgrade all **216** existing voices and add **~48** new voices on canonical solo characters + Session 7 Ballot K named speakers/real-world aliases (100% monotonic ID preservation; zero schema breaks).
#### [MODIFY] `docs/glossary/nicknames.json`
- Session 7: Add Mitsuki's `隻眼の悪魔（ワンアイドデビル）`, Crunchyroll drift `avoid` guards (`whiz-boy` on `2008`, etc.), verified protagonist addresses/catchphrases (`お前さま`, `ちょっす～`, `もにカワ`, etc.), and audit `[2052] 騎士`.
#### [MODIFY] `docs/glossary/guilds.json`, `docs/glossary/terms.json`, `docs/glossary/rules.json`
- Session 7: Add Ballot-K-approved missing factions (`【アマルガム貿易】`, `【エターナル・ソサエティ】`), recurring Arc 1–4 `『...』` lore terms, and update `rules.json` `meta.updated_at` + `protected_contexts` (`meta.placeholder` & `TL_NOTE_LEAK` byte-for-byte untouched).

### Proofreader Docs & Rules
#### [MODIFY] `AGENTS.md`
- Replace stale `docs/glossary/glossary.json` reference with Glossary v4 (`docs/glossary/manifest.json` & `characters.json`).
#### [MODIFY] `.agent/rules/04-character-voices.md`
- Update quick-reference voice matrix (fix Suzuna `センパイ` → `ヒデサイ`/`ちょす～`/`もにカワ`, add Nephi Nela, Neneka, Ameth, Sheffy, etc.).

---

## Verification Plan

### Automated Gates (Run at the End of EVERY Session)
```powershell
python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\A\Glossary\master_cdb_derived.db
python tools/glossary/validate_glossary_history.py --base <session_start_glossary_copy> --candidate docs/glossary
python -m unittest discover -s tools/glossary
python -m unittest discover -s .github/scripts
python tools/glossary/audit_voices.py --lint --corpus D:\A\Glossary
```

### Behavioral & Contrast Verification
1. **Worker Payload Replay (`tools.glossary.worker.Assignment`):** Replay sample lines for every batch's characters to verify `gaps == {}`, zero `avoid` warnings, clean placeholder restoration, and verify both full payload size AND first `40 / 100 / 160` char slice integrity (for Misora compatibility).
2. **Name-Free Contrast Audition (Per Session):** After each session, spot-check 5–8 characters from the same guild/archetype cluster on an identical prompt to verify every persona is immediately distinguishable without seeing speaker names.
3. **Final Corpus Audit (Session 7):** Re-run `tools/glossary/audit_corpus_gaps.py --db D:\A\Glossary\master_cdb_derived.db --corpus D:\A\Glossary` and verify `audit_voices.py --lint` exits `0` across all 264+ characters.
