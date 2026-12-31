# Stage 4A — Plan v3: Final Pre-Execution Plan

- **Timestamp:** `2026-12-11 03:32 WIB` (`2026-12-10 20:32 UTC`)
- **Author / Drafter:** Codex (GPT-6 Luna), tempered through 2 rounds with Lead Gemini
- **Repository:** `ImaterialC/Leave-it-to-Mimi`
- **Issue:** `#11` (Slice 4A; Issue `#11` stays open for Slice 4B)
- **Target Branch:** `feat/stage4a-validator-batch-review` (Draft PR)
- **Base (`main`) SHA:** `9fada85761f9daf843f247c54bc9d78ebe6b0296`
- **Status:** Lead-approved (`Plan v3`); queued for unbiased multi-AI & fresh-instance self-critique before execution

---

## Summary

Implement Slice 4A from `main` at `9fada85761f9daf843f247c54bc9d78ebe6b0296` on `feat/stage4a-validator-batch-review`. Open a Draft PR referencing [Issue #11](https://github.com/ImaterialC/Leave-it-to-Mimi/issues/11); keep #11 open for Slice 4B.

Preserve `0002_workflow.sql`'s `revisions.origin` CHECK exactly, with no table rebuild. Use nullable `revisions.agent_role` for granular provenance. Keep Python 3.12 standard-library-only at runtime, configs and synthetic tests ASCII-only, and `cli_envelope.v1` valid for exits 0–8.

## Migration, State, and Derived View

Create `0005_stage4_workflow_compiler.sql` in this order:

1. Create `seed_runs` before any reference to it. Constrain `mode` to `APPLY` or `RECHECK_APPLY`; persist the snapshot, TL fingerprint, timestamp, and summary JSON.
2. Add nullable columns to existing `revisions`: `validator_verdict` with `CHECK (validator_verdict IS NULL OR validator_verdict IN ('PASS','FAIL'))`, `validator_report_json`, `agent_role` with `CHECK (agent_role IS NULL OR agent_role IN ('GEMINI','CHATGPT_QA','QWEN_ESCALATION','HUMAN','SEEDER'))`, and `seed_run_id INTEGER REFERENCES seed_runs(seed_run_id)` with NULL default. Do not modify the existing `origin` CHECK.
3. Add nullable `reviewed_context_sha256`, `approved_by`, and `approved_at` to `entry_work`.
4. Create `batches`, `batch_items`, `review_events`, `global_key_overrides`, `compile_runs`, and `compile_items`, then supporting indexes and `v_compiled`.

Use the Issue #11 CHECK sets for batch/item/review/override/compile statuses and decisions. `batches.retry_count` is constrained to `0..2`; `batches.unit_id` is nullable with `REFERENCES units(unit_id)`. `batch_items` has nullable `revision_id` and the composite FK `(revision_id, entry_id, source_version_id) REFERENCES revisions(revision_id, entry_id, source_version_id)`, alongside its composite source-version FK. Use composite revision FKs for review and compile rows as well.

`v_compiled` selects the greatest `compile_id` with status `OK` (ignoring newer `BLOCKED`/`FAILED` runs) and the greatest `snapshot_id` with status `COMPLETE`. It emits rows only when that OK compile belongs to the current snapshot and all conditions hold: entry active and not excluded; work state `APPROVED`; source version and reviewed context match the current snapshot entry; selected revision equals the compile item revision; compile-item context matches current context; and revision verdict is `PASS`.

Set `LATEST_SCHEMA_VERSION = "0005"`. Preserve migrations `0001`–`0004`. For transitions, entering `REVIEWED` records current context and clears approval fields; entering `APPROVED` records the current reviewed context plus non-empty approver and timestamp. On `CONTEXT_CHANGED`, keep the existing `DRAFTED` demotion and selected revision for previously reviewed/approved work, but clear review and approval fields. For other work states, retain the state, clear stale review/approval fields, and record the existing context-change event.

## Gates, Batch Construction, and Imports

Implement all seven gates in `validator.py`:

1. **JSON and IDs:** Accept at most one complete outer ```` ```json ```` fence. Reject surrounding prose, multiple fences, duplicate keys at any nesting depth, `NaN`/infinity, invalid roots/items, extra or missing properties, empty required strings, unknown IDs, and duplicate IDs. Initial imports require exact batch ID parity; repairs require exact parity with the failed subset.
2. **Tags and placeholders:** Reuse Stage 3 exact placeholder multiset, Unity balance, and NGUI parity checks.
3. **XUAT safety:** Reuse the codec round trip and reject its literal-key/value hazards.
4. **Unicode hygiene:** Reject Hiragana `U+3040–U+309F`, Katakana `U+30A0–U+30FF`, Kanji `U+3400–U+4DBF`, `U+4E00–U+9FFF`, `U+F900–U+FAFF`, `U+20000–U+2FA1F`, halfwidth Katakana `U+FF66–U+FF9F`, and `U+FFFD`. A configured safe-symbol allowlist applies only outside blocked ranges.
5. **Numeric and magnitude fidelity:** Strip recognized Unity/NGUI markup and placeholders before extraction. Normalize fullwidth digits, decimals, and valid three-digit grouping. Compare `Counter[(normalized Decimal value, unit_or_percent_kind)]`, not token order; thus `12s ... 50%` matches `50% ... for 12s`, while swapped value/kind pairs fail. Match configured JP magnitude terms longest-first, skip configured compound exclusions, allow only configured whole compounds or script boundaries, and match English terms at ASCII word boundaries. Numeric mismatches hard-fail. Magnitude policy is configurable by field/category, defaulting to hard failure for skill/action fields and warning elsewhere.
6. **UI budget:** Use `visible_len`; resolve budget in order: exact `(source_table, field_path, routing_scope)`, source-table/field wildcard, source-table/routing-scope wildcard, source-table wildcard, then `default_min_ui_char_budget = 120`. Missing table/field rules therefore never cause a `KeyError`.
7. **Locked glossary:** Match source terms longest-first. For every matched locked term, require its English target in stripped output using case-insensitive ASCII word boundaries.

`batch_builder.py` must read only existing `0002` columns. Derive category and budget from `routing_rules.json` by `(entries.source_table, entries.field_path, snapshot_entries.routing_scope)` with the fallback order above. Resolve unit ownership through `entry_unit_links`; never infer base characters from numeric ID prefixes. Add sibling examples only from explicit `aliases.json` mappings, omitting them when no mapping exists. For `CHANGED` entries, select the latest prior source version with an `APPROVED` revision; if absent, the latest with `REVIEWED`, then `DRAFTED`. Use that prior source's `key_text` and selected translation for `prev_key_text` and `prev_en`.

`batch create` groups by unit/category or `SHARED:<category>`, excludes entries already in `OPEN`/`REPAIR_NEEDED` batches, pins each entry's source version and context, and injects the voice card, filtered glossary, approved base-unit examples, UI budget, and change hints. Respect 80 entries and 12,000 JP code points per batch; permit small scopes/remainders below 30 and emit an over-12,000-character entry as a one-entry batch. Write manifests/prompts atomically; optional `--clipboard` uses guarded Win32 `ctypes`.

`batch import` first validates the whole payload, batch state, and every pin against the latest complete snapshot. Gate 1, pin-drift, and terminal batch-state errors write nothing, preserve `retry_count`, and return Exit 7 (payload/pin) or Exit 2 (state). Gate 2–7 failures are per-item: in one transaction, create `FAIL` revisions/reports for failed items, create `PASS` revisions and `DRAFTED` work for passing items, update batch item statuses, set `REPAIR_NEEDED`, and atomically write the failed-only repair prompt. Return Exit 7 with `artifacts.repair_prompt`. Retry imports 1 and 2 increment the counter; a third AI repair is refused with Exit 7 and leaves remaining failures `FLAGGED`. `--origin human` recovery revalidates all gates without incrementing or being blocked by the AI retry cap.

## Review, Seeding, and CLI Contracts

Every revision writer uses this provenance mapping:

- `batch import`: `(AI_DRAFT, GEMINI)`; `batch import --origin human`: `(HUMAN, HUMAN)`.
- `review import --role chatgpt|qwen|human` with `FIX`: `(AI_DRAFT, CHATGPT_QA)`, `(AI_DRAFT, QWEN_ESCALATION)`, or `(HUMAN, HUMAN)`.
- `tl seed`: `(PRICONNERE_SEED, SEEDER)`. Preserve legacy `seed-tl`'s DRAFTED workflow; it may add `SEEDER` provenance without changing its guards or state outcome.

`review import --input PATH --role chatgpt|qwen|human [--batch-id ID]` uses strict Gate 1 parsing and exact keys `{entry_id, decision, translation?, note?}`. Only `FIX` may contain `translation`, and it requires it. Reject unknown/duplicate IDs, entries in `UNTRANSLATED`/`NEEDS_RETRANSLATION`, missing selected revisions for the current snapshot, and already approved entries with Exit 2 before creating review events. `PASS` re-runs all seven gates on the current selected revision and current context/budget/glossary; success writes a PASS verdict and transitions to `REVIEWED`, failure records the report, transitions to `FLAGGED`, and returns Exit 7. `FIX` creates a revision and event; on failure, record a FAIL revision and event, flag that item, continue processing other valid items, commit all item outcomes atomically, then return Exit 7. Escalation and flag decisions record events and leave the item `FLAGGED`.

`approve` accepts exactly one target form: `--entry-id ID --source-version-id ID`, `--batch-id ID`, or `--import-run ID --clean-only --spot-check-note TEXT`. Reject blank spot-check notes with Exit 2. Single approval returns Exit 2 for illegal state and Exit 7 for stale context/non-PASS verdict, and records non-empty `approved_by` (default `"maintainer"`) and `approved_at`. Batch approval prevalidates all items; if any is not `REVIEWED`, fail atomically with Exit 2; if any context/verdict is invalid, fail atomically with Exit 7. Import-run approval promotes only current-snapshot, active, non-excluded `REVIEWED` rows whose selected revision belongs to that run, has origin `PRICONNERE_SEED`, verdict `PASS`, and current reviewed context. Skip `FLAGGED` and already `APPROVED` entries and report those counts explicitly; record a mandatory spot-check event in `state_events`.

`entry archive ENTRY_ID --reason TEXT` and `entry unarchive ENTRY_ID --reason TEXT` use audited presence transitions. Archived entries are excluded from batches, both seed commands, and `v_compiled`.

`tl seed [--snapshot-id ID] [--dry-run] [--recheck-drafted-seeds]` preserves Stage 3's `UNMANAGED`, unscoped-only matching, `EXCLUDE` skip, encoding and `%3D` hazard guards, and B/C/D/A collision preflight including the bounded Unicode regex worker for `r:`/`sr:` rules. If `external_files` has no rows for `root_kind='priconnere_tl'`, fail with Exit 2 and `EXTERNAL_INDEX_EMPTY`. Fingerprint sorted `(rel_path, file_sha256)` pairs for that root kind by hashing UTF-8 `rel_path<TAB>file_sha256<LF>` records. A clean unique candidate becomes `REVIEWED`; a unique candidate with a gate/guard anomaly gets a `FAIL` seed revision and becomes `FLAGGED`; ambiguous conflicting candidates are skipped with a run warning. Never approve from seeding. `--dry-run` performs no DB writes, inserts no `seed_runs` row, and returns `seed_run_id: null`. Applying a normal seed records mode `APPLY`; a recheck run records `RECHECK_APPLY`. Default eligibility is `UNTRANSLATED`/`NEEDS_RETRANSLATION`; `--recheck-drafted-seeds` only rechecks selected `PRICONNERE_SEED` drafts and creates a new revision linked to the run, updating `selected_revision_id`.

Exact CLI forms:

- `batch create [--snapshot-id ID] [--unit-id ID] [--category NAME] [--clipboard]`
- `batch import --batch-id ID --input PATH [--retry] [--origin ai|human]`
- `batch status [--batch-id ID]`
- `review import --input PATH --role chatgpt|qwen|human [--batch-id ID]`
- `approve` with one target form described above
- `entry archive|unarchive ENTRY_ID --reason TEXT`
- `tl seed [--snapshot-id ID] [--dry-run] [--recheck-drafted-seeds]`

`mimi status` retains every current summary key and adds Stage 4 batch, seed, review, and current `v_compiled` counts. All additions preserve the existing JSON envelope and exit mapping.

## Files and Verification Matrix

| Create or modify | Tests and acceptance mapping |
|---|---|
| **Create:** `src/mimi/state/migrations/0005_stage4_workflow_compiler.sql`; `src/mimi/workflow/{__init__,glossary_matcher,validator,batch_builder,clipboard_win,review,seed}.py`; `src/mimi/workflow/config/{routing_rules,glossary,aliases}.json`; matching root `config/{routing_rules,glossary,aliases}.json`; `schemas/ai_batch_response.v1.schema.json`; `schemas/batch_manifest.v1.schema.json` | `test_state_db.py`: upgrades from 0001/2/3/4, preserved existing revision data/origin CHECK, exact constraints/composite FKs, NULL `seed_run_id`, integrity and FK checks. |
| **Modify:** `src/mimi/state/db.py`, `src/mimi/state/transitions.py`, `src/mimi/delta/engine.py`, `src/mimi/cli.py`, `src/mimi/xuat/indexer.py`, `pyproject.toml`, `docs/CLI_CONTRACT.md` | `test_extract_delta.py`: context demotion and field clearing. `test_xuat_stage3.py`: latest-OK/current-snapshot `v_compiled`, each eligibility predicate, archived exclusion, and legacy seed behavior. |
| **Create tests:** `tests/unit/test_validator.py`, `test_glossary_matcher.py`, `test_batch_builder.py`, `test_review_workflow.py`, `test_tl_seed_stage4.py` | Validator mutation cases for all gates, clause-reordered numeric/unit Counter cases, compound magnitude boundaries, budgets, and locked glossary. Builder tests for actual schema joins, fallbacks, aliases, prior-version hints, active-batch exclusion, oversized singleton, and pin drift. Review/seed tests cover strict parsing, invalid Stage 3 PASS prevention, per-item atomicity, provenance, empty index, zero-write dry run, fingerprint, recheck, and never-approve. |
| **Modify tests:** `tests/unit/test_state_db.py`, `test_extract_delta.py`, `test_cli_envelope.py`, `test_xuat_stage3.py` | CLI subprocess matrix for exact flags, exit 2 vs 7, no-write rejects, partial import artifacts, human recovery, atomic batch approval, import-run spot-check/skip counts, archived exclusion, additive status keys, and valid envelopes for exits 0–8. |

No tests or implementation changes are performed in this planning step. During execution, run hygiene, Ruff, and pytest locally, then verify both Ubuntu and Windows CI jobs on the exact pushed head SHA. Keep `docs/RUNBOOK.md`, compiler, override workflow, TL audit, and closing Issue #11 in Slice 4B.
