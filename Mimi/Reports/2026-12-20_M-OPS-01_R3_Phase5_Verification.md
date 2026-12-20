# M-OPS-01 R3 Phase 5 Verification Report

- **Status:** **BLOCKED — NOT COMMITTED / NOT PUSHED** (genuine production bugs & failed real-program contracts found in `src/` and `mimi.bat`)
- **Date:** 2026-12-20
- **Source repo:** `D:\Leave-it-to-Mimi` (`ImaterialC/Leave-it-to-Mimi`)
- **Base HEAD:** `ed40c743db11d985208a7047c84bce8f3ed1e9c6` (branch `main`, uncommitted M-OPS-01 R3 changes preserved untouched)
- **Authoritative inputs:**
  - `Mimi/Handovers/2026-12-20_M-OPS-01_R3_Implementation_Handover.md`
  - `Mimi/Plans/2026-12-20_M-OPS-01_Implementation_PlanR3.md`
  - `Mimi/Plans/2026-12-20_M-OPS-01_Implementation_PlanR2.md`

---

## Executive Summary

Verification stopped without modifying, committing, or pushing `D:\Leave-it-to-Mimi` because real-program checks, Ruff, and the existing regression suite surfaced **three real defects** in the uncommitted M-OPS-01 R3 implementation:

1. **Repo owner typo (`ImmaterialC` instead of `ImaterialC`)** across 7 lines in `src/mimi/ops/github.py` and `src/mimi/ops/dashboard.py`. Every GitHub API request, PR lookup, enrollment check, and dashboard link targets the wrong owner/repository.
2. **`mimi.bat` silently swallows nonzero exit codes** because `%ERRORLEVEL%` is expanded at parse time inside the `if not "%~1"=="" (...)` block. `mimi.bat nonexistent-subcmd` returned exit code `0` despite printing an argparse error.
3. **Existing regression test failure (`test_removed_paid_runner_references_are_absent`)** caused by naming `guard_legacy` in `src/mimi/cli.py` and `src/mimi/ops/wizard.py` (matches forbidden substring `_legacy`).

Additionally, Ruff reports **11 errors** (10 auto-fixable `I001`/`UP017` plus 1 `B007` unused loop variable `attempt` in `src/mimi/ops/github.py:190`).

No branch `feat/m-ops-01-dispatch-collect` was created, and no files in `D:\Leave-it-to-Mimi` were modified, committed, or pushed.

---

## Blocking Findings (For Smart Agent Repair)

### 1. Wrong GitHub repository owner (`ImmaterialC` → `ImaterialC`)
Detected via `rg -n "ImmaterialC" src/ tests/ docs/`:
- `src/mimi/ops/github.py:14`: `REPO = "ImmaterialC/Mimi"`
- `src/mimi/ops/github.py:260`: `pulls = self.pages("/pulls", {"state": "all", "base": "main", "head": f"ImmaterialC:{branch}"}, 10)`
- `src/mimi/ops/dashboard.py:60`: `b.href="https://github.com/ImmaterialC/Mimi/tree/worker/"+...`
- `src/mimi/ops/dashboard.py:63`: `a.href="https://github.com/ImmaterialC/Mimi/pull/"+worker.pr;`
- `src/mimi/ops/dashboard.py:81`: `const api="https://api.github.com/repos/ImmaterialC/Mimi";`
- `src/mimi/ops/dashboard.py:125`: `if(repo.id!==view.board||repo.full_name!=="ImmaterialC/Mimi"||repo.private!==true||`
- `src/mimi/ops/dashboard.py:136`: `const list=await get("/pulls?state=all&base=main&per_page=100&head="+encodeURIComponent("ImmaterialC:"+branch),epoch);`

**Impact:** Board enrollment, publication, PR provenance verification, and browser status refresh will all fail-closed or hit the wrong repository.

### 2. `mimi.bat` exit-code propagation bug
`mimi.bat:5-8`:
```bat
if not "%~1"=="" (
    py -3.12 -m mimi %*
    exit /b %ERRORLEVEL%
)
```
In Windows `cmd.exe`, `%ERRORLEVEL%` inside a parenthesized block expands at parse time (before `py -3.12 -m mimi %*` runs).

