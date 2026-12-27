# M-08A verification report — 2026-12-27

## Verdict

**BLOCKED — local Ruff gate is not green.** The M-08A source branch was not committed, pushed, opened as a PR, or merged. Version and owning-document sync were not started because the approved sequence requires all earlier local gates to pass.

## Pinned source state

- Worktree: `D:\Kyouka-m08`
- Branch: `feat/m-08a-atlas-utility-backend`
- Baseline and live `origin/main`: `939f8ca4fc2b9506e47e7f099f1562b11b55aa23` (`1.0.148`)
- Smart Agent files remain uncommitted: `src/atlas_utility.py`, `src/cli.py`, `priconne_asset_extractor.py`.
- Added regression suites: `tests/test_atlas_utility.py`, `tests/test_atlas_cli.py`.
- Forbidden files remain unchanged; `src/ui` has no diff. The primary `D:\Kyouka-Asset-Explorer-Beta` checkout was not touched.

## Verification completed

- Focused command: `py -3.12 -m unittest -v tests.test_atlas_utility tests.test_atlas_cli tests.test_cli_bundle_json tests.test_cli_update_master_db tests.test_cli_exit_codes tests.test_monobehaviour_extractors tests.test_sqlite_uri` — **75 tests passed, 0 failures/errors**.
- Disposable `AtlasCommon` smoke: sliced 628 sprites; edited only `common_broadcast_banner.png` (103 × 107); compare reported 1 modified, 627 missing; rebuild reported `pages=1, replaced=1, supplied_unchanged=0, omitted=627`; decoded pixels outside the edited footprint were identical; restored 128 × 128 replacement rejected.
- Original reference hashes unchanged: `AtlasCommon.json` `5d8a0c9b09f2275d36ec03317ae853555b3b5e69ea482d52b3584e040e861272`; `AtlasCommon.png` `c63adfefcba47ec52334e45591ebffaa65f8e5308efb7b74e7edf5234b0d197e`.
- G-09 check: 26 `src/ui/*.py` files AST parsed, 0 violations; 0 UI diff files.
- Zero-JP scan: 105 added lines scanned, 0 raw Japanese character hits.
- Ruff: exact baseline had 13 findings across the existing touched files; current five-file check reports 20, including 7 added findings. Added findings are 6 in `src/atlas_utility.py` (`UP035`, two `TRY004`, three `C408`) and 1 in `src/cli.py` (`BLE001`). `F401`, `F821`, and `F841` are all 0. Remaining baseline Ruff findings were not changed.

## Not run

The final-tree `quality.yml` gates and full discovery were not run because the preceding Ruff gate failed. Version/doc sync, source branch commit/push, PR creation, hosted Windows/Ubuntu/publish checks, and squash merge were not attempted. No source or version claims are made beyond the evidence above.
