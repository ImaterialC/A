# Annex — Phase 0: Prior-Art Audit and Live Evidence Gate (v1.7)

## Status and restrictions

Phase 0 is mandatory and read-only. It precedes Phase 1A. No production application code, scaffold, cleanup, DB replacement, tag creation/movement or history rewrite is allowed.

Target local workspaces, if available:
- D:/Kyouka-Asset-Explorer — target application.
- D:/priconne-asset-extractor — PAE fork.
- D:/PriconneAssetExtractor — NewDataMiner and cached manifest repository.

If a repository is not available locally, inspect the exact public GitHub commit and record its SHA. Do not claim a local test was performed from a remote source read.

## T0 — Environment and SQLite capability

Record:
- Python version and architecture (target Python 3.12 x64).
- UnityPy, PySide6, requests and Pillow versions.
- SQLite version and actual FTS5 trigram availability, tested with a small Japanese phrase.
- Windows spawn and multiprocessing.freeze_support smoke test.

## T1 — Three-repository overlap audit

Read focused source files, not every file indiscriminately:

Kyouka:
- modules/cdn_bridge.py
- modules/db_explorer.py
- modules/glossary.py
- modules/story_codec.py
- docs/audit/* and relevant tests

PAE:
- src/manifests/manifest.py
- src/abc/abstract_manifest_file.py
- src/asset_bundle.py
- src/cysp2skel.py
- src/dataminer.py
- src/files/bundle_file.py
- README.md and example.py

PriconneAssetExtractor:
- NewDataMiner/manifest_manager.py
- NewDataMiner/models.py
- NewDataMiner/downloader.py
- NewDataMiner/db_updater.py
- NewDataMiner/database.py
- NewDataMiner/resource_cross_ref.py
- NewDataMiner/extractor.py
- NewDataMiner/config.py
- DECISIONS.md and manifest/ samples

Produce 07_PRIOR_ART_OVERLAP_MATRIX.md evidence additions or a Phase 0 report appendix with columns: Capability, Source file/function, Observed behavior, Limitations, Decision KEEP/PORT/HARDEN/DROP, v2 owner phase.

Specifically prove:
- which source is the actual two-hash parser;
- which field builds the CDN URL;
- whether any source verifies file checksum;
- whether downloader supports .part and HTTP Range;
- whether MasterDB updater coordinates persistent readers and atomic replacement;
- which cross-reference rules are exact and which are substring heuristics;
- which CYSP inputs/components the experimental builder actually expects.

## T2 — Live manifest format and two-hash integrity gate (P0)

Use the current Estertion truth version and current live manifests. Do not rely solely on the cached 2026 historical manifest.

For each pool AssetBundles, Movie and Sound:
1. Fetch the base/index and a small safe submanifest row.
2. Parse using csv.reader, retaining every raw column and trailing empty fields.
3. Validate logical path, candidate col1 length/hex, candidate col2 length/hex and declared size.
4. Build the pool URL using the candidate URL hash field (the 16-hex third field in inspected prior art).
5. Download one small sample using the correct pool path and User-Agent.
6. Record HTTP status, final URL, response length, declared size and actual MD5.
7. Compare actual MD5 with the 32-hex second field.
8. Record whether size and MD5 match independently for each pool.

Required result table:
Pool | manifest name | exact logical path | col1 | col2 | declared size | HTTP status | actual bytes | actual MD5 | checksum result.

Do not declare col1=MD5 until all three pool samples pass. If any pool has different behavior, define a per-pool verification policy. If a pool cannot be downloaded or verified, that capability is BLOCKED; do not silently use size-only success.

The implementation parser must be tested through the actual production parser module. A copied test helper that duplicates parser logic is not sufficient.

## T3 — Live manifest discovery and Catalog coverage

- Verify the current base manifest index and discover all referenced submanifest names dynamically.
- Count current submanifests by pool; compare with the historical NewDataMiner sample (50 cached files including the index, i.e. 49 submanifests in that repository snapshot).
- Record unknown, empty, unavailable and new manifest entries without silently dropping them.
- Inspect actual path prefixes for story, unit, icon, background, event, Spine, Movie and Sound.
- Record the current manifest set hash and sample file counts/bytes. Do not commit real manifest files.

## T4 — Story path and subtitle evidence

- Sample the current storydata2 manifest and capture exact logical paths and ID formatting.
- Resolve whether the active pattern is a/storydata_<id>.unity3d, a/storydata_storydata_<id>.unity3d, both or another observed form.
- Verify leading zero behavior against actual MasterDB story_id values.
- Search current manifest data for possible subtitle candidates, but do not assume a movie_subtitle manifest exists.
- Download a small verified candidate Unity bundle and inspect object types. Record whether subtitles are TextAsset, MonoBehaviour recordList or another shape.
- If no valid subtitle sample is available, mark subtitle conversion PARKED/BLOCKED; do not fabricate a parser or claim live verification.

## T5 — roboninon.win MasterDB updater probe

Inspect NewDataMiner/db_updater.py first, then issue a live HEAD request to https://roboninon.win/db/download. Record:
- HTTP status and redirect chain;
- Content-Disposition and extracted 8-digit version;
- Content-Length, ETag, Last-Modified and Content-Encoding;
- response type/magic bytes if a bounded ranged GET is required;
- whether the endpoint response is raw SQLite or a supported compressed payload.

Inspect NewDataMiner apply code for staging, validation, database reader lifecycle, old-file backup and replace semantics. The v2 design must retain the WAL-aware MasterDB lease/atomic swap contract; prior art is not copied verbatim.

## T6 — Resolver schema and confidence gate (A1)

Using a local real MasterDB in read-only mode:
- inspect table/column names with sqlite_master and PRAGMA table_info;
- test each candidate join with parameterized queries and sample rows;
- resolve all path templates using actual row values;
- verify each emitted path against the active manifest snapshot.

For every rule record:
Rule ID | source tables | required columns | exact SQL shape | sample entity ID | derived path | manifest hit | provenance | status.

Status policy:
- VERIFIED: exact table/column/relationship and path proven by sample; active manifest hit.
- POSSIBLE: heuristic or incomplete evidence; display-only and never queueable.
- UNRESOLVED: database entity exists but no valid candidate.
- DISABLED: source evidence disproves rule or required schema is absent.
- CONTEXT_ONLY: useful DB context but no CDN path is claimed.

Substring matching alone can never produce VERIFIED. Preserve NewDataMiner's discovery results as candidates only.

## T7 — UnityPy live smoke tests

Using UnityPy 1.25.x and fallback 6000.0.58f2, inspect owner-local, gitignored files:
- one story bundle: extract TextAsset bytes and run ADV byte-exact round-trip;
- one verified subtitle-bearing bundle if available: inspect record fields and types;
- one Texture2D and/or Sprite bundle: extract valid non-blank PNG;
- one CYSP bundle: preserve exact TextAsset bytes and list components without attempting production SKEL build.

Keep real bundles and DB files local. Synthetic fixtures only are committed.

## T8 — Text subset size measurement

Measure the exact current file count and total bytes for:
- story script bundles;
- verified subtitle-bearing bundle subset;
- any additional P0 text-related class the owner explicitly wants.

Report downloads already cached separately from new bytes. The Build Local Story/Subtitle Text Index preset remains opt-in P1. The owner approves or parks it after seeing exact count/size.

## T9 — Misora handoff and scope check

Verify current Misora README and launch workflow. It documents direct opening of .unity3d via file dialog, command-line path and drag/drop. It does not document an auto-watched Kyouka import folder.

Proposed v2 handoff contract:
- configurable output root;
- mirror the original CDN logical relative path beneath that root;
- preserve exact original .unity3d basename and bytes;
- no filename flattening, auto_redirect or custom rename by default;
- user opens the exported file directly in Misora.

MasterDB translation/reinjection remains outside Kyouka. Do not assign that ownership to Misora without owner evidence.

## T10 — Archive and non-destructive safety check

- Verify remote tag legacy-v1-archive exists and points to 089f8aa98ccb5508b2c64497b1aff16950dee289. Preserve it; do not retag.
- On the owner machine verify the external backup ZIP exists and passes ZipFile.testzip().
- Record local branch, HEAD and git status --ignored --short.
- Inspect MasterDB journal mode/sidecars without modifying the DB.
- List proposed cleanup targets only. Do not run git rm, delete files or modify the archive in Phase 0.

## Phase 0 exit report

Produce a single structured English report:
1. Verdict per T0–T10: PASS / BLOCKED / PARKED with evidence.
2. Three-repository overlap matrix.
3. Manifest field and checksum matrix across all three pools.
4. Live manifest count, path samples and story-template decision.
5. Subtitle/object-type evidence.
6. MasterDB HEAD probe and updater design decision.
7. Resolver rules with exact SQL, sample IDs, paths and confidence.
8. UnityPy smoke results.
9. Text subset file count/bytes and owner approval request.
10. Misora handoff decision and MasterDB patch-scope statement.
11. Archive/tag/ZIP/Git safety proof.
12. Explicit blockers and exact files/phases affected.

Phase 0 is PASS only when all P0 implementation assumptions are verified or explicitly disabled with owner acceptance. Stop and wait for owner authorization before Phase 1A.
