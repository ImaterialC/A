# Kyouka Asset Explorer v2 — Master Plan (v1.7)

## Product definition

Kyouka v2 is a Windows desktop datamine, asset discovery, delta tracking and context explorer for Princess Connect! Re:Dive JP. It replaces overlapping legacy Kyouka v1 workflows and removes manual code editing from datamine operations.

Priority: story/subtitle/text first; textures and UI assets second; movies/audio strictly opt-in. These are discovery priorities, not permission to replace original-source CDN mining with database exports.\n\n## Non-negotiable mission\n\nKyouka must discover, download, verify and extract original game resources from the CDN for translator asset-swap work. MasterDB supplies search clues and context only; it is not a substitute for the source resource. A missing filename match is an unresolved discovery problem, not proof that the resource is absent. Follow `00_CORE_MISSION_CDN_MINING.md` in every phase.

## Product boundary

Kyouka owns:
- CDN discovery and catalog sync across every manifest returned by the active base manifest index;
- deterministic Catalog Tree and Raw CDN Path view;
- DB-backed context and developer glossary;
- independent CDN and MasterDB delta tracking;
- two-hash validated download and content-addressed RAW cache;
- raw Unity extraction, readable ADV conversion and local extracted-text indexing;
- read-only MasterDB search and export;
- conflict-safe RAW handoff to Misora;
- optional external Movie/Audio adapters.

Misora-Editor owns .unity3d story editing, translation workflow and in-place bundle repacking.

Misora's documented workflow opens a .unity3d file directly using the file dialog, command-line file path or drag/drop. Kyouka therefore exports to a configurable handoff root, preserving the CDN logical relative path and exact basename. Do not invent a Misora watch folder or implicit import protocol.

Kyouka does not translate, patch or reinject MasterDB. Responsibility for any external MasterDB translation/patch workflow is intentionally unassigned by this v2 plan; do not claim Misora owns it.

## Prior-art policy

Three repositories are audit inputs, not equally trusted implementation sources:
1. Kyouka-Asset-Explorer: product intent, glossary, ADV codec and existing decisions.
2. priconne-asset-extractor: proven two-hash URL construction, Unity 6/UnityPy reference and experimental CYSP builder.
3. PriconneAssetExtractor/NewDataMiner: manifest index/search, MasterDB update discovery, cross-reference ideas and converter examples.

Prior art is classified KEEP, PORT, HARDEN or DROP in 07_PRIOR_ART_OVERLAP_MATRIX.md. Nothing is ported without source inspection and tests. Do not treat NewDataMiner's Possible/Confirmed labels as verified resolver evidence.

## Locked priorities

| Priority | Capability | Contract |
|---|---|---|
| P0 | Phase 0 evidence gate | Mandatory three-repository audit and live format verification before code |
| P0 | Full CDN catalog | Discover manifests from the live index; retain unclassified manifests rather than silently omitting them |
| P0 | Tree and selection | Manifest-based deterministic Tree, path rules, Raw CDN Path, SQL-backed selection and dry-run |
| P0 | Context | Provenance-tagged MasterDB / glossary / manifest / Unity context |
| P0 | Search | Catalog and DB → CDN |
| P0 | MasterDB | Read-only context, safe updater, history and independent delta |
| P0 | Pipeline | Download → extract → convert, Convert toggle, offline reprocess and RAW handoff |
| P0 | GUI product shell | Kyouka theme, splash, icon, About/Support, Convert toggle and tool lamps |
| P1 | Raw DB export | CSV, JSON and INSERT-only SQL; no translation columns or reinjection |
| P1 | Build Local Story/Subtitle Text Index | Explicit opt-in preset, only after Phase 0 measures size and owner approves |
| P1 | Extracted Search | Local downloaded/decoded story, subtitle and text only |
| P1 | BepInEx guard | Read-only exact-identity duplicate detection |
| P1 | Minimal CLI | sync, delta report, fetch and export-db over AppServices |
| P2 | Media conversion | Opt-in USM and ACB/AWB conversion through external tools |
| P2 / Phase 7 | Spine Skeleton Builder | Experimental CYSP assembly into .skel, isolated after core release |

