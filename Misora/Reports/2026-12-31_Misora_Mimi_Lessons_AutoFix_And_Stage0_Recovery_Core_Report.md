# Misora — Mimi Rev 3 Zero-Token Auto-Fix & Stage-0 Recovery Core Implementation Report

- **Date:** 2026-12-31
- **Plan:** [2026-12-31_Misora_Mimi_Lessons_AutoFix_And_Stage0_Recovery_Plan.md](../Plans/2026-12-31_Misora_Mimi_Lessons_AutoFix_And_Stage0_Recovery_Plan.md)
- **Workspace:** `D:\Misora-Editor` (baseline `main @ aee1a96e`, `v1.6.7`, changes left **uncommitted** per handoff rules)

## Changes
- `core/glossary_v4/masking.py`:
  - Kept `_PROTECTED_SPAN_RE_V1` and `PROTECTED_SPAN_RE` untouched for replay parity; added `_STRUCTURAL_PROTECTED_RE_V1` and `STRUCTURAL_PROTECTED_RE` (protecting `%3D` inside markup tags while removing standalone `|%3D`).
  - Added `advisories` and `auto_fixes` fields (default empty) to `IntegrityReport`.
  - Added `GlossaryPlaceholderEngine._auto_fix_avoid_restored()` called inside `verify_and_restore()` right before the avoid audit loop: replaces unambiguous context-proven `error`/`warning` avoid spans outside `STRUCTURAL_PROTECTED_RE` (skipping multi-option `" / "` entries), with automatic rollback to `pre_autofix` if post-fix checks (length, `=`, `LEAK_RE`, structural spans, `forbidden_rhs`) fail.
  - Populated `advisories` for pure cautions (`Self-reference drop`, `enforce == "advisory"`).
- `core/glossary_v4/worker.py`:
  - Added `_ADAPTER_STRUCTURAL_RE` and switched `_protected_spans_match()` in `Assignment.finish()` to use it.
  - Returned optional `advisories` (including `Review ambiguous reference: ...`) and `auto_fixes` alongside backward-compatible `flags` in `Assignment.finish()`.
  - Aligned `Assignment.fix_name()` with Mimi `05457398`: skips `enforce == "advisory"` and permits canonical `avatar_name` (`enforce == "error"`, non-competing) auto-replacement across `aliases_jp` and punctuation variants.
- `core/story_worker.py` *(stdlib-only, zero `core.*` imports preserved)*:
  - Removed standalone `|%3D` from `TOKEN`.
  - Added `_LATIN_MIDDOT_RE` (`M・A・O` → `M·A·O`) to `auto_fix()`.
  - Added `_auto_fix_brackets()` (safe 1-to-1 `[...]` → `【...】` recovery outside markup tags) and `_auto_fix_avoid()` (unambiguous `enforce == "error"` avoid replacement outside `TOKEN` spans with `_validate_value` rollback), wired into `_preview()` and `_audit_line_detailed()`.
  - Added `audit_with_meta()` returning `(restored, flags, advisories, auto_fixes)` while keeping `audit()` returning `(restored, flags)`.
  - Slimmed `BATCH_RULE` to remove redundant mechanical wording.
- `core/story_dispatch.py`:
  - Slimmed `PROMPT` while keeping `PERSONA`, `third_person_name`, `【...】`, and `[[G_...]]` rules intact.
  - Extended `isolation.json` (`_read_isolation_ledger`, `record_isolation`, `resolve_isolation`) with optional backward-compatible `isolated_candidates: dict[str, str]` (capped at 4,000 chars per slot) and captured checkpoint candidates in `_import_reply()`.
  - Added `_collect_stage0_candidates()` and `recover_isolations_stage0()` (re-validating stored attempts through current `lib.review()`, installing clean recoveries with receipts at 0 LLM tokens, and promoting partial progress into `preserved_lines`).
  - Wired `recover_isolations_stage0()` into both `retry_isolated()` (before LLM dispatch) and `collect()` (auto-convergence).
