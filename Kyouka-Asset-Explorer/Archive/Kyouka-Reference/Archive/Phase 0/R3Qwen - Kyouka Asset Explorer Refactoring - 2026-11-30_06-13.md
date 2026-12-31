# KYOUKA — FINAL REVIEW BEFORE BASE PROMPT (R4)

**Document ID:** KAE-REVIEW-004 (input to KAE-UNIFY-004 Final Architecture & Scope Lock)
**Date:** 2026-11-30
**Reviewer:** ChatGPT (independent technical reviewer)
**Verdict:** ACCEPT WITH FINAL AMENDMENTS.
Consensus on scope, UI, pipeline, delta, and search is confirmed across all R1-R3
documents. This document closes the remaining gaps. After owner sign-off on
Section 6, Gemini should produce ONE final spec (KAE-UNIFY-004) and ONE Antigravity
base prompt. No further feature proposals should be accepted after that lock.

---

## 1. Accepted refinements from Gemini R3 (with bounds)

- R1.1  Resolver supports up to 2-hop joins (e.g., unit -> bond stories -> bundles).
        Implemented as a SMALL LIST of verified join rules, not a graph engine.
        Every rule must ship with documented SQL + a sample row from the real DB.
- R1.2  state.sqlite concurrency: WAL mode + busy_timeout + single-writer queue.
        Workers emit Qt signals; one thread performs all state writes.
        master.db remains mode=ro&immutable=1 (no sidecars, ever).
- R1.3  Japanese substring search: FTS5 trigram tokenizer in state.sqlite.
        Queries < 3 characters fall back to LIKE on a background thread.
        Index is built per DB version in background (cancellable, progress shown),
        rebuilt on DB update. Never block startup on index build.
- R1.4  Resolver candidates MUST be verified against the active manifest snapshot.
        Not in manifest -> badge "DB Reference Only", never queueable.
        DB-only text matches hidden behind an opt-in checkbox (default OFF).
- R1.5  CDN sync and DB update are INDEPENDENT operations (pre-load scenario:
        CDN assets may arrive before the DB provider updates). The combined
        "What's New" view is an optional join, never a dependency.
- R1.6  Virtual tree STRUCTURE derives only from deterministic filename rules.
        master.db enriches LABELS, never re-parents nodes. If DB lags CDN,
        labels show UNKNOWN; the tree stays correct.

## 2. Final amendments (must appear in KAE-UNIFY-004 and the base prompt)

- A1  RESOLVER VERIFICATION GATE. All table/column names circulating in proposals
      (story_detail.story_group_id, event_story_detail, shiori_event_story_detail,
      tower_story_detail, hatsune_schedule, unit base_id, etc.) are CANDIDATES,
      not verified facts. Phase 0/2 must verify each against the real master.db
      and record: table, columns, join SQL, sample row. Unverified rules ship
      DISABLED. No guessed SQL in production code.
- A2  VERSION DISCOVERY ORDER. (1) Fetch redive.estertion.win/last_version_jp.json
      (single request). (2) Verify the manifest exists at that TruthVersion.
      (3) Only if both fail, fall back to bounded probing (low concurrency,
      cached versions.json). Do not port PAE's 30-parallel-probe loop as default.
- A3  FIXTURES & LEGAL. No game assets or real master.db committed. Parser/delta
      tests use synthetic fixtures; real smoke-test samples stay local/gitignored.
      Story codec byte-exact round-trip is a mandatory characterization test
      before porting.
- A4  CONCURRENCY & LIFECYCLE HARD RULES. No cross-thread UI calls (workers -> Qt
      signals). No network at import time. Downloads: streaming writes, temp file
      + atomic rename, Range resume, MD5 verify, retry/backoff, concurrency 4.
      Cancel/shutdown cleans temp files. All paths configurable.
- A5  FTS LIFECYCLE. One FTS index over DB text, stored in state.sqlite, keyed by
      DB identity (SHA-256). Rebuild on DB update only. Verify trigram support at
      Phase 0 (sqlite_version >= 3.34). Disk cost of the index is accepted.
- A6  SEARCH RESULT PRESENTATION. Grouped per DB entity (e.g., [Unit] name (id)),
      text-first ordering, each CDN candidate showing size/status and
      "Jump to Tree" / "Queue Download". Provenance shown for every resolved fact.
