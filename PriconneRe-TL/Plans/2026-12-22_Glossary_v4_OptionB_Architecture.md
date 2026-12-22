# Canonical Glossary v4 | Native multi-file architecture

**Approved by the project owner as the final Option B architecture.** Approval covers the design only. Implementation requires a separate request.

Give a translator just the names, terms and voice guidance needed for the current task. Keep each editorial decision in one place and derive seasonal unit membership from the game database whenever it changes.

**Owner decision.** [Option B](2026-12-22_Glossary_v4_OptionB_Charter.md) stands. Mimi and Misora are experimental and will restart from scratch. This supersedes the downstream migration assumptions in the original charter. Their existing formats, sessions, code paths and release schedules impose no requirements on v4. The restart applies to those applications. PriconneRe-TL still owns the published translations, IDs and their history.

## In scope

- Separate unrelated domains under `PriconneRe-TL/docs/glossary/`. The files themselves are canonical. There is no compiled monolith to distribute or edit.
- Put optional voice guidance on the character it belongs to. Give aliases and forms of address one clear target when the target is known.
- **Owner decision on collaborations.** Give distinct crossover characters their own canonical IDs and voice guidance based on their original dialogue. Include Rin Shibuya (Deremas) and Maho Nishizumi (GuP) in v4. Apply the same policy to future collaborations. A new costume for the same person reuses that person's record.
- Derive seasonal ownership from `master_cdb_derived.db`, including Anna `113201` and Nephi Nela `138201`. Remove manually maintained seasonal lists.
- **Owner decision on new costumes.** When the DB identifies a single character reliably, use that character’s voice for their dialogue even if the costume name has no approved translation. Flag only the new costume name.
- Define what a new reader can learn from the data and what evidence a translation task needs before using it. Leave each future application's workflow and implementation to its own design.

## Post-translation fixer

**Automatic correction + flag** is the agreed policy. Apply corrections that the source and glossary prove. Flag uncertain cases with the line ID and reason, leave the uncertain text intact and continue with independent lines. The fixer never requests an automatic AI retry.

**Fixer behavior.** Run a local check before accepting each result. Reuse the original source matches and approved glossary spellings.

