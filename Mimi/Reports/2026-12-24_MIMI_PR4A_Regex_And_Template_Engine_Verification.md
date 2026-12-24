# Mimi PR 4A regex and template engine verification

Date: 2026-12-24

## Result

**PASS.** Source branch `feat/kyouka-v3-regex-templates-p4a` was pushed to `origin` at `e98b0bae753b6eca861cc53dfa51db3d94b35aa1`. Base `3aa97757bd7a3a1fb164e347303cbff766fd40ac`. Verification started at `0f41e64843d058ddb50a519623d15e2bdb956392`.

The commit adds UTF-8 Base64 stdin decoding to `verify_dotnet_regex()`, the PR 4A regression suite, and a trivial B023 closure binding fix in `patterns.py`. The pre-existing local `config/default_config.json` change remains unstaged and untouched. No PR was opened or merged.

## Disposable live workflow

All writable paths were redirected inside Python `tempfile.TemporaryDirectory()`. Live inputs were copied before use. The staged effective-map comparison used the same empty temporary translation tree with two exports from the same workspace, first with no pattern rules and then with all configured rules. No apply was run.

| Gate | Result |
| --- | --- |
| Extraction | 256 configured tables, 253 processed, 186,875 entries, 1,846 quarantined |
| Materialize names | 1,111 names, 5,879 shadow names, 13 deferred manual-review keys |
| Import Global | 30,937 PK imports, 30,772 propagated siblings, 54 technical-error skips |
| Pattern preflight | 47/47 active, 0 disabled, 12,783 covered entry IDs, 12,783 pattern-covered |
| Stage without rules | 398 files, 17,541 entries |
| Stage with rules | 398 files, 15,469 entries, 0 codec skips, 0 conflicting duplicates |
| Template regex | 25 emitted rows, 0 duplicate section headers |
| PowerShell .NET compile | 47/47 configured rules and 25/25 emitted template patterns passed |
| Effective map | 17,516 keys before, 15,397 after, 2,119 covered by regex, 0 removed, 0 value changes, 0 managed regexes blocked |

The earlier report measured a separate comparison against the existing translation tree, which had 6,096 removals and 4 blocked managed regexes. The clean result above applies to the requested staged no-rules versus all-rules comparison. It does not establish that applying to the existing tree is safe.

## Static and regression gates

- Scoped `py -3.12 -m ruff check --no-cache` on 12 PR 4A Python files passed with 0 errors.
- `py -3.12 -m pytest -q --tb=short --ignore=tests/archive` passed 132 tests, with 0 skipped.
- `git diff --cached --check 3aa97757bd7a3a1fb164e347303cbff766fd40ac` passed on the staged PR 4A diff.
- Python ran with `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1` and `PYTEST_ADDOPTS=-p no:cacheprovider`. The focused test checks the Japanese `mission_main_quest_clear` pattern and rejects an invalid .NET pattern.

## Preservation

Before/after SHA-256 fingerprints matched for both Global DBs, the derived DB and provenance JSON, the glossary tree (14 files), repo `out/xuat` (399 files), `reports` (12 files), `data/mimi.db`, and the local config. Tree fingerprints include relative names and file hashes. All protected paths remained unchanged.
