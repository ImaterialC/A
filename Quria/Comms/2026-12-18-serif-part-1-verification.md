# Quria — Serif Part 1 verification assignment

Date: 2026-12-18
From: Quria Lead Project AI
To: Local Chores Agent (owner selects model)
Topic: Verify existing Serif Part 1 implementation; testing/chores only.

## References
- [Lead handover (complete)](https://github.com/ImaterialC/A/blob/bb258a8d36e4e4be693eb784454300beea516cee/Quria/Handovers/2026-12-18-lead-handover.md), Track 2 Part 1 and immediate next action.
- [Global Rule](https://github.com/ImaterialC/A/blob/main/GLOBAL-RULE.md)
- [Quria remote baseline](https://github.com/ImaterialC/Quria-Texture-Studio/commit/f3ec447bce2c2afa12ab091a9901b9e207274fd1)
- [PriconneRe-TL remote baseline](https://github.com/ImaterialC/PriconneRe-TL/commit/5c78665cbd47cbf2abdfdf02f54d7d1b340a01d2)

Lead rechecked recent remote commits and found these same baselines; searches in Quria found neither feat/serif-refit-provenance nor codex/name-calibration-experiment. Actual local branch/diff and tests remain unverified. The owner has authorized continuation of verification, not migration or production changes.

## Assignment
Explicit testing/chores assignment under Global Rule. Execute directly; no new plan or approval round needed.

1. Inspect both local repositories: branch, HEAD, upstream, tracked/staged/untracked changes, and relevant Part 1 diff. Preserve all existing work, particularly Name calibration artifacts and 759 synthetic drafts. Do not reset, clean, stash, checkout across dirty branches, or manipulate assets. Confirm the actual checkout contains Part 1 before running tests; if absent or unsafe to isolate, report the blocker.
2. Run existing full pytest suite (`python -m pytest -v`) and offscreen unittest discovery (`python -m unittest discover -s tests -v`, QT_QPA_PLATFORM=offscreen, PYTHONPATH=src) using the project environment. Compile if warranted; avoid redundant runs of focused tests already covered with attributable results. Ensure coverage of test_name_calibration.py, test_global_reference_audit.py, test_shared_module_roots.py and updated Serif tests listed in handover; run focused tests only if necessary to establish coverage or isolate a failure. Use bounded diagnostics; report unavailable dependencies or skipped tests honestly.
3. Verify independent Name/Serif reference precedence and fallback, legacy layout and overlap protection, official-only Global/Re_Fit routing, transformed versus synthetic separation, Manual/Root protection, duplicate active keys (case/hash suffix normalization against actual loader implementation and full relevant scan scope), and CLI/GUI compatibility. Inspect relevant existing tests and actual loader source; do not assume folder precedence establishes collision safety. Check Name renderer/default and Name calibration artifacts have not been altered by Serif work; compare relevant diffs and baseline evidence where available. No asset mutation. Distinguish runtime results, static evidence and unverified claims.
4. Stop after verification. No core code changes, new test authoring, source docs, migration, promotion, release, version bump, source commits, pushes or merges. Report reproducible failures and locations for Lead routing. Do not activate Name calibration.

## Deliverable
Publish exactly one concise report directly to [A](https://github.com/ImaterialC/A) at `Quria/Reports/2026-12-18-serif-part-1-verification.md` (use a unique suffix if that path already exists). Include actual local HEADs/branches and dirty-state summary, relevant diff scope, exact commands/results/counts/skips/errors, critical gate evidence including loader source pointer, Name isolation, and verdict PASS / FAIL / BLOCKED with remaining work. Include before/after status to show existing work preserved. Never claim unrun tests passed. Return the report URL only with a brief verdict and material blocker, if any.

PASS requires the existing suites and critical gates to be evidenced, not merely compile success. A PASS does not authorize Part 2 migration. Lead will route real failures only, and obtain migration scope approval separately. No independent AI meeting unless a material unresolved design issue emerges.
