# Hardening PR 2 verification report

Target `1.0.146` · [Plan 219eb2e1](../Plans/2026-12-26-hardening-pr2-unity-parser-cysp-cdb-safety.md) · Source PR [#201](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/201)

## Implementation

Implemented the A-01, A-02, A-06, A-07, A-08, A-11, A-12, A-13 and co-located A-23 fixes on `fix/hardening-pr2-unity-parser-cysp-cdb-safety`. Source head `ed9ac0722c02158e6e2e8cbf096e3d28ffa75dd2` was merged as `3100820932960811a950fcf30c9d30c01f6bf813` on 2026-12-26. The merge commit is the current `origin/main` head.

Changed source files: `src/asset_bundle.py`, `src/manifests/manifest.py`, `src/unity_text.py`, `src/unity_text_export.py`, `src/db_updater.py`, `src/cdb_master_adapter.py`, `src/coneshell_v3.py`, `src/cdb_anchor_map.py`, `src/typetree_provider.py`, `src/story_deserializer.py`, `src/cysp2skel.py`, `src/asset_inventory.py`, and `src/monobehaviour_extractors.py`. Regression coverage was added in the nine owning test modules: `test_asset_inventory.py`, `test_cdb_master_adapter.py`, `test_coneshell_v3.py`, `test_cysp2skel.py`, `test_db_updater.py`, `test_monobehaviour_extractors.py`, `test_story_deserializer.py`, `test_typetree_provider.py`, and `test_unity_text_export.py`. Version and subsystem ledger sync covered `src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/UNITY_PIPELINE.md`, and `docs/ledger/MASTER_DB.md`.

Refinements from the plan: SQLite validation compares ctime within each Windows stat view while checking identity, size and mtime across views; the UIAtlas name-collision fixture keeps both files in the bundle directory to retain the collision scenario under CAB isolation. Root cause of the adapter test failures was a disagreement between Windows path and descriptor ctime reporting, not a weakened input check. The final adapter module and all focused tests pass with the corrected identity checks.

## Verification

All commands ran on the merged source content with Python 3.12 unless noted.

- Focused 13-module unittest run, including all nine modified modules plus bundle filter, CDB anchor map, CDB acquisition and manifest integrity: **311 passed, 10 skipped**. Log: `D:\kyouka-pr2-thirteen-final.log`.
- Full discovery via `py -3.12 -m unittest discover -s tests -v`: **1113 passed, 29 skipped**. `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__` was set to make optional sample-data skips deterministic. Log: `D:\kyouka-pr2-full-final.log`.
- `py -3.12 -m compileall -q src tests`: passed. Touched-file `py_compile`, explicit imports of all 13 changed source modules, and zero raw Japanese-character checks passed.
- `git diff --check origin/main...HEAD`: passed before merge.
- Ruff reports 732 findings repository-wide. The 27 changed Python paths have 193 findings versus 196 on the pinned base worktree, so the change introduces no net Ruff increase and reduces findings by three. Ruff remains an existing repository-wide cleanup item. Logs: `D:\kyouka-pr2-ruff-changed-final.log` and `D:\kyouka-pr2-ruff-base-final.log`.
- PR #201 exact-head checks and all four post-merge checks on `3100820932960811a950fcf30c9d30c01f6bf813` passed: publish, Ubuntu validation, Windows validation, and Google Drive sync.

## Remaining Verification

- [x] Confirm every post-merge check on `3100820932960811a950fcf30c9d30c01f6bf813` completed successfully: Windows and Ubuntu validation, publish, and Google Drive sync.
- [x] Run the 13 focused modules, including adapter contract, UIAtlas and exact-limit regressions.
- [x] Run full unittest discovery, compileall, touched-file syntax and zero-Japanese checks.
- [x] Sync version `1.0.146`, commit and push the source branch; PR #201 is merged.
- [x] Publish this verification report to the A repository.
