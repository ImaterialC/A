# Kyouka Asset Explorer v2 — Execution Package v1.7

**Specification release:** v1.7  
**Target:** ImaterialC/Kyouka-Asset-Explorer  
**Runtime:** Windows x64, Python 3.12, UnityPy 1.25.x, PySide6  
**Status:** Planning candidate. Phase 0 evidence gate is mandatory before any implementation or destructive cleanup.

v1.7 supersedes v1.6 as the active planning package. v1.6 remains unchanged as historical reference. Do not mix prompts or annexes between releases. Phase contracts that did not need R5 changes are carried forward from v1.6 without functional changes; their headers are refreshed to v1.7 so the package version remains unambiguous.

## Mandatory product invariant\n\nBefore any phase, every AI must read [`00_CORE_MISSION_CDN_MINING.md`](00_CORE_MISSION_CDN_MINING.md). Kyouka's goal is original-source CDN mining for translator asset-swap work. MasterDB may guide discovery but never replaces CDN discovery, download, verification or extraction. This invariant applies to every prompt and phase.\n\n## 1. Why v1.7 exists

R5 exposed a missing prior-art source: ImaterialC/PriconneAssetExtractor/NewDataMiner. It also identified a critical two-hash manifest verification question and a conflict between legacy Kyouka and PAE story path templates.

v1.7 adds a mandatory read-only Phase 0 to audit three codebases and validate live evidence before Phase 1A. This is not optional documentation work. No production code, cleanup or DB replacement may begin until Phase 0 is accepted by the owner.

## 2. Mandatory Phase 0 gate

Phase 0 is read-only and runs before Phase 1A:
- Audit Kyouka-Asset-Explorer, priconne-asset-extractor and PriconneAssetExtractor/NewDataMiner.
- Verify current manifest row fields and actual download URL construction.
- Download one safe sample from AssetBundles, Movie and Sound; check file size and candidate checksum against manifest fields.
- Resolve live story path templates and identify actual subtitle-bearing bundle/object types.
- Probe roboninon.win HEAD headers and validate updater protocol assumptions.
- Verify candidate resolver SQL/columns/relationships against the actual MasterDB and active manifest.
- Measure the story/subtitle text subset before approving the optional P1 local text-index preset.
- Verify Misora's actual direct-open workflow, local backup ZIP and archive tag.
- Produce evidence and a KEEP / PORT / HARDEN / DROP overlap matrix.

**Phase 0 may not scaffold the application, edit production modules, delete files, create/move tags, rewrite history or replace master.db.** Any failed P0 probe yields BLOCKED for the affected capability and a precise evidence report. The owner reviews the Phase 0 G8 report before authorizing Phase 1A.

## 3. Owner preflight — facts already checked remotely

The KAE remote tag legacy-v1-archive already exists as annotated tag object daf8ac17358c4e64d82e699be1a115a04a8c7ac7, pointing to commit 089f8aa98ccb5508b2c64497b1aff16950dee289. Verify its tree and preserve it. Never create, move or retag it.

On the owner machine, still verify:
- D:/Kyouka-Asset-Explorer_ARCHIVE_2026-11-30.zip exists and ZipFile.testzip() returns None.
- git status --ignored --short shows no user data inside planned cleanup paths.
- Local master.db header and actual WAL/SHM sidecar state are understood before any cleanup.
- KAE HEAD and all local changes are recorded.

The remote repository cannot prove the owner's local ZIP or working tree.

## 4. Session order after Phase 0 approval

