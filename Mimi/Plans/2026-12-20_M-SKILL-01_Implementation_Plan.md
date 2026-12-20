# M-SKILL-01 skill effect implementation plan

Give Mimi maintainers a way to turn dynamic Princess Connect! Re:Dive effects into working XUnity.AutoTranslator (XUAT) rules. Reviewers should be able to check the English and trace each added number to MasterDB before deployment.

## In scope

- Read `skill_data`, `skill_action` and related records from a read-only MasterDB. Keep effect work separate from ordinary skill names and descriptions.
- Translate effect wording and compile XUAT `r:` rules that preserve values supplied by the game. Derive cast time, duration and area or range from verified data. AI must never guess these numbers.
- Follow the post-revamp examples in KururuX, DaringTact, AlmondEye and GoldenShip. Preserve arrow indicators and two line breaks between conditional sections.
- Validate the rules against representative inputs and existing translations. Export dedicated files such as `Akari(Angel)Skill_113701.txt`.
- Offer optional merge and split tools for deployment, undo and AI review. Preserve unrelated character lines.

## Open questions

- If the same visible effect could require different durations or ranges, should Mimi export shared wording without the disputed detail, or hold the rule for review?
- Which effects should the first release cover, and what evidence should qualify a rule for deployment?
- How much wording should come from reusable templates, and when should a translator step in?
- Should split support existing hand-edited files as well as files merged by Mimi?

## Starting points

The [handover](../Handovers/2026-12-20_M-OPS-01_Pending_Publish_And_M-SKILL-01_Next_Handover.md) and [owner wishlist](./2026-12-20_M-OPS-01_Worker_Ecosystem_And_SkillEffect_Wishlist.md) set the constraints. Keep Python 3.12, the standard library, schema version 2, the default glossary profile and glossary-independent undo. Keep raw game text and workpacks private.

Check [Mimi at 4af4b525](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/4af4b5257686c7dbc168a7cbd7e2c23489efbfab), the native database and the [four character references at 4f1d8d28](https://github.com/ImaterialC/PriconneRe-TL/tree/4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5/src/BepInEx/Translation/en/Text/Character) before settling the design.
