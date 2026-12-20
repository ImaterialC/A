# M-OPS-01 Interactive `D` Menu & Up-Front Active Dispatch Fix Handoff

- **Status:** `[HANDOFF: READY FOR TESTING & CHORES]`
- **Date:** 2026-12-20
- **Source repo:** `D:\Leave-it-to-Mimi` (`ImaterialC/Leave-it-to-Mimi`)
- **Base HEAD:** `4af4b5257686c7dbc168a7cbd7e2c23489efbfab` (uncommitted local edits on top of the Agent UX redesign; no commit/push/PR/merge on source repo)

## Changes

- `src/mimi/ops/wizard.py`
  - Added `_inspect_active(cfg)` to detect an active dispatch up front before asking any mode/category/limit questions, returning its run metadata, collected/total pack counts, and `_has_delivered_work(...)` status.
  - Added `_close_untouched(cfg, expected_run_id)` to atomically close and release an untouched active dispatch under `manifest.operation_lock(cfg)` with TOCTOU re-checks (confirming active pointer, matching `run_id`, and zero delivered work before closing with `untouched=True` and 0 abandoned packs).
  - Added `_choose_active(cfg, args, active)` to print a 1-line active dispatch summary (`ID`, `mode`, `collected/total` packs, plus `untouched` / `uncollected work` hint) and show only relevant actions:
    - **Zero delivered work (`not has_work`):** `N. Close & start new`, `P. Progress`, `R. Resume`, `X. Close`, `Q. Cancel`. Selecting `N` calls `_close_untouched(cfg, run_id)` (locked + TOCTOU re-checked so concurrent checkpoints/returns cannot be silently discarded), releases the pointer with `untouched=True` and 0 abandoned packs, and flows straight into the idle dispatch menu.
    - **Has delivered/uncollected work (`has_work`):** `P. Progress`, `V. Review`, `R. Resume`, `H. Reopen hold` (shown and accepted only for `agent` runs), `X. Close`, `Q. Cancel`.
  - Simplified idle `choose(cfg, args)` to display only `1. GitHub MCP`, `2. ZIP round trip`, `3. Agent`, `B. Set up board`, `Q. Cancel` (removing `P`/`V`/`R`/`H`/`X` clutter when idle while keeping all CLI flags `--status`, `--review`, `--resume`, `--close`, `--reopen-hold` unchanged and `_choose_agent()` ultra-short).
- `tests/test_m_ops_01_dispatch_collect.py`
  - Added `test_interactive_dispatch_idle_menu_and_active_upfront_handling` covering:
    - Clean idle `D` menu output and rejection of idle `P`.
    - Up-front active untouched detection and 1-key `N` replace straight into a fresh `Agent` run (`["n", "3", "", "", "y"]`) with zero `OPS_BLOCKED` and `untouched=True` on the closed run.
    - Active `agent` run with an uncollected hold checkpoint showing `P/V/R/H/X/Q`, hiding `N` and `1/2/3`, and reopening the hold via `H`.
    - Active `zip` run with 1 collected pack showing `P/V/R/X/Q`, hiding `H` and `N`, and rejecting `H`.

## Verification Performed

- `py -3.12 -m py_compile src/mimi/ops/wizard.py tests/test_m_ops_01_dispatch_collect.py` -> passed (`exit 0`).
- `py -3.12 -m ruff check --no-cache src tests` -> All checks passed.
- `py -3.12 -m pytest -q -ra --tb=short tests/test_m_ops_01_dispatch_collect.py -k "not test_binding_reconstruction"` -> 11 passed, 1 deselected (the `test_binding_reconstruction_rejects_tampered_jp` failure is pre-existing and unrelated — fixture GlossaryBundle v2 setup does not expose `sha256` on the configured path).
- Both key tests pass:
  - `test_interactive_dispatch_idle_menu_and_active_upfront_handling`
  - `test_agent_single_folder_many_packs_no_browser_and_explicit_split`
- Live `mimi.bat -> D` smoke verification not yet run (will be run next session).
- `Leave-it-to-Mimi.zip`, `TO DO LIST.txt`, `local_config.json` are untouched; no commit/push/PR/merge.

## Test Focus

1. **Interactive `D` menu & upfront active detection:**
   - `py -3.12 -m pytest -q -ra --tb=short tests/test_m_ops_01_dispatch_collect.py` (especially `test_interactive_dispatch_idle_menu_and_active_upfront_handling` and `test_agent_single_folder_many_packs_no_browser_and_explicit_split`).
   - Live `mimi.bat -> D` when idle (only `1/2/3/B/Q`), when an untouched active run exists (`N` closes & immediately prompts `1/2/3` without `OPS_BLOCKED`), and when active work exists (`P/V/R/H/X/Q` for agent, `P/V/R/X/Q` for non-agent).
   - Confirm CLI flags (`dispatch --status`, `--review`, `--resume`, `--close`, `--reopen-hold`) and `mimi.bat -> P` still work unchanged when idle or active.
2. **Regression & lint:**
   - `py -3.12 -m ruff check --no-cache src tests`
   - Full `pytest` suite with isolated `MIMI_REPORTS_DIR`.

## Remaining Chores

- Run live `mimi.bat -> D` smoke verification on real workspace.
- Update `docs/USAGE_GUIDE.md` to reflect the simplified idle/active `D` menu alongside the single-folder Agent UX.
- Run the full `pytest` suite and fix the pre-existing `test_binding_reconstruction_rejects_tampered_jp` fixture issue.

## Report

https://github.com/ImaterialC/A/blob/ea2aeb2/Mimi/Reports/2026-12-20_M-OPS-01_Interactive_D_Menu_Handoff.md
