# Leave-it-to-Mimi — PR 8C Implementation Plan (v2 — Complete Technical Spec)

**Date:** 2026-12-26  
**Author:** Lead Project AI (ready for Smart Agent peer review, critique, and refinement before coding)  
**Target Repo & Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `96238f35dce535cae34e07a9804be35444c14608` (post PR 8A `30f26606` & PR 8B `96238f35`)  
**Target Branch (once approved):** `fix/audit-p8c-xuat-assignment-undo`  
**Audit References:**
- Dual-AI Synthesis: `ImaterialC/A@6d43ba1e` (`Mimi/Reviews/2026-12-26_MIMI_Dual_AI_4Segment_Audit_Synthesis.md`)
- Segment 4 GPT Audit: `ImaterialC/A@a3baae9a` (`S4-02`–`S4-08`)
- Segment 4 Qwen Audit: `B1` (`validator.py`) & `B2` (`placeholder.py`)

---

## 1. Design Principles & Non-Negotiable Invariants

1. **Zero SQL schema migrations:** Keep `SCHEMA_VERSION = "2"` untouched (`src/mimi/db/schema.sql`).
2. **100% glossary-independent recovery:** `mimi undo` (including `--list`, `--latest`, `--run-id`, `--recover`) must never require loading Glossary v4.
3. **Zero `mimi.*` imports in `protocol.py`:** `src/mimi/ops/protocol.py` stays completely untouched in PR 8C.
4. **Backward compatibility with live workspace & active runs:** Existing `archive_runs` / legacy `manifest.json` files (without `recreated_managed_files` or `UNDO_IN_PROGRESS`) and existing active dispatches must continue working cleanly without forcing a reset.
5. **Portable defaults & live-data safety:** Leave `config/default_config.json` and all live workspace/external files untouched.

---

## 2. Module-by-Module Implementation Specification

### 2.1 Crash-Resumable Full Undo (`src/mimi/xuat/archiver.py`) — `S4-06`

#### Root Cause
`undo_run()` (`archiver.py:1080-1270`) validates all destinations against `post_sha256`, mutates files sequentially (`unlink` / `_atomic_write_bytes`), and commits `archive_runs.status = 'UNDONE'` only after the loop finishes. Crashing partway through leaves restored files at `pre_sha256` while the DB run stays `ACTIVE`; retrying `undo` fails preflight with a destination hash mismatch, and `scan_pending_apply_manifests()` does not detect interrupted undos.

#### Concrete Design
Reuse the existing run manifest (`archive_dir / <run_id> / manifest.json`) instead of inventing a second journal file:

1. **Manifest state machine:**
   - Valid `manifest["state"]` values: `"IN_PROGRESS"`, `"COMMITTED"`, `"UNDO_IN_PROGRESS"`, `"UNDONE"`, `"ROLLED_BACK"`.
   - Update `scan_pending_apply_manifests()` (`archiver.py:139-250`):
     - Treat `"UNDONE"` alongside `"ROLLED_BACK"` as terminal (skip).
     - Recognize `"UNDO_IN_PROGRESS"` as a pending interrupted operation (NEVER `"CORRUPT"`), recording `reason = "UNDO_IN_PROGRESS manifest left by interrupted full undo"`.
     - Because `export_translations(..., apply_to_tl=True)` and `sync_manual_edits()` call `scan_pending_apply_manifests()`, an interrupted undo automatically blocks new applies (`InterruptedApplyError`) and surfaces in `mimi undo --list` and `mimi.bat` startup recovery.

