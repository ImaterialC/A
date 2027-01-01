# Wave 3 coding handoff · 2027-01-01

Local `fix/v1610-wave0-ci-youagain-hygiene` · `d59f685e93b7278860380225ffab9f7ad5079d62` → `c46e579c00e3295c6ee6fde0f04860d687198957`. One checkpoint, 18 paths. Source remains local. No PR. [Rev 7 plan](../Plans/2027-01-01_Wave3_AutoStory_CLI_Web_Dashboard_Plan.md) · [Roadmap](../Plans/2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md).

## Changes and dispositions

- S12-B02–B20 implemented. S12-B01 remains quarantined under ADJ-01. In `core/`, `story_worker.py`, `glossary_v4/worker.py`, `story_packet.py` and `story_qc.py` cover protected spans, packet identity, sparse retries, bounded windows and box-aware QC. `story_files.py` and `story_holds.py` guard writes. `story_apply.py` and `story_workflow.py` share `publish_install` for serial and prepared installs. Journaled PA-04 intent survives staging cleanup. Recovery verifies bytes and registry entries before promotion. Historical SHAs remain.
- S13-B01–B08 implemented in `core/story_reset.py`, `story_web.py`, `story_launcher.py`, `story_parallel.py`, `story_dispatch.py` and `story_config.py`. Preview binds local evidence and remote head and trees. After revalidation, explicit remote pruning precedes local deletion. Local failure can leave a completed remote prune. Re-preview before retry. Git uses a lease. The API path uses REST reads and GitHub GraphQL [createCommitOnBranch with expectedHeadOid](https://docs.github.com/en/graphql/reference/commits) for conditional publication. Verify permissions and payload limits on disposable data.
- S14-B01–B06 implemented across `core/story_dashboard.py`, launcher/config handling and `story.bat`. Preserve collapse state and stale recovery, render without inline styles, probe interpreter before one launch.
- Regression cases added to `tests/test_story_workflow_headless_contract.py` and `tests/test_story_cli_resilience_and_ui.py`. No test execution or behavioral sign-off.

## Checks performed

Windows x64 CPython 3.12.10, `PYTHONDONTWRITEBYTECODE=1 py -3.12 -B -W error::SyntaxWarning -X utf8 -`. One in-memory UTF-8-SIG compile pass succeeded for 17/17 changed Python files. Rule 22 found zero Tkinter imports in 83 core modules. Isolated `-I -B` runpy load of story_worker succeeded without loading core. Zero .pyc files before and after checkpoint. Clean branch one commit ahead.

## Test Focus and Remaining Verification

- Final gate owns focused regressions, tiers, lint, symbol index generation/check, docs and release chores. Exercise sibling omission, failure and restart with disjoint checkpoints, oversized boxes, ruby and Japanese URLs, Movie/LipSync isolation, rollback aliases and hold write races.
- Interrupt both publishers before and after publication, after registry merge and during undo. Reopen twice. Verify scoped legacy refusal, conflicting descriptors and changed bytes retain evidence.
- Exercise empty selection, same-ID drift, API divergence and stale leases, partial failure reporting, cancellation and batch exit/code-page restoration. Manually verify dashboard CSP, console, keyboard, small-run collapse through filter redraw and stale-to-healthy recovery.
- Separate unverified hypotheses remain S13-H1 new directory children, H2 `checked()` handling, H3 push/fetch drift and H4 non-destructive partial collect. Record evidence independently.

Rollback with `git revert c46e579c00e3295c6ee6fde0f04860d687198957` on the source branch. This does not undo external operations.
