# Misora `v1.6.8` — Post-Mimi-Rev-3 Repair, Stage-0 `lib.busy` Bugfix, Regression Coverage & Ledger Sync Implementation Plan

- **Date:** 2026-12-31
- **Target Repository:** `ImaterialC/Misora-Editor`
- **Verified Baseline:** `main @ a7cd7923d17cc1b3aa968e98417b483e6961867f` (code HEAD `1a027f45b3404f0bb03702505c10b99b9610e28f`, `__version__ = "1.6.7"`)
- **Prior Plan / Core Report:**
  - [2026-12-31_Misora_Mimi_Lessons_AutoFix_And_Stage0_Recovery_Plan.md](2026-12-31_Misora_Mimi_Lessons_AutoFix_And_Stage0_Recovery_Plan.md) (`ab1f8b2e`)
  - [2026-12-31_Misora_Mimi_Lessons_AutoFix_And_Stage0_Recovery_Core_Report.md](../Reports/2026-12-31_Misora_Mimi_Lessons_AutoFix_And_Stage0_Recovery_Core_Report.md) (`a5e64e71`)
- **Target Version (`DEC-31`):** `1.6.7` -> `1.6.8`

---

## 1. Executive Summary & Live Audit Findings (`main @ a7cd7923`)

An exact-head audit of `ImaterialC/Misora-Editor @ a7cd7923` (covering `b0ba0e74` and `1a027f45`) identified **two concrete production defects** in the newly landed Stage-0 / worker auto-fix pipeline plus **two open delivery/governance gaps** that prevent `v1.6.7+` from being verified clean:

| ID | Severity | Location | Verified Defect / Gap |
|---|---|---|---|
| **FIX-01** | **P1 (Real Bug)** | `core/story_dispatch.py:690-697` (`recover_isolations_stage0`) & `core/story_dispatch.py:1464` (`collect`) / `core/story_workflow.py:1145` (`apply`) | `recover_isolations_stage0()` unconditionally skips any episode where `sid in lib.busy`. Because `lib.scan()` marks active-run episodes (including `"Isolated"`, `"held"`, `"received"`, `"queued"`) in `lib.busy`, and neither `_apply_prepared()` nor `collect()`/`apply()` refreshes `lib.busy` before invoking `recover_isolations_stage0()`, **Stage-0 zero-token recovery silently skips isolated/held episodes** during both immediate `collect()`/`apply()` auto-convergence AND Option 6 (`retry_isolated()`) whenever the originating run is still active (e.g., Hybrid/Web multi-batch runs where another batch is still in flight). |
| **FIX-02** | **P2 (Real Bug / Hygiene)** | `core/story_worker.py:448-464` (`_audit_line_detailed`) & `core/story_dispatch.py:1462-1469` (`collect`) | (a) In `_audit_line_detailed()`, `_validate_value(line, value)` runs on raw `value` *before* `auto_fix(value)` / `_auto_fix_brackets(...)`, and `bracket_restore` audit metadata logs raw `value` as `before` even when `auto_fix()` also transformed the string (e.g. `M・A・O` -> `M·A·O`, `…` -> `...`). (b) Verify `collect(..., dry_run=True)` cannot trigger live Stage-0 side effects, and ensure `recover_isolations_stage0()` cleans `lib.busy` / updates `lib.installed` consistently after installing a recovered episode. |
| **FIX-03** | **P1 (Verification Gap)** | `tests/test_glossary_v4_core.py`, `tests/test_story_cli_resilience_and_ui.py`, `tests/test_story_workflow_headless_contract.py` | Commit `1a027f45` landed 533 lines of production logic across 7 core modules with only 1 existing test assertion adjusted (`+5/-2`) and **zero** new regression tests covering Mimi Rev 3 (`_auto_fix_avoid_restored`, `STRUCTURAL_PROTECTED_RE` `%3D`, `ADAPTER_V1`/`ADAPTER` replay parity, `M・A・O` middot, `Assignment.fix_name()`, Stage-0 recovery under active `lib.busy`, ghost-hold quarantine, `is_path_within` warnings) or `b0ba0e74` (`_soft_checks`, single-kanji guard). |
| **FIX-04** | **P2 (Governance / Version Drift)** | `__init__.py`, `PROJECT_STATE.md`, `CHANGELOG.md`, `docs/project/MILESTONES.md`, `docs/architecture/MISORA_SYMBOL_INDEX.md` | Per `DEC-31`, `__init__.__version__` remained at `"1.6.7"` across two subsequent feature commits (`b0ba0e74`, `1a027f45`), and `PROJECT_STATE.md` still reports an outdated `"uncommitted on v1.6.4"` Tiered Test Pruning snapshot. |

