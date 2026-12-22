# Glossary v4 comment attribution and ambiguity review

[HANDOFF: READY FOR TESTING & CHORES]

## Changes

Local PriconneRe-TL `codex/glossary-v4` commit `7d6458adeb7b374e783dda26f34ef4faf18b990e` compared with `b2a5325a`. No consumer edits or source push.

- The 11 member cards lack actor credits. In units.py the actual group target, qualified group name, unique member and reference kana now establish membership independently of seasonal inference. For group 180801 the missing targets 120402 and 120602 use reviewed cards 120401 (Mimi) and 120601 (Kyouka). See home comments 1808004 and 1808015 for Mimi, and 1808011 addressing both other members for Kyouka. Alternate group records must share a unique complete set of confirmed targets.
- Guildhouse attendant 190801 is a reviewed Karin exception in units.json. All seven room lines, the name and kana support the link. Duplicate bare names remain ineligible for automatic seasonal matching.
- worker.py and glossary_placeholder.py activate only a specific documented address for a confirmed speaker. Nickname and character data exclude non-name compounds and recognize two stretched Kishi-kyun spellings. No general relaxation of bare Rin, Maho, Yuki or Kishi.

## Test Focus

DB SHA-256 `5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562`. The (unit ID, original text) multisets agree exactly with homescreen.csv and guildhouse.csv, including duplicates. Replayed all 4,659 home and 9,373 room lines through masking and restoration. Zero holds. This tests source round trips, not English translation quality.

| Check | Baseline | Automatic | With reviewed mentions |
|---|---:|---:|---:|
| Strict DB attribution warnings | 14 | 0 | 0 |
| Individually attributed lines | 10,225 | 10,526 | 10,526 |
| Flagged rows | 182 | 89 | 12 |

The 301 additional attributions include 249 room lines, 8 direct group lines and 44 alternate group lines. 3,506 rows still lack verified speakers outside the direct unit joins. Zero warnings does not imply complete coverage.

Compared the exact flagged row sets. No new flags. The 93 removed automatically comprise 40 Shogun, 24 Yuki, 22 Kishi, 3 combined Kishi/Kishi-sa, 3 Protagonist and 1 Quria. Four more rows lost one of two competing warnings.

### Reviewed replay for this DB only

The original Japanese scripts support the following **mentions only**. Pass the recorded ID in `Assignment.add(..., confirmed_mentions=[...])` only for the indicated row. These decisions were exercised separately and are not baked into the program. All 77 rows produced ledgers and cleared review. Use `u` for unit_comments.id and `r` for room_unit_comments.rowid, only with the exact DB hash above. Never reuse rowids after refresh.

```python
reviewed = {}
def confirm(entity,ids):
 for i in ids.split():reviewed[i]=entity
confirm(1108,"u1010009 u1010010 u1106010 u1160001 u1160010 r430 r440 r456 r8697")
confirm(1026,"u1030006 u1030007 u1030008 u1030009 u1030010 u1030012 u1030013 u1030014 u1030015 u1030017 u1096006 u1096007 u1096008 u1096010 u1178009 u1178010 u1178012 u1371006 u1371007 u1371008 u1371009 r1226 r1227 r1228 r1232 r1234 r1236 r1242")
confirm(1026,"u1328003 u1328004 u1328005 u1328008 u1381007 u1381012 r6496 r7633 r7634 r7635 r7640 r7643 r8491 r8492")
confirm(2017,"u1278007 u1405001 u1405004 u1405008 u1405010 u1405011 u1405012 r8959 r8961 r8975")
confirm(1026,"u1358007 u1358009 u1358012")
confirm(1016,"u1360004")
confirm(1030,"r2593 r7826")
confirm(1185,"r2615 r6521 r7816")
confirm(1169,"r8730")
confirm(1075,"r9075 r9078 r9080 r9082 r9087")
confirm(1056,"r9116")
```

Evidence includes BondStory_1030 (Ninon), 1358 (Yukino), 1328 (Lyrael), 1405 (Wyrm), 1393 (the other Maho refers to Princess Maho), 1360 (Na-chan), 1338 (Masaki and Akira), 1395 (Sumire), 1410 (Golshi), 1412 (Ai-san) and 1124 (Uzuki addressing crossover Rin). The caller must keep these confirmations local to each source line.

## Remaining Chores

Keep these 12 lines under contextual review. No automatic override is appropriate.

- u1032004, u1383009, u1383011, r2270, r5518, r8940 use knight as a role, story character or contextual designation. Preserve the distinction between a role and direct address.
- u1038012 refers to a novel's protagonist. u1150007 describes snow. u1397007 and u1808005 use heart or feelings.
- u1124010 and r3765 refer to Deremas Rin (1191). Avoid forcing the bare Priconne Rin entry (1130).

Strict schema and DB checks passed. Both trusted history transitions passed with review findings on Karin, Maho and Kishi-kyun. Glossary tests passed 85 with one external specification skip. XUnity passed 22. Sample worker payloads stayed at 26, 178, 450 and 1,874 tokens. No hosted CI or live translation run.
