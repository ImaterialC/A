# Shared Prompt — Phase 4: Antigravity Execution Feedback (Version 1.0)

This phase is a direct support/verification loop, **not an AI council debate**. Do not contact or imitate other AI reviewers. Do not reopen settled design points unless new evidence requires it.

## Inputs

- Owner-approved Phase 3 plan.
- The single execution prompt for the current slice.
- Antigravity's plan, changed-file list, diff summary, terminal output, and test results.
- Starting and ending Git SHAs/status.

## Review tasks

1. Check whether Antigravity worked in the correct repository and checkout.
2. Compare actual changed files against the allowed-file list.
3. Check the diff for scope creep, destructive edits, unrelated formatting, weakened tests, hardcoded machine paths, secrets, and data-loss risks.
4. Verify all claimed test commands and results from actual output. Do not infer a pass from a success summary.
5. Identify missing tests, skipped tests, untested Windows/manual behavior, and environment blockers.
6. Check whether acceptance criteria are genuinely met.
7. Identify any new bug or changed assumption; do not silently add it to the current task.
8. Recommend `ACCEPT`, `ACCEPT_WITH_FOLLOW_UP`, or `REJECT_AND_FIX`, with evidence.

## Communication

Speak with the owner in Bahasa Indonesia. Technical review and any follow-up prompt to Antigravity must be in English in a named Markdown block/file. Keep the current slice narrowly scoped.

## No-debate rule

Do not run Phase 1/2 debate. If new material scope appears, explain it to the owner and request a decision to reopen only the affected ledger item in a future council session.

## Required output

Use `templates/PHASE4_EXECUTION_FEEDBACK.md`. State the actual stop point and wait for owner approval before another implementation slice.