2. **3-state idempotent file planner helper (`_plan_undo_actions(...)`):**
   Extract a shared helper used by both `undo_run()` (full-run mode) and `recover_interrupted_apply()`:
   - Inputs: `manifest`, `run_dir`, `tl_text_dir`, `allow_already_restored: bool` (`True` when `manifest["state"] in ("IN_PROGRESS", "UNDO_IN_PROGRESS")` or uncommitted `"COMMITTED"`; `False` on a fresh `"COMMITTED"` undo unless `force=True`).
   - For every entry across `created_managed_files`, `recreated_managed_files`, `updated_managed_files`, `removed_managed_files`, `archived_files`, `archived_empty_files`:
     - Verify path confinement (`tl_text_dir.resolve()`, no symlinks) and backup integrity (`_sha256_bytes(backup) == pre_sha256`).
     - Classify current destination state:
       - **`created_managed_files` / `recreated_managed_files`:**
         - `not exists`: `"noop"` if `allow_already_restored` else `"external_drift"` (note: for fresh undo on `created_managed_files`, preserve existing missing-created tolerance if already absent).
         - `exists and post_sha and cur_sha == post_sha`: `"unlink"`.
         - otherwise: `"external_drift"`.
       - **`updated_managed_files`:**
         - `exists and pre_sha and cur_sha == pre_sha and allow_already_restored`: `"noop"`.
         - `exists and post_sha and cur_sha == post_sha`: `"restore"`.
         - otherwise: `"external_drift"`.
       - **`removed_managed_files` / `archived_empty_files`:**
         - `exists and pre_sha and cur_sha == pre_sha and allow_already_restored`: `"noop"`.
         - `not exists`: `"restore"`.
         - otherwise: `"external_drift"`.
       - **`archived_files`:**
         - `exists and pre_sha and cur_sha == pre_sha and allow_already_restored`: `"noop"`.
         - `exists and post_sha and cur_sha == post_sha`: `"restore"`.
         - If `full_undo` (not `recover_interrupted_apply`): preserve existing post-modified UTF-8 line-append behavior when edited post-archival; if resuming `UNDO_IN_PROGRESS`, already-restored `pre_sha` is `"noop"`.
   - If any item is `"external_drift"` and `not force`: raise `RuntimeError` listing drifted paths **without mutating any file or manifest**.

3. **Write-ahead full-run undo execution (`undo_run(..., target_file=None)`):**
   - When checking `scan_pending_apply_manifests()` at entry of `undo_run()`:
     - Allow resuming when the ONLY pending manifest is `UNDO_IN_PROGRESS` for the **target `run_id`** itself (still block if a *different* run has a pending `IN_PROGRESS` / `CORRUPT` / `UNDO_IN_PROGRESS` manifest).
   - Step A (Write-ahead): If `manifest["state"] != "UNDO_IN_PROGRESS"`, set `manifest["state"] = "UNDO_IN_PROGRESS"`, `manifest["undo_started_at"] = now`, and flush via `_atomic_write_json(manifest_path, manifest)` **before** touching any file in `tl_text_dir`.
   - Step B (File mutations): Remove stale `.mimi.tmp` files for planned targets, then execute only `"unlink"` / `"restore"` / `"append"` actions (skipping `"noop"`).
   - Step C (Atomic DB commit): Inside `with store.transaction() as conn:`, guard DB mutations with `existing_status = conn.execute("SELECT status FROM archive_runs WHERE run_id = ?", (rid,)).fetchone()["status"]`:
     - Only apply `archive_runs`, `archived_lines`, and `managed_files` updates if `existing_status == "ACTIVE"` (making crash-between-DB-commit-and-manifest-flip 100% idempotent).
   - Step D (Finalize manifest): Set `manifest["state"] = "UNDONE"`, `manifest["undone_at"] = now`, and flush via `_atomic_write_json(manifest_path, manifest)`.

4. **Unified `recover_interrupted_apply()` support:**
   - When `target["state"] == "UNDO_IN_PROGRESS"`:
     - If `dry_run=True`, return the exact 3-state action preview (`noop`, `unlink`, `restore`, `external_drift`) without mutating disk/DB/manifest.
     - Otherwise complete the interrupted undo using the exact same Step B -> Step C -> Step D path (flipping final state to `"UNDONE"` and returning `files_restored`, `files_removed`, `external_drift`).

---

### 2.2 `--reconcile-missing` Ownership Preservation (`src/mimi/xuat/exporter.py`, `src/mimi/xuat/archiver.py`) — `S4-05`

#### Root Cause
In `exporter.py:1124-1149`, when `not dest.is_file()` during `--apply`, the path is appended to `manifest["created_managed_files"]` regardless of whether `p.rel_path in known_managed`. Under `--reconcile-missing`, a previously managed file that was deleted externally is recreated, recorded as `created_managed_files`, and then its pre-existing `managed_files` row is deleted on `undo_run()` (`archiver.py:1216-1218`) or `recover_interrupted_apply()` (`archiver.py:897-899`).

