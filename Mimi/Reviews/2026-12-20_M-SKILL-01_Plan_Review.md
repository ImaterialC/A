# Lead Plan Review — M-SKILL-01 Implementation Plan

- **Date:** 2026-12-20
- **Reviewer:** Mimi Lead Project AI
- **Reviewed Artifact:** `Mimi/Plans/2026-12-20_M-SKILL-01_Implementation_Plan.md` (`ImaterialC/A@a59c5aa5`, merged at `12663f65`)
- **Verdict:** **READY (Phased Execution — Start with Slice 0 in Kyouka)**

---

## 1. Review Summary

The plan is grounded in first-hand inspection of the native `0003.cdb` (`10071810`), current `master_cdb_derived.db` (`5cbca361`), older `master.db` (`63e814c8`), and all 4 confirmed post-revamp character references (`KururuX.txt`, `DaringTact.txt`, `AlmondEye.txt`, `GoldenShip.txt` at `ImaterialC/PriconneRe-TL@4f1d8d28`). All four initial open questions have been resolved cleanly without over-engineering:

1. **Upstream blocker caught before coding:** Current `master_cdb_derived.db` exposes only 5 action slots (`action_1..5`) and 3 value fields (`action_value_1..3`), whereas 10 of 12 confirmed reference rules require slots beyond 5 and duration/radius live in `action_value_4..7`. Native `0003.cdb` verification confirmed unique 1-to-1 physical column matches for all **46 missing columns** across `skill_data` (33), `skill_action` (4), and `unit_skill_data` (9), while leaving 13 all-zero unit slots safely unmapped.
2. **Whole-popup architecture:** Treats the concatenated skill popup (not isolated single `skill_action` rows) as the unit of translation, capture-group indexing `(action_occurrence, local_token_index)`, and cross-unit collision checking.
3. **Clear deterministic vs. AI boundary:** AI translates English and groups related clauses across a whole popup; Mimi owns protected tokens, numbers, .NET regex escaping/anchoring, `►` rendering, exact double breaks at conditional boundaries, and MasterDB-derived annotations (cast time, duration, radius/area).
4. **Shared wording & conflicting metadata safeguard:** Compares full popups across units, emits shared wording once in a shared skill file, omits only conflicting annotations while preserving agreed details, and holds genuine semantic/capture conflicts for review.
5. **Safe migration & legacy preservation:** Full Mimi export is built separately for manual audit; legacy `PriconneRe-TL` files remain untouched and are retired manually in stages by the owner; Merge/Split/Undo applies strictly to Mimi-generated files with full byte-for-byte journaling.

## 2. Pointers & Operational Caveats Before Coding

1. **Kyouka baseline update:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `main` is now at `266ad448a62965ab39aa3a31ab85f1730578c20d` (`v1.0.122`, PR #177 merged; 0 open PRs) rather than `9a9b0fa4`. Branch Slice 0 from `266ad448` (and note Kyouka `M-09` plans later refactors to `cdb_anchor_map.py`, so landing this compact additive expansion first avoids churn).
2. **`Leave-it-to-Mimi` worktree hygiene:** `ImaterialC/Leave-it-to-Mimi` `origin/main` is at `4af4b5257686c7dbc168a7cbd7e2c23489efbfab` (0 open PRs), while local `M-OPS-01` polish remains unpublished. Keep Slice 0 strictly inside `D:\Kyouka-Asset-Explorer-Beta` so `M-OPS-01` can finish publishing cleanly in parallel before Mimi Slice 1 starts.
3. **Schema & runtime invariants:** Preserve `SCHEMA_VERSION = "2"`, Python 3.12 stdlib-only runtime, default `v2` glossary profile, and glossary-independent `undo` across all Mimi slices (store skill popup records, audit metadata, and merge/split journals in workspace manifests/JSON rather than bumping DB schema).
4. **Empirical check at Slice 1 start:** Before wiring worker dispatch or annotations broadly, verify all 12 confirmed reference popups against the freshly rebuilt 20-slot/7-value `master_cdb_derived.db` (confirming exact clause visibility, `level_up_disp` separation, and per-action-type duration/area columns).

## 3. Recommended Phased Execution Slices

| Slice | Target Repo | Scope | Exit Proof |
| :--- | :--- | :--- | :--- |
| **Slice 0 (Next)** | `ImaterialC/Kyouka-Asset-Explorer-Beta` (`main@266ad448`) | Add 46 uniquely matched skill columns to `cdb_anchor_map.py` (`skill_data`, `skill_action`, `unit_skill_data`), bump adapter fingerprint in `cdb_master_adapter.py`, keep 13 all-zero slots unmapped, verify both physical copies + pinned fixtures, rebuild local `master_cdb_derived.db`. | CI/tests PASS, fresh native `master_cdb_derived.db` built with 20 slots + 7 values and valid provenance. |
| **Slice 1** | `ImaterialC/Leave-it-to-Mimi` | Schema/provenance guard (actionable rebuild error on stale 5-slot DB), whole-popup assembler, cross-unit shared-wording detector, reviewed action-type metadata table, whole-popup `.NET` compiler + batched offline match/replace verifier proven against all 12 confirmed reference rules. | Offline .NET match/replace PASS on all 12 reference rules + Akari (Angel) `1137001`/`1137002`/`1137003` pilot cases. |
| **Slice 2** | `ImaterialC/Leave-it-to-Mimi` | Dedicated skill job type in `ops/` (`protocol.py`, `manifest.py`, dispatch/collect) for whole-popup AI grouping + protected token/condition/glossary binding without altering ordinary jobs. | End-to-end offline dispatch/collect/reject tests + real-program smoke run. |
| **Slice 3** | `ImaterialC/Leave-it-to-Mimi` | Dedicated `0_MasterDB/SkillEffects/<Unit>Skill_<id>.txt` + shared skill export, combined staging & scoped orphan check, full-export manual audit comparison pack, journaled Merge/Split/Undo (Mimi-generated files only) + thin `.bat` wrappers. | Reversible Merge/Split/Undo byte-for-byte proof, simulator conflict checks, and zero legacy mutation. |
