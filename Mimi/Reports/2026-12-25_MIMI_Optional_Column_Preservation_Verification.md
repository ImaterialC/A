# MIMI-EXTRACT-001 optional column preservation verification

## Result

PASS. All six focused regression scenarios and the full test suite passed. The feature branch and no-fast-forward merge were pushed to origin.

## Git

- Base: `e4f8180ffda4140fbd9fa324ccd0cfa38c9064f3`
- Fix: `803d5acf1734d247505993f18edffe473449c19d`
- Regression commit and feature head: `f83a50c75f490e466afd765c6aae79ba7605f2b9`
- Main merge: `5b5bbf53f05a182536b444100dc958e3f93d9c32`
- Verified the fix was based on the specified base and changed only the four expected source files. Local checkout is on main. Both remote refs matched the pushed commits in `git ls-remote`.

## Regression coverage

Added six tests in `tests/test_kyouka_v3_provenance_and_pks.py` using disposable SQLite fixtures.

1. A missing optional column retains active entries, prior snapshot IDs and links while its surviving sibling advances.
2. Workpack splitting warns and skips the preserved column, and rejects a stale surviving entry with `snapshot_mismatch`.
3. Positional materialization context construction and field guards protect preserved names and exclude them from lookup indexes while a surviving name materializes.
4. A genuinely deleted row loses its surviving entry and link, then loses the preserved entry and link after the column returns.
5. Zero surviving fields preserve the table, and legacy provenance without the field guard parses to an empty tuple.
6. A missing context column does not block extraction of the surviving field.

## Gates

Environment: `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`, `PYTEST_ADDOPTS=-p no:cacheprovider`.

- `py -3.12 -m ruff check --no-cache tests/test_kyouka_v3_provenance_and_pks.py src/mimi/extract/extractor.py src/mimi/db/readonly_snapshot.py src/mimi/workpack/splitter.py src/mimi/workpack/materialize.py` passed with zero findings.
- `py -3.12 -m pytest -q --tb=short` passed with 257 passed in 89.94 seconds.
- `git diff --check` passed.

## Scope

No production source edits were needed during verification. Existing untracked files and live inputs were left untouched. Live database and job execution were not exercised, and no live-file hash comparison was performed.
