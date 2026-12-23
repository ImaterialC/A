# Collection, cohorts and Global verification

**PASS** on base `457a4a84a66ed60fca73446906fe6b8d4555644a`.
Pushed [fix/collection-cohorts-global-quality](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/fix/collection-cohorts-global-quality)
at `a7b3e2276a6d247b22d1773558cc8f0c5d6b3521`. No merge or source push to main.

## Gates

- Python 3.12 Ruff, `check --no-cache` on all 9 changed Python sources and 2 touched test files — passed.
- `py -3.12 -m pytest -q --tb=short --ignore=tests/archive` — 72 passed, no skips.
- Disposable SQLite workspace and backups under `tempfile.TemporaryDirectory()`. Source DBs remained read-only. The existing config LHS edit remains unstaged.

## Global import

- Extracted 81,352 ordinary entries and 1,372 skill groups.
- Yuki key `unique_equipment_data.description:equipment_id=130081`.
- Initial import — 14,972 PK candidates, 14,701 imported, 4,646 propagated, 184 semantic drift skips, 53 quality exclusions, 10 shared-key conflicts, 215 swapped entries, zero technical errors.
- Re-sync — 19,347 already current, zero PK or sibling rewrites.
- Configured Yuki exclusion — one stale Global row reverted, one human-approved row preserved. Next sync — 19,345 already current, zero rewrites.
- Verified 1,383 imported `unit_comments.description` values without newlines. Regression checks cover JP-gated Oedo spelling, NBSP and quality rules. Real nearest-rank hints were `Kitty Kapow+` and `Maho-Maho Healing+` for the two requested ++ names.

## Dispatch and collection

- Unlimited agent dispatch — 1,934 ordinary packs and 143 skill packs, 2,077 total. Compared with the supplied 364-pack baseline, skill packs decreased by 221 (60.7%). All 1,372 skill groups were present, with zero missing skill IDs. Across 32,071 IDs there were zero duplicates; shared skills came last.
- Capped skill dispatch — 2 packs, 20 entries. Capped unit 100101 — 2 packs, 14 entries.
- Fresh worker batch/step regression checks passed for rule placement, hold progression, wire aliases, avoid rejection and normalization. Packet tests covered birthday, guildhouse trigger, night and sibling English context.
- Three-pack collection on independent DB backups produced one VALIDATED and two IMPORTED packs with and without reports. The run had one partial pack and 29 flagged entries. Strict receipt checks matched frozen target membership and stored status for both complete packs (357 and 29 targets).
- Assignment/XUAT escape round-trip passed for literal backslashes, equals and newline.

## Handoff

- Changes — nine requested Python files, intended config defaults and two active test files.
- Test Focus — cohort order, Global exclusion and idempotency, packet context, worker progression and multi-pack status.
- Remaining Chores — none for the requested local gates. Hosted CI was not checked.
