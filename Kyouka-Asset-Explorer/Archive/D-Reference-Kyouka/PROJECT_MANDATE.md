# Misora-Reference — Project Mandate

## Mission

Provide a trustworthy, low-friction evidence base for AI-assisted development of Misora Editor. The workspace must let an AI join mid-meeting, understand the current task, see what evidence exists, identify what remains uncertain, and continue without relying on hidden chat history.

## Two repositories, two responsibilities

- **Misora-Editor:** production application source, tests, permanent architecture invariants, current defect state, and release readiness.
- **Misora-Reference:** source archives, legacy tools, extracted reference inventory, research, debate reports, user findings, decisions, implementation plans, and meeting history.

Never treat a Reference document as proof that a feature is implemented in Misora Editor. Verify the target repository's current source and tests.

## Current target: Datamine plugin research

The intended new capability is a Misora Editor plugin for **text-oriented datamining and MV (music video / movie) subtitle data**. The precise boundaries are candidates for research, not approved implementation requirements yet.

Candidate areas to investigate:

1. Text-bearing records in `master.db` (story metadata, character data, UI text, skills, profiles, glossary, and other text columns).
2. Text extracted from Unity AssetBundle `TextAsset` objects, including ADV/story scripts.
3. MV/cutscene subtitle records stored in Unity assets (the field structure, object type, timing semantics, identity, and write-back path must be verified from real files).
4. Manifest/resource discovery and mapping between metadata, bundles, and subtitle assets.
5. Search, filter, preview, export, translation workflow, and safe repack/write-back options.

Do not presume all candidate areas belong in the first release. Do not presume `.usm` video files themselves contain the editable subtitle records. Inspect actual asset structures and source implementations.

## Stabilization gate before plugin implementation

The owner has said that Misora Editor still has unresolved bugs and core features that have not yet been implemented. Therefore the first engineering review must independently establish:

- Current repository commit, branch, version, and reproducible test baseline.
- Confirmed, conditional, and user-reported unresolved bugs.
- Core features that are required but not yet implemented.
- Existing regressions, architectural constraints, and risky code areas.
- Which defects/features block the Datamine plugin and which can safely be developed in parallel.

Do not start plugin coding merely because a legacy prototype exists. Phase 3 must recommend a dependency-aware sequence that addresses blockers first.

## Non-goals for the initial council

- Do not rewrite the whole editor.
- Do not implement a generic all-asset extractor for images, audio, 3D models, and videos unless evidence shows a dependency for text/subtitle support.
- Do not add paid API automation or credentials.
- Do not download or redistribute game databases/assets.
- Do not merge legacy toolchains before their provenance, dependencies, tests, and behavior are mapped.

## Definition of a good outcome

- Every reported bug/feature has a stable ID, evidence, status, owner, and disposition.
- Every relevant source file has an inventory record and provenance.
- Unverified claims remain unverified.
- All active AI reviewers use the same evidence snapshot in Phases 1–4.
- Phase 2.5 proves that no findings have been silently dropped.
- Phase 3 produces bounded, testable implementation slices.
- Phase 4 records actual Antigravity results without rewriting history.
