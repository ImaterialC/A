# KYOUKA — PHASE 0 REVISED PLAN (Rev.2, post NewDataMiner discovery)

**Document ID:** KAE-PHASE0-REV2
**Date:** 2026-11-30
**Reviewer:** ChatGPT (independent technical reviewer)
**Supersedes:** KAE-REVIEW-004 Sec.5 Phase 0 task list.
**Trigger:** Verified discovery of ImaterialC/PriconneAssetExtractor/NewDataMiner,
which already implements manifest indexing (2-hash parser), resumable downloads,
DB HEAD-update checking, and DB<->CDN cross-referencing. Phase 0 is now an
AUDIT-PORT-HARDEN phase, not a build-from-scratch phase.

## 0. Verified facts added this round (reviewer read the source directly)

- NewDataMiner/manifest_manager.py parses parts[2]=hash, parts[4]=size (matches PAE;
  Kyouka cdn_bridge row[1]/row[3] is stale).
- NewDataMiner/resource_cross_ref.py resolves stories via storydata_<story_id>.unity3d
  (CONFLICTS with Kyouka docs' storydata_storydata_<id>; resolve from LIVE manifest).
- NewDataMiner/db_updater.py: HEAD -> 8-digit version from Content-Disposition filename
  -> size fallback -> quick_check -> staging -> .bak -> replace.
- Prior-art weaknesses to FIX while porting (do not port blindly):
  (a) unlink+rename is not atomic on Windows -> use os.replace();
  (b) validation opens mode=ro without immutable -> use mode=ro&immutable=1;
  (c) discover_unit labels substring matches CONFIRMED -> tighten with A1 gate.
- Python 3.15 unsupported (lz4 wheels); supported range 3.11-3.14. Pin 3.12.
- Story bundles are small (~7 KB class); a full text-subset mirror is plausibly cheap.

## 1. Phase 0 tasks (read-only audit + probes; NO feature code yet)

T1 PRIOR-ART AUDIT & OVERLAP MATRIX (3 repos)
   Read NewDataMiner/{manifest_manager,downloader,db_updater,resource_cross_ref,
   database,extractor,dataminer}.py, Kyouka modules/*, PAE src/*.
   Produce docs/audit/overlap-matrix.md: per capability -> owner file ->
   KEEP / PORT / HARDEN / DROP. Expected baseline:
   - catalog+downloader+updater+cross-ref  <- NewDataMiner (port & harden)
   - db search/glossary/story codec       <- Kyouka modules (port)
   - Unity 6 pins + version_finder        <- PAE (reference)
   Exit: matrix reviewed by owner.

T2 LIVE MANIFEST CAPTURE & PATH-TEMPLATE DERIVATION
   Fetch current manifests (all pools). Record ACTUAL storydata naming pattern(s)
   and all prefix patterns. Build synthetic parser fixtures from the real layout.
   Resolve the storydata_ vs storydata_storydata_ conflict with evidence.
   Exit: fixture test green; template table documented (no hardcoded guesses).

T3 ROBONINON PROBE
   HEAD + ranged GET https://roboninon.win/db/download. Confirm whether the
   Content-Disposition version mechanism (per db_updater prior art) holds live.
   Record ETag/Last-Modified/Content-Length/compression/redirects.
   Exit: probe report; updater design confirmed or amended.

T4 UNITY 6 SMOKE TEST + HASH VERIFICATION
   UnityPy==1.25.x, FALLBACK 6000.0.58f2: decode one live story bundle (+ byte-exact
   round-trip), one texture bundle (PNG), one movie_subtitle bundle (recordList).
   Verify manifest hash == MD5 of downloaded bytes in ALL THREE pools.
   Exit: all pass; any failure -> STOP AND REPORT (no stack switch).

T5 TEXT-SUBSET SIZE MEASUREMENT
   From the captured manifest, sum sizes of storydata + movie_subtitle classes.
   Report total MB and file count. Owner decides "Build Text Index" P1 preset
   (bulk text-subset download -> extract -> local FTS) based on the number.
   Exit: measurement documented; preset approved or parked.

T6 RESOLVER SCHEMA VERIFICATION (A1 gate)
   Against the REAL master.db: verify candidate tables/columns and 2-hop joins
   (unit base id -> bond story ids; event -> event stories; still; skill icon_type;
   vo_cmn_/vo_room_ voice prefixes). Port resource_cross_ref as the base, tighten
   status assignment (no CONFIRMED from loose substring matches).
   Record per rule: SQL + sample row + provenance. Unverified rules ship DISABLED.
   Exit: verified-rule table documented.

T7 ENVIRONMENT CHECKS
   SQLite trigram FTS5 support in target Python; lz4 wheel availability;
   Python pinned 3.12 (range 3.11-3.14). ProcessPoolExecutor spawn/freeze_support
   sanity check on Windows.
   Exit: environment report.

T8 ARCHIVE & HYGIENE
   git tag legacy-v1-archive + verified external zip BEFORE any deletion.
   Check whether committed master.db-wal contains real DB pages (escalate to owner).
   git rm --cached the -wal/-shm; harden .gitignore. No history rewrite without
   explicit owner approval.
   Exit: backup verified; hygiene done.

T9 MISORA HANDOFF SPEC (owner answer required)
   Define target folder + filename rule for raw .unity3d handoff to Misora-Editor
   (prior art used input/<story_id>.unity3d). Also record who owns master.db TEXT
   translation (Misora or another tool); Kyouka provides raw + delta export either way.
   Exit: written handoff contract approved by owner.

## 2. Binding rules carried forward (unchanged)

A1-A7, G1-G8, R4Claude edge cases (silent first baseline, atomic staging snapshot,
rename = REMOVED+NEW, snapshot identity fallback, Parking Lot), plus:
- Local raw store is MD5-keyed (old versions kept; never overwrite originals).
- Full snapshots are the authoritative delta model; first_seen/last_seen are derived.
- Mass-change warning when MODIFIED count exceeds a threshold (e.g. >500 or >20%).
- Extraction/conversion runs in ProcessPoolExecutor (configurable, can disable);
  downloads in ThreadPoolExecutor(4); single-writer queue for state.sqlite (WAL).
- master.db: close connection before os.replace, reopen after; immutable=1 always.
- Semantic categories (Main/Bond/Event) are DB-assisted SMART VIEWS, separate from
  the deterministic filename tree.
- Packaging: PySide6 LGPL -> onedir, not onefile.
- CI: synthetic fixtures always; real-asset golden tests run locally with explicit
  skip reporting (no game data committed).

## 3. Phase 0 exit gate

All T1-T9 documented. Any probe/smoke failure -> STOP AND REPORT to owner.
No Phase 1 code until owner approves the Phase 0 report and the scope lock.
Next base prompt (Phase 1) is written ONLY from verified Phase 0 facts.