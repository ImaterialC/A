# Implementation Plan — Post-Slice 4 Audit Remediation Batch 2 (Host Collapse Authority, Lock/TOCTOU, Effective-Key Fan-Out/Sync & Skill Hardening)

- **Date:** 2026-12-27
- **Target Repo:** `ImaterialC/Leave-it-to-Mimi`
- **Target Branch:** `fix/audit-batch2-host-worker-consistency` (branch from `origin/main` **AFTER Batch 1 merges to `main`**)
- **Authoritative Audit Synthesis:** `ImaterialC/A@dfcb225071cb3151989d0ab2a5a86d5e60774715` (`Mimi/Reviews/2026-12-27_MIMI_Dual_AI_6Segment_Mass_Audit_Synthesis.md`)
- **Prerequisite:** Batch 1 (`Mimi/Plans/2026-12-27_MIMI_Audit_Batch1_Guards_Undo_Hygiene_Plan.md`) merged and GREEN on `origin/main`.

---

## 1. Objective

Close the remaining **2 confirmed P1 defects** (`M-P1-03`, `M-P1-05`) and **8 confirmed P2 core-logic/durability defects** (`M-P2-05`, `M-P2-08`, `M-P2-12..17`) uncovered by the Dual-AI 6-Segment Mass Audit, bringing the entire Slice 1–4 pipeline to unconditional readiness for Slice 5 final A/B replay.

---

## 2. Scope & Verified Problems to Resolve

### A. Confirmed P1 Defects
1. **`M-P1-03` — Host-authoritative frozen-window duplicate-collapse enforcement**
   - **Files:** `src/mimi/ops/protocol.py`, `src/mimi/ops/agent_job.py`, `src/mimi/ops/collector.py`, `src/mimi/workpack/importer.py`
   - **Problem:** Worker v2 detects `SUSPECT_DUPLICATE_COLLAPSE` per frozen window in `_evaluate_window()`, persists it in `pending_batch`, and then strips `collapse` when finalizing the completed receipt. `agent_job.observe()` omits `window_collapse` from v2 agent replies, causing `importer.py` to fall back to a weaker whole-pack threshold (diluting 3/5 per window into 3/20 -> 0 flags) and bypassing the truncated-attempt fail-closed branch.
   - **Required outcome:** Make the host authoritative for frozen-window collapse verification on v2 agent replies — either by reconstructing frozen window membership deterministically from host-owned frozen assignment/segment data or carrying host-verifiable window membership/evidence so `agent_job.observe()` / `collector.py` / `importer.py` independently enforce per-window collapse and fail closed when a relevant prior attempt is truncated and cannot be verified. Forging isolated checkpoints into individually valid `en` checkpoints must NOT bypass window collapse into `REVIEWED`.

2. **`M-P1-05` — `auto_start()` snapshot/generation TOCTOU window before `operation_lock`**
   - **Files:** `src/mimi/ops/auto_flow.py` (`auto_start`), `src/mimi/ops/manifest.py`
   - **Problem:** `auto_start()` captures `manifest.current(cfg, glossary)` and runs `verify_generation()` before acquiring `manifest.operation_lock(cfg)`, then calls `manifest.freeze()` without revalidating identity/generation inside the lock. A concurrent `auto_sync()` can advance the snapshot in between, publishing a dispatch that is stale at birth and immediately rejected by `collector.py`.
   - **Required outcome:** Inside `manifest.operation_lock(cfg)` immediately before `manifest.freeze()`, recompute `manifest.current(cfg, glossary)` and verify that snapshot/profile/glossary identity and selected workpack generation still match; abort cleanly before `manifest.freeze()` if anything changed.

### B. Confirmed P2 Core-Logic & Durability Defects
3. **`M-P2-05` — Kyouka strict 17-key contract & 64-hex SHA-256 enforcement**
   - **Files:** `src/mimi/extract/kyouka_sync.py` (`_parse_kyouka_json_strict`), `tests/test_kyouka_sync.py` (if any fixture omits required keys)
   - **Problem:** `_parse_kyouka_json_strict()` only requires 3 keys (`schema_version`, `status`, `updated`) and does not validate 64-hex format on SHA-256 fields; omitted `db_path`/`sha256` silently bypasses mismatch checks in `auto_flow.py`.
   - **Required outcome:** Enforce the complete 17-key Kyouka `schema_version=1` contract (allowing `null` only where the contract permits, e.g. `error`, `previous_*`, or `sha256` on error/skipped states) and validate exact 64-hex lowercase/ASCII format on populated SHA-256 fields.