## Manifest and checksum contract

Manifest parsing uses the five-field-or-more row structure observed by PAE and NewDataMiner: logical path, 32-hex candidate checksum, 16-hex candidate URL hash, group and size. The two values are preserved separately.

The candidate URL hash is the value used by PAE and NewDataMiner to build CDN pool URLs. The 32-hex candidate is expected to be MD5, but the v2 implementation must not declare it verified until Phase 0 successfully downloads and checks one sample per pool (AssetBundles, Movie and Sound). If any pool has a different verified rule, record that pool-specific policy explicitly. If checksum semantics cannot be established, that pool's downloader remains BLOCKED rather than pretending size-only validation is integrity verification.

## Catalog Tree vs Smart Views

- Catalog Tree structure comes from the active CDN manifest names and deterministic path prefix rules.
- Raw CDN Path is a separate tree view built from logical path segments.
- DB-assisted categories such as Main Story, Bond, Event or Side Story are Smart Views; they never re-parent Catalog Tree nodes.
- Unknown/unmapped manifests remain visible under an Other / Unclassified group.
- Each label or relationship carries provenance: DATABASE, GLOSSARY, CDN_MANIFEST, UNITY_METADATA, USER_OVERRIDE or UNKNOWN.

## Search and text subset

Catalog and DB → CDN are P0. DB → CDN uses exact, evidence-backed rules and active-manifest verification. Heuristic substring results may be shown as POSSIBLE, but are never promoted to VERIFIED and never queueable.

Build Local Story/Subtitle Text Index is a separately triggered P1 preset. Phase 0 measures total item count and bytes for the verified story and subtitle-bearing subset. The owner approves or parks it based on that measurement. It does not turn Kyouka into a global server-side content search tool; CDN discovery and local inspection of downloaded resources remain core requirements.

## Pipeline and Convert toggle

The standard per-job stages remain download, extract and convert.
- Default stop-stage is configured by asset class.
- GUI checkbox Convert after extraction and CLI flag --no-convert cap eligible jobs at extract.
- The toggle never skips download or extraction.
- Movie/Sound require separate explicit opt-in. Convert never opts into media.
- Final effective stop_at is frozen into JobSpec before queue submission.

## External media tools

Show independent Audio/vgmstream and Video/UsmToolkit status lamps. If the configured video workflow requires ffmpeg, its status is included in Video readiness. External binaries are user-supplied, never bundled or auto-downloaded. Missing tools preserve RAW cache and produce a retryable status.

## Visual design

Use Kyouka-Reference beta/KyoukaV.jpg as the palette source, About.jpg and support.jpg as dialog layout references, and temporary artwork/icon assets from Misora-Editor/assets. Reimplement the splash as a native Qt component; do not import Misora's Tkinter splash. Sample and record actual color tokens during Phase 5B-1.

## Architecture

Python 3.12; PySide6; UnityPy 1.25.x; SQLite StateStore with a single writer queue and tracked readers; WAL-aware read-only MasterDB leases; FTS5 trigram; pure stdlib ADV codec; strict filesystem path validation; atomic output publication; parent/ThreadPool download and child ProcessPool Unity decoding.

AppServices is the single composition root for CLI and GUI. UI layers never access low-level database or pipeline modules directly.

## Explicit non-goals

No translation/CAT, MasterDB patching/reinjection, bundle repacking in Kyouka, BepInEx redirect/rename, server-side content inspection inside undownloaded bundles (CDN discovery, download and local inspection remain required), deep Unity-object delta, OCR or query DSL. The experimental CYSP-to-Spine work is isolated in optional Phase 7 and is not a core v2.0.0 release gate.
