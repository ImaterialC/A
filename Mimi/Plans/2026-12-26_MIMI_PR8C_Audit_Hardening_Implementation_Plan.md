# Leave-it-to-Mimi — PR 8C Implementation Plan (v3 — Codebase-Verified Spec)

**Date:** 2026-12-26  
**Authors:** Lead Project AI (v2) + Smart Agent Peer Review & Stress-Test (v3)  
**Target Repo & Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `96238f35dce535cae34e07a9804be35444c14608` (post PR 8A `30f26606` & PR 8B `96238f35`)  
**Target Branch (once approved):** `fix/audit-p8c-xuat-assignment-undo`  
**Audit References:**
- Dual-AI Synthesis: `ImaterialC/A@6d43ba1e` (`Mimi/Reviews/2026-12-26_MIMI_Dual_AI_4Segment_Audit_Synthesis.md`)
- Segment 4 GPT Audit: `ImaterialC/A@a3baae9a` (`S4-02`–`S4-08`)
- Segment 4 Qwen Audit: `B1` (`validator.py`) & `B2` (`placeholder.py`)

---

## 0. v2 -> v3 Peer-Review Findings & Empirical Verification

Stress-testing v2 against `main @ 96238f35`, the existing test suite, and live local data (`D:\Leave-it-to-Mimi\data\mimi.db`, `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`, and 487 live `.assignment.json` files from dispatch `20261225T142542Z_d8b306477ad4`) uncovered **8 concrete flaws** in v2 that are resolved in v3:

1. **`Assignment.from_local_state()` field name & speaker/mentions parity (`S4-03`):**
   - `to_local_state()` serializes `"source"`, **not** `"escaped_jp"`.
   - Re-deriving via `fresh.add(line_id, source, context=context)` **without `speaker`** failed on **16 / 3,635 live lines** (context-gated protagonist nicknames such as `騎士くん`/`主さま` require `speaker`). Passing `speaker=rec["speaker"]` (and optional `confirmed_mentions`) achieved **0 / 3,635 mismatches** across all 487 real `.assignment.json` files.
2. **`importer.py` Phase 2 vs Phase 3 placement & line-deletion gap (`S4-02`, `S4-03`):**
   - Loading `assignments_dir` in Phase 2 (attaching `local_assignment` to `_ReadyPack`) routes missing/corrupt/tampered Assignment files through `_reject(..., is_drift=True)` with zero DB writes instead of raising mid-Phase 3.
   - Must also verify every non-regex representative `rep_eid` in `pack.targets` is **present** in `local_assignment.original` with `source == escape_xuat_field(decoded_jp, is_key=True)` (closing a line-deletion bypass).
3. **`codec.py` `has_percent3d_hazard` backward-compatibility (`S4-04`):**
   - Setting `has_percent3d_hazard = ("%3D" in raw_key or "%3D" in raw_val)` on literal `entry` lines would **break `tests/test_xuat_codec_and_forms.py:95`** (`a%3Db=c%3Dd\ne` asserts `has_percent3d_escape is True` and `has_percent3d_hazard is False`) and **break `seeder.py:189`** for every `<color%3D#RRGGBB>` corpus line.
   - Instead: keep `has_percent3d_escape = had_p3d`, and set `has_percent3d_hazard = True` for actual `%3D` hazards: `had_p3d` on `regex` lines (regexes must use `\=`), or `"%253D"` (failed double-escape) on literal `entry` lines.
   - Empirical DB scan confirmed **0 literal uppercase `%3D`** across `mimi.db` (`entries`, `translations`, `tl_corpus_entries`) and all 380 tables of `master_cdb_derived.db`.
4. **`exporter.py` round-trip key normalization (`S4-04`):**
   - `escape_xuat_field(export_jp, is_key=True)` calls `strip_dotnet_whitespace(export_jp)`. The round-trip assertion must compare `rt.decoded_key == strip_dotnet_whitespace(export_jp)` (not raw `export_jp`) so MasterDB keys with outer whitespace never falsely fail export.
5. **`archiver.py` crash-after-DB-commit & post-modified `archived_files` resume (`S4-06`):**
   - If `undo_run()` crashes between DB commit (`status = 'UNDONE'`) and manifest flip (`state = 'UNDONE'`), `undo_run(run_id=rid)` must allow `row["status"] in ("ACTIVE", "UNDONE")` when `manifest["state"] == "UNDO_IN_PROGRESS"`, and `undo_run(run_id=None)` must resolve a single pending `UNDO_IN_PROGRESS` manifest even if `latest_active` is no longer `rid`. Selective file restore (`target_file is not None`) must always block on `UNDO_IN_PROGRESS`.
   - In `full_undo` mode (fresh or resuming `UNDO_IN_PROGRESS`), a post-modified `archived_files` entry whose hash matches neither `pre_sha` nor `post_sha` must still classify as `"append"` (idempotent), never `"external_drift"`.
