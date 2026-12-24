# Mimi PR 2 gameplay domains — verification handoff

**2026-12-24 · Chores verification complete.** Verified local source branch `feat/kyouka-v3-gameplay-p2`, based on `7644b255e717c5548ea7028a8eac7fe3b22bc995`. Source changes and verification test remain local on that branch; this report is published separately in `ImaterialC/A`.

## Regression coverage and checks

- **PASS** · Added `tests/test_pr2_gameplay_domains.py` with 9 regression tests for phase scope and optional schema additions, field context parity, ordered composite keys, Global filtering and aliases, ownership routing and collisions, popup protections, and unique section headers.
- **PASS** · `py -3.12 -m pytest -q --tb=short --ignore=tests/archive` — 115 passed in 8.28s. Run with Python UTF-8, bytecode and pytest cache writes disabled.
- **PASS** · `py -3.12 -m ruff check --no-cache src/mimi/config.py src/mimi/extract/global_masterdb.py src/mimi/glossary/contexts.py src/mimi/workpack/validator.py src/mimi/xuat/ownership.py tests/test_pr2_gameplay_domains.py` — all checks passed.
- **PASS** · `git diff --check` — no whitespace errors. Git reported only its standard LF-to-CRLF working-copy notices for three files.
- **PASS** · Earlier implementation gate: Python 3.12 compile of the five changed implementation modules and read-only schema/source inspection. Schema JSON valid; 112 additions all optional; 275/275 explicit contexts mapped; all 189 declared tables and their PK/field columns found in the live 380-table source, with no PK order mismatch.

## Disposable live workflow

All writes were confined to a disposable temporary workspace. The derived DB, provenance file, EN and JP Global DBs were copied for the workflow; glossary input was read directly. Live inputs, deployed `data/mimi.db`, and `C:\[Gacha]\PriconneRe-TL` were not modified.

- **PASS · Extract** — adapter 3, truth version 10071910; 186 tables processed, 165,219 entries extracted, zero optional tables preserved, zero warnings. The 1507 quarantined non-JP rows remained quarantined. Derived DB SHA-256: `de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d`.
- **PASS · Materialize** — 1111 canonical unit names and 5879 shadow names materialized; 13 manual-review names deferred.
- **PASS · Global import** — 30,725 PK candidates; 27,804 direct imports and 23,956 propagated sibling rows. Exclusions: 216 drift skips, 127 quality exclusions, 91 shared conflicts and 6 technical errors. These counters are recorded as importer outcomes; the workflow completed.
- **PASS · Staged export** — 396 files planned, 15,732 entries exported, zero codec skips, and zero identical or conflicting duplicate-file/entry conflicts. Header uniqueness assertions remained active. Standard notices: three `chara_story_episode` literal fallbacks and 11,041 `skill_action_regex` rows skipped because the field is disabled at the configured minimum status.

The first staged-export attempt correctly returned `DATABASE_SAFETY_ERROR` because its stage directory was inside the protected derived-DB directory. The retry placed a disposable DB copy beside that directory and staged output separately; it passed. No input or live database was changed.

## Scope findings

The implementation’s exact Phase 2 scope remains: 2A, 37 tables / 54 fields; 2B, 12 / 16; 2C, 63 / 90; total 112 tables / 160 fields, all optional. The implementation handoff documents the deliberate exclusions and deferrals, including Phase 3/4, 28 drama tables, eight permanent exclusions, five quarantined tables, `music_list.kana`, `bsm_mission`, and `arcade_list`. It also records the inspected `unit_profile_display_override` choice and sole added Global alias `actual_unit_background.unit_name_jp` → `unit_name` (excluded from import).

## Remaining verification

- [ ] Review detailed per-catalog staged export routing and representative content for Units, Locations, guilds, Profiles, shared skills, GuildHouse, voice credits and Z_Shared.
- [ ] Review all six Global importer technical-error records and 91 shared conflict rows for disposition.
- [ ] Run whole-repository Ruff if required by the PR; this handoff records the scoped changed-file Ruff gate only.
- [ ] Commit the source branch and obtain PR/CI review. This chores task did not publish source changes or open a PR.
