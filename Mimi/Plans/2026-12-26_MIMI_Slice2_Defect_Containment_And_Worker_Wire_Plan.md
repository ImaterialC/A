# Mimi Slice 2 — Tempered Technical Brief & Open Design Questions (`#5` Defect Containment + `#7` Worker Wire)

- **Date:** 2026-12-26 (Rev 2 — Re-tempered directly against `df3d27d0` source; pre-baked schemas/filenames removed so Smart Agent owns the cleanest implementation design in `/plan`)
- **Status:** Tempered Lead Brief — ready for **Smart Agent `/plan`** to inspect local source/DBs, challenge assumptions, finalize the concrete Slice 2 implementation plan, and decide exact module/schema layout before coding.
- **Baseline Repo:** `ImaterialC/Leave-it-to-Mimi` `main` @ `df3d27d08c2ab8c49d22fa0f7f270428d941af09` (PR #34 `#rescue`, PR #35 `#6`, PR #36/#37 `#8`, PR #38 Slice 1 `#4` all merged)
- **Authoritative Upstream Contracts:**
  - Approved Planning Baseline v3.1: `ImaterialC/A@77a93c83` (`Mimi/Plans/2026-12-26_MIMI_Overhaul_Implementation_Plan_Draft_v1.md`)
  - Dual-AI Critique Synthesis: `ImaterialC/A@74066290` (`Mimi/Reviews/2026-12-26_MIMI_Overhaul_Baseline_v3_Dual_AI_Critique_Synthesis.md`)
  - Frozen Slice 1 Control Baseline (`ImaterialC/A@4b68aacb`): 4,525 ordinary slots (`275,198` JP chars) → **201 windows**, `1,169,692` wire bytes, `0` oversized singles; skill lane `0` pending.
- **Delivery Policy (Locked by Owner):**
  - Chores Agent verification prompt is **NEVER** drafted before Smart Agent finishes coding and publishes its handoff report.
  - Once Chores Agent confirms all verification gates are **100% GREEN**, Chores Agent commits, merges directly into `main`, and pushes `origin/main` (zero unnecessary PR gatekeeping).

---

## 1. Verified Current Code Surface at `df3d27d0` (Do Not Duplicate Existing Machinery)

Directly verified against `ImaterialC/Leave-it-to-Mimi` (`9d5baefa`, `35655eef`, `e485bd2f`, `eec252f5`, `df3d27d0`):

1. **Partial Receipt & Local Assignment Infrastructure Already Exists (`manifest.py`, `collector.py`, `health.py`, `importer.py`):**
   - PR 8B (`9d5baefa`) already implemented `PARTIAL_RECEIPT_PREFIX = "ops_partial_receipt:v1:"`, `validate_partial_receipt()`, `target_state(..., partial_target_states=...)`, `load_partial_receipts()`, and `.collected_packs.json` validation (`cleanup_pending`).
   - PR 8C (`35655eef`) already implemented fail-closed Phase 2 `Assignment.from_local_state(..., verify_canonical=True)` + `assignment_sha256` verification in `importer.py` and `manifest.freeze()`.
   - **Verified gap:** `importer.py` Phase 3 still computes `detect_batch_collapse()` over the submitted pack subset, rejects empty `translations`, and its failed-validation `FLAGGED` path uses `allow_overwrite_protected=False` (which protects `APPROVED`/`human` via `is_protected_translation()`, NOT non-human current-source `REVIEWED` rows). Meanwhile `agent_job.py` / `collector.py` only treat a pack as complete when `len(answers) == len(entries)`, so 1 auto-isolated slot would never close under v1 receipts.
2. **Write-Ahead Apply & Crash-Resumable Undo Already Exists (`archiver.py`, `exporter.py`):**
   - PR 8C (`35655eef`) already implemented `_plan_undo_actions()`, `_execute_undo_actions()`, `_apply_undo_db_updates()`, `UNDO_IN_PROGRESS`, and `recreated_managed_files` (with `prev_updated_at`).
   - PR #35 (`eec252f5`) already added `_durable_write_bytes()` (`flush + os.fsync + os.replace + POSIX _fsync_dir`) used by `_atomic_write_json()`.
   - **Verified gaps:**
     - `exporter.py` writes `prev_managed`/`removed_managed` backups via non-fsyncing `_atomic_write_bytes()` before flushing the durable `IN_PROGRESS` manifest, and omits `prev_updated_at` on `updated_managed_files`/`removed_managed_files` (`_apply_undo_db_updates` substitutes `now`).
     - `exporter.py` runs `compute_managed_orphans()` before checking an empty-due-to-isolation plan (`plans == []`), silently emits warnings instead of blocking when stricter `--min-status` preserves an unplanned single-entry file, and skips `removed_managed_files` when `--reconcile-missing` hits an already-absent orphan (leaving a stale `managed_files` DB row).
3. **Wire-Echo Guard Already Exists (`validator.py` @ `e485bd2f`):**
   - `_WIRE_ECHO_RE` currently only matches `tok|rule|batch|speakers|section|ok|err|end|item` and skips whenever `jp.strip().startswith("[")` — missing `"glossary"`, `"status"`, `"partial"`, `"sec"`, numeric slot rows `[1, ...]`, and allowing echoes on NGUI `[FF0000]...` sources.
4. **Operation Locking in `auto_flow.py` (`auto_collect_apply`):**
   - Currently acquires `manifest.operation_lock(cfg)` for collection + pointer release, releases the lock, and re-acquires it for final materialization + `export_translations()`.

---

## 2. Settled Owner Decisions & Non-Negotiable Invariants

### Owner Decisions (Locked)
1. **Worker automatic isolation:** In a well-bound `worker.py step` submission, save all valid entries, isolate independently attributable defective slot(s) with bounded untrusted prior-attempt evidence and reason, and continue uninterrupted (exit `0`, returning counts + next batch or completion, even if all slots in the window were isolated). Explicit `@hold` stays held and blocks normal completion until resolved.
2. **Mixed-success export omission:** Omit an unresolved/isolated effective key from the new export even if it was previously published — **strictly after resolving the full effective key first**, so a defective worker attempt against a valid current-source `APPROVED`/human (or valid current-source `REVIEWED`) row leaves the valid row intact and never unpublishes it.
3. **Targeted retry:** `mimi retry-isolated` targets only genuinely open unresolved cases (including cases whose `translations` row is absent, per the 91-row finding on `data/mimi.db.pre_rescue_20261226T002636Z.bak`).

### Hard Invariants
- **Python 3.12 stdlib-only runtime**; **`src/mimi/ops/protocol.py` MUST retain zero `mimi.*` imports**.
- **`SCHEMA_VERSION = "2"` preserved** (any SQLite ledger extension must be strictly additive with its own compatibility/extension guard so pre-extension read-only inspection does not break and corruption fails closed).
- **Backward compatibility:** Existing v1 dispatches/assignments/receipts must remain readable and replayable unchanged.
- **Failure-boundary separation:**
  - `VALIDATOR_UNAVAILABLE` (missing PowerShell/.NET, process failure, timeout, malformed/incomplete validator output) MUST fail closed (exit `5`, batch stays pending, zero isolations).
  - Malformed envelope, wrong/stale batch token, missing/duplicate/foreign slot ID MUST reject the submission before any write (exit `5`).
  - `VALIDATOR_REJECTED` / attributable bad English / wire echo / frozen-window collapse → isolate ONLY attributable slot(s) and continue.
- **Pure crash-recovery replay:** Crash between `pending_batch` intent, `k`-of-`N` slot writes, and cursor advance MUST recover purely from recorded verdicts without re-running timed validators (e.g. 250ms `.NET` checks) or mutating verdicts on identical replay.
- **Frozen-window collapse:** `detect_batch_collapse()` runs once on the original frozen window's eligible pairs before filtering defective siblings — never re-judged on a shrunk survivor subset.
- **Zero-empty-wipe & durable undo:** An all-isolated export MUST return `applied=False` (`all_isolated`) BEFORE orphan pruning (never deleting existing `0_MasterDB/` files); blocked single-entry file retirement MUST fail closed before mutation; backups MUST be durably flushed before the `IN_PROGRESS` manifest.
- **Wire cleanup (`#7`):** Suppress `["rule", ...]` ONLY on uninterrupted same-type `step` turns (always emit on `batch`, recovery, unknown prior type, and any `ordinary` ↔ `skill_effects` transition); mirror hardened wire-echo detection in both `validator.py` and standalone `protocol.py`; shorten `PROMPT.txt`/`AGENTS.md` around `py -3.12 worker.py finish` (bound to trusted assignment metadata, releasing `.worker.lock` before invoking `auto-collect-apply`).

---

## 3. Open Design Questions for Smart Agent `/plan` (Your Judgment & Pushback Wanted)

Rather than pre-baking internal schemas or module splits, evaluate these concrete design choices against the real local codebase and propose the cleanest, leanest plan:

1. **Single PR vs. Two-Step Split (2A Host First → 2B Worker v2 + `#7` Wire + `retry-isolated`):**
   - Baseline v3.1 recommends landing host readers/receipts/ledger/export recovery before enabling worker v2 isolation + `#7` wire. Confirm whether a 2-step split (2A → 2B) is the cleanest boundary or if any tight coupling (e.g., `protocol.py` checkpoint schema constants shared with `agent_job.py` / `collector.py` / `health.py`) argues for a slightly different split.
2. **Additive SQLite Ledger Layout vs. `meta` + Extension Table:**
   - What is the minimal, cleanest schema and extension-marker design under `SCHEMA_VERSION = "2"` so `importer.py`, `rescue.py`, `splitter.py`, `exporter.py`, `retry-isolated`, and read-only `health.py`/`mine-patterns` all share one authoritative transaction boundary without bloating `store.py` or breaking older read-only paths?
3. **Worker `results/<hash>.json` Single-Namespace Contract & `pending_batch` Pure Replay:**
   - Check `protocol.py`'s existing `_step_agent()`, `_scan_agent_index()`, `pending_batch`, `last_batch`, `.worker.counts.json`, and 256 KiB cache / 512 KiB checkpoint limits. What is the cleanest minimal v2 slot payload (`answer` | `hold` | `isolated`) and `pending_batch` intent structure that guarantees pure crash-recovery replay without risking oversized intents?
4. **Host Collapse Verification Without Re-Running on Subsets:**
   - When `worker.py step` spans multiple packs in one turn window and records frozen-window collapse evidence, what is the lightest way for `collector.py` / `importer.py` to independently verify it without breaking pack-level receipts (`ops_receipt:v2`) or ZIP/GitHub lanes?
5. **Single `operation_lock` Scope in `auto_collect_apply` + Interrupted-Apply Recovery Order:**
   - Trace `auto_flow.py:auto_collect_apply` -> `collector.collect()` -> `materialize_literals()` -> `export_translations()` -> `wizard.release()` to confirm there are no recursive lock acquisitions or unintended side effects on scoped (`--worker`/`--lane`) vs. full collections.
6. **Mixed-Success Export vs. Existing `export_translations()` Preflight & `undo_run`:**
   - Confirm how `exporter.py` and `archiver.py` should represent `prev_existed=false` metadata-only orphan removals (`--reconcile-missing`) and blocked single-entry retirements (stricter `--min-status` or manual edits) with minimal diff while keeping legacy manifests 100% recoverable.
7. **`mimi retry-isolated` & Stage 1 Auto-Repair Boundary:**
   - Confirm exact shared helpers with `ops/rescue.py`, how `retry-isolated` handles ordinary vs. skill targets (and absent `translations` rows like the 91 targets in the pre-rescue backup), and how reservation cleanup works if a retry dispatch is closed/abandoned.

---

## 4. Expected Verification Evidence (To Be Scoped After Implementation Handoff)

- Smart Agent stops after finalizing the Slice 2 plan in `/plan` (read-only) — no coding until approved.
- During subsequent implementation, Smart Agent stops after coding + `py_compile` + its concise handoff report; **Chores Agent's verification prompt will be drafted strictly from Smart Agent's actual handoff report** (with auto-merge to `main` on GREEN).
