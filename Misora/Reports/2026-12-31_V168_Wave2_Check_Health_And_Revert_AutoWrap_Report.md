# Misora `v1.6.8` Marathon Wave 2 — Check Health Repair & Revert Auto Word Wrap Execution Report

- **Date:** 2026-12-31
- **Plan Reference:** `ImaterialC/A` `Misora/Plans/2026-12-31_Check_Health_And_Revert_AutoWrap_Upgrade_Plan.md` (`82272adb8e991b8c3486edd2804312963f2568b3`)
- **Branch:** `fix/v168-stage0-autofix-hardening` (uncommitted Wave 1 `D1`/`D2`/`D4` + Wave 2 layered cleanly; `__version__ = "1.6.8"` preserved)
- **Status:** Core implementation complete; static compile/AST/Rule 22 checks passed; unit/integration test suites deferred to unified Chores verification pass.

---

## Changes

### Track 1 — Deterministic Unwrap & Fail-Closed PA-04 Merge
- **`core/word_wrap.py`**: Added `UnwrapResult`, `ILLEGAL_BREAK_RE`, `strip_carryover_tag_seam()` (exact inverse of `split_wrapped_lines_into_boxes()` with active-stack open/close verification so distinct adjacent colors are never fused — `C1`), `_join_unwrap_lines()` (prevents double spaces across tag boundaries and preserves space after `…` before Latin/placeholder tokens while keeping 0 space at CJK boundaries — `C2`), and `unwrap_text()` (single-line `" "` preserved untouched; blank-line paragraph preservation or full flattening; optional illegal `<br>`/`/n` cleanup).
- **`core/__init__.py`**: Exported `UnwrapResult`, `strip_carryover_tag_seam`, and `unwrap_text`.
- **`core/continuation_box.py`**: Added `merge_artificial_continuation_boxes()` (fail-closed on `is_artificial_box()`, root-ancestor chain targeting, reverse-order merge with per-box rollback snapshot, carry-over seam peeling, empty-continuation stray-space avoidance, and pruning deleted intermediate UIDs from `touched_parent_uids`).

### Track 2 — Post-Compile Check Health (`CH-01` / `C6`)
- **`core/story_qc.py`**: Updated `check_compiled_bundle_health()` with optional `artificial_rec_indices` and `synth_breaker_indices` kwargs, pre-to-post record index remapping (`orig_to_post`), direct validation of reopened PA-04 continuation records (`empty_continuation_box`, `compiled_japanese_remains`, `compiled_markup_hazard`, `compiled_illegal_break`), and exact `was_split` detection across inserted ranges.
- **`core/story_apply.py`**: Captured `(art_descs, synth_brks)` before `save_bundle_story()` in `rebuild()` and forwarded `artificial_rec_indices` and `synth_breaker_indices` to `story_qc.check_compiled_bundle_health()`; added explicit `wrap_enabled` derivation/forwarding in `install()`.
- **`core/story_parallel.py`**: Forwarded `wrap_enabled=bool(wrap_enabled)` from `rebuild_episode_worker()` to `story_apply.rebuild()`.

### Track 3 — Installed Bundle Health & Revert Auto-Wrap (`CH-02` / `CH-03` / `C3` / `C4a` / `C4b`)
- **`core/bundle_integrity.py`**:
  - Extended `Health` with trailing backward-compatible counters (`wrapped_slots`, `overflow_boxes`, `continuation_boxes`, `illegal_break_slots`, `stripped_break_slots`, `empty_continuations`) plus `has_health_issues` and `can_revert_wrap` properties.
  - Added `_adv_health_metrics()` in `check_integrity()` preserving strict status precedence (`DUPLICATE_CONFLICT` > `CORRUPT` > `MISNAMED` > `REPAIRABLE` > `HEALTH_ISSUE` > `OK`), grouping multi-segment boxes by `s.box` for `>3L` overflow (`C4a`), and counting PA-04 continuation boxes strictly on `dialogue`/`narration` slots (avoiding double-counting `print` label slots).
  - Added `revert_autowrap()` with lock/guard verification, fail-closed SHA-256 PA-04 restore/merge before `_adv(doc)` slot remap (`C4b`), CDN-aware unwrap + `_clean_illegal_breaks_only()`, zero-write no-op guard, staged verification + temp/live registry sync for surviving PA-04 boxes (`C3`, retaining prior SHA for `.bak` rollback), `_owned_receipt`/`_retire`, `Ledger.invalidate`, and atomic publish.

