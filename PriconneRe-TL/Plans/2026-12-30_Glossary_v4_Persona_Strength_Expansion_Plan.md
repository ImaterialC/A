# Canonical Glossary v4 — High-Contrast Persona & Remaining Gap Expansion Plan

- **Date:** 2026-12-30
- **Target Repository:** `ImaterialC/PriconneRe-TL` (`docs/glossary/`)
- **Canon Lore & Datamine Corpus:** `D:\A\Glossary\` (`master_cdb_derived.db` + `MainStory`, `BondStory`, `EventStory`, `GuildStory`, `ExtraStory`, `SpecialStory`, `TowerStory`, `OtherStory`, `Prologue`, `homescreen.csv`, `guildhouse.csv`, `profile_ui.csv`)
- **Status:** **AWAITING APPROVAL** *(Read-only research complete; no source files modified)*

---

## Goal Description

Although the 2026-12-29 v4 expansion grew `docs/glossary/` to **816 entries** (`367` characters, `216` embedded voices), deep auditing against the full canon corpus in `D:\A\Glossary\` revealed that **most character personas are too thin, single-scene-biased, or corrupted by automated regex mining** for a translation agent to genuinely embody each character's voice.

### Empirical Root-Cause Audit (Current `docs/glossary/` vs. `D:\A\Glossary\`)

| Deficiency | Measured Impact | Concrete Evidence |
| :--- | ---: | :--- |
| **Single-scene micro-stubs in `tone`** | **171 / 216** voiced chars (`< 45 chars`; avg `40` playable, `20` non-playable, `27` NPC) | Playable voices derived from a single exploratory line (`2026-12-22_Glossary_v3_Tone_Direction.md`): `Kyaru` = `"Classic tsundere. Defensive swerve."`, `Neneka` = `"Polite conscription."`, `Monika` = `"Parade-ground introduction."`, `Muimi` = `"Reluctant leadership."`, `Yuki` = `"Delighted vanity."`, `Sheffy` = `"Calm. Understated liking."`. |
| **Missing `calls_yuuki`** | **88 / 216** voiced chars (**45 / 130 solo playable!**) | Major playable cast have `calls_yuuki: ""` (e.g., `Neneka`, `Muimi`, `Yukari`, `Tomo`, `Monika`, `Akari`, `Yori`, `Rin`, `Misaki`, `Misato`, `Mitsuki`, `Kurumi`, `Ayane`, `Ayumi`, `Suzume`, `Chika`, `Ruka`, `Creditta`, `Ranpha`, `Eris`'s peers, collab cast), so `worker.py` omits Yuuki address guidance completely. |
| **Hallucinated / incomplete canon markers** | Multiple major cast | **Suzuna**: glossary lists `Senpai` / `センパイ` (**0 hits** in 119 DB comments & 2,134 story lines!), omits `ちょす～`/`ちょっす` (36×), `もにカワ` (62×), `おに〜` (48×), `〜っしょ` (149×), `わろ～` (34×). **Nephi Nela**: omits `お前さま` (124× in story!) and hiragana modern loanwords (`『はっぴーばーすでー』`, `『さぷらいず』`, `『ないすばでぃ』`, `『れしぴ』`). **Kyaru**: omits `ぶっ殺すぞ！` (60×), `あいつ` (247×), `ふふんっ♪` (59×), Kaiser-mode polite drop (`陛下` 346×), and sleepy cat-slips (`うにゃ`). |
| **Corrupted `speech_markers_jp` (`じゃな` + generic copulas)** | **55** corrupted `"じゃな"` + **74** generic-only + **59** empty (`133 / 216` weak/empty!) | Regex extraction mistook `〜じゃない` (`ではない`) for archaic `"じゃな"` on 55 characters (`Muimi`, `Ranpha`, `Eris`, `Yuki`, `Lima`, `Ruka`, `Anne`, `Io`, `Ayane`, `Arisa`, etc.); 74 more only list universal copulas (`だよ`, `ですね`, `でしょう`). |
| **Corrupted `first_person_jp` on NPCs** | **~20** NPCs (`11` with false `"余"`, `19` with `≥ 3` conflicting pronouns) | Substring mining extracted `"余"` from `余裕`, `"うち"` from `〜のうち`, `"わし"` from `かわし`/`わたし` (e.g., `Rajnikanth: ["私","うち","余"]`, `Casino King: ["オレ","オラ","ウチ"]`, `Mad Joe: ["俺","ウチ","オラ"]`, `Mauve: ["私","余","わし"]`). |
| **Boilerplate NPC voices without examples** | **49 / 51** voiced NPCs | Generic 4-word templates (`"Dry, pragmatic tone." / "Keep concise, grounded delivery."`) with `0` speech markers and `0` dialogue quotes. |
| **Unvoiced canonical solo characters** | **48** solo chars (`7` story cast + `41` `npc_name`, excl. Yuuki) | Includes active Arc 3–4 / story speakers (`Shera`, `Methuselah`, `Vee`, `Lala`, `Kaleid Phoenix`, `Faceless`, `Director Yatogami`, `Li Pucelle`, `Apostle of Eris`, `Last Dragon`, `Goddess of Woe`, `Keeper of Time`, `Labyri-Θ`, `Martha`, `Spica`, `Penpokorin`, `Kiiro`, etc.). |
| **Remaining cross-domain & corpus gaps** | `nicknames.json`, `terms.json`, `characters.json`, `AGENTS.md` | Remaining named story speakers in `D:\A\Glossary` (`真軌` 113, `澄花` 105, `なかよしＸ` 63, `エージェントV` 51, `エージェントQ` 42, `夜雲` 38, family NPCs & alt-form speakers), Mitsuki's `glossary_detail` epithet `隻眼の悪魔（ワンアイドデビル）`, missing character catchphrases/protagonist nicknames, `[2052] 騎士` `speaker_hint` wiring, and stale `docs/glossary/glossary.json` reference in `AGENTS.md`. |

---

## User Review Required

> [!IMPORTANT]
> **Schema & Consumer Compatibility Guarantee**
> All persona upgrades stay **100% compatible** with Glossary v4 (`manifest.json`) and the closed v3 validation projection (`glossary.schema.json`, `additionalProperties: false` on `character_voices`). Zero breaking changes for `Leave-it-to-Mimi`, `Misora-Editor`, `Yuni-s-Lexicon`, or existing tests.

> [!NOTE]
> **Design Decision 1 — `tools/glossary/worker.py` Speaker Payload**
> Currently `worker.py` sends `{en, pronoun, self_ref_style, tone, calls_yuuki, tl_guidance}` per active speaker in `payload()` (omitting `first_person_jp` and `speech_markers_jp`).
> - **Option A (Recommended — Zero Runtime Breaking Change):** Keep `worker.py` wire payload schema untouched, and engineer `tone` + `calls_yuuki` + `tl_guidance` to be **100% self-contained** (embedding key JP trigger cues, English voice mechanics, contrast/mode-switch rules, `Avoid:` anti-patterns, and 2 contrasting audition quotes). `first_person_jp` and `speech_markers_jp` are still thoroughly cleaned/expanded in `characters.json` for proofreaders, `untangle_desync.py`, and direct readers.
> - **Option B:** Also include compact `speech_markers_jp` in `worker.py`'s `prompt["speakers"][id]` payload (slightly increases per-speaker token cost, requires confirming `test_v4.py` / consumer expectations).

> [!NOTE]
> **Design Decision 2 — Target Persona Density vs. Context Budget**
> `worker.py` is strictly **speaker-scoped** (only active speakers in the batch enter `payload()`). Expanding each speaker's `tone` (~120–180 chars) + `tl_guidance` (~240–380 chars) adds only ~60–110 tokens per active speaker while transforming translation fidelity. Please confirm whether this dense, punchy target (~90–140 total tokens per speaker) is the right balance, or if you want even more exhaustive per-character lore notes.

> [!NOTE]
> **Design Decision 3 — Execution Waves & Scope of Newly Discovered Named Speakers**
> Should we execute **Playable + Main Cast Persona Overhaul + NPC Voice Repair** first as Wave 1 (highest immediate translation impact), followed by **Unvoiced NPCs + Newly Discovered Named Speakers + Cross-Domain Nicknames/Terms** as Wave 2 — or execute all waves together in one approved run (with a short review ballot only for ambiguous new speaker romanizations)?

---

## Proposed Changes

### High-Voltage Persona Blueprint (Applied Across `characters.json`)

Every `voice` object will follow a unified, canon-verified 5-field standard engineered so any translation LLM immediately locks onto the character's unmistakable voice and **cannot flatten them into generic prose**:

```json
"voice": {
  "key": "<stable_voice_id>",
  "first_person_jp": ["<verified boundary-checked JP pronoun(s)>"],
  "calls_yuuki": "<Canonical EN (JP) / Secondary EN (JP) — strictly mirrored with nicknames.json>",
  "speech_markers_jp": ["<distinctive TF-IDF/corpus-verified JP tics, endings, laughs, catchphrases>"],
  "tone": "<Core archetype & distinguishing hook>; <defining psychological/register contrast & mode-switch>.",
  "tl_guidance": "<Concrete EN diction, rhythm, contractions/archaisms, signature terms>. <Mode-switch trigger>. Avoid: <LLM/MTL/Crunchyroll flattening traps>. “<Baseline canon-calibrated audition quote>” / “<Contrasting mode-switch audition quote>”"
}
```

#### Concrete Before → After Blueprint Examples

| Character | Current Weak Entry | Proposed High-Contrast Canon Entry |
| :--- | :--- | :--- |
| **Kyaru (`1001`)** | `tone`: `"Classic tsundere. Defensive swerve."` | `tone`: `"Sharp-tongued, high-strung tsundere catgirl & Gourmet Guild's loud tsukkomi; swings from bossy-smug bluster and panicked lethal threats to sudden fragile sincerity (drops into nervous politeness around Kaiser)."` <br> `tl_guidance`: `"Use punchy contractions, exasperated interjections, and bossy imperatives for 〜わよ/〜なさいよ; keep comic threats (ぶっ殺すぞ → I'll murder you!) loud and flustered, never genuinely cruel. Drop bluster to quiet, vulnerable honesty when genuinely touched, and let sleepy cat-slips (うにゃ) peek through. Avoid: polite stiffness, generic valley slang, or pure meanness. “H-hey! What's it to YOU, anyway?! Keep talking and I'll blast you to kingdom come!” / “…Look, I'm only making supper 'cause I had leftovers. …And sorry for snapping earlier.”"` |
| **Suzuna (`1085`)** | `calls_yuuki`: `"Senpai / Hide-sai (ヒデサイ)"` *(hallucinated `Senpai`!)* <br> `speech_markers_jp`: generic + fake `センパイ` | `calls_yuuki`: `"Hide-sai (ヒデサイ)"` <br> `speech_markers_jp`: `["ヒデサイ", "ちょす", "ちょっす", "もにカワ", "おに〜", "マジ", "ヤバ", "超", "〜じゃん", "〜っしょ", "わろ〜", "だかんね", "ちょっち"]` <br> `tone`: `"Hyper-upbeat, warm-hearted gyaru charisma model who is a hopeless airhead at schoolwork; pro confidence on fashion and fans contrasts with goofy math panic and shy, genuine warmth around Hide-sai."` <br> `tl_guidance`: `"Keep Hide-sai verbatim (NEVER 'whiz-boy' or 'Senpai'). Render ちょす～/もにカワ/マジおにヤバ with bouncy, vowel-stretched, modern teen-gyaru enthusiasm (like, totes, crazy cute, lol~) and warm friendliness—never mean-girl snark. Keep her fashion-pro pride crisp, her study meltdowns adorably clueless, and soften the slang when she gets flustered about Hide-sai. “Chosu~! Hide-sai, that outfit is, like, crazy cute! Totally runway-ready, right?!” / “Wait, seven times eight… seven plus seven… ugh, Hide-sai, save meee, my brain's totally fried~!”"` |
| **Nephi Nela (`1013`)** | `calls_yuuki`: `"Kishi-dono (騎士殿)"` *(missing `お前さま`!)* <br> `tl_guidance`: misses kuruwa-kotoba warmth & hiragana loanwords | `calls_yuuki`: `"Kishi-dono (騎士殿) / Omae-sama / Thou (お前さま)"` <br> `speech_markers_jp`: `["〜でありんす", "〜でありんしょう", "〜ありんせん", "〜くだしゃんせ", "〜で候", "〜也", "〜喃", "〜あり申す", "騎士殿", "騎士殿や", "お前さま", "汝", "コロコロコロ", "善哉"]` <br> `tone`: `"Ancient, unflappable Demon-Princess of Gio Gehenna blending stately classical samurai diction with velvety, teasing kuruwa-kotoba (oiran) charm; lethal purgatory sovereign yet warmly protective of children and Mone."` <br> `tl_guidance`: `"Keep Kishi-dono for 騎士殿/騎士殿や; render お前さま/汝 with graceful archaic thou/thee/thy/wilt/hast and courtly inversions (pray, indeed, naught) while keeping a languid, amused, teasing warmth—never stiff robotic medieval prose. Preserve her bell-like laugh (コロコロコロ) and keep hiragana modern loanwords in quotes (『さぷらいず』 → 'surprise', 『れしぴ』 → 'recipes') as amused curiosities. Shift from chilling sovereign gravity in battle to indulgent maternal warmth with children and Mone. Avoid: modern contractions or cold aristocratic haughtiness. “By good fortune we have Kishi-dono's aid—*tee hee*, wilt thou sit right beside me?” / “Leaving a helpless child alone in this purgatory? Whatever the cause, 'tis folly most unforgivable.”"` |

---

### Component 1: Corpus-Driven Persona Extraction & Audit Tooling

#### [NEW] `tools/glossary/audit_voices.py`
A deterministic, read-only corpus analyzer & persona-quality linter targeting `D:\A\Glossary\` + `docs/glossary/characters.json`:
- **Mode 1 (`--mine-corpus D:\A\Glossary`)**: Extracts boundary-safe (zero substring false positives!) per-character evidence from all 9 story folders + `homescreen.csv` + `guildhouse.csv` + `master_cdb_derived.db`:
  - True `first_person_jp` counts (excluding compounds like `余裕`, `〜のうち`, `かわし`, `わたし`→`わし`).
  - True `calls_yuuki` counts (scanning lines addressed to `{player_name}` and `unit_comments`/`room_unit_comments`).
  - Distinctiveness-ranked (log-odds / TF-IDF) `speech_markers_jp` excluding generic copulas (`だよ`, `ですね`, `でしょう`) and fixing `〜じゃない` → `じゃな`.
  - Curated contrasting dialogue samples per character (baseline, high-emotion/combat, flustered/tender, alternate mode) saved to a research report in `D:\A\PriconneRe-TL\Reports\` for human & agent review.
- **Mode 2 (`--lint`)**: Enforces persona quality gates on `docs/glossary/characters.json`:
  - Flags playable/main-cast voices with `len(tone) < 70` or `len(tl_guidance) < 140`.
  - Flags empty `calls_yuuki` on characters who address Yuuki in DB/story.
  - Flags corrupted `"じゃな"`, false `"余"`, or generic-copula-only `speech_markers_jp`.
  - Flags missing `“...”` audition quotes in `tl_guidance`.
  - Verifies sibling-archetype uniqueness (no duplicate/template `tone` or `tl_guidance` phrasing).

---

### Component 2: Character Personas & Roster Expansion (`docs/glossary/characters.json`)

#### [MODIFY] `docs/glossary/characters.json`
Executed in structured, canon-verified waves (preserving every published ID 100%):

1. **Wave 1A — All 130 Solo Playable Characters (`units.references` owners):**
   - Deep canon persona rewrite of all 130 playable characters using corpus evidence from `D:\A\Glossary\` + `unit_profile` + `unit_comments` + `room_unit_comments`.
   - Fix all **45 empty `calls_yuuki`**, remove all corrupted `"じゃな"` / hallucinated markers (e.g., Suzuna's `センパイ`), and verify `self_ref_style` (`first_person` / `third_person_name` / `mixed`) against corpus truth.
   - Explicitly engineer **contrast pairs/clusters** so neighboring archetypes sound unmistakably distinct:
     - *Tsundere / Sharp-tongued*: **Kyaru** (loud panicked tsukkomi + smug bluster + soft trauma) vs. **Kyouka** (prim 8-year-old honor student + `Hentai Fushinsha-san`) vs. **Kaya** (hot-blooded street brawler) vs. **Tsumugi** (Rei-obsessed fashion perfectionist).
     - *Archaic / Regal / Theatrical*: **Nephi Nela** (purgatory sovereign + velvety kuruwa-kotoba tease + hiragana loanwords) vs. **Illya** (imperious ancient vampire queen ↔ pouty child form) vs. **Christina** (thrill-seeking battle-maniac aristocrat) vs. **Akino** (generous booming `Ohohoho!` heiress) vs. **Kanon** (haughty sharp-tongued aristocrat) vs. **Anna** (chuunibyou theatrics ↔ embarrassed collapse).
     - *Gyaru / High-Energy / Quirky*: **Suzuna** (warm coined-gyaru charisma model + math airhead + `Hide-sai`) vs. **Pecorine** (sunny noble glutton + `Yabai desu ne☆`) vs. **Chieru** (`Chierun~` coined-slang jokester) vs. **Makoto** (blunt loyal tomboy + easily flustered) vs. **Hiyori** (eager heroic punch-first optimist).
     - *Cool / Deadpan / Analytical*: **Neneka** (clinical deadpan mad-scientist metamorph) vs. **Sheffy** (calm restrained ice-skater ↔ Arc 2 baby-amnesia mode) vs. **Kasumi** (cool `boku` detective + `Assistant-kun`) vs. **Ameth** (exasperated snarky tough-love goddess) vs. **Rei** (stoic self-disciplined swordswoman) vs. **Wurm** (flat deadpan workaholic) vs. **Eris** (soft, ethereal, obsessively devoted alternate-Yui).
     - *Dialect / Speech-Tic / Third-Person*: **Maho** (lilting Kyoto fairytale `Ouji-han`) vs. **Kaori** (sunny Okinawan `Nankurunaisa!`) vs. **Mahiru** (folksy farm-comedian banter) vs. **Kuuka** (melodramatic third-person masochist `Do-S-san`) vs. **Miyako** (whiny ghost pudding-obsessive) vs. **Tamaki** (playful feline `nya~` shopkeeper) vs. **Lului** (sweet lisping `Kishi-shan`).
2. **Wave 1B — All 42 Non-Playable Main Cast & Story Antagonists:**
   - Upgrade all 35 existing 2-word stubs (`Kaiser Insight`, `Labyrista`, `Zane`, `Azold`, `Kariza`, `Alshat`, `Rajiraji`, `Miroku`, `Minerva`, `Freyja`, `Nova`, `Shaula`, `Chiron`, `Masaki`, `Daigo`, `Melissa`, `Emi`, `Euros`, `Ryuuji`, `Duran`, `Sumire`, `Kugel Golem`, `Sharkskin Fangmurai`, `Rai-Rai`, etc.) to full canon personas with verified `calls_yuuki`, `speech_markers_jp`, and contrasting quotes.
   - Add canon voices to the unvoiced active story cast (`Shera`, `Methuselah`, `Vee`, `Lala`, `Kaleid Phoenix`, plus `Liza Freyja` / `Liza Veda` where corpus lines confirm distinct speaking styles).
3. **Wave 2A — All 92 Named NPCs (`subtype: "npc_name"`):**
   - Clean all ~20 regex-corrupted `first_person_jp` lists (`Rajnikanth`, `Casino King`, `Mad Joe`, `Mauve`, `Maria`, `Puck`, `Kagami`, `Subaru`, `Mora`, `Count Orlok`, `Asahi`, `Daichi`, `Maristella`, `Tomie`, `Rafi`, `Anti-Beast`, `Rosemen`, `Eito`, etc.).
   - Rewrite all 51 existing boilerplate NPC voices with corpus-grounded markers, tone contrasts, and audition quotes.
   - Add voices for all remaining speaking NPCs among the 41 unvoiced `npc_name` entries (`Faceless`, `Director Yatogami`, `Li Pucelle`, `Apostle of Eris`, `Last Dragon`, `Goddess of Woe`, `Keeper of Time`, `Labyri-Θ`, `Martha`, `Spica`, `Penpokorin`, `Kiiro`, `Ghost Goushin`, `Hikoboshi`, `Victor`, `Gordon`, `Hanzou`, etc.).
4. **Wave 2B — Newly Audited Named Story Speakers (`D:\A\Glossary` Unmatched Census):**
   - Triage the non-generic named speakers (`freq ≥ 25`) missed in the prior pass (e.g., `真軌` 113, `澄花` 105, `なかよしＸ` 63, `エージェントV` 51, `エージェントQ` 42, `夜雲` 38, `闇のお姉ちゃん` 38, `大人ソノ` 41, `過去イノリ` 46, recurring family NPCs like `希留耶の母` 53, `キョウカの母` 50, `マツリの母` 48, `サレンの父親` 38), verify whether each is an alias of an existing character (e.g., `真軌` → Masaki, `過去イノリ` → Inori) or a distinct NPC, and present any ambiguous romanizations in a concise **Ballot K** before writing.

---

### Component 3: Cross-Domain Gaps (`nicknames.json`, `terms.json`, `rules.json`) & Repo Docs

#### [MODIFY] `docs/glossary/nicknames.json`
- Add verified missing `protagonist_nickname` / `catchphrase` / `title` entries (`prompt_only` or `context_gated` to prevent false masking):
  - Mitsuki's canonical `glossary_detail` epithet `隻眼の悪魔（ワンアイドデビル）` (`One-Eyed Devil`, `entity_id: 1114`).
  - Missing iconic character catchphrases & recurring addresses verified from `D:\A\Glossary` (e.g., Suzuna's `ちょっす～`/`もにカワ`, Nephi Nela's `お前さま`/`騎士殿や`, key recurring guild/character nicknames like `ペコっち`).
  - Audit `[2052] 騎士` (`speaker_hint: "Lyrael and others (personal address only)"`) and ensure every `protagonist_nickname` mirrors cleanly with `characters.json`'s `calls_yuuki` under `validate_voice_wording`.

#### [MODIFY] `docs/glossary/terms.json` & `docs/glossary/rules.json`
- Review the remaining 10 `glossary_detail` items (`効率厨`, `リア充` as `prompt_only` lore/gag entries if justified; intentionally exclude generic everyday nouns `洞窟`, `馬車`, `ゲーム`, `幽霊`, `あんパン`, `ドングリ`, `カジノ` with documented rationale) and add any high-frequency Arc 3–4 story lore terms from `D:\A\Glossary\MainStory` (e.g., `王家の装備` / `Royal Equipment` if missing, Geo-realm mechanics/factions).
- Update `rules.json` `meta.updated_at` and `protected_contexts` if any new collision guardrails emerge (keeping `meta.placeholder` and `TL_NOTE_LEAK` byte-for-byte unchanged).

#### [MODIFY] `AGENTS.md` & `.agent/rules/04-character-voices.md`
- Fix stale `docs/glossary/glossary.json` reference in `AGENTS.md` → `docs/glossary/manifest.json` (`characters.json`, etc.).
- Refresh `.agent/rules/04-character-voices.md` quick-reference matrix to match the upgraded high-contrast persona profiles (including fixing Suzuna's `センパイ` → `ヒデサイ` / `ちょす～` / `もにカワ` and adding Nephi Nela, Neneka, Ameth, Sheffy, etc.).

---

## Verification Plan

### Automated Tests
Run from repository root (`c:\[Gacha]\PriconneRe-TL`):
```powershell
python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\A\Glossary\master_cdb_derived.db
python tools/glossary/validate_glossary_history.py --base <HEAD_glossary_copy> --candidate docs/glossary
python -m unittest discover -s tools/glossary
python -m unittest discover -s .github/scripts
python tools/glossary/audit_corpus_gaps.py --db D:\A\Glossary\master_cdb_derived.db --corpus D:\A\Glossary
python tools/glossary/audit_voices.py --lint
```

### Manual & Behavioral Verification
1. **Worker Payload Replay Check**: Run `tools.glossary.worker.Assignment` across 10 diverse speakers (including `Kyaru`, `Suzuna`, `Nephi Nela`, `Neneka`, `Muimi`, `Sheffy`, `Ameth`, `Maho`, `Monika`, plus an upgraded NPC) to inspect exact `payload()` JSON, confirm `gaps == {}`, verify zero avoid-spelling warnings, and check per-speaker byte/token footprint.
2. **Side-by-Side Persona Contrast Review**: Review the final contrast table across key character clusters (tsundere, archaic/regal, gyaru/energetic, cool/deadpan, third-person/dialect) to confirm every persona reads distinctly without blurring.
3. **Cross-Program Handoff**: Publish final delivery report and consumer pin-refresh notices to `ImaterialC/A` (`PriconneRe-TL/Reports/`, `Mimi/Comms/`, `Misora/Comms/`, `Yuni-s-Lexicon/Comms/`).
