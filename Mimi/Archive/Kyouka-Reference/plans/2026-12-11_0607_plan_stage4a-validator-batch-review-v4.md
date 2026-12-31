# Stage 4A — Plan v4: Final Pre-Execution Plan

- **Timestamp:** `2026-12-11 06:07 WIB` (`2026-12-10 23:07 UTC`)
- **Author / Drafter:** Codex (GPT-6 Luna), tempered against 3 independent adversarial audits (Fresh Gemini, GPT-6, Qwen) and Lead Gemini sign-off
- **Repository:** `ImaterialC/Leave-it-to-Mimi`
- **Issue:** `#11` (Slice 4A; Issue `#11` stays open for Slice 4B)
- **Target Branch:** `feat/stage4a-validator-batch-review` (Draft PR)
- **Base (`main`) SHA:** `9fada85761f9daf843f247c54bc9d78ebe6b0296`
- **Status:** **APPROVED FOR EXECUTION (Plan v4)**

---

## Summary

Implement Slice 4A on `feat/stage4a-validator-batch-review`, based on `main` at `9fada85761f9daf843f247c54bc9d78ebe6b0296`. Open a Draft PR referencing [Issue #11](https://github.com/ImaterialC/Leave-it-to-Mimi/issues/11); leave #11 open for Slice 4B.

Keep `0001`–`0004` unchanged and preserve the `0002` `revisions.origin` CHECK with no table rebuild. Keep Stage 3 `seed-tl`'s DRAFTED outcome and add the distinct Stage 4 `tl seed` workflow. Runtime remains Python 3.12 standard library only.

## Migration, State Machine, and Entry Lifecycle

Create migration `0005_stage4_workflow_compiler.sql` in this order: `seed_runs`; nullable `revisions` columns; nullable `entry_work` columns; `batches`; `batch_items`; `review_events`; `global_key_overrides`; `compile_runs`; `compile_items`; indexes; `v_compiled`.

- Declare `seed_run_id`, `batch_id`, and `compile_id` as `INTEGER PRIMARY KEY AUTOINCREMENT`. `seed_runs.mode` is `APPLY` or `RECHECK_APPLY`.
- Add nullable `revisions.validator_verdict` with `CHECK (validator_verdict IS NULL OR validator_verdict IN ('PASS','FAIL'))`, `validator_report_json`, `validator_policy_sha256`, `agent_role` constrained to `GEMINI`, `CHATGPT_QA`, `QWEN_ESCALATION`, `HUMAN`, or `SEEDER`, and `seed_run_id INTEGER REFERENCES seed_runs(seed_run_id)` with NULL default. Leave `origin` and its existing CHECK untouched.
- Add nullable `entry_work.reviewed_context_sha256`, `approved_by`, and `approved_at`.
- Specify `NOT NULL` on all PK components, statuses, decisions, item order, hashes, and parent FKs; keep `batch_items.revision_id` nullable. Add `UNIQUE(batch_id, item_order)`, `CHECK(item_order >= 0)`, and `CHECK(status NOT IN ('PASSED','FAILED') OR revision_id IS NOT NULL)` to `batch_items`. Add its composite source-version and revision FKs. Add `batches.unit_id INTEGER REFERENCES units(unit_id)` as nullable.
- Constrain `review_events.reviewer_role` to `CHATGPT_QA`, `QWEN_ESCALATION`, or `HUMAN` and include composite FK `(source_version_id, entry_id) REFERENCES source_versions(source_version_id, entry_id)` alongside the nullable composite revision FK. Require a nonblank `external_removal_path` when `global_key_overrides.resolution_mode='REPLACE_EXTERNAL'`. Use the Issue #11 enum checks for the remaining statuses and decisions.
- Define `v_compiled` selecting `MAX(compile_id) WHERE status = 'OK' AND snapshot_id = (SELECT MAX(snapshot_id) FROM master_snapshots WHERE status = 'COMPLETE')` with explicit composite join `ew.entry_id = ci.entry_id AND ew.source_version_id = ci.source_version_id` and all 7 eligibility predicates (`ACTIVE`, non-`EXCLUDE`, `APPROVED`, matching `source_version_id`, `reviewed_context_sha256`, `selected_revision_id`, `ci.context_sha256`, and `validator_verdict = 'PASS'`).
- Set `LATEST_SCHEMA_VERSION = "0005"`; do not rebuild tables or edit prior migrations.

Compute `validator_policy_sha256` as SHA-256 over canonical ASCII JSON containing the validated routing, glossary, and alias configs plus a fixed validator-policy version string. All writer paths persist that hash; approval requires it to equal the currently loaded policy hash.

In `transitions.py`, permit audited self-transitions only for `DRAFTED`, `REVIEWED`, and `FLAGGED`; continue to reject `APPROVED -> APPROVED` and `DRAFTED -> APPROVED`.

- `REVIEWED` requires a selected revision with `validator_verdict='PASS'`, sets `context_sha256` and `reviewed_context_sha256` to the current snapshot context, and clears approval fields.
- `APPROVED` requires the prior state to be `REVIEWED`, selected revision PASS plus current policy hash, an asserted matching `reviewed_context_sha256` (never overwrite it), and nonblank approver and timestamp.
- Any transition to `UNTRANSLATED`, `NEEDS_RETRANSLATION`, `DRAFTED`, or `FLAGGED` clears reviewed context and approval fields.
- `CONTEXT_CHANGED` preserves the existing `DRAFTED` demotion and selected revision behavior for reviewed/approved work, clears review/approval metadata, updates `context_sha256`, and records the event. Other work states retain their state while stale metadata is cleared.

Require nonblank `--reason` for archive and unarchive. Unarchive runs under `BEGIN IMMEDIATE`, requires a latest COMPLETE snapshot containing the entry or returns Exit 2 `ENTRY_ABSENT_IN_CURRENT_SNAPSHOT`, transitions `ARCHIVED -> ACTIVE`, and creates missing current-version work as `UNTRANSLATED`. If existing work is `REVIEWED`/`APPROVED` and either context differs from current (including NULL reviewed context), demote to `DRAFTED` with reason `UNARCHIVE_CONTEXT_DRIFT`, update context, and clear review/approval metadata.

## Validator, Batch, Review, and Seed Contracts

**Seven gates.** Gate 1 validates the entire payload before writes: one optional complete outer JSON fence; maximum 8 MiB; nested duplicate-key rejection; reject `NaN`/infinity, lone surrogates, NUL, C0/C1 controls other than LF/TAB, CR, U+2028, and U+2029; reject prose, multiple/invalid fences, wrong schema keys, empty required strings, duplicate/unknown IDs. Initial imports require exact batch ID parity; repair imports require exact failed-subset parity. Gate 2 stays additive in `validator.py` and leaves Stage 3 `tags.py` untouched: enforce placeholder multiset, balanced tags, exact Unity tag/attribute parity, `<br>` handling, reject stray braces, and avoid `% is`/`% us` printf false positives. Gate 3 reuses `encode_xuat_line()` plus a Unicode `Cc` check allowing only LF/TAB.

Gate 4 blocks the previously specified Hiragana, Katakana, Kanji, halfwidth Katakana, and U+FFFD ranges, plus U+3000–U+303F, U+31F0–U+31FF, U+FF01–U+FF65, U+1AFF0–U+1B16F, and U+30000–U+323AF. An exact-token/codepoint allowlist defaults empty and exempts allowed punctuation/symbols only; it never exempts script ranges or U+FFFD.

Gate 5 strips tags and placeholders before numeric extraction, while first preserving placeholder-adjacent unit markers such as `{0}%` as `(None, "%")`. Normalize fullwidth digits, decimals, valid three-digit thousands grouping, and unit synonyms (`\u79d2`/`\u79d2\u9593` -> `s`, `\u30bf\u30fc\u30f3` -> `turn`, `\u500d` -> `x`, `%`/`\uff05` -> `%`; bare counters are dimensionless). Compare `Counter[(Decimal|None, unit_or_percent_kind)]`, preserving value-to-kind binding and ignoring clause order. Configure numeric and magnitude strictness per `(source_table, field_path)` in `routing_rules.json`: hard-fail skill/action/mission numeric mismatches, warn for profile/dialogue fields such as `unit_profile.birth_month`; make magnitude strictness configurable too. Match JP magnitude terms longest-first with configured compound inclusions/exclusions; warn when an unknown compound containing magnitude kanji is skipped. Same-kind clause swaps remain a ChatGPT QA responsibility.

Gate 6 uses `visible_len`, default budget 120 after the existing exact-field/category fallback, with realistic explicit budgets for skill descriptions and `self_text`; warn on unmapped fields. Gate 7 masks matched JP spans during longest-first matching, collapses whitespace, applies ASCII lookaround word boundaries, supports `accepted_targets` and `allow_plural`, and warns for matched nonlocked terms.

Allow an audited human waiver for Gates 5–7 only with `batch import --origin human` or `review import --role human`, plus nonblank `--waive-reason`. Reject waivers for Gates 1–4 and all AI roles. Persist waived gate IDs/reason in revision report, review event, and state event; waived Gate 5–7 findings become explicit warnings in the PASS report.

**Batch construction and lifecycle.** Derive category and UI budget from routing rules keyed by source table, field path, and routing scope with deterministic fallback. Use only actual `0002` columns; deduplicate ownership with `SELECT DISTINCT snapshot_id, entry_id, unit_id`. Use explicit alias mappings for costume/base-unit examples; never infer numeric prefixes. Prior-version hints use chronological work/event history excluding the current source version, honoring the immediately prior snapshot and `REVERTED_TO_PRIOR_SOURCE_VERSION`; use timestamps and deterministic tie-breaks, not numeric source-version order.

Eligibility is active, nonexcluded work in `UNTRANSLATED`, `NEEDS_RETRANSLATION`, `DRAFTED`, or `FLAGGED`; never include `REVIEWED`/`APPROVED`. Skip unencodable keys with warnings. Group scopes distinctly as `UNIT:<unit_id>:<category>`, `SHARED:<category>`, and `GLOBAL:<category>`. Support positive `--max-batches N`; create in deterministic scope order. If `--clipboard` creates multiple batches, copy only the first deterministic batch and warn which remaining packs were not copied. Batch exclusion is only for open/repair batches on the current snapshot. Reject noncurrent `--snapshot-id` for create and `tl seed`.

Add `batch cancel --batch-id ID --reason TEXT`, audited only from `OPEN`/`REPAIR_NEEDED` to `CANCELLED`, marking remaining `PENDING`/`FAILED` items `SKIPPED`.

State graph: create `OPEN`, retry count 0; clean import -> `IMPORTED`; partial import -> `REPAIR_NEEDED`. AI `--retry` increments count to 1 or 2. If retry 2 still fails, mark remaining work `FLAGGED`, emit no third repair prompt, and return a human-resolution notice. Refuse any third AI import with Exit 7. Human-origin recovery reruns all gates without incrementing or observing the AI cap; once all remaining items pass, set `IMPORTED`. Successful `approve --batch-id` sets `COMPLETED`. If import finds a superseded snapshot, atomically cancel the batch, skip pending/failed items, and return Exit 2.

Run snapshot, pin, presence, policy, workflow-state rechecks, and DB writes under one `BEGIN IMMEDIATE`, using transition savepoints. On import, out-of-band entries now reviewed, approved, archived, removed, or excluded become `SKIPPED` with warnings; never demote reviewed/approved work. Gate 1, pin, and state failures write no import results. Gate 2–7 partial failures commit valid and failed item outcomes together, return Exit 7 with populated summary/warnings/errors and `artifacts.repair_prompt`. Stage prompt to a temporary file, commit DB, then `os.replace`; DB remains authoritative and `batch status` can regenerate missing artifacts.

**Review, seed, approvals, and CLI.** Strictly validate review JSON (`entry_id`, `decision`, optional `translation`/`note`), reject `APPROVE` as a review-import decision, allow translation only for `FIX`, require active entries, current selected revision, and batch membership when `--batch-id` is supplied. Reject untranslated/needs-retranslation, missing current selected revision, or approved entries with Exit 2. `PASS` reruns all gates and current policy; `FIX` creates a new revision and selects it on pass. Both pass paths transition to `REVIEWED` and write review events. Failure writes a FAIL verdict/report, transitions to `FLAGGED`, records the event, and returns Exit 7. Mixed outcomes persist atomically while valid items are preserved. A passing FIX for a batch item updates `batch_items` from `FAILED` to `PASSED`.

Provenance mapping: batch AI -> `(AI_DRAFT,GEMINI)`; batch human -> `(HUMAN,HUMAN)`; ChatGPT FIX -> `(AI_DRAFT,CHATGPT_QA)`; Qwen FIX -> `(AI_DRAFT,QWEN_ESCALATION)`; human FIX -> `(HUMAN,HUMAN)`; Stage 4 seed -> `(PRICONNERE_SEED,SEEDER)`. Legacy `seed-tl` keeps its DRAFTED semantics and Stage 3 guards.

`approve` accepts exactly one of `--entry-id ID --source-version-id ID`, `--batch-id ID`, or `--import-run ID --clean-only --spot-check-note TEXT`; support `--approved-by TEXT` defaulting to `maintainer`. All modes require active, nonexcluded current-snapshot work, current context, PASS verdict, and current policy hash, and write `review_events(decision='APPROVE')` alongside `state_events`. Single approval returns Exit 2 for illegal state or Exit 7 for stale context/verdict/policy. Batch approval prevalidates every item and fails atomically with Exit 2 if any is not REVIEWED or Exit 7 for stale/non-PASS/policy mismatch. Import-run approval promotes only current active nonexcluded REVIEWED rows whose selected revision belongs to that run, is `PRICONNERE_SEED`, PASS, and current-context/policy. Require nonblank spot-check note; skip and count flagged/already-approved/stale/noneligible rows; write mandatory spot-check state event. A valid run with no eligible rows is an Exit 0 no-op with counts; unknown run ID is Exit 2.

`tl seed` is root-scoped to `external_files.root_kind='priconnere_tl'`, only accepts the current snapshot, and fails Exit 2 `EXTERNAL_INDEX_EMPTY` if that root has no indexed files. `--dry-run` makes zero DB writes, creates no seed run, and returns `seed_run_id: null`. Fingerprint sorted `(rel_path,file_sha256)` pairs as UTF-8 tab-separated records with LF. Optional `--tl-root` must match that fingerprint or fail closed. Reuse a shared read-only Stage 3 candidate/collision helper for both seed commands, without invoking persistence from dry-run. Structural Stage 3 guards skip with warnings; unique clean candidates passing all gates become REVIEWED; unique candidates failing a gate become FAIL revisions/FLAGGED; ambiguous conflicts are skipped. `--recheck-drafted-seeds` only selects existing Stage 3 `PRICONNERE_SEED` drafts, excludes them from the existing-Mimi self-collision set, applies Class D literal checks, and creates a new run-linked revision on successful recheck. If the external match disappeared or became ambiguous, leave the draft unchanged and warn.

CLI forms:

- `batch create [--snapshot-id ID] [--unit-id ID] [--category NAME] [--max-batches N] [--clipboard]`
- `batch import --batch-id ID --input PATH [--retry] [--origin ai|human] [--waive-gates G5,G6,G7 --waive-reason TEXT]`
- `batch status [--batch-id ID]`; `batch cancel --batch-id ID --reason TEXT`
- `review import --input PATH --role chatgpt|qwen|human [--batch-id ID] [--waive-gates ... --waive-reason TEXT]`
- `approve` with one target form above; `entry archive|unarchive ENTRY_ID --reason TEXT`
- `tl seed [--snapshot-id ID] [--dry-run] [--recheck-drafted-seeds] [--tl-root PATH]`

Fix nested command labels for all new two-word commands and register machine-readable error codes. Add structured `ValidationError` Exit 7 results so partial imports emit `ok=false`, populated summary/warnings/errors/artifacts. Escape/sanitize AI-derived strings in details and emit envelopes with surrogate-safe ASCII JSON. `mimi status` retains all existing summary keys and adds Stage 4 counts.

## Files and Verification Matrix

| Files | Verification |
|---|---|
| **Create:** `src/mimi/state/migrations/0005_stage4_workflow_compiler.sql`; `src/mimi/workflow/{__init__,glossary_matcher,validator,batch_builder,clipboard_win,review,seed}.py`; `src/mimi/workflow/config/__init__.py` + `src/mimi/workflow/config/{routing_rules,glossary,aliases}.json`; matching root `config/{routing_rules,glossary,aliases}.json`; `schemas/{ai_batch_response.v1,batch_manifest.v1,review_response.v1}.schema.json` | Migration upgrades from 0001–0004, preserved origin CHECK/no rebuild, exact constraints/composite FKs, policy hash, integrity and FK checks. JSON schema, package load, ASCII and mirror parity tests. |
| **Modify:** `src/mimi/state/{db,transitions}.py`, `src/mimi/delta/engine.py`, `src/mimi/xuat/{indexer,collision}.py`, `src/mimi/cli.py`, `src/mimi/exit_codes.py`, `src/mimi/config.py`, `pyproject.toml`, `scripts/check_repo_hygiene.py`, `docs/CLI_CONTRACT.md` | Transition/self-transition/unarchive reconciliation tests; root-scoped zero-write seed and regex collision tests; nested labels, surrogate-safe envelopes, exit 2 vs 7 and structured partial results; wheel config loading and fail-closed errors; strict ASCII hygiene. |
| **Create tests:** `tests/unit/test_validator.py`, `tests/unit/test_glossary_matcher.py`, `tests/unit/test_batch_builder.py`, `tests/unit/test_review_workflow.py`, `tests/unit/test_tl_seed_stage4.py`, `tests/unit/test_clipboard_win.py` | All seven gate mutation cases including controls/surrogates, tag attributes, numeric/unit Counters, compounds, policy strictness, budgets and glossary; waiver authorization/audit; SQL deduplication/scope keys/chronological diff hints; batch cancel/retry/concurrency/skip/artifact recovery; review/approve/seed states and provenance; clipboard 64-bit `ctypes` guard and memory handling. |
| **Modify tests:** `tests/unit/test_state_db.py`, `tests/unit/test_extract_delta.py`, `tests/unit/test_cli_envelope.py`, `tests/unit/test_xuat_stage3.py`, `tests/unit/test_repo_hygiene.py` | Migration/view predicate matrix; context drift and unarchive; all CLI forms and 0–8 envelopes; Stage 3 compatibility and 7-Gate seed guards; strict ASCII checks. |

Keep compiler implementation, TL audit command, override CLI workflow, `docs/RUNBOOK.md`, and Issue #11 closure in Slice 4B. After implementation, run hygiene, Ruff, pytest, and verify both Ubuntu and Windows CI on the exact pushed SHA.
