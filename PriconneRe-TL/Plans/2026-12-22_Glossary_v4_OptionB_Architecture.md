# Canonical Glossary v4 | Native multi-file architecture and migration contract

**22 December 2026 · Stage 1 design for owner, Mimi and Misora review.** [Option B is approved](2026-12-22_Glossary_v4_OptionB_Charter.md). The schema, resolver policy and rollout gates below are proposals. Implementation, conformance and cutover remain pending. Keep the [Mimi](../../Mimi/Comms/2026-12-22_Glossary_v4_OptionB_Notice.md) and [Misora](../../Misora/Comms/2026-12-22_Glossary_v4_OptionB_Notice.md) holds in place until contract lock.

**Recommendation.** Author each fact once. Put voice guidance inside its canonical character, keep lexical surfaces addressable by their published IDs, and derive unit ownership from each exact game DB snapshot. A host validates the catalogue once. Each worker sees only the relevant fields for its assignment. File boundaries help editors and selective readers. The packet builder controls model cost.

The most important constraint is that **display, unit ownership, speaking role and occurrence referent are four separate decisions**. A unit can have a complete English name and still have no authorized voice. A voice may guide tone without granting a placeholder or a self-reference waiver.

## Scope under review

Give translators the right names and voice guidance for each task while keeping unrelated material out of worker context. Mimi and Misora will both adapt to v4. Judge each change by what it improves for their users, even when that requires changing a v3 interface. The detailed design below remains a proposal.

### In scope

- Separate unrelated glossary domains and keep each character's identity and optional voice together.
- Use the game DB to identify seasonal units such as Anna `113201` and Nephi Nela `138201` without maintaining seasonal ID lists.
- Give Mimi enough evidence to select guidance for unit comments. Give Misora the cast, terms and speaker guidance relevant to each scene. Share the meaning of glossary data while letting each application build the context its tasks need.

### Open questions

- Do workers also need to consult character files directly, outside packets prepared by Mimi or Misora? This affects whether splitting characters into smaller files has a practical benefit.
- Which proposed changes to speaker selection improve accuracy, and which can stay outside the file migration?

## Evidence and design constraints

