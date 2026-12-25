# Mimi PR 8A — Cache Deserialization Hardening Fix Handoff

**Date:** 2026-12-26  
**Branch:** `fix/audit-p8a-global-glossary-skills`  
**Previous Commit (blocked):** `d4f78a3088745d269c9d4c00610c9266a3a1a1b2`  
**New Commit:** `5549dbb9d93c22e41c3f3f030a774ad6374384d6`  
**Verification Report Addressed:** [2026-12-26_MIMI_PR8A_Audit_Hardening_Verification.md](https://github.com/ImaterialC/A/blob/268c41d/Mimi/Reports/2026-12-26_MIMI_PR8A_Audit_Hardening_Verification.md)

## Root Cause

In `src/mimi/glossary/units.py`, `ResolvedUnitsSnapshot.from_cache_dict()` called `.items()` on nested values of `comment_members` (and assumed valid container types across other top-level/nested fields) without validating their types first. When a tampered cache JSON placed a non-mapping value inside `comment_members` (e.g. `{"tampered": 123}`), Python raised `AttributeError: 'int' object has no attribute 'items'`, which escaped the `(KeyError, TypeError, ValueError)` handler in `load_or_build_resolved_snapshot()`.

## Fix Applied

- Hardened `ResolvedUnitsSnapshot.from_cache_dict()` in `src/mimi/glossary/units.py` to validate all container and nested element types up front (`Mapping` / `list` / `str` / non-`bool` `int` checks for `units`, `comment_sources`, `comment_members`, `unknown_suffixes`, `unresolved_sources`, `unresolved_dialogue`, `unresolved_targets`, and `missing_guidance`), raising `TypeError` on any malformed shape.
- Updated both the cache-hit loader and the prior-snapshot diff reader in `load_or_build_resolved_snapshot()` to catch `(AttributeError, KeyError, TypeError, ValueError)` (plus `GlossaryV4Error` on prior snapshots) around both deserialization and `_compute_snapshot_sha256()`.
- Committed only `src/mimi/glossary/units.py`; all uncommitted Chores Agent files (`tests/test_pr8a_audit_hardening.py`, `tests/test_pr6b_skill_clauses_v2.py`, and lint fixes in `src/mimi/skill/{compiler,metadata,workflow}.py`) were left intact in the working tree.

## Verification Performed

- `py -3.12 -m py_compile src/mimi/glossary/units.py` — passed.
- Full pytest, Ruff, and live-DB smoke checks remain UNVERIFIED (handed back to Chores Agent).

## [HANDOFF: READY FOR TESTING & CHORES]

- **Changes:** `src/mimi/glossary/units.py` (`ResolvedUnitsSnapshot.from_cache_dict`, `load_or_build_resolved_snapshot`) @ `5549dbb9d93c22e41c3f3f030a774ad6374384d6`.
- **Test Focus:** Re-run `tests/test_pr8a_audit_hardening.py::test_glossary_cache_tampering_and_wal` (including malformed nested `comment_members`, `units`, `unknown_suffixes`, `unresolved_targets`, and tampered prior cache files) plus full pytest suite.
- **Remaining Chores:** Full pytest suite, scoped Ruff, live-DB metadata & `skill verify-refs` smoke, and committing/verifying the Chores Agent's test & lint changes.
