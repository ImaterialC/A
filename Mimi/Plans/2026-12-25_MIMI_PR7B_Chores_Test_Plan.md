# Leave-it-to-Mimi — PR 7B Chores Agent Test Plan

**Date:** 2026-12-25  
**Target Repo / Branch:** `ImaterialC/Leave-it-to-Mimi` — `feat/live-batch-health-p7b` (branched from `main` @ `8aa36926991df204ed14e9267b9cae50c0f913e2`)  
**Implementation Report:** `Mimi/Reports/2026-12-25_MIMI_PR7B_Live_Health_Implementation.md`

---

## 1. Test Scope & Preconditions

Before modifying or committing anything:
1. Verify `git branch --show-current` is `feat/live-batch-health-p7b` and base `main` is `8aa36926991df204ed14e9267b9cae50c0f913e2`.
2. Record SHA-256 fingerprints of live protected files (if present) so you can prove zero mutation at the end:
   - `data/mimi.db`
   - `data/skill_effects/state.json`
   - configured `derived_db_path` (from `local_config.json`, read-only)
3. Preserve all untracked/ignored local files outside PR 7B scope. Never run `rm -rf`, `mktemp`, or `git clean`.

---

## 2. Automated Test Suite (`tests/test_pr7b_live_health.py`)

Create `tests/test_pr7b_live_health.py` (stdlib + existing pytest fixtures; no network calls; all writes inside `tmp_path`).

### Group A — `inspect_dispatch_health()` Read-Only Engine
| ID | Case | Setup | Assertion |
|---|---|---|---|
| A1 | Idle workspace | Fresh `tmp_path` with no `.mimi.db.ops.json` | `active is False`, `run_id is None`, `overall == "idle"`, `global_issues == []` |
| A2 | Healthy Hybrid run + read-only guarantee | Hybrid dispatch (`b01`, `b02` -> `w01..w04`) in `tmp_path` | `overall == "healthy"`, `batches` has `b01`/`b02`, `workers` has `w01..w04`, `elapsed_ms < 500`, SHA-256/mtime of `mimi.db`, `state.json`, `manifest.json` unchanged, and **`.worker.lock` is NOT created** if absent |
| A3 | Tampered manifest | Modify 1 byte of `dispatch/<run>/manifest.json` | `overall == "error"`, `global_issues` non-empty (no crash/exception) |
| A4 | Non-aborting job hygiene + input tamper | Inject `evil.py` and `helper.ps1` into `b02/`; modify 1 byte of a pack JSON in `b01/` | `b02` has `health == "error"` with both scripts in `hygiene_errors`; `b01` is STILL inspected and reports `integrity_errors` independently |
| A5 | Running detection (`.worker.lock` + mtime) | Hold `b01/.worker.lock` via `protocol.lock()` on a helper thread; write a valid checkpoint in `b02/results/` with fresh mtime and `pending > 0` | `b01`: `lock_active is True`, `running is True`, `health == "running"`. `b02`: `lock_active is False`, `running is True`, `health == "running"` |
| A6 | Live-write transient tolerance | Place a temporary non-JSON file briefly in `b01/results/` removed before retry, OR verify normal valid checkpoints + corrupt checkpoint | Corrupt checkpoint JSON flags `corrupt_checkpoints` -> `health == "error"`; valid checkpoints produce `complete_packs` accurately |
| A7 | `inbox/` ZIP validity & error isolation | Put 1 valid return ZIP for `w01` + 1 corrupt ZIP referencing `run_id` into `inbox/` | `inbox.valid_archives == 1`, `len(inbox.broken_archives) == 1`, `overall == "error"` (valid ZIP still counted without aborting!) |
| A8 | Cross-lane overlap & conflict | Segment `w01` has Agent progress (`saved > 0`) AND valid inbox ZIP -> overlap (`attention`); segment `w01` has complete Agent pack AND inbox ZIP with **different** translation -> `error` conflict | Verify `overlap is True` + `"attention"` for overlap case, and `"error"` with conflict message for disagreeing digest case |
| A9 | Batched read-only `mimi.db` drift | Externally change 1 uncollected pending ordinary pack's `workpacks.status` to `'IMPORTED'` (or mutate an active linked entry's translation) | `db.ok is False`, pack appears in `db.drifted_packs`, owning worker & batch marked `"error"` |
| A10 | Opt-in GitHub check | Mock `github.Board` | With `check_github=False`: `Board` is NEVER instantiated (`github_checked is False`). With `check_github=True`: PR number appears on worker; raising `BoardError` sets `github_error` without aborting local report |
| A11 | Post-completion `RECEIVED` state | Mark run `RECEIVED` and `pointer.active = False` | `active is False`, `status == "RECEIVED"`, `overall == "collected"`, zero false snapshot/DB drift errors |

