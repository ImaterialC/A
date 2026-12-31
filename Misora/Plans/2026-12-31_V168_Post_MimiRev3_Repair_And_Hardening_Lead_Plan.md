# Misora `v1.6.8` — Post-Mimi-Rev-3 Repair, Stage-0 Recovery & Auto-Fix Hardening (Lead Initial Implementation Plan — Rev 2)

- **Date:** 2026-12-31
- **Status:** **LEAD INITIAL PLAN (FOR SMART AGENT `/plan` AUDIT & SHARPENING — NOT YET FINALIZED FOR CODING)**
- **Target Repository:** `ImaterialC/Misora-Editor`
- **Verified Baseline:** `main @ a7cd7923d17cc1b3aa968e98417b483e6961867f` (code HEAD `1a027f45b3404f0bb03702505c10b99b9610e28f`, `__version__ = "1.6.7"`)
- **Prior Artifacts:**
  - Mimi Rev 3 Plan: [2026-12-31_Misora_Mimi_Lessons_AutoFix_And_Stage0_Recovery_Plan.md](2026-12-31_Misora_Mimi_Lessons_AutoFix_And_Stage0_Recovery_Plan.md) (`ab1f8b2e`)
  - Mimi Rev 3 Core Report: [2026-12-31_Misora_Mimi_Lessons_AutoFix_And_Stage0_Recovery_Core_Report.md](../Reports/2026-12-31_Misora_Mimi_Lessons_AutoFix_And_Stage0_Recovery_Core_Report.md) (`a5e64e71`)
- **Target Output for Smart Agent `/plan`:** `Misora/Plans/2026-12-31_V168_Post_MimiRev3_Repair_And_Hardening_Final_Plan.md`
- **Target Version (`DEC-31`):** `1.6.7` → `1.6.8`

---

## 1. Deep Source Audit Findings (`main @ a7cd7923`)

Direct inspection of `b0ba0e74`, `1a027f45`, `a660f331`, and live symbol matches on `main@a7cd7923` uncovered **four concrete production/contract defects** plus **one major verification & governance gap**:

| ID | Severity | Verified File & Symbol | Concrete Problem Observed in Live Source |
|---|---|---|---|
| **D1** | **P1 (Real Bug)** | `core/story_dispatch.py:690–697` (`recover_isolations_stage0`), `:1464` (`collect`), `core/story_workflow.py:1145` (`apply`), `:459–469` (`scan`) | `recover_isolations_stage0()` checks `or sid in lib.busy` and skips the episode. Because `lib.scan()` puts every active-run episode (`"queued"`, `"received"`, `"Isolated"`, `"held"`, `"invalid result"`) into `lib.busy`, and `_apply_prepared()` never clears `lib.busy`, **Stage-0 recovery silently skips 100% of active-run isolations** during both immediate `collect()`/`apply()` auto-convergence AND Option 6 (`retry_isolated()`) whenever the originating run is still active (e.g., multi-batch Hybrid/Web runs). Furthermore, after a successful Stage-0 install, `lib.busy` is never cleared for `sid`. |
| **D2** | **P1 (Real Bug / UX Trap)** | `core/story_launcher.py` (`_collect_all` & Option 6 retry menu) & `core/story_dispatch.py` (`retry_isolated`, `_collect_dry_run`) | **(a)** `_collect_all()` returns early on `if not active_pairs: print("No active runs."); return 0`, completely skipping Stage-0 auto-convergence whenever no run is `active=True` even if open `lib.isolations` exist on disk.<br>**(b)** Launcher Option 6 prompts for mode/batch options and runs `_preflight_github_if_needed()` *before* Stage-0 checks whether 0-token recovery clears all open cases; also verify `retry_isolated()` returns cleanly (0 LLM dispatch, no false `"retry failed"` exception) when Stage-0 resolves 100% of selected cases.<br>**(c)** Confirmed `collect(dry_run=True)` already exits early via `_collect_dry_run()` (zero writes), so no mutation leak exists there — evaluate whether `_collect_dry_run()` should also report Stage-0-recoverable counts read-only. |
| **D3** | **P1/P2 (Contract Mismatch)** | `core/glossary_v4/masking.py:68` (`STRUCTURAL_PROTECTED_RE`), `core/glossary_v4/worker.py:290` (`Assignment.finish`), `core/story_worker.py:20` (`TOKEN`), `core/story_worker.py:protect_equals()` | Commit `1a027f45` removed standalone `\|%3D` from `STRUCTURAL_PROTECTED_RE` and `story_worker.TOKEN` to stop false rejections when JP `＝` becomes ASCII `=`/`%3D` in prose. **However**, `Assignment.finish()` (`core/glossary_v4/worker.py:290`) still unconditionally holds any `=` in `report.restored_en` (`if any(c in report.restored_en for c in "=\r\n"): return {"hold": "invalid restored value"}`), while `protect_equals()` only escapes `=` inside `ATTR_TAG` (`<color=...>`, `[size=...]`, `[color=...]`, `[url=...]`). Need to verify end-to-end whether bare prose `=` is intentionally forbidden in Misora story bundles (vs XUAT `%3D`) or whether `Assignment.finish()` / `protect_equals()` / `story_worker` have a genuine half-implemented mismatch. |
| **D4** | **P2 (Logic / Audit Hygiene)** | `core/story_worker.py:448–464` (`_audit_line_detailed`, `audit_partial`), `core/glossary_v4/masking.py:723–740` (`verify_and_restore`), `core/glossary_v4/worker.py:331–337` (`Assignment.fix_name`) | **(a)** `_audit_line_detailed()` calls `_validate_value(line, value)` on raw `value` *before* `auto_fix(value)` / `_auto_fix_brackets()`, calls `auto_fix(value)` twice, records raw `value` as `before` in `bracket_restore` (mixing `auto_fix` edits into the bracket diff), and omits `latin_middot` from `auto_fixes`. Also verify `audit_partial()` stores/validates consistent values.<br>**(b)** In `verify_and_restore()`, the rollback check for `_auto_fix_avoid_restored()` checks `len`, new `=`, `LEAK_RE`, `STRUCTURAL_PROTECTED_RE`, and `forbidden_rhs`, but does **not** check if an auto-fix inadvertently triggered a new `enforce == "error"` avoid hit on another active `audit_id`.<br>**(c)** In `Assignment.fix_name()`, verify multi-option `" / "` / empty `row["en"]` guard and confirm all callers pass standalone nameplate fields only. |
| **D5** | **P1 (Verification & Governance Debt)** | `tests/test_glossary_v4_core.py`, `tests/test_story_cli_resilience_and_ui.py`, `tests/test_story_workflow_headless_contract.py`, `__init__.py`, `PROJECT_STATE.md`, `CHANGELOG.md`, `docs/project/MILESTONES.md`, `docs/architecture/MISORA_SYMBOL_INDEX.md` | Commit `1a027f45` (+533 LOC across 7 core files) and `b0ba0e74` (+97 LOC) landed with zero new unit tests and no full `--tier 1` / `--tier 2` or real `story.bat` verification report. Per `DEC-31`, `__version__` remained stuck at `"1.6.7"`, and `PROJECT_STATE.md` still carries an outdated `"uncommitted on v1.6.4"` Tiered Test Pruning note. |

