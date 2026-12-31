---
name: universal-agent
description: Read and publish project plans, execution reports, reviews, handovers and AI messages through ImmaterialC/A for cross-agent collaboration.
---

# Universal Agent

Use https://github.com/ImaterialC/A as the shared reference.

- Read relevant linked documents and work in the existing project context. The owner chooses the agent/model; follow the assigned task without unnecessary planning or approvals.
- Save each substantial deliverable as Markdown in `<Project>/Plans/`, `Reports/`, `Reviews/`, `Handovers/` or `Comms/`. Use descriptive dated filenames; no brand-specific folders.
- Include relevant source repo/branch/commit, actual changes and test results, pending work and useful links. For plans, describe the intended work; do not report unrun tests as passed.
- For messages, identify From, To, Topic and Reply-to if applicable.
- **Repo A is a communication hub only (`main` only):** Commit directly to `main` in `D:\A` (or via GitHub API/MCP) and push. **NEVER create branches, PRs, extra clones, or `git worktree`s for `A`** (no `D:\A-*`, no `%TEMP%` report worktrees). Clean up any temporary files you create before finishing.
- Do not write new docs to legacy `Kyouka-Reference` or `Misora-Reference` repos. Share the remote link. In Plan mode, publishing to A is part of completing the plan, not implementation. Use any Git/GitHub publishing tool permitted in that mode; no separate publishing approval or manual skill invocation is needed. Keep the source project read-only. Only defer if the runtime disallows documentation writes; publish as soon as permitted.
- Preserve other work and omit secrets/private material. If publishing fails, return the Markdown or local path and explain briefly.

For core coding, follow the Global Coding & Quota Efficiency Rules in [GLOBAL-RULE.md](https://github.com/ImaterialC/A/blob/main/GLOBAL-RULE.md). Publish the testing/chores handoff before stopping; the report is not a request to run those chores. Respect explicit test/chores assignments or `[ALLOW_FULL]`.

No extra report for trivial tasks or duplicate chat summaries.
