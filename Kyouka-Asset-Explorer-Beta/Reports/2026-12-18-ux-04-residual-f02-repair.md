# UX-04 residual F02 repair handoff

[HANDOFF: READY FOR TESTING & CHORES]

- Changes: `src/gui.py` resolves preview identity from the effective version, then the handoff version, then the completed preview's resolved version when still unconfirmed. `tests/test_startup_probe.py` exercises the real summary and preview completion path with handoff and cold fallback cases, and verifies invalidation on filter and confirmed-version changes.
- Test Focus: Unconfirmed `10068510` retains preview rows; actual filter or confirmed-version changes invalidate them. Header, cache and Settings pin remain unpromoted.
- Remaining Chores: Full suite, live GUI smoke and other validation remain unrun per the coding-only assignment. Exact-head CI was in progress at publication. No merge authorized.

## Evidence

- Base `6724988477ee41954d790e2947f42b97b8c2a2fe`; repair `4235823149a7fa76a4f6642be8e23941589b4651` pushed to [draft PR #177](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/177).
- `python -m unittest tests.test_startup_probe.StartupProbeTests.test_unconfirmed_resolved_preview_survives_summary` passed, 1 test, 0 skips. Two earlier attempts failed on missing test widget fixtures; those fixtures were supplied before the passing run.
- `git diff --check` passed. No other tests were run. Previous-head CI was green and does not establish the repair head's result.
- No merge or draft-state change was made.
