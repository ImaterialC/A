# Leave-it-to-Mimi — PR 7B Implementation Report & Chores Handoff

**Date:** 2026-12-25  
**Repo / Branch:** `ImaterialC/Leave-it-to-Mimi` — `feat/live-batch-health-p7b` (branched from `main` @ `8aa36926991df204ed14e9267b9cae50c0f913e2`)  
**Plan Reference:** `ImaterialC/A@b031955cf82bca16538cf5c019c616371c4a2fd6` (`Mimi/Plans/2026-12-25_MIMI_PR7B_Live_Batch_Health_Implementation_Plan.md`)  
**Status:** Core coding complete & `py_compile` passed — **uncommitted working tree, ready for Chores Agent testing, review, hygiene check, commit, merge, and push**.

---

## [HANDOFF: READY FOR TESTING & CHORES]

### Changes
5 files touched (1 new, 4 modified); `src/mimi/ops/protocol.py`, `src/mimi/db/store.py` (`SCHEMA_VERSION = "2"`), and `config/default_config.json` were left untouched:

- **`src/mimi/ops/health.py` [NEW]** *(stdlib-only HTTP/threading/secrets + internal read-only `mimi.*` helpers)*
  - `inspect_dispatch_health(cfg, *, check_github=False)`:
    - Strictly read-only inspection covering frozen `manifest.json`/`state.json`/`out/<id>/` SHA-256 verification, Agent job-folder hygiene walk (all stray `FORBIDDEN_SCRIPT_EXTS` scripts + symlinks/reparse points, non-short-circuiting across sibling batches), input file SHA-256 integrity, non-mutating `.worker.lock` probe (`"r+b"` only — never creates absent lock files), `results/` + `_out*.txt` activity timestamp (`ACTIVE_MTIME_SECONDS = 300`), single-pass live-write-tolerant `results/` scan (transient `mkstemp` retry + lightweight structural/binding validation), Hybrid `.collected_packs.json` sync check, lazy `inbox/` ZIP verification (per-file error isolation), batched 500-ID read-only `mimi.db` receipt/review/flag/drift inspection (plus `skill_effects/state.json` drift), cross-lane digest conflict & overlap detection, and opt-in GitHub PR inspection (`check_github=True` only).
    - Keeps loading the latest completed run (`RECEIVED` / `CLOSED`) read-only when `pointer.active` is `False` so open browser tabs transition smoothly instead of showing an error.
  - `DashboardHealthServer`:
    - `ThreadingHTTPServer` subclass bound strictly to `127.0.0.1:<ephemeral_port>` with `allow_reuse_address = False`, `daemon_threads = True`, `protocol_version = "HTTP/1.0"`, `Connection: close`, and no-op `log_message()`.
    - `GET`-only (`405` + `Allow: GET` on `POST`/`PUT`/`DELETE`/`PATCH`/`OPTIONS`/`HEAD`), strict `client_address[0] == "127.0.0.1"` and exact `Host == f"127.0.0.1:{port}"` check (`403`), `Sec-Fetch-Site` check (`403` when present and `!= "same-origin"`), per-launch `secrets.token_urlsafe(32)` validated via `secrets.compare_digest` on `X-Mimi-Token` (`401`), zero `Access-Control-Allow-Origin` headers, `Cache-Control: no-store`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`.
    - Clean URL `http://127.0.0.1:<port>/` with in-memory `<script id="mimi-live">` bootstrap token injection on `GET /` (disk `worker_dashboard.html` always remains `{"live":false}` with zero token), plus HTTP `Content-Security-Policy` header with `connect-src 'self' https://api.github.com` and `frame-ancestors 'none'`.
    - Idempotent `start()`/`stop()` and context manager (`__enter__`/`__exit__`).
- **`src/mimi/ops/dashboard.py` [MODIFY]**
  - Split into pure read-only `build_view(...)`, `render_html(view, *, live_config=None)`, `render_live_html(cfg, *, live_config=None)` (zero disk writes), and backward-compatible `render(...)` (writes `live: false` static snapshots).
  - Added `'self'` to `<meta http-equiv="Content-Security-Policy">` `connect-src`.
  - Added health toolbar: mode badge (`Live (127.0.0.1)` / `Offline Snapshot (file://)` / `Offline (Server stopped)`), **`Check Batch Health`** button, opt-in **30s auto-refresh** toggle (paused when tab hidden or offline), opt-in **Include GitHub PRs** toggle (shown only when GitHub board is active), **`Copy Serve Command`** (`mimi dashboard --serve --open`) offline helper, `aria-live="polite"` banner, `#global-issues` alert box (with `Reload Dashboard` action when `health.run_id !== view.run`), and **in-place DOM patching** preserving `<details>` state and scroll position.
  - Uses `AbortController` + `AbortSignal.any([ctrl.signal, AbortSignal.timeout(15000)])` (with fallback) and degrades cleanly to offline mode on network/`401`/`403` errors.
