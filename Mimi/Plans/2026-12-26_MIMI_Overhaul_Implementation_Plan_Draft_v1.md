# Mimi Master Overhaul — Implementation planning baseline v3.1

Mimi should send only unresolved language to translators and publish every valid translation even when a few entries fail. Boss text is the largest measured part of the remaining queue. Two enemy comment fields account for **61% of the projected ordinary source characters** after existing deferrals.

**Review status.** The owner approved [v3](https://github.com/ImaterialC/A/blob/d79e4e4afe1ee8de1bd297a7bb766fd415fb1203/Mimi/Plans/2026-12-26_MIMI_Overhaul_Implementation_Plan_Draft_v1.md) for planning only. This revision addresses the [independent Dual-AI critique](https://github.com/ImaterialC/A/blob/7406629039113341dbb4b4e04b532afef78229e0/Mimi/Reviews/2026-12-26_MIMI_Overhaul_Baseline_v3_Dual_AI_Critique_Synthesis.md) and awaits approval. Implementation requires a separate request.

**Owner decisions.** In a valid submission, `worker.py step` saves good entries, isolates defects and continues. A mixed export omits an unresolved key even if it was published before. Resolve the full key first. A defective attempt against a valid human translation leaves that translation in place. `mimi retry-isolated` targets only open cases.

## In scope

| Wishlist Rev 3 | Outcome |
|---|---|
| #1 | Five scoped classes with a shared proof of safe English, keys, tags and runtime behavior. Finite inputs produce literals. |
| #2 | Versioned `config/mimi_lexicon.json` for mechanics. Universal Glossary v4 owns identities and story terms. |
| #3 | Reuse boss lore and mechanics at build time. Export only complete literal pairs to `0_MasterDB/Enemies.txt`. |
| #4 | Inventory all 380 tables, mine whole strings and parts, and count baseline worker windows once. Compare savings in slice 5. |
| #5 | Back up and repair, isolate unresolved entries during collect and export, then retry only what still needs work. |
| #7 | Shorten the worker wire and instructions, intercept echoed protocol data and add a local finish command. |
| #8 | Shipped in [PR #36](https://github.com/ImaterialC/Leave-it-to-Mimi/pull/36). Track [PR #37](https://github.com/ImaterialC/Leave-it-to-Mimi/pull/37) audit fixes separately. |
| #9 | Remove the seven tracked archives from future trees while preserving local assets and optional Global imports. |

[Wishlist Rev 3](https://github.com/ImaterialC/A/blob/261b858340e263dc167b228b4f6d654984dce101/Mimi/Plans/2026-12-26_MIMI_Token_Efficiency_And_Deterministic_Decomposition_Wishlist.md) sets the requirements. [Draft v2](https://github.com/ImaterialC/A/blob/145190b82f5eb327761e50ea83738c44d4de3fe1/Mimi/Plans/2026-12-26_MIMI_Overhaul_Implementation_Plan_Draft_v1.md) records the earlier sequence. [Mimi at eec252f5](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/eec252f588ad02737d70c255b06fa0f9f843000b/src/mimi) pins the measurements and initial code review. Rebase implementation on [PR #36’s merged tree](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/3635bee020e319b682a6eb3f4f2b3153c07ce9ea) or its verified successor. The audit comparison uses [PR #37’s head](https://github.com/ImaterialC/Leave-it-to-Mimi/commit/adaef4a399ab81e50e9438ab9438305551d3edfa).

PR #34 already added rescue, host wire detection, shared literal skips and Shadow chain rules. PR #35 closed #6, including scoped finalize protection, deep cache bypass, strict decoding, durable archive writes and schema fingerprinting. Keep those regressions covered. No reopening #6, automatic production dispatch, edits to upstream data or Git history rewrite are included.

## Planned sequence and release gates

Use these slices as review boundaries. Assign PR numbers when branches exist. Run the high and critical planning reviews below before coding the affected slices.

| Slice | Deliverable and dependency | Evidence to advance |
|---|---|---|
| 1. Measure | Ship #4 census, miner and one frozen window count. Run #9 independently. | Reconcile physical, routed, pending, deferred and projected work. Explain drift from this snapshot. |
| 2. Contain defects | Prove #5 host receipt and export recovery with fixtures, then enable worker v2 and #7 together. | Close a mixed pack and an entirely isolated pack. Recover after interrupted writes, protect valid siblings and prove exact undo. |
| 3. Prove generation | Wrap current #1 rules with the shared safety checks. Add #2 atoms only with consumers. | Diff every changed key and test all owners, negative scopes, failed bases and binding changes. |
| 4. Reduce boss traffic | Mine verified translations first. Shadow-run #3 on frozen parents with singletons kept together. | Prove exact source reconstruction, safe reuse, complete literals and Rev 4 behavior. Keep dispatch changes off pending measured benefit. |
| 5. Tune and release | Compare shortlisted changes against slice 1 and the new wire alone. | Demonstrate net benefit, no lost unrelated keys, recovery and independent review before a paid run. |

Keep the current functions and change their contracts in small steps. A worker that can finish a defective pack needs a host that can account for every target and safely publish the rest. Land those readers first. Keep #8 regression coverage throughout.

## Live input measurements at the v3 snapshot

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

Build `mimi mine-patterns` in `cli.py` over a read-only inventory, a pure scanner and a window counter. Reuse extraction metadata and splitter ordering. Keep `ops/rescue.py`'s pending literal census as a comparison. Its 2,479 keys in skeletons occurring at least five times include work already deferred.

1. List all 380 physical tables with row counts, schema and disposition. Reconcile 490 configured fields across 342 active tables, three configured support tables without fields and 35 outside extraction. Profile other text columns separately. Unknown schema, missing fields, undecodable cells, preserved fields and raw-only candidates get explicit counts. Only configured translation fields enter savings estimates.
2. Scan all source strings and pending representatives separately. Retain row identity, raw JP, exact offsets and linked key owners. Shield tags, escapes and runtime slots first. Scan whole strings, LF lines, heading spans, bullet bodies, sentences and suffixes. Never split blindly on `・`. Keep a reversible view for width and spacing aliases.
3. Shield known terms and match longest unambiguous spans from v4, verified bases and available atoms. Use typed masks such as `{UNIT} {BOSS} {GUILD} {ITEM} {EQUIP} {AREA} {ROLE} {STAT} {ELEM} {N}`. Preserve repeated slot identities. Record collisions, unknowns and weak guesses separately. A parent grammar owns its child matches.
4. Produce stable JSON and Markdown with input and policy hashes, family, fields, positives, near misses, reasons, keys, support, variants and proposed class. Rank by nonoverlapping residual JP characters within each family, affected representatives and stable ID. Report overlaps between families. These are opportunity ceilings. Never sum overlapping savings, install rules, create jobs, write the workspace or invoke AI.
5. Count windows for one frozen control. Extract pure planning from `split_workpacks`, which can persist packs even with `write_prompts=False`. Feed `manifest.project_packet` and `protocol._build_turn_window` an in-memory packet reader. Pin selection, pack limits, worker partitions, lane, ordering, glossary, headers, serializer and caps. Advance saved `(pid,eid)` membership, counts and cursor as if each window succeeded. Record actual bytes, oversized singles, windows by type and distinct slots. Keep skill counts separate and flag unavailable inputs.

**Check the count.** Reconcile every projected slot to one window or a documented exception. Verify stable inventory under input shuffle and small fixtures for capped selection, missing bases and shared JP. The 4,525 representatives are inputs to the count. Window totals remain unmeasured. Defer alternative dispatch runs to slice 5. Running a full dispatch simulation per mined candidate would spend most of this slice estimating a wire format about to change.

## Slice 2 · Preserve successful work (#5)

### Evidence and failure boundary

An offline comparison with `data/mimi.db.pre_rescue_20261226T002636Z.bak` (SHA-256 `76a71ac1d06af481c2b5c9f7231b6d83817ac6b139b310fa0283a6494f69856f`) found six echoed `["tok",…]` answers in one pack. Their fan-outs were 14, 15, 15, 91, 245 and 260. Of 640 affected rows, 192 were REVIEWED and 448 DRAFT. At the v3 snapshot 549 are REVIEWED via shared-key sync and 91 have no translation row. A FLAGGED-only retry would miss those 91. Use this as a disposable replay fixture. Missing translations alone do not prove isolation.

A screen of active, current-source REVIEWED/APPROVED rows grouped by mode and stored collapsed literal key (raw JP otherwise) found 37 groups with more than one trimmed English value, covering 432 rows before rescue, zero at the v3 snapshot. Reproduce final conflicts through ownership and codec checks. This SQL screen cannot establish export safety. The current 40,616 workpack items have 101,646 target links, with up to 2,211 per item.

| Failure | Smallest safe response |
|---|---|
| Unsupported grammar, incomplete atom or ambiguous base before generation | Keep the original whole request eligible. Log a miss and never suppress it on syntax alone. |
| Bad English, echoed wire data, failed render, `VALIDATOR_REJECTED` or unresolved conflict | Isolate the attributable slot and dependent targets, parent or effective collision group. Continue independent work. |
| `VALIDATOR_UNAVAILABLE`, malformed envelope, missing, duplicate or foreign ID, stale batch binding | Fail closed before any new slot write. Keep the window pending. Return 5 with a diagnostic. Repair tooling or binding before retry. |
| Corrupt DB, missing required snapshot, lock or backup failure, broken manifest, unsafe path, untrusted receipt, failed I/O | Stop the affected operation. Preserve the last durable state. Never report an empty success or bypass integrity checks. |

### Stage 1 · Repair without spending worker turns

At auto-start before new selection, and at collect/export before publishing changed candidates, compute a scoped plan. Share pure checks with `ops/rescue.py`. Do not run the current bulk rescue command automatically or close an active dispatch as a side effect. Dry-run reports the plan without writes.

Under the workspace writer lock, verify input hashes and revisions again. Before a mutating repair run, make a consistent SQLite backup, close and verify it, record its digest and run ID, then transact the changes and their undo data. Reuse that backup only within the same guarded mutation boundary. Budget for the 380 MB workspace. Roll back on storage failure.

Detect wire echoes before and after normalization. Permit only reversible corrections that pass validation. An echo supplies no translation. Audit candidates, old and new hashes, provenance, rule version and reasons.

**Resolve once per effective key.** Gather all current owners, including aliases and expansions. Discard candidates that fail source, binding, scope, token, status or delivery checks. For eligible evidence use this order, highest first.

1. Protected human or APPROVED translation.
2. Reserved v4 binding in its declared scope.
3. Verified Global mapping.
4. Verified deterministic rendering.
5. Other validated current REVIEWED translation.
6. Validated fresh worker answer.
7. A weaker draft or seed may guide review. It cannot win export without independent validation and promotion.

Use documented table authority only within compatible scope. Disagreement at the highest eligible rank, uncertain ownership or incompatible bindings requires review. Never vote by frequency. An old output file alone has no authority.

**Guard each write separately.** In `workpack/importer.py`, validate the representative and every linked target under the same lock, then repeat the guard at the final fan-out upsert and FLAGGED path. Preserve every valid current-source REVIEWED or APPROVED row, including machine rows. Apply fresh results only to eligible mutable targets. A stronger conflicting proposal requires explicit reconciliation before changing a protected row. Enforce the same guard in rescue and materialization. Route invalid protected evidence to review. Never blanket-fail healthy peers because one target must be preserved.

Test one bad representative linked to an APPROVED human sibling, a REVIEWED machine sibling, a draft and an absent row. A compatible authoritative winner stays published and can resolve the mutable targets after validation. Record the failed attempt separately. If a valid protected sibling cannot safely supply all owners, preserve its DB row and expose the conflict. A defective submission alone cannot unpublish it.

### Stage 2 · Commit good entries, isolate defects, continue

#### One worker record per slot

Version the assignment, checkpoint, worker reader and host reader together. Keep original jobs on their original contract. In `ops/protocol.py:_step_agent` accept only a complete, correctly bound envelope. Validate the entire window before writes. For v2, atomically write exactly one variant in the existing `results/<hash>.json` namespace per slot. Use an answer, an explicit `hold` or `{"isolated":{"reason":…,"prior_attempt":…}}`. No second disposition directory.

Bind dispatch, lane, worker, segment, pack, source hashes, type, ordered slot IDs, token and aliases. Store a bounded escaped attempt and full digest. Label truncation and treat the excerpt as untrusted. Check serialized limits before writing, including the 16 MiB reply, 512 KiB checkpoint and 256 KiB cache limits. Never silently discard an oversized intent.

- **Validator boundary.** Missing PowerShell or .NET, process failure, timeout, malformed output, missing, duplicate or unexpected case IDs and indeterminate exceptions mean `VALIDATOR_UNAVAILABLE`. A missing shell currently can look like success. Require a complete typed result for every expected case and lookup form. Only an attributable rejection from a functioning validator is `VALIDATOR_REJECTED`. Test missing tooling and the 250 ms match timeout separately from a confirmed rule mismatch. Keep independent host checks in `skill/workflow.py` and `skill/dotnet.py`.
- **Collapse boundary.** Freeze the eligible pairs before filtering defective siblings. Run `detect_batch_collapse()` once on the original window and its original pack intersections. Record ordered membership, eligibility (at least six JP characters after markup removal), normalized EN digests, counts and affected IDs. Bind this evidence to the window across pack boundaries. Isolate the union of implicated slots. Three distinct eligible JP strings with identical EN can pass among seven and fail among six. Test that exact flip. Never rerun on survivors, reconstructed packs or a replay. Replace the v2 subset checks in worker save, packet validation and importer together. A genuinely new retry submission gets its own frozen window.
- **Commit.** Persist a durable `pending_batch` intent first. Include payload digest, frozen membership and verdicts, canonical per-record hashes, collapse evidence, prior cursor, skip state and count/byte deltas. Write each checkpoint atomically. Verify all digests before atomically advancing the cursor, recording the last acknowledgment and clearing the intent. Return 0 with valid, isolated, held and remaining counts plus the next batch or completion, even for all isolated. Explicit `@hold` still blocks completion.
- **Replay.** Make the v2 intent mandatory state. Inspect it before the last-token shortcut, `batch`, status, save, finish and collection. Today cache reads can discard invalid data and refreshes can erase the intent. Preserve pending state on reads. Block unrelated tokens, partial collection, cursor advance and cache rebuild on pending or corrupt state. If the original payload is needed to rebuild missing files, request that exact payload without assigning new work. On identical resubmission, reconstruct canonical bytes from the same input and recorded verdicts, compare existing files and write only missing ones. Reject different bytes or changed bindings. Never rerun timed checks during replay. Repeat the acknowledgment without incrementing counters.
- **Crash tests.** Kill after intent, after k of N writes, after N and after commit before reply. Interleave status, batch, another token, same payload and altered payload. Check missing or corrupt state against existing checkpoints, oversize, alias drift and a validator that becomes unavailable after intent. A fresh host validation failure leaves collection pending and preserves worker evidence.

#### Close the receipt when every target is accounted for

`ops/agent_job.py` observation, `collector.py` inventory, dashboard, `health.py`, `manifest.py`, reset and importer must use the same partition. Count slots first, then expand to typed target IDs. For each frozen set require disjoint, exhaustive outcomes. Saved, isolated, held and missing are distinct at the worker. At the host a validated independent resolution may replace a submitted outcome. Any hold, missing ID or unverified binding prevents full closure.

1. Verify the job, all representative and linked bindings, skill group IDs and compile inputs against the frozen contract and live state. Recheck content independently. Retain enough original window evidence for the host to verify collapse on the same inputs. Do not trust an isolation label to bypass checks. A host rejection can isolate an individual answer. Tool failure blocks that collection unit without recording false defects.
2. Add a disposition-aware v2 import path. The current empty rejection, answer-only counts and write-target-only groups in `importer.py` cannot represent complete isolation. Accept zero translations only for a proven complete nonempty set of accounted targets. Keep legacy empty rejection. In skills allow zero VERIFIED with all groups isolated. No invented translation, VERIFIED state or blanket `skill_errors` failure for a terminal defect.
3. Key `ops_receipt:v2` by run and pack, with versioned bindings, stable submission digest and separate final per-target outcomes and digest. Full closure requires every target accepted, isolated or independently resolved. Test 99+1, 0+N, linked fan-out and a mixed skill pack. Count the full receipt towards `all_done`. Use `ops_partial_receipt:v2` only for incomplete packs under the existing partial policy. Merge compatible subsets once and supersede partial state atomically on completion. Never leave one isolation permanently partial.
4. Update every receipt reader and writer, including collector `full_key`, health, cleanup and reset. Dual-read v1 and v2 by assignment version. Reject contradictory receipts or changed submissions. An identical redelivery returns committed outcomes even if later repair has changed the live rows. Preserve scoped finalize restrictions and explicit holds.

#### SQLite ledger and commit boundary

Keep `db/store.py:SCHEMA_VERSION = "2"`. Use an additive indexed isolation table with a separately versioned extension marker. Install it transactionally on guarded writable initialization after backup. Validate expected columns, constraints and marker. A pre-extension read-only DB may report no ledger. A marker with a missing or incompatible table is corruption. Cover upgrade, repeated open, restore, reset and rollback. Older writers ignore the ledger, so exclude them from upgraded workspaces or restore the pre-upgrade backup before downgrade.

- Uniquely bind each attempt to dispatch, pack, typed target, source hash and submission. Index open cases by target, effective key and source. Record provenance, rule or parent dependencies, reason, attempt digest and excerpt, retry count, timestamps, state and resolution. Keep history. A missing translation can have an open case. FLAGGED alone cannot define membership.
- In each host commit unit use one `BEGIN IMMEDIATE` for translation changes, undo rows, ledger and full or partial receipt. Pass the same connection to importer and repair helpers. Avoid nested transactions, `set_meta()` which commits independently, and unchecked `INSERT OR IGNORE`. Reject duplicate identities with different contents. Worker files remain untrusted evidence.
- A skill `state.json` write cannot join a SQLite transaction. Reuse the skill journal with before and after digests and the receipt identity. Persist recovery data first. Complete or restore the exact file image according to the committed DB result. Stop on a third hash. Reconcile before reporting collected, exporting or accepting another write.
- Exclude open cases from normal selection, including absent rows. Resolve only after validated replacement or independent resolution. Never infer historical isolation from a missing row alone.

#### Publish under one operation lock

In `ops/auto_flow.py:auto_collect_apply` acquire `operation_lock` before reading the pointer and keep it through collection, final materialization when eligible, export and final pointer release. Pass the held guard down and avoid recursive acquisition. Preserve scoped collection and heartbeats. The current release and reacquire gap permits a new dispatch between phases.

**Recovery order matters.** First scan for an existing `IN_PROGRESS` apply. Stop new work until `recover_interrupted_apply` establishes a consistent tree and DB under the guard. Then reconcile skill journals and full or partial receipts. Rebuild from committed evidence if collection finished before an apply manifest existed. Only then permit fresh work. Never force through a hash mismatch.

Keep the dispatch bound until publication succeeds or the run reaches an explicit terminal no-write outcome. Derive readiness from complete receipts while the pointer remains active. Adapt the current no-active-dispatch materialization check to allow the same closing run only. A blocked apply leaves publication resumable. A crash after apply but before release rechecks the managed hashes and repeats an idempotent diff. A partial run stays open. This removes the need for a separate pending-export receipt file. The lock alone cannot recover a process crash.

### Mixed-success export and recovery

Resolve `xuat/ownership.py` groups after expansion. Partition attributable failures before `xuat/exporter.py` aggregate validation. Recompute literal coverage after removing invalid rules. Check the effective map across files, aliases, retained files and active patterns. Block an unsafe retained match. Report unmanaged runtime risks separately where automatic export skips unmanaged scanning.

**Owner decision.** Omit a previously published key from a mixed export when it still has no valid authoritative winner. Record file, key, reason and removal in the diff. Keep unresolved cases available for retry. Never carry stale English forward from the previous tree.

| Full managed export after validation | Required result |
|---|---|
| All candidates lost to isolation | Return `all_isolated`, `applied=False` and a stale-tree warning **before** orphan computation, staging, retirement or output writes. Retain the committed ledger. |
| No candidates for another reason | Distinguish clean no-op, filtering, missing inputs and failure. Require positive evidence before legitimate retirement. Never infer deletion from an empty plan. |
| One of two keys fails | Publish the good key. Remove the isolated key, including old English. Count the previous removal only if present. |
| A file loses its only key while others remain valid | Retire that verified managed file and its DB row in the apply protocol. Exercise both single-entry files in the 411-file snapshot. |
| Stricter `--min-status`, manual edit or protection prevents required retirement | Block the apply before mutation. Return `applied=False` with explicit paths and reasons. Preserve old bytes and resume after reconciliation. No implicit force. |
| The orphan was already missing | Block by default. With `--reconcile-missing` reconcile its metadata under the rules below. |
| Retry succeeds | Restore only a validated replacement. Verify one effective key and no duplicate work on replay. |

An all-isolated **window** can still contribute to a mixed rebuild. Test the all-isolated **export** against all 411 known paths. The wipe is a prospective risk when replacing today's aggregate failure with filtering. It was never observed on the live tree.

**Preflight.** Compute intended removals independently of `compute_managed_orphans`. Compare intended and permitted sets before any `applied=True` shortcut. A stricter threshold can preserve an unplanned path. Existing manual-edit checks help only for paths actually checked. Verify every affected prior hash, ownership, path and post-apply key map, including files preserved by policy. Block unintended removals as well as missing ones.

**Durability and undo.** Keep the managed file manifest protocol in `exporter.py` and `archiver.py`. It provides recoverable per-file operations. Readers can see intermediate states during a multi-file apply.

1. Save full prior DB metadata, including `prev_updated_at`, category, unit, entry count, minimum status, last run and stored SHA for updated, removed and recreated paths. Record physical existence and hashes independently. Use `_durable_write_bytes` for existing files under both `prev_managed` and `removed_managed`. Verify all backup digests **before** flushing the durable `IN_PROGRESS` manifest. A failed backup or flush must leave the target tree untouched.
2. For an absent orphan, the current `dest.is_file()` branch skips the removal record and the later DB deletion. Add a versioned metadata-only removal with `prev_existed=false` and the exact prior row. No fake backup, unlink or recreated file. Require continued absence. Delete that row during managed DB commit and restore only the row on undo.
3. Recheck preconditions, apply planned replacements and unlinks, commit managed rows and verify hashes before finalizing the manifest. Teach manifest validation, recovery, rollback and undo both old and new shapes. Stop on unexpected reappearance or third-party changes. Inject failures before flush, mid-write, after unlink, after DB commit and before finalization. Compare bytes, absence and every previous DB field.

Report `Exported X | Auto-repaired Y | Isolated/Skipped Z` with separate attempts, targets, unique keys, held and file counts. Distinguish clean empty, partial success, all isolated, blocked and fatal in CLI, JSON and launcher. Keep recovery instructions visible even when no output changes.

### Stage 3 · Retry only what is still open

Add `mimi retry-isolated` and a launcher shortcut. Resolve open cases against a fresh locked snapshot. Skip verified resolutions and in-flight reservations. Route protected conflicts and changed sources to review or fresh selection. Attempt safe repairs first. Pack only remaining eligible targets with reason, bounded escaped prior attempt and minimum context. Deduplicate only compatible linked requests. Reuse accepted boss siblings.

Reserve atomically. Bind retries to case, source and attempt number. Reconcile interrupted reservations against the dispatch before requeueing. Reuse normal receipt validation, retain repeated failures and never auto-loop. Print the command after partial success. **An empty eligible set returns 0** with counts and no job, including an empty ledger, all resolved, reserved or review-only. A broken ledger or required validator still fails visibly. Replaying the six-answer fixture must spare all 549 resolved targets and consider at most 91 remaining, subject to current eligibility.

## Slice 2 · Worker wire (#7)

Use one serializer for admission, output and accounting in the standalone copy of `ops/protocol.py`. Emit `["rule",…]` on explicit `batch`, recovery, unknown prior type and the first next window whenever `ptype` changes between `ordinary` and `skill_effects` in either direction. Suppress it only on uninterrupted same-type steps. Bind the previous acknowledged type to replay state. Reserve bytes for rule-bearing recovery of the identical frozen window. The line currently costs 564 ordinary or 655 skill bytes including LF. Record actual savings only for suppressed lines.

Replace long section headers with allowlisted `["sec","quiz_choice"]` style labels and errors with local `#3` aliases. Retain full IDs in host diagnostics. Include isolated counts in status and partial summaries. Test type changes at exact byte limits, lost acknowledgments, fresh sessions and multi-pack windows.

**Echo checks.** Match the actual serialized array grammar in `workpack/validator.py:_detect_wire_echo_leak` and the standalone worker before persistence, after normalization and on host import. Include `"batch"`, `"rule"`, `"speakers"`, `"tok"`, `"glossary"`, `"section"`, `"sec"`, `"status"`, `"partial"`, existing `"ok"`, `"err"`, `"end"` and `"item"` forms and numeric rows like `[1,{"jp":"…"}]`. Cover wrapped, indented, escaped and truncated wire prefixes. Remove the blanket `jp.strip().startswith("[")` exemption. An NGUI source such as `[FF0000]…[-]` can receive an echoed answer.

Share fixtures across the installed host and a copied worker with no Mimi imports. Match positive integer slot plus comma and payload structure, including `[1,"text"]` and `[1,"text",{}]`. Test legitimate `[1]`, `[1, 2]`, `[Poison]`, NGUI, English brackets and required source tokens as negatives. Require a verified literal exception for ambiguous source arrays. A broad bracket ban would lose valid translations.

Shorten `PROMPT.txt` and `AGENTS.md` around `py -3.12 worker.py finish`. Resolve trusted assignment metadata locally. Release the worker lock before invoking the bound host's `auto-collect-apply` with exact dispatch, `--worker bNN --lane agent` and deep checks. Never infer the latest job or silently allow partial finalize.

Keep 7,500 wire bytes, ordinary 60 entries / 3,500 JP characters, skill 14 / 2,500, 60 glossary entries and four speakers as controls. In slice 5 vary one cap at a time. Compare actual serialized windows, oversized singles, recovery, turn count, cumulative history bytes and defect rate. Increase limits only where savings survive replay without truncation, context loss or more errors.

## Slice 3 · Five classes and a shared safety contract (#1, #2)

Extend `workpack/deterministic_rules.py:match_literal`, `materialize.py:MaterializationContext` and the existing splitter. Each recognizer declares fields, scope, dependencies, rule version and an all-or-nothing renderer. Return a verified candidate, an explained miss or an isolated defect. No empty string sentinel. Classes describe how to render. They do not establish ownership or precedence.

| Class | Boundary and first implementation | Adversarial cases |
|---|---|---|
| 1 · Numbers | Fixed wording with typed numbers only. Render finite missions, levels, stages, floors, dates, scores and percentages as exact literals. Use explicit count forms and locale-aware units. | Check 0, 1, 2, 11, fullwidth digits, leading zero IDs, decimals, mixed `億`/`万` and percent units. Never pluralize by a final blind substitution. |
| 2 · Entities | Resolve an exact base through v4 or an already validated MasterDB value before adding an affix. Cover Shadow names, Memory and Pure Shards, Growspheres, rings, equipment fragments and blueprints, area stages, emblems and bond titles. A stage with a named area depends on Class 2. | Reject competing aliases, cycles, stale bases, preserved fields, duplicate numbering and unintended substrings. Check all owners, including raw and newline-stripped siblings. Require a route back to whole translation if a deferred base fails. |
| 3 · Atoms | Parse role + stat + modifier + level and other declared productions for Talent, Mastery, relics, element upgrades and Select Signs. Compose valid combinations from typed atoms. | Hold out valid combinations absent from the table. Reject illegal order, incompatible modifiers, unknown atoms and trailing text. Never submit a partly generated sentence. |
| 4 · Chains | Repair `_shadow_effect` in place for `tdf_battle_effect.description`. Bound each clause to one to six resolved names and the add, 6★ or Unique Equipment action. Preserve clause order and structural LF. | Require a unique complete parse. Reject malformed separators, seven names, empty sentences, mixed unsupported actions, unknown final units and missing subjects. |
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

**Fix the existing chain parser first.** Use a bounded scan over known full names. Try longest matches and require one complete segmentation. Consume a shared Shadow suffix or one suffix per named unit, so `AのシャドウとBのシャドウが追加される` resolves A and B exactly once. This repeated-suffix case is a synthetic regression. The live TDF scan found none. Preserve internal `と` in names and valid numbered equipment. Test `リン、、リノのシャドウが追加される。。` and `リンとのシャドウが追加される。` as rejects. Never silently drop empty names, repeated stops or arbitrary newlines. Diff all 82 existing chain matches.

### Lexicon ownership

Load `config/mimi_lexicon.json` once through `config.py` with the standard library. Start v1 with reviewed atoms consumed by the first measured production and the subset of the 40 observed heading forms needed by the boss pilot. Require a positive fixture, a near miss, a named consumer and a field scope per atom, including role tags. Defer broad inventories of roles, stats, elements, system nouns, difficulties and modifiers until a measured rule needs them. Keep inflection, separators and grammar in Python.

Require schema version, content revision, stable ID, type, canonical JP, explicit aliases, permitted contexts and only the English forms in use. Compact `P.ATK` and prose `Physical Attack` illustrate a possible context split. The observed `物理攻撃力` appears only in `param_type.parameter_name`. Allow different short and long forms only inside distinct compound templates. Context cannot authorize two values for the same standalone runtime key.

Validate duplicate JSON keys, normalized collisions, incomplete forms, overlapping scopes and unrecognized IDs at load. Normalize only declared lookup views for width, digits and spaces. Keep the original JP key byte-for-byte. Reuse v4 terms 4007, 4008, 4011, 4012 and 4014 by reference where applicable. Preserve v4 exclusions including Pure variants. Block competing character, guild, story and reserved aliases even when normalized. Never copy the whole glossary or lexicon into prompts.

Bind lexicon, v4 tree, resolved entities, rule set and source digests to generation and dispatch. A changed dependency invalidates affected machine outputs and cached coverage. Refresh only unchanged, demonstrably generated rows. Protect later human edits. Retain last verified outputs for rollback. A broken lexicon disables the affected generation path with a visible diagnostic and zero false coverage.

### Zero-leak proof before any suppression or export

1. **Prove ownership before suppression.** Build one index of effective keys for all active owners using the resolved `config/default_config.json` policy. Share `xuat/ownership.py`’s `strip_lhs_newlines` transformation with `splitter.py`, materialization and export. A bare `NewlineStripConfig()` misses `unit_data.comment`. Include unselected, protected and preserved siblings, aliases and expanded forms. Require every owner to permit the rule and agree on the same final English before a shared skip or generated write. Otherwise deny automatic coverage for the group, retain whole requests and flag incompatible meanings for review. Never split the same runtime key by table.
   - The snapshot has 73,484 ACTIVE literal groups, 4,277 crossing fields both before and after normalization. LHS text changes on 1,822 rows. One key hash changes (`unit_data.comment`, unit 191301), with no observed group merge or split. This measures exposure. It does not prove 4,277 conflicts.
   - Exercise every multi-field group, a synthetic paragraph-break collision, opposite owner ordering, disabled scopes and a same-JP injection into forbidden fields. Require identical decisions at splitter and exporter and zero out-of-scope acceptance.
2. **Prove structure.** Validate the original token inventory in `workpack/validator.py`. Preserve required Unity/NGUI nesting, attributes, escapes, numeric meanings, slots and glossary bindings. Reject empty English, stray JP kana/kanji, worker syntax and unbound `$1`, `{0}`, `@` or `[[1]]`. Distinguish required source slots in intermediate templates from residue in rendered output. Check expansion multiplicity and order against each grammar.
3. **Prove delivery.** Encode and decode every final pair through the actual XUAT codec and compare keys and values exactly, including LF, equal signs and backslashes. Replay literal, alias and active rule precedence in the target corpus. Reject collisions before deduplication. Require 100% round-trips and zero unexplained losses or leaks. A static scan cannot establish semantic correctness, so also review representative translations and all changed protected-key decisions.
4. **Keep runtime regex exceptional.** Permit `r:` through `xuat/patterns.py` only for truly dynamic runtime substitutions with no finite key set. Require anchored bounded captures, escaped fixed text, explicit replacement mapping, .NET compile, execution timeout, positives, near misses, long hostile inputs and cross-file collision tests. Runtime lacks table context. Reject any pattern whose scope cannot be established from the actual text. No new `sr:` recursion. Disable a failed rule and restore ordinary coverage before dispatch.

## Slice 4 · Boss structural decomposition (#3)

### Reconcile the denominator

There are 2,447 active comments, all with Enemies hints. Default untranslated-only selection yields 474 comment representatives after removing a mixed key. Auto-selection adds 19 DRAFT keys for **493**. In `子フォギールナの塔`, `enemy_parameter|610030341` sorts before `unit_enemy_data|211700`. Identical category does not make the group a description.

The 55 enemy-only skill description rows (32 distinct keys before mixed exclusions) carry SHARED scope and Skills category. One shares its wording with six non-enemy rows. Align `xuat/ownership.py:_is_enemy_only_skill_row` near line 678 with `xuat/boss_desc.py:is_boss_description_group`. Require `is_enemy_only_skill is True` from parsed JSON. Reject `1`, `"true"`, `"false"`, missing and malformed values. Admit only groups made entirely of `unit_enemy_data.comment`, `enemy_comment_override.comment` and confirmed enemy-only `skill_data.description` where no owner strips RHS newlines. Preserve normal shared or playable routing for the rest.

### What actually repeats

An exploratory scan of the 493 automatic comment representatives (167,940 characters, 483,161 UTF-8 bytes) found 485 plausible layouts. The counts below measure exact bodies before semantic review.

| Span | Occurrences | Distinct | JP characters before → after |
|---|---:|---:|---:|
| Bullet bodies | 3,932 | 1,251 | 120,444 → 51,772 |
| Lore / preambles | 485 | 274 | 27,109 → 15,067 |
| Headings | 1,051 | 40 | Review as structural vocabulary |

Exact lore and bullet reuse alone has a ceiling of **80,714 characters / 237,982 bytes**. Adding heading context produces 1,493 distinct bullet keys. There are 130 body types across multiple headings and a single body spans 127 parents. Sending all distinct fragments would turn 485 parents into 1,525 requests, or 1,767 with headings in the key, about 3.1–3.6 times as many items before context. This ratio cannot predict turns.

### Start with reviewed pairs

**Correct the denominator.** `Enemies.txt` matches its registered hash and has 2,204 nonblank, noncomment lines. These include names and other fields. The two comment fields yield **1,651 current REVIEWED rows / 1,348 keys**, all in `unit_enemy_data.comment`. No override rows qualify. Count enemy skills separately after routing.

| Comment alignment screen | Rows | Distinct keys |
|---|---:|---:|
| At least one column-zero JP `・` | 989 | 870 |
| Equal positive counts of JP `・` and EN `►` lines | 512 | 461 |

Treat 461 as a diagnostic for this screen. Equal counts can hide reordered, combined or mistranslated bullets. Recompute eligibility by decoding the actual managed pair and matching current source, owner, provenance, status and rendered output. Keep an explicit rejection reason for failures and a separate count for unalignable layouts.

1. Parse both sides into ordered headings, bullets and continuations. Verify heading mapping, one-to-one spans, numbers, polarity, names and token signatures. Reject reordered or uncertain alignments. Store exact `(heading, jp_bullet) → en_bullet` candidates with source IDs, context, review evidence and dependency hashes. Require one compatible translation and semantic review before reuse. Conflicting English suspends the mapping. Never elect a majority.
2. Join verified pairs against the 493 pending parents before dispatch. Count actual hits, rejected contexts, parents fully resolved and residual bytes. Revalidate every consumer and invalidate on evidence change. A cache hit can save worker traffic without creating any new task. No hit rate is assumed.
3. Keep all singleton lore and bullets in one residual request per parent where it fits. Supply ordered context, fixed span IDs and resolved wording as read-only context. Require one answer per unresolved span with exact IDs, no edits to fixed spans and no missing references. Keep `上記`, custom buff names and other context-dependent clauses together even when repeated. If the residual format is unsafe or costs more, keep the original whole parent route. Handle oversized singles explicitly.
4. For independent unresolved spans, count distinct consuming parents after verified reuse. Pilot separate work only for compatible spans in **at least two parents** with positive net byte savings after context, IDs and reconstruction. Compare a threshold of three and parent-only dispatch in slice 5. Keep one consumer graph, deduplicate per compatible context and charge every fallback. Default to parent bundles if turns increase or meaning suffers.

### Lossless parse, limited reuse, full literal export

1. Freeze the whole source, owner set, binding hashes and an ordered list of raw spans with offsets. Recognize role tags, MODE lines, Shadow introductions, lore, blank separators, standalone headings, bullets and indented continuation lines. Parse on original indentation before trimming. Require a byte-exact join of the source spans.
2. A column-zero `・` starts a bullet. Keep interior occurrences (170 bodies) intact. Recognize a whole-line `【…】` with allowed trailing ASCII spaces. A U+3000 continuation can contain a heading-like string. Unit 323402 has an indented `【回帰の薔薇】` followed by a real heading. Preserve both roles.
3. Keep eight observed exceptions whole until fixtures prove a new grammar. They cover unit 324602 separators, 321307, 321304, 320704 and 320703 stray prose, 318200 label, 312200 draft and override 924331101 ASCII indentation. Unsupported shape is an ordinary miss before dispatch.
4. Generate known headers, separators and validated Shadow intros locally. Key lore separately from mechanics by exact text, role, heading, entity or voice context, token signature and grammar version. Bind each residual or shared child to all consuming spans. Keep fragment IDs and partial English out of normal literal ownership.
5. Add suffixes and typed boss, unit or percentage slots only after exact reuse passes. The wishlist suffix example was absent. After whitespace removal, `このスキルの状態異常はダメージを無効化しても付与される。` appears in 164 bodies and ends 151. Test the other 13 as negatives for terminal extraction. Preserve agent, target, polarity, trigger, threshold direction and number. Reject unbound or swapped slots.
6. Assemble only complete validated parents. The 38 reviewed `{0}` rows preserve the slot in English. Their 17 JP templates yield 19 expanded keys. Validate every mapping and resulting collision before deduplication. A failed child blocks only dependent parents. Retry the child once per compatible context and reuse accepted siblings.
7. Emit only complete literal JP/EN pairs under the original effective keys in `0_MasterDB/Enemies.txt`. No synthetic fragment, partial parent, generated regex or duplicated plugin Shadow bullet may escape. Compare with [Rev 4 verification](../../XUAT-for-Priconne/Reports/2026-12-24_PriconneBossDescFixup_Rev4_Step2_Verification.md) and [Shadow rendering notes](../../XUAT-for-Priconne/Reports/2026-12-24_PriconneBossDescFixup_Rev4_ShadowBullet_ScrollBar.md). Check a real client for line capture, reload, glyphs, scrolling, Shadow bullets and shared skills. Keep legacy regex retirement a separate change.

### Rev 4 checks before release

- **Structure.** Carry typed spans into formatting. Join an indented standalone `[Rose of Return]` continuation with its preceding bullet before folding whitespace. Preserve the following real header even when its text is identical. Exercise both roles in unit 323402. Require stable second formatting and test the real export path for a second untyped formatting pass.
- **Parity.** Today `format_boss_description_en()` can return its input when `_passes_parity_guard()` fails. That fallback cannot certify an assembled candidate. Keep legacy behavior for other callers. Add a checked path returning an explicit failure on guard rejection, lost spans, changed tags, heading or bullet count drift, unexpected placeholders or failed source-to-final parity. Verify source obligations independently of formatter input vs output. Isolate failed assemblies, retain valid siblings and block partial publication.
- **Length.** At [XUAT 16354275](https://github.com/ImaterialC/XUAT-for-Priconne/tree/163542757407c6fd13424123bd0817fe006b9125), [the limit](https://github.com/ImaterialC/XUAT-for-Priconne/blob/163542757407c6fd13424123bd0817fe006b9125/src/XUnity.AutoTranslator.Plugin.Core/AutoTranslationPlugin.cs#L981-L983) compares **source UTF-16 units** to `MaxCharactersPerTranslation` (2,000 here). The [early spammer check](https://github.com/ImaterialC/XUAT-for-Priconne/blob/163542757407c6fd13424123bd0817fe006b9125/src/XUnity.AutoTranslator.Plugin.Core/AutoTranslationPlugin.cs#L2084-L2102) applies to [specific UI types](https://github.com/ImaterialC/XUAT-for-Priconne/blob/163542757407c6fd13424123bd0817fe006b9125/src/XUnity.AutoTranslator.Plugin.Core/Extensions/ComponentExtensions.cs#L269-L290). Ordinary UILabel cache lookup precedes the [web queue check](https://github.com/ImaterialC/XUAT-for-Priconne/blob/163542757407c6fd13424123bd0817fe006b9125/src/XUnity.AutoTranslator.Plugin.Core/AutoTranslationPlugin.cs#L2227-L2231). Mirror the actual source rule, including the passthrough exception. Flag over-limit sources and require verified literal lookup for affected UI paths. Never truncate text or reject English solely for exceeding 2,000.
- **Client evidence.** Measure both expanded source and rendered English in UTF-16 units. The longest reviewed comment RHS measured 1,963 units. Exercise 1,999, 2,000 and 2,001 with non-BMP characters, cache hits, misses and spammer paths. Verify actual Rev 4 display, scrolling, wrapping and reload separately. Source code inspection cannot prove layout.

## Shipped dependency · Kyouka sync (#8)

Use the [auto-sync plan](https://github.com/ImaterialC/A/blob/aee9e52609be7739779d957654a306dae2265721/Mimi/Plans/2026-12-26_MIMI_Kyouka_Auto_MasterDB_Sync_Plan.md) and [shipped CLI contract](https://github.com/ImaterialC/A/blob/fc7fb6cd210299eae7371d221f3e3f63ef75e28b/Mimi/Comms/2026-12-26_Lead_Kyouka_Reply_MasterDB_Update_CLI_Contract.md). Local Kyouka HEAD is `d3edce99` (v1.0.144). The entry point, `src/cli.py` and `src/db_updater.py` are unchanged at `cf4348af` (v1.0.145). No root virtual environment was present. Local Python 3.12 has requests and cryptography. This inspection did not run the updater.

**Mimi shipped the integration in PR #36 (`3635bee0`).** Keep `kyouka_sync.enabled` off by default and preserve the one-shot force opt-in, skip flag, launcher startup, active-job protection, offline use and `--update-master-db --json --lock-timeout 30` contract. Do not schedule another implementation slice. Audit changes K-01 through K-04 were present at PR #37 head `adaef4a3`, outside the inspected main tip. Verify merge status and exact code at execution.

| Audit | Regression coverage to retain |
|---|---|
| K-01 | Create an active dispatch between updater and extraction. Recheck inside the extraction lock. Compare returned and actual SHA for the configured path. A warning on drift does not bind a snapshot. Verify the actual extracted bytes before attributing results. |
| K-02 | Exercise unreadable pointers with sync enabled and disabled, and clean cancellation on startup Ctrl-C. |
| K-03 | Allow resolved regular interpreter symlinks and shims. Reject zero-byte stubs and unsafe root or entry-point redirects. |
| K-04 | Capture raw bytes, decode stdout strictly and keep diagnostic stderr separate. Test all 17 fields, invalid UTF-8, lone surrogates, duplicate keys, inconsistent exits and one-shot force. |

Use disposable roots to cover timeout, offline fallback, `warn_and_continue` vs `fail`, absent cold-start DB and changed sidecar with identical bytes. Never let an updater warning bypass input validity checks. Preserve this ordering when slice 2 changes lock scope.

## Independent work · Repository hygiene (#9)

The seven archive blobs at `eec252f5` total **382,841,987 bytes**. Removing them from 585,543,662 logical tracked bytes leaves 202,701,675, including 195,446,191 under `workspace/`. This cannot deliver a 5 MB tree or shrink existing Git history. Treat any workspace cleanup or history rewrite as a separate owner decision.

- Inventory `GlobalMasterData/GlobalMasterData.rar`, `GlobalRedirectedRes.rar`, `Global_texture.part1.rar` through `part4.rar` and `Globallipsyncothers.zip` in the same directory. Commit a relative-path, size, SHA-256 and restoration manifest for the seven. Verify HEAD blobs against local copies and keep a verified external backup of all volumes before changing tracking.
- Prefer local optional assets. Publish migration guidance before the deletion commit because pulling it can remove tracked files from other checkouts. Restore verified copies after pull and before any dependent import. Add seven narrow ignore entries and use `git rm --cached` on exactly these paths. Preserve extracted Global DBs, config and optional import behavior. No asset upload.
- Verify all local hashes afterward, a fresh code-only checkout, sparse CI, missing optional assets, missing required import input, reset guards and restored import fingerprint. Reverting the removal requires setting aside and rechecking any colliding untracked copies first.

## Slice 5 · Evidence required to release

**Compare shortlisted changes.** Freeze source, glossary, selection, response assumptions, caps and partitions. Run the old control, compact wire alone, measured rules, parent-only boss reuse, thresholds two and three, and the combined candidate. Compare like-for-like capped and uncapped waves. Attribute overlaps once. Vary one cap at a time only after isolating content changes.

Report signed deltas in source characters, projected items, serialized bytes, windows and worker turns. Include rules on transitions, repeated context, follow-up waves, retries, fixed spans, shared children and whole-parent fallbacks. Stress missing bases and failed children. Show negative results and quality review alongside any improvement. Distinguish modeled turns from observed worker behavior and paid tokens.

**Evidence limits.** The independent critique informed this revision. It does not certify implementation, savings or runtime behavior. Evidence here covers read-only measurements, code tracing and design checks. No pipeline, updater, live write, .NET suite or client test ran for this plan.

| Review | Required evidence |
|---|---|
| High · #4 | Reconcile the physical census and challenge masking, eligibility and overlap. Require a reproducible baseline count in slice 1 and full comparative replay in slice 5. |
| Critical · #1, #2, #3, #5 | Before coding each, complete multiple top-tier reasoning passes and independent cross-AI critique against the pinned 380 tables, real ownership groups, XUAT and Rev 4. Record counterexamples, revisions, reviewer and residual risks. Repeat after any contract change. |
| Standard · #7, #8, #9 | Targeted protocol compatibility, subprocess and restore reviews. Any receipt or isolation change inherits #5 rigor. |

**Fault injection on disposable copies** must cover ordinary and skill workers, agent, ZIP and GitHub collection, mixed and all-bad windows, explicit holds, lost acknowledgments, duplicate submissions, crash between file and DB writes, stale source, concurrent human edit, invalid rule, occupied output and interrupted apply. Verify deep checks, backup restore and exact undo. No hidden retries, lost targets, silent drops or changed protected files.

**Release by family.** Compare against frozen outputs with generation off, then shadow-run and canary one family. Account for every added, changed, retained and removed effective key. Require zero leaks, no lost unrelated valid coverage and measured net benefit. On regression disable the affected generator, invalidate its coverage, return unresolved work to its proper queue and restore the last verified manifest if needed. Keep readers for outstanding job versions until those jobs close. Re-run the full census after source, schema or glossary drift.
