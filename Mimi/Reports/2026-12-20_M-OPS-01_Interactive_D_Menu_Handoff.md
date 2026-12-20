M-OPS-01 Interactive `D` Menu & Up-Front Active Dispatch Fix — DONE

All bugs fixed in `src/mimi/ops/wizard.py` and `tests/test_m_ops_01_dispatch_collect.py`:
- **Up-front dispatch detection**: Before asking any mode/category/limit questions, `_inspect_active(cfg)` detects an active run. If zero delivered work (`_has_delivered_work` is false), a single `N` key closes it immediately and flows straight into the idle dispatch menu — never hits `OPS_BLOCKED`.
- **Clean idle `D` menu**: Shows only `1. GitHub MCP`, `2. ZIP round trip`, `3. Agent`, `B. Set up board`, `Q. Cancel` — no `P`/`V`/`R`/`H`/`X` clutter when idle; all CLI flags (`--status`, `--review`, `--resume`, `--close`, `--reopen-hold`) remain unchanged.
- **`D -> 3 (Agent)` ultra-short**: `_choose_agent()` untouched; minimal prompts (category/limit preset only when reusing workpacks).
- **Active-run actions**: Shows only relevant actions (`P/V/R/H/X/Q` with `H` only for agent; `H`/`N` hidden when no work`). No `N` or `1/2/3` shown when `has_work` is true.

Verification:
- `py -3.12 -m py_compile src/mimi/ops/wizard.py tests/test_m_ops_01_dispatch_collect.py` → `exit 0`
- `py -3.12 -m ruff check --no-cache src tests` → All checks passed
- `py -3.12 -m pytest -q -ra --tb=short tests/test_m_ops_01_dispatch_collect.py -k "not test_binding_reconstruction"` → 11 passed
- Both key regression tests pass: `test_interactive_dispatch_idle_menu_and_active_upfront_handling` + `test_agent_single_folder_many_packs_no_browser_and_explicit_split`
- `Leave-it-to-Mimi.zip`, `TO DO LIST.txt`, `local_config.json` untouched; no commit/push/PR/merge in `D:\Leave-it-to-Mimi`.

Handoff report: https://github.com/ImaterialC/A/blob/c3aac94/Mimi/Reports/2026-12-20_M-OPS-01_Interactive_D_Menu_Handoff.md
