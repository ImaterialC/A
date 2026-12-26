# Mimi Master Overhaul — Approved implementation planning baseline v3

Mimi should send only unresolved language to translators and publish every valid translation even when a few entries fail. Boss text is the largest measured part of the remaining queue. Two enemy comment fields account for **61% of the projected ordinary source characters** after existing deferrals.

**Approval.** The owner approved [Draft v3](https://github.com/ImaterialC/A/blob/d36dd8f6d654286a04369ee2f3e06f775899d162/Mimi/Plans/2026-12-26_MIMI_Overhaul_Implementation_Plan_Draft_v1.md) as the planning baseline only. Implementation requires a separate request. The reviews and verification gates below remain outstanding.

**Owner decisions.** In a valid submission, `worker.py step` saves good entries, isolates defects and continues. A mixed-success export omits isolated keys even if they were published before. `mimi retry-isolated` targets the unresolved cases.

## In scope

| Wishlist Rev 3 | Outcome |
|---|---|
| #1 | Five scoped classes with a shared proof of safe English, keys, tags and runtime behavior. Finite inputs produce literals. |
| #2 | Versioned `config/mimi_lexicon.json` for mechanics. Universal Glossary v4 owns identities and story terms. |
| #3 | Reuse boss lore and mechanics at build time. Export only complete literal pairs to `0_MasterDB/Enemies.txt`. |
| #4 | Read-only `mimi mine-patterns` measures whole strings and parts across the database and ranks incremental opportunities. |
| #5 | Back up and repair, isolate unresolved entries during collect and export, then retry only what still needs work. |
| #7 | Shorten the worker wire and instructions, intercept echoed protocol data and add a local finish command. |
| #8 | Opt in to the shipped Kyouka updater before sync. Preserve active jobs and offline use. |
| #9 | Remove the seven tracked archives from future trees while preserving local assets and optional Global imports. |

[Wishlist Rev 3](https://github.com/ImaterialC/A/blob/261b858340e263dc167b228b4f6d654984dce101/Mimi/Plans/2026-12-26_MIMI_Token_Efficiency_And_Deterministic_Decomposition_Wishlist.md) sets the requirements. [Draft v2](https://github.com/ImaterialC/A/blob/145190b82f5eb327761e50ea83738c44d4de3fe1/Mimi/Plans/2026-12-26_MIMI_Overhaul_Implementation_Plan_Draft_v1.md) records the earlier sequence. [Mimi at eec252f5](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/eec252f588ad02737d70c255b06fa0f9f843000b/src/mimi) is the baseline for all Mimi source paths below.

PR #34 already added rescue, host wire detection, shared literal skips and Shadow chain rules. PR #35 closed #6, including scoped finalize protection, deep cache bypass, strict decoding, durable archive writes and schema fingerprinting. Keep those regressions covered. No reopening #6, automatic production dispatch, edits to upstream data or Git history rewrite are included.

## Planned sequence and release gates

Use these slices as review boundaries. Assign PR numbers when branches exist. Run the high and critical planning reviews below before coding the affected slices.

| Slice | Deliverable and dependency | Evidence to advance |
|---|---|---|
| 1. Measure | Build the read-only #4 inventory and replay the current splitter and wire first. Develop #8 and #9 independently against disposable inputs. | Reconcile physical, routed, pending and dispatched counts. Explain every difference from this snapshot. |
| 2. Contain defects | Define #5 outcomes, receipt version, isolation ledger and export policy before changing worker success. Add #7 echo prevention and compact presentation against that contract. | Replay old jobs unchanged. Prove a mixed window survives collection, export, failure and retry without duplicate work. |
| 3. Prove generation | Share the #1 validation envelope and #2 atom reader. Port existing rules without expanding coverage, then add one measured family at a time. Feed the same recognizers back into #4. | Diff every changed key, prove zero unexplained regressions, evaluate misses and negative scope. |
| 4. Reduce boss traffic | Shadow-run #3 on frozen parents, then enable exact reuse. Admit typed slots only after a separate review. Requires slices 2 and 3. | Full parents alone reach export. Show net byte and turn savings after all overhead and verify Rev 4. |
| 5. Tune and release | Replay #7 window sizes on the resulting mix, finish cross-lane recovery and compare against slice 1. | Demonstrate less residual work, no lost unrelated valid keys, successful rollback and independently reviewed gates before a paid run. |

Putting recovery last, as in v2, leaves new generators exposed to global export failure. Putting all five classes into a new framework first delays the highest-value experiment. Keep existing functions and add a shared contract around them. The miner can start with raw counts and a small mask vocabulary before the lexicon is complete.

## What the live inputs show

Read-only inspection used SQLite URI `mode=ro&immutable=1` with no live WAL observed. For repeat measurements, require quiescent inputs or a consistent read snapshot, include WAL content when present, and compare file identity before and after. Never use an immutable view to ignore a live WAL.

| Input | Observed identity and boundary |
|---|---|
| Kyouka `master_cdb_derived.db` | 19,812,352 bytes, SHA-256 `de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d`, 380 non-internal tables, 249,634 physical rows. |
| `data/mimi.db` | 380,547,072 bytes, SHA-256 `7f8e215784dac732bc01cd951f1a8482ad996dcc447b74dbbca0268956b083f4`. Snapshot 1 has the same source digest. Kyouka sidecar version 10071920 and snapshot label 10071910 differ. Report both. A version change alone cannot establish a text delta. |
| Extraction | Schema SHA-256 `284374ede0b5cf7047d701ae5db91ee3683a952cf26bcb016169a21b6a5d93b3` matches the snapshot. 345 configured tables, 342 represented by active entries. 200,796 active field rows, 74,569 distinct decoded strings. |
| Glossary | Snapshot tree `fb229410cb1abf4204fc140ec8a8bd5037cc03d1a5e7269388d736f63238e143`. No tracked glossary differences between recorded TL revision `1ecc8397` and local `093d66d4`. Recompute the tree and resolved units at execution. |
| Workspace | 162,938 REVIEWED, 1,248 DRAFT. The managed file registry records 411 files and 67,175 entries at REVIEWED, including 2,204 in Enemies. These are recorded counts, independent of physical deployment. |

### Count the queue once

Use `db/store.py:compute_ordinary_mimi_delta` for the dashboard, then trace `ops/auto_flow.py:auto_start` through `workpack/splitter.py` for dispatch. The following projection uses all categories, no wave cap, default skill exclusions, current source hashes and empty configured pattern rules. It creates no jobs. Skill effect groups have a separate state and denominator.

| Ordinary stage | Rows or representatives | Decoded source characters |
|---|---:|---:|
| Missing or draft | 37,858 | — |
| Subtract 11,041 skill action regex and 2,458 disabled skill action literals | 24,359 | — |
| Literal-only rescue census | 24,357 rows, 6,664 keys | — |
| Include two pending template rows, remove five literal rows covered by reviewed siblings | 24,354 rows | — |
| First representative per splitter key | 6,663 | 315,601 |
| Already deferred by a selected direct base | 2,138 | 40,403 |
| Projected first ordinary pass | **4,525** | **275,198** |

The last row contains 791,977 UTF-8 source bytes before aliases, headers, examples or instructions. To reproduce, order by category, primary unit, group key, field order and entry ID. Apply preserved-field, status, protection, reservation, rule coverage and reviewed-key skips before grouping. Keep linked bindings. Run `_defer_derivatives` against the selected bases only. Repeat for capped waves because a missing base changes the result.

| Representative category | Before deferral | After deferral | Characters after |
|---|---:|---:|---:|
| Enemies | 1,328 | 1,328 | 177,622 |
| Minigames | 2,199 | 1,107 | 25,513 |
| Events | 688 | 33 | 564 |
| Equipment | 227 | 115 | 4,257 |
| Missions | 10 | 10 | 298 |
| Caravan | 10 | 10 | 356 |
| Items | 6 | 3 | 60 |
| Abyss | 2 | 2 | 59 |
| Talent | 0 | 0 | 0 |

Selected categories use the first representative. Linked targets can belong elsewhere, including Dimension. Inspect `tdf_battle_effect.description` under Abyss. The two comment fields contribute 358 + 135 representatives and 167,940 characters after excluding the mixed key.

**Avoid double-counting.** Twelve pending `bsm_parts.name` values support 1,092 bonus strings at 91 each. Existing code already defers those, 488 Hatsune missions, 143 Shiori missions and 220 emblems in this projection. Verify delivery after the bases resolve. Count blocked or ambiguous bases separately. All 320 mastery slot names already have deterministic coverage. Source frequency alone would give the wrong priorities.


## Slice 1 · Whole database mining (#4)

Build `mimi mine-patterns` in `cli.py` over a read-only inventory, a pure scanner and a replay adapter. Reuse extraction metadata and splitter ordering. Keep `ops/rescue.py`'s pending literal census as a comparison. Its 2,479 keys in skeletons occurring at least five times include work already deferred.

1. List all 380 physical tables with row counts, schema and disposition. Reconcile 490 configured fields across 342 active tables, three configured support tables without fields and 35 outside extraction. Profile other text columns separately. Unknown schema, missing fields, undecodable cells, preserved fields and raw-only candidates get explicit counts. Only configured translation fields enter savings estimates.
2. Scan all source strings and pending representatives separately. Retain row identity, raw JP, exact offsets and linked key owners. Shield tags, escapes and runtime slots first. Scan whole strings, LF lines, heading spans, bullet bodies, sentences and suffixes. Never split blindly on `・`. Keep a reversible view for width and spacing aliases.
3. Match longest unambiguous spans from v4, verified bases and the lexicon. Mask `{UNIT} {BOSS} {GUILD} {ITEM} {EQUIP} {AREA} {ROLE} {STAT} {ELEM} {N}`. Preserve types and repeated slot identities. Record collisions and unknowns. Classify by the outer grammar with child classes as dependencies. Report weak guesses separately.
4. Produce stable JSON and Markdown with input and policy hashes, family, fields, positive and near-miss examples, misses by reason, affected keys, support, observed variants and proposed class. Sort by marginal avoided turns, then characters, then stable ID. No automatic rule installation, workspace writes or AI.
5. Replay a pinned selection twice through the same materialization, shared skips, deferral, pack caps, lane ordering, glossary, wire encoding and recovery rules. Change one candidate at a time, then replay the combined set. Count a source offset once per affected representative. Subtract unique replacement tasks, context and fallback. Report signed differences in JP characters, serialized bytes, batches and worker turns, including negative results. Keep retries and subsequent waves explicit. State assumptions about base success. Mark estimates unavailable where there is no renderer or replay. A batch count cannot predict paid tokens.

**Challenge the ranking.** Run one complete inventory and one independent reconciliation of keys and windows. Shuffle input rows and require byte-stable logical results. Test capped vs uncapped, selected vs missing bases and same JP under multiple owners. A frequent numeric fragment inside a boss earns no extra credit after that parent has been removed.

## Slice 2 · Preserve successful work (#5)

### Evidence and failure boundary

An offline comparison with `data/mimi.db.pre_rescue_20261226T002636Z.bak` (SHA-256 `76a71ac1d06af481c2b5c9f7231b6d83817ac6b139b310fa0283a6494f69856f`) found six echoed `["tok",…]` answers in one pack. Their fan-outs were 14, 15, 15, 91, 245 and 260. Of 640 affected rows, 192 were REVIEWED and 448 DRAFT. Today 549 are REVIEWED via shared-key sync and 91 have no translation row. A FLAGGED-only retry would miss those 91. Use this as a disposable replay fixture. Missing translations alone do not prove isolation.

A screen of active, current-source REVIEWED/APPROVED rows grouped by mode and stored collapsed literal key (raw JP otherwise) found 37 groups with more than one trimmed English value, covering 432 rows before rescue, zero now. Reproduce final conflicts through ownership and codec checks. This SQL screen cannot establish export safety. The current 40,616 workpack items have 101,646 target links, with up to 2,211 per item.

| Failure | Smallest safe response |
|---|---|
| Unsupported grammar, incomplete atom or ambiguous base before generation | Keep the original whole request eligible. Log a miss and never suppress it on syntax alone. |
| Bad English, echoed wire data, failed render, one invalid regex or unresolved key conflict | Isolate the item and its dependent targets, parent or effective collision group. Continue independent work. |
| Missing, duplicate or foreign answer ID, malformed envelope, stale batch binding | Reject this submission before any disposition. Keep the batch pending. Existing correction path can return 5. |
| Corrupt DB, missing required snapshot, lock or backup failure, broken manifest, unsafe path, untrusted receipt, failed I/O | Stop the affected operation. Preserve the last durable state. Never report an empty success or bypass integrity checks. |

### Stage 1 · Repair without spending worker turns

At auto-start before new selection, and at collect/export before publishing changed candidates, compute a scoped plan. Share pure checks with `ops/rescue.py`. Do not run the current bulk rescue command automatically or close an active dispatch as a side effect. Dry-run reports the plan without writes.

Under the workspace writer lock, verify input hashes and revisions again. Before a mutating repair run, make a consistent SQLite backup, close and verify it, record its digest and run ID, then transact the changes and their undo data. Reuse that backup only within the same guarded mutation boundary. Budget for the 380 MB workspace. Roll back on storage failure.

Detect wire echoes before and after normalization. Permit only reversible, validator-safe mechanical corrections. A wire echo has no usable translation. Resolve conflicts from current validated evidence in descending order of protected human/APPROVED, reserved v4, Global, verified deterministic and documented table authority. Disagreeing peers at the winning rank, incompatible owners and uncertain provenance require isolation. Never vote by frequency, select an arbitrary ID or edit protected rows. Audit candidate sources, old and new hashes, rule version and reason.

### Stage 2 · Commit good entries, isolate defects, continue

**Settled worker behavior.** `ops/protocol.py:_step_agent` currently rejects the window on item errors. For a well-bound submission, validate every slot first. Save only valid answers in results. Persist each defect separately with the exact prior attempt and a stable reason. Return exit 0, counts and the next batch or completion, including when every answer was isolated. An explicit `@hold` stays held and blocks normal completion until resolved.

- Version assignment, receipt, checkpoint and host reader together. Honor existing jobs with their original protocol. Bind dispatch, lane, worker, frozen pack and input hashes, batch ID, alias map and submitted payload digest. Use one durable commit record per window. Stage results and dispositions before advancing the pending cursor. Recover interrupted writes from that record. An identical replay returns the recorded outcome. A changed replay cannot modify it.
- Require the exact frozen membership to equal the disjoint union of saved, isolated, held and independently verified concurrent resolutions. Show each count and remaining work separately. Acknowledging a disposition never inflates translated counts. Reject incomplete receipts. Keep worker-local records outside the trusted DB until the host validates them.
- Update `ops/agent_job.py` observation, `health.py`, dashboards, `collector.py` inventory and review, `workpack/importer.py` and the skill receipt/journal path together. Expand linked targets explicitly. Recheck source, scope, protection and current resolutions per target under lock. A bad binding stops collection. A bad translation affects only its dependencies. Keep skill target IDs and ordinary entries distinct. Persist DB changes and ledger together, reconcile external journals after a crash and mark collected only after durable accounting.
- Make the isolation ledger authoritative. Include stable target type/ID, source and effective key hashes, parent or rule dependencies, scope, provenance, reason, prior attempt, retry count, timestamps and state. Use FLAGGED only on eligible mutable rows. Retain history across retries. Exclude open cases from ordinary auto-selection even if FLAGGED or absent. Promote to resolved only after validated replacement or verified independent resolution.
- Change `xuat/ownership.py` conflict handling and `xuat/exporter.py` aggregate validation to partition candidates before publication. Recompute coverage after removing invalid rules, so a rejected regex cannot hide valid literals. Resolve final key collisions across files after expansion. Publish a complete staged managed tree with checked manifest, diff, recoverable swap and rollback. Recheck the dispatch generation when `auto_flow.py` releases the pointer before export. Save a pending export receipt so publication can resume without another import or paid job.
- Report `Exported X | Auto-repaired Y | Isolated/Skipped Z` with separate target, unique-key, held and file counts. Distinguish clean empty, partial success, all isolated and fatal outcomes in CLI, JSON and launcher. With all candidates isolated, propose a warning, zero new writes to the output tree and no orphan pruning. Flag the prior tree as unchanged and potentially stale. Never claim it represents the new snapshot.

### Mixed-success export and recovery

**Owner decision.** Omit the isolated effective key from the new export even when a previously published translation exists. Record the prior file, key, reason and removal in the export diff. Keep the case open for `mimi retry-isolated`. Preserve all unrelated valid keys.

Apply this rule to the full managed rebuild. An all-isolated worker window can still feed a mixed export if other valid keys exist. Evaluate the output after resolving shared ownership and expanding templates. Check the staged files and effective map for accidental reintroduction from a sibling, prior manifest or cached translation.

| Case | Required result |
|---|---|
| One of two keys fails | Publish the valid key. Omit the isolated key, including its previous English. Count one removal if it was published. |
| The only key in one file fails, other files have valid keys | Remove the now-empty file from the new managed manifest and retire its verified prior copy under the usual safeguards. Report the file and key separately. |
| A local edit, stricter status threshold or ownership guard prevents retirement | Preserve the protected file. Surface a blocked publication and leave a recoverable receipt. Never claim the old key was removed. |
| Retry succeeds | Restore only the validated replacement in the next export. Verify one effective key and no duplicate work on replay. |

Two of the 411 managed files each contain a single entry. Exercise both file shapes against `xuat/exporter.py:compute_managed_orphans` and the effective map. The proposed no-write policy above applies only when the entire export has zero valid candidates because of isolation.

### Stage 3 · Retry only what is still open

Add `mimi retry-isolated` and a launcher shortcut. Resolve open ledger cases against a fresh locked snapshot. Skip verified resolutions and in-flight reservations. Route protected conflicts, unavailable rule tooling and changed sources to explicit review or fresh selection. Attempt safe repairs first. Pack only remaining eligible targets with reason, escaped prior attempt as untrusted data and minimum context. Deduplicate compatible linked requests. For a failed boss child reuse valid siblings and rebuild only affected parents.

Reserve atomically, reuse normal receipt validation, keep repeated failures visible and never trigger an automatic retry loop. Print the command after partial success. An empty eligible set returns 0 with counts and creates no job. Replaying the six-answer fixture must spare all 549 resolved targets and consider at most 91 remaining, subject to current eligibility.

## Slice 2 · Worker wire (#7)

Use one serializer for admission, output and accounting in the standalone copy of `protocol.py`. Emit `["rule",…]` on explicit `batch` and recovery only. A normal `step` emits none. Budget enough space to replay the same frozen window with the rule. The current line costs 564 ordinary or 655 skill bytes with UTF-8 and LF. Repeated savings apply only to steps that formerly emitted that line.

Replace long section headers with allowlisted `["sec","quiz_choice"]` style labels and errors with local `#3` aliases. Retain full IDs in host diagnostics. Mirror host echo detection before writes, including token, section, rule, glossary and batch forms, wrapped or normalized. Narrow the validator's bracket exception without rejecting legitimate tags or English brackets. Test parity against the installed host and a copied worker with no Mimi imports.

Shorten `PROMPT.txt` and `AGENTS.md` around `py -3.12 worker.py finish`. Resolve trusted assignment metadata locally. Release the worker lock before invoking the bound host's `auto-collect-apply` with exact dispatch, `--worker bNN --lane agent` and deep checks. Never infer the latest job or silently allow partial finalize.

Keep 7,500 wire bytes, ordinary 60 entries / 3,500 JP characters, skill 14 / 2,500, 60 glossary entries and four speakers as controls. In slice 5 vary one cap at a time. Compare actual serialized windows, oversized singles, recovery, turn count, cumulative history bytes and defect rate. Increase limits only where savings survive replay without truncation, context loss or more errors.

## Slice 3 · Five classes and a shared safety contract (#1, #2)

Extend `workpack/deterministic_rules.py:match_literal`, `materialize.py:MaterializationContext` and the existing splitter. Each recognizer declares fields, scope, dependencies, rule version and an all-or-nothing renderer. Return a verified candidate, an explained miss or an isolated defect. No empty string sentinel. Classes describe how to render. They do not establish ownership or precedence.

| Class | Boundary and first implementation | Adversarial cases |
|---|---|---|
| 1 · Numbers | Fixed wording with typed numbers only. Render finite missions, levels, stages, floors, dates, scores and percentages as exact literals. Use explicit count forms and locale-aware units. | Check 0, 1, 2, 11, fullwidth digits, leading zero IDs, decimals, mixed `億`/`万` and percent units. Never pluralize by a final blind substitution. |
| 2 · Entities | Resolve an exact base through v4 or an already validated MasterDB value before adding an affix. Cover Shadow names, Memory and Pure Shards, Growspheres, rings, equipment fragments and blueprints, area stages, emblems and bond titles. A stage with a named area depends on Class 2. | Reject competing aliases, cycles, stale bases, preserved fields, duplicate numbering and unintended substrings. Check all owners, including raw and newline-stripped siblings. Require a route back to whole translation if a deferred base fails. |
| 3 · Atoms | Parse role + stat + modifier + level and other declared productions for Talent, Mastery, relics, element upgrades and Select Signs. Compose valid combinations from typed atoms. | Hold out valid combinations absent from the table. Reject illegal order, incompatible modifiers, unknown atoms and trailing text. Never submit a partly generated sentence. |
| 4 · Chains | Keep `_shadow_effect` as the starting point for `tdf_battle_effect.description`. Parse bounded sequences of one to six named units per clause and the add, 6★ and Unique Equipment actions. Resolve the longest known name before consuming `、` or `と`. Preserve clause order across `。` and structural LF. | The current split drops empty names and removes every LF. Test internal `と`, repeated separators, seven names, empty sentences, mixed actions, numbered equipment, an unknown final unit and missing subjects. Reject the entire chain on ambiguity. |
| 5 · Structures | Admit a complete, eligible boss parent before fragments from Classes 1–4. Use the other classes inside it. | Keep mixed keys, playable descriptions and unsupported layouts on existing routes. One invalid fragment prevents its parent from being emitted. |

### Invest where a new rule changes work

The matcher recognizes 35,344 active rows using `match_literal(table + "." + field, decoded_jp.strip())`, as in `_finite_candidates`. Omitting `strip()` yielded 35,320. Match on that view and retain the original key for output.

| Existing rule dependency, in classification order | Closest class | Active matches | Missing translation row |
|---|---|---:|---:|
| Nonempty `Literal.units` | 4 · Chains | 82 | 0 |
| Rule source `role` | 3 · Atoms | 1,048 | 0 |
| Nonempty `Literal.base` | 2 · Entity or base lookup | 19,889 | 2,533 |
| Remaining self-contained templates, including fixed forms | 1 · Numeric or fixed | 14,325 | 0 |

This breakdown covers existing recognizers only. Class 5 uses a separate parent census below. All missing matches depend on a lookup.

Across the 35,344 matches, recorded sources split into 17,745 Mimi deterministic, 14,542 Global, 524 worker and 2,533 missing. Only 14 grammar hits remain among the 4,525 projected representatives, all `プロピーナ岬 62-N` stages. The reviewed area is `62. Propeena Cape`. Trace base lookup and prior materialization before adding any grammar. Count match, lookup success, validation, effective ownership and net dispatch reduction separately.

All 17 fields in `_SHADOW_NAME_FIELDS` exist. Eight contain 5,879 matching rows with 371 distinct stripped JP values. All 5,879 are already REVIEWED from `glossary_v4_shadow_deterministic`. Protect that 100% result. Audit all Phase 1–4 name fields and newly discovered fields on each snapshot. Require a reason for every exception. Keep four separately scoped Shadow comments distinct. Use `エリスのシャドウ` in two music fields and eleven other Global Shadow forms as negative controls for automatic expansion.

### Lexicon ownership

Load `config/mimi_lexicon.json` once through `config.py` with the standard library. Require a schema version, content revision, stable atom ID, type, canonical JP, explicit aliases, permitted contexts and English forms. Make `物理攻撃力` render as `P.ATK` in compact skill text and `Physical Attack` in prose. Include combat and resource stats, action and magnitude modifiers, eight roles, five elements, difficulties, MODE, system nouns, structural headings and skill numbering. Keep inflection and sentence grammar in Python.

Validate duplicate JSON keys, normalized collisions, incomplete forms, overlapping scopes and unrecognized IDs at load. Normalize only declared lookup views for width, digits and spaces. Keep the original JP key byte-for-byte. Reuse v4 terms 4007, 4008, 4011, 4012 and 4014 by reference where applicable. Preserve v4 exclusions including Pure variants. Block competing character, guild, story and reserved aliases even when normalized. Never copy the whole glossary or lexicon into prompts.

Bind lexicon, v4 tree, resolved entities, rule set and source digests to generation and dispatch. A changed dependency invalidates affected machine outputs and cached coverage. Refresh only unchanged, demonstrably generated rows. Protect later human edits. Retain last verified outputs for rollback. A broken lexicon disables the affected generation path with a visible diagnostic and zero false coverage.

### Zero-leak proof before any suppression or export

1. **Prove ownership.** Evaluate each positive against every linked owner, including alternate lookup forms and collapsed keys. There are 4,277 stored literal key groups crossing field boundaries. Use the same scope for splitter skip, generation and export. Test every other field as a negative and inject matching JP into forbidden scopes. Require zero out-of-scope acceptance.
2. **Prove structure.** Validate the original token inventory in `workpack/validator.py`. Preserve required Unity/NGUI nesting, attributes, escapes, numeric meanings, slots and glossary bindings. Reject empty English, stray JP kana/kanji, worker syntax and unbound `$1`, `{0}`, `@` or `[[1]]`. Distinguish required source slots in intermediate templates from residue in rendered output. Check expansion multiplicity and order against each grammar.
3. **Prove delivery.** Encode and decode every final pair through the actual XUAT codec and compare keys and values exactly, including LF, equal signs and backslashes. Replay literal, alias and active rule precedence in the target corpus. Reject collisions before deduplication. Require 100% round-trips and zero unexplained losses or leaks. A static scan cannot establish semantic correctness, so also review representative translations and all changed protected-key decisions.
4. **Keep runtime regex exceptional.** Permit `r:` through `xuat/patterns.py` only for truly dynamic runtime substitutions with no finite key set. Require anchored bounded captures, escaped fixed text, explicit replacement mapping, .NET compile, execution timeout, positives, near misses, long hostile inputs and cross-file collision tests. Runtime lacks table context. Reject any pattern whose scope cannot be established from the actual text. No new `sr:` recursion. Disable a failed rule and restore ordinary coverage before dispatch.

## Slice 4 · Boss structural decomposition (#3)

### Reconcile the denominator

There are 2,447 active comments, all with Enemies hints. Default untranslated-only selection yields 474 comment representatives after removing a mixed key. Auto-selection adds 19 DRAFT keys for **493**. In `子フォギールナの塔`, `enemy_parameter|610030341` sorts before `unit_enemy_data|211700`. Identical category does not make the group a description.

All 55 enemy-only skill descriptions carry SHARED scope and Skills category. One shares its wording with six non-enemy rows. Reuse `xuat/boss_desc.py:is_boss_description_group` in ownership, replacing the truthiness check with strict JSON `true`. Admit only groups made entirely of `unit_enemy_data.comment`, `enemy_comment_override.comment` and confirmed enemy-only `skill_data.description` where no owner strips RHS newlines. Preserve normal shared or playable routing for the rest.

### What actually repeats

An exploratory scan of the 493 automatic comment representatives (167,940 characters, 483,161 UTF-8 bytes) found 485 plausible layouts. The counts below measure exact bodies before semantic review.

| Span | Occurrences | Distinct | JP characters before → after |
|---|---:|---:|---:|
| Bullet bodies | 3,932 | 1,251 | 120,444 → 51,772 |
| Lore / preambles | 485 | 274 | 27,109 → 15,067 |
| Headings | 1,051 | 40 | Review as structural vocabulary |

Exact lore and bullet reuse alone has a ceiling of **80,714 characters / 237,982 bytes**. Sending 1,525 fragments in place of 485 whole parents could increase turns. Adding heading context produces 1,493 distinct bullet keys. There are 130 body types across multiple headings and a single body spans 127 parents. Start with compatible context and exact reuse. Measure each subsequent relaxation. Cache once, validate at every parent.

### Lossless parse, limited reuse, full literal export

1. Freeze the whole source, owner set, binding hashes and an ordered list of raw spans with offsets. Recognize role tags, MODE lines, Shadow introductions, lore, blank separators, standalone headings, bullets and indented continuation lines. Parse on original indentation before trimming. Require a byte-exact join of the source spans.
2. A column-zero `・` starts a bullet. Keep interior occurrences (170 bodies) intact. Recognize a whole-line `【…】` with allowed trailing ASCII spaces. A U+3000 continuation can contain a heading-like string. Unit 323402 has an indented `【回帰の薔薇】` followed by a real heading. Preserve both roles.
3. Keep eight observed exceptions whole until fixtures prove a new grammar. They cover unit 324602 separators, 321307, 321304, 320704 and 320703 stray prose, 318200 label, 312200 draft and override 924331101 ASCII indentation. Unsupported shape is an ordinary miss before dispatch.
4. Generate known headers, separators and validated Shadow intros locally. Deduplicate remaining lore separately from mechanics by exact text, role, heading, relevant entity or voice context, protected token signature and grammar version. Link each child to all consuming parent spans. Keep fragment IDs and partial English out of normal literal ownership.
5. Add suffixes and typed boss, unit or percentage slots only after exact reuse passes. The wishlist suffix example was absent. After whitespace removal, `このスキルの状態異常はダメージを無効化しても付与される。` appears in 164 bodies and ends 151. Test the other 13 as negatives for terminal extraction. Preserve agent, target, polarity, trigger, threshold direction and number. Reject unbound or swapped slots.
6. Assemble only complete validated parents. Check `format_boss_description_en()` for stable repeated formatting and preserve the Rev 4 line contract. The 38 reviewed `{0}` rows preserve the slot in English. Their 17 JP templates yield 19 expanded keys. Validate every mapping and resulting collision before deduplication. A failed child blocks only dependent parents. Retry the child once per compatible context and reuse accepted siblings.
7. Emit only complete literal JP/EN pairs under the original effective keys in `0_MasterDB/Enemies.txt`. No synthetic fragment, partial parent, generated regex or duplicated plugin Shadow bullet may escape. Compare with [Rev 4 verification](../../XUAT-for-Priconne/Reports/2026-12-24_PriconneBossDescFixup_Rev4_Step2_Verification.md) and [Shadow rendering notes](../../XUAT-for-Priconne/Reports/2026-12-24_PriconneBossDescFixup_Rev4_ShadowBullet_ScrollBar.md). Check a real client for line capture, reload, glyphs, scrolling, Shadow bullets and shared skills. Keep legacy regex retirement a separate change.

## Independent work · Kyouka sync (#8)

Follow the [auto-sync plan](https://github.com/ImaterialC/A/blob/aee9e52609be7739779d957654a306dae2265721/Mimi/Plans/2026-12-26_MIMI_Kyouka_Auto_MasterDB_Sync_Plan.md) and [shipped CLI contract](https://github.com/ImaterialC/A/blob/fc7fb6cd210299eae7371d221f3e3f63ef75e28b/Mimi/Comms/2026-12-26_Lead_Kyouka_Reply_MasterDB_Update_CLI_Contract.md). Local Kyouka HEAD is `d3edce99` (v1.0.144). The entry point, `src/cli.py` and `src/db_updater.py` are unchanged at `cf4348af` (v1.0.145). No root virtual environment was present. Local Python 3.12 has requests and cryptography. This inspection did not run the updater.

1. In `config.py` default `kyouka_sync.enabled` to false. Resolve explicit root or the configured DB parent containing the entry point. Verify expected regular paths and destination before launch. Pick explicit `python_executable`, then root `.venv/Scripts/python.exe`, then `sys.executable`. Report a broken explicit choice. Keep 180 seconds by default, integer 5–1,800. Accept `warn_and_continue` or `fail`.
2. In `ops/auto_flow.py:auto_sync` move dispatch and pending-apply checks ahead of `_load_active_glossary`, DB hashing and any derived SQLite open. Check earlier CLI path validation too. Permit a missing destination on enabled cold start. Serialize update and snapshot selection against dispatch creation. Recheck under the workspace guard and avoid nested lock acquisition. Skip update even under force when a dispatch is active. Treat an unreadable pointer as unsafe.
3. Call `extract/kyouka_sync.py` exactly once per explicit `auto-sync` or `mimi.bat` launcher startup. No menu redraw, status poll, resume or collect may spawn it. Make `--no-kyouka-update` and `--force-kyouka-update` mutually exclusive. Force passes `--force` for an opted-in run. Use an argv list, `shell=False`, Kyouka working directory, strict UTF-8 and `kyouka_asset_explorer.py --update-master-db --json --lock-timeout 30`. Let Kyouka own its update lock. Keep stderr separate.
4. Parse one JSON object with the 17 schema-v1 fields from `MasterDbUpdateResult`. Validate types, nullability, status and exit consistency. Exit 0 accepts `updated` or `rebuilt_local` with updated true, `up_to_date` or `offline_fallback` with false. Surface warnings. `update_available` is check-only. Exit 1 carries error, 2 can lack JSON, 130 cancels and stops. Reject mixed stdout, duplicate keys, stale schema and path/provider mismatch.
5. On timeout stop and reap the process. Recheck the actual configured file, SHA, sidecar, integrity and schema after success or failure before extracting. Never follow a returned alternate path. With warn policy use only a separately validated local DB and label it clearly. With fail policy stop on updater failure. Cold start without a valid file always stops. Report versions, digest and actual extraction decision separately. Test identical bytes with a newer sidecar, concurrent startup, locked replace, offline fallback and changed bytes during the handoff using disposable roots.

## Independent work · Repository hygiene (#9)

The seven HEAD blobs total **382,841,987 bytes**. Removing them from 585,543,662 logical tracked bytes leaves 202,701,675, including 195,446,191 under `workspace/`. This cannot deliver a 5 MB tree or shrink existing Git history. Treat any workspace cleanup or history rewrite as a separate owner decision.

- Inventory `GlobalMasterData/GlobalMasterData.rar`, `GlobalRedirectedRes.rar`, `Global_texture.part1.rar` through `part4.rar` and `Globallipsyncothers.zip` in the same directory. Commit a relative-path, size, SHA-256 and restoration manifest for the seven. Verify HEAD blobs against local copies and keep a verified external backup of all volumes before changing tracking.
- Prefer local optional assets. Publish migration guidance before the deletion commit because pulling it can remove tracked files from other checkouts. Restore verified copies after pull and before any dependent import. Add seven narrow ignore entries and use `git rm --cached` on exactly these paths. Preserve extracted Global DBs, config and optional import behavior. No asset upload.
- Verify all local hashes afterward, a fresh code-only checkout, sparse CI, missing optional assets, missing required import input, reset guards and restored import fingerprint. Reverting the removal requires setting aside and rechecking any colliding untracked copies first.

## Slice 5 · Evidence required to release

**Evidence limits.** This plan records read-only corpus measurements, code tracing and adversarial design checks. It does not establish actual token savings, production safety, independent cross-model sign-off or client compatibility. No pipeline, updater, live write, .NET suite or client test ran for this plan.

| Review | Required evidence |
|---|---|
| High · #4 | Before coding, reconcile the physical census and independently challenge masking, eligibility and ranking assumptions. During implementation, require repeatable full and capped replay totals before using rankings. |
| Critical · #1, #2, #3, #5 | Before coding each, complete multiple top-tier reasoning passes and independent cross-AI critique against the pinned 380 tables, real ownership groups, XUAT and Rev 4. Record counterexamples, revisions, reviewer and residual risks. Repeat after any contract change. |
| Standard · #7, #8, #9 | Targeted protocol compatibility, subprocess and restore reviews. Any receipt or isolation change inherits #5 rigor. |

**Fault injection on disposable copies** must cover ordinary and skill workers, agent, ZIP and GitHub collection, mixed and all-bad windows, explicit holds, lost acknowledgments, duplicate submissions, crash between file and DB writes, stale source, concurrent human edit, invalid rule, occupied output and interrupted apply. Verify deep checks, backup restore and exact undo. No hidden retries, lost targets, silent drops or changed protected files.

**Release by family.** Compare against frozen outputs with generation off, then shadow-run and canary one family. Account for every added, changed, retained and removed effective key. Require zero leaks, no lost unrelated valid coverage and measured net benefit. On regression disable the affected generator, invalidate its coverage, return unresolved work to its proper queue and restore the last verified manifest if needed. Keep readers for outstanding job versions until those jobs close. Re-run the full census after source, schema or glossary drift.
