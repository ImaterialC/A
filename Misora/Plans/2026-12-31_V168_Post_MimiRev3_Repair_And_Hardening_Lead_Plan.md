# Misora `v1.6.8` — Post-Mimi-Rev-3 Repair, Stage-0 Recovery & Auto-Fix Hardening (Execution-Ready Implementation Plan — Rev 3)

- **Date:** 2026-12-31
- **Status:** **EXECUTION-READY (NO SEPARATE `/plan` ROUND NEEDED — DIRECT BOUNDED SMART CODING -> CHORES VERIFICATION)**
- **Target Repository:** `ImaterialC/Misora-Editor`
- **Verified Baseline:** `main @ a7cd7923d17cc1b3aa968e98417b483e6961867f` (code HEAD `1a027f45b3404f0bb03702505c10b99b9610e28f`, `__version__ = "1.6.7"`)
- **Prior Artifacts:**
  - Mimi Rev 3 Plan: [2026-12-31_Misora_Mimi_Lessons_AutoFix_And_Stage0_Recovery_Plan.md](2026-12-31_Misora_Mimi_Lessons_AutoFix_And_Stage0_Recovery_Plan.md) (`ab1f8b2e`)
  - Mimi Rev 3 Core Report: [2026-12-31_Misora_Mimi_Lessons_AutoFix_And_Stage0_Recovery_Core_Report.md](../Reports/2026-12-31_Misora_Mimi_Lessons_AutoFix_And_Stage0_Recovery_Core_Report.md) (`a5e64e71`)
- **Target Version (`DEC-31`):** `1.6.7` → `1.6.8`

---

## 1. Verified Source Audit Findings (`main @ a7cd7923`)

