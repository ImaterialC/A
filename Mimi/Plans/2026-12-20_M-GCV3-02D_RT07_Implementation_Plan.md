# Implementation Plan — M-GCV3-02D (RT-07): Shared-Key Export Safety, Crash-Recoverable Apply, Simulator Parity & Final 7 `v3` CLI Unlocks

- **Date:** 2026-12-20
- **Author:** Antigravity (Plan Mode)
- **Target Repository:** `ImaterialC/Leave-it-to-Mimi` (`main@08f16899ad681ca18bef1316a548a7f4845e8ce1`)
- **Pinned Upstream Reference (Read-Only):** `ImaterialC/PriconneRe-TL@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` (`docs/glossary/CONTRACT.md` rev 1, `docs/glossary/glossary.json` SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`)
- **Coordination Context:** `ImaterialC/A@6084f514` (RT-06 Complete / RT-07 Ready Handover), `Mimi/20261219_sandbox/README.md` (`P1 #6`, `P1 #9`, `P1 #10`), `Mimi/Reviews/2026-12-19_Sandbox_Review_Triage_And_PreHardening_Scope.md` (`9c66628d`), `Mimi/Reviews/2026-12-19_M-GCV3-02C_RT06_Plan_Rev2_PreExecution_Audit.md` (`21f1e8f`), `Mimi/Reviews/2026-12-19_M-GCV3-02C_PR13_Lead_Audit.md` (`c2e2d49f`)
- **Locked Invariants Preserved:** Python 3.12 stdlib-only; `$0` external LLM API budget; `SCHEMA_VERSION = "2"` (`src/mimi/db/schema.sql` & `src/mimi/db/store.py` **untouched**); `v2` remains default profile; `v3-safe-external-1` opt-in only; no placeholder masking engine; no `voice_summary`/speaker projection in v3; `skill_action_regex` default off; `undo` strictly glossary- and profile-independent; `src/mimi/xuat/__init__.py` remains free of eager `.exporter` imports.

---

## 1. Goal Description

M-GCV3-02D (RT-07) completes the **M-GCV3-02** runtime milestone by closing the final three open P1 safety blockers from the independent sandbox review (`P1 #10`, `P1 #6`, `P1 #9`)—which also harden the existing `v2` export/apply/simulator path—and unlocking the remaining 7 corpus-bridge & export CLI commands under `v3-safe-external-1`:

1. **Full Active Shared-Key Group Visibility & `v3` Naming/Export Safety (`P1 #10` + deferred RT-06 `sync_manual_edits` wiring):**
   - On live MasterDB (`74,649` active entries), `364` of `382` reserved deterministic name keys (`~1,111–1,112` rows) overlap with `6,468` eligible non-name rows in XUAT's global key space (plus `2` manual-review name keys overlapping non-name rows).
   - Build full active key groups **before** pattern-rule or status filtering across `ownership.py`, `seeder.py`, and `indexer.py` (`sync_manual_edits`), verify `last_snapshot_id == active_snapshot_id` and `t.source_sha256 == e.source_sha256`, enforce reserved-name and manual-review-name constraints against sibling keys, wire `GlossaryV3Matcher` + drift-detecting `WarningAck` (`--ack-warnings`) into `sync_manual_edits`, and block unknown added keys / conflicting duplicate keys in managed files.
2. **Export Planner, Retirement Safety & Deterministic Interrupted-Apply Recovery (`P1 #6`):**
   - Pre-plan **both** managed writes/orphan prunes and opt-in unmanaged duplicate retirements (with verified backups and both pre/post SHA-256 digests) into a single write-ahead `manifest.json` **before** mutating any file in `tl_text_dir`.
   - Add a pre-apply pending-manifest guard and an explicit, deterministic, 2-hash-verified rollback routine (`mimi undo --recover [--run-id <id>] [--dry-run] [--force]`) inside the existing glossary-independent `undo` command, plus `pending_interrupted_runs` visibility in `mimi undo --list`.
3. **Staged-Delete & Simulator Parity (`P1 #9`):**
   - Compute managed orphan removals once in a shared planner helper so `--dry-run`, `--stage`, live `effective-map`, `effective-map --staged`, and `--apply` predict identical file additions, updates, and removals.
   - Clean stale files under `staging_dir/0_MasterDB/` on every `--stage`, persist `staging_dir/stage_manifest.json` with `removed_managed_files`, pass `remove_rel_paths` into `simulate_xuat_load`, and fix `diff_effective_maps` to report `removed_keys`, `winner_moved_from_managed`, real `still_shadowed_by_unmanaged` counts, and explicit `unsupported_coverage` (scoped lines & `.zip` files).
4. **Unlock the Final 7 `v3-safe-external-1` CLI Commands:**
   - Move `index-tl`, `seed`, `sync-edits`, `export`, `effective-map`, `run`, and `finish` from the RT-07 hold into dual-profile support with strict pre-`WorkspaceStore` read-only snapshot/profile/digest guards (`exit 4`, zero DB creation/byte mutation on mismatch), keeping `v2` default, `v2` glossary-optional commands unchanged, `effective-map --staged` DB-write-free under `v3`, and `SCHEMA_VERSION = "2"` untouched.

---

## 2. User Review Required — Decisions, Opinions, Suggestions & Criticisms

> [!IMPORTANT]
> Please review the 4 architectural decisions and critiques below before execution starts. Recommended defaults are marked **(Recommended)** and are assumed in the Proposed Changes unless you prefer an alternative.

### Decision 1 — Shared-Key Conflict Policy (`P1 #10`): Hard-Fail (`ExportConflictError`) vs. Selective Withhold
- **Context:** When an active literal key group under `v3-safe-external-1` has an eligible translation (`en_text`) AND shares its XUAT lookup key with a `glossary_v3_name` row:
  - **Case A (Reserved Name Divergence):** A reserved deterministic name (`reserved_from_llm_workpack=True`, `candidate_en="Kyaru"`) collides with a divergent eligible sibling translation (e.g. `"Karyl"`).
  - **Case B (Unresolved Manual-Review Name Collision):** A `requires_manual_review=True` name row (only **2** overlapping keys on live MasterDB) collides with an eligible non-name sibling while the review name row itself has no agreeing `APPROVED` translation.
- **Criticism of Sandbox README §3 #5 ("withhold the whole key"):** Silently withholding a conflicting key during `export --apply` exits `0` while silently dropping an entry the owner believed was `REVIEWED`/`APPROVED`. That contradicts `ownership.py`'s established fail-closed `ExportConflictError` design.
- **Recommendation (Recommended):**
  - **Hard-fail via `ExportConflictError` (`exit 5`) for BOTH Case A (`kind="v3_reserved_name_conflict"`) and Case B (`kind="v3_manual_review_name_conflict"`)**—and emit once cleanly whenever all eligible values agree with `candidate_en` (or when every `requires_manual_review` row in the group has an agreeing `APPROVED` translation). Never auto-emit untranslated reserved candidates (preserves RT-03 `"auto_inserted_translations": False`).
  - **Alternative:** Hard-fail Case A (`v3_reserved_name_conflict`), but **withhold with explicit warning + `withheld_keys` report field** for Case B (`requires_manual_review`) so 2 unresolved NPC names cannot block exporting unrelated categories before manual review is finished. Confirm if you prefer this hybrid over pure hard-fail.

### Decision 2 — `v3` `seed_from_corpus` Scope: Reserved-Name Guard Only vs. Also Gate 5 `enforce="error"` Guard
- **Context:** Under `v2`, `seed_from_corpus(store)` is glossary-free (structural + RHS `TL_NOTE`/`XU003` + tag-nesting checks). Under `v3-safe-external-1`, `cli.py` already preloads `GlossarySnapshot` for `seed` to verify the workspace snapshot digest.
- **Opinion & Recommendation (Recommended):** Pass `glossary=preloaded_v3_snapshot` into `seed_from_corpus(store, glossary=...)` so `v3 seed` skips:
  1. Corpus values diverging from any reserved `candidate_en` in the full active shared-key group (`skipped_v3_name_conflict`),
  2. Any key group containing a `requires_manual_review=True` name row (`skipped_v3_manual_review`), and
  3. Any corpus value triggering a Gate 5 `enforce="error"` `AvoidRule` (using a per-call `(decoded_jp, GlossaryContext)` memo -> `skipped_v3_avoid_error`).
  - Why: Prevents seeding known-forbidden official spellings (e.g. `Karyl`) from legacy unmanaged `PriconneRe-TL` files into `mimi.db`, so they remain `UNTRANSLATED` and enter clean workpacks.
- **Alternative:** Enforce only (1) & (2) in `seeder.py` and defer Gate 5 `AvoidRule` checks to `validate`/`approve`, keeping `seed` completely independent of `GlossaryV3Matcher`.

### Decision 3 — Interrupted `--apply` Recovery UX (`P1 #6`): Explicit `mimi undo --recover` vs. Automatic In-Process Rollback
- **Criticism of auto-rollback inside `export_translations()`'s `except` block:** An in-process `except` handler cannot execute on `SIGKILL`, OOM, or power loss—so an on-disk `IN_PROGRESS` recovery engine is mandatory regardless. Running hidden file writes inside an `except` block during a disk-full/permission error risks secondary failures that mask the original error and bypasses testing the real crash-recovery path.
- **Recommendation (Recommended):**
  - Keep recovery **explicit** via `mimi undo --recover [--run-id <id>] [--dry-run] [--force]` (reusing the existing glossary-independent `_RECOVERY_COMMANDS` command, without adding a parked standalone `recover` subcommand).
  - Surface pending interrupted manifests in `mimi undo --list` (`pending_interrupted_runs`) and block any new `export --apply` with `InterruptedApplyError` (`exit 5`) until recovered.
  - Keep ordinary `undo_run()` (without `--recover`) strictly refusing `state != "COMMITTED"`, preserving `tests/test_safety_hardening_pre.py::test_undo_blocks_non_committed_manifest` verbatim.

### Decision 4 — Staging Directory Path Compatibility (`P1 #9`)
- **Criticism of per-run staging subdirectories (`out/xuat/<run_id>/0_MasterDB/`):** While Sandbox README mentioned "fresh per-run stages", changing the staged output path away from `staging_dir / "0_MasterDB"` breaks existing user workflows, `effective-map --staged`, and existing tests (`test_exporter_archive_and_undo.py:70`, `test_runner_pipeline.py:43`).
- **Recommendation (Recommended):** Preserve `cfg.staging_dir / "0_MasterDB"` as the stable path, **cleanly purge stale files under `staging_dir / "0_MasterDB"`** on every `--stage` run (leaving an empty `0_MasterDB/` dir with `0` `.txt` files when `files_planned == 0`), and atomically write `staging_dir / "stage_manifest.json"` recording `removed_managed_files` and `filtered`.

### Additional Concrete Defects Found During Codebase Inspection (Included in Scope)
1. **Unknown added keys in `sync_manual_edits` (`P1 #12` residual in `src/mimi/xuat/indexer.py:446-508`):** Currently, manually adding an unknown JP key to a `0_MasterDB/` file matches zero entries in `entry_lookup`, logs zero errors, and **advances `managed_files.file_sha256`**—causing the next `export --apply` to silently overwrite and erase the user's added line! RT-07 fixes this by blocking unknown added keys and conflicting duplicate keys in managed files.
2. **Non-UTF-8 corruption hazard in `undo_run` (`src/mimi/xuat/archiver.py:598`):** Post-modified unmanaged file restoration currently decodes with `errors="replace"`. RT-07 switches this to strict UTF-8 decoding (failing cleanly without corrupting unrelated bytes).
3. **`--force` untracked-file undo DB drift (`src/mimi/xuat/exporter.py:671` & `archiver.py:669-690`):** Recording `"was_managed": bool` in `updated_managed_files` ensures undoing a `--force` overwrite of a previously untracked file deletes its `managed_files` row instead of leaving a stale entry.
4. **Source-hash drift guard in `ownership.py`:** `ownership.py` currently does not select or compare `t.source_sha256` against `e.source_sha256`. RT-07 adds `SOURCE_DRIFT` detection for eligible translations in `build_export_plans` (both `v2` and `v3`).
5. **Non-blocking PR #13 Audit Housekeeping (`ImaterialC/A@c2e2d49f` §3):** Optionally restore top-level convenience re-exports in `src/mimi/extract/__init__.py` and `src/mimi/workpack/__init__.py` (while keeping `src/mimi/xuat/__init__.py` strictly free of eager `.exporter` imports to avoid circular imports).

---

## 3. Architecture Overview

```mermaid
flowchart TD
    CLI["cli.py (17 Commands)<br/>Pre-WorkspaceStore RO Profile + Digest Guard"]
    CLI -->|"v3-safe-external-1 / v2"| OWN["ownership.py<br/>Full Active Key Groups BEFORE Filtering<br/>V3NameEntryMeta + Drift + Protected Check"]
    CLI -->|"v3 / v2"| SEED["seeder.py<br/>Full Active Key Groups + V3 Reserved/Review + Gate 5 Error Guard"]
    CLI -->|"v3 / v2"| SYNC["indexer.py (sync_manual_edits)<br/>Shared-Key Check + Unknown-Key Block + V3 Matcher & WarningAck"]
    OWN --> EXP["exporter.py (build_export_plans & export_translations)<br/>Single Orphan Helper (_compute_managed_orphans)"]
    EXP -->|"--dry-run"| DRY["Zero Writes + Exact orphans_pruned & removed_managed_paths"]
    EXP -->|"--stage"| STG["Purged staging_dir/0_MasterDB/ + stage_manifest.json"]
    EXP -->|"--apply"| GUARD["Startup Pending-Manifest Guard<br/>(blocks if IN_PROGRESS or uncommitted COMMITTED)"]
    GUARD --> WAM["Unified Write-Ahead Manifest (IN_PROGRESS)<br/>Managed + Orphans + Pre-Planned Retirements + All Backups"]
    WAM --> MUT["Atomic Writes / Unlinks / Retirements"]
    MUT --> DB["SQLite Commit (archive_runs, managed_files, archived_lines)"]
    DB --> COMM["Atomic Manifest Flip (COMMITTED)"]
    CLI -->|"undo --recover (glossary-independent)"| REC["archiver.py (recover_interrupted_apply)<br/>Strict 2-Hash Disk Verification -> Rollback + DB Reconcile"]
    STG --> SIM["simulator.py (effective-map --staged & live)<br/>remove_rel_paths + removed_keys + still_shadowed_by_unmanaged + unsupported_coverage"]
```

---

## 4. Proposed Changes

Components are ordered by dependency layer: **Shared v3 Metadata Helper -> Corpus/Ownership/Seeder/Indexer -> Export/Archiver/Recovery -> Simulator -> Pipeline & CLI Unlocks -> Docs & Tests**.

---

### Component A — Shared `v3` Naming Metadata Parser & `glossary_sync` Guard Text

#### [MODIFY] `src/mimi/extract/glossary_v3_candidates.py`
Add a small, strict, fail-closed metadata parser shared by `ownership.py`, `seeder.py`, and `indexer.py` (preventing duplicated `context_json` parsing):
- Add `@dataclass(frozen=True, slots=True) class V3NameEntryMeta`:
  - `deterministic_name_field: bool`
  - `reserved_from_llm_workpack: bool`
  - `requires_manual_review: bool`
  - `resolved: bool`
  - `candidate_en: str | None`
  - `review_discrepancies: tuple[str, ...]`
- Add `parse_v3_name_entry_meta(entry: Mapping[str, Any], *, active_snapshot_id: int) -> V3NameEntryMeta | None`:
  - Require `type(active_snapshot_id) is int` (reject `bool`/`None` with `TypeError`).
  - Require `type(entry.get("last_snapshot_id")) is int and entry["last_snapshot_id"] == active_snapshot_id`; otherwise raise `GlossaryV3Error("snapshot_mismatch", f"entry[{eid}].last_snapshot_id", ...)`.
  - Parse `context_json` strictly (reject malformed JSON or non-dict with `GlossaryV3Error("invalid_context_json", ...)`).
  - Return `None` if `"glossary_v3_name"` is absent.
  - Validate exact types of `deterministic_name_field` (`bool`), `reserved_from_llm_workpack` (`bool`), `requires_manual_review` (`bool`), `resolved` (`bool`), `candidate_en` (`str | None`), and `review_discrepancies` (`list[str]`).
  - If `reserved_from_llm_workpack is True`, enforce `resolved is True` and non-empty `candidate_en.strip()`, failing closed with `GlossaryV3Error("invalid_context_json", ...)` otherwise.

#### [MODIFY] `src/mimi/extract/glossary_sync.py`
- Update `require_v2_runtime_profile()` docstring and error message so it accurately describes v2-only operations (`load_glossary_bundle`, `load_and_sync_glossary`) instead of claiming the 7 RT-07 commands are held.
- Keep `require_v2_workspace_snapshot()`, `require_workspace_snapshot_profile()`, and `require_workspace_snapshot_profile_readonly()` unchanged in behavior (fail-closed on malformed `provenance_json` or profile/digest mismatch).

#### [MODIFY] `src/mimi/extract/__init__.py` & `src/mimi/workpack/__init__.py` *(optional low-risk housekeeping from PR #13 audit §3)*
- Restore package-level convenience re-exports (`WorkspaceSnapshotInfo`, `inspect_latest_workspace_snapshot`, `require_workspace_snapshot_profile`, `require_workspace_snapshot_profile_readonly`, `V3NameEntryMeta`, `parse_v3_name_entry_meta`, `binding`, `v3_batching`) without introducing any circular imports.

---

### Component B — Full Active Shared-Key Visibility in `ownership.py`, `seeder.py`, and `indexer.py` (`P1 #10` + RT-06 Deferred `sync_manual_edits`)

#### [MODIFY] `src/mimi/xuat/ownership.py`
1. **Expand `all_rows` query (`resolve_corpus_ownership`):**
   - Select `e.source_sha256`, `e.context_json`, `e.last_snapshot_id`, `t.source_sha256 AS tl_source_sha256`, and `t.origin AS tl_origin` alongside existing columns.
   - Accept optional `snapshot_info: WorkspaceSnapshotInfo | None = None`; if `None`, inspect via `inspect_latest_workspace_snapshot(store)` so direct library callers cannot bypass v3 snapshot guards.
2. **Add `drifted_entry_ids: dict[str, tuple[str, str]]` to `OwnershipPlan`** (maps `entry_id -> (rel_path, reason)` so `build_export_plans` raises `ExportValidationError("SOURCE_DRIFT")` cleanly for selected files rather than silently exporting or dropping drifted rows).
   - Also check `str(r["tl_source_sha256"] or "") == str(r["source_sha256"])` before adding any translation to `known_literal_shas` (prevents drifted rows from masquerading as group-1 dict coverage for pattern rules).
3. **Build full active key groups BEFORE pattern-rule and status filtering:**
   - If `is_v3` (`snapshot_info is not None and snapshot_info.profile == GLOSSARY_PROFILE_V3`):
     - Parse `v3_meta_by_eid[eid] = parse_v3_name_entry_meta(r, active_snapshot_id=snapshot_info.snapshot_id)` for **every** active row in `all_rows` (fail-closed `GlossaryV3Error("snapshot_mismatch", ...)` on any stale/missing `last_snapshot_id`).
   - Group ALL active non-`skill_action_regex` rows by `key_collapsed_sha` into `all_literal_groups[ksha]` **before** checking `pf.covered_entry_ids` or `allowed_set`.
   - For each `ksha, full_grp`:
     - `uncovered_grp = [r for r in full_grp if str(r["entry_id"]) not in pf.covered_entry_ids]`. If `not uncovered_grp`, skip literal emission (exact v2 parity for pattern-covered rows).
     - Compute destination `rel_path, cat, uid = _determine_key_destination(uncovered_grp, ...)` and record `plan.all_active_target_files.add(rel_path)`.
     - Partition `uncovered_grp` eligible candidates (`tl_status in allowed_set` and non-empty `en_text`):
       - Rows with `str(r["tl_source_sha256"] or "") != str(r["source_sha256"])` -> record in `plan.drifted_entry_ids[eid] = (rel_path, ...)` and exclude from `eligible`.
     - If `not eligible`: continue (never auto-emit untranslated reserved candidates).
     - **Shared-key conflict evaluation across `full_grp`:**
       1. Divergent `distinct_ens` across `eligible` -> existing `ExportConflict(kind="literal", ...)`.
       2. Protected human divergence (both `v2` & `v3`): check any non-drifted row in `full_grp` with `(tl_status == "APPROVED" or tl_origin == "human")` and non-empty `en_text`. If its `en_text.strip()` differs from `distinct_ens[0]` -> `ExportConflict(kind="protected_human_conflict", ...)`.
       3. Under `v3`: inspect `v3_meta_by_eid` for **every** row in `full_grp`:
          - Collect all reserved deterministic name rows (`meta.reserved_from_llm_workpack is True`) and their `candidate_en.strip()`.
            - If any reserved row's `candidate_en` disagrees with `distinct_ens[0]` (or multiple reserved rows disagree) -> `ExportConflict(kind="v3_reserved_name_conflict", distinct_en=sorted({*distinct_ens, *reserved_ens}), entry_ids=..., tables=...)`.
          - Collect all manual-review deterministic name rows (`meta.requires_manual_review is True`).
            - A review row is considered resolved iff it has a non-drifted `tl_status == "APPROVED"` translation whose `en_text.strip() == distinct_ens[0]`.
            - If any manual-review row in `full_grp` is unresolved -> `ExportConflict(kind="v3_manual_review_name_conflict", ...)` *(or withhold with warning if Decision 1 hybrid is chosen)*.
     - Apply the same `SOURCE_DRIFT` and `last_snapshot_id` checks to `regex_groups`.

#### [MODIFY] `src/mimi/xuat/seeder.py`
1. Widen signature backward-compatibly: `seed_from_corpus(store: WorkspaceStore, *, glossary: GlossarySnapshot | None = None) -> SeedResult`.
2. Add optional diagnostic counters to `SeedResult` (default `0`, included in `to_dict()`):
   - `skipped_v3_name_conflict: int = 0`
   - `skipped_v3_manual_review: int = 0`
   - `skipped_v3_avoid_error: int = 0`
3. Inspect `snap_info = inspect_latest_workspace_snapshot(store)`:
   - If `snap_info is not None and snap_info.profile == GLOSSARY_PROFILE_V3`:
     - If `glossary is not None`: require `isinstance(glossary, GlossarySnapshot)` and `glossary.sha256 == snap_info.glossary_sha256` (fail-closed `GlossaryProfileError`).
     - Select `e.context_json`, `e.last_snapshot_id`, `e.key_collapsed_sha`, `e.field_path`, `e.category` in `active_rows`.
     - Build **full active key groups** by `key_collapsed_sha` BEFORE filtering out already-translated rows, calling `parse_v3_name_entry_meta(r, active_snapshot_id=snap_info.snapshot_id)` on every active row:
       - Per `ksha`, precompute `reserved_ens: set[str]` and `has_manual_review_name: bool`.
     - For each `UNTRANSLATED` candidate row with corpus value `en_val`:
       - If `has_manual_review_name`: increment `skipped_v3_manual_review` and `continue`.
       - If `reserved_ens` and `en_val not in reserved_ens` (or `len(reserved_ens) > 1`): increment `skipped_v3_name_conflict` and `continue`.
       - If `glossary is not None` *(Decision 2)*: run memoized `GlossaryV3Matcher(glossary).match_occurrence(decoded_jp, context=resolve_v3_entry_context(...))` + `evaluate_v3_avoid_rules(...)`; if `eval_res.errors` is non-empty, increment `skipped_v3_avoid_error` and `continue`.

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
   ) -> dict[str, Any]:
   ```
2. **Profile / `ack_warnings` validation:**
   - Reject `ack_warnings=True` when `not isinstance(glossary, GlossarySnapshot)` with `WarningAckError`.
   - When `isinstance(glossary, GlossarySnapshot)`:
     - Require matching v3 snapshot via `require_workspace_snapshot_profile(store, expected_profile=GLOSSARY_PROFILE_V3, operation="sync_manual_edits", expected_glossary_sha256=glossary.sha256, require_snapshot=True)`.
     - Instantiate one shared `v3_matcher = GlossaryV3Matcher(glossary)` per call.
   - If `glossary is None` on a `v3` workspace (direct library caller): inspect `snap_info = inspect_latest_workspace_snapshot(store)` and fail closed (`GlossaryProfileError`) if `snap_info.profile == GLOSSARY_PROFILE_V3`, preventing unvalidated bypass of v3 Gate 5 / reserved-name checks!
3. **Full active shared-key visibility + unknown/duplicate key guards:**
   - Select `e.*, t.en_text, t.status AS tl_status, t.source_sha256 AS tl_source_sha256` for all active entries; under `v3`, parse `parse_v3_name_entry_meta(r, active_snapshot_id=snap_info.snapshot_id)` for every active row in `entry_lookup`.
   - While parsing each modified managed file:
     - Detect **duplicate keys with conflicting values** within the same file -> `file_blocked = True`.
     - Detect **unknown keys added to a managed file** (`ksha not in entry_lookup`) -> `file_blocked = True` with explicit `blocked_reasons` entry (closes `P1 #12` silent hash-advance bug).
   - For each parsed `(idx, dec_k, ksha, dec_val)` against the full group `candidates = entry_lookup[ksha]`:
     - **Under `v3`:**
       - Check reserved deterministic names in `candidates`: if any reserved row has `candidate_en.strip() != dec_val.strip()` -> `file_blocked = True`, append `V3_RESERVED_NAME_CONFLICT` error.
       - Check `requires_manual_review=True` rows in `candidates`: if any manual-review row is NOT already `APPROVED` with `en_text == dec_val`, block silent shared-key fan-out (`file_blocked = True`, `V3_MANUAL_REVIEW_NAME_BLOCK`) unless the file edit specifically targets an explicit human resolution workflow (keeping shared non-name edits from accidentally auto-approving ambiguous collab names).
     - For each candidate whose `en_text != dec_val` (or whose `tl_status != "APPROVED"` when edited):
       - Run `validate_translation(..., glossary=glossary, val_config=active_val_cfg, store=store, matcher=v3_matcher, ack_warnings=ack_warnings)`.
       - Hard errors (`not vres.ok`) -> `file_blocked = True`.
       - Unacknowledged `v3` Gate 5 warnings (`vres.soft_flags` when `not ack_warnings`) -> `file_blocked = True` with warning fingerprint & hint to re-run `sync-edits --ack-warnings`.
       - When `ack_warnings=True` and `vres.warning_review` requires ack -> stage `build_warning_ack(...)` and stamp `acked_at`/`reason`; when `vres.warning_review is None` -> stage `clear_stale_ack = True`.
   - **Atomic per-file write:** Only if `not file_blocked`, persist `save_warning_ack` / `delete_warning_ack`, upsert `APPROVED` (`origin="human"`), and advance `managed_files.file_sha256`. Return `warnings_acked` in the result dict alongside existing keys.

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
   - Returns `(orphans, preserved_warnings)` using the exact existing `--min-status`-safe logic.
   - Called in `export_translations()` **before** branching to `dry_run`, `stage`, or `apply_to_tl` (when `not categories and not unit_ids`), and reused directly by `cli.py`'s live `effective-map`!
