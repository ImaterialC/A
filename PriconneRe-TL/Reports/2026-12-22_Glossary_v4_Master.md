# Glossary v4 delivery to master

[HANDOFF: READY FOR TESTING & CHORES]

## Changes

[Published revision](https://github.com/ImaterialC/PriconneRe-TL/commit/52cec857e57f5665a72448cc8c3e17b201db7960) matches local and remote master. Fast-forward from 4138fa24. No force push or new PR.

1. The [charter](../Plans/2026-12-22_Glossary_v4_OptionB_Charter.md) and [architecture](../Plans/2026-12-22_Glossary_v4_OptionB_Architecture.md) selected native domains and assignment-sized context. The exact 663d98c5 rename commit is in master. GitHub confirms [PR 128](https://github.com/ImaterialC/PriconneRe-TL/pull/128) merged.
2. 09f2f88b introduced trusted tree readers. d5cd09fd migrated the data to a manifest and nine domains. catalog.rule_view projects embedded voices locally. units.resolve derives seasonal ownership from the local DB. Assignment.add, payload, finish and fix_name handle context, restoration, review and limited name correction. See [implementation](2026-12-22_Glossary_v4_Implementation.md).
3. b2a5325a tightened [validation](2026-12-22_Glossary_v4_Validation.md). 7d6458ad resolved [group attribution](2026-12-22_Glossary_v4_Attribution.md). 05e63655 covered [3,506 additional comments](2026-12-22_Glossary_v4_Comment_Sources.md). e1c24954 resolved [12 contextual references](2026-12-22_Glossary_v4_Reference_Review.md).
4. 9182c189 normalized mixed record separators in Event 99 after 16 XUnity findings. All 29 logical lines matched the rename revision. 52cec857 added the [consumer guide](https://github.com/ImaterialC/PriconneRe-TL/blob/52cec857/docs/glossary/README.md) and linked it from the [contract](https://github.com/ImaterialC/PriconneRe-TL/blob/52cec857/docs/glossary/CONTRACT.md). The example restored Anna without flags.
5. Local ignored glossary_checker.py and untangle_desync.py now read the native tree. Both ran successfully on Event 99 with PYTHONUTF8=1. Default CP932 failed on report punctuation. These helper edits are local only.

## Test Focus

- Python unittest discovery in tools/glossary passed 88 with one skip. .github/scripts passed 22. Strict schema plus DB validation passed with 442 entries, 167 voices and ten honorific slots. DB SHA256 5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562.
- Trusted transitions 663d98c5 to 09f2f88b to final passed locally. Prior review findings remain on IDs 1069, 1108 and 2040. XUnity validation against 4138fa24 checked 117 files with four historical findings, 24 resolved and zero new. Separate ordered left-hand comparisons covered 118 changed src files. Three whitespace diagnostics in the rename diff were left untouched. The diff after 663d98c5 passed git diff --check.
- Prior full masked replay on the shipped worker covered 4,659 home and 9,373 room rows. All received speaker guidance. Zero holds and zero ambiguous flags with 77 previously reviewed confirmations. Without those hints 46 rows require review. Some speaker links rely on structural and contextual inference.
- o200k_base with tiktoken 0.14.0 measured 74,230 raw v3 tokens, 49,401 compact v3 and 48,229 compact v4 domains. Actual payload samples were 26 for a location, 178 for one Anna line, 450 for six Anna lines and 1,874 for 24 lines across four units. Separate requests for the last batch totaled 4,126. These exclude system prompts and output.
- Compared local status before and after master update. All 133 pre-existing unstaged deletions remain, including Z_Shared.txt. Removed only the merged local v4 and rename branches, isolated v4 worktree, temporary validation snapshots, benchmark dependencies and seven logs. Other worktrees, remote branches and unrelated [PR 125](https://github.com/ImaterialC/PriconneRe-TL/pull/125) were preserved.

## Remaining Chores

No hosted workflow run was returned for the final SHA. No Mimi or Misora code changes, full story coverage audit or live AI pilot. Each lead should pin the same revision, exercise real jobs with review and rollback, and verify story metadata before bulk rollout. Use a clean checkout for full translation exports because the original local translation deletions remain.
