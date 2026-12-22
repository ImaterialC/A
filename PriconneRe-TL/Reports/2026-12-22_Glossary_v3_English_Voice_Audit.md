# Canonical Glossary v3 · Making character voices audible in English

22 December 2026 · Editorial audit and design proposal · No production changes

**Start with Satsuki, Maho and Mahiru.** Give the worker a sentence pattern it can imitate, the condition under which that pattern changes, and a short English example. Make the output distinguishable even after covering up names. Check which lines actually received each profile before judging the worker.

[Evidence appendix with 57 worked examples, 118 unvoiced entries and 37 English differences](2026-12-22_Glossary_v3_Voice_Evidence.md) · [Prior audit](2026-12-22_Glossary_v3_Phase1_Audit.md) · [Upgrade closure](2026-12-22_Glossary_v3_Upgrade_Closure.md) · [Coordination issue #113](https://github.com/ImaterialC/PriconneRe-TL/issues/113)

## What a translator should hear

All three speakers thank someone. Their reasons, rhythm and relationship to the listener differ. The English below is newly drafted. The linked scripts supply the evidence.

| Source and dramatic action | A flat reading | Proposed English | What carries the voice |
|---|---|---|---|
| [Satsuki, Bond 1359 L155](../../Glossary/BondStory/BondStory_1359.md#L155) · acknowledging a debt | “You too. Thanks for staying with me until the end. Sorry.” | “You too, Little-Kishi. …Much obliged for seeing it through with me. I'm sorry.” | A rough speaker briefly stands on ceremony. Let the apology stand alone. |
| [Maho, Bond 1010 L269](../../Glossary/BondStory/BondStory_1010.md#L269) · waking up | “Oh, I was asleep. Thanks for waking me up.” | “Oh my, I did doze off. How kind of you to wake me, Ouji-han♪” | A soft opening and a compliment to the listener. The musical ending is in the source. |
| [Mahiru, Bond 1033 L504](../../Glossary/BondStory/BondStory_1033.md#L504) · finding a comedy partner | “You'll do it? Thanks. Let's rehearse now.” | “You'll do it? Aw, thanks! Well then, let's get straight to rehearsin' our act!” | Echo the offer, then swing straight into shared work. One light dropped ending is enough. |

Different syntax matters more than accent spelling. For a name-free test, compare “I gave my word”, “Why, I'd be glad to” and “You bet. When do we start?” These are invented calibration fragments, only appropriate when the source means them. A plain “Yes” or a silence may already be the right translation.

### Same meaning, different delivery

Use this invented exercise in reviewer training. The source is a non-urgent request to wait briefly, without a name. Readers should hear three relationships to the listener even when a script gives no obvious catchphrase.

| Speaker | A plausible line | What to avoid |
|---|---|---|
| Satsuki | “Hold up a moment, will you?” | “Tarry awhile, thou knight.” It adds an address and courtly distance. |
| Maho | “Would you wait just a little while for me?” | “Y’all hang on now.” It relocates the speaker. |
| Mahiru | “Hang on a tick, eh?” | “Hold yer horses, pardner!” It piles on a foreign stereotype and adds a nickname. |

For a danger shout the three can converge on “Wait!” Preserve the urgency. Do not force a quota of distinctive words.

## Three problems to fix independently

1. **Missing data.** 1077 Satsuki and 1107 Mahiru have gender, self-reference and unit data but no voice. Maho 1108 has a profile. Its English adjectives and ban on rough Southern slang leave many ways to produce bland dialogue.
2. **Delivery.** Misora's inspected story resolver withholds a context-gated Maho. Mimi's inspected canonical v3 Agent path applies voice to eligible comments only. A stronger profile helps only where the right worker receives it.
3. **Conflicting evidence.** Earlier English is useful for successful rhythms and drift detection. It contains “brat Knight”, “my prince”, “pal” and “cuz”. Treat original scene meaning as primary, approved glossary spellings as constraints and the old RHS as a draft. Escalate genuine conflict instead of silently canonizing a common legacy choice.

## Pilot cards for the current schema

These are proposed objects for editorial review. Add reciprocal `voice_id` values only to 1077 and 1107, retain Maho's existing ID, gate, unit list and exclusion. No new entry IDs, schema keys, self-reference permissions, nickname enforcement or unit assignments are proposed. In each example the quoted English is a model of phrasing. Copying its content into an unrelated line is an error.

### Satsuki · rough everyday speech, old-fashioned obligations

[Bond 1359 L8–16](../../Glossary/BondStory/BondStory_1359.md#L8) moves from a challenge to concern for a ghost. [Event 5209 L44](../../Glossary/EventStory/EventStory_5209.md#L44) corrects the hand used in a formal greeting. [L257](../../Glossary/EventStory/EventStory_5209.md#L257) explicitly ties the oni to 仁義. [Home 3963](../../Glossary/homescreen.csv#L3963) values settling matters and doing right over size. Her period flavor can come from how she deals with a debt, a pledge or an affront. Keep contractions, concrete verbs and clipped orders. Reserve “I give you my word”, “much obliged” and “I'll see it paid” for the corresponding acts. Avoid generic medieval court speech, cowboy spelling and modern gang slang.

655 label rows across 17 files include 俺 105, 手前 47, ねェ 107, ねぇ 84, お前さん 27, 騎士公 54 and ござる 0. Keep she/her. 俺 conveys stance. Read 手前 in context before deciding whom it denotes. Use Little-Kishi for 騎士公 under 2050, Liza for リザ公 and Gre for グレ公 under 2074–75. No general rule for 公. Gold Ship can also use 騎士公.

```json
{
  "voice_id": "satsuki",
  "entity_id": 1077,
  "first_person_jp": ["俺"],
  "calls_yuuki": "Little-Kishi (騎士公)",
  "speech_markers_jp": ["ねェ", "ねぇ", "お前さん", "騎士公", "仁義", "あんがと"],
  "tone": "Blunt, old-school oni. Gruff in a scrape, scrupulous about debts, plain when tender.",
  "tl_guidance": "Clip orders. 'Enough skulking. Show your face.' Give vows weight. 'I give you my word.' For thanks, 'Much obliged.' No courtly thou."
}
```

| Moment | English direction |
|---|---|
| Bond 1359 L8 · 面ぁ見せな | “…Enough skulking, Little-Kishi. Show your face.” The legacy `Story/Character/Satsuki/SatsukiStories.txt` L11 ends in “Show yourself.” Restore the face-to-face challenge and address. |
| [L189](../../Glossary/BondStory/BondStory_1359.md#L189) · an unpaid favor | “That's why I can't take on another debt till I've paid this one. I'll be in hock up to my ears.” Keep the figurative debt through the punch line. |
| [L303–304](../../Glossary/BondStory/BondStory_1359.md#L303) · a vow cut short | “So I give you my word. For all I owe you, I'll spend the rest of my life—” Leave the vow unfinished. |
| [Event 5209 L573](../../Glossary/EventStory/EventStory_5209.md#L573) · quiet farewell | “I owe you. Thanks... for everything.” Keep this good existing reading from `Event/91/DemonSnowStory.txt` L562. No ornamental oath. |
| [Gacha L1121](../../Glossary/LipSync_gacha/LipSync_gacha.md#L1121) · proverb | “Better the oni you know than a god you don't.” Keep the familiar proverb's shape and the in-world contrast. |

### Maho · Kyoto-inflected courtesy and a princess's ease

[Bond 1010 L10–13](../../Glossary/BondStory/BondStory_1010.md#L10) gives Maho's own explanation. She describes the old official language of a beastfolk kingdom and a princess's duty to keep its traditions. Kyoto/Kansai is a useful linguistic cue. Keep the in-world explanation intact. Use invitations that gently leave the listener room to respond, soft repetitions, and measured corrections. Avoid a Southern US substitution, a regal decree or breathy baby talk. An assertive line must still land.

3,288 label rows across 44 files include どす 409, おくれやす 106, 王子はん 659, おおきに 82 and うち 883. These totals include label collisions. For verified 1108, keep mixed self-reference and 2005 Ouji-han. Preserve an actual self-name. Keep 101001, 110601, 116001, 123101 and 131001 separate from GuP 139301.

```json
{
  "voice_id": "maho",
  "entity_id": 1108,
  "exclude_unit_ids": [139301],
  "first_person_jp": ["うち", "ウチ", "マホ"],
  "calls_yuuki": "Ouji-han (王子はん)",
  "speech_markers_jp": ["〜どす", "〜やわ", "くるりんぱ", "マホマホ王国", "王子はん", "おくれやす"],
  "tone": "Kyoto lilt, warm fairy-tale courtesy. Gentle even when firm. No rough Southern US slang.",
  "tl_guidance": "Soften requests. 'Would you turn round for me a moment?' Thank with 'How kind of you.' Scold gently. 'Now, you really must listen.'"
}
```

| Moment | English direction |
|---|---|
| [Bond 1010 L42](../../Glossary/BondStory/BondStory_1010.md#L42) · playful request | “Hee hee. Ouji-han, Ouji-han, would you turn round for me a moment?” Preserve the repeated call. |
| [L311](../../Glossary/BondStory/BondStory_1010.md#L311) · correction | “Now, you really must listen when someone's talking to you.” Keep the obligation. No invented address. |
| [L330](../../Glossary/BondStory/BondStory_1010.md#L330) · vulnerability | “I'm all thumbs, always getting it wrong. But I do so want to help you, Ouji-han.” Put weight on the wish. |
| [Home 155](../../Glossary/homescreen.csv#L155) · explaining おぶう | `Ouji-han, Ouji-han,\nwould you care for some obuu?\nWhy, obuu means tea!` The draft borrows the word because the next clause defines it. `0_MasterDB/Units/Maho_101001.txt` L17 offers tea but loses that explanation. Keep this spelling local pending review. |

**Withhold case.** [Bond 1393 L25–32](../../Glossary/BondStory/BondStory_1393.md#L25) switches between two マホ labels without changing the displayed name. One introduces her kingdom and plush knights. The other asks about the country and observes they are stuffed toys. A file-level assignment would transfer the princess voice to the visitor. The 52 label rows containing わたし occur in Bond 1393 and Event 5216. Review identity before adding that form. Even a correct unit exclusion cannot distinguish every speaker in a mixed scene.

### Mahiru · northern warmth, sales patter and comic timing

[Bond 1128 L251–255](../../Glossary/BondStory/BondStory_1128.md#L251) explicitly connects real-world まひる to leaving Hokkaido, a regional fair, and finding material for an act. In the fantasy setting [Bond 1033 L5–9](../../Glossary/BondStory/BondStory_1033.md#L5) builds from a farm sales pitch to a comedy show. [Home 513](../../Glossary/homescreen.csv#L513) ranks bombing a joke above losing a fight. Use a neighborly invitation, an occasional “reckon”, “you bet” or a tag seeking agreement, then place the payoff last. Give a worried friend plain reassurance. Do not import an American region, a rural intelligence stereotype or a joke into every sentence.

2,098 マヒル label rows across 43 files include オラ 528, だべ 624, べさ 223, あんちゃん 248, なんまら 8 and 漫才 31. Render emphasis like なんまら through degree or stress. A べ ending can invite, assert or seek agreement. Choosing one fixed suffix for every use erases those differences.

```json
{
  "voice_id": "mahiru",
  "entity_id": 1107,
  "first_person_jp": ["オラ"],
  "calls_yuuki": "An-chan (あんちゃん)",
  "speech_markers_jp": ["だべ", "べさ", "だど", "なんまら", "あんちゃん", "漫才"],
  "tone": "Neighborly northern farm comic. Brisk sales patter, warm plain comfort, a beat before the gag.",
  "tl_guidance": "Invite with 'How about it?' or 'Reckon we can?' Save the punch line for last. For comfort, go plain. 'Don't you fret. I'm doing just fine.'"
}
```

**Decision requested at editorial review.** Prefer An-chan for あんちゃん addressed to Yuuki, pending owner ratification. It has precedent and leaves “partner” available for the actual comedy role 相方 in [Bond 1033 L20](../../Glossary/BondStory/BondStory_1033.md#L20). Until then, withhold that proposed mapping from production. Keep vocative お兄さん as Onii-san where 2087 applies, distinct from a descriptive noun. Preserve Shio-shio, Rin-rin and Lima-lima (2028–30) when present.

| Moment | English direction |
|---|---|
| Bond 1033 L5 · gathering customers | “Gather round, kids! It's your gal from the farm♪” Build momentum through the list that follows in the script. |
| [L306](../../Glossary/BondStory/BondStory_1033.md#L306) · reassurance | “Mm. Thanks. Aw, don't look so worried. I'm doing just fine.” No performance here. |
| [L498–500](../../Glossary/BondStory/BondStory_1033.md#L498) · deliberately bad farming pun | “…Second moo, so that makes… A two-moo harvest! …What am I even saying? That's no comeback.” Preserve two moos, the crop joke and self-critique. A better joke that succeeds would break the scene. Translate separate keys separately. |
| [Event 5061 L557](../../Glossary/EventStory/EventStory_5061.md#L557) · なんまらいい子 | “But Lima-lima's an absolute sweetheart.” Let the ordinary name with honorific later in the same line remain distinct. |
| [Home 514](../../Glossary/homescreen.csv#L514) · ウマい / ウマ | `Good milk, An-chan? You bet!\nBut don't go betting on a horse—\nit was a cow that gave it!` The wager bridges taste and horse. The old “Moo-ve on over” loses the horse. |
| [Home 516](../../Glossary/homescreen.csv#L516) · ネタ / 寝た | `An-chan, let's dream up\nsome new jokes together!\nJust give me two more hours to dream…\nKidding!` Preserve the sleep, two hours and playful retraction. The “cuz” riff in `0_MasterDB/Units/Mahiru_103301.txt` L21 loses them. |

The home examples show the source's literal `\n` layout. Apply the actual target's newline contract during export. A declared comment field that strips RHS breaks needs its own rendering. These examples still need editorial approval before use as XUnity replacements.

## Findings across the complete snapshot

The [pinned glossary](https://github.com/ImaterialC/PriconneRe-TL/blob/d05f67ecd1753370a01544fe066c60825f6d16ce/docs/glossary/glossary.json) contains 434 active entries. All were screened. The following presence check includes primary surfaces and explicit JP aliases anywhere in the extracted Markdown or CSV source text. This can include labels, outlines, headings, unrelated substrings and namesakes.

| Category | Active | JP present | Standalone EN candidate | At least one differing RHS |
|---|---:|---:|---:|---:|
| Character including 15 linked forms | 190 | 190 | 181 | 10 |
| Nickname | 96 | 96 | 15 | 6 |
| Guild | 26 | 26 | 25 | 6 |
| Term | 60 | 60 | 29 | 14 |
| Scoped variant | 62 | 58 | 9 | 1 |
| **Total** | **434** | **430** | **259** | **37** |

- **Four absences explained by surface width.** 5001, 5006, 5027 and 5037 use ASCII `&`. The corresponding group characters 1140–43 and DB units 180901, 181001, 181101 and 180701 use `＆`. Keep display contexts separate. A global width fold would blur different entries.
- **Review first.** 1041 Kaiser Insight / Omniscient Kaiser, 1172 Sharkskin Fangmurai / Samehada Kenzou, 3022 Bandy Sisters / Bundy Sisters and 4040 Brisa Valley / Brisa Canyon warrant contextual decisions. Memory Shard / Memory Shards and shortened facility labels show why a mass rewrite is inappropriate. The [37-row ledger](2026-12-22_Glossary_v3_Voice_Evidence.md#standalone-english-differences) links each first differing candidate.
- **Modes.** 218 auto, 28 context-gated, 62 scoped, 58 explicit prompt-only and 68 with mode omitted. Apply the contract's prompt-only default for the latter. A voice example cannot promote a hint to a protected match.

### Speaker coverage and data quality

175 canonical character entries have 57 linked profiles and 118 without one. 136 have explicit self-reference style (114 first person, 12 self-name, 10 mixed). The other 39 include collectives and the player. Missing style is a review question, never permission to drop a token.

162 of 175 primary labels occur. Of 254,549 matching label rows, 152,365 fall under 56 profiled names and 102,184 under names without a profile. This is a volume estimate. Kaiser Insight's primary name misses 1,353 覇瞳皇帝 rows. Anna's nickname シュテッヒパルム adds a separate 2,200-row review pool. Also inspect [刹鬼](../../Glossary/BondStory/BondStory_1359.md#L364) (50), [真歩](../../Glossary/BondStory/BondStory_1010.md#L216) (309) and [まひる](../../Glossary/BondStory/BondStory_1033.md#L191) (301). Shared mannerisms are leads for reviewing real-world scenes. Keep identity, reveal status and scene register separate.

| Priority | Evidence | Recommended action |
|---|---|---|
| Contradictory address | Lului's calls and guidance allow Knight-shan. Entry 2049 explicitly forbids it at error level. 66 Lului rows contain 騎士しゃん. | Keep only Kishi-shan in both fields. A lisp does not license a different stem. |
| Inconsistent address | Kururu and Tia give Hero for ヒーローさん. 2011 gives Hero-san, warning tier, with Kururu as hint. 142 Kururu rows and zero primary Tia rows contain this surface. | Use Hero-san for the actual match. Recheck whether Tia's profile should mention it at all. No invented address. |
| Overbroad wording | “Always” in a profile can cause an extra Aruji-sama or Kishi-kun. Several entries use `{playername}` in examples while the corpus also uses `{player_name}`. | Scope the instruction to a present matching address and referent. Copy the actual placeholder byte for byte. |
| First-person cue mismatch | [Kasumi](../../Glossary/BondStory/BondStory_1014.md#L6) ボク/僕 both zero, 私 567. [Suzuna](../../Glossary/BondStory/BondStory_1016.md#L14) アタイ zero, うち 651. [Chloe](../../Glossary/BondStory/BondStory_1108.md#L15) あたし zero, うち 329. [Labyrista](../../Glossary/BondStory/BondStory_1067.md#L602) 私 zero, アタシ 426. | Reconcile actual first-person uses across contexts, including quotes and alternate personas, before replacing any lists. |
| Missing common forms | [Yuni](../../Glossary/BondStory/BondStory_1110.md#L15) ぼく 608, [Nanaka](../../Glossary/BondStory/BondStory_1013.md#L19) 私 264, [Hatsune](../../Glossary/BondStory/BondStory_1012.md#L64) 私 350. Also review Pecorine わたし, Kaori 私, Rino 私, Christina ワタシ and Vikala あたし. | Cue lists are descriptive. Changing `self_ref_style` can affect verification under `CONTRACT.md` section 4 and requires a separate decision. |

### Where earlier translations pull the worker off course

| Character | Story occurrences with literal candidate | Home and room occurrences with candidate | Distinct candidate EN rows for story address | For comment address |
|---|---:|---:|---|---|
| Satsuki | 630/655 | 27/27 | 26/52 Little-Kishi, 25/52 brat Knight ignoring case | 8/8 Little-Kishi |
| Maho | 791/3,288 | 102/146 | 0/69 Ouji-han | 10/70 Ouji-han |
| Mahiru | 544/2,098 | 30/32 | 8/88 An-chan, 52/88 contain partner ignoring case | 0/15 An-chan |

The address counts select 騎士公, 王子はん and あんちゃん in the respective source bodies, then deduplicate matched English by file and line. Exact English substring casing applies except where stated. They measure potential inconsistency in translation memory. They cannot identify which system authored an RHS, show what won at runtime, or establish how often current workers fail.

## Deliver the right example to the right line

The [v3 schema](https://github.com/ImaterialC/PriconneRe-TL/blob/d05f67ecd1753370a01544fe066c60825f6d16ce/docs/glossary/glossary.schema.json#L150-L185) closes voice objects to additional properties. The [behavioral contract](https://github.com/ImaterialC/PriconneRe-TL/blob/d05f67ecd1753370a01544fe066c60825f6d16ce/docs/glossary/CONTRACT.md) separates identity, display, masking, verification, trust and snapshot binding. The following observations come from local consumer revisions. Actual deployed versions and worker packets were not observed.

**Misora-Editor at 15bfa9f9.** [Story context](https://github.com/ImaterialC/Misora-Editor/blob/15bfa9f9d6daf3f3e483614e428ed67b67b279af/core/glossary_plugin/context.py#L399-L441) requires auto surfaces and canonical mode on this branch. Maho and Quria are context-gated. The separate verified-evidence route needs a demonstrated caller for the target workflow. Keep ambiguity intact. [Prompt projection](https://github.com/ImaterialC/Misora-Editor/blob/15bfa9f9d6daf3f3e483614e428ed67b67b279af/core/glossary_plugin/prompt_builder.py#L270-L322) requires authorized evidence and bounds calls to 40 characters, tone to 100 and guidance to 160. It takes up to four first-person cues of 16 characters and six markers of 20. The optional budget can omit entire rows.

**35/57 profiles exceed a prose limit** before cleaning, with 27 long guidance fields, 27 long tones and four long calls, overlapping. Nephi Nela and Homare have seven markers apiece. Put the essential English move first. Keep existing explicit terms, exceptions and role switches during compression. Check the final serialized text after sanitation and budgeting. The concurrent [Story CLI v2 plan](https://github.com/ImaterialC/A/blob/c9e090fdec940965537e1f8fc85d5c77e4cee52e/Misora/Plans/2026-12-22_STORY_CLI_V2_Overhaul_Plan.md) proposes full profiles per episode. Treat that as a design target. Even with a full profile, attach eligibility to individual lines, especially in mixed scenes.

**Leave-it-to-Mimi at 62b33dc5.** The [v3 splitter](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/62b33dc5135a29876789a653679554215f7bcf72/src/mimi/workpack/splitter.py#L787) sets `speaker_profile` to null. The Agent [manifest](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/62b33dc5135a29876789a653679554215f7bcf72/src/mimi/ops/manifest.py#L149-L194) separately resolves unique owners from explicit `db_ref` for the configured canonical v3 file. It checks `SINGLE_UNIT`, `unit_comments.description` or `room_unit_comments.description`, primary and raw owner evidence, exclusions and linked rows. The [packet](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/62b33dc5135a29876789a653679554215f7bcf72/src/mimi/ops/manifest.py#L274-L318) projects name, calls, tone and guidance. The [protocol](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/62b33dc5135a29876789a653679554215f7bcf72/src/mimi/ops/protocol.py#L86) limits use to `voice=true`. Hence the shared useful fields must stand alone without the JP cue arrays. Never infer an entire packet's voice from one eligible row.

**Unit reach.** Across all canonical characters, 142 distinct explicit units have no competing owner in this snapshot. The 57 profiles account for 61 units and 1,824 of 14,032 home and room CSV records before eligibility checks. Satsuki 135901 and Mahiru 103301 could add 27 and 32 records respectively. Maho's five listed units already account for 146. Actual workpack eligibility remains unverified.

Comparing the part of `unit_profile.unit_name` before the first full-width opening parenthesis to primary character names surfaces 136 additional unit candidates for 45 voiced characters after excluding declared exclusions. They account for 3,809 CSV rows. Within the earlier 15-profile Wave 1 the figures are seven characters, 14 units and 402 rows. Review them individually for same person, actual speaker and register. Mahiru's additional Ranger 112801 and Christmas 119201 (28 + 30 records) sit outside that voiced count. Confirm relationship and sample dialogue before changing unit links. Keep distinct collab cases such as Rin 112501 versus 102601 separate. An exclusion can only veto.

### Proposed worker instruction

Put this in the consumer's trusted instructions. Pass sanitized profile text as bounded, delimited reference data under existing trust rules. A glossary field must never act as executable instructions.

> Translate the current source and its speech act. Preserve the target format, protected tokens, approved spellings, names, addressees, and meaning. Use only the voice authorized for this row. Borrow the example's rhythm, sentence shape or degree of courtesy when it fits. Never import its facts, names, jokes or punctuation. Let urgency, grief, embarrassment and quoted speech change the delivery. A plain short response may stay plain. On a distinctive line, silently check whether another character could say the exact same English. If so, revise the phrasing once using a cue supported by this line. Return only the requested translation format.

**Production order**

1. Pin the glossary bytes, consumer profile, source and prompt version for a session. Check structural and semantic validation, trusted provenance and reciprocal links. Keep the original snapshot for verification or require an explicit new export.
2. Resolve speaker and each referent independently. A self-name, nickname, family term, player token or display override alone cannot prove the speaker. Preserve the original LHS and any protected token in masked work. After restoration check honorifics, `%3D`, tags, placeholders, literal newlines, symbols and the relevant regex constraints. A reference example must never bypass verification.
3. Project one card per eligible speaker plus the row-to-speaker mapping. For an unresolved row, narration, UI, a shared key, or a conflicting group, omit identity-dependent voice. Translate visible register locally. Where a repeated XUnity key must serve multiple people, choose wording compatible with all verified uses. Never infer a scene from neighboring dump rows.
4. Record counts of eligible, missing profile, excluded, unknown, budget-omitted, truncated and delivered rows by snapshot and speaker. Inspect the actual payload on a controlled sample. Record only aggregate counts and fixture IDs in reports. Evaluate worker quality separately on delivered rows and across the whole eligible set.

### When a longer resource earns its cost

Use the short existing fields now. Keep longer scene examples in human-reviewed documentation with episode, line, register, speaker evidence and intended English effect. The appendix is a review aid. Do not make consumers scrape Markdown or ship a second unsynchronized dictionary.

If short cards fail on register switches or recurring puns, propose an optional, versioned example resource through #113. Key it by stable entity and voice ID plus glossary digest, record source reference, applicability, approved English, forbidden overreach and revision. Retrieve at most one compatible example per eligible line. Match the speaker first, then speech act, addressee and register. Omit the example on mismatch. Require validation, trust, size limits, digest binding, declared capability, explicit handling of unsupported versions and new conformance cases. A structured schema extension or changed identity or verification behavior needs coordinated version review. This audit changes none of the locked behavior.

## Rollout and acceptance

| Stage | Work and decision |
|---|---|
| 1 · Repair contradictory instructions | Resolve Lului and Hero-san first. Check all 57 short drafts against the original voices and nickname records. Preserve explicit shift conditions, including Vikala, Saren, Kaiser Insight and Sheffy. Review the An-chan proposal separately. |
| 2 · Pilot without changing the contract | Add two reciprocal links and compact Maho once approved. Validate schema, supported data, history and DB against the pinned base. Show the actual serialized card and withheld cases in each consumer, including stale-session behavior. Withhold a rollout where delivery cannot be demonstrated. |
| 3 · Expand by risk and volume | Start with Creditta (2,553), Monika (2,539), Ruka (2,398), Eriko (2,373), Tomo (2,368) and Yukari (2,254). Give special priority to unresolved distinctive voices and current work queues even at lower volume. Review real-world forms separately. For every new voice collect ordinary, stressed, tender and counterexample lines from multiple scenes, including a comment where available. |
| 4 · Reconcile legacy EN separately | Read the matched key in context, check competing literals and regex behavior, then review exact RHS edits independently. Keep existing strong localizations. No bulk replacement from substring counts. |

**First three expansion examples.** [Creditta](../../Glossary/BondStory/BondStory_1180.md#L5) starts in possession and ends in a howl, “My… my Creditta Towerrrr?!” [Monika](../../Glossary/BondStory/BondStory_1008.md#L241) names the offense before issuing the order, “How dare you treat common property as your own! Get back here at once!” [Ruka](../../Glossary/BondStory/BondStory_1056.md#L6) makes leisure sound like a perfectly sensible decision, “Yaaawn… Fine day like this, might as well have a nap.” These are starting hypotheses for scene review.

**Proposed evaluation, still unrun.** Freeze 12 unseen lines per pilot, three each for ordinary interaction, characteristic register or comedy, vulnerability and urgency. Include both story and comment inputs where justified. Reserve 12 controls for shared keys, narration, UI, other speakers, GuP Maho and ambiguous labels. Keep examples and near-duplicates out of evaluation. Blindly compare the same model and settings across current delivery, compact cards only, then compact cards with the trusted instruction. Change no other prompt material. Where the current resolver withholds a line, measure abstention separately. Never force a verified label in production for the experiment.

Have two bilingual reviewers independently score meaning and lore, voice, restraint and naturalness from 0 (wrong) to 2 (strong). Adjudicate disagreements against the script. For a second read, hide names, catchphrases and topic giveaways on comparable speech acts. Ask who could have spoken the line and allow “indistinguishable”. Check that reviewers recognize the sentence shape without relying on a nickname.

**Proposed release bar for each 12-line pilot, subject to owner review.** Require zero critical meaning, identity, token or syntax regressions, no leakage on all 12 controls, and no drop in meaning or naturalness. Require at least 8 of 12 blind voice preferences for the candidate over baseline with ties counted separately. Report omissions, ties, harm and sample size per speaker. A failed delivery gate calls for consumer work. A delivered but generic line calls for editorial revision. This small trial informs a decision and cannot establish general model reliability.

## Evidence and limits

- Source [master d05f67ec](https://github.com/ImaterialC/PriconneRe-TL/tree/d05f67ecd1753370a01544fe066c60825f6d16ce) was read from an external Git archive. Glossary blob `1e1fb5424ba224c678fd3ed39d5250521fe987f3`. [A corpus aa26565e](https://github.com/ImaterialC/A/tree/aa26565ec43e892228289d23ad7153f9db126092/Glossary) tree `1dcb94841b2a47f4ccc2197c38b77dc02f6d481a`. DB SHA-256 `5164C01FDEEC1A51C524943AEF17FB76D9BC6239EA418FD9446DC2791333C562`. Read-only profile query over 362 units. The archive copy of the validator passed with 434 entries, 57 voices and 10 suffix slots.
- Presence scan across 709 extracted Markdown files plus the source_text field in three CSVs (9,373 guildhouse, 4,659 homescreen, 8,273 profile UI). Excluded the redundant ZIP. Story census uses only `*Story/*.md` and `Prologue/*.md`, 703 files, 411,414 physical lines, 355,170 label-shaped rows and 4,105 distinct labels. UTF-8 with optional BOM, one-based physical lines, pattern `^([^#\[\s:][^:]{0,79}): (.+)`. Match primary JP exactly and count each body once per substring. Repeated scripts, embedded speech, headings that look like labels and name collisions can skew counts. CSV references count the header as row one.
- Literal scan across 1,973 tracked `src/BepInEx/Translation/en/Text/**/*.txt` files. Skip blank, `//` and `#` lines. Separate 2,449 `r:` and 346 `sr:` rows. Split once at the first `=`, require two nonempty sides, retain 234,849 candidate rows. Remove whitespace and literal `\n` only from both source and lookup key. For standalone comparisons use each primary JP and explicit alias versus whole normalized keys, compare untrimmed RHS to stored EN. No lookup simulation, regex execution, whitespace-alias precedence, decoded escape parity or proof that a key is untranslated.
- **Dry run of the three JSON drafts.** In a temporary copy only, replace Maho's object, append Satsuki and Mahiru, and set their reciprocal voice links. No other content changes. Schema, supported-data and DB validation passed with 434 entries, 59 voices and 10 slots. History exited 0 with precisely two review findings for the 1077 and 1107 voice links. This is a structural check. Editorial acceptance, including An-chan, is still open. Calls / tone / guidance lengths are 18 / 84 / 132 for Satsuki, 15 / 88 / 131 for Maho and 15 / 94 / 139 for Mahiru.
- Validation commands from the extracted source root follow. The temporary candidate is called `pilot.json`. No production data edits, consumer changes, worker trials, test suite, CI or runtime validation were performed. This is a complete mechanical screen at the stated scope with selected close readings. The remaining semantic review is explicit in the appendix.

```powershell
py -3.12 -B tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\A\Glossary\master_cdb_derived.db
py -3.12 -B tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\A\Glossary\master_cdb_derived.db --glossary pilot.json
py -3.12 -B tools/glossary/validate_glossary_history.py --base docs/glossary/glossary.json --candidate pilot.json
```
