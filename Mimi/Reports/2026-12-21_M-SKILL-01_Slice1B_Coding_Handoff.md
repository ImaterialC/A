# [HANDOFF: READY FOR TESTING & CHORES]

## Changes

Local uncommitted work on `feat/m-skill-01-slice1b` from `main@fd42204a1cd050272c248fc359a1a9f073b50d4f`. [Approved plan](https://github.com/ImaterialC/A/blob/7a8c3ee2/Mimi/Plans/2026-12-21_M-SKILL-01_Slice1B_Implementation_Plan.md). Preserve existing untracked ZIP, TO DO LIST.txt and update_docs.py.

Under `src/mimi/skill/`, cli.py registers verify-pilot, pilot.py coordinates the private run and evidence, pilot_specs.py pins contexts and English expectations, compiler.py builds whole-popup rules, metadata.py reviews fields, collisions.py resolves exact owners and shortlists probes, and dotnet.py runs the PowerShell batch. Added the plan's synthetic parametrized test file.

Only syntax was checked. The following returned exit code 0 once.

```powershell
py -3.12 -m py_compile src/mimi/skill/cli.py src/mimi/skill/compiler.py src/mimi/skill/metadata.py src/mimi/skill/pilot_specs.py src/mimi/skill/collisions.py src/mimi/skill/dotnet.py src/mimi/skill/pilot.py tests/test_m_skill_01_slice1b.py
```

## Test Focus

- All runtime results remain unverified. Check the 12 original comparisons and all four Akari cases. Original substitution uses a Python oracle against pinned files. Generated outputs use separate English golden strings. Review wording and timers independently, particularly KururuX additions.
- Inventory correction for 1137013. One M.ATK boost precedes three repeated damage clauses. Expect four independent captures. Some shared owners use visible slots 2 or 3. Confirm 22 owners across 16 units, hidden dependencies, one physical rule and omitted cast.
- Check stale DB and owner pins, fixed 24%, field radius and durations, strict suffix rejection, overlap limits and conflicting owners. Confirm one process, UTF-8 round trip, missing host, malformed output and timeout holds. A failing preferred host holds the run without launching a second process.

## Remaining Chores

Run Ruff and pytest, then Python verify-refs and both verify-pilot commands with and without --unit 113701. Compare global decisions and fingerprints, inspect private evidence and verify protected inputs before and after. No pilot, real .NET, CI, live trace, source commit or push performed. Keep broader work gated on offline results followed by the client trace including 102101 / 1021002.
