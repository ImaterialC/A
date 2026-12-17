# Quria Serif Part 1 Verification

Date: 2026-12-18  
Verdict: **FAIL** - the required test suites reproduce one failure; the live Serif tree has 519 duplicate normalized texture keys. No migration, promotion, source edit, checkout, or asset operation was performed.

## Checkout and preservation

- Quria: branch codex/name-calibration-experiment, HEAD f3ec447bce2c2afa12ab091a9901b9e207274fd1, equal to live origin/main; the local branch has no upstream. Version is 0.1.6. No open Quria PRs; GitHub reports no status checks on this commit.
- PriconneRe-TL: branch feat/glossary-v3-ballot-h-and-voices-wave1, HEAD 4c47d723c25014b7df3ca2fbd90df7679500b4c2, upstream origin/feat/glossary-v3-ballot-h-and-voices-wave1. Live origin/master is 5c78665cbd47cbf2abdfdf02f54d7d1b340a01d2. Local branch is 17 commits ahead and 1 behind that remote; remote comparison shows no Alpha/Name or Alpha/Serif paths among the changes. Open PR #125 is unrelated glossary work.
- Part 1 changes are present locally in Quria config/plugin/validator, Serif assets/module/QC, Name module compatibility signature, CLI/GUI, and six updated Serif test files. Relevant unstaged diff: 15 files, 497 insertions, 149 deletions. No staged paths. The worktree also contains unrelated Name calibration work.
- Before and after tests, Quria status was 1,587 tracked unstaged paths, 513 untracked paths, 0 staged paths (2,100 porcelain rows with untracked files expanded). PriconneRe-TL was 0 tracked changes, 766 untracked paths, 0 staged paths. The 766 include 759 untracked Serif Re_Image PNGs and existing glossary artifacts. Counts and branch heads were unchanged after suites.
- The 759 destination PNGs remain present. Read-only comparison with the 759 corresponding Quria HEAD Draft_Rendered blobs found 0 byte-identical and 0 pixel-identical pairs (all 759 present but differing). This does not establish which rendering set is authoritative; preserve both sets pending Lead review.

## Commands and results

- python -m pytest -v - 96 collected; 95 passed, 1 failed, 46 subtests passed; exit 1 (44.58 s).
- QT_QPA_PLATFORM=offscreen; PYTHONPATH=src; python -m unittest discover -s tests -v - 84 tests; 1 error, remaining 83 passed; no skips reported; exit 1 (45.917 s).
- Both failures are TestSerifDimensions.test_mixed_sources_and_manual_priority, at tests/test_serif_dimensions.py:83: after adding a loose root chara_serif_141001.png, run_offline() omits it from decisions and indexing the result raises KeyError. This leaves the root-manual classification assertion unverified and is a reproducible Part 1 defect.
- GUI/CLI smoke, test_name_calibration.py, test_global_reference_audit.py, test_shared_module_roots.py, and the other updated Serif tests passed in both runs. Compile was not rerun; the two full suites imported and exercised the code.

## Gate evidence and limits

- Independent references: Quria/src/quria/core/config.py:175-206 resolves explicit Serif reference root independently, then falls back to the shared datamine root; reference_audit_for is module-specific. test_independent_name_and_serif_reference_resolution and global-reference fallback/overlap tests passed.
- Routing/protection: Quria/src/quria/modules/serif/module.py:884 blocks unorganized root assets; module.py:1069-1218 implements promotion routing; review/waterfall tests passed for official transformed material to Re_Fit, eligible lossless material to Global, and synthetic renders to Re_Image. Manual/Root rejection and CLI/GUI dry-run coverage passed, aside from the failing root decision case.
- Duplicate checking: Quria/src/quria/core/validator.py:164-191 casefolds names and strips AlphaSwap-style [hex] / paired hex suffixes, then recursively scans PNGs under the active root except New folder, [Dump], and Template. Unit tests exercise normalized collisions. A read-only application of that scan to the actual Serif tree found 1,802 PNGs, 1,283 unique keys, 519 duplicate keys (519 excess files). Examples collide between legacy Crunchyroll/ and active Re_Image/ or Global/. This is a full Quria scan of the active Serif root, not proof of the installed AlphaSwap loader semantics.
- AlphaSwap loader source is unavailable in the Priconne checkout; only src/BepInEx/plugins/AlphaSwap.dll and config are present. Thus exact runtime collision normalization/order remains unverified. Quria normalization is static implementation evidence, not loader-source verification.
- Inventory observed in the Priconne working tree: Global 98 PNGs, Manual 0, Re_Color 0, Re_Fit 0, Re_Image 1,179, Crunchyroll 502. No assets were written or moved.
- Name isolation: the default Name call site omits profile (Quria/src/quria/modules/name/module.py:1074); render_draft_png defaults to profile=None (Quria/src/quria/core/typography.py:1033-1050). test_name_calibration.py::test_render_default_and_both_styles passed and checks byte equality between default output and an incompatible-profile Round 6A fallback. Calibration files/report remain present and untracked; tests did not activate calibration. Name render artifacts were not re-rendered for this verification, so no fresh archived-output comparison is claimed.

## Remaining work

Lead should review the root-manual decision omission, reconcile the 759 differing render pairs, and verify duplicate-key semantics against AlphaSwap source or an authoritative loader test. Part 1 is not green; Part 2 migration remains unauthorized and unperformed.
