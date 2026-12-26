# Mimi Slice 2 Implementation Plan — Defect Containment (#5) & Worker Wire Cleanup (#7)

- **Date:** 2026-12-26
- **Status:** Ready for Execution (Derived directly from Approved Baseline v3.1 `ImaterialC/A@77a93c83` + Dual-AI Critique `ImaterialC/A@74066290`)
- **Baseline Repo:** `ImaterialC/Leave-it-to-Mimi` `main` @ `df3d27d08c2ab8c49d22fa0f7f270428d941af09` (PR #35 `#6`, PR #36/#37 `#8`, PR #38 Slice 1 `#4` all merged)
- **Frozen Slice 1 Control Baseline (`ImaterialC/A@4b68aacb`):** 4,525 ordinary slots (`275,198` JP chars) → **201 windows**, `1,169,692` wire bytes, `0` oversized singles; skill lane `0` pending.
- **Delivery Policy (Zero Gatekeeping):** Once Chores Agent (Devin) confirms real-program smoke + `ruff` + full `pytest` + `git diff --check` are **100% GREEN**, Chores Agent commits, merges directly into `main`, and pushes `origin/main` in the same pass.

---

## 1. Execution Split (Per Baseline v3.1: Host Readers First, Then Worker v2 + Wire + Retry)

Slice 2 touches both the host DB/exporter/receipt pipeline and the standalone zero-import `ops/protocol.py` worker. Per Baseline v3.1 (*"Prove #5 host receipt and export recovery with fixtures, then enable worker v2 and #7 together. Land those readers first."*), Slice 2 executes in **two crisp, self-contained sub-waves**, each exiting 100% green on `main`:

| Sub-Wave | Branch | Scope | Outcome on `main` |
|---|---|---|---|
| **Slice 2A** | `feat/slice2a-host-isolation-and-export` | Host Foundation: SQLite additive isolation ledger (`SCHEMA_VERSION = "2"`), Stage 1 provenance resolution + importer monotonic write guard, disposition-aware `importer.py` + `ops_receipt:v2` dual-read (`collector.py`, `agent_job.py`, `health.py`, `dashboard.py`, `reset.py`), hardened `validator.py` echo/collapse checks, single `operation_lock` in `auto_collect_apply`, and mixed-success `exporter.py`/`archiver.py` (pre-orphan `all_isolated`, blocked retirement, `prev_existed=false` metadata-only orphan, durable backups before manifest flush). | Host cleanly ingests both legacy v1 jobs and v2 mixed/all-isolated fixtures, never downgrades valid rows, never wipes `0_MasterDB/` on all-isolated exports, and proves exact undo/recovery. |
| **Slice 2B** | `feat/slice2b-worker-v2-wire-and-retry` | Worker v2 & `#7` Wire + Stage 3 Retry: Single atomic `results/<hash>.json` slot namespace (`answer` / `hold` / `isolated`), `VALIDATOR_UNAVAILABLE` vs `VALIDATOR_REJECTED`, frozen-window collapse binding, mandatory pure `pending_batch` replay, `["rule",...]` suppression on same-type `step` + re-emit on `ptype` transition, compact `["sec",...]`, `#N` errors, mirrored standalone echo checks, `py -3.12 worker.py finish` + shorter `PROMPT.txt`/`AGENTS.md`, and `mimi retry-isolated` + launcher shortcut. | End-to-end live mixed-window & all-isolated execution, uninterrupted worker progression, compact wire savings, and 1-command targeted retry (`mimi retry-isolated`) verified on the 6-answer pre-rescue fixture (sparing all 549 resolved targets). |

---

## 2. Sub-Wave 2A — Host Isolation, Receipts v2 & Mixed-Success Export

### 2A.1 Additive SQLite Isolation Ledger (`src/mimi/db/store.py`, `src/mimi/db/schema.sql`, `src/mimi/ops/isolation.py`)
- **Keep `SCHEMA_VERSION = "2"` unchanged.**
- Add an additive indexed table (`isolation_ledger`) plus a separately versioned `meta` marker (`isolation_ledger_schema_version = "1"`) installed transactionally on guarded writable `WorkspaceStore` init (validating expected columns/constraints if marker exists; treating marker-present + missing/incompatible table as corruption; pre-extension read-only DBs safely report empty/no ledger).
- **Columns & uniqueness:**
  - `case_id` (PK), `dispatch_id`, `workpack_id`, `target_type` (`ordinary` | `skill_group`), `target_id`, `source_sha256`, `effective_key_sha`, `submission_sha256`, `attempt_no`, `state` (`OPEN` | `RESERVED` | `RESOLVED` | `REVIEW`), `reason_code`, `reason_detail`, `prior_attempt_excerpt` (bounded, escaped untrusted data), `prior_attempt_sha256`, `prior_attempt_truncated` (0/1), `provenance_json`, `dependencies_json` (parent/rule/linked IDs), `retry_count`, `reserved_dispatch_id`, `resolution_note`, `created_at`, `updated_at`, `resolved_at`.
  - Unique binding on `(dispatch_id, workpack_id, target_type, target_id, source_sha256, submission_sha256)` — reject duplicate identity with different content (never silent `INSERT OR IGNORE`).
  - Indexes on `(state, target_type, target_id)`, `(state, effective_key_sha)`, and `(target_type, target_id, source_sha256)`.
- **Selection exclusion (`src/mimi/workpack/splitter.py`, `src/mimi/db/store.py`):**
  - Open ledger cases (`state IN ('OPEN', 'RESERVED', 'REVIEW')`) for current `source_sha256` are excluded from ordinary `auto-start` / `split_workpacks` selection even if the entry is `FLAGGED` or has no `translations` row, and exposed as a separate `open_isolations` count in delta/banner/dashboard.

### 2A.2 Stage 1 Precedence & Monotonic Guard (`src/mimi/workpack/importer.py`, `src/mimi/ops/rescue.py`, `src/mimi/workpack/validator.py`)
- **Hardened `_detect_wire_echo_leak()` (`src/mimi/workpack/validator.py`):**
  - Match actual JSON array protocol grammar (wrapped, indented, escaped, or truncated prefixes): `"batch"`, `"rule"`, `"speakers"`, `"tok"`, `"glossary"`, `"section"`, `"sec"`, `"status"`, `"partial"`, `"ok"`, `"err"`, `"end"`, `"item"`, plus positive integer slot arrays `[1,"..."]`, `[1,"...",{}]`, `[1,{"jp":...}]`.
  - **Remove the blanket `not jp.strip().startswith("[")` bypass** (so NGUI `[FF0000]...[-]` sources cannot sneak wire echoes through). Keep legitimate `[1]`, `[1, 2]`, `[Poison]`, NGUI color tags, and English brackets passing.
- **Explicit Effective-Key Precedence Ladder (Highest First):**
  1. Protected `APPROVED` or `origin='human'` (current `source_sha256`)
  2. Reserved Glossary v4 binding in declared scope
  3. Verified `global_masterdb`
  4. Verified deterministic rendering (`ALL_DETERMINISTIC_ORIGINS`)
  5. Other validated current-source `REVIEWED` translation
  6. Validated fresh worker answer
  7. Weaker `DRAFT`/`SEEDED` (guidance only, never wins export)
- **Monotonic Per-Target Write Guard Inside `importer.py` Fan-Out:**
  - Before EVERY target write (both normal upsert AND `FLAGGED` path inside linked-entry fan-out), check the live row under the same `BEGIN IMMEDIATE` transaction.
  - **NEVER overwrite or downgrade any existing valid current-source `REVIEWED` or `APPROVED` row** (human OR machine). Record the failed/conflicting attempt in `isolation_ledger` without mutating the valid row; apply fresh answers/flags only to mutable targets (`UNTRANSLATED`, `STALE`, `DRAFT`, `FLAGGED`, or absent).
- **Disposition-Aware v2 Import Path:**
  - Accept v2 replies carrying both `translations` and `isolated` dispositions (allowing `translations == []` ONLY when a proven complete non-empty v2 pack accounts for every target via `isolated` / independent resolution; preserve legacy v1 empty-reply rejection).
  - Run `isolation_ledger`, translation updates, and `ops_receipt:v2` writes inside **one `BEGIN IMMEDIATE` transaction** on the same SQLite connection (no nested transactions, no standalone committing `set_meta()` calls mid-commit).

### 2A.3 Dual-Read `ops_receipt:v2` & Single `operation_lock` (`src/mimi/ops/{collector,agent_job,manifest,health,dashboard,reset,auto_flow}.py`)
- **Single Per-Slot Worker Checkpoint Format (`agent_job.py`):**
  - Recognize 3 mutually exclusive variants in `results/<hash>.json`: valid answer (`"en"`), explicit `"hold"`, and v2 `"isolated"` (`{"reason_code": ..., "reason": ..., "prior_attempt": ..., "prior_attempt_sha256": ..., "truncated": bool}`).
  - A pack is **complete** for v2 collection when every frozen entry is accounted for as `answer` or `isolated` (with `0` holds and `0` missing slots). `hold` still blocks normal completion.
- **`ops_receipt:v2` & `ops_partial_receipt:v2` (`collector.py`, `health.py`, `dashboard.py`, `reset.py`):**
  - Dual-read v1 and v2 receipts by assignment/manifest version (`protocol_version`).
  - v2 full receipt records versioned bindings, submission digest, and disjoint exhaustive per-target final outcomes (`accepted`, `isolated`, `independently_resolved`). Counts toward `all_done` so 1 isolated slot never traps a pack in permanent `PARTIAL`.
  - Skill path: allow 0 `VERIFIED` groups when all groups in a v2 skill pack are cleanly isolated (no fake `VERIFIED` state, no blanket `skill_errors` abort); preserve skill journal before/after digest reconciliation.
  - Reject `VALIDATOR_UNAVAILABLE` tooling failures cleanly without isolating entries.
- **Single `operation_lock` & Recovery Order (`auto_flow.py:auto_collect_apply`):**
  - Hold `manifest.operation_lock(cfg)` continuously across: `IN_PROGRESS` apply scan (block until `recover_interrupted_apply` finishes if pending) → skill journal reconciliation → collection → final materialization (permitting same closing run while pointer stays active) → `export_translations()` → final pointer release. (Eliminates the lock gap and removes the need for a separate pending-export-receipt file.)

### 2A.4 Mixed-Success Export, Protected Single-Entry Files & Durable Undo (`src/mimi/xuat/{ownership,exporter,archiver}.py`)
1. **Partition Attributable Failures Before Aggregate Validation:**
   - Resolve `ownership.py` effective keys after expansion; isolate attributable conflicts/invalid rules/invalid entries into `isolation_ledger` and omit unresolved effective keys from the new export — **unless** an `APPROVED`/human or higher-rank valid authoritative sibling cleanly resolves the effective key. Recompute literal coverage after dropping any invalid runtime regex.
2. **Pre-Orphan `all_isolated` Guard (`exporter.py`):**
   - Check `all_isolated` (`plans == []` because all candidates were lost to isolation) **BEFORE** calling `compute_managed_orphans()`. Return `outcome="all_isolated"`, `applied=False`, stale-tree warning, zero disk writes, zero orphan pruning.
   - Distinguish `clean_empty`, `ok`, `partial_success`, `all_isolated`, `blocked`, and `fatal` explicitly in `ExportResult.to_dict()`, CLI, JSON, and launcher.
3. **Blocked Retirement & `prev_existed=false` Metadata-Only Orphans (`exporter.py`, `archiver.py`):**
   - Compute intended removals independently of `compute_managed_orphans()`. If stricter `--min-status`, manual edit, or ownership guard prevents removing a previously published managed file whose sole key was isolated, **block the apply before any mutation** (`applied=False`, explicit paths/reasons; never silently return `applied=True`).
   - If an orphan managed file is already missing on disk: block by default; under `--reconcile-missing`, emit a versioned metadata-only removal record (`prev_existed=false`, full prior DB metadata incl. `prev_updated_at`) so `managed_files` deletes cleanly during DB commit and `undo_run` restores only the DB row without fabricating a disk file.
4. **Power-Loss Backup Durability (`exporter.py`, `archiver.py`):**
   - Write all `prev_managed` and `removed_managed` backups via `_durable_write_bytes()` (flush + `os.fsync`) and verify backup digests **before** flushing the durable `IN_PROGRESS` manifest. Save `prev_updated_at` across updated, removed, and recreated records for exact undo DB parity.
5. **Explicit Reporting:**
   - Emit `Exported X | Auto-repaired Y | Isolated/Skipped Z` with separate target, unique-key, held, and file counts.

---

## 3. Sub-Wave 2B — Worker v2 Per-Slot Isolation, `#7` Wire Cleanup & `mimi retry-isolated`

### 3B.1 Worker Protocol v2 (`src/mimi/ops/protocol.py` — Strictly Zero `mimi.*` Imports)
- **Single Atomic Per-Slot `results/<hash>.json` Writes:**
  - In `_step_agent()`, validate the envelope/binding first (malformed envelope, wrong batch token, missing/duplicate/foreign slot IDs → exit `5`, zero writes).
  - Split tooling errors (`VALIDATOR_UNAVAILABLE`: missing PowerShell/.NET, non-zero script crash, timeout, missing/duplicate case IDs) from entry rejections (`VALIDATOR_REJECTED`: attributable mismatch). On `VALIDATOR_UNAVAILABLE`, fail closed with exit `5` and zero slot writes.
  - **Frozen-Window Collapse:** Run `detect_batch_collapse()` **once** on the original frozen window's eligible pairs (`>= 6` JP chars after markup removal) before filtering defective siblings; isolate the union of implicated slots; record collapse evidence in `pending_batch` and never re-run collapse on shrunk survivor subsets or replay.
  - **Pure Mandatory `pending_batch` Replay:** Inspect `pending_batch` BEFORE `last_batch`, `batch`, `status`, `step`, `finish`, and collection. Persist payload digest, frozen membership, per-slot verdicts, canonical checkpoint hashes, collapse evidence, prior cursor, prior `ptype`, and count/byte deltas first; write valid + isolated + hold checkpoints atomically into `results/<hash>.json`; verify digests; then atomically advance cursor/ack and clear intent. On identical replay, reconstruct/complete missing files from recorded verdicts without ever re-running timed `.NET` checks. Reject altered payload bytes or foreign tokens while pending.
  - On valid well-bound submission, return **exit `0`** with `valid`, `isolated`, `held`, `rem` counts + next batch (or completion), even when 100% of slots were isolated.

### 3B.2 `#7` Wire & Prompt Bloat Cleanup (`src/mimi/ops/protocol.py`, `src/mimi/ops/agent_job.py`)
- **Conditional `["rule", ...]` Emission:**
  - Emit `["rule", ...]` ONLY on explicit `worker.py batch`, recovery, unknown prior `ptype`, or when `ptype` transitions (`ordinary` ↔ `skill_effects`). Suppress on steady-state same-type `step` turns (reserving byte budget so rule-bearing recovery of the identical frozen window still fits).
- **Compact Wire Labels & Errors:**
  - Replace verbose `["section", ...]` strings with allowlisted compact `["sec", "<tag>"]` labels and stderr item errors with `#N:` local slot aliases (retaining full entry IDs in host diagnostics).
- **Mirrored Standalone Echo Detection:**
  - Mirror `validator.py`'s hardened `_detect_wire_echo_leak()` (no `mimi.*` imports) before checkpoint persistence and after mechanical normalization, sharing parity fixtures with host tests.
- **Local `py -3.12 worker.py finish` & Shortened `PROMPT.txt` / `AGENTS.md`:**
  - Add `worker.py finish` resolving trusted assignment metadata (`run_id`, `worker_id`, `lane`, `project_root`), releasing `.worker.lock`, and invoking the bound host's `auto-collect-apply --dispatch-id <run> [--worker <id>] [--lane <lane>]` (never inferring latest job, never silently enabling `--finalize-partial`). Shorten `PROMPT.txt` and `AGENTS.md` around relative commands.

### 3B.3 Stage 3 — `mimi retry-isolated` & Launcher Shortcut (`src/mimi/ops/retry_isolated.py`, `src/mimi/ops/auto_flow.py`, `src/mimi/cli.py`)
- Add `mimi retry-isolated [--mode agent|zip|github|hybrid] [--category ...] [--max-packs N] [--dry-run] [--no-open]` plus a launcher menu shortcut when `open_isolations > 0`.
- Under `operation_lock`:
  1. Resolve `OPEN` ledger cases against live snapshot.
  2. Auto-close cases already resolved independently (valid current-source `REVIEWED`/`APPROVED`).
  3. Skip in-flight `RESERVED` cases; route protected conflicts and changed-source cases to explicit review / fresh selection.
  4. Attempt safe Stage 1 mechanical repair first (zero AI tokens).
  5. If zero eligible cases remain, return **exit `0`** with exact counts and create no job.
  6. Otherwise atomically mark eligible cases `RESERVED`, pack ONLY those targets with their `reason_code` + bounded escaped `prior_attempt` (labeled untrusted data) + minimal context, deduplicating compatible linked requests. Never auto-loop on repeat failure.
- Verify on a disposable copy of the 6-answer pre-rescue fixture (`data/mimi.db.pre_rescue_20261226T002636Z.bak`) that all 549 resolved targets are spared and at most the remaining open targets are queued.

---

## 4. Verification & Auto-Merge Gates (Chores / Devin)

For BOTH **Slice 2A** and **Slice 2B**, Chores Agent runs:
1. Real-program / fault-injection verification on disposable DBs (zero mutations to live `data/mimi.db`, `master_cdb_derived.db`, or `PriconneRe-TL`):
   - **2A:** Mixed 99+1 & 0+N v2 collection; 1 bad rep linked to `APPROVED` human + `REVIEWED` machine + `DRAFT` + absent row; all-isolated export returns `applied=False` with all 411 managed files untouched; single-entry managed file omission + protected-file block + `--reconcile-missing` absent-orphan metadata cleanup + exact `undo_run` / `recover_interrupted_apply` DB+disk parity; durable backup fsync before `IN_PROGRESS` manifest; v1 legacy job replay unchanged.
   - **2B:** Live worker `batch`/`step` mixed 29+1 & 0+N isolation (exit 0), `VALIDATOR_UNAVAILABLE` (exit 5, 0 writes), frozen 3-of-10 vs 3-of-6 collapse stability, crash-after-intent / crash-after-k-writes pure replay without re-running `.NET`, `["rule",...]` suppression & `ptype` switch re-emit, mirrored wire-echo rejection (incl. NGUI `[FF0000]` source), `worker.py finish`, and `mimi retry-isolated` on disposable 6-answer fixture.
2. Static & full regression gates:
   - `py -3.12 -m ruff check --no-cache <changed src & test files>` (exit 0)
   - `py -3.12 -m pytest -q --tb=short` (full suite PASS)
   - `git diff --check` (exit 0)
   - Verify `src/mimi/ops/protocol.py` retains zero `mimi.*` imports and `SCHEMA_VERSION == "2"`.
3. **Auto-Merge on GREEN:** Stage intended files → commit on feature branch → fast-forward/merge into `main` → push `origin/main` → publish verification report to `ImaterialC/A` `main`.