- **`src/mimi/ops/wizard.py` [MODIFY]**
  - Extended `open_dashboard(path, requested, *, url=None)` to open the live loopback URL when provided while preserving `file://` default.
- **`src/mimi/ops/auto_flow.py` [MODIFY]**
  - `run_launcher()` automatically starts `DashboardHealthServer(cfg)` (graceful offline fallback if bind fails), displays `Live Dashboard: http://127.0.0.1:<port>/` in the banner, passes `dashboard_url` to `auto_start()` and `_handle_active_resume()`, catches `KeyboardInterrupt` cleanly (exit `0`), and always tears down the server in `finally:`.
  - `auto_status()` now embeds full `inspect_dispatch_health(cfg, check_github=check_github)` diagnostics into static `worker_dashboard.html` and also handles the latest `RECEIVED`/`CLOSED` run when `pointer.run_id` exists.
- **`src/mimi/cli.py` [MODIFY]**
  - Added `mimi dashboard [--serve] [--open] [--port PORT] [--github]` with strict `0..65535` port validation, aliasing safety check, non-mutating JSON health output, static refresh on `--open`/text output, and instant-`Ctrl+C` Windows `time.sleep(0.25)` serve loop.

### Design Rationale / Adjustments
- **In-memory token bootstrap instead of `?token=...` query string:** Avoids leaking the per-launch secret into browser history, bookmarks, or Windows `ShellExecute` args, and keeps `F5` reload working cleanly. Same-origin policy + zero CORS + strict `Host` + `Sec-Fetch-Site` + `X-Mimi-Token` protects `/api/health`.
- **Non-mutating lock probe + activity heuristic:** Probing `.worker.lock` with `"r+b"` avoids ever creating `.worker.lock` files during read-only inspection, while the `300s` mtime heuristic marks active Agents thinking between `batch` and `step` as `running`.
- **Cross-lane conflict check includes collected receipts:** If a complete Agent checkpoint exists on a pack that already has a committed DB receipt (e.g., collected via ZIP/GitHub), `health.py` still computes its digest to detect conflicting content against the receipt.
- **Drift checks skipped for `RECEIVED` / `CLOSED` runs:** Avoids false snapshot/target-drift errors once a run finishes and subsequent pipeline steps update DB rows.

### Verification Status (So Far)
- **PASS:** `py -3.12 -m py_compile` on changed PR 7B files (exit 0).
- **PASS:** Scoped Ruff (`tests/test_pr7b_live_health.py`, `src/mimi/cli.py`, `src/mimi/ops/{health,dashboard,wizard,auto_flow}.py`): `All checks passed!`.
- **PARTIAL / REVERIFICATION NEEDED:** Focused `tests/test_pr7b_live_health.py` passed 37/38 before the `_classify_health()` precedence fix, and `test_a5_running_lock_and_mtime` + `test_a8_overlap_and_conflict` passed 2/2 afterward (4.26s). Full `pytest -q`, full `tests/test_pr7b_live_health.py` rerun, disposable live-copy smoke (`< 500ms`), and `git diff --check` remain for Chores Agent.

### Post-Blocker Repair Addendum (2026-12-25)
- `src/mimi/ops/health.py`:
  - Removed stale `is_active = bool(pointer.get("active")) ...` line in `_inspect_db_readonly()` that shadowed the `is_active` parameter and caused `NameError`.
  - Updated `_classify_health()` precedence to `error > collected > attention > running > healthy` so cross-lane overlap / held / DB-flag warnings surface as `attention` even while an Agent batch is `running`.
- `src/mimi/cli.py`:
  - Sorted `mimi.ops.wizard` imports (`I001`).
