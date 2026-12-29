# Handoff Notice — Canonical Glossary v4 Expansion for `Yuni-s-Lexicon`

- **From:** PriconneRe-TL Glossary Maintenance
- **To:** `Yuni-s-Lexicon` Lead / Maintainers
- **Date:** 2026-12-29
- **Topic:** Major Canonical Glossary v4 Expansion (Locations 4→133, Terms 56→117, NPCs +90 w/ Human-Readable Story/Chapter Notes, Real-World Aliases +83)
- **Master Report:** [PriconneRe-TL/Reports/2026-12-29_Glossary_v4_Expansion_Complete.md](../../PriconneRe-TL/Reports/2026-12-29_Glossary_v4_Expansion_Complete.md)

## What Changed for Yuni's Lexicon

1. **Zero Breaking Schema / Manifest Changes:**
   - `docs/glossary/manifest.json` (`schema_version = 4`) and all 9 domain JSON filenames remain unchanged.
   - Published IDs are monotonic; 12 existing location IDs (`4023`–`4060`) moved from `terms.json` into `locations.json` with `"subtype": "location"` while keeping their exact integer IDs.
2. **Rich Public-Safe Metadata Ready for Web & Discord Cards:**
   - **`locations.json` (`4 → 133`):** Now populates a full Locations tab (83 Main Quest areas, 10 named Dungeons, 3 Travel areas, 4 Mirage Nemesis domains, world regions, and Arc 1–4 landmarks).
   - **`terms.json` (`56 → 117`):** Covers official in-game `glossary_detail` lore, all 17 `unit_profile` races, 8 battle roles, Arc 1–4 lore terms, and currencies/modes.
   - **`characters.json` (`194 → 367`):** Includes 90 Named NPCs (`subtype: "npc_name"`) and 83 real-world playable character aliases (`subtype: "real_world_given_name"`, linked via `entity_id`).
   - **Parseable `Appears in:` Convention in `notes`:** Every new NPC `notes` string starts with human-readable story & chapter appearances (e.g., `Appears in: Main Story Arc 2 Ch. 13 (The Captive Ameth) (Ep. 8, Ep. 10); Event "Dive Astrum..." (Ep. 4, Ep. 5). ...`) with **zero raw internal story codes** and **zero private game dialogue text** — safe for public GitHub Pages and Discord `/lookup` cards.
3. **Community Proposal & `avoid` Guards:**
   - Ballot J (`J-01`–`J-40`) locked canonical spellings and `avoid` lists for 40 observed drifts (including `Wurm` #1006, `Flora Lake`, `Iris Woodlands`, `St. Theresa's Girls' Academy`, `Oni`, `Umamusume`, `Omnifork`, `Metamorph Regnant`, `Anti-Beast`, `Petit Griffon`, `Puck`, `Last Dragon`, `Ghost Goushin`, `Stechpalm`, `Purely★Shiori`).
   - Dual-role guild/location entities (`3004`, `3013`, `3015`, `3016`, `3023`) remain in `guilds.json` with explicit dual-role annotations in `notes`.

## Recommended Next Steps for Yuni's Lexicon
- Once merged to `ImaterialC/PriconneRe-TL` `master`, update the pinned glossary SHA in Yuni's sync pipeline.
- Verify UI pagination/filtering on the expanded `locations.json` (133 items) and `characters.json` (`subtype: "npc_name"` vs `"avatar_name"` vs `"real_world_given_name"`).
- Optional: parse the `Appears in: ...` prefix in `notes` to render a clean "First/Main Appearances" badge on NPC cards in Web and Discord.
