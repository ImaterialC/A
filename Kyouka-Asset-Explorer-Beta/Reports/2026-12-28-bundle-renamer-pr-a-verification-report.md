# Wishlist 2026-12-22 PR A verification

**PASS.** PR A passed local and hosted verification and was squash-merged to main as v1.0.152.

- Worktree: D:\Kyouka-renamer-a
- Branch: feat/canonical-bundle-renamer-and-reuse
- Verified remote head: [b0930900e21291757a09112d79fe958786001403](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/commit/b0930900e21291757a09112d79fe958786001403)
- Verified live main before version bump and push: b675ad007ebdabd4d91d559647261c91936d10e9 (1.0.151)
- References: blueprint Rev 4 at 4af7b1dc and implementation handoff at a57623b6
- The forbidden-path diff was empty. All source verification and edits used the isolated worktree.

## Hosted CI and merge

[PR #207](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/207) targeted main at b675ad007ebdabd4d91d559647261c91936d10e9. The connected GitHub account opened and merged the PR because the local shell still reported gh as unauthenticated.

Before merge, all three checks reported success on b0930900e21291757a09112d79fe958786001403.

- [Validate (windows-latest)](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52237603625/job/161539436456)
- [Validate (ubuntu-latest)](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52237603625/job/161539435894)
- [publish / publish](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52237604029/job/161539437969)

Verified origin/main at [73a9214d5a6a23e2a17b13499da42e41299ae4f9](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/commit/73a9214d5a6a23e2a17b13499da42e41299ae4f9). Its tree matched the tested PR head, its version was 1.0.152, and the squash diff passed git diff --check. [Windows and Ubuntu validation passed on main](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52238036513).

The remote feature branch was already absent after merge. Its stale local tracking ref was pruned, and the local feature branch and clean worktree were retained. Riri teardown was outside this release verification.

## Regression and quality gates

| Gate | Result |
| --- | --- |
| Ten focused suites, Python 3.12 unittest | 133 run, 131 passed, 2 skipped, 0 failures or errors |
| Full Python 3.12 unittest discovery with KYOUKA_STORY_SAMPLE_DIR=__nonexistent__ | 1,183 tests run, 0 failures or errors. unittest recorded 31 skips, including 14 subtest skips, and 1,166 top-level tests were not skipped. |
| Import isolation | Zero prohibited direct imports in both new modules. Fresh subprocesses loading both modules and running CLI normalization and revert loaded none of tkinter, src.gui, UnityPy, PIL, or pystray. |
| Ruff | Final touched Python files had 45 existing findings versus 51 at the pinned base, zero added findings and zero F401, F821, or F841. |
| G-09 AST and zero-JP | 27 UI modules scanned with zero added G-09 violations. Zero Japanese-character hits across 1,543 added lines. |
| Final quality checks | UnityPy and HAS_UNITYPY assertion, compileall, GUI and assets imports, git diff --check, and staged diff check passed. |

Both focused skips were Windows symlink fixtures that require privilege unavailable in this session (WinError 1314). The native junction and mocked POSIX no-clobber checks passed. Full discovery also reported skips for unavailable external fixtures and platform-specific cases.

This supersedes the failure recorded at 700634872342c597ba8ee95f4cf56e142b727bd2. The earlier runtime probe counted requests loaded by the package's intentional Dataminer re-export. The corrected contract checks requests at the module AST and checks GUI and heavy libraries at runtime. The package imports were preserved.

## CLI and reuse evidence

The real kyouka_asset_explorer.py subprocess preview proposed two renames and wrote no files. Apply renamed both bundles. Revert restored both original names and SHA-256 digests and removed the journal.

| Restored relative path | SHA-256 |
| --- | --- |
| a/lipsyncothers/love_1413.unity3d | 8ac1ef5381caf75418d7c46a13480588df3557a33ad43516f65742bcc7931c6a |
| a/storydata/0000011.unity3d | c478361e6869af25970682a2c53967adbc8a46e9429efdc64b96351cfd52e13f |

The offline Dataminer regression verified a SKIP-mode reuse hit with [REUSE] logging, zero HTTP calls and active transfers, a skipped count increment, raw-file retention through cleanup, and manifest JSON with reused_cache plus passing size and MD5 checks. REDOWNLOAD and SKIP_ANY bypassed reuse. Inventory tests verified Apply and Revert path updates, preservation of equal-byte copies and object and text metadata, and a lock warning that did not undo the file move. The updated UI label and tooltip were checked.

The source version, README, and LEDGER were synchronized to 1.0.152, with current behavior documented in the owning architecture, download pipeline, and inventory ledgers.
