# Tamaki dialogue review · 2027-01-01

At master `c1d2d1167e3f4bbc85acfe78435f6635e6faad0d`, the [glossary entry 1089](https://github.com/ImaterialC/PriconneRe-TL/blob/c1d2d1167e3f4bbc85acfe78435f6635e6faad0d/docs/glossary/characters.json#L2899-L2925) maps タマキ to Tamaki and recommends light “nya” on marked lines. The [name table](https://github.com/ImaterialC/PriconneRe-TL/blob/c1d2d1167e3f4bbc85acfe78435f6635e6faad0d/src/BepInEx/Translation/en/Text/Character/1_Names.txt#L93) agrees. A case-insensitive search of tracked text found no literal `myamyamya`.

Two Tamaki (Summer) Guildhouse comments use similar wording in [unit 107901](https://github.com/ImaterialC/PriconneRe-TL/blob/c1d2d1167e3f4bbc85acfe78435f6635e6faad0d/src/BepInEx/Translation/en/Text/0_MasterDB/Units/Tamaki%20%28Summer%29_107901.txt#L37-L58), under `room_unit_comments.description` marked `global_master.db_20230330`. The same keys appear in the [legacy Global file](https://github.com/ImaterialC/PriconneRe-TL/blob/c1d2d1167e3f4bbc85acfe78435f6635e6faad0d/src/BepInEx/Translation/en/Text/GuildHouse/crunchyrollGlobal_1.txt#L1505-L1511) with different English line breaks.

| Japanese opening | English opening | Unit line | Legacy line |
|---|---|---:|---:|
| にゃ？ | Myamya? | 46 | 1505 |
| にゃにゃ～ | Myamyahh! | 58 | 1511 |

Git blame dates both legacy lines to [2023-08-09](https://github.com/ImaterialC/PriconneRe-TL/commit/30b7bfe5d3). The matching wording comes from existing translations. A screenshot or full line is needed to identify the reported on-screen occurrence and distinguish dialogue from a speaker label. No source edits or runtime tests.

## Implementation handoff

- **Changes** — Updated the two dialogue openings in both files above. `Myamya?` became `Nya?` and `Myamyahh!` became `Nyanya~!`. Only the English openings changed. The four edits are uncommitted on `fix/tamaki-summer-nya` in `D:/PriconneRe-TL-tamaki-nya`.
- **Test Focus** — Check both Guildhouse comments for Tamaki (Summer), including the legacy line breaks and the single-line unit text. Confirm the Japanese keys are unchanged.
- **Remaining Chores** — XUnity validation, in-game verification, source commit and push are pending.
