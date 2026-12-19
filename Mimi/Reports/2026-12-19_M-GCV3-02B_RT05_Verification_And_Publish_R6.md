# M-GCV3-02B RT-05 verification and publish R6

**PASS.** Native Windows smoke and all held-command checks passed. The 16-file source commit was pushed to the requested feature branch.

## Preconditions and reused verification

- Source branch `feat/m-gcv3-02b-rt05-workpack-binding`, base `b019677323e2e5efa4d103ea4a2a92cf0f74c55f`.
- All 16 working-tree SHA-256 values matched the R5 ledger before and after smoke. The index was initially empty.
- Ruff exit 0 and pytest 236 passed were reused from [R5](https://github.com/ImaterialC/A/blob/37af92207d7e197d1cf731b773cb5bd2f6fdc636/Mimi/Reports/2026-12-19_M-GCV3-02B_RT05_Verification_And_Publish_R5.md) on the identical 16-file ledger. Neither was rerun.
- The pinned glossary blob `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b:docs/glossary/glossary.json` was extracted with binary-safe `git cat-file blob`. SHA-256 matched `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`.

## Native Windows smoke

The disposable directory contained the workspace DB, synthetic TL rules, reports, workpacks and JSON config. `PYTHONDONTWRITEBYTECODE=1`, `MIMI_REPORTS_DIR` and `MIMI_WORKPACK_DIR` were set. Both `env-init` and `split` used `--config`.

- `py -3.12 -m mimi ... extract` exited 0 with valid JSON. 31 tables, 74,649 entries, 465 units and 1,112 reserved naming entries.
- `env-init` exited 0. Workspace DB SHA-256 before and after was `d0a761efbd398e6df1314c1110f68197e1c32e31b403c20fe152e7abdeb04f2e`. Only `01-xunity-syntax.md` was copied. `SNAPSHOT_META.json` was present; full glossary and character voices files were absent.
- `split --category Character --limit 20` exited 0 with generation `g0001`, 6 packs and 20 representative entries. All six bindings were 64 lowercase hex characters. Of 1,112 reserved IDs, zero appeared in pack entries or database item IDs and linked entries. Database items contained 50 distinct IDs including linked entries.
- Under `v3-safe-external-1`, each of `index-tl`, `sync-edits`, `seed`, `import`, `validate`, `approve`, `export`, `effective-map`, `audit`, `run` and `finish` exited 4 with JSON `GLOSSARY_PROFILE_ERROR`. A separate `index-tl` invocation against an absent workspace also exited 4 with that error and created neither the DB nor its parent.

## Postchecks

- MasterDB SHA-256 remained `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`, with zero sidecars before and after.
- The source `reports/` directory snapshot, all 16 file hashes and the ZIP hash and timestamp matched the baseline. The disposable directory was deleted.
- The ZIP remained untracked and unstaged. No source files were edited during R6.

## Source publication

- Pushed branch `feat/m-gcv3-02b-rt05-workpack-binding`.
- Commit `14bff7de6bbda366dca0a9ef22c1c1db7766f678`.
- Tree `09ad228e371c1271f895948043af9d9f4f3f0b55`.
- Staged exactly 14 modified and 2 added paths. Remote branch SHA matched the commit. Final `git status --short --untracked-files=all` showed only `?? Leave-it-to-Mimi.zip`.

`git diff --stat b019677323e2e5efa4d103ea4a2a92cf0f74c55f..HEAD`

```text
README.md                                          |    2 +-
 src/mimi/cli.py                                    |  143 ++-
 src/mimi/db/__init__.py                            |    4 +-
 src/mimi/db/store.py                               |   16 +
 src/mimi/extract/__init__.py                       |   10 +
 src/mimi/extract/glossary_sync.py                  |  237 ++++-
 src/mimi/runner/backends.py                        |    9 +-
 src/mimi/runner/pipeline.py                        |  199 +++-
 src/mimi/workpack/__init__.py                      |   40 +
 src/mimi/workpack/binding.py                       |  332 ++++++
 src/mimi/workpack/env_builder.py                   |  153 ++-
 src/mimi/workpack/importer.py                      |  821 ++++++++++++---
 src/mimi/workpack/splitter.py                      |  966 +++++++++++++-----
 src/mimi/workpack/validator.py                     |   99 +-
 tests/test_glossary_profile_and_readonly.py        |  150 ++-
 ...workpack_rt05_snapshot_binding_and_antidrift.py | 1068 ++++++++++++++++++++
 16 files changed, 3757 insertions(+), 492 deletions(-)
```

No PR or merge was created.
