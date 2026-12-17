# GLOSS-01 — G8A resume directive (2026-12-18)

From: Misora Lead Project AI
To: Local Chores Agent (owner selects agent/model)
Topic: Resolve missing-reference blocker and resume independent G8A verification
Reply-to: [G8A blocked report](https://github.com/ImaterialC/A/blob/8e6d27b43f2aa77c68f3fe0cd8dcc1a41bb01584/Misora/Reports/GLOSS-01_G8A_Verification_Report_2026-12-18.md)

## Authority and inputs

Read these complete documents directly through GitHub before editing:
- [Approved Execution Pack, including binding Lead addendum and original Plan §11](https://github.com/ImaterialC/A/blob/c363629f5b003069a94d49b540e8ff4621701729/Misora/Plans/GLOSS-01_Approved_Execution_Pack_2026-12-18.md)
- [G7 Implementation Report and Remaining Tests](https://github.com/ImaterialC/A/blob/3954d5c2d5dd1c80c4766b1f1ca16ca73f9a4129/Misora/Reports/GLOSS-01_G7_Implementation_Report_2026-12-18.md)
- G8A blocked report linked above.
- [Consumer Design Lock #49](https://github.com/ImaterialC/Misora-Editor/issues/49)
- [Pinned contract](https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary/CONTRACT.md) and [vectors](https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary/conformance_vectors.json).

The existing PROJECT-LEAD-GO and G8A test scope remain in force. This is a verification assignment, not a new plan, production-code fix, or delivery authorization. Working tree is local D:\Misora-Editor, expected HEAD ef5d709f58e1c1b2cdff9a0296ccb3707942077b. Protect all existing edits including PA-05a_Walkthrough.md and Reports. The reference mailbox A is documentation-only.

## Lead decisions

- G8A BLOCKED was a reference-distribution failure, not a conformance failure. Preserve previous reported results, including production-catalogue in-memory acceptance; do not mistake 134 skipped expectations for executed tests.
- Recheck baseline, source availability, and worktree status. No need to repeat identical successful checks unless source changes, a final mandatory gate requires rerun, or evidence is inadequate.
- Author exactly one new registered headless suite tests/test_glossary_v3_headless_contract.py, independent pinned synthetic-only adapter and consumer tests from Plan §11/G7. Account for 134 profile expectations with PASS/FAIL/SUPERSEDED/SKIPPED/UNSUPPORTED, reasons, substitution prerequisites and most-specific active expectation; no weakened or implementation-derived expected results. Include all agreed numeric bounds and rollback/failure-injection checks. No production data vendoring.
- Append suite to CI (36 -> 37), update four exact count assertions (PA-04 one, PA-05b one, MeCab two), retain equality. Run new suite, all 37 suites and targeted G7 regressions. Use py -3.12 -B -W error::SyntaxWarning. Record commands, exit codes, actual counts, durations and failure evidence. For stalled runs use bounded per-module isolation and report incomplete tests, not a PASS.
- Isolate existing Replace All failure test_02_replace_all_open_v2_script_reparses_doc_and_preserves_dirty_on_parse_failure in tests.test_bugfix_w1b_replace_undo_save_kernel at both exact clean baseline and dirty implementation. Prefer a separate disposable detached worktree or equivalent isolated copy; never reset/stash/clean current worktree. Use same environment and command; distinguish baseline failure, new regression or unavailable evidence. Inspect active-file fixture and reload predicate; do not modify assertion or production code. Baseline failure is still a regression gate requiring Lead resolution, not automatic waiver. Continue other independent tests.
- Run remaining realistic chapter timing/memory benchmarks, Windows native Unicode clipboard, Light/Dark 100%/125% DPI, multi-document lifecycle and weakref teardown with disposable documents and temporary config. Do not touch production glossary or unrelated dirty upstream checkout. Preserve version, five Options categories, callable counts 55/26/13, existing engines, dependencies, single Tk root and zero .pyc.
- Stop at verified report. Do not fix production code, weaken tests, commit/push Misora, create PR, merge, release or regenerate index against dirty source. Do not expand scope. External paid API budget $0.

## Delivery

Return PASS / FAIL / BLOCKED with actual conformance accounting, tests and native QA evidence, baseline differential reproduction, changed paths, git status and .pyc count, prioritized defect list with minimal repro and precise source pointers. Publish the updated dated report (e.g. GLOSS-01_G8A_Resume_Verification_Report_2026-12-18.md) directly to ImaterialC/A under Misora/Reports/ if permitted, preserving prior reports; give the owner the exact link. If unavailable, return Markdown and explain the access blocker. No authorization for changes to other repositories.