2. **Expand `ExportResult` (backward-compatible defaults):**
   - Add `removed_managed_paths: list[str] = field(default_factory=list)` (included in `to_dict()`).
   - Set `orphans_pruned=len(orphans)` and `removed_managed_paths=[str(m["rel_path"]) for m in orphans]` on `--dry-run` and unfiltered `--stage` as well as `--apply`!
3. **Add `SOURCE_DRIFT` validation check in `build_export_plans()`:**
   - For any `entry_id` in `ownership_plan.drifted_entry_ids` whose target `rel_path` matches the selected filters, append `ExportValidationViolation(code="SOURCE_DRIFT", ...)` so `build_export_plans` raises `ExportValidationError`.
4. **Fix `--stage` clean directory + `stage_manifest.json` (`P1 #9`):**
   - Write to `staging_dir`:
     - Cleanly remove stale files under `staging_dir / MANAGED_ROOT` (via `shutil.rmtree` if it exists, then `mkdir(parents=True, exist_ok=True)` so `staging_dir / MANAGED_ROOT` exists cleanly with `0` `.txt` files when `plans` is empty!).
     - Write all newly planned `.txt` files under `staging_dir / MANAGED_ROOT`.
     - Atomically write `staging_dir / "stage_manifest.json"` (`schema_version=1`, `run_id`, `min_status`, `filtered=bool(categories or unit_ids)`, `planned_files`, `removed_managed_files`, `retire_mode`, `created_at`).
