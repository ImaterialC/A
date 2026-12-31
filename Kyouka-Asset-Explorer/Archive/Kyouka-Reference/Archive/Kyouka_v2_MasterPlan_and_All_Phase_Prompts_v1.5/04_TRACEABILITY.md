# v1.5 Requirement and Phase Traceability

| Requirement | Owning session | Main modules / proof |
|---|---|---|
| Archive, package scaffold, pure codec | 1A | pyproject, entrypoints, story_codec, tests, tracked-only cleanup |
| StateStore, CDN catalog/tree, immutable selection/jobs | 1B | state_store, version_finder, manifest, core/selection; query plan + scale tests |
| MasterDB leases and updater | 2A | master_db, updater; reader/exclusive/sidecar/archive tests |
| FTS5, resolver, context | 2B | fts_index, resolver, annotator; dynamic parity, TABLE_TO_RULES, bulk-scan tests |
| Downloader/preflight/RAW handoff | 3A | downloader, handoff; local HTTP/MD5 tests |
| Unity operations and runner | 3B | _unity_env, unity_ops, subtitle_ops, runner; surrogateescape/round-trip/crash tests |
| CDN/DB delta and reports | 4 | delta engine/jobs/reports, db_delta; NULL, cap and warning tests |
| Composition root/P1 utilities/CLI | 5A | services, extracted_fts, bepinex_guard, cli; orchestration/argparse tests |
| GUI shell and catalog | 5B-1 | main_window/workers/tree/table/queue; offscreen/deferred-close tests |
| Context/search/Delta/Settings/export UI | 5B-2 | context_drawer/delta_view/settings_dialog; DI/provenance/search tests |
| Optional media and packaging | 6 | media_ops/services registration/gui_entry/cli_entry/spec; mocked and frozen smoke |

## Cross-phase owners

- Selection/job construction: Phase 1B only.
- StateStore DDL and writer lifecycle: Phase 1B only.
- MasterDB active path and leases: Phase 2A only.
- FTS/resolver runtime and context: Phase 2B only.
- Unity process workers: Phase 3B only; no DB writes in process workers.
- Delta eligibility: Phase 4; final JobSpec remains Phase 1B.
- Composition root: Phase 5A AppServices; CLI/UI use it.
- UI lifecycle: Phase 5B-1; Phase 5B-2 cannot replace it.
- Media: Phase 6 converter registration through AppServices; no runner rewrite.