4. **`M-P2-08` — Contextual legacy `v4-assignment-1` matcher compatibility**
   - **Files:** `src/mimi/workpack/binding.py` (`supported_matcher_version`), `src/mimi/ops/manifest.py`, `src/mimi/workpack/importer.py`
   - **Problem:** `supported_matcher_version()` globally accepts bare legacy `v4-assignment-1` everywhere it is called instead of restricting it strictly to already-dispatched frozen v1 runs.
   - **Required outcome:** Require the current digest-bearing `current_matcher_version()` for fresh v2 dispatches/generation verification, and permit bare `v4-assignment-1` ONLY when explicitly loading/collecting a frozen legacy v1 dispatch.

5. **`M-P2-12` — Effective-key linked aliases rejected by representative's raw `Assignment` key**
   - **Files:** `src/mimi/workpack/splitter.py`, `src/mimi/ops/manifest.py`, `src/mimi/workpack/importer.py`, `src/mimi/glossary/assignment.py`
   - **Problem:** Under default `lhs_fields` (`unit_data.comment`, etc.), `plan_workpacks()` links entries sharing `effective_ksha()` even when raw `decoded_jp` differs (e.g. `"あ\n\nい"` vs `"あい"`). Local `Assignment` stores only the representative's raw key, so `importer.py` fan-out calls `local_assignment.finish(tgt.rep_eid, escape_xuat_field(decoded_jp, is_key=True), ...)` and hits `ASSIGNMENT_HOLD` (`unknown line or changed key`) on valid linked aliases.
   - **Required outcome:** Ensure valid linked aliases with identical `effective_ksha()` and verified source integrity pass fan-out cleanly WITHOUT weakening `Assignment.finish()`'s exact-key tamper proof (e.g., verify/record per-target or canonical effective-key proof explicitly, or evaluate whether raw-different aliases should carry their own verified Assignment entry).

6. **`M-P2-13` — `sync_manual_edits()` and `seed_from_corpus()` missing `effective_lhs`/`effective_ksha` (`newline_strip`)**
   - **Files:** `src/mimi/xuat/indexer.py`, `src/mimi/xuat/seeder.py`, and their CLI/auto-flow/runner callers (`cli.py`, `ops/auto_flow.py`, `runner/pipeline.py`)
   - **Problem:** Neither `sync_manual_edits()` nor `seed_from_corpus()` threads `newline_strip` or indexes `effective_lhs`/`effective_ksha`. Manual edits to exported default LHS-stripped fields containing `\n\n` fail with `UNKNOWN_MANAGED_KEY`, and `sync_manual_edits()` classifies boss groups with default `NewlineStripConfig()`.
   - **Required outcome:** Thread `newline_strip` through `sync_manual_edits()` and `seed_from_corpus()`, indexing both raw and effective four-forms consistently (preserving ambiguity/collision checks and passing `newline_strip` into `is_boss_description_group()`).

7. **`M-P2-14` — Global skill regex collision guard false negative on finite probes**
   - **Files:** `src/mimi/skill/collisions.py`, `src/mimi/skill/workflow.py` (`_check_global_skill_collisions`)
   - **Problem:** Finite probe sampling misses real regex-language intersections (reproduced: `^敵(\d+)味方(\d+)2$` vs `^敵(\d+)2味方(\d+)$` both match `敵112味方112`, yet `_check_global_skill_collisions()` returns `{}`).
   - **Required outcome:** Replace finite-probe-only acceptance with an exact intersection/overlap check for Mimi's supported anchored numeric-capture regex grammar (or fail closed when disjointness cannot be proven), ensuring the reproduced pair is caught while avoiding false positives on truly disjoint patterns.