- A7  PRE-LOAD ACCEPTANCE TEST. Simulate: new CDN snapshot while DB unchanged ->
      delta works; new DB while CDN unchanged -> DB delta works; neither blocks
      the other.

## 3. Stack decision (owner must pick ONE; no bake-off in the base prompt)

RECOMMENDATION: LOCK Python 3.12 + PySide6 + UnityPy==1.25.x + requests + Pillow.
Rationale: PAE proves Unity 6 compatibility on live JP bundles; all proven modules
(story_codec, db_explorer, glossary, bepinex_guard) are Python; the bottleneck is
network/disk I/O, not GUI rendering; a C# spike would need to re-prove texture
decode (ETC2/ASTC/Crunch), subtitle recordList, and byte-exact round-trip from
zero, and every reviewer rejects the hybrid fallback.
If the owner wants C# explored, it is a SEPARATE experiment AFTER v2 ships.
The base prompt must contain exactly one stack, no conditional language path.

## 4. Mandatory guardrails for the Antigravity base prompt (Gemini must include)

- G1  Implement phase-by-phase (0-6 per KAE-SIMPLIFY-003 Sec.8). Each phase has
      exit criteria; do not start the next phase until the current one passes.
- G2  STOP AND REPORT if any Phase 0 verification fails (roboninon probe, manifest
      format, UnityPy smoke test, resolver schema). Do not improvise workarounds.
- G3  No features beyond the locked spec. The CUT list (KAE-SIMPLIFY-003 Sec.4)
      is binding: no translation/CAT/repack UI, no watch-rule auto-queue, no OCR,
      no deep object delta, no query DSL, no async core, no second runtime.
- G4  All UI strings, comments, logs, docstrings, docs in English.
- G5  Destructive operations (deleting OLD/OLD2, git rm, history rewrite) require
      explicit owner confirmation; archive tag + external zip verified FIRST.
- G6  Tests required per phase: manifest parser fixture test, delta synthetic
      snapshot test, story round-trip characterization test, resolver SQL test
      against a synthetic mini-DB with verified schema subset.
- G7  Commit granularity: one logical change per commit; no game data, no DB
      files, no -wal/-shm in any commit; .gitignore hardened before first commit.
- G8  Report format per phase: what was built, test results, deviations from
      spec (must be zero or explicitly approved), open questions.

## 5. Phase 0 task list (precise)

1. Probe https://roboninon.win/db/download: HEAD + ranged GET; record ETag,
   Last-Modified, Content-Length, Content-Disposition, compression, redirects.
2. Capture one live manifest fixture; confirm 2-hash layout
   (path, _old_hash, new_hash, _, size); write parser + fixture test.
3. UnityPy 1.25 smoke test: one live storydata bundle (decode + round-trip),
   one texture bundle (PNG decode), one movie_subtitle bundle (recordList).
4. Verify trigram FTS5 support in the target Python's SQLite.
5. Verify resolver candidate tables/columns against real master.db; record
   verified join rules with SQL + sample rows (A1).
6. Archive: git tag legacy-v1-archive + verified external zip; overlap matrix
   of OLD/, OLD2/, modules/; git rm --cached the -wal/-shm files.
Exit: all six documented; any failure -> stop and report to owner.

## 6. Owner sign-off checklist (required before Gemini writes the base prompt)

[ ] Stack locked: Python 3.12 + PySide6 + UnityPy 1.25.x (C# rejected for v2).
[ ] Translation/repack features fully removed from Kyouka UI; raw .unity3d is
    the Misora-Editor handoff unit; story_codec stays as a library.
[ ] CLI is minimal-P1 (sync / delta report / fetch preset), not full parity.
[ ] Amendments A1-A7 and guardrails G1-G8 accepted as binding.

## 7. Repo housekeeping (Kyouka-Reference)

File labels are swapped: "R3Gemini-...0703.md" contains the ChatGPT KAE-SIMPLIFY-003
document; "R2Qwen-...md" contains the Gemini R3 export. Rename for correct
attribution before the next AI reads the repo, to avoid misattributed critiques.