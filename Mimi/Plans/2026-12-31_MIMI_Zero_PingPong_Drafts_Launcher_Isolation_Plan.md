# Implementation Plan (Rev 2): Script-Based Glossary Auto-Fix, Zero-DRAFT Limbo, Launcher Option 6 & Workspace-Safe Isolation Retry

**Date:** 2026-12-31  
**Project:** Leave-it-to-Mimi (`D:\Leave-it-to-Mimi`) + PriconneRe-TL (`C:\[Gacha]\PriconneRe-TL`)  
**Status:** Revised (Awaiting User Approval)

## Goal Description

Eliminate **100%** of the DRAFT trap, wasted prompts, missing launcher controls, and isolation ping-pong — honoring the principle that **glossary non-compliance should be auto-fixed deterministically by script (0 LLM tokens)** instead of trapping entries in `DRAFT` or re-prompting an AI:

1. **Deterministic Script Auto-Fix for Glossary Violations (0 LLM Tokens — Solves 5,206 / 5,206 Existing `DRAFT`s):**
   Inspection of all **19** rows still left in `DRAFT` after `reconcile-drafts --dry-run` proves **zero** of them require re-prompting an LLM:
   - **5 rows (`avoid` violations):** `"Big Brother"` -> `"Onii-chan"` (`asm_data.detail`, #2067), `"Geo-Gehenna"` -> `"Gio Gehenna"` (`sfc_group_name`, #4003 ×2), `"Geo-Niflhel"` -> `"Gio Nivlhel"` (`sfc_group_name`, #4004 ×2). `evaluate_v4_avoid_rules()` **already computes the exact `en_span` and `recommended_en`** — Mimi just never applied the deterministic replacement.
   - **2 rows (`avatar_name` `enforce='error'` mismatch):** `ネフィ=ネラ` (`EN='Nephi=Nela'`) vs Glossary #1013 (`ネフィ＝ネラ`, `EN='Nephi Nela'`). `fix_name()` skipped auto-fixing because `row["jp"] == source` missed aliases (`=` vs `＝`) and `isalpha()` rejected `=`.
   - **11 rows (`enforce='advisory'` `real_world_given_name`):** `紫布菜` (`Shifuna` ×6), `燐人` (`Rinto` ×1), `撫瑠無` (`Narumu` ×2), `菫` (`Sumire` ×2). The glossary entries themselves are marked `enforce='advisory'`, yet `fix_name()` emitted a blocking `"review name in context"` flag.
   - **1 row (`Self-reference drop` style note):** Nanaka's `unit_comments.description` dropped third-person `"Nana"` once in natural English — pure style note, should be `advisory`.
   - **5,187 rows (legacy soft-flags):** Already clean under current non-blocking advisory rules.
   - **Result:** Adding deterministic script auto-fix + respecting `enforce='advisory'` inside **both** `importer.py` and `reconcile_drafts()` resolves **all 5,206 / 5,206 `DRAFT` rows -> 0 `DRAFT`** with **0 LLM tokens**.

2. **Auto-Reconcile on Apply + Launcher Option 6 (`Reconcile & Auto-Fix Drafts`) + Honest `mimi status`:**
   - Auto-run `reconcile_drafts()` inside `auto_collect_apply()` before export so clean/script-fixable `DRAFT` rows never stay unexported.
   - Add **Option 6 (`Reconcile & Auto-Fix Drafts`)** to the `mimi.bat` interactive launcher (`[0-6]`).
   - Expose per-category `draft` and `exported_ready` counts in `WorkspaceStore.status_summary()`.

3. **Eliminate `%3D` Infinite Isolation Loop (`11 of 12` Open/Reserved Isolations):**
   - Restrict `%3D` protection in `STRUCTURAL_PROTECTED_RE` (`src/mimi/glossary/placeholder.py`) to actual markup tags (`<color%3D...>`, `[size%3D...]`, `[url%3D...]`) while keeping `PROTECTED_SPAN_RE` unchanged for upstream `exact`-mode compatibility.

4. **Eliminate `"Blocked — workspace inaccessible"` on Option 5 (`Retry Isolated Entries`):**
   - Move `local_config.json`'s `ops.agent_jobs_dir` from `"D:/Mimi/jobs"` to `"D:/Leave-it-to-Mimi/workspace/agent_jobs"`.
   - Upgrade Launcher Option 5 with a worker mode picker (`Agent / GitHub / ZIP / Hybrid`), active-job guard, clean handoff printout, and an out-of-workspace warning if `agent_jobs_dir` points outside `project_root`.

5. **One-Shot Cleanup (Execution Phase):**
   - Close stuck inaccessible job `20261230T194143Z_681d40b1b99b`, run `reconcile-drafts` (0 `DRAFT` remaining), resolve the remaining 12 isolations, run `export --apply` (restoring Pecorine (Princess)'s Shadow and all 27 missing monster entries in `0_MasterDB/Enemies.txt`), and add the 2 missing client-UI Data Link strings to `PriconneRe-TL/src/BepInEx/Translation/en/Text/Data Link.txt`.

## Proposed Changes

- `src/mimi/glossary/placeholder.py`: Fix `STRUCTURAL_PROTECTED_RE` (keep `%3D` inside tags, remove standalone `|%3D`) + add deterministic `auto_fix_glossary_avoid()` helper.
- `src/mimi/glossary/assignment.py`: Respect `enforce='advisory'` in `fix_name()` (no blocking flag for `real_world_given_name` advisories) and allow deterministic canonical replacement for `avatar_name` `enforce='error'` entries including `aliases_jp` and punctuation variants (e.g. `Nephi=Nela` -> `Nephi Nela`).
- `src/mimi/workpack/importer.py`: Run `auto_fix_glossary_avoid()` before Gate 5 validation and treat `Self-reference drop` as non-blocking advisory.
- `src/mimi/ops/auto_flow.py`: Upgrade `reconcile_drafts()` with script auto-fix, auto-run it before export in `auto_collect_apply()`, add Launcher Option 6 (`Reconcile & Auto-Fix Drafts`), upgrade Launcher Option 5 with worker mode picker + clean summary + out-of-workspace warning.
- `src/mimi/db/store.py`: Add `exported_ready`, `draft`, and `untranslated` counts per category in `status_summary()`.
- `local_config.json`: Change `ops.agent_jobs_dir` to `"D:/Leave-it-to-Mimi/workspace/agent_jobs"`.

## Verification Plan

- Automated tests: `pytest tests/test_glossary_v4_core.py tests/test_glossary_v4_20261229_and_hardening.py tests/test_pr8c_audit_hardening.py tests/test_audit_batch2_consistency.py` plus new regression tests for script auto-fix, `fix_name` advisory/alias handling, `%3D` parity, status columns, and launcher Options 5 & 6.
- Manual verification: `mimi status` (`DRAFT == 0`), Pecorine (Princess)'s Shadow present in `0_MasterDB/Enemies.txt`, launcher `[0-6]` check, and `validate_xunity.py --git-head` on `Data Link.txt`.
