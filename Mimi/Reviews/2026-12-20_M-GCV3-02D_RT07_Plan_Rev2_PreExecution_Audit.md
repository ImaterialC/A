# Pre-Execution Audit — M-GCV3-02D (RT-07) Implementation Plan (Rev 2)

- **Date:** 2026-12-20
- **Author:** Antigravity (Plan Mode Audit)
- **Audited Plan:** `Mimi/Plans/2026-12-20_M-GCV3-02D_RT07_Implementation_Plan.md` (`ImaterialC/A@472cc23`)
- **Verified Codebase Baseline:** `ImaterialC/Leave-it-to-Mimi@08f16899ad681ca18bef1316a548a7f4845e8ce1`
- **Verdict:** **SOLID CORE ARCHITECTURE — 8 Concrete Pre-Execution Refinements Recommended** (3 real bug/deadlock catches, 3 edge-case/hygiene fixes, 2 anti-over-engineering simplifications)

---

## 1. Overall Assessment (Project Mimi Fit)

The Rev 2 plan is well-scoped for completing **M-GCV3-02** (`P1 #10`, `P1 #6`, `P1 #9`, plus the final 7 `v3-safe-external-1` CLI commands) without breaking Project Mimi's core invariants (Python 3.12 stdlib-only, `$0` API budget, `SCHEMA_VERSION = "2"`, `v2` default, glossary-independent `undo`). All four locked decisions are practical for a solo maintainer and avoid introducing new subcommands, new DB tables, or parallel pipelines.

Before writing code in `Leave-it-to-Mimi`, auditing Rev 2 line-by-line against `main@08f16899` turned up **several concrete bugs/deadlocks and a few places where we can make the design leaner and more practical**.

---

## 2. Concrete Bugs & Deadlocks to Fix Before Execution

### 1. Manual-Review Edit Deadlock + Spurious Reserved-Name Fan-Out in `sync_manual_edits` (`src/mimi/xuat/indexer.py`)
- **Deadlock (Rev 2 §4 Component B, line 198):** Blocking whenever a `requires_manual_review=True` row is *"NOT already `APPROVED` with `en_text == cleaned_val`"* permanently locks the owner out of editing an **already-approved** manual-review name in a managed `.txt` file (because the new edited value differs from the previously approved `en_text`).
  - **Fix:** Block with `V3_MANUAL_REVIEW_NAME_BLOCK` only when `tl_status != "APPROVED"`. That still prevents a shared non-name edit from silently auto-approving an unreviewed name, while allowing the owner to refine an already-approved name through normal Gate 1–7 / Gate 5 validation.
- **Unintended mass promotion of untouched reserved names (Rev 2 line 199):** On live MasterDB, `1,111` reserved deterministic name rows intentionally remain `UNTRANSLATED` while `6,468` non-name siblings share their `364` keys. Checking `candidate["en_text"].strip() != cleaned_val` across *every* line of a modified file means editing one unrelated line in `Z_Shared.txt` would silently promote hundreds of untouched reserved-name rows to `APPROVED / human` and run Gate 5 validation over all of them.
  - **Fix:** Only stage updates for a key `ksha` when the file's value actually differs from existing translated rows in `candidates` (or no candidate already has `en_text.strip() == cleaned_val`), and never spuriously mutate untranslated `reserved_from_llm_workpack=True` rows whose `candidate_en == cleaned_val` on an unedited key.
- **Guard order when `managed_files` is empty (`indexer.py:311-322`):** All pre-sync guards (`ack_warnings` profile check, `scan_pending_apply_manifests`, and `v3` snapshot/glossary validation) must run **before** `if not managed_rows: return ...`. Otherwise a crash during the very *first* `export --apply` (before SQLite commits any `managed_files` rows) would bypass `InterruptedApplyError`.
- **Empty RHS in managed file (`indexer.py:414`):** Clearing a value to `Key=` currently skips `parsed_entries` while still counting in `cur_keys`, silently advancing `file_sha256` and losing the edit on next export. Block empty RHS (`EMPTY_TRANSLATION`) in 3 lines.

### 2. `protected_human_conflict` False Positives on `FLAGGED` / `STALE` Rows (`src/mimi/xuat/ownership.py`, Rev 2 line 148)
- Checking *any* non-drifted row with `tl_origin == "human"` lets a previously rejected `FLAGGED` human edit (or a `DRAFT` row when exporting `--min-status APPROVED`) block exporting a clean `APPROVED` sibling. Existing tests (e.g., `test_exporter_archive_and_undo.py:171`) also set `origin="human"` and later downgrade rows to `SEEDED`/`FLAGGED`.
- **Fix:** Treat a row in `full_grp` as a protected human constraint only if `tl_status == "APPROVED"` (covering pattern-covered rows outside `uncovered_grp`) **or** (`tl_origin == "human"` and `tl_status in ("DRAFT", "REVIEWED", "APPROVED")` — never `FLAGGED`, `STALE`, or `UNTRANSLATED`, and never letting a `DRAFT` row veto an `APPROVED`-only export when `--min-status APPROVED`).

