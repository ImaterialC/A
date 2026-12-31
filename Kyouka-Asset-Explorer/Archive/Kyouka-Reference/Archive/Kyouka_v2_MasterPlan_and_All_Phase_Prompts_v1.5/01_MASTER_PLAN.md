# Kyouka Asset Explorer v2 — Master Plan (v1.5)

## Product definition

Kyouka v2 is a Windows desktop datamine, asset discovery, delta tracking and context explorer for Princess Connect! Re:Dive JP. It replaces overlapping legacy Kyouka v1 tools and removes manual code edits from the PAE workflow.

**Priority:** story/subtitle/text first; textures and UI assets second; movies/audio strictly opt-in.

## Product boundary

**Kyouka owns:** three-pool CDN catalog synchronization; deterministic folder navigation; DB-backed context and codename glossary; CDN/master.db delta tracking; verified download; raw extraction; readable ADV conversion; local extracted-text search; read-only DB export; RAW handoff.

**Misora-Editor owns:** translation, XUAT dictionary synchronization, story editing and in-place Unity bundle repacking.

**Handoff D1:** Kyouka copies only the original, unmodified RAW `.unity3d` bundle to the configured handoff directory, preserving the exact CDN basename. No renaming, patching or BepInEx redirection.

## Locked capabilities

| Priority | Capability | Scope |
|---|---|---|
| P0 | CDN catalog | AssetBundles (two-stage), Movie and Sound; 2-hash rows; snapshots |
| P0 | Folder tree and selection | Manifest groups, path-prefix subfolders, Raw CDN Path mode, SQL-backed selection, disk preflight |
| P0 | Context | First Seen / Last Content Change, local stage, glossary and evidence-backed DB resolution |
| P0 | Search | Catalog; DB → CDN; locally extracted text |
| P0 | MasterDB | Read-only access, safe update, history archive and independent DB delta |
| P0 | Pipeline | Download → extract → convert; stop-stage; offline reprocess; RAW handoff |
| P0 | Delta | Independent CDN/DB baselines; manual acknowledgement; reports |
| P1 | Raw DB export | CSV, JSON and INSERT-only SQL; no translation columns |
| P1 | Extracted text FTS | Story/subtitle/text already downloaded and decoded locally only |
| P1 | BepInEx badge | Read-only recursive exact-basename detection |
| P1 | Headless CLI | Sync, delta report, fetch and export-db |
| P2 | Media conversion | Optional USM demux/mux and ACB/AWB conversion; external tools not bundled |

## Architecture

Python 3.12; setuptools src package; PySide6 optional GUI; UnityPy 1.25.x with configurable Unity fallback (default `6000.0.58f2`); SQLite state store with one writer thread and tracked readers; read-only MasterDB with reader leases; FTS5 trigram; pure stdlib ADV codec; Windows-safe filesystem operations; ProcessPool isolation for native Unity decoding.

The dependency graph is acyclic: core → CDN/DB/context/delta/pipeline; AppServices composes those layers; CLI and UI depend on AppServices; low-level pipeline never imports db, delta, UI or PySide6.

## Evidence policy

The first seven-column table in `docs/audit/resolver-rule-table.md` is the resolver evidence source. Its SQL cells contain examples, not executable query templates. Only VERIFIED rules with concrete valid patterns and explicit Python bindings can emit CDN candidates. Unknown/malformed mappings produce diagnostics and no candidate.

Tree grouping and `asset_class` are separate. An asset can appear in Textures & UI based on manifest/tree group while remaining `other` until path/object evidence justifies a class.

## Explicit non-goals

No translation/CAT, DB reinjection, bundle repacking, BepInEx redirect/rename, search of content that has not been downloaded, OCR/query DSL or deep Unity-object diff. PAE `.cysp` to Spine `.skel` and `story_deserializer.py` remain parked pending separately verified design.