6. **`validator.py` unhandled `ValueError` + broken existing test (`B2`):**
   - `substitute()` raises `ValueError` (not `GlossaryV4Error`) for `RAW_SENTINEL` (`[[G_`), while `validator.py:323` only catches `GlossaryV4Error`. Must catch `(GlossaryV4Error, ValueError)` in `validator.py:323`.
   - `tests/test_glossary_v4_core.py:190` (`test_engine_audit_avoid`) passes a `dict` as `context`, which previously passed vacuously only because `audit_unmasked_avoid()` swallowed `ValueError`! Must fix that test to pass `context="dialogue"` and assert real findings.
7. **`patterns.py` tokenizer edge cases & `ownership.py` line numbers (`S4-07`):**
   - Handle backreferences (`\\[0-9]`), escaped brackets inside char classes (`\[(?:\\.|[^\]])*\]`), and all `(?...)` group prefixes (`(?<=`, `(?<!`, `(?=`, `(?!`, `(?:`, `(?i)`).
   - Actual `ownership.py` fallback tuple locations are **lines 1402 and 1416** (not 1288/1302).
8. **`warning_review.py` strict per-warning schema check (`S4-08`):**
   - Validate exact 6 keys, types, `enforce == "warning"`, and `0 <= start <= end` on every dict in `raw["warnings"]` before recomputing `compute_warning_digest(hits)`.

---

## 1. Design Principles & Non-Negotiable Invariants

1. **Zero SQL schema migrations:** Keep `SCHEMA_VERSION = "2"` untouched (`src/mimi/db/schema.sql`).
2. **100% glossary-independent recovery:** `mimi undo` (including `--list`, `--latest`, `--run-id`, `--recover`) must never require loading Glossary v4.
3. **Zero `mimi.*` imports in `protocol.py`:** `src/mimi/ops/protocol.py` stays completely untouched in PR 8C.
4. **Backward compatibility with live workspace & active runs:** Existing `archive_runs`, legacy `manifest.json` files (without `recreated_managed_files` or `UNDO_IN_PROGRESS`, or bare-string `created_managed_files`), and existing frozen dispatches (without `assignment_sha256` or `confirmed_mentions`) must continue working cleanly without forcing a reset.
5. **Portable defaults & live-data safety:** Leave `config/default_config.json` and all live workspace/external files untouched.

---

## 2. Module-by-Module Implementation Specification

### 2.1 Crash-Resumable Full Undo (`src/mimi/xuat/archiver.py`) — `S4-06`

#### Root Cause
`undo_run()` (`archiver.py:967-1278`) validates all destinations against `post_sha256`, mutates files sequentially (`unlink` / `_atomic_write_bytes`), and commits `archive_runs.status = 'UNDONE'` only after the loop finishes. Crashing partway through leaves restored files at `pre_sha256` while the DB run stays `ACTIVE`; retrying `undo` fails preflight with a destination hash mismatch, and `scan_pending_apply_manifests()` does not detect interrupted undos.

#### Concrete Design
Reuse the existing run manifest (`archive_dir / <run_id> / manifest.json`):

1. **Manifest state machine:**
   - Valid `manifest["state"]` values: `"IN_PROGRESS"`, `"COMMITTED"`, `"UNDO_IN_PROGRESS"`, `"UNDONE"`, `"ROLLED_BACK"`.
   - Update `scan_pending_apply_manifests()` (`archiver.py:139-250`):
     - Treat `"UNDONE"` alongside `"ROLLED_BACK"` as terminal (skip).
     - Recognize `"UNDO_IN_PROGRESS"` as a pending interrupted operation (NEVER `"CORRUPT"`), with `reason = "UNDO_IN_PROGRESS manifest left by interrupted full undo"` (filtered by `tl_root`/`tl_text_dir` like `IN_PROGRESS`, and detected even when `store=None` as in `auto_flow.py:341`).
     - Because `export_translations(..., apply_to_tl=True)` and `sync_manual_edits()` call `scan_pending_apply_manifests()`, an interrupted undo automatically blocks new applies (`InterruptedApplyError`) and surfaces in `mimi undo --list` and `mimi.bat` startup recovery.