5. **Crash-safe unified `--apply` write-ahead manifest (`P1 #6`):**
   - **Step 3.0 — Pending-manifest startup guard:** Before mutating anything, call `scan_pending_apply_manifests(archive_dir=archive_dir, store=store, tl_root=tl_root, tl_text_dir=tl_text_dir)`. If any pending interrupted run exists (`state == "IN_PROGRESS"` or `state == "COMMITTED"` missing from `archive_runs`), raise `InterruptedApplyError(...)` instructing the user to run `mimi undo --recover --run-id <run_id>`!
   - **Step 3.1 — Full preflight** (existing untracked/dirty/symlink checks on `planned_paths | orphan_paths`).
   - **Step 3.2 — Pre-plan retirement BEFORE touching `tl_text_dir`:**
     - If `retire_mode in ("identical", "all")` and `dup_cands`, call `plan_duplicate_retirement(...)` in `archiver.py` to strictly decode, verify exact line matches, compute `pre_sha256` & `post_sha256`, write verified `originals/` & `empty_files/` backups, and populate `manifest["archived_files"]` & `manifest["archived_empty_files"]` **before** flushing `manifest.json`!
   - **Step 3.3 — Flush complete write-ahead `manifest.json` atomically (`_atomic_write_bytes`) with `state = "IN_PROGRESS"`:**
     - Record `tl_text_dir: str(tl_text_dir.resolve())`, `retire_mode`, `was_managed` on `updated_managed_files`, full `created_managed_files` / `updated_managed_files` / `removed_managed_files` metadata (including `category`, `unit_id`, `entry_count`, `min_status`, `prev_category`, `prev_unit_id`, etc.), and pre-planned `archived_files` / `archived_empty_files`.
   - **Step 3.4 — Execute filesystem mutations with `.mimi.tmp` cleanup on error:**
     - Write planned managed files (`tmp` -> `os.replace`, `unlink(missing_ok=True)` in `except`).
     - Unlink verified orphans + `_prune_empty_managed_dirs`.
     - Execute pre-planned unmanaged retirements via `execute_planned_retirement(...)` (rechecking pre-image hash immediately before each write/unlink!).
   - **Step 3.5 — Single atomic SQLite commit (`archive_runs` + `managed_files` + `archived_lines`), then atomic flip of `manifest["state"] = "COMMITTED"`:**
     - Combine managed run + retirement `lines_archived`/`empty_files_archived`/`archived_lines` into **one** SQLite transaction, then atomically write `manifest["state"] = "COMMITTED"`.
     - Result: A crash at **any** point (before/after any `os.replace`, `unlink`, retirement write, SQLite commit, or final manifest flip) leaves a durable, self-describing manifest recoverable by `recover_interrupted_apply()`.

