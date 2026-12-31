# R3 Audit Reconciliation — v1.4 to v1.5

## Adopted

- v1.4 was a patch stack; v1.5 replaces it with one authoritative body per document.
- Split Phase 2 into 2A (MasterDB/updater) and 2B (FTS/resolver/annotator).
- Split Phase 3 into 3A (downloader/preflight/handoff) and 3B (Unity operations/runner).
- Give Phase 5B explicit ownership of P0 toolbar, three search scopes, Smart Views, Raw CDN Path, Include DB-only, queue and export.
- Add AppServices as the composition root for CLI and GUI.
- Add ADV round-trip verification metadata, FTS TABLE_TO_RULES dispatch, lookup_sql plus bulk scan_sql, safe labels, and indexes for selection/reindex.
- Make SelectionSpec collections immutable; make acknowledgement opt-in only.
- Add deferred GUI close that automatically completes after the last worker finishes, plus dependency injection for tests.
- Add direct gui_entry.py and cli_entry.py; keep GUI logging safe when streams are None.
- Keep Unity fallback version configurable.
- Document queue restart/resume and snapshot growth; retention pruning is not silently introduced.

## Modified rather than copied verbatim

- **Asset class vs tree group:** use explicit config rules. Do not equate all Textures & UI tree members with the texture object class. unit_chara_name and event_shiori_teaser stay other pending object evidence. Their tree grouping can still be useful.
- **Texture prefixes:** explicit texture class for bg paths, verified item/equipment icon paths and story still/spine-still paths. Do not add a unit-icon path rule without a matching live path/object evidence check. a/storydata_<numeric-id>.unity3d is story. a/unit_chara_name and event_shiori_teaser remain other pending Unity type evidence. Remove unverified a/icon_unit alias.
- **Composition root:** AppServices is the one facade passed to CLI and MainWindow; do not inject/wire several independent DB/service constructors into both front ends.
- **Phase 6 integration:** Phase 3B provides converter registry; Phase 6 registers movie/audio handlers through AppServices. No low-level runner rewrite.
- **Raw DB export:** add export-db command and GUI action; no arbitrary SQL string or query DSL. Table/column identifiers are allowlisted and values parameterized.
- **Story round-trip:** write readable output even when verification is false; record roundtrip_ok and warning. Never alter RAW source.

## Rejected or corrected

### Resolver status summary in R3Qwen

The fetched KAE main source table at commit 19a30be830a5a9d926762c2a7fca0183ad4edbe1 lists UNIT-01, UNIT-02, EVENT-02, VISUAL-01 and ITEM-01 as VERIFIED; EVENT-01, STORY-04, SKILL-01 and DIALOGUE-01 are DISABLED; STORY-01/02/03 are VERIFIED; DATE-01 is VERIFIED with CDN Pattern N/A. R3Qwen's status summary conflicts with that table and is rejected. The source table wins, and runtime parity is dynamic.

### Phase 0c

Phase 0c is not part of normal implementation. If the owner wants new resolver mappings later, run a separate evidence probe, update the source table with proof, then add a matching binding. Do not invent mappings during Phase 2.

## Evidence limits

- Legacy PAE bg2 fixture proves a/bg_* paths; it does not prove every bundle is a particular Unity image object.
- Legacy PAE unit2 fixture proves a/unit_chara_name_* path; it does not prove Texture2D/Sprite type.
- Phase 0 exact story still paths support the two still prefixes; they do not make all storydata2 rows textures.
- No inspected PAE still2 fixture; do not infer class from manifest name alone.
- Queue persistence is out of scope. Resume uses .part, local inventory and re-selection.
- Snapshot history is retained in v1.5. Phase 1B reports rows and approximate MB per snapshot; retention is an owner decision.