#### Concrete Design
1. **`src/mimi/xuat/exporter.py`:**
   - Add `"recreated_managed_files": []` to the write-ahead manifest initialized at `exporter.py:777`.
   - In the pre-write manifest population loop:
     - If `dest.is_file()`: append to `updated_managed_files` (unchanged).
     - Else if `p.rel_path in known_managed`: append to `manifest["recreated_managed_files"]`:
       ```python
       mrow = known_managed[p.rel_path]
       manifest["recreated_managed_files"].append(
           {
               "rel_path": p.rel_path,
               "post_sha256": p.content_sha256,
               "prev_sha256": str(mrow["file_sha256"]),
               "category": str(mrow["category"]),
               "unit_id": mrow["unit_id"],
               "prev_entry_count": int(mrow["entry_count"]),
               "prev_min_status": str(mrow["min_status"]),
               "prev_last_run_id": str(mrow["last_run_id"]),
               "prev_updated_at": str(mrow["updated_at"]),
           }
       )
       ```
     - Else (`not dest.is_file()` and `p.rel_path not in known_managed`): append to `manifest["created_managed_files"]` (unchanged).
2. **`src/mimi/xuat/archiver.py` (`undo_run()` & `recover_interrupted_apply()`):**
   - **Filesystem action:** Treat `recreated_managed_files` identically to `created_managed_files` on disk (unlink when matching `post_sha256` + prune empty managed dirs; `noop` if already absent; `external_drift` if modified).
   - **SQLite `managed_files` action:** Restore the pre-run `managed_files` row via `INSERT ... ON CONFLICT(rel_path) DO UPDATE` using `category`, `unit_id`, `prev_sha256`, `prev_entry_count`, `prev_last_run_id`, `prev_updated_at`, `prev_min_status` — **never** `DELETE FROM managed_files`.
   - Legacy manifests lacking `"recreated_managed_files"` default cleanly via `manifest.get("recreated_managed_files", [])`.

---

### 2.3 Local Assignment Fail-Closed & Tamper-Evident Integrity (`src/mimi/glossary/assignment.py`, `src/mimi/workpack/importer.py`, `src/mimi/ops/manifest.py`) — `S4-02`, `S4-03`

#### Root Causes
- `S4-02`: `importer.py:801-817` sets `local_assignment = None` if `(assignments_dir / f"{pack.wp_id}.assignment.json")` does not exist, silently bypassing `Assignment.finish()` token-count enforcement.
- `S4-03`: `Assignment.from_local_state()` (`assignment.py:363-392`) loads serialized `ledger` items without verifying `schema_version`, embedded digests (`glossary_sha256`, `db_sha256`, `resolved_units_sha256`, `binding_sha256`), or whether each ledger item's `en` / `slot_en` matches the canonical Glossary v4 `rule_view_data`.

