# PR #21 Global Exclusions and Output Quality Verification

Date: 2026-12-23
Repository: `ImaterialC/Leave-it-to-Mimi`
Branch: `fix/global-exclusions-and-output-quality`
Starting revision: `ec716cdd74864725425122c16e98c441a5930585`
Verified and pushed revision: `efb6c3196d91c04192e55995e77f8f34707ceac3`

## Changes

- Commit `efb6c3196d91c04192e55995e77f8f34707ceac3` moves `GLOSSARY_PROFILE_V4` into the top import block in `src/mimi/config.py` and removes the unused `defaultdict` import from `src/mimi/extract/extractor.py`.
- Only those two source files were staged and committed. The pre-existing `config/default_config.json` edit and all untracked files were preserved.
- The commit was pushed to `origin/fix/global-exclusions-and-output-quality`. PR #21 was not merged.

## Verification

Ruff command:

```text
py -3.12 -m ruff check --no-cache src/mimi/config.py src/mimi/extract/extractor.py src/mimi/extract/global_masterdb.py src/mimi/ops/agent_job.py src/mimi/ops/protocol.py
```

Result: passed, `All checks passed!`

Pytest command:

```text
py -3.12 -m pytest -q --tb=short --ignore=tests/archive
```

Result: passed, `63 passed in 7.46s`.

## Disposable real database smoke

Both operations ran inside `tempfile.TemporaryDirectory()`. The workspace SQLite database, glossary cache, and reports were created under that temporary directory and removed when the smoke ended. The source databases were opened through the project's read-only paths. No write was made to `data/mimi.db`, `PriconneRe-TL`, or any source database.

Extraction source: `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (SHA-256 `5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562`), game version `10071810`.

- Extracted 48 tables and 94,735 entries into the disposable workspace.
- `unit_background.unit_name` with Japanese `風宮 あかり`: no `glossary_v4_name` override.
- `unit_data.unit_name` with Japanese `アカリ`: `glossary_v4_name.candidate_en` is `Akari`.
- `import_global_masterdb(..., dry_run=True)` using `GlobalMasterData/20230330/redive_en_mask.db` and `GlobalMasterData/20230220/redive_jp_mask10025900_CB36.db` completed successfully.

| Dry-run count | Result |
|---|---:|
| `imported_pk` | 14,692 |
| `propagated_siblings` | 4,650 |
| `skipped_quality_exclusion` | 51 |

| Quality exclusion reason | Count |
|---|---:|
| `american_time_or_timezone` | 22 |
| `missing_popup_newlines` | 28 |
| `crushed_extended_ellipsis` | 1 |

## Handoff

[HANDOFF: READY FOR TESTING & CHORES]
- Changes: fixed the two Ruff imports in `src/mimi/config.py` and `src/mimi/extract/extractor.py`; pushed `efb6c3196d91c04192e55995e77f8f34707ceac3` to the requested feature branch.
- Test Focus: Ruff, all non-archive pytest tests, the real derived-DB extraction check, and the Global MasterDB dry-run all passed.
- Remaining Chores: no requested verification chore remains; PR #21 is ready for Lead to merge.
- Report: https://github.com/ImaterialC/A/blob/main/Mimi/Reports/2026-12-23_PR21_Global_Exclusions_Output_Quality_Verification.md
