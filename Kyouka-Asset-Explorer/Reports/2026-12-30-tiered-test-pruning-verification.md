# Kyouka Asset Explorer — Tiered Test Pruning Verification & Push (1.1.4)

**Date:** 2026-12-30  
**Repository:** `ImaterialC/Kyouka-Asset-Explorer`  
**Commit:** `5b7f7f50aea4753ada966c3310ca6d76f139dccd` (`main`, pushed from `399f91a9`)

## Verification Results

All checks executed on Windows (`D:\Kyouka-Asset-Explorer`) before push:

- **Tier 2 suite (`python -X faulthandler -m tests.run_tier --tier 2 -v`):** `Ran 190 tests in 26.450s — OK (skipped=6)`.
  - Note: skipped tests include Windows symlink-privilege skips (`WinError 1314`) in `test_cysp2skel` and `test_bundle_renamer`.
- **Compile & GUI/asset smoke (`compileall` + `import src.gui` + `assets`):** `GUI smoke OK`.
- **Workflow YAML check (`yaml.safe_load('.github/workflows/quality.yml')`):** `quality.yml YAML OK`.
- **Stale reference check (`rg run_windows_suite`):** 0 matches.

## Changes Shipped

- **Version bump (`1.1.3` -> `1.1.4`):** `src/__init__.py`, `README.md`, `LEDGER.md`.
- **Tiered test runner:** Added `tests/run_tier.py`; deleted 71 GUI/Tkinter/mock/AST test files and `tests/run_windows_suite.py` (`78 files changed, 226 insertions(+), 50750 deletions(-)`).
- **CI & AI rules:** Updated `.github/workflows/quality.yml`, `AGENTS.md`, and `.github/copilot-instructions.md`.
- **Working tree:** Clean (`## main...origin/main`).
- **Note:** `gh` CLI is not authenticated in this shell, so changes were committed and pushed directly to `main` (per owner authorization) rather than via a GitHub PR. Remote GitHub Actions CI run for `5b7f7f50` was not polled after push.
