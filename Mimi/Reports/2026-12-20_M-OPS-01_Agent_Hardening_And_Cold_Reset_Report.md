# M-OPS-01 Agent Hardening & Full Cold Reset Execution Report

- **Date:** 2026-12-20
- **Source repo:** `D:\Leave-it-to-Mimi` (baseline `main` @ `69dbbcf`, local uncommitted diff: 11 files, `+492 / -76`)
- **Plan executed:** `Mimi/Plans/2026-12-20_M-OPS-01_Agent_Worker_Failure_Diagnosis_And_Hardening_Plan.md` (Rev 3, owner override: delete ALL folders in `D:\Mimi\jobs\`)

## Changes

- `src/mimi/ops/protocol.py`: Added `AGENT_RULES`, dual-color NGUI gradient regex, `JP_CHAR`, `detect_dummy_translation()`, `detect_batch_collapse()`, adaptive newline checks, multi-item error diagnostics (up to 5 with `entry_id`), lean `next`/`next-pack` stdout projection, O(1) `.worker.counts.json` cache via `os.scandir()` fingerprint, and `--file <path>` on `save`/`save-pack` with protected-path guard.
- `src/mimi/ops/manifest.py`, `src/mimi/ops/agent_job.py`, `src/mimi/ops/wizard.py`: Wired `AGENT_RULES` for agent mode, tightened `prompt()` (~20% leaner, banned scripts/loops/dummy text, documented `--file` and stderr `entry_id` repair), changed `_choose_agent()` default Enter to `DEFAULT_LIMITS["agent"]` (`2`), and added a warning confirmation when `len(packs) > 20`.
- `src/mimi/extract/text_utils.py`, `src/mimi/workpack/validator.py`, `src/mimi/workpack/importer.py`: Synced dual-color `NGUI_TAG_RE`, enforced `SUSPECT_DUMMY_TRANSLATION` (Gate 4 `ERROR`), and enforced pack-level `SUSPECT_DUPLICATE_COLLAPSE` (Gate 4 `ERROR`) over representative entries.
- `tests/conftest.py`, `tests/test_m_ops_01_dispatch_collect.py`, `tests/test_workpack_rt05_snapshot_binding_and_antidrift.py`, `docs/USAGE_GUIDE.md`: Isolated tests from `local_config.json` and `MIMI_AGENT_JOBS_DIR`, updated interactive default & RT-05 fixture tests, added `test_worker_hardening_lean_cache_antisabotage_and_ngui_gradient`, and refreshed Agent workflow docs.

## Test Focus & Results

- `py -3.12 -m ruff check --no-cache src tests`: PASS (`All checks passed!`)
- `py -3.12 -m pytest -q -ra`: PASS (`291 passed in 39.60s`, 0 failed, 0 skipped)
- `D:\Mimi\jobs\` leakage check: PASS (0 new folders created during full pytest run)
- Disposable real-data smoke test (Caravan `p01` + simulated 46-column M-SKILL-01 Slice 0 DB):
  - 46-col schema compatibility OK (`40` action/depend cols, `23` unit_skill cols, `7` action_value cols).
  - Lean projection verified: `56,886 B -> 53,211 B` on Caravan `p01` (79 entries).
  - Dual-color gradient tag verified: `['[FF7C4E,D62146]', '[-]']`.
  - Anti-sabotage rejection via `save-pack --file` exited `5` with `entry_id` diagnostics and left `results/` empty.

## Hygiene & Cold Reset Completed

1. Closed `20261220T103639Z_4442834367d8` without `collect` (`status=CLOSED`). Verified `data/mimi.db` had `0` `ops_receipts`, `0` `worker_agent`, `0` `human`, `0` `approved` rows prior to deletion.
2. Deleted all 11 folders under `D:\Mimi\jobs\` (`20261220T014753Z_e8c4a7182321`, `20261220T014918Z_3a1b8eedb2b5`, 8 leaked pytest folders `074016Z..074022Z`, and `20261220T103639Z_4442834367d8`). `D:\Mimi\jobs\` is now empty.
3. Removed `data/mimi.db`, `data/mimi.db-shm`, `data/mimi.db-wal`, `data/.mimi.db.ops.json`, `workspace/workpacks/`, `workspace/dispatch/`, and `workspace/worker_dashboard.html`. (`data/` retains only `.mimi.db.ops.lock`; `local_config.json` untouched.)

## Remaining Chores / Unverified

- Source changes in `D:\Leave-it-to-Mimi` are uncommitted on `main` (ready for owner review, commit, and PR).
- `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` still needs to be rebuilt with Kyouka `v1.0.124` (M-SKILL-01 Slice 0) before running fresh `mimi extract -> index-tl -> seed -> split` and a live 2-pack Agent pilot.
