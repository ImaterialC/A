# CDB 10071910 drift resilience verification

## Scope

Worktree `D:\Kyouka-cdb-10071910`, branch `fix/cdb-10071910-drift-resilience`, based on `d5e510d968f3f9c4a17d6c51fecc44d6119686df`. Changes remain local to the source worktree.

## Results

- Focused anchor-map and adapter pytest run with `-x -q` passed 61 tests and 14 subtests.
- Real derived DB builds for 10071800, 10071810 and 10071910 each validated with 380 tables and zero skipped tables. SHA-256 hashes of original and copied CDB inputs matched before and after each build. Builds used temporary directories and the default signature-skip setting.
- Full pytest run with `-x -q` stopped at the first failure. 918 passed, 6 skipped, 1 failed, 392 subtests passed.
- Failure occurred in `tests/test_story_sample_acceptance.py:616` for `0000011.unity3d`. Expected SHA-256 `4c6e682d9f09b996e769ce533e7443c1aef06c42fcf999f5cf0e2f1b63523494`, observed `28ca31611e36668589aa691633d51591d2e4338a40c14edf47c1559f9b148e73`. The external Story fixture did not match its pinned identity.
- Lint and subsequent checks remain unverified. No fixture was modified.

## Disposition

The requested CDB builds passed. Full-suite verification remains blocked by the Story fixture mismatch. Restore or select the pinned Story sample before resuming the full suite and lint. Source changes were not pushed or merged during verification.
