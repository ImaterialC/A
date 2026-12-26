# Mimi Slice 2B · Worker v2 Producer, Wire Cleanup & `retry-isolated` verification report

**Verdict: PASS.** All gates green — disposable real-program CLI + frozen standalone worker smoke **28/28**, new regression file **20/20**, full suite **392/392**, scoped Ruff **0 errors**, `git diff --check` clean, and post-run SHA-256 recheck confirms **zero mutation** of every live read-only input. Feature commit `647a4899712f1613d47d7575948a2211d9bcaa5c` was merged `--no-ff` into `main` as `51f8aacefa262f69505fd65d6e81735863219775` and pushed to `origin/main` (and `origin feat/slice2b-worker-v2-wire-retry`).

- Repo: `ImaterialC/Leave-it-to-Mimi`
- Branch: `feat/slice2b-worker-v2-wire-retry`, base `89b3b74e02f948d7ea5eb7a5097f4e6eb9c80d68`
- Feature commit: `647a4899712f1613d47d7575948a2211d9bcaa5c` — 18 files, +1703/−130 (10 `src/mimi/` files incl. new `src/mimi/ops/retry_isolated.py`, 8 test files incl. new `tests/test_slice2b_worker_wire_retry.py`)
- Merge commit (`main`): `51f8aacefa262f69505fd65d6e81735863219775`
- Handoff: `ImaterialC/A@d4c2cd3d46bfa79c3eaa66f9e92324cac90b6af6`
- Blueprint: `ImaterialC/A@dea2bb704da39a7e5d8e9f3ccac5b3d120acd6c8` (§3 Slice 2B)

## Scope verified

Worker Protocol v2 (`VERSION=2`) with per-slot isolation (`29 valid + 1 defective` → `exit 0`, `isolated` counts, `#N:` stderr diagnostics, `window_token`/`prior_attempt` evidence for retry), all-defective windows, explicit `@hold` blocking `finish` until resolved, `worker.py finish` releasing the worker lock before host collect/apply, skill clauses, frozen-window `detect_batch_collapse` host/worker split, validator split (`ValidatorUnavailableError` exit 5 pre-intent vs attributable `DOTNET_REGEX_MISMATCH` isolation), strict `pending_batch` crash/replay (`_store_v2`/`_read_cache_strict`/`guard_pending`/`atomic` hooks, tamper + whitespace-drift rejection, timed `.NET` re-verify on replay), and `#7` wire cleanup (per-segment `.worker.counts.{segment}.json`, `wire_bytes` telemetry, `rule`/`sec` row emission rules). Stage 3 `mimi retry-isolated` + launcher Option 5: `LEFT JOIN` absent-`translations` coverage, REVIEWED/APPROVED sparing, protected-conflict routing, linked-dedup sibling repair, skill-state fail-closed reconciliation, untrusted `repair` context decoration with refreshed packet hashes, `RESERVED` lifecycle with rollback on interrupted publish, stale-`RESERVED`→`OPEN` reconciliation, superseding with carried `retry_count`/`attempt_no`, active-dispatch guard, and v1 job backward compatibility.

## Gate results

| Gate | Command | Result |
|---|---|---|
| AST invariants | `ast.parse` scan | `protocol.py` zero `mimi.*` imports (stdlib-only); `SCHEMA_VERSION == "2"` — PASS |
| Standalone worker | copied `worker.py`, `py -3.12 -I worker.py --help` outside repo `PYTHONPATH` | PASS |
| Disposable CLI + worker smoke | `D:\Temp\slice2b_smoke.py`, all scratch in `tempfile.TemporaryDirectory` (synthetic derived DB → real `auto-sync`/`auto-start`/`finish`/`collect`/`undo`/`retry-isolated`) | **28/28 PASS** |
| Disposable `.bak` retry smoke | copy of `mimi.db.pre_rescue_20261226T002636Z.bak` + seeded isolation cases | PASS — 6 REVIEWED spared, 4 eligible dispatched; dry-run/empty/category/pack-limit/repeat-guard/close-reopen paths exercised |
| New regression tests | `pytest tests/test_slice2b_worker_wire_retry.py` | **20 passed** |
| Full suite | `PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 PYTEST_ADDOPTS="-p no:cacheprovider" py -3.12 -m pytest -q --tb=short` | **392 passed**, 0 failed (~63 s) |
| Scoped Ruff | `py -3.12 -m ruff check --no-cache` on all 10 changed `src/mimi/` files + 8 test files | 0 errors |
| Whitespace | `git diff --check` | clean (LF→CRLF notices only) |
| Live-input parity | SHA-256 + sidecar recheck post-run | **ZERO-MUTATION PASS** (below) |

