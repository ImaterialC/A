# M-GCV3-02D (RT-07) Core Implementation Report

- **Date:** 2026-12-20
- **Repository:** `ImaterialC/Leave-it-to-Mimi` (base commit `main@08f16899ad681ca18bef1316a548a7f4845e8ce1`, uncommitted working tree)
- **Pinned Upstream Reference (Read-Only):** `ImaterialC/PriconneRe-TL@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` (`docs/glossary/glossary.json` SHA-256 `86e14702...`)
- **Plan & Review Lineage:**
  - Rev 1 Plan: `ImaterialC/A@b5362f85` (`Mimi/Plans/2026-12-20_M-GCV3-02D_RT07_Implementation_Plan.md`)
  - Lead Plan Review (Rev 1): `ImaterialC/A@4b1fd5b6` (`Mimi/Reviews/2026-12-20_M-GCV3-02D_RT07_Plan_Review.md`)
  - Rev 2 Plan: `ImaterialC/A@472cc231` (`Mimi/Plans/2026-12-20_M-GCV3-02D_RT07_Implementation_Plan.md`)
  - Pre-Execution Audit (Rev 2): `ImaterialC/A@03abad50` (`Mimi/Reviews/2026-12-20_M-GCV3-02D_RT07_Plan_Rev2_PreExecution_Audit.md`)
- **Status:** Core implementation complete (Gate A passed: `py_compile` + `import mimi.cli` + zero `_legacy` substring). **Tests, Ruff lint, `README.md` update, and real-data Gate B smoke are NOT executed (pending Testing & Chores).**
- **Locked Invariants Preserved:** Python 3.12 stdlib-only; `$0` external LLM API budget; `SCHEMA_VERSION = "2"` (`schema.sql` & `store.py` untouched); `v2` remains default; `v3-safe-external-1` opt-in only; no placeholder masking engine; no `voice_summary`/speaker projection in v3; `skill_action_regex` default off; `undo` strictly glossary- and profile-independent; `src/mimi/xuat/__init__.py` free of eager `.exporter` imports; untracked `Leave-it-to-Mimi.zip` untouched.

---

## 1. Agreed Plan Evolution: Rev 1 → Rev 2 → Pre-Execution Audit → Implementation

