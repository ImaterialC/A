# Leave-it-to-Mimi — PR 8C Draft Implementation Plan (XUAT Crash-Resumable Undo, Local Assignment Integrity, `%3D` Codec Safety & Segment 4 Hardening)

**Date:** 2026-12-26  
**Status:** Initial Draft v1 (Lead AI — open for Smart Agent `/plan` inspection, critique, simplification, and pushback)  
**Target Repo & Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `96238f35dce535cae34e07a9804be35444c14608` (after PR 8A `30f26606` and PR 8B `96238f35`)  
**Target Branch (once approved):** `fix/audit-p8c-xuat-assignment-undo`  
**Audit References:**
- Dual-AI Synthesis: `ImaterialC/A@6d43ba1e` (`Mimi/Reviews/2026-12-26_MIMI_Dual_AI_4Segment_Audit_Synthesis.md`)
- Segment 4 GPT Report: `ImaterialC/A@a3baae9a` (`Mimi/Reviews/2026-12-25_Audit_S4_Workpack_XUAT_Undo_GPT.md`: `S4-02`–`S4-08`)
- Segment 4 Qwen Report: `B1` (`validator.py` `_validate_glossary_free_row` JP-leak parity) & `B2` (`placeholder.py` `audit_unmasked_avoid` swallowed errors)

---

## 1. Objectives & Confirmed Problems to Solve

PR 8C closes the third and final wave of confirmed defects from the dual-AI 4-segment audit, focusing strictly on **Segment 4 integrity boundaries and crash recovery**:

1. **Crash-Resumable Full Undo (`P1-7` / `S4-06` — High):**
   - **Current defect:** `undo_run()` (`src/mimi/xuat/archiver.py:1080-1270`) preflights all updated destinations against their post-apply hash, restores files sequentially, and updates the DB run record only at the end. If a crash/error occurs after restoring file 1 of N, file 1 already holds its pre-run hash while the run stays `ACTIVE`; retrying `undo` fails preflight with a destination hash mismatch, and `scan_pending_apply_manifests()` / `undo --recover` does not recognize an interrupted undo.
   - **Target outcome:** Give full undo a clean write-ahead state machine (`UNDO_IN_PROGRESS` manifest/journal) and idempotent per-file classification (`post-apply hash` -> needs restore; `pre-run hash` / already absent for newly-created files -> already restored; anything else -> external edit, fail closed without `--force`), resumable cleanly via `mimi undo --latest` / `mimi undo --recover`.
2. **`--reconcile-missing` Ownership Preservation (`P1-8` / `S4-05` — Medium):**
   - **Current defect:** When a previously managed file is deleted externally and recreated via `reconcile_missing=True`, `exporter.py` records it under `created_managed_files` (`exporter.py:1124-1149`). Undoing or recovering that run deletes the pre-existing `managed_files` DB row (`archiver.py:1216-1218`, `897-899`), losing ownership tracking.
   - **Target outcome:** Distinguish newly created paths from recreated previously-managed missing paths in the apply manifest (persisting the pre-run `managed_files` row snapshot), so undo/recovery restores the pre-run `managed_files` row instead of deleting it.
3. **Local Assignment Ledger Integrity & Fail-Closed Enforcement (`P1-10` / `S4-02`, `S4-03` — Medium):**
   - **Current defect (`S4-02`):** When `import_responses()` is called with `assignments_dir` (e.g., ops collection), a missing per-workpack Assignment JSON silently falls back to `local_assignment = None` (`importer.py:801-817`), skipping `Assignment.finish()` token-count enforcement and allowing deleted required tokens to pass 7-gate validation.
   - **Current defect (`S4-03`):** `Assignment.from_local_state()` (`assignment.py:363-392`) reconstructs ledger items without validating embedded schema/hashes (`glossary_sha256`, `db_sha256`, `resolved_units_sha256`, `binding_sha256`) or verifying each ledger item's canonical `en` against `rule_view_data`, allowing a tampered local ledger to emit forged restored EN text.
   - **Target outcome:**
     - Fail closed when `assignments_dir` is provided and an expected ordinary workpack's Assignment file is absent (while keeping callers with `assignments_dir=None` and non-ordinary/skill packs cleanly supported).
     - Validate schema version and embedded digests against active snapshot/workpack binding metadata and cross-verify/rederive canonical `en` & token mappings from `rule_view_data` before restoration.
4. **Lossy Literal Uppercase `%3D` in XUAT Codec & Exporter (`P1-9` / `S4-04` — High):**
   - **Current defect:** `codec.py` decodes uppercase `%3D` as `=`, leaves literal `%3D` unchanged during `escape_xuat_field()`, hardcodes `has_percent3d_hazard = False` (`codec.py:576-585`), and `exporter.py` can emit already-reviewed rows containing literal `%3D` without a round-trip check, silently corrupting `%3D` into `=` on parse.
   - **Target outcome:** Accurately compute `has_percent3d_hazard` for real uppercase `%3D` ambiguity, enforce codec round-trip safety on exported lines (rejecting or safely handling lossy uppercase `%3D` rather than silently mutating meaning), and preserve lowercase `%3d` semantics.