## Disposable smoke detail (28/28)

`auto_sync` (rc=3 expected — synthetic derived DB lacks skill columns; ordinary pipeline unaffected) → `auto_start_agent` → `job_published` → `batch_v2_shape` (`["batch",<token>,"ordinary",30,{...}]`) → `window_30_slots` → `step_29plus1` (`{confirmed:30, valid:29, isolated:1, held:0}`, rc=0) → `step_counts_29v1i` → `stderr_diagnostic` (`#30: Worker protocol wire array leaked into English translation`) → `ready_for_collection` → `finish_a_collect` → `auto_start_b` → `step_hold` → `finish_blocked_by_hold` (rc=5 `Cannot finish with pending slots or explicit holds`) → `step_hold_resolved` → `finish_collect_apply` → `undo_latest` (`reverted_managed_files: 2`) → `auto_start_c` → `all_defective_window` (8/8 isolated, rc=0) → `finish_all_isolated` → `v1_batch_compat` + `v1_step_compat` (frozen v1 job accepted) → `seed_cases` (reviewed=6, eligible=4) → `retry_dry_run` (`auto_resolved: 6`, `eligible_ordinary: 4`, `job_created: False`) → `retry_spares_reviewed` → `retry_isolated_run` → `retry_dispatch_created` (2 packs) → `ledger_states` (`RESERVED=4`, `RESOLVED=6`) → `retry_repeat_guard` (rc=1 `Close the active dispatch before retrying isolated entries`).

## `#7` wire cleanup — measured byte comparison

Disposable 130-entry ordinary job driven through 3 frozen windows (explicit `batch` + `step` continuations, all answers valid):

- Emitted rows: 3× `batch`, 1× `rule`, 3× `sec`, 2× `ok` — total stdout **8,898 bytes**.
- `rule` preamble row = **564 bytes**; emitted once on the explicit batch and suppressed on both same-ptype continuations → **1,128 bytes (11.3%) saved** vs re-emission every window; re-emitted on ptype transitions (verified in `test_rule_rows_suppressed_on_same_ptype_and_reemitted_on_transition`).
- `wire_bytes` per window is measured and accumulated into `.worker.counts.json` receipts (`test_wire_bytes_measured_and_accumulated_in_cache`).

## Live read-only inputs — pre/post SHA-256 (identical)