| ID | Severity | Verified File & Symbol | Verified Finding & Locked Decision |
|---|---|---|---|
| **D1** | **P1 (Real Bug)** | `core/story_dispatch.py:690–697` (`recover_isolations_stage0`), `:1464` (`collect`), `core/story_workflow.py:1145` (`apply`), `:459–469` (`scan`) | **Bug:** `recover_isolations_stage0()` checks `or sid in lib.busy` and skips the episode. Because `lib.scan()` puts every active-run episode (`"queued"`, `"received"`, `"Isolated"`, `"held"`, `"invalid result"`) into `lib.busy`, and `_apply_prepared()` never clears `lib.busy`, **Stage-0 recovery silently skips active-run isolations** during both immediate `collect()`/`apply()` auto-convergence AND Option 6 (`retry_isolated()`) whenever the originating run is still active. Also, successful Stage-0 installs never clear `lib.busy` for `sid`.<br>**Locked Fix:** Block Stage-0 ONLY when `sid` has a receipt alert (`lib.busy.get(sid) in _RECEIPT_ALERTS`), is already installed/empty/unavailable, or is actively claimed by a **different** active run (`other_run != orig_run` with `sid` still uninstalled/in-flight). Allow Stage-0 when `sid` is only busy under `orig_run` (or stale post-`_apply_prepared` state). On Stage-0 install, pop `sid` from `lib.busy` (if no other active run claims it) and refresh `lib.installed`/`lib.empty`. |
| **D2** | **P1 (Real Bug / UX Trap)** | `core/story_launcher.py` (`_collect_all`, Option 6 retry flow) & `core/story_dispatch.py` (`retry_isolated`, `_collect_dry_run`) | **Verified Lock Boundary:** `story_dispatch.py` holds zero `with lock(...)` calls; locks live strictly at caller boundaries (`story_launcher.py` / `story_workflow.py`).<br>**Locked Fix:**<br>1. In `_collect_all()`, even when `active_pairs` is empty, run `recover_isolations_stage0(lib)` (under `lib.state` lock matching existing launcher write actions) for any library with open `lib.isolations` so Option 2 auto-converges stranded isolations.<br>2. In launcher Option 6, run a Stage-0 pre-pass before prompting for mode/batch options and running `_preflight_github_if_needed()`; if 0 isolations remain afterward, return cleanly without prompting or dispatching.<br>3. Verify `story_dispatch.retry_isolated()` returns `0` cleanly (no error / 0 LLM runs created) when Stage-0 resolves 100% of selected cases.<br>4. Confirm `collect(dry_run=True)` stays 100% read-only via `_collect_dry_run()` (zero writes/installs). |
| **D3** | **CLOSED (Verified Consistent — No Redesign)** | `core/glossary_v4/masking.py:68` (`STRUCTURAL_PROTECTED_RE`), `core/glossary_v4/worker.py:290` (`Assignment.finish`), `core/story_worker.py:20` (`TOKEN`), `core/story_packet.py` (`protect_equals`/`expose_equals`) | **Verified Contract:** Bare prose `=` is intentionally forbidden across Misora (`story_packet.py` rejects `"=" in protect_equals(restored)`, `PROMPT` forbids bare `'='`, and `Assignment.finish()` rejects bare `=` in `restored_en`), while `protect_equals()` escapes `=` inside `ATTR_TAG` (`<color=...>`, `[size=...]`, `[color=...]`, `[url=...]`). Removing standalone `\|%3D` from `STRUCTURAL_PROTECTED_RE` and `TOKEN` in `1a027f45` is therefore consistent with Misora's contract (permits `%3D` in prose while protecting `%3D` inside markup tags). **Action:** Keep contract as-is and cover both prose `%3D` and markup `%3D` + `ADAPTER_V1`/`ADAPTER` replay parity in Phase 2 tests. |
| **D4** | **P2 (Logic / Audit Hygiene)** | `core/story_worker.py:448–464` (`_audit_line_detailed`, `audit_partial`), `core/glossary_v4/masking.py:723–740` (`verify_and_restore`), `core/glossary_v4/worker.py:321–339` (`Assignment.fix_name`) | **Locked Fix:**<br>1. In `_audit_line_detailed()`, avoid double `auto_fix(value)` calls, log accurate `post_autofix -> post_bracket` diffs for `bracket_restore`, record `latin_middot` when `auto_fix()` converts Latin-flanked `・` → `·`, and verify `_validate_value()` never false-rejects lines that deterministic auto-fix safely repairs (while keeping hard guards like wire-echo, `<br>`/`/n`, blank/length, malformed ruby intact). Keep `audit_partial()` consistent.<br>2. In `verify_and_restore()`, ensure `_auto_fix_avoid_restored()` rollback also checks that the replacement did not introduce a new `enforce == "error"` avoid violation on any active `audit_id`.<br>3. In `Assignment.fix_name()`, guard against empty or multi-option (`" / "`) `row["en"]` before auto-replacing `avatar_name`. |
| **D5** | **P1 (Verification & Governance Debt)** | `tests/test_glossary_v4_core.py`, `tests/test_story_cli_resilience_and_ui.py`, `tests/test_story_workflow_headless_contract.py`, `__init__.py`, `PROJECT_STATE.md`, `CHANGELOG.md`, `docs/project/MILESTONES.md`, `docs/architecture/MISORA_SYMBOL_INDEX.md` | **Locked Fix:** Bump `__init__.__version__` from `"1.6.7"` to `"1.6.8"` (`DEC-31`), execute real-program `story.bat` smoke + disposable Stage-0 end-to-end smoke, add lean regression tests in the 3 existing Tier 2 suites (zero new test files), pass `--tier 1` & `--tier 2`, sync `PROJECT_STATE.md` (<= 15 KiB) / `CHANGELOG.md` / `MILESTONES.md`, and complete 2-commit delivery with N-4 `MISORA_SYMBOL_INDEX.md --check` PASS. |

---

## 2. Two-Phase Execution Split (Quota-Optimal)

### Phase 1 — Core Production Fixes (`Smart Agent`, `Tidak perlu Plan`, Stop-After-Coding)
- **Branch:** `fix/v168-stage0-autofix-hardening` off `main @ a7cd7923` (do NOT commit/push).
- **Target files (production only):**
  1. `core/story_dispatch.py` (`D1`, `D2` — `recover_isolations_stage0`, `retry_isolated`, `collect`)
  2. `core/story_workflow.py` (`D1` — `apply` / `_apply_prepared` / `busy` parity if needed)
  3. `core/story_launcher.py` (`D2` — `_collect_all` Stage-0 when no active runs + Option 6 pre-pass before mode/GitHub prompts)
  4. `core/story_worker.py` (`D4` — `_audit_line_detailed` / `audit_partial` / `auto_fixes` metadata, keeping 100% pure stdlib & zero `core.*` imports)
  5. `core/glossary_v4/masking.py` (`D4` — `_auto_fix_avoid_restored` rollback check against newly triggered `error` avoid hits)
  6. `core/glossary_v4/worker.py` (`D4` — `Assignment.fix_name` empty/`" / "` guard)
  7. `__init__.py` (`D5` — bump `__version__` `"1.6.7"` → `"1.6.8"`)