### Track 4 — CLI & GUI Repair Surfaces (`CH-04` / `C5a`–`C5d`)
- **`core/story_workflow.py`**: Added `--revert-wrap`, `--keep-boxes`, `--flatten-all`, and `--repair-all` flags + validation while preserving exact existing error strings (`--fix-names requires check-integrity`, `--deep and --clear-cache require inspect-translations`); forwarded `wrap_enabled` to `story_apply.install()`.
- **`core/story_launcher.py`**: Upgraded `_report_installed()`, `_installed_action()` (single-bundle Revert Auto Word Wrap + keep-PA-04 variant), and `installed_tools()` (`getattr` flag reads, `--revert-wrap` / `--repair-all` phased batch execution with dry-run + `--yes` gate and fresh progress bars on rescan, plus interactive Option 7 `[BATCH]` quick-actions).
- **`ui/kernels/bundle_tools_kernel.py`**: Added `reserve_many()` (upfront dirty/editing check across all targeted open tabs before closing any) and `finish_many()`.
- **`ui/dialogs/bundle_audit_common.py`** & **`ui/dialogs/bundle_integrity_dialog.py`**: Enabled `multi_select = True` (`extended`) on `BundleIntegrityDialog`, added `revert_wrap` (single + multi-select) and `revert_wrap_all` (cancellable determinate-progress batch reporting partial completion truthfully), health metric breakdown in `details()`/`counts()`, and full reference cleanup on `close()`.
- **`ui/kernels/word_wrap_kernel.py`**, **`ui/dialogs/common.py`**, **`misora.py`**: Added `revert_auto_word_wrap()` (explicit `deepcopy(doc.records)` / `removed_records` snapshot per `C5d`, UID-based lock check immune to post-merge index shifts, `AUD-09` rollback, single-step `DocumentRecordsDelta` on merge or `BoxEditDelta` batch otherwise, `unregister_jp_keys` cleanup, `DualView` refresh), `AutoWordWrapDialog` Wrap/Revert mode toggle (`default="wrap"`), and 3-line façade + exports in `misora.py`.

---

## Checks Actually Run
Command environment: Windows, `PYTHONDONTWRITEBYTECODE=1`, `py -3.12 -B -W error::SyntaxWarning`:
- In-memory UTF-8-SIG `compile()` across all 20 modified `.py` files (Wave 1 + Wave 2): **`COMPILE_OK: 20 files`**
- AST zero-runtime-`import misora` check across all 5 touched `ui/**` files: **`UI_ZERO_IMPORT_MISORA_OK: 5 files`**
- AST zero-`core.*` check on `core/story_worker.py`: **`WORKER_AST_ZERO_CORE_OK`**
- Fresh-process Rule 22 import check (`core`, `word_wrap`, `continuation_box`, `story_qc`, `story_apply`, `story_parallel`, `bundle_integrity`, `story_launcher`, `story_workflow`): **`RULE22_FRESH_PROCESS_OK: zero tkinter/UnityPy loaded`**
- New `.pyc` check: **`RECENT_PYC_LAST_60M: 0`**
- Untouched invariants verified: `ui/mixins/chrome.py`, `assets/icons/**`, `core/story_worker.py` (Wave 1 diff only), `__version__ = "1.6.8"`, branch `fix/v168-stage0-autofix-hardening`.

---

## Edge-Case Notes & Live-Codebase Catches
1. **`_adv(doc)` emits 2 slots per spoken `print` continuation box (`label` + `dialogue`):** `_adv_health_metrics()` filters strictly to `role in ("dialogue", "narration")` so `continuation_boxes` and `empty_continuations` count boxes 1-to-1 instead of double-counting spoken continuations or inspecting speaker labels.
2. **Post-merge lock index shift in `revert_auto_word_wrap()`:** `is_box_locked(box_idx)` falls back to `_locked_boxes` index lookup; because merging PA-04 boxes shifts later box indices before `_resync_box_indices_from_uids()`, `revert_auto_word_wrap()` checks against `locked_uids_snapshot` when `merged_boxes > 0`.
3. **Closed ProgressBar reuse on CLI batch rescans:** `installed_tools()` now constructs a fresh `Audit` + `ProgressBar` for each rescan between `--repair-all` / `--revert-wrap` phases instead of reusing the already-closed initial scan bar.
4. **Single-line DEF-01 blank `" "` preservation:** `unwrap_text()` short-circuits `original_lines == 1` so DEF-01 single-space blank slots are not falsely marked changed.