- **Restore and verify.** Check protected tokens against the original substitution ledger and restore valid names and suffixes using the [existing restoration logic](https://github.com/ImaterialC/PriconneRe-TL/blob/4138fa240ba509d5d7ef4252053a40d3521afe84/tools/glossary/glossary_placeholder.py#L506). Restrict duplicate suffix cleanup to the confirmed occurrence and preserve distinct layered honorifics. A missing required token, damaged tag or changed key holds the affected output. Do not guess where a lost token belongs.
- **Correct only a proven spelling error.** For an unprotected name, require a specific source match, a unique corresponding span in the translation, an approved correction and no competing interpretation. For example, a standalone name field キャル rendered as Karyl can become Kyaru. Change only that span in the translated value. Skip protected syntax and regex rules. Keep a short before/after record, check the result again, and verify during testing that rerunning the fixer leaves the result unchanged.
- **Leave uncertain wording intact.** Flag ambiguous names, deliberate misnamings or suspected errors in meaning and tone for review when detected. Do not insert a missing name just because a speaker used a pronoun. A mechanical pass cannot guarantee the meaning or voice of every translation.

At `4138fa24`, six case-folded strings in `avoid` correspond to more than one approved English form. For example, “Big Brother” has five possible replacements. Yuki and Yuuki are each valid names and each appears in the other's `avoid` list. Treat `avoid` as a diagnostic, never as a global replacement table.

## Approved design

### What a worker receives

| Task | Information to return | Keep out of context |
|---|---|---|
| Check a location | Matching place names, approved spelling and relevant cautions | Character biographies, voices and unit data |
| Translate an identified line by Anna | Anna's name, relevant speech guidance, applicable terms and forms of address | Other characters' voice profiles |
| Translate a unit name | Approved display, or the approved base and an unresolved costume label for review | Speaker guidance |
| Translate a generic NPC line | Source wording, register and applicable terms | Invented lore or a warning just because there is no profile |
| Translate a line with conflicting attribution | Safe terms and any reliable source cues | Competing or guessed personas |

A program may read more data than the worker receives. For unrestricted text, consider every eligible match and exclusion before selecting what to show. Narrowing too early can hide a competing name. A mention alone does not identify a speaker. A display name alone cannot establish ownership or authorize self-reference.

### Who says the line?

A speaker is the person saying a particular line. Use the same canonical character ID everywhere. If a source identifies a single speaking unit, resolve its owner once and reuse that ID. There is no second speaker registry or extra field for the editor to maintain. The [v3 placeholder check](https://github.com/ImaterialC/PriconneRe-TL/blob/4138fa240ba509d5d7ef4252053a40d3521afe84/tools/glossary/glossary_placeholder.py#L591-L601) already compares the optional `speaker_id` with the person a mention refers to, or with group members, when checking self-reference.

| In DB comment `1132001`, Anna calls out “シグルドよ！” | Meaning |
|---|---|
| Source unit `113201` | Anna (Summer), the card associated with this line |
| Speaker `1055` | Anna, whose speech guidance applies |
| Matched nickname `2098` → character `1026` | Sigurd refers to Yuuki. The nickname's `speaker_hint` helps interpret the address but cannot establish who spoke. |
| Glossary voice key `anna` | Editorial guidance for Anna. The DB stores the actor credit in `unit_profile.voice` and a numeric value in `unit_comments.voice_id`. Neither identifies a person on its own. |

For a group, keep the group ID until the source identifies a member. Akino & Saren share unit `180901`. Comments `1809001` and `1809004` point to different member units via `target_unit_id` (`121701` Akino and `121801` Saren). Check that relationship for the source format before using it. Anna's comment has target `0`.

**Where to report a gap.** A generic NPC can speak without a profile. When a known individual unit with dialogue lacks a reliable link, report the broken link once per unit in the upstream audit. If its owner is known but lacks expected guidance, report that once per character. Keep the known identity. When the source gives no attribution, preserve the register of the original. Flag an individual translation only when the uncertainty affects it. Never infer the speaker from a name in the text or a neighboring dump line.

### Worker context

Have the calling program prepare a compact glossary excerpt before the translation request. The worker receives it with the source lines. This avoids a separate model turn to search files and lets the program apply the same ownership and exclusion rules each time. Keep one copy of each approved speaker profile per assignment and mark which lines it applies to. Include required terminology, source context and applicable cautions even when they increase the token count.

| Glossary content sent to the worker | Anna | Nephi Nela |
|---|---:|---:|
| All character records in one compact document | 27,489 | 27,489 |
| One complete character record | 178 | 289 |
| Selected speaker guidance | 97 | 113 |
| Selected guidance plus both Japanese marker fields | 139 | 162 |
| Spelling only, for a separate name lookup | 10 | 16 |

These are token counts for an in-memory illustration from upstream `4138fa24` using `tiktoken 0.14.0` with `o200k_base`. They exclude instructions, source text, line assignments, tool messages, extra rules and output. They do not measure translation quality. Storage layout alone has no effect when the model receives identical text.

For reproduction, encode compact UTF-8 JSON with literal Unicode. Wrap the 190 character rows in `entries`, omit `db_ref` and `voice_id`, and nest each voice without its owner ID, renaming its slug to `key`. The selected excerpt uses `speaker` (an English display label used only in this measurement), `pronoun`, `self_ref_style`, `calls_yuuki`, `tone` and `tl_guidance`. Add `first_person_jp` and `speech_markers_jp` when needed. Spelling alone uses `jp` and `en`.

**Prevent misattribution.** Resolve the speaker from evidence independent of the dialogue's vocabulary. Apply exceptions first. For example, a line that merely mentions Anna gets no Anna persona. Maho (GuP) never inherits regular Maho's voice. Keep competing profiles out of the worker prompt and show unresolved candidates to the reviewer. Check required names, placeholders, tags and line IDs after translation. Keep judgment about nuance and tone separate from these mechanical checks.

### Files and responsibility

Use a small `manifest.json` with `schema_version: 4` and a map of domains to relative paths. For example, a location lookup follows `files.locations` to `locations.json`. The manifest describes the layout. It contains no record copies, DB snapshot or manually maintained counts. A checkout at one Git revision supplies a coherent set of files. Record the actual inputs used when reproducing a result.

| File | Content when migrating the pinned base |
|---|---|
| `characters.json` | 175 existing canonical records including five groups, plus two distinct crossover characters. Preserve 163 voices and add two. The 15 alias records point to their owners. |
| `nicknames.json` | 99 titles, addresses, nicknames and related forms. Keep 82 direct links and 17 independent entries. |
| `guilds.json`, `locations.json`, `terms.json` | 26 guilds, four location terms and 56 other terms. Preserve IDs across the shared term range. |
| `variants.json` | 62 unit suffixes and the contexts in which they apply. |
| `units.json` | 135 reviewed reference units, including the two crossover units, and 12 exceptions. No list of inferred seasons. |
| `honorifics.json`, `rules.json` | Ten suffix slots and related exclusions in the first file. Editorial policy, ID ranges, placeholder rules and protected contexts in the second. |

**Character lookup.** The program can scan the character file or build a temporary map by ID and Japanese label. It selects relevant fields automatically. The worker needs no file search or extra lookup step.

**Identity.** The owning character ID is the only join for its voice. Nest the voice fields under `voice`, preserve the existing stable key as metadata, and remove both `voice_id` and the reciprocal `character_voices` table. Keep gender, pronouns and optional `self_ref_style` with the character even if there is no voice. An alias keeps its own spelling, matching policy and target ID. Group membership never grants a member's voice.

**Meaning.** Stechpalm `2018` refers to Anna `1055`. Sigurd `2098` is an address to Yuuki `1026`. Treating both as Anna's names would introduce a false match. Keep both Grandpa Popo IDs `2058/2077` with their distinct exclusions. Equal spelling across unrelated contexts does not establish identity. Check repeated text for editorial inconsistencies without turning free prose into a second reference language.

**Characters with the same name.** Promote the two v3 display overrides to ordinary reference units. Use a fresh character ID for each person, keeping the existing IDs for the regular characters. The reference unit supplies context even when its label already includes a suffix. Use the existing variant translations to compose each display name.

| Reference unit | Owner of the nested voice | Display | Existing character kept separate |
|---|---|---|---|
| `112501` | Rin Shibuya | Rin (Deremas), suffix `5033` | Rin `1130`, unit `102601` |
| `139301` | Maho Nishizumi | Maho (GuP), suffix `5016` | Maho `1108`, unit `101001` |

Keep short names context-dependent. A bare リン or マホ can yield the common spelling when applicable. It cannot choose a voice. Send only the resolved character's guidance to the worker. The two reference links replace the old overrides. No separate collaboration file or negative voice list is needed.

**Exceptions.** Store each remaining exceptional unit once. Move the five known NPC ownership claims for `1138/1139` into their existing exception rows. Derive reverse exclusions from those records. Remove `db_ref.unit_ids` after accounting for every old claim. Keep the four Maho seasons as regression examples.

### Minimum contract for any future reader

1. Read the declared v4 domains needed for the task. Reject unsupported versions, duplicate keys, invalid paths and missing required inputs. Distinguish unavailable data from a valid lookup with no match.
2. Keep the matched entry ID, canonical character ID and unit ID distinct. Follow only declared links. Return the approved spelling even when the speaker is unknown, if that spelling is unambiguous.
3. For a unit, report the owner and display name separately. Give the reason for any unresolved part. A text-only lookup does not require the DB. Only use voice guidance when the task independently identifies the speaker and the evidence agrees.
4. Send only relevant fields to the worker. Measure what reaches the model separately from bytes read on disk. No shared runtime, application profiles, legacy reader or serialized packet format is prescribed.

### Seasonal unit resolution

**Example.** For Anna `113201`, read the Japanese base and suffix from the DB. Match the base, kana and actor credit to Anna's reviewed reference unit `100901` to resolve character `1055`. A name lookup returns Anna (Summer). An identified line by that unit can also use Anna's nested voice. Adding the next qualifying season requires no character edit.

| Evidence for a new costume | Dialogue attributed to the unit | Display name |
|---|---|---|
| Unique match, approved suffix | Use the character’s guidance | Compose the approved name |
| Unique match, new suffix | Use the same guidance without a warning on each line | Preserve the original suffix and flag it once for translation. Do not publish a guessed name. |
| Missing or conflicting identity evidence | Withhold the persona and report the unit once | Return only independently established wording |

The fixer must leave an unknown costume label intact. Add its approved translation once to `variants.json` for the applicable context. On refresh the reader can compose the full display without any change to character records or unit links.

Read a consistent, read-only DB snapshot. Rebuild the mapping when the DB, relevant glossary data or resolution rules change. Start with an in-memory result. If cached later, bind it to all three inputs and reject stale results. A DB refresh must work without writing to the glossary.

```sql
SELECT d.unit_id, d.unit_name, d.kana, p.voice
FROM unit_data AS d
LEFT JOIN unit_profile AS p ON p.unit_id = d.unit_id
ORDER BY d.unit_id;
```

Use `unit_data.unit_name` for the unit. Treat `unit_profile.voice` as a supporting actor credit. The inspected tables have no common person ID. The left join keeps units with missing profiles visible.

1. **Check the reference units.** Each reviewed link must point to an active character or group and a unique existing unit with the expected Japanese base. Some reference units already have suffixes, such as `125801`. A changed base or missing reference needs review.
2. **Resolve display separately.** Prefer the exact exceptional recipe, then compose the normalized base with the approved suffix if available. Use the composer's whitespace and ampersand normalization, exact Japanese names or declared aliases, and one final balanced pair of parentheses. Preserve the full base. Do not infer from partial names.
3. **Resolve ownership.** An exact exception wins, including a null owner. Next use an exact reviewed link. For remaining units, find all eligible reference characters with the exact base, including those without voices. Compare the kana and actor credit of each reference with the unit. For automatic variant mapping, require a well-formed, nonempty suffix and exactly one match on both fields. The suffix need not be in the glossary. Bare duplicate names and malformed labels do not qualify. Evaluate uniqueness after comparing evidence. A namesake with missing evidence cannot be ruled out. Exclude groups, NPCs, member subcards and denied pairs from automatic inference. Never use another inferred season as a reference.
4. **Report uncertainty.** Withhold ownership if evidence is missing, the actor credit is a placeholder, or the comparison leaves zero or multiple candidates. Report the reason. A new namesake may need an exception. Numeric prefixes, audio IDs, credits alone and English spellings cannot prove identity.
5. **Review changes on refresh.** Compare new, lost, ambiguous and changed assignments with the previous run. Investigate collisions and unexplained regressions. A future namesake could share all observed traits. Recomputation removes stale lists while leaving uncertainty visible.

### Evidence from the pinned inputs

| Pinned input | Finding that matters for v4 |
|---|---|
| [PriconneRe-TL master 4138fa24](https://github.com/ImaterialC/PriconneRe-TL/tree/4138fa240ba509d5d7ef4252053a40d3521afe84/docs/glossary) · [tools](https://github.com/ImaterialC/PriconneRe-TL/tree/4138fa240ba509d5d7ef4252053a40d3521afe84/tools/glossary) | Raw Git blob is 251,174 bytes, SHA-256 `fb7472bb60d43ba0aaa6f7ff215fd32af1d622d6248170a9bec560067f2eb2a5`. 437 entries, 163 voices, 136 explicit self-reference styles, 10 suffix slots. Only three entries use `db_ref.unit_ids`. |
| [Rename #128 at 663d98c5](https://github.com/ImaterialC/PriconneRe-TL/commit/663d98c58725bacb91c3bbbbdd2aeaf4d60bfe79) · [verification](../Reports/2026-12-22_Rename_Wurm_Wyrm_Riri_Lily.md) | Separate from the baseline. IDs 1005, 1006 and 1152 change spelling. Voice keys `riri` and `wurm` stay stable. |
| [DB at charter commit 71792104](https://github.com/ImaterialC/A/tree/717921042051cefb55bfe825482d6117782d2a2e/Glossary) | Local `master_cdb_derived.db` matched that blob, SHA-256 `5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562`. Read-only SQLite inspection found 51 tables. No common person key in the selected unit tables. |

The DB has 362 profile rows, 361 IDs shared with unit data, 104 unit-only rows and one profile-only row (`928801`). Four shared IDs have unequal raw names, including `427101`. Audit profile display separately. The following read-only trial used the v3 reference links and overrides. It counted candidates without verifying each person’s identity.

| First applicable branch | Rows |
|---|---:|
| Exact exceptions | 14 |
| Reviewed reference units, including five groups | 133 |
| Additional matching variants | 224 |
| Remaining rows without profile credit | 92 |
| Remaining bare duplicates `900103`, `906601` | 2 |
| Total | 465 |

**Trial with the two new identities.** An in-memory comparison using the two crossover units as references moved just those two rows from exceptions to reviewed links (12 exceptions and 135 links). The 224 variant candidates remained the same, including four regular Maho and two regular Rin variants. Maho and Maho (GuP) share both マホ and まほ but have different actor credits. Rejecting duplicate names before that comparison would lose valid matches.

**Costume check.** Across all 465 DB rows, requiring a known suffix and allowing a new suffix produced the same 224 candidate mappings. Every qualifying suffix was already known. The new-label behavior therefore needs a separate fixture during implementation.

| Input | Required outcome |
|---|---|
| Anna `113201` | `100901 → 1055 → anna`, variant `5024`, Anna (Summer). |
| Nephi Nela `138201` | `129701 → 1013 → nephi_nela`, variant `5062`, Nephi Nela (Kimenbushin). Preserve the full JP base. |
| Maho `110601/116001/123101/131001` | Derive `1108` without a list. `139301` displays Maho (GuP) and selects Maho Nishizumi’s own guidance for her lines. |
| Rin `112501` | Rin (Deremas) uses Rin Shibuya’s guidance. Regular variants `112701/123501` resolve to Rin `1130`. |
| `427101`, `906802` | Skull Father (Summer) and Akira. Do not substitute the profile's shorter label or the canonical avatar name. |

The two requested units each have six direct unit comments and respectively 24 and 22 direct room comments. Another six comments each use `113231` and `138231`. These are separate IDs. Count them separately and require a proven relationship before using any corresponding guidance.

### What v3 actually covers

All **128 individual characters with a reference unit** have a matching voice record and an existing DB reference. The other five reference units are groups. Anna and Nephi Nela already have their own guidance. Their seasonal IDs lack explicit links in v3. Fix the lookup once for all qualifying seasons.

The figures below use v3 links before the two additions and count distinct IDs that join directly to `unit_data`. They exclude indirect IDs and story scripts. The explicit column uses only `db_ref.base_unit_id` and `db_ref.unit_ids` for characters with voices. The v4 estimate includes those matches. It counts candidate owners. Each line still needs source evidence.

| Source | Direct IDs / all IDs | Explicit individual links | Candidate individual matches | Other direct IDs |
|---|---:|---:|---:|---|
| `unit_comments` | 356 / 784 | 131 | 127 reference + 222 variants = 349 | 5 groups, 2 collaborations |
| `room_unit_comments` | 361 / 408 | 129 | 125 reference + 222 variants = 347 | 11 member units, Karin `190801`, 2 collaborations |

**A separate gap.** Rin Shibuya `112501` and Maho Nishizumi `139301` each have six unit comments and 22 room comments. V3 distinguishes their display names but has no separate character or voice records for them. Use those original Japanese lines and relevant story scripts to establish each character’s English speech style. Leave unsupported traits out. Neither may inherit the regular character’s voice while guidance is pending.

## Upstream acceptance checks

- **Editorial integrity.** Validate local JSON schemas and the complete reference graph. Check unique IDs and voice ownership, valid targets, no cycles or contradictory exceptions, retired IDs, protected contexts and competing matches. Compare by logical ID across file moves. Account for all 437 entries, 163 voices, 136 explicit self-reference styles and ten suffix slots at the pinned base. Reconcile [rename #128](https://github.com/ImaterialC/PriconneRe-TL/commit/663d98c58725bacb91c3bbbbdd2aeaf4d60bfe79) against the actual migration base before freezing counts.
- **Collaboration coverage.** At the pinned base expect 439 entries and 165 nested voices after the two additions. Review the two new profiles against their dialogue. Check the two exact references and all six regular variants. With only a bare name, neither the worker nor the fixer may select a persona.
- **Attribution.** Check that Anna addressing Sigurd gets Anna's guidance, the two group comments can resolve to different members, a generic NPC proceeds without a warning, and repeated lines from a unit with a broken link yield one upstream finding. A missing profile must never erase a known identity.
- **Translation behavior.** Carry forward the relevant [reference contract](https://github.com/ImaterialC/PriconneRe-TL/blob/4138fa240ba509d5d7ef4252053a40d3521afe84/docs/glossary/CONTRACT.md) and conformance cases. Verify names, guardrails, honorifics, exclusions, placeholder restoration, XUnity syntax and ambiguity handling. Review intentional differences explicitly.
- **Fixer behavior.** In one batch, correct a confirmed Karyl spelling, preserve a valid Yuki, flag an ambiguous address and isolate a broken required token. Check that independent lines finish without any AI retry and a repeat pass makes no further edits.
- **No seasonal backfills.** Introduce an unseen unit with a known suffix and matching evidence in a synthetic DB. It should resolve with byte-identical glossary files. Repeat with a new, well-formed suffix across several lines. Expect the same voice, one suffix finding, no invented display and no dialogue hold. Approve just the suffix and verify that the full name resolves without editing the owner. Repeat with missing credit, a conflicting claimant and a terminal exception. Confirm that uncertain cases withhold guidance. Recheck the real DB examples on refresh.
- **Context growth.** Compare the actual output for one location and one identified speaker before and after adding unrelated voices and lore. The relevant content should stay unchanged. A new competing match must still be detected.
- **Upstream readiness.** Account for the [trusted validation workflow](https://github.com/ImaterialC/PriconneRe-TL/blob/4138fa240ba509d5d7ef4252053a40d3521afe84/.github/workflows/glossary-validation.yml), history checks, composer, placeholder tools and proofreader references that assume one file. Validate full base and candidate trees with trusted code. Check the local proofreader overlay separately so an unsupported manifest cannot silently produce zero checks.

The counts come from read-only analysis. No source migration, application restart, test run or release has been performed.