| Stage | Change | Rationale & Disposition |
|---|---|---|
| **Rev 1 → Rev 2** (`4b1fd5b6` → `472cc231`) | **1. All-drifted file `SOURCE_DRIFT` visibility** | Added typed `DriftedEntry` on `OwnershipPlan.drifted_entries` and inspected it independently of `items_by_file` in `build_export_plans()` so even a 100%-drifted file fails closed with `SOURCE_DRIFT` instead of being misclassified as a prunable orphan. **Implemented.** |
| **Rev 1 → Rev 2** | **2. Cross-run pending-manifest guard & zero dangling `IN_PROGRESS` manifests** | Added `archive_dir: Path \| None = None` to `undo_run` and `sync_manual_edits`, enforced `scan_pending_apply_manifests` before mutations, kept `CORRUPT` manifests fail-closed and visible in `undo --list`, and moved retirement planning strictly in-memory before creating `run_dir` or `manifest.json`. Wired `archive_dir=cfg.archive_dir` and mutual-exclusion flag checks on `undo`. **Implemented.** |
| **Rev 1 → Rev 2** | **3. Simulator `.zip` tracking order & staged warnings** | Detected non-hidden `.zip` files **before** `should_skip_text_file(rel)` in `simulate_xuat_load()`, and emitted `warnings` + `staged_removals_applied` in `effective-map --staged` JSON output. **Implemented.** |
| **Rev 1 → Rev 2** | **4. `WarningAck` parity & `v3 run` digest refresh** | Extracted shared `materialize_warning_ack_from_validation(...)` in `warning_review.py` reused by `approve_translations()` and `sync_manual_edits()`. Scoped `v3 run` pre-`WorkspaceStore` RO check to profile-only (`expected_glossary_sha256=None, require_snapshot=False`), keeping exact digest lock on all 6 newly unlocked snapshot-bound commands (`index-tl`, `seed`, `sync-edits`, `export`, `effective-map`, `finish`). **Implemented.** |
| **Rev 1 → Rev 2** | **5. Prompt filename & Gate B test note** | Corrected `AUTONOMOUS_AGENT_PROMPT.txt` → `prompts/AUTONOMOUS_AGENT_PROMPT.md` in `env_builder.py` and noted both tests in `tests/test_glossary_profile_and_readonly.py` to update in Gate B. **Implemented (`env_builder.py`); tests queued in Remaining Chores.** |
| **Rev 2 → Audit → Impl** (`03abad50`) | **6. `sync_manual_edits` deadlock, reserved-name fan-out, guard ordering, empty RHS** | (a) Changed `V3_MANUAL_REVIEW_NAME_BLOCK` check to `tl_status != "APPROVED"` so owners can edit already-approved manual-review names in managed files without deadlocking. (b) Skipped promoting untouched keys whose existing translated siblings match disk, and never promoted untouched `UNTRANSLATED` reserved deterministic name rows whose `candidate_en == cleaned_val`. (c) Moved `ack_warnings`, `scan_pending_apply_manifests`, and `v3` snapshot checks **before** `if not managed_rows: return ...`. (d) Blocked cleared empty RHS (`EMPTY_TRANSLATION`). **Implemented.** |
| **Rev 2 → Audit → Impl** | **7. Narrower `protected_human_conflict`** | Protected `tl_status == "APPROVED"` anywhere in `full_grp`, plus `tl_origin == "human"` only for `REVIEWED` (or `DRAFT` when not `--min-status APPROVED`), preventing `FLAGGED`/`STALE` human rows from blocking clean sibling exports. **Implemented.** |
| **Rev 2 → Audit → Impl** | **8. `seeder.py` API fix & memoization** | Checked `evaluate_v3_avoid_rules(...).error_findings` (Rev 2 mistakenly wrote `.errors`), instantiated `GlossaryV3Matcher(glossary)` **once** outside the loop, and memoized `match_occurrence` by `(decoded_jp, occ_ctx)`. **Implemented.** |
| **Rev 2 → Audit → Impl** | **9. Zero-mutation `--apply` hygiene (resolved ambiguity)** | Rev 2 left an "or" between writing an empty `COMMITTED` manifest/DB row vs creating nothing. Implemented **create nothing** (no `run_dir`, no `manifest.json`, no `archive_runs` row) when `not plans and not orphans and not has_retirement_mutations`. **Implemented.** |
| **Rev 2 → Audit → Impl** | **10. Atomic manifests, recovery idempotency, single retirement backup** | Hardened `_atomic_write_bytes` with `tmp.unlink(missing_ok=True)` and added `_atomic_write_json` for all `manifest.json` / `stage_manifest.json` writes (while keeping direct `os.replace` in `exporter.py` managed writes for fault-injection hooks). Made `recover_interrupted_apply` idempotent when `archive_runs.status == 'UNDONE'` already exists. Stored emptied files only in `empty_files/` (not duplicated in `originals/`). **Implemented.** |
| **Rev 2 → Audit → Impl** | **11. Simulator `still_shadowed_conflicting` & `stage_manifest.json` typing** | Compared only the last (effective) managed writer in `overwritten_collapsed[sha]` against `after_val` so `still_shadowed_conflicting <= still_shadowed_by_unmanaged`. Validated exact field types (`dict`, `removed_managed_files: list[str]`, `filtered: bool`) on `stage_manifest.json`. **Implemented.** |
| **Rev 2 → Audit → Impl** | **12. Shared `summarize_v3_key_name_constraints` + actionable `ExportConflict` + `CORRUPT` guidance** | Centralized reserved-name and manual-review aggregation into `summarize_v3_key_name_constraints(...)` in `glossary_v3_candidates.py` (reused by `ownership.py`, `seeder.py`, `indexer.py`). Added `ExportConflict.resolution_hint` and eliminated `"-> 1 variants"` wording. Added actionable `run_dir` inspection wording on `CORRUPT` / backup-only manifests. **Implemented.** |
| **Rev 2 → Audit → Impl** | **13. Drop optional `__init__.py` re-export churn** | Left `src/mimi/extract/__init__.py` and `src/mimi/workpack/__init__.py` untouched (no internal callers require top-level re-exports; avoids circular-import coupling). **Implemented (skipped intentionally).** |
| **Scope Boundary** | **14. Source-project docs (`README.md`) & tests** | Kept `README.md` untouched and did not author/run tests or Ruff per Global Coding & Quota Efficiency Rules (runtime prompt emitter `env_builder.py` was updated). **Queued in Remaining Chores.** |

---

## 2. Changes (13 Files, +1,974 / -352)

