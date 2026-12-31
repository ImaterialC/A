# Core Execution Rules — v1.5

This is the only global rule file loaded by every Codex session. Phase-only schemas, SQL and workflows live in matching annexes.

## G1–G8

- **G1 — Phase gate:** execute only the current phase. Do not advance until its exit report is PASS.
- **G2 — Stop/report:** unexpected safety, evidence, schema or test failure stops the session. After three identical failures, stop debugging and report the concise traceback and evidence-based hypothesis. No speculative patch loop.
- **G3 — CUT:** no translation/CAT, `*_translation`, reinject-db, repack UI, BepInEx rename/redirect, watch-rule auto-queue, undownloaded-bundle content search, deep Unity-object delta, OCR or query DSL.
- **G4 — English:** UI, CLI, messages, logs, comments/docstrings and documentation prose are English. Japanese is allowed as game data, glossary/search content or test fixture data.
- **G5 — data protection:** verify pre-cleanup tag and backup ZIP locally. Never delete local master.db or untracked/ignored user data. Use tracked-only Git removals; never rewrite history.
- **G6 — tests:** synthetic fixtures only in Git. Real-asset golden tests remain local/ignored; report skipped tests explicitly.
- **G7 — Git hygiene:** one logical commit at a time; .gitignore precedes cleanup; no DB/sidecar/game assets committed.
- **G8 — exit report:** every session ends with Status, Commits, Artifacts, Tests, Compliance, Deviations and Public Interface Summary (maximum 30 lines).

## Global architecture

1. Python 3.12 only; `requires-python = ">=3.12,<3.13"`.
2. Shared SQLite state has one writer queue thread. No other module owns its DDL.
3. CLI and GUI never compose low-level packages independently; both call AppServices.
4. GUI thread never performs HTTP, database work, FTS builds, filesystem scans or Unity conversion.
5. pipeline/ may import core/CDN and UnityPy/Pillow, but never db/delta/ui/PySide6. story_codec.py is stdlib-only.
6. Active master.db is read-only outside atomic updater promotion. Current DB delta holds a MasterDB lease for the entire attach/diff.
7. CDN and master.db baselines are independent. Lagging DB means UNKNOWN context, not failed CDN delta.
8. Raw bundle storage is only data/cache/<pool>/<md5_hash>. No workspace/raw directory.
9. Tree group and asset_class are separate; group membership does not invent an object type.
10. Unknown rules, malformed patterns, unknown classes and missing media tools degrade safely with diagnostics.

## Context/token discipline

- Load this file + matching phase annex + matching prompt + prior G8 summary only.
- Do not load the full master plan, other annexes/prompts, raw manifests or complete legacy scripts.
- Follow exact allowed-file lists; G2 applies when a required file is outside scope.
- During iteration use Ruff if installed and `py -3.12 -m pytest -m "not slow" -q --tb=short`. Slow tests run at phase gates.
- Report exact commands, pass/fail/skip counts. Never claim an unrun test passed.

## G8 exit report

```markdown
# Phase N Exit Report — <title>
- Verdict: PASS | BLOCKED
- Commits: SHA + purpose
- Files: paths + purpose
- Tests: exact commands and passed/failed/skipped counts
- Guardrails: G3/G4/G5/G7 PASS or exact blocker
- Deviations / unresolved evidence: NONE or exact list
## Public Interface Summary (<= 30 lines)
- module: class/function signature
```
