# Hybrid Multi-Shard GitHub Verification

- **Date:** 2026-12-27
- **Source repo:** `ImaterialC/Leave-it-to-Mimi`
- **Requested base:** `d8872f3432a99fbadfeda4413b44b9e61cb2f4e1`
- **Feature commit:** `a9c9fe70a03c1bedf157f744700d77170b52104e` (`feat: publish hybrid GitHub runs in safe shards`)
- **Merged main commit:** `88f6be3eaa6bce88c7aa1a7b161db1ddb00e96c6` (`merge: hybrid multi-shard GitHub lane`)
- **Outcome:** GREEN; feature branch and `main` pushed to `origin`.

This report supersedes the precheck blocker at `7dd29dad9f3a9a0b60065533da12e6222def8644`. The dirty `D:\Leave-it-to-Mimi` checkout was never checked out, reset, cleaned, or overwritten. Its 10,175 tracked status rows and local/untracked data were preserved. Verification ran in a disposable worktree at the requested base; only the seven specified `src/mimi/ops/` files were copied from that checkout.

## Changes and checks

The feature commit contains the seven requested operations modules, updated `tests/test_pr9_full_backlog_dispatch.py`, and new `tests/test_hybrid_github_sharded.py` (9 files total). The PR 9 assertions now preserve the reachable Hybrid GitHub lane on full backlog and test the sharding ceiling. New regressions cover single and multiple shards, 2,358-pack / 22-batch / 172-worker partitioning, segment-heavy and oversized-worker limits, Git blob identity checks, prompt roots/headers, dashboard labels, and retry/crash-resume publication state.

- Protocol invariant: `src/mimi/ops/protocol.py` untouched; AST check found **0 `mimi.*` imports**; `SCHEMA_VERSION == "2"`.
- Disposable integration smoke exercised `auto_start`, dashboard rendering, and dispatch health with a reachable stub Board; it verified Hybrid GitHub remained enabled and the required dashboard labels appeared. Multi-shard planner coverage exercised the 2,358-pack shape and publication retry behavior through the regression suite. HTTP transport was stubbed. **The combined `auto_start` + render + health smoke was not run with the 2,358-pack input; that scale was tested in planner/publish regressions instead.**
- `PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 PYTEST_ADDOPTS="-p no:cacheprovider" py -3.12 -m ruff check --no-cache <7 changed src files> <2 test files>` — **All checks passed**.
- `PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 PYTEST_ADDOPTS="-p no:cacheprovider" py -3.12 -m pytest -q --tb=short` — **508 passed in 81.03s**.
- `git diff --check` — clean.
- Live input pre/post SHA-256 comparison — **17 entries, parity true**, including 14 glossary files; the `-wal`, `-shm`, and `-journal` sidecars were absent before and after.

## Live read-only input hashes

The pre-run and post-run SHA-256 comparison reported **17 entries with parity true**: the three files below plus 14 glossary files. All `-wal`, `-shm`, and `-journal` sidecars were absent both before and after. The identical values were:

| Input | SHA-256 (pre = post) |
| --- | --- |
| `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` | `de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d` |
| `D:\Leave-it-to-Mimi\data\mimi.db` | `eabbcb96c75abe3a785f5232e0530f5af5d78d738624871c20d72b7f1eb47e36` |
| `D:\Leave-it-to-Mimi\data\skill_effects\state.json` | `107c4bf2088a04fbdf49294885c3435efa5f4e63ffb30ad6eac6cde595d44b9a` |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary` | recursive SHA-256 set parity, 14 entries |
## Git delivery

- Feature branch pushed: `fix/hybrid-github-sharded-publish` at `a9c9fe70a03c1bedf157f744700d77170b52104e`.
- `main` was verified based on `origin/main` at `d8872f3432a99fbadfeda4413b44b9e61cb2f4e1`, merged with `--no-ff`, and pushed at `88f6be3eaa6bce88c7aa1a7b161db1ddb00e96c6`.
- Disposable worktrees were removed after pushes. The original dirty source checkout was left on its existing feature branch and unchanged.