**Observed output:**
```text
cmd /c "D:\Leave-it-to-Mimi\mimi.bat" nonexistent-subcmd
stderr: mimi: error: argument command: invalid choice: 'nonexistent-subcmd' ...
exit code: 0
```
**Fix note:** Move `exit /b` outside the `if (...)` block or use `setlocal enabledelayedexpansion` with `!ERRORLEVEL!`.

### 3. Regression failure: `guard_legacy` triggers `test_removed_paid_runner_references_are_absent`
`tests/test_phase6_regressions.py:171` forbids the substring `_legacy` across `src/`, `tests/`, `config/`, `README.md`, and `mimi.bat`:
```text
FAILED tests/test_phase6_regressions.py::test_removed_paid_runner_references_are_absent
AssertionError: assert not ['src\\mimi\\cli.py:_legacy', 'src\\mimi\\ops\\wizard.py:_legacy']
```
**Fix note:** Rename `guard_legacy` (e.g., `guard_active_dispatch`) in `src/mimi/ops/wizard.py` and `src/mimi/cli.py`.

---

## Lint Results (`ruff`)

Command:
```text
PYTHONDONTWRITEBYTECODE=1 py -3.12 -m ruff check --no-cache --output-format=concise src tests
```
Result: **11 errors** (`exit 1`; 10 auto-fixable, 1 unsafe):
- `src\mimi\cli.py:3:1: I001`
- `src\mimi\ops\agent_job.py:3:1: I001`
- `src\mimi\ops\github.py:3:1: I001`
- `src\mimi\ops\github.py:190:13: B007` (unused loop variable `attempt`)
- `src\mimi\ops\manifest.py:3:1: I001`
- `src\mimi\ops\manifest.py:25:25: UP017` (use `datetime.UTC`)
- `src\mimi\ops\manifest.py:282:24: UP017` (use `datetime.UTC`)
- `src\mimi\ops\protocol.py:3:1: I001`
- `src\mimi\ops\wizard.py:3:1: I001`
- `src\mimi\ops\zip_bundle.py:3:1: I001`
- `src\mimi\workpack\importer.py:3:1: I001`

---

## Baseline Pytest Results

Command:
```text
PYTHONDONTWRITEBYTECODE=1 py -3.12 -m pytest -q
```
Result: **9 failed, 267 passed in 21.81s** (`exit 1`).

Failed tests:
1. `tests/test_phase6_regressions.py::test_removed_paid_runner_references_are_absent` — **real M-OPS-01 defect** (`guard_legacy` matches forbidden `_legacy`).
2. `tests/test_glossary_profile_and_readonly.py::test_config_profile_default_and_precedence` — local environment cause: gitignored `D:\Leave-it-to-Mimi\local_config.json` sets `"glossary_profile": "v3-safe-external-1"`, which `load_config()` merges over `config/default_config.json`.
3. `tests/test_glossary_profile_and_readonly.py::test_validate_glossary_v2_default_and_explicit_is_read_only` — same `local_config.json` cause.
4. `tests/test_glossary_profile_and_readonly.py::test_existing_glossary_terms_and_workspace_bytes_unchanged_on_failure` — same `local_config.json` cause.
5. `tests/test_glossary_profile_and_readonly.py::test_v3_commands_check_workspace_before_opening_store[cmd_argv5]` — same `local_config.json` cause.
6. `tests/test_glossary_v3_extract_and_candidates.py::test_v3_extract_full_report_idempotency_corpus_and_cross_profile_guards` — same `local_config.json` cause.
7. `tests/test_runner_pipeline.py::test_prepare_and_finish_web_ai` — same `local_config.json` cause (`v3 response requires exact 64-hex 'binding_sha256'`).
8. `tests/test_workpack_rt05_snapshot_binding_and_antidrift.py::test_generation_ids_history_zero_split_and_drift_revalidation` — same `local_config.json` cause.
9. `tests/test_workpack_rt05_snapshot_binding_and_antidrift.py::test_finish_and_run_non_partial_gating_and_budget_cli_validation` — same `local_config.json` cause.