2. **3-state idempotent file planner helper (`_plan_undo_actions(...)`):**
   Shared helper used by `undo_run()` (full-run mode) and `recover_interrupted_apply()`:
   - Inputs: `manifest`, `run_dir`, `tl_text_dir`, `allow_already_restored: bool` (`True` for `IN_PROGRESS`, uncommitted `COMMITTED`, and `UNDO_IN_PROGRESS`; `False` for fresh `COMMITTED` undo), `full_undo: bool` (`True` for `undo_run` and `recover_interrupted_apply` on `UNDO_IN_PROGRESS`; `False` for `recover_interrupted_apply` on `IN_PROGRESS`/uncommitted `COMMITTED`).
   - For every entry across `created_managed_files`, `recreated_managed_files`, `updated_managed_files`, `removed_managed_files`, `archived_files`, `archived_empty_files`:
     - Verify path confinement (`tl_text_dir.resolve()`, no symlinks) and backup integrity (`_sha256_bytes(backup) == pre_sha256`) for sections with backups (`prev_managed`, `removed_managed`, `originals`, `empty_files`).
     - Classify current destination state:
       - **`created_managed_files` / `recreated_managed_files`:**
         - `not exists`: `"noop"` (both fresh and resume — preserves existing missing-created tolerance).
         - `exists and (not post_sha or cur_sha == post_sha)`: `"unlink"` (`not post_sha` only allowed when `full_undo` for legacy bare-string manifests).
         - otherwise: `"external_drift"`.
       - **`updated_managed_files`:**
         - `exists and pre_sha and cur_sha == pre_sha and allow_already_restored`: `"noop"`.
         - `exists and (not post_sha or cur_sha == post_sha)` (`not post_sha` only when `full_undo`): `"restore"`.
         - `not exists and full_undo and not allow_already_restored`: `"restore"` (preserves existing `undo_run` behavior when an updated file was deleted externally); otherwise `"external_drift"`.
       - **`removed_managed_files`:**
         - `exists and pre_sha and cur_sha == pre_sha and allow_already_restored`: `"noop"`.
         - `not exists`: `"restore"`.
         - otherwise: `"external_drift"`.
       - **`archived_empty_files`:**
         - `exists and pre_sha and cur_sha == pre_sha and allow_already_restored`: `"noop"`.
         - `not exists`: `"restore"`.
         - otherwise: `"skip_recreated"` (warn & skip when `full_undo and not force`, preserving existing `undo_run` behavior) or `"external_drift"` (when `not full_undo`, preserving `recover_interrupted_apply` behavior).
       - **`archived_files`:**
         - `exists and pre_sha and cur_sha == pre_sha and allow_already_restored`: `"noop"`.
         - `not exists` or (`exists and post_sha and cur_sha == post_sha`): `"restore"`.
         - `exists` with other content: `"append"` when `full_undo` (preserving existing idempotent UTF-8 line-append behavior even across a mid-undo crash!), else `"external_drift"`.
   - If any item is `"external_drift"` and `not force`: raise `RuntimeError` listing drifted paths **without mutating any file or manifest**.

3. **Write-ahead full-run undo execution (`undo_run(..., target_file=None)`):**
   - **Pending manifest check at entry:**
     - If `norm_target` is set (selective file restore): any pending manifest (including `UNDO_IN_PROGRESS`) raises `InterruptedApplyError`.
     - If `norm_target is None` (full-run undo):
       - If `run_id is None` and `pending` has exactly 1 entry with `state == "UNDO_IN_PROGRESS"`, select that `run_id` as the resume target (loading its `archive_runs` row even if `status == "UNDONE"` from a crash between Step C and Step D!).
       - Allow proceeding when `pending` is empty OR the ONLY pending entry is `UNDO_IN_PROGRESS` for the target `rid`. Any other pending entry raises `InterruptedApplyError`.
   - **State validation:**
     - Fresh undo: `row["status"] == "ACTIVE"` and `manifest.get("state") == "COMMITTED"`.
     - Resumed undo: `row["status"] in ("ACTIVE", "UNDONE")` and `manifest.get("state") == "UNDO_IN_PROGRESS"`.
     - (LIFO guard applies to fresh undo; resuming an already-started `UNDO_IN_PROGRESS` run is always allowed to complete.)
   - **Step A (Write-ahead):** Run `_plan_undo_actions(...)` and fail closed on any `"external_drift"` (when `not force`). Only after preflight succeeds: if `manifest["state"] != "UNDO_IN_PROGRESS"`, set `manifest["state"] = "UNDO_IN_PROGRESS"`, `manifest["undo_started_at"] = now`, and flush via `_atomic_write_json(manifest_path, manifest)` **before** mutating any file in `tl_text_dir`.
   - **Step B (File mutations):** Remove stale `.mimi.tmp` files for planned targets, then execute `"unlink"` / `"restore"` / `"append"` actions (skipping `"noop"` and `"skip_recreated"`).
   - **Step C (Atomic DB commit):** Inside `with store.transaction() as conn:`, check `existing_status = conn.execute("SELECT status FROM archive_runs WHERE run_id = ?", (rid,)).fetchone()["status"]`:
     - Only apply `archive_runs`, `archived_lines`, and `managed_files` updates if `existing_status == "ACTIVE"` (making crash-between-DB-commit-and-manifest-flip 100% idempotent).
   - **Step D (Finalize manifest):** Set `manifest["state"] = "UNDONE"`, `manifest["undone_at"] = now`, and flush via `_atomic_write_json(manifest_path, manifest)`.

