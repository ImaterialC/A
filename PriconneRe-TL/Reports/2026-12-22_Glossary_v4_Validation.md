# Glossary v4 validation

[HANDOFF: READY FOR TESTING & CHORES]

## Changes

Local PriconneRe-TL branch `codex/glossary-v4` at `b2a5325a6a942d64ffb8fe87d90d4e3edbb2501b`, following 09f2f88b and d5cd09fd on #128 at 663d98c5. No source push or downstream changes.

- Strengthened catalog, group graph, evidence and conflict checks. Recognize qualified Rin and Maho crossover labels while retaining ambiguity guards on bare names.
- Compact worker payloads omit unused sections. Reject colliding line IDs, malformed attribution and structured token count changes. Updated CONTRACT.md and versioned the duplicate-suffix conformance delta. Added test_v4.py and measure_context.py.

## Test Focus

Repeated from a clean Git archive of the relevant directories. Python unittest discovery in tools/glossary passed 83 with one intentional skip for specification-only profiles. Discovery in .github/scripts passed 22. Strict validation with --require-schema --require-supported-data-checks --db passed for 439 entries, 165 voices and 10 honorific slots. Both trusted-base history and schema transitions passed locally. The one review finding was removal of the manual list on Maho 1108. Her four regular variants still resolve to her. The 163 prior voice projections were preserved. Cached diff whitespace check passed.

Read-only master_cdb_derived.db SHA-256 `5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562`. Of 465 units, 135 references, 224 derived variants and 12 exceptions were recognized. Attribution was withheld for 65 without a valid variant, 18 lacking evidence and 11 possible group members. No unknown suffixes. Anna 113201 → 1055, Nephi Nela 138201 → 1013, Rin 112501 → 1191 and Maho 139301 → 1192. Synthetic tests cover unknown costumes and missing evidence.

Masked-source round trips across 4,659 unit comments and 9,373 room comments produced zero holds and 182 flagged rows. Individual attribution covered 10,225 rows. Eight kept group identity only, 249 matched a unit without confirmed individual attribution and 3,550 lacked a direct unit row. Comments 1809001 and 1809004 resolve separately to Akino and Saren. No translation quality inference.

### Input tokens

Run `python -m tools.glossary.measure_context PATH_TO_DB` in the Git checkout with tiktoken 0.14.0 and o200k_base. Lines include masked text, IDs and applicable speaker references. Counts exclude system instructions, output and provider overhead.

| Sample | Lines alone | Full payload | Added context | Separate payloads |
|---|---:|---:|---:|---:|
| Location | 12 | 26 | 14 | 26 |
| Anna once | 61 | 178 | 117 | 178 |
| Anna × 6 | 333 | 450 | 117 | 999 |
| Four units × 6 | 1,425 | 1,874 | 449 | 4,126 |

Batching saved 55.0% and 54.6% against separate v4 requests in these samples. Compact whole-catalog input dropped 3.93% from 49,401 (#128 v3) to 47,458 (nine v4 domains excluding manifest). Raw v3 was 74,230. No filtered v3 worker comparison was measured.

## Remaining Chores

Review 14 DB warnings for 11 possible group members, Karin 190801 and targets 120402 / 120602 of 180801. Seek explicit source relationships before widening attribution. Review flagged translations on real output. Local ignored proofreader copies loaded 134 checker rules and 165 voice / 192 name records in the isolated worktree only. The original overlay remains unchanged. Hosted CI, live translation quality, downstream integration and rollout remain unverified.
