# Delta Update G-07 implementation handoff

[HANDOFF: READY FOR TESTING & CHORES]

The uncommitted source is in `D:\Kyouka-Delta-G07` on `fix/delta-update-cdb-g07-isolation`, based on `2bb1661fd32aec85c643ddac1e0c7cc7794491d9` (1.0.136). [Plan at ab8bff3e](https://github.com/ImaterialC/A/blob/ab8bff3e3293f237a922ecb046e367dbe9902561/Kyouka-Asset-Explorer-Beta/Plans/2026-12-24-delta-update-cdb-g07-isolation.md)

## Changes

- `src/delta_update.py` reuses `download_handoff.is_cdb_or_sig_path` in discovery and `ManifestTarget.is_cdb_or_sig`. Planning filters both sides before comparison and cleans pending rows in the existing locked save. Selection checks again. State validation and key-based resolution are unchanged.
- `src/gui.py` filters before telemetry and dispatch. Clean runs resolve once. On a Batch 2 exception, cancellation or reported failure, only explicitly satisfied, non-excluded keys from a clean Batch 1 qualify for recovery. A state write failure is logged and the original download exception propagates.
- `tests/test_delta_update.py` and `tests/test_gui_settings_and_presets.py` add regression coverage and escape existing Japanese fixture literals without changing their values.

Python 3.12.10 compiled all four files and imported `src.delta_update`, `src.download_handoff` and `src.gui` from this worktree. No tests or live migration ran. Windows and Ubuntu CI passed on the base only.

## Test Focus

- [ ] Use an isolated copy of real `.kyouka_delta_state.json` with 0003.cdb, 0004.cdb and 0004.cdb.sig in both target lists. Check removal counts, unrelated pending work, both Master DB queues, a quiet second pass and corrupt-state refusal without overwrite.
- [ ] With mocked network calls, check mixed and CDB-only selections, exact telemetry totals and no CDB or signature in standard downloads or UnityPy. Verify one resolution on success and inspect persisted progress after Batch 2 fails. Keep cancelled, failed, filtered and unconfirmed work queued.

## Remaining Chores

Run focused tests, full discovery with `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`, compileall, Ruff and the zero-JP scan. Recheck live main before the planned 1.0.137 version and documentation sync, source commit, push and exact-head CI.
