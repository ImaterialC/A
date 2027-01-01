# v1.1.7 marathon verification

**Verdict — PASS for local gates; source candidate pushed.** The exact final candidate is `9ba32db6cf5d5e036a57813e034c3daaa6bf721d` on `fix/v1-1-7-audit-remediation-marathon`. No PR was opened or merged; hosted CI and PR review remain with the Lead Web AI.

## Source state

- Worktree: `D:\Kyouka-audit-marathon`; branch: `fix/v1-1-7-audit-remediation-marathon`.
- `origin/main` was fetched and remained `703ec9b448d7c24353cbd3ee85d3b6e1cf4a8efd` (1.1.6) before the candidate commit.
- Candidate commit `9ba32db6cf5d5e036a57813e034c3daaa6bf721d` was pushed to `origin/fix/v1-1-7-audit-remediation-marathon`.
- The separate `D:\Kyouka-Asset-Explorer` worktree was not touched.

## Restored and added test modules

Restored from `399f91a9a124543bb528dc2e0d2d1fba88ea8479` in Pass 1:

- `tests/test_atlas_utility.py`
- `tests/test_config_migration.py`
- `tests/test_delta_update.py`
- `tests/test_preset_store.py`
- `tests/test_process_control.py`

Restored from that historical revision in Pass 2:

- `tests/test_download_reliability.py`
- `tests/test_dataminer_planners.py`
- `tests/test_download_handoff.py`
- `tests/test_local_bundle_reuse.py`
- `tests/test_db_updater.py`
- `tests/test_cdb_master_adapter.py`
- `tests/test_cdb_full_extract.py`
- `tests/test_asset_inventory.py`
- `tests/test_unity_text_export.py`
- `tests/test_db_browser.py`
- `tests/test_unit_jsonl_export.py`
- `tests/test_metadata_catalog.py`

Pass 1's two new modules:

- `tests/test_marathon_public_api_cli.py`
- `tests/test_marathon_data_contracts.py`

The existing working-tree regression module `tests/test_marathon_regression.py` was also retained and included. Historical fixture expectations were reconciled for the canonical sound path, read-only MDB API, missing-dependency error code, and CDB row ordering. No production-logic failure surfaced.

## Final verification

- `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__ py -3.12 -m tests.run_tier --tier 2 -v` — **528 ran, 12 skipped, 0 failures**. Tier 2 included 20 unregistered test modules.
- `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__ py -3.12 -m unittest discover -s tests -v` — **528 ran, 12 skipped, 0 failures**.
- Transitive G-09 import check — **PASS**; `UnityPy`/`HAS_UNITYPY` check — **PASS**; compileall — **PASS**; GUI import check — **PASS**.
- Ruff selected rules (`PLW1510`, `S110`, `BLE001`, `B031`, `RUF022`, `SIM103`, `SIM102`, `FURB167`, `F401`, `F821`, `F841`) were checked across 86 changed or added Python files. **0 selected diagnostics occur on added lines**; F401/F821/F841 added findings are also zero.
- Diff-only Japanese character scan — **0 hits**. `git diff --check` — **PASS**.
- `IMPLEMENTATION_STATUS.md`, `ROADMAP.md`, and `docs/ledger/QUALITY_AND_REUSE.md` cite 62 distinct `tests/test_*.py` paths; **0 missing**. The quality ledger's explicit inventory lists all 36 active test modules and matches the `tests/` directory.
- Version is synchronized to `1.1.7` in `src/__init__.py`, `README.md`, and `LEDGER.md`; implementation status, roadmap, and quality ledger describe the candidate and tier runner.

No hosted CI result is claimed here. The candidate is pushed and ready for Lead Web AI PR creation and hosted validation.
