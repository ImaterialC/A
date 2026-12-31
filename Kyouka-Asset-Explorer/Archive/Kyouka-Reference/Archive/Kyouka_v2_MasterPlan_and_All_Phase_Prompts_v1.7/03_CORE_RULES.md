# Core Execution Rules — v1.7

These rules apply to every implementation session. Phase 0 is a mandatory pre-implementation gate.\n\n## Core mission — mandatory reading\n\nRead `00_CORE_MISSION_CDN_MINING.md` before every phase. Kyouka's primary purpose is to discover, download, verify and extract original game resources from the CDN for translator asset-swap work. MasterDB is supporting evidence (IDs, relationships and search clues), never a substitute for obtaining the original resource. Do not redirect failed CDN discovery into DB export. A missing filename match is not proof of absence; investigate relevant manifests, pools, naming/path patterns and download behavior.\n\nThe G3 ban on remote content search inside undownloaded bundles means no pretending to inspect remote bundle contents; it does **not** prohibit CDN discovery, candidate downloads or local inspection after download.

## G0–G8

- **G0 — Evidence gate:** Phase 0 is read-only. No code, cleanup, DB replacement or tag mutation before its report is accepted by the owner.
- **G1 — Phase gate:** execute only the current approved phase. Do not advance until its G8 report is PASS.
- **G2 — Stop/report:** unexpected safety, evidence, schema or test failure stops the session. After three identical failures, stop debugging and report exact evidence; no speculative patch loop.
- **G3 — CUT:** no translation/CAT, translation columns, MasterDB patch/reinjection, bundle repack UI, BepInEx rename/redirect, server-side content inspection of undownloaded bundles (CDN discovery/download/local inspection remain required), deep Unity-object delta, OCR or query DSL. Spine work is forbidden until optional Phase 7.
- **G4 — English:** UI, CLI, messages, logs, comments/docstrings and documentation prose are English. Japanese is allowed as game data, glossary/search content and test data.
- **G5 — data protection:** preserve the existing remote legacy-v1-archive tag. Verify the local backup ZIP and git status before cleanup. Never delete user MasterDB or ignored/untracked data. Inspect actual WAL state before any DB operation.
- **G6 — tests:** synthetic fixtures only in Git. Real-asset golden tests stay local/ignored; skipped tests are reported explicitly.
- **G7 — Git hygiene:** .gitignore precedes cleanup; tracked-only Git removals; no DB/sidecar/game asset commits; no history rewrite.
- **G8 — exit report:** every phase ends with Status, Commits, Artifacts, Tests, Compliance, Deviations and Public Interface Summary (maximum 30 lines).

## Global architecture

1. Python 3.12 exact runtime; requires-python >=3.12,<3.13.
2. StateStore has one writer queue and tracked readers. Later phases use the generic transaction API; no independent write connections or DDL.
3. CLI and GUI use AppServices as the only composition root.
4. GUI thread never performs HTTP, database work, FTS builds, filesystem scans or Unity conversion.
5. Pipeline workers may import core/CDN and UnityPy/Pillow, but never db/delta/ui/PySide6. story_codec remains stdlib-only.
6. MasterDB is read-only outside updater promotion. Use immutable reads only after proving the active file is self-contained; otherwise use WAL-aware read-only mode.
7. CDN and MasterDB baselines are independent. Missing MasterDB does not block CDN sync or download.
8. Preserve both manifest hashes separately. Never use a URL hash as an integrity checksum unless Phase 0 proves that exact behavior.
9. Resolver VERIFIED requires exact source columns/joins, a valid path template and a candidate present in the active manifest. Heuristic matches remain POSSIBLE and never queue.
10. Catalog Tree is manifest/path-based. MasterDB affects Smart Views and context, never tree parentage.
11. Treat manifest paths as untrusted. Validate relative POSIX form, reject traversal/absolute/drive/UNC/control paths and prove joined paths remain under configured roots.
12. Publish outputs atomically from same-volume staging after validation. Never expose partial output as complete.
13. RAW handoff same logical path + same checksum is a no-op; same destination + different checksum is a conflict, never silent overwrite.
14. Movie/Sound remain explicit opt-ins. Convert never implies media opt-in.
15. External tool status checks are observational and never start conversion or download tools at startup.
16. Prior-art code is not a production dependency. Reimplement or port only after its assumptions and failure modes are documented and tests prove them.

## Context/token discipline

- Each implementation session reads `00_CORE_MISSION_CDN_MINING.md`, then loads this file, its matching annex, its prompt and the previous G8 summary.
- Phase 5A onward also reads docs/build/INTERFACE_LEDGER.md (maximum 120 lines).
- Follow exact allowed-file lists. Do not load whole legacy repositories or raw manifests into normal implementation sessions.
- Run Ruff if installed and pytest non-slow suite during iteration; slow tests run at phase gates.
- Report exact commands and passed/failed/skipped counts. Never claim an unrun test passed.

## G8 report

Include Verdict PASS/BLOCKED, Commits, Files, exact test commands/results, G0–G7 compliance, deviations and a concise public API signature ledger.
