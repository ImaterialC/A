# Mimi Agent Comment Voices Verification

## Result
Blocked before source commit. The disposable real-program smoke initialized a temporary workspace from the live MasterDB and v3 glossary, split units 101001 and 139301, dispatched Agent jobs, and invoked worker.py batch successfully. Review of identity verification found a production logic defect before interpreting the payload as passing.

## Reproduction
In src/mimi/ops/manifest.py, _matches_comment ends with owners.get(raw, entry["id"]) == entry["id"]. This accepts any positive raw unit ID absent from the canonical owners map.

Minimal inputs:
- raw context unit_id: 999999
- pack primary_unit_id: 101001
- owners: {101001: "1108"}
- entry id: "1108"
- exclude_unit_ids: []

Calling _matches_comment returns True. Therefore an unknown raw ID can inherit the current character voice. This violates the requirement to omit guidance when identity is uncertain. Smart Agent independently confirmed the reproduction. The minimal correction is to compare owners.get(raw) directly with entry["id"] and add a regression case.

## Checks
- Ruff passed for src/mimi/ops and both scoped test files.
- A prior targeted run with PYTHONUTF8=1 passed 33 tests. A full-suite result from the prior handoff was 363 passed, before this requested verification cycle.
- The current requested regression additions and full-suite rerun were not completed because the source defect requires correction first.
- No source, test, RT-05, or upstream glossary files were changed during this verification cycle.

## Next action
Fix the unknown-ID fallback in _matches_comment, add focused tests for unknown raw IDs alongside the requested identity and protocol coverage, then rerun the disposable smoke and full checks. Do not commit the Leave-it-to-Mimi source until those checks pass.
