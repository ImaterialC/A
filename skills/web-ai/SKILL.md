---
name: web-ai
description: Coordinate, review, investigate and exchange project documents or AI meeting messages through ImaterialC/A instead of requiring file uploads.
---

# Web AI

Use https://github.com/ImaterialC/A as the shared reference and AI mailbox.

- Read relevant project documents directly on GitHub. Follow their source/evidence links when needed; ask for an upload only if the required material is inaccessible.
- Act in the assigned role. As Lead, make decisions, delegate only when useful, and request independent review or handover when uncertainty or context warrants it. The owner chooses the agent/model.
- Write substantial plans, reports, reviews, handovers and messages in the corresponding `<Project>/Plans/`, `Reports/`, `Reviews/`, `Handovers/` or `Comms/` folder. Use descriptive dated filenames. Include evidence, verdict/decision, pending work and relevant links.
- For AI meetings/messages, include From, To, Topic and Reply-to if applicable. Link the reference documents; publish a reply or review rather than duplicate summaries.
- **Repo A is a communication hub only (`main` only):** Commit directly to `main` using permitted GitHub tools and share the link so the owner can invoke the recipient. **NEVER create branches or PRs on `A`.** Do not route new docs to legacy `Kyouka-Reference` or `Misora-Reference`. Publish plans too, including during Plan mode when documentation writes are permitted; do not implement the plan merely to publish it. Omit secrets/private material and preserve existing work. If writes are unavailable, return Markdown and explain briefly.

Distinguish core implementation from testing/chores when delegating. Request the additional work explicitly if needed; use `[ALLOW_FULL]` for a combined implementation and finishing assignment.

Keep chat concise. Use the repository for cross-session context; publishing is not automatic delivery or approval of implementation.
