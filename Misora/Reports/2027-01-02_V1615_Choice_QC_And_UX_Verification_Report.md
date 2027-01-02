# v1.6.15 Choice QC and UX Verification Report

## Result

PASS for the automated checks. Live collection and browser interaction remain unverified. PR [#89](https://github.com/ImaterialC/Misora-Editor/pull/89) is open against main. No merge, tag or release was requested or performed.

## Revision

- Branch `fix/v1615-choice-qc-and-ux`
- Base `82d936f90474c135924e793368679a1bcc42d79a`
- Implementation `e13cd15853f0b9fb7ba4cbce2ff8e7ae34a1367d`
- Commit A `9b345ae30f3f2ca3d51505083892149b050df457` aligns the Option 6 mock and adds synthetic choice boundary coverage, and updates release documents.
- Commit B `cc72de13bbc3b838cce807aac03640c2bfbe47ad` regenerates only the symbol index.
- Version `1.6.15` in root `__init__.py`.

## Verification

Windows Python 3.12.10 with `PYTHONDONTWRITEBYTECODE=1`, `PYTHONUTF8=1` and `py -3.12 -B -W error::SyntaxWarning`.

- Focused unittest suites `tests.test_story_cli_resilience_and_ui`, `tests.test_story_workflow_headless_contract`, `tests.test_integrity_global_repair_redesign`, `tests.test_architecture_guard` passed 123 tests. The initial run failed the obsolete Option 6 mock expectation. The fixture was aligned to the preflight and remaining-selection argument.
- Synthetic split-choice cases reproduce the continuation shapes of 1148002 and 1424004. Standalone, dialogue and completed-choice boundaries retain the hard rejection. The actual 1407003 episode was not loaded.
- `py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 2 -v` passed 701 tests including 7 skipped, 0 failures and 0 errors.
- UTF-8-SIG in-memory compile passed for 218 tracked Python files. Rule 22 AST import scan found 0 tkinter imports in core.
- Bytecode inventory remained 156 files and 10 cache directories, with no new files or directories. Existing file inventory SHA-256 remained `38f0dd3b1f501631524052bc8b189b5300b5cd7e72ec289a70ffcfc6ca09c9e3`.
- `py -3.12 -B tools/generate_symbol_index.py` wrote the index. The same command with `--check` returned CHECK PASS.

## Remaining manual verification

Re-collect `20270102-46a3dfb71e` for 1148002 slots 307–308 and 1424004 slots 183–184 in an authorized live environment. Check 1407003 slot 52 still rejects a standalone fragment. Exercise Option 6 with busy and eligible runs, progress output, and dashboard sibling tabs, dispatch marks and stale URLs. No live user data was mutated during this verification.

## Rollback

Revert the three branch commits in reverse order if the review finds a regression. Preserve unrelated work.
