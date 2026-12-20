# M-09 PR 1 — Shared palette and hover tooltips

[HANDOFF: READY FOR TESTING & CHORES]

[PR 178](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/178) merged into main at [84371258](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/commit/84371258151ba8405613e9cf21bb088c416f4645). Version 1.0.123.

## Changes

Moved the shared palette and HoverTooltip into src/ui/palette.py and src/ui/tooltips.py. GUI re-exports retain object identity and the shared tooltip registry. The 24 constructors, provider registry and single scroll binding remain unchanged. Synchronized the version files.

## Test Focus

Windows local unittest discovery passed 990 tests with 27 skips for external samples and platform availability. Targeted tests passed 127 with zero skips. Compilation, imports and git diff checks passed. Two native Tk cycles passed pending cancellation, visible dismissal, close and reopen.

[Windows and Ubuntu quality checks](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50617275708) passed on the PR commit through a temporary feature branch. [Post-merge main checks](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50617619423) passed on both platforms.

## Remaining Chores

No outstanding M-09.1 validation checks. The temporary CI branch was removed. Subsequent M-09 slices remain separate work.
