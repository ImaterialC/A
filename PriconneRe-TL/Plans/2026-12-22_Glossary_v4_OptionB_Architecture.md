# Canonical Glossary v4 | Native multi-file architecture

Give a translator just the names, terms and voice guidance needed for the current task. Keep each editorial decision in one place and derive seasonal unit membership from the game database whenever it changes.

**Owner decision.** [Option B](2026-12-22_Glossary_v4_OptionB_Charter.md) stands. Mimi and Misora are experimental and will restart from scratch. This supersedes the downstream migration assumptions in the original charter. Their existing formats, sessions, code paths and release schedules impose no requirements on v4. The restart applies to those applications. PriconneRe-TL still owns the published translations, IDs and their history.

## In scope

- Separate unrelated domains under `PriconneRe-TL/docs/glossary/`. The files themselves are canonical. There is no compiled monolith to distribute or edit.
- Put optional voice guidance on the character it belongs to. Give aliases and forms of address one clear target when the target is known.
- Derive seasonal ownership from `master_cdb_derived.db`, including Anna `113201` and Nephi Nela `138201`. Remove manually maintained seasonal lists.
- Define what a new reader can learn from the data and what evidence a translation task needs before using it. Leave each future application's workflow and implementation to its own design.

## Post-translation fixer

**Automatic correction + flag** is the agreed policy. Apply corrections that the source and glossary prove. Flag uncertain cases with the line ID and reason, leave the uncertain text intact and continue with independent lines. The fixer never requests an automatic AI retry.

**Proposed implementation.** Run a local check before accepting each result. Reuse the original source matches and approved glossary spellings.

