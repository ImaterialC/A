# Misora v1.6.14 — Repair Hub Refresh, Multi-Batch Hybrid Dispatch & Dashboard Parity Report

- **Date:** 2027-01-02
- **Target Repo:** `D:\Misora-Editor` (uncommitted working tree on `main @ 47fd005d`, `__version__ = "1.6.14"`)
- **Plan Reference:** [`2027-01-02_V1614_Repair_Refresh_Batch_Dashboard_Plan.md`](https://github.com/ImaterialC/A/blob/b7e510d/Misora/Plans/2027-01-02_V1614_Repair_Refresh_Batch_Dashboard_Plan.md)

## Fixes Implemented (5/5)

1. **BUG-R1 (`core/repair_session.py`, `core/story_launcher.py`):** `manage_active_jobs_cli(..., return_mutated=True)` returns mutated `(family, sid)` tuples on `COLLECT`/`RECOVER`/`UNDO`/`__undo_dup__`, and `_integrity_hub_cli` calls `session.refresh_sids(audit, mutated)` so counts update immediately after repair.
2. **BUG-R2 (`core/repair_story.py`):** Added `_partition_batches()` auto-splitting `hybrid`/`zip`/`web` dispatches into `b01`, `b02`, ... respecting token/slot/episode limits while preserving flat single-batch layout; updated `_answers()`, `collect()`, and `dashboard_views()`.
3. **BUG-R3 (`core/repair_story.py`, `core/repair_session.py`, `core/story_launcher.py`):** Added `open_repair_dashboard()` and auto-opened `latest_dashboard.html` after Repair Dispatch plus added `"Open Dashboard (HTML)"` in `Manage Repair Jobs`.
4. **BUG-R4 (`core/repair_session.py`, `core/story_launcher.py`):** Added explicit `"Cancelled."` output on declined `[y/N]` prompts.
5. **BUG-R5 (`core/story_launcher.py`):** Main Menu `_show_runs()` now shows `D  Open Dashboard (HTML)` whenever `active_records or repair_summary.active_total`.

## Verification Evidence

- **Gate 1 (Repo-wide Ruff `E9,F821,F822,F823`):** `All checks passed!`
- **Gate 2a (`tests.test_integrity_global_repair_redesign`):** `13/13 OK` (`0.312s`)
- **Gate 2b (Full Tier 2):** `700/700 OK (skipped=7)` (`47.800s`)
- **Gate 3 (Multi-Batch `hybrid` E2E on disposable `%TEMP%` copy of 4 real pre-repair LipSync bundles, `hybrid_batch_tokens=4000`):** `b01` (`3,551 tok / 33 slots`) + `b02` (`3,646 tok / 35 slots`) -> `b01/` + `b01.zip` + `b02/` + `b02.zip` -> Dashboard HTML (`b01` + `b02`) -> `Collect` -> `4/4 HEALTHY, 0 UNTRANSLATED_JP` -> `Undo` byte-exact SHA (`100% PASS`).

## Handoff Summary

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: __init__.py (1.6.14), core/repair_story.py, core/repair_session.py, core/story_launcher.py, tests/test_integrity_global_repair_redesign.py
- Test Focus: Verified full Tier 2 (700/700 OK), redesign suite (13/13 OK), repo-wide Ruff E9/F821..F823 (0 errors), and disposable %TEMP% multi-batch hybrid E2E (auto-split b01+b02 -> Dashboard HTML -> Collect -> 4/4 HEALTHY -> Undo byte-exact).
- Remaining Chores: Sync CHANGELOG.md / PROJECT_STATE.md, regenerate N-4 symbol index (tools/generate_symbol_index.py + --check), and commit/push to main when authorized.
```
