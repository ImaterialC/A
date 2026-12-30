# Misora Editor — Tiered Testing (Tier 0–3) & Test Pruning Report

**Date:** 2026-12-30  
**Workspace:** `D:\Misora-Editor` (uncommitted working tree on `v1.6.4`)  
**Plan:** `Misora/Plans/2026-12-30_Tiered_Testing_And_Test_Pruning_Plan.md` (Option A + Choice 1)

## Summary

Replaced Misora's unconditional 50-suite headless CI list and 86 unmaintained Non-CI/Tkinter/fixture test files with a Kyouka-aligned risk-tiered runner (`tests/run_tier.py`) and pruned **100** redundant test files.

- **Before:** 136 `test_*.py` files, 59,962 lines, 1,337 discovered cases (83 live-Tkinter files, 8 proprietary fixture files).
- **After:** 37 `test_*.py` files + `tests/run_tier.py`, ~21.3k lines, **608** discovered cases (**0 Tkinter widget tests**, **0 proprietary fixture tests**):
  - **Tier 0 (`0` unit tests — smoke-only):** `docs/**`, `assets/**`, `misora_config.default.json`, `*.md`, `*.ico/png/jpg/gif/webp/svg/ttf/otf`, `*.bat`, `__init__.py`, `LICENSE`, dotfiles.
  - **Tier 1 (`173` tests, 14 suites — core safety):** `test_architecture_guard`, core data/binary/AST/XUAT/Undo/Replace/Save safety, security hardening, CSIF codec, Unicode search, release contracts, `requirements.txt`.
  - **Tier 2 (`608` tests, 37 suites — Tier 1 + subsystems/CLI/UI mixins):** Story CLI/workflow, Glossary v4, Subtitles, LipSyncOthers, Bundle Integrity/Inspection, offline MTL/ATLAS/MeCab, Ruler/Snapshot/Presets, UI mixins, CI/runner files.
  - **Tier 3 (Manual / Hardware QA):** Windows 125% DPI, ATLAS 32-bit, local MeCab dict, live game client (`docs/project/MANUAL_QA.md`).

## Verification Performed

- Quick syntax, hygiene, smoke, classification, `build_suite`, `--tier 0`, and `test_architecture_guard` check (`python -B -W error::SyntaxWarning`): **Passed**.
  - `PROJECT_STATE.md` (`14,057 <= 15,360` bytes), `AGENTS.md` (`6,086 <= 6,144` bytes).
  - `misora_config.default.json` valid JSON + `import assets; import assets.icon` OK.
  - 39 `.py` files in `tests/` compile cleanly; `Tier0=0`, `Tier1=173` (14 suites), `Tier2=608` (37 suites), `all=608` (0 import errors).
  - `tests.run_tier --tier 0 -v` exited `0`; `tests.test_architecture_guard` ran `4/4 OK` (`0.447s`).
- **Unverified:** Full execution of Tier 1 (`173` tests), Tier 2 (`608` tests), `tools/generate_symbol_index.py --check`, and GitHub Actions Ubuntu/Windows CI runs (left per quota-efficiency hard-stop rule).

## [HANDOFF: READY FOR TESTING & CHORES]

### Changes
- **Added:** `tests/run_tier.py` (`classify_path`, `detect_changed_files`, `resolve_tier`, `build_suite`, `main`), `tests/test_architecture_guard.py` (4 consolidated AST/MRO/index guards replacing `test_mod_01..13`).
- **Modified:** `.github/workflows/ci-headless.yml` (`workflow_dispatch` `test_tier` input, Step B JSON/asset smoke, Step D `python -B -W error::SyntaxWarning -m tests.run_tier -v`), 6 surviving Tier 2 CI-lock tests (`test_mecab_ruby_headless_contract.py`, `test_pa02a_headless_contract.py`, `test_pa03_headless_contract.py`, `test_pa04_headless_contract.py`, `test_pa05a_headless_contract.py`, `test_pa05b_headless_contract.py`), `AGENTS.md`, `PROJECT_STATE.md`, `docs/project/TEST_DEBT.md`.
- **Deleted (100 files):** 13 `test_mod_01..13` files, `test_pa01_layout_contract.py`, `test_pa02b_headless_contract.py`, and 85 Non-CI live-Tkinter/fixture/sprint files (`test_stab_w1_09_jpkey_provenance_xuat_clear.py` promoted into Tier 1).

### Test Focus
- Run `python -B -W error::SyntaxWarning -m tests.run_tier --tier 2 -v` locally to verify all 608 surviving tests pass (including the 6 updated CI-lock assertions and promoted `test_stab_w1_09_jpkey_provenance_xuat_clear`).
- Verify `python -B -W error::SyntaxWarning -m tests.run_tier --tier 1 -v` (173 tests) passes cleanly in isolation.
- Verify `.github/workflows/ci-headless.yml` auto-tier resolution on Ubuntu & Windows runners (e.g., Tier 0 for `misora_config.default.json` / `assets/misora.ico` / `docs/**`; Tier 2 for `.github/workflows/ci-headless.yml` and `tests/run_tier.py`).

### Remaining Chores
- Execute full Tier 1 & Tier 2 runs, verify `0` `.pyc` files and `tools/generate_symbol_index.py --check`.
- Commit and open PR on `Misora-Editor` (keeping `D:\Misora-Editor` uncommitted until owner/chore agent commits).
