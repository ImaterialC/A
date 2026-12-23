# GLOSS-V4-01 verification — partial

## Starting state

Source branch `feat/gloss-v4-01-shared-core` was clean at `29304e69c204f3726dc2e341fb85eaefe042c1db`, one commit ahead of `origin/main@1d2e9b1b5a8d0aae4e0c3060f373a4446fba095a`. No source commits or pushes were made in this follow-up.

## Read-only data checks

- The local upstream glossary and tools trees match the corresponding trees at `b3b12dedc33a9ba6d0c340cfe92c627c94198b7f`.
- Native load succeeded. Entry counts were 194 characters, 100 nicknames, 26 guilds, 4 locations, 56 terms and 62 variants.
- Native and upstream unit resolution compared equal for every shared result field. Results included 465 units, 470 comment sources and 10 comment members. Unresolved sources, unknown suffixes, unresolved dialogue, unresolved targets and missing guidance were all empty.
- Native name composition returned Djeeta for the sample ジータ. An assignment produced lines, speakers and tokens sections.
- The conformance file contains 115 cases and 12 policy cases. These vectors were inspected, not executed.
- Database SHA-256: `5164c01fdeeC1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562`.

## Supported-data validation

Command: `py -3.12 -B tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db <read-only DB>`

Exit 0. Output: `Validation PASSED: 442 entries, 167 voices, 10 honorific slots, DB checked (master_cdb_derived.db).`

The historical negative-fixture finding was not independently reproduced.

## Remaining gates

Full conformance, security-control tests, CI pin updates, architecture changes, both follow-up commits, N-4 regeneration and full headless CI remain incomplete. No final verification or source push is claimed.
## Follow-up working tree

Updated the four CI count pin files to 43, added the architecture ownership row, and expanded the native suite with four functional tests. The focused command py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_glossary_v4_core passed 8 tests. The first run had one failed test using a stutter-shaped example; the fixture was changed to two distinct sentences and the rerun passed. These changes remain uncommitted. Full requested coverage and final gates remain incomplete. Source HEAD remains 29304e69c204f3726dc2e341fb85eaefe042c1db.
