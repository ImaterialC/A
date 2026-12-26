# Mimi Slice 2 — Detailed Implementation Blueprint (Rev 3, Execution-Ready)
**Scope:** Wishlist Rev 3 `#5` (3-Stage Auto-Repair, Worker Automatic Isolation, Persistent Isolation Ledger, Mixed-Success Export + Durable Undo, `mimi retry-isolated`) + `#7` (Worker Wire & Prompt Cleanup, Mirrored Echo Guard, `worker.py finish`)

- **Date:** 2026-12-26 (Rev 3 — Line-exact, code-grounded blueprint directly audited against `Leave-it-to-Mimi` `main` @ `df3d27d0`)
- **Status:** **EXECUTION-READY** (No further `/plan` round required. Smart Agent retains peer authority during implementation to simplify or flag any edge case encountered on local disk.)
- **Pinned Repo & Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `df3d27d08c2ab8c49d22fa0f7f270428d941af09` (PR #34 rescue, PR #35 `#6`, PR #36/#37 `#8`, PR #38 Slice 1 `#4` all merged; Riri slices mirror `ai-slices` @ `47524453`)
- **Upstream References:**
  - Approved Planning Baseline v3.1: `ImaterialC/A@77a93c83` (`Mimi/Plans/2026-12-26_MIMI_Overhaul_Implementation_Plan_Draft_v1.md`)
  - Dual-AI Critique Synthesis: `ImaterialC/A@74066290` (`Mimi/Reviews/2026-12-26_MIMI_Overhaul_Baseline_v3_Dual_AI_Critique_Synthesis.md`)
  - Frozen Slice 1 Control Baseline (`ImaterialC/A@4b68aacb`): 380 tables / 490 fields / 4,525 post-deferral ordinary slots (`275,198` JP chars) → **201 windows**, `1,169,692` wire bytes, `0` oversized singles; skill lane `0` pending.
- **Delivery & Delegation Rules (Locked by Owner):**
  1. **No premature Chores prompt:** Chores Agent (Devin) verification prompt is drafted ONLY AFTER Smart Agent finishes coding and publishes its handoff report.
  2. **Zero PR gatekeeping on GREEN:** Once Chores Agent confirms real-program checks + `ruff` + full `pytest` + `git diff --check` are **100% GREEN**, Chores Agent commits, merges directly into `main`, and pushes `origin/main` in the same pass.

---

## 1. Execution Sub-Waves (Host Readers First → Worker v2 + Wire + Retry)

Per Baseline v3.1 (*"Prove #5 host receipt and export recovery with fixtures, then enable worker v2 and #7 together. Land those readers first."*):

| Sub-Wave | Branch | Modules Touched | Exit Gate on `main` |
|---|---|---|---|
| **Slice 2A** (Host Foundation) | `feat/slice2a-host-isolation-export` | `db/store.py`, `ops/isolation.py` (new), `workpack/validator.py`, `workpack/importer.py`, `workpack/splitter.py`, `ops/agent_job.py`, `ops/collector.py`, `ops/manifest.py`, `ops/health.py`, `ops/dashboard.py`, `ops/reset.py`, `ops/rescue.py`, `ops/auto_flow.py`, `xuat/ownership.py`, `xuat/exporter.py`, `xuat/archiver.py`, `cli.py` | Host ingests v1 legacy & v2 mixed/all-isolated fixtures, enforces monotonic importer guard, holds single `operation_lock` across collect→export, handles mixed-success export + `all_isolated` + blocked retirement + `prev_existed=false` + durable backup fsync + exact undo. Zero changes to `protocol.py` behavior yet. |
| **Slice 2B** (Worker v2 + `#7` Wire + `retry-isolated`) | `feat/slice2b-worker-v2-wire-retry` | `ops/protocol.py` (zero `mimi.*` imports), `ops/agent_job.py`, `ops/manifest.py`, `ops/retry_isolated.py` (new), `ops/auto_flow.py`, `cli.py` | Live worker v2 per-slot isolation (`exit 0`), `VALIDATOR_UNAVAILABLE` (`exit 5`), frozen-window collapse, pure `pending_batch` replay, `["rule",...]` suppression + `ptype` transition re-emit, `["sec",...]`, `#N:` errors, mirrored echo guard, `worker.py finish`, and `mimi retry-isolated` verified end-to-end (incl. 6-answer pre-rescue fixture sparing 549 resolved targets). |

---

## 2. Sub-Wave 2A — Detailed File-by-File Specification

### 2.1 Additive SQLite Isolation Ledger (`src/mimi/db/store.py`, new `src/mimi/ops/isolation.py`)
- **Hard invariant:** `SCHEMA_VERSION = "2"` stays **unchanged** in `src/mimi/db/store.py` and `src/mimi/db/schema.sql`.
- **Extension marker & fail-closed init:**
  - Constant: `ISOLATION_LEDGER_META_KEY = "isolation_ledger_schema_version"`, `ISOLATION_LEDGER_SCHEMA_VERSION = "1"`.
  - On guarded writable `WorkspaceStore` init (inside a transaction):
    - Check `meta[ISOLATION_LEDGER_META_KEY]` and `sqlite_master` for `isolation_ledger`.
    - If marker is absent and table is absent → install `isolation_ledger` + indexes + `INSERT INTO meta(key, value) VALUES ('isolation_ledger_schema_version', '1')`.
    - If marker is present → validate required columns via `PRAGMA table_info(isolation_ledger)` and verify marker == `"1"`; if table is missing, columns mismatch, or marker > `"1"` → raise `RuntimeError` (corruption / incompatible newer ledger, fail closed).
  - Read-only helpers (`open_workspace_readonly`, `health.py`, `mine_patterns.py`, `splitter.py`): check `sqlite_master` first; if pre-extension DB has neither marker nor table, return empty set/0 counts cleanly; if marker exists without table, fail closed.
- **Exact Table DDL:**
```sql
CREATE TABLE IF NOT EXISTS isolation_ledger (
    case_id TEXT PRIMARY KEY,
    dispatch_id TEXT NOT NULL,
    workpack_id TEXT NOT NULL,
    target_type TEXT NOT NULL CHECK (target_type IN ('ordinary', 'skill_group')),
    target_id TEXT NOT NULL,
    source_sha256 TEXT NOT NULL,
    effective_key_sha TEXT NOT NULL DEFAULT '',
    submission_sha256 TEXT NOT NULL,
    attempt_no INTEGER NOT NULL DEFAULT 1 CHECK (attempt_no >= 1),
    state TEXT NOT NULL CHECK (state IN ('OPEN', 'RESERVED', 'RESOLVED', 'REVIEW')),
    reason_code TEXT NOT NULL,
    reason_detail TEXT NOT NULL DEFAULT '',
    prior_attempt_excerpt TEXT NOT NULL DEFAULT '',
    prior_attempt_sha256 TEXT NOT NULL DEFAULT '',
    prior_attempt_truncated INTEGER NOT NULL DEFAULT 0 CHECK (prior_attempt_truncated IN (0, 1)),
    provenance_json TEXT NOT NULL DEFAULT '{}',
    dependencies_json TEXT NOT NULL DEFAULT '{}',
    retry_count INTEGER NOT NULL DEFAULT 0 CHECK (retry_count >= 0),
    reserved_dispatch_id TEXT,
    resolution_note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    resolved_at TEXT,
    UNIQUE (dispatch_id, workpack_id, target_type, target_id, source_sha256, submission_sha256)
);
CREATE INDEX IF NOT EXISTS idx_isolation_open_target
    ON isolation_ledger (state, target_type, target_id);
CREATE INDEX IF NOT EXISTS idx_isolation_open_key
    ON isolation_ledger (state, effective_key_sha);
CREATE INDEX IF NOT EXISTS idx_isolation_target_src
    ON isolation_ledger (target_type, target_id, source_sha256);
```
- **Idempotency & Conflict Rule:**
  - `record_isolation_case(conn, ...)` operates strictly on the caller's open `BEGIN IMMEDIATE` connection (never calls `conn.commit()` or `store.set_meta()`).
  - Never use silent `INSERT OR IGNORE`: on `UNIQUE` match, compare `(reason_code, prior_attempt_sha256, dependencies_json)`; if identical, treat as idempotent replay; if differing, raise `ValueError("Conflicting isolation attempt for identical submission identity")`.
  - Bounded excerpt policy: truncate `prior_attempt_excerpt` to `<= 1,024` UTF-8 chars, strip control chars (except `\n`), store full raw digest in `prior_attempt_sha256`, and set `prior_attempt_truncated = 1` if shortened.
- **Ordinary Selection Exclusion (`src/mimi/workpack/splitter.py`, `src/mimi/db/store.py`):**
  - Query open ordinary ledger targets: `SELECT DISTINCT target_id FROM isolation_ledger WHERE target_type = 'ordinary' AND state IN ('OPEN', 'RESERVED', 'REVIEW') AND source_sha256 = ...` (matching live `entries.source_sha256`).
  - Exclude those `entry_id`s from normal `plan_workpacks()` / `split_workpacks()` selection (even when `translations` row is absent or `FLAGGED`), while adding an opt-in `entry_ids: Sequence[str] | None = None` / `include_isolated: bool = False` override strictly for `mimi retry-isolated` in Slice 2B.
  - Surface `open_isolations` count in `compute_ordinary_mimi_delta()`, `auto_sync()` banner, `health.py`, and `dashboard.py`.

---

### 2.2 Hardened Wire-Echo Guard (`src/mimi/workpack/validator.py`)
- **Current verified defect (`validator.py:44–57`):** `_WIRE_ECHO_RE` misses `"glossary"`, `"status"`, `"partial"`, `"sec"`, numeric slot arrays `[1, ...]`, and skips whenever `jp.strip().startswith("[")` (allowing echoes on NGUI `[FF0000]...` sources).
- **Exact replacement contract (`detect_wire_echo_leak(jp: str, en: str) -> str | None` + `_detect_wire_echo_leak` alias):**
  1. Inspect `en` both raw-stripped and after stripping outer code fences/quotes/leading whitespace; also scan line-by-line for multiline outputs where a wire line was echoed on line 1 or any line.
  2. Match **two concrete protocol array forms**:
     - **Keyword wire arrays:** `^\s*\[\s*"(?:batch|rule|speakers|tok|glossary|section|sec|status|partial|ok|err|end|item)"\s*(?:,|\]|$)` (case-insensitive, catches complete AND truncated wire prefixes like `["tok","Kyaru`).
     - **Numeric slot rows:** `^\s*\[\s*[1-9]\d*\s*,\s*(?:"|\{)` — matches `[1,"text"]`, `[1,"text",{}]`, `[1,{"jp":...}]` (and truncated `[1,"...`), while **NOT** matching legitimate `[1]`, `[1, 2]`, `[1, 2, 3]`, `[Poison]`, `[FF0000]`, `[b]`, or prose brackets `[Stage 1]`.
  3. **Remove the blanket `not jp.strip().startswith("[")` exemption.** Only allow a match if the exact echoed substring literally appears verbatim in `jp` (zero real game JP contains JSON protocol arrays).
  4. Apply in `validate_translation()` (Gate 4), `_validate_glossary_free_row()` (Gate 4), and `rescue.py:_is_clean_candidate()`.

---

### 2.3 Stage 1 Effective-Key Precedence & Monotonic Importer Guard (`src/mimi/workpack/importer.py`, `src/mimi/ops/rescue.py`)
- **Canonical Precedence Ladder (shared pure helper `effective_key_rank(row)` in `ops/isolation.py`, reused by `rescue.py`, `importer.py`, and `ownership.py`):**
  1. `rank 0`: Protected `APPROVED` or `origin == "human"` (current `source_sha256`, non-empty)
  2. `rank 1`: Reserved Glossary v4 binding in declared scope (`V4_AUTHORITATIVE_ORIGINS`)
  3. `rank 2`: Verified `global_masterdb`
  4. `rank 3`: Verified deterministic literal (`ALL_DETERMINISTIC_ORIGINS`)
  5. `rank 4`: Other validated current-source `REVIEWED` (`worker_*`, `mimi_shared_key_sync`, etc.)
  6. `rank 5`: Validated fresh worker answer (incoming candidate)
  7. `rank 6`: Weaker `DRAFT` / `SEEDED` (never wins export without independent validation & promotion)
  - Disagreement between two valid rows at the **winning** rank (e.g., two `APPROVED` rows with different EN, or two peer `worker_*` `REVIEWED` rows with different EN and no higher rank) MUST NOT vote by frequency or pick an arbitrary `entry_id` — route to isolation (`CONFLICT_UNRESOLVABLE`)! *(Note: update `rescue.py:_pick_group_winner()` to remove the `-votes` / `entry_id` tie-breaker on peer disagreements at the winning rank and return `unresolvable_peer_conflict` instead.)*
- **Monotonic Per-Target Write Guard INSIDE `importer.py` Phase 3 Fan-Out (`importer.py:900–1060`):**
  - Before EVERY target write in the `for tgt in pack.targets:` loop (covering BOTH normal `upsert_translation()` AND `FLAGGED` / `HOLD` / `ISOLATED` paths):
    - Re-read live row state (`t.status`, `t.origin`, `t.source_sha256`, `t.en_text`, `e.source_sha256`) on the open `BEGIN IMMEDIATE` connection `conn`.
    - Define `live_is_valid_reviewed_or_approved = (live_status in ("REVIEWED", "APPROVED") and live_source_sha == entry_source_sha and bool(live_en.strip()) and live_origin not in ("", "seed"))`.
    - **If `live_is_valid_reviewed_or_approved` is True:**
      - **NEVER overwrite or downgrade `translations`** (neither `APPROVED`/`human` nor valid current-source machine `REVIEWED` rows!).
      - If incoming candidate agrees with `live_en` (after boss-desc normalization if boss group) → mark target outcome `INDEPENDENTLY_RESOLVED` (no DB mutation).
      - If incoming candidate failed validation, was worker-isolated, or disagrees with `live_en` → preserve `translations` untouched, record an audit/review entry in `isolation_ledger` (`state='RESOLVED'` if higher-rank authoritative row cleanly covers it, or `state='REVIEW'` if protected conflict requires human eyes), and mark target outcome `PRESERVED_VALID` / `INDEPENDENTLY_RESOLVED`.
    - **Only if target is mutable** (`UNTRANSLATED`, `STALE`, `DRAFT`, `FLAGGED`, `SEEDED`, or absent `translations` row):
      - Valid candidate → `upsert_translation(..., status="REVIEWED" if promote_clean else "DRAFT")`, and resolve any prior `OPEN`/`RESERVED` ledger case for `(ordinary, target_eid, source_sha256)`.
      - Defective/isolated candidate → record `OPEN` case in `isolation_ledger` (storing `prior_attempt_excerpt`, `prior_attempt_sha256`, `reason_code`, `reason_detail`, `dependencies_json`); only mark `FLAGGED` in `translations` if a non-echo mutable draft/flagged row is appropriate, OR leave `translations` un-polluted on wire-echo/isolated defects so `isolation_ledger` is the single authoritative retry source (never relying on `FLAGGED` alone!).
- **Disposition-Aware v2 Import Path (`importer.py:288–1192`):**
  - Extend `import_responses()` to accept v2 reply payloads containing `"isolated": [...]` alongside `"translations": [...]` (plus optional `"window_collapse"` evidence metadata from worker v2).
  - **Legacy v1 preservation:** If `ops_receipts` / `ops_partial_receipts` uses `version == 1` (or non-ops manual import), keep strict empty-`translations` rejection unchanged.
  - **v2 full accounting:** When `protocol_version == 2`, allow `translations == []` ONLY when `set(translated_reps) | set(isolated_reps) == set(wp_items_meta)` with zero overlap and `len(wp_items_meta) > 0`.
  - **Host independent re-check:** Never blindly trust a worker's `"isolated"` label to skip binding checks — verify `rep_eid` membership, `binding_sha256`, `linked_entries_json`, `source_sha256`, and `local_assignment` fail-closed. Expand each isolated representative across ALL its linked targets into `isolation_ledger` inside the **same `BEGIN IMMEDIATE` transaction** as `translations`, `workpacks.status`, and `ops_receipt:v2`!
  - **Host collapse boundary (`importer.py:905`):** When `protocol_version == 2` and a pack carries frozen-window collapse evidence from worker v2, verify collapse against the frozen window evidence rather than re-running `detect_batch_collapse()` on a shrunk post-isolation survivor subset (which would flip the `len(distinct_jp)*2 >= eligible` denominator — Dual-AI P1-1!). Keep legacy v1 pack-level `detect_batch_collapse()` for v1 packs and non-agent lanes (ZIP/GitHub).

---

### 2.4 Dual-Read `ops_receipt:v2`, Worker Checkpoint Reader & Single `operation_lock`
- **Single-Namespace Checkpoint Reader (`src/mimi/ops/agent_job.py:340–465`):**
  - Update `observe()` (and `protocol.check_checkpoint()` in 2B, with shared schema acceptance in 2A) to recognize 3 mutually exclusive checkpoint shapes in `results/<hash>.json`:
    1. Answer: `{**bound, "en": str}` (plus optional `"clause_en": list[str]` for `skill_effects`)
    2. Explicit hold: `{**bound, "hold": str}`
    3. Isolated (v2): `{**bound, "isolated": {"code": str, "reason": str, "prior_attempt": str, "prior_attempt_sha256": str, "truncated": bool, ...}}`
  - **Pack completion rule in `agent_job.observe()`:**
    - Legacy v1 assignment (`job["version"] == 1`): complete iff `len(answers) == len(entries)` (unchanged).
    - v2 assignment (`job["version"] == 2`): complete iff `len(answers) + len(isolated) == len(entries)` AND `len(pack_holds) == 0`!
    - Emit v2 candidate reply: `{"workpack_id": pid, "binding_sha256": ..., "protocol_version": 2, "translations": [...], "isolated": [...]}` (with `response_digest()` canonicalizing BOTH `translations` AND `isolated` sorted by `entry_id`/`id`!).
    - Track separate counters in summary: `saved`, `isolated`, `held`, `pending`, `complete_packs`.
- **Dual-Read Receipts (`src/mimi/ops/{manifest,collector,health,dashboard,reset}.py`):**
  - Receipt key helpers in `manifest.py`:
    - `receipt_key(run_id, pid, *, version=1)` → `ops_receipt:v1:<run>:<pid>` or `ops_receipt:v2:<run>:<pid>`
    - `partial_receipt_key(run_id, pid, *, version=1)` → `ops_partial_receipt:v1:<run>:<pid>` or `ops_partial_receipt:v2:<run>:<pid>`
  - `collector.inventory()` checks `v2` key (when manifest `version == 2`) and `v1` key (when `version == 1`), validating disjoint exhaustive `targets` mapping (`REVIEWED` | `DRAFT` | `SOFT` | `FLAGGED` | `ISOLATED` | `INDEPENDENTLY_RESOLVED` | `VERIFIED`) == `sorted(pack["target_ids"])`, plus `canonical_sha256` over both `translations` and `isolated`.
  - **Skill v2 collection (`collector.py:590–695`):**
    - Allow a v2 skill pack with `0` verified groups and `N` isolated groups to commit `isolation_ledger` (`target_type='skill_group'`) + `ops_receipt:v2` cleanly (`targets={gid: "ISOLATED"}`), WITHOUT creating a fake `VERIFIED` record in `data/skill_effects/state.json` and WITHOUT failing `collector.collect()` with `skill_errors`.
    - For mixed v2 skill packs (some valid, some isolated): commit valid groups to `state.json` via the existing atomic journal (`before_sha256` / `after_sha256` + receipt identity), commit `isolation_ledger` + `ops_receipt:v2` in SQLite, and reconcile journal before reporting collected.
  - **`health.py`, `dashboard.py`, `reset.py`:**
    - `health._inspect_db_readonly()` dual-reads `ops_receipt:v1:` & `ops_receipt:v2:` (and `ops_partial_receipt:v1:` & `:v2:`), surfaces `isolated` counts alongside `saved`/`held`/`pending`, and reads `open_isolations` from `isolation_ledger` (gracefully `0` on pre-extension read-only DBs).
    - `dashboard.py` displays separate `Isolated` & `Open Isolations` badges + `mimi retry-isolated` hint whenever `open_isolations > 0`.
    - `reset._clear_jobs_in_db()` deletes `ops_receipt:v1:%`, `ops_receipt:v2:%`, `ops_partial_receipt:v1:%`, and `ops_partial_receipt:v2:%` (and resets `RESERVED` ledger rows whose `reserved_dispatch_id` belonged to cleared jobs back to `OPEN`!).
- **Single `operation_lock` & Recovery Order (`src/mimi/ops/auto_flow.py:1080–1245`):**
  - Refactor `auto_collect_apply()` to acquire `lock(manifest.operation_lock(cfg), wait_seconds=30.0)` **ONCE** at entry and hold it continuously through:
    1. `scan_pending_apply_manifests()` check → if any `IN_PROGRESS` / `UNDO_IN_PROGRESS` / uncommitted `COMMITTED` manifest exists, **fail closed immediately** with `InterruptedApplyError` (must run `recover_interrupted_apply` first; never start a new export over a crashed manifest).
    2. Reconcile any pending skill journal.
    3. Read dispatch pointer + `collector.collect()` (when active).
    4. **Keep pointer active** until export succeeds (or reaches terminal no-write `all_isolated` / `clean_empty`). Do NOT release pointer before export!
    5. Run final `materialize_literals()` when `dispatch_ready_to_close` (all packs receipted or explicit unscoped `--finalize-partial` ready to close), permitting this closing run even while pointer is still held under the lock.
    6. Run `export_translations(..., isolate_defects=True)`.
    7. **Only after export succeeds** (or returns terminal `all_isolated`/`clean_empty` with zero blocked files): flip dispatch state to `RECEIVED`/`CLOSED` and call `wizard.release(cfg)`. If export blocks (e.g., manual edit on a single-entry file) or crashes, dispatch state stays resumable without needing a separate pending-export-receipt file!
  - Verify no nested `operation_lock` acquisition inside `collector.collect()`, `materialize_literals()`, `export_translations()`, or `wizard.release()`.

---

### 2.5 Mixed-Success Export, Protected Single-Entry Files & Durable Undo (`src/mimi/xuat/{ownership,exporter,archiver}.py`)
- **Stage 1/2 Partitioning in `ownership.py` (`resolve_corpus_ownership`, L847–1425):**
  - Add parameter `isolate_defects: bool = False` (default `False` keeps existing `mimi export` strict-raise tests backward compatible; `auto_collect_apply` passes `isolate_defects=True`, and `mimi export` exposes `--isolate-defects` / `auto_flow` uses it).
  - When `isolate_defects=True`:
    - Before creating an `ExportConflict`, run effective-key precedence resolution (`effective_key_rank`) across `full_grp`:
      - If a single unambiguous valid `APPROVED`/human or reserved v4 winner exists and passes all checks → emit that winner (a defective worker sibling NEVER unpublishes an `APPROVED` human translation!) and record the losing defective sibling(s) in `ownership_plan.isolated_items` for ledger/reporting.
      - Otherwise (true peer conflict, conflicting protected rows, or unresolvable v4 conflict) → **omit the effective key** from `items_by_file` and record it in `ownership_plan.isolated_items` (carrying `effective_ksha`, `rel_path`, `entry_ids`, `reason_code`, `reason_detail`) instead of raising `ExportConflictError`!
    - For `drifted_entries`: when `isolate_defects=True`, omit drifted keys and record them in `ownership_plan.isolated_items` instead of failing the whole export with `SOURCE_DRIFT`.
    - For invalid runtime regexes (`pattern_rule` / `template_regex` failing codec/guard): drop the bad rule, record it in `isolated_items`, and **recompute literal coverage** so valid literal rows previously masked by that bad regex are restored to `items_by_file`!
- **Per-Item Isolation in `exporter.py` (`build_export_plans`, L216–810):**
  - When `isolate_defects=True`, per-item validation failures (`MALFORMED_VALIDATION_JSON`, `UNACKNOWLEDGED_WARNING_REVIEW`, `TL_NOTE_LEAK`, `XU003_TOKEN_LEAK`, `TAG_NESTING_ERROR`, `CODEC_ROUNDTRIP_FAIL`) omit ONLY that item/effective key and append to `isolated_items` (recording `rel_path`, `entry_ids`, `key_preview`, `reason_code`) instead of aborting the entire export with `ExportValidationError`!
  - Check cross-file effective key collisions AFTER expansion (e.g., `{0}` enemy skill expansion) before deduplication (`seen_literal_shas`).
  - Persist any newly discovered export-time isolations into `isolation_ledger` inside the export commit (or a dedicated transaction before returning `all_isolated`).
- **4 Mandatory `exporter.py` / `archiver.py` Fixes (`exporter.py:822–1339`, `archiver.py:710–1390`):**
  1. **Pre-Orphan `all_isolated` Guard (closes 411-file wipe bug):**
     - Immediately after `build_export_plans()`, BEFORE calling `compute_managed_orphans()`:
     - If `not plans` and `len(isolated_items) > 0`:
       - Return `ExportResult(..., outcome="all_isolated", applied=False, files_planned=0, entries_exported=0, orphans_pruned=0, isolated_count=len(isolated_items), warnings=[..., "All export candidates were isolated; existing 0_MasterDB/ tree left unchanged and may be stale."])`.
       - Zero disk writes, zero orphan pruning, zero `archive_runs` row!
     - Distinguish explicit `outcome` values on `ExportResult` (and `to_dict()`): `"ok"` | `"partial_success"` | `"clean_empty"` | `"all_isolated"` | `"blocked"` | `"fatal"`.
  2. **Blocked Single-Entry File Retirement (closes silent `applied=True` violation of Case 3):**
     - Compute `intended_removals` (known managed files under `0_MasterDB/` whose keys were omitted/isolated and therefore absent from `planned_paths`) independently of `compute_managed_orphans()`.
     - Compare `intended_removals` against `permitted_orphans` (from `compute_managed_orphans()` + preflight manual-edit/missing checks).
     - If any file in `intended_removals` was preserved due to stricter `--min-status` (`cur_min_rank > prev_min_rank`) OR manual edit (`modified`) OR missing-without-reconcile (`missing`):
       - When `isolate_defects=True`: **block apply before any disk mutation**, return `ExportResult(..., outcome="blocked", applied=False, blocked_paths=[...], warnings=[...])` (never claim the old isolated key was removed!).
       - Preserve existing `raise RuntimeError(...)` behavior for strict non-isolated callers where existing tests assert `pytest.raises(RuntimeError)`.
  3. **`--reconcile-missing` Absent-Orphan Metadata-Only Removal (`prev_existed=false`):**
     - At `exporter.py:1173–1188`, currently `if dest.is_file():` skips already-missing orphans completely, leaving a dangling `managed_files` DB row!
     - Fix: when `not dest.is_file()` and `reconcile_missing=True` (already passed preflight), append to `manifest["removed_managed_files"]`:
       ```json
       {
         "rel_path": rel,
         "prev_existed": false,
         "category": "...",
         "unit_id": null,
         "prev_sha256": "...",
         "prev_entry_count": 1,
         "prev_min_status": "REVIEWED",
         "prev_last_run_id": "...",
         "prev_updated_at": "..."
       }
       ```
     - No fake backup file written under `removed_managed/`.
     - At `exporter.py:1292`, `DELETE FROM managed_files WHERE rel_path = ?` now runs cleanly for that row!
     - In `archiver.py`:
       - `_plan_undo_actions()` (L750–785): when `section == "removed_managed_files"` and `item.get("prev_existed", True) is False`: skip backup-file hash check; if `not exists` → `action = "noop"` (DB-only restore); if `exists` → `action = "external_drift"` (unexpected reappearance blocks without `--force`).
       - `_apply_undo_db_updates()` (L955–995): restore `updated_at = str(item.get("prev_updated_at") or now)` on BOTH `updated_managed_files` AND `removed_managed_files` (matching `recreated_managed_files` exact parity!).
  4. **Power-Loss Backup Durability (closes residual F-05 gap):**
     - In `exporter.py` (L1141 `prev_managed_dir`, L1178 `removed_managed_dir`), replace `_atomic_write_bytes(...)` with `_durable_write_bytes(...)` (imported from `mimi.xuat.archiver`, which already performs `flush + os.fsync + os.replace + POSIX _fsync_dir` from PR #35!).
     - Verify every written backup's SHA-256 equals `prev_sha` BEFORE calling `_atomic_write_json(manifest_path, manifest)` (which also uses `_durable_write_bytes`).
     - Also save `"prev_updated_at": mrow.get("updated_at")` in `updated_managed_files` (L1143) and `removed_managed_files` (L1180).
- **Explicit Reporting Line (`exporter.py` / `auto_flow.py`):**
  - Emit concise human summary `Exported X | Auto-repaired Y | Isolated/Skipped Z` plus structured JSON counts (`exported_entries`, `exported_files`, `auto_repaired`, `isolated_targets`, `isolated_unique_keys`, `held_count`, `removed_files`, `blocked_files`, `outcome`).

---

## 3. Sub-Wave 2B — Detailed File-by-File Specification

### 3.1 Worker Protocol v2 — Single Atomic Per-Slot Store & Pure Replay (`src/mimi/ops/protocol.py` — ZERO `mimi.*` Imports)
- **Protocol Versioning:**
  - Introduce `PROTOCOL_VERSION_V1 = 1`, `PROTOCOL_VERSION_V2 = 2`, `VERSION = 2` (for newly frozen dispatches; `_load_assignment()` accepts `job["version"] in {1, 2}` and switches behavior cleanly so existing v1 jobs replay 100% unchanged!).
- **Single Atomic `results/<hash>.json` Namespace (`check_checkpoint`, `scan_job`, `_resolve_counts`):**
  - Allow 3 mutually exclusive shapes for `v2`:
    1. Answer: `{**bound, "en": str}` (+ optional `"clause_en": list[str]` for `skill_effects`)
    2. Hold: `{**bound, "hold": str}` (1..500 chars)
    3. Isolated: `{**bound, "isolated": {"code": str, "reason": str, "prior_attempt": str, "prior_attempt_sha256": str, "truncated": bool, "window_token": str}}`
  - Validate `isolated` strictly in `check_checkpoint()`: required keys, non-empty `code`/`reason`, `len(prior_attempt) <= 1024`, 64-hex `prior_attempt_sha256`, `type(truncated) is bool`, `8`-hex `window_token`.
  - Update `_resolve_counts()` to count `saved` (valid answers), `isolated` (isolated checkpoints), `held` (explicit holds), `remaining` (missing checkpoints) separately in `.worker.counts[.seg].json` (`{"names_sha": ..., "total": ..., "held": ..., "isolated": ..., "last_batch": ..., "pending_batch": ..., "active_window": ..., "last_ptype": ..., "wire_bytes": ...}`).
  - Completion status when `first_pending is None`:
    - If `counts["held"] > 0` → `"Needs clarification"` (explicit holds remain blocking).
    - Else → `"Ready for collection"` (even if `counts["isolated"] > 0`, because isolated slots are collected into the host ledger and targeted later via `mimi retry-isolated`).
- **Tooling Failure vs. Entry Rejection (`_verify_skill_dotnet_cases`):**
  - Define `class ValidatorUnavailableError(RuntimeError): pass` inside `protocol.py`.
  - In `_verify_skill_dotnet_cases(cases, *, slot_by_id=None)`:
    - If `cases` is non-empty and `not (shutil.which("pwsh") or shutil.which("powershell"))` → **raise `ValidatorUnavailableError("VALIDATOR_UNAVAILABLE: PowerShell host (pwsh/powershell) not found")`** (fixes the silent-pass bug at L1118!).
    - On `OSError`, `subprocess.SubprocessError`, `TimeoutExpired`, JSON/Base64 decode error, `len(rows) != len(cases)`, or missing/duplicate/unexpected `row.get("id")` → **raise `ValidatorUnavailableError(...)`**.
    - Only when a functioning `.NET` validator returns a complete, ID-matched result set and a specific case has `success != True` / wrong `index` / `length` / `groups` / `value` → return attributable per-slot `VALIDATOR_REJECTED` failures keyed by `item_id`!
  - In `_step_agent()`: `ValidatorUnavailableError` propagates out → **exit `5`, ZERO checkpoints written, window stays pending!**
- **Frozen-Window Collapse Evaluation:**
  - In `_step_agent()` (v2), collect all translated (non-hold) raw/normalized slot attempts FIRST, build the frozen window's `all_pairs` and `pairs_by_pack` BEFORE isolating individual slot errors, and run `detect_batch_collapse()` ONCE over `all_pairs` and each `pack_pairs` (`len >= 3`).
  - Record exact `collapse` evidence (`{"eligible": int, "implicated_slots": [int, ...], "packs": {pid: [eid, ...]}}`) in `pending_batch` and isolate all implicated slots with `code="SUSPECT_DUPLICATE_COLLAPSE"`. Never re-run collapse on survivor subsets or replay!
- **Per-Slot Auto-Isolation Flow in `_step_agent()` (v2):**
  1. **Envelope & Binding Gate (fail-closed exit `5`, 0 writes):** UTF-8 decode, block/JSON parse, exact top-level keys (`batch`, `t`/`c`/`hold`), valid `batch_tok`, canonical slot keys `1..N`, no overlap between `t`/`c`/`hold`, no missing/duplicate/foreign slot IDs, `pending_batch` check (see below).
  2. **Per-Slot Validation Loop (no early abort on entry errors):**
     - For each slot `1..N` not in `skip_validation_idxs`:
       - `@hold N` → validate hold reason (if invalid reason → isolate with `INVALID_HOLD_REASON`, else checkpoint `{"hold": ...}`).
       - Skill `clause_v1` (`@N.K`) → validate each clause (`_merge_skill_clause_replies` refactored to return per-slot failures instead of raising globally!), assemble via `assemble_popup_v2`, run `check_checkpoint` + collect `.NET` cases; on any slot error → isolate slot `N` with bounded escaped raw attempt & `code`.
       - Ordinary / flat skill → check literal `\n` in block reply, `_mechanical_normalize`, `_expand_aliases`, `detect_wire_echo_leak`, `check_checkpoint`; on any `ValueError` → isolate slot `N` with bounded escaped raw attempt & `code`.
     - Run frozen-window `detect_batch_collapse()` across the original window pairs; any implicated slot becomes `isolated` (`SUSPECT_DUPLICATE_COLLAPSE`).
     - Run `_verify_skill_dotnet_cases()` for valid skill slots; `ValidatorUnavailableError` aborts with **exit `5`** and zero writes; attributable `VALIDATOR_REJECTED` slot(s) become `isolated` (`DOTNET_REGEX_MISMATCH`).
  3. **Mandatory `pending_batch` Intent & Pure Crash-Recovery Replay:**
     - **Strict cache read (`_read_cache_strict`):** On v2 jobs, if `.worker.counts[.seg].json` exists and is corrupt/unreadable → **fail closed** (`ValueError("Corrupt worker state cache")`), never silently discard!
     - **Check `pending_batch` BEFORE `last_batch`, `batch`, `status`, `step`, `save`, `finish`, and `agent_job.observe()`:**
       - If `pending_batch` exists:
         - `batch` / `status` / `finish` / `save` / unrelated `batch_tok` → fail closed with explicit recovery message naming `pending_batch["token"]` (never advance cursor, never assign new work, never erase intent!).
         - `step` with matching `token` and **identical `payload_sha`**: **PURE REPLAY** — reconstruct checkpoint records deterministically from `pending_batch["verdicts"]` + input payload (skipping `_verify_skill_dotnet_cases()` and all timed checks!), verify any already-written file in `results/` matches `verdict["sha256"]` byte-for-byte (fail closed on conflict), write ONLY missing files atomically, verify all `N` digests, atomically write `last_batch` + clear `pending_batch` + advance counts/wire_bytes, and return the recorded `ok` ack!
         - `step` with matching `token` and **different `payload_sha`** → reject (`ValueError("Conflicting payload for interrupted batch ...")`).
     - **Commit sequence on fresh v2 `step`:**
       1. Serialize every slot checkpoint to canonical bytes (`rec_bytes = encode(record)`) and verify each `<= 512 KiB` and total intent `<= 256 KiB`.
       2. Atomically write `pending_batch` (containing `version: 2`, `token`, `payload_sha`, `ptype`, `slots`, `aliases`, `verdicts: [{slot, kind, code, sha256}]`, `collapse`, `confirmed`, `valid`, `isolated`, `held`, `wire_bytes_delta`) BEFORE writing any `results/` file.
       3. Write every checkpoint atomically via `atomic(results / name, rec_bytes)`.
       4. Verify every written file exists and matches its recorded `sha256`.
       5. Atomically write updated `.worker.counts[.seg].json` with `last_batch` (incl. `valid`, `isolated`, `held`, `ptype`), `pending_batch=None`, `last_ptype=ptype`, and `active_window` for the next window.
     - Return **exit `0`** with `["ok", {"confirmed": N, "valid": V, "isolated": I, "held": H, "already_saved": A, ...}]` + next window (or completion status), even if `V == 0` and `I == N`!

---

### 3.2 `#7` Worker Wire Cleanup, Mirrored Echo Guard & `worker.py finish` (`src/mimi/ops/{protocol,agent_job,manifest}.py`)
1. **Conditional `["rule", ...]` Suppression & `ptype` Transition:**
   - In `_render_window_lines(..., include_rule=True)`: only emit `["rule", ...]` when `include_rule=True`.
   - In `_build_turn_window(..., include_rule=True)`: ALWAYS budget `WINDOW_MAX_WIRE_BYTES = 7500` with `include_rule=True` so any window replayed via `worker.py batch` (which always sets `include_rule=True`) fits identically without changing window boundaries or tokens!
   - In `_step_agent()` when rendering `next`: pass `include_rule = (next_ptype != ptype)` (also `True` on unknown prior type or recovery). Record `last_ptype` in cache doc.
   - Keep `WINDOW_MAX_WIRE_BYTES = 7500`, `WINDOW_ORD_MAX_ENTRIES = 60`, `WINDOW_ORD_MAX_JP_CHARS = 3500`, `WINDOW_SKILL_MAX_ENTRIES = 14`, `WINDOW_SKILL_MAX_JP_CHARS = 2500`, `WINDOW_MAX_GLOSSARY = 60`, `WINDOW_MAX_SPEAKERS = 4` unchanged as controls (tuning belongs to Slice 5!).
2. **Compact `["sec", ...]` Labels & `#N:` Stderr Formatting:**
   - For v2 jobs, emit `["sec", compact_label, defaults]` (shortened category/field label via allowlisted mapping instead of long raw workpack slugs) and format per-slot errors as `#3: <concise reason>` (without redundant 12-hex entry ID noise in worker stderr, while host diagnostics retain full `entry_id`s).
3. **Mirrored Standalone Echo Guard in `protocol.py`:**
   - Implement exact mirror of `validator.py`'s `detect_wire_echo_leak(jp, en)` inside `protocol.py` (zero `mimi.*` imports) and call it in `check_answer()`, `check_skill_answer()`, and `_merge_skill_clause_replies()` before checkpoint creation.
4. **Local `py -3.12 worker.py finish` & Shortened `PROMPT.txt` / `AGENTS.md`:**
   - Embed trusted `finish` metadata in `ASSIGNMENT.json` during `manifest.freeze()` (`{"project_root": str(cfg.project_root), "run_id": run, "worker_id": worker_id, "mode": mode, "lane": "agent"}`).
   - Add `finish` subcommand in `protocol.py:main()` (`py -3.12 worker.py finish [--segment wXX]`):
     - Under `.worker.lock`: validate `ASSIGNMENT.json`, verify no `pending_batch`, verify `pending_count == 0` and `counts["held"] == 0` (isolated slots are permitted!).
     - **Release `.worker.lock` BEFORE spawning host** so `auto-collect-apply` can observe cleanly without lock contention.
     - Run `[sys.executable, "-P", "-m", "mimi", "auto-collect-apply", "--dispatch-id", run_id, ...]` (adding `--worker <seg_or_worker>` when multi-worker or hybrid, `--lane agent` when hybrid; NEVER inferring latest job, NEVER passing `--finalize-partial`), with `cwd=project_root`, `PYTHONPATH=<project_root>/src`, `PYTHONUTF8=1`, `shell=False`, streaming stdout/stderr and returning the host exit code.
   - Shorten `agent_job.py:prompt()` and `agent_job.py:agents_md()` around `py -3.12 worker.py batch`, `py -3.12 worker.py step _out.txt`, and `py -3.12 worker.py finish` (removing long quoted `mimi.bat` paths from agent prompts).

---

### 3.3 Stage 3 — `mimi retry-isolated` & Launcher Shortcut (new `src/mimi/ops/retry_isolated.py`, `src/mimi/ops/auto_flow.py`, `src/mimi/cli.py`)
- **CLI Signature (`src/mimi/cli.py`):**
  - `mimi retry-isolated [--mode agent|zip|github|hybrid] [--category ...] [--max-packs N] [--dry-run] [--no-open]` (default `--mode agent`).
- **Execution Flow (`retry_isolated(cfg, ...)` under `manifest.operation_lock(cfg)`):**
  1. Fail closed if an active dispatch is open (`manifest.get_pointer(cfg).get("active")`) or if `isolation_ledger` marker/table is corrupt.
  2. Reconcile any stale `RESERVED` cases whose `reserved_dispatch_id` is already `CLOSED`/`RECEIVED` or no longer active → flip back to `OPEN`.
  3. Load all `OPEN` cases (`ordinary` and `skill_group`) against the live workspace snapshot & `skill_effects/state.json`:
     - **Auto-resolve** any case whose target is now validly resolved for current `source_sha256` (`REVIEWED`/`APPROVED` ordinary or `VERIFIED` skill) → update `state='RESOLVED'`, `resolved_at=now`, `resolution_note='independently_resolved'`.
     - **Source-changed / removed target** → update `state='RESOLVED'`, `resolution_note='source_changed_or_inactive'` (returns cleanly to normal selection if active with new source).
     - **Protected conflict** → move to `state='REVIEW'` (do not auto-dispatch over human/APPROVED).
     - **Stage 1 mechanical repair pass** (sharing pure helpers with `ops/rescue.py`): if a deterministic v4/authoritative sibling cleanly resolves the effective key with zero ambiguity, apply under monotonic guard and mark `RESOLVED` (`stage1_auto_repaired`).
  4. If zero eligible `OPEN` cases remain (or `--dry-run`): return **exit `0`** with structured counts (`auto_resolved`, `stage1_repaired`, `routed_review`, `reserved_skipped`, `eligible_ordinary`, `eligible_skills`, `job_created=False`) and create NO job!
  5. Otherwise:
     - Deduplicate compatible linked ordinary targets into representatives, attach `repair` context per entry (`{"reason_code": ..., "reason": ..., "untrusted_prior_attempt": excerpt, "attempt_no": n + 1}` — explicitly marked untrusted data!).
     - Pack ONLY those eligible targets (`plan_workpacks` / `split_workpacks` with `entry_ids=...`, `include_isolated=True` + eligible skill groups), freeze/publish dispatch (`manifest.freeze` + `wizard.publish`), and atomically mark packed ledger cases `state='RESERVED'`, `reserved_dispatch_id=run_id`, `retry_count = retry_count + 1` in the same transaction.
     - **Never auto-loop** if a retry fails again — a second failure increments `retry_count`, keeps the case `OPEN` with updated history, and prints the exact `mimi retry-isolated` summary.
- **Launcher Integration (`auto_flow.py`):**
  - Show `Open Isolations: N (run Option 5 or 'mimi retry-isolated')` in `_print_banner()` whenever `open_isolations > 0`, and print `mimi retry-isolated` after any partial-success collect/apply.
  - Add Option `5. Retry Isolated Entries` in `run_launcher()` (when `open_isolations > 0` or always visible in menu `[0-5]`).

---

## 4. Mandatory Test & Fault-Injection Matrix (Author in Chores Pass After Each Sub-Wave Handoff)

- **Slice 2A Verification (`tests/test_slice2a_host_isolation.py`):**
  1. Additive `isolation_ledger` install on writable init (`SCHEMA_VERSION == "2"`), pre-extension read-only DB safe read, corrupt marker+missing-table fail-closed, idempotent vs. conflicting `UNIQUE` attempt rejection, open-case exclusion from `plan_workpacks`/`split_workpacks` (incl. absent `translations` row).
  2. Hardened `detect_wire_echo_leak()` across all 13 keyword tags + `[1,"..."]` + `[1,{...}]` + NGUI `[FF0000]` source + negative controls (`[1]`, `[1, 2]`, `[Poison]`, NGUI tags, English brackets).
  3. Monotonic importer guard inside fan-out: 1 defective representative linked to `APPROVED` human + `REVIEWED` machine + `DRAFT` + absent row → preserves both valid rows, records ledger case cleanly, never downgrades.
  4. `ops_receipt:v2` dual-read & closure for mixed (99+1) and all-isolated (0+N) ordinary + skill packs; legacy v1 job replay unchanged; explicit `hold` remains blocking.
  5. Single `operation_lock` in `auto_collect_apply` + `InterruptedApplyError` precedence when an `IN_PROGRESS` manifest exists + closing-run `materialize_literals()` before pointer release.
  6. Mixed-success `exporter.py` & `archiver.py`: (a) `all_isolated` returns `applied=False` before `compute_managed_orphans()` leaving all managed files untouched; (b) 1-of-2 key omission; (c) single-entry file retirement + exact `undo_run` restoration incl. `prev_updated_at`; (d) stricter `--min-status` / manual edit on single-entry file blocks apply (`outcome="blocked"`, `applied=False`); (e) `--reconcile-missing` absent orphan emits `prev_existed=false` metadata-only removal and `undo_run` restores only DB row; (f) spy verifies `_durable_write_bytes` / `os.fsync` on `prev_managed`/`removed_managed` backups BEFORE `IN_PROGRESS` manifest flush.
- **Slice 2B Verification (`tests/test_slice2b_worker_v2_wire_retry.py`):**
  1. Standalone copied `worker.py` (zero `mimi.*` imports) `batch`/`step` mixed 29+1 & 0+N isolation (`exit 0`), explicit `@hold` blocking completion, mirrored wire-echo rejection (incl. NGUI `[FF0000]`).
  2. `VALIDATOR_UNAVAILABLE` (missing PowerShell, non-zero crash, 250ms timeout, missing/duplicate case ID) → `exit 5`, 0 checkpoints written, batch stays pending; distinct from attributable `VALIDATOR_REJECTED` → isolate slot + `exit 0`.
  3. Exact frozen-window collapse flip test (3 identical EN out of 10 distinct passes vs. 3 out of 6 fails): isolating 4 slots does NOT retroactively flip the other 6; implicated collapse slots isolate cleanly without rerunning on survivors.
  4. Crash-recovery fault injection: kill after `pending_batch` intent, after `k`-of-`N` writes, after `N` writes before `last_batch`; verify corrupt cache fails closed, unrelated token/`batch`/`finish` blocked while pending, identical replay completes purely WITHOUT calling `_verify_skill_dotnet_cases()`, and altered payload is rejected.
  5. `#7` wire checks: `["rule",...]` emitted on `batch`, recovery, and `ordinary` ↔ `skill_effects` transition; suppressed on steady-state same-type `step` (while reserving byte budget for rule-bearing recovery); `["sec",...]` and `#N:` stderr; `worker.py finish` releases `.worker.lock` and invokes bound `auto-collect-apply`.
  6. `mimi retry-isolated` on disposable copy of `data/mimi.db.pre_rescue_20261226T002636Z.bak`: spares all 549 resolved targets, queues at most remaining eligible open targets; empty eligible set returns exit `0` with no job; closed retry dispatch reconciles `RESERVED` → `OPEN`.
