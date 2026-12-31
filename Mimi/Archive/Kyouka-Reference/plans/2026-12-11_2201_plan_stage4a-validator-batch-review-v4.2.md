# Stage 4A — Plan v4.2: Final Execution Blueprint

- **Timestamp:** `2026-12-11 22:01 WIB` (`2026-12-11 15:01 UTC`)
- **Author / Drafter:** Codex (GPT-6 Luna), amended from Plan v4.1 following 3 independent adversarial audits (Fresh Gemini, GPT-6, Qwen)
- **Repository:** `ImaterialC/Leave-it-to-Mimi`
- **Issue:** `#11` (Slice 4A; Issue `#11` stays open for Slice 4B)
- **Target Branch:** `feat/stage4a-validator-batch-review` (Draft PR)
- **Base (`main`) SHA:** `9fada85761f9daf843f247c54bc9d78ebe6b0296`
- **Status:** Under Independent Verification (`Plan v4.2`)

---

## Summary

Implement Slice 4A for `ImaterialC/Leave-it-to-Mimi` from `main` at `9fada85761f9daf843f247c54bc9d78ebe6b0296`, on branch `feat/stage4a-validator-batch-review`. Open a Draft PR referencing Issue #11; leave #11 open for Slice 4B.

Preserve migrations `0001`–`0004` and the `0002` `revisions.origin` CHECK without rebuilding tables. Runtime dependencies remain Python 3.12 standard library only. Keep Stage 3 `seed-tl` behavior distinct from Stage 4 `tl seed`. Slice 4A adds the compiler-related schema and `v_compiled` view, but no compiler implementation, TL audit command, override CLI workflow, or `docs/RUNBOOK.md`.

## Migration, Policy, and State Integrity

Create `0005_stage4_workflow_compiler.sql` in this order: `seed_runs`; nullable `revisions` additions; nullable `entry_work` additions; `batches`; `batch_items`; `review_events`; `global_key_overrides`; `compile_runs`; `compile_items`; indexes; `v_compiled`. Add zero triggers.

- Use `INTEGER PRIMARY KEY AUTOINCREMENT` for `seed_runs.seed_run_id`, `batches.batch_id`, `review_events.review_id`, and `compile_runs.compile_id`. `seed_runs.mode` is `APPLY` or `RECHECK_APPLY`.
- Add nullable revision columns `validator_verdict` with `CHECK (validator_verdict IS NULL OR validator_verdict IN ('PASS','FAIL'))`, `validator_report_json`, `validator_policy_sha256`, constrained `agent_role` (`GEMINI`, `CHATGPT_QA`, `QWEN_ESCALATION`, `HUMAN`, `SEEDER`), and `seed_run_id INTEGER REFERENCES seed_runs(seed_run_id)` with NULL default. Preserve `origin` exactly.
- Add nullable `entry_work.reviewed_context_sha256`, `approved_by`, and `approved_at`.
- Specify `NOT NULL` for PK components, statuses, decisions, item order, hashes, and parent FKs. Keep `batches.unit_id` and `batch_items.revision_id` nullable. Add `batches.retry_count INTEGER NOT NULL DEFAULT 0 CHECK (retry_count >= 0 AND retry_count <= 2)`.
- Add `UNIQUE(batch_id, item_order)`, `CHECK (item_order >= 0)`, and `CHECK (status NOT IN ('PASSED','FAILED') OR revision_id IS NOT NULL)` on `batch_items`; include composite source-version and revision FKs. On `review_events`, add the source-version FK and nullable composite revision FK, plus `CHECK (decision NOT IN ('PASS','FIX','APPROVE') OR revision_id IS NOT NULL)` and reviewer-role check for `CHATGPT_QA`, `QWEN_ESCALATION`, or `HUMAN`.
- Require a nonblank `external_removal_path` for `REPLACE_EXTERNAL`. Keep `compile_runs.manifest_sha256` and `output_dir` nullable, with `CHECK (status != 'OK' OR (manifest_sha256 IS NOT NULL AND output_dir IS NOT NULL))`. Keep Issue #11 child-table columns and use transaction-level checks for snapshot-entry membership.
- Add `CREATE INDEX IF NOT EXISTS idx_state_events_entity ON state_events(entity_type, entity_id, event_id)`.

