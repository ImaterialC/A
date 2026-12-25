# M-09.9B verification report

## Verdict

**PASS** on Windows with Python 3.12. The source branch was committed and pushed to origin at 7330a89cc1fc24e79b1d83fc0a97b7281b13b9d6.

## Preflight

- Worktree D:\Kyouka-Asset-Explorer-Beta-m09-9b, branch refactor/m-09-9b-dataminer-workers-pool.
- Initial HEAD and live origin/main both 6fb0227350563859001eac72ec48470d5acf41ed, v1.0.141.
- Initial changes were limited to src/dataminer.py, src/dataminer_workers.py and tests/test_dataminer_workers.py. All forbidden paths were unchanged.
- The separate D:\Kyouka-Asset-Explorer-Beta checkout remained clean on main at the base commit. No files were edited there.
- Live GitHub API showed no open PRs and successful Windows and Ubuntu validation checks on the base SHA. No PR was open at preflight.

## Verification

| Gate | Result |
| --- | --- |
| Focused headless, 13 suites | 223 ran, 222 passed, 1 skipped (POSIX-only executable stub) |
| Focused Tk/startup, 3 suites | 63 ran, 63 passed, 0 skipped |
| Full discovery | 1,070 ran, 1,044 passed by subtraction, 26 skip entries, 0 failures or errors |
| Ruff workers and tests | 0 findings after mechanical cleanup |
| Ruff dataminer F401/F821/F841 | 0 findings |
| Full Ruff comparison on dataminer | Base 32, current 28, 0 added findings |
| Fresh interpreter import hygiene | PASS, no forbidden modules loaded |
| Raw Japanese scan | 0 matches in added dataminer lines, new files and edited Markdown files |
| UnityPy import, compileall, GUI import | PASS |
| git diff --check and staged diff check | PASS |

The full run used KYOUKA_STORY_SAMPLE_DIR=__nonexistent__. Skip entries include external sample subtests, unavailable Windows filesystem features and the POSIX-only stub. The passed count is the reported run count minus skip entries. Real spawn process-pool tests and cancellation tests passed in the focused runs.

The focused runs used py -3.12 -m unittest -v with the prescribed 13 headless modules followed separately by the 3 Tk modules. Full discovery used py -3.12 -m unittest discover -s tests -v. The prescribed UnityPy, compileall and GUI import commands passed.

## Changes and publication

- Mechanical cleanup sorted imports, moved typing imports to collections.abc and annotated three existing broad exception handlers for BLE001. No worker logic was changed during cleanup.
- Version and ledger were synced to 1.0.142. The download ledger records worker and stage-pool ownership. The roadmap marks M-09 complete and unlocks M-08.
- Pushed refactor/m-09-9b-dataminer-workers-pool at 7330a89cc1fc24e79b1d83fc0a97b7281b13b9d6 and verified the remote ref. No exact-head workflow runs were present at the initial branch publication check. PR #197 subsequently passed Windows and Ubuntu validation on that head.
- The reports repository was published from an isolated worktree to preserve its unrelated local changes.
## Merge and closeout

- PR #197 was squash-merged into main at ef2ff663acd3c96d011829aa39386f44b18f6d2c. The merged tree matches the verified branch tree.
- Exact-main-head Windows and Ubuntu validation, publication and Google Drive synchronization all completed successfully.
- The remote branch was automatically deleted. The clean temporary worktree and local feature branch were removed after tree comparison. The separate main checkout and unrelated report-repository changes were preserved.