4. **Unified `recover_interrupted_apply()` support:**
   - When `target["state"] == "UNDO_IN_PROGRESS"`:
     - Call `_plan_undo_actions(..., allow_already_restored=True, full_undo=True)`.
     - If `dry_run=True`, return the action preview (`noop`, `unlink`, `restore`, `append`, `external_drift`) without mutating disk/DB/manifest.
     - Otherwise execute the shared Step B -> Step C -> Step D path (setting `manifest["state"] = "UNDONE"`, `manifest["undone_at"] = now`, and returning `state="UNDONE"`, `files_restored`, `files_removed`, `external_drift`).

---

### 2.2 `--reconcile-missing` Ownership Preservation (`src/mimi/xuat/exporter.py`, `src/mimi/xuat/archiver.py`) — `S4-05`

#### Root Cause
In `exporter.py:1125-1149`, when `not dest.is_file()` during `--apply`, the path is appended to `manifest["created_managed_files"]` regardless of whether `p.rel_path in known_managed`. Under `--reconcile-missing`, a previously managed file that was deleted externally is recreated, recorded as `created_managed_files`, and then its pre-existing `managed_files` row is deleted on `undo_run()` (`archiver.py:1216-1218`) or `recover_interrupted_apply()` (`archiver.py:897-899`).

#### Concrete Design
1. **`src/mimi/xuat/exporter.py` (and `archiver.py:648` for schema parity):**
   - Add `"recreated_managed_files": []` to the write-ahead manifest initialized at `exporter.py:1108-1122` (and `archiver.py:648-661`).
   - In the pre-write manifest population loop (`exporter.py:1125-1149`):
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
   - **Filesystem action:** Treat `recreated_managed_files` identically to `created_managed_files` on disk (unlink when matching `post_sha256` + prune empty managed dirs; `noop` if already absent; `external_drift` if modified; increment `reverted_managed` / `files_removed`).
   - **SQLite `managed_files` action (when `existing_run["status"] == "ACTIVE"`):** Restore the pre-run `managed_files` row via `INSERT ... ON CONFLICT(rel_path) DO UPDATE` using `category`, `unit_id`, `prev_sha256`, `prev_entry_count`, `prev_last_run_id`, `str(item.get("prev_updated_at") or now)`, `prev_min_status` — **never** `DELETE FROM managed_files`.
   - Legacy manifests lacking `"recreated_managed_files"` default cleanly via `manifest.get("recreated_managed_files", [])`.

---

### 2.3 Local Assignment Fail-Closed & Tamper-Evident Integrity (`src/mimi/glossary/assignment.py`, `src/mimi/workpack/importer.py`, `src/mimi/ops/manifest.py`, `src/mimi/ops/collector.py`) — `S4-02`, `S4-03`

#### Root Causes
- `S4-02`: `importer.py:898-914` leaves `local_assignment = None` if `(assignments_dir / f"{pack.wp_id}.assignment.json")` does not exist, silently bypassing `Assignment.finish()` token-count enforcement.
- `S4-03`: `Assignment.from_local_state()` (`assignment.py:364-392`) loads serialized `ledger` items without verifying `schema_version`, embedded digests (`glossary_sha256`, `db_sha256`, `resolved_units_sha256`, `binding_sha256`), or whether each line's `ledger` / `masked_jp` / `active_unmasked_terms` / `stutter_skips` / `unconfirmed` matches canonical derivation from Glossary v4 `rule_view_data`.

