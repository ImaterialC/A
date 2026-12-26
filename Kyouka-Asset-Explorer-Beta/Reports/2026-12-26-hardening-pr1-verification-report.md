# Hardening PR 1 verification

Hardening PR 1 shipped as `v1.0.145` in [PR #200](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/200). The squash merge is `cf4348af7ad53574865873db82ceeb6b62458919`. Its tree matches the tested PR head `32d89656eb718b3afce72d731db3782b84a47576`.

## Changes

- A-03 and A-10. `failed_task_store.py`, `raw_cleanup.py` and `dataminer.py` use unique queue staging, verify raw digests outside queue locks, recheck retry dependencies before unlinking and tear down resources after partial setup.
- A-05. `retry_planner.py` pairs failures using the full bundle identity, checks local bundle digests and rejects CDB retries with non-positive sizes.
- A-09. `version_finder.py`, `delta_update.py` and `config.py` use unique staging for writes, serialize version and settings publication and surface unexpected Windows lock errors.
- Five regression modules cover the changed paths. The app version, README and technical ledger were updated. The two persistent runtime lock files were added to `.gitignore`.

The [implementation report](https://github.com/ImaterialC/A/blob/6b40479627c4f28673e3baa98201c71f179b509f/Kyouka-Asset-Explorer-Beta/Reports/2026-12-26-hardening-pr1-implementation-report.md) records the refinements to the original plan.

## Verification

- Windows Python 3.12. All 158 focused tests passed. Full discovery ran 1,102 tests with 26 skips using `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`.
- All changed Python files passed `py_compile`. Repository compileall, UnityPy and GUI imports, and the CLI help and application-version checks passed. CLI smoke used `PYTHONUTF8=1` for the Windows console.
- Touched Python files contain zero raw Japanese characters. Ruff reported 109 existing diagnostics, down from 112 on the pinned baseline, with zero new diagnostics. `git diff --check` passed.
- Hosted Windows and Ubuntu passed for both the [PR event](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/51921468503) and the [branch push](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/51921463279).
- Hosted Windows and Ubuntu passed on [merged main](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/51921856728).

## Repository hygiene

GitHub removed the merged feature branch. The automatic PR mirror cleanup failed because it received the merged branch ref. The [targeted teardown](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/51921958279) succeeded and removed `pr200-ai-slices`. The isolated source worktree and local feature branch were removed after verifying tree equality. The primary source checkout was preserved at the requested baseline.
