# Quria — Serif Part 1: hash-suffix collision regression correction

Date: 2026-12-18
From: Quria Lead Project AI
To: Local coding agent (owner selects model)
Mode: [ALLOW_FULL] bounded correction and final testing.

References:
- [Final acceptance failure](https://github.com/ImaterialC/A/blob/main/Quria/Reports/2026-12-18-serif-part-1-final-acceptance.md), blob 10e0b1bf4ec5f912939113bba942f0e18b433c41.
- [Previous validator implementation result](https://github.com/ImaterialC/A/blob/f5194e9d05295003084b6e6e0ee93fc449999751/Quria/Reports/2026-12-18-serif-part-1-alphaswap-validator-result.md).
- [Exact AlphaSwap binary audit and contract](https://github.com/ImaterialC/A/blob/3c4130cc355e9f8ecba02dcfb52ae7a442ca9412/Quria/Reviews/2026-12-18-serif-part-1-pass-alphaswap-binary-audit.md).
- [Global Rule](https://github.com/ImaterialC/A/blob/main/GLOBAL-RULE.md).

## Goal and evidence

Resolve one failing existing regression: tests/test_serif_module.py::TestSerifModule::test_zero_duplicate_validation_consistent_with_alphaswap_scope, subtest Re_Image/Pecorine/chara_serif_105801_03 [deadbeef].png, line 395 expected RuntimeError matching "Duplicate active texture filenames detected", no exception raised. The dedicated exact-loader test passed. The reviewed AlphaSwap suffix regex does normalize bracketed deadbeef (8 hex characters) away. Do not assume the cause is the regex, and do not disable the assertion or revert protection. Verify fixture's actual counterpart/stems, case/prefix, scan roots, validation entry point, guard wiring and exception behavior against exact loader semantics; determine whether valid exact collision got missed or a fixture violates documented scope. Preserve the distinct portability guard and unchanged Name behavior.

## Execute directly

1. Confirm current working tree identity against report: HEAD f3ec447bce2c2afa12ab091a9901b9e207274fd1, dirty work includes Name calibration and Serif changes. Validator SHA-256 5036424079026E98802E7BDFE2CDE5591496AA20AF8B83392D79A67DC54F458C; test SHA-256 E97D557D0654D1A3B440125D806BE4DF97F26EC4F05ED6E73248B20D178652D4. Report meaningful divergence; preserve existing work and avoid reset/clean/stash/checkout across dirty branches.
2. Reproduce the failing test, inspect the exact call path and inputs. Make the smallest justified fix if needed. If test fixture is genuinely wrong, document cause and correct fixture without weakening coverage of legitimate hash-suffixed aliases. Confirm real hash alias collisions are rejected through the production validation path, not merely in direct helper tests; inspect promotion preflight coverage if already part of this contract. No unrelated redesign or changes.
3. Explicitly authorized to update narrowly relevant test(s) if needed. Run targeted regression(s), then once the tree is final, full pytest -v using QT_QPA_PLATFORM=offscreen and PYTHONPATH=src. Existing prior unittest passed but not on final dirty tree; run offscreen unittest discovery once also after the final fix if code behavior changed, so both results refer to the same final hashes. If anything fails, diagnose within the bounded problem; do not loop indefinitely or report green from partial suites. No edits after final green runs without reporting that evidence is stale. Stop for Lead if remaining failure is outside scope.
4. If green, complete previously assigned deployment read-only scan once, using actually existing configured C:/[Gacha]/PriconneRe-TL/src/BepInEx/Translation/en/Other/Alpha (Serif is present), confirm DLL hash/config/effective language and relevant roots. A missing default plugin directory is absent in this checkout, not proof of live-game absence; distinguish absent checkout root, empty scanned root, and inaccessible external deployment. Report actual pre-migration collision counts and scope limits. No game launch, asset changes, config edits, rendering, promotion, migration, Name activation, source commit/push, version bump, PR or merge.
5. Publish one final report in A: Quria/Reports/2026-12-18-serif-part-1-hash-suffix-regression-result.md. Include root cause, exact diff scope and hashes of final tested files, exact commands and counts of final suites, and actual scan evidence or unavailable coverage. Separate code verdict from deployment coverage. No extra plan, review loop, or handoff before final verification unless genuinely blocked.

Part 2 remains HOLD. 759 synthetic drafts are not in scope for this correction. Owner separately approves migration and publication.
