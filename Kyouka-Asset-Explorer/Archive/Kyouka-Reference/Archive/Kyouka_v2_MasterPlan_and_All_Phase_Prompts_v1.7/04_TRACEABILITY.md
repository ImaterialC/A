# v1.7 Requirement and Phase Traceability

| Requirement | Owner phase | Evidence / acceptance |
|---|---|---|
| Three-repo prior-art audit | Phase 0 | Overlap matrix, KEEP/PORT/HARDEN/DROP and source limitations |
| Manifest schema and two-hash semantics | Phase 0 | One verified sample per pool; exact URL, size and checksum result |
| Story/subtitle path discovery | Phase 0 | Live story path examples, zero-padding, subtitle object evidence |
| MasterDB updater and resolver verification | Phase 0 | HEAD probe, schema/table evidence, exact joins and manifest matches |
| Text subset size and P1 decision | Phase 0 | File count/bytes and owner approval or parked status |
| Misora handoff and archive preflight | Phase 0 | Direct-open workflow, tag/tree, local ZIP and working-tree report |
| Pure codec and safe scaffold | 1A | Byte characterization, source-preserving archive and tracked-only cleanup |
| StateStore, full manifest catalog and selection | 1B | Generic writer API, discovered manifest registry, indexes, immutable SelectionSpec |
| MasterDB updater | 2A | WAL-aware leases, staged DB validation, history and atomic replacement |
| FTS/resolver/context | 2B | Exact verified rules, zero-padding from Phase 0 evidence, strict VERIFIED/POSSIBLE |
| Downloader/preflight/handoff | 3A | Per-pool checksum policy, Content-Range, path safety and handoff conflict tests |
| Unity extraction/conversion | 3B | Live/synthetic byte behavior, subtitle/texture tests, atomic outputs and process isolation |
| CDN/DB delta | 4 | Snapshot history, acknowledgement and no-PK multiplicity |
| AppServices/CLI | 5A | Complete facade, Convert and media opt-in semantics, no-MasterDB behavior |
| GUI and branding | 5B-1 | Convert toggle, Audio/Video lamps, splash/theme/About/Support and Qt lifecycle |
| Context/search/Delta | 5B-2 | Catalog and DB→CDN P0; optional locally measured/approved Text Index P1 |
| Media/release | 6 | External tool adapters, PyInstaller onedir and core v2.0.0 |
| CYSP → Spine .skel | 7 optional | Local evidence and golden parity; separate v2.1.0 |

## Ownership locks

- Phase 0 owns evidence discovery only; it does not modify production code.
- Phase 1A owns package scaffold and pure ADV codec.
- Phase 1B owns StateStore DDL/writer lifecycle, full manifest catalog, configuration, tree/selection and JobSpec.
- Phase 2A owns MasterDB paths, reader leases and updater.
- Phase 2B owns FTS, resolver and context.
- Phase 3A owns downloader and raw handoff.
- Phase 3B owns Unity extraction/conversion and child process runner.
- Phase 4 owns delta calculation and reports.
- Phase 5A owns all AppServices API surfaces; GUI cannot edit services.py.
- Phase 5B-1 owns GUI shell, branding and worker lifecycle.
- Phase 5B-2 owns Context, Search, Delta, Settings and export UI.
- Phase 6 owns optional Movie/Audio adapters and packaging.
- Phase 7 is isolated and optional; it may not rewrite the core pipeline.
