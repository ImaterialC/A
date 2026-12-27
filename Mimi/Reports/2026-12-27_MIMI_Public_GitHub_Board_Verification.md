# Mimi public GitHub board verification · 2026-12-27

## Result

Implementation and regression coverage are pushed to `fix/public-github-board-and-auth` at `79f4e3a` (`fix(mimi): support public GitHub worker board`), based on `88f6be3eaa6bce88c7aa1a7b161db1ddb00e96c6`. Worktree: `D:\Mimi-public-github-board`.

## Changes

- `src/mimi/ops/github.py` accepts the pinned public or private ImaterialC/Mimi repo, validates merged delivery and correction PRs require ImaterialC as merger, resolves existing Windows/GitHub auth sources, permits unrelated root content, and supports create-only marker setup.
- `src/mimi/ops/dashboard.py` checks pinned repo ID and allows public/private visibility.
- `src/mimi/ops/wizard.py` confirms (unless `--yes`) before optional marker creation and enrolls the verified board identity.
- `tests/test_public_github_board_auth.py` covers public/private identity and rejection cases, credential precedence and fallback, and rejection of an external merger.

## Verification

- `py -3.12 -m pytest -q --tb=short` — **512 passed in 105.65s**.
- `py -3.12 -m ruff check src tests` — **All checks passed**.
- `git diff --check` — passed before commit.
- Live data was not accessed or modified. Tests use synthetic credentials and no live GitHub calls.

Two initial full-suite runs failed only because test fixtures used invalid token shapes. The fixtures were corrected to satisfy the existing 20–300 character alphanumeric/underscore rule, then the full suite passed.

## Remaining

Merge is **not completed**. `gh` is installed but unauthenticated (`gh auth login` required), and no merge was attempted. The pushed branch is ready for review and merge. The setup marker race, live GitHub API behavior and Windows Credential Manager integration were not exercised against live services.