#### Concrete Design
1. **`src/mimi/glossary/assignment.py` (`LOCAL_STATE_SCHEMA_VERSION = 1`, `to_local_state`, `from_local_state`):**
   - In `Assignment.__init__` / `add()` / `to_local_state()`:
     - Preserve `confirmed_mentions` per line (when non-empty, serialize `"confirmed_mentions": sorted(mentions)` inside `lines_out[str(lid)]`; omit when empty so existing serialized shapes remain unchanged).
   - Extend `Assignment.from_local_state()` with backward-compatible optional verification kwargs:
     ```python
     @classmethod
     def from_local_state(
         cls,
         state: Mapping[str, Any],
         *,
         root: Path,
         rule_view_data: dict[str, Any] | None = None,
         safe_external: bool = True,
         expected_glossary_sha256: str | None = None,
         expected_db_sha256: str | None = None,
         expected_resolved_units_sha256: str | None = None,
         expected_binding_sha256: str | None = None,
         verify_canonical: bool = True,
     ) -> Assignment:
     ```
   - **Strict metadata validation:**
     - Reject non-mapping `state`, wrong/missing `schema_version` (`type(sv) is not int or sv != 1`), non-mapping `lines`, non-list `gaps`.
     - For each provided `expected_*_sha256` (`glossary_sha256`, `db_sha256`, `resolved_units_sha256`, `binding_sha256`), require exact string equality with `state.get(...)` (raise `ValueError` on missing or mismatched digest).
   - **Canonical ledger cross-verification (`verify_canonical=True`):**
     - Instantiate a fresh `Assignment(root, snapshot=None, rule_view_data=rule_view_data, safe_external=safe_external)`.
     - For every `(lid, rec)` in `state["lines"].items()`:
       - Validate `rec` is a `Mapping`, `source` is `str`, `context` is `str`, `speaker` is `None` or `int` (not `bool`), optional `confirmed_mentions` is a list of positive `int`s, and `ledger` is a `list`.
       - Call `fresh.add(str(lid), source, speaker=speaker, confirmed_mentions=confirmed_mentions, context=context)`.
       - Note: if `source.startswith(("r:", "sr:"))`, `fresh.add()` skips it, so `rec` must not exist in `state["lines"]` (raise `ValueError`).
       - Extract canonical `canon_sub = fresh.original[str(lid)][3]` and verify exact equality of:
         - `rec.get("masked_jp") == canon_sub.masked_jp`
         - `rec.get("ledger") == [item.to_dict() for item in canon_sub.ledger]`
         - `rec.get("active_unmasked_terms", []) == list(canon_sub.active_unmasked_terms)`
         - `rec.get("stutter_skips", []) == [list(p) for p in canon_sub.stutter_skips]`
         - `rec.get("unconfirmed", []) == list(canon_sub.unconfirmed)`
       - Raise `ValueError(f"Tampered or stale local Assignment ledger for line {lid!r}")` on ANY divergence.
     - Empirically verified: **0 / 3,635 mismatches** across all 487 real `.assignment.json` files in live dispatch `20261225T142542Z_d8b306477ad4`.

2. **`src/mimi/ops/manifest.py` (`freeze()`) & `src/mimi/ops/collector.py`:**
   - In `freeze()`:
     - When `assignments is not None`, verify every ordinary pack (`packet_type(pack) == "ordinary"`) in `packs` has an entry in `assignments` (raise `ValueError` if missing, never silently skip).
     - Compute `raw_assn = encode(assn_doc)`, write `directory / "assignments" / f"{pid}.assignment.json"`, and record `"assignment_sha256": digest(raw_assn)` on that pack's spec in `manifest.json` (before encoding `manifest.json` — additive field, 100% compatible with already-frozen runs lacking it).
   - In `collector.py`:
     - When building `ops_receipts` / `ops_partial_receipts` contexts for ordinary packs, forward `assignment_sha256` from `spec.get("assignment_sha256")` when present.

3. **`src/mimi/workpack/importer.py` (`import_responses()`):**
   - Move `assignments_dir` loading & validation into **Phase 2** (attaching `local_assignment: Assignment | None` to `_ReadyPack`):
     - When `assignments_dir is not None`:
       - Resolve `assn_path = assignments_dir / f"{wp_id}.assignment.json"` and check `not assn_path.is_symlink()`, `assn_path.resolve().is_relative_to(assignments_dir.resolve())`, and `assn_path.is_file()`. If missing or unsafe, call `_reject(..., is_drift=True)` — **never** fall back to `local_assignment = None`.
       - Read `assn_bytes = assn_path.read_bytes()`. If `active_ops_receipts` has a non-empty `assignment_sha256` for `wp_id`, require `sha256(assn_bytes).hexdigest() == expected_assn_sha256` (fail closed via `_reject(..., is_drift=True)` on mismatch).
       - Parse via `parse_json_unique_object(assn_bytes.decode("utf-8"), context=f"assignment[{wp_id}]")`.
       - Reconstruct via `Assignment.from_local_state(..., root=glossary.active_dir, rule_view_data=glossary.rule_view_data, expected_glossary_sha256=glossary.tree_sha256, expected_db_sha256=binding.db_sha256, expected_resolved_units_sha256=binding.resolved_units_sha256, expected_binding_sha256=binding.binding_sha256, verify_canonical=True)`.
       - Verify every non-regex representative entry in `prepared_targets` (`tgt.rep_eid == str(tgt.entry_dict["entry_id"])`) exists in `local_assignment.original` AND `local_assignment.original[tgt.rep_eid][0] == escape_xuat_field(str(tgt.entry_dict["decoded_jp"]), is_key=True)` (rejecting missing lines or substituted keys via `_reject(..., is_drift=True)`).
     - When `assignments_dir is None` (direct manual `mimi import` without an ops dispatch), existing behavior remains untouched.

---