---

## 2. Proposed Architecture & Decision Matrix (To Be Critiqued & Locked by Smart Agent in `/plan`)

| Decision | Lead Proposal | Open Questions for Smart Agent `/plan` |
|---|---|---|
| **M1 — Stage-0 Eligibility & `lib.busy` Ownership** | Replace blanket `sid in lib.busy` with an explicit active-run ownership check: block Stage-0 ONLY when `sid` has a receipt alert (`_RECEIPT_ALERTS`), is installed/empty/unavailable, or is actively claimed by a **different** active run (`other_run != orig_run` where `sid` is still in-flight/uninstalled). Allow recovery when `sid` is only busy under `orig_run` (or stale status from the just-completed `_apply_prepared()`). After Stage-0 installs `sid`, clear `lib.busy.pop(sid, None)` if no other active run claims it. | Inspect `lib.scan()`, `_apply_prepared()`, `retry_isolated()`, and `self.busy` callers in `story_workflow.py` / `story_dispatch.py` / `story_launcher.py`. Are there any subtle cases (e.g., retry run supersedes `orig_run`, or `orig_run` itself was canceled/deleted, or `source_sha` drift) where ownership needs tighter gating? |
| **M2 — Option 2 (`_collect_all`) & Option 6 (`retry_isolated`) Zero-Token Flow** | **(a)** In `_collect_all()`, even when `active_pairs` is empty, run `recover_isolations_stage0(lib)` on any library with open `lib.isolations` (taking the workflow lock safely) so Option 2 truly auto-converges stranded isolations.<br>**(b)** In launcher Option 6, run a Stage-0 pre-pass (under lock) *before* asking for mode/batch options and running GitHub preflight; if all isolations resolve at 0 tokens, exit cleanly with a summary.<br>**(c)** Ensure `story_dispatch.retry_isolated()` returns cleanly when Stage-0 resolves all selected cases (`chosen == {}`). | Check exact locking discipline (`with lock(lib.state):`) in `story_launcher.py` vs `story_workflow.py` (avoid nested lock deadlock on Windows!) and check CLI `story.bat retry-isolated` exit codes when 0 episodes remain after Stage-0. |
| **M3 — `%3D` vs Literal `=` End-to-End Contract** | Inspect every consumer of `protect_equals` / `expose_equals` / `Assignment.finish` / `story_apply` / `PROMPT` and lock ONE consistent rule: either (A) bare prose `=` is valid in story bundles (so escape/permit it cleanly end-to-end without breaking XUAT/CSIF), or (B) bare prose `=` remains forbidden while `%3D` outside markup is permitted without false `"protected spans changed"` / `"tags/variables"` holds. | Which option (A or B) matches actual `core/story_apply.py`, `core/glossary_v4/worker.py`, `core/story_worker.py`, and real PriConne story text (`＝` in titles/dialogue)? Cite exact lines and callers. |
| **M4 — Worker Auto-Fix Ordering, Rollback & `fix_name()`** | **(a)** Normalize `_audit_line_detailed()` so `auto_fix()` runs once, `bracket_restore` logs exact `post_autofix -> post_bracket`, `latin_middot` is logged when applied, and `_validate_value()` never rejects a line that deterministic auto-fix safely repairs (while keeping hard safety guards like `wire echo`, `<br>`/`/n`, blank/length, ruby intact).<br>**(b)** Extend `_auto_fix_avoid_restored()` rollback check so any newly introduced `enforce == "error"` avoid violation triggers rollback to `pre_autofix`.<br>**(c)** Guard `Assignment.fix_name()` against empty or multi-option (`" / "`) `row["en"]`. | Check whether `audit_partial()` and `_preview()` share the same auto-fix path cleanly, and whether `_validate_value()` ordering has any subtle interaction with `WIRE_ECHO_LEAK` or `protect_equals()`. |
| **M5 — Verification, Lean Regression Coverage & `v1.6.8` Delivery** | Split execution strictly: **Smart Agent** implements Phase 1 (core fixes + `__init__.__version__ = "1.6.8"`) and stops after compile + AST + Rule 22 check. **Chores Agent** executes Phase 2: real-program `story.bat` read-only smoke + disposable Stage-0 end-to-end smoke, lean regression tests in the 3 existing Tier 2 suites (`test_glossary_v4_core.py`, `test_story_cli_resilience_and_ui.py`, `test_story_workflow_headless_contract.py`), `--tier 1` & `--tier 2` full pass, doc sync (`PROJECT_STATE.md` <= 15 KiB, `CHANGELOG.md`, `MILESTONES.md`), and 2-commit delivery (source+tests+docs commit, then N-4 `MISORA_SYMBOL_INDEX.md` commit with `--check` PASS). | Confirm exact test helpers/fixtures already in those 3 suites so Chores Agent reuses them without brittle synthetic bloat. |

