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

### Automatic Agent jobs

**Target 250 ordinary entries per job, with a hard ceiling of 300.** Finish a character already started when it fits. Once the job reaches 250, start the next character in a new job. Paired skill effects have a separate allowance.

In the frozen order, Hiyori (89), Yui (87) and Akari (82) total 258. The 677 ordinary entries would form three jobs of 258, 258 and 161 if eligibility and ordering stayed fixed. This is a count projection. Measure job launches, worker exchanges and actual agent turns separately.

**Proposed scheduling details.** Count representative entries shown to the agent after deduplication. Exclude linked copies filled in by Mimi. Replace both the early row limit and the later pack quota for automatic Agent selection. Preserve explicit pack limits. If a whole character would push the job over 300, start it in the next job. Split a character larger than 300 at a safe boundary and resume it first. Count each shared skill group once.

### Ordinary entries per turn

**Use the balanced window by default.** The agent sees and answers up to 60 ordinary entries at a time. Stop at 3,500 Japanese source characters or 12,000 UTF-8 bytes of worker output, whichever limit comes first. A smaller window may be needed for context, glossary coverage or expected reply size.

**Proposed byte accounting.** Measure the final rendered response, including the save confirmation, headers, escaping, glossary and context. If one entry cannot fit, provide a way to read its full context in bounded parts before accepting an answer. Never truncate required context or repeatedly return the same oversized window.

Keeping each character separate gives a lower bound of 15 ordinary windows across the 677 entries. This estimate uses entry counts only. The byte limit, glossary, skill effects and retries can all raise the total.

### Content-aware grouping

**Keep character-specific ordinary text together by character.** Allow compatible generic text and compatible skill effects to span characters. Keep skill effects in their own windows.

| Content | What the worker shows together |
| --- | --- |
| Dialogue, profiles, ordinary skill names and descriptions, and character equipment | Several categories for one verified unit when speaker guidance agrees. Hiyori’s HomeScreen lines stay separate from Yui’s. |
| Ordinary entries without a character | Compatible catalog or UI entries when verified as character independent. Keep packs with unknown ownership separate. |
| Skill effects | Effects for several characters in a dedicated window. Label every effect with its owner context and skill slot. Preserve shared wording and omit disputed metadata. |

A missing speaker profile does not establish that a line is generic. None of the 50 frozen ordinary packets includes speaker guidance. Four of five skill effect packs already contain multiple primary character labels. Of 33 effects, 10 are shared. The [skill guide](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/protocol.py#L91-L123) uses a common battle format. Ordinary skill names and descriptions remain ordinary entries.

### Skill effect limits

**Per turn.** Limit each window to 12 skill effects, 2,500 Japanese popup characters and 12,000 bytes of complete worker output. Keep cast times, hidden actions, placeholders, action relationships and dispute flags where applicable. Measure rendered size because a short popup can have many actions.

**Per job.** Include up to 24 paired groups in a mixed job and 36 groups in a job containing only skill effects. Count each distinct group once, even when multiple characters own it. Use the full owner list. Only active [pending or stale groups](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/skill/workflow.py#L187-L197) qualify. The summary count also includes held work.

At review time all 33 frozen groups matched the local content hashes and had verified status. This historical example assigns each group to the first job with a matching owner, assuming each job completes successfully.

| Ordinary entries | Characters | Distinct effects owned | New effects after earlier jobs |
| ---: | ---: | ---: | ---: |
| 258 | 3 | 12 | 12 |
| 258 | 4 | 16 | 12 |
| 161 | 3 | 11 | 9 |

Hiyori, Yui and Akari have 3, 4 and 7 matches. Overlap reduces those 14 matches to 12 groups. The counts do not establish whether all 12 will fit in one response.

**Overflow.** Prioritize deferred effects in the next eligible job. For example, with 29 distinct paired effects, take 24 and prioritize the remaining five next time. Recheck eligibility and filters before dispatch. This qualifies the [earlier goal of pairing all effects](./2026-12-21_MIMI_LiveRun_4Fixes_Implementation_Plan.md#L21).

**Proposed scheduling details.** Show the deferred count and avoid [filling spare slots with unrelated effects](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/auto_flow.py#L374-L393).

### Proposed stored pack defaults

Use the existing `standard` preset for new Agent ordinary packs. Preserve each pack’s category. Raise the skill pack size for Agent jobs at the call site. The [current presets](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/capacity.py#L16-L20) and [shared skill default](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/skill/workflow.py#L26-L27) give these starting points.

| Mode | Ordinary entries per stored pack | Skill effects per stored pack |
| --- | ---: | ---: |
| Agent | 25 → 50 | 8 → 12 |
| GitHub | 50 | 8 |
| ZIP | 80 | 8 |

The 50 ordinary packs in the sample span 46 character and category combinations. The largest combination has 44 entries. A 50-entry limit could eliminate all four extra splits by count. A limit of 60 would give no further count savings on this sample. Confirm actual splits with glossary limits and sibling rules.

Keep the existing 4,500 Japanese character and 60 term budgets for standard ordinary packs and 3,500 Japanese characters for stored skill packs. The worker can split a stored pack across turns to meet the smaller display budgets. Rebalance very small skill tails before binding when compatible. For example, 25 skills could form 12, 7 and 6 instead of 12, 12 and 1. Retain a short final pack when rebalancing would violate a limit.

Apply new defaults to fresh Agent preparation, including automatic and [manual preparation and repair](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/wizard.py#L482-L514). Preserve explicit configuration, command overrides and already issued jobs.

## Safety findings to address

- **Grouping.** The [ordinary packet](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/manifest.py#L216-L242) lacks a unit ID. Freeze verified ownership for all linked occurrences. [Some global rows have character links](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/extract/relations.py#L148-L173). Use cross-character grouping only for confirmed neutral fields without conflicting links or guidance, or for dedicated skill effects.
- **Glossary coverage.** The [skill glossary matcher](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/skill/workflow.py#L70-L108) stops at 40 terms. Check all matches before enlarging a skill pack. A smaller window must retain all required terms, including those for [isolated v3 entries](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/workpack/v3_batching.py#L522-L532).
- **Reuse.** [Manual selection](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/manifest.py#L277-L336) uses the latest shared generation. Check that reused packs fit the destination mode’s limits.
- **Retries.** The [worker](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/protocol.py#L832-L846) validates the request before saving individual files. A crash can leave a saved prefix. A retry must recognize the original assignment and slot mapping, verify existing answers and reject stale replies after a hold reopens.
- **Collection.** [Automatic collection](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/auto_flow.py#L473-L502) can close a partially recovered job. Distinguish normal completion of the intended run from deliberate recovery.

## Open questions

- Should the new stored pack defaults apply only to Agent jobs or also change skill pack sizing in ZIP and GitHub?
- How should the worker handle an invalid answer, a stale reply or a retry after an interrupted save?
- What measured reductions in input tokens, output tokens and agent turns would justify rollout, and what translation review would establish quality?
