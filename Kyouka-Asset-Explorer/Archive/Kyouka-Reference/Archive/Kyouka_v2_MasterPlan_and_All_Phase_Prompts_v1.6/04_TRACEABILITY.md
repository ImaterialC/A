# v1.6 Requirement and Phase Traceability

| Requirement | Owning session | Main modules / proof |
|---|---|---|
| Archive, package scaffold, pure codec | 1A | preflight, pyproject, entrypoints, story_codec, characterization tests, tracked-only cleanup |
| StateStore, CDN catalog/tree/config/selection | 1B | generic writer API, WAL mode, indexed tree_group, immutable SelectionSpec/JobSpec, Interface Ledger |
| MasterDB leases/updater | 2A | WAL-aware reader, close lifecycle, first-run no-DB behavior, staged DELETE-journal promotion |
| FTS5/resolver/context | 2B | metadata UNINDEXED, dynamic resolver parity, story padding, corrected TABLE_TO_RULES, safe query cancellation |
| Downloader/preflight/RAW handoff | 3A | path validation, Content-Range validation, dual-drive reserve, MD5, conflict-aware handoff |
| Unity extract/convert/runner | 3B | surrogateescape, CYSP raw TextAsset preservation, atomic staging, parent downloads + child process decode |
| CDN/DB delta | 4 | independent baselines, NULL-safe PK diff, no-PK multiplicity, exact acknowledgement |
| Composition root/CLI | 5A | complete AppServices facade, media flags, --no-convert, no-MasterDB operation |
| GUI shell/catalog | 5B-1 | Convert toggle, Audio/Video lamps, splash, app icon, Kyouka theme, About/Support, Qt worker lifecycle |
| Context/search/Delta/Settings/export UI | 5B-2 | P0 Catalog/DB→CDN, P1 local-only Extracted, provenance, tool paths and status |
| Media/package/release | 6 | UsmToolkit/vgmstream adapters, fail-soft behavior, PyInstaller smoke, notices, v2.0.0 |
| Optional Spine builder | 7 (P2) | CYSP evidence gate, unit mapping, binary builder, golden parity and v2.1.0 |

## Cross-phase owners

- Archive/pre-cleanup evidence and pure codec: Phase 1A.
- StateStore DDL, writer queue and generic transaction API: Phase 1B only.
- Selection/job construction and final effective stop_at: Phase 1B only.
- MasterDB active path and leases: Phase 2A only.
- FTS/resolver runtime and context: Phase 2B only.
- Unity process workers and output staging: Phase 3B only; no DB writes in child workers.
- Delta eligibility: Phase 4; final JobSpec construction remains Phase 1B.
- Composition root and all UI-facing service methods: Phase 5A AppServices.
- UI lifecycle/layout and product branding: Phase 5B-1; Phase 5B-2 cannot redesign the shell.
- Media adapters and tool probes: Phase 6; do not rewrite PipelineRunner internals.
- Spine builder: isolated Phase 7 extension; no core pipeline changes without a separate owner-approved change.
