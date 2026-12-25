# Mimi PR 8A — Circular Import Fix Handoff

**Date:** 2026-12-26  
**Branch:** `fix/audit-p8a-global-glossary-skills`  
**Previous Commit (blocked):** `afc7b9c63283b8e220e00ad1603dbaaecdeec587`  
**New Commit:** `d4f78a3088745d269c9d4c00610c9266a3a1a1b2`  
**Prior Verification Report:** [2026-12-26_MIMI_PR8A_Audit_Hardening_Verification.md](https://github.com/ImaterialC/A/blob/d2229eb/Mimi/Reports/2026-12-26_MIMI_PR8A_Audit_Hardening_Verification.md)

## Root Cause

`src/mimi/glossary/units.py:17` imported `SQLITE_HEADER` and `detect_sidecars` from `mimi.extract.readonly` at module import time. Because `mimi.extract.__init__` eagerly imports `mimi.extract.extractor` (which imports `mimi.glossary.staged` -> `mimi.glossary.units`), importing `mimi.cli` -> `mimi.config` -> `mimi.glossary` failed with `ImportError: cannot import name 'ResolvedUnitsSnapshot' from partially initialized module 'mimi.glossary.units'`.

## Fix Applied

- Removed the `mimi.extract.readonly` import from `src/mimi/glossary/units.py`, restoring `mimi.glossary` as a leaf domain package with zero imports from `mimi.extract` (or any other `mimi.*` package).
- Added stdlib-only `_SQLITE_HEADER` (`b"SQLite format 3\x00"`) and `_detect_sidecars(db_path: Path)` (checking `-wal`, `-shm`, `-journal` via `exists() or is_symlink()`) locally inside `src/mimi/glossary/units.py`, keeping `_validate_readonly_db()` and the WAL/immutable DB-open guard intact.
- Preserved all PR 8A fixes, `config/default_config.json`, `src/mimi/xuat/patterns.py`, and all live files.

## Verification Performed

- `py -3.12 -m py_compile src/mimi/glossary/units.py` — passed.
- `PYTHONUTF8=1 PYTHONPATH=src py -3.12 -c "import mimi.cli, mimi.glossary.units, mimi.extract.extractor"` — passed.
- Reverse-order smoke `PYTHONUTF8=1 PYTHONPATH=src py -3.12 -c "import mimi.extract.extractor, mimi.glossary.units, mimi.cli"` — passed.
- `git diff --exit-code main HEAD -- config/default_config.json src/mimi/xuat/patterns.py` — clean (exit 0).

## Latent Cycle Observation (`mimi.glossary` / `mimi.extract`)

- **Current graph:** No remaining `mimi.*` imports exist in `src/mimi/glossary/*`.
- **Latent risk:** Both `mimi/glossary/__init__.py` and `mimi/extract/__init__.py` are eager re-export barrels. Importing any submodule under `mimi.extract` (even a leaf like `mimi.extract.readonly`) executes `mimi.extract.__init__` -> `mimi.extract.extractor` -> `mimi.db.store`, `mimi.glossary.staged`, `mimi.xuat.*`. Any future import from `mimi.extract.*` inside lower-layer packages (`mimi.glossary`, `mimi.db`, `mimi.xuat`, `mimi.config`) would trigger a similar cycle unless `mimi.extract.__init__` is made lazy or shared SQLite safety helpers are extracted into a dedicated leaf module outside eager barrels.

## [HANDOFF: READY FOR TESTING & CHORES]

- **Changes:** `src/mimi/glossary/units.py` (`_SQLITE_HEADER`, `_detect_sidecars`, `_validate_readonly_db`) in commit `d4f78a3088745d269c9d4c00610c9266a3a1a1b2`.
- **Test Focus:** Re-run full pytest suite, PR 8A focused regression tests (especially `units.py` WAL/sidecar/header validation and cache-hit guard), scoped Ruff, and live-DB metadata / verify-refs smoke.
- **Remaining Chores:** Full pytest suite, Ruff lint, live-DB smoke checks, and final branch diff/merge checks (all currently UNVERIFIED beyond `py_compile` and import smoke).
