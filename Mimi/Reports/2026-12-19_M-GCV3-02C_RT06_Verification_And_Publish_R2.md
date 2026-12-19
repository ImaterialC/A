# M-GCV3-02C RT-06 verification and publish R2

## Outcome

All requested gates passed. [Source commit](https://github.com/ImaterialC/Leave-it-to-Mimi/commit/6f1d19c80d760f91be87f29e622c19b8c359ca73) was pushed to `origin/feat/m-gcv3-02c-rt06-gate5-rhs-scanner`. No PR or merge was created.

- Base `ad7151e6203d4c46a6d4530e444564b58e350afc`
- HEAD `6f1d19c80d760f91be87f29e622c19b8c359ca73`
- Tree `3888ced7ffd9b4eb38685510b2b2874c1f2b5366`
- Upstream HEAD `6f1d19c80d760f91be87f29e622c19b8c359ca73`
- Commit message `M-GCV3-02C: add v3 Gate 5 AvoidRule enforcement, warning acknowledgement, shared RHS/tag-nesting scanner, and offline v3 CLI commands`

## Startup correction

Removed the eager exporter import and the two exports from `src/mimi/xuat/__init__.py`. Source callers import the validation exceptions directly from `mimi.xuat.exporter`, as with `ExportConflictError`.

```diff
-from .exporter import ExportValidationError, ExportValidationViolation
-    "ExportValidationError",
-    "ExportValidationViolation",
```

`py -3.12 -m mimi --help` exited 0. `py -3.12 -m ruff check --no-cache src` exited 0.

## Native Windows smoke

The read-only MasterDB SHA-256 was `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`. The glossary was extracted with binary-safe `git cat-file blob` from `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b:docs/glossary/glossary.json` and matched `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`.

| Operation | Exit | Result |
| --- | ---: | --- |
| extract | 0 | 74,649 entries, 31 tables, 465 units |
| env-init | 0 | Workspace SHA-256 unchanged |
| split --category Character --limit 5 | 0 | g0001, 5 entries, 2 bound workpacks |
| import --promote-clean --latest-generation | 0 | 5 passed |
| validate | 0 | 5 passed |
| approve --ack-warnings | 0 | 5 approved, 0 warnings required acknowledgement |
| v3 audit, live read-only PriconneRe-TL | 0 | 1,818 files, 220,235 entries |
| standalone v3 audit, absent workspace | 0 | No DB or parent directory created |

The synthetic environment root contained `.agent/rules/01-xunity-syntax.md`. Workpack responses used the generated IDs and binding hashes. `glossary_terms` remained 0. The workspace SHA-256 before and after live audit was `79fd3c39f805078b32a780c6fec64d0745fbdb44b849813244d2a360b75a6790`.

Audit findings by severity were 9,667 ERROR, 2,460 WARNING and 3,324 INFO. Selected categories follow.

| Category | ERROR | WARNING | INFO |
| --- | ---: | ---: | ---: |
| UNBALANCED_TAGS | 90 | 0 | 0 |
| XU003_TOKEN_LEAK | 0 | 0 | 0 |
| TL_NOTE_LEAK | 5 | 0 | 0 |
| GLOSSARY_VIOLATION | 1,705 | 2,276 | 1 |

27 unbalanced-tag previews contained gradients. Sample inspection found actual unclosed tags or malformed color values, with no apparent dual-color false-positive explosion. Audit exit 0 indicates a successful scan, not a clean corpus.

## Held commands

All seven commands under `v3-safe-external-1` returned `GLOSSARY_PROFILE_ERROR` before workspace mutation.

| Command | Exit |
| --- | ---: |
| index-tl | 4 |
| seed | 4 |
| sync-edits | 4 |
| export --dry-run | 4 |
| effective-map | 4 |
| run --backend prepare | 4 |
| finish | 4 |

The absent-workspace index-tl probe also returned 4 and created no DB or parent directory.

## Tests and lint

`py -3.12 -m ruff check --no-cache src tests` exited 0. `py -3.12 -m pytest -q -ra` exited 0 with 260 passed, no skips or failures. The focused RT-06 file passed 28 cases.

Coverage includes Contract §5 scanning and TL Note vectors, per-entry AvoidRule isolation, minimal entries, dual-color NGUI and rub nesting, acknowledgement and drift, forged metadata rejection, stale acknowledgement cleanup, APPROVED preservation, export validation and pattern guards, strict UTF-8 sync, and read-only audit. The held list was reduced to seven commands while v2 approval coverage remains.

The first full run exposed a missing synthetic guardrail and an environment override in an existing RT-05 test. The fixture was corrected and that test now isolates its workpack environment override. The final full run passed.

## Postchecks

- MasterDB SHA-256 unchanged, zero SQLite sidecars.
- All 6 files in the source `reports/` directory unchanged.
- Locked files unchanged, zero `_legacy` literals in repository files.
- Untracked `Leave-it-to-Mimi.zip` remained unstaged and unchanged at SHA-256 `07af5dcea71c95565afdadef086bbdea165ef2654d490cbf2cf4dee4ba858d08`.
- Disposable directory removed.
- Final `git status --short --untracked-files=all` contained only `?? Leave-it-to-Mimi.zip`.

## Diff stat

```text
 README.md                                          |   2 +-
 src/mimi/audit/auditor.py                          | 234 ++++++--
 src/mimi/audit/reporter.py                         |  18 +-
 src/mimi/cli.py                                    | 296 ++++++----
 src/mimi/extract/__init__.py                       |  66 +--
 src/mimi/extract/glossary_sync.py                  |  64 ++-
 src/mimi/runner/pipeline.py                        |   8 +-
 src/mimi/workpack/__init__.py                      | 108 ++--
 src/mimi/workpack/env_builder.py                   |   9 +-
 src/mimi/workpack/importer.py                      |  29 +-
 src/mimi/workpack/validator.py                     | 625 ++++++++++++++++++++-
 src/mimi/workpack/warning_review.py                | 320 +++++++++++
 src/mimi/xuat/__init__.py                          |  22 +
 src/mimi/xuat/exporter.py                          | 192 ++++++-
 src/mimi/xuat/indexer.py                           |  36 +-
 src/mimi/xuat/rhs_scanner.py                       | 274 +++++++++
 src/mimi/xuat/seeder.py                            |  26 +
 tests/conftest.py                                  |  60 ++
 tests/test_glossary_profile_and_readonly.py        |   4 -
 tests/test_rt06_gate5.py                           | 229 ++++++++
 ...workpack_rt05_snapshot_binding_and_antidrift.py |   3 +-
 21 files changed, 2270 insertions(+), 355 deletions(-)
```

## Final SHA-256 ledger

These hashes cover committed Git blob bytes at HEAD. Git line-ending normalization accounts for differences from some Windows working-tree hashes.

| Path | SHA-256 |
| --- | --- |
| `README.md` | `5e93057dfcb8726bdadfc653e1e29107ad2b6a0e35ce3f8c04a7ffd7191f969b` |
| `src/mimi/audit/auditor.py` | `dcd497c0095278a25648b3aff424566ae0b54a7ac3596cfb10e89f20be442004` |
| `src/mimi/audit/reporter.py` | `34356a61ee50be1398ddab5473c9e3e0535ace8b69561407dff832302803cd9a` |
| `src/mimi/cli.py` | `74ac7974c2c36ccd9e48282bbbc0f325cf031cea147987e4daabeddb4944e781` |
| `src/mimi/extract/__init__.py` | `2d5bb93646254f6555feca5c9072c3ad8fd168c0c0e23298c76304cbfc7842e1` |
| `src/mimi/extract/glossary_sync.py` | `c6373d7b3d70a368e8d59ff599e8aaf40493795d6041f1de212f1f619ec295a4` |
| `src/mimi/runner/pipeline.py` | `d08db95b6d2574bf8ba363d04f4e831bfbac85b9fcc49d0d17bbd0aaceca493c` |
| `src/mimi/workpack/__init__.py` | `cb778b792dd8b139b611941890d4f3d801c5de60fceb40aea3c9c9332583c2dd` |
| `src/mimi/workpack/env_builder.py` | `b1e662dae4a9f7c0b742987804d3b3a1a255cb7f8bf92dd2529bf103348c4eec` |
| `src/mimi/workpack/importer.py` | `f6d2e17cfd3d8ece648908dc778a473116712952bc6ce7b547b2f074dd729621` |
| `src/mimi/workpack/validator.py` | `6a76fa1d32bf823322433d0b23f48ba216b2473c204c13dad85fe7d7a53f4367` |
| `src/mimi/workpack/warning_review.py` | `79e3e8ce68511bbaf5faea57f2f0ee85d7e1b52bd811de91e77b3fb090e893a5` |
| `src/mimi/xuat/__init__.py` | `3b15bd770befdfdeca1079ebfb307c1053c7e05e076271658930bcb49b80cad6` |
| `src/mimi/xuat/exporter.py` | `0ab879f234a19cf14411980ff514942e63c1461d836f6fac16668d130cb2755d` |
| `src/mimi/xuat/indexer.py` | `1ccaa242e4570c19713803e40011de1052a6ddfbe7ea9be2ea479e5e25ea1ae1` |
| `src/mimi/xuat/rhs_scanner.py` | `7f55c38bd379c6dc3c54c7c19719db7a1e602d60c596a9f326e08962cfd03a57` |
| `src/mimi/xuat/seeder.py` | `0b5f7bce737f9464e8be5de3657cb6fa95f4ceb09d4612421d9c1100c01a92de` |
| `tests/conftest.py` | `0c710e32e3cbda31c57c74077cf7576178f2483ea4cc0dd2503ddc70a88b6c8e` |
| `tests/test_glossary_profile_and_readonly.py` | `edea6fc7e0c1dd6d536fb39293263987482fbed60c02a0db443381a6e600a102` |
| `tests/test_rt06_gate5.py` | `814daea33d0f61a420fb3b0a29b1b982f84075189cf4c1e72d0b5fb31aba59c8` |
| `tests/test_workpack_rt05_snapshot_binding_and_antidrift.py` | `c954001f846bb3fccbb22323d0e1a5c029114962d1a3e2139198dff49aea7722` |

