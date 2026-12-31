# Core Execution Rules — v1.6

This is the only global rule file loaded by every implementation session. Phase-only schemas, SQL and workflows live in matching annexes.

## G1–G8

- **G1 — Phase gate:** execute only the current phase. Do not advance until its exit report is PASS.
- **G2 — Stop/report:** unexpected safety, evidence, schema or test failure stops the session. After three identical failures, stop debugging and report concise evidence; no speculative patch loop.
- **G3 — CUT:** no translation/CAT, *_translation, reinject-db, repack UI, BepInEx rename/redirect, watch-rule auto-queue, undownloaded-bundle content search, deep Unity-object delta, OCR or query DSL. Spine work is forbidden until optional Phase 7.
- **G4 — English:** UI, CLI, messages, logs, comments/docstrings and documentation prose are English. Japanese is allowed as game data, glossary/search content or test fixture data.
- **G5 — data protection:** verify remote archive tag and local backup ZIP before cleanup. Never delete local MasterDB or untracked/ignored user data. Inspect WAL state without modifying original DB. Use tracked-only Git removals; never rewrite history.
- **G6 — tests:** synthetic fixtures only in Git. Real-asset golden tests remain local/ignored; report skipped tests explicitly.
- **G7 — Git hygiene:** one logical commit at a time; .gitignore precedes cleanup; no DB/sidecar/game assets committed.
- **G8 — exit report:** every session ends with Status, Commits, Artifacts, Tests, Compliance, Deviations and Public Interface Summary (maximum 30 lines).

## Global architecture

1. Python 3.12 only; requires-python = ">=3.12,<3.13".
2. Shared SQLite StateStore has one writer queue thread. Later phases use its public generic write API; no other module owns DDL or opens an independent write connection.
3. CLI and GUI never compose low-level packages independently; both call AppServices.
4. GUI thread never performs HTTP, database work, FTS builds, filesystem scans or Unity conversion.
5. Pipeline workers may import core/CDN and UnityPy/Pillow, but never db/delta/ui/PySide6. story_codec.py is stdlib-only.
6. Active MasterDB is read-only outside atomic updater promotion. Use immutable reads only when WAL/sidecar state is proven safe; otherwise open read-only with SQLite WAL participation.
7. CDN and MasterDB baselines are independent. Missing MasterDB means DB context is unavailable, not that CDN/pipeline is broken.
8. Raw bundle storage is data/cache/<pool>/<md5_hash>. No duplicate workspace/raw directory.
9. Tree group and asset_class are separate; group membership does not invent an object type.
10. Unknown rules, malformed paths, unknown classes and missing media tools degrade safely with diagnostics.
11. Treat all manifest logical paths as untrusted input. Validate relative POSIX form, reject traversal/absolute/drive/UNC/control paths and prove joined paths remain inside their configured root.
12. Publish extracted/converted output from staging only after validation. Never expose a partially written output directory as complete.
13. Existing RAW handoff with same basename + same MD5 is a no-op; same basename + different MD5 is an explicit conflict, never a silent overwrite.
14. Movie and Sound remain explicit user opt-ins. Convert enabled never implies media opt-in.
15. External tool indicators are observational only; startup must not launch conversions or download tools.

## Context/token discipline

- Load this file + matching phase annex + matching prompt + previous G8 summary.
- Phase 5A, 5B-1, 5B-2 and 6 also read docs/build/INTERFACE_LEDGER.md.
- Follow exact allowed-file lists. G2 applies when a required input is outside scope.
- During iteration run Ruff if installed and py -3.12 -m pytest -m "not slow" -q --tb=short. Slow tests run at phase gates.
- Report exact commands and pass/fail/skip counts. Never claim an unrun test passed.

## G8 exit report

~~~markdown
# Phase N Exit Report — <title>
- Verdict: PASS | BLOCKED
- Commits: SHA + purpose
- Files: paths + purpose
- Tests: exact commands and passed/failed/skipped counts
- Guardrails: G3/G4/G5/G7 PASS or exact blocker
- Deviations / unresolved evidence: NONE or exact list
## Public Interface Summary (<= 30 lines)
- module: class/function signature
~~~
