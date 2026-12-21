# Mimi character voices in Worker Protocol v2

Give translators the canonical speech guidance for the verified owner of each comment. Priconne Maho’s seasonal variants should share her speech style. Maho Nishizumi from Girls und Panzer must never inherit it.

- Use the shared `PriconneRe-TL/docs/glossary/glossary.json` (`v3-safe-external-1`) as the sole authority for unit-to-character mappings and `character_voices`. Mimi must never maintain its own glossary, variant list, voice text or fallback overrides.
- Start with single-speaker descriptions in `unit_comments` (HomeScreen) and `room_unit_comments` (GuildHouse). Leave navi unchanged in the first version.

## 1. Review variant IDs in PriconneRe-TL

**One identity per ID.** The [glossary contract](https://github.com/ImaterialC/PriconneRe-TL/blob/a0c905458c3fd58ac8f047494e950ef563ea257b/docs/glossary/CONTRACT.md#L17-L25) separates display from identity. A name, alias or `unit_overrides` match cannot establish a speaker.

| Character | Unit IDs | `chara_type` in the reference DB | Voice outcome |
|---|---|---|---|
| Priconne Maho | `101001` | 10 | Entry `1108` → `maho` |
| Maho variants | `110601`, `116001`, `123101`, `131001` | 10 | Same voice once reviewed and listed |
| GuP Maho | `139301` | 393 | Never use `maho`, despite the shared display reference |
| Priconne Rin and Deremas Rin | `102601` and `112501` | 26 and 125 | Keep identities separate |

Start with entry `1108`. Keep `db_ref.base_unit_id`, `voice_id` and exclusions intact. Add only reviewed variants to the existing `db_ref.unit_ids` array upstream. Use the same check for other families. No schema change.

The 27 voiced entries currently list only base IDs. The older `master.db` suggests 84 additional IDs by matching single-character `chara_type` values. All exist in the derived DB, which lacks `chara_identity`. These are review candidates only. Mimi can ship with the current 27 IDs.

| ID coverage | HomeScreen | GuildHouse | Total | Maho |
|---|---:|---:|---:|---:|
| Current glossary | 428 | 1,052 | 1,480 | 67 |
| If all 84 candidates are approved | 1,391 | 2,966 | 4,357 | 205 |

These are potential matches among 14,032 rows before filtering and deduplication. The supplied live files stay read-only.

Check each proposed link for conflicting claims, including unvoiced characters. Run the upstream history check and `validate_glossary.py --require-schema --require-supported-data-checks --db <derived-db>`. Confirm display output stays stable for other consumers. Refresh Mimi’s snapshot and regenerate packs after a published change.

## 2. Pass one voice per Agent turn in Mimi

**Dispatch.** For Agent mode only, pass the mode from `wizard.start` and `auto_flow.auto_start` to `manifest.verify_generation`. Use the verified canonical v3 snapshot already loaded. Resolve the bound unit to one active canonical character via either `db_ref` field. Follow `entry.voice_id` and verify the reciprocal `entity_id`. Omit the hint if trust or identity is uncertain.

**Check every linked row.** In `target_state`, reuse the checked rows. Each must be an allowed description with the same single owner as the pack. Check both raw `context_json.unit_id` and resolved `primary_unit_id` against `exclude_unit_ids`. Skin `139331` resolves to `139301`. Any mismatch or veto disqualifies that representative. Keep existing drift failures.

**Packet.** In `project_packet`, freeze one optional `comment_voice` before hashing. Send `name` from `entry.en` plus `calls_yuuki`, `tone` and `tl_guidance` verbatim. Mark eligible entries. Leave legacy `speaker_guidance` alone because its equality check would split neutral and voiced packs.

**Turn.** In `protocol._build_turn_window` and `_render_window_lines`, emit one `speaker` line only if marked rows fit. Count the full line (327 bytes for Maho) and scope markers on each trial. Keep unit and speaker boundaries. Above 12,000 bytes, move overflow to the next turn. Preserve the full hint and existing `oversized` behavior for an indivisible entry.

**Scope.** Use one `voice` flag in section defaults when all rows qualify, otherwise mark only eligible rows. In `agent_job.prompt` and `AGENT_RULES`, treat the hint as reference data for marked dialogue only.

| Example within one ordinary turn | Scope sent | Effect |
|---|---|---|
| Skills, slots 1–2 | No marker | Use factual skill wording |
| HomeScreen, slots 3–5 | One section marker | Use Maho’s Kyoto-ben guidance and Ouji-han where appropriate |
| GuildHouse, slot 6 verified and slot 7 ambiguous | Mark only row 6 | Slot 7 gets no speaker guidance |

## Acceptance checks

- `test_m_ops_01_dispatch_collect.py` covers base and listed variants, homonyms, unknown IDs, conflicting links and exclusions on either ID. Expect zero Priconne Maho hints across 34 GuP rows, including six skins.
- `test_worker_protocol_v2.py` checks mixed sections, both pack orders, long guidance, the 12,000-byte boundary and resume. Compare bytes, turns and entry order. No lost or duplicated dialogue.
- Keep `test_workpack_rt05_snapshot_binding_and_antidrift.py` unchanged. Verify null v3 `speaker_profile`, no glossary export, unchanged v2, ZIP and GitHub behavior, and no reinterpretation of frozen jobs. No changes to extraction, splitting, storage or collection.

## References

- [Mimi baseline at 8f27b3d](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/8f27b3d763f929a5eaaafaabb0811fbb4c9b4e32) and [turn renderer](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8f27b3d763f929a5eaaafaabb0811fbb4c9b4e32/src/mimi/ops/protocol.py#L1044-L1176)
- [Worker Protocol v2](2026-12-21_MIMI_Worker_Protocol_V2_Final_Plan.md) and [RT-05 snapshot binding](2026-12-19_M-GCV3-02B_RT05_Implementation_Plan.md)