#### [MODIFY] `src/mimi/xuat/archiver.py`
1. **New exception & pending-run dataclasses:**
   - `class InterruptedApplyError(RuntimeError)` (carries `pending_runs: list[dict[str, Any]]`).
   - `scan_pending_apply_manifests(*, archive_dir: Path, store: WorkspaceStore | None = None, tl_root: Path | None = None, tl_text_dir: Path | None = None) -> list[dict[str, Any]]`:
     - Scans `archive_dir/*/manifest.json` (sorted by `run_id` descending).
     - Detects:
       - `state == "IN_PROGRESS"` (Window A: crashed mid-mutation or before final manifest flip), AND
       - `state == "COMMITTED"` where `store is not None` and `run_id` is absent from `archive_runs` (Window B: crashed between manifest commit and SQLite commit).
     - Optionally filters to matching `tl_root`/`tl_text_dir` when called from `export --apply`, or returns all when called from `undo --list` / `undo --recover`.
2. **Extract `plan_duplicate_retirement(...)` and `execute_planned_retirement(...)`:**
   - `plan_duplicate_retirement` validates containment, strictly decodes UTF-8, checks exact candidate line match, writes `originals/` & `empty_files/` backups, computes exact `pre_sha256` & `post_sha256` & `new_bytes`, and returns a `PlannedRetirement` object (zero mutations to `tl_text_dir`).
   - `execute_planned_retirement` verifies current disk SHA-256 matches `pre_sha256` immediately before each atomic write/unlink (cleaning `.mimi.tmp` on failure).
   - Keep `archive_duplicates(...)` backward-compatible for standalone callers by delegating to `plan_duplicate_retirement` -> flush `IN_PROGRESS` manifest -> `execute_planned_retirement` -> SQLite transaction -> flush `COMMITTED` manifest!