5. **Remaining Segment 4 Hardening (`S4-07`, `S4-08`, `B1`, `B2`):**
   - `src/mimi/xuat/patterns.py`: Penalize unescaped wildcard dots (`.`, `.*`, `.+`) in `pattern_specificity_key()` so literal escaped `\.` patterns sort ahead of wildcards.
   - `src/mimi/workpack/warning_review.py`: Recompute canonical warning digest from stored `warnings` display records during `_validate_ack_dict()` and require exact match with `warning_digest`.
   - `src/mimi/glossary/placeholder.py`: Stop silently swallowing `(ValueError, GlossaryV4Error)` inside `audit_unmasked_avoid()` so Gate 5 fails closed on rejected inputs instead of returning empty findings.
   - `src/mimi/workpack/validator.py`: Add `contains_japanese()` defense-in-depth check to `_validate_glossary_free_row()`.

---

## 2. Open Design Questions & Risks for Smart Agent `/plan` Inspection

Smart Agent should inspect the actual codebase (`96238f35`) and **critique, simplify, or push back** on any overengineered or risky detail below before coding:

1. **Active-Dispatch Backward Compatibility for `S4-02` / `S4-03`:**
   - Check how `manifest.freeze()` currently writes `directory / "assignments" / f"{pid}.assignment.json"` and whether any existing active dispatch on disk (`20261225T142542Z_d8b306477ad4`) or existing test fixtures pass `assignments_dir` for packs that had zero glossary tokens (does `manifest.freeze()` always emit a file for every ordinary pack, or only when `assignments` dict is non-empty?).
   - Ensure the fail-closed check does not break legitimate already-frozen active dispatches or `import_responses(..., assignments_dir=None)` callers, and verify whether regenerating/cross-verifying ledger entries from `rule_view_data` + `entry_id` + `escaped_jp` is cleaner and stronger than hashing the mutable local JSON file alone.
2. **Exact XUAT `%3D` Policy (`S4-04`) vs. Kevga XUAT 5.6 Runtime Behavior:**
   - In Kevga XUnity.AutoTranslator, `=` in literal keys/values is escaped as `%3D` (uppercase) because XUAT's own parser unescapes `%3D -> =` unconditionally (there is no `%253D` double-unescape in XUAT).
   - Therefore, verify whether the right policy is **fail-closed rejection** of literal uppercase `%3D` (in `escape_xuat_field()` / `validate_translation()` / `exporter.py` round-trip guard) + setting `has_percent3d_hazard = True` in `parse_xuat_line()` when raw lines contain `%3D` outside escaped `=` contexts, AND check whether any real entry in `D:\Leave-it-to-Mimi\data\mimi.db` or `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` currently contains literal `%3D` (read-only check!).
3. **Lean Undo Journal Design (`S4-06` + `S4-05`):**
   - Keep `mimi undo` 100% glossary-independent and `SCHEMA_VERSION = "2"` (zero SQL schema migration).
   - Decide the cleanest on-disk journal representation inside `archive_dir / run_id` (e.g., `undo_manifest.json` written atomically before file mutations, recording per-file pre-run / post-apply hashes, pre-run `managed_files` metadata for `--reconcile-missing` paths, and `status: "UNDO_IN_PROGRESS" -> "UNDONE"`), and check how `scan_pending_apply_manifests()`, `run_launcher()` startup recovery prompt, and `undo --recover` / `undo --latest` should interact seamlessly without inventing duplicate state machines.
4. **Wildcard Specificity Scoring (`S4-07`):**
   - Check all 53 curated rules in `config/pattern_rules.json` and active `template_regex` patterns so penalizing unescaped `.` in `pattern_specificity_key()` does not unintentionally reorder any existing curated rules or break `test_pr4a_regex_and_templates.py`.
5. **Scope Guard:**
   - Keep `src/mimi/ops/protocol.py` untouched (zero `mimi.*` imports), keep `config/default_config.json` portable defaults untouched, and keep all live files (`data/mimi.db`, `data/skill_effects/state.json`, `workspace/`, `D:\Mimi\jobs\...`, `PriconneRe-TL`) strictly read-only during planning.

---

## 3. Expected Plan Output from Smart Agent

Inspect the target modules in `ImaterialC/Leave-it-to-Mimi` (`96238f35`), verify Open Questions 1–5 against the actual source (and read-only checks on local DB if useful), and publish the finalized, critiqued plan to `ImaterialC/A` at `Mimi/Plans/2026-12-26_MIMI_PR8C_Audit_Hardening_Final_Plan.md` covering:
- Concrete recommendations & any pushback on Open Questions 1–5,
- Exact file-by-file design & state-machine transitions (`UNDO_IN_PROGRESS`, `recreated_managed_files`, `Assignment` verification, `%3D` guard),
- Concise regression test plan for Chores Agent (`tests/test_pr8c_audit_hardening.py`).
