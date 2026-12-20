# Lead Critique & Pre-Meeting Review — M-SKILL-01 Slice 1A Implementation Plan

- **Date:** 2026-12-20
- **Reviewer:** Mimi Lead Project AI
- **Reviewed Plan:** `Mimi/Plans/2026-12-20_M-SKILL-01_Slice1A_Implementation_Plan.md` (`ImaterialC/A@5a4883384a4a8f3276645443f395a3a815d0a5c7`)
- **Verified Cross-References:**
  - Kyouka Slice 0 (`ImaterialC/Kyouka-Asset-Explorer-Beta@56c68403ce894434a5a9406745e7c7900ca870e7`, PR #179, `v1.0.124`)
  - Mimi Baseline (`ImaterialC/Leave-it-to-Mimi@bfb2f7110eef8c5c7faec05551d867419d9bfd46`)
  - Pre-Slice-1A Prep (`ImaterialC/A@5d570643eb3fa1b37aef7c7ab58bfcfd6e1d7f3d`)
  - Master Plan (`ImaterialC/A@0bad5c4c`), Peer Review Synthesis (`ImaterialC/A@787cba84`), Peer Review 1 (`ImaterialC/A@737e4d6c`)
- **Verdict:** **STRONG EMPIRICAL BASELINE — REVISE TARGETED DEFECTS & TRIM SCOPE BEFORE CODING (SUITABLE FOR BRIEF PEER MEETING)**

---

## 1. What Is Strong (Keep As-Is)

1. **Real-DB empirical rigor:** Direct inspection of rebuilt `10071810` (`19d7c6d4...`) against `PriconneRe-TL@4f1d8d28` surfaced genuine production traps before writing code: `KururuX.txt` S1/S2 label swap, 13 constant-folded `{0}` occurrences vs. 2 literal-captured `99`s, 4 depend-only slots + 3 stale cross-skill `depend_action` refs, `decode_db_text()` CR-stripping bug, and Akari (Angel) `1137013` having 3 consecutive identical-text actions.
2. **DB-write-free storage decision (`data/skill_effects/`):** Concrete code audit (`ownership.py`, `splitter.py`, `v3_batching.py`, `extractor.py`) rightly overturns the Synthesis `§1.3` suggestion to store Slice 1A/1B records in `mimi.db`. Keeping Slice 1A/1B strictly out of `data/mimi.db` prevents ordinary `mimi extract` from marking skill rows `REMOVED` or misrouting them into literal branches.
3. **Clean CLI boundary:** Dropping a stub `mimi skill stage` command in Slice 1A and shipping only `inventory`, `preview`, and `verify-refs` (before opening `WorkspaceStore`, independent of `v2`/`v3` glossary locks) is practical and clean.
4. **Sensible open-question proposals:** Splitting **1A-Code Exit** from the manual **Pre-1B Live-Trace Gate**, including EX skills tagged `slot_kind: "ex"` for accurate global collision indexing, and keeping glossary enrichment optional are all sound.

---

## 2. Concrete Technical Defects & Risks (Must Address Before Coding)

### P1-1 — Verified False-Fail Bug in `provenance.py` (`unmapped_column_census[*].other`)
- **Verified Kyouka `56c68403` evidence (`src/cdb_anchor_map.py:2109-2135`):** Kyouka emits `unmapped_column_census` whenever `spec.optional_value_columns or spec.expected_unmapped_zero_columns is not None`. That includes `skill_data`, `skill_action`, AND `unit_skill_data`.
  - Only `unit_skill_data` sets `expected_unmapped_zero_columns = 13` (where `len(all_zero) == 13` and `other == []` is enforced).
  - `skill_data` and `skill_action` set `expected_unmapped_zero_columns = None`; they naturally have unmapped non-zero columns in the native CDB (`other` is legitimately non-empty).
- **Plan defect:** `provenance.py` step 3 proposes failing closed *"if any `unmapped_column_census[*].other` is non-empty"*. Applied across all resolved tables, that will false-fail on the healthy rebuilt `10071810` DB.
- **Suggested direction:** Scope the `other == []` + `all_zero == 13` drift check strictly to `unit_skill_data`. For `skill_data` and `skill_action`, require `unavailable_columns == []` and `len(twin_tables) == 2`. Also note `unit_skill_data_rf` omits `unavailable_columns`/`unmapped_column_census` entirely in Kyouka's provenance JSON and does not set `require_twins=True` in Kyouka's spec.

### P1-2 — F-01 Operational Guard Is Unsafe as a Manual Honor-System Note
- **Problem:** `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` on disk is **already** the rebuilt 20-slot DB (`19d7c6d4...`), and `default_config.json` points directly to it. Leaving `extractor.py` / `relations.py` unguarded means any ordinary `mimi extract` / `mimi run` / `M-OPS-01` / `M-OPS-02` run before Slice 3 will silently pull **245 newly reachable placeholder-free `skill_action.description` clauses** from `action_6..20` (and `depend_action_3..20`) into the ordinary literal pipeline and shift `unit_skill_data` slot order lexicographically (`main_skill_10` before `main_skill_2`).
- **Suggested direction:** Decide explicitly before coding whether to add a tiny, surgical guard in Slice 1A (e.g., capping ordinary `relations.py` skill-action column discovery to the pre-Slice-0 legacy columns or refusing ordinary literal downgrade on `action_6..20` / `depend_action_*`) so ordinary translation workflows stay safe on the rebuilt DB while Slice 1B–3 are built.

### P1-3 — Dirty Working Tree Must Be Resolved Before Branching
- **Problem:** The plan notes 3 uncommitted local edits (`docs/USAGE_GUIDE.md`, `src/mimi/ops/wizard.py`, `tests/test_m_ops_01_dispatch_collect.py`) on top of `bfb2f711` (which was clean at `5d570643`).
- **Required precondition:** Inspect `git diff` and commit/stash those 3 files cleanly before starting Slice 1A on a dedicated branch so unrelated `ops/` changes never leak into the Slice 1A diff.

### P2-1 — `.meta.json` Schema Assumption (`UNVERIFIED`)
- **Risk:** `provenance.py` step 3 checks `.meta.json` for `adapter_contract_sha256` and `version != truth_version`. Whether Kyouka's local `master_cdb_derived.db.meta.json` actually writes `adapter_contract_sha256` (vs. only `cdb_master_provenance.json`) was not verified in remote Kyouka commits here (`UNVERIFIED`).
- **Suggested direction:** Verify actual `.meta.json` keys on disk before coding; only compare keys that `.meta.json` actually specifies, treating `cdb_master_provenance.json` as the primary contract authority.

### P2-2 — Make `apply_skill_text_store_plate_rule()` Live Pipeline Code & Clarify `owner_path_id` / Collision Signals
- **Plate rule wiring:** Feed the visible action sequence through `apply_skill_text_store_plate_rule()` inside `assembly.py`'s actual assembly path (with the `スキル効果` header tuple) so it is exercised in production runs, not just isolated synthetic unit tests.
- **Canonical `owner_path_id`:** Explicitly include RF interval / chain identity (`rf_id`, `min_lv`, `max_lv`) in `owner_path_id` so multi-interval RF upgrades for the same base slot cannot collide on `popup_id` or `occurrence_id`.
- **Cheap high-value collision signal for Slice 1B:** Alongside `cast_times_distinct`, record `action_params_identical` (or `action_types_distinct`) in `collision_group` so Slice 1B immediately spots colliding popups that share identical JP text and cast time yet differ in duration/radius parameters.

### P2-3 — Keep `reconstruct.py` Cleanly Isolated and Resilient to Reference Line Shifts
- **Constant-folding isolation:** Keep the 2 ad-hoc `action_type` constant-folding checks (`type 16`, `type 10`, with clean float-to-int formatting for SQLite `REAL` values like `100.0 -> "100"`) strictly inside `reconstruct.py` as a golden-reference comparison adapter — never inside `assembly.py` — and flag them transparently in `ref_reconstruction.json`.
- **Line-number fragility:** Matching references solely by hardcoded `line_no` breaks if a comment line is added to `KururuX.txt`. Prefer matching by `(rel_path, regex_rule_index)` (or rule anchor/prefix) while logging observed `line_no` in the report.
- **Report path isolation:** Ensure `mimi skill inventory --out-dir <path>` also routes/suppresses `reports/skill_census.md` (or respects `cfg.reports_dir` / `MIMI_REPORTS_DIR`) so ad-hoc runs and tests never dirty `reports/`.

---

## 3. Lean Scope & Quota Hygiene (Anti-Over-Engineering)

1. **Trim module & test bloat:** Proposing 8 new files in `src/mimi/skill/` plus a 20+ case synthetic test suite risks burning Smart Agent quota on boilerplate mocking (`meta.json`, `provenance.json`, synthetic SQLite schemas, WAL mocks) before any compiler or English output exists.
   - Keep the package structure compact (combine tiny helpers like `storage`/`census` if cleaner) and keep synthetic unit tests **focused on high-signal invariants** (stale 5-slot rejection, numeric `action_2 < action_10`, duplicate-action capture isolation, `depend_action`/`level_up_disp` exclusion, CR/LF/U+3000/retry-bail, RF cycle, global collision).
   - Lean on the **real rebuilt `master_cdb_derived.db` (`19d7c6d4`) + real `PriconneRe-TL@4f1d8d28`** for the primary empirical 12/12 + Akari proof.
2. **Enforce Quota-First Stop-After-Coding handoff:** Explicitly split verification in the plan: Smart Agent implements core `src/mimi/skill/` + lean tests and stops after `py_compile`; Chores Agent runs `ruff`, `pytest`, and all live read-only `mimi skill inventory | preview | verify-refs` + stale `.bak` negative checks.

---

## 4. Recommended Focus Topics for `@ai-meeting-invite`

1. Validate **P1-1** (`unmapped_column_census` scoping to `unit_skill_data` only) and **P1-2** (whether to add a minimal F-01 guard to ordinary `relations.py`/`extractor.py` now vs. relying on operational discipline).
2. Stress-test whether **Slice 1A's manifest schema** (`popup_id`, `occurrence_id`, `content_sha256`, `captures`, `collision_group`) misses any field needed by Slice 1B (`.NET` compiler / metadata annotator) or Slice 2 (clause-bound AI grouping), so we don't redesign the manifest twice.
3. Trim any remaining over-engineering in Slice 1A before coding begins.
