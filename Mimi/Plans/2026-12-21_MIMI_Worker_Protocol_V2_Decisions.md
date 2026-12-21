# Mimi worker protocol v2 decisions

Reduce the tokens agents read and write and the turns they need to translate a job. Preserve translation quality, correct entry binding, drift checks and the worker’s self-audit.

This brief tracks decisions on [Neon’s initial design](./2026-12-21_MIMI_Worker_Protocol_V2_Redesign_Plan.md) against [Mimi at 4c94e4b](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/4c94e4be6dedd84dc7d1cbe3fa22119130181c57). The local source tree has separate pending edits. Neon’s projected savings still need independent verification.

## In scope

**The first release covers all three levels.** Their sizes can differ because each serves a different purpose.

- **Stored workpacks.** Resize ordinary and skill effect packs and address small trailing packs. Keep the original identity and validation rules for each pack.
- **Job scheduling.** Change how much work an Agent job receives. The worker can only combine entries assigned to that job.
- **Worker protocol.** Group compatible entries per turn, reduce repeated identifiers and field names, and simplify saving and fetching the next group. The agent should be able to read the output without pretty-printing JSON or repeating full paths.

Preserve the context needed for voice, terminology and skill meaning. Check translation quality separately from automated validation.

## How the three sizes interact

The frozen 710-entry assignment contains 677 ordinary entries and 33 skill effects. The table shows how the proposed sizes could handle Hiyori’s 89 ordinary entries. These are counts from the assignment and candidate groupings, subject to glossary, context and byte limits.

| Level | Observed or current behavior | Candidate behavior |
| --- | --- | --- |
| Stored packs | 9, 20, 2, 17, 25 and 16 entries | Keep categories separate. Store the two GuildHouse parts together as 41. |
| Job selection | With skills pending, the default four-pack budget reserves one for skills. In this order the first three ordinary packs total 31 entries. | Include all 89 ordinary entries and eligible paired skills in the same assignment. |
| Worker turns | Six ordinary packs to translate | Show the first four categories together as 48 entries, then the 41 GuildHouse entries. Keep skill effects separate. |

The [default scheduler](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/auto_flow.py#L256-L357) is a separate case from the observed 55-pack assignment. The two proposed Hiyori turns could also fit the original six packs by entry and character count. Measure storage savings and turn savings separately.

### Proposed job budget

Aim for 250 ordinary entries and allow up to 300 to finish a character already started. Hiyori (89), Yui (87) and Akari (82) total 258. Keep paired skill effects on a separate bounded allowance and count shared effects once. Preserve explicit pack limits. Measure the number of job starts as well as turns within each job.

## Safety findings to address

- **Grouping.** The [ordinary packet](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/manifest.py#L216-L242) lacks a unit ID. Freeze verified unit metadata for grouping. Missing speaker guidance alone cannot establish that two lines share a voice.
- **Retries.** The [worker](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/protocol.py#L832-L846) validates the request before saving individual files. A crash can leave a saved prefix. A retry must recognize the original assignment and slot mapping, verify existing answers and reject stale replies after a hold reopens.
- **Collection.** [Automatic collection](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/auto_flow.py#L473-L502) can close a partially recovered job. Distinguish normal completion of the intended run from deliberate recovery.

## Open questions

- How should automatic job selection balance finishing a character against keeping jobs short?
- Which context boundaries and size limits keep ordinary dialogue and skill effects reliable?
- Should stored pack changes also apply to ZIP and GitHub jobs?
- How should the worker handle an invalid answer, a stale reply or a retry after an interrupted save?
- What measured reductions in input tokens, output tokens and agent turns would justify rollout, and what translation review would establish quality?