### Group B — `DashboardHealthServer` Security & Lifecycle
| ID | Case | Request / Check | Expected |
|---|---|---|---|
| B1 | Loopback bind & Windows reuse guard | Start `DashboardHealthServer(cfg)` | `server.host == "127.0.0.1"`, `server.port > 0`, `server._httpd.allow_reuse_address is False` |
| B2 | `GET /` headers & in-memory token | `GET /` with exact `Host: 127.0.0.1:<port>` | `200`, `Content-Security-Policy` contains `connect-src 'self'` and `frame-ancestors 'none'`, `Cache-Control: no-store`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`, **no** `Access-Control-Allow-Origin`; body contains `<script id="mimi-live">` with `server.token`; disk `worker_dashboard.html` has `"live":false` and does **NOT** contain `server.token` |
| B3 | Missing / wrong token | `GET /api/health` without header & with wrong `X-Mimi-Token` | `401` JSON |
| B4 | Strict `Host` validation | `GET /api/health` with `Host: evil.com:<port>` and `Host: localhost:<port>` | `403` JSON |
| B5 | Cross-site fetch rejection | `GET /api/health` with valid token + `Sec-Fetch-Site: cross-site` | `403` JSON |
| B6 | `GET`-only enforcement | `POST`, `PUT`, `DELETE`, `PATCH`, `OPTIONS`, `HEAD` on `/` and `/api/health` | `405` with `Allow: GET` |
| B7 | Authenticated `/api/health` | `GET /api/health` with exact `Host`, `Sec-Fetch-Site: same-origin`, valid `X-Mimi-Token` | `200` JSON matching `inspect_dispatch_health()` schema (`schema_version == 1`, `elapsed_ms`, `batches`, `workers`, `db`, `inbox`, `summary`) |
| B8 | Clean idempotent shutdown | Call `server.stop()` twice | Finishes in `< 1.0s`, `server.is_running is False`, subsequent TCP connect refused |

### Group C — CLI, Launcher & Static Invariants
| ID | Case | Check | Expected |
|---|---|---|---|
| C1 | `mimi dashboard --json` | Invoke `cli.main(["--config", ..., "--json", "dashboard"])` | Exit `0`, valid JSON health payload, zero DB mutations |
| C2 | `mimi dashboard --serve` Ctrl+C | Mock `time.sleep` to raise `KeyboardInterrupt` once | Exit `0`, server stops cleanly, stdout does NOT contain `server.token` |
| C3 | `run_launcher()` lifecycle | Monkeypatch `auto_sync`, `auto_start`, `input` returning `"0"`, `EOFError`, and `KeyboardInterrupt` | Server starts once, `stop()` called in every exit path, exit `0`, banner prints `http://127.0.0.1:` URL |
| C4 | Static invariants | AST check `src/mimi/ops/protocol.py` + load `config/default_config.json` | Zero `mimi.*` imports in `protocol.py`; `derived_db_path == ""` and `priconne_tl_root == ""`; `SCHEMA_VERSION == "2"` |

---

## 3. Verification Gates (Exact Commands)

```powershell
$env:PYTHONUTF8="1"
$env:PYTHONDONTWRITEBYTECODE="1"
$env:PYTEST_ADDOPTS="-p no:cacheprovider"

py -3.12 -m ruff check --no-cache tests src/mimi/cli.py src/mimi/ops/health.py src/mimi/ops/dashboard.py src/mimi/ops/wizard.py src/mimi/ops/auto_flow.py
py -3.12 -m pytest -q --tb=short
```

*(Also run `py -3.12 -m ruff check --no-cache src tests` if clean across repo; note any unrelated pre-existing findings without modifying out-of-scope files.)*

---

## 4. Disposable Live-Copy Smoke (Non-Production Copy Only)

Run inside Python `tempfile.TemporaryDirectory()` copying live `data/mimi.db` + `data/skill_effects/state.json` (never touching live `data/`, `workspace/`, `PriconneRe-TL/`, or `local_config.json`):
1. Run `auto_start(tmp_cfg, mode="hybrid", batches=2, open_browser=False)`.
2. Start `DashboardHealthServer(tmp_cfg)` and send authenticated `GET /api/health` -> assert `200`, `overall == "healthy"`, and measure wall-clock latency (`< 500ms` — report exact ms!).
3. Inject dummy `bad.py` into `b02/` -> `GET /api/health` -> assert `b02.health == "error"`, `hygiene_errors` mentions `bad.py`, `b01.health == "healthy"`.
4. Delete `bad.py` -> `GET /api/health` -> assert `b02.health == "healthy"`, `overall == "healthy"`.
5. Stop server -> assert `stop()` `< 1s` and subsequent connection refused.
6. Confirm live `worker_dashboard.html` (if generated) contains `"live":false` and **never** contains `server.token`.
7. Re-hash live protected files -> confirm **100% identical SHA-256** to step 1 preconditions.

---

## 5. Hygiene, Commit, Merge & Push (Only If ALL Gates Are GREEN)

1. Run `git status -sb` and `git diff --check`.
2. Ensure only PR 7B files are staged:
   - `src/mimi/ops/health.py`
   - `src/mimi/ops/dashboard.py`
   - `src/mimi/ops/wizard.py`
   - `src/mimi/ops/auto_flow.py`
   - `src/mimi/cli.py`
   - `tests/test_pr7b_live_health.py`
   *(Plus any minimal test/lint fix strictly required inside those files. Do NOT touch or stage unrelated/untracked local files.)*
3. Commit on `feat/live-batch-health-p7b`, push branch to `origin`, merge into `main` cleanly (`--no-ff` or repository convention matching PR 7A `8aa36926`), push `origin/main`.
4. Clean up any leftover `__pycache__`/`.pytest_cache` only inside the temp smoke folder (already auto-removed by `TemporaryDirectory`). Do not run `rm -rf` or `git clean`.
5. Publish verification report to `ImaterialC/A` at `Mimi/Reports/2026-12-25_MIMI_PR7B_Live_Health_Verification.md` with exact command outputs, `elapsed_ms`, commit SHAs, and live SHA-256 checks.
6. On ANY unexpected production bug / root-cause failure or failed gate that cannot be resolved by a trivial lint/test fix, **STOP without merging or pushing**, preserve evidence, and escalate to Smart Agent.