Verified that `config/default_config.json` still pins `"glossary_profile": "v2"` and `"pilot_verified_modes": []`, and `src/mimi/db/store.py` still pins `SCHEMA_VERSION = "2"`.

---

## Real-Program CLI Probe Results (Disposable `<tmp_dir>`)

Passed:
- `SCHEMA_VERSION == '2'` confirmed.
- `src/mimi/workpack/binding.py` is byte-identical to `HEAD` (`ed40c743`).
- `mimi.bat --help` (`rc=0`) and `mimi.bat dispatch --status` (`rc=0`) work when invoked from a directory path containing spaces.
- Read-only `dispatch --status` and `collect --dry-run` leave `mimi.db` SHA-256 unchanged.
- `dispatch --mode zip --reuse --synthetic --packs-per-worker 1` produced 2 worker ZIPs (`worker_01.zip`, `worker_02.zip`) under `dispatch/<run_id>/out/`, each containing `ASSIGNMENT.json`, `README_WORKER.md`, `check_bundle.py`, and frozen packet JSON.
- `dispatch --mode agent --reuse --synthetic` produced isolated job folder `dispatch/<run_id>/jobs/w01/` containing `ASSIGNMENT.json`, `README_WORKER.md`, `packs/`, and `worker.py`.
- `worker.py next` returned `{"current": ..., "glossary": [], "held": 0, "remaining": 4, "saved": 0, "status": "Pending"}` with `context_only` separated cleanly from the target entry.
- Disposable probe temp directories were deleted cleanly after execution.

Failed:
- `mimi.bat nonexistent-subcmd` returned exit code `0` (Bug #2 above).

Note on baseline pytest side effect:
- Running baseline `pytest` without `MIMI_REPORTS_DIR` updated gitignored `reports/quarantined_non_jp.*` and `reports/v3_naming_candidates.*` timestamps in `D:\Leave-it-to-Mimi\reports\`.

---

## Pre-Existing Worktree Status (Preserved Untouched)

- Modified (M-OPS-01): `config/default_config.json`, `mimi.bat`, `src/mimi/cli.py`, `src/mimi/config.py`, `src/mimi/workpack/importer.py`, `src/mimi/workpack/splitter.py`
- Untracked (M-OPS-01): `src/mimi/ops/__init__.py`, `agent_job.py`, `capacity.py`, `collector.py`, `dashboard.py`, `github.py`, `manifest.py`, `protocol.py`, `wizard.py`, `zip_bundle.py`
- Pre-existing untracked (untouched): `Leave-it-to-Mimi.zip`, `TO DO LIST.txt`
- Zero edits made to `D:\Leave-it-to-Mimi`, `C:\[Gacha]\PriconneRe-TL`, or `ImaterialC/Mimi`.

---

## Items Still Pending / UNVERIFIED

- Phase 5 lean test suite under `tests/` and `docs/USAGE_GUIDE.md` operator section (deferred until Smart Agent fixes the 3 blocking defects above).
- Full ZIP round-trip with `check_bundle.py save`/`responses`, scoped `approve`, and Agent hold/reopen/independent-pack-collection assertions (re-run after repair).
- Live Codex/Antigravity client permissions & isolation checks.
- Live browser manual QA for `worker_dashboard.html`.
- Live `ImaterialC/Mimi` private worker board pilot.
- `ops.pilot_verified_modes` remains `[]`.

## Recommended Next Action

Route back to Smart Agent to fix:
1. `ImmaterialC` → `ImaterialC` in `src/mimi/ops/github.py` (lines 14, 260) and `src/mimi/ops/dashboard.py` (lines 60, 63, 81, 125, 136).
2. `mimi.bat` exit-code propagation (parse-time `%ERRORLEVEL%` bug inside `if (...)`).
3. Rename `guard_legacy` in `src/mimi/ops/wizard.py` and `src/mimi/cli.py` so `test_removed_paid_runner_references_are_absent` passes.
4. Fix the 11 Ruff errors (`I001`, `UP017`, `B007`).

Then re-run Phase 5 verification (temporarily isolating `local_config.json` or running regression tests with a clean v2 config fixture), add the lean Phase 5 test suite + `docs/USAGE_GUIDE.md` section, and commit/push `feat/m-ops-01-dispatch-collect`.
