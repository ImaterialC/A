# Mimi Batch 1 verification follow-up · 2026-12-27

## Changes

- Reviewed the [tester report](https://github.com/ImaterialC/A/blob/d3d3b5d59687bdd139a39950c62ac8950e1f71aa/Mimi/Reports/2026-12-27_MIMI_Audit_Batch1_Verification_Report.md). Git credential access enabled workflow dispatch without changing persistent CLI credentials. [Initial CI](https://github.com/ImaterialC/Leave-it-to-Mimi/actions/runs/52042768458) passed on 4a0f090.
- The live glossary pointer actually targeted pytest-382/test_prepare_and_finish_web_ai0. Restored it through stage_and_activate_glossary from the configured PriconneRe-TL directory after checking the source and revision hashes. Active tree 3220dc93feebaabd58db44c24a9eeb8ee1c05899ee8fc6eac67aed1eab16266e. The matching resolved cache exists. Historical cache files deleted by the previous reset were not reconstructed.
- Isolated synthetic_env glossary source and cache in tests/conftest.py and passed the disposable cache explicitly in tests/test_reset.py. Saved the four generated report changes before restoring the tracked versions. No production source changes.

## Test focus

- Clean disposable source copy with both fixture corrections, excluding GlobalMasterData. Python 3.12 pytest -q --tb=short passed 489 tests in 123.68s, no skips. No active pointer appeared under the copy's project data/glossary_v4. Ruff full repository and git diff --check passed.
- Repeated the two failed smoke checks with a real prepare-generated Items pack. Worker batch and step confirmed three entries. Assembled a response from matching bound checkpoints and ran CLI import --require-complete --promote-clean. Three imported, three passed, zero flags, rejects, drift or parse errors. This tested the two commands with manual checkpoint assembly. Live game excluded.

## Local data

- Preserved recovery evidence under D:\Mimi-Batch1-Recovery-1798337592648 outside Git. The copied DB passed SQLite quick_check and foreign_key_check. There are 164,173 translations. The post-incident live hash stayed 678D2A5090AFE72F8660EB6FC64B25C4AE83A0204B852118EE6D4C1BD4CA5581 throughout this follow-up. Derived DB and pinned backup hashes match the handoff.
- Auto-sync recorded a second snapshot and 13 stale Global reversions. Compared with the later pre-rescue backup, all 13 missing translation IDs were global_masterdb REVIEWED. Exported the complete rows to excluded-global-13.json and verified identical records in both backups. No live DB writes or rollback. Neither older backup establishes exact pre-smoke parity. The first comparison queried a missing legacy isolation_ledger table and a separate diagnostic assumed an entries.snapshot_id column. Used translation IDs and full row comparisons instead. The initial archive command failed on option placement and succeeded with corrected arguments.

## Delivery and remaining verification

[Branch CI](https://github.com/ImaterialC/Leave-it-to-Mimi/actions/runs/52043159985), [main CI](https://github.com/ImaterialC/Leave-it-to-Mimi/actions/runs/52043436625) and [mirror](https://github.com/ImaterialC/Leave-it-to-Mimi/actions/runs/52043436859) passed on ccfddd91debe7877a9a817037270581227ea77cb. Fast-forwarded and pushed main. The combined cleanup command was blocked before execution. Verified remote refs and completed cleanup with explicit paths. Removed the integrated local and remote feature branch and this run's disposable suite and smoke files. Mimi status clean. Retained incident evidence locally. Exact pre-incident DB reconstruction remains unavailable.
