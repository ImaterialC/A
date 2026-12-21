# Master DB adapter 51-table expansion: execution report (2026-12-21)

- Repository: `Kyouka-Asset-Explorer-Beta`
- Base: `origin/main` `072ceaf100c31bae37585b25a50f4890987c3a77` (v1.0.132)
- Branch/worktree: `feat/master-adapter-51-tables` at `D:/Temp/kyouka-master-adapter-51`, local commit `a3811fe7` (not pushed, no PR opened)
- Target version: 1.0.133

## [HANDOFF: READY FOR TESTING & CHORES]

### Changes
- `src/cdb_adapter_anchors.py`: `_build_master_adapter_anchor_specs()` now adds every `OPTION_A_ANCHOR_SPECS` entry whose `logical_name` the adapter does not already define. This appends 17 specs in Option A order (talent_knight 7, abyss_deep 5, caravan 5), for 51 tables in total. The specs are the **same objects**, so the zero-JP digests have one owner. The adapter's own required `caravan_navi_comment` (with `character_id`/`voice_id` anchors) stays in place, because the exclusion is name-based.
- `tests/test_cdb_anchor_map.py`: updated pinned counts: registry 34 → 51, shared with `DEFAULT_ANCHOR_SPECS` 22 → 39. Added an order check that `registry[34:]` equals Option A minus `caravan_navi_comment`. The set of 7 divergent specs does not change.
- `tests/test_cdb_master_adapter.py`: in `test_real_0003_cdb_full_parity`, the expected count changed from 34 to 51 for both the spec count and `validation.table_count`.
- Version 1.0.133: `src/__init__.py`, `README.md`, `LEDGER.md` (preamble and current revision).
- Owning docs: `docs/ledger/MASTER_DB.md` (three places that pinned 34) and `IMPLEMENTATION_STATUS.md` (Master DB row).

### Why this approach
- Materialization handles the new tables without changes:
  - `_copy_resolved_tables_to_derived` skips tables that did not resolve.
  - Composite primary keys go through `_canonical_pk_columns`. `unit_role_mastery_slot_data` declares `pk_columns=("slot_level", "mastery_id")` and both columns are mapped by its composite anchors.
  - Optional tables that are missing become `optional_missing`. They are recorded in `optional_missing_tables` and give a warning, not a failure.
- `adapter_contract_sha256` hashes every spec field: names, optional flag, PK columns, composite and value anchors. Adding the specs changes the hash (new prefix `a60d0d48…`). `_can_reuse_existing`, `DatabaseUpdater._needs_update` and the `delta_update` checks therefore reject existing 34-table caches and rebuild. **`ADAPTER_SCHEMA_VERSION` stays at 2.** A bump is unnecessary, and it would only add churn in the docs and tests that pin `2`.
- `caravan_buddy.unit_id_column="unit_id"` only triggers the `unit_data` enrichment probe, and `unit_data` is already required in the adapter.

### Checks run
- `py_compile` on the changed source and test files: passed.
- Import smoke check: `len(MASTER_ADAPTER_ANCHOR_SPECS) == 51`, the tail order matches, and the contract hash computes.
- No test suites were run.

### Test Focus (Remaining Verification)
1. **Highest priority:** rebuild from the real `masterdata_master_0003.cdb` (10071800, SHA `REAL_0003_CDB`) into a temp `master_cdb_derived.db`. Run `tests/test_cdb_master_adapter.py::...test_real_0003_cdb_full_parity`, then confirm:
   - `table_count == 51`
   - `optional_missing_tables == []`
   - no new warnings about ambiguous mappings or divergent twins
   - `PRAGMA table_info("unit_role_mastery_slot_data")` shows PK order `(slot_level, mastery_id)`
   - `caravan_buddy` contains `unit_id`
2. Cache invalidation, end to end: take an existing 34-table derived DB with its sidecars and run `DatabaseUpdater` online and offline (verified raw `0003.cdb` present). Expect a rebuild to 51 tables and the new contract hash in both `cdb_master_provenance.json` and `.meta.json`.
3. Focused suites: `tests/test_cdb_anchor_map.py`, `tests/test_cdb_master_adapter.py`, `tests/test_db_updater.py`, delta-update tests. Then run the full suite and the zero-JP source scan.
4. Downstream consumers (Kyouka `MetadataCatalog`/`AliasCatalog`, Mimi): confirm none assumes a fixed table set or a fixed `table_count`.

### Flaws, blind spots, and alternatives
- **Fail-closed coupling (most important).** In `resolve_cdb_anchor_map`, an `optional=True` table that has *ambiguous mappings*, *divergent twins*, or a *missing required twin* is marked `failed`, not `optional_missing`. `build_derived_master_db` then aborts the whole Master DB build. The core DB (updater, metadata, delta, Cysp2Skel) now depends on 17 more export-only tables. A future CDB anomaly in any of them would block Master DB updates entirely. **Suggested follow-up:** in the adapter path only, downgrade failures of optional tables to skip plus warning (keep fail-closed for required tables). Alternatively, gate them behind a separate optional tier in the contract.
- **Projection, not full tables.** Derived tables contain only the anchored columns (PK, anchored text, value anchors). For example, `talent_quest_data` materializes `quest_id` and `quest_name`, not its 26 columns. `caravan_buddy` gets `buddy_id`, `name`, `description`, `effect_description1/2` and `unit_id`. This is enough for text/ID lookup, not for gameplay-stat consumers. If Mimi needs more columns, extra `value_column_anchors` must be verified per column.
- **Shared spec objects.** Any future change to an Option A digest now changes the adapter contract hash and forces a Master DB rebuild. This is correct but worth knowing. Pinning adapter-specific copies would decouple the two, at the cost of duplicating the digests.
- **Build cost.** 17 more tables to probe and copy, including two 44-column enemy tables. Expect a modest increase in rebuild time; measure it during the real-sample run.

### Remaining Chores
- Run the tests listed above. Push the branch, open a focused PR, and check CI on the exact PR head before merging. Recalculate the patch version against live `main` if anything else merges first.
