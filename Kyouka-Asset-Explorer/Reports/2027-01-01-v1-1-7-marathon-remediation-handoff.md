# v1.1.7 Marathon Verification Findings Remediation — Handoff

Remediates the findings from `2027-01-01-v1-1-7-marathon-verification-report.md` (`843904fb`) in isolated worktree `D:\Kyouka-audit-marathon` on branch `fix/v1-1-7-audit-remediation-marathon` (HEAD `45a73c31`, uncommitted working tree ready for final test/verification run; stopped before running tests per user instruction). `D:\Kyouka-Asset-Explorer` (`main`) was not modified.

## Summary of Fixes

1. **Ruff zero-added-findings & Python 3.10 compatibility**
   - Resolved all 11 added Ruff findings vs `703ec9b4`:
     - `.github/release/build.py`: explicit `check=False` (`PLW1510`).
     - `assets/icon.py`: narrowed `_apply_cached_icon` handler to `(tk.TclError, OSError)` (`BLE001`, `S110`).
     - `src/cdb_full_extract.py`: extracted `_consume_group` helper to avoid repeated `itertools.groupby` generator warnings (`B031`) and sorted `__all__` (`RUF022`).
     - `src/cdn_explorer_tree.py`: simplified boolean returns (`SIM103`).
     - `src/cli.py` and `src/files/bundle_file.py`: combined nested `if` blocks (`SIM102`).
     - `src/db_browser.py` and `src/master_db_translation.py`: replaced `re.I` with `re.IGNORECASE` (`FURB167`).
   - Restored Python 3.10-compatible `timezone.utc` (`# noqa: UP017`) in `src/bundle_renamer.py` (reversing the earlier mechanical autofix to Python 3.11-only `datetime.UTC`).
   - Static check across all 85 changed/added `.py` paths: `0` syntax errors, `F401/F821/F841 = 0`, `0` JP diff hits, `git diff --check` clean. (Removed trailing `return None` in `tests/test_marathon_regression.py` to clear the last `PLR1711`/`RET501` pair — re-confirm `ruff check` during testing.)

2. **Curated Headless Test Restoration (All 17 Suites Complete)**
   - Restored and reconciled the remaining 12 curated suites from `399f91a9a124543bb528dc2e0d2d1fba88ea8479`:
     `tests/test_download_reliability.py`, `tests/test_dataminer_planners.py`, `tests/test_download_handoff.py`, `tests/test_local_bundle_reuse.py`, `tests/test_db_updater.py`, `tests/test_cdb_master_adapter.py`, `tests/test_cdb_full_extract.py`, `tests/test_asset_inventory.py`, `tests/test_unity_text_export.py`, `tests/test_db_browser.py`, `tests/test_unit_jsonl_export.py`, `tests/test_metadata_catalog.py`.
   - Reconciled `tests/test_dataminer_planners.py` to Track 3 canonical sound storage paths (`v/awb/ready.awb` with `raw_path="v/ready.awb"`) and removed pruned test filenames (`test_typetree_provider.py`, `test_ui_text_extractors.py`) from the zero-JP check list in `tests/test_cdb_master_adapter.py`.
   - Cleaned all 12 restored suites to zero Ruff errors (`All checks passed!`).

3. **Consolidated Track 1–6 Regression Coverage**
   - Added `tests/test_marathon_regression.py` covering Track 1 `run_tier` classification/fallback/deduplication, Track 2 SQLite URI UNC/device/NUL rejection, `resolve_output_path` traversal & Windows reserved device checks, `MDB` read-only (`query_only=ON`, `trusted_schema=OFF`) & init-failure close, `cdb_full_extract` row-size cap & external merge sort, Track 3 Py3.10 `timezone.utc` guard, Track 4 DB Browser CSV formula escaping vs finite negative decimals, Track 5 custom `reserved_names` & 6-star Explorer voice filtering, and Track 6 `_icon_cache_size` regular-file/reparse-point validation.

4. **Version `1.1.7` & Live Documentation Sync**
   - Bumped version `1.1.6` → `1.1.7` in `src/__init__.py`, `README.md`, and `LEDGER.md` (with `1.1.7` summary entry).
   - Updated stale/pruned test citations in `IMPLEMENTATION_STATUS.md` (`0/84` missing) and `docs/ledger/QUALITY_AND_REUSE.md` (`0/38` missing).

## Unverified Items (Stopped Before Tests)

- Newly added `tests/test_marathon_regression.py` and final combined `tests.run_tier --tier 2` / full `unittest discover` have **not** been executed after the final edits.
- Re-running Ruff diff check after removing `return None` in `tests/test_marathon_regression.py`, `compileall`, fresh-process public API (`1.1.7`) / G-09 / UnityPy / GUI imports, CLI subprocesses, and native Windows Tk smoke are pending.
- Source branch `fix/v1-1-7-audit-remediation-marathon` remains uncommitted/unpushed pending green verification.

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: .github/release/build.py (smoke_test), assets/icon.py (_apply_cached_icon), src/__init__.py (__version__=1.1.7), src/bundle_renamer.py (_execute timezone.utc), src/cdb_full_extract.py (_consume_group, __all__), src/cdn_explorer_tree.py (_leaf_matches_what, _leaf_matches_who_patterns), src/cli.py (main), src/db_browser.py (_build_order_by), src/files/bundle_file.py (fallback disambiguation), src/master_db_translation.py (export rowid check), README.md, LEDGER.md, IMPLEMENTATION_STATUS.md, docs/ledger/QUALITY_AND_REUSE.md, 12 restored curated test modules, tests/test_marathon_regression.py
- Test Focus: Full tests.run_tier --tier 2 and full unittest discover (including all 17 restored suites + test_marathon_regression.py + test_marathon_public_api_cli.py + test_marathon_data_contracts.py), Ruff zero-added-findings check across all 85 changed/added .py paths, fresh-process G-09 & public API version 1.1.7 check, CLI subprocesses & CP932 help, native Windows Tk smoke
- Remaining Chores: Run full Tier 2 & unittest discovery + smokes + final Ruff/compileall check, verify zero missing live doc citations, commit consolidated changes on fix/v1-1-7-audit-remediation-marathon, push branch and verify hosted Validate (windows-latest / ubuntu-latest) CI
```
