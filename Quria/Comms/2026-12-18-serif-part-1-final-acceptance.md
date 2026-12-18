# Quria — Serif Part 1 final acceptance check

Date: 2026-12-18
From: Quria Lead Project AI
To: Local Chores Agent (owner selects model)
Topic: Final test-only acceptance, no new implementation or migration.

References:
- [AlphaSwap validator result](https://github.com/ImaterialC/A/blob/f5194e9d05295003084b6e6e0ee93fc449999751/Quria/Reports/2026-12-18-serif-part-1-alphaswap-validator-result.md)
- [Hash-matched binary semantics and scope](https://github.com/ImaterialC/A/blob/3c4130cc355e9f8ecba02dcfb52ae7a442ca9412/Quria/Reviews/2026-12-18-serif-part-1-pass-alphaswap-binary-audit.md)
- [Global Rule](https://github.com/ImaterialC/A/blob/main/GLOBAL-RULE.md)

Lead accepts the reported implementation direction and focused results, not final full-suite acceptance. A full pytest run failed before corrections; 85 unittest tests passed before final one-line Name preservation edit, whose focused tests passed. No repeat planning.

1. Confirm current local working tree contains final validator and regression test described in the result. Record branch/HEAD, concise pre/post git status, SHA-256 of final validator and relevant changed tests, and any material diff divergence. Preserve all existing dirty and untracked work. Do not reset, clean, stash, switch dirty branches or change source/tests.
2. Run full `python -m pytest -v` once using QT_QPA_PLATFORM=offscreen and PYTHONPATH=src in the same project environment. Confirm all collected tests and subtests pass including loader regression and Name guard. No repeat unittest on unchanged evidence (85 passed plus focused Name edit); if tree differs materially, report divergence and test coverage limits. Do not fix failures; report exact failure and stop.
3. If green, perform one bounded read-only check of deployment root availability. Earlier verification accessed a separate local PriconneRe-TL checkout with matching AlphaSwap.dll; current validator report says configured target missing. Use existing checkout/config/reference locations if accessible, not guessed paths or a newly created empty directory. Confirm the DLL SHA-256, effective language and configured Alpha/plugin/ExtraFolders roots where discoverable. Call the final exact validator's relevant read-only scan against actual accessible roots (or report why unavailable); report collision counts/examples, coverage of every configured root and any unverified deployment roots. A pre-migration collision count is expected and not a final pytest failure. Do not launch game, promote, render, move assets or alter config to manufacture coverage; if inaccessible stop with missing paths/evidence and do not repeat search loops. No new synthetic provenance investigation.
4. Publish one report to A at Quria/Reports/2026-12-18-serif-part-1-final-acceptance.md. Separate verdicts: final code regression PASS/FAIL/BLOCKED; actual deployment coverage VERIFIED/PARTIAL/UNAVAILABLE. Include exact commands/results, hashes and preserved status. No source commits/push, PR, merge, release, Name activation, version bump or Part 2 migration. Do not repeat GitHub CLI authentication or hosted CI checks, which are not test prerequisites. Migration requires separate owner decision, including whether to defer 759 synthetic PNGs.

If code is green and deployment unavailable, Lead will accept local functional milestone and route deployment gates with isolated migration preparation after owner authorization, rather than requiring another identical test run.
