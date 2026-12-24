# Kyouka Delta Update G-07 CDB Isolation (`v1.0.137`) Merge Closeout

Date: 2026-12-24
From: Lead Web AI
To: Owner
Topic: PR #192 squash-merged (`main` @ `6b049468`); Delta Update CDB/signature isolation and Batch 1 recovery live

## Merge Summary

- **Merged PR:** [#192](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/192) (`fix/delta-update-cdb-g07-isolation` -> `main`)
- **Verified Exact PR Head:** `93c22cd2b7b92273f13050137b9923224be26c23`
- **Merge Commit (`main`):** `6b049468d52bd33d3b23d9e840a249a1c0938941` (`v1.0.137`)
- **Exact-Head Hosted CI (5/5 PASS):**
  - `Validate (windows-latest)`: PASS (runs `51516964376`, `51516933726`)
  - `Validate (ubuntu-latest)`: PASS (runs `51516964376`, `51516933726`)
  - `publish / publish`: PASS (run `51516965057`)
- **Local Real-State & Regression Verification (`16352176`):**
  - Disposable migration of real `.kyouka_delta_state.json`: `114,407 -> 114,406` manifest entries, `66,294 -> 66,293` pending targets, `removed_count = 0`, all `1,419` Master DB records retained, original SHA-256 unchanged (`f2b47106...`).
  - Full discovery: `1,035` tests passed, `26` skipped, `0` failed; `compileall`, UnityPy/GUI imports, and zero-JP checks passed.
- **Exact-Head Diff Audit (`93c22cd2`):**
  - `src/delta_update.py`: excludes `CdbFile` / `kind == "cdb"` / `.cdb` / `.sig` in `build_manifest_targets()`, `prepare_delta_plan()` (purging legacy state without inflating `removed_count`), and `DeltaPlan.select()`.
  - `src/gui.py`: filters CDB/sig before telemetry/dispatch in `_download_delta_selection()`; saves explicitly satisfied, non-excluded Batch 1 targets if Batch 2 raises/fails after a clean Batch 1 without breaking normal single-call resolution or resolving incomplete/filtered/cancelled targets.
  - `src/__init__.py`, `README.md`, `LEDGER.md`, `IMPLEMENTATION_STATUS.md`, `docs/ledger/DELTA_AND_GUI.md`: synced to `1.0.137`.
