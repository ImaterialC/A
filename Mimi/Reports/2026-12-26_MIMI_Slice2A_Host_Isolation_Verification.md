# Mimi Slice 2A · Host Isolation & Export verification report

**Verdict: PASS.** All gates green — disposable real-program CLI smoke 6/6, new regression files 16/16, full suite 372/372, scoped Ruff 0 errors, `git diff --check` clean, and post-run SHA-256 recheck confirms **zero mutation** of every live read-only input. Feature commit `a141ee08a72d3a8bce9bb3cc6c666bf2112e9786` was merged `--no-ff` into `main` as `89b3b74e02f948d7ea5eb7a5097f4e6eb9c80d68` and pushed to `origin/main` (and `origin feat/slice2a-host-isolation-export`).

**Supersedes:** the earlier same-path report committed in `31a4757` ("BLOCKED — all-isolated apply failure"), which correctly diagnosed the `NameError: name 'json' is not defined` in `exporter.py` `persist()` and stopped before merge. That defect was a missing stdlib import (F821-class mechanical fix, applied and disclosed below); with it resolved plus two further trivial mechanical fixes, every gate passes.

- Repo: `ImaterialC/Leave-it-to-Mimi`
- Branch: `feat/slice2a-host-isolation-export`, base `df3d27d08c2ab8c49d22fa0f7f270428d941af09`
- Feature commit: `a141ee08a72d3a8bce9bb3cc6c666bf2112e9786` — 23 files, +1904/−385 (20 `src/mimi/` files incl. new `src/mimi/ops/isolation.py`, 2 new test files, 1 stale-assertion update)
- Merge commit (`main`): `89b3b74e02f948d7ea5eb7a5097f4e6eb9c80d68`
- Handoff: `ImaterialC/A@b01138696e27de62a9f634fd711e2a40ad922bb4`
- Blueprint: `ImaterialC/A@dea2bb704da39a7e5d8e9f3ccac5b3d120acd6c8` (§2 Slice 2A, §4 test matrix)

## Scope verified

Additive `isolation_ledger` (marker `isolation_ledger_schema_version="1"`, `SCHEMA_VERSION` stays `"2"`), read-only tolerance for legacy DBs, idempotent install, caller-transaction `record_isolation_case` with replay/conflict/rollback semantics, source-aware exclusion in `plan_workpacks`/`split_workpacks` (`include_isolated` opt-in), hardened `detect_wire_echo_leak` (13 wire keywords, `[1,"..."]`/`[1,{...}]` arrays, markdown/quote wrapper stripping, NGUI `[FF0000]` bypass closed, exemption only on verbatim JP echo), host v2 dual-read (`ops_receipt:v2`, `ops_skill_journal:v2`, `reconcile_skill_journal` roll-forward, `commit_skill_answers(state_path=None)`), single `operation_lock` across collect→apply with `InterruptedApplyError` precedence, and mixed-success export (`outcome`/`isolated_*` fields, `all_isolated` early return before orphan planning, `blocked` on protected retirement, `--isolate-defects` CLI opt-in, `prev_existed=false` reconcile-missing orphans, `prev_updated_at` restoration, `_durable_write_bytes` fsync ordering before `IN_PROGRESS` manifest, LIFO undo byte parity).

## Gate results

| Gate | Command | Result |
|---|---|---|
| AST invariants | `ast.parse` scan | `protocol.py` zero `mimi.*` imports (stdlib-only); `SCHEMA_VERSION == "2"`; `ISOLATION_LEDGER_SCHEMA_VERSION == "1"` — PASS |
| Disposable CLI smoke | `D:\Temp\slice2a_smoke.py` in `tempfile.TemporaryDirectory` (copied `src/`+`config/`, real `mimi.db`/`.bak` copies) | 6/6 PASS: legacy read-only open (`ledger_available=False`), idempotent install ×2, `health`/`auto-status` rc=0, v1 collect→apply→undo round-trip (`files_planned: 411`, `entries_exported: 67175`, undo `reverted_managed_files: 411`), wire-echo detect on `.bak` copy (159,448 rows scanned, 640 echoed wire arrays caught) |
| New regression tests | `pytest tests/test_slice2a_host_isolation.py tests/test_slice2a_host_export.py` | 16 passed (4 + 12) |
| Full suite | `PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 PYTEST_ADDOPTS="-p no:cacheprovider" py -3.12 -m pytest -q --tb=short` | **372 passed**, 0 failed (~65 s) |
| Scoped Ruff | `py -3.12 -m ruff check --no-cache` on all 20 changed `src/mimi/` files + 3 test files | 0 errors |
| Whitespace | `git diff --check` | clean (LF→CRLF notices only) |
| Live-input parity | SHA-256 + sidecar recheck post-run | **ZERO-MUTATION PASS** (below) |