Set `LATEST_SCHEMA_VERSION = "0005"`. `v_compiled` uses the latest complete snapshot and `MAX(compile_id)` among `OK` runs for that snapshot. Join `entry_work` to compile items by both entry and source version. Require active, nonexcluded entries; approved workflow state; current source and reviewed context; selected revision equal to compile item revision; current compile-item context; and PASS validator verdict.

Load workflow configs from packaged `src/mimi/workflow/config/` by default, with `--config-dir PATH` override. Resolve the override through `reject_link_components`; load through fail-closed config handling with `in_place_quarantine=False` and Exit 6 on missing/invalid config. Reject duplicate JSON keys and non-finite constants using `object_pairs_hook` and `parse_constant`; use `allow_nan=False` only for `json.dumps`. Verify packaged configs match root mirrors byte-for-byte.

Compute `validator_policy_sha256` from canonical ASCII JSON containing only `(policy_version, gate4_allowlist, gate5_strictness_and_compounds, gate6_budgets, gate7_locked_glossary_terms)`. Exclude aliases, advisory glossary terms, and Slice 4B output templates. Approval checks the current policy hash; Slice 4B's future compile command must recheck it.

## Gates, Batches, Reviews, and Approval

**Gate 1** validates the whole payload before database writes. Enforce the 8 MiB raw-byte limit; strip one optional UTF-8 BOM only at byte offset zero before scanning; allow CRLF as outer JSON whitespace. Reject raw C1 controls and `Cf` format/bidi characters, duplicate keys at all depths, `NaN`/infinity, invalid or repeated fences, surrounding prose, wrong schemas, empty IDs/translations, and duplicate/unknown IDs. Initial batch imports require exact full-batch ID parity; retries and human recovery require exact failed-subset parity.

**Gate 2 and shared text handling:** Fix printf token extraction in `src/mimi/extract/db_text.py` to reject space-flagged `% [a-z]` followed by an ASCII letter while preserving `%ds`, `%d`, `%s`, `%%`, `{0}`, and `{{A}}`. Add `<br>`, `<br/>`, and `<br />` to the canonical Unity tokenizer in `src/mimi/xuat/tags.py`; `visible_len("<br>") == 0`. `mimi check-codec`, Gate 2, and Gate 6 use this same tokenizer. Keep exact Unity attribute parity and unmatched-brace rejection additive in `validator.py`; do not weaken Stage 3 tests.

**Gate 3** reuses `encode_xuat_line()` and enforces the same decoded-string hygiene for imports and seeding: nonempty/non-whitespace; reject CR, U+2028/U+2029, `Cc` except LF/TAB, `Cf`, and lone surrogates.

**Gate 4**, target translations only, blocks `U+3040–U+309F`, `U+30A0–U+30FF`, `U+3400–U+4DBF`, `U+4E00–U+9FFF`, `U+F900–U+FAFF`, `U+20000–U+2FA1F`, `U+30000–U+323AF`, `U+FF66–U+FF9F`, `U+3000–U+303F`, `U+31F0–U+31FF`, `U+FF01–U+FF65`, `U+1AFF0–U+1B16F`, `U+3200–U+33FF`, `U+1F200–U+1F2FF`, and `U+FFFD`. An exact-token/codepoint allowlist defaults empty and exempts punctuation/symbols only, never scripts or U+FFFD.