- **Restore and verify.** Check protected tokens against the original substitution ledger and restore valid names and suffixes using the [existing restoration logic](https://github.com/ImaterialC/PriconneRe-TL/blob/4138fa240ba509d5d7ef4252053a40d3521afe84/tools/glossary/glossary_placeholder.py#L506). Restrict duplicate suffix cleanup to the confirmed occurrence and preserve distinct layered honorifics. A missing required token, damaged tag or changed key holds the affected output. Do not guess where a lost token belongs.
- **Correct only a proven spelling error.** For an unprotected name, require a specific source match, a unique corresponding span in the translation, an approved correction and no competing interpretation. For example, a standalone name field キャル rendered as Karyl can become Kyaru. Change only that span in the translated value. Skip protected syntax and regex rules. Keep a short before/after record, check the result again, and verify during testing that rerunning the fixer leaves the result unchanged.
- **Leave uncertain wording intact.** Flag ambiguous names, deliberate misnamings or suspected errors in meaning and tone for review when detected. Do not insert a missing name just because a speaker used a pronoun. A mechanical pass cannot guarantee the meaning or voice of every translation.

At `4138fa24`, six case-folded strings in `avoid` correspond to more than one approved English form. For example, “Big Brother” has five possible replacements. Yuki and Yuuki are each valid names and each appears in the other's `avoid` list. Treat `avoid` as a diagnostic, never as a global replacement table.

## Open questions

- For unresolved speakers, should the worker translate in a neutral voice and flag the line, or hold that line for review before translation?
- How much evidence is sufficient to infer ownership for a previously unseen variant? The proposed rule and its limits appear below.

## Proposed design

### What a worker receives

| Task | Information to return | Keep out of context |
|---|---|---|
| Check a location | Matching place names, approved spelling and relevant cautions | Character biographies, voices and unit data |
| Translate an identified line by Anna | Anna's name, relevant speech guidance, applicable terms and forms of address | Other characters' voice profiles |
| Translate a unit name | Approved base and variant spellings, or an exact display exception | Speaker guidance |
| Translate an ambiguous line | Safe terminology and a flag for review | A guessed persona |

A program may read more data than the worker receives. For unrestricted text, consider every eligible match and exclusion before selecting what to show. Narrowing too early can hide a competing name. A mention alone does not identify a speaker. A display name alone cannot establish ownership or authorize self-reference.

### Preferred approach for worker context (provisional)

Have the calling program prepare a compact glossary excerpt before the translation request. The worker receives it with the source lines. This avoids a separate model turn to search files and lets the program apply the same ownership and exclusion rules each time. Keep one copy of each approved speaker profile per assignment and mark which lines it applies to. Include required terminology, source context and applicable cautions even when they increase the token count.

| Glossary content sent to the worker | Anna | Nephi Nela |
|---|---:|---:|
| All character records in one compact document | 27,489 | 27,489 |
| One complete character record | 178 | 289 |
| Selected speaker guidance | 97 | 113 |
| Selected guidance plus both Japanese marker fields | 139 | 162 |
| Spelling only, for a separate name lookup | 10 | 16 |

These are token counts for an in-memory illustration from upstream `4138fa24` using `tiktoken 0.14.0` with `o200k_base`. They exclude instructions, source text, line assignments, tool messages, extra rules and output. They do not measure translation quality. Storage layout alone has no effect when the model receives identical text.

For reproduction, encode compact UTF-8 JSON with literal Unicode. Wrap the 190 character rows in `entries`, omit `db_ref` and `voice_id`, and nest each voice without its owner ID, renaming its slug to `key`. The selected excerpt uses `speaker` (English name), `pronoun`, `self_ref_style`, `calls_yuuki`, `tone` and `tl_guidance`. Add `first_person_jp` and `speech_markers_jp` when needed. Spelling alone uses `jp` and `en`.

**Prevent misattribution.** Resolve the speaker from evidence independent of the dialogue's vocabulary. Apply exceptions first. For example, a line that merely mentions Anna gets no Anna persona. Maho (GuP) never inherits regular Maho's voice. Keep competing profiles out of the worker prompt and show unresolved candidates to the reviewer. Check required names, placeholders, tags and line IDs after translation. Keep judgment about nuance and tone separate from these mechanical checks.

### Files and responsibility

Use a small `manifest.json` with `schema_version: 4` and a map of domains to relative paths. For example, a location lookup follows `files.locations` to `locations.json`. The manifest describes the layout. It contains no record copies, DB snapshot or manually maintained counts. A checkout at one Git revision supplies a coherent set of files. Record the actual inputs used when reproducing a result.

| Proposed file | Authoritative content at the pinned base |
|---|---|
| `characters.json` | 175 canonical records including five groups, with 163 nested voices. Another 15 alias records point to their owners. A single character file is the working choice. |
| `nicknames.json` | 99 titles, addresses, nicknames and related forms. Keep 82 direct links and 17 independent entries. |
| `guilds.json`, `locations.json`, `terms.json` | 26 guilds, four location terms and 56 other terms. Preserve IDs across the shared term range. |
| `variants.json` | 62 unit suffixes and the contexts in which they apply. |
| `units.json` | 133 reviewed links between characters and reference units, plus 14 exceptional units. No list of inferred seasons. |
| `honorifics.json`, `rules.json` | Ten suffix slots and related exclusions in the first file. Editorial policy, ID ranges, placeholder rules and protected contexts in the second. |

**Character lookup.** The program can scan the character file or build a temporary map by ID and Japanese label. It selects relevant fields automatically. The worker needs no file search or extra lookup step.

**Identity.** The owning character ID is the only join for its voice. Nest the voice fields under `voice`, preserve the existing stable key as metadata, and remove both `voice_id` and the reciprocal `character_voices` table. Keep gender, pronouns and optional `self_ref_style` with the character even if there is no voice. An alias keeps its own spelling, matching policy and target ID. Group membership never grants a member's voice.

**Meaning.** Stechpalm `2018` refers to Anna `1055`. Sigurd `2098` is an address to Yuuki `1026`. Treating both as Anna's names would introduce a false match. Keep both Grandpa Popo IDs `2058/2077` with their distinct exclusions. Equal spelling across unrelated contexts does not establish identity. Check repeated text for editorial inconsistencies without turning free prose into a second reference language.

**Exceptions.** Store each exceptional unit once. An explicit decision may supply a display name while denying the usual voice. For example, Maho (GuP) is a different person.

```json
{"unit_id":139301,"display":{"base_entry_id":1108,"variant_entry_id":5016},"owner":null,"deny_voice_for":[1108],"reason":"GuP Maho is a distinct person"}
```

Apply the same separation to Rin `112501`. Move the five known NPC ownership claims for `1138/1139` into their existing exception rows. Derive reverse exclusions from those records. Remove `db_ref.unit_ids` after accounting for every old claim. Keep the four Maho seasons as regression examples.

### Minimum contract for any future reader

1. Read the declared v4 domains needed for the task. Reject unsupported versions, duplicate keys, invalid paths and missing required inputs. Distinguish unavailable data from a valid lookup with no match.
2. Keep the matched entry ID, canonical character ID and unit ID distinct. Follow only declared links. Return the approved spelling even when the speaker is unknown, if that spelling is unambiguous.
3. For a unit, return the ownership decision, evidence and reason for uncertainty. A text-only lookup does not require the DB. Only use voice guidance when the task independently identifies the speaker and the evidence agrees.
4. Send only relevant fields to the worker. Measure what reaches the model separately from bytes read on disk. No shared runtime, application profiles, legacy reader or serialized packet format is prescribed.

### Seasonal unit resolution

**Example.** For Anna `113201`, read the Japanese base and suffix from the DB. Match the base to Anna's reviewed reference unit `100901`, check the suffix and supporting evidence, then resolve character `1055`. A name lookup returns Anna (Summer). An identified line by that unit can also use Anna's nested voice. Adding the next qualifying season requires no character edit.

Read a consistent, read-only DB snapshot. Rebuild the mapping when the DB, relevant glossary data or resolution rules change. Start with an in-memory result. If cached later, bind it to all three inputs and reject stale results. A DB refresh must work without writing to the glossary.

```sql
SELECT d.unit_id, d.unit_name, d.kana, p.voice
FROM unit_data AS d
LEFT JOIN unit_profile AS p ON p.unit_id = d.unit_id
ORDER BY d.unit_id;
```

Use `unit_data.unit_name` for the unit. Treat `unit_profile.voice` as a supporting actor credit. The inspected tables have no common person ID. The left join keeps units with missing profiles visible.

1. **Check the reference units.** Each reviewed link must point to an active character or group and a unique existing unit with the expected Japanese base. Some reference units already have suffixes, such as `125801`. A changed base or missing reference needs review.
2. **Resolve display separately.** Prefer the exact exceptional recipe, then the normalized base plus an optional recognized suffix. Use the composer's whitespace and ampersand normalization, exact Japanese names or declared aliases, and one final balanced pair of parentheses. Preserve the full base. Do not infer from partial names.
3. **Resolve ownership.** An exact exception wins, including a null owner. Next use an exact reviewed link. For remaining units require one unambiguous eligible avatar, one corresponding reference unit, a known variant and matching nonempty kana and actor credit on both rows. Check all candidates, including unvoiced ones. Exclude groups, NPCs, member subcards and denied pairs from automatic inference. Never use another inferred season as a reference.
4. **Report uncertainty.** Missing evidence, placeholder credit, changed actors, unknown suffixes or competing candidates withhold inference. Report the reason. A new suffix needs a translation once. A new namesake may need an exception. Numeric prefixes, audio IDs, credits alone and English spellings cannot prove identity.
5. **Review changes on refresh.** Compare new, lost, ambiguous and changed assignments with the previous run. Investigate collisions and unexplained regressions. A future namesake could share all observed traits. Recomputation removes stale lists while leaving uncertainty visible.

### Evidence from the pinned inputs

| Pinned input | Finding that matters for v4 |
|---|---|
| [PriconneRe-TL master 4138fa24](https://github.com/ImaterialC/PriconneRe-TL/tree/4138fa240ba509d5d7ef4252053a40d3521afe84/docs/glossary) · [tools](https://github.com/ImaterialC/PriconneRe-TL/tree/4138fa240ba509d5d7ef4252053a40d3521afe84/tools/glossary) | Raw Git blob is 251,174 bytes, SHA-256 `fb7472bb60d43ba0aaa6f7ff215fd32af1d622d6248170a9bec560067f2eb2a5`. 437 entries, 163 voices, 136 explicit self-reference styles, 10 suffix slots. Only three entries use `db_ref.unit_ids`. |
| [Rename #128 at 663d98c5](https://github.com/ImaterialC/PriconneRe-TL/commit/663d98c58725bacb91c3bbbbdd2aeaf4d60bfe79) · [verification](../Reports/2026-12-22_Rename_Wurm_Wyrm_Riri_Lily.md) | Separate from the baseline. IDs 1005, 1006 and 1152 change spelling. Voice keys `riri` and `wurm` stay stable. |
| [DB at charter commit 71792104](https://github.com/ImaterialC/A/tree/717921042051cefb55bfe825482d6117782d2a2e/Glossary) | Local `master_cdb_derived.db` matched that blob, SHA-256 `5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562`. Read-only SQLite inspection found 51 tables. No common person key in the selected unit tables. |

The DB has 362 profile rows, 361 IDs shared with unit data, 104 unit-only rows and one profile-only row (`928801`). Four shared IDs have unequal raw names, including `427101`. Audit profile display separately. The following read-only trial counted candidates under the proposed rule. It did not verify each person's identity.

| First applicable branch | Rows |
|---|---:|
| Exact exceptions | 14 |
| Reviewed reference units, including five groups | 133 |
| Additional matching variants | 224 |
| Remaining rows without profile credit | 92 |
| Remaining bare duplicates `900103`, `906601` | 2 |
| Total | 465 |

| Input | Required outcome |
|---|---|
| Anna `113201` | `100901 → 1055 → anna`, variant `5024`, Anna (Summer). |
| Nephi Nela `138201` | `129701 → 1013 → nephi_nela`, variant `5062`, Nephi Nela (Kimenbushin). Preserve the full JP base. |
| Maho `110601/116001/123101/131001` | Derive `1108` without a list. `139301` displays Maho (GuP) and blocks that voice. |
| Rin `112501` | Rin (Deremas), never regular Rin `1130`. |
| `427101`, `906802` | Skull Father (Summer) and Akira. Do not substitute the profile's shorter label or the canonical avatar name. |

The two requested units each have six direct unit comments and respectively 24 and 22 direct room comments. Another six comments each use `113231` and `138231`. These are separate IDs. Count them separately and require a proven relationship before using any corresponding guidance.

## Proposed upstream checks

- **Editorial integrity.** Validate local JSON schemas and the complete reference graph. Check unique IDs and voice ownership, valid targets, no cycles or contradictory exceptions, retired IDs, protected contexts and competing matches. Compare by logical ID across file moves. Account for all 437 entries, 163 voices, 136 explicit self-reference styles and ten suffix slots at the pinned base. Reconcile [rename #128](https://github.com/ImaterialC/PriconneRe-TL/commit/663d98c58725bacb91c3bbbbdd2aeaf4d60bfe79) against the actual migration base before freezing counts.
- **Translation behavior.** Carry forward the relevant [reference contract](https://github.com/ImaterialC/PriconneRe-TL/blob/4138fa240ba509d5d7ef4252053a40d3521afe84/docs/glossary/CONTRACT.md) and conformance cases. Verify names, guardrails, honorifics, exclusions, placeholder restoration, XUnity syntax and ambiguity handling. Review intentional differences explicitly.
- **Fixer behavior.** In one batch, correct a confirmed Karyl spelling, preserve a valid Yuki, flag an ambiguous address and isolate a broken required token. Check that independent lines finish without any AI retry and a repeat pass makes no further edits.
- **No seasonal backfills.** Introduce an unseen unit with a known suffix and matching evidence in a synthetic DB. It should resolve with byte-identical glossary files. Repeat with missing credit, a conflicting claimant and a terminal exception. Confirm that uncertain cases withhold guidance. Recheck the real DB examples on refresh.
- **Context growth.** Compare the actual output for one location and one identified speaker before and after adding unrelated voices and lore. The relevant content should stay unchanged. A new competing match must still be detected.
- **Upstream readiness.** Account for the [trusted validation workflow](https://github.com/ImaterialC/PriconneRe-TL/blob/4138fa240ba509d5d7ef4252053a40d3521afe84/.github/workflows/glossary-validation.yml), history checks, composer, placeholder tools and proofreader references that assume one file. Validate full base and candidate trees with trusted code. Check the local proofreader overlay separately so an unsupported manifest cannot silently produce zero checks.

This is a design for review. The counts come from the earlier read-only analysis. No source migration, application restart, test run or release has been performed.
