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

### Stored pack defaults

**Increase stored pack sizes for Agent only.** Keep GitHub and ZIP defaults unchanged. Use the existing `standard` preset for new Agent ordinary packs. Preserve each pack’s category. Raise the skill pack size for Agent jobs at the call site. The [current presets](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/capacity.py#L16-L20) and [shared skill default](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/skill/workflow.py#L26-L27) give these starting points.

| Mode | Ordinary entries per stored pack | Skill effects per stored pack |
| --- | ---: | ---: |
| Agent | 25 → 50 | 8 → 12 |
| GitHub | 50 | 8 |
| ZIP | 80 | 8 |

The 50 ordinary packs in the sample span 46 character and category combinations. The largest combination has 44 entries. A 50-entry limit could eliminate all four extra splits by count. A limit of 60 would give no further count savings on this sample. Confirm actual splits with glossary limits and sibling rules.

Keep the existing 4,500 Japanese character and 60 term budgets for standard ordinary packs and 3,500 Japanese characters for stored skill packs. The worker can split a stored pack across turns to meet the smaller display budgets.

**Proposed tail handling for Agent.** Rebalance very small skill tails before binding when compatible. For example, 25 skills could form 12, 7 and 6 instead of 12, 12 and 1. Retain a short final pack when rebalancing would violate a limit.

Apply new defaults to fresh Agent preparation, including automatic and [manual preparation and repair](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/wizard.py#L482-L514). Preserve explicit configuration, command overrides and already issued jobs.

## Worker exchange

### How the agent reads a window

**Use compact JSON Lines for Agent input.** Each line is a separate JSON value. Mimi keeps full IDs and pack bindings internally. The agent sees a window token and numbered slots. A section sets defaults that expire at the next section.

In this example with two invented entries, a string tag identifies a header or context record. A numeric first element identifies a translation slot. An optional object can carry exceptions.

```jsonl
["batch","<token>","ordinary",2]
["section","Hiyori","HomeScreen","description"]
[1,"おはよう！\n元気？"]
[2,"またね！"]
```

The frozen job has 470 of 677 ordinary entries with actual line breaks and 157 with sibling context. Mimi’s [existing JSON codec](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/protocol.py#L135-L154) handles quotes, backslashes and line breaks. Also escape Unicode line separators. Treat every supplied string as data. JSON Lines adds three ASCII bytes per plain row over numbered text, or 180 bytes for 60 plain rows. Measure actual tokens with full context before rollout.

### What survives compaction

- **Ordinary text.** Preserve speaker guidance, table and field, newline policy where available, ordered tags, placeholders, repair hints and shared wording. Freeze verified sibling identities. Use a slot reference only for an exact match visible in the same window. Keep context text for ambiguous or absent siblings.
- **Linked entries.** The 677 ordinary entries cover 752 targets in the local snapshot. Of 57 entries with multiple occurrences, 18 span characters, including four for Hiyori. Keep one answer per representative. Mark shared wording in its verified section and check all linked constraints. Isolate conflicts for review.
- **Glossary.** Share identical records only when scope remains explicit. Retain required and forbidden terms, notes, matched forms and enforcement rules for each section.
- **Skill effects.** Keep owner and slot context, popup, name, description, prior hints and all action details. Preserve action order, dependencies, visibility, timing, area, radius, values and disputes. Reference popup text only when its exact action association is unambiguous. Keep the action text otherwise.

### Reply and worker loop

**Use a numbered JSON object for both ordinary and skill replies.** This illustrative reply translates both slots. A held slot would have a reason under `hold` in place of its translation.

```json
{"batch":"<token>","t":{"1":"Morning!\nHow are you?","2":"See you!"}}
```

Mimi must verify the token against the frozen assignment, slot order and pack bindings. Each slot must occur exactly once across translations and holds. Reject duplicate keys, unknown slots, omissions and overlap before any save. Restore full identities internally for validation and audit. Numbering prevents a missing line from shifting every later answer. A translation attached to the wrong valid number still needs a quality check.

**Cost of explicit slots.** Reconstructing the 17 Hiyori HomeScreen answers from saved results gives the following UTF-8 sizes. Each version uses the same translations and compact JSON. Both proposed versions include a sample 32-character token. These are byte counts for one reply. The original command transcript and actual token savings remain unverified.

| Reply shape | Bytes | Binding consequence |
| --- | ---: | --- |
| Current array with full entry IDs | 3,328 | The agent repeats every full ID. |
| Numbered map | 2,008 | Mimi can detect an omitted or duplicate slot and identify it for correction. |
| Array of strings in order | 1,932 | A missing answer and an extra answer can cancel out in the count and shift several translations. |

**Start once.** Set the working directory to the isolated job folder. Read the verified `README_WORKER.md` for translation and audit rules. Run `py -3.12 worker.py batch` once. For Hiyori’s first proposed window, the worker would show 48 entries across four sections. The 17 HomeScreen entries would share one field label.

**Repeat one command per submission.** Translate and self-check every slot, including holds for ambiguous items. Write the UTF-8 reply to `_out.json` in the job folder. Run `py -3.12 worker.py step _out.json`. Under the worker lock, validate the entire response, save bound checkpoints, then return a compact JSON Lines confirmation followed by the next window or terminal status. The agent needs no separate fetch, pretty-printer, full path or shell chain.

**Keep the reply editable.** Use the [bounded file reader](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/protocol.py#L713-L737) and protect job inputs, worker state and results. Put one numbered answer per line within the single JSON object to make corrections easy. The `_out.json` file is a draft the agent may edit until accepted. Keep the existing stdin behavior of legacy commands.

**Confirm progress.** Count a submission as accepted only on exit zero with a matching batch token and confirmed count equal to translations plus holds. Keep the reply until confirmation. Separate new saves from previously saved answers on replay. With no retries, a job of N windows takes N + 1 worker commands. File writes, setup, collection, tool calls and actual model turns need separate counts. The observed shell chain could already combine two worker commands in one tool call.

**Preserve the built-in audit.** Expand slots in frozen order. Run [checkpoint checks](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/protocol.py#L776-L835) with each original pack’s glossary, newline rules and skill metadata. Detect duplicate translations across distinct source texts within the window and across slices of each source pack. Preserve skill regex checks and report unavailable .NET verification explicitly. Keep authoritative verification at collection.

**Finish safely.** Preserve autonomous operation, no per-entry previews and final counts only. Continue past held slots. Stop at `Needs clarification` when holds remain. Allow automatic collection only for the intended run when every worker is ready with zero pending and zero held. Preserve the existing stop conditions for conflicts, blockers and session limits.

**Keep old jobs usable.** Keep `next`, `save`, `next-pack`, `save-pack` and `responses` compatible. Freeze the protocol version with new assignments. Without it, use the original commands and prompt. [Publication checks prompt bytes](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/agent_job.py#L29-L51). Keep the file, terminal handoff, clipboard, wizard and dashboard consistent with the job’s frozen version and pack types.

### Recovery rules

**Reject invalid replies before saving anything.** Suppose slot 47 of 60 loses a required placeholder. Return a nonzero exit, identify slot 47 and the missing placeholder, and keep the same token and mapping. The agent edits just that answer in `_out.json` and retries `step` once. Recheck all 60. The other 59 answers stay in the file and need no regeneration. Saving the 59 immediately would complicate whole-window checks and slot numbering.

**Hold one unresolved translation and continue.** After one targeted retry, the agent moves the failing slot from `t` to `hold` with a short, specific reason. Recheck the entire reply before saving. In the example, confirm 60 slots, count 59 translations and one hold, then return the next window. Stop if revalidation still fails. Never silently create a hold. Block automatic application until the hold is resolved.

**Stop on broader failures.** Never use holds to bypass invalid membership, a stale token, conflicting checkpoints, changed inputs, repeated translation collapse or a broken verifier. Return compact diagnostics without echoing the full window. A malformed draft can be fixed without advancing. A binding conflict requires a fresh state check.

### Proposed safeguards for retries and collection

**Bind the displayed window.** Store a protected record under the worker lock. Bind the token to the run, worker, assignment, rules, protocol, revision, ordered pack digests, bindings and exact slot identities. Verify the full values against [the frozen inputs](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/protocol.py). A short token is only a lookup key. Repeated `batch` calls must return the same pending window until valid progress changes it. A [reopened hold](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/agent_job.py#L144-L162) invalidates earlier tokens, even if the same IDs appear again.

**Recover interrupted writes.** The [worker writes checkpoints individually](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/protocol.py#L832-L846). Before the first write, durably record the validated mapping, previous state and digest of the canonical reply outside `results`. Mark completion only after verifying every expected checkpoint. Keep the last completed receipt through the next fetch. Protect that state against input substitution and concurrent writes.

| What happened | Response to retry |
| --- | --- |
| Process stopped after 20 of 60 writes | Recheck the original reply and all bindings. Verify the 20 saved records against it, then write the missing 40. Never renumber the remaining entries. |
| All 60 saved, confirmation lost | For the same last token and identical answers, report 60 confirmed, 60 already saved. Show the current next window or terminal status. |
| Changed draft after a write, stale reply, or unexpected records | Reject the conflict without overwriting results. Preserve evidence for recovery. Never trust the counts cache as a receipt. |

**Keep incomplete writes invisible to collection.** [Observation scans twice](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/agent_job.py#L63-L90), so a crash can leave the same incomplete set visible on both scans. Coordinate observation, reopening, legacy writes and collection with the worker lock and the durable record. Reject an unfinished save even after the lock is released. Avoid taking the same lock twice when reopening. Preserve explicit operator recovery for verified, completed windows.

## Safety findings to address

- **Grouping.** The [ordinary packet](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/manifest.py#L216-L242) lacks a unit ID. Freeze verified ownership for all linked occurrences. [Some global rows have character links](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/extract/relations.py#L148-L173). Use cross-character grouping only for confirmed neutral fields without conflicting links or guidance, or for dedicated skill effects.
- **Glossary coverage.** The [skill glossary matcher](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/skill/workflow.py#L70-L108) stops at 40 terms. Check all matches before enlarging a skill pack. A smaller window must retain all required terms, including those for [isolated v3 entries](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/workpack/v3_batching.py#L522-L532).
- **Reuse.** [Manual selection](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/manifest.py#L277-L336) uses the latest shared generation. Check that reused packs fit the destination mode’s limits.
- **Collection.** [Automatic collection](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/auto_flow.py#L473-L502) can close a partially recovered job. Distinguish normal completion of the intended run from deliberate recovery.

## Rollout criteria

### What the frozen job establishes

The assignment contains 710 saved English translations and zero holds. Reconstructing replies at the original 55 pack boundaries isolates the effect of changing the reply format. The numbered versions assume one 32-character token per pack. All versions use the same English.

| Reply format | Total UTF-8 bytes | Reduction from compact v1 |
| --- | ---: | ---: |
| v1 arrays with two-space indentation | 135,428 | Larger by 10.5% |
| v1 compact arrays | 122,593 | Baseline |
| v2 numbered maps, one answer per line | 70,705 | 42.3% |
| v2 compact numbered maps | 69,885 | 43.0% |

Neon’s 135,428-byte figure matches the indented reconstruction. Only the last draft survives in the job folder. The table measures reconstructed bytes, so the exact formatting of all 55 submissions remains unknown. Keeping one answer per line costs 820 bytes across the sample and makes a targeted edit easier.

The count limits alone allow as few as 15 ordinary windows and three skill windows in the projected three jobs. Actual context and byte limits may require more. Neon’s 19-window projection used a different display and scheduling policy. Neither projection establishes a model turn count.

### How to decide whether to release

**Require a 40% reduction in each metric and target 50%.** Compare total input tokens, total output tokens and actual agent turns independently over the same 710 entries. All three must pass. For example, reductions of 55%, 39% and 60% miss the output requirement. Investigate any miss before repeating the comparison with the same safeguards.

**Proposed measurement method.** Use full-job model usage for the release decision. Use the wire comparison to explain where the savings come from.

1. **Isolate wire costs.** Replay the same frozen sources, glossary, context and accepted answers with one named tokenizer and version. Compare compact v1 against v2 at identical pack boundaries, then enable windowing. Include headers, confirmations, escaping and any extra detail pages. Report pretty-printed v1 separately so whitespace cannot inflate the primary savings.
2. **Measure the full job.** Run matched v1 and v2 trials in isolated copies with the same model, settings, tools, eligible entries and starting state. Include every job launch, rule read, tool result, draft, retry, hold resolution and final handoff. Compare normal operation for each version over all 710 entries. Keep the historical 55-pack replay separate from a comparison of automatic scheduling defaults.
3. **Count model usage directly.** Sum reported input and output tokens across requests, show cached input separately, and count one model turn per model response, including tool requests. Report worker commands, tool calls and translation windows separately. Compare matched trial totals using `1 − v2 / v1`. An unavailable usage log leaves that metric unverified. Cumulative prefix bytes cannot establish billed tokens.
4. **Require equivalent work.** Reconcile every representative, linked target and skill group. Compare retries, holds, truncation and completion. Exclude no failed attempts. A held or skipped answer cannot count as a translation. Verify resolution before crediting savings for a completed job.

### Translation and safety review

**Use a blind review of 133 entries plus exceptions.** Include all 33 skill effects and 100 ordinary entries, ten per character. Show a bilingual reviewer the same Japanese and context with fresh v1 and v2 translations in randomized order. Hide the version labels until scoring is complete. Check the surrounding lines when judging voice and continuity.

The 677 ordinary entries cover 46 character and category combinations. Every combination has at least two entries. The 304 GuildHouse and 145 HomeScreen lines account for 449 of 470 multiline entries. All 14 equipment entries have sibling context, so even a small category matters.

Select two entries from each combination before looking at the English. That covers 92 ordinary entries. Add two more for each of the four characters with four categories. Use a recorded seed and include both long and short lines. Add any shared entries, entries on either side of a window boundary, holds, retries or flagged items outside the base sample. Count each additional entry once and report the additions separately. Sampling can still miss errors in unreviewed lines. If a new error appears, review the affected category in full.

Add separate cases for ordinary placeholders, tags and speaker guidance, which are absent from the frozen ordinary packets. Run automated checks across all 710 entries regardless of review selection.

Score meaning, voice, terminology, naturalness, line breaks, slot alignment, variables, effect conditions and disputed metadata. Record disagreements and resolve them before rollout. Require zero critical mistakes and no increase in major or minor errors per reviewed entry within either content type. A correct slot number alone cannot establish that the English belongs with that Japanese line.

**Safety gates apply at every performance target.** Require correct binding for every saved answer, no acceptance of stale or conflicting replies, no lost context, no unverified promotion and no automatic application of incomplete jobs. Exercise interrupted writes, lost confirmations, reopened holds, live source changes and deliberate audit failures independently of translation review.

## Proposed implementation order

Build the worker against the existing small packs first. That lets us measure the cost of the wire change alone and prove that a crash cannot misassign an answer. Enlarge stored packs and automatic jobs only after that path works. Keep all three changes in the same release.

Each step below describes future work and the evidence needed to accept it. Keep v2 opt-in for new Agent jobs until the release checks pass. The verification work belongs in an authorized testing phase. Unrun checks remain unverified.

### 1. Establish a reproducible baseline

Start from an isolated checkout of `4c94e4b`. Keep the pending production edits separate, especially changes to newlines, skill filtering, packet fields and validation. Use read-only originals and disposable copies of the job, workspace, skill state and translation tree. Redirect all output, including reports and exports, to the copies.

**Verify** that the frozen replay accounts for 55 packs, 677 ordinary representatives, 752 ordinary targets in the matching snapshot, 33 skill groups and 710 saved answers. Record identities, model settings, usage capture and the blind sample seed. For fresh trials restore equivalent eligible input states. The already verified skill groups would otherwise disappear from both runs.

### 2. Freeze the v2 contract and context

Extend [manifest preparation and freeze](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/manifest.py#L387-L469) for Agent jobs. Bind the worker protocol, limits, verified ownership, sibling references and skill content to the assignment. Keep the worker protocol independent of glossary versions. Ship a self-contained helper since Mimi copies `protocol.py` into each job. Preserve the old path when the version is absent. Reject unsupported versions.

**Verify** that an isolated job runs without the source checkout. Compare frozen v1 publication, prompts and responses with their originals. Change a rule, packet, assignment or helper and require rejection before import. Check same-name characters, multi-owner groups, ambiguous siblings and conflicting linked guidance.

### 3. Render deterministic windows without saving

Build `batch` from verified pending entries in assignment order. Extend a compatible window while the final JSON Lines output fits. Reserve room for the largest confirmation, including replay counts. Render complete sections with scoped context. For an oversized singleton, bind numbered detail pages to the same token and require all pages to be served before submission.

**Verify** by replaying the 17-line HomeScreen pack and then all six Hiyori packs. Account for each slot exactly once and compare the expanded context with its source. Record why each window ends. Exercise both sides of every count, character and byte limit, including escaping, multiline text, large glossaries and skill actions. Repeated reads must preserve the mapping. No read may create a translation checkpoint.

### 4. Make submission and crash recovery one change

Add `step` to [the standalone command parser](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/protocol.py#L925-L946). Validate the complete draft and self-audit before recording intent. Under one worker lock, write the durable receipt, save and verify checkpoints, finalize the receipt and return the next window. Coordinate observation, legacy saves and reopening with the same state in `protocol.py` and `agent_job.py`. An unfinished write must block collection.

**Verify** the [recovery cases](#proposed-safeguards-for-retries-and-collection) with interruptions before the first write, mid-window, after the last write and after finalization. Race a second submission, observation and reopening. Require exact replay or a clear refusal. A changed draft after a partial write must never replace a saved answer.

Reject duplicate JSON keys, noncanonical slots such as `01`, missing or extra slots, overlapping holds, unsafe files and cross-job tokens with zero new checkpoints. Exercise slot 47’s retry and hold, placeholder loss, altered tags, forbidden terms, translation collapse across slices and skill verification failures. Compare reconstructed per-pack replies with v1 using identical answers.

### 5. Guard collection and connect every handoff

Pass the expected run ID from the v2 handoff through `cli.py` to `auto_collect_apply`. Under the operations lock, check the active run and all workers before importing. Require complete deliveries for automatic v2 collection. Keep the run protected through export so another dispatch cannot take its place. Extend [collector preflight](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/collector.py#L136-L201) to compare live skill eligibility and content hashes with the frozen binding for both complete and recovered work. Retain ordinary target checks, global skill collision checks and authoritative .NET verification.

Gate [export as well as collection](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/auto_flow.py#L473-L541). Reconcile existing receipts on restart. If one store committed before another failed, preserve the evidence and block export until reconciled. Keep [deliberate partial recovery](./2026-12-21_MIMI_Unified_Click_And_Apply_Implementation_Plan.md) separate. Retire a partially imported dispatch before preparing its remainder against fresh bindings.

**Verify** a ready worker alongside an unfinished peer, an outstanding hold, a changed active run, changed linked text, the same skill ID with new content, a missing verifier and a failed import. None may trigger automatic export or report success. A clean run must produce matching receipts, expected output and a usable Undo ID in the isolated tree.

Check ordinary, mixed and skill-only prompts across publication, clipboard, dashboard, wizard and launcher. Run from a Windows job path containing spaces. Confirm autonomous translation, relative commands, one final application for the whole run and counts only. Recheck legacy commands and old prompt bytes.

### 6. Increase Agent pack sizes

Update the Agent defaults in `config.py` and `config/default_config.json`. Use the existing standard split in `capacity.py`. Pass the skill limit from Agent callers to `build_skill_workpacks`. Check glossary coverage before binding, rebalance compatible tails and validate cross-mode reuse in manual preparation and repair.

**Verify** the [mode matrix](#stored-pack-defaults) for fresh, reused and explicitly configured packs. Exercise 49/50/51 ordinary entries, 11/12/13 and 25 skills, more than 40 skill terms, sibling bundles and Japanese text limits. Compare representative and linked target sets before and after regrouping. Pack IDs may change on regeneration. Issued jobs must stay intact.

### 7. Select automatic jobs by eligible work

Apply the ordinary budget to prepared representatives in `splitter.py` after exclusions and deduplication, respecting sibling bundles in both glossary paths. In `auto_flow.py`, replace both the [early limit and later pack quota](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4c94e4be6dedd84dc7d1cbe3fa22119130181c57/src/mimi/ops/auto_flow.py#L256-L410). Select distinct eligible effects before chunking. Preserve explicit filters and pack ceilings. Use `agent_capacity` to fit the selected work into the intended assignment.

**Verify** 249/250/251 and 299/300/301 ordinary entries, a character too large for one job, shared targets, 24/25 mixed effects and 36/37 skill-only effects. Check deferred work across restarts and changed eligibility. If an indivisible bundle exceeds a hard limit, report it for repair. No eligible item may vanish, repeat or wait indefinitely. Compare actual jobs with the three-job projection and explain differences. Separate storage, scheduling and worker savings.

### 8. Qualify the release and rehearse rollback

Reconcile any separately landed production edits on the intended release revision. Repeat affected checks there, including newline handling, skill eligibility and binding. Run the [rollout comparison](#rollout-criteria) and record the revision, trial totals, review results, exceptions and every failed or unverified check. Keep raw translations and private job data out of public reports.

**Enable v2 by default** for new Agent jobs only when all safety and quality checks pass and each measured reduction reaches 40%. Report the gap to 50% for each metric. Missing usage data, incomplete work or unresolved review findings block rollout.

**Rehearse rollback** by switching new dispatches back to v1 commands, pack sizes and scheduling together. Keep the v2 reader and recovery logic for issued jobs. Resume only verified work, preserve holds and receipts, and stop automatic application on any integrity failure. Confirm that a new v1 job and an existing v2 job each resume with their own frozen rules in separate trial workspaces. Use the existing Undo flow to reverse an applied export. Switching defaults alone leaves exported files in place.