---

## Test Focus & Remaining Chores (Unverified)
- **Unverified:** No unit/integration test suites (`tests.run_tier`), symbol index regeneration, or GUI runtime smoke tests were executed per Wave 2 stop-after-coding contract.
- **Test Focus:**
  1. `core/word_wrap.py`: `strip_carryover_tag_seam()` nested tags (`[FF0000][b]..[/b][-]` + `[FF0000][b]..`) vs distinct adjacent colors (`[FF0000]..[-]` + `[00FF00]..`), ruby/placeholder boundaries, `_join_unwrap_lines()` tag-adjacent spaces & `…` before Latin/placeholder vs CJK/kinsoku, `unwrap_text()` single-line `" "` no-op, blank-paragraph preservation, and `<br>`/`/n` cleanup.
  2. `core/continuation_box.py`: `merge_artificial_continuation_boxes()` fail-closed on untagged original boxes, multi-box PA-04 chains (root targeting + surviving-only `touched_parent_uids`), locked parent/continuation skip, and empty continuation merge without stray space.
  3. `core/story_qc.py` + `story_apply.py` + `story_parallel.py`: post-compile Check Health with PA-04 insertions before/after shifted slots, reopened continuation error detection, and accurate `was_split`.
  4. `core/bundle_integrity.py`: `HEALTH_ISSUE` vs `OK` precedence, multi-segment `>3L` box grouping, online/offline `revert_autowrap()`, `--keep-boxes` (`C3`) new-SHA registry sync + `.bak` rollback preserving prior SHA, no-op zero-write behavior.
  5. CLI (`story_workflow.py` / `story_launcher.py`): preserved error messages (`C5a`), `--revert-wrap` / `--repair-all` dry-run vs `--yes`, `--keep-boxes` / `--flatten-all` modifiers, interactive Option 7 batch & single actions.
  6. GUI (`BundleIntegrityDialog`, `bundle_tools_kernel`, `word_wrap_kernel`, `AutoWordWrapDialog`): `reserve_many()` upfront dirty rejection, multi-select & batch cancel reporting, `AutoWordWrapDialog` wrap default + revert dispatch, single-step Undo/Redo (`DocumentRecordsDelta` on merge, `BoxEditDelta` batch on unwrap-only), `BundleIntegrityDialog.close()` zero leaked timers/refs.
- **Remaining Chores:** Execute unified marathon test suite (`--tier 1`, `--tier 2`, new Wave 1–3 tests), regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` + `--check`, and complete final marathon review/commit/PR after Wave 3.

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: core/word_wrap.py, core/__init__.py, core/continuation_box.py, core/story_qc.py, core/story_apply.py, core/story_parallel.py, core/bundle_integrity.py, core/story_workflow.py, core/story_launcher.py, ui/kernels/bundle_tools_kernel.py, ui/dialogs/bundle_audit_common.py, ui/dialogs/bundle_integrity_dialog.py, ui/kernels/word_wrap_kernel.py, ui/dialogs/common.py, misora.py
- Test Focus: C1-C6 contracts (active-stack seam peel, tag-adjacent/ellipsis unwrap, fail-closed PA-04 merge, shifted-index post-compile QC, HEALTH_ISSUE multi-seg overflow & spoken PA-04 counting, --keep-boxes C3 registry sync & rollback, CLI dry-run/--yes & preserved flag errors, GUI multi-select/cancel/reserve_many, active-doc revert Undo/Redo & post-merge lock UID safety)
- Remaining Chores: Wave 1-3 unit/integration tests (--tier 1 / --tier 2), symbol index refresh + --check, manual GUI smoke QA
```
