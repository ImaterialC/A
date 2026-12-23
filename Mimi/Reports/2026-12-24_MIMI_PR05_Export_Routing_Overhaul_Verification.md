# Mimi PR 0.5 — Export Routing and Indexing Verification

## Outcome

**Parity and tests PASS. Repository-wide Ruff FAIL.** Source changes remain uncommitted and unpushed because the full-pass condition was not met. No PR was opened or merged.

- Repository: ImaterialC/Leave-it-to-Mimi
- Branch: feat/export-routing-overhaul
- Base and current HEAD: 4eb752620a3c84baa13a59dd064bf4e812d77312
- Handoff: ImaterialC/A@1c584075438d369f571178b9e8967a011bfebf51
- Changed files: src/mimi/extract/relations.py, src/mimi/xuat/ownership.py, src/mimi/xuat/exporter.py, tests/test_export_routing_and_indexing.py
- Source commit SHA: none created

## Disposable real-DB comparison

Copied the workspace DB and skill state into a Python TemporaryDirectory. Exported the pinned base from a Git archive and compared it with the working tree using the same copied inputs. All outputs, migration, reset and edit operations were confined to temporary directories. The input DB contains 48 distinct source tables with entries within the 51-table baseline scope.

| Measure | Base | Working tree |
| --- | ---: | ---: |
| Literal key/value pairs | 20,635 | 20,635 |
| Compiled skill regex key/value pairs | 1,372 | 1,372 |
| Emitted files | 369 | 388 |
| Units/*.txt | 359 | 373 |
| Repeated section headers | present | 0 |

Set comparison found 0 dropped keys, 0 added keys and 0 altered values. Duplicate header checks covered every emitted file.

| File under 0_MasterDB | Base lines / headers | New lines / headers |
| --- | ---: | ---: |
| Furniture.txt | 3,253 / 812 | 1,633 / 2 |
| Z_Shared.txt | 1,999 / 372 | 37 / 7 |
| VoiceActors.txt | absent | 86 / 1 |
| Profiles.txt | absent | 273 / 5 |
| Locations.txt | absent | 86 / 1 |
| Skills_Shared.txt | absent | 233 / 3 |
| GuildHouse_Shared.txt | absent | 23 / 1 |

Furniture duplicate headers fell from 810 to 0 and Z_Shared duplicates from 353 to 0. Of 356 distinct active unit_background.unit_name keys, all 356 had SINGLE_UNIT ownership. 301 appeared in the emitted literal set under Units; 55 were absent from that set. GuildHouse_Shared contained 19 literal entries.

## Migration and recovery

- Old apply exported 22,007 entries across 369 files. New apply exported 22,007 across 388 files. Managed orphan calculation and pruning both returned 0.
- Staged effective-map simulation retained 20,635 keys with 0 additions, removals, value changes or blocked managed regexes.
- Cold bootstrap on a copied DB with translation/managed-file state cleared restored 35,529 ordinary records, skipped 1, verified 1,372 skills with 0 stale or skipped, and registered 388 files. A synthetic glossary view carried the copied snapshot hash for this isolated exercise.
- Undo restored the old tree exactly by comparison and reverted 388 managed-file records.
- After reapply, sync-edits checked 388 files, synced Profiles.txt, updated 5 entries and blocked 0 files.
- Focused regression coverage includes precedence, playable and special IDs, sparse units, dedicated routes, section guards, splitter SINGLE_UNIT ownership, cold bootstrap, sync and orphan pruning.

## Gates

Environment for pytest used PYTHONUTF8=1, PYTHONDONTWRITEBYTECODE=1 and PYTEST_ADDOPTS=-p no:cacheprovider.

| Command | Exit | Result |
| --- | ---: | --- |
| Disposable real-DB parity and recovery harness | 0 | PASS |
| py -3.12 -m pytest -q --tb=short --ignore=tests/archive (initial) | 0 | 74 passed |
| py -3.12 -m pytest -q --tb=short --ignore=tests/archive (final) | 0 | 93 passed |
| py -3.12 -m ruff check --no-cache src tests | 1 | 28 existing errors |
| Ruff on the four changed files | 0 | PASS |
| git diff --check | 0 | PASS |

The pinned base independently reported 39 Ruff errors. The remaining 28 are outside the authorized touched-file scope. Five are in src/mimi/glossary/catalog.py, src/mimi/glossary/placeholder.py, src/mimi/workpack/__init__.py, src/mimi/workpack/binding.py and src/mimi/workpack/warning_review.py. The other 23 are under tests/archive/v2v3_legacy. No unrelated files or lint configuration were changed.

## Remaining work

Resolve the pre-existing repository-wide Ruff failures under separate authorization, then rerun the required gates before committing and pushing the feature branch. No production-logic or parity mismatch was observed.
