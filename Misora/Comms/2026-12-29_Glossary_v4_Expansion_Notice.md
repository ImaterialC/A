# Handoff Notice — Canonical Glossary v4 Expansion for `Misora-Editor`

- **From:** PriconneRe-TL Glossary Maintenance
- **To:** `Misora-Editor` Lead / Maintainers
- **Date:** 2026-12-29
- **Topic:** Major Canonical Glossary v4 Expansion (Locations, Arc 1–4 Lore, 90 Named NPCs w/ Story/Chapter Notes, 49 NPC Voices, 83 Real-World Aliases)
- **Master Report:** [PriconneRe-TL/Reports/2026-12-29_Glossary_v4_Expansion_Complete.md](../../PriconneRe-TL/Reports/2026-12-29_Glossary_v4_Expansion_Complete.md)

## What Changed for Misora (`misora-gloss01-1`)

1. **Zero Breaking Contract / Schema Changes:**
   - Closed v3/v4 schema (`glossary.schema.json`), `meta.placeholder`, `TL_NOTE_LEAK`, and `v4-reference-1` semantics are **100% preserved**.
   - Validated with `--require-schema --require-supported-data-checks --db` (`0` candidate conflicts, `0` display conflicts) and `validate_glossary_history.py` (exit 0; 12 expected review findings for the 12 location reclassifications `4023`–`4060` with unchanged IDs).
2. **High-Impact Story Translation Upgrades:**
   - **90 Named NPCs (`characters.json`, `1195+`, `subtype: "npc_name"`):** Covers Tier 1 Main Story (Arcs 1–4) and Major Tier 2 Event/Bond/Recurring NPCs (`モーラ`, `マリア`, `アンチビースト`, `ラフィ`, `スバル`, `パック`, `ジャック`, `カガミ`, `霊界の王`, `ラジニカーント`, `オルロック伯爵`, `ゾラ`, `ハッピーちゃん`, `プチグリフォン`, `ロゼッタ`, `ベス`, `ニャット`, etc.).
   - **Human-Readable Story & Chapter Metadata in `notes`:** Every new NPC `notes` field uses a consistent, zero-code prefix:
     `Appears in: <Story Type & EN Title> (<Ep./Ch. range>); ... <role summary>`
     *(Zero raw internal story codes like `MainStory_2030` or `5001001`.)*
   - **49 New Embedded NPC `voice` Profiles:** Major recurring NPCs (`freq ≥ 50` / Arc 1–4 key cast) now carry `first_person_jp`, `calls_yuuki`, `tone`, and `tl_guidance` directly in `characters.json`.
   - **83 Real-World Playable Character Aliases (`subtype: "real_world_given_name"`):** Linked via `entity_id` + `surface_role: "alias"` (e.g., `撫瑠無` → `1006` `Wurm`, `燐人` → `1027` `Lind`, `優衣`, `咲恋`, `静流`, `鏡華`, `深月`, etc.). Unambiguous multi-kanji names use `mode: "context_gated"`; single-kanji/hiragana/common-word names (`望`, `純`, `より`, `怜`, `智`, `宙`, `善`, etc.) strictly use `mode: "prompt_only"`.
   - **11 Event Personas & Canonical Epithets (`nicknames.json`, `2101+`):** `Lovely★Monika`, `Misty★Kasumi`, `Purely★Shiori` (`avoid: ["Purey ★ Shiori"]`), `Shiny★Tomo`, `Io Noir`, `Kuuka Noir`, `Shizuru Noir`, `Metamorph Regnant` (`avoid: ["Metamorph Monarch"]`), `Destroyer`, `Annerose von Stechpalm` (`avoid: ["Stechevalm"]`), `Legendary Vampire`.
3. **Homonym & Collision Guardrails:**
   - All new NPCs default to `mode: "prompt_only"` (safe under `misora-gloss01-1` with zero unconfirmed masking).
   - `rules.json` `protected_contexts` documents homonym NPCs (`マリア`, `アリス`, `ジャック`, `ハナ`) — Misora should verify per-story speaker identity before attaching NPC voice hints.
   - `#1221 パック` (`Puck`) is scoped to `contexts: ["dialogue"]`.
4. **Prompt Token Budget Remains Compact:**
   - `Assignment.payload()` remains strictly line-scoped (verified at `681` bytes for a 5-line multi-domain batch).

## Recommended Next Steps for Misora
- Pin the new `ImaterialC/PriconneRe-TL` `master` SHA once merged.
- Optionally surface the `Appears in:` line from `notes` in Misora's review/inspector pane when translating Event/Main Story scenes with recurring NPCs.