- **Smart Agent verification cap (stop immediately after):**
  - BOM-safe UTF-8-SIG in-memory `compile()` on all modified `.py` files
  - AST zero-`core.*` import check on `core/story_worker.py`
  - Fresh-process Rule 22 check (`core.*` loads neither `tkinter` nor `UnityPy`)
  - Return `[HANDOFF: READY FOR TESTING & CHORES]` with exact changed files, rationale, and Remaining Verification checklist.

### Phase 2 — Real-Program Smoke, Lean Regression Tests, Docs & Delivery (`Chores Agent`, Single Pass)
1. **Real-Program Smoke First:**
   - Read-only `story.bat` banner check against live `misora_config.json` (`work_dir` warning, `Held`/`Receipt alerts`/`Unapplied drift`, zero `cp1252` errors).
   - Disposable temp-dir end-to-end Stage-0 recovery smoke proving active-run `collect()` auto-convergence AND Option 6 / `retry_isolated()` recover at **0 LLM tokens**.
2. **Lean Regression Tests (3 Existing Tier 2 Suites Only — Reuse Existing Helpers):**
   - `tests/test_glossary_v4_core.py`: `_auto_fix_avoid_restored` (error/warning fix, `" / "` skip, protected markup, rollback including newly introduced avoid-error), `%3D` prose vs markup + `ADAPTER_V1`/`ADAPTER` replay parity, `Assignment.fix_name` advisory skip + alias/punctuation `avatar_name` fix + `" / "` guard, single-kanji compound guard (`b0ba0e74`).
   - `tests/test_story_cli_resilience_and_ui.py`: `M・A・O` → `M·A·O` + `auto_fixes` metadata, `_auto_fix_brackets` tag safety, `_auto_fix_avoid` worker step, `_soft_checks` one-shot advisory retry (`b0ba0e74`), `is_path_within`, launcher `Held`/`Receipt alerts`/`Unapplied drift`/external `work_dir` warnings, `_collect_all` Stage-0 with empty `active_pairs`, Option 6 Stage-0 zero-prompt short-circuit.
   - `tests/test_story_workflow_headless_contract.py`: `D1` active-run `lib.busy` Stage-0 recovery (`collect()` + `retry_isolated()` 0-dispatch) + fail-closed guard on `_RECEIPT_ALERTS` / different active run, legacy `isolation.json` compat + partial `preserved_lines` promotion, ghost-hold regression (`scan` → `"held"`, `apply` → `_quarantine`).
3. **Full Tiered Verification, Doc Sync & 2-Commit Delivery:**
   - Sync `PROJECT_STATE.md` (<= 15 KiB), `CHANGELOG.md`, `docs/project/MILESTONES.md`.
   - Run `py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 1 -v` and `--tier 2 -v`, `git diff --check`, 0 new `.pyc`.
   - Commit 1 (source + tests + docs) → regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` (`--check` PASS) → Commit 2 → push branch + publish report to `ImaterialC/A/Misora/Reports/2026-12-31_V168_Post_MimiRev3_Repair_Verification_Report.md`.

---

## 3. Hard Invariants
- `core/story_worker.py` remains 100% pure stdlib (**zero `core.*` imports**) and keeps `audit()` returning `(restored, flags)`.
- Rule 22 preserved (`core.*` imports load neither `tkinter` nor `UnityPy`).
- `ADAPTER_V1` & `ADAPTER` replay parity (`Assignment.from_state()`) remains 100% byte-identical.
- `C:\[Gacha]\PriconneRe-TL` strictly read-only.
- Desktop GUI (`misora.py`, `ui/**`) untouched unless an actual defect is proven.
