# Hardening PR 1 implementation handoff

2026-12-26 · Target 1.0.145 · Plan `c0ff35cd` · Adjudication `20df6759`

Work in `D:\Kyouka-hardening-pr1` on `fix/hardening-pr1-pipeline-retry-persistence`. All 12 edits are uncommitted on fetched `origin/main` at `d3edce99ada37aa03d697eb14b4b87b9a8fe2535` (1.0.144). Original checkout clean. Windows and Ubuntu hosted validation passed on the baseline only.

## Changes and refinements

- **A-03** · `src/failed_task_store.py`, `src/raw_cleanup.py`, `src/dataminer.py`. Queue reads retain only the thread lock. After the initial atomic snapshot, RawCleanup hashes outside both locks. An optional context manager reloads the queue under both locks per candidate, rechecks output and raw stamps, and protects the cancellation commit and unlink. Three-argument callers remain supported.
- **A-05 and A-23 L1** · `src/retry_planner.py`. Pairing includes MD5, manifest name and truth version. Telemetry and execution share a streaming size/MD5 check. The planner now rejects nonpositive CDB sizes before construction, complementing the existing CdbFile check.
- **A-09 and A-03** · `src/config.py`, `src/version_finder.py`, `src/delta_update.py` and the queue store share persistent sidecar locking and unique sibling staging. Windows polls only contention errors. Version publication retains Path.write_text and Path.replace with the descriptor closed. Delta keeps its existing state lock name and additionally locks the export read/merge/write after scanning to prevent lost updates.
- **A-10** · `src/dataminer.py`. Moved allocation and startup callbacks into the existing protected region. Teardown guards partially initialized resources and defers shutdown warnings until after the queue flush.

## Test focus and outcomes

Windows Python 3.12.10, with the worktree tests directory on PYTHONPATH. The five modified files under `tests/` correspond to the module names below.

`py -3.12 -m unittest test_dataminer_planners test_pipelined_dataminer test_version_finder test_delta_update test_config_migration` passed 93 tests in 8.196s with no skips. Coverage includes a concurrent queue write during SHA-256, startup and pool failures, provenance and same-size corruption, spawned writers, cache cancellation and export replacement failure. Two existing Japanese fixture literals now use equivalent Unicode escapes.

`py -3.12 -m py_compile` over the 12 changed paths stopped at a leftover indented unlink in config.py. Removed that line before the passing test run. Standalone compilation remains unverified under the one-check limit.

## Remaining verification for Chores Agent

- [ ] Recheck py_compile, then run the five suites above plus test_dataminer_workers, test_download_reliability and test_startup_probe.
- [ ] Run Ruff, zero-Japanese scan, compileall, import gates, full discovery with `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__` and a real CLI smoke check.
- [ ] Recalculate the patch from live main. Sync src/__init__.py, README.md, LEDGER.md and the DOWNLOAD_PIPELINE and DELTA_AND_GUI ledgers.
- [ ] Commit and push the source branch, publish verification evidence to A and hand off for PR review and exact-head Windows/Ubuntu CI.
