# A — Universal AI Reference

Shared project documentation and communication for coding agents and Web AI. The owner chooses the agent and model.

## Layout

```
<Project>/
  Plans/
  Reports/
  Handovers/
  Reviews/
  Comms/
skills/
  universal-agent/SKILL.md
  web-ai/SKILL.md
GLOBAL-RULE.md
```

Create folders as needed. Use consistent project names and descriptive filenames, e.g. `2026-12-18-serif-refit-plan.md`. Do not group by AI brand or model.

- **Repo A is a communication hub only — `main` only.** Always commit directly to `main` and push, then share the GitHub link. This is the normal workflow; no separate publishing approval is needed.
- **NO branches, NO PRs, NO worktrees, NO extra clones for `A`.** Do not create `D:\A-*` or `%TEMP%` report worktrees/clones. Work directly in `D:\A` (or push directly to `main` via GitHub API/MCP) and delete any temporary files you create before finishing.
- **Unified docs hub:** Store all project references, plans, execution results, reviews, handovers, and temporary AI messages here under `<Project>/`. Legacy doc repos (`Kyouka-Reference`, `Misora-Reference`) are archived here (docs only; runtime worker queues and large binary samples stay out of `A`).
- Read the relevant project documents before working. Include source repo/branch/commit, decisions, results, pending work and evidence when relevant. Keep reports concise; do not duplicate them in chat.
- For AI communication, include From, To, Topic and Reply-to when applicable. Use repository links instead of asking the owner to upload files.
- **Plan mode:** planning includes publishing the plan to A. Commit and push the Markdown using any Git/GitHub publishing tool permitted in the active mode. No separate publishing approval is needed. Keep the source project read-only. If the runtime prohibits all documentation writes, publish as soon as a permitted write mode is available. Publishing a plan does not approve implementation.
- Coding agents stop after core implementation and publish a testing/chores handoff. Testing and finishing chores are separate unless explicitly requested or authorized with `[ALLOW_FULL]`. See the always-on global rule.
- Keep secrets and private material out of this public hub. Preserve existing documents and other agents' work.

## Setup

- Coding agents: add [GLOBAL-RULE.md](GLOBAL-RULE.md) to always-on global instructions and use [universal-agent](skills/universal-agent/SKILL.md) as a supporting skill. No manual skill invocation is required for the publishing rule.
- Web AI: use [web-ai](skills/web-ai/SKILL.md) as a skill or project instruction.

