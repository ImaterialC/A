# Handoff Notice — Canonical Glossary v4 Expansion for `Leave-it-to-Mimi`

- **From:** PriconneRe-TL Glossary Maintenance
- **To:** `Leave-it-to-Mimi` Lead / Maintainers
- **Date:** 2026-12-29
- **Topic:** Major Canonical Glossary v4 Expansion (442 → 816 entries; 167 → 216 voices) + `0_MasterDB` Consistency Alignment
- **Master Report:** [PriconneRe-TL/Reports/2026-12-29_Glossary_v4_Expansion_Complete.md](../../PriconneRe-TL/Reports/2026-12-29_Glossary_v4_Expansion_Complete.md)

## What Changed for Mimi

1. **Zero Breaking Contract Changes:**
   - `docs/glossary/manifest.json` (`schema_version = 4`), `docs/glossary/units.json`, `docs/glossary/variants.json`, `meta.placeholder`, and `TL_NOTE_LEAK` are **unchanged**.
   - `tools.glossary.units.resolve(master_cdb_derived.db)` against the `2026-12-25` DB snapshot reports **0 `unknown_suffixes`** and **0 `unresolved_sources`** across 467 units.
2. **Massive `0_MasterDB` Coverage Gains:**
   - **`locations.json` (`4 → 133`):** Now covers **100%** of `quest_area_data` (83 Normal areas), `dungeon_area` (10 named dungeons), `travel_area_data` (3), `mirage_nemesis_area` (4), `worldmap` (`エルピス島`), and 12 reclassified location IDs (`4023`–`4060`) moved from `terms.json` with identical IDs.
   - **`terms.json` (`56 → 117`):** Now covers all lore-relevant `glossary_detail` entries, **100%** of `unit_profile` single races (17 races), **100%** of `unit_role_type` (8 battle roles), and `ConstText` currencies/modes.
   - **`characters.json` (`194 → 367`):** Added 90 Named NPCs (with 49 new `voice` profiles) and 83 real-world playable character aliases (`entity_id` + `surface_role: "alias"`).
3. **UI / Shop Safety Confirmed:**
   - `#1221 パック` (`Puck`, `avoid: ["Pack"]`) is explicitly scoped to `contexts: ["dialogue"]` so `context="ui"` / shop / battlepass / jewel pack lines (`デイリージュエルパック効果`, etc.) will **never** false-flag.
   - All new locations and terms use `mode: "prompt_only"` — zero risk of unexpected placeholder masking in structured `ui`/`profile`/`unit_name` contexts.
4. **Canonical `0_MasterDB` Spelling Alignments (Ballot J):**
   - `Flora Lake`, `Iris Woodlands`, `Dorothea Wetlands`, `Themis Snowpeaks`, `Propina Cape`, `Sugarbloom Crossroads`, `Elven Forest`, `Prano Plains`, `Marjan Coast`, `St. Theresa's Girls' Academy`, `Jupiter Forest`, `Mercuria Bay Entrance`, `Skadia Mountains`, `Gio Gehenna`, `Gio Nivlhel`, `Oni` (`鬼族`), `Umamusume` (`ウマ娘`), `Mechanoid` (`機械人族`), `Angelkin` (`天使族`), `Jewel Rabbitfolk` (`宝石兎族`).

## Recommended Next Steps for Mimi
- Once the expansion commit lands on `ImaterialC/PriconneRe-TL` `master`, pin the new revision SHA and rebuild `units.resolve(db)`.
- Optional: run `python tools/glossary/audit_corpus_gaps.py --db <db_path>` after future DB refreshes to catch newly added areas, dungeons, or races early.
