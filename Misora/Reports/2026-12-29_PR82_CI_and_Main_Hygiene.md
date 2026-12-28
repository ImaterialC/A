# Misora v1.6.1 · PR #82 CI repair and consolidation

2026-12-29 local time · [PR #82](https://github.com/ImaterialC/Misora-Editor/pull/82) merged from release/v161-marathon into main at [9ef3dff0](https://github.com/ImaterialC/Misora-Editor/commit/9ef3dff03fedb76c9f1da420fb303fc33cb7c8e2).

## Changes

[Run 52347437498](https://github.com/ImaterialC/Misora-Editor/actions/runs/52347437498) failed on Ubuntu at tests/test_v161_headless_contract.py line 154. The Windows drive path was relative under POSIX semantics. [2d804336](https://github.com/ImaterialC/Misora-Editor/commit/2d804336b1e768248a40ea7818c379d7d3d0638d) changed only test_custom_cli_registry_and_identity_guards to use Path.cwd(), assert the complete serialized identity and reject absolute traversal. Existing relative checks remain. No runtime or workflow edits in the fix.

## Test focus and results

- Windows Python 3.12.10 · `py -3.12 -B -m unittest tests.test_v161_headless_contract` passed 8/8 with zero skips, failures or errors. `git diff --check` passed with an LF/CRLF warning.
- [PR CI](https://github.com/ImaterialC/Misora-Editor/actions/runs/52348306610) and [merged main CI](https://github.com/ImaterialC/Misora-Editor/actions/runs/52348531267) both passed. Each used Python 3.12 and `python -B -W error::SyntaxWarning -m unittest -v` with the [47 modules in Step D](https://github.com/ImaterialC/Misora-Editor/blob/9ef3dff03fedb76c9f1da420fb303fc33cb7c8e2/.github/workflows/ci-headless.yml#L123-L170). Ubuntu passed 617 and skipped 11. Windows passed 622 and skipped 6. Both ran 628 with zero failures or errors. Main passed N-4 parity.
- [PR mirror](https://github.com/ImaterialC/Misora-Editor/actions/runs/52348307310) and [main mirror](https://github.com/ImaterialC/Misora-Editor/actions/runs/52348531874) passed. [Google Drive backup](https://github.com/ImaterialC/Misora-Editor/actions/runs/52348531289) passed.

## Hygiene and recovery

Local main and origin/main matched with 0 ahead and 0 behind. The release branch disappeared remotely after merge. Removed 97 remaining non-main remote branches with atomic SHA leases and 45 local branches. Pruned eight missing worktree registrations. Kept six detached worktrees, including existing Copilot edits. Preserved the local Seg10 deletion, untracked AtlasAdv image and stashes. Riri can recreate generated mirrors on future pushes or PR events.

Historical tips include squash histories and an audit document absent from main. Verified local Git bundle `D:/Misora-PR82-merged-9ef3dff0.bundle` (SHA-256 `61FB7BD870B586CF37673ADA11C8F08E59135E283B2B47447209022A73355F6E`). Use `git bundle list-heads` and fetch a selected ref from that bundle for recovery. The standalone audit copy is `D:/Misora-audit-fd1c5720.zip`. To undo the entire release merge use `git revert -m 1 9ef3dff0` on a clean branch.

## Remaining chores

No outstanding CI repair. Live DPI and game checks were outside this incident. See the [release gate report](2026-12-28_V161_Final_Consolidated_Gate_Report.md) for manual scope.
