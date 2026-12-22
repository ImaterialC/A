# Story Packet Voice Resolution Fix — Core Implementation Handoff

**Date:** 2026-12-22  
**Target repo / branch:** `ImaterialC/Misora-Editor` — local branch `fix/story-packet-voice-resolution` off `origin/main@5ba37cd74ba579b66f415dd0230f4d36be6ed577` (uncommitted, ready for Chores Agent)  
**Trigger report:** `ImaterialC/A` `Misora/Reports/2026-12-22_Strong_Voice_Quality_Trial_1132_1310_1382_1359.md` (`e036174c`)

## Summary of Core Fix

1. **`exclude_unit_ids` story-aware voice gating (`1310001` Maho, `1130` Rin):**
   - Added `_extract_story_id(batch, asset_name="", story_id=None)` and `_story_unit_id(story_id)` in `core/story_packet.py`.
   - `build(loaded, glossary, batch, story_id=None)` derives the 7-digit `story_id` from explicit `story_id`, trailing `-<7digits>` in `batch`, or trailing `_<7digits>` in `loaded.asset_name` (failing closed to `None` if missing or if `batch` and `asset_name` disagree).
   - `Glossary.__init__` precomputes data-driven `self.exclude_tags` from `unit_overrides[str(uid)]["variant_entry_id"]` -> `entries` JP surfaces (`ガルパン` for `139301` Maho GuP, `デレマス` for `112501` Rin Deremas) with zero hardcoded collab strings.
   - `Glossary._voice_allowed(entry, story_id, meta_blocked)` allows non-empty `exclude_unit_ids` voices **only** on unit-prefixed character bond stories (`1XXX*`) where neither the 4-digit unit prefix / 6-digit unit ID matches `exclude_unit_ids` nor `meta` contains an excluded override's variant tag (`ガルパン` / `デレマス`), and passes `unit_id` into `resolve_story_speaker_evidence()` as well.
   - Backward compatible: `story_workflow.py` and `story_apply.py` required zero edits because both already pass `batch` ending in `-<7digits>` and `loaded.asset_name`.

2. **Unambiguous persona/nickname speaker resolution (`1132001` Anna / `シュテッヒパルム`):**
   - `Glossary._resolve(label, story_id=None, meta_blocked=frozenset())` now returns `(entry, allowed, display_en)`.
   - When `label` does not resolve as a `character`, if `self.names[label]` has a single active dialogue-eligible entry with `category="nickname"`, `surface_role="nickname"`, no `speaker_hint` / `target_hint`, non-empty `en`, and integer `entity_id` pointing to an active `character` entry with a valid `voice_id`, `_resolve()` resolves it to `(target_character, self._voice_allowed(...), nick["en"])`.
   - Preserves the in-character nameplate in `speakers[key]` (e.g. `"Stechpalm"` rather than overwriting with `"Anna"`), populates `cast` (`Anna`), attaches `character_voices["Anna"]`, adds `"Anna"` to `names` (enabling `speaker_hint="Anna"` matching for `シグルド` / `Sigurd`), and never promotes `category="nickname"` into `canonical`.

## DL-03 / Collab Edge-Case Pushback (Important)

- **Why non-`1XXX*` stories stay fail-closed for `exclude_unit_ids` characters (`Maho`, `Rin`):** Only `1XXX001..008` character bond stories map deterministically to a 6-digit `unit_id = int(story_id[:4] + "01")`. Event stories (`5XXXXXX`) include collab events (GuP / Deremas) whose titles/summaries do not necessarily contain `ガルパン`/`デレマス` and whose `story_id[:4]` is an event ID rather than a unit ID. Failing closed on non-`1*` stories guarantees collab Maho (`マホ`) and collab Rin (`リン`) in `5XXXXXX` collab events **never** receive Priconne Maho/Rin voice cards, while sibling collab bond cameos (`1392*` Miho, `1124*` Uzuki, `1126*` Mio) are additionally blocked by the data-driven `meta` variant-tag check.
- **Trade-off to note for Project Lead:** Priconne Maho (`1108`) and Priconne Rin (`1130`) will remain voice-withheld inside non-`1*` Priconne event/main/guild stories (`2*`, `3*`, `5*`) until `glossary.json` gains explicit story/event-level exclusion metadata or verified unit/sprite evidence. All other characters (empty `exclude_unit_ids`) are unaffected across all story types.

## Verification Performed

- **Executed:** One BOM-safe in-memory compile check via `py -3.12 -B -W error::SyntaxWarning` on `core/story_packet.py` -> `COMPILE_OK` (zero `.pyc`).
- **Unverified (deferred to Chores Agent):** Unit/contract test updates, N-4 symbol index regeneration + `--check`, real-data packet re-check (`1132001`, `1310001`, `1393001`, `1125001` if present in `D:\CDN`), 40-suite headless CI, commit, and push.

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: core/story_packet.py (_extract_story_id, _story_unit_id, Glossary.__init__ self.exclude_tags, Glossary._voice_allowed, Glossary._resolve, Glossary.slice, build)
- Test Focus:
  1. 1310001 (Priconne Maho) surfaces character_voices["Maho"]; 1393001 (GuP Maho) and 1392001 (meta containing ガルパン) block Maho voice.
  2. 1026001 (Priconne Rin) surfaces character_voices["Rin"]; 1125001 (Deremas Rin) and 1124001 (meta containing デレマス) block Rin voice.
  3. Non-1* story IDs (e.g. 5050001 collab event), missing story_id, and mismatched batch vs asset_name story IDs fail closed for exclude_unit_ids voices while leaving non-excluded voices (Nephi Nela, Mia, Satsuki) unaffected.
  4. 1132001 (シュテッヒパルム -> Anna) surfaces character_voices["Anna"], cast Anna, speakers[key]=="Stechpalm" (including trailing ？), enables speaker_hint="Anna" (Sigurd), and does NOT promote nicknames into canonical.
  5. Address nicknames with speaker_hint (e.g. お嬢様 speaker_hint="Suzume") and ambiguous/non-voice nicknames do NOT resolve as speakers.
- Remaining Chores:
  1. Add focused headless unit tests for all scenarios above in tests/test_story_workflow_headless_contract.py (or dedicated test module).
  2. Regenerate N-4 symbol index and run --check.
  3. Run real-data packet inspection on 1132001, 1310001, and 1393001 (plus 1125001 if present in D:\CDN).
  4. Run full 40-suite headless CI + zero-.pyc / __version__ / 85-export checks.
  5. Commit on fix/story-packet-voice-resolution and push.
```
