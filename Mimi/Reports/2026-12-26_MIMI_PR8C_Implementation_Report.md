# Leave-it-to-Mimi — PR 8C Core Implementation Report

**Date:** 2026-12-26  
**Repo:** `ImaterialC/Leave-it-to-Mimi`  
**Branch:** `fix/audit-p8c-xuat-assignment-undo` (from `main` @ `96238f35dce535cae34e07a9804be35444c14608`)  
**Plan Reference:** `ImaterialC/A@31f3137b` (`Mimi/Plans/2026-12-26_MIMI_PR8C_Audit_Hardening_Implementation_Plan.md`, v3)  
**Verification State:** Single `python -m py_compile` syntax check only; pytest, ruff, diff-check, commit, merge, and push are handed off to Chores Agent.

---

## Changes

- **`src/mimi/xuat/archiver.py` (`S4-06`, `S4-05`):**
  - Updated `scan_pending_apply_manifests()` to recognize `UNDO_IN_PROGRESS` as a pending interrupted operation (including when `store=None`) and treat `UNDONE` alongside `ROLLED_BACK` as terminal.
  - Added shared 3-state helpers `_plan_undo_actions()`, `_execute_undo_actions()`, and `_apply_undo_db_updates()`.
  - Made full-run `undo_run()` write-ahead (`COMMITTED` -> `UNDO_IN_PROGRESS` -> file mutations -> idempotent DB commit -> `UNDONE`), resumable after mid-undo or post-DB-commit crashes, while keeping selective `target_file` undo blocked on `UNDO_IN_PROGRESS` and post-modified `archived_files` idempotent via `"append"`.
  - Extended `recover_interrupted_apply()` to complete `UNDO_IN_PROGRESS` runs to `UNDONE` and restore pre-run `managed_files` rows for `recreated_managed_files`.
- **`src/mimi/xuat/exporter.py` (`S4-05`, `S4-04`):**
  - Recorded missing previously-managed destinations under `--reconcile-missing` in `recreated_managed_files` (with pre-run `managed_files` metadata) instead of `created_managed_files`.
  - Added `strip_dotnet_whitespace`-aware literal line round-trip verification (`CODEC_ROUNDTRIP_FAIL`) after `literal_line = f"{ek}={ev}"`.
- **`src/mimi/xuat/codec.py` (`S4-04`):**
  - Rejected literal uppercase `%3D` in `escape_xuat_field()` and `_encode_for_texthelper_regex()` with `XuatCodecError` while preserving `=` -> `%3D` and lowercase `%3d`.
  - Updated `parse_xuat_line()` `has_percent3d_hazard` to `had_p3d` on `regex` lines and `"%253D"` on literal `entry` lines (preserving `has_percent3d_escape` and existing `<color%3D#RRGGBB>` / `test_xuat_codec_and_forms.py` semantics).
- **`src/mimi/glossary/assignment.py` (`S4-03`):**
  - Added `LOCAL_STATE_SCHEMA_VERSION = 1` and optional `confirmed_mentions` serialization in `to_local_state()`.
  - Hardened `Assignment.from_local_state()` with strict `schema_version`, 4-digest validation (`glossary_sha256`, `db_sha256`, `resolved_units_sha256`, `binding_sha256`), and `speaker`/`confirmed_mentions`-aware canonical ledger re-derivation (`verify_canonical=True`).
- **`src/mimi/workpack/importer.py`, `src/mimi/ops/manifest.py`, `src/mimi/ops/collector.py` (`S4-02`, `S4-03`):**
  - Moved `assignments_dir` loading & validation to Phase 2 (`_ReadyPack.local_assignment`), failing closed via `_reject(..., is_drift=True)` on missing/unsafe/tampered/line-deleted Assignment files and verifying every non-regex representative `source`.
  - In `manifest.py:freeze()`, required every ordinary pack to have a local Assignment entry when `assignments is not None`, emitted additive `assignment_sha256` on ordinary pack specs (excluded from worker `ASSIGNMENT.json`), and forwarded it from `collector.py` into `ops_receipts` / `ops_partial_receipts`.
- **`src/mimi/xuat/patterns.py` & `src/mimi/xuat/ownership.py` (`S4-07`):**
  - Replaced `_REGEX_META_STRIP_RE` with single-pass `_SPECIFICITY_TOKEN_RE` returning 4-tuple `(-fixed_literals, wildcard_dots, -len(pattern), pattern)`; updated `ownership.py` fallback tuples at lines 1402 & 1416 to `(0, 0, 0, "")`.
- **`src/mimi/workpack/warning_review.py` (`S4-08`):**
  - Enforced strict 6-key schema/type validation on stored `warnings` items and verified `compute_warning_digest(stored_hits) == data["warning_digest"]` in `_validate_ack_dict()`.
- **`src/mimi/glossary/placeholder.py` & `src/mimi/workpack/validator.py` (`B1`, `B2`):**
  - Removed silent `except (ValueError, GlossaryV4Error)` swallowing in `audit_unmasked_avoid()`, caught `(GlossaryV4Error, ValueError)` at Gate 5 in `validate_translation()`, and added Gate 4 `contains_japanese()` check to `_validate_glossary_free_row()`.
- **Tests prepared for Chores Agent:**
  - Fixed `tests/test_glossary_v4_core.py::test_engine_audit_avoid` (previously passed a `dict` as `context`).
  - Added `tests/test_pr8c_audit_hardening.py` covering `S4-02`–`S4-08`, `B1`, and `B2`.

---

## Test Focus

1. `tests/test_pr8c_audit_hardening.py` (all 9 regression tests covering crash-resumable undo, post-DB-commit crash, `--reconcile-missing` undo, Assignment missing/tampered/line-deleted/speaker parity, `%3D` rejection & hazard semantics, `pattern_specificity_key`, `warning_review` digest binding, `audit_unmasked_avoid` propagation, and `JP_LEAK` in `_validate_glossary_free_row`).
2. `tests/test_glossary_v4_core.py`, `tests/test_xuat_codec_and_forms.py`, `tests/test_pr4a_regex_and_templates.py`, `tests/test_export_routing_and_indexing.py`, `tests/test_pr8a_audit_hardening.py`, `tests/test_pr8b_audit_hardening.py`, and full `pytest -q` suite.
3. Verify `src/mimi/ops/protocol.py` is untouched (`git diff --name-only` excludes it, AST confirms zero `mimi.*` imports) and `src/mimi/db/schema.sql` is untouched.

---

## Remaining Chores

- Run scoped `ruff check` on all changed/new Python files (fix any lint/import issues such as unused imports in `tests/test_pr8c_audit_hardening.py`).
- Run `pytest -q tests/test_pr8c_audit_hardening.py tests/test_glossary_v4_core.py tests/test_xuat_codec_and_forms.py` and then full `pytest -q`.
- Run `git diff --check` and confirm `src/mimi/ops/protocol.py`, `src/mimi/db/schema.sql`, and `config/default_config.json` are untouched.
- If all checks pass cleanly: commit on `fix/audit-p8c-xuat-assignment-undo`, fast-forward/merge into `main`, push `main` to `origin`, delete the merged feature branch (local/remote if pushed), and publish a brief verification report to `ImaterialC/A`.
