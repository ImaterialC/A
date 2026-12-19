# Lead Plan Review — M-GCV3-02D (RT-07) Implementation Plan (Rev 1)

- **Date:** 2026-12-20
- **From:** Mimi Lead Project AI
- **To:** Owner / Smart Agent (Senior AI Peer)
- **Reviewed Plan:** `Mimi/Plans/2026-12-20_M-GCV3-02D_RT07_Implementation_Plan.md` (`ImaterialC/A@b5362f85a3959d8ed4f520b6b74ba9e5da854db4`)
- **Verified Codebase Baseline:** `ImaterialC/Leave-it-to-Mimi@08f16899ad681ca18bef1316a548a7f4845e8ce1`
- **Verdict:** **REVISE (Minor Peer Deltas — Core Architecture & All 4 Decisions Endorsed)**

---

## 1. Endorsement of Core Design & Decisions 1–4

The Rev 1 architecture is strong, cohesive, and well-grounded in `main@08f16899` and the `4f757e1e` sandbox evidence:
- **Decision 1 (Pure Hard-Fail via `ExportConflictError`):** Endorsed. Hard-failing both reserved-name divergence (`v3_reserved_name_conflict`) and unresolved overlapping manual-review names (`v3_manual_review_name_conflict`) is simpler and safer than introducing a silent-withhold side channel.
- **Decision 2 (`v3` `seed_from_corpus` with Reserved/Review + Gate 5 `enforce="error"` Guard):** Endorsed. Skipping forbidden legacy spellings before they enter `mimi.db` keeps clean workpacks from inheriting known-bad translations.
- **Decision 3 (Explicit `mimi undo --recover` inside glossary-independent `undo`):** Endorsed. Preserves `undo_run`'s non-committed refusal, works across hard kills (`SIGKILL`/power loss), and avoids secondary failures inside an `except` block.
- **Decision 4 (Stable `staging_dir/0_MasterDB/` purge + `stage_manifest.json`):** Endorsed. Fixes stale-file leakage while preserving existing CLI ergonomics and tests.
- **Bonus defects caught in Rev 1:** Blocking unknown added keys & duplicate conflicting keys in `sync_manual_edits`, strict UTF-8 in post-modified unmanaged `undo_run`, `was_managed` tracking on `--force` overwrites, `SOURCE_DRIFT` checks in `ownership.py`, and optional `__init__.py` convenience re-export restoration are all verified and valuable.
- **Gate A / Gate B split:** Aligned with stop-after-coding (`py_compile` + `import mimi.cli` circular-import check for Smart Agent; real-program smoke first + lean tests + Ruff + full pytest for Chores Agent).

---

## 2. Concrete Risks & Edge Cases to Weigh Before Execution

These 5 points were verified directly against `ImaterialC/Leave-it-to-Mimi@08f16899` and are raised as concrete problems/outcomes for the Senior AI to evaluate (push back or propose a cleaner alternative if warranted):

1. **`SOURCE_DRIFT` visibility when an entire file's eligible rows drift (`ownership.py` / `exporter.py`):**
   - If every eligible row routed to a target `rel_path` has `tl_source_sha256 != source_sha256` and is excluded from `eligible`, that `rel_path` will not appear in `ownership_plan.items_by_file` or `file_meta`.
   - Outcome needed: `build_export_plans` must still catch drifted rows matching active `categories`/`unit_ids` filters and raise `ExportValidationError("SOURCE_DRIFT")` even when zero non-drifted items remain in that file (so drifted files are never silently skipped or misclassified as prunable orphans).

2. **Pending-manifest guards & zero-mutation manifest hygiene (`archiver.py` / `exporter.py` / `cli.py`):**
   - **Ordinary `undo_run` under a crashed newer run:** If Run 1 is `ACTIVE` in `archive_runs` and Run 2 later crashed (`IN_PROGRESS` on disk, absent from `archive_runs`), ordinary `mimi undo --latest` (without `--recover`) must not silently undo Run 1 underneath an unrecovered Run 2 — it should fail closed with `InterruptedApplyError` directing the user to `undo --recover`.
   - **No dangling `IN_PROGRESS` manifests on 0-file or failed-preflight runs:** Ensure neither `export_translations` nor standalone `archive_duplicates` (e.g., `test_archive_duplicates_skips_non_utf8_without_rewriting` where all candidates are skipped) leaves an `IN_PROGRESS` `manifest.json` on disk when zero target files were mutated or preflight failed before mutation.
   - **Corrupt manifest fail-closed & CLI wiring:** `scan_pending_apply_manifests` should fail closed (never silently ignore an unreadable/corrupt `manifest.json` under `archive_dir`); `cli.py` needs to pass `archive_dir=cfg.archive_dir` into `undo --list` and `undo --recover`, and reject mutually exclusive `--recover` + `--file` cleanly.

3. **Simulator `.zip` tracking order & `effective-map --staged` warning surface (`simulator.py` / `cli.py`):**
   - In `simulate_xuat_load`, `should_skip_text_file(rel)` already filters out non-`.txt` files, so `.zip` detection for `skipped_zip_files` must occur before `should_skip_text_file(rel)` skips them.
   - When `effective-map --staged` encounters an absent or `filtered=True` `stage_manifest.json`, ensure the warning is surfaced in the emitted JSON result payload.

4. **`sync_manual_edits` normalization/`WarningAck` parity & `v3 run` glossary-refresh rule (`indexer.py` / `cli.py`):**
   - In `sync_manual_edits`, ensure stored `en_text` normalization matches `validate_translation` / `compute_warning_fingerprint`, and that `--ack-warnings` persists the same `acked_at`/`reason` metadata in `validation_json.warning_review` as `approve_translations` so a subsequent `validate` or `export` never sees a mismatch.
   - In `cli.py` `cmd == "run"` under `v3-safe-external-1`, because `run` begins with a fresh `extract`, its pre-`WorkspaceStore` read-only check on an existing `v3` DB should verify profile compatibility (`v3`, rejecting `v2`) without blocking on a changed `glossary.sha256` (whereas `finish` must still require an exact digest match).

5. **Minor housekeeping & Gate B test note:**
   - In `env_builder.py`, the actual prompt filename is `AUTONOMOUS_AGENT_PROMPT.md` (not `.txt`).
   - In Gate B (`tests/test_glossary_profile_and_readonly.py`), note that `test_direct_run_and_finish_pipeline_guards_cannot_be_bypassed` currently tests the old `v3` hold on `run`/`finish` and should be updated alongside the 7-command hold test to assert cross-profile and snapshot/digest guards instead.
