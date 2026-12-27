# M-08A verification report — 2026-12-27

## Verdict

**Local verification PASS; hosted delivery BLOCKED by GitHub CLI authentication.** The source branch is committed and pushed. `gh auth status` reported no authenticated GitHub host, so PR creation, exact-head hosted CI, and squash merge were not available. Per the authorized auth fallback, work stopped after push and the pushed SHA is recorded below.

## Pinned source state

- Worktree: `D:\Kyouka-m08`
- Branch: `feat/m-08a-atlas-utility-backend`
- Base and last verified live `origin/main`: `939f8ca4fc2b9506e47e7f099f1562b11b55aa23` (`1.0.148`)
- Commit and pushed branch head: `37409a0412deb365b1e9de35850a130a9328a1fe`
- Commit subject: `feat(atlas): add M-08A clean-room Atlas Utility backend and CLI (v1.0.149)`
- Branch URL: https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/tree/feat/m-08a-atlas-utility-backend
- `D:\Kyouka-Asset-Explorer-Beta` was not touched.
- This report is on `ImaterialC/A` `main`; its commit is recorded by the report commit.

## Local verification completed on the committed tree

- Mechanical Ruff fixes: replaced `typing.Iterator` with `collections.abc.Iterator`, converted three `dict(...)` calls to literals, retained both `ValueError` contracts with `# noqa: TRY004`, and added `# noqa: BLE001` to the top-level atlas CLI catch.
- Ruff command across the five requested files: **13 findings**, matching the reported baseline of 13 (zero added findings); `F401`, `F821`, and `F841` are absent. The findings are pre-existing baseline items.
- Seven focused suites: **75 passed, 0 failures/errors**.
- `quality.yml` local checks: UnityPy import passed; compileall passed; GUI and assets import passed; `git diff --check` passed.
- Full discovery with `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`: **1,151 tests ran, 29 skipped, 0 failures/errors**.
- Raw Japanese character scan of modified lines: **0 hits**.
- Version `1.0.149` synchronized in `src/__init__.py`, `README.md`, and `LEDGER.md`; concise Atlas Utility ownership notes added to `docs/ledger/ARCHITECTURE.md` and `docs/ledger/UNITY_PIPELINE.md`.

## Hosted delivery status

- Branch push: **PASS**, head `37409a0412deb365b1e9de35850a130a9328a1fe`.
- PR creation: **NOT RUN**; local `gh` is unauthenticated.
- Required exact-head `Validate (windows-latest)`, `Validate (ubuntu-latest)`, and `publish / publish`: **NOT RUN**.
- Squash merge to `main`: **NOT RUN**.
- No PR, merge, or hosted CI result is claimed.
