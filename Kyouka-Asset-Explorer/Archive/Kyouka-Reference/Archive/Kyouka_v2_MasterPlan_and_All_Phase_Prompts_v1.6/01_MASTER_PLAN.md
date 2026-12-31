# Kyouka Asset Explorer v2 — Master Plan (v1.6)

## Product definition

Kyouka v2 is a Windows desktop datamine, asset discovery, delta tracking and context explorer for Princess Connect! Re:Dive JP. It replaces overlapping legacy Kyouka v1 tools and removes manual code edits from the old PAE workflow.

**Priority:** story/subtitle/text first; textures and UI assets second; movies/audio strictly opt-in.

## Product boundary

**Kyouka owns:** CDN catalog synchronization across AssetBundles, Movie and Sound; deterministic folder navigation; DB-backed context and developer glossary; CDN/master.db delta tracking; verified download; raw extraction; readable ADV conversion; locally extracted-text search; read-only DB export; RAW handoff; optional external media adapters.

**Misora-Editor owns:** translation, XUAT dictionary synchronization, story editing and in-place Unity bundle repacking.

**Handoff D1:** Kyouka copies only the original, unmodified RAW .unity3d bundle to the configured handoff directory, preserving its exact CDN basename. No renaming, patching or BepInEx redirection.

## Locked capabilities and priority

| Priority | Capability | Scope |
|---|---|---|
| P0 | CDN catalog | AssetBundles (two-stage), Movie and Sound; MD5 + URL-hash rows; snapshots |
| P0 | Folder tree and selection | Manifest groups, path-prefix subfolders, Raw CDN Path mode, SQL-backed selection, disk preflight |
| P0 | Context | First Seen / Last Content Change, local stage, glossary and evidence-backed DB resolution |
| P0 | Search | Catalog and DB → CDN; these locate assets and contexts, not arbitrary remote bundle contents |
| P0 | MasterDB | Read-only access, safe update, history archive and independent DB delta |
| P0 | Pipeline | Download → extract → convert; explicit Convert toggle; stop-stage; offline reprocess; RAW handoff |
| P0 | GUI usability | Convert control, tool-status lamps, About/Support, Kyouka theme, splash and application icon |
| P1 | Extracted text FTS | Story/subtitle/text already downloaded and decoded locally only |
| P1 | Raw DB export | CSV, JSON and INSERT-only SQL; no translation columns |
| P1 | BepInEx badge | Read-only recursive exact-basename detection |
| P1 | Headless CLI | Sync, delta report, fetch and export-db |
| P2 | Media conversion | Optional USM and ACB/AWB conversion; external tools not bundled |
| P2 / Phase 7 | Spine Skeleton Builder | Experimental local CYSP assembly into .skel by selected unit ID; separate post-core extension |

## Convert behavior

- The effective stage remains one of download, extract or convert; no second competing pipeline state is introduced.
- Default behavior comes from per-class pipeline.default_stop_at.
- GUI checkbox **Convert after extraction** and CLI --no-convert cap a job that would reach convert at extract. They never skip download or extraction.
- Explicit --stop-at download or --stop-at extract remains an earlier stage cutoff. Explicit --stop-at convert requests conversion for eligible classes.
- Movie/Sound selection remains a separate explicit opt-in. A checked Convert toggle never opts the user into media downloads.
- JobSpec stores the final effective stop_at, so queued work is deterministic and the runner has no hidden GUI-only policy.

## External tool status

The GUI exposes separate Audio and Video status lamps:
- Audio: configured vgmstream executable.
- Video: configured UsmToolkit executable and any required ffmpeg dependency.

States are Ready, Missing, Unverified or Error. Merely finding a file is not enough to claim Ready. No conversion is launched during startup probing. Missing tools never destroy or replace RAW cache files.

## Visual direction

Use the user's references as source of truth:
- Kyouka palette: Kyouka-Reference/beta/KyoukaV.jpg
- About dialog: Kyouka-Reference/beta/About.jpg
- Support dialog: Kyouka-Reference/beta/support.jpg
- Temporary splash and icon assets: ImaterialC/Misora-Editor/assets

Copy appropriate temporary artwork and generic UI icons during Phase 5B-1. Do not port the Tkinter splash implementation into the PySide6 application. Reimplement the visual behavior with Qt. Derive actual color tokens from KyoukaV.jpg; do not invent hex values from the filename or memory.

## Architecture

Python 3.12; setuptools src package; PySide6 GUI; UnityPy 1.25.x with configurable Unity fallback; SQLite StateStore with one writer queue and tracked readers; read-only MasterDB with reader leases; FTS5 trigram; pure stdlib ADV codec; Windows-safe filesystem operations; ProcessPool isolation for native Unity decoding.

The dependency graph is acyclic: core → CDN/DB/context/delta/pipeline; AppServices composes those layers; CLI and UI depend on AppServices; low-level pipeline never imports db, delta, UI or PySide6.

StateStore DDL and lifecycle are owned by Phase 1B. All later writers use its public generic transaction API; no phase opens an independent write connection.

## Evidence policy

The first seven-column table in docs/audit/resolver-rule-table.md is the resolver evidence source. Its SQL cells are examples, not executable query templates. Only VERIFIED rules with concrete valid patterns and explicit Python bindings can emit CDN candidates. Unknown/malformed mappings produce diagnostics and no candidate.

Tree grouping and asset_class are separate. A Textures & UI group member is not automatically a texture object.

## Explicit non-goals

No translation/CAT, DB reinjection, bundle repacking, BepInEx redirect/rename, content search inside undownloaded bundles, OCR, query DSL or deep Unity-object delta. Legacy story byte-to-JSON deserialization remains CUT. The optional Phase 7 Spine builder is the only planned post-core exception for the experimental PAE CYSP reconstruction workflow.
