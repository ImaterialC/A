# Story CLI Kyouka discovery

2026-12-30 · Misora-Editor local `main` · `76eca031` → `308099aa050ebb15c5110bfba3d811236cca1c8c`

- **Changes** — `core/story_config.py::discover_workflow_paths` checks the GUI's top-level `datamine_exe` path and ancestors with `is_kyouka_root` after the master DB parent and before sibling fallback. Explicit overrides retain priority. The unchanged local config resolved from unset to auto through the launcher resolver.
- **Test Focus** — `tests/test_story_workflow_headless_contract.py` verifies that a nested launcher from JSON selects the configured installation over a competing sibling and reports `auto`.
- **Verification** — Windows, Python 3.12.10, `PYTHONDONTWRITEBYTECODE=1`. `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_story_workflow_headless_contract` passed 56/56 in 12.633 s, 0 skips, failures or errors. Fresh `py -3.12 -B -W error::SyntaxWarning -` processes passed Rule 22 and standalone worker checks. An initial package-wide assertion counted imports from `core/__init__.py`. AST inspection and standalone execution confirmed zero worker core imports. Bytecode inventory stayed at 168 paths, 0 new. Config SHA-256 unchanged. Pre-existing `AGENTS.md` edit preserved.
- **Remaining Chores** — Full suite, lint, generated symbol index and interactive UI checks remain outside this focused run. No source push or PR.
- **Rollback** — `git revert 308099aa050ebb15c5110bfba3d811236cca1c8c` on Misora main.
