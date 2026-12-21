# Mimi character voices in Worker Protocol v2

Give translators the canonical speech guidance for the character speaking each comment. A worker translating Maho’s lines should have her Kansai-ben guidance without spending tokens on unrelated voices.

## In scope

- Use `character_voices` from `glossary.json` (`v3-safe-external-1`), including dialect, `calls_yuuki`, `tone` and `tl_guidance`.
- Start with single-speaker descriptions in `unit_comments` (HomeScreen) and `room_unit_comments` (GuildHouse). Leave navi unchanged in the first version.
- Keep turns coherent, limit repeated context and respect `exclude_unit_ids` for each variant.

## Which variants qualify?

**Proposal.** Use the resolved owner’s Japanese base name only when it matches one active character’s canonical `jp` exactly. Follow that character’s `voice_id` to the verified glossary. Skip missing or conflicting identities. A display override, alias, target character or name in the dialogue cannot establish the speaker.

Check `exclude_unit_ids` against both the raw ID and resolved owner. Maho’s exclusion of `139301` also covers skin `139331`. Together they account for 34 descriptions. Every linked occurrence of a deduplicated line must qualify for the same speaker.

| Proposed lookup | Candidate descriptions | Maho |
|---|---:|---:|
| Unique canonical base name | 4,357 | 205 |
| Explicit `db_ref` IDs only | 1,480 | 67 |

These counts come from 14,032 live unit and room descriptions before deduplication or workpack selection. An exact name match can include future variants that share a name but differ in voice. Those depend on exclusions being kept current.

## How a turn could work

For a turn with skills and several Maho comments, show one compact `speaker` record scoped to the comments. A turn containing only skills gets none. The existing equality check can split these sections if only the comment pack has `speaker_guidance`.

**Proposal.** At dispatch, use the checked glossary snapshot and linked contexts to add optional comment guidance before the worker packet is hashed. Keep RT-05 workpacks unchanged. Have the renderer count the record in each trial window and emit it only for eligible dialogue in the final window. Leave the existing v2 glossary behavior intact.

## Open questions

- Should variants inherit guidance from a unique canonical base name, or must the glossary list each owner ID explicitly?
- Which voice fields are worth sending once per turn?

## References

- [Mimi baseline at 8f27b3d](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/8f27b3d763f929a5eaaafaabb0811fbb4c9b4e32) and [turn renderer](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8f27b3d763f929a5eaaafaabb0811fbb4c9b4e32/src/mimi/ops/protocol.py#L1044-L1176)
- [Worker Protocol v2](2026-12-21_MIMI_Worker_Protocol_V2_Final_Plan.md) and [RT-05 snapshot binding](2026-12-19_M-GCV3-02B_RT05_Implementation_Plan.md)
