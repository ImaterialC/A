# Mimi · Post-Slice 4 Audit Remediation Batch 1 — Verification Report

**Date:** 2026-12-27  
**Branch:** `fix/audit-batch1-guards-undo-hygiene` (base `e1289dc069de01d51cc991fc1fa251c481014b85`)  
**Tested Commit SHA:** `4a0f0908a90442cf36a2961257695931b9c9ffde`  
**CI Status:** **UNVERIFIED** (`gh` CLI unauthenticated; PR not created, remote CI not triggered/verified)  
**Merge & Branch Cleanup:** **HELD** (pending required CI verification on `4a0f0908a90442cf36a2961257695931b9c9ffde`)

---

## 1. Summary of Results

- **Windows CLI Smoke Checks:**
  - `.\mimi.bat --version` vs `py -3.12 -P -m mimi --version`: both exited `0` (`mimi 0.1.0`).
  - `.\mimi.bat __invalid_subcmd__` vs `py -3.12 -P -m mimi __invalid_subcmd__`: both exited `2`.
  - Isolated launcher (`launcher --no-kyouka-update`, stdin `0\n`): exited `0` once `derived.db` existed and menu option `0` was selected.
  - `audit --emit-fix-workpacks --out-dir <scratch>`: exited `0`, `files_scanned=1`, `entries_scanned=2`, `SYNTAX_MALFORMED=1` (`BadKey=A=B` flagged; `Key1=ATK\=100` and `Key2%3DFoo=Bar%3DBaz` clean).
  - `worker.py batch --json`: exited `0` (`count=4`, `batch="f4554077"`). Note: `worker.py step` and `mimi import` smoke probes failed in the disposable script due to synthetic fixture schema mismatches (`placeholders` key missing on synthetic packet entries; `workpack_binding:` missing in DB for synthetic workpack) and were covered via unit/regression tests instead.
  - `reset --scope jobs --dry-run` / `--yes` and `reset --scope all --dry-run` / `--yes`: exited `0`. Verified bound run deleted, fake/mixed runs preserved, outside `active_agent_dispatch` target untouched, `workpack_binding:wp_open` cleared (`1`), `workpack_binding:wp_closed` preserved.
  - `undo --latest` (without `--force`): exited `1` on destination hash mismatch. `undo --latest --force`: exited `0`, `reverted_managed_files=2` (restored drifted file, unlinked metadata-only file).
  - `undo --recover --dry-run --force`: exited `0`, left `partial_rec\n` untouched on disk. `undo --recover --force`: exited `0`, `state="ROLLED_BACK"`, restored `orig_rec\n`.
- **Fixture Updates & Regressions:**
  - Updated `tests/test_reset.py` stale fixtures: kept `{}` (`job_known`) and `PROMPT.txt` (`job_marked`) as preservation negatives, added `job_verified` bound via `manifest._bind_agent_helper`, updated `workpack_binding:wp_open` / `wp_done` keys and exact deletion counts (`10 passed in 3.61s`).
  - Added `tests/test_audit_batch1_regressions.py` covering all 13 Batch 1 IDs (`M-P1-01/02/04/06`, `M-P2-01/02/03/04/06/07/09/10/11`) (`12 passed in 2.05s`).
- **Lint Fix Included in Commit:**
  - Fixed Ruff `I001` import formatting in `src/mimi/workpack/importer.py`.

---

## 2. Verification Commands & Outcomes

| Check | Command | Result |
|---|---|---|
| Full pytest suite | `py -3.12 -m pytest -q --tb=short` | **PASS** — `489 passed in 119.70s` (0 failed, 0 skipped) |
| Batch 1 regressions (post-edit) | `py -3.12 -m pytest tests/test_audit_batch1_regressions.py -q` | **PASS** — `12 passed in 2.05s` |
| Ruff CI scope | `py -3.12 -m ruff check --no-cache tests src/mimi/cli.py src/mimi/config.py src/mimi/glossary src/mimi/ops src/mimi/skill src/mimi/workpack` | **PASS** — `All checks passed!` |
| Ruff full repo | `py -3.12 -m ruff check --no-cache .` | **PASS** — `All checks passed!` |
| Diff hygiene | `git diff --check HEAD` | **PASS** — exit `0` |
| Bytecode compile | `py -3.12 -m compileall -q src` | **PASS** — exit `0` |
| Protocol AST & Schema v2 | `py -3.12 -c "..."` (AST walk on `src/mimi/ops/protocol.py` + `SCHEMA_VERSION`) | **PASS** — `AST_AND_SCHEMA_OK 20 2` (20 stdlib roots, 0 `mimi`/relative imports, `SCHEMA_VERSION == "2"`) |
| GitHub PR / CI | `gh pr create ...` | **UNVERIFIED** — `gh` CLI not authenticated (`exit 4`) |

---

## 3. Failures Encountered (Including Fixed During Testing)

1. **`tests/test_reset.py` (2 expected failures before fixture update):**
   - `test_scope_jobs_cleans_artifacts_and_open_rows_only` and `test_scope_all_full_clean_reset_keeps_gitkeep_and_readonly_assets` failed because `job_known` (`{}`) and `job_marked` (`PROMPT.txt`) are now preserved under `M-P1-04`. Updated fixtures per handoff; re-run passed (`10 passed`).
2. **Ruff `I001` in `src/mimi/workpack/importer.py`:**
   - Unformatted `from mimi.ops.protocol import ...` line from Batch 1 edit. Wrapped multi-line import; Ruff now passes repo-wide.
3. **Side effects from initial disposable smoke runs (recorded, not overwritten):**
   - `D:\Leave-it-to-Mimi\data\mimi.db` SHA-256 changed from `7F8E215784DAC732BC01CD951F1A8482AD996DCC447B74DBBCA0268956B083F4` to `678D2A5090AFE72F8660EB6FC64B25C4AE83A0204B852118EE6D4C1BD4CA5581` during the initial `mimi.bat` no-arg invocation (because `mimi.bat` without `--config` loaded `local_config.json` and ran `auto_sync`), which also updated 4 untracked/modified report files under `reports/` (left uncommitted).
   - `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (`DE49CFE1...`) and `D:\Leave-it-to-Mimi\data\mimi.db.pre_rescue_20261226T002636Z.bak` (`76A71AC1...`) remain unchanged.
   - Initial `reset_smoke` without `glossary_v4.cache_dir` override removed 3 cached JSON files under `D:\Leave-it-to-Mimi\data\glossary_v4\`.
4. **`gh` CLI authentication missing:**
   - `gh pr create` failed with `exit 4` (`gh auth login` required). Remote CI on `4a0f0908a90442cf36a2961257695931b9c9ffde` could not be triggered or verified; merge to `main` and branch cleanup are held.