3. **Add `recover_interrupted_apply(...) -> dict[str, Any]` (`P1 #6`):**
   - Completely glossary- and profile-independent.
   - Locates target pending run (latest pending run or explicit `run_id`).
   - Validates `tl_root` and `tl_text_dir` binding (when present in manifest), containment (no symlinks / path traversal), and SHA-256 integrity of **every** backup file in `prev_managed/`, `removed_managed/`, `originals/`, `empty_files/` BEFORE writing anything.
   - **Strict 2-hash verification per planned file (never guesses when neither matches!):**
     - `created_managed_files`: absent -> `noop`; `sha == post_sha256` -> `unlink`; else -> `external_drift` (refuse unless `force=True`).
     - `updated_managed_files`: `sha == prev_sha256` -> `noop`; `sha == post_sha256` -> `restore(prev_managed)`; else -> `external_drift` (refuse unless `force=True`).
     - `removed_managed_files`: `sha == prev_sha256` -> `noop`; absent -> `restore(removed_managed)`; else -> `external_drift` (refuse unless `force=True`).
     - `archived_files`: `sha == pre_sha256` -> `noop`; `sha == post_sha256` -> `restore(originals)`; else -> `external_drift` (refuse unless `force=True`).
     - `archived_empty_files`: `sha == pre_sha256` -> `noop`; absent -> `restore(empty_files)`; else -> `external_drift` (refuse unless `force=True`).
   - If `dry_run=True`: return the full per-file inspection plan without modifying disk, DB, or manifest.
   - If any `external_drift` and `not force`: raise `RuntimeError` listing drifted paths, modifying zero files and zero DB rows!
   - Otherwise:
     - Remove leftover `.<name>.mimi.tmp` files for planned targets.
     - Apply all rollback actions (`unlink` + `_prune_empty_managed_dirs`, `_atomic_write_bytes` from backups).
     - Reconcile SQLite inside `with store.transaction()`:
       - If `archive_runs` already has `run_id`: update `status='UNDONE'`, `undone_at=now`, mark `archived_lines.status='UNDONE'`, and restore `managed_files` pre-image (handling `was_managed=False` by deleting the row!).
       - If `archive_runs` does NOT have `run_id`: insert an `UNDONE` audit row in `archive_runs` (`status='UNDONE'`, `undone_at=now`) so `undo --list` retains a permanent recovery audit trail while leaving `managed_files` at its unmutated pre-image!
     - Atomically update `manifest["state"] = "ROLLED_BACK"` (with `recovered_at = now`).
