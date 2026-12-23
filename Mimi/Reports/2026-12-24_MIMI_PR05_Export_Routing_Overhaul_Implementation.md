# Leave-it-to-Mimi PR 0.5 — Export Routing & Indexing Overhaul (Implementation Report)

**Date:** 2026-12-24  
**Branch / Base:** `feat/export-routing-overhaul` branched cleanly from `origin/main` @ `4eb752620a3c84baa13a59dd064bf4e812d77312`  
**Scope:** PR 0.5 only (51-table baseline; zero PR 1 380-table / Kyouka v3 / BossDesc changes)  
**Plan / Sign-Off:** `Mimi/Plans/2026-12-24_MIMI_380Table_And_BossDesc_Adaptation_Plan.md` (`ImaterialC/A@7cb5cac`), `Mimi/Reviews/2026-12-24_MIMI_380Table_And_BossDesc_Plan_Rev2_Signoff.md` (`ImaterialC/A@a6e53b4`)

---

## Changes

- **`src/mimi/extract/relations.py` (+7/-3):**
  - Renamed `UNIT_CONSOLIDATED_TABLES` → `UNIT_OWNED_TABLES` (retaining `UNIT_CONSOLIDATED_TABLES = UNIT_OWNED_TABLES` alias) so DB-level `owner_scope = 'SINGLE_UNIT'` and `primary_unit_id` are preserved verbatim for `splitter.py` unit-first workpacks and speaker voice attribution, decoupled from export file destinations.
- **`src/mimi/xuat/ownership.py` (+341/-70):**
  - Added dedicated file constants (`VOICE_ACTORS_REL_PATH`, `PROFILES_REL_PATH`, `LOCATIONS_REL_PATH`, `SKILLS_SHARED_REL_PATH`, `GUILDHOUSE_SHARED_REL_PATH` = exact `0_MasterDB/GuildHouse_Shared.txt`) and `is_field_sectioned_path()`.
  - Replaced alphabetical `rep = eligible[0]` with deterministic `_select_authoritative_rep()` backed by explicit `_FIELD_AUTHORITY_RANK` and `_TABLE_AUTHORITY_RANK`, preferring rows that match the chosen destination (`_row_matches_destination`, so non-playable `unit_data.unit_name` `'精霊'` does not emit a `unit_data.unit_name` header inside `Profiles.txt`), canonical playable unit ownership, and playable-owned rows over unowned rows.
  - Rewrote `_determine_key_destination()` with deterministic precedence:
    1. Canonical playable `unit_data.unit_name` (unique playable owner or unique standard roster ID `100000 <= unit_id < 170000`) → `0_MasterDB/Units/<Unit>_<ID>.txt`, outranking Tier-3 secondary references (`emblem_data`, `tips`, `dear_story_detail`, `*_navi_comment.character_name`, `caravan_buddy.name`) and `90xxxx`/`170xxx`/`190xxx` duplicates (future NPC → playable promotions automatically migrate out of `Z_Shared.txt`).
    2. `unit_profile.voice` → `0_MasterDB/VoiceActors.txt` (`VoiceActors`).
    3. `unit_profile.{catch_copy,self_text,favorite,guild,race,age,weight,blood_type}` → `0_MasterDB/Profiles.txt` (`Profiles`).
    4. `unit_background.bg_name` → `0_MasterDB/Locations.txt` (`Locations`).
    5. `room_unit_comments.description` (Option G2) → single-unit stays in `Units/<Unit>_<ID>.txt`; multi-unit/unowned routes to `0_MasterDB/GuildHouse_Shared.txt` (`GuildHouse_Shared`).
    6. Remaining tables (ignoring Tier-3 secondary refs when classifying ownership): single-unit unit-owned rows (incl. `unit_data.comment` with standard-roster tie-break and `unit_profile.unit_name` / `unit_background.unit_name` fallback) → `Units/<Unit>_<ID>.txt`; multi-unit/unowned `unit_background.unit_name` → `Profiles.txt`; shared/unowned playable `skill_data`/`skill_action` → `0_MasterDB/Skills_Shared.txt` (`Skills_Shared`); single primary catalog → `0_MasterDB/<Category>.txt`; genuine cross-domain residuals + curated pattern rules → `0_MasterDB/Z_Shared.txt`.
  - Disabled sparse-unit folding for canonical playable units (kept optional `populated_skill_units` kwarg accepted for caller compatibility).
  - Updated per-file sort keys so section identity always precedes `record_group_key`:
    - Field-sectioned files (`Units/`, `VoiceActors`, `Profiles`, `Locations`, `Skills_Shared`, `GuildHouse_Shared`, `Z_Shared`): `(kind, table_order, field_order, source_table, field_path, _group_sort_key, len(decoded_jp), decoded_jp)`.
    - Table-sectioned catalogs: `(kind, table_order, source_table, _group_sort_key, field_order, decoded_jp)`.
- **`src/mimi/xuat/exporter.py` (+17/-5):**
  - Switched `is_catalog_file` to `not is_field_sectioned_path(rel_path)`.
  - Routed shared/unowned whole-popup `skill_effects` merges to `SKILLS_SHARED_REL_PATH` (`category="Skills_Shared"`), preserving `--category Skills` / `SkillEffects` / `Skills_Shared` filtering.
  - Added `_assert_unique_section_headers()` guard on every emitted `ExportFilePlan` (both literal and post-`skill_effects`-merge).

