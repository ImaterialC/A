# Kyouka M-09 — Consolidated 5-Batch Completion Plan (`v1.0.137` Baseline)

Date: 2026-12-25
From: Lead Web AI
To: Owner / Smart Agent / Chores Agent
Topic: Consolidate remaining `M-09` monolith decomposition (`src/gui.py` and `src/dataminer.py`) into 5 cohesive batches before opening `M-08` (Atlas Utility)
References:
- Live `main`: `ImaterialC/Kyouka-Asset-Explorer-Beta` @ `6b049468d52bd33d3b23d9e840a249a1c0938941` (`v1.0.137`, 0 open PRs)
- M-09 Exit Criteria & Blueprint: `Kyouka-Asset-Explorer-Beta/Reports/2026-12-20-m-09-decomposition-plan.md` (`9abf6cb6`)
- M-09 Checkpoint Review (`GO`): `Kyouka-Asset-Explorer-Beta/Reviews/2026-12-21-m-09-checkpoint-review.md` (`820c2afd`)
- Completed M-09 Merges: PR #178 (`M-09.1`), PR #180 (`M-09.2`), PR #181 (`CDB Split 1`), PR #182 (`M-09.3`), PR #183 (`CDB Split 2`), PR #184 (`M-09.4`), PR #185 (`CDB Split 3`), PR #186 (`M-09.5`)

## 1. Rationale for Consolidation

The agreed `M-09` exit criterion (`9abf6cb6`) is **clear responsibility boundaries** across GUI, CDB (already 100% complete), and Dataminer—not a PR count or line-count target. Splitting the remaining work across 16 micro-PRs creates unnecessary release and quota overhead. Grouping adjacent boundaries that share ownership and failure modes finishes `M-09` cleanly in **5 cohesive batches** while preserving strict behavior parity and G-09 (`src/ui/` never imports `src.gui`).

## 2. Consolidated 5-Batch Sequence

| Batch | Scope | Target Modules & Preserved Invariants |
| :--- | :--- | :--- |
| **`M-09.6` (Active Next)** | **Glossary tab + Manifests tab & inspection window** (consolidates blueprint PRs 7–9) | Extract flat `src/ui/glossary_tab.py` (reusing `src/ui/glossary_aliases_panel.py`) and `src/ui/manifests_tab.py` (tab + inspection window). Preserve lazy alias/glossary loading, shared resolver invalidation, original row IDs after filtering, stale TruthVersion rejection, and guard against dispatching another target when closing the inspection window or changing selection. Refresh `ROADMAP.md` in Chores pass. |
| **`M-09.7`** | **Settings tab + Metadata tab & cross-ref/asset-matches views** (consolidates blueprint PRs 14–18) | Extract flat `src/ui/settings_tab.py` and `src/ui/metadata_tab.py` (plus companion views if cleaner). Keep save/apply side effects, cache invalidation, trace suppression, bounded results, and explicit exact-target queue handoff in `src/gui.py`. |
| **`M-09.8`** | **Download preset/filter/preview/queue presentation + Delta review window** (consolidates blueprint PRs 19–21) | Extract presentation layers while preserving `UX-04` startup adoption, preview-key invalidation, Highlight vs. Apply semantics, transient `Delete Raw` consent, and single app-owned guarded Delta confirmation. |
| **`M-09.9A`** | **Dataminer local discovery/job prep + retry grouping/validation + failure store** (consolidates blueprint PRs 22–24) | Extract out of `src/dataminer.py` while preserving public imports, distinct retry keys vs. persisted failure identity, cross-process lock + atomic replacement in failure store, and raw file safety. |
| **`M-09.9B`** | **Dataminer top-level workers + pool lifecycle** (consolidates blueprint PRs 25–26) | Extract top-level inspection/conversion workers and pool lifecycle behind submit/signal/shutdown. Keep the 3-stage coordinating loop, parent-only DB commits, cancellation, and terminal cleanup intact in `src/dataminer.py`. |

## 3. Verification & Exit Gate Policy

- **Per Batch (Smart -> Chores -> Lead):**
  - Smart Agent implements the clean callback-only extraction + lean focused regression tests (updating G-09 AST/subprocess/localization guards) and stops after `py_compile` / import checks.
  - Chores Agent runs focused + full verification, Ruff/zero-JP checks, single-pass mechanical/version/doc sync (`1.0.x`), and pushes the branch.
  - Lead Web AI opens PR, audits exact head + Windows/Ubuntu CI, squash-merges, and advances to the next batch.
- **M-09 Gate Closeout:** After `M-09.8` and `M-09.9B`, run one unified native Windows runtime/visual smoke pass across all extracted tabs and cut a clean release tag before starting **`M-08` (All-in-One Atlas Utility — Option B)**.

## 4. Downstream Roadmap Order After `M-09`

1. **`M-08`:** All-in-One Atlas Utility (NGUI `UIAtlas` JSON + Spine `.atlas` Slice / Compare / Rebuild PNG derivative; clean-room Python + Pillow).
2. **Wishlist `2026-12-22`:** Integrated Canonical Bundle Renamer (elevating `rename_plugin_bundles.bat` into GUI with inventory reconciliation) + Anti-Double-Download MD5 Reuse + `prefix_extracted_filenames` UI wording clarity.
3. **`M-01` & `M-02`:** Master DB Hierarchical Browser (leveraging all 380 tables) and optional `Kyouka -> Leave-it-to-Mimi` bridge.
4. **`M-03`:** Field-test evaluation of structured `Who x What` Quick Filter.
