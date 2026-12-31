# Story Reset Remote Cleanup, Stale Dashboard Guard, Gate-1 Fix & `Auto/Misora` Install Report

**Date:** 2026-12-30  
**Scope:** Seamless GitHub `Misora/` remote cleanup on Reset (preserving config & directories), stale dashboard tab guard, Gate-1 / Glossary-v4 ruby & gasp false-positive fixes, `b24`+`b25` verified installation to `Auto/Misora`, and cleanup of obsolete remote runs on `ImaterialC/Misora-Reference`.

---

## Changes

- **`D:\Misora-Editor\core\story_worker.py`** (`check_line`):
  - Allowed pure Japanese pause/gasp slots (`……っ！` → `...!`, `っ！！` → `!!`) and token+particle fragments (`{0}は、` → `{0},`) without false `empty translation` failures, while preserving rejection of genuine empty truncations (`の？` → `...`, `こんにちは` → `...!`).
  - Separated `[rub:...]`/`[/rub]` tags from non-ruby hard tokens so translated English ruby readings (`[rub:ジョブ]` → `[rub:Job]`) and consolidated emphasis dots (`[rub:・]...[/rub]`) pass while keeping non-ruby span order strict and rejecting dropped, invented, unbalanced, empty, or hallucinated-JP ruby.
- **`D:\Misora-Editor\core\glossary_v4\worker.py`** (`_protected_spans_match`, `Assignment.finish`):
  - Mirrored ruby-aware protected-span validation on host restoration while preserving strict non-ruby span order (`[color=...]`, `[size=...]`, `{0}`).
- **`D:\Misora-Editor\core\story_web.py`** (`GitHubBoard.list_misora_runs`, `GitHubBoard.delete_misora_runs`, `list_remote_misora_runs`, `prune_remote_misora_runs`):
  - Added atomic 1-commit remote `Misora/<run_id>/` pruning (managed bare Git path + GitHub REST API fallback) with a fail-closed prefix guard ensuring non-`Misora/` files can never be modified or deleted.
- **`D:\Misora-Editor\core\story_reset.py`** (`ResetPreview`, `_remote_plan`, `preview_reset`, `execute_reset`):
  - Integrated automatic remote `Misora/<run_id>/` discovery and cleanup into `scope="active"` and `scope="all"` using a temporary bare cache; gracefully warns without blocking local reset when offline. Preserves `misora_config.json` and configured folders.
- **`D:\Misora-Editor\core\story_launcher.py`** & **`D:\Misora-Editor\core\story_workflow.py`**:
  - Clarified Reset menu & preview text (explicitly listing local + GitHub `Misora/` deletions and preserved settings/folders), passed `--no-remote` CLI flag, and passed `active_run` to `open_dashboard()`.
- **`D:\Misora-Editor\core\story_dashboard.py`** (`open_dashboard`, `_UNIFIED_PAGE`):
  - Added `#staleBanner` expired/reset-run guard in `checkHealth()`, offline snapshot refresh reminder, and `?run=<active_run>&ts=<epoch>` cache-busting launch URL support.
- **`D:\Misora-Editor\tests\test_story_workflow_headless_contract.py`**:
  - Added 3 headless contract tests (`test_check_line_and_glossary_v4_gasp_particle_and_ruby_rules`, `test_remote_misora_prune_and_reset_all_integration`, `test_dashboard_stale_run_guard_and_query_url`).

## Operational Results (`ImaterialC/Misora-Reference` & `Auto/Misora`)

- **Installed to `Auto/Misora`:** **55 verified episodes** (`storydata_1380001.unity3d` .. `storydata_1408003.unity3d`, including 22 salvaged `b24` episodes + 33 `b25` episodes including rescued misplaced `w1138`/`1401003.json`), compiled with Wrap ON, Auto Insert Box ON, SHA-256 verification, and full undo receipts.
- **Isolated for retry (`Option 6`):** 24 episodes with real defects (summary mask drops, `{0}` shifts, broken ruby, choice/speaker QC findings) were safely held out of `Auto/Misora`.
- **Remote GitHub cleanup (`origin/main`):** Pruned obsolete runs `20261230-3d2a2f95ae`, `20261230-05d344eb9c`, `20261230-434d5f0f1f` in atomic commit `64c00eef7fb2e34cf19cf255ee7ca16ce841414c`. Active remote runs now match local runs 1:1 (`20261230-18946a87a3`, `20261230-caef09a54e`, `20261230-d0958dddb8`).

## Verification

- **Tier 1 (`python -B -W error::SyntaxWarning -m tests.run_tier --tier 1`):** `Ran 173 tests — OK`.
- **Tier 2 (`python -B -W error::SyntaxWarning -m tests.run_tier --tier 2`):** `Ran 623 tests in 37.673s — OK (skipped=6, 0 fail, 0 error)`.
- **Compile Check (`py_compile`):** `COMPILE PASS` across all 8 modified files.
- **Architecture Guards:** `core/story_worker.py` 0 `core.*` imports, `core/story_dashboard.py` 0 `tkinter`/`UnityPy` — `ARCH GUARDS PASS`.

## Test Focus

- End-to-end live test of `story.bat` → Option 9 (`Reset active` / `Reset All`) on a disposable test run to confirm interactive UX wording and preview output.
- Verify in-game rendering of newly installed translated-ruby episodes (e.g., `1395001`, `1397001`, `1397003`) in *Princess Connect! Re:Dive*.
- Retry remaining 24 isolated episodes (`Option 6`) and translate remaining `b24` segments (`w275`, `w278`, `w279`, `w282`, `w284` equivalents in `20261230-caef09a54e`).

## Remaining Chores

- Symbol index regeneration (`docs/architecture/MISORA_SYMBOL_INDEX.md`) when committing changes in `D:\Misora-Editor`.
- Optional cleanup of the old tracked `exchange/20261230-d0f20e3d77/` history in `D:\Reference\Misora-Reference`'s local git working tree when ready to sync local `main` with `origin/main`.
