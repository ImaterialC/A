# GLOSS-V4-01 verification — blocked at N-4

Source branch `feat/gloss-v4-01-shared-core` remains unpushed at follow-up commit `e09b84d0f945a05d09319b92b677a9027754444e` locally. Remote remains at `29304e69c204f3726dc2e341fb85eaefe042c1db`. No source push or second follow-up commit was made.

## Index gate

Both generator execution and `--check` succeeded, but the generated index still lists 69 Python files and contains zero `core/glossary_v4/` modules. The required count is 76, with all seven modules indexed. `indexed_paths()` in `tools/generate_symbol_index.py` uses `core.glob("*.py")`, which excludes nested packages. Its indexed pathspecs also exclude them. The requested index-only commit cannot produce the required result with this generator. A generator change needs separate scope authorization. No manual edits were made to the generated index.

## Verification

- Follow-up commit `e09b84d0f945a05d09319b92b677a902c1db` contains the four CI pins, architecture ownership row and two additional focused tests. Initial implementation is `29304e69c204f3726dc2e341fb85eaefe042c1db`.
- Native synthetic conformance adapter against pinned upstream vectors passed 103 cases with 0 differences. Twelve scanner cases are outside the native core and 12 policy cases are specification-only. Upstream reference harness separately passed its reference vectors. The adapter uses synthetic snapshots; strict input validation is covered separately by native loading.
- Read-only upstream comparison previously matched all eight unit-resolution fields, including 465 units, 470 comment sources and 10 comment members. Database SHA-256 `5164c01fdeeC1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562` (informational).
- Upstream supported-data validation previously exited 0 with `Validation PASSED: 442 entries, 167 voices, 10 honorific slots, DB checked (master_cdb_derived.db).`
- Focused native suite passed 10 tests, including DB-removal replay and fresh-process headless import.
- Exact workflow suite list ran on the local follow-up HEAD with Python 3.12. All 43 suites completed, 465 tests, 0 failures, 0 errors, 2 skips (non-Windows persistence and optional CDN smoke without MISORA_CDN_ROOT).
- In-memory BOM-safe compilation passed 238 tracked Python files. Rule 22 passed. All 85 glossary-plugin exports exist. Recursive bytecode count was zero.
- Whole-tree literal scan found two occurrences of `C:\[Gacha]` in `misora.py` lines 2733–2734. Both predate the base commit and the caller is explicitly out of scope. The other requested patterns had zero hits. No new path literals were added.

The working tree is clean. The required N-4 coverage and whole-tree path condition remain unmet. No PASS or pushed source HEAD is claimed. The source branch was left unpushed as required.