4. **Harden existing `undo_run(...)`:**
   - Keep `manifest.get("state") != "COMMITTED"` refusal intact (preserving `test_undo_blocks_non_committed_manifest`).
   - Enforce exact `tl_text_dir` match when `manifest` contains `"tl_text_dir"` (fallback to `tl_root` containment for older manifests).
   - Switch line 598 post-modified unmanaged file append to strict `raw_existing.decode("utf-8-sig")` (raising `RuntimeError` on invalid UTF-8 instead of corrupting bytes with U+FFFD).
   - Respect `item.get("was_managed", True)` in `updated_managed_files` DB rollback (delete from `managed_files` when `was_managed is False`).

---

### Component D — Simulator & Staged-Delete Parity (`P1 #9`)

#### [MODIFY] `src/mimi/xuat/simulator.py`
1. **Extend `SimulatedState`:**
   - `overwritten_collapsed: dict[str, list[tuple[str, str, int, str]]] = field(default_factory=dict)` — records every earlier `(en_value, rel_path, line_no, decoded_key)` overwritten by a later-loaded file in Kevga XUAT's descending-path load order (zero memory overhead for non-colliding keys).
   - `skipped_scoped_entries: int = 0` — counts `#set`-scoped entries skipped during simulation.
   - `skipped_zip_files: list[str] = field(default_factory=list)` — records `.zip` files discovered under `tl_text_dir` that are not parsed by the pure-Python simulator.
2. **Track overwrites & unsupported coverage in `simulate_xuat_load()`:**
   - While walking `tl_text_dir`: if `fname.casefold().endswith(".zip")` (and not hidden), append `rel` to `skipped_zip_files`.
   - When `active_scopes` is non-empty on an `entry`/`regex` line: increment `state.skipped_scoped_entries`.
   - Before overwriting `state.collapsed_map[sha]`, append the previous tuple to `state.overwritten_collapsed.setdefault(sha, []).append(prev)`.