---

## 3. Hard Invariants to Preserve

- `core/story_worker.py`: **100% pure stdlib, zero `core.*` imports**, backward-compatible `audit()` signature `(restored, flags)`.
- Rule 22: importing `core.*` loads neither `tkinter` nor `UnityPy`.
- `ADAPTER_V1` & `ADAPTER` replay parity (`Assignment.from_state()`) remains 100% byte-identical for in-flight runs.
- `C:\[Gacha]\PriconneRe-TL` remains strictly read-only during all checks.
- Desktop GUI (`misora.py`, `ui/**`) untouched unless Smart Agent proves an actual defect there.
- No user datamine/research files touched or deleted.

---

## 4. Verification Target (For Phase 2 Chores Agent After Final Plan Approval)

1. **Real-Program Smoke First:**
   - Read-only `story.bat` banner check against live `misora_config.json` (`work_dir` warning, `Held` / `Receipt alerts` / `Unapplied drift`, zero `cp1252` issues).
   - Disposable temp-dir end-to-end Stage-0 recovery smoke proving active-run `collect()` auto-convergence AND Option 6 / `retry_isolated()` recover at **0 LLM tokens**.
2. **Lean Headless Regression Coverage (3 Existing Suites Only):**
   - `tests/test_glossary_v4_core.py`: `_auto_fix_avoid_restored()` (error/warning fix, `" / "` skip, protected markup, rollback on hard error), `%3D`/`=` parity + `ADAPTER_V1`/`ADAPTER` replay invariance, `Assignment.fix_name()` advisory skip + alias/punctuation `avatar_name` fix, single-kanji compound guard (`b0ba0e74`).
   - `tests/test_story_cli_resilience_and_ui.py`: `M・A・O` → `M·A·O` normalization, `_auto_fix_brackets()` tag safety, `_auto_fix_avoid()` worker step, `_soft_checks()` one-shot advisory retry (`b0ba0e74`), `is_path_within()`, launcher `Held`/`Receipt alerts`/`Unapplied drift`/external `work_dir` warnings, `_collect_all()` Stage-0 when `active_pairs` is empty.
   - `tests/test_story_workflow_headless_contract.py`: `D1` active-run `lib.busy` Stage-0 recovery (`collect()` + `retry_isolated()` 0-dispatch) + fail-closed guard on `_RECEIPT_ALERTS` / different active run, legacy `isolation.json` compat + partial `preserved_lines` promotion, ghost-hold regression (`scan` → `"held"`, `apply` → `_quarantine`).
3. **Full Tiered CI & Hygiene:**
   - `py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 1 -v`
   - `py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 2 -v`
   - `tools/generate_symbol_index.py` + `--check` (`CHECK PASS`), `git diff --check`, `0` new `.pyc`.
