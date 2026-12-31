# Phase 0 — Prior-Art Findings and Evidence Gate (v1.7)

**Purpose:** record what was directly verified from public source code and what still requires owner-machine/live probes. Historical repository fixtures are not automatically current live truth.

## Repository snapshots inspected

### Kyouka-Asset-Explorer
Observed main commit: 19a30be830a5a9d926762c2a7fca0183ad4edbe1.
- modules/cdn_bridge.py assumes an older four-column-style parser: it reads row[1] as a 32-hex MD5 and row[3] as size. This does not match the current five-field rows represented by tests/test_manifest_parser_fixture.py.
- The existing parser fixture tests a local helper that parses path, col1, col2, group and size; it does not directly exercise the actual legacy cdn_bridge parser. Phase 0/1A must make the real production parser testable.
- The existing KAE story path documentation contains the legacy double-storydata example in some places; it must not override current live manifest evidence.
- The legacy glossary and story_codec remain valuable port candidates.

### priconne-asset-extractor
Observed main source:
- src/manifests/manifest.py unpacks each submanifest row as path, old_hash, new_hash, group, size and passes new_hash into the AssetBundle URL.
- src/abc/abstract_manifest_file.py constructs the pool URL from the supplied hash.
- Its downloader skips files based on matching size and then downloads, but does not verify the manifest checksum. Do not assume the hash used for the URL is also the integrity checksum.
- src/cysp2skel.py and dataminer.get_skel implement an experimental CYSP-to-SKEL assembly path; README labels it experimental and limited to SD/playable units.

### PriconneAssetExtractor / NewDataMiner
Observed main commit: 122eda14a390d1f7b911c2c408dd71df7ac2d64f.
The repository tree contains 50 cached files under manifest/, including manifest_assetmanifest itself: one index plus 49 submanifest files in that historical sample. This is not a guarantee that the live index still contains exactly 49 submanifests.

Direct code observations:
- NewDataMiner/manifest_manager.py reads parts[2] into ManifestEntry.hash and parts[4] as size.
- NewDataMiner/models.py uses ManifestEntry.hash to construct the URL hash path. Its comment shows a 32-hex example, but the parser passes the third field, which is 16 hex in observed rows. This type/comment mismatch must be fixed if any of this code is reused.
- NewDataMiner/downloader.py is concurrent, but it is not a resumable downloader in the inspected main version. It skips an existing file if its size matches, writes directly to the final path and does not validate a checksum. It has no .part/Range resume path.
- NewDataMiner/db_updater.py provides useful prior art for HEAD, Content-Disposition version extraction, Content-Length, ETag and Last-Modified. It streams to a staging file and performs SQLite validation. However, the inspected apply path unlinks the existing DB before renaming the new file, uses one .bak file and does not coordinate persistent database readers. It is not safe to port verbatim.
- NewDataMiner/database.py opens read-only mode but not immutable mode, and it does not provide a WAL-aware lease/swap lifecycle.
- NewDataMiner/resource_cross_ref.py contains useful discovery candidates, including story, unit, skill and dialogue relationships. Some paths use substring searches and label broad matches as Confirmed Mapping. This is discovery prior art, not a verified resolver contract.
- NewDataMiner/extractor.py demonstrates Unity, USM and AWB extraction examples; its direct output and error-handling patterns require hardening before reuse.

## Manifest field hypotheses — NOT YET LIVE-VERIFIED

Observed historical example:
- col1 is 32 hexadecimal characters and is the candidate integrity checksum (expected MD5).
- col2 is 16 hexadecimal characters and is used by PAE/NewDataMiner as the CDN URL hash.
- col4 is the declared byte size.

This is enough to define separate fields and test parser shape, but not enough to declare checksum verification complete. Phase 0 must:
1. Choose a small safe row from AssetBundles, Movie and Sound.
2. Build each URL using the candidate URL hash (col2).
3. Download bytes with correct pool path/User-Agent.
4. Compare actual size with col4 and actual MD5 with col1.
5. Record status, HTTP result, exact sample row, actual bytes, size and digest outcome for each pool.
6. Never commit downloaded assets or manifest data to Git.

A failed or inconclusive pool is a blocker for that pool's integrity-verified download capability. Do not silently downgrade to size-only validation.

## Story and subtitle path evidence

- PAE and NewDataMiner source examples use storydata_<story_id>.unity3d.
- Historical KAE docs contain a competing storydata_storydata_<id>.unity3d pattern.
- Phase 0 must sample the current live storydata2 manifest and actual Story ID values to determine exact zero-padding, prefix and extension rules.
- Subtitle paths/object types are not assumed to be a separate manifest. Inspect real bundles and record verified MonoBehaviour/TextAsset structures. If no subtitle fixture is available, keep that converter disabled rather than fabricating a parser.

## roboninon.win evidence

NewDataMiner confirms that a HEAD-based update check can read Content-Disposition, Content-Length, ETag and Last-Modified in its tested workflow. The current live response still needs a Phase 0 probe. The old apply code is not a safe implementation template: v2 retains WAL-aware reader leases, staged validation, history archives and atomic replace.

## Misora handoff evidence

The current Misora README documents opening a .unity3d file directly with Ctrl+O, command-line path and drag/drop. It does not establish a special Kyouka auto-import directory. v1.7 therefore uses an owner-configurable handoff folder, mirrors the CDN logical relative path and preserves the exact original basename. No automatic Misora folder watcher is assumed.

## R5 source-path/provenance note

On the checked main tree, the supplied root paths R5Qwen.md, R5GPT.md and R5Gemini.md do not exist. The corresponding accessible review files are:
- Phase 0/R5Qwen - Kyouka Asset Explorer Refactoring - 2026-11-30_06-13.md
- Phase 0/R5Gemini-Kyouka-20261130-0600 (1).md
- Phase 0/R5Claude Kyouka asset explorer redesign.md

The R5Qwen-named file's internal reviewer field says ChatGPT, while the third accessible file identifies Claude. No separate R5GPT.md was found in the checked main tree. v1.7 records this mismatch rather than silently attributing one review to another model.

## Owner-machine tasks still required

- Verify the current local archive ZIP and Git status before cleanup.
- Inspect actual local MasterDB header bytes 18/19 and sidecars; do not assume -shm presence means pending WAL pages.
- Run live CDN samples across all three pools and live story/subtitle probes.
- Verify the actual local MasterDB schema for candidate resolver rules.
- Measure text-subset size and request owner approval before enabling the optional P1 preset.