| Path | SHA-256 | Size | Sidecars |
|---|---|---|---|
| `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` | `de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d` | 19,812,352 | none |
| `D:\Leave-it-to-Mimi\data\mimi.db` | `7f8e215784dac732bc01cd951f1a8482ad996dcc447b74dbbca0268956b083f4` | 380,547,072 | none |
| `D:\Leave-it-to-Mimi\data\mimi.db.pre_rescue_20261226T002636Z.bak` | `76a71ac1d06af481c2b5c9f7231b6d83817ac6b139b310fa0283a6494f69856f` | 377,532,416 | none |
| `D:\Leave-it-to-Mimi\data\skill_effects\state.json` | `fe9624778e42f834f2f6537fc9ea2ca134b5666a8c93e1c593769daefe7664d8` | 9,457,519 | none |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary\` (14 files) | per-file SHA-256 set identical pre/post | — | n/a |

`workspace/`, `reports/`, `local_config.json`, `GlobalMasterData/`, `D:\Mimi\jobs\`, and `PriconneRe-TL` untouched by verification (the three `workspace/` dashboard files show pre-existing local mtimes from 2026-12-26 morning, before this session, and were not staged); all disposable work ran inside `tempfile.TemporaryDirectory` sandboxes.

## In-verification fixes (all trivial/mechanical, authorized scope)

1. `tests/test_pr6a_worker_protocol.py`, `tests/test_pr6b_skill_clauses_v2.py`, `tests/test_pr7b_live_health.py`, `tests/test_pr8b_audit_hardening.py` — pinned legacy-behavior tests to Worker Protocol v1 (`VERSION` override / v1 fixtures) where they assert v1 semantics; Slice 2B intentionally changed v2 defaults.
2. `tests/test_worker_protocol_v2.py` — updated 9 assertions to v2 semantics (per-slot isolation exit 0, `sec` labels, rule suppression on continuations, no v2 partials).
3. `tests/test_slice2a_host_isolation.py` — removed obsolete `load_job` version rejection; added `window_token` to isolation-evidence fixture.
4. `tests/test_kyouka_sync.py` — fixture gap fix (missing skill columns tolerated on synthetic DB path).
5. `tests/test_slice2b_worker_wire_retry.py` (new, 20 tests) — authored lean regression coverage for every Slice 2B handoff focus area; iterated to green (slot-coverage payload fix, entry-id off-by-one, synthetic-store path alignment, `max_packs` target accounting, F841/F811 lint).
6. Import-order (I001) / unused-variable (B007, F841, F811) cleanup in touched files.

No production-logic rewrites were required; no genuine `src/` bugs found — the uncommitted Slice 2B implementation verified clean as delivered.

## Regression coverage added (`tests/test_slice2b_worker_wire_retry.py`, 20 tests)

- **Wire cleanup (#7):** `detect_wire_echo_leak` matrix (wire rows, `[N,...]` clause echoes, fenced blocks, JP-literal exemption); per-slot isolation with `#N:` diagnostics and `window_token`/`prior_attempt` evidence; `rule` emission/suppression/re-emission across explicit batch, same-ptype continuation, and ptype transition; measured `wire_bytes` accumulation into receipts.
- **Validator split:** missing PowerShell/timeout/malformed → `ValidatorUnavailableError` (exit 5 pre-intent); attributable mismatch → `DOTNET_REGEX_MISMATCH` isolation (exit 0).
- **Collapse:** frozen-window `detect_batch_collapse` thresholds; host-side cross-window duplicate collapse catching what per-window worker checks miss.
- **`pending_batch` crash/replay:** interrupt after intent / `k/N` / `N/N` via `_store_v2`/`_read_cache_strict`/`guard_pending`/`atomic` hooks; other commands + `observe()` blocked while pending; corrupted cache, changed input bytes (incl. whitespace drift), and tampered `binding_sha256` rejected; pure replay succeeds with collapse/.NET rigged to fail if re-run; exactly-once counts and receipts.
- **`retry-isolated`:** dry-run sparing/counts without job creation; category filter + empty selection; `_Selection.decorate` untrusted repair context (`reason_code`, `reason`, `untrusted_prior_attempt`, `attempt_no = 1 + max(attempt_no, retry_count+1)`) + refreshed `packet_sha256`/`bytes`; linked-target fail-closed; reservation `RESERVED` marking + full rollback on interrupted publish + stale-`RESERVED`→`OPEN` reconcile; skill cases fail closed without skill state; VERIFIED/removed/PENDING/STALE skill routing; supersede carries `retry_count`/`attempt_no` and resolves old case `superseded_by_retry`; real `auto_start` dispatch end-to-end (disposable `live_cfg`) verifying repair context lands in frozen packets and `RESERVED` count equals dispatched `target_ids`.

## Commits

- Feature: `647a4899712f1613d47d7575948a2211d9bcaa5c` on `feat/slice2b-worker-v2-wire-retry` (pushed)
- Merge: `51f8aacefa262f69505fd65d6e81735863219775` on `main` (pushed; local checkout left cleanly on `main`)