8. **`M-P2-15` — Host `.NET` unavailability handling & v2 skill-failure collector bookkeeping**
   - **Files:** `src/mimi/skill/workflow.py` (`commit_skill_answers`), `src/mimi/ops/collector.py` (`collect`)
   - **Problem:** (a) Host `commit_skill_answers()` does not wrap `dotnet.run_batch()` host/transport/timeout errors cleanly (uncaught `ValueError`/`CalledProcessError`/`TimeoutExpired` crashes `collect()` instead of returning an attributable fail-closed error); (b) in `collector.py`, when ordinary packs already committed and a v2 skill pack fails, early `return 5` leaves `committed=False`, `new_packs=[]`, and skips receipt/cleanup bookkeeping for the committed ordinary packs.
   - **Required outcome:** Catch host `.NET` unavailability/transport/timeout cleanly in `commit_skill_answers()` (fail-closed, no state mutation) and ensure `collector.py` accurately reports already-committed ordinary packs and runs their cleanup bookkeeping even when skill verification fails.

9. **`M-P2-16` — `split_workpacks()` commits DB rows/latest-generation before writing pack files**
   - **File:** `src/mimi/workpack/splitter.py` (`split_workpacks`)
   - **Problem:** `split_workpacks()` commits `workpacks`, `workpack_items`, `workpack_binding:*`, and `meta['workpack_latest_generation']` BEFORE writing pack JSON/prompt/manifest files to disk. An I/O error leaves committed OPEN DB rows and `workpack_latest_generation` pointing to missing files.
   - **Required outcome:** Write and verify all generation pack/prompt/manifest artifacts on disk (e.g. staging/atomic publish) BEFORE committing the DB rows and advancing `workpack_latest_generation` (or implement clean rollback/recovery on write failure so `workpack_latest_generation` never points to missing files).

10. **`M-P2-17` — Extractor & Global MasterDB hash-vs-read TOCTOU windows**
    - **Files:** `src/mimi/extract/extractor.py` (`extract_derived_db`), `src/mimi/extract/readonly.py`, `src/mimi/extract/global_masterdb.py` (`import_global_masterdb`)
    - **Problem:** `extract_derived_db()` hashes `derived_db_path` before opening/copying and hashes `schema_path` after parsing; `import_global_masterdb()` builds EN/JP caches from live DBs before calling `compute_global_import_fingerprint()`.
    - **Required outcome:** Read schema bytes once and derive both the parsed JSON and `extraction_schema_sha256` from those exact bytes; hash the exact snapshot copy/bytes opened for extraction and Global MasterDB cache building so stored provenance/fingerprints strictly match the bytes read.

---

## 3. Hard Constraints & Invariants

- Python 3.12 stdlib-only runtime; `SCHEMA_VERSION = "2"` preserved.
- `src/mimi/ops/protocol.py` MUST retain **zero `mimi.*` imports**.
- Do NOT touch Slice 5 scope (`M-P2-18` boss witness relaxation, comparative A/B replay, cap tuning) or GPT `S5-01` (locked owner decision #2).
- Never mutate live `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`, `D:\Leave-it-to-Mimi\data\mimi.db`, `D:\Leave-it-to-Mimi\data\mimi.db.pre_rescue_20261226T002636Z.bak`, `C:\[Gacha]\PriconneRe-TL`, or untracked local files (`local_config.json`, `GlobalMasterData/`, `D:\Mimi\jobs\...`). Never run `rm -rf`, `mktemp`, or `git clean`.

---

## 4. Handoff & Verification Contract

- **Smart Agent:** Implement Batch 2 production fixes cleanly on `fix/audit-batch2-host-worker-consistency` (branched from `origin/main` after Batch 1 merges), stop immediately after coding + `py -3.12 -m py_compile` + AST zero-`mimi.*` check on `protocol.py`, and publish `Mimi/Reports/2026-12-27_MIMI_Audit_Batch2_Handoff.md` to `ImaterialC/A`.
- **Chores Agent (Devin — dispatched ONLY after Smart Agent handoff):** Author lean focused regressions for all Batch 2 items (including barrier/race test for `auto_start`, forged-checkpoint window-collapse test, exact skill collision test, cross-field effective-key fan-out & manual-edit sync test, and splitter I/O failure test), run disposable CLI smoke + scoped `ruff` + full `pytest` + `git diff --check` + zero-mutation SHA-256 check, and on **100% GREEN** commit, merge into `main`, and push `origin/main`.
