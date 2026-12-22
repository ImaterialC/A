# Canonical glossary voice consistency audit

[HANDOFF: READY FOR TESTING & CHORES]

- Changes: [103de8b6](https://github.com/ImaterialC/PriconneRe-TL/commit/103de8b6) on master updates glossary.json and validate_glossary.py. Compared 434 baseline entries including 96 nicknames with 163 voices. Revised 61 profiles (49 address lists, 23 first-person lists, 13 guidance texts and two marker lists, overlapping). Added three prompt-only nicknames. No runtime files changed.
- Test Focus: Check Kururu and Tia in separate and quoted scenes, Mimi versus Misogi, generic knights versus direct vocatives, unrelated heroes, player tokens, and changing a canonical spelling without updating its voice mirror. Verify consumer prompt selection and existing historical snapshots.
- Remaining Chores: Full tests, lint, DB coverage and worker output remain unverified. This audit compares structured data and selected JP contexts. It does not establish every line's referent or verify all prose and lore.

## Findings

Entry 2011 refers to Yuuki (1026). Kururu's profile identifies the speaker (1009). At f3210527 both already said Hero-san. The error was assigning that same suffixed form to Tia. In the extracted D:\A\Glossary speaker rows Kururu had 142 rows containing ヒーローさん. Tia had nine containing ヒーロー and none with さん attached. Some are ordinary descriptions. Entry 2097 covers only direct Hero address. Entries 2098 and 2099 cover Anna's Sigurd and Mahiru's An-chan. These additions do not enable automatic masking.

Other corrections include Tsumugi's Kishi-san (552 rows containing 騎士さん), Croce's Naito-san, Precia's Onii, Mimi's Onii-chan and Misogi's Nii-chan. Shizuru uses both 私 and お姉ちゃん. Yuni uses ぼく and Kasumi uses 私. Riri's quoted name is distinct from her ordinary わたくし. Corrected Caon (3008), Landosol (4001), Reverse Tower (4037) and the runtime {playername} form in examples. Raw story tokens remain untouched.

## Enforcement and limits

Canonical entries supply spelling. calls_yuuki remains a compatible text mirror. validate_voice_wording checks exact JP pairs including aliases and requires the corresponding pair for recognized named protagonist-address hints. Speaker hints do not establish identity at runtime. Quoted examples receive warnings for related address variants and discouraged nickname, guild and term spellings. Free-form hints, nonstandard formatting and unquoted prose still need review. Character avoid lists are context-dependent.

The single audit command py -3.12 -B tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks passed for 437 entries, 163 profiles and 10 honorific slots.
