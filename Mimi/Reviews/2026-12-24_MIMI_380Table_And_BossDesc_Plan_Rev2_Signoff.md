# Mimi 380-Table, Export Routing Overhaul & BossDesc Plan (Rev 2) — Sign-Off

**Date:** 2026-12-24  
**Plan Reviewed:** `Mimi/Plans/2026-12-24_MIMI_380Table_And_BossDesc_Adaptation_Plan.md` (`ImaterialC/A@7cb5cac3a5c02a7255e0fe9cb23742280b25640b`)  
**Verdict:** **READY (Approved for Phased Execution — Starting with PR 0.5)**

## Locked Owner Decisions (`Q-R1` – `Q-R4`)

1. **`Q-R1` — GuildHouse Shared Routing (Option G2, exact filename `0_MasterDB/GuildHouse_Shared.txt`):**
   - Route only multi-unit/shared `room_unit_comments.description` lines (~338 unique) to `0_MasterDB/GuildHouse_Shared.txt`.
   - Keep single-unit/costume-specific `room_unit_comments.description` lines (~8,745 unique) inside each unit's `0_MasterDB/Units/<Unit>_<ID>.txt` under one clean `// --- room_unit_comments.description ---` header.
2. **`Q-R2` — Playable Unit Priority & Ex-NPC Promotion:**
   - Disable sparse-unit folding for canonical playable units so every playable character keeps its `unit_data.unit_name` in `0_MasterDB/Units/<Unit>_<ID>.txt`.
   - Prioritize playable units over NPC/guest/secondary mentions (including "former NPC -> now playable" cases, so future NPCs promoted to playable automatically migrate cleanly into `Units/<Unit>_<ID>.txt`).
   - Route multi-unit real-world names (`unit_background.unit_name`) into `0_MasterDB/Profiles.txt`.
3. **`Q-R3` — `0_MasterDB/Locations.txt` Scope:**
   - Start with `unit_background.bg_name` in PR 0.5; extend with `worldmap.name` / `content_map_data.name` in PR 2 (Phase 2C), keeping quest/dungeon areas in `Quests.txt` / `Dungeon.txt`.
4. **`Q-R4` — Phased Delivery Sequence:**
   - **PR 0.5 (Now):** Export Routing & Indexing Overhaul on the 51-table baseline (`origin/main` @ `4eb75262`) with 100% key/value parity proof.
   - **PR 1 (Next):** Phase 0 (Kyouka v3 provenance + `PRESERVE_LAST_KNOWN` safeguard + `last_snapshot_id` guard + composite/string PKs + Global `global_column` aliasing) + Phase 1 (26 Enemies/Bosses/Combat tables + `PriconneBossDescFixup.dll` Rev 3 literal alignment + `mimi audit-boss-coverage`).
   - **PR 2 & PR 3 (Later):** Phases 2A–2C and Phase 3.