---

## 2. Concrete Implementation Plan (`v1.6.8`)

### Phase 1 — Core Production Fixes (Smart Agent, Bounded Scope)

#### 1.1 Fix Stage-0 `lib.busy` Gating & Post-Install State Sync (`core/story_dispatch.py`, `core/story_workflow.py`)
- **Problem:** In `core/story_dispatch.py:recover_isolations_stage0()`, the guard `or sid in lib.busy` blocks recovery whenever `sid` is registered in `lib.busy` — including when `sid` belongs to `orig_run` itself (`"Isolated"`, `"held"`, `"received"`, `"queued"` from the same run that produced the isolation or was just applied in `collect()`/`apply()`).
- **Required behavior:**
  1. Never allow Stage-0 to touch episodes with receipt alerts (`lib.busy.get(sid) in _RECEIPT_ALERTS`), already installed (`sid in lib.installed`), proven empty (`sid in lib.empty`), missing source (`sid not in lib.available`), or actively reserved by a **different** active run (e.g., an in-flight retry run whose `run_id != orig_run` and whose slot is not yet isolated/resolved).
  2. **Do allow** Stage-0 to evaluate and recover `sid` when `sid` is only in `lib.busy` because of `orig_run` itself (or stale status left over from `_apply_prepared()` during the same `collect()`/`apply()` call).
  3. After Stage-0 installs a recovered episode cleanly, drop `sid` from `lib.busy` (when not superseded by another active run) and refresh `lib.installed` / `lib.empty` so downstream banner/dashboard/status output in the same process reflects the recovery accurately.
  4. Verify `collect(..., dry_run=True)` guarantees zero writes/installs (pass `dry_run=dry_run` or skip live Stage-0 mutation cleanly on dry-run).
  5. Check `retry_isolated()` (`core/story_dispatch.py`) for the exact same `lib.busy` / active-run interaction when checking remaining cases after Stage-0 runs, ensuring zero ghost skips.

#### 1.2 Align Host Audit Auto-Fix Ordering & Metadata (`core/story_worker.py`)
- **Problem:** In `core/story_worker.py:_audit_line_detailed()`, `_validate_value(line, value)` runs before `auto_fix(value)` / `_auto_fix_brackets(...)`, and `bracket_restore` logs raw `value` as `before` instead of the post-`auto_fix` intermediate string.
- **Required behavior:**
  1. Inspect `_validate_value()` against `auto_fix()` / `_auto_fix_brackets()` so deterministic normalizations (`M・A・O` -> `M·A·O`, `…` -> `...`, trailing `。` -> `.`, safe 1-to-1 `[...]` -> `【...】`) never false-fail before host restoration while keeping all hard safety guards (`wire echo leak`, `<br>` / `/n` break hacks, invalid type/blank/length, malformed ruby) strictly enforced.
  2. Record accurate `before`/`after` values in `auto_fixes` (and include `latin_middot` when `auto_fix()` converted a Latin-flanked `・` -> `·`).
  3. Preserve `core/story_worker.py` as **100% pure stdlib with zero `core.*` imports** and keep `audit()` backward-compatible (`(restored, flags)`).

#### 1.3 Version Bump (`DEC-31`)
- Bump root `__init__.__version__` from `"1.6.7"` to `"1.6.8"`.
- Keep Desktop GUI (`misora.py`, `ui/**`) untouched unless an unexpected contract break is found.

#### 1.4 Smart Agent Stop-After-Coding Rule
- Smart Agent stops after Phase 1 edits + single BOM-safe UTF-8-SIG in-memory `compile()` check + AST zero-`core.*` import check on `core/story_worker.py` + Rule 22 check.
- Do NOT write bloated test suites, do NOT run full Tier 1/2 loops, do NOT regenerate `MISORA_SYMBOL_INDEX.md`, and do NOT commit/push (hand off to Chores Agent).

---

### Phase 2 — Real-Program Verification, Focused Regression Tests, Docs & Delivery (Chores Agent)

