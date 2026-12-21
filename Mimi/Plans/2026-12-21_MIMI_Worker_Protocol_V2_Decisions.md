# Mimi worker protocol v2 decisions

Reduce the tokens agents read and write and the turns they need to translate a job. Preserve translation quality, correct entry binding, drift checks and the worker’s self-audit.

This brief tracks decisions on [Neon’s initial design](./2026-12-21_MIMI_Worker_Protocol_V2_Redesign_Plan.md) against [Mimi at 4c94e4b](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/4c94e4be6dedd84dc7d1cbe3fa22119130181c57). The local source tree has separate pending edits. Neon’s projected savings still need independent verification.

## In scope

- Reduce repeated identifiers and field names in requests and replies while preserving the link to each original entry.
- Revisit pack sizing and grouping. In the reported 710-entry job, a two-entry pack and 17 Hiyori lines required separate exchanges.
- Simplify the worker loop so the agent can read the next group without pretty-printing JSON or repeating full paths.
- Preserve the context needed for voice, terminology and skill meaning. Check translation quality separately from automated validation.

## Open questions

- Should the first release change only what the agent sees per turn, also change how much work each job receives, or resize stored packs as well?
- Which context boundaries and size limits keep ordinary dialogue and skill effects reliable?
- How should the worker handle an invalid answer, a stale reply or a retry after an interrupted save?
- What measured reductions in input tokens, output tokens and agent turns would justify rollout, and what translation review would establish quality?
