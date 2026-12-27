# Mimi public GitHub board handoff · 2026-12-27

[HANDOFF: READY FOR TESTING & CHORES]

Source changes are uncommitted in `D:\Mimi-public-github-board`, branch `fix/public-github-board-and-auth`, from verified `origin/main` at `88f6be3eaa6bce88c7aa1a7b161db1ddb00e96c6`. Continue in this worktree. The original checkout and live data were left alone.

## Changes

- `src/mimi/ops/github.py` — `Board.identity` requires ImaterialC/Mimi ID 1487799275 even at first enrollment, consistent public/private flags, non-archived status and main. `delivery_pr` retains same-repository head/base and ref checks. `landed_pr` requires ImaterialC as merger, case-insensitively, for deliveries and corrections.
- `credential` tries the configured Windows entry (default Mimi.PrivateWorkerBoard), MIMI_GITHUB_TOKEN, GITHUB_TOKEN, GH_TOKEN, Git credential fill, then GitHub CLI for github.com. All use the existing 20–300 ASCII alphanumeric/underscore format. First valid format wins. API permission failures do not silently switch accounts. Mock `_windows_credential` and `_auth_output` or `subprocess.run`. Helpers use captured stdout, discarded stderr, no prompts and a 15-second timeout each.
- `Board.verify` accepts unrelated root entries, keeps tree collision and regular-directory checks for runs, requires the v1 marker and pins README.md by SHA-256 when present (null when absent). README addition, removal or change requires re-enrollment. Ordinary verification stays read-only.
- `src/mimi/ops/wizard.py` — `setup_board` checks configured ID and asks for confirmation unless --yes. Only setup opts into `verify(create_missing=True)`. A missing marker triggers a create-only Contents PUT on main without sha. Fresh verification against expected pins precedes atomic dispatch/board.json enrollment. A concurrent creation, ambiguous write or local failure may require rerunning setup. Existing invalid markers are never replaced.
- `src/mimi/ops/dashboard.py` — browser refresh checks both the rendered repository constant and enrollment ID with the same visibility rules. Browser status is advisory. Browser credentials remain tab-local and separate from CLI auth.

## Test Focus and Remaining Verification

Only `py -3.12 -m py_compile src/mimi/ops/github.py src/mimi/ops/dashboard.py src/mimi/ops/wizard.py` ran and passed (exit 0). Runtime behavior, lint and suites remain UNVERIFIED. No live setup, credential lookup or board mutation was performed. Protocol and schema source were untouched.

- [ ] Add active regressions. Archived `tests/archive/v2v3_legacy/test_m_ops_01_dispatch_collect.py::test_github_board_enrollment_fail_closed_and_pr_provenance` lines 424–458 expects private-only rejection and old error text. Its public fixture ID 123 still fails for wrong identity. Use the real ID for both positive visibility cases. Review the stub ID 12345 in `tests/test_pr9_full_backlog_dispatch.py` when exercising real identity checks.
- [ ] Exercise Python and rendered JS with wrong name, ID, pin, archived flag, visibility mismatch and branch. Check forked heads, foreign bases, missing or wrong merger and mixed-case maintainer on both PR types. Retain history, diff and shard checks.
- [ ] Stub all credential sources. Check priority, malformed and missing values, UTF-16LE, CRLF, timeouts, unavailable binaries, nonzero exits, prompt suppression and redaction using synthetic inputs only.
- [ ] Use mocked API and disposable local state for cancellation, --yes, configured ID mismatch, existing mixed root, README drift, malformed marker, invalid runs, permission denial, racing creation, readback mismatch, retry and repeat enrollment. Confirm no PUT outside setup or overwrite of existing content.
- [ ] Recheck protocol isolation and schema 2, run focused and full pytest, Ruff and diff checks. Review outdated private-board wording in auto_flow.py and docs. Chores owns tests, docs, source commit, push, merge and CI.
