# Implementation Plan — M-GCV3-02D (RT-07) (Rev 2): Shared-Key Export Safety, Crash-Recoverable Apply, Simulator Parity & Final 7 `v3` CLI Unlocks

- **Date:** 2026-12-20 (Rev 2 — Approved Decisions & Pre-Execution Refinements Integrated)
- **Author:** Antigravity (Plan Mode)
- **Target Repository:** `ImaterialC/Leave-it-to-Mimi` (`main@08f16899ad681ca18bef1316a548a7f4845e8ce1`)
- **Pinned Upstream Reference (Read-Only):** `ImaterialC/PriconneRe-TL@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` (`docs/glossary/CONTRACT.md` rev 1, `docs/glossary/glossary.json` SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`)
- **Coordination Context:** `ImaterialC/A@6084f514` (RT-06 Complete / RT-07 Ready Handover), `ImaterialC/A@b5362f85` (RT-07 Plan Rev 1), `Mimi/20261219_sandbox/README.md` (`P1 #6`, `P1 #9`, `P1 #10`), `Mimi/Reviews/2026-12-19_Sandbox_Review_Triage_And_PreHardening_Scope.md` (`9c66628d`), `Mimi/Reviews/2026-12-19_M-GCV3-02C_RT06_Plan_Rev2_PreExecution_Audit.md` (`21f1e8f`), `Mimi/Reviews/2026-12-19_M-GCV3-02C_PR13_Lead_Audit.md` (`c2e2d49f`)
- **Locked Invariants Preserved:** Python 3.12 stdlib-only; `$0` external LLM API budget; `SCHEMA_VERSION = "2"` (`src/mimi/db/schema.sql` & `src/mimi/db/store.py` **untouched**); `v2` remains default profile; `v3-safe-external-1` opt-in only; no placeholder masking engine; no `voice_summary`/speaker projection in v3; `skill_action_regex` default off; `undo` strictly glossary- and profile-independent; `src/mimi/xuat/__init__.py` remains free of eager `.exporter` imports.

---

## 1. Goal Description

M-GCV3-02D (RT-07) completes the **M-GCV3-02** runtime milestone by closing the final three open P1 safety blockers from the independent sandbox review (`P1 #10`, `P1 #6`, `P1 #9`)—which also harden the existing `v2` export/apply/simulator path—and unlocking the remaining 7 corpus-bridge & export CLI commands under `v3-safe-external-1`:

1. **Full Active Shared-Key Group Visibility & `v3` Naming/Export Safety (`P1 #10` + deferred RT-06 `sync_manual_edits` wiring):**
   - On live MasterDB (`74,649` active entries), `364` of `382` reserved deterministic name keys (`~1,111–1,112` rows) overlap with `6,468` eligible non-name rows in XUAT's global key space (plus `2` manual-review name keys overlapping non-name rows).
   - Build full active key groups **before** pattern-rule or status filtering across `ownership.py`, `seeder.py`, and `indexer.py` (`sync_manual_edits`), verify `last_snapshot_id == active_snapshot_id` and `t.source_sha256 == e.source_sha256` (including all-drifted target files!), enforce reserved-name and manual-review-name constraints against sibling keys, wire `GlossaryV3Matcher` + drift-detecting `WarningAck` (`--ack-warnings`) into `sync_manual_edits`, and block unknown added keys / conflicting duplicate keys in managed files.
2. **Export Planner, Retirement Safety & Deterministic Interrupted-Apply Recovery (`P1 #6`):**
   - Pre-plan **both** managed writes/orphan prunes and opt-in unmanaged duplicate retirements (with verified backups and both pre/post SHA-256 digests) into a single write-ahead `manifest.json` **before** mutating any file in `tl_text_dir`—never leaving a dangling `IN_PROGRESS` manifest when preflight fails or zero mutations survive planning.
   - Guard `export --apply`, ordinary `undo_run`, and `sync_manual_edits` against unrecovered `IN_PROGRESS` / uncommitted `COMMITTED` / `CORRUPT` manifests under `archive_dir`, and expose explicit, deterministic, 2-hash-verified rollback (`mimi undo --recover [--run-id <id>] [--dry-run] [--force]`) inside the existing glossary-independent `undo` command, plus `pending_interrupted_runs` visibility in `mimi undo --list`.
3. **Staged-Delete & Simulator Parity (`P1 #9`):**
   - Compute managed orphan removals once in a shared planner helper so `--dry-run`, `--stage`, live `effective-map`, `effective-map --staged`, and `--apply` predict identical file additions, updates, and removals.
   - Purge stale files under `staging_dir/0_MasterDB/` on every `--stage`, persist `staging_dir/stage_manifest.json` with `removed_managed_files` and `filtered`, pass `remove_rel_paths` into `simulate_xuat_load`, emit missing/filtered stage-manifest warnings in `effective-map --staged` JSON output, track `.zip` files before `should_skip_text_file`, and fix `diff_effective_maps` to report `removed_keys`, `winner_moved_from_managed`, real `still_shadowed_by_unmanaged` counts, and explicit `unsupported_coverage`.
4. **Unlock the Final 7 `v3-safe-external-1` CLI Commands:**
   - Move `index-tl`, `seed`, `sync-edits`, `export`, `effective-map`, `run`, and `finish` from the RT-07 hold into dual-profile support with strict pre-`WorkspaceStore` read-only snapshot/profile guards (`exit 4`, zero DB creation/byte mutation on mismatch), keeping `v2` default, `v2` glossary-optional commands unchanged, `effective-map --staged` DB-write-free, and `SCHEMA_VERSION = "2"` untouched.

---

## 2. Locked Decisions & Pre-Execution Review Resolutions

> [!NOTE]
> All 4 architectural decisions from Rev 1 are locked, and all 5 pre-execution review points have been critically evaluated and incorporated below.

### Locked Decisions (Approved)
1. **Decision 1 (`P1 #10` Shared-Key Policy):** **Pure hard-fail via `ExportConflictError` (`exit 5`)** for both reserved-name divergence (`kind="v3_reserved_name_conflict"`) and unresolved manual-review name collisions (`kind="v3_manual_review_name_conflict"`). Emit once cleanly when all eligible values agree with `candidate_en` (or when every `requires_manual_review` row in the group has an agreeing `APPROVED` translation). Never auto-emit untranslated reserved candidates (`"auto_inserted_translations": False`).
2. **Decision 2 (`v3` `seed_from_corpus` Scope):** Pass `glossary=preloaded_v3_snapshot` into `seed_from_corpus(store, glossary=...)` so `v3 seed` skips reserved-name divergences (`skipped_v3_name_conflict`), manual-review name key groups (`skipped_v3_manual_review`), **and** Gate 5 `enforce="error"` avoid violations (`skipped_v3_avoid_error`, memoized per `(decoded_jp, GlossaryContext)`).
3. **Decision 3 (`P1 #6` Recovery UX):** Explicit `mimi undo --recover [--run-id <id>] [--dry-run] [--force]` inside the existing glossary-independent `undo` command (no auto-rollback inside `except`, no parked standalone `recover` subcommand). Ordinary `undo_run()` continues to refuse non-committed manifests (`test_undo_blocks_non_committed_manifest` stays green).
4. **Decision 4 (`P1 #9` Staging Layout):** Keep `staging_dir / "0_MasterDB"` as the stable path; cleanly purge stale files under `staging_dir / "0_MasterDB"` on every `--stage` run (leaving an empty `0_MasterDB/` directory with `0` `.txt` files when `files_planned == 0`) and atomically write `staging_dir / "stage_manifest.json"`.

### Pre-Execution Review Refinements (Integrated into Rev 2)
1. **All-Drifted File Visibility (`ownership.py` -> `exporter.py`):** Store typed `DriftedEntry(entry_id, rel_path, category, unit_id, reason)` records on `OwnershipPlan.drifted_entries`, and inspect `ownership_plan.drifted_entries` **independently of `items_by_file`** in `build_export_plans()`. Even when *every* eligible row routed to a target `rel_path` has `SOURCE_DRIFT` (leaving `rel_path` absent from `items_by_file`/`file_meta`), `build_export_plans()` still catches it and fails closed with `ExportValidationError("SOURCE_DRIFT")` before orphan pruning can ever misclassify that file.
2. **Pending-Manifest Safety & Zero-Mutation Hygiene (`archiver.py` / `exporter.py` / `indexer.py` / `cli.py`):**
   - **Cross-run crash guard in ordinary `undo_run` (and `sync_manual_edits`):** `undo_run` accepts optional `archive_dir: Path | None = None` (wired as `cfg.archive_dir` from `cli.py`, falling back to `Path(row["archive_path"]).parent` for direct callers) and checks `scan_pending_apply_manifests` before mutating anything—failing closed with `InterruptedApplyError` (subclass of `RuntimeError`, preserving `pytest.raises(RuntimeError)` compatibility) whenever an unrecovered crash exists above an older `ACTIVE` run (or even when `archive_runs` is empty). `sync_manual_edits` also accepts optional `archive_dir: Path | None = None` (wired from `cli.py`) so partially applied files cannot be accidentally synced as human `APPROVED` edits before recovery.
   - **Zero dangling `IN_PROGRESS` manifests:** `plan_duplicate_retirement()` performs all validation, strict UTF-8 decoding, line verification, and in-memory byte/SHA computation **before** creating `run_dir`, writing backups, or flushing `manifest.json`. Neither `export_translations` (preflight failure or true zero-mutation no-op) nor standalone `archive_duplicates` (e.g. all candidates skipped as invalid UTF-8) can ever leave a dangling `IN_PROGRESS` manifest on disk.
   - **Corrupt manifest visibility without breaking `undo --list`:** Instead of silently skipping corrupt manifests or throwing a raw `JSONDecodeError` inside `undo --list`, `scan_pending_apply_manifests` records any unreadable/malformed `manifest.json` (or `run_*` dir containing backup subdirs without `manifest.json`) as a pending entry with `state="CORRUPT"` and an explicit `error` string. Consequently: `export --apply`, ordinary `undo_run`, and `sync-edits` all **fail closed with `InterruptedApplyError` (`exit 5`)**; `undo --list` still succeeds and surfaces the damaged manifest path; and `undo --recover` fails closed cleanly instead of guessing.
   - **CLI flag validation on `undo`:** Wire `archive_dir=cfg.archive_dir` into `undo --list`, `undo --recover`, and ordinary `undo`; reject mutually exclusive `--recover` + `--file`, `--recover` + `--list`, and `--dry-run` without `--recover` via `parser.error(...)` (`exit 2`).
3. **Simulator `.zip` Tracking Order & Staged Warnings (`simulator.py` / `cli.py`):**
   - In `simulate_xuat_load()`, detect non-hidden `.zip` files **before** calling `should_skip_text_file(rel)` (which filters out all non-`.txt` files), recording them deterministically in `skipped_zip_files`.
   - In `cli.py` `effective-map --staged`, collect missing or `filtered=True` `stage_manifest.json` warnings (failing closed on malformed `stage_manifest.json`) and emit `"warnings"` + `"staged_removals_applied"` in the JSON payload.
4. **`sync_manual_edits` `WarningAck` Parity & `v3 run` Digest Pre-Check (`warning_review.py` / `validator.py` / `indexer.py` / `cli.py`):**
   - Extract one shared helper `materialize_warning_ack_from_validation(...)` in `warning_review.py` reused by **both** `approve_translations()` and `sync_manual_edits()`, normalizing `cleaned_en = dec_val.strip()` and stamping identical `en_sha256`, `acked_at`, `reason`, and `acknowledged=True` into `validation_json.warning_review` so subsequent `validate`/`export` never sees a mismatch.
   - Under `v3-safe-external-1`, `cli.py` `run` starts with a fresh `extract`, so its pre-`WorkspaceStore` read-only check on an existing DB verifies `expected_profile=GLOSSARY_PROFILE_V3, expected_glossary_sha256=None, require_snapshot=False` (blocking cross-profile reuse of a `v2` DB while allowing a `v3` DB to re-extract against an updated `glossary.sha256`). All 6 snapshot-bound commands (`index-tl`, `seed`, `sync-edits`, `export`, `effective-map`, `finish`) keep exact `expected_glossary_sha256=preloaded_v3_snapshot.sha256, require_snapshot=True`.
5. **Exact Doc Filename & Existing Guard Test Alignment:**
   - `env_builder.py` writes `prompts/AUTONOMOUS_AGENT_PROMPT.md` (not `.txt`).
   - Gate B explicitly updates both `test_blocked_v3_commands_reject_before_workspace_creation` **and** `test_direct_run_and_finish_pipeline_guards_cannot_be_bypassed` in `tests/test_glossary_profile_and_readonly.py`.

### Additional Concrete Defects Included in Scope
1. **Unknown added keys & conflicting duplicate keys in `sync_manual_edits` (`P1 #12` residual in `src/mimi/xuat/indexer.py:446-508`):** Block unknown added keys and conflicting duplicate keys in managed files instead of silently advancing `managed_files.file_sha256`.
2. **Non-UTF-8 corruption hazard in `undo_run` (`src/mimi/xuat/archiver.py:598`):** Switch post-modified unmanaged file restoration from `errors="replace"` to strict `decode("utf-8-sig")`.
3. **`--force` untracked-file undo DB drift (`src/mimi/xuat/exporter.py:671` & `archiver.py:669-690`):** Record `"was_managed": bool` in `updated_managed_files` so undoing a `--force` overwrite of a previously untracked file deletes its `managed_files` row.
4. **Source-hash drift guard in `ownership.py`:** Compare `t.source_sha256 == e.source_sha256` across both `v2` and `v3` (including all-drifted files and `known_literal_shas`).
5. **Non-blocking PR #13 Audit Housekeeping (`ImaterialC/A@c2e2d49f` §3):** Restore top-level convenience re-exports in `src/mimi/extract/__init__.py` and `src/mimi/workpack/__init__.py` while keeping `src/mimi/xuat/__init__.py` free of eager `.exporter` imports.

---

## 3. Architecture Overview

```mermaid
flowchart TD
    CLI["cli.py (17 Commands)<br/>Pre-WorkspaceStore RO Profile + Digest Guard<br/>(run: v3 profile check without digest lock; 6 cmds: exact digest lock)"]
    CLI -->|"v3-safe-external-1 / v2"| OWN["ownership.py<br/>Full Active Key Groups BEFORE Filtering<br/>V3NameEntryMeta + DriftedEntry + Protected Check"]
    CLI -->|"v3 / v2"| SEED["seeder.py<br/>Full Active Key Groups + V3 Reserved/Review + Gate 5 Error Guard"]
    CLI -->|"v3 / v2"| SYNC["indexer.py (sync_manual_edits)<br/>Pending-Manifest Guard + Shared-Key + Unknown-Key Block + Shared WarningAck Helper"]
    OWN --> EXP["exporter.py (build_export_plans & export_translations)<br/>Independent DriftedEntry Check + Single compute_managed_orphans()"]
    EXP -->|"--dry-run"| DRY["Zero Writes + Exact orphans_pruned & removed_managed_paths"]
    EXP -->|"--stage"| STG["Purged staging_dir/0_MasterDB/ + stage_manifest.json"]
    EXP -->|"--apply"| GUARD["Startup Pending-Manifest Guard<br/>(blocks IN_PROGRESS / uncommitted COMMITTED / CORRUPT)"]
    GUARD --> WAM["Unified Write-Ahead Manifest (IN_PROGRESS)<br/>Managed + Orphans + Pre-Planned Retirements + All Backups<br/>(never created before preflight passes & mutations > 0)"]
    WAM --> MUT["Atomic Writes / Unlinks / Retirements"]
    MUT --> DB["Single SQLite Commit (archive_runs, managed_files, archived_lines)"]
    DB --> COMM["Atomic Manifest Flip (COMMITTED)"]
    CLI -->|"undo --recover / --list (glossary-independent)"| REC["archiver.py (recover_interrupted_apply)<br/>Strict 2-Hash Disk Verification -> Rollback + DB Reconcile"]
    STG --> SIM["simulator.py (effective-map --staged DB-write-free & live)<br/>Pre-filter .zip tracking + remove_rel_paths + removed_keys + still_shadowed_by_unmanaged + warnings"]
```

---

## 4. Proposed Changes

Components are ordered by dependency layer: **Shared v3 Metadata & WarningAck Helpers -> Ownership/Seeder/Indexer -> Export/Archiver/Recovery -> Simulator -> Pipeline & CLI Unlocks -> Docs & Tests**.

---

### Component A — Shared `v3` Naming Metadata Parser, Shared `WarningAck` Helper & `glossary_sync` Text

#### [MODIFY] `src/mimi/extract/glossary_v3_candidates.py`
Add a strict, fail-closed metadata parser shared by `ownership.py`, `seeder.py`, and `indexer.py`:
- `@dataclass(frozen=True, slots=True) class V3NameEntryMeta`:
  - `deterministic_name_field: bool`
  - `reserved_from_llm_workpack: bool`
  - `requires_manual_review: bool`
  - `resolved: bool`
  - `candidate_en: str | None`
  - `review_discrepancies: tuple[str, ...]`
- `parse_v3_name_entry_meta(entry: Mapping[str, Any], *, active_snapshot_id: int) -> V3NameEntryMeta | None`:
  - Require `type(active_snapshot_id) is int` (reject `bool`/`None` with `TypeError`).
  - Require `type(entry.get("last_snapshot_id")) is int and entry["last_snapshot_id"] == active_snapshot_id`; otherwise raise `GlossaryV3Error("snapshot_mismatch", f"entry[{eid}].last_snapshot_id", ...)`.
  - Parse `context_json` strictly (reject malformed JSON or non-dict with `GlossaryV3Error("invalid_context_json", ...)`).
  - Return `None` if `"glossary_v3_name"` is absent.
  - Validate exact types of `deterministic_name_field` (`bool`), `reserved_from_llm_workpack` (`bool`), `requires_manual_review` (`bool`), `resolved` (`bool`), `candidate_en` (`str | None`), and `review_discrepancies` (`list[str]`).
  - If `reserved_from_llm_workpack is True`, enforce `resolved is True` and non-empty `candidate_en.strip()`, failing closed with `GlossaryV3Error("invalid_context_json", ...)` otherwise.

#### [MODIFY] `src/mimi/workpack/warning_review.py` & `src/mimi/workpack/validator.py`
- Add shared helper `materialize_warning_ack_from_validation(*, snapshot: GlossarySnapshot, entry_id: str, source_sha256: str, cleaned_en: str, warning_review: Mapping[str, Any], reason: str, acked_at: str) -> WarningAck` in `warning_review.py` (using `en_sha256 = sha256_text(cleaned_en)` and stamping `acked_at`, `reason`, and `acknowledged=True` consistently).
- Refactor `approve_translations()` in `validator.py` to call `materialize_warning_ack_from_validation(...)` so `approve` and `sync_manual_edits` share one identical code path with zero drift risk.

#### [MODIFY] `src/mimi/extract/glossary_sync.py`
- Update `require_v2_runtime_profile()` docstring and error message so it accurately describes v2-only operations (`load_glossary_bundle`, `load_and_sync_glossary`) instead of claiming the 7 RT-07 commands are held.
- Keep `require_v2_workspace_snapshot()`, `require_workspace_snapshot_profile()`, and `require_workspace_snapshot_profile_readonly()` fail-closed behavior unchanged.

#### [MODIFY] `src/mimi/extract/__init__.py` & `src/mimi/workpack/__init__.py` *(low-risk housekeeping from PR #13 audit §3)*
- Restore package-level convenience re-exports (`WorkspaceSnapshotInfo`, `inspect_latest_workspace_snapshot`, `require_workspace_snapshot_profile`, `require_workspace_snapshot_profile_readonly`, `V3NameEntryMeta`, `parse_v3_name_entry_meta`, `binding`, `v3_batching`, `materialize_warning_ack_from_validation`) without introducing any circular imports.

---

### Component B — Full Active Shared-Key Visibility in `ownership.py`, `seeder.py`, and `indexer.py` (`P1 #10` + RT-06 Deferred `sync_manual_edits`)

#### [MODIFY] `src/mimi/xuat/ownership.py`
1. **Expand `all_rows` query (`resolve_corpus_ownership`):**
   - Select `e.source_sha256`, `e.context_json`, `e.last_snapshot_id`, `t.source_sha256 AS tl_source_sha256`, and `t.origin AS tl_origin`.
   - Accept optional `snapshot_info: WorkspaceSnapshotInfo | None = None`; if `None`, inspect via `inspect_latest_workspace_snapshot(store)` so direct library callers cannot bypass v3 snapshot guards.
2. **Add typed `DriftedEntry` + `OwnershipPlan.drifted_entries: list[DriftedEntry]`:**
   - `@dataclass(frozen=True, slots=True) class DriftedEntry`: `entry_id: str`, `rel_path: str`, `category: str`, `unit_id: int | None`, `reason: str`.
   - Populate `plan.drifted_entries` for EVERY eligible-status row (`tl_status in allowed_set`, non-empty `en_text`) where `str(r["tl_source_sha256"] or "") != str(r["source_sha256"])`—even when **all** rows routed to `rel_path` are drifted and `rel_path` never enters `items_by_file`!
   - Also check `str(r["tl_source_sha256"] or "") == str(r["source_sha256"])` before adding any translation to `known_literal_shas` (prevents drifted rows from masquerading as group-1 dict coverage for pattern rules).
3. **Build full active key groups BEFORE pattern-rule and status filtering:**
   - If `is_v3` (`snapshot_info is not None and snapshot_info.profile == GLOSSARY_PROFILE_V3`):
     - Parse `v3_meta_by_eid[eid] = parse_v3_name_entry_meta(r, active_snapshot_id=snapshot_info.snapshot_id)` for **every** active row in `all_rows` (fail-closed `GlossaryV3Error("snapshot_mismatch", ...)` on any stale/missing `last_snapshot_id`).
   - Group ALL active non-`skill_action_regex` rows by `key_collapsed_sha` into `all_literal_groups[ksha]` **before** checking `pf.covered_entry_ids` or `allowed_set`.
   - For each `ksha, full_grp`:
     - `uncovered_grp = [r for r in full_grp if str(r["entry_id"]) not in pf.covered_entry_ids]`. If `not uncovered_grp`, skip literal emission.
     - Compute destination `rel_path, cat, uid = _determine_key_destination(uncovered_grp, ...)` and record `plan.all_active_target_files.add(rel_path)`.
     - Split `uncovered_grp` rows matching `tl_status in allowed_set` and non-empty `en_text` into `eligible` (matching `source_sha256`) vs `plan.drifted_entries` (mismatched `source_sha256`).
     - If `not eligible`: continue (never auto-emit untranslated reserved candidates).
     - **Shared-key conflict evaluation across `full_grp`:**
       1. Divergent `distinct_ens` across `eligible` -> existing `ExportConflict(kind="literal", ...)`.
       2. Protected human divergence (both `v2` & `v3`): check any non-drifted row in `full_grp` with `(tl_status == "APPROVED" or tl_origin == "human")` and non-empty `en_text`. If its `en_text.strip()` differs from `distinct_ens[0]` -> `ExportConflict(kind="protected_human_conflict", ...)`.
       3. Under `v3`: inspect `v3_meta_by_eid` for **every** row in `full_grp`:
          - Collect all reserved deterministic name rows (`meta.reserved_from_llm_workpack is True`) and their `candidate_en.strip()`. If any reserved row's `candidate_en` disagrees with `distinct_ens[0]` (or multiple reserved rows disagree) -> `ExportConflict(kind="v3_reserved_name_conflict", distinct_en=sorted({*distinct_ens, *reserved_ens}), entry_ids=..., tables=...)`.
          - Collect all manual-review deterministic name rows (`meta.requires_manual_review is True`). A review row is resolved iff it has a non-drifted `tl_status == "APPROVED"` translation whose `en_text.strip() == distinct_ens[0]`. If any manual-review row in `full_grp` is unresolved -> `ExportConflict(kind="v3_manual_review_name_conflict", ...)`.
     - Apply the same `DriftedEntry` and `last_snapshot_id` checks to `regex_groups`.

#### [MODIFY] `src/mimi/xuat/seeder.py`
1. Widen signature backward-compatibly: `seed_from_corpus(store: WorkspaceStore, *, glossary: GlossarySnapshot | None = None) -> SeedResult`.
2. Add diagnostic counters to `SeedResult` (default `0`, included in `to_dict()`):
   - `skipped_v3_name_conflict: int = 0`
   - `skipped_v3_manual_review: int = 0`
   - `skipped_v3_avoid_error: int = 0`
3. Inspect `snap_info = inspect_latest_workspace_snapshot(store)`:
   - If `snap_info is not None and snap_info.profile == GLOSSARY_PROFILE_V3`:
     - If `glossary is not None`: require `isinstance(glossary, GlossarySnapshot)` and `glossary.sha256 == snap_info.glossary_sha256` (fail-closed `GlossaryProfileError`).
     - Select `e.context_json`, `e.last_snapshot_id`, `e.key_collapsed_sha`, `e.field_path`, `e.category` in `active_rows`.
     - Build **full active key groups** by `key_collapsed_sha` BEFORE filtering out already-translated rows, calling `parse_v3_name_entry_meta(r, active_snapshot_id=snap_info.snapshot_id)` on every active row to precompute per-key `reserved_ens: set[str]` and `has_manual_review_name: bool`.
     - For each `UNTRANSLATED` candidate row with corpus value `en_val`:
       - If `has_manual_review_name`: increment `skipped_v3_manual_review` and `continue`.
       - If `reserved_ens` and (`len(reserved_ens) > 1` or `en_val not in reserved_ens`): increment `skipped_v3_name_conflict` and `continue`.
       - If `glossary is not None`: run per-call memoized `GlossaryV3Matcher(glossary).match_occurrence(decoded_jp, context=resolve_v3_entry_context(source_table, field_path, category))` + `evaluate_v3_avoid_rules(...)`; if `eval_res.errors` is non-empty, increment `skipped_v3_avoid_error` and `continue`.

#### [MODIFY] `src/mimi/xuat/indexer.py` (`sync_manual_edits`)
1. Widen signature backward-compatibly:
   ```python
   def sync_manual_edits(
       *,
       store: WorkspaceStore,
       tl_text_dir: Path,
       glossary: GlossaryBundle | GlossarySnapshot | None = None,
       val_config: ValidationConfig | None = None,
       ack_warnings: bool = False,
       ack_reason: str = "Acknowledged via sync-edits --ack-warnings",
       archive_dir: Path | None = None,
   ) -> dict[str, Any]:
   ```
2. **Pre-sync guards:**
   - Reject `ack_warnings=True` when `not isinstance(glossary, GlossarySnapshot)` with `WarningAckError`.
   - When `archive_dir is not None`: call `scan_pending_apply_manifests(archive_dir=archive_dir, store=store, tl_text_dir=tl_text_dir)` and raise `InterruptedApplyError` if any pending/corrupt apply manifest exists (prevents importing partially applied managed files as human `APPROVED` edits!).
   - When `isinstance(glossary, GlossarySnapshot)`: require matching v3 snapshot (`expected_glossary_sha256=glossary.sha256, require_snapshot=True`) and instantiate one shared `GlossaryV3Matcher(glossary)`.
   - When `glossary is None`: inspect `inspect_latest_workspace_snapshot(store)` and fail closed (`GlossaryProfileError`) if the workspace is `v3-safe-external-1` (prevents direct callers from bypassing v3 Gate 5 / naming guards).
3. **Full active shared-key visibility + unknown/duplicate key guards:**
   - Select `e.*, t.en_text, t.status AS tl_status, t.source_sha256 AS tl_source_sha256` for all active entries; under `v3`, parse `parse_v3_name_entry_meta(r, active_snapshot_id=snap_info.snapshot_id)` for every active row in `entry_lookup`.
   - While parsing each modified managed file:
     - Normalize `cleaned_val = parsed.decoded_value.strip()`.
     - Detect **duplicate keys with conflicting values** within the same file -> `file_blocked = True`.
     - Detect **unknown keys added to a managed file** (`ksha not in entry_lookup`) -> `file_blocked = True` with explicit `blocked_reasons` entry (closes `P1 #12` silent `file_sha256` advance bug).
   - For each parsed `(idx, dec_k, ksha, cleaned_val)` against the full group `candidates = entry_lookup[ksha]`:
     - **Under `v3`:**
       - If any reserved deterministic name in `candidates` has `candidate_en.strip() != cleaned_val` -> `file_blocked = True` (`V3_RESERVED_NAME_CONFLICT`).
       - If any `requires_manual_review=True` row in `candidates` is NOT already `APPROVED` with `en_text == cleaned_val` -> `file_blocked = True` (`V3_MANUAL_REVIEW_NAME_BLOCK`).
     - For each candidate whose `str(candidate["en_text"] or "").strip() != cleaned_val` (or whose `tl_status != "APPROVED"` when the key was edited):
       - Run `validate_translation(..., en_text=cleaned_val, glossary=glossary, val_config=active_val_cfg, store=store, matcher=v3_matcher, ack_warnings=ack_warnings)`.
       - Hard errors (`not vres.ok`) -> `file_blocked = True`.
       - Unacknowledged `v3` Gate 5 warnings (`vres.soft_flags` when `not ack_warnings`) -> `file_blocked = True` with warning fingerprint & hint to re-run `sync-edits --ack-warnings`.
       - When `ack_warnings=True` and `vres.warning_review` requires ack -> build `WarningAck` via shared `materialize_warning_ack_from_validation(...)` and stamp `val_dict["warning_review"]` identically to `approve_translations()`; when `vres.warning_review is None` -> stage `clear_stale_ack = True`.
   - **Atomic per-file write:** Only if `not file_blocked`, persist `save_warning_ack` / `delete_warning_ack`, upsert `en_text=cleaned_val`, `status="APPROVED"`, `origin="human"`, `validation=val_dict`, and advance `managed_files.file_sha256`. Return `warnings_acked` in the result dict alongside existing keys.

---

### Component C — Export Planner, Retirement Safety & Interrupted-Apply Crash Recovery (`P1 #6` + `P1 #9` Export Side)

#### [MODIFY] `src/mimi/xuat/exporter.py`
1. **Extract shared orphan planner helper:**
   ```python
   def compute_managed_orphans(
       *,
       store: WorkspaceStore,
       planned_paths: set[str],
       all_active_target_files: set[str],
       min_status: str,
   ) -> tuple[list[dict[str, Any]], list[str]]:
   ```
   - Called in `export_translations()` **before** branching to `dry_run`, `stage`, or `apply_to_tl` (when `not categories and not unit_ids`), and reused directly by `cli.py`'s live `effective-map`.
2. **Expand `ExportResult` (backward-compatible defaults):**
   - Add `removed_managed_paths: list[str] = field(default_factory=list)` (included in `to_dict()`).
   - Populate `orphans_pruned=len(orphans)` and `removed_managed_paths=[str(m["rel_path"]) for m in orphans]` on `--dry-run` and unfiltered `--stage` as well as `--apply`.
3. **Independent `SOURCE_DRIFT` validation check in `build_export_plans()` (all-drifted file fix):**
   - Before checking `items_by_file` (or right alongside it), iterate `ownership_plan.drifted_entries`: for every `d` matching `cat_filter` (against `d.category`) and `uid_filter` (against `d.unit_id`), append `ExportValidationViolation(code="SOURCE_DRIFT", rel_path=d.rel_path, entry_ids=(d.entry_id,), message=d.reason)`.
   - Guarantees `build_export_plans()` raises `ExportValidationError` even when 100% of rows in a target file are drifted and `rel_path` is absent from `items_by_file` / `file_meta`.
4. **Fix `--stage` clean directory + `stage_manifest.json` (`P1 #9`):**
   - Purge `staging_dir / MANAGED_ROOT` cleanly (`shutil.rmtree` if present) and recreate `staging_dir / MANAGED_ROOT` empty before writing newly planned `.txt` files (so `0` planned files leaves `0` `.txt` files on disk!).
   - Atomically write `staging_dir / "stage_manifest.json"` (`schema_version=1`, `run_id`, `min_status`, `filtered=bool(categories or unit_ids)`, `planned_files`, `removed_managed_files`, `retire_mode`, `created_at`).
5. **Crash-safe unified `--apply` write-ahead manifest (`P1 #6`):**
   - **Step 3.0 — Pending-manifest startup guard:** Call `scan_pending_apply_manifests(archive_dir=archive_dir, store=store, tl_root=tl_root, tl_text_dir=tl_text_dir)`. If non-empty (any `IN_PROGRESS`, uncommitted `COMMITTED`, or `CORRUPT` manifest), raise `InterruptedApplyError(...)` before touching anything.
   - **Step 3.1 — Full preflight** (untracked/dirty/symlink checks on `planned_paths | orphan_paths`).
   - **Step 3.2 — Pre-plan retirement in memory BEFORE creating `run_dir` or touching `tl_text_dir`:**
     - If `retire_mode in ("identical", "all")` and `dup_cands`, call `plan_duplicate_retirement(...)` in `archiver.py` (performs all validation, strict UTF-8 decoding, line verification, and byte/SHA calculation in memory — zero disk mutations, zero backups created yet!).
   - **Step 3.3 — Zero-mutation check vs. Write-Ahead Manifest:**
     - If `not plans and not orphans and not planned_retirement.has_mutations`: skip creating `IN_PROGRESS` manifest entirely (record no-op `COMMITTED` manifest + `archive_runs` row directly, or zero dangling `IN_PROGRESS` state!).
     - Otherwise: create `run_dir`, write and verify ALL backups (`prev_managed/`, `removed_managed/`, `originals/`, `empty_files/`), and atomically flush `manifest.json` (`state = "IN_PROGRESS"`) containing:
       - `tl_root`, `tl_text_dir: str(tl_text_dir.resolve())`, `min_status`, `retire_mode`, `created_at`
       - `created_managed_files`, `updated_managed_files` (including `"was_managed": bool`), `removed_managed_files`, `archived_files`, `archived_empty_files` (with all pre/post SHA-256 digests and metadata).
   - **Step 3.4 — Execute filesystem mutations with `.mimi.tmp` cleanup on error:**
     - Write planned managed files (`tmp` -> `os.replace`, `tmp.unlink(missing_ok=True)` on error).
     - Unlink verified orphans + `_prune_empty_managed_dirs`.
     - Execute pre-planned unmanaged retirements via `execute_planned_retirement(...)` (rechecking pre-image hash immediately before each write/unlink and cleaning `.mimi.tmp` on error).
   - **Step 3.5 — Single atomic SQLite commit (`archive_runs` + `managed_files` + `archived_lines`), then atomic flip of `manifest["state"] = "COMMITTED"`:**
     - Every single failure boundary (before/after any `os.replace`, `unlink`, retirement write/unlink, SQLite commit, or final manifest flip) leaves a durable, recoverable state!

#### [MODIFY] `src/mimi/xuat/archiver.py`
1. **New exception & pending-run scanner:**
   - `class InterruptedApplyError(RuntimeError)` (carries `pending_runs: list[dict[str, Any]]`).
   - `scan_pending_apply_manifests(*, archive_dir: Path, store: WorkspaceStore | None = None, tl_root: Path | None = None, tl_text_dir: Path | None = None) -> list[dict[str, Any]]`:
     - If `not archive_dir.is_dir()`: return `[]` (zero directory creation).
     - Scans direct child directories of `archive_dir` (sorted descending by name):
       - If `manifest.json` exists: parse strictly (`parse_json_unique_object`). If unreadable/malformed or missing string `"state"` -> append pending entry with `state="CORRUPT"`, `error=str(exc)`, `manifest_path=str(mp)` (fail-closed for guards, visible in `undo --list`!).
       - If `manifest.json` is absent in a `run_*` dir that contains backup subdirs (`prev_managed`/`removed_managed`/`originals`/`empty_files`) -> append pending entry with `state="CORRUPT"`, `error="Missing manifest.json in archive run directory"`.
       - If `state == "IN_PROGRESS"` -> pending (Window A).
       - If `state == "COMMITTED"` and `store is not None` and `run_id` is absent from `archive_runs` -> pending (Window B: crashed before SQLite commit).
       - Filter by matching `tl_root`/`tl_text_dir` when specified (note: `CORRUPT` manifests whose root cannot be parsed are ALWAYS included so they fail closed!).
2. **Two-phase `plan_duplicate_retirement(...)` + `write_retirement_backups(...)` + `execute_planned_retirement(...)`:**
   - `plan_duplicate_retirement` performs all containment, strict UTF-8 decode, exact candidate line verification, and `pre_sha256`/`post_sha256`/`new_bytes` computation purely in memory (zero disk writes).
   - `write_retirement_backups` writes `originals/` & `empty_files/` backups into `run_dir` only after planning confirms `has_mutations`.
   - `execute_planned_retirement` rechecks current disk SHA-256 == `pre_sha256` right before each atomic write/unlink (cleaning `.mimi.tmp` on error).
   - Standalone `archive_duplicates(...)` uses the exact same pipeline: if `not planned.has_mutations` (e.g., all candidates skipped for invalid UTF-8), returns `ArchiveSummary(files_modified=0, ...)` immediately without creating `run_dir` or any `IN_PROGRESS` manifest!
3. **Add `recover_interrupted_apply(*, store: WorkspaceStore, archive_dir: Path, tl_text_dir: Path, run_id: str | None = None, dry_run: bool = False, force: bool = False) -> dict[str, Any]` (`P1 #6`):**
   - Completely glossary- and profile-independent.
   - Scans pending manifests via `scan_pending_apply_manifests(archive_dir=archive_dir, store=store)` and selects target run (latest pending or explicit `run_id`). Fails closed immediately if target manifest has `state == "CORRUPT"`.
   - Validates `tl_root` and exact `tl_text_dir` binding (when present), containment (no symlinks / path traversal), and SHA-256 integrity of **every** backup file BEFORE any write.
   - **Strict 2-hash verification per planned file (never guesses when neither matches!):**
     - `created_managed_files`: absent -> `noop`; `sha == post_sha256` -> `unlink`; else -> `external_drift` (refuse unless `force=True`).
     - `updated_managed_files`: `sha == prev_sha256` -> `noop`; `sha == post_sha256` -> `restore(prev_managed)`; else -> `external_drift` (refuse unless `force=True`).
     - `removed_managed_files`: `sha == prev_sha256` -> `noop`; absent -> `restore(removed_managed)`; else -> `external_drift` (refuse unless `force=True`).
     - `archived_files`: `sha == pre_sha256` -> `noop`; `sha == post_sha256` -> `restore(originals)`; else -> `external_drift` (refuse unless `force=True`).
     - `archived_empty_files`: `sha == pre_sha256` -> `noop`; absent -> `restore(empty_files)`; else -> `external_drift` (refuse unless `force=True`).
   - If `dry_run=True`: return full per-file inspection plan without mutating disk, DB, or manifest.
   - If any `external_drift` and `not force`: raise `RuntimeError` listing drifted paths, modifying zero files and zero DB rows.
   - Otherwise: remove leftover `.<name>.mimi.tmp` files for planned targets; execute rollback actions (`unlink` + `_prune_empty_managed_dirs`, `_atomic_write_bytes` from backups); reconcile SQLite inside `with store.transaction()` (if `archive_runs` row exists -> mark `UNDONE`, restore `managed_files` pre-image respecting `was_managed`, mark `archived_lines` `UNDONE`; if absent -> insert `UNDONE` audit row in `archive_runs` while keeping `managed_files` untouched at its pre-image); atomically flip `manifest["state"] = "ROLLED_BACK"` (with `recovered_at = now`).
4. **Harden existing `undo_run(...)`:**
   - Add optional `archive_dir: Path | None = None` parameter (defaulting to `Path(str(row["archive_path"])).parent` when `row` exists).
   - **Pending-manifest guard before any undo:** Check `scan_pending_apply_manifests(archive_dir=scan_dir, store=store, tl_text_dir=tl_text_dir)`; if any pending/corrupt manifest exists (including an `IN_PROGRESS` crash newer than an older `ACTIVE` run, or `rid` itself tampered to `IN_PROGRESS`), fail closed with `InterruptedApplyError` (subclass of `RuntimeError`, preserving `test_undo_blocks_non_committed_manifest`)!
   - Enforce exact `tl_text_dir` match when `manifest` contains `"tl_text_dir"` (fallback to `tl_root` containment for older manifests).
   - Switch post-modified unmanaged file append (`archiver.py:598`) to strict `raw_existing.decode("utf-8-sig")` (raising `RuntimeError` on invalid UTF-8 instead of corrupting bytes with U+FFFD).
   - Respect `item.get("was_managed", True)` in `updated_managed_files` DB rollback (delete from `managed_files` when `was_managed is False`).

---

### Component D — Simulator & Staged-Delete Parity (`P1 #9`)

#### [MODIFY] `src/mimi/xuat/simulator.py`
1. **Extend `SimulatedState`:**
   - `overwritten_collapsed: dict[str, list[tuple[str, str, int, str]]] = field(default_factory=dict)` — records every earlier `(en_value, rel_path, line_no, decoded_key)` overwritten by a later-loaded file in Kevga XUAT's descending-path load order (zero overhead for non-colliding keys).
   - `skipped_scoped_entries: int = 0` — counts `#set`-scoped entries skipped during simulation.
   - `skipped_zip_files: list[str] = field(default_factory=list)` — records non-hidden `.zip` files discovered under `tl_text_dir`.
2. **Track `.zip` files BEFORE `should_skip_text_file`, plus overwrites & scoped entries in `simulate_xuat_load()`:**
   - While walking `tl_text_dir`: check `rel not in removed` and `not any(p.startswith(".") for p in rel.split("/"))` and `fname.casefold().endswith(".zip")` **before** calling `should_skip_text_file(rel)`, appending to `skipped_zip_files` (sorted deterministically) and continuing.
   - When `active_scopes` is non-empty on an `entry`/`regex` line: increment `state.skipped_scoped_entries`.
   - Before overwriting `state.collapsed_map[sha]`, append the previous tuple to `state.overwritten_collapsed.setdefault(sha, []).append(prev)`.
3. **Fix `diff_effective_maps()`:**
   - **Removed keys:** Iterate `before.collapsed_map`: for any `sha` absent in `after.collapsed_map`, increment `removed_keys` and collect up to 25 `removed_key_samples` (`jp`, `before_en`, `before_file`).
   - **Winner moved from managed:** When `prev_rel.startswith(managed_prefix)` and `not after_rel.startswith(managed_prefix)`, increment `winner_moved_from_managed`.
   - **Real `still_shadowed_by_unmanaged`:** For every `sha, (after_val, after_rel, after_ln, jp_key)` in `after.collapsed_map`: if `not after_rel.startswith(managed_prefix)` and any prior writer in `after.overwritten_collapsed.get(sha, ())` had `w_rel.startswith(managed_prefix)`:
     - Increment `still_shadowed_by_unmanaged` (and `still_shadowed_conflicting` when `w_val != after_val`).
     - Record up to 25 `shadowed_samples` (`jp`, `managed_file`, `managed_en`, `winner_file`, `winner_en`).
   - **Unsupported coverage summary:** Return `"unsupported_coverage": {"scoped_entries_skipped": after.skipped_scoped_entries, "zip_files_unsimulated": sorted(after.skipped_zip_files), "coverage_complete": after.skipped_scoped_entries == 0 and not after.skipped_zip_files}` alongside all existing keys.

---

### Component E — Unlocking the Final 7 `v3-safe-external-1` CLI Commands & Pipeline Orchestration

#### [MODIFY] `src/mimi/runner/pipeline.py`
- Update `run_full_pipeline(...)` and `run_finish_pipeline(...)` to accept optional `preloaded_v3_snapshot: GlossarySnapshot | None = None` and dispatch cleanly on `validate_glossary_profile(cfg.glossary_profile)`:
  - **`v2`:** Preserves exact existing behavior (`require_v2_workspace_snapshot` + `load_and_sync_glossary`).
  - **`v3-safe-external-1`:**
    - Loads `v3_snap = preloaded_v3_snapshot or load_glossary_v3(cfg.resolved_glossary_path)` (never calls `load_and_sync_glossary`, never writes `glossary_terms`).
    - `run_full_pipeline`: checks `require_workspace_snapshot_profile(store, expected_profile=GLOSSARY_PROFILE_V3, operation="run_full_pipeline", expected_glossary_sha256=None, require_snapshot=False)` (blocks accidental reuse of a `v2` workspace while allowing fresh extraction or v3 glossary updates!), then runs v3 `extract_derived_db(..., glossary=v3_snap, glossary_path=cfg.resolved_glossary_path)`, `index_priconnere_tl`, `seed_from_corpus(store, glossary=v3_snap)`, `split_workpacks(..., glossary=v3_snap)`, `build_translation_environment(..., glossary=v3_snap)`, `[agent-cli -> import_responses(..., glossary=v3_snap) -> repair loop -> export_translations(...) -> audit_priconnere_tl(..., glossary=v3_snap, store=store)]`.
    - `run_finish_pipeline`: checks `require_workspace_snapshot_profile(store, expected_profile=GLOSSARY_PROFILE_V3, operation="run_finish_pipeline", expected_glossary_sha256=v3_snap.sha256, require_snapshot=True)`, verifies `MANIFEST.json` + `latest_gen`, runs `import_responses(..., glossary=v3_snap)`, blocks on any error/partial/flagged/soft-flagged entry, runs `export_translations(...)`, and runs `audit_priconnere_tl(..., glossary=v3_snap, store=store)`.

#### [MODIFY] `src/mimi/cli.py`
1. **Replace RT-07 hold sets with clean full-dual-profile classification (evaluated strictly BEFORE `WorkspaceStore` construction):**
   - `validate-glossary`: read-only, no `WorkspaceStore`, dual-profile.
   - `extract` & `run`: dual-profile, may create/refresh workspace snapshot; for `run` when `cfg.workspace_db_path.is_file()`, enforce RO profile compatibility (`expected_profile=validated_profile, expected_glossary_sha256=None, require_snapshot=False`) so cross-profile reuse fails closed (`exit 4`, byte-identical DB) while an existing `v3` DB can re-extract against an updated `glossary.sha256`.
   - `_DUAL_PROFILE_SNAPSHOT_COMMANDS = frozenset({"split", "env-init", "import", "validate", "approve", "audit", "index-tl", "seed", "sync-edits", "export", "effective-map", "finish"})`:
     - Under `v2`: keep `index-tl`, `seed`, `export`, `effective-map`, and `approve` **glossary-file-optional**; load `v2` glossary for `split`, `env-init`, `import`, `validate`, `sync-edits`, `audit`, `finish`; run RO `require_workspace_snapshot_profile_readonly(..., expected_profile=GLOSSARY_PROFILE_V2, require_snapshot=False)` if DB exists.
     - Under `v3-safe-external-1`: load `preloaded_v3_snapshot = load_glossary_v3(cfg.resolved_glossary_path)` before `WorkspaceStore`; enforce `cfg.workspace_db_path.is_file()` (except standalone `audit`) and `require_workspace_snapshot_profile_readonly(..., expected_profile=GLOSSARY_PROFILE_V3, expected_glossary_sha256=preloaded_v3_snapshot.sha256, require_snapshot=True)` -> **exit `4` with zero DB creation / zero byte mutation on absent, `v2`, or digest-mismatched workspace!**
   - `status`: profile-checked, glossary-file-independent.
   - `undo`: `_RECOVERY_COMMANDS` — **100% glossary- and profile-independent**.
2. **Make `effective-map --staged` DB-write-free (both `v2` & `v3`) & fix staged/live `remove_rel_paths` + warnings:**
   - Under `effective-map --staged` (executed right after the pre-`WorkspaceStore` RO check, without constructing `WorkspaceStore`):
     - Read `cfg.staging_dir / "stage_manifest.json"` if present (fail closed on malformed JSON; extract `remove_rel_paths = set(manifest["removed_managed_files"])`; append warning if `manifest.get("filtered")` is `True`), or append a warning when `stage_manifest.json` is absent (legacy stage).
     - Run `simulate_xuat_load(cfg.tl_text_dir, overlay_files=overlay, remove_rel_paths=remove_rel_paths)` and include `"warnings"` and `"staged_removals_applied"` in the emitted JSON result.
   - Under live `effective-map` (without `--staged`):
     - Call `build_export_plans(...)` AND `compute_managed_orphans(...)`, passing `remove_rel_paths={str(m["rel_path"]) for m in orphans}` to `simulate_xuat_load(...)` and including `"warnings"` (e.g., preserved-orphan notices) and `"staged_removals_applied"` in the emitted JSON result.
3. **CLI argument & handler updates:**
   - `sync-edits`: add `--ack-warnings` and `--ack-reason` (rejected with `WarningAckError` / `exit 5` under `v2`, mirroring `approve`), and pass `archive_dir=cfg.archive_dir` and `glossary=preloaded_v3_snapshot` (under `v3`).
   - `undo`:
     - Add `--recover` and `--dry-run`.
     - Validate mutually exclusive flags with `parser.error(...)`: reject `--recover` + `--file`, `--recover` + `--list`, and `--dry-run` without `--recover`.
     - Wire `archive_dir=cfg.archive_dir` into `undo --list` (emitting `{"runs": ..., "pending_interrupted_runs": ...}`), `undo --recover`, and ordinary `undo_run`.
   - Map `InterruptedApplyError` to JSON `{"error": "INTERRUPTED_APPLY", "message": ..., "pending_runs": ...}` with exit code `5`.
   - Pass `preloaded_v3_snapshot` into `seed_from_corpus`, `sync_manual_edits`, `run_full_pipeline`, and `run_finish_pipeline` (never calling `load_and_sync_glossary` under `v3`).

#### [MODIFY] `src/mimi/workpack/env_builder.py` & `README.md`
- Update `v3` workspace instructions (`AGENTS.md`, `PARALLEL_WEB_AI_GUIDE.md`, and `prompts/AUTONOMOUS_AGENT_PROMPT.md`) to remove the stale RT-07 hold notice while continuing to forbid autonomous agents from running `approve --ack-warnings`, `sync-edits --ack-warnings`, or `export --apply` on behalf of the owner.
- Update `README.md` glossary profile section to document full 17-command `v3-safe-external-1` opt-in support (`v2` still default), shared-key naming safety, `undo --recover`, and staged-delete simulator parity.

---

## 5. Verification Plan

### Gate A — Smart Agent Core Coding Stop Gate (After Implementation)
1. Syntax compilation across all modified/added files:
   ```powershell
   $env:PYTHONDONTWRITEBYTECODE="1"
   py -3.12 -m py_compile src/mimi/extract/glossary_v3_candidates.py src/mimi/extract/glossary_sync.py src/mimi/extract/__init__.py src/mimi/workpack/__init__.py src/mimi/workpack/warning_review.py src/mimi/workpack/validator.py src/mimi/workpack/env_builder.py src/mimi/xuat/ownership.py src/mimi/xuat/seeder.py src/mimi/xuat/indexer.py src/mimi/xuat/exporter.py src/mimi/xuat/archiver.py src/mimi/xuat/simulator.py src/mimi/runner/pipeline.py src/mimi/cli.py
   ```
2. Startup circular-import check (critical invariant from PR #13):
   ```powershell
   $env:PYTHONDONTWRITEBYTECODE="1"
   $env:PYTHONPATH="src"
   py -3.12 -c "import mimi.cli; print('OK')"
   ```
3. Stop after Gate A and publish concise execution handoff report to `ImaterialC/A`.

### Gate B — Chores Agent Real-Program Smoke, Lean Tests, Ruff & Full Pytest
1. **Real-Program-First Native Smoke (strictly read-only on MasterDB & `PriconneRe-TL`; disposable copies only!):**
   - Set `PYTHONDONTWRITEBYTECODE=1`, `PYTEST_ADDOPTS=-p no:cacheprovider`, `MIMI_REPORTS_DIR=<tmp>/reports`, unset `RUFF_NO_CACHE`.
   - Extract real MasterDB (`D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`, SHA-256 `5cbca361...`) under `v3-safe-external-1` with pinned `03b6abce` `glossary.json` (`86e14702...`) into a temporary workspace DB `<tmp>/mimi_v3.db`.
   - Copy a small subset (or disposable copy) of `PriconneRe-TL/Text/` into `<tmp>/tl_copy/Text/` (NEVER write inside `C:\[Gacha]\PriconneRe-TL`!).
   - Exercise all 7 newly unlocked `v3` commands end-to-end against `<tmp>`: `index-tl`, `seed`, `export --dry-run`, `export --stage`, `effective-map --staged` (verifying `mimi_v3.db` byte-identical!), `export --apply`, `sync-edits`, `undo --list`, `undo --latest`, `run --backend prepare`, and `finish`.
   - Verify MasterDB SHA-256 unchanged + zero `-wal`/`-shm`/`-journal` sidecars; verify `D:\Leave-it-to-Mimi\reports\` untouched and pre-existing untracked local archive file untouched/unstaged.
2. **Lean Synthetic Test Suites (reusing `tests/conftest.py` `v3_glossary_factory`):**
   - Update `tests/test_glossary_profile_and_readonly.py`:
     - Update `test_blocked_v3_commands_reject_before_workspace_creation` into pre-`WorkspaceStore` read-only guard tests for all 7 newly unlocked commands:
       - 6 snapshot-bound commands (`index-tl`, `seed`, `sync-edits`, `export`, `effective-map`, `finish`): absent workspace -> exit `4` & zero DB creation; `v2` workspace -> exit `4` & byte-identical DB; glossary-digest mismatch -> exit `4` & byte-identical DB.
       - `run --backend prepare`: `v2` workspace -> exit `4` & byte-identical DB; existing `v3` workspace with updated `glossary.sha256` -> succeeds and re-extracts cleanly!
     - Update `test_direct_run_and_finish_pipeline_guards_cannot_be_bypassed`: verify `v3` `run_full_pipeline` and `run_finish_pipeline` both fail closed (`GlossaryProfileError`) on a `v2`-extracted workspace, `v3` `run_finish_pipeline` fails closed on a workspace without a snapshot, and unknown profile / `v2` missing glossary checks remain intact.
   - Add `tests/test_rt07_shared_keys_recovery_and_simulator.py` covering:
     1. **`P1 #10` Shared-key visibility & v3 naming safety:**
        - Divergent non-name sibling vs untranslated reserved deterministic name (`reserved_from_llm_workpack=True`) -> `ExportConflictError` (`v3_reserved_name_conflict`).
        - Agreeing non-name sibling + reserved deterministic name -> emits once cleanly; untranslated reserved name alone -> NOT auto-emitted.
        - Unresolved `requires_manual_review=True` name colliding with eligible sibling -> `ExportConflictError` (`v3_manual_review_name_conflict`), passing once the review name is `APPROVED` with matching EN.
        - Stale `last_snapshot_id` -> `GlossaryV3Error("snapshot_mismatch")`.
        - `SOURCE_DRIFT` on **both** a partially drifted file and an **all-drifted** file (confirming `ExportValidationError("SOURCE_DRIFT")` fires and the file is never misclassified as a prunable orphan!).
        - `v3` `seed_from_corpus`: skips corpus values contradicting reserved `candidate_en`, skips manual-review name keys, skips Gate 5 `enforce="error"` avoid hits, seeds safe matching keys cleanly.
        - `v3` `sync_manual_edits`: blocks reserved-name divergence, blocks unknown added keys (without advancing `file_sha256`), blocks duplicate conflicting keys, blocks on pending interrupted apply manifest, enforces Gate 5 `AvoidRule` (`enforce="error"` hard-blocked; `enforce="warning"` blocked without `--ack-warnings`, accepted with shared `WarningAck` parity + clean follow-up `validate`/`export` + stale cleanup with `--ack-warnings`).
     2. **`P1 #6` Fault-injected crash recovery & zero-mutation hygiene:**
        - Injected failure on 2nd managed `os.replace`, during orphan `unlink`, during unmanaged retirement write/unlink, and during SQLite `commit` (Window B) -> all leave recoverable manifests; subsequent `--apply`, ordinary `undo_run` (including when an older `ACTIVE` run exists in `archive_runs`!), and `sync-edits` all fail closed with `InterruptedApplyError`; `undo --list` reports `pending_interrupted_runs`; `undo --recover --dry-run` previews exact actions; `undo --recover` restores byte-identical disk & DB and flips manifest to `ROLLED_BACK`.
        - External post-crash drift -> `undo --recover` refuses without `--force`, leaving drifted file untouched.
        - Corrupt/unreadable `manifest.json` -> surfaced in `undo --list`, blocks `--apply` / ordinary `undo` / `undo --recover` fail-closed.
        - All-invalid-UTF-8 standalone `archive_duplicates` & preflight-blocked `--apply` -> zero dangling `IN_PROGRESS` manifests left on disk.
        - Glossary-independence: `undo --recover` succeeds even when `glossary.json` is deleted/corrupted and `--glossary-profile` is invalid/absent.
        - CLI flag guards: `--recover` + `--file`, `--recover` + `--list`, and `--dry-run` without `--recover` rejected (`exit 2`).
        - Strict UTF-8 on post-modified unmanaged file undo + `--force` untracked-file DB rollback.
     3. **`P1 #9` Staged-delete & simulator parity:**
        - Reproduces `observations.py` scenario: `--dry-run`, `--stage`, live `effective-map`, `effective-map --staged`, and `--apply` all report identical `orphans_pruned == 1`, `0` `.txt` files left in `staging_dir/0_MasterDB/` when `files_planned == 0`, matching `effective_keys_after` (`6 -> 5 -> 5`), `removed_keys == 1`, `still_shadowed_by_unmanaged == 1` when `0_First.txt` shadows `0_MasterDB/Test.txt`.
        - `.zip` file under `tl_text_dir` recorded in `unsupported_coverage.zip_files_unsimulated` (verifying pre-filter detection!) alongside `scoped_entries_skipped`.
        - `effective-map --staged` surfaces missing/filtered `stage_manifest.json` warnings in JSON output and keeps `mimi.db` byte-identical under `v3`.
     4. **Full 7-command `v3` CLI & `pipeline.py` smoke:**
        - `run --backend prepare` -> `index-tl` -> `seed` -> `sync-edits` -> `export --dry-run/--stage/--apply` -> `effective-map --staged` -> `finish` (zero `glossary_terms` writes under `v3`).
3. **Final Lint & Full Suite:**
   ```powershell
   Remove-Item Env:RUFF_NO_CACHE -ErrorAction SilentlyContinue
   $env:PYTHONDONTWRITEBYTECODE="1"
   $env:PYTEST_ADDOPTS="-p no:cacheprovider"
   ruff check --no-cache src tests
   py -3.12 -m pytest -q -ra --tb=short
   ```
