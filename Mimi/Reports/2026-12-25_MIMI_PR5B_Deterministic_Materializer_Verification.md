# Mimi PR 5B · Deterministic literal materializer verification

25 December 2026 · Source base `5c764ea0d4cfbb7ed20895ea5a40d737297c9c1b` · Branch [`feat/deterministic-literal-materializer-p5b`](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/feat/deterministic-literal-materializer-p5b) · Verified head `60d32ed57468f2a0cc253db0ea0fa62e3ab49fdd`

## Result

All requested PR 5B verification gates passed. The source candidate was committed and pushed to `origin/feat/deterministic-literal-materializer-p5b`, then merged and pushed to `origin/main` after the user clarified that green gates should complete the merge. No PR was opened. The pre-existing local `config/default_config.json` edit remains unstaged and untouched.

## Disposable 380-table workflow

Used one `tempfile.TemporaryDirectory()` workspace. Copied the live derived DB, its `cdb_master_provenance.json`, Global EN DB, Global JP reference DB, and glossary into the temporary root. Used `HEAD:config/default_config.json` with paths redirected into the temporary root. Cold `auto_sync()` extracted the 380 source tables; warm `auto_sync()` skipped extraction and had zero translation materialization churn.

| Check | Result |
|---|---:|
| Cold v4 names and shadows materialized | 7,730 |
| Cold deterministic literal materialized | 12,998 |
| Finite rows waiting for base | 7,712 |
| Warm names / shadows / finite materialized | 0 / 0 / 0 |
| Ordinary pending cold / warm | 107,883 / 107,883 |
| Staged files / exported entries | 405 / 27,861 |
| Codec skips / hard conflicts / duplicate section headers | 0 / 0 / 0 |
| Curated pattern sections emitted in `Z_Shared.txt` | 0 |
| Emitted regexes compiled by PowerShell .NET | 42 / 42 |
| Protected input/path fingerprints changed | 0 / 9 |

Selected staged file entry counts: `Enemies.txt` 1,351; `Items.txt` 2,071; `Equipment.txt` 1,041; `Missions.txt` 3,535; `StoryTitles.txt` 6,430; `Minigames.txt` 367; `Z_Shared.txt` 16. Export had 405 files total; all file counts reconciled exactly to 27,861 exported entries.

Fingerprint checks covered all five read-only input paths (the two DBs, provenance file, and glossary directory) plus repo-root `out/xuat`, `reports/`, `data/mimi.db`, and local `config/default_config.json`. All remained byte-identical. Every writable workflow path, including workspace DB, cache, reports, archive and staged export, was inside the disposable temporary directory.

## Candidate checks

- Scoped `py -3.12 -m ruff check --no-cache` over all modified/new PR 5B Python files: **passed, 0 errors**.
- `git diff --cached --check 5c764ea0d4cfbb7ed20895ea5a40d737297c9c1b`: **passed**.
- Clean temporary overlay with `HEAD:config/default_config.json`, `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`, and `PYTEST_ADDOPTS=-p no:cacheprovider`; command `py -3.12 -m pytest -q --tb=short --ignore=tests/archive`: **175 passed**.

The standing active pytest gate excludes retired v2/v3 modules under `tests/archive/`. No archived test files were changed.

## Source publication

- Source commit: `60d32ed57468f2a0cc253db0ea0fa62e3ab49fdd` (`feat(mimi): add deterministic literal materializer`).
- Pushed branch: [`origin/feat/deterministic-literal-materializer-p5b`](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/feat/deterministic-literal-materializer-p5b).
- Merge commit pushed to `origin/main`: `d3a794a39eac8b9bcbab96083187353d83dd0845`.
- Protected local `config/default_config.json` was excluded from staging and remains unchanged.