#### 2.1 Real-Program Smoke Check First (`story.bat` / CLI)
Run direct real-program checks (using `py -3.12 -B -W error::SyntaxWarning`, `PYTHONDONTWRITEBYTECODE=1`):
1. Launch / invoke `story.bat` status banner against live `misora_config.json` (read-only check; never mutate real game files):
   - Confirm out-of-workspace `work_dir` warning displays cleanly when `work_dir` is outside `D:\Misora-Editor`.
   - Confirm `Held`, `Receipt alerts`, and `Unapplied drift` summary lines render cleanly without exceptions or Windows `cp1252` encoding errors.
2. Run a disposable temp-dir end-to-end Stage-0 recovery smoke test:
   - Simulate an active run with an isolated/held episode whose candidate passes updated rules -> confirm both `collect()` auto-convergence AND `retry_isolated()` recover and install it at **0 LLM tokens** (proving `FIX-01` is resolved!).

#### 2.2 Lean, High-Signal Headless Regression Tests (Existing Tiered Suites Only)
Add concise, non-brittle regression tests inside the 3 existing suites (do NOT create new test files or bloat mocks):
1. `tests/test_glossary_v4_core.py`:
   - `_auto_fix_avoid_restored()` fixes unambiguous `error`/`warning` avoid hits, skips multi-option `" / "` entries, preserves `STRUCTURAL_PROTECTED_RE` markup, logs `auto_fixes`, and rolls back if post-fix validation fails.
   - `STRUCTURAL_PROTECTED_RE` permits standalone `%3D`/`=` in prose while rejecting mutated `%3D` inside markup tags; `ADAPTER_V1` & `ADAPTER` replay parity (`Assignment.from_state`).
   - `Assignment.fix_name()` skips `enforce == "advisory"` and permits canonical `avatar_name` alias/punctuation replacement (`Nephi=Nela` -> `Nephi Nela`).
   - Single-kanji compound guard (`b0ba0e74`).
2. `tests/test_story_cli_resilience_and_ui.py`:
   - `story_worker.auto_fix()` Latin middot normalization (`M・A・O` -> `M·A·O`) without altering katakana middots or tags; `_auto_fix_brackets()` without altering NGUI/ruby/color/mask tags; `_auto_fix_avoid()` on worker `step`.
   - `_soft_checks()` one-shot advisory persona/address retry (`b0ba0e74`).
   - `is_path_within()` same-drive/cross-drive safety and launcher `Held`/`Receipt alerts`/`Unapplied drift`/external `work_dir` banner & handoff warnings.
3. `tests/test_story_workflow_headless_contract.py`:
   - `FIX-01` regression: `recover_isolations_stage0()` resolves an open isolation even when `sid` is in `lib.busy` for `orig_run` (both via `collect()` auto-convergence and `retry_isolated()` with 0 LLM dispatch), while still refusing recovery when blocked by `_RECEIPT_ALERTS` or claimed by a *different* active run.
   - `isolation.json` backward compatibility (legacy case without `isolated_candidates`) + partial progress promotion into `preserved_lines`.
   - Ghost-hold regression: finished worker `.ckpt` with `held` slots and 0 `isolated` slots reports `status = "held"` in `scan()` and quarantines into `isolation.json` on `apply()`.

#### 2.3 Full Tiered Verification, Doc Sync & 2-Commit Delivery
1. Sync `PROJECT_STATE.md` (size cap <= 15 KiB), `CHANGELOG.md` (`[1.6.8]` + catch-up notes for `1.6.5`–`1.6.7`), and `docs/project/MILESTONES.md`.
2. Run:
   - `py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 1 -v`
   - `py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 2 -v`
   - Verify 0 new `.pyc` files and `git diff --check` clean.
3. Commit 1 (source + tests + docs) on branch `fix/v168-stage0-autofix-hardening` (or `main` per owner preference).
4. Regenerate & verify N-4 symbol index:
   - `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py`
   - `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check` (`CHECK PASS`, exit 0)
5. Commit 2 (`docs/architecture/MISORA_SYMBOL_INDEX.md`), push branch, and publish verification report to `ImaterialC/A/Misora/Reports/2026-12-31_V168_Post_MimiRev3_Repair_Verification_Report.md`.

---

## 3. Hard Invariants
- `core/story_worker.py` remains 100% pure stdlib (**zero `core.*` imports**).
- Rule 22 preserved (`core.*` imports load neither `tkinter` nor `UnityPy`).
- `ADAPTER_V1` / `ADAPTER` replay parity byte-identical for in-flight runs.
- `C:\[Gacha]\PriconneRe-TL` strictly read-only during all tests/smoke runs.
- No changes to `misora.py` or `ui/**` unless an actual regression is proven.