**Gate 5** strips tags/placeholders and retains placeholder-adjacent unit markers as `(None, kind)`. Normalize fullwidth digits, decimals, valid three-digit grouping, and compare a Counter of `(numeric_value, unit_or_percent_kind)` so clause order can change without losing value-to-unit binding. Use bidirectional unit aliases: seconds (`\u79d2`, `\u79d2\u9593`, `s`, `sec`, `secs`, `second`, `seconds`), turns (`\u30bf\u30fc\u30f3`, `turn`, `turns`), multipliers (`\u500d`, `x`, `\u00d7`, `times`, `-fold`), and percent (`%`, `\uff05`, `percent`, `pct`). Keep count (`\u56de` <-> `time`/`times`) separate from multiplier. Extract English ordinals (`1st`, `2nd`, `3rd`, `Nth`) against numeric ordinal forms ending in `\u756a\u76ee`. Convert supported numeric suffixes `\u5343`, `\u4e07`, and `\u5104`; when a compound cannot be converted deterministically, warn instead of hard-failing. Numeric policies are per field: hard-fail skill/action/mission mismatches and warn for profile/dialogue fields. Magnitude policy defaults to WARN with curated compound inclusions and field overrides; warn on unknown compounds. On `skill_data`/`skill_action`, omission of bare single-target `1` in cases such as `\uff11\u30ad\u30e3\u30e9`/`\uff11\u4f53` translated as "an enemy" is a warning. Same-kind clause swaps remain a ChatGPT QA responsibility.

**Gate 6** uses `visible_len`, with fallback order `(source_table, field_path, routing_scope)`, `(source_table, field_path, *)`, `(source_table, *, routing_scope)`, `(source_table, *, *)`, then 120. Explicitly map all 31 text-bearing tables in `routing_rules.json`: `caravan_dish`, `caravan_navi_comment`, `chara_story_status`, `daily_mission_data`, `dear_story_detail`, `emblem_data`, `enemy_comment_override`, `equipment_data`, `event_navi_comment`, `event_story_detail`, `ex_equipment_category`, `ex_equipment_data`, `item_data`, `quest_area_data`, `quest_data`, `room_item`, `room_item_detail`, `room_unit_comments`, `seven_navi_comment`, `seven_story_data`, `skill_action`, `skill_data`, `story_detail`, `tips`, `tower_story_detail`, `unique_equipment_data`, `unit_background`, `unit_comments`, `unit_data`, `unit_enemy_data`, and `unit_profile`. Configure realistic budgets for skill descriptions and `self_text`; warn on unmapped fields.

**Gate 7** masks matched source spans during longest-first glossary matching, collapses whitespace, and checks locked targets using case-insensitive ASCII lookaround boundaries. Support `accepted_targets` and `allow_plural`. Missing locked terms hard-fail; matched nonlocked terms warn.

Human waiver is allowed only for G5–G7 with `batch import --origin human` or `review import --role human`, a nonblank reason, and a waiver-token subset of `{G5,G6,G7}`. Reject AI-role or G1–G4 waivers with Exit 2. Apply waiver metadata only to entries where a waived gate actually failed. Persist report, review event, and state event atomically.

**Batch creation** reads actual `0002` columns. Derive category/budget from rules keyed by source table, field path, and routing scope. Deduplicate ownership with `SELECT DISTINCT snapshot_id, entry_id, unit_id`. Use explicit alias mappings for sibling examples; never infer numeric unit prefixes. Prior-version hints exclude the current source version and order by latest prior COMPLETE `snapshot_id DESC`, workflow priority `APPROVED > REVIEWED > DRAFTED`, `event_id DESC`, then `revision_id DESC`.

Eligibility is active, nonexcluded work in `UNTRANSLATED`, `NEEDS_RETRANSLATION`, `DRAFTED`, or `FLAGGED`; never select `REVIEWED`/`APPROVED`. Skip unencodable keys with a warning. Group scopes distinctly as `UNIT:<numeric unit_id>:<category>`, `SHARED:<category>`, and `GLOBAL:<category>`. Sort numeric unit IDs then category, with deterministic shared/global ordering. Enforce hard ceilings of 80 entries and 12,000 source `key_text` Unicode code points. Thirty entries is a target floor waived if adding the next entry exceeds 12,000 code points or the scope/remainder has fewer than 30. A single entry over 12,000 is emitted alone with an explicit warning. Support `--max-batches N`; when `--clipboard` creates multiple batches, copy only the first deterministic batch and warn about the rest.