- `tests/test_pr7b_live_health.py`:
  - Set `agent_wave` to `soft_ordinary_entries=4, hard_ordinary_entries=10` (synthetic DB packs share `unit_id=103601` with `[4, 6, 2, 3, 2]` entries), producing `b01` (`w01`, `w02`) and `b02` (`w03`, `w04`, `w05`); updated `test_a2_healthy_readonly` worker set assertion accordingly.
  - Removed redundant `"responses/" +` prefix in `return_zip()` (`protocol.response_name()` already includes `responses/`).
  - Inserted matching `ops_receipt:v1:...` rows in `test_a11_received_state`.
  - Matched `b'<script id="mimi-live" type="application/json">'` in `test_b2_headers_and_static`.

### Test Focus
1. Read-only guarantees & `< 500ms` latency (zero byte/mtime changes on `mimi.db`, `state.json`, `results/`, `inbox/`, and absent `.worker.lock` not created).
2. Non-aborting fault isolation (hygiene `.py`/`.ps1`, tampered inputs/manifest, corrupt checkpoint, broken ZIP, DB/skill drift, cross-lane conflict/overlap, post-completion `RECEIVED`/`CLOSED` handling, live-write transient file tolerance).
3. `DashboardHealthServer` security (`127.0.0.1` binding, `allow_reuse_address is False`, CSP header with `'self'` and `frame-ancestors 'none'`, no CORS header, no token on disk/URL, `401` missing/wrong token, `403` bad `Host`/`Sec-Fetch-Site`, `405` non-`GET`, clean `< 1s` `stop()`).
4. Launcher & CLI (`mimi dashboard --json`, `mimi dashboard --serve` Ctrl+C exit, `run_launcher()` startup/teardown on `0`/`EOFError`/`KeyboardInterrupt`).
5. Static invariants (`protocol.py` zero `mimi.*` imports, portable `config/default_config.json`, clean `git diff --check`).

### Post-Latency Optimization Addendum (2026-12-25)
- Root cause of 1,376 ms cold `/api/health` on Windows:
  1. `handle.read(MAX_RESPONSE + 1)` requested a 16 MiB CPython buffer allocation per file across 324+ small pack JSONs (~300 ms overhead vs `handle.read(info.st_size + 1)`).
  2. Sequential file SHA-256 hashing and sequential batch inspection (~700 ms cold right after `auto_start()`).
  3. Re-parsing the full `data/skill_effects/state.json` on every health check (~77 ms) and opening `mimi.db` twice.
- Fixes in `src/mimi/ops/health.py`:
  - Size-bounded exact read (`handle.read(info.st_size + 1)` instead of `limit + 1`) in `_sha256_file_readonly()` and `_read_bytes_readonly()`.
  - `os.scandir()` hygiene walk & pack directory indexing + parallel `ThreadPoolExecutor` (`_HASH_WORKERS = 8` for input hashing, `<= 4` workers across multiple batches/workers).
  - Single read-only SQLite connection per health check (`_parse_snapshot_row` reused inside the same connection).
  - `(size, mtime_ns, ino)`-keyed slim `{gid: (removed, status)}` cache for `data/skill_effects/state.json`.
- Observed disposable live-copy smoke after fix (2 Hybrid batches, 11 segments, 324 packs, 1,946 entries, 2,258 targets):
  - Cold HTTP #1: **369.9 ms** (`inner 368 ms`), Warm HTTP #2–#4: **164.6–181.3 ms** (`inner 162–179 ms`).
  - Hygiene inject `bad.py`: **PASS** (`181 ms`); clear: **PASS** (`172 ms`); `stop()`: **80.8 ms**; static dashboard check: **PASS**.
  - Scoped Ruff: **PASS** (`All checks passed!`).
  - Remaining for Chores Agent: full `pytest -q`, full live-copy smoke verification (incl. live protected SHA-256 equality & TCP refused), `git diff --check`, commit, merge `--no-ff` to `main`, push, and verification report in `ImaterialC/A`.
- Author `tests/test_pr7b_live_health.py` per `Mimi/Plans/2026-12-25_MIMI_PR7B_Chores_Test_Plan.md`.
- Run `py -3.12 -m ruff check src tests` (fix only lint findings introduced by PR 7B if any) and `py -3.12 -m pytest -q`.
- Run disposable live-copy smoke (measure `GET /api/health` `< 500ms`, inject/remove `bad.py` in `b02/`, verify live production SHA-256 unchanged).
- If all gates pass, verify hygiene (`git status`, `git diff --check`), commit PR 7B on `feat/live-batch-health-p7b`, merge into `main`, push `feat/live-batch-health-p7b` and `main`, and publish verification report to `ImaterialC/A`.
