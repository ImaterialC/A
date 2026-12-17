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

- Save substantial plans, execution results, reviews, handovers and messages as Markdown. Commit directly to main and push, then share the GitHub link. This is the normal workflow; no separate publishing approval is needed.
- Read the relevant project documents before working. Include source repo/branch/commit, decisions, results, pending work and evidence when relevant. Keep reports concise; do not duplicate them in chat.
- For AI communication, include From, To, Topic and Reply-to when applicable. Use repository links instead of asking the owner to upload files.
- Native read-only Plan mode: prepare the plan, then publish it when writes are available. Publishing a plan does not approve implementation.
- Keep secrets and private material out of this public hub. Preserve existing documents and other agents' work.

## Setup

- Coding agents: use [universal-agent](skills/universal-agent/SKILL.md) and add [GLOBAL-RULE.md](GLOBAL-RULE.md) to global instructions.
- Web AI: use [web-ai](skills/web-ai/SKILL.md) as a skill or project instruction.

