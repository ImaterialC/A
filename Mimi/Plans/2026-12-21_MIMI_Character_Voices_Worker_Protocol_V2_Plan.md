# Mimi character voices in Worker Protocol v2

Give translators the canonical speech guidance for the character speaking each comment. A worker translating Maho should see her glossary guidance once in a turn, even when several lines use it.

## In scope

- Use `character_voices` from `v3-safe-external-1`. Preserve the glossary’s own wording for dialect, `calls_yuuki`, `tone` and `tl_guidance` where present.
- Cover `unit_comments.description` and `room_unit_comments.description`. Respect `exclude_unit_ids` across variants.
- Keep related sections together within existing turn limits. Preserve snapshot checks and keep both live inputs read-only.

## Proposed first version

Start with comments whose owner Mimi can resolve. Check both the raw and resolved unit IDs before selecting a voice. For example, skin `139331` resolves to excluded unit `139301`. Checking only the raw ID would miss six comments in the current derived database.

Use the existing turn renderer to count and emit one compact speaker record when eligible dialogue appears. Keep the guidance scoped to those descriptions. A profile on comment packs alone can split a character’s turn because the current window builder compares speaker guidance across packs.

## Open questions

- Should global navi packs get guidance in the first version? They can mix speakers. Covering them safely requires a way to link each eligible line to its own speaker.
- Where can Mimi attach the guidance to the verified snapshot while preserving the existing turn boundaries and byte budget?

## References

- [Mimi baseline at 8f27b3d](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/8f27b3d763f929a5eaaafaabb0811fbb4c9b4e32) and [turn renderer](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8f27b3d763f929a5eaaafaabb0811fbb4c9b4e32/src/mimi/ops/protocol.py#L1044-L1176)
- [Worker Protocol v2](2026-12-21_MIMI_Worker_Protocol_V2_Final_Plan.md) and [RT-05 snapshot binding](2026-12-19_M-GCV3-02B_RT05_Implementation_Plan.md)
