# Universal UI parity verification

**Stopped — production logic mismatch.** Escalated for Smart Agent review. No Eris commit, push or PR was made.

## Evidence

- Branch: `feat/universal-ui-wrap-sizing-detail-parity`; HEAD and `origin/main` both `62e996441868258ea098aa10af11df9167be9d1c`. The working tree contained exactly the 10 requested modified source files. Initial `git diff --check` passed.
- `runtime/src/data/translation_store.cpp:1091-1116` only normalizes numbered `[Skill N]` headings to `[Skill {0}]` when `!skill`. The new digit support remains behind this condition.
- `runtime/src/hooks/skill_detail_hook.cpp:679-680` calls `IsMonsterTranslation(source, true)`. Likewise `runtime/src/hooks/monster_probe.cpp:280-281` passes `b.shadow` as the flag. A numbered heading matching only an indexed `[Skill {0}]` template therefore returns false with the true flag, even for ASCII or fullwidth digits. Exact hash matches and the separate output-provenance check can mask the failure.
- Example from code inspection. Index `{disp_order=2}[Skill {0}]
► Deals magic damage`, then query `[Skill 2]` with `skill=true`. The indexed first line is `[Skill {0}]` and the query misses the exact hash; the normalization branch is skipped. The same applies to `[Skill ２]`. This is a static finding, not an executed test.

## Status

The requested regression edits, pytest, CTest, fresh pack build, font validation and direct ZIP inspection were not run after the stop condition. Local `cmake`, `ctest` and `clang++` were absent from PATH. Pack contents, font hashes and coverage remain unverified. No MuMu access or CI polling occurred.

## Handoff

Review the flag semantics and ensure numbered skill headings match templates on the actual true-flag call path. Add regressions for both flag values and retain negative checks for unrelated prose before resuming the requested verification and delivery.