## Edge Cases & Subtle Findings Flagged

1. **`unit_background.unit_name` (52 IRL names in live `data/mimi.db`):** All 52 non-`unit_data` IRL names (`春咲 ひより`, `草野 優衣`, etc.) have `owner_scope = 'SINGLE_UNIT'` (1 base row each in `unit_background`). Under the literal rule, single-unit IRL names route into each unit's `Units/<Unit>_<ID>.txt` (`// --- unit_background.unit_name ---`), while any multi-unit/unowned IRL name (e.g., once `actual_unit_background` is added in PR 2C) automatically routes to `Profiles.txt`. Flagged in case owner prefers all IRL names grouped in `Profiles.txt` regardless of unit count.
2. **Unowned `room_unit_comments.description` (33 lines on live DB):** Sampled rows are `unit_id=132803`, `132804` (suffixes `03`/`04` not resolved by `relations.py`) and `190901` (non-playable). They route cleanly to `0_MasterDB/GuildHouse_Shared.txt`; all 8,996 single-unit lines stay in `Units/<Unit>_<ID>.txt`.
3. **`Furniture.txt` repeated headers fixed (empirical catch):** Live `0_MasterDB/Furniture.txt` had **812** headers (406× `// --- room_item ---` + 406× `// --- room_item_detail ---`) because both share `table_order=10` and `record_group_prefix="room_item"`. Adding `x.source_table` before `_group_sort_key()` collapses `Furniture.txt` to **2** clean headers while preserving adjacent `name` + `description` pairing for all single-table entity catalogs (`Equipment.txt`, `Items.txt`, `ExEquipment.txt`, `Caravan.txt`, `Quests.txt`, `StoryTitles.txt`, `Events.txt`, `Enemies.txt`, `Talent.txt`, `Abyss.txt`).
4. **`unit_profile.unit_name` typo variants (3 Pecorine rows):** `ぺコリーヌ（ニューイヤー／オーバーロード／プリンセス）` (hiragana `ぺ`) absent from `unit_data.unit_name` route into their respective `Units/Pecorine (...)_<ID>.txt` files via the single-unit fallback rather than leaking into `Z_Shared.txt`.
5. **Cross-file single-winner overlaps:** `'ルーセント学院'` (`unit_profile.guild` ∩ `unit_background.bg_name` ∩ `emblem_data`) routes to `Profiles.txt` (`unit_profile.guild` rank 19 < `bg_name` 25 < `emblem_data` 500); `'精霊'` (non-playable `unit_data.unit_name` ∩ `unit_profile.race`) routes to `Profiles.txt` with `unit_profile.race` as section header (thanks to `_row_matches_destination`).
6. **`effective-map`, `undo`, `bootstrap_from_managed_tree()`, `sync_manual_edits()`, `compute_managed_orphans()`:** Verified path-agnostic by static inspection (keyed by `key_collapsed_sha`, `managed_files`, and `manifest.json` `rel_path` entries). Live runtime verification remains unrun.

## Verification Run (Hard Stop)

- `py -3.12 -m py_compile src/mimi/extract/relations.py src/mimi/xuat/ownership.py src/mimi/xuat/exporter.py`: **PASS (exit 0)**.
- **Unverified:** Unit/regression tests, `pytest`, `ruff`, disposable live 51-table export key-parity diff, `effective-map --staged`, `bootstrap_from_managed_tree()`, `sync_manual_edits()`, and `undo` checks were NOT run (left to Chores Agent per hard stop).

---

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: src/mimi/extract/relations.py (UNIT_OWNED_TABLES alias), src/mimi/xuat/ownership.py (authoritative precedence, dedicated file routing incl. GuildHouse_Shared.txt, disabled playable sparse-unit folding, single-header sort keys), src/mimi/xuat/exporter.py (is_field_sectioned_path, Skills_Shared.txt skill_effects merge, _assert_unique_section_headers)
- Test Focus:
  1. Disposable live 51-table DB key/value parity diff (before origin/main @ 4eb75262 vs feat/export-routing-overhaul) verifying 100% key/value set equality, zero duplicate '// --- ... ---' headers across ALL emitted files (incl. Furniture.txt, Units/*.txt, Z_Shared.txt), expected Z_Shared.txt reduction (~926 -> ~90-96 lines), and exact filenames (VoiceActors.txt, Profiles.txt, Locations.txt, Skills_Shared.txt, GuildHouse_Shared.txt).
  2. Unit tests covering: Tier-1/Tier-2 vs Tier-3 precedence; playable unit_data.unit_name staying in Units/ (incl. guest/special duplicates 100101/900103, 105701/170101, 106601/906601, 118501/190801 & ex-NPC promotion); non-playable unit_data.unit_name ('精霊') header inside Profiles.txt; GuildHouse_Shared.txt (G2); Skills_Shared.txt (incl. shared skill_effects); disabled sparse-unit folding; Furniture.txt single-header check; owner_scope/primary_unit_id preserved for splitter.py unit-first workpacks; upgrade orphan pruning + undo + bootstrap_from_managed_tree() + sync_manual_edits() + effective-map --staged.
- Remaining Chores: author tests/test_export_routing_and_indexing.py, run disposable live 51-table key-parity check, run full pytest & ruff check src tests, inspect live diff for unit_background.unit_name (52 IRL names) & GuildHouse_Shared.txt (33 unowned rows), commit/push PR 0.5 branch.
```