| Pinned input | Finding that matters for v4 |
|---|---|
| [PriconneRe-TL master 4138fa24](https://github.com/ImaterialC/PriconneRe-TL/tree/4138fa240ba509d5d7ef4252053a40d3521afe84/docs/glossary) · [tools](https://github.com/ImaterialC/PriconneRe-TL/tree/4138fa240ba509d5d7ef4252053a40d3521afe84/tools/glossary) | Raw Git blob is 251,174 bytes, SHA-256 `fb7472bb60d43ba0aaa6f7ff215fd32af1d622d6248170a9bec560067f2eb2a5`. 437 entries, 163 voices, 136 explicit self-reference styles, 10 suffix slots. Only three entries use `db_ref.unit_ids`. |
| [Rename #128 at 663d98c5](https://github.com/ImaterialC/PriconneRe-TL/commit/663d98c58725bacb91c3bbbbdd2aeaf4d60bfe79) · [verification](../Reports/2026-12-22_Rename_Wurm_Wyrm_Riri_Lily.md) | Separate from the baseline. IDs 1005, 1006 and 1152 change spelling. Voice keys `riri` and `wurm` stay stable. |
| [Mimi main 62b33dc5](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/62b33dc5135a29876789a653679554215f7bcf72/src/mimi) · [comment feature](https://github.com/ImaterialC/Leave-it-to-Mimi/commit/8379ff12a29760dab07aa3df077eabd4dc274dd3) | `_comment_voices` indexes listed IDs only. Checking that every listed ID exists cannot detect missing seasons. `glossary_sync.py` also contains v2-only paths. The strict v3 loader, display, matcher and coverage have separate modules. |
| [Misora main 5ba37cd7](https://github.com/ImaterialC/Misora-Editor/tree/5ba37cd74ba579b66f415dd0230f4d36be6ed577/core) | `story_packet.Glossary` validates via the plugin, then reads and decodes v3 again. The Story CLI and optional editor plugin have different activation and evidence rules. |
| [DB at charter commit 71792104](https://github.com/ImaterialC/A/tree/717921042051cefb55bfe825482d6117782d2a2e/Glossary) | Local `master_cdb_derived.db` matched that blob, SHA-256 `5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562`. Read-only SQLite inspection found 51 tables. No common person key in the selected unit tables. |

## 1. What a maintainer edits

Under `docs/glossary/` use one fixed entry point, `manifest.json`. All production paths below are relative to it. The initial partition is deterministic.

| File | Sole responsibility | Migration count |
|---|---|---:|
| `characters/1000-1019.json` through `characters/1180-1199.json` | Canonical character rows including NPCs, groups, gender, pronouns, style, members and optional nested voice. Bucket by `20 * floor(id / 20)`. | 175, including 5 groups |
| `character_aliases.json` | Character surfaces with their own IDs, roles, EN, matching policy and one direct `entity_id`. | 15 |
| `nicknames.json` | Titles, addresses, kinship, catchphrases and nicknames. Keep 82 direct links and 17 independent entries. | 99 |
| `guilds.json`, `locations.json`, `terms.json` | Guilds, precisely `term/subtype=location`, and all other terms including `world` and mechanics. Retain category `term` and shared 4000 range. | 26 / 4 / 56 |
| `units/variants.json` | Scoped unit suffix lexicon. | 62 |
| `units/anchors.json` | Reviewed one-to-one `{entity_id,unit_id}` seeds migrated from `base_unit_id`. | 133 |
| `units/exceptions.json` | One record per exceptional unit. Display recipe, ownership decision, exclusions and rationale live together. | 2 overrides + 12 NPCs |
| `rules/policy.json`, `rules/honorifics.json`, `rules/guardrails.json` | Role, editorial policy, ID ranges and placeholder declarations / suffixes, excludes and kinship / fixed RHS rules and protected contexts. | 10 slots retained |

Keep release date in the manifest. Give `protected_contexts` rows a `text` and an `audience` of `all` or `repository` so a worker can omit repository-only search alias rules without inspecting the wording. Update the stale `characters.exceptions` prose pointer to the canonical character domain and review the diff. Keep `CONTRACT.md`, `schemas/*.schema.json`, conformance vectors and synthetic fixtures outside the production inventory. No production `glossary.json`, generated merged file, editable reverse index or published seasonal list. Use stable numeric buckets so a rename never moves a character. Twenty IDs bound a direct lookup to one small file while avoiding hundreds of manifest entries. Split other domains by the same fixed-range convention only when measured editing or read costs justify it. Never shard by localized name, popularity, guild or event.

### Closed records

Use JSON Schema 2020-12 with shared local definitions, closed objects at every level and tagged unions. Preserve the pinned v3 entry field types, constraints, defaults and presence distinctions except as explicitly changed here. Each entry file is `{"entries":[...]}`, anchor and exception files use `anchors` and `exceptions` arrays respectively. Rule files carry their own object directly. Entries sort by ID, unit rows by unit ID. Preserve order of meaningful lists and rule text. No precedence by file order.

* The owning character's `id` is the only voice join. Optional `voice` holds `key` (the old unique stable slug), `first_person_jp`, `calls_yuuki`, `speech_markers_jp`, `tone`, `tl_guidance`. Preserve empty address strings. No child owner ID, entry `voice_id`, top-level `character_voices`, `db_ref` or copied exclusion list. Keep `self_ref_style` on the character even without a voice. Absence stays absent. Alias rows cannot define identity fields. Character groups keep member IDs and cannot lend an individual voice.
* One-way links distinguish a surface from an entity. `2018` Stechpalm points to Anna `1055`, while Sigurd `2098` is an address to Yuuki `1026`. Never turn the latter into Anna's alias. Keep both Grandpa Popo IDs `2058/2077` with their own exclusions. English equality is insufficient for merging.
* For true spelling duplication, allow a scoped variant to use `lexeme_ref` **instead of** literal `jp`, `aliases_jp`, `en` and `avoid`. Resolve exactly those fields once from an active literal guild or term. Retain its own ID, contexts, mode and enforcement. Migrate `5029 → 4003` and `5047 → 3003` after field equality checks. Forbid chains. A location lookup never loads variants. A variant lookup follows only the referenced owners.
* For repeatable forms of address, allow `calls_yuuki` as literal guidance or ordered parts, e.g. `[{"entry_id":2098}," / Thou (汝)"]`. A part renders the active nickname linked to Yuuki's EN plus JP in parentheses. Require byte-identical rendering on migration, preserve free prose separately where necessary, and use the lexical entry for spelling. For unambiguous named hints, replace `speaker_hint` with ordered `speaker_parts` containing literal fragments and `{"character_id":1055}` references rendered as canonical EN. Leave ambiguous free text intact. Never allow both representations on one row. Never parse “others” into authority. Keep voice wording checks for examples, avoided names and inconsistent address mirrors. Prose conflicts need editorial review.
* `override` and `npc` rows have `unit_id`, `kind`, `display` (`base_entry_id`, optional `variant_entry_id`), `owner` (one explicit canonical ID or null), optional `deny_voice_for` (unique canonical IDs), and `reason`. Display may reference an alias. Derive EN components from lexical rows. No competing literal `display_en`. For a future exceptional literal, require a reviewed schema extension. Reject duplicate keys, contradictory grant/deny and anchor overlap.

Example of the entire decision for a collab unit, with a shortened reason for illustration.

```json
{"unit_id":139301,"kind":"override","display":{"base_entry_id":1108,"variant_entry_id":5016},"owner":null,"deny_voice_for":[1108],"reason":"GuP Maho is a distinct person"}
```

Likewise `112501` uses `1130 + 5033` and denies `1130`. Both are terminal, even if a later DB appears to match. Transfer the five explicit NPC claims of `1138/1139` into their existing NPC rows, including `427101` with variant `5024`. Use alias `1157` for Protagonist and `1156` for Akira with no inferred owner. Maho's four listed seasons become regression examples only. Derive any reverse exclusion set from the exception rows.

## 2. Manifest, integrity and selective loading

A release tool regenerates manifest hashes from reviewed source files. It never generates translation content. The following is a shape illustration with a single descriptor. A valid release must list every required file.

```json
{
  "schema_version": 4,
  "contract_revision": 1,
  "updated_at": "2026-12-22",
  "files": [
    {"domain":"terms","path":"terms.json","bytes":42,
     "sha256":"0000000000000000000000000000000000000000000000000000000000000000"}
  ]
}
```

1. Map each domain to a fixed local schema and path grammar in the versioned contract. Use the file stem as the domain except `characters` for all character buckets. Enforce required singletons, disjoint legal buckets, matching row ranges, byte lengths and lowercase 64-hex SHA-256. Require ASCII relative slash paths in ascending byte order. Reject missing, repeated, unknown, absolute, traversal, case-colliding, symlink, junction or escaping paths. CI rejects undeclared production data. Consumers never glob for data, follow external schemas or execute package code.
2. Store UTF-8 without BOM and LF with a final newline, enforced by repository attributes. Hash exact bytes before decoding. Reject duplicate JSON members, invalid Unicode, wrong types including boolean IDs, floats, nonfinite numbers, unknown fields and unsupported versions. Bound file count, individual and total bytes, nesting, nodes, strings, entries, aliases, references and matching work before activation. Keep existing stricter consumer limits, publish numeric limits and boundary vectors at lock. A starting ceiling is 128 files, 256 KiB manifest, 1 MiB per payload, 8 MiB aggregate and depth 32. Fail explicitly on excess.
3. `catalog_sha256 = SHA256(raw manifest bytes)` after validating all listed hashes for a full snapshot. This commits to every path and byte via the inventory. Never hash a directory listing or a reserialized dictionary. For a partial read, the same value names the expected release only. Require an independently trusted release pin or previously validated immutable cache for selective operational use. A digest alone proves no provenance. Do not embed a self-hash, generated timestamp or DB hash in the manifest. A new DB should not require a glossary commit.
4. Read files into bounded, owned buffers, check digests and validate those exact bytes. Check the manifest again before activation. On a mixed generation, reject the load and keep old sessions isolated. A writer stages a complete new tree and switches releases atomically. No fallback to a neighboring v3 file or partial new catalogue. Cache by verified digest and profile, never path or mtime alone.
5. Full validation checks links, category/range ownership, global ID and key uniqueness, nonrecursive group membership, canonical targets, mode/context, verified gender, suffix/placeholder/guardrail declarations, voice wording, and normalized display and simultaneous matching conflicts across files. Preserve tombstones in their original domains. Reject deleted or reactivated IDs, cycles, invalid successors and active references to retired records. Diff identity-sensitive fields, voice keys, anchors, address targets and exception changes against the trusted base for review. Never redirect a prior ledger.

### Minimal API shared by behavior

These are logical operations. Each repo may retain its own implementation, types and CLI. No shared runtime, production vendoring, prebuilt v3 object or worker DB access is required.

| Operation | Result and authority |
|---|---|
| `open(manifest, profile, capabilities, expected_digest?)` | Immutable snapshot with schema, revision, profile, digest, validated capabilities and indexed views. Explicit profiles `v4-safe-external-1` and `misora-gloss04-1` inherit the corresponding v3 safe and Misora rules. Unsupported requests fail. |
| `entries(domains, context)`, `get(id)`, `canonical(id)`, `rules(kind)` | Read-only rows, retaining source ID separately from canonical ID. Missing capability is an error, distinct from no match. |
| `display(jp, unit_id?)` | Resolved spelling, component IDs and provenance, or typed unknown/conflict. Requires no DB. |
| `bind_units(db, expected_db_sha256)` then `unit(id)` | Separate immutable result with DB digest, resolver revision, status, nullable entity, evidence and denials. Absent DB cannot claim this capability. |
| `voice(entity_id, evidence)`, `slice(request)` | Authorized guidance or a reason for withholding. Projection accepts scoped text, caller evidence and field budget. Consumers retain their own masking, restoration and packet types. |

**Two read modes.** A fresh untrusted external installation validates the entire graph once on the host before operational use. A trusted release can serve bounded domain queries directly or through an immutable index built at validation. A free-standing editorial reader may inspect individual files but cannot certify a match, issue a waiver or activate a session. Follow declared relationship types to a fixed point. A missing dependency invalidates the requested capability. Never mask from a filtered subset that could hide a competing surface.

| Request | Read or project |
|---|---|
| Browse locations or terms | Manifest and that domain. No voices, units or DB. |
| Voice for a known speaker | Its numeric bucket, relevant denial rules and any referenced address rows. Use the approved entity ID to select the bucket. Resolve an alias first if supplied. No unrelated world terms. |
| Compose a unit | Character surfaces, aliases, scoped variants and their lexical dependencies, exact display rules. No voice text in output. Add anchors and DB only for ownership. |
| Match unrestricted text or build story context | Host uses all context-eligible competing surfaces, protection rules, exclusions, aliases and policies before selection. Project only observed terms, cast, authorized speakers and applicable rules. |

Keep the complete occurrence ledger and required validation policy on the host. If required guidance exceeds the packet budget, split at safe assignment boundaries or hold with diagnostics. Do not truncate conflict candidates. Deduplicate worker fields by stable ID and order deterministically. A no-match worker gets no glossary dump. Whole-release binding invalidates old work even for unrelated edits unless the original snapshot is retained. This conservative cost avoids proving that an unseen change could never alter a match.

**Size baseline.** Compact UTF-8 JSON with literal Unicode and separators `(',', ':')` measures 176,959 bytes for all v3 data, 810 for the four location rows, 12,408 for the other term rows, and 285 / 353 for the existing Mimi four-field Anna / Nephi Nela voice objects. These are isolated payloads, not token counts or measured end-to-end savings. Mimi and Misora already slice some output. Compare like-for-like worker payloads, host bytes opened and tokenizer counts separately. Require unchanged relevant worker bytes when adding unrelated nonmatching voices or lore, excluding binding metadata. Track median and p95 on fixed jobs.

## 3. Derive seasonal ownership on every database revision

Use `unit-resolver-1`. The DB is authoritative for structural rows. Glossary authors own English spellings, seeds, group identities and exceptional decisions. Do not distribute the DB with the glossary. Open a stable, read-only DB with sidecar checks, query-only mode and explicit close. Verify the supplied digest and schema before use and file stability through completion. Reject duplicate unit keys, bad IDs or a changing DB. Keep `catalog_sha256`, `db_sha256`, profile, contract and resolver revision together in every DB-bound cache and session. A change discards the derived index and triggers a complete rebuild. Never reuse the last known owner on a failed refresh.

```sql
SELECT d.unit_id, d.unit_name, d.kana, p.voice
FROM unit_data AS d
LEFT JOIN unit_profile AS p ON p.unit_id = d.unit_id
ORDER BY d.unit_id;
```

Use `unit_data.unit_name` for the unit and `unit_profile.voice` only as a corroborating actor credit. Four shared IDs have unequal raw names, including `427101`. There are 465 unit rows, 362 profile rows, 361 shared, 104 unit-only and one profile-only (`928801`). Audit the latter for display independently. Never inner-join away unresolved units. Neither actor credits, numeric prefixes, DB audio `voice_id`, translated names nor guild membership establish ownership.

1. **Prepare.** Validate each anchor against a unique active canonical character, the exact existing unit and a matching JP base. Normalize fullwidth ampersand and whitespace as in the composer. Parse one final nonempty parenthesized variant with matched ASCII or fullwidth delimiters. Reject malformed or nested forms for inference. Match exact normalized JP or declared aliases only. Do not fold kana, strip punctuation or expand short names. Anchors may already have a suffix, e.g. `125801`. A missing anchor or changed base is a reconciliation failure. Missing or placeholder credit on an anchor disables inference from it.
2. **Display independently.** Exact override, then exact NPC, then normalized base plus optional scoped variant. Require one EN per normalized display key. Unknown display stays unresolved. For DB reconciliation, check the exact recipe against the observed unit and flag stale exceptions. Retain the separate profile display and guild coverage checks.
3. **Ownership in priority order.** Exact exception is terminal including null. Then exact anchor, including unvoiced owners. Otherwise require one distinct eligible canonical owner across all base candidates, a single matching `avatar_name` anchor, a recognized seasonal/variant suffix and nonempty, exactly equal `kana` and profile credit on both rows. Check all competitors before filtering for voice. Exclude groups, member subcards, NPCs and denied pairs from automatic inference. Never recurse through inferred units. An unknown suffix needs one lexical decision for the whole suffix, no per-unit list.
4. **Return evidence.** Emit `explicit`, `anchor`, `derived`, `blocked`, `ambiguous` or `unknown` with reason, source unit, candidate IDs, anchor and variant where applicable. Missing credit, changed actor, multiple owners, unsupported shapes or contradictions withhold inference. A missing voice leaves ownership intact. A denial always wins. A new indistinguishable collab could still fool a heuristic. Diff all additions, removals, changed evidence, ownership changes and new abstentions on DB refresh before promotion. Require review of collisions and unexplained regressions. Pin the approved DB and resolver together. Never silently accept an unreviewed DB in production.
5. **Separate row authority.** A resolved unit is only candidate evidence. Require the downstream operation to establish that the row belongs to the speaker, with no conflicting evidence. Keep speaker, referent, self-reference and group waivers independent.

### Read-only trial against the pinned DB

A direct query and in-memory grouping using the above base, suffix, kana and credit checks produced the following disjoint census. These are candidate counts, not independently verified people or delivered worker turns.

| First applicable branch | Rows |
|---|---:|
| Exact exceptions | 14 |
| Anchors, including five groups | 133 |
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

The DB contains 6 direct unit comment rows for each requested season and 24 / 22 direct room comments respectively. It also contains 6 each at `113231` and `138231`. These extra IDs exercise a separate relation in Mimi. Do not inflate direct coverage or treat them as new seasonal anchors.

## 4. Minimal consumer changes

### Leave-it-to-Mimi

1. Add an explicit profile and manifest path in `config.py`. In `extract/glossary_sync.py` extend snapshot parsing, profile guards and coverage dispatch. Keep legacy v2 markers, v2-only code and pinned v3 sessions intact. Reuse strict decoding, immutable index interfaces, occurrence matching and display logic from `glossary_v3*.py` behind the new snapshot. Audit exact profile comparisons throughout the command pipeline. Never route v4 through a generic “else v2” branch.
2. Bind the resolver to the **same** derived DB as extraction. Preserve graph playability, reserved entries, export stems, coverage, matcher boundaries and protected translations. Store `glossary_sha256=catalog_sha256` alongside existing `db_sha256`. Give v4 its own matcher version including the resolver revision, e.g. `v4-match1-unit1`, verified through extraction provenance, env, split, workpack binding, dispatch, collect, import and resume. If adding serialized fields, version the closed binding schema. Reject mismatches before mutation. Do not alter existing v2/v3 hashes.
3. In [ops/manifest.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/62b33dc5135a29876789a653679554215f7bcf72/src/mimi/ops/manifest.py) replace the v4 ownership scan with the validated unit index. Keep the canonical installation check pointed at the manifest and retain Agent-only, `SINGLE_UNIT`, live primary unit, `unit_comments` or `room_unit_comments`, `description`, and every linked target check. Require valid positive integer raw context ID and the same unique owner. Never use `target_unit_id` or DB audio IDs as the speaker.
4. For indirect raw IDs use only a verified stored/recomputed [relation](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/62b33dc5135a29876789a653679554215f7bcf72/src/mimi/extract/relations.py) from that DB and table to the exact primary unit. Direct rows take precedence. Respect existing 31/32/61 and room-only 02 scope. Reject conflicting direct evidence, ambiguous/unvoiced claimants and denials on either ID. Without proven linkage withhold the hint. This extension needs its own vectors. Do not move suffix arithmetic into the shared resolver. Exercise `113231 → 113201` and `138231 → 138201` only through that relation.
5. Preserve `comment_voice` with only `name`, `calls_yuuki`, `tone`, `tl_guidance` and per-entry eligibility. A failed target check suppresses the representative's voice. Preserve stale-target failures. Never copy the entire package into prompts, send one voice to all rows or change the response protocol solely for v4.

### Misora-Editor

1. Extend `core/glossary_plugin/{loader,validation,models}.py` to build one owned `ImmutableCatalogue` from validated files, with rules, active entries, `voices_by_entity`, derived exclusions and display indexes. Keep the plugin dormant when OFF/unconfigured. Explicitly configured legacy files retain their own loader. The Story CLI separately selects the v4 manifest. Update `story_batch/verify.py` and other direct file consumers.
2. Make [story_packet.Glossary](https://github.com/ImaterialC/Misora-Editor/blob/5ba37cd74ba579b66f415dd0230f4d36be6ed577/core/story_packet.py) consume this catalogue once. Remove the second raw decode and reciprocal join. Preserve `slice` outputs, per-slot errors, nameplates, cast, canonical requirements and applicable rules. Index internally by ID. If two approved voices collide on an EN packet key, withhold or hold explicitly instead of overwriting. Move policy selection from prose substring checks to a typed audience flag for repository-only guidance.
3. Keep `context.py` evidence boundaries, full ruby protection, bracket handling and session restore rules. A unique permitted speaking label may support story guidance. Mere mentions, ambiguous labels, narration, chapter roster, sprite, filename and unit arithmetic cannot establish the speaker. A gated display fallback cannot authorize a voice. Without a trusted unit, withhold collision-sensitive guidance. Ordinary verified labels do not require a game DB. Where authoritative unit evidence exists, apply the same terminal exceptions and require agreement. Only verified evidence grants the existing restoration waivers.
4. Reconcile the [separate voice-fix handoff](../../Misora/Reports/2026-12-22_Story_Packet_Voice_Resolution_Fix_Handoff.md) against the eventual base. It is outside the pinned main. Include Stechpalm display with Anna guidance when an independently authorized persona label warrants it. Never infer a speaker from a Yuuki address. A bond-story prefix may constrain candidates or veto a collab. It cannot by itself prove who spoke. Review changes to gated fallback behavior as profile changes.
5. In [story_workflow.py](https://github.com/ImaterialC/Misora-Editor/blob/5ba37cd74ba579b66f415dd0230f4d36be6ed577/core/story_workflow.py) record and verify the full snapshot identity at assignment and apply, including any DB binding. The pinned apply path compares rules and rebuilds packets via `story_apply.py`. Keep both checks and add explicit identity equality or retain the original immutable snapshot. Preserve source hashes, addresses, clipboard, undo, save and synchronization behavior.

## 5. Implementation sequence and release gates

| Order | Owner and deliverable | Exit criterion |
|---|---|---|
| 1 | Owner and both leads review this plan. Settle #128 before conversion. | Pin actual accepted master and DB hashes. If merged, keep Lily, Wyrm, alias 1152, updated guards, hints and examples with stable slugs. If deferred, retain the selected baseline and replay the rename separately by ID. Never mix two trees. |
| 2A | Upstream bootstrap PR while v3 is still authoritative. Land durable contract under `docs/glossary/`, schemas, synthetic vectors, native reader, history comparison and dual-format trusted CI. | Merge first. The current [trusted workflow](https://github.com/ImaterialC/PriconneRe-TL/blob/4138fa240ba509d5d7ef4252053a40d3521afe84/.github/workflows/glossary-validation.yml) hardcodes one file, including sparse checkout. Both jobs must acquire complete data trees at exact base and head. Trusted job uses base code and schemas on candidate data only. Neither skip nor weaken that job. |
| 2B | Upstream migration PR on the new base. Convert from one pinned blob deterministically. Switch validator, history, composer, placeholder loader, tests, workflows and proofreader references. | Validate v3→v4 and v4→v4 history by logical ID. Compare every preserved field and rendered lookup with an explicit delta report. Lock a candidate release commit, manifest digest, profiles, resolver revision and fixtures. Keep the last v3 release pinned for existing tools. |
| 3 | Mimi and Misora adapt independently in parallel at that lock. | Each reports supported cases, failures, skips, packet sizes, binding checks and exact consumer/upstream commits. Keep current defaults on their known-good releases until ready. Exercise the v2 fallback regression suite only with a genuine schema-2 fixture. |
| 4 | Coordinate default switch after both consumers pass. | Drain or explicitly invalidate in-flight work. Remove remaining monolith assumptions. Roll back by restoring the previous matching reader, data pin and DB snapshot as a set, never by mixing versions or recompiling v3. |

Use a candidate branch for 2B while old consumers still read the default checkout, or pin them to a separate v3 release tree before merging. A single release has one writable source of truth. Audit hardcoded paths in the local `.agent` overlay and instruction files as well as tracked readers. Update them at cutover without adding ignored local files to Git. Regenerate the manifest as the last mechanical step after a data edit. A DB-only refresh regenerates the derived report and cache, with no glossary edit unless a real lexical or identity exception needs review.

### Mandatory evidence before activation

* **Migration and semantics.** Require set equality for all 437 published IDs at the stated base, 175 canonical characters, 15 aliases, 163 unique voice keys and owners, 136 explicit styles, all 10 slots, both collab denials and all 12 NPC displays. Preserve absent optional fields and reject unknown fields. Check 133 seeds, four derived Maho seasons and five NPC claims. Repeat from the accepted merge base if counts change. Fail on orphaned, multiply owned or inconsistent voices. No silent deduplication by JP or EN.
* **Contract parity.** Freeze the [v3 reference contract](https://github.com/ImaterialC/PriconneRe-TL/blob/4138fa240ba509d5d7ef4252053a40d3521afe84/docs/glossary/CONTRACT.md) and its 115 cases plus 12 policy cases. Port expectations by capability. Add independently authored multi-file cases with expected hashes, outputs and diagnostic categories. Report executed coverage per profile. Keep exact token/tag/slot and ledger semantics, stutters, boundaries, exclusion shadow, ambiguity abstention, avoid tiers, XU003, XUnity escapes, regex protection and immutable no-token sessions. A reference pass cannot certify either downstream profile.
* **Failure injection.** Check malformed paths, missing or oversized files, unknown profiles, duplicate keys/IDs, cycles, broken lexical links, conflicting equal-priority candidates, stale hashes, changed files during acquisition, mixed snapshots, corrupt DB and old-session replay. Failure cannot partially activate a release or authorize more context.
* **Resolver.** Run small synthetic SQLite fixtures offline in CI. Add a previously unseen unit with an existing variant and matching evidence. Require automatic resolution with byte-identical glossary files. Change its credit, remove the profile, introduce a second claimant including an unvoiced one, simulate an exact denial, and require abstention. Exercise profile-only rows, malformed suffixes, groups, indirect comments, mixed linked targets and story ambiguity. Ensure DB changes invalidate the cache.
* **Real data.** At release and every DB refresh, run the read-only census above plus all existing display/guild and consumer playability checks. Report by status and evidence, including newly unresolved rows and join differences. Preserve separate direct and linked eligibility counts. Require the two positive season cases, negative collabs and explicit review of regressions. If the pinned DB is unavailable mark this gate unverified. Never substitute a synthetic pass.
* **Context and lifecycle.** Record actual domains opened for a terms-only lookup, one known voice, a mixed story and a comment pack. Exercise unrelated-domain growth, empty selections, overflow, digest drift, apply/collect, retry, undo and plugin OFF. Verify the absence of unrelated prose from worker payloads.

**Review priorities.** Confirm the conservative kana and actor-credit rule, the handling of indirect comment IDs and gated story labels, and whole-release invalidation. The DB can establish a reproducible relationship under these rules. It cannot guarantee that every future namesake is the same person. The durable fix is to eliminate manually maintained membership lists, expose uncertainty and require reconciliation on each new snapshot.

**Evidence boundary.** This design used pinned Git objects, the companion documents and read-only data analysis. No source changes, migration, suite runs, live worker trials or CI certification were performed.
