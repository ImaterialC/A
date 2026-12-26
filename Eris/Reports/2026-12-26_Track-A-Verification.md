# Track A verification report

**Date:** 2026-12-26  
**Implementation base:** Eris `98eeddefe2bc4de9022504d8267b488aedfb2a1a`  
**Plan:** [Rev 3](../Plans/2026-12-25_MasterDB-Hash-Rotation-Plan.md)  
**Implementation worktree:** `D:\Eris-TrackA`, branch `feat/track-a-masterdb`. Source edits are present there and remain uncommitted.

## Summary

The compiler suite passed after correcting the generated fixture assertions. The two pinned live replays met the candidate recall and independently checkable ownership targets. The Python-generated contract pack passed validation and includes both required rotated composite aliases.

The full three-way runtime and installer contract is **not verified**. This Windows environment has no CMake or CTest executable. The implementation adds store assertions for both aliases, but they have not compiled or run. Patcher CI and the 327/328 device gates were not run.

## Pinned replay results

The three local SQLite inputs matched the snapshot SHA-256 values documented in Rev 3.

| Snapshot | File SHA-256 verified | JP-bearing candidates | Accepted owners | Active aliases | Ambiguous hashes withheld | Extracted logical tables / cells |
|---|---|---:|---:|---:|---:|---:|
| `6203db99` (N only) | `6c474f9878dfe62a3a883b11eb8c73a34c2d40f0ac83511bed11577006b62355` | 376/376 | 372 | 372 | 4 | 368 / 215,245 |
| `7e7640cb` (N and N+1) | `af8f202d54d02014fc7bd914cf40fdb8e2799b12f0a99a28461106d5dcece709` | 376/376 | 372 | 744 | 8 | 368 / 217,063 |
| `bf142690` seed | `a6a91f783e271483956a05ca172b063e716215ee38d0e4f8beb6a5ecd928fe84` | Catalog source | 376 generated entries | — | — | — |

Both snapshots retained four indistinguishable logical-name pairs, with their physical hashes quarantined. The extractor reported 9 unresolved JP hashes in the single-generation DB and 20 in December. These include physical tables outside the catalog's named coverage, so they are not equivalent to the candidate miss count. No missing projected columns were reported. The replay confirms recall and alias counts, but it does not prove 372 independently correct N labels: that comparison still needs a separate PK-aligned oracle run as specified by Rev 3.

## Commands and outcomes

- `python -m pip install -e "./compiler[dev]"` completed.
- `pytest compiler/tests -v` passed, 13 passed. The first run failed on overstrict fixture count expectations. Fixture expectations were corrected to assert the two contract aliases required by Rev 3, and the suite then passed.
- `python -m eris_compiler.contract_fixture --out %TEMP%\eris-track-a-contract --schema docs/specs/eris-pack.schema.json` passed. The resulting unpacked pack contains both `fixture_pair` mappings and a translated `7_9/2` value of `Pecorine` in `master.json`.
- The follow-up `cmake -S runtime ...`, build and CTest commands could not start because `cmake` and `ctest` are not installed or on PATH. No C++ compilation result is available.
- A Python AST parse of all eight changed compiler modules passed. `git diff --check` identified a trailing blank line in `contract_fixture.py`, which should be cleaned with formatting chores.

The runtime contract test now checks the overlay entries for both fixture hashes, their logical name and composite flag, and calls `TranslateMasterDB` for each. Those assertions remain unexecuted until a host C++ toolchain is available. Patcher's `three-way-pack-contract` installer leg was not run.

## Remaining verification

1. Run `runtime` host tests with ASan/UBSan on Linux or another machine with CMake and a C++ compiler. Confirm both direct unpack and installed-pack paths reach the assertions in `test_translation_store.cpp`.
2. Dispatch Patcher CI with `upload_patched_xapk=false` against a commit containing these source changes. Confirm `three-way-pack-contract` on that exact SHA.
3. Run the independent PK-aligned N ownership oracle and the exact N+1 signature comparison. Check candidate hash lists against the four/eight expected ambiguity exclusions.
4. Exercise schema evolution, single-generation decoys, alias ownership, fetch/cache error separation, key conflicts and SQL parser edge cases with focused new tests. The current compiler suite has only 13 existing tests and does not cover most Track A matcher cases.
5. Update `docs/specs/translation-pack-format.md` and `compiler/README.md`, then run Runtime CI's NDK r27c builds and 327/328 device checks when available.

## Material limitations

- No production compiler build against the live snapshots was performed. Replay used `extract_master_details` and reports translated JP cells before matching against the translation corpus.
- The contract fixture currently guarantees the `fixture_pair` aliases. Other synthetic control pairs can be withheld by the overlap guard, so this fixture does not demonstrate six deterministic aliases or the full evolution matrix.
- Source changes have not been committed or pushed to Eris. No Eris CI result exists for this worktree.