### 2.4 Lossy Literal Uppercase `%3D` in XUAT Codec & Exporter (`src/mimi/xuat/codec.py`, `src/mimi/xuat/exporter.py`) — `S4-04`

#### Root Cause & Kevga XUAT Dialect Constraint
In Kevga `XUnity.AutoTranslator`, `=` inside literal keys/values is escaped as uppercase `%3D`, and `TextHelper.ReadTranslationLineAndDecode()` unconditionally replaces `%3D` -> `=` with no double-escape mechanism (`%253D` stays `%253D`, NOT `%3D`). Therefore, literal uppercase `%3D` cannot round-trip losslessly in XUAT.

#### Concrete Design
1. **`src/mimi/xuat/codec.py`:**
   - In `escape_xuat_field(text: str, *, is_key: bool) -> str`:
     - Reject literal uppercase `"%3D"` before replacing `"="` -> `"%3D"`:
       ```python
       if "%3D" in text:
           raise XuatCodecError(
               "XUAT field contains literal uppercase '%3D', which cannot round-trip losslessly (decoded as '=')"
           )
       ```
     - Lowercase `"%3d"` remains unchanged and round-trips cleanly.
   - In `_encode_for_texthelper_regex(text: str) -> str`:
     - Also reject `if "%3D" in text: raise XuatCodecError(...)` upfront (since `TextHelper` decodes `%3D` -> `=` before regex parsing).
   - In `parse_xuat_line()` (`codec.py:573, 585`):
     - Preserve `has_percent3d_escape = had_p3d` (normal `=` escape).
     - Compute `has_percent3d_hazard` accurately without breaking legitimate `<color%3D#RRGGBB>` or `a%3Db=c%3Dd` lines:
       - On `kind == "regex"`: `has_percent3d_hazard = had_p3d` (regex lines must use `\=`, never `%3D`).
       - On `kind == "entry"`: `has_percent3d_hazard = ("%253D" in raw_key or "%253D" in raw_val)` (attempted double-encoding of literal `%3D`, which Kevga does not unescape).
     - Preserves `tests/test_xuat_codec_and_forms.py:95` (`a%3Db=c%3Dd\ne` -> `has_percent3d_escape=True, has_percent3d_hazard=False`) and `seeder.py:189` `<color%3D#RRGGBB>` seeding.

2. **`src/mimi/xuat/exporter.py`:**
   - Because `escape_xuat_field()` rejects literal `"%3D"`, any pre-existing `REVIEWED` DB row containing literal `"%3D"` raises `XuatCodecError` at `exporter.py:634-639` (incrementing `skipped_codec` with a clear warning, never writing a lossy line).
   - Immediately after constructing `literal_line = f"{ek}={ev}"` (`exporter.py:645`), assert round-trip fidelity:
     ```python
     rt = parse_xuat_line(literal_line, 1)
     expected_key = strip_dotnet_whitespace(export_jp)
     if rt.kind != "entry" or rt.decoded_key != expected_key or rt.decoded_value != export_en:
         violations.append(
             ExportValidationViolation(
                 code="CODEC_ROUNDTRIP_FAIL",
                 rel_path=rel_path,
                 entry_ids=tuple(item.entry_ids),
                 message="Emitted literal XUAT line failed exact round-trip verification",
             )
         )
         continue
     ```

---

### 2.5 Remaining Segment 4 Hardening (`patterns.py`, `ownership.py`, `warning_review.py`, `placeholder.py`, `validator.py`)

1. **`src/mimi/xuat/patterns.py` (`pattern_specificity_key` — `S4-07`) & `src/mimi/xuat/ownership.py`:**
   - Replace `_REGEX_META_STRIP_RE.sub("", pattern)` with a single-pass regex tokenizer `_SPECIFICITY_TOKEN_RE`:
     ```python
     _SPECIFICITY_TOKEN_RE = re.compile(
         r"(\\[dDwWsSbB0-9])"                 # 1: escaped shorthand class / backreference (0 literal)
         r"|(\\.)"                             # 2: escaped literal char, e.g. \. (+1 literal)
         r"|(\[(?:\\.|[^\]])*\])"              # 3: character class (0 literal)
         r"|(\(\?(?:<[=!]|[=!:]|[imsx-]+:?))"  # 4: non-capturing/lookaround/flag group prefix (0 literal)
         r"|(\{[0-9,]+\})"                     # 5: repetition quantifier (0 literal)
         r"|([?*+^$|()])"                      # 6: anchors/alternation/quantifiers/parens (0 literal)
         r"|(\.)"                              # 7: unescaped wildcard dot (+1 wildcard penalty)
         r"|([^\\\[\]{}?*+^$|().])"            # 8: ordinary literal char (+1 literal)
     )
     ```
   - Return `tuple[int, int, int, str]`: `(-fixed_literal_count, wildcard_dot_count, -len(pattern), pattern)`.
   - Verified on GPT's repro: `sorted(["^A.*BCDE$", r"^A\.BCDE$"], key=pattern_specificity_key) == [r"^A\.BCDE$", "^A.*BCDE$"]`.
   - Update `src/mimi/xuat/ownership.py` lines **1402 and 1416** fallback tuple from `(0, 0, "")` to `(0, 0, 0, "")`.

