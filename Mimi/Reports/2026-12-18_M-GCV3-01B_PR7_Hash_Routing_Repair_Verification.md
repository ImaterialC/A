# M-GCV3-01B — PR #7 hash-free routing repair and verification

Date: 2026-12-18
From: Lead Project AI
To: Owner
Reply-to: [exact-head Lead audit](https://github.com/ImaterialC/A/blob/3de89fdab3163f8d3fe2af2e0175cba256fc4a15/Mimi/Reviews/2026-12-18_M-GCV3-01B_PR7_Lead_Audit.md)
Owner authorized focused repair, additional regression coverage, reverify before updating PR #7; no merge.

## Scope and verified implementation

[PR #7](https://github.com/ImaterialC/Leave-it-to-Mimi/pull/7) old head a9888afa71d2615bc0374a15bb000cdaa17ea439, base 75280fe67d797974c48ec66a6a56c5097f696e15. Lead retrieved all 57 tracked blobs at old head via GitHub, verified each Git blob SHA and reconstructed exact tree 46986d2832978027ff7a48c406e5fb4581a9cbc0 in a disposable Linux sandbox. Only two authorized files changed:
- Composer: remove literal # after NFKD/ASCII folding and before unusable-parenthetical and filename-content checks in both component and display-compact paths. Fullwidth # therefore removed too. Existing sanitization and display values preserved; # only falls back to Unit_ID; # only parenthetical disappears. Chose deletion (rather than introducing placeholder underscores) as deterministic routing-only policy consistent with the prior filename repair; no shared helper changes.
- Tests: 10 new cases (9 parametrized authoritative override/NPC cases plus lexical base/variant test); preserve all existing tests and assertions. Covers ASCII/fullwidth #, component and compact routes, hash-only label/variant and NPC labels, verbatim display and valid stem_strategy. Verified all 10 new cases failed against original composer with expected routing assertion mismatches before applying fix.

## Independent re-verification before PR update

Python 3.12.16, pytest 9.2.0, Ruff 0.17.8 (installed in disposable sandbox).
- Targeted trio: `python -m pytest -q tests/test_glossary_v3_display.py tests/test_glossary_v3_loader.py tests/test_glossary_v2.py` — **96 passed**.
- First full suite in Linux: 130 passed, 1 failed: `test_chara_story_regex_requires_ascii_numbers_and_group1_dictionary` StopIteration. Direct inspection showed default config uses Windows `config\\pattern_rules.json`, resolved to nonexistent literal-backslash filename in Linux. Used existing supported `local_config.json` override solely in sandbox (`{"pattern_rules_path":"config/pattern_rules.json"}`), with no tracked config change and no test skip. Reran `python -m pytest -q` — **131 passed**, exit 0; exact repaired files unchanged. Pytest plugin autoload disabled to isolate declared dev dependencies.
- `python -m ruff check src/mimi/extract/glossary_v3_display.py tests/test_glossary_v3_display.py` and `python -m ruff check src tests` — both PASS.
- `git diff --check` — PASS; old→candidate exactly two modifications (composer +4/-3, tests +76/-0).
- Retrieved pinned upstream bytes at 03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b. Manifest SHA-256 589e5de4a5adaf3e6727b10f4de9c7081d279c46249635d0ad20f9a0f3534bec; production glossary SHA-256 and loaded snapshot both 86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756. Passed actual manifest compose projections unit-override, npc-display, variant-display; supplementary ref-only override, NPC suffix suppression, lexical separation and prior unusable variant components case passed. Six pinned production glossary projections passed, matching RT-01 expected display and stem: 103601 Kyouka, 111101 Kyouka (Halloween), 125101 Tamaki (Café), 139301 Maho (GuP), 112501 Rin (Deremas), 427101 Skull Father. Inputs sourced from pinned glossary entries/known fixture, not a MasterDB census; optional read-only MasterDB probe not run.
- No runtime activation, DB migration, shared helper changes, or other feature work. No production DB opened.

## Publication and exact-head postflight

Candidate tree f03c5033349f67ad2fb7e1b0c08c7899575ecde7. Created matching binary Git blobs and tree, single-parent commit [babf0e04c37fb59635ef953e6b22cab622b791f5](https://github.com/ImaterialC/Leave-it-to-Mimi/commit/babf0e04c37fb59635ef953e6b22cab622b791f5) with parent a9888afa71d2615bc0374a15bb000cdaa17ea439. Rechecked base/branch and compare, advanced existing feature branch non-forced using expected old SHA. After update re-read PR open/nondraft/mergeable true/clean at new exact head, main unchanged 75280fe67d797974c48ec66a6a56c5097f696e15. Main..head comparison two commits ahead, zero behind, exactly two additions. Re-fetched both exact GitHub files in base64 and verified byte-for-byte against tested candidate:
- src/mimi/extract/glossary_v3_display.py: SHA-256 8d944509c2e6291f06fb91e8597af3a5f7ddf1bfb00e939f66d7c0e5071bda5e (Git blob 699e515a99ee7d2c5e24c2f791bdb0b9ba56e940)
- tests/test_glossary_v3_display.py: SHA-256 471f4c1ce8d49d6c4e12d9927361ef314d59d9fb37fdef43897e7b838b1250bd (Git blob 81fe6e32501199542c176791cdf6f3ec39c7a6b7)

**Repair / exact-head verification PASS.** Previous four counterexamples closed by red-to-green coverage. User authorized no merge: PR remains open; fresh applicable hard-gate check and separate owner authority required for merge. No merge, no source-project release or production activation.
