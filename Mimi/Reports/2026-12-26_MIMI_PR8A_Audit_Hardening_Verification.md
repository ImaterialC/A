# Mimi PR 8A Audit Hardening Verification

**Date** 2026-12-26  
**Result** BLOCKED — production import regression. Escalate to Smart Agent.  
**Source** `fix/audit-p8a-global-glossary-skills` at `afc7b9c63283b8e220e00ad1603dbaaecdeec587`  
**Base** `main` at `a19d4de507f65251ac5547268fae360da0a766d1`  
**Handoff** [PR 8A](https://github.com/ImaterialC/A/blob/5abc41c1aa84c45fc8286b6b19bec8dd441799fb/Mimi/Reports/2026-12-26_MIMI_PR8A_Audit_Hardening_Handoff.md)

## Prechecks

- Checkout and HEAD matched. Initial and final `git status -sb` were clean on the feature branch.
- `git diff --exit-code <base> HEAD -- config/default_config.json src/mimi/xuat/patterns.py` passed.
- AST inspection found 0 `mimi` imports in `src/mimi/ops/protocol.py`.
- Windows .NET executable found at `C:\Program Files\dotnet\dotnet.exe`.

## First gate failed

Ran `py -3.12 -m pytest -q --tb=short` with `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`, and `PYTEST_ADDOPTS=-p no:cacheprovider`. Exit 1, before collection.

```text
ImportError while loading conftest 'D:\Leave-it-to-Mimi\tests\conftest.py'.
src\mimi\cli.py:15: in <module>
    from mimi.audit.auditor import audit_priconnere_tl
src\mimi\audit\auditor.py:13: in <module>
    from mimi.config import ValidationConfig
src\mimi\config.py:12: in <module>
    from mimi.glossary.catalog import GLOSSARY_PROFILE_V4
src\mimi\glossary\__init__.py:3: in <module>
    from .assignment import Assignment, FinishResult, FixNameResult
src\mimi\glossary\assignment.py:20: in <module>
    from .units import ResolvedUnitsSnapshot
src\mimi\glossary\units.py:17: in <module>
    from mimi.extract.readonly import SQLITE_HEADER, detect_sidecars
src\mimi\extract\__init__.py:12: in <module>
    from .extractor import ExtractResult, extract_derived_db
src\mimi\extract\extractor.py:13: in <module>
    from mimi.glossary.staged import ActiveGlossaryV4
src\mimi\glossary\staged.py:26: in <module>
    from .units import ResolvedUnitsSnapshot, load_or_build_resolved_snapshot, resolve
ImportError: cannot import name 'ResolvedUnitsSnapshot' from partially initialized module 'mimi.glossary.units' (most likely due to a circular import) (D:\Leave-it-to-Mimi\src\mimi\glossary\units.py)
```

The new import in `glossary/units.py` loads the eager `extract` package initializer, which imports `extractor`, then `glossary.staged`, which imports the partially initialized `units` module. Smart Agent should resolve the dependency cycle before a new verification pass.

## Protected file hashes

All three SHA-256 values matched before and after the failed gate.

| File | SHA-256 |
| --- | --- |
| `data/mimi.db` | `591A7FA0B4A899F6DAB0DBB64B7936050AB69219298D0E96A7A9DF744922044F` |
| `data/skill_effects/state.json` | `802EEC81862A6D2320221B96E9C42D7D41E698FD8263B2B4A4A865831151011B` |
| `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` | `DE49CFE1D653523E60823024D3144C3F51925CC0258A42734B86AAD13BE5310D` |

## Remaining work

Focused regression tests, scoped Ruff, live-DB metadata and verify-refs smoke, final pytest and diff checks remain UNVERIFIED. No source edits, commits, pushes or merge were made in the source repository. Checkout remains on the feature branch.