| Order | Session | Scope |
|---:|---|---|
| 0 | Phase 0 | Read-only prior-art audit, live evidence and owner approval |
| 1 | Phase 1A | Archive safety, scaffold, pure ADV codec, tracked-only cleanup |
| 2 | Phase 1B | StateStore, full discovered CDN manifest catalog, configuration, selection |
| 3 | Phase 2A | MasterDB reader leases, WAL-safe reads and updater |
| 4 | Phase 2B | FTS5, strict evidence-backed resolver and context |
| 5 | Phase 3A | Two-hash downloader, path safety, disk preflight and RAW handoff |
| 6 | Phase 3B | Unity extraction/conversion, atomic outputs and isolated runner |
| 7 | Phase 4 | CDN/DB delta and reports |
| 8 | Phase 5A | AppServices facade, P1 utilities and CLI |
| 9 | Phase 5B-1 | GUI, Convert control, tool lamps, splash, theme, About/Support |
| 10 | Phase 5B-2 | Context, Catalog/DB→CDN/Extracted search, Delta and settings |
| 11 | Phase 6 | Optional media adapters, packaging and core v2.0.0 release |
| Optional 12 | Phase 7 | Experimental CYSP → Spine .skel builder; separate v2.1.0 |

Never advance while the previous G8 is BLOCKED or required tests remain unrun. Phase 7 never blocks the core v2.0.0 release.

## 5. Product boundaries and owner decisions

- Kyouka remains a text-first datamine/catalog/context explorer. Misora-Editor remains the .unity3d story editor and repacker.
- Catalog Tree is determined by official manifest identity and deterministic path rules. MasterDB never re-parents the tree; DB-derived Main/Bond/Event groupings are separate Smart Views.
- Catalog and DB→CDN search are P0. Local Extracted text search is P1.
- A Build Local Story/Subtitle Text Index preset is P1 and opt-in only after Phase 0 measures its exact scope and the owner approves it. It searches only downloaded, locally extracted text.
- Raw DB export remains read-only. MasterDB translation patching/reinjection is outside Kyouka v2; v1.7 does not assume Misora owns that work.
- Misora currently supports opening a .unity3d file directly (file dialog, command-line path or drag/drop). Kyouka handoff therefore exports verified RAW bundles to a configurable folder, mirrors the CDN logical relative path and preserves the original basename. It does not invent an undocumented Misora auto-import folder or rename assets.
- Convert after extraction is a distinct job-planning toggle. Disabling it caps eligible jobs at extract; it never skips download/extraction or implicitly opts into Movie/Sound.
- Audio/vgmstream and Video/UsmToolkit status indicators remain P0 GUI. External binaries are user-supplied.
- CYSP → Spine .skel remains isolated optional Phase 7/P2.

## 6. Runtime and token discipline

Python 3.12 remains the exact pinned runtime for reproducibility; do not broaden the supported interpreter matrix just to claim compatibility. Use setuptools src layout, PySide6, UnityPy 1.25.x, SQLite StateStore, a single writer queue, tracked readers and ProcessPool isolation for Unity work.

Each implementation session reads `00_CORE_MISSION_CDN_MINING.md`, then loads Core Rules, its own annex, its own prompt and the previous G8 summary. Phase 5A onward also reads docs/build/INTERFACE_LEDGER.md (maximum 120 lines). Do not load full legacy scripts or unrelated phase documents unless the annex explicitly permits a read-only source check.

## 7. Package contents

- 00_README.md — release gate and execution order
- 01_MASTER_PLAN.md — product definition and boundaries
- 02_PHASE0_EVIDENCE.md — prior-art findings and evidence still requiring live proof
- 00_CORE_MISSION_CDN_MINING.md — mandatory product mission and CDN-first invariant\n- 03_CORE_RULES.md — global safety and architecture
- 04_TRACEABILITY.md — requirement-to-phase map
- 05_R4_RECONCILIATION.md — preserved R4 decisions
- 06_R5_RECONCILIATION.md — adopted, modified and rejected R5 findings
- 07_PRIOR_ART_OVERLAP_MATRIX.md — evidence-based KEEP / PORT / HARDEN / DROP map
- annexes/ — phase contracts, including mandatory Phase 0 and optional Phase 7
- prompts/ — phase-specific executor prompts

v1.6 and earlier packages remain untouched.
