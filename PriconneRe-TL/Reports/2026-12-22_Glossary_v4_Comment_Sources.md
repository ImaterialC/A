# Glossary v4 comment attribution

[HANDOFF: READY FOR TESTING & CHORES]

## Changes

Local codex/glossary-v4 commit 05e636551ed1ad7b1a3b81a51783ba63807924e3 against 7d6458ad. The previous audit omitted 470 source IDs outside unit_data. units.py now resolves comment_sources separately, worker.py uses them for untargeted dialogue only, and validate_glossary.py reports unresolved_sources. CONTRACT.md describes the scope. characters.json adds advisory voices for Friendbot X Mk. II and Pipple (provisional English spelling). No seasonal backfill or consumer edits.

## Test Focus

Compared both original CSV multisets (unit ID and source text) to the corresponding tables in master_cdb_derived.db, SHA256 5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562. Both matched. Attribution is inferred from script structure and reviewed exceptions. The CSV labels alone cannot certify every speaker.

- homescreen.csv added 2,465 lines across 423 sets. Require the primary and alternate comment slots, use types and recording indices within the same block. Ninon explicitly identifies herself in 103061. Yuni 111031 lacks slot 10 and Chieru 116331 reverses recordings 2 and 3.
- guildhouse.csv added 1,041 lines. 41 sets repeat 24 corresponding interaction slots and share exact text at one or more slots. Djeeta's 24 lines instead have a job-change cue at 1978 corroborated by BondStory_1057. BondStory_1328 supports Lyrael's Christmas diplomacy theme for the two split interaction slots 8709–8710. This last pair relies on contextual evidence.
- The remaining 31 room lines belong to Nebbia (18, ConstText and ExtraStory_4001), Friendbot X Mk. II (1, room_item_detail 2501 explicitly quotes the chirp) and Pipple (12, ConstText and item 2803).

Full Assignment.add/finish source round trip covered 4,659 home and 9,373 room rows. All 10,526 existing speakers matched baseline. 3,506 gained guidance. Zero gaps or holds. 58 ambiguous mention flags without hints, 12 with the [prior 77 confirmations](2026-12-22_Glossary_v4_Attribution.md). No new mention overrides.

python -m unittest discover -s tools/glossary ran 87, 86 passed and one skipped. .github/scripts passed 22. test_v4.py covers malformed anchors and changed text. Strict schema and DB validation passed for 441 entries and 167 voices. Trusted history checks 663d98c5 → 09f2f88b → candidate passed with the three prior review findings (1069, 1108, 2040). git diff --check passed.

## Remaining Chores

Keep the 12 ambiguous references under contextual review. Rebuild on DB refresh. No hosted CI, live translation or independent human review of every inferred speaker.
