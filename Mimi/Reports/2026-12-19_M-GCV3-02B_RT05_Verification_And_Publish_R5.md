# M-GCV3-02B RT-05 verification R5

**Stopped at native env-init. Source commit and push withheld.** The prescribed invocation failed with exit 2 because the CLI does not accept `--workpack-dir`. The CLI configuration exposes `MIMI_WORKPACK_DIR`; no retry was performed after the stop condition.

## Preconditions and lint edits

Branch `feat/m-gcv3-02b-rt05-workpack-binding` and HEAD `b019677323e2e5efa4d103ea4a2a92cf0f74c55f` matched. All 16 pre-edit hashes matched, the index was empty, and the working tree contained exactly 14 modified paths, two untracked source paths and the pre-existing ZIP.

```diff
-        for t_eid, owners in target_owners.items():
+        for _t_eid, owners in target_owners.items():
-from mimi.config import GLOSSARY_PROFILE_V2, GLOSSARY_PROFILE_V3, SplitConfig, load_config, repo_root
+from mimi.config import GLOSSARY_PROFILE_V3, SplitConfig, load_config, repo_root
```

The loop body uses only `owners`. Both edited files retained UTF-8/LF and the 16 files contain zero `_legacy` literals.

## SHA-256 ledger

| Path | Final SHA-256 |
| --- | --- |
| `README.md` | `44d04b8a0f496a0ee9846422972a94c979ebb9021c7e9cbef75c5807dbf472fc` |
| `src/mimi/cli.py` | `fcbe64dfa68206eeea5c1ff49b5a0020589d166594aaed1bc26e6353dc04f54e` |
| `src/mimi/db/__init__.py` | `ebed4b64979a1d863840f5658056f1daf8816a1e1017a7d20bdf66752b95a3eb` |
| `src/mimi/db/store.py` | `68897997a5ff059eaa63fc768d69c6622ab42298a1ce5b5e5f61f201b6dcad38` |
| `src/mimi/extract/__init__.py` | `7a8a07512a99114b9bd1021cf19ba13247ec2af66bbeb4a2adf6a39176e8f3c5` |
| `src/mimi/extract/glossary_sync.py` | `20cab71c5eb2fc47c28d45d084298b535b90edca2ee999ea31ff7a50bdee49a8` |
| `src/mimi/runner/backends.py` | `c64c3fc7bebafe8bd6105a722c14b5d6d0147553158d1d3908cf6722a770b708` |
| `src/mimi/runner/pipeline.py` | `3a00a171f968f7e841ab41f4384acd62a386b9a43847e104c4c8b1b9178ced48` |
| `src/mimi/workpack/__init__.py` | `9c4582c4029a137f6b346753a0a629add77ca0b1db4a9747312f3f74ace25e93` |
| `src/mimi/workpack/binding.py` | `170f06815d60642ed0b92bbdd857698b4c5e74f63392c7b23e801975925b053c` |
| `src/mimi/workpack/env_builder.py` | `82b1a6053b23e31a9ccbbfb6edb26001d7d922da712bba24e4b52e971bc7c338` |
| `src/mimi/workpack/splitter.py` | `0a13ce597178becfb9956fb17bc7782f5c36a06cee5002d7b5954febfa14dd18` |
| `src/mimi/workpack/validator.py` | `936ffcc204748f3214dab3ca3bafd2f5383d0bfd13331b0a861b290542ffc741` |
| `tests/test_glossary_profile_and_readonly.py` | `96ffc949bf1b96975ce2a04ee650597ce3f0e351733ae705cd28dff35efc7c55` |
| `src/mimi/workpack/importer.py` | `82125555781f19f0f5048ba18d8cbb3605f4e996e838d3dea1058e8dbad12558` |
| `tests/test_workpack_rt05_snapshot_binding_and_antidrift.py` | `426bc2e2a3e8ec93b4fe754ae3f4f1db9c090a81c934db0a8d9b716995e67ac9` |

## Verification

- `py -3.12 -m ruff check --no-cache src tests` passed, exit 0.
- `py -3.12 -m pytest -q -ra` passed, exit 0, 236 passed in 20.68 s.
- The pinned glossary blob SHA-256 matched `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`.
- Native Windows extract exited 0 with valid JSON, 31 tables and 74,649 extracted entries. It reported 1,112 reserved naming entries.
- The disposable workspace DB SHA-256 before and after the failed env-init was `ef4a3b8072345a8b608081549afda32de30e603f756ae1c0f4ed9706a30c088e`.
- Native env-init was invoked with `--workpack-dir <tmp_dir>\workpacks` and exited 2. Its stderr ended with the following.

```text
mimi: error: unrecognized arguments: --workpack-dir <tmp_dir>\workpacks
```

Split and its binding checks were not run. The 11 held commands and absent-workspace check were not run. Snapshot output checks remain unverified.

## Postchecks and publication

MasterDB SHA-256 remained `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`, with zero WAL, SHM or journal sidecars. The source `reports/` snapshot and all 14 read-only file hashes were unchanged. All 16 final hashes matched the ledger. The ZIP remained untracked and unstaged. The disposable directory was removed.

No source commit or push was made. A pushed source SHA, tree SHA and commit diff stat are unavailable. The source working tree retains the two authorized edits.

