# Lead Adjudication & Peer Review Synthesis — M-SKILL-01

- **Date:** 2026-12-20
- **Author:** Mimi Lead Project AI
- **Verdict:** **SLICE 0 READY TO IMPLEMENT (WITH AMENDMENTS BELOW); SLICES 1–3 GATED ON PRIOR-SLICE EVIDENCE**
- **Sources Adjudicated:**
  - Updated Implementation Plan (`ImaterialC/A@0bad5c4c`, `Mimi/Plans/2026-12-20_M-SKILL-01_Implementation_Plan.md`)
  - Lead Plan Review (`ImaterialC/A@e73f38e3`, `Mimi/Reviews/2026-12-20_M-SKILL-01_Plan_Review.md`)
  - Peer Review 1 (`ImaterialC/A@737e4d6c`, `Mimi/Reviews/2026-12-20_M-SKILL-01_Peer_Review.md`)
  - Peer Review 2 (Independent static review against pinned Kyouka `266ad448`, Mimi `4af4b525`, PriconneRe-TL `4f1d8d28`)
- **Verified Live Baselines:**
  - `ImaterialC/Kyouka-Asset-Explorer-Beta` `main` @ `266ad448a62965ab39aa3a31ab85f1730578c20d` (`v1.0.122`, 0 open PRs; M-09 adjudication at `ImaterialC/A@4bff8303` starts with GUI PR 1 `palette.py`/`tooltips.py`, not CDB PRs 10–13)
  - `ImaterialC/Leave-it-to-Mimi` `main` @ `69dbbcf5aaaada0bc4cc6243683baebeef280aba` (PR #16 `M-OPS-01` merged, 290/290 pytest, 0 open PRs)

---

## 1. Lead Self-Corrections (Accepted from Both Peer Reviews)

1. **Narrowed READY scope:** Retract broad "READY" for all 4 slices. Only **Slice 0 (Kyouka)** is ready to code now; Slices 1A, 1B, 2, and 3 advance strictly on exit evidence from the preceding slice (already reflected in Plan `0bad5c4c`).
2. **No manual `ADAPTER_SCHEMA_VERSION` bump in Kyouka:** Retract "bump adapter fingerprint" from `e73f38e3`. `cdb_master_adapter.py` computes `adapter_contract_sha256` automatically from `ADAPTER_SCHEMA_VERSION` (= `2`) + full `MASTER_ADAPTER_ANCHOR_SPECS`. Keep `ADAPTER_SCHEMA_VERSION = 2` so unrelated consumers are not forced into unnecessary schema-version churn.
3. **Reopen DB vs. Sidecar JSON storage for Slice 1–2:** Retract Lead's blanket preference for sidecar JSON over Mimi's SQLite DB (`e73f38e3` caveat #3). Keeping skill-popup records in existing `entries`/`translations` tables under a new `TEXT` `export_mode` (e.g., `skill_popup_regex`) keeps `SCHEMA_VERSION = "2"` unchanged while reusing binding, drift, archive, and undo guarantees directly; sidecar JSON should hold only non-tabular audit/provenance details if needed.

---

## 2. Binding Amendments for Slice 0 (Kyouka — `main@266ad448`)

1. **M-09 Sequencing & Split-Friendly Placement:** Because Kyouka `main` is at `266ad448` with 0 open PRs and M-09 begins with GUI PR 1–2 before CDB PRs 10–13 (`ImaterialC/A@4bff8303`), land Slice 0 **before** M-09 touches `cdb_anchor_map.py`. Place the 46 new skill-column anchors in a cleanly delimited declarative block (or dedicated declarative helper module imported by `_build_master_adapter_anchor_specs`) so M-09's CDB split becomes a clean move with minimal merge-conflict surface. Record the insertion in Kyouka's `ROADMAP.md` and follow Kyouka's per-PR patch-bump policy (`4bff8303`) at merge time.
2. **Isolate Sparse-Anchor Blast Radius (Per-Column Optionality):** Today `TableAnchorSpec` only has table-level `optional`. The 37 sparse columns (`skill_data`: `action_6..20`, `depend_action_3..20`; `skill_action`: `action_value_4..7`) necessarily anchor on newer/rebalanced skill rows. If a future Cygames balance patch edits one sparse anchor row, table-level failure would block the entire `skill_data` or `skill_action` rebuild for all Kyouka and Mimi consumers. Evaluate and implement **per-column optionality** for the 37 sparse extended columns (degrading cleanly to column-unavailable + explicit provenance warning on drift without breaking base 5-slot/3-value resolution) while keeping existing anchors and required core columns fail-closed.
3. **Concrete Zero-Column Census Tripwire:** Record unmapped all-zero columns per table (specifically the 13 indistinguishable all-zero `unit_skill_data` slots) in adapter provenance/anchor reports. Add a negative drift test verifying that if a formerly all-zero unmapped slot becomes nonzero in a later snapshot, Kyouka explicitly flags it for mapping review rather than silently risking future anchor collisions.
4. **Distinguishing Anchors & Consumer Compatibility:** Verify all 46 mappings resolve uniquely to distinct physical columns across both twin copies and independent non-anchor rows, verify `DatabaseUpdater.validate_database_file()` and downstream Kyouka consumers tolerate the additive columns, and verify a failed required mapping leaves the prior healthy derived DB + provenance intact.

---

## 3. Binding Gates Locked for Later Mimi Slices (Do Not Code Until Slice 0 Completes)

### Slice 1A — Deterministic Inventory, Ordered Occurrences & Live Assembly Gate (No Compiler Yet)
- Build a **separate ordered occurrence stream** directly from `skill_data` (`action_1..20` numeric order, preserving duplicates; never rely on `relations.py` sets). Exclude `depend_action_N` from visible clauses and keep `level_up_disp` out of both whole-popup assembly and legacy single-row paths until verified.
- Read `unit_skill_data_rf` `min_lv`/`max_lv` explicitly; disable `ref_master_conn` ingestion for skill runs so older `10071800` links cannot leak into live exports.
- Run a corpus-wide census for `※`, `[`, `U+3000`, `CR`, `LF`, and full-width brackets to identify exact retry-bail variants.
- **Hard exit gate before 1B:** Reconstruct all 12 confirmed reference input skeletons from the Slice 0 native DB AND capture at least one live game popup trace (initial lookup, LF-stripped retry, Harmony re-entry) across the 4 reference units + Akari (Angel).

### Slice 1B — Whole-Popup Compiler, Metadata Staleness & Encoding-Safe .NET Verifier
- **Metadata-fingerprint staleness:** Fold cast time + per-effect duration/radius/values used into the skill-popup content fingerprint so balance patches changing numeric columns (with unchanged JP `{0}` text) automatically invalidate/hold stale translations.
- **Global upstream shared-wording resolution:** Group assembled popups globally by full normalized lookup SHA (even on `--unit` previews) **upstream** of `ownership.py`'s `ExportConflictError`. Emit identical shared wording once (omitting only conflicting annotations); quarantine genuine semantic/binding conflicts into a skill hold list without aborting ordinary exports.
- **Exact layout grammar & semantic PASS:** Allow single `\n` after `Cast time:` header before the first section header (DaringTact S2), `\n\n` between sections, and non-`"If"` section headers (`Upon first activation:`, per-battle limits). Verify whether `1.05s` is literally in `skill_data.skill_cast_time`. Define 12-reference PASS against `10071810` DB ground truth + capture/layout correctness (not byte-identical fan English).
- **Encoding-safe `.NET` match/replace harness:** Try both `pwsh` and `powershell`, explicitly enforce UTF-8 I/O (`[Console]::InputEncoding`/`OutputEncoding` or UTF-8 JSON/Base64) to prevent Windows OEM/CP932 corruption on Japanese/`►`/`％`, enforce per-match `MatchTimeout`, and validate serialized-and-decoded XUAT rules via real `Match` + `Match.Result` on two unequal value sets + near misses. Missing `.NET` runtime = `UNVERIFIED / HOLD`.

### Slice 2 — Skill Worker Contract (`ops/`)
- Extend `ops/` with a versioned `job_type` discriminator and clause-bound group schema (validate tokens per source clause, not just per group); keep ordinary jobs unchanged.
- Bypass dialogue line/char limits (`3 lines / 65 chars`) for skill rules, explicitly choose the skill glossary profile (`v3-safe-external-1` or reviewed addendum), and confirm `ImaterialC/Mimi` is private via authenticated API check before dispatching raw JP workpacks.

### Slice 3 — Dedicated Export, Audit & Deferred Merge/Split
- **3A/3B first:** Combined ordinary+skill staging, explicit managed scopes (`ordinary`, `skill_effects`, `shared_skill_effects`) in `compute_managed_orphans()` so ordinary `--apply` never prunes `SkillEffects/`, full-export reconciliation & manual audit pack, and a **full-registry `.NET` competition dry-run** in simulated load order (`Character` loads before `0_MasterDB`) to expose legacy regex/`sr:` interference during staged manual retirement.
- **3C deferred:** Pilot optional Mimi-only `Merge` + `Undo` only after dedicated files prove insufficient (updating `managed_files.file_sha256` atomically and mapping by `unit_id`, not filename stem). Keep `Split` deferred unless real workflow demands non-LIFO re-isolation.