Exclude entries already in current-snapshot `OPEN`/`REPAIR_NEEDED` batches and entries in current-snapshot `IMPORTED` batches where item status is `PASSED` and selected revision still equals the batch item revision. Reject noncurrent `--snapshot-id`. Keep generated prompts free of wall-clock timestamps. Stage files to temp, commit DB, then `os.replace`; batch status can regenerate artifacts after checking `prompt_sha256` and warning on config drift.

**Batch lifecycle and import matrix**

Add `batch cancel --batch-id ID --reason TEXT`, audited from `OPEN`, `REPAIR_NEEDED`, or `IMPORTED` to `CANCELLED`; mark pending/failed items `SKIPPED`.

Run all current-snapshot, pin, presence, policy, and workflow checks plus writes in one `BEGIN IMMEDIATE`. Validate snapshot-entry membership in that transaction. A superseded snapshot on import atomically cancels the batch, skips pending/failed items, then returns Exit 2. Out-of-band reviewed, approved, archived, removed, or excluded items become `SKIPPED` with warnings; never demote reviewed/approved work.

- `OPEN` + AI without `--retry` is the initial full-batch import at retry count 0. Passing items create PASS revisions, selected revisions, and DRAFTED work. Gate 2–7 failures create FAIL revisions linked only through `batch_items.revision_id`; do not alter entry-work state or selection.
- `REPAIR_NEEDED` + AI checks `retry_count >= 2` first and returns Exit 7 `RETRY_CAP_EXCEEDED` regardless of `--retry`. Below the cap, missing `--retry` is Exit 2 `RETRY_FLAG_REQUIRED`; with it, require exact failed-subset parity and increment count to 1 or 2. Retry 0/1 failures remain batch-item-only. Retry 2 failures set work `FLAGGED` with selected revision anchored to the FAIL revision; emit a human-resolution notice and no third repair prompt.
- `REPAIR_NEEDED` + human requires failed-subset parity, with or without `--retry`; it never checks/increments the AI cap. On passing recovery, when no pending/failed items remain, set `IMPORTED`.
- `IMPORTED`, `COMPLETED`, or `CANCELLED` imports return Exit 2 `BATCH_NOT_IMPORTABLE`; `--retry` outside `REPAIR_NEEDED` returns Exit 2.

Gate 1, pin, and state rejection writes no import results and leaves retry count unchanged. Gate 2–7 partial results commit valid and failed outcomes atomically, return Exit 7 with summary/warnings/errors and `artifacts.repair_prompt` when an AI repair remains. For final retry failure, provide the human-resolution notice instead. `batch status --regenerate-artifacts` stages generated files, verifies current prompt hash, and replaces atomically after read/validation.

## Review, Seeding, Approval, CLI, and Packaging

Revisions are append-only. On `review import PASS`, revalidate first. Reuse the selected revision only if verdict is PASS, policy hash is current, and no new waiver applies. Otherwise mint a new revision copying `target_text`, preserving `origin`, recording reviewer in `agent_role`, and storing refreshed verdict/report/policy/waiver; select it and reference it in `review_events`.

`review import --input PATH --role chatgpt|qwen|human [--batch-id ID]` uses strict JSON keys `{entry_id, decision, translation?, note?}`; require translation iff decision is `FIX`; reject `APPROVE`. Under `BEGIN IMMEDIATE`, reject inactive/excluded/approved/untranslated/needs-retranslation entries, missing selected revisions, and invalid batch membership. If batch is specified, require batch `IMPORTED` or `REPAIR_NEEDED`, current snapshot, matching pinned source/context, and non-SKIPPED item.

