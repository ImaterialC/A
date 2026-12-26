# Track A · MasterDB implementation handoff · 2026-12-26

[Approved Rev 3](../Plans/2026-12-25_MasterDB-Hash-Rotation-Plan.md) · [Eris baseline](https://github.com/ImaterialC/Eris/tree/98eeddefe2bc4de9022504d8267b488aedfb2a1a)

## Changes

Source remains uncommitted in `D:\Eris-TrackA` on `feat/track-a-masterdb`. Include both new files when staging. The original checkout is untouched.

- `compiler/data/master_anchors.json` and `compiler/eris_compiler/master_deobfuscator.py` add 376 hashed seed entries generated from bf142690, refresh, physical ownership scoring, overlap controls and conflict suppression. Typed row multisets use sorted tokens with repeats. Column comparisons stream SHA-256 signatures.
- `extractors.py`, `cli.py`, `config.py`, `packager.py` and `builders/master.py` carry active aliases separately from logical cells, preserve dump compatibility and report extraction diagnostics. `validator.py` checks optional core overlays. `contract_fixture.py` generates rotated composite tables and checks alias identity and counts.
- `runtime/src/core/text_utils.{h,cpp}` adds `ExtractTableNameFromSql`. `runtime/src/hooks/db_hook.cpp` replaces or clears query state and bounds warnings.

## Test Focus

- Reproduce the seed and replay 6203db99 and 7e7640cb. Require 376 candidates, 372 independently correct N owners, 372 / 744 aliases and 4 / 8 ambiguous hashes withheld. These are targets. Check evolved siblings, single-generation decoys, non-PK keys, conflicting slots, supplemental evidence, fetch failures and legacy dumps.
- Cover malformed, duplicate, misplaced and conflicting overlays. Check six fixture aliases, four logical tables and 25 cells. In `test_translation_store.cpp` exercise both composite aliases through `contractStore` after unpack and installation. Preserve the standalone size assertion. Cover SQL decoys, malformed input, all packaged SELECTs and hook reuse.

## Remaining Chores

One Python AST syntax check passed across eight files. No tests, C++ compilation, lint, formatting, source docs, hosted CI, production replay or device verification performed. Add compiler and host tests, update the pack spec and compiler README, run Pack and Runtime CI and manually dispatch Patcher CI with `upload_patched_xapk=false` for `three-way-pack-contract`. Complete the live pack and 327/328 device gates in Rev 3 before promotion.
