# Universal Hub (`ImaterialC/A` — `main` only)

Use `https://github.com/ImaterialC/A` (`D:\A`) under `<Project>/` for all plans, reports, reviews, handovers, references, and temp docs. Read relevant docs first.

- **`main` only:** commit and push directly to `main` without separate approval, then share the link. **No branches, PRs, extra clones, or worktrees for `A`.**
- **Cleanup:** delete temp files, logs, and worktrees you create before finishing.
- **Plan mode:** publish the plan to `A` `main` without touching source code (defer only if writes are blocked).
- Keep chat concise, no duplicates, no secrets. Owner chooses the agent/model.

# Core Coding Defaults

Skip for planning, reviews, or explicit tests/chores. `[ALLOW_FULL]` overrides the hard stop.

- Complete the requested implementation; no TODOs, stubs, or unfinished paths.
- Hard stop: no tests, mass lint/format, source docs, or extra chores unless requested.
- Max 1 quick syntax/type check; no retry loops.
- Publish 1 concise report to `A` (exempt from doc stop), then stop. Note unverified items or blockers. Include these fields in the report and end chat with:

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: files and key functions
- Test Focus: critical scenarios and edge cases
- Remaining Chores: pending tests, lint, docs, etc.
- Report: GitHub URL (chat only)
```
