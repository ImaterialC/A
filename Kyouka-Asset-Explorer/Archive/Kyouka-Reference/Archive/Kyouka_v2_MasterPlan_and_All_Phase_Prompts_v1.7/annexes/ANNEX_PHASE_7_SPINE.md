# Annex — Optional Phase 7: CYSP → Spine Skeleton Builder (P2 / v2.1.0)

## Status and isolation

This is an optional experimental extension after core v2.0.0. It does not block Phase 6 or the core release. It is not a media converter and does not use vgmstream or UsmToolkit.

The legacy PAE README describes CYSP-to-SKEL reconstruction as experimental and limited to SD/playable units. Do not assume full unit/enemy support. Do not silently expand scope.

## Evidence and inputs

Read only the minimum legacy files needed for independent analysis:
- ImaterialC/priconne-asset-extractor/src/cysp2skel.py
- src/dataminer.py
- src/asset_bundle.py and src/files/bundle_file.py for CYSP discovery/extraction
- src/mdb.py for read-only schema expectations
- example.py for the historical download sequence

Do not copy the old implementation wholesale. It contains static class-level caches and assumptions that may leak across MasterDB instances or units. Replace them with instance-scoped state and explicit validated inputs.

Use:
- already verified local CYSP TextAssets extracted by Phase 3B and preserved byte-for-byte;
- active MasterDB through Phase 2A read-only lease;
- unit mapping from unit_data and unit_enemy_data only when schema columns exist and pass introspection.

PAE's historic flow references shared CYSP base assets, class-common battle data and unit-specific battle data. These patterns are hypotheses to validate against actual local files, not hardcoded proof. Verify naming, chunk layouts and required components before enabling a build.

## Build request and user flow

The builder accepts an explicit numeric unit ID. GUI action appears only for eligible unit context and is labeled experimental. CLI:
- kyouka spine inspect --unit-id ID
- kyouka spine build --unit-id ID [--dry-run]

Dry-run lists required CYSP files, discovered files, missing files, MasterDB mapping and final target path. Build refuses when required inputs are absent or mapping is ambiguous. It must not silently emit a partial or corrupt .skel.

## Binary assembly and output

Port/reimplement the CYSP binary reader and chunk assembler with explicit bounds checks:
- validate minimum header size;
- parse varints safely, with maximum length and overflow checks;
- verify count-derived offsets stay within file bounds;
- validate component signatures/layout consistency before concatenating;
- validate animation count encoding and range before writing;
- use deterministic component ordering;
- keep all buffers local to one build request;
- never retain class-level DB/unit/file caches across builds.

Build output into a unique same-volume temporary file, validate it, then atomically publish to an owner-configured Spine output directory. Never modify CYSP inputs, MasterDB or source bundles. Existing output conflict policy must compare content hash and never overwrite a different result silently.

## Evidence and acceptance gates

Owner must provide/identify local golden cases and expected PAE outputs. Do not commit copyrighted CYSP or SKEL assets to Git. Tests use synthetic binary fixtures for parser boundaries and owner-local ignored fixtures for golden parity.

Minimum compatibility gate:
- at least one ordinary supported playable SD unit;
- a second supported playable unit with a different class/motion path;
- one edge case with missing optional component or no mapping;
- enemy support is tested and enabled only if actual evidence validates it.

Compare produced bytes against trusted legacy PAE output where deterministic; if output is non-deterministic, define a structural validation contract and explain the difference. Report unsupported units explicitly.

## Tests and release

Varint boundaries, truncation, invalid header, count overflow, invalid offsets, missing file, ambiguous unit mapping, static-cache regression, two consecutive builds from different DB instances, deterministic order, output atomicity, same/different hash conflict, golden parity and no mutation of source data.

Phase 7 ships separately as v2.1.0 only after all local golden gates pass. If owner fixtures/reference output are unavailable, leave feature implementation BLOCKED and retain this specification; never claim parity.