- `core/story_workflow.py`:
  - Fixed Ghost-Hold Bug 1 in `scan()` (`finished and held` now sets `status = "held"` instead of staying `"queued"`).
  - Fixed Ghost-Hold Bug 2 in `_apply_prepared()` (finished worker `@hold` episodes are now quarantined into `isolation.json` via `_quarantine()` so Option 6 can retry them).
  - Updated `review()` to use `worker.audit_with_meta()` and persist optional `advisories` and `auto_fixes` into `<sid>.review.json`.
  - Updated `_quarantine()` to persist `isolated_candidates` from replies/checkpoints/prior cases, and wired Stage-0 auto-convergence into single-batch `apply()`.
- `core/story_config.py`:
  - Added `is_path_within(child, parent)` (cross-drive / `OSError` safe).
- `core/story_launcher.py`:
  - Surfacing separate `Held` and `Receipt alerts` counts in banner summary when non-zero.
  - Added explicit `Unapplied drift:` banner line when `totals["ready"] > 0` or `inbox_zips > 0`.
  - Added explicit non-blocking warning in banner `all_warnings` and in `handoff()` (`agent`/`hybrid`) when `work_dir` resolves outside `_REPO_ROOT`.

## Verification (Single Quick Check)
- Executed `py -3.12 -B -W error::SyntaxWarning` syntax compile (`py_compile`), consistent EOL check, AST zero-`core.*` import check on `core/story_worker.py`, and module import smoke across all 7 modified files → **PASS**.
- **Unverified:** Unit test suites (`--tier 1` / `--tier 2`), new unit tests, symbol index regeneration (`--check`), and live `story.bat` manual verification were intentionally skipped per hard-stop rules.

## Test Focus
- `GlossaryPlaceholderEngine._auto_fix_avoid_restored()` on `error`/`warning` avoid hits, `" / "` multi-option skip, protected markup preservation, `auto_fixes` logging, and rollback when an auto-fix introduces a hard error.
- `STRUCTURAL_PROTECTED_RE` & `story_worker.TOKEN` permitting standalone `%3D`/`=` in prose while blocking mutated `%3D` inside `<color%3D...>`, `[size%3D...]`, `[url%3D...]`, `[color%3D...]`; `ADAPTER_V1` & `ADAPTER` replay invariance (`Assignment.from_state`).
- `story_worker.auto_fix()` Latin middot normalization (`M・A・O` → `M·A·O`) without touching katakana middots or tags; `_auto_fix_brackets()` `[Guild]` → `【Guild】` without touching NGUI/color/ruby/mask tags; `_auto_fix_avoid()` on worker `step`.
- `Assignment.fix_name()` skipping `enforce == "advisory"` and allowing alias/punctuation `avatar_name` fixes (`Nephi=Nela` → `Nephi Nela`).
- `isolation.json` backward compatibility (legacy cases without `isolated_candidates`), `recover_isolations_stage0()` full 0-token install + receipt + run completion + partial progress update, `retry_isolated()` 0-dispatch when Stage-0 clears all cases, and `collect()`/`apply()` auto-convergence.
- Ghost-hold regression: finished worker `.ckpt` with `held` slots and 0 `isolated` slots reports `status = "held"` in `scan` and quarantines into `isolation.json` on `apply`.
- `is_path_within()` cross-drive/same-drive behavior, launcher `Held`/`Receipt alerts`/`Unapplied drift` output, and out-of-workspace `work_dir` warning in banner & `handoff()`.

## Remaining Chores
- Author focused headless unit tests in `tests/test_glossary_v4_core.py`, `tests/test_story_cli_resilience_and_ui.py`, and `tests/test_story_workflow_headless_contract.py`.
- Run `py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 1` and `--tier 2`.
- After commit, regenerate and verify `docs/architecture/MISORA_SYMBOL_INDEX.md` (`tools/generate_symbol_index.py` + `--check`).
- Manual check of `story.bat` banner/handoff warnings with external `work_dir`.