| File | Key Changes |
|---|---|
| `src/mimi/extract/glossary_v3_candidates.py` | Added `V3NameEntryMeta`, `V3KeyNameConstraints`, `parse_v3_name_entry_meta` (strict `last_snapshot_id` & JSON validation), and shared `summarize_v3_key_name_constraints`. |
| `src/mimi/extract/glossary_sync.py` | Updated `require_v2_runtime_profile()` docstring and error message to reflect v2-only helpers (RT-07 hold retired). |
| `src/mimi/workpack/warning_review.py` | Added shared `materialize_warning_ack_from_validation(...)`. |
| `src/mimi/workpack/validator.py` | Refactored `approve_translations()` to reuse `materialize_warning_ack_from_validation(...)`. |
| `src/mimi/workpack/env_builder.py` | Updated `v3` `AGENTS.md`, `PARALLEL_WEB_AI_GUIDE.md`, and `prompts/AUTONOMOUS_AGENT_PROMPT.md` to reflect full 17-command support while keeping owner-only restrictions on `--ack-warnings` and `export --apply`. |
| `src/mimi/xuat/ownership.py` | Added `DriftedEntry`, `OwnershipPlan.drifted_entries`, `ExportConflict.resolution_hint`, `snapshot_info` parameter, `last_snapshot_id` / `tl_source_sha256` checks (incl. `known_literal_shas`), full active key grouping before filtering, narrowed `protected_human_conflict`, and `v3_reserved_name_conflict` / `v3_manual_review_name_conflict` checks via `summarize_v3_key_name_constraints`. |
| `src/mimi/xuat/seeder.py` | Added optional `glossary: GlossarySnapshot \| None = None` to `seed_from_corpus`, 3 diagnostic counters (`skipped_v3_name_conflict`, `skipped_v3_manual_review`, `skipped_v3_avoid_error`), full-group v3 naming checks, single memoized `GlossaryV3Matcher`, and Gate 5 `evaluate_v3_avoid_rules(...).error_findings` guard. |
| `src/mimi/xuat/indexer.py` | Widened `sync_manual_edits` (`glossary: GlossaryBundle \| GlossarySnapshot \| None`, `ack_warnings`, `ack_reason`, `archive_dir`); moved all guards before `if not managed_rows`; lazy import of `archiver` (no circular import); blocked `EMPTY_TRANSLATION`, `DUPLICATE_KEY_CONFLICT`, `UNKNOWN_MANAGED_KEY`; enforced `V3_RESERVED_NAME_CONFLICT`, deadlock-free `V3_MANUAL_REVIEW_NAME_BLOCK`, no spurious untouched reserved-name promotion, and shared `WarningAck` parity with `approve`. |
| `src/mimi/xuat/archiver.py` | Added `_atomic_write_json`, `InterruptedApplyError`, `scan_pending_apply_manifests` (Window A, Window B, `CORRUPT` & backup-only dirs with actionable messages), two-phase `plan_duplicate_retirement` / `write_retirement_backups` / `execute_planned_retirement` (no duplicate backup for empty files; zero `IN_PROGRESS` on 0-mutation runs), idempotent 2-hash-verified `recover_interrupted_apply`, and hardened `undo_run` (pending-manifest guard, `archive_dir`, exact `tl_text_dir` binding, strict UTF-8 on post-modified append, `was_managed` rollback). |
| `src/mimi/xuat/exporter.py` | Extracted shared `compute_managed_orphans`; added `ExportResult.removed_managed_paths`; added independent `SOURCE_DRIFT` check over `ownership_plan.drifted_entries`; purged `staging_dir/0_MasterDB/` and atomically wrote `stage_manifest.json` on `--stage`; unified `--apply` write-ahead manifest (pending guard, in-memory retirement pre-plan, zero-mutation short-circuit, `was_managed`, `tl_text_dir`, atomic manifest writes, single SQLite commit before `COMMITTED` flip). |
| `src/mimi/xuat/simulator.py` | Added `overwritten_collapsed`, `skipped_scoped_entries`, `skipped_zip_files` (pre-filter `.zip` detection); extended `diff_effective_maps()` with `removed_keys`, `removed_key_samples`, `winner_moved_from_managed`, accurate `still_shadowed_by_unmanaged` & `still_shadowed_conflicting` (last managed writer), `shadowed_samples`, and `unsupported_coverage`. |
| `src/mimi/runner/pipeline.py` | Added dual-profile `v2` / `v3-safe-external-1` dispatch and `preloaded_v3_snapshot` to `run_full_pipeline` and `run_finish_pipeline` (zero `glossary_terms` writes under `v3`; `run` profile-only check vs `finish` exact digest lock). |
| `src/mimi/cli.py` | Replaced RT-07 hold sets with `_DUAL_PROFILE_SNAPSHOT_COMMANDS` + `extract`/`run`; made `effective-map --staged` DB-write-free for both profiles with typed `stage_manifest.json` validation and warnings; reused `compute_managed_orphans` in live `effective-map`; added `sync-edits --ack-warnings/--ack-reason`, `undo --recover/--dry-run` with mutual-exclusion checks, `pending_interrupted_runs` in `undo --list`, `archive_dir` wiring, and `InterruptedApplyError` → `exit 5`. |

