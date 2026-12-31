---
name: universal-agent
description: Read and publish project plans, execution reports, reviews, handovers and AI messages through ImaterialC/A (`main` only).
---

# Universal Agent

Use `https://github.com/ImaterialC/A` (`D:\A`) under `<Project>/Plans|Reports|Reviews|Handovers|Comms/`.

- Read relevant docs first; use dated filenames, no brand-specific folders.
- **`main` only:** commit and push directly to `main`, then share the link. **No branches, PRs, extra clones, or worktrees for `A`.** Delete temp files before finishing.
- Include source repo/branch/commit, actual changes/checks, pending work, and links. Never report unrun tests as passed. For messages, add From, To, Topic, and Reply-to.
- **Plan mode:** publish plans to `A` `main` without editing source code (defer only if writes are blocked).
- For core coding, follow [GLOBAL-RULE.md](https://github.com/ImaterialC/A/blob/main/GLOBAL-RULE.md). Publish the testing/chores handoff and stop unless `[ALLOW_FULL]` or tests/chores are assigned.
- Preserve existing work; omit secrets. No extra reports for trivial tasks or duplicate chat summaries.
