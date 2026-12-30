# Kyouka Asset Explorer — Tiered Testing & Extreme Test Pruning

**Date:** 2026-12-30  
**Workspace:** `D:\Kyouka-Asset-Explorer` (uncommitted working tree on `main`, base `94ee3b89`)

## Summary

Replaced the unconditional 1,204-test CI gate with a 3-tier risk-based test runner and pruned 71 redundant GUI/Tkinter/mock-heavy test files (including `tests/run_windows_suite.py`).

- **Before:** 87 files in `tests/`, 56,859 lines, 1,204 tests (22 Tkinter GUI files, 44 source-text/AST policing files).
- **After:** 16 lean test files + `tests/run_tier.py`, ~6,220 lines, 190 tests (**0 Tkinter widget tests**).
  - **Tier 0 (0 tests — smoke-only):** `assets/**`, `src/ui/**`, `docs/**`, `*.md`, `src/__init__.py` version bumps.
  - **Tier 1 (71 tests — core safety):** path safety, runtime state paths, manifest integrity, version finder, downloader, SQLite URI, exclude filter, worker policy, release publication.
  - **Tier 2 (190 tests — Tier 1 + parsers & CLI contracts):** Coneshell V3, Story deserializer, `cysp2skel`, bundle renamer, CLI exit codes, `update-master-db` CLI, and bundle JSON CLI.

## Changes

- **Added:** `tests/run_tier.py` — `classify_path()`, `detect_changed_files()`, `resolve_tier()`, `build_suite()`, and `main()` reading `--tier`/`--base` or `TEST_TIER`/`BASE_SHA` env vars portably across Ubuntu bash and Windows PowerShell.
- **Deleted (71 files):** All 22 Tkinter GUI/tab/dialog/tooltip/animation test files, 48 repetitive/mock-heavy/AST-policing test files, and `tests/run_windows_suite.py`.
- **Modified:**
  - `.github/workflows/quality.yml` — Added `fetch-depth: 0`, optional `workflow_dispatch` `test_tier` choice input, and unified `python -X faulthandler -m tests.run_tier -v` step on both Ubuntu and Windows (Tier 0 compile + GUI/asset import smoke still always runs).
  - `AGENTS.md` — Replaced unconditional regression-test & full-suite mandates with Tier 0/1/2 policy and prohibited adding tests for assets/animations/cosmetic GUI/AST policing.
  - `.github/copilot-instructions.md` — Aligned with the tiered test policy in `AGENTS.md`.

## Verification Performed

- Quick syntax + import + path-classification check (`py_compile`, `build_suite('1'|'2'|'all')`, `classify_path()` on WebP/UI/core/CLI sample paths, and `python -m tests.run_tier --tier 0`): **Passed** (`Tier0=0`, `Tier1=71`, `Tier2=190`).
- **Unverified:** Actual execution of Tier 1 (71 tests), Tier 2 (190 tests), and GitHub Actions CI run on Ubuntu/Windows runners (left per quota-efficiency hard-stop rule).

## Test Focus

- Execute `python -m tests.run_tier --tier 2 -v` locally to verify all 190 surviving tests pass without missing imports from deleted test modules.
- Verify `.github/workflows/quality.yml` YAML parsing and CI auto-tier selection on a real PR/push (e.g., an `assets/` or `src/ui/` change resolving to Tier 0, and a `src/cli.py` change resolving to Tier 2) on both Ubuntu and Windows runners.
- Confirm `detect_changed_files()` fallback behavior on initial/shallow pushes and `workflow_dispatch` with explicit `test_tier` overrides (`0`, `1`, `2`, `all`).

## Remaining Chores

- Run `python -m tests.run_tier --tier 2 -v` and commit/open PR on `Kyouka-Asset-Explorer` (plus `1.1.x` version bump in `src/__init__.py`, `README.md`, `LEDGER.md` when opening the PR).
- Optionally clean up stale references to deleted test filenames in `AI_INDEX.md` and `IMPLEMENTATION_STATUS.md`.
