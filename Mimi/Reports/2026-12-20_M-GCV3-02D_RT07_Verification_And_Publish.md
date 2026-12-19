# M-GCV3-02D / RT-07 verification and publication

## Result

Verified on native Windows with Python 3.12. Ruff passed and the full pytest suite passed with 276 passed, 0 failed, 0 skipped. The verified source commit was pushed to the requested feature branch. No pull request or merge was made.

- Base `08f16899ad681ca18bef1316a548a7f4845e8ce1`
- Branch `feat/m-gcv3-02d-rt07-shared-keys-recovery-simulator`
- Commit `ef8f5f6b1a28fa2e4eda6c14e768197707876da1`
- Tree `97fd38f8405d1902568a18f6c75c9ca8affb8a56`

## Native smoke

The read-only MasterDB matched SHA-256 `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`. The binary-extracted pinned glossary from `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` matched `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`. The disposable TL copy contained the syntax rule and 18 real text files across root and subfolders. All write operations targeted the disposable copy and workspace.

| Command | Result |
| --- | --- |
| Six snapshot-bound commands with absent workspace | All exited 4 with GLOSSARY_PROFILE_ERROR, with no workspace creation |
| run, prepare, Items, limit 5 | Exit 0, 74,649 extracted entries, 31 tables, 465 units, one pack with four entries |
| index-tl | Exit 0, 12 files, 666 entries, 24 regexes, 80 malformed lines |
| seed | Exit 0, 74,342 candidates, 307 already translated, 0 newly seeded, all v3 skip counters 0 |
| finish | Exit 0, four imported and passed, two staged files and six entries, manifest valid |
| export dry-run and stage | Exit 0, two files and six entries |
| effective-map staged | Exit 0, 662 to 666 effective keys, four new keys, workspace database byte-identical |
| export apply | Exit 0, two files and six entries in the disposable copy |
| sync-edits | Exit 0, one file and one entry synchronized, zero blocked |
| undo list and latest force | Exit 0, one run, no pending interrupted runs, two managed files reverted |

The v3 workspace contained zero glossary_terms after prepare and finish. The smoke harness's final assertion attempted to read a file removed by undo and failed. An independent comparison confirmed all 18 original copied files were byte-identical to upstream and no managed text files remained. The program commands succeeded.

## Checks

- `py -3.12 -m ruff check --no-cache src` initially found one missing Mapping import. The mechanical import fix was applied.
- `py -3.12 -m ruff check --no-cache src tests` passed.
- `py -3.12 -m pytest -q -ra --tb=short` passed with 276 tests and no skips. Earlier runs exposed test fixture assumptions, which were corrected.
- The existing rapid-export regression in `tests/test_phase6_regressions.py` also needed a translated fixture row to exercise a real export after zero-mutation applies stopped creating runs. Assertions were retained.

## Postchecks

MasterDB hash and zero sidecars were unchanged. The upstream Git status fingerprint, all six report file hashes, and the untracked ZIP hash were unchanged. Locked paths and config were untouched. No prohibited literal matches were found in tracked files or the new test. The disposable directory was removed. The source working tree contained only the original untracked `Leave-it-to-Mimi.zip` after commit.

## Diff stat

```text
README.md                                          |   6 +-
 src/mimi/cli.py                                    | 290 +++++++--
 src/mimi/extract/glossary_sync.py                  |  10 +-
 src/mimi/extract/glossary_v3_candidates.py         | 158 ++++-
 src/mimi/runner/pipeline.py                        | 103 ++-
 src/mimi/workpack/env_builder.py                   |  10 +-
 src/mimi/workpack/validator.py                     |  24 +-
 src/mimi/workpack/warning_review.py                |  40 +-
 src/mimi/xuat/archiver.py                          | 713 ++++++++++++++++++---
 src/mimi/xuat/exporter.py                          | 310 +++++++--
 src/mimi/xuat/indexer.py                           | 240 ++++++-
 src/mimi/xuat/ownership.py                         | 222 ++++++-
 src/mimi/xuat/seeder.py                            | 136 +++-
 src/mimi/xuat/simulator.py                         |  72 ++-
 tests/test_glossary_profile_and_readonly.py        |  89 ++-
 tests/test_phase6_regressions.py                   |   6 +
 ...test_rt07_shared_keys_recovery_and_simulator.py | 373 +++++++++++
 17 files changed, 2429 insertions(+), 373 deletions(-)
```

## Final SHA-256 ledger

Working-tree file bytes at publication time.

| File | SHA-256 |
| --- | --- |
| `README.md` | `eac7716db5923cb50de9924a90d85c14e7cbb921909d91b61e6a98806f258715` |
| `src/mimi/cli.py` | `792765c981607ecb1350f9a198661c0fb2a1db26debd9169aee3cfa335b37121` |
| `src/mimi/extract/glossary_sync.py` | `c919a10cf92ac580120767da5756685197f70723097aa8194bebdbf97163f60c` |
| `src/mimi/extract/glossary_v3_candidates.py` | `816a71bdd66bbd99577cba3118456981bcb7bdfb00e433cce81a91303640eb1a` |
| `src/mimi/runner/pipeline.py` | `543dae501b71627b60ec9c39e0dd455e3beac594c8ff696d558481864b921602` |
| `src/mimi/workpack/env_builder.py` | `bf62eefddee2387d8589896e52e733a3fb49651758c52a77d4f520b59aff3310` |
| `src/mimi/workpack/validator.py` | `e0235469b60e2f6a80667d93858ad87495dcec17ed4d944b5021d1be7910579d` |
| `src/mimi/workpack/warning_review.py` | `06b51e15ef150578adc5c415fd1ccc5386889920e48a7c5679aa3eef3a5a88f5` |
| `src/mimi/xuat/archiver.py` | `45a16d889d670fdb34d3011232bfca00439259985514bcfe30534f752f338990` |
| `src/mimi/xuat/exporter.py` | `b2d58474253f9aee693c1c8cb38f480fbe16269361724c6ce8f193925c6f1706` |
| `src/mimi/xuat/indexer.py` | `15e711abf28b28d9d5de5b994d50ef8c52d8c30a21f7e530d48b277414b66615` |
| `src/mimi/xuat/ownership.py` | `bafa55391dc9c0771882eca453d95a25efcd0bd44432ed94de74b9e1d627f15e` |
| `src/mimi/xuat/seeder.py` | `fd85cadb10af38f6c22b6cf509b0705228eacecd0d4dcb464c092ba90410d21a` |
| `src/mimi/xuat/simulator.py` | `3b659f9910134ce940ed074a3b4f331be11a7e216043b9e8042a760161310f1f` |
| `tests/test_glossary_profile_and_readonly.py` | `86757ea7e7711b59252dacaa5702297d63eeee75358175ca7353d7d11655fb00` |
| `tests/test_phase6_regressions.py` | `893a663baba9a5f6425a6eab0195493875660aea1c07e84578eac11301f23880` |
| `tests/test_rt07_shared_keys_recovery_and_simulator.py` | `40296177bc6a14c615f38839521763463aeb21d7a8b94ac3c7b5c4050b021ed2` |

## Handoff

[HANDOFF: READY FOR TESTING & CHORES]

- Changes: Shared-key ownership, recovery, simulator, CLI and pipeline guards, README and regression tests.
- Test Focus: Shared-name conflicts, interrupted apply and undo, staged deletion parity, profile and digest guards, and the v3 command flow.
- Remaining Chores: No requested local checks remain. Remote CI was not checked.
