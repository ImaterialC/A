# Stage 4A — Plan v4.3: Final Zero-Loss Execution Blueprint

- **Timestamp:** `2026-12-11 22:25 WIB` (`2026-12-11 15:25 UTC`)
- **Maintainer / Synthesis:** Consolidated from Codex Plan v4.2 + verbatim restoration of dropped Plan v4.1 contracts + surgical closure of all P0/P1/P2 findings from the three v4.2 adversarial audits (Fresh Gemini, GPT-6, Qwen)
- **Repository:** `ImaterialC/Leave-it-to-Mimi`
- **Issue:** `#11` (Slice 4A; Issue `#11` stays open for Slice 4B)
- **Target Branch:** `feat/stage4a-validator-batch-review` (Draft PR)
- **Base (`main`) SHA:** `9fada85761f9daf843f247c54bc9d78ebe6b0296`
- **Status:** **APPROVED FOR EXECUTION (Plan v4.3 — Self-Contained, Zero-Loss)**

---

## 1. Summary & Scope Fence

Implement Slice 4A for `ImaterialC/Leave-it-to-Mimi` from `main` at `9fada85761f9daf843f247c54bc9d78ebe6b0296` on branch `feat/stage4a-validator-batch-review`. Open a **Draft PR** referencing [Issue #11](https://github.com/ImaterialC/Leave-it-to-Mimi/issues/11); leave `#11` open for Slice 4B.

- Preserve migrations `0001`–`0004` and the `0002_workflow.sql` `revisions.origin` CHECK (`IN ('HUMAN','AI_DRAFT','PRICONNERE_SEED','IMPORT')`) with **zero table rebuilds**.
- Runtime dependencies remain **Python 3.12 standard library only** (`ADR-0010`).
- Preserve Stage 3 `mimi seed-tl` DRAFTED semantics; add the distinct Stage 4 `mimi tl seed` workflow (`ADR-0006`).
- Preserve Stage 2 `src/mimi/extract/relations.py` (`context_json` stays frozen; do NOT modify `relations.py`).
- Slice 4A delivers schema `0005` + `v_compiled`, 7-Gate validator, batch builder/import/cancel/status, review import, sole human `approve`, `entry archive/unarchive`, Stage 4 `tl seed`, wheel-packaged configs, Win32 clipboard helper, and updated `CLI_CONTRACT.md`. Keep compiler implementation, `tl audit`, override CLI workflow, `docs/RUNBOOK.md`, and closing Issue `#11` in Slice 4B.

---

## 2. Migration `0005`, `v_compiled`, and Policy Digest

Create `src/mimi/state/migrations/0005_stage4_workflow_compiler.sql` in exact dependency order: `seed_runs` -> `ALTER TABLE revisions` -> `ALTER TABLE entry_work` -> `batches` -> `batch_items` -> `review_events` -> `global_key_overrides` -> `compile_runs` -> `compile_items` -> indexes -> `v_compiled`. Add **zero SQLite triggers**.

### Exact DDL Constraints

- **Primary Keys (`INTEGER PRIMARY KEY AUTOINCREMENT`):** `seed_runs.seed_run_id`, `batches.batch_id`, `review_events.review_id`, `compile_runs.compile_id`.
- **`seed_runs`:** `mode TEXT NOT NULL CHECK (mode IN ('APPLY','RECHECK_APPLY'))`, `snapshot_id INTEGER NOT NULL REFERENCES master_snapshots(snapshot_id)`, `tl_fingerprint_sha256 TEXT NOT NULL`, `created_at TEXT NOT NULL`, `summary_json TEXT NOT NULL`.
- **`ALTER TABLE revisions` (nullable additions; preserve `origin` untouched):**
  - `validator_verdict TEXT CHECK (validator_verdict IS NULL OR validator_verdict IN ('PASS','FAIL'))`
  - `validator_report_json TEXT`
  - `validator_policy_sha256 TEXT`
  - `agent_role TEXT CHECK (agent_role IS NULL OR agent_role IN ('GEMINI','CHATGPT_QA','QWEN_ESCALATION','HUMAN','SEEDER'))`
  - `seed_run_id INTEGER REFERENCES seed_runs(seed_run_id)` (NULL default)
- **`ALTER TABLE entry_work` (nullable additions):** `reviewed_context_sha256 TEXT`, `approved_by TEXT`, `approved_at TEXT`.
- **`batches`:** `snapshot_id INTEGER NOT NULL REFERENCES master_snapshots(snapshot_id)`, `scope_key TEXT NOT NULL`, `unit_id INTEGER REFERENCES units(unit_id)` (nullable), `status TEXT NOT NULL CHECK (status IN ('OPEN','IMPORTED','REPAIR_NEEDED','COMPLETED','CANCELLED'))`, `retry_count INTEGER NOT NULL DEFAULT 0 CHECK (retry_count >= 0 AND retry_count <= 2)`, `prompt_sha256 TEXT NOT NULL`, `manifest_path TEXT NOT NULL`, `created_at TEXT NOT NULL`, `updated_at TEXT NOT NULL`.
- **`batch_items`:** `batch_id INTEGER NOT NULL REFERENCES batches(batch_id)`, `entry_id TEXT NOT NULL`, `source_version_id INTEGER NOT NULL`, `context_sha256 TEXT NOT NULL`, `item_order INTEGER NOT NULL CHECK (item_order >= 0)`, `status TEXT NOT NULL CHECK (status IN ('PENDING','PASSED','FAILED','SKIPPED'))`, `revision_id INTEGER` (nullable), `validation_report_json TEXT`, `PRIMARY KEY (batch_id, entry_id)`, `UNIQUE (batch_id, item_order)`, `CHECK (status NOT IN ('PASSED','FAILED') OR revision_id IS NOT NULL)`, `FOREIGN KEY (source_version_id, entry_id) REFERENCES source_versions(source_version_id, entry_id)`, `FOREIGN KEY (revision_id, entry_id, source_version_id) REFERENCES revisions(revision_id, entry_id, source_version_id)`.
- **`review_events`:** `review_id INTEGER PRIMARY KEY AUTOINCREMENT`, `entry_id TEXT NOT NULL`, `source_version_id INTEGER NOT NULL`, `revision_id INTEGER` (nullable), `reviewer_role TEXT NOT NULL CHECK (reviewer_role IN ('CHATGPT_QA','QWEN_ESCALATION','HUMAN'))`, `decision TEXT NOT NULL CHECK (decision IN ('PASS','FIX','ESCALATE','FLAG','APPROVE'))`, `note TEXT`, `created_at TEXT NOT NULL`, `CHECK (decision NOT IN ('PASS','FIX','APPROVE') OR revision_id IS NOT NULL)`, `FOREIGN KEY (source_version_id, entry_id) REFERENCES source_versions(source_version_id, entry_id)`, `FOREIGN KEY (revision_id, entry_id, source_version_id) REFERENCES revisions(revision_id, entry_id, source_version_id)`.
- **`global_key_overrides`:** `resolution_mode TEXT NOT NULL CHECK (resolution_mode IN ('REPLACE_EXTERNAL','ADOPT_EXTERNAL'))`, `CHECK (resolution_mode != 'REPLACE_EXTERNAL' OR (external_removal_path IS NOT NULL AND length(trim(external_removal_path)) > 0))`, plus Issue `#11` columns and FKs.
- **`compile_runs`:** `compile_id INTEGER PRIMARY KEY AUTOINCREMENT`, `snapshot_id INTEGER NOT NULL REFERENCES master_snapshots(snapshot_id)`, `status TEXT NOT NULL CHECK (status IN ('OK','BLOCKED','FAILED'))`, `tl_fingerprint_sha256 TEXT`, `manifest_sha256 TEXT`, `output_dir TEXT`, `summary_json TEXT NOT NULL`, `created_at TEXT NOT NULL`, `CHECK (status != 'OK' OR (manifest_sha256 IS NOT NULL AND length(trim(manifest_sha256)) > 0 AND output_dir IS NOT NULL AND length(trim(output_dir)) > 0))`.
- **`compile_items`:** `compile_id INTEGER NOT NULL REFERENCES compile_runs(compile_id)`, `entry_id TEXT NOT NULL`, `source_version_id INTEGER NOT NULL`, `revision_id INTEGER NOT NULL`, `context_sha256 TEXT NOT NULL`, `output_path TEXT NOT NULL`, `key_text TEXT NOT NULL`, `en_text TEXT NOT NULL`, `emitted_en_sha256 TEXT NOT NULL`, `PRIMARY KEY (compile_id, entry_id)`, `FOREIGN KEY (source_version_id, entry_id) REFERENCES source_versions(source_version_id, entry_id)`, `FOREIGN KEY (revision_id, entry_id, source_version_id) REFERENCES revisions(revision_id, entry_id, source_version_id)`.
- **Indexes:** Supporting Stage 4 indexes (`batches(status, snapshot_id)`, `batch_items(batch_id, status)`, `review_events(entry_id, source_version_id, created_at)`, `revisions(seed_run_id)`, `compile_runs(snapshot_id, status, compile_id)`, `compile_items(compile_id)`, `seed_runs(snapshot_id, created_at)`) PLUS `CREATE INDEX IF NOT EXISTS idx_state_events_entity ON state_events(entity_type, entity_id, event_id);`.
- **Snapshot-entry membership:** Keep Issue `#11` child-table columns; enforce snapshot-entry membership atomically inside `BEGIN IMMEDIATE` transactions.

### `LATEST_SCHEMA_VERSION` and `v_compiled`

- Set `LATEST_SCHEMA_VERSION = "0005"` in `src/mimi/state/db.py` (update Stage 3 strict table-set and schema-version expectations in `test_state_db.py` and `test_cli_envelope.py`).
- `v_compiled` selects `MAX(compile_id)` where `status = 'OK'` AND `snapshot_id = (SELECT MAX(snapshot_id) FROM master_snapshots WHERE status = 'COMPLETE')`, ignoring newer `BLOCKED`/`FAILED` runs. Join `entry_work` on **both** `ew.entry_id = ci.entry_id AND ew.source_version_id = ci.source_version_id`. Require all 7 predicates: `e.presence = 'ACTIVE'`, `e.compile_policy != 'EXCLUDE'`, `ew.workflow_state = 'APPROVED'`, `ew.source_version_id = se.source_version_id`, `ew.reviewed_context_sha256 = se.context_sha256`, `ew.selected_revision_id = ci.revision_id`, `ci.context_sha256 = se.context_sha256`, and `r.validator_verdict = 'PASS'`. Document that `v_compiled` reflects last-compiled eligibility for the current snapshot and Slice 4B `compile` re-verifies current `validator_policy_sha256`.

### Workflow Config Loading & `validator_policy_sha256`

- Load workflow configs (`routing_rules.json`, `glossary.json`, `aliases.json`) from packaged `src/mimi/workflow/config/` by default, with `--config-dir PATH` override (documenting in `CLI_CONTRACT.md` that approving under an override config pins that override's policy hash).
- Route `--config-dir` through `reject_link_components` and `load_json_config(..., in_place_quarantine=False)`. Reject duplicate JSON keys (`object_pairs_hook`) and non-finite constants (`parse_constant`) in `config.py`, catching raised `ValueError` and mapping to `CorruptConfigError` (Exit 6). Use `allow_nan=False` only on `json.dumps`.
- Compute `validator_policy_sha256` as SHA-256 over canonical ASCII JSON (`sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False`) containing strictly `(validator_code_version, policy_version, gate4_allowlist, gate5_strictness_and_compounds, gate6_budgets, gate7_locked_glossary_terms)` from `routing_rules.json` and `glossary.json`. Exclude `aliases.json`, non-locked advisory glossary entries, and Slice 4B output path templates. Mandate bumping `validator_code_version` on any validator behavior change.

---

## 3. State Machine (`transitions.py`), `CONTEXT_CHANGED`, and `entry archive/unarchive`

- In `src/mimi/state/transitions.py`, permit audited self-transitions ONLY for `DRAFTED -> DRAFTED`, `REVIEWED -> REVIEWED`, and `FLAGGED -> FLAGGED` (recording `state_events`). Continue to reject `APPROVED -> APPROVED` and `DRAFTED -> APPROVED` with Exit 2 (`IllegalStateTransitionError`).
- Declarative metadata ownership in `transition_work_state()`:
  - **`to_state == 'REVIEWED'`:** require `selected_revision_id` has `validator_verdict = 'PASS'`; set both `context_sha256` and `reviewed_context_sha256` to current snapshot context; unconditionally clear `approved_by = NULL, approved_at = NULL`.
  - **`to_state == 'APPROVED'`:** require `from_state == 'REVIEWED'` (else Exit 2 `IllegalStateTransitionError`); require mandatory `expected_context_sha256` and `expected_policy_sha256` plus nonblank `approved_by` and `approved_at`; **assert** (NEVER overwrite) `reviewed_context_sha256 == expected_context_sha256`, `selected_revision.validator_verdict == 'PASS'`, and `selected_revision.validator_policy_sha256 == expected_policy_sha256` (raising Exit 7 `WorkflowValidationError` on staleness/verdict/policy mismatch).
  - **Any other `to_state` (`UNTRANSLATED`, `NEEDS_RETRANSLATION`, `DRAFTED`, `FLAGGED`):** unconditionally clear `reviewed_context_sha256 = NULL, approved_by = NULL, approved_at = NULL`.
- **`delta/engine.py` (`CONTEXT_CHANGED`):** Keep existing `REVIEWED`/`APPROVED -> DRAFTED` demotion (retaining `selected_revision_id`) and update `context_sha256`, while clearing `reviewed_context_sha256 = NULL, approved_by = NULL, approved_at = NULL` across **both** the demoted branch and the non-demoted raw-UPDATE branch, recording the `state_events` row. (Update existing Stage 2 tests in `tests/unit/test_extract_delta.py` that transition to `APPROVED` to provide Stage 4 PASS revision/policy/approver metadata without weakening Stage 2 assertions.)
- **`entry archive ENTRY_ID --reason TEXT` & `entry unarchive ENTRY_ID --reason TEXT`:**
  - Require nonblank `--reason` on both commands (Exit 2). Run inside `BEGIN IMMEDIATE` using audited `transition_entry_presence`.
  - `entry archive`: transitions `ACTIVE`/`REMOVED -> ARCHIVED` (reject already `ARCHIVED` via `transition_entry_presence`, Exit 2). `ARCHIVED` entries are excluded from `batch create`, `seed-tl`, `tl seed`, and `v_compiled`.
  - `entry unarchive`: require latest `COMPLETE` snapshot to contain `entry_id` or return Exit 2 `ENTRY_ABSENT_IN_CURRENT_SNAPSHOT`. Transition `ARCHIVED -> ACTIVE`. If current-version `entry_work` is missing, insert it as `UNTRANSLATED` with current `context_sha256`. Reconcile `entry_work.context_sha256` to the current snapshot context for **all** workflow states:
    - If `workflow_state IN ('REVIEWED', 'APPROVED')` and (`reviewed_context_sha256 IS NULL` or `reviewed_context_sha256 != current_ctx` or `context_sha256 != current_ctx`): demote to `DRAFTED` (`reason="UNARCHIVE_CONTEXT_DRIFT"`), update `context_sha256 = current_ctx`, and clear `reviewed_context_sha256`, `approved_by`, `approved_at`.
    - For all other states (`UNTRANSLATED`, `NEEDS_RETRANSLATION`, `DRAFTED`, `FLAGGED`): if `context_sha256 != current_ctx`, update `context_sha256 = current_ctx`, defensively clear `reviewed_context_sha256`/`approved_by`/`approved_at`, and record a `state_events` row.

---

## 4. Validator Gates 1–7 & Human Waivers

1. **Gate 1 (Whole-Payload, Zero DB Writes):** Enforce 8 MiB raw-byte limit; strip at most one optional UTF-8 BOM (`U+FEFF`) at byte offset 0 **before** scanning; allow CRLF (`\r\n`) as outer JSON whitespace; accept at most one complete outer ```` ```json ```` fence (no surrounding prose or multiple fences); reject raw C1 controls (`U+0080–U+009F`) and `Cf` format/bidi chars; parse with `object_pairs_hook` (duplicate-key rejection at all depths) and `parse_constant` (reject `NaN`/`Infinity`); reject invalid roots/items, extra/missing schema keys, empty required strings, duplicate/unknown IDs. **Post-parse recursive string walk** across ALL decoded JSON keys and string values rejecting unpaired UTF-16 surrogates (`U+D800–U+DFFF`), NUL (`\x00`), C1 (`U+0080–U+009F`), and `Cf` format/bidi chars (blocking JSON-escaped `\uD800` / `\u202E` before any SQLite bind). Enforce exact batch ID parity on initial import and exact failed-subset parity on repair/human recovery (tolerating items that became `SKIPPED` out-of-band inside the import transaction with a warning).
2. **Gate 2 (Single Canonical Tokenizer in `db_text.py` + `tags.py`, Additive Strictness in `validator.py`):**
   - In `src/mimi/extract/db_text.py`: tighten `_PLACEHOLDER_PATTERN` so space-flagged conversions (`% [a-zA-Z]`) reject any trailing ASCII letter (`(?![A-Za-z])`, eliminating `% is`, `% us`, `% use`, `% ds`, `% Xs` false positives while preserving `%ds`, `% d`, `% 5d`, `%s`, `%1$s`, `%%`, `{0}`, `{{A}}` and keeping all Stage 3 tests green).
   - In `src/mimi/xuat/tags.py`: add an explicit attribute-free void branch `<br\s*/?>` (not naive paired alternation, so `</br>` / `<br=1>` are not misparsed), normalizing `<br>`, `<br/>`, `<br />` to canonical void `br` with `visible_len == 0` across Gate 2, Gate 6, and `mimi check-codec`.
   - In `src/mimi/workflow/validator.py`: add additive exact Unity attribute parity (handling both `=value` and space-separated attributes such as `<sprite index=3>` / `<color=#FF0000>`) and reject stray unmatched `{`/`}` braces (exempting valid `{...}`/`{{...}}` placeholders including inside tag attributes like `<size={0}>`). Keep Stage 3 tests additive-only (zero weakening).
3. **Gate 3 (XUAT Safety + Shared Decoded-String Hygiene):** Reuse `encode_xuat_line()` and apply decoded-string hygiene identically to both JSON imports and `tl seed`: nonempty/non-whitespace, reject `\r`, `U+2028`, `U+2029`, Unicode `Cc` except `\n`/`\t`, `Cf`, and lone surrogates (defense-in-depth).
4. **Gate 4 (Target Translation Only):** Block `U+3040–U+309F`, `U+30A0–U+30FF`, `U+3400–U+4DBF`, `U+4E00–U+9FFF`, `U+F900–U+FAFF`, `U+20000–U+2FA1F`, `U+30000–U+323AF`, `U+FF66–U+FF9F`, `U+3000–U+303F`, `U+31F0–U+31FF`, `U+FF01–U+FF65`, `U+1AFF0–U+1B16F`, `U+3200–U+33FF`, `U+1F200–U+1F2FF`, and `U+FFFD`. Exact-token/codepoint allowlist defaults empty and exempts punctuation/symbols only, never script ranges or `U+FFFD`.
5. **Gate 5 (Numeric & Magnitude Fidelity, Policy Stored in `routing_rules.json`):**
   - Strip tags and placeholders first, retaining placeholder-adjacent unit markers (e.g., `{0}%` -> `(None, "%")`, avoiding false `s` on `"{0}'s"`).
   - Normalize fullwidth digits (source side; Gate 4 already blocks fullwidth in target), decimals, and valid 3-digit grouping; compare `Counter[(Decimal|None, unit_or_percent_kind)]` so clause order may change while value-to-kind binding stays intact.
   - **Disjoint unit aliases + bipartite `"times"` resolution:**
     - `seconds`: `\u79d2`, `\u79d2\u9593`, `s`, `sec`, `secs`, `second`, `seconds`
     - `turns`: `\u30bf\u30fc\u30f3`, `turn`, `turns`
     - `percent`: `%`, `\uff05`, `percent`, `pct`
     - `multiplier`: `\u500d`, `x`, `\u00d7`, `-fold` (supporting prefix `x3`/`\u00d73` avoiding hex `0x1F` and suffix `3x`/`3\u00d7`)
     - `count`: `\u56de`, `time`
     - Bare English `"times"` is tokenized as dual-compatible `multiplier_or_count`: after matching exact-kind tokens, each `(val, "multiplier_or_count")` matches against remaining unmatched `(val, "multiplier")` or `(val, "count")` tokens of equal value (never matching `seconds`/`turns`/`percent`/dimensionless).
   - **Ordinals & JP magnitude suffixes:** Extract digit ordinals (`1st`, `2nd`, `3rd`, `Nth`) and common English word ordinals (`first`..`tenth`) against `\u756a\u76ee` (or warn on ordinal-only mismatch). Convert single and multi-part JP numeric suffixes (`\u5343`, `\u4e07`, `\u5104`, e.g., `1\u4e075000` -> `15000` as one token); warn on non-deterministic compounds rather than false hard-failing.
   - **Configurable per-field strictness (`routing_rules.json`):** Numeric hard-fails on `skill_data`, `skill_action`, `daily_mission_data`, and warns on profile/dialogue fields (e.g., `unit_profile.birth_month`). On `skill_data`/`skill_action`, bare single-target `1` omission (`1\u30ad\u30e3\u30e9`/`1\u4f53` after fullwidth normalization -> `"an enemy"`) downgrades to WARN. Magnitude defaults to WARN using curated compound-inclusion patterns with per-field overrides; warn on unknown compounds containing magnitude kanji. Same-kind clause swaps remain a ChatGPT QA responsibility.
6. **Gate 6 (UI Budget):** Use shared `visible_len` (`visible_len("<br>") == 0`). Fallback precedence: `(source_table, field_path, routing_scope)` -> `(source_table, field_path, *)` -> `(source_table, *, routing_scope)` -> `(source_table, *, *)` -> `default_min_ui_char_budget = 120`. Explicitly map all 31 text-bearing `derived-v1` tables in `routing_rules.json`: `caravan_dish`, `caravan_navi_comment`, `chara_story_status`, `daily_mission_data`, `dear_story_detail`, `emblem_data`, `enemy_comment_override`, `equipment_data`, `event_navi_comment`, `event_story_detail`, `ex_equipment_category`, `ex_equipment_data`, `item_data`, `quest_area_data`, `quest_data`, `room_item`, `room_item_detail`, `room_unit_comments`, `seven_navi_comment`, `seven_story_data`, `skill_action`, `skill_data`, `story_detail`, `tips`, `tower_story_detail`, `unique_equipment_data`, `unit_background`, `unit_comments`, `unit_data`, `unit_enemy_data`, and `unit_profile`. Configure realistic budgets for skill descriptions and `self_text`; warn on unmapped fields.
7. **Gate 7 (Locked Glossary):** Match `source_jp` longest-first (tie-break lexicographically), mask matched source spans, collapse whitespace, and require locked `target_en` via case-insensitive ASCII lookaround boundaries `(?<![A-Za-z0-9])...(?![A-Za-z0-9])`. Support `accepted_targets` and `allow_plural`. Missing locked term = hard FAIL (waivable G5–G7); matched non-locked term = WARN.
8. **Audited Human-Only Waivers (Gates 5–7):** Allowed ONLY with `batch import --origin human` or `review import --role human`, `--waive-gates` subset of `{G5,G6,G7}`, and nonblank `--waive-reason`. Reject waivers for AI roles or Gates 1–4 with Exit 2. Apply waiver metadata (and mint waiver revisions on `PASS`) ONLY on entries where at least one waived gate actually failed. Persist atomically across revision report, `review_events` (for human batch import: `reviewer_role='HUMAN', decision='PASS', note=waiver_summary`), and `state_events` (documented as operator attestation).

---

## 5. Batch Builder, Lifecycle & Import Matrix

### Batch Construction (`batch create`)

- Reads actual `0002` columns only (`routing_rules.json` for category/budget; `SELECT DISTINCT snapshot_id, entry_id, unit_id` from `entry_unit_links`; `aliases.json` for sibling examples, never inferring numeric prefixes). Guard `UNIT:<unit_id>:<category>` on `routing_scope == 'SINGLE_UNIT'` AND exactly 1 distinct `unit_id` present in `units`.
- Prior-version diff hints (`CHANGED`): exclude current `source_version_id`; require `selected_revision_id IS NOT NULL` and `workflow_state IN ('APPROVED','REVIEWED','DRAFTED')`; order by `(latest prior COMPLETE snapshot_id DESC, state priority APPROVED > REVIEWED > DRAFTED, COALESCE(MAX(event_id), 0) DESC, revision_id DESC)`.
- Eligibility: `entries.presence = 'ACTIVE'`, `entries.compile_policy != 'EXCLUDE'`, `workflow_state IN ('UNTRANSLATED','NEEDS_RETRANSLATION','DRAFTED','FLAGGED')` (never `REVIEWED`/`APPROVED`). Skip unencodable `key_text` with warning.
- Active-batch exclusion (current snapshot only): exclude entries in current-snapshot `OPEN`/`REPAIR_NEEDED` batches with `batch_items.status IN ('PENDING','PASSED','FAILED')` (ignoring `SKIPPED` items!) AND entries in current-snapshot `IMPORTED` batches with `batch_items.status = 'PASSED'` and `entry_work.selected_revision_id = batch_items.revision_id`. Reject non-current `--snapshot-id` (Exit 2).
- Scope grouping & ordering: `UNIT:<numeric_unit_id>:<category>`, `SHARED:<category>`, `GLOBAL:<category>`, sorted deterministically by numeric `unit_id` then `category` (followed by `SHARED`, then `GLOBAL`).
- **Strict Issue #11 Pack Bounds:** Hard ceilings of **80 entries** and **12,000 source `key_text` Unicode code points**. `30` entries is a **target floor** waived whenever adding the next entry would exceed `12,000` code points or the scope/remainder has `< 30` entries. If a single entry ever exceeds `12,000` code points, **skip it from automatic batching with structured warning `OVERSIZED_ENTRY_MANUAL_REQUIRED`** (never emitting a batch violating the `<= 12,000` hard cap).
- Support `--max-batches N` (`N >= 1`). With `--clipboard`, copy only the first deterministic batch and warn about remaining packs (if 0 batches created, warn and skip clipboard). Keep `prompt_translate_gemini.md` free of wall-clock timestamps. Stage files to temp, commit `BEGIN IMMEDIATE`, then `os.replace`; on post-commit `os.replace` failure emit structured warning (DB is truth; recoverable via `batch status --regenerate-artifacts`, which updates `batches.prompt_sha256` with audit event and warning if config drifted).

### Batch Cancel & Complete Import Matrix (All Inside `BEGIN IMMEDIATE`)

- **`batch cancel --batch-id ID --reason TEXT`** (nonblank reason, Exit 2): allowed from `OPEN`, `REPAIR_NEEDED`, or `IMPORTED` -> `CANCELLED`, marking remaining `PENDING`/`FAILED` items `SKIPPED` and recording `state_events`.
- Superseded snapshot on import (`batches.snapshot_id != latest_complete_snapshot_id`): atomically set `CANCELLED`, mark `PENDING`/`FAILED` items `SKIPPED`, return Exit 2.
- Out-of-band items now `REVIEWED`/`APPROVED`/`ARCHIVED`/`REMOVED`/`EXCLUDE` become `SKIPPED` with warning (never demoting `REVIEWED`/`APPROVED`; tolerated if present in submitted payload).

| Batch Status | Origin / Flags | Precondition & Parity | Pass Outcome | Gate 2–7 Failure Outcome |
| :--- | :--- | :--- | :--- | :--- |
| `OPEN` | `--origin ai` (no `--retry`) | Initial import (`retry_count=0`), full-batch parity | `PASS` rev `(AI_DRAFT, GEMINI)` -> `DRAFTED`; all pass -> `IMPORTED` | `FAIL` rev on `batch_items.revision_id` ONLY (`entry_work` untouched); `REPAIR_NEEDED` + `artifacts.repair_prompt`; Exit 7 |
| `OPEN` | `--origin human` (no `--retry`) | Full-batch parity, `retry_count=0` (waivers G5–G7 allowed) | `PASS` rev `(HUMAN, HUMAN)` -> `DRAFTED`; all pass -> `IMPORTED` | `FAIL` rev on `batch_items.revision_id` ONLY (`entry_work` untouched); `REPAIR_NEEDED` + human-resolution notice (no AI cap change); Exit 7 |
| `REPAIR_NEEDED` | `--origin ai` | Check `retry_count >= 2` FIRST -> Exit 7 `RETRY_CAP_EXCEEDED` regardless of `--retry`; if `< 2` and no `--retry` -> Exit 2 `RETRY_FLAG_REQUIRED`; failed-subset parity; `retry_count += 1` | `PASS` rev `(AI_DRAFT, GEMINI)` -> `DRAFTED`; zero `PENDING`/`FAILED` left -> `IMPORTED` | Retry 1: `FAIL` rev on `batch_items.revision_id` ONLY (`entry_work` untouched) + `repair_prompt.md`, Exit 7. Retry 2: `FAIL` rev selected on `entry_work` + `FLAGGED`, NO 3rd AI prompt (human-resolution notice), Exit 7 |
| `REPAIR_NEEDED` | `--origin human` (with or without `--retry`) | Failed-subset parity; NEVER checks or increments `retry_count` (waivers G5–G7 allowed) | `PASS` rev `(HUMAN, HUMAN)` -> `DRAFTED`; zero `PENDING`/`FAILED` left -> `IMPORTED` | `FAIL` rev `(HUMAN, HUMAN)` on `batch_items.revision_id` (if `retry_count == 2`, select & set/keep `FLAGGED`; else `entry_work` untouched); stay `REPAIR_NEEDED` + human-resolution notice; Exit 7 |
| `IMPORTED` / `COMPLETED` / `CANCELLED` | Any | Exit 2 `BATCH_NOT_IMPORTABLE` (zero writes) | — | — |
| Non-`REPAIR_NEEDED` | `--retry` | Exit 2 (zero writes) | — | — |

---

## 6. Review Import, `tl seed`, `approve`, and CLI Contracts

### `review import` (All Inside `BEGIN IMMEDIATE`)

- Revisions are **strictly append-only**. Requires active, non-`EXCLUDE` entries in `DRAFTED`/`REVIEWED`/`FLAGGED` with a current `selected_revision_id` (reject `UNTRANSLATED`, `NEEDS_RETRANSLATION`, `APPROVED`, missing `selected_revision_id`, `APPROVE` decision, or non-`FIX` `translation` with Exit 2; retry-0/1 failed items with NULL selection are recovered via `batch import --origin human`).
- When `--batch-id` is supplied: require `batches.status IN ('IMPORTED','REPAIR_NEEDED')`, `batches.snapshot_id == latest_complete_snapshot_id`, exact pin match `batch_items.(source_version_id, context_sha256) == current`, and non-`SKIPPED` item (document in `CLI_CONTRACT.md` that reviewing a batched entry without `--batch-id` requires `batch cancel` + single `approve` if selected revision diverges).
- **`PASS`:** Revalidate all 7 gates FIRST.
  - On pass: reuse selected revision ONLY if `verdict == 'PASS'`, policy hash is current, and no new waiver applies; otherwise mint append-only `PASS` revision copying `target_text` (preserving original `origin`, recording reviewer in `agent_role`), select it, transition/refresh `REVIEWED`, record `review_events(decision='PASS')`. If `--batch-id`, update `batch_items` (`revision_id`, `status='PASSED'`, report) and transition `REPAIR_NEEDED -> IMPORTED` once zero `PENDING`/`FAILED` remain.
  - On failure: mint/select `FAIL` revision, transition to `FLAGGED`, record `review_events(decision='FLAG')` (never `decision='PASS'` on a `FAIL` rev); if `--batch-id`, update `batch_items` (`status='FAILED'`, `revision_id`, report) and transition `IMPORTED -> REPAIR_NEEDED`; continue other rows, Exit 7.
- **`FIX` (translation required):**
  - On pass: mint/select `PASS` revision (`CHATGPT_QA`/`QWEN_ESCALATION` -> `AI_DRAFT`; `HUMAN` -> `HUMAN`), transition to `REVIEWED` (`reviewed_context_sha256 = current`), record `review_events(decision='FIX')`; if `--batch-id`, update `batch_items` (`status='PASSED'`, `revision_id`, report) and flip `REPAIR_NEEDED -> IMPORTED` once zero `PENDING`/`FAILED` remain.
  - On failure: mint/select `FAIL` revision, transition to `FLAGGED`, record `review_events(decision='FIX')`; if `--batch-id`, update `batch_items` (`status='FAILED'`, `revision_id`, report) and flip `IMPORTED -> REPAIR_NEEDED`; continue other rows, Exit 7.
- **`ESCALATE` / `FLAG`:** Record `review_events`, transition/stay `FLAGGED`; if `--batch-id`, set `batch_items.status='FAILED'` and flip `IMPORTED -> REPAIR_NEEDED`; return **Exit 0**.

### Stage 4 `tl seed` (Root-Scoped, Zero-Write Dry Run)

- Parameterize `_load_unmanaged_external_keys(conn, *, root_kind: str | None = None)` and `_load_unmanaged_regex_rules(conn, *, root_kind: str | None = None)` in `src/mimi/xuat/indexer.py`. Stage 4 `tl seed` passes `root_kind='priconnere_tl'` to BOTH literal and regex loaders (while keeping legacy Stage 3 `seed-tl` default unchanged).
- Current snapshot only (Exit 2 otherwise). Empty `external_files` for `root_kind='priconnere_tl'` -> Exit 2 `EXTERNAL_INDEX_EMPTY`. Fingerprint sorted `(rel_path, file_sha256)` rows as UTF-8 tab-delimited LF records (rejecting TAB/LF in `rel_path`). Optional `--tl-root PATH` reuses `_resolve_tl_scan_root` + `_discover_tl_sources` + `_extract_zip_txt_members` and fails with Exit 2 `TL_INDEX_STALE` on mismatch.
- Run expensive disk hashing (`--tl-root`) and bounded `multiprocessing` regex evaluation before `BEGIN IMMEDIATE`, then inside `BEGIN IMMEDIATE` re-verify current `snapshot_id`, persisted `priconnere_tl` fingerprint, and every candidate's `presence`/`compile_policy`/`workflow_state`/`selected_revision_id` before writing (aborting with `TL_INDEX_STALE` if changed). `--dry-run` performs **zero DB writes** and returns `seed_run_id: null`.
- **`APPLY`:** Eligible states strictly `UNTRANSLATED`/`NEEDS_RETRANSLATION`; skip unencodable `key_text` and Stage 3 structural/collision hazards with warning; unique clean candidate passing Gates 2–7 inserts run-linked `(PRICONNERE_SEED, SEEDER)` `PASS` revision with report & policy hash, selects it, transitions to `REVIEWED` (`reviewed_context_sha256 = current`), and records `state_events`; unique Gate 2–7 failure creates/selects run-linked `FAIL` revision and transitions to `FLAGGED`; ambiguous candidates skip. Never approves.
- **`RECHECK_APPLY` (`--recheck-drafted-seeds`):** Select ONLY `ew.workflow_state = 'DRAFTED' AND r.origin = 'PRICONNERE_SEED' AND r.validator_verdict IS NULL AND r.seed_run_id IS NULL`. Re-evaluate existing drafted revision's `target_text` using full B/C/D preflight with per-candidate self-exclusion (`m.entry_id != candidate.entry_id`). Keep old Stage 3 revision untouched. On pass: mint/select new append-only run-linked `(PRICONNERE_SEED, SEEDER)` `PASS` revision, transition `DRAFTED -> REVIEWED`. On Gate 2–7 failure: mint/select run-linked `FAIL` revision, transition `DRAFTED -> FLAGGED`. On disappeared/ambiguous external match or structural/Class D conflict: leave `DRAFTED` unchanged with warning.

### Sole Human `approve` (One Outer `BEGIN IMMEDIATE`)

- Mutually exclusive target group: single (`--entry-id ID --source-version-id ID`), `--batch-id ID`, or `--import-run ID --clean-only --spot-check-note TEXT`; plus optional `--approved-by TEXT` (default `"maintainer"`).
- All modes run inside ONE outer `BEGIN IMMEDIATE` (preventing partial-commit `APPROVED -> APPROVED` deadlocks), require active, non-`EXCLUDE`, current-snapshot work, `REVIEWED` state, current `reviewed_context_sha256`, `PASS` verdict, and current `validator_policy_sha256`, and write `review_events(decision='APPROVE', reviewer_role='HUMAN')` alongside `state_events`.
- **Single:** Exit 2 for illegal state; Exit 7 for stale context/verdict/policy.
- **Batch:** Require `batches.status = 'IMPORTED'`, `batches.snapshot_id == latest_complete_snapshot_id`, and zero remaining `PENDING`/`FAILED` items (defense-in-depth Exit 2). Mark newly archived/removed/excluded `PASSED` items `SKIPPED` with warning. For all remaining `PASSED` items, assert `selected_revision_id == batch_items.revision_id` and pins match current source/context; any not `REVIEWED` -> atomic Exit 2; stale pin/context/verdict/policy -> atomic Exit 7. All-`SKIPPED` -> Exit 0 no-op with counts (document `batch cancel` as retirement path); otherwise mark `batches.status = 'COMPLETED'`.
- **Import-run:** Require existing `seed_run_id` (Exit 2 otherwise) and nonblank `--spot-check-note` (Exit 2). Promote only eligible current `ACTIVE` non-`EXCLUDE` `REVIEWED` rows whose selected revision belongs to that run, is `PRICONNERE_SEED`, `PASS`, and current context/policy. Skip/count flagged, already-approved, stale, and non-eligible rows; record mandatory spot-check `state_events` row. Zero eligible -> Exit 0 no-op with counts.

### Exact CLI Wire Forms, Envelopes, Packaging & Clipboard

- `mimi [--json] [--workspace PATH] [--state-db PATH] [--config-dir PATH] <command>`:
  - `batch create [--snapshot-id ID] [--unit-id ID] [--category NAME] [--max-batches N] [--clipboard]`
  - `batch import --batch-id ID --input PATH [--retry] [--origin ai|human] [--waive-gates G5,G6,G7 --waive-reason TEXT]`
  - `batch status [--batch-id ID] [--regenerate-artifacts]`
  - `batch cancel --batch-id ID --reason TEXT`
  - `review import --input PATH --role chatgpt|qwen|human [--batch-id ID] [--waive-gates G5,G6,G7 --waive-reason TEXT]`
  - `approve (--entry-id ID --source-version-id ID | --batch-id ID | --import-run ID --clean-only --spot-check-note TEXT) [--approved-by TEXT]`
  - `entry archive ENTRY_ID --reason TEXT`
  - `entry unarchive ENTRY_ID --reason TEXT`
  - `tl seed [--snapshot-id ID] [--dry-run] [--recheck-drafted-seeds] [--tl-root PATH]`
- **CLI Plumbing:** Add data-bearing `WorkflowValidationError` / structured command result so partial Exit 7 preserves `ok=False`, `exit_code=7`, populated `summary`, `warnings`, `errors`, and `artifacts.repair_prompt`. Attach parser-owned `_mimi_command_label` inside `_MimiArgumentParser.error()` so nested labels survive shared flags (`--workspace PATH batch import`). Recursively replace unpaired surrogates in all envelope and plain-text strings with a safe ASCII marker, then serialize JSON with `ensure_ascii=True`. Preserve all existing `mimi status` summary keys and add Stage 4 batch, seed, review, and `v_compiled` counts. Register all new machine-readable error codes in `docs/CLI_CONTRACT.md`.
- **Wheel Packaging & Hygiene:** Add `src/mimi/workflow/config/__init__.py` and register `"mimi.workflow.config" = ["*.json"]` in `pyproject.toml`; verify packaged-vs-root byte parity and wheel loading. Extend `scripts/check_repo_hygiene.py` to enforce strict pure ASCII (`byte < 0x80`) specifically on the Stage 4 workflow configs (`config/{routing_rules,glossary,aliases}.json` and `src/mimi/workflow/config/*.json`), add `schemas` to `JP_SCAN_ROOTS`, and expand `RAW_JP_PATTERN` to Gate 4 ranges while preserving `config/adapters_derived_v1.json` (with its existing `U+00A7` section sign) untouched.
- **Win32 Clipboard (`clipboard_win.py`):** Explicit 64-bit `argtypes`/`restype` (`c_void_p`, `c_size_t`, `wintypes.BOOL`, `wintypes.UINT`, `wintypes.HWND`), `GMEM_MOVEABLE`, UTF-16LE + NUL terminator, reject embedded `\x00`, bounded `OpenClipboard` retry loop, `GlobalFree` ONLY on failure (never after successful `SetClipboardData`), `CloseClipboard` in `finally`, Exit 2 `PLATFORM_UNSUPPORTED` off Windows.

---

## 7. Files & Verification Matrix

- **Create:** `src/mimi/state/migrations/0005_stage4_workflow_compiler.sql`; `src/mimi/workflow/{__init__,glossary_matcher,validator,batch_builder,clipboard_win,review,seed}.py`; `src/mimi/workflow/config/{__init__.py,routing_rules.json,glossary.json,aliases.json}`; root mirrors `config/{routing_rules.json,glossary.json,aliases.json}`; `schemas/{ai_batch_response.v1,batch_manifest.v1,review_response.v1}.schema.json`; tests `tests/unit/{test_validator,test_glossary_matcher,test_batch_builder,test_review_workflow,test_tl_seed_stage4,test_clipboard_win}.py`.
- **Modify:** `src/mimi/extract/db_text.py`, `src/mimi/xuat/tags.py`, `src/mimi/state/db.py`, `src/mimi/state/transitions.py`, `src/mimi/delta/engine.py`, `src/mimi/xuat/indexer.py`, `src/mimi/xuat/collision.py`, `src/mimi/cli.py`, `src/mimi/exit_codes.py`, `src/mimi/config.py`, `pyproject.toml`, `scripts/check_repo_hygiene.py`, `docs/CLI_CONTRACT.md`; tests `tests/unit/{test_state_db,test_extract_delta,test_cli_envelope,test_xuat_stage3,test_repo_hygiene}.py`.
- **Verification:** Migration upgrades from each of `0001`–`0004` + integrity/FK checks + all CHECK/FK negative tests; `v_compiled` predicates; self-transitions, metadata clearing, `CONTEXT_CHANGED`, and `entry archive/unarchive` drift/absence; Gate 1–7 mutations (escaped surrogates/C1/Cf, BOM, CRLF, `<br>`/`<br/>`/`<br />`, Unity attributes, `% is`/`% us`, Gate 5 `"times"` bipartite resolution / ordinals / JP suffixes / single-target `1`, 31 tables, locked glossary); batch sizing (`<= 12,000` hard cap, oversized skip warning, 20-entry budget-bound pack, `IMPORTED` exclusion ignoring `SKIPPED`), complete import/retry/human-recovery matrix, cancel, concurrency, artifact regeneration; append-only `review import` (including `PASS` failure -> `FAILED`/`REPAIR_NEEDED` and `PASS` pass -> `IMPORTED`), human waivers; root-scoped `tl seed` (`APPLY`, `RECHECK_APPLY`, two-root decoy, zero-write `--dry-run`, `--tl-root` staleness); atomic multi-row `approve`; nested CLI labels/envelopes across exits `0`–`8`; wheel config load + mirror parity; strict ASCII hygiene; Win32 64-bit clipboard mock tests. Run `check_repo_hygiene.py`, `ruff check`, `pytest`, and verify both `Validate (ubuntu-latest)` and `Validate (windows-latest)` green on the exact pushed Draft PR head SHA.
