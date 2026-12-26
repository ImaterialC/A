# Mimi Slice 4 · Boss decomposition handoff

**Ready for testing & chores.** Source is uncommitted on `feat/slice4-boss-decomposition` in `D:\Leave-it-to-Mimi`. Checked out main, pulled with `--ff-only`, confirmed both tips at [6f6ce0e](https://github.com/ImaterialC/Leave-it-to-Mimi/commit/6f6ce0eda0bb848d90a369a652de3cd6a91d449a) and branched from origin/main. Keep unrelated workspace dashboards, dispatch state and untracked files out of staging.

Scope follows [v3.1, Slice 4](../Plans/2026-12-26_MIMI_Overhaul_Implementation_Plan_Draft_v1.md), [critique](../Reviews/2026-12-26_MIMI_Overhaul_Baseline_v3_Dual_AI_Critique_Synthesis.md) and [Slice 3 verification](2026-12-26_MIMI_Slice3_FiveClass_Lexicon_Verification.md). Shadow run only. Dispatch, schema 2, defaults, protocol, corpus, live DBs and jobs stayed untouched. No source commit or publication.

## Changes

All paths below are relative to `src/mimi/`.

| File | Implemented contract and test hooks |
|---|---|
| `cli.py`, new `ops/boss_pilot.py` | `pilot-boss` emits JSON to stdout. `pilot_boss` pins read-only snapshots, glossary, units, rules, lexicon and managed file. `mine_reviewed` checks current owners, hashes, REVIEWED evidence, validation and actual decoded, rendered literals before ordinary auto-selection. Rejections and conflict counts are separate. |
| New `workpack/boss.py` | `parse_comment` freezes raw spans, offsets, blanks, role/MODE, Shadow intro, lore, sections and column-zero bullets with full-width continuations. `align_reviewed`, `verified_wording` require exact scoped heading and body, unique EN and an explicit semantic witness. `assemble` checks IDs, source join, numbers, ordered tokens, line structure, stable second format, all owners and exact literal round trip. |
| New `workpack/boss_graph.py` | `plan_graph` keeps singleton and contextual spans bundled. Only complete independent battle-start defense effects can become fresh shared work. Count distinct parents after reuse, subtract marginal child cost and iteratively drop unprofitable parents. `replay` and `preview` isolate dependencies and return complete escaped literals for `0_MasterDB/Enemies.txt` only. No DB writes, job generation or file deployment. |
| `xuat/boss_desc.py` | `parse_boss_context` rejects duplicate fields. Indented bracket continuations join the bullet before folding. `_passes_parity_guard` checks content, token order, strict nesting and codec. `format_boss_description_checked` returns None on failure. Legacy whole callers retain original text. `boss_lengths` and `BossLengths.allows_queue` use source UTF-16 ≤ 2,000 with passthrough and early spammer distinction. |
| `xuat/ownership.py`, `xuat/patterns.py`, `xuat/exporter.py` | Require JSON true by identity, including pattern preflight independent of spacing. Carry full-group formatting eligibility. Require literal kind, complete owner slot mappings, one matching first-line skill slot and valid main/sp indices 1–4. Validate expanded pairs before deduplication. Strict conflicts fail and isolation uses existing ranking. Source overflow warns with both lengths. |
| `audit/boss_coverage.py` | `lengths_utf16` covers comments and expanded skills with key hashes, JP and rendered EN lengths and lookup flags. Distinct expanded count is separate. EN length alone never blocks or truncates. |

**Replay contract.** `--details` includes local JP, donor evidence, parent owners, ordered contexts, slot skeletons and references. Keep output private. Each parent request uses zero-based span indices as string IDs. Translate only string slots listed in `slots`. Objects with `en` or `ref` are read-only. Each shared request takes one plain English body. Use `--answers first.json --answers repair.json` with the same binding. Example shape only, `{"binding":"<digest>","answers":{"p7":{"2":"<body>"},"s0":"<body>"}}`. Omit bullet markers. Retry a rejected child once, omitting accepted IDs. Missing children block dependents. Duplicate keys, extra requests, changed binding or replay of accepted requests fail closed. Final assembly errors stay blocked for review.

## Read-only observations before implementation

- Derived DB SHA-256 `de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d` matched workspace snapshot 1. Managed Enemies SHA-256 `f9e07bf99cb4797652a64f74360725d1cc6f3719bc937bb9bb765a3f0464eb24` matched the REVIEWED registry with 2,204 literals including names.
- 2,447 active comments. 1,651 REVIEWED, all unit enemy comments, 1,352 raw JP strings and 1,348 collapsed keys. Origins numbered 812 worker, 456 Global, 382 deterministic Shadow and 1 shared sync. Eighteen representative sources had outer whitespace. The preliminary managed comparison found 4 misses, 474 without bullets, 409 unequal counts and 461 equal positive counts. The original JP screen had 870 keys with bullets.
- Exploratory matching by explicit scoped section on equal-count keys found 340 distinct heading/body pairs, 328 with one wording and 12 conflicting. These are structural candidates. The stricter pilot still needs a real run. All 38 reviewed enemy skill templates had exactly one slot in each first-line heading.
- Pending proxy was 474 untranslated plus 19 drafts after the mixed key exclusion. Medium and small defense effects occurred in 73 and 59 parents and each had two EN variants. Reuse by majority is unsafe. The large effect occurred in 9 parents.

| Standalone compact JSON probe | Cheaper parents | Whole bytes | Bundles + child bytes | Net bytes saved |
|---|---:|---:|---:|---:|
| Medium | 45 | 72,285 | 65,576 + 278 | 6,431 |
| Small | 25 | 33,014 | 28,863 + 278 | 3,873 |
| Large | 5 | 7,581 | 6,828 + 278 | 475 |

These independent probes included IDs, references, context and empty reply framing before final grammar and ownership filters. Do not add the rows or infer token, turn or runtime savings. The implemented graph prices compact JSONL requests and empty reply shapes, including whole-route fallbacks. It excludes unknown answer text, retry traffic and local evidence metadata.

**Deliberate limits.** Nine witnessed phrasings can only qualify through live donors. English variation, unresolved headers, unsupported slots, the eight exceptional layouts and uncertain ownership stay out of reuse. Only one independent effect family is piloted for fresh sharing. No suffix extraction, speculative name slots, separate lore jobs or persistent child cache. Mechanical checks cannot establish the meaning of arbitrary fresh prose. Keep human semantic review. Slice 5 owns comparative replay, thresholds, tuning and release gates.

## Test Focus and Remaining Chores

Only `py -3.12 -m py_compile src/mimi/audit/boss_coverage.py src/mimi/cli.py src/mimi/ops/boss_pilot.py src/mimi/workpack/boss.py src/mimi/workpack/boss_graph.py src/mimi/xuat/boss_desc.py src/mimi/xuat/exporter.py src/mimi/xuat/ownership.py src/mimi/xuat/patterns.py` ran as a source check. **Exit 0.** All runtime results below are **UNVERIFIED**.

1. [ ] Run the real CLI first, `mimi --config local_config.json pilot-boss`, then `--details` locally using the same bound inputs. Reconcile 2,204 literals, 1,651/1,348 reviewed, 870/461 screens and 493 representatives. Inspect rejection reasons, actual matches, residual bytes, positive savings and all consumer counts. Check 211700 and whole-only 324602, 321307, 321304, 320704, 320703, 318200, 312200 and override 924331101.
2. [ ] Replay real replies and a targeted repair. Check changed evidence, conflicting/reordered donors, slot edits, lost headings, swapped numbers, invalid tags, missing IDs, duplicates, oversized singles and isolation. Verify 323402 preserves both Rose roles, no extra Shadow bullet and stable second formatting.
3. [ ] Run real export planning and coverage on disposable copies. Check 55 enemy-only skill descriptions / 32 keys, one shared with six non-enemies, 38 reviewed slot rows / 17 templates / 19 expanded keys. Exercise malformed flags and mappings, divergent collisions, isolation vs strict export, literal-only round trips, and source UTF-16 1,999/2,000/2,001 including non-BMP and long EN. Verify Rev 4 cache, passthrough, spammer, scrolling, glyphs and reload separately in client.
4. [ ] Author focused tests, run full pytest and Ruff, review changes and preserve unrelated local work. Source commit, push and merge follow Chores Agent workflow. No legacy regex retirement or Slice 5 work here.
