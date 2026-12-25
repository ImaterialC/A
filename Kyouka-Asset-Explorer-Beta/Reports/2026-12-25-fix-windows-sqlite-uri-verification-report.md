# Windows SQLite URI verification

Verdict **FAIL** on the required fresh-interpreter import hygiene gate. No source commit or push. Version and ledger remain at 1.0.142.

## Preflight and focused regression

- Worktree D:\Kyouka-Asset-Explorer-Beta-wt-sqlite-uri, branch fix/windows-sqlite-uri-extended-path, HEAD and live origin/main ef2ff663acd3c96d011829aa39386f44b18f6d2c. Forbidden paths unchanged. Primary checkout inspected read-only and clean. Unrelated D:\A changes preserved.
- No open PR for the branch. Exact base-head Windows and Ubuntu checks succeeded. No CI head exists for the uncommitted changes.
- All 12 requested suites completed on Windows with Python 3.12. 289 ran, 285 passed, 4 skipped, 0 failures or errors.
- Real Windows extended-path SQLite opens across all callers, the multiprocess spawn race, and the Unicode/metacharacter output-path test each reported ok without skips.
- Command: py -3.12 -m unittest -v tests.test_sqlite_uri tests.test_path_safety tests.test_db_updater tests.test_coneshell_v3 tests.test_cdb_master_adapter tests.test_cdb_anchor_map tests.test_cdb_full_extract tests.test_delta_update tests.test_alias_catalog tests.test_intent_resolver tests.test_metadata_catalog tests.test_pipelined_dataminer

## Mechanical cleanup and static checks

- Sorted imports and combined test context managers. Restored the missing typing.Any import in db_updater, removing four pre-existing F821 findings. No production logic was changed during this cleanup.
- Ruff on path_safety.py and test_sqlite_uri.py passed. Seven other modified source files compared to ef2ff663 had 0 added findings and 0 F401/F821/F841. The focused run started before mechanical import cleanup.
- Added raw Japanese characters in the diff and new test: 0. git diff --check passed.
- The exact fresh-interpreter command failed because importing src.path_safety first executes the existing src/__init__.py, which imports dataminer, then version_finder, which imports requests. All three imports already exist at the pinned base.
- An isolated stdlib-only execution of path_safety.py with Python -S passed. This diagnostic does not satisfy the required package import check.

## Exact failing command and output

    py -3.12 -c "import sys, src.path_safety; forbidden=('UnityPy','tkinter','src.gui','PIL','pystray','requests','cryptography'); loaded=[f for f in forbidden if any(m==f or m.startswith(f+'.') for m in sys.modules)]; assert not loaded, loaded; print('path_safety hygiene PASS')"

    Traceback (most recent call last):
      File "<string>", line 1, in <module>
    AssertionError: ['requests']

## Disposition

The package-level eager import is outside the authorized mechanical cleanup scope. Smart Agent review is needed for this gate. Version/doc sync, UnityPy and GUI import gates, compileall, and full discovery were not run. No source branch was pushed.
