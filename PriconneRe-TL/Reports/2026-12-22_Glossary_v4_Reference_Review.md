# Glossary v4 review of twelve ambiguous references

[HANDOFF: READY FOR TESTING & CHORES]

## Changes

Local codex/glossary-v4 e1c24954406d62d6a5dff0a15bbe7dd506094ee7 against 05e63655. The speaker was known in every case. Short glossary surfaces also matched ordinary language, while the bare Rin entry referred to a different character.

- characters.json and nicknames.json use existing jp_exclude spans. u1032004, u1383009, u1383011, r2270, r5518 and r8940 use knight as a role, ceremonial title, fictional knight or third-person designation. Preserve natural phrasing such as “my knight” without forcing Kishi. Compare BondStory_1032, 1383 and 1404.
- u1038012 names Shiori and mentions the protagonist of a romance novel. Keep Shiori. u1150007 describes melting snow (BondStory_1150). u1397007 and u1808005 describe inner light and a hopping heart. Leave those nouns for translation.
- u1124010 and r3765 refer to Rin Shibuya. BondStory_1124 confirms Uzuki compares herself to Rin and Mio. Nickname 2100 links to 1191 and uses the existing honorific slot for Rin-chan. Assignment.add in worker.py requires Uzuki plus one of the two specific cues for automatic activation. Repeated Rin or independently confirmed Priconne Rin prevents this inference.

## Test Focus

Compared original homescreen.csv and guildhouse.csv multisets against the read-only DB (SHA256 5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562). Replayed Assignment.add and finish on masked source. With the [77 prior line confirmations](2026-12-22_Glossary_v4_Attribution.md), exactly the eight home and four room prompt lines above changed across 14,032 rows. Flags fell from 12 to zero. No missing speakers or holds. Without confirmations 19 home and 27 room lines still require contextual review.

test_v4.py covers wrapped phrases, separate ambiguous occurrences, Shiori preservation, honorific restoration and conflicting attribution. unittest discover in tools/glossary passed 88 with one skip, .github/scripts passed 22. Strict schema and DB validation passed (442 entries, 167 voices). Trusted history checks passed with the existing review findings 1069, 1108 and 2040. git diff --check passed.

## Remaining Chores

Keep confirmations local to reviewed lines. No live translation, hosted CI or consumer changes. Source remains local.
