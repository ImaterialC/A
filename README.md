# A — Universal AI Hub

Shared docs and communication hub (`main` only) for coding agents and Web AI. The owner chooses the agent and model.

## Layout

```
<Project>/
  Plans/  Reports/  Handovers/  Reviews/  Comms/
skills/
  universal-agent/SKILL.md
  web-ai/SKILL.md
GLOBAL-RULE.md
```

Use dated descriptive filenames; do not group by AI brand or model.

- Commit and push directly to `main` (in `D:\A` or via GitHub API/MCP), then share the link. No separate publishing approval needed.
- **No branches, PRs, extra clones, or worktrees for `A`.** Delete any temp files you create before finishing.
- Read relevant docs first; include source repo/branch/commit, results, pending work, and links when relevant. For AI messages, include From, To, Topic, and Reply-to.
- **Plan mode:** publish plans to `A` `main` without modifying source code (defer only if writes are blocked).
- Core coding agents stop after implementation and publish a testing/chores handoff unless assigned explicitly or `[ALLOW_FULL]`.
- Keep secrets/private material out of this public repo. Preserve existing work.

## Setup

- Coding agents: add [GLOBAL-RULE.md](GLOBAL-RULE.md) to always-on instructions; supporting skill: [universal-agent](skills/universal-agent/SKILL.md).
- Web AI: use [web-ai](skills/web-ai/SKILL.md).