2. **`src/mimi/workpack/warning_review.py` (`_validate_ack_dict` — `S4-08`):**
   - Validate every item `w` in `data["warnings"]`:
     - Exact keys `{"glossary_entry_id", "avoid_literal", "enforce", "recommended_en", "matched_text", "en_span"}`.
     - Strict types: `int` (not `bool`) for `glossary_entry_id`; `str` for `avoid_literal`, `recommended_en`, `matched_text`; `w["enforce"] == "warning"`; `en_span` is a 2-element list of `int`s (not `bool`) with `0 <= en_span[0] <= en_span[1]`.
   - Construct `WarningAvoidHit(...)` objects, compute `compute_warning_digest(stored_hits)`, and require exact equality with `data["warning_digest"]` (raising `WarningAckError` on mismatch).

3. **`src/mimi/glossary/placeholder.py` (`audit_unmasked_avoid` — Qwen `B2`) & `src/mimi/workpack/validator.py` + `tests/test_glossary_v4_core.py`:**
   - Remove the silent `except (ValueError, GlossaryV4Error): return [], [], []` at `placeholder.py:735-738` so `self.substitute(jp_text, context=context)` propagates invalid sentinel (`[[G_`), invalid context, oversized input (`> MAX_INPUT_CHARS`), or ledger overflow (`> MAX_LEDGER_ITEMS`) cleanly.
   - In `validator.py:323`: catch `(GlossaryV4Error, ValueError)` so `GlossaryV4Error` maps to `f"GLOSSARY_V4_{exc.code.upper()}"` and `ValueError` (e.g. `RAW_SENTINEL`) maps to `"GLOSSARY_V4_INVALID_INPUT"` as a hard Gate 5 error instead of crashing `validate_translation()`.
   - Fix `tests/test_glossary_v4_core.py:190` (`test_engine_audit_avoid`) to pass `context="dialogue"` (instead of a dict) and assert real avoid findings.

4. **`src/mimi/workpack/validator.py` (`_validate_glossary_free_row` — Qwen `B1`):**
   - Add Gate 4 `contains_japanese(cleaned_en)` check inside `_validate_glossary_free_row()` (`validator.py:513`), mirroring `validate_translation()` L291-300.

---

## 3. Exact Files Expected to Change

| File | Scope |
|---|---|
| `src/mimi/xuat/archiver.py` | `UNDO_IN_PROGRESS` write-ahead undo, 3-state `_plan_undo_actions()`, resumable `undo_run()` & `recover_interrupted_apply()` (incl. post-DB-commit crash & post-modified `archived_files`), `recreated_managed_files` DB row restoration |
| `src/mimi/xuat/exporter.py` | `recreated_managed_files` manifest section on `--reconcile-missing`, literal export round-trip guard (`strip_dotnet_whitespace`-aware) |
| `src/mimi/xuat/codec.py` | Fail-closed rejection of literal uppercase `%3D` in `escape_xuat_field()` and `_encode_for_texthelper_regex()`, backward-compatible `has_percent3d_hazard` |
| `src/mimi/xuat/patterns.py` | Token-aware 4-tuple `pattern_specificity_key()` penalizing unescaped `.` and counting escaped literals |
| `src/mimi/xuat/ownership.py` | Match 4-tuple fallback `(0, 0, 0, "")` at lines 1402 & 1416 |
| `src/mimi/glossary/assignment.py` | Optional `confirmed_mentions` serialization; strict schema/digest validation + `speaker`/`confirmed_mentions`-aware canonical ledger verification in `Assignment.from_local_state()` |
| `src/mimi/workpack/importer.py` | Phase 2 fail-closed `assignments_dir` loading, optional `assignment_sha256` check, all 4 digests + representative `source` presence/equality verification |
| `src/mimi/ops/manifest.py` | Fail fast if an ordinary pack is missing from `assignments` in `freeze()`; emit additive `assignment_sha256` per ordinary pack spec |
| `src/mimi/ops/collector.py` | Forward `assignment_sha256` (when present in manifest spec) into `ops_receipts` / `ops_partial_receipts` |
| `src/mimi/workpack/warning_review.py` | Strict schema validation + `warning_digest` recomputation from stored `warnings` display list in `_validate_ack_dict()` |
| `src/mimi/glossary/placeholder.py` | Propagate `(ValueError, GlossaryV4Error)` out of `audit_unmasked_avoid()` |
| `src/mimi/workpack/validator.py` | Catch `(GlossaryV4Error, ValueError)` at Gate 5 (`L323`); add `contains_japanese()` Gate 4 check to `_validate_glossary_free_row()` |
| `tests/test_glossary_v4_core.py` | Fix `test_engine_audit_avoid` to pass `context="dialogue"` and assert actual findings |
| `tests/test_pr8c_audit_hardening.py` | New focused regression test suite (authored by Chores Agent) |

