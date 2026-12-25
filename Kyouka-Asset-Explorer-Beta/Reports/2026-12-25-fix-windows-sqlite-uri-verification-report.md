# Windows SQLite URI verification

Verdict **FAIL**. No source commit or push. No version or ledger changes were made.

- Worktree `D:\Kyouka-Asset-Explorer-Beta-wt-sqlite-uri`, branch `fix/windows-sqlite-uri-extended-path`, HEAD and live origin/main `ef2ff663acd3c96d011829aa39386f44b18f6d2c`.
- Forbidden paths were clean. The primary checkout was inspected read-only and was clean. Existing unrelated changes in D:\A were preserved.
- No open PR for the branch was returned by the public API. Exact base-head checks succeeded on Windows and Ubuntu. The uncommitted changes have no CI head.
- All 12 requested suites ran on Windows with Python 3.12. 289 ran, 282 passed, 4 skipped, 1 failure and 2 errors.
- Real Windows extended-path SQLite opens across all callers, the multiprocess spawn race, and the Unicode/metacharacter output-path test each reported ok without skips.
- The malformed extended UNC input with an empty share was accepted by `_strip_windows_extended_prefix` because the remainder `/` is truthy. This is a production-logic defect requiring Smart Agent escalation.
- The mocked connection fixture also names its first argument `uri`, conflicting with the SQLite `uri=True` keyword. The hygiene test evaluates `match.group(0)` when the match is None.
- Per the mismatch rule, source work stopped. Ruff, import hygiene, zero-JP diff scan, version/doc sync, compileall, and full discovery remain unverified. No source commit was pushed.
- Command `py -3.12 -m unittest -v tests.test_sqlite_uri tests.test_path_safety tests.test_db_updater tests.test_coneshell_v3 tests.test_cdb_master_adapter tests.test_cdb_anchor_map tests.test_cdb_full_extract tests.test_delta_update tests.test_alias_catalog tests.test_intent_resolver tests.test_metadata_catalog tests.test_pipelined_dataminer` returned 1.

## Exact failure diagnostics

```text
======================================================================
ERROR: test_callers_pass_normalized_uri_to_sqlite3_connect_under_extended_resolve (tests.test_sqlite_uri.MockedExtendedPathCallerTests.test_callers_pass_normalized_uri_to_sqlite3_connect_under_extended_resolve)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Kyouka-Asset-Explorer-Beta-wt-sqlite-uri\tests\test_sqlite_uri.py", line 238, in test_callers_pass_normalized_uri_to_sqlite3_connect_under_extended_resolve
    validation = DatabaseUpdater.validate_database_file(db_path)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Kyouka-Asset-Explorer-Beta-wt-sqlite-uri\src\db_updater.py", line 570, in validate_database_file
    conn = sqlite3.connect(build_sqlite_file_uri(db_path, mode="ro"), uri=True)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Cornelia\AppData\Local\Programs\Python\Python312\Lib\unittest\mock.py", line 1139, in __call__
    return self._mock_call(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Cornelia\AppData\Local\Programs\Python\Python312\Lib\unittest\mock.py", line 1143, in _mock_call
    return self._execute_mock_call(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Cornelia\AppData\Local\Programs\Python\Python312\Lib\unittest\mock.py", line 1204, in _execute_mock_call
    result = effect(*args, **kwargs)
             ^^^^^^^^^^^^^^^^^^^^^^^
TypeError: MockedExtendedPathCallerTests.test_callers_pass_normalized_uri_to_sqlite3_connect_under_extended_resolve.<locals>._recording_connect() got multiple values for argument 'uri'

======================================================================
ERROR: test_zero_raw_japanese_characters_in_touched_zero_jp_files (tests.test_sqlite_uri.SqliteUriSourceHygieneTests.test_zero_raw_japanese_characters_in_touched_zero_jp_files)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Kyouka-Asset-Explorer-Beta-wt-sqlite-uri\tests\test_sqlite_uri.py", line 408, in test_zero_raw_japanese_characters_in_touched_zero_jp_files
    f"Unexpected raw Japanese character {match.group(0)!r} in {path}",
                                         ^^^^^^^^^^^
AttributeError: 'NoneType' object has no attribute 'group'

======================================================================
FAIL: test_supports_allowed_modes_and_rejects_invalid_inputs (tests.test_sqlite_uri.BuildSqliteFileUriUnitTests.test_supports_allowed_modes_and_rejects_invalid_inputs) (bad='\\\\?\\UNC\\server\\\\')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Kyouka-Asset-Explorer-Beta-wt-sqlite-uri\tests\test_sqlite_uri.py", line 195, in test_supports_allowed_modes_and_rejects_invalid_inputs
    with self.assertRaises(ValueError):
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: ValueError not raised

----------------------------------------------------------------------
Ran 289 tests in 171.707s

FAILED (failures=1, errors=2, skipped=4)
``n