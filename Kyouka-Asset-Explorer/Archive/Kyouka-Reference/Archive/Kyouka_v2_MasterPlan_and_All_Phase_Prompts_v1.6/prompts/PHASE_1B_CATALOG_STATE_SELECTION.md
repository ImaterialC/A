# CODEX PROMPT — PHASE 1B: StateStore, Catalog, Configuration and Selection

**Prerequisite:** Phase 1A G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_1B.md, this prompt and Phase 1A G8 only.

**Allowed files:** src/kyouka/core/*; src/kyouka/cdn/version_finder.py and manifest.py; src/kyouka/context/glossary.py; config/settings.default.json, tree_rules.json and presets.json; docs/build/INTERFACE_LEDGER.md; tests/test_phase1_*.py and architecture/CUT tests. Do not edit db, pipeline, delta, CLI, services or UI.

## Tasks

1. Implement resource/runtime paths, settings deep merge and glossary reader.
2. Define all Phase 1B canonical JSON files from the annex; Phase 1A's glossary schema remains authoritative.
3. Implement the full StateStore DDL, indexes, generic writer-thread API and exact close sequence.
4. Add local_inventory error_code/detail and FTS metadata UNINDEXED columns exactly as specified. Do not leave unused metadata columns.
5. Implement version discovery with verified base manifest and bounded +100 forward probe. Keep step configurable and 403 semantics evidence-gated.
6. Implement 3-pool catalog sync, manifest prefix normalization, two-hash parsing, deterministic dedupe and atomic snapshots.
7. Store tree_group and tree_subfolder independently from asset_class; build dynamic navigation data.
8. Implement immutable SelectionSpec and JobSpec, indexed selection, filter combination, media opt-in and final effective stop_at semantics.
9. Implement core/fsutil helpers and the single-instance data lock if assigned by the annex.
10. Create docs/build/INTERFACE_LEDGER.md with public signatures and ownership. Keep <=120 lines and append Phase 1B API signatures.
11. Make architecture-boundary tests discover all source files dynamically.

## Exit tests

StateStore concurrency/rollback/close; DDL and index plan; FTS unindexed metadata; observation sequence; version discovery, forward probe and 403 behavior; CDN endpoints/hash normalization/dedupe/atomic sync; tree/class separation; presets; immutable filters; Convert enabled/disabled; media opt-in; pagination; path helpers; single-instance lock; dynamic architecture and CUT tests. G8 and stop before Phase 2A.