### 3. Concrete Code/API & Crash-Edge Fixes
- **Wrong attribute name in `seeder.py` (Rev 2 line 168):** `evaluate_v3_avoid_rules(...)` returns `V3AvoidEvaluation.error_findings`, **not** `.errors`. Also construct `GlossaryV3Matcher(glossary)` **once** outside the `active_rows` loop and memoize `match_occurrence` by `(decoded_jp, occ_ctx)` so seeding stays fast on 74,649 rows.
- **Resolve the ambiguous zero-mutation apply rule (`exporter.py`, Rev 2 line 237):** Rev 2 leaves an *"or"* between recording an empty `COMMITTED` manifest + `archive_runs` row vs creating nothing. **Create nothing** (`no run_dir`, `no manifest.json`, `no archive_runs row`) when `not plans and not orphans and not planned_retirement.has_mutations`. This avoids polluting `archive_dir` and avoids making `undo --latest` undo a no-op run, while keeping `test_phase6_regressions.py` green (its repeat export has non-empty `plans`).
- **Atomic `manifest.json` writes & recovery crash-idempotency (`exporter.py` / `archiver.py`):**
  - Currently `manifest_path.write_text(...)` (`exporter.py:712,737`, `archiver.py:376`) is non-atomic. Use atomic tmp-file + `os.replace` with `tmp.unlink(missing_ok=True)` on error for all `manifest.json` and `stage_manifest.json` writes (while keeping direct `os.replace` in `exporter.py` managed file writes so `patch("mimi.xuat.exporter.os.replace")` in fault-injection tests continues to intercept cleanly).
  - Make `recover_interrupted_apply` idempotent across a crash between its SQLite commit (`archive_runs.status = 'UNDONE'`) and flipping `manifest["state"] = "ROLLED_BACK"`: if `archive_runs` already has `status == 'UNDONE'`, skip DB mutation and finish flipping the manifest.
  - In `write_retirement_backups`, write only `empty_files/<rel>` for emptied files (don't duplicate identical bytes into both `originals/` and `empty_files/`).
- **Simulator `still_shadowed_conflicting` & `stage_manifest.json` validation (`simulator.py` / `cli.py`):**
  - Compare only the *last* (effective) managed writer in `after.overwritten_collapsed[sha]` against `after_val`, counting at most once per key so `still_shadowed_conflicting <= still_shadowed_by_unmanaged` always holds.
  - Validate `stage_manifest.json` field types (`dict`, `removed_managed_files: list[str]`, `filtered: bool`) on load, not just JSON syntax.

---

## 3. Practicality & Anti-Over-Engineering Improvements

1. **Deduplicate `v3` shared-key constraint aggregation into one ~30-line pure helper:**
   - Instead of writing three separate reserved-name + manual-review loops in `ownership.py`, `seeder.py`, and `indexer.py`, place one small pure helper `summarize_v3_key_name_constraints(rows, meta_by_eid)` right alongside `parse_v3_name_entry_meta` in `glossary_v3_candidates.py`. Zero new files, less total code, single source of truth.
2. **Make `ExportConflictError` immediately actionable for a solo maintainer:**
   - Pure hard-fail (Decision 1) is the right call, **if** the error actually tells the owner how to fix it. Add an optional `resolution_hint: str = ""` field to `ExportConflict` (included in `to_dict()` and message output) and avoid nonsensical `"-> 1 variants"` messages on `v3_manual_review_name_conflict`: clearly print the canonical `candidate_en` vs divergent values, or the exact `mimi approve --entry-id <id>` needed for unresolved manual-review names.
3. **Self-service guidance on `CORRUPT` manifests:**
   - If a crash happens while writing backups *before* `manifest.json` exists, `tl_text_dir` was never touched, yet `scan_pending_apply_manifests` fails closed with `state="CORRUPT"`. Include the exact `run_dir` path and a clear one-line explanation in the error message so the owner knows when it is safe to inspect/remove an incomplete pre-manifest backup directory.
4. **Drop optional `__init__.py` re-export churn (`src/mimi/extract/__init__.py`, `src/mimi/workpack/__init__.py`):**
   - All production code and all 260 tests already import from submodules directly, and eager package `__init__.py` re-exports caused PR #13's circular import issue (`xuat/__init__.py`). Skipping this optional housekeeping keeps the RT-07 diff cleaner with zero functional downside.

---

## 4. Recommended Decision Before Execution

Approve integrating these 8 refinements into the execution of M-GCV3-02D (RT-07) (keeping all 4 locked Rev 2 decisions intact and skipping optional `__init__.py` re-export churn), then proceed directly to Gate A core implementation.
