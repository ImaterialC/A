# Yuni's Lexicon · YL-01 completeness audit · 2026-12-29

**Hold public deployment of the local preview.** The expansion fits the current catalog reader. It cannot repair missing profile content, identity routing or artwork by itself. This review changed no application files, source data, release settings or Discord messages.

## Profile correction and Global scope · 2026-12-30

**The story header has full English coverage.** The earlier 170/358 figure measures populated self-introduction rows after excluding obvious placeholders. It should never be used as the English completion rate or the coverage of the story header.

Rechecked Yuni c09a301 with its pinned roster resolver, the same JP master and the local English TXT at [PriconneRe-TL 2622d355](https://github.com/ImaterialC/PriconneRe-TL/tree/2622d355d2c760680676dd59ca5740d082c930a3). Remote master now points to this expansion commit. Yuni's build pin and preview remain unchanged. The earlier remote observation below is historical.

| Source | English matches including Yuni's Character fallback | Relationship to base character |
|---|---:|---|
| `unit_profile.catch_copy` · short story header | 358/358 rows, 135/135 unique texts | 223/224 individual variants match |
| `unit_profile.self_text` · longer first-person profile line | 170/170 substantive rows, 47/47 unique texts | All 123 substantive individual variants repeat their base text |
| `unit_data.comment` · unit-specific description | 357/358 rows | All 224 individual variants differ from their base |

The supplied Kokkoro screenshot matches [Profiles.txt line 120](https://github.com/ImaterialC/PriconneRe-TL/blob/2622d355d2c760680676dd59ca5740d082c930a3/src/BepInEx/Translation/en/Text/0_MasterDB/Profiles.txt#L120) exactly. Six of seven Kokkoro units share this header. The only exception across the entire individual roster is #137601 (嚮導幼君), with [line 48](https://github.com/ImaterialC/PriconneRe-TL/blob/2622d355d2c760680676dd59ca5740d082c930a3/src/BepInEx/Translation/en/Text/0_MasterDB/Profiles.txt#L48). All seven share the same self text at line 160. Local interop metadata distinguishes both fields and exposes catchCopyLabel and catchCopyText on PartsStoryCharacterPlate. No live client trace established where or whether self_text appears in an episode.

Of the 101 blank individual variant self texts, 61 have blank bases, 25 have a test placeholder, four have an unknown marker and 11 have substantive base text. The other 76 blanks are 71 bases and five groups. Repeated strings are stored explicitly. Blanks alone do not establish deduplication or an intended fallback. Recommend showing the header on every card, keeping comments unit-specific, and presenting self text once per base with a source label if linked from a variant. Preserve raw states in audit mode. Exclude blanks and placeholders from translation debt.

**Official Global is optional.** The owner designated the 20220510 archive as the preferred source. Its masterdata_master_0003.cdb was located but its records were not verified. Do not infer language, completeness or the applicable release from folder dates. A separate read-only cross-check against 20230330/redive_en_mask.db found 115 unit_profile rows, including 84 blank self texts. Its three Kokkoro profiles have the same story header and blank self text. The archive has 114 matching profile IDs in the current roster and 115 matching unit_data IDs. These overlaps are research leads only. Do not replace the designated archive, infer official spellings from avoid, or make 100% Global coverage a release requirement. Keep unverified entries blank and attach evidence to confirmed names.

## Evidence and boundaries

- Reviewed the [expansion notice](../Comms/2026-12-29_Glossary_v4_Expansion_Notice.md), [maintenance report](../../PriconneRe-TL/Reports/2026-12-29_Glossary_v4_Expansion_Complete.md), [community contract](https://github.com/ImaterialC/Yuni-s-Lexicon/blob/c09a301782e1ae170332a1063cf1a4aa99a25bf7/docs/COMMUNITY.md) and [publication plan](../Plans/discord-publication.md). Source delivery has advanced since the previous handover. Yuni local and remote HEAD matched [c09a301](https://github.com/ImaterialC/Yuni-s-Lexicon/tree/c09a301782e1ae170332a1063cf1a4aa99a25bf7), including tools and web files.
- The existing HTML was generated at 2026-12-29 15:54:16 UTC. Its glossary payload matches the nine domains and manifest on [remote master b8de1bd1](https://github.com/ImaterialC/PriconneRe-TL/tree/b8de1bd1784a531ba7f7151ce1aa774cea5cc9f6/docs/glossary), although [the builder](https://github.com/ImaterialC/Yuni-s-Lexicon/blob/c09a301782e1ae170332a1063cf1a4aa99a25bf7/tools/build_catalog.py#L17) pins 89f94f1. Updating to b8de1bd1 alone changes no glossary data.
- During review the expansion moved from local edits into PriconneRe-TL commit `2622d355d2c760680676dd59ca5740d082c930a3`. Remote master still reported b8de1bd1 at the audit cutoff. Recheck before promoting. Both master DB copies had SHA-256 `de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d`.
- Playwright/Chrome opened the existing HTML and an in-memory candidate on loopback. The candidate used the expanded domains, existing reader, regenerated roster and local icons, preserving the existing translation and effect payload. A separate in-memory load from 2622d355 confirmed the same glossary. The candidate was never written over the preview. Desktop checks expanded each row, selected Profile on reference units, exercised filters and searched IDs. At width 390 the four expanded character, story, location and term lists had no document-level horizontal overflow. The temporary server returned 404 for favicon.ico. The review did not visually validate every card, asset or translation.

## Glossary and navigation

| Evidence | Existing | Candidate |
|---|---:|---:|
| Glossary character records | 194 | 367 |
| Reference characters | 129 | 129 |
| Alternate cards including 5 groups | 229 | 229 |
| NPCs & Story rows | 45 | 135 |
| NPCs only filter | 2 | 92 |
| Story entries with Appears in notes | 0 | 90 |
| Locations | 4 | 133 |
| Terms | 56 | 117 |
| Nicknames in audit payload | 100 | 111 |
| Guilds in audit payload | 26 | 26 |

The 367 records split into 129 playable identities, 135 story identities, 98 linked names and 5 group identities. All 83 new names appeared under their owners. Searching 1285 returned one owner. The Real / alias filter combines several kinds of name records. There is no dedicated real-world subtype filter. The 90 new notes are visible and searchable as free text, without separate appearance badges. Two legacy NPCs lack this prefix. No pagination exists. The browser rendered all 133 locations and 117 terms.

All 12 moved IDs survived in locations (4023, 4029, 4030, 4037, 4039, 4040, 4048, 4052, 4054, 4056, 4059, 4060). Search 4023 returned one location and zero terms. Dual-role guilds 3004, 3013, 3015, 3016 and 3023 stay in the guild audit. Add links from Locations without duplicating canonical records. Wurm 1006 retains Wyrm as an avoid spelling. The full 40-decision ballot was not independently adjudicated.

All 129 reference cards displayed translation guidance and tone. 85 had Calls Yuuki and 24 had Notes. The other 43 character-domain Calls Yuuki values belong to story identities. Do not fabricate missing voice guidance.

## Profile findings

1. **Real Name is disconnected from identity.** The [profile renderer](https://github.com/ImaterialC/Yuni-s-Lexicon/blob/c09a301782e1ae170332a1063cf1a4aa99a25bf7/web/catalog.js#L291-L332) uses card background and unlock names. The separate name panel sees DB names for 106 reference characters. Only 52 reference profiles showed Real Name. The other 54 include Kyaru, Pecorine and Kokkoro. Of 224 individual variants, 217 have owners with DB names. Only three variants displayed a Real Name field, all spurious labels on Pecorine costume variants caused by a kana difference between ぺ and ペ (111801, 121001, 180401). Use reviewed identity links, separate full names from given names and preserve the JP evidence. Respect the contract that comment sources alone cannot prove a display identity. Link group members separately.
2. **Roster selection and profile availability.** The DB has 364 profile rows. The five-table roster join retains 358. Missing background and unlock rows exclude 110201, 123401, 427101, 900103, 906601 and 928801. Classify separately before exposing any. For instance 427101 has differing profile and unit display names. No NPC/Story row has a Profile tab. All 358 roster profiles render, with Glossary initially selected on base entries.
3. **Self-introductions.** All 358 roster cards have a catchphrase and unit comment. Only 170 have self text beyond empty or obvious placeholders. Of 177 blanks, 71 are reference units, 101 variants and 5 groups. Nine reference cards render the literal placeholder `test` (101401, 101501, 102601, 103601, 103701, 104401, 105401, 105501, 105601). Two carry unknown markers `？？？` (100501, 104701). That leaves 47/129 base, 123/224 individual variants and 0/5 groups with substantive self text by this mechanical check. Label missing and withheld states separately. Never silently copy another costume's introduction.
4. **Special fields.** Four override records (141001, 141101, 141201, 141301) replace the ordinary fact list with six custom fields each. Preserve that in-game presentation and make omitted source fields inspectable in audit mode. All five group records lack several individual measurements. Show member links instead of inferred group measurements.
5. **English coverage.** Literal lookup finds 358/358 catchphrases, 357/358 comments and 170/181 nonempty introductions. Thus 885/897 did not measure complete profiles. The remaining comment is Iroha (Christmas) 142001. Aglaia 140901 lacks a unique race translation in the imported TXT lookup, while expanded term 4219 supplies Spirit. Use provenance-aware fallback after review. Two local TXT values differ from the HTML, a Neneka comment and the race now translated as Oni (4210). No inference about runtime regex coverage.

## Artwork and skills

| Cohort | Embedded portrait | No matching JP unit/enemy row | Matching row but no expected PNG |
|---|---:|---:|---:|
| Current NPCs & Story | 14/45 | 30 | 1 |
| Expanded NPCs & Story | 21/135 | 112 | 2 |
| Expanded NPCs only (subset) | 8/92 | 82 | 2 |

[The lookup](https://github.com/ImaterialC/Yuni-s-Lexicon/blob/c09a301782e1ae170332a1063cf1a4aa99a25bf7/tools/build_catalog.py#L173-L230) searches unit_data and unit_enemy_data by exact Japanese name and uses the first matching unit icon. Skull Father 1139 and Penpokorin 1200 have candidate IDs but no expected unit PNG. Miroku, Freyja and Anti-Beast have multiple byte-distinct PNGs, requiring review. A separate story backlog directory contains 1,678 PNGs, 1,172 filenames absent from the unit icon directory. These are leads only. No verified mapping from those files to missing NPCs was established. Use explicit speaker-to-art evidence and a reviewed mapping, record ambiguity, preserve initials and review publication rights.

The preview embeds local image data. A live CDN fetch was not tested. The HTML includes 358/358 unit images and 38/38 skill icon types. Search 1087022 selected Paw-Paw Charge++ in the candidate. 2,387/2,397 skill slots have effect mappings. The ten missing special slots are 1016101, 1016111, 1016121, 1018101, 1089101, 1144101, 1158103, 1220101, 1311101 and 1349102. Verify whether each has an independent in-game popup. The name and description literal matches were 2,374/2,391 and 2,384/2,387 nonempty values. Runtime battle values remain unresolved by design.

## Release priorities

1. Confirm the approved upstream revision, rebuild with a recorded source revision per input and verify glossary, TXT, master DB, Mimi and artwork independently. A glossary-only trigger misses other input changes.
2. Repair Real Name routing, placeholder handling, override visibility, and story profile eligibility. Track missing-source and missing-translation counts separately. Review the three ambiguous portraits first, then research backlog mappings.
3. Keep Official Global evidence separate from avoid. The column currently always displays a dash. Votes and suggestions reset on reload. No shared ballots, Discord commands, automatic sync workflow, or public-only builder were found in this Yuni tree. External service configuration was not inspected.
4. Before publication generate a public allowlist, exclude embedded private data, validate asset permissions, disable simulated voting on public pages, and verify deployment before any Discord announcement. The preview embeds the complete audit payload even when UI sections are collapsed.