3. **Fix `diff_effective_maps()`:**
   - **Removed keys:** Iterate `before.collapsed_map`: for any `sha` absent in `after.collapsed_map`, increment `removed_keys` and record up to 25 `removed_key_samples` (`jp`, `before_en`, `before_file`).
   - **Winner moved from managed:** When `prev_rel.startswith(managed_prefix)` and `not after_rel.startswith(managed_prefix)`, increment `winner_moved_from_managed`.
   - **Real `still_shadowed_by_unmanaged`:** For every `sha, (after_val, after_rel, after_ln, jp_key)` in `after.collapsed_map`: if `not after_rel.startswith(managed_prefix)` and any prior writer in `after.overwritten_collapsed.get(sha, ())` had `w_rel.startswith(managed_prefix)`:
     - Increment `still_shadowed_by_unmanaged` (and `still_shadowed_conflicting` when `w_val != after_val`).
     - Record up to 25 `shadowed_samples` (`jp`, `managed_file`, `managed_en`, `winner_file`, `winner_en`).
   - **Unsupported coverage summary:** Return `"unsupported_coverage": {"scoped_entries_skipped": after.skipped_scoped_entries, "zip_files_unsimulated": list(after.skipped_zip_files), "coverage_complete": after.skipped_scoped_entries == 0 and not after.skipped_zip_files}` alongside all existing keys (100% backward-compatible additive keys).

---

### Component E — Unlocking the Final 7 `v3-safe-external-1` CLI Commands & Pipeline Orchestration

#### [MODIFY] `src/mimi/runner/pipeline.py`
- Update `run_full_pipeline(...)` and `run_finish_pipeline(...)` to accept optional `preloaded_v3_snapshot: GlossarySnapshot | None = None` and dispatch cleanly on `validate_glossary_profile(cfg.glossary_profile)`:
  - **`v2`:** Preserves exact existing behavior (`require_v2_workspace_snapshot` + `load_and_sync_glossary`).
  - **`v3-safe-external-1`:**
    - Loads `v3_snap = preloaded_v3_snapshot or load_glossary_v3(cfg.resolved_glossary_path)` (never calls `load_and_sync_glossary`, never writes `glossary_terms`).
    - `run_full_pipeline`: checks `require_workspace_snapshot_profile(store, expected_profile=GLOSSARY_PROFILE_V3, operation="run_full_pipeline", require_snapshot=False)` (blocks accidental reuse of a `v2` workspace!), then runs v3 `extract_derived_db(..., glossary=v3_snap, glossary_path=cfg.resolved_glossary_path)`, `index_priconnere_tl`, `seed_from_corpus(store, glossary=v3_snap)`, `split_workpacks(..., glossary=v3_snap)`, `build_translation_environment(..., glossary=v3_snap)`, `[agent-cli -> import_responses(..., glossary=v3_snap) -> repair loop -> export_translations(...) -> audit_priconnere_tl(..., glossary=v3_snap, store=store)]`.
    - `run_finish_pipeline`: checks `require_workspace_snapshot_profile(store, expected_profile=GLOSSARY_PROFILE_V3, operation="run_finish_pipeline", expected_glossary_sha256=v3_snap.sha256, require_snapshot=True)`, verifies `MANIFEST.json` + `latest_gen`, runs `import_responses(..., glossary=v3_snap)`, blocks on any error/partial/flagged/soft-flagged entry, runs `export_translations(...)`, and runs `audit_priconnere_tl(..., glossary=v3_snap, store=store)`.

#### [MODIFY] `src/mimi/cli.py`
1. **Replace RT-07 hold sets with clean full-dual-profile classification (evaluated strictly BEFORE `WorkspaceStore` construction):**
   - `validate-glossary`: read-only, no `WorkspaceStore`, dual-profile.
   - `extract` & `run`: dual-profile, may create/refresh workspace snapshot; if `workspace_db_path.is_file()` for `run`, enforce RO profile compatibility (`require_snapshot=False`, preventing cross-profile reuse without mutating a mismatched DB!).
   - `_DUAL_PROFILE_SNAPSHOT_COMMANDS = frozenset({"split", "env-init", "import", "validate", "approve", "audit", "index-tl", "seed", "sync-edits", "export", "effective-map", "finish"})`:
     - Under `v2`: keep `index-tl`, `seed`, `export`, `effective-map`, and `approve` **glossary-file-optional** (preserving 100% of v2 compatibility!); load `v2` glossary for `split`, `env-init`, `import`, `validate`, `sync-edits`, `audit`, `finish`; run RO `require_workspace_snapshot_profile_readonly(..., expected_profile=GLOSSARY_PROFILE_V2, require_snapshot=False)` if DB exists.
     - Under `v3-safe-external-1`: load `preloaded_v3_snapshot = load_glossary_v3(cfg.resolved_glossary_path)` before `WorkspaceStore`; enforce `cfg.workspace_db_path.is_file()` (except standalone `audit`) and `require_workspace_snapshot_profile_readonly(..., expected_profile=GLOSSARY_PROFILE_V3, expected_glossary_sha256=preloaded_v3_snapshot.sha256, require_snapshot=True)` -> **exit `4` with zero DB creation / zero byte mutation on absent, `v2`, or digest-mismatched workspace!**
   - `status`: profile-checked, glossary-file-independent.
   - `undo`: `_RECOVERY_COMMANDS` — **100% glossary- and profile-independent**.
2. **Make `effective-map --staged` DB-write-free under `v3` & fix staged/live `remove_rel_paths`:**
   - Under `effective-map --staged`:
     - Read `cfg.staging_dir / "stage_manifest.json"` (validate JSON if present; collect `remove_rel_paths = set(manifest["removed_managed_files"])`; warn if absent or `filtered=True`).
     - Under `v3`, execute `effective-map --staged` right after the pre-`WorkspaceStore` RO snapshot check (zero writable `WorkspaceStore` needed!).
   - Under live `effective-map` (without `--staged`):
     - Call `build_export_plans(...)` AND `compute_managed_orphans(...)`, passing `remove_rel_paths={str(m["rel_path"]) for m in orphans}` to `simulate_xuat_load(...)`!
3. **CLI argument updates:**
   - `sync-edits`: add `--ack-warnings` and `--ack-reason` (rejected with `WarningAckError` / `exit 5` under `v2`, mirroring `approve`).
   - `undo`: add `--recover` and `--dry-run` (for `undo --recover --dry-run`); in `undo --list`, include both `runs` and `pending_interrupted_runs`.
   - Map `InterruptedApplyError` to JSON `{"error": "INTERRUPTED_APPLY", "message": ..., "pending_runs": ...}` with exit code `5`.
   - Pass `preloaded_v3_snapshot` into `seed_from_corpus`, `sync_manual_edits`, `run_full_pipeline`, and `run_finish_pipeline` (never calling `load_and_sync_glossary` under `v3`).

