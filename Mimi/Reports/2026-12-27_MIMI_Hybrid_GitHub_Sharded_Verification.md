# Hybrid GitHub Sharded Verification — Precheck Blocker

- **Date:** 2026-12-27
- **Source repo:** `ImaterialC/Leave-it-to-Mimi`
- **Source branch:** `fix/hybrid-github-sharded-publish`
- **Source HEAD:** `d8872f3432a99fbadfeda4413b44b9e61cb2f4e1` (requested base; confirmed)
- **Outcome:** BLOCKED before tests or source publication

## Precheck evidence

Commands run in `D:\Leave-it-to-Mimi`:

- `git branch --show-current` -> `fix/hybrid-github-sharded-publish`
- `git rev-parse HEAD` -> `d8872f3432a99fbadfeda4413b44b9e61cb2f4e1`
- `git status --porcelain=v1 --untracked-files=no` -> **10,175 tracked status rows**, not the expected seven source edits:
  - `reports/`: 5 modified files
  - `src/`: the 7 expected `src/mimi/ops/` files
  - `workspace/`: 10,123 paths plus 40 quoted-path entries
- `git diff --quiet -- src/mimi/ops/protocol.py` -> exit 0 (untouched)
- `rg '^SCHEMA_VERSION\s*=' src/mimi/db/store.py` -> `SCHEMA_VERSION = "2"`
- `rg '^\s*(from|import)\s+mimi\.' src/mimi/ops/protocol.py` -> no matches

The unrelated local report and workspace changes were left untouched. Because the requested final workflow requires checking out `main` in this same checkout and leaving it there, doing so with these tracked changes could overwrite or obstruct preservation of the local workspace. The precondition therefore failed before any writes to the source repository.

## Gates not run

No live input or sidecar hashes were recorded, and no smoke, Ruff, pytest, diff check, or post-run mutation check was run. No source tests were edited; no source commit, feature-branch push, merge, or source push was attempted. Their results are **UNVERIFIED**, not passed.

## Reproduction

From `D:\Leave-it-to-Mimi`, run:

```powershell
git status --porcelain=v1 --untracked-files=no | Measure-Object -Line
```

It reports 10,175 rows in the observed checkout. Preserve or otherwise resolve those pre-existing tracked edits before retrying the requested single-checkout branch commit/merge workflow.