- `PASS`: On success reuse or mint a PASS revision as above, select it, transition/refresh `REVIEWED`, and update batch item revision/status/report when applicable. On failure mint/select a FAIL revision, transition to `FLAGGED`, record `review_events(decision='FLAG')`, and return Exit 7.
- `FIX`: On success mint/select PASS revision, transition to `REVIEWED`, record FIX; update the batch item to PASSED with the new revision and report, then change `REPAIR_NEEDED -> IMPORTED` once no pending/failed items remain. On failure mint/select FAIL revision, flag the item, record FIX; update batch item FAILED and batch to REPAIR_NEEDED; continue other rows and return Exit 7.
- `ESCALATE`/`FLAG`: record event, transition or stay FLAGGED, update associated item to FAILED and batch to REPAIR_NEEDED if needed; return Exit 0.
- For batch human waivers, write `review_events(reviewer_role='HUMAN', decision='PASS', note=waiver_summary)` only for items where a waived gate failed, alongside revision report and state event.

Provenance: batch AI `(AI_DRAFT,GEMINI)`; batch human `(HUMAN,HUMAN)`; ChatGPT FIX `(AI_DRAFT,CHATGPT_QA)`; Qwen FIX `(AI_DRAFT,QWEN_ESCALATION)`; human FIX `(HUMAN,HUMAN)`; Stage 4 seed `(PRICONNERE_SEED,SEEDER)`. Preserve Stage 3 `seed-tl`'s DRAFTED behavior.

`tl seed [--snapshot-id ID] [--dry-run] [--recheck-drafted-seeds] [--tl-root PATH]` is current-snapshot-only and scoped to `root_kind='priconnere_tl'`. Require `UNMANAGED` and unscoped candidates, skip `EXCLUDE`, retain encoding/`%3D` guards, and run B/C/D/A preflight including bounded Unicode regex processing. Empty indexed root returns Exit 2 `EXTERNAL_INDEX_EMPTY`. Hash sorted `(rel_path,file_sha256)` rows as UTF-8 tab-delimited LF records. Optional `--tl-root` reuses existing root/source/zip scanning logic and returns Exit 2 `TL_INDEX_STALE` on mismatch. Dry run performs zero database writes and returns `seed_run_id: null`.

For `APPLY`, only consider `UNTRANSLATED`/`NEEDS_RETRANSLATION`; a unique candidate passing guards and Gates 2–7 creates a run-linked PASS seed revision, selects it, transitions to REVIEWED with current context, and records state event. Structural guard failures skip with warning; unique Gate 2–7 failures create/select a run-linked FAIL revision and flag work; ambiguous candidates skip.

For `RECHECK_APPLY`, select only DRAFTED work whose selected revision has `origin='PRICONNERE_SEED'`, NULL verdict, and NULL seed run. Keep the old revision untouched. On pass create/select a new run-linked PASS revision and transition DRAFTED -> REVIEWED; on Gate 2–7 failure create/select FAIL and transition to FLAGGED. Apply Class D literal checks and per-candidate self-exclusion. If the external match disappeared or became ambiguous, leave the draft unchanged with warning.

Wrap batch create/cancel/import, review import, every approve form, archive/unarchive, and seed apply/recheck in `BEGIN IMMEDIATE`; recheck current snapshot and TL fingerprint inside the transaction. Use transition savepoints.

`approve` uses one mutually exclusive target form: single `--entry-id ID --source-version-id ID`, `--batch-id ID`, or `--import-run ID --clean-only --spot-check-note TEXT`; support `--approved-by TEXT` defaulting to `maintainer`. Every path requires active, nonexcluded current work, current reviewed context, PASS verdict, and current policy hash. `transition_work_state(..., to_state='APPROVED')` requires `expected_context_sha256` and `expected_policy_sha256`; illegal edge is Exit 2, stale context/verdict/policy is Exit 7.

