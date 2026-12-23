# Mimi PR 1 verification

**PASS** — `feat/kyouka-v3-and-bossdesc-p1` at `8971c31ee6aaff6f0d22d426f8be55c7e71da669`, based on `83cabe788240e922f964033a53357e22e12e0e93`. Implementation handoff `245ab7020fa0e9be636433d21e100197389b415f`.

## Disposable live verification

Copied the derived DB, provenance sidecar, Global EN DB and glossary into `tempfile.TemporaryDirectory()`. Originals remained read-only. The derived DB contained 380 physical tables. Schema v3 extraction processed 74 tables, extracted 132,060 entries and found 467 units. Adapter schema version 3, preserved optional tables `[]`, no extraction warnings.

| Metric | Result |
|---|---:|
| `enemy_parameter.name_jp` Global PK lookup hits | 5,540 |
| `tower_enemy_parameter.name` Global PK lookup hits | 2,211 |
| Shadow materialized entry rows | 5,879 |
| Audit unique Shadow names translated | 378 / 378 |
| Global PK candidates / imported PK / propagated siblings | 22,800 / 20,252 / 18,988 |
| Staged files / exported entries | 390 / 13,701 |
| `Enemies.txt` slot literals `１` / `２` / `３` / `４` | 51 / 31 / 16 / 5 |
| Raw `{0}` lines / duplicate headers | 0 / 0 |
| Audit expanded source literals / unmapped templates | 38 / 0 |
| Audit cross-file conflicts / character ceiling | 0 / 2,000 |

PK lookup hits precede quality and protection filters. Shadow materialization counts written rows, including repeated names. The audit counts unique names. Staged export had zero codec skips or duplicate conflicts.

## Commands and outcomes

| Check | Exit |
|---|---:|
| Disposable live sync and staged export | 0 |
| `mimi --config <temporary-config> --json audit-boss-coverage --out-dir <temporary-dir>` | 0 |
| `py -3.12 -m ruff check --no-cache <PR 1 Python files>` | 0 |
| `py -3.12 -m ruff check --no-cache .` | 1 |
| `py -3.12 -m pytest -q --tb=short --ignore=tests/archive` | 0 |

Pytest passed 102 tests. Repository-wide Ruff reported 28 existing findings outside the touched files, including archived tests. No repository-wide cleanup was performed. Checks used `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1` and `PYTEST_ADDOPTS=-p no:cacheprovider`.

Added the two regression suites and corrected two existing trivial lint findings in touched source files. No production-logic fix was needed. Only the feature branch was pushed. No PR was opened or merged.
