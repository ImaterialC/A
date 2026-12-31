# Stage 4A — Plan v4.1: Final Pre-Execution Plan

- **Timestamp:** `2026-12-11 20:46 WIB` (`2026-12-11 13:46 UTC`)
- **Author / Drafter:** Codex (GPT-6 Luna), amended from Plan v4 following 4 independent adversarial pre-execution audits (Fresh Gemini, GPT-6, and two Qwen audits)
- **Repository:** `ImaterialC/Leave-it-to-Mimi`
- **Issue:** `#11` (Slice 4A; Issue `#11` stays open for Slice 4B)
- **Target Branch:** `feat/stage4a-validator-batch-review` (Draft PR)
- **Base (`main`) SHA:** `9fada85761f9daf843f247c54bc9d78ebe6b0296`
- **Status:** Under Final Independent Pre-Execution Verification (`Plan v4.1`)

---

## Summary

Implement Slice 4A on `feat/stage4a-validator-batch-review`, based on `main` at `9fada85761f9daf843f247c54bc9d78ebe6b0296`. Open a Draft PR referencing [Issue #11](https://github.com/ImaterialC/Leave-it-to-Mimi/issues/11); leave #11 open for Slice 4B.

Preserve migrations `0001`–`0004` and the existing `revisions.origin` CHECK from `0002_workflow.sql`; do not rebuild existing tables. Keep runtime dependencies to Python 3.12 standard library only, committed configs and synthetic fixtures ASCII-only, and `--json` output within `cli_envelope.v1` for exits 0–8.

## Migration and State Integrity

Create `0005_stage4_workflow_compiler.sql` in this order: `seed_runs`; nullable `revisions` additions; nullable `entry_work` additions; `batches`; `batch_items`; `review_events`; `global_key_overrides`; `compile_runs`; `compile_items`; indexes; `v_compiled`. Add no SQLite triggers.

- Declare `seed_run_id`, `batch_id`, and `compile_id` as `INTEGER PRIMARY KEY AUTOINCREMENT`; set `seed_runs.mode` to `CHECK (mode IN ('APPLY','RECHECK_APPLY'))`.
- Add nullable `revisions.validator_verdict` with `CHECK (validator_verdict IS NULL OR validator_verdict IN ('PASS','FAIL'))`, `validator_report_json`, `validator_policy_sha256`, `agent_role` constrained to `GEMINI`, `CHATGPT_QA`, `QWEN_ESCALATION`, `HUMAN`, or `SEEDER`, and `seed_run_id INTEGER REFERENCES seed_runs(seed_run_id)` with NULL default. Do not alter `origin`.
- Add nullable `entry_work.reviewed_context_sha256`, `approved_by`, and `approved_at`.
- Specify `NOT NULL` for all PK components, statuses, decisions, item order, hashes, and parent FKs. Keep `batch_items.revision_id` nullable. Add `UNIQUE(batch_id, item_order)`, `CHECK (item_order >= 0)`, `CHECK (status NOT IN ('PASSED','FAILED') OR revision_id IS NOT NULL)`, composite source-version FK, and `FOREIGN KEY (revision_id, entry_id, source_version_id) REFERENCES revisions(revision_id, entry_id, source_version_id)`. `batches.unit_id` is nullable and references `units(unit_id)`.
- Add `CHECK (decision NOT IN ('PASS','FIX','APPROVE') OR revision_id IS NOT NULL)` to `review_events`, constrain its reviewer role to `CHATGPT_QA`, `QWEN_ESCALATION`, or `HUMAN`, and require a nonblank `external_removal_path` when `resolution_mode='REPLACE_EXTERNAL'`. Use Issue #11's enum checks for other statuses and decisions.
- Set `LATEST_SCHEMA_VERSION = "0005"`. `v_compiled` pins the greatest `compile_id` with status `OK` for the greatest `COMPLETE` snapshot, ignoring later failed/blocked runs. Join work using both `entry_id` and `source_version_id`; require active, non-excluded entries, approved work, current source/context, selected revision equal to compile item revision, matching compile context, and `validator_verdict='PASS'`.

Transitions permit audited self-transitions only for `DRAFTED`, `REVIEWED`, and `FLAGGED`; reject `APPROVED -> APPROVED` and `DRAFTED -> APPROVED`.

- `REVIEWED` requires a selected PASS revision, stores current context in `context_sha256` and `reviewed_context_sha256`, and clears approval metadata.
- `APPROVED` requires prior `REVIEWED`, a selected PASS revision with the current `validator_policy_sha256`, an asserted matching reviewed context that is never overwritten, and nonblank approver/time.
- Any other target state clears reviewed context and approval metadata.
- `CONTEXT_CHANGED` keeps the current demotion and selected-revision behavior, updates context, clears reviewed/approval metadata, and records a state event.
- `entry archive` and `entry unarchive` require nonblank `--reason`. Unarchive runs in `BEGIN IMMEDIATE`, requires the latest COMPLETE snapshot to contain the entry or returns Exit 2 `ENTRY_ABSENT_IN_CURRENT_SNAPSHOT`, transitions archived presence to active, and creates missing current-version work as `UNTRANSLATED`. Reconcile `context_sha256` for every existing workflow state. If reviewed/approved work has either context stale or NULL, demote to `DRAFTED` with reason `UNARCHIVE_CONTEXT_DRIFT`, updating context and clearing review/approval metadata.

## Validator, Batch, Review, and Seed Behavior

**Validator Gates 1–7**

1. Gate 1 validates the whole payload before DB writes. Accept one optional UTF-8 BOM at byte offset zero and CRLF as outer JSON whitespace; reject payloads over 8 MiB, duplicate keys at any nesting level, `NaN`/infinity, invalid/multiple fences or surrounding prose, wrong keys, empty required strings, and duplicate/unknown IDs. Initial imports require exact batch ID parity; repairs require exact failed-subset parity. Pre-scan and reject raw C1 controls and `Cf` format/bidi characters.
2. Gate 2 leaves `tags.py` responsible for shared tag/placeholder behavior, with Stage 4 additive checks in `validator.py`: exact Unity tag attribute parity, `<br>` handling, stray unmatched braces, and printf parsing that avoids `% is`/`% us` false positives.
3. Gate 3 reuses `encode_xuat_line()` and applies decoded-string hygiene identically to batch/review imports and `tl seed`: nonempty/non-whitespace; reject CR, U+2028/U+2029, `Cc` except LF/TAB, `Cf`, and lone surrogates.
4. Gate 4 applies to target translations only. Block `U+3040–U+309F`, `U+30A0–U+30FF`, `U+3400–U+4DBF`, `U+4E00–U+9FFF`, `U+F900–U+FAFF`, `U+20000–U+2FA1F`, `U+30000–U+323AF`, `U+FF66–U+FF9F`, `U+3000–U+303F`, `U+31F0–U+31FF`, `U+FF01–U+FF65`, `U+1AFF0–U+1B16F`, and `U+FFFD`. The exact-token/codepoint allowlist defaults empty and exempts punctuation/symbols only, never script ranges or `U+FFFD`.
5. Gate 5 strips tags/placeholders, retaining placeholder-adjacent units such as `{0}%` as `(None, "%")`. Normalize fullwidth digits, decimals, and valid three-digit grouping; compare a Counter of `(numeric_value, unit_or_percent_kind)` so clause order may change while value/unit binding remains. Use bidirectional synonyms for seconds (`秒`, `秒間`, `s`, `sec`, `secs`, `second`, `seconds`), turns (`ターン`, `turn`, `turns`), multipliers (`倍`, `x`, `×`, `times`), and percent (`%`, `％`, `percent`, `pct`); bare counters are dimensionless. Configure numeric and magnitude policies per table/field in `routing_rules.json`: numeric hard-fails for skill/action/mission fields and warns for profile/dialogue fields; magnitude defaults to WARN with curated compound inclusions and per-field overrides. Warn for unknown compounds containing magnitude kanji. Same-kind clause swaps remain a ChatGPT QA responsibility.
6. Gate 6 uses `visible_len`; budget fallback order is exact `(source_table, field_path, routing_scope)`, `(source_table, field_path, *)`, `(source_table, *, routing_scope)`, `(source_table, *, *)`, then 120. Explicitly map all 31 text-bearing tables in `routing_rules.json`: `caravan_dish`, `caravan_navi_comment`, `chara_story_status`, `daily_mission_data`, `dear_story_detail`, `emblem_data`, `enemy_comment_override`, `equipment_data`, `event_navi_comment`, `event_story_detail`, `ex_equipment_category`, `ex_equipment_data`, `item_data`, `quest_area_data`, `quest_data`, `room_item`, `room_item_detail`, `room_unit_comments`, `seven_navi_comment`, `seven_story_data`, `skill_action`, `skill_data`, `story_detail`, `tips`, `tower_story_detail`, `unique_equipment_data`, `unit_background`, `unit_comments`, `unit_data`, `unit_enemy_data`, and `unit_profile`. Configure realistic limits for skill descriptions and `self_text`; warn on unmapped fields.
7. Gate 7 matches glossary source terms longest-first, masks already matched source spans, collapses whitespace, and requires locked targets using case-insensitive ASCII lookaround boundaries. Support `accepted_targets` and `allow_plural`; locked omission hard-fails, while matched nonlocked terms warn.

`validator_policy_sha256` covers only a fixed policy version plus Gate 4 allowlist, Gate 5 strictness/compound policy, Gate 6 budgets, and Gate 7 locked terms. Exclude aliases, nonlocked advisory glossary entries, and Slice 4B output routing templates. Validate config JSON with duplicate-key rejection and `allow_nan=False` before hashing. Support `--config-dir PATH`. Slice 4B's future `compile` command must re-verify the current policy hash.

Allow audited human waivers for Gates 5–7 only with `batch import --origin human` or `review import --role human`, a nonblank reason, and waiver tokens restricted to `{G5,G6,G7}`. Reject waivers for AI roles or Gates 1–4 with Exit 2. Persist waiver details in the revision report, review event, and state event; record the batch waiver event as operator attestation.

**Batch construction and lifecycle**

Derive category and UI budget from `routing_rules.json` using actual `0002` columns; deduplicate unit links with `SELECT DISTINCT snapshot_id, entry_id, unit_id`. Use only explicit alias mappings for costume/base-unit examples. For changed-entry hints, exclude current source version and order by latest prior COMPLETE `snapshot_id DESC`, workflow priority `APPROVED > REVIEWED > DRAFTED`, `event_id DESC`, then `revision_id DESC`.

Eligibility is active, not `EXCLUDE`, and workflow state `UNTRANSLATED`, `NEEDS_RETRANSLATION`, `DRAFTED`, or `FLAGGED`; never select reviewed/approved work. Skip unencodable keys with a warning. Distinguish `UNIT:<numeric unit_id>:<category>`, `SHARED:<category>`, and `GLOBAL:<category>`. Sort scopes by numeric unit ID, then category (with deterministic shared/global ordering). `batch create` enforces 30–80 entries and at most 12,000 source `key_text` Unicode code points; permit small scopes and final remainders below 30. Emit a single entry over 12,000 code points as a one-entry batch with an explicit warning. Support `--max-batches N`; when `--clipboard` creates multiple batches, copy only the first deterministic pack and warn about the rest.

Active-batch exclusion is limited to the current snapshot and `OPEN`/`REPAIR_NEEDED` statuses. Reject noncurrent `--snapshot-id` for create and `tl seed`. Add `batch cancel --batch-id ID --reason TEXT`; allow `OPEN`, `REPAIR_NEEDED`, or `IMPORTED` to transition to `CANCELLED` with audit event and mark remaining `PENDING`/`FAILED` items `SKIPPED`.

State graph: new batch `OPEN`, retry count 0; import all-pass -> `IMPORTED`; partial failure -> `REPAIR_NEEDED`. Permit one initial AI import plus at most two retries. Any AI import on a repair-needed batch with `retry_count >= 2` returns Exit 7 `RETRY_CAP_EXCEEDED`, regardless of `--retry`; reject `--retry` unless batch is repair-needed with Exit 2. Retry 2 failures immediately set failed work `FLAGGED` with selected revision anchored to the new FAIL revision; emit no third repair prompt, only a human-resolution notice. Human import reruns all gates without the retry cap and completes the batch as `IMPORTED` once no pending/failed items remain. Import on a superseded snapshot atomically cancels/skips the batch and returns Exit 2.

Run snapshot, pin, presence, policy, and workflow checks plus writes inside one `BEGIN IMMEDIATE`. Out-of-band reviewed/approved/archived/removed/excluded items become `SKIPPED` with warnings; do not demote reviewed/approved work. Stage repair artifacts to a temp file, commit DB, then `os.replace`; DB is authoritative and can regenerate artifacts through `batch status --regenerate-artifacts`. Regeneration checks `prompt_sha256` and warns on config drift.

**Review, Seeding, Approval, and CLI**

Revisions are append-only. On `review import PASS`, reuse the selected revision only if its verdict is PASS, policy hash is current, and no new waiver applies. Otherwise create a new revision copying `target_text` with refreshed verdict, report, policy hash, waiver/provenance, select it, and reference it from the review event.

Strict `review import --input PATH --role chatgpt|qwen|human [--batch-id ID]` uses exact JSON keys `{entry_id, decision, translation?, note?}`; translation is required iff decision is `FIX`. Reject `APPROVE` in review imports and require active entries/current selected revisions; enforce batch membership when specified. `PASS` revalidates all gates. `FIX` creates a revision; on failure, record FAIL revision/event, select it, flag the item, continue other valid items, commit outcomes atomically, and return Exit 7. `ESCALATE`/`FLAG` record events, transition or remain `FLAGGED`, and return Exit 0. Passing batch FIX updates both `batch_items.status='PASSED'` and `revision_id`, and changes `REPAIR_NEEDED -> IMPORTED` when no pending/failed items remain.

Revision provenance mapping: batch AI `(AI_DRAFT,GEMINI)`; batch human `(HUMAN,HUMAN)`; ChatGPT FIX `(AI_DRAFT,CHATGPT_QA)`; Qwen FIX `(AI_DRAFT,QWEN_ESCALATION)`; human FIX `(HUMAN,HUMAN)`; Stage 4 seed `(PRICONNERE_SEED,SEEDER)`. Preserve legacy `seed-tl` DRAFTED semantics.

`approve` accepts exactly one of single entry, `--batch-id`, or `--import-run ID --clean-only --spot-check-note TEXT`; support `--approved-by TEXT`, default `maintainer`. All modes require active, nonexcluded current-snapshot work, current reviewed context, PASS verdict, and current policy hash.

- Single approval: Exit 2 for illegal state, Exit 7 for stale context/verdict/policy; record approval fields and both APPROVE review and state events.
- Batch approval: require `batches.status='IMPORTED'`; approve only `PASSED` items and assert selected revision equals `batch_items.revision_id` plus pinned source version/context. Ignore and count `SKIPPED`; reject remaining pending/failed items; all-skipped is an Exit 0 no-op with counts. Successful batch becomes `COMPLETED`.
- Import-run approval: require an existing run and nonblank spot-check note. Promote only eligible current active/nonexcluded REVIEWED rows selected to run-linked `PRICONNERE_SEED` PASS revisions with current context/policy. Skip and count flagged, already approved, stale, and other ineligible rows; record spot-check state event. Zero eligible is Exit 0 no-op.

`tl seed [--snapshot-id ID] [--dry-run] [--recheck-drafted-seeds] [--tl-root PATH]` is current-snapshot-only and scoped to `root_kind='priconnere_tl'`. Reuse a shared read-only Stage 3 candidate/collision helper; parameterize external literal and regex loading by root kind. Preserve `UNMANAGED`, unscoped-only matching, `EXCLUDE` skip, encoding and `%3D` hazards, and B/C/D/A preflight including the bounded Unicode regex worker. Empty index returns Exit 2 `EXTERNAL_INDEX_EMPTY`. Fingerprint sorted `(rel_path,file_sha256)` pairs as UTF-8 tab-separated records with LF; `--tl-root` freshness uses existing scan-root/source discovery and zip-member extraction logic, failing with Exit 2 `TL_INDEX_STALE`. Dry run performs zero DB writes and returns `seed_run_id: null`. Structural guards skip with warnings; unique Gate 2–7 failures create FAIL revisions, select them, and flag work; ambiguous candidates skip. Recheck only selected Stage 3 seed drafts, exclude each candidate individually from self-collision, apply Class D literal checks, promote passes `DRAFTED -> REVIEWED`, flag failures with selected FAIL revision, and leave disappeared/ambiguous matches DRAFTED with warning.

Wire exact forms:

- `batch create [--snapshot-id ID] [--unit-id ID] [--category NAME] [--max-batches N] [--clipboard]`
- `batch import --batch-id ID --input PATH [--retry] [--origin ai|human] [--waive-gates G5,G6,G7 --waive-reason TEXT]`
- `batch status [--batch-id ID] [--regenerate-artifacts]`; `batch cancel --batch-id ID --reason TEXT`
- `review import --input PATH --role chatgpt|qwen|human [--batch-id ID] [--waive-gates ... --waive-reason TEXT]`
- `approve` single/batch/import-run forms; `entry archive|unarchive ENTRY_ID --reason TEXT`
- `tl seed [--snapshot-id ID] [--dry-run] [--recheck-drafted-seeds] [--tl-root PATH]`
- `--config-dir PATH` for workflow config override.

Add a data-bearing `WorkflowValidationError`/command-result path so partial Exit 7 results preserve `ok=false`, populated summary/warnings/errors, and repair artifact. Fix nested command labels, including parser errors when shared flags precede nested commands. Recursively replace unpaired surrogates in envelope and plain text output, then serialize JSON with `ensure_ascii=True`. Preserve all existing `mimi status` keys and add batch/seed/review/compiled counts.

## Files and Verification

**Create:** `src/mimi/state/migrations/0005_stage4_workflow_compiler.sql`; `src/mimi/workflow/{__init__,glossary_matcher,validator,batch_builder,clipboard_win,review,seed}.py`; `src/mimi/workflow/config/{__init__.py,routing_rules.json,glossary.json,aliases.json}`; root mirrors `config/{routing_rules.json,glossary.json,aliases.json}`; schemas `ai_batch_response.v1.schema.json`, `batch_manifest.v1.schema.json`, `review_response.v1.schema.json`; tests `test_validator.py`, `test_glossary_matcher.py`, `test_batch_builder.py`, `test_review_workflow.py`, `test_tl_seed_stage4.py`, and `test_clipboard_win.py`.

**Modify:** `src/mimi/state/db.py`, `src/mimi/state/transitions.py`, `src/mimi/delta/engine.py`, `src/mimi/xuat/indexer.py`, `src/mimi/xuat/collision.py`, `src/mimi/xuat/tags.py`, `src/mimi/cli.py`, `src/mimi/exit_codes.py`, `src/mimi/config.py`, `pyproject.toml`, `scripts/check_repo_hygiene.py`, `docs/CLI_CONTRACT.md`; tests `test_state_db.py`, `test_extract_delta.py`, `test_cli_envelope.py`, `test_xuat_stage3.py`, `test_repo_hygiene.py`.

Map tests to migration upgrades from 0001–0004, origin CHECK preservation/no rebuild, exact constraints/FKs and integrity checks; all seven gates and waiver/provenance behavior; numeric reordering and unit binding; batch sizing, scope order, active exclusion, prior hints, concurrency, cancellation/retry/artifact recovery; append-only review, approval, and seed transitions; config hash/parity/packaging/hygiene; clipboard Windows and non-Windows behavior; and nested CLI labels/envelopes for exits 0–8.

Keep compiler implementation, TL audit command, override CLI workflow, `docs/RUNBOOK.md`, and Issue #11 closure in Slice 4B. After implementation, run repository hygiene, Ruff, pytest, and verify Ubuntu and Windows CI on the exact pushed head SHA.
