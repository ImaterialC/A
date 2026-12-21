# Mimi character voices in Worker Protocol v2

Give translators the canonical speech guidance for the verified owner of each comment. Priconne Maho’s seasonal variants should share her speech style. Maho Nishizumi from Girls und Panzer must never inherit it.

## In scope

- Use the shared `PriconneRe-TL/docs/glossary/glossary.json` (`v3-safe-external-1`) as the sole authority for unit-to-character mappings and `character_voices`. Mimi must never maintain its own glossary, variant list, voice text or fallback overrides.
- Start with single-speaker descriptions in `unit_comments` (HomeScreen) and `room_unit_comments` (GuildHouse). Leave navi unchanged in the first version.
- Keep turns coherent and limit repeated context. Require positive speaker identity and enforce `exclude_unit_ids`. Never infer identity from a name or display override.

## How to identify a speaker

**Use IDs for identity.** Resolve the comment’s owner with Mimi’s existing rules. Match that owner to one active canonical character through `db_ref.base_unit_id` or `db_ref.unit_ids`. Follow `entry.voice_id` and verify that the profile’s `entity_id` points back to the entry. The [glossary contract](https://github.com/ImaterialC/PriconneRe-TL/blob/a0c905458c3fd58ac8f047494e950ef563ea257b/docs/glossary/CONTRACT.md#L17-L25) separates display from speaker identity. Missing or conflicting evidence means no voice hint.

Check the raw and resolved IDs against the profile’s exclusions. Skin `139331` resolves to `139301`, so both must stay outside Maho’s voice. Check every linked occurrence of a deduplicated line. Withhold the shared hint if any occurrence is ineligible or disagrees. An exclusion can veto a match. Its absence cannot establish one.

| Character | Unit IDs | `chara_type` in the reference DB | Voice outcome |
|---|---|---|---|
| Priconne Maho | `101001` | 10 | Entry `1108` → `maho` |
| Maho variants | `110601`, `116001`, `123101`, `131001` | 10 | Same voice once reviewed and listed |
| GuP Maho | `139301` | 393 | Never use `maho`, despite the shared display reference |
| Priconne Rin and Deremas Rin | `102601` and `112501` | 26 and 125 | Keep identities separate |

**Shared glossary work.** Review the 84 candidate variant IDs upstream in PriconneRe-TL. Add only verified relationships to the existing `db_ref.unit_ids` on the canonical entries. Preserve `base_unit_id`, reciprocal voice references and exclusions. Check for conflicting ownership and compatibility with other consumers. The current 27 voiced entries list only a base ID.

Kyouka’s separate, older `master.db` has `chara_identity`. The supplied derived DB lacks this table. For review only, match each base to its positive `chara_type`, exclude multi-character rows and check each candidate in the current data. All 27 bases map to distinct types. All 84 extra candidates exist in the derived DB. The [existing schema](https://github.com/ImaterialC/PriconneRe-TL/blob/a0c905458c3fd58ac8f047494e950ef563ea257b/docs/glossary/glossary.schema.json#L272-L285) can store them without a new runtime database or lookup file.

| ID coverage | HomeScreen | GuildHouse | Total | Maho |
|---|---:|---:|---:|---:|
| Current glossary | 428 | 1,052 | 1,480 | 67 |
| If all 84 candidates are approved | 1,391 | 2,966 | 4,357 | 205 |

**Mimi work.** Use only the IDs published in the shared file. Until a variant is listed, omit its hint. Resolve IDs in memory from the verified snapshot. Any approved update goes through the existing snapshot refresh and workpack generation flow. Never reinterpret an existing job with a newer glossary. Counts above are candidates before deduplication and workpack selection.

## How a turn could work

For a turn with skills and several Maho comments, show one compact `speaker` record scoped to the comments. A turn containing only skills gets none. The existing equality check can split these sections if only the comment pack has `speaker_guidance`.

**Proposal.** At dispatch, derive the relevant fields from the trusted snapshot and checked linked contexts. Include them in the worker packet before hashing it. This is frozen context for that job only. Keep RT-05 workpacks unchanged and omit the full glossary. Count one delimited speaker record during each trial render and scope it to eligible comments in the final window. Preserve v2 glossary behavior.

## What the worker sees

**Send four fields once per eligible turn.** Set `name` from the canonical entry’s `en`. Copy `calls_yuuki`, `tone` and `tl_guidance` from its linked voice without summarizing, translating or truncating them. One current `tl_guidance` value has 284 characters, beyond the legacy 240-character cut. Keep `first_person_jp` and `speech_markers_jp` in the shared glossary. Treat voice text as reference data only.

| Selected speaker record | Median | Maho | Largest |
|---|---:|---:|---:|
| Four fields | 288 B | 327 B | 492 B |

These sizes include the UTF-8 JSONL newline. The median across 27 profiles falls from 401 to 288 bytes when the two Japanese arrays are omitted. Token counts vary by model.

## When a turn is nearly full

**Keep the complete guidance.** Count its bytes in the [existing window builder](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8f27b3d763f929a5eaaafaabb0811fbb4c9b4e32/src/mimi/ops/protocol.py#L1085-L1176). Move overflow to the next turn. Keep the existing unit and speaker boundaries. Allow other sections for the same unit to stay together without applying dialogue guidance to them. A change from a neutral section to a voiced comment alone should never force a split.

For example, a hypothetical 11,800-byte turn would reach 12,127 bytes with Maho’s 327-byte record. Split the first pack at an entry boundary or move a later pack intact to the next turn, following the existing rules. Recompute the speaker record from the admitted entries on every turn and on resume. If all dialogue moves to the next turn, its guidance moves with it.

**Single-entry exception.** Preserve the worker’s existing behavior if one indivisible entry plus its guidance exceeds 12,000 bytes. Send it alone with the full guidance and report `oversized` in the JSON view. The longest raw descriptions measured 189 bytes for HomeScreen and 126 bytes for GuildHouse. Those figures exclude glossary terms and other packet context.

## What success looks like

- A verified seasonal Maho unit gets the same four fields as her base unit. GuP Maho and its skin get none. Unmapped or conflicting owners and mixed linked occurrences never inherit a voice.
- A turn with several eligible comments gets one full `speaker` record. Skills alone, navi and unrelated sections get none. The worker applies voice guidance only to eligible dialogue.
- Trial and final renders agree on byte counts. A resumed turn includes the guidance exactly when eligible dialogue remains. No entry is lost or repeated when overflow moves to another turn.
- Existing RT-05 snapshot and drift checks, glossary v2 behavior and previously frozen jobs stay intact. No second glossary is created.

## References

- [Mimi baseline at 8f27b3d](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/8f27b3d763f929a5eaaafaabb0811fbb4c9b4e32) and [turn renderer](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8f27b3d763f929a5eaaafaabb0811fbb4c9b4e32/src/mimi/ops/protocol.py#L1044-L1176)
- [Worker Protocol v2](2026-12-21_MIMI_Worker_Protocol_V2_Final_Plan.md) and [RT-05 snapshot binding](2026-12-19_M-GCV3-02B_RT05_Implementation_Plan.md)
