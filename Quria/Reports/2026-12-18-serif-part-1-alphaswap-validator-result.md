# Quria Serif Part 1 AlphaSwap validator follow-up

Date: 2026-12-18
Assignment: [Lead review and bounded implementation assignment](https://github.com/ImaterialC/A/blob/3c4130cc355e9f8ecba02dcfb52ae7a442ca9412/Quria/Reviews/2026-12-18-serif-part-1-pass-alphaswap-binary-audit.md)

## Changes

- In the already-dirty `src/quria/core/validator.py`, added an exact Serif loader-scope check. It compares AlphaSwap-normalized filename stems with ordinal case sensitivity, applies the reviewed suffix regex and trim, requires the exact `chara_serif_` prefix, and scans all of the containing `Alpha/` tree, including excluded-looking folders. It also accepts plugin and extra roots and discovers an `AlphaSwap` plugin folder in the active path's ancestors when present.
- Kept the existing case-insensitive Serif check as a separately labeled portability guard. Restored the generic Name filename check to its prior raw-name, case-insensitive behavior.
- Added `test_serif_alphaswap_keys_match_ordinal_recursive_loader_scope` in the already-dirty `tests/test_serif_module.py`, covering recursive `Alpha/` scope, `[Dump]` and `Template`, both hash suffix forms, plugin and extra roots, exact case/prefix behavior, and the separate portability guard.
- No version, Name rendering, profile, asset, promotion, or source publication changes were made.

## Verification

- Full `pytest -v`: **95 passed; 8 failure reports; 40 subtests passed**. This run caught a label bug and stale error-message expectations while the change was being corrected. The affected cases passed on the focused post-fix run (**4 passed, 11 subtests passed**); after the final Name-scope preservation edit, the loader regression and Name guard tests passed (**2 passed, 4 subtests passed**). The full pytest suite was not repeated after those fixes.
- `QT_QPA_PLATFORM=offscreen PYTHONPATH=src python -m unittest discover -s tests -v`: **85 tests passed**. The subsequent one-line Name-scope preservation edit was covered by the focused Name guard test above.
- Quria checkout was at `f3ec447bce2c2afa12ab091a9901b9e207274fd1`, matching live `origin/main` at startup; version `0.1.6`. The startup query found no open Quria PRs. Exact-head GitHub checks returned no check runs and combined status `pending` with zero contexts.

## Coverage limits

- The local config's Alpha/Serif deployment path and the expected `BepInEx/plugins/AlphaSwap` location were absent. No local AlphaSwap config or `ExtraFolders` deployment values were available. The `Alpha/` algorithm and explicit plugin/extra-root parameters were exercised with temporary fixtures, but installed plugin, configured extra roots, language substitution, and live runtime collision behavior remain unverified for the target deployment.
- Static semantics and the pinned DLL hash are taken from the assignment's hash-matched audit evidence; no game or plugin runtime was launched.

## Test Focus

- Rerun the complete `pytest -v` suite once against the final corrected tree if a final full-suite result is required.
- When the target deployment becomes available, supply its active Alpha tree, plugin directory, and effective `ExtraFolders` roots to validate the actual scanned files. Keep archives outside every loader root.

## Remaining Chores

- Full pytest status after the correction is unverified; only the formerly failing focused cases were rerun.
- Deployment-specific plugin and extra-root coverage remains unavailable. No Quria source commit, push, merge, version bump, or release readiness is claimed.

## [HANDOFF: READY FOR TESTING & CHORES]

- Changes: Added exact AlphaSwap Serif collision checking while preserving Name behavior and the separate portability guard.
- Test Focus: Full pytest after correction; then deployment-root collision coverage when those roots are available.
- Remaining Chores: Full pytest rerun if needed; confirm installed plugin and `ExtraFolders` roots.
- Report: https://github.com/ImaterialC/A/blob/main/Quria/Reports/2026-12-18-serif-part-1-alphaswap-validator-result.md