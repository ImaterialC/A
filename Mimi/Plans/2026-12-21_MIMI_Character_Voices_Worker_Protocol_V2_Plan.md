# Mimi character voices in Worker Protocol v2

Give translators the canonical speech guidance for the verified owner of each comment. Priconne Maho’s seasonal variants should share her speech style. Maho Nishizumi from Girls und Panzer must never inherit it.

## In scope

- Use `character_voices` from `glossary.json` (`v3-safe-external-1`), including dialect, `calls_yuuki`, `tone` and `tl_guidance`.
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

**Proposal for variant coverage.** All 27 voiced characters currently list only a base ID. Review additional IDs in the existing `db_ref.unit_ids` field in a separate glossary change. Keep both live inputs read-only during planning. Mimi would use only the trusted glossary snapshot and the comment’s verified owner at dispatch.

Kyouka’s separate, older `master.db` has `chara_identity`. The supplied derived DB lacks this table. For review only, match each base to its positive `chara_type`, exclude multi-character rows and check each candidate in the current data. All 27 bases map to distinct types. All 84 extra candidates exist in the derived DB. The [existing schema](https://github.com/ImaterialC/PriconneRe-TL/blob/a0c905458c3fd58ac8f047494e950ef563ea257b/docs/glossary/glossary.schema.json#L272-L285) can store them without a new runtime database or lookup file.

| ID coverage | HomeScreen | GuildHouse | Total | Maho |
|---|---:|---:|---:|---:|
| Current glossary | 428 | 1,052 | 1,480 | 67 |
| If all 84 candidates are approved | 1,391 | 2,966 | 4,357 | 205 |

These are candidate descriptions before deduplication and workpack selection. The second row is a projection from ID relationships. It does not authorize the candidates.

## How a turn could work

For a turn with skills and several Maho comments, show one compact `speaker` record scoped to the comments. A turn containing only skills gets none. The existing equality check can split these sections if only the comment pack has `speaker_guidance`.

**Proposal.** At dispatch, derive optional comment guidance from a trusted, verified snapshot and checked linked contexts before hashing the packet. Keep RT-05 workpacks unchanged. Count one bounded, delimited speaker record during each trial render and scope it to eligible comments in the final window. Preserve v2 glossary behavior.

## Open questions

- Should the first release include a separate upstream review of the 84 candidate variant IDs, or should Mimi initially use only the IDs already listed?
- Which voice fields are worth sending once per turn?

## References

- [Mimi baseline at 8f27b3d](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/8f27b3d763f929a5eaaafaabb0811fbb4c9b4e32) and [turn renderer](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8f27b3d763f929a5eaaafaabb0811fbb4c9b4e32/src/mimi/ops/protocol.py#L1044-L1176)
- [Worker Protocol v2](2026-12-21_MIMI_Worker_Protocol_V2_Final_Plan.md) and [RT-05 snapshot binding](2026-12-19_M-GCV3-02B_RT05_Implementation_Plan.md)
