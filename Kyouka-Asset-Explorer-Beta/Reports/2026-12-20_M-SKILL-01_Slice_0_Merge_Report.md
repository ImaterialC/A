# M-SKILL-01 Slice 0 merge report

## Outcome

[MERGED] [PR #179](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/179) merged as `56c68403ce894434a5a9406745e7c7900ca870e7`, version 1.0.124. Main advanced through M-09.1 during review, so the feature branch incorporated main and allocated the next patch version.

## Changes

The derived Master DB adapter now maps 46 additional skill columns. Declarative anchors live in `src/cdb_skill_anchors.py`. Sparse action and value columns may be unavailable with explicit provenance warnings. Required mappings and twin consistency remain fail-closed. The unmapped unit-column census triggers mapping review when it changes. Contract fingerprints invalidate older caches while schema version 2 is retained.

## Test Focus

- Focused pytest: 55 passed and 2 subtests passed.
- Native `0003.cdb`, truth 10071810: fresh derived rebuild, 34-table validation, both physical copies, 13 zero unit slots per copy, and cache reuse passed.
- Local full unittest: 989 tests, 1 failure, 5 skipped. The external `0000011.unity3d` SHA-256 mismatch also failed on the original base commit. The fixture was preserved.
- Ruff on touched modules retained 16 pre-existing diagnostics after removal of new diagnostics. Import checks passed.
- [PR CI](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50618215183) and [main CI](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50618551497) passed on Windows and Ubuntu.

## Remaining Chores

The local Story fixture requires separate reconciliation with its pinned expected hash. No fixture replacement was performed. The user-facing text export remains unchanged. Mimi integration and Kyouka M-09 work remain separate milestones.