---

## 4. Verification & Acceptance Test Plan (Chores Agent)

1. **Crash-resumable full undo (`S4-06`):**
   - Apply 2 runs updating 2 managed files -> inject `RuntimeError` during restore of file 2 in `undo_run()` -> assert `manifest.json` is `"UNDO_IN_PROGRESS"`, `scan_pending_apply_manifests()` detects it (both with and without `store`), new `export --apply` raises `InterruptedApplyError`, selective `undo_run(target_file=...)` raises `InterruptedApplyError`, retry `undo_run()` (and separately `recover_interrupted_apply()`) completes cleanly with `status == "UNDONE"` and file 1 skipped as `noop` -> assert external edit to file 2 after crash still fails closed without `--force`.
   - Also test crash between DB commit (`status = 'UNDONE'`) and manifest flip (`state = 'UNDO_IN_PROGRESS'`) -> both `undo_run()` and `recover_interrupted_apply()` finalize manifest to `"UNDONE"` idempotently.
   - Also test mid-undo crash with a post-modified `archived_files` entry -> resume succeeds idempotently without duplicating appended lines.
2. **`--reconcile-missing` ownership preservation (`S4-05`):**
   - Apply -> delete managed file externally -> apply with `reconcile_missing=True` -> assert file is in `recreated_managed_files` (NOT `created_managed_files`) -> run `undo_run()` -> assert file is removed on disk AND pre-existing `managed_files` DB row (incl. `file_sha256`, `last_run_id`, `updated_at`) is restored intact (same for `recover_interrupted_apply()`).
3. **Local Assignment fail-closed & tamper rejection (`S4-02`, `S4-03`):**
   - `import_responses(..., assignments_dir=dir)` with missing `<wp_id>.assignment.json` -> fails closed (`rejected_packs == 1`, zero DB writes, `parse_errors` & `drift_rejections` populated).
   - Tampering `ledger[0]["en"] = "Forged Translation"`, deleting a line from `lines`, mutating `source`, or altering any embedded digest (`glossary_sha256`, `db_sha256`, `resolved_units_sha256`, `binding_sha256`) or `assignment_sha256` -> rejected cleanly.
   - Context-gated protagonist nickname line with `speaker` (e.g. `騎士くん`) round-trips cleanly through `to_local_state()` -> `from_local_state(verify_canonical=True)`.
   - `import_responses(..., assignments_dir=None)` remains backward-compatible.
4. **XUAT `%3D` safety (`S4-04`):**
   - `escape_xuat_field("Literal %3D", is_key=False)` and `format_xuat_regex_line("r", "^%3D$", "x")` raise `XuatCodecError`; `escape_xuat_field("A=B", is_key=True)` -> `"A%3DB"` succeeds; lowercase `"%3d"` succeeds and round-trips; outer-whitespace key (`" テスト "`) passes exporter round-trip guard; `parse_xuat_line("a%3Db=c%3Dd\\ne", 1)` keeps `has_percent3d_escape=True, has_percent3d_hazard=False`; `parse_xuat_line("a%253Db=c", 1)` and `parse_xuat_line('r:"a%3Db"=c', 1)` set `has_percent3d_hazard=True`; staged export with pre-existing `REVIEWED` row containing literal `"%3D"` never writes a lossy line.
5. **Remaining Segment 4 gates (`S4-07`, `S4-08`, `B1`, `B2`):**
   - `sorted(["^A.*BCDE$", r"^A\.BCDE$"], key=pattern_specificity_key) == [r"^A\.BCDE$", "^A.*BCDE$"]`, plus `test_pr4a_regex_and_templates.py` passes.
   - Mutating stored `warnings[0]["avoid_literal"]` / `matched_text` or adding an extra key fails `_validate_ack_dict()` with `WarningAckError`.
   - `audit_unmasked_avoid("ペコリーヌ[[G_x", "Pecorine", context="dialogue")` raises `ValueError`, and `validate_translation()` converts it into a Gate 5 `GLOSSARY_V4_INVALID_INPUT` finding instead of crashing.
   - `_validate_glossary_free_row()` flags `"こんにちは World"` with `JP_LEAK`.
6. **Gates:** Scoped `ruff` (0 findings), full Windows Python 3.12 `pytest -q` (100% PASS), AST check `protocol.py` untouched & zero `mimi.*` imports, `git diff --check`.