#### Concrete Design
1. **`src/mimi/glossary/assignment.py` (`Assignment.from_local_state`):**
   - Extend signature with backward-compatible optional verification kwargs:
     ```python
     @classmethod
     def from_local_state(
         cls,
         state: Mapping[str, Any],
         *,
         root: Path,
         rule_view_data: Mapping[str, Any],
         expected_glossary_sha256: str | None = None,
         expected_db_sha256: str | None = None,
         expected_resolved_units_sha256: str | None = None,
         expected_binding_sha256: str | None = None,
         verify_canonical: bool = True,
     ) -> Assignment:
     ```
   - **Strict metadata validation:**
     - Reject non-mapping `state`, wrong/missing `schema_version` (must match `LOCAL_STATE_SCHEMA_VERSION`), missing/non-mapping `lines`.
     - For each provided `expected_*_sha256` (`glossary_sha256`, `db_sha256`, `resolved_units_sha256`, `binding_sha256`), require exact equality with `state.get(...)` (fail closed with `ValueError` on mismatch or missing field).
   - **Canonical ledger cross-verification (`verify_canonical=True`):**
     - Instantiate a fresh `Assignment(root=root, rule_view_data=rule_view_data)` (using `GlossaryPlaceholderEngine(rule_view_data)`).
     - For every `(line_id, line_rec)` in `state["lines"]`:
       - Require exact string `escaped_jp`, valid `context`, and list `ledger`.
       - Re-run `fresh.add(line_id, escaped_jp, context=context)` (or `engine.substitute(...)` with the line's exact `escaped_jp` and `context`) to derive the authoritative canonical ledger from `rule_view_data`.
       - Compare the serialized canonical ledger (every `(token, entry_id, en, slot_en)` in order) against `line_rec["ledger"]`; raise `ValueError(f"Tampered or stale local Assignment ledger for line {line_id!r}")` on ANY divergence.
     - This guarantees a tampered local JSON (`ledger[0]["en"] = "Forged Translation"`) can **never** inject arbitrary restored EN text, even when all four outer hashes are forged or unchanged.

2. **`src/mimi/ops/manifest.py` (`freeze()`):**
   - Confirm `freeze()` writes `directory / "assignments" / f"{pid}.assignment.json"` for **every** ordinary pack in `packs` when `assignments` is passed (including ordinary packs with 0 matched glossary tokens — write an empty-lines valid local state file if not already written), so the presence invariant is 100% deterministic for every dispatched ordinary pack.
   - Optionally record `assignment_ledger_sha256` in `manifest.json` per ordinary pack spec (additive, optional field so already-frozen active runs remain compatible).

3. **`src/mimi/workpack/importer.py` (`import_responses()`):**
   - When `assignments_dir is not None`:
     - Require `assign_path = assignments_dir / f"{pack.wp_id}.assignment.json"` to exist and be a regular non-symlink file. If absent, **fail closed** (record parse/drift error and reject the pack before writing any translations — never fall back to `local_assignment = None`!).
     - Parse JSON strictly via `parse_json_unique_object()`.
     - Pass all 4 expected digests (`glossary.tree_sha256`, `snap_info.db_sha256`, `snap_info.resolved_units_sha256`, `pack.binding_sha256`) into `Assignment.from_local_state(..., verify_canonical=True)`.
     - Verify every representative entry in `pack.targets` that appears in `local_assignment` has `escaped_jp == escape_xuat_field(entry["decoded_jp"], is_key=True)` (preventing line-key substitution).
     - Note: When `assignments_dir is None` (direct legacy/manual `mimi import` without an ops dispatch), existing behavior remains untouched.

---

### 2.4 Lossy Literal Uppercase `%3D` in XUAT Codec & Exporter (`src/mimi/xuat/codec.py`, `src/mimi/xuat/exporter.py`) — `S4-04`

#### Root Cause & Kevga XUAT Dialect Constraint
In Kevga `XUnity.AutoTranslator`, `=` inside literal keys/values is escaped as uppercase `%3D`, and XUAT's loader unconditionally replaces `%3D` -> `=` with no double-escape mechanism (`%253D` is treated literally as `%253D`, NOT `%3D`). Therefore, a literal uppercase `%3D` cannot be represented losslessly in a literal XUAT `key=value` line. Meanwhile, `escape_xuat_field()` currently leaves literal `%3D` unchanged, `parse_xuat_line()` hardcodes `has_percent3d_hazard = False`, and `exporter.py` emits already-`REVIEWED` translations without checking codec round-trip fidelity.

#### Concrete Design
1. **`src/mimi/xuat/codec.py`:**
   - In `escape_xuat_field(text: str, *, is_key: bool) -> str`:
     - Before replacing `"=" -> "%3D"`, check `if "%3D" in text:` and raise `XuatCodecError("Field contains literal uppercase '%3D', which cannot round-trip losslessly in XUAT literal mappings (decoded as '=')")`.
     - Preserve lowercase `"%3d"` unchanged (Kevga XUAT only unescapes uppercase `%3D`).
   - In `parse_xuat_line()` (`codec.py:576-585`):
     - Compute `has_percent3d_hazard = ("%3D" in raw_key or "%3D" in raw_val)` accurately on literal `entry` lines (or verify exact existing test expectations in `tests/test_xuat_codec_and_forms.py` — note: check whether `test_xuat_codec_and_forms.py` tests `has_percent3d_hazard` on a normal escaped `=` like `A%3DB=C`; if existing tests expect `False` for `A%3DB=C`, clarify exact hazard predicate cleanly in the plan review!).
     - *Concrete nuance to verify against `tests/test_xuat_codec_and_forms.py`:* `A%3DB=C` is how XUAT legitimately encodes `A=B`! So in `parse_xuat_line()`, `%3D` on disk IS indistinguishable from an escaped `=` (which is why `has_percent3d_hazard` was originally intended to flag raw corpus lines that contain `%3D` so `seeder.py` doesn't blindly trust ambiguous lines, OR `escape_xuat_field` rejecting literal `%3D` prevents Mimi from ever emitting lossy `%3D`). Smart Agent should check `tests/test_xuat_codec_and_forms.py` & `seeder.py:189-191` during review to confirm exact backward-compatible semantics for `has_percent3d_hazard`.
2. **`src/mimi/xuat/exporter.py`:**
   - Add an explicit round-trip verification inside the literal emission path (and `_check_output_guards()`):
     - Because `escape_xuat_field()` rejects literal `"%3D"`, any pre-existing `REVIEWED` DB row containing literal `"%3D"` raises `XuatCodecError` (incrementing `skipped_codec` with a clear warning, never silently emitting a corrupted line to `0_MasterDB/`).
     - Additionally assert round-trip integrity on every emitted literal line: `rt = parse_xuat_line(literal_line, 1)` must satisfy `rt.kind == "entry" and rt.decoded_key == export_jp and rt.decoded_value == export_en` — if not, raise `ExportValidationError` / fail closed so no silent corruption can ever reach disk.

---

### 2.5 Remaining Segment 4 Hardening (`patterns.py`, `warning_review.py`, `placeholder.py`, `validator.py`)

1. **`src/mimi/xuat/patterns.py` (`pattern_specificity_key` — `S4-07`):**
   - Replace naive `_REGEX_META_STRIP_RE.sub("", pattern)` with a single-pass regex tokenizer `_SPECIFICITY_TOKEN_RE` that classifies tokens in order:
     - Escaped shorthand classes (`\\[dDwWsSbB]`) -> non-literal wildcard/class (0 fixed literals, +0 wildcard dot).
     - Other escaped literal chars (`\\.`) -> **+1 fixed literal** (so `\.` counts as a concrete literal dot!).
     - Character classes (`\[[^\]]*\]`), group openers/closers (`\(\?:`, `[()]`), anchors/alternation/quantifiers (`[?*+^$|{}]`, `\{[0-9,]+\}`) -> 0 fixed literals.
     - Unescaped wildcard dot (`.`) -> **0 fixed literals, +1 wildcard penalty**.
     - Any other ordinary character -> **+1 fixed literal**.
   - Return `(-fixed_literal_count, wildcard_dot_count, -len(pattern), pattern)`.
   - Verify on GPT's repro:
     - `^A\.BCDE$` -> `(-6, 0, -9, '^A\\.BCDE$')` (literal dot counted, 0 wildcards)
     - `^A.*BCDE$` -> `(-5, 1, -9, '^A.*BCDE$')` (unescaped `.` not counted as literal, 1 wildcard)
     - Sorted order: `['^A\\.BCDE$', '^A.*BCDE$']` (literal wins!).
   - Also check `ownership.py:1288,1302` literal fallback tuple shape `(0, 0, "")` -> update to `(0, 0, 0, "")` so tuple comparison types match cleanly.

2. **`src/mimi/workpack/warning_review.py` (`_validate_ack_dict` — `S4-08`):**
   - Inside `_validate_ack_dict()`, after validating each dict in `raw["warnings"]`, reconstruct `WarningAvoidHit(...)` objects from those stored display records, compute `recomputed_warning_digest = compute_warning_digest(stored_hits)`, and require `recomputed_warning_digest == stored_warning_digest`.
   - Raise `WarningAckError("Stored warning display records do not match warning_digest")` on any mismatch.

3. **`src/mimi/glossary/placeholder.py` (`audit_unmasked_avoid` — Qwen `B2`):**
   - Remove the silent `except (ValueError, GlossaryV4Error): return [], [], []` at `placeholder.py:735-738` so invalid sentinel inputs (`[[G_...`), oversized inputs (`> MAX_INPUT_CHARS`), or ledger overflow (`> MAX_LEDGER_ITEMS`) propagate cleanly to `validator.py:316-325` and produce a hard Gate 5 error instead of silently returning zero findings.

4. **`src/mimi/workpack/validator.py` (`_validate_glossary_free_row` — Qwen `B1`):**
   - Add Gate 4 `contains_japanese(cleaned_en)` check inside `_validate_glossary_free_row()` (mirroring `validate_translation()` L291-300) so glossary-free approval paths cannot promote translations with residual kana/kanji.

---

## 3. Exact Files Expected to Change

| File | Scope |
|---|---|
| `src/mimi/xuat/archiver.py` | `UNDO_IN_PROGRESS` write-ahead undo, 3-state `_plan_undo_actions()`, resumable `undo_run()` & `recover_interrupted_apply()`, `recreated_managed_files` DB row restoration |
| `src/mimi/xuat/exporter.py` | `recreated_managed_files` manifest section on `--reconcile-missing`, literal export round-trip guard |
| `src/mimi/xuat/codec.py` | Fail-closed rejection of literal uppercase `%3D` in `escape_xuat_field()`, accurate `has_percent3d_hazard` |
| `src/mimi/xuat/patterns.py` | Token-aware `pattern_specificity_key()` penalizing unescaped `.` and counting escaped literals |
| `src/mimi/xuat/ownership.py` | Match 4-tuple fallback `(0, 0, 0, "")` for `pattern_specificity_key()` sort key |
| `src/mimi/glossary/assignment.py` | Strict schema/digest validation + canonical ledger cross-verification in `Assignment.from_local_state()` |
| `src/mimi/workpack/importer.py` | Fail closed on missing local Assignment when `assignments_dir` is given; pass all 4 digests & verify `escaped_jp` |
| `src/mimi/ops/manifest.py` | Ensure `freeze()` emits a local Assignment file for every dispatched ordinary pack |
| `src/mimi/workpack/warning_review.py` | Recompute and verify `warning_digest` from stored `warnings` display list in `_validate_ack_dict()` |
| `src/mimi/glossary/placeholder.py` | Propagate `(ValueError, GlossaryV4Error)` out of `audit_unmasked_avoid()` |
| `src/mimi/workpack/validator.py` | Add `contains_japanese()` Gate 4 check to `_validate_glossary_free_row()` |
| `tests/test_pr8c_audit_hardening.py` | New focused regression test suite (authored by Chores Agent) |

---

## 4. Verification & Acceptance Test Plan (Chores Agent)

1. **Crash-resumable full undo (`S4-06`):** Apply 2 runs updating 2 managed files -> inject `RuntimeError` during restore of file 2 in `undo_run()` -> assert `manifest.json` is `"UNDO_IN_PROGRESS"`, `scan_pending_apply_manifests()` detects it, new `export --apply` raises `InterruptedApplyError`, retry `undo_run()` (and separately `recover_interrupted_apply()`) completes cleanly with `status == "UNDONE"` and file 1 skipped as `noop` -> assert external edit to file 2 after crash still fails closed without `--force`.
2. **`--reconcile-missing` ownership preservation (`S4-05`):** Apply -> delete managed file externally -> apply with `reconcile_missing=True` -> assert file is in `recreated_managed_files` (NOT `created_managed_files`) -> run `undo_run()` -> assert file is removed on disk AND pre-existing `managed_files` DB row is restored intact (same for `recover_interrupted_apply()`).
3. **Local Assignment fail-closed & tamper rejection (`S4-02`, `S4-03`):**
   - `import_responses(..., assignments_dir=dir)` with missing `<wp_id>.assignment.json` -> fails closed (pack rejected, zero writes).
   - Tampering `ledger[0]["en"] = "Forged Translation"` or any embedded digest (`glossary_sha256`, `db_sha256`, `resolved_units_sha256`, `binding_sha256`) -> `Assignment.from_local_state()` and `import_responses()` reject cleanly.
   - `import_responses(..., assignments_dir=None)` remains backward-compatible.
4. **XUAT `%3D` safety (`S4-04`):** `escape_xuat_field("Literal %3D", is_key=False)` raises `XuatCodecError`; `escape_xuat_field("A=B", is_key=True)` -> `"A%3DB"` succeeds; lowercase `"%3d"` succeeds and round-trips; staged export with pre-existing `REVIEWED` row containing literal `"%3D"` never writes a lossy line.
5. **Remaining Segment 4 gates (`S4-07`, `S4-08`, `B1`, `B2`):**
   - `sorted(["^A.*BCDE$", r"^A\.BCDE$"], key=pattern_specificity_key) == [r"^A\.BCDE$", "^A.*BCDE$"]`, and all 53 `config/pattern_rules.json` rules pass `test_pr4a_regex_and_templates.py`.
   - Mutating stored `warnings[0]["avoid_literal"]` / `matched_text` fails `_validate_ack_dict()` with `WarningAckError`.
   - `audit_unmasked_avoid("ペコリーヌ[[G_x", "Pecorine", context="dialogue")` raises instead of returning `([], [], [])`.
   - `_validate_glossary_free_row()` flags `"こんにちは World"` with `JP_LEAK`.
6. **Gates:** Scoped `ruff` (0 findings), full Windows Python 3.12 `pytest -q` (100% PASS), AST check `protocol.py` untouched & zero `mimi.*` imports, `git diff --check`, and live DB read-only `%3D` scan confirming zero live regressions.
