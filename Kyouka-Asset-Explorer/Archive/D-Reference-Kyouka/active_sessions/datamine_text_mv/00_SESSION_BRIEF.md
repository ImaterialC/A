# Session Brief — Misora Editor Readiness & Text/MV Datamine

**Session ID:** `DATAMINE-TEXT-MV-001`  
**Status:** OPEN · Phase 0 onboarding  
**Reference snapshot:** `39c8723a9baa60c927442b57db6c84b219af36c5` (reset snapshot; update if main has advanced)  
**Target application:** https://github.com/ImaterialC/Misora-Editor  
**Reference workspace:** https://github.com/ImaterialC/Misora-Reference

## Owner goal

Rebuild a clean, verifiable engineering process before developing a Datamine plugin for Misora Editor. The desired plugin concerns text datamining and MV/movie subtitle text, not a broad general-purpose visual/audio asset editor.

## Why this session exists

The owner reports that Misora Editor still has unresolved bugs and important core features that have not yet been implemented. Previous plans risked starting Datamine integration before the editor's true readiness and before the legacy source code was fully inventoried.

## Questions this session must resolve

1. What are the current, verified Misora Editor defects and unfinished core requirements?
2. Which ones block the Datamine plugin, and which can be safely deferred?
3. What programs, modules, converters, database tools, and workflows are actually present in the source archive?
4. Which files are duplicate copies, forks, or later versions? What is the provenance and canonical source for each?
5. What source components are relevant to text database search, Unity TextAsset/ADV scripts, and MV subtitle records?
6. What does the actual MV subtitle data structure look like, including object type, field names, timing, identity, and safe repack verification?
7. What is the smallest safe roadmap to a useful plugin?

## Scope candidates (not approved requirements)

- Read-only metadata/text search from a user-supplied local `master.db`.
- Discovery of relevant assets through local manifests and/or local game cache.
- Extract text from Unity `TextAsset` story scripts.
- Extract MV/movie subtitle text from the actual Unity asset structure that stores it.
- Export structured editable text while preserving command IDs, record IDs, timing, order, whitespace, Unicode, and unknown fields where required.
- Safe preview, validation, and repack/write-back to a new output bundle, never overwrite the original by default.
- Mapping IDs, story metadata, bundle paths, subtitle assets, and localization records.

The council must determine which items are truly needed for the first release. Do not assume all should be implemented.

## Out of scope unless the owner reopens scope

Image/texture extraction, Spine editing, audio extraction, general movie transcoding, 3D assets, complete game downloader, automatic online `master.db` updater, paid API integration, and generic XUAT tooling unrelated to text/MV subtitle requirements.

## Phase 1 independence rule

AI reviewers receive this brief and the verified common evidence snapshot. Do not show them other AI reports or `02_OWNER_FINDINGS_INBOX.md` until Phase 2. The owner may provide the goal and known project boundaries, but withholds manually collected bug observations until Phase 2 to reduce anchoring.

## Completion target

Produce a complete, non-duplicated, evidence-backed bug/feature ledger, then a dependency-aware Antigravity implementation plan. No coding before Phase 4.
