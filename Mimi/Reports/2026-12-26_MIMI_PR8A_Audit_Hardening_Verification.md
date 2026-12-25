# Mimi PR 8A Audit Hardening Verification

**Date** 2026-12-26  
**Result** BLOCKED — production cache validation defect. Escalate to Smart Agent.  
**Source** `fix/audit-p8a-global-glossary-skills` at `d4f78a3088745d269c9d4c00610c9266a3a1a1b2`  
**Base** `main` at `a19d4de507f65251ac5547268fae360da0a766d1`  
**Handoff** [PR 8A](https://github.com/ImaterialC/A/blob/5abc41c1aa84c45fc8286b6b19bec8dd441799fb/Mimi/Reports/2026-12-26_MIMI_PR8A_Audit_Hardening_Handoff.md)

## Prechecks and gates

- Feature branch and HEAD matched the resolved handoff. Initial tracked and untracked status was clean. The eight source files differed from base as expected. Default config and XUAT patterns were unchanged. AST inspection found zero `mimi.*` imports in protocol.
- Initial Windows `py -3.12 -m pytest -q --tb=short` with `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`, `PYTEST_ADDOPTS=-p no:cacheprovider` returned 256 passed, 1 failed. The existing test's collision-check mock returned a list where production returns a dict. Corrected the mock to return `{}`.
- Authored `tests/test_pr8a_audit_hardening.py`. Scoped Ruff returned zero findings after import ordering and an unused loop-variable rename in the three touched skill source files.
- Final full pytest returned **286 passed, 1 failed** in 71.56 seconds. Both forced and non-forced .NET recovery cases passed. The failing case is below.
- `git diff --check` passed for tracked changes. Live metadata and `skill verify-refs` smoke remain UNVERIFIED because the stop rule applies.

## Exact failure

`tests/test_pr8a_audit_hardening.py::test_glossary_cache_tampering_and_wal` changes a top-level payload collection while preserving the cache identity hashes. For `comment_members`, the test inserts a non-object member (`"tampered": 123`). The loader should reject the invalid cache and rebuild.

```text
tests/test_pr8a_audit_hardening.py:55
    rebuilt = load_or_build_resolved_snapshot(db, root, **kwargs)
src/mimi/glossary/units.py:546
    candidate = ResolvedUnitsSnapshot.from_cache_dict(cached)
src/mimi/glossary/units.py:230
    str(g): {str(t): int(e) for t, e in m.items()}
E   AttributeError: 'int' object has no attribute 'items'
```

The cache loader catches KeyError, TypeError and ValueError around deserialization, leaving this malformed nested value uncaught. Smart Agent should address malformed cached payload handling, including the prior-snapshot reader, and rerun the gates.

## Protected files

Pre-run and post-failure SHA-256 values matched for all three files.

| File | SHA-256 |
| --- | --- |
| `data/mimi.db` | `591A7FA0B4A899F6DAB0DBB64B7936050AB69219298D0E96A7A9DF744922044F` |
| `data/skill_effects/state.json` | `802EEC81862A6D2320221B96E9C42D7D41E698FD8263B2B4A4A865831151011B` |
| `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` | `DE49CFE1D653523E60823024D3144C3F51925CC0258A42734B86AAD13BE5310D` |

## Publication

No source commit, push or merge was performed. Checkout remains on the feature branch with the focused tests, fixture adjustment and trivial lint fixes uncommitted.