---

## 3. Gate A Verification Results

Executed inside `D:\Leave-it-to-Mimi` (PowerShell/fastsh):
- `PYTHONDONTWRITEBYTECODE=1 py -3.12 -m py_compile <13 modified files>` → **PASS (exit 0)**
- `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src py -3.12 -c "import mimi.cli; print('IMPORT_OK')"` → **PASS (`IMPORT_OK`)**
- Forbidden substring check (`git diff | grep -i '_legacy'`) → **PASS (`NO_LEGACY_SUBSTR`)**
- `git status -sb` → only the 13 listed `src/mimi/...` files modified; `Leave-it-to-Mimi.zip` untouched and unstaged.

### Unverified / Not Run
- Full `pytest` suite (including updating `test_blocked_v3_commands_reject_before_workspace_creation` & `test_direct_run_and_finish_pipeline_guards_cannot_be_bypassed` in `tests/test_glossary_profile_and_readonly.py`).
- New RT-07 synthetic tests (`tests/test_rt07_shared_keys_recovery_and_simulator.py`).
- `ruff check --no-cache src tests`.
- Real-data Gate B smoke on disposable copies of MasterDB (`5cbca361...`) + `PriconneRe-TL`.
- Updating `README.md` for full 17-command `v3-safe-external-1` documentation.

---

## 4. Handoff

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: 13 files under src/mimi/ (glossary_v3_candidates.py, glossary_sync.py, warning_review.py, validator.py, env_builder.py, ownership.py, seeder.py, indexer.py, archiver.py, exporter.py, simulator.py, pipeline.py, cli.py) implementing P1 #10 shared-key safety + v3 naming constraints, P1 #6 unified write-ahead manifest + deterministic 2-hash undo --recover, P1 #9 staged-delete & simulator parity, and all 7 final v3-safe-external-1 CLI unlocks (+1,974 / -352 lines; Gate A py_compile + import mimi.cli PASS).
- Test Focus: (1) P1 #10 shared-key groups before filtering (v3_reserved_name_conflict, v3_manual_review_name_conflict, resolution_hint, all-drifted file SOURCE_DRIFT, narrowed protected_human_conflict, v3 seed_from_corpus avoid error_findings/memoization, sync_manual_edits deadlock-free approved review edit + no untouched reserved promotion + empty RHS/unknown/duplicate key block + pre-managed_rows pending guard + shared WarningAck parity); (2) P1 #6 fault injection on 2nd os.replace / orphan unlink / retirement / Window B SQLite commit, zero-mutation apply creating no run_dir/manifest/DB row, standalone archive_duplicates non-UTF-8 zero-IN_PROGRESS, CORRUPT manifest visibility in undo --list, idempotent undo --recover retry after DB commit, external drift refusal, glossary-independent recovery, undo flag validation, strict UTF-8 post-modified undo, was_managed rollback; (3) P1 #9 observations.py parity (0 .txt on 0 planned, identical orphans_pruned across dry-run/stage/live/staged/apply, removed_keys, still_shadowed_conflicting <= still_shadowed_by_unmanaged, pre-filter .zip tracking, stage_manifest.json type validation & warnings, DB-write-free effective-map --staged); (4) all 7 newly unlocked v3 CLI commands + pre-WorkspaceStore RO guards (run profile-only vs 6 cmds exact digest lock).
- Remaining Chores: Run Gate B real-MasterDB + disposable PriconneRe-TL smoke; update tests/test_glossary_profile_and_readonly.py (both RT-07 hold tests); add tests/test_rt07_shared_keys_recovery_and_simulator.py; update README.md glossary profile section; run ruff check --no-cache src tests and full pytest (with PYTHONDONTWRITEBYTECODE=1, PYTEST_ADDOPTS=-p no:cacheprovider, isolated MIMI_REPORTS_DIR, RUFF_NO_CACHE unset); open PR after Gate B passes while leaving Leave-it-to-Mimi.zip untouched.
```