## Live read-only inputs — pre/post SHA-256 (identical)

| Path | SHA-256 | Size | Sidecars |
|---|---|---|---|
| `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` | `de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d` | 19,812,352 | none |
| `D:\Leave-it-to-Mimi\data\mimi.db` | `7f8e215784dac732bc01cd951f1a8482ad996dcc447b74dbbca0268956b083f4` | 380,547,072 | none |
| `D:\Leave-it-to-Mimi\data\mimi.db.pre_rescue_20261226T002636Z.bak` | `76a71ac1d06af481c2b5c9f7231b6d83817ac6b139b310fa0283a6494f69856f` | 377,532,416 | none |
| `D:\Leave-it-to-Mimi\data\skill_effects\state.json` | `fe9624778e42f834f2f6537fc9ea2ca134b5666a8c93e1c593769daefe7664d8` | 9,457,519 | none |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary\` (14 files) | per-file SHA-256 set identical pre/post (manifest `761efc3a…`, terms `540af6e0…`, units `929743f0…`, etc.) | — | n/a |

`workspace/`, `reports/`, `local_config.json`, `GlobalMasterData/`, and `D:\Mimi\jobs\` untouched; all disposable work ran inside `tempfile.TemporaryDirectory` sandboxes.

## In-verification fixes (all trivial/mechanical, authorized scope)

1. `src/mimi/xuat/exporter.py` — added missing `import json` (F821; `persist()` would `NameError` on the isolate path).
2. `src/mimi/ops/agent_job.py` — `job["version"] == 2` → `job.get("version") == 2` at two sites (v1 assignment dicts without an explicit `version` key, e.g. hand-built fixtures, no longer `KeyError`).
3. `src/mimi/workpack/importer.py` — B023: bound loop variables as default args in the per-target `isolate()` closure (calls are synchronous in-iteration; semantics unchanged).
4. Import-order (I001) auto-fix in `collector.py`, `dashboard.py`, `rescue.py`, `importer.py`, `exporter.py` and both new test files.
5. `tests/test_remote_rescue_and_guards.py` — updated one stale assertion: `_detect_wire_echo_leak("[テスト]", '["tok","x"]')` now expects a finding. Blueprint §2 explicitly removes the blanket `jp.startswith("[")` exemption; only a verbatim echo inside `jp` exempts, so the old expectation encoded the vulnerability this slice closes.
6. Test-file F841 unused-variable cleanup.

No production-logic rewrites were required; no genuine `src/` logic bugs found beyond the mechanical items above.

## Regression coverage added

- `tests/test_slice2a_host_isolation.py` (4 tests): legacy ledger install/read-only/idempotent/conflict/rollback; wire-echo positive/negative matrix incl. alias identity; host v2 `observe()`→`collect()`→`health` dual-read for `agent` and `hybrid` modes with all-isolated packs, binding-mismatch and truncated-attempt fail-closed paths, idempotent receipt replay.
- `tests/test_slice2a_host_export.py` (12 tests): `effective_key_rank` precedence, source-aware `plan_workpacks` exclusion + `include_isolated`, `_verify_windows` recompute/fail-closed, importer wire-echo isolation with protected REVIEWED sibling preservation and clean-retry resolution, export `partial_success`/`all_isolated` (spy-verified orphan planning skipped, ledger still persisted), equal-rank `CONFLICT_UNRESOLVABLE`, durable-backup-before-`IN_PROGRESS` ordering, LIFO undo byte parity, `prev_existed=false` reconcile-missing + undo `prev_updated_at` restoration, `commit_skill_answers(state_path=None)`, `reconcile_skill_journal` roll-forward + drift rejection, `operation_lock` mutual exclusion.
