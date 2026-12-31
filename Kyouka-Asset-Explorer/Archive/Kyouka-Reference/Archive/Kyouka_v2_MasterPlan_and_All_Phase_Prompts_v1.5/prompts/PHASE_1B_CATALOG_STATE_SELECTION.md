# CODEX PROMPT — PHASE 1B: Catalog, StateStore and Selection

**Prerequisite:** Phase 1A G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_1B.md, this prompt and Phase 1A G8 only.

**Allowed files:** src/kyouka/core/*, src/kyouka/cdn/version_finder.py, manifest.py, src/kyouka/context/glossary.py, config/settings.default.json, config/tree_rules.json, tests/test_phase1_*.py, tests/test_architecture_boundaries.py, tests/test_cut_absence.py. Do not edit db/pipeline/delta/cli/services/ui.

## Tasks

1. Implement get_resource_path/get_runtime_root, absolute/relative path semantics and settings deep merge.
2. Implement seven-table StateStore DDL, all indexes and WAL writer/readers.
3. Implement exact four-step close sequence from ANNEX_PHASE_1B. No alternate shutdown order.
4. Implement First Seen/Last Content Change using snapshot IDs and adjacent MD5 state.
5. Implement A2 discovery, cooldown, exact base manifest verification, bounded fallback and explicit override. Never synthesize a version.
6. Implement 3-pool sync, manifest/ normalization, two-hash parsing, submanifest dedupe, atomic snapshots and no-op sync.
7. Implement tree rules with longest prefix; keep tree group separate from asset_class.
8. Implement frozen SelectionSpec and JobSpec; use tuples/frozensets. core/selection.py alone owns paginated selection and job building.
9. Add selection/reindex indexes before scale tests; EXPLAIN must show index use for prefix query without pool.
10. Implement glossary reader using get_resource_path.

## Exit tests

StateStore/close/unlink; First Seen/Last Content Change sequence; version discovery/override; endpoint/hash/normalization/dedupe/no-op/atomic sync; tree/class separation; immutable filters and explicit include/exclude semantics; Movie/Sound safety; stable keyset pagination; EXPLAIN; architecture boundaries and CUT absence. Mark 300k-row scale test slow. G8 with snapshot row/MB metrics. Stop before Phase 2A.