- Single approval updates approval metadata and writes APPROVE review/state events.
- Batch approval requires `IMPORTED` and current snapshot. Mark passed items now archived/removed/excluded as SKIPPED with warnings. Approve only remaining PASSED items; assert selected revision equals batch revision and pins match current source/context. Any remaining item not REVIEWED is atomic Exit 2; stale pin, non-PASS, or stale policy is atomic Exit 7. All-SKIPPED returns Exit 0 no-op with counts; otherwise mark COMPLETED.
- Import-run approval requires existing run and nonblank note. Promote only eligible current REVIEWED rows selected to run-linked PRICONNERE_SEED PASS revisions with current context/policy. Skip/count flagged, already-approved, stale, and other ineligible rows; record mandatory spot-check event. Zero eligible returns Exit 0 with counts.

Add a structured `WorkflowValidationError`/command-result path for nonzero results with populated fields. Fix nested command labels, including parser errors when shared options precede nested commands. Replace unpaired surrogates recursively in envelope and plain output strings with a safe ASCII marker, then serialize JSON using `ensure_ascii=True`. Keep all `mimi status` summary keys and add batch, seed, review, and `v_compiled` counts.

Package `src/mimi/workflow/config/__init__.py` and JSON resources in the wheel. Extend hygiene to enforce strict ASCII only on the new workflow config mirrors and packaged configs, add `schemas` to Japanese-literal scanning, and expand the scan pattern to Gate 4 ranges. Preserve `config/adapters_derived_v1.json` as-is, including its existing non-ASCII section sign. For clipboard, use 64-bit-safe ctypes signatures, movable global memory, UTF-16LE plus terminator, reject embedded NUL, retry `OpenClipboard` boundedly, free memory only on failure, and return Exit 2 `PLATFORM_UNSUPPORTED` off Windows.

## Files and Verification

**Create:** `src/mimi/state/migrations/0005_stage4_workflow_compiler.sql`; `src/mimi/workflow/{__init__,glossary_matcher,validator,batch_builder,clipboard_win,review,seed}.py`; `src/mimi/workflow/config/{__init__.py,routing_rules.json,glossary.json,aliases.json}`; root mirrors `config/{routing_rules.json,glossary.json,aliases.json}`; schemas `ai_batch_response.v1.schema.json`, `batch_manifest.v1.schema.json`, `review_response.v1.schema.json`; tests `test_validator.py`, `test_glossary_matcher.py`, `test_batch_builder.py`, `test_review_workflow.py`, `test_tl_seed_stage4.py`, `test_clipboard_win.py`.

**Modify:** `src/mimi/extract/db_text.py`, `src/mimi/xuat/tags.py`, `src/mimi/state/db.py`, `src/mimi/state/transitions.py`, `src/mimi/delta/engine.py`, `src/mimi/xuat/indexer.py`, `src/mimi/xuat/collision.py`, `src/mimi/cli.py`, `src/mimi/exit_codes.py`, `src/mimi/config.py`, `pyproject.toml`, `scripts/check_repo_hygiene.py`, `docs/CLI_CONTRACT.md`; tests `test_state_db.py`, `test_extract_delta.py`, `test_cli_envelope.py`, `test_xuat_stage3.py`, `test_repo_hygiene.py`.

Map tests to upgrades from 0001–0004, preserved origin/no rebuild, all constraints/FKs/integrity checks, `v_compiled` predicates, Gate 1–7 mutations and policy hashing, batch sizing/order/import matrix/cancel/concurrency/artifact regeneration, review immutability/decision outcomes/waivers, seed APPLY/RECHECK/dry-run/fingerprint/root filtering, approval atomicity and pins, nested CLI labels and exits 0–8, wheel config loading, ASCII hygiene, Stage 3 non-regression, and Win32 clipboard ownership. Run hygiene, Ruff, pytest, then verify both Ubuntu and Windows CI on the exact pushed head SHA.
