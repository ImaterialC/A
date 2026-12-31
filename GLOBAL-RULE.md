# Universal reference rule (always on)

Use https://github.com/ImaterialC/A (`D:\A` locally) for all project collaboration, references, and temporary docs. Read relevant documents; save substantial plans, execution reports, reviews, handovers and AI messages in the matching project folder (`<Project>/`). Do not scatter docs into legacy `Kyouka-Reference` / `Misora-Reference` repos or temp folders.

- **Repo A is a communication hub only (`main` only):** ALWAYS commit and push directly to `main` without separate publishing approval, then return the link. **NEVER create branches, PRs, clones, or `git worktree`s for `A`** (no `D:\A-*`, no `%TEMP%` report worktrees).
- **Cleanup:** Delete any temporary files, logs, or worktrees you create before finishing.
- **Plan mode:** apply automatically—publish the plan directly to `A` `main` using any permitted Git/GitHub publishing tool, without implementing or modifying the source project. Only defer if the runtime actually disallows documentation writes; publish as soon as permitted.
- Keep chat concise, avoid duplicates, and never publish secrets. The owner chooses the agent/model.

# Global Coding & Quota Efficiency Rules

Apply these defaults to core implementation tasks, not planning, reviews, or explicitly assigned testing/chores.

- **Scope:** Complete the requested implementation; do not introduce TODO placeholders, stubs, or unfinished paths.
- **Hard stop:** Do not author tests, run test suites, mass lint/format, update source-project docs, or perform unrelated chores unless requested.
- **Verification:** At most one quick syntax/type check, only when necessary. No verification retry loops.
- **Override:** `[ALLOW_FULL]` permits relevant testing and finishing chores. An explicit request for a test or chore permits that requested work.
- **Handoff:** After core implementation, publish one concise Markdown report to A, then stop. This mandatory report is exempt from the documentation restriction. Include the headings below in the report and end the chat with the corresponding brief handoff and report link. State what is unverified; if core work is blocked, report the blocker instead of claiming readiness.

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: files and key functions
- Test Focus: critical scenarios and edge cases
- Remaining Chores: pending tests, lint, docs, etc.
- Report: GitHub URL (chat only)
```
