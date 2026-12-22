# Canonical English voice delivery

[HANDOFF: READY FOR TESTING & CHORES]

- Changes: [f3210527](https://github.com/ImaterialC/PriconneRe-TL/commit/f3210527) on master updates only docs/glossary/glossary.json. Revised 57 profiles and linked 106 more via voice_id. All 163 now pair English direction with model dialogue in tl_guidance. Schema validation passed. Maximum tone, guidance and address lengths are 100, 150 and 36 characters respectively.
- Test Focus: Resolve by confirmed speaker and unit before applying voice. Check Maho and Rin exclusions, shared short keys, self-names and substitutions. Compare unlabelled worker outputs for requests, conflict and comfort. Check Illya’s imperatives, Nephi Nela’s courtly questions, Satsuki’s rough period oaths, Maho’s lilting courtesy and Mahiru’s brisk rustic patter. Do not copy model dialogue into unrelated lines.
- Remaining Chores: Worker delivery and output quality, repository tests, lint and full editorial review remain unverified. New JP pronouns and markers are corpus frequency candidates. Review against individual contexts, especially mixed self-reference. Empty addresses indicate no verified mapping. An-chan for Mahiru is provisional. English dialect choices are adaptations. Twelve entries remain without individual profiles including Yuuki, five groups and six unmatched labels (1162–1165, 1170, 1175).

See [tone audit](2026-12-22_Glossary_v3_Tone_Direction.md) for evidence and scope. No runtime translation files or downstream code changed.