#### [MODIFY] `src/mimi/workpack/env_builder.py` & `README.md`
- Update `v3` workspace instructions (`AGENTS.md`, `PARALLEL_WEB_AI_GUIDE.md`, `AUTONOMOUS_AGENT_PROMPT.txt`) to remove the stale RT-07 hold notice while continuing to forbid autonomous agents from running `approve --ack-warnings`, `sync-edits --ack-warnings`, or `export --apply` on behalf of the owner.
- Update `README.md` glossary profile section to document full 17-command `v3-safe-external-1` opt-in support (`v2` still default), shared-key naming safety, `undo --recover`, and staged-delete simulator parity.

---

## 5. Verification Plan

### Gate A — Smart Agent Core Coding Stop Gate (After Implementation)
1. Syntax compilation across all modified/added files:
   ```powershell
   $env:PYTHONDONTWRITEBYTECODE="1"
   py -3.12 -m py_compile src/mimi/extract/glossary_v3_candidates.py src/mimi/extract/glossary_sync.py src/mimi/extract/__init__.py src/mimi/workpack/__init__.py src/mimi/workpack/env_builder.py src/mimi/xuat/ownership.py src/mimi/xuat/seeder.py src/mimi/xuat/indexer.py src/mimi/xuat/exporter.py src/mimi/xuat/archiver.py src/mimi/xuat/simulator.py src/mimi/runner/pipeline.py src/mimi/cli.py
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
   - Exercise all 7 newly unlocked `v3` commands end-to-end against `<tmp>`: `index-tl`, `seed`, `export --dry-run`, `export --stage`, `effective-map --staged`, `export --apply`, `sync-edits`, `undo --list`, `undo --latest`, `run --backend prepare`, and `finish`.
   - Verify MasterDB SHA-256 unchanged + zero `-wal`/`-shm`/`-journal` sidecars; verify `D:\Leave-it-to-Mimi\reports\` untouched and `Leave-it-to-Mimi.zip` untracked/untouched.
2. **Lean Synthetic Test Suites (reusing `tests/conftest.py` `v3_glossary_factory`):**
   - Update `tests/test_glossary_profile_and_readonly.py`: split the former 7-command hold test into pre-`WorkspaceStore` read-only guard tests for all 7 newly unlocked commands (absent workspace -> exit 4 & zero DB creation for the 6 snapshot-requiring commands; `v2` workspace -> exit 4 & byte-identical DB for all 7 incl. `run`; glossary-digest mismatch -> exit 4 & byte-identical DB for the 6 snapshot-requiring commands).
   - Add `tests/test_rt07_shared_keys_recovery_and_simulator.py` covering:
     1. **`P1 #10` Shared-key visibility & v3 naming safety:**
        - Divergent non-name sibling vs untranslated reserved deterministic name (`reserved_from_llm_workpack=True`) -> `ExportConflictError` (`v3_reserved_name_conflict`).
        - Agreeing non-name sibling + reserved deterministic name -> emits once cleanly.
        - Untranslated reserved name alone -> NOT auto-emitted.
        - Unresolved `requires_manual_review=True` name colliding with eligible sibling -> blocked (and passes once review name is `APPROVED` with matching EN).
        - Stale `last_snapshot_id` -> `GlossaryV3Error("snapshot_mismatch")`; `SOURCE_DRIFT` -> `ExportValidationError("SOURCE_DRIFT")`.
        - `v3` `seed_from_corpus`: skips corpus values contradicting reserved `candidate_en`, skips manual-review name keys, skips Gate 5 `enforce="error"` avoid hits, seeds safe matching keys cleanly.
        - `v3` `sync_manual_edits`: blocks reserved-name divergence, blocks unknown added keys (without advancing `file_sha256`!), blocks duplicate conflicting keys, enforces Gate 5 `AvoidRule` (`enforce="error"` hard-blocked, `enforce="warning"` blocked without `--ack-warnings` and accepted with `WarningAck` + stale cleanup with `--ack-warnings`).
     2. **`P1 #6` Fault-injected crash recovery (before/after EVERY mutation boundary):**
        - Injected failure on 2nd managed `os.replace` -> `IN_PROGRESS` manifest, subsequent `--apply` blocked by `InterruptedApplyError`, `undo --list` shows `pending_interrupted_runs`, ordinary `undo_run` still rejects non-committed manifest, `undo --recover --dry-run` previews exact actions, `undo --recover` restores byte-identical disk & DB and flips manifest to `ROLLED_BACK`.
        - Injected failure during orphan `unlink`, during unmanaged retirement write/unlink, and during SQLite `commit` (Window B) -> all deterministically recoverable via `undo --recover`.
        - External post-crash drift (file modified to unknown bytes after crash) -> `undo --recover` refuses without `--force` (never guesses!), leaving drifted file untouched.
        - Glossary-independence: `undo --recover` succeeds even when `glossary.json` is deleted/corrupted and `--glossary-profile` is invalid/absent.
        - Strict UTF-8 on post-modified unmanaged file undo + `--force` untracked-file DB rollback.
     3. **`P1 #9` Staged-delete & simulator parity:**
        - Reproduces `observations.py` scenario: `--dry-run`, `--stage`, live `effective-map`, `effective-map --staged`, and `--apply` all report identical `orphans_pruned == 1`, `0` `.txt` files left in `staging_dir/0_MasterDB/` when `files_planned == 0`, matching `effective_keys_after` (`6 -> 5 -> 5`), `removed_keys == 1`, `still_shadowed_by_unmanaged == 1` when `0_First.txt` shadows `0_MasterDB/Test.txt`, and `unsupported_coverage` flagging `#set`-scoped lines and `.zip` files.
     4. **Full 7-command `v3` CLI & `pipeline.py` smoke:**
        - `run --backend prepare` -> `index-tl` -> `seed` -> `sync-edits` -> `export --dry-run/--stage/--apply` -> `effective-map --staged` (DB-write-free, byte-identical `mimi.db`) -> `finish` (zero `glossary_terms` writes under `v3`).
3. **Final Lint & Full Suite:**
   ```powershell
   Remove-Item Env:RUFF_NO_CACHE -ErrorAction SilentlyContinue
   $env:PYTHONDONTWRITEBYTECODE="1"
   $env:PYTEST_ADDOPTS="-p no:cacheprovider"
   ruff check --no-cache src tests
   py -3.12 -m pytest -q -ra --tb=short
   ```
