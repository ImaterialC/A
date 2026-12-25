# Leave-it-to-Mimi — PR 7B Implementation Plan: Built-In Live Batch Health Checker & Local Loopback Dashboard Server

**Date:** 2026-12-25  
**Status:** Ready for Owner Review & Coding Agent Handoff  
**Target Repo & Baseline:** `ImaterialC/Leave-it-to-Mimi` — `feat/live-batch-health-p7b`, branched cleanly from `main` @ `8aa36926991df204ed14e9267b9cae50c0f913e2` (PR 7A verified: `ImaterialC/A@07c4296e`)  
**Parent Architecture Plan:** `ImaterialC/A@69cc7614e315229546d1eff7e6ab1986030c2c7b` (`Mimi/Plans/2026-12-25_MIMI_PR7_MultiWorker_Agent_Final_Plan.md`, §§1, 3, 5, 6.6, 7)

---

## 1. Goal Description

PR 7A delivered the single-folder nested Hybrid architecture (`b01..bM` -> `w01..wN`), `--segment wXX`, `.collected_packs.json` convergence, safe incremental collection, and a static 3-prompt `worker_dashboard.html`.

PR 7B completes the operational observability loop by adding:
1. **Strictly read-only live health engine (`src/mimi/ops/health.py`):**
   - `inspect_dispatch_health(cfg, *, check_github=False)` inspects frozen manifest/out integrity, Agent job-folder SHA-256 integrity, job hygiene (all stray `.py`/`.ps1`/`.bat`/etc. scripts), live `bXX`/`wXX` checkpoint progress & activity timestamps, non-mutating `.worker.lock` running probes, `inbox/` ZIP validity, read-only `mimi.db` drift/flags/receipts/conflicts, `skill_effects/state.json` drift, cross-lane overlap, and opt-in GitHub PR status — completing locally in **`< 500ms`** without touching or mutating any DB, state file, checkpoint, lock, or inbox archive.
   - Stdlib-only `DashboardHealthServer` bound strictly to `127.0.0.1:<ephemeral_port>` (`GET`-only, strict `Host` validation, `X-Mimi-Token` auth, no wildcard CORS, zero disk writes on HTTP requests, clean non-hanging shutdown).
2. **Live + Offline-Resilient Dashboard (`src/mimi/ops/dashboard.py`):**
   - Adds a working **`Check Batch Health`** button, optional **30s auto-refresh** toggle, opt-in **Include GitHub PRs** toggle, live/offline mode pill, and in-place DOM updates that preserve scroll position and expanded `<details>`.
   - Degrades cleanly on `file://` or after `mimi.bat` stops: shows the embedded offline snapshot, pauses auto-refresh, and provides a one-click **`Copy Serve Command`** (`mimi dashboard --serve --open`) instead of cryptic JS fetch errors.
3. **Zero-Friction Launcher & CLI Integration (`src/mimi/ops/auto_flow.py`, `src/mimi/ops/wizard.py`, `src/mimi/cli.py`):**
   - `run_launcher()` (`mimi.bat`) automatically starts `DashboardHealthServer` on startup, opens `http://127.0.0.1:<port>/` for Option 1 (Start / Resume), displays the live URL in the banner, and tears the server down cleanly on `0. Exit`, `EOFError`, or `Ctrl+C` (never hanging `mimi.bat`).
   - Adds `mimi dashboard [--serve] [--open] [--port PORT]` and upgrades `mimi auto-status` to embed the full `inspect_dispatch_health()` snapshot into static `worker_dashboard.html`.

**Hard Constraints Preserved:**
- Python 3.12 stdlib-only (`http.server`, `threading`, `secrets`, `urllib.parse` — zero third-party deps).
- `SCHEMA_VERSION = "2"` untouched; `config/default_config.json` untouched & portable (`derived_db_path: ""`, `priconne_tl_root: ""`).
- `src/mimi/ops/protocol.py` **untouched** (zero `mimi.*` imports invariant stays 100% intact).

---

## 2. Pre-Coding Deep Audit: 7 Flaws & Traps Caught Early

> [!IMPORTANT]
> Thorough inspection of the PR 7A codebase (`8aa36926`) uncovered **7 subtle runtime, security, and performance traps** that must be handled explicitly by the coding agent:

1. **CSP Blocker in `dashboard.py` (`connect-src`):**
   - Current `<meta http-equiv="Content-Security-Policy">` in `dashboard.py` sets `connect-src https://api.github.com;` (without `'self'`). Because browsers enforce the intersection of `<meta>` and HTTP CSP headers, `fetch('/api/health')` on `http://127.0.0.1:<port>/` would be **silently blocked by CSP**.
   - **Fix:** Update `<meta>` CSP to `connect-src 'self' https://api.github.com;` and emit HTTP header `Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self' https://api.github.com; base-uri 'none'; form-action 'none'; frame-ancestors 'none'` on `DashboardHealthServer`.

2. **Token Leakage in URL Bar / Browser History (`?token=...` vs. In-Page Bootstrap):**
   - Plan Rev 3 §7 sketched opening `http://127.0.0.1:<port>/?token=...`, which leaks the per-launch secret into browser history, bookmarks, Windows `ShellExecute` command lines, and breaks `F5` reload once stripped via `history.replaceState`.
   - **Better Security + UX Pattern (Recommended):** Open clean **`http://127.0.0.1:<port>/`** (zero token in URL!). `DashboardHealthServer` injects `<script id="mimi-live" type="application/json">{"live":true,"apiUrl":"/api/health","token":"<secret>"}</script>` **strictly in-memory** when serving `GET /` (disk `worker_dashboard.html` always stays `{"live":false}`).
   - **Why this is strictly stronger:** Same-Origin Policy (zero `Access-Control-Allow-Origin` headers) prevents any foreign tab/origin from reading `GET /`; strict `Host == f"127.0.0.1:{port}"` defeats DNS rebinding; `Sec-Fetch-Site` check (`!= "same-origin"` -> `403` when present) and `X-Mimi-Token` (`secrets.compare_digest`) defeat cross-origin/unauthenticated calls to `/api/health`; `F5` reload works forever; zero secrets in URLs, history, logs, or disk files.

3. **Windows Port Hijacking via `allow_reuse_address = True`:**
   - Python's `HTTPServer` defaults to `allow_reuse_address = True`. On Windows (`SO_REUSEADDR`), this permits another local process to bind the exact same port.
   - **Fix:** Subclass `ThreadingHTTPServer` with `allow_reuse_address = False` and `daemon_threads = True`.

4. **Fail-Fast & >1s Latency if Reusing `agent_job.observe()` / `collector.verify_pending()` Directly:**
   - `agent_job.observe()` runs `scan_job()` **twice** (reading & full-regex-validating ~4,800 checkpoints × 2 = 9,600 file opens -> 1.5–4s on Windows) and raises on the **first** hygiene or tamper error (hiding sibling batches `b03`/`b04`).
   - `zip_bundle.observe()` raises on the **first** broken ZIP instead of reporting all inbox archives.
   - `collector.verify_pending()` issues **1 SQL query per linked target** (~10,000 SQL queries for 4 batches!) and aborts on the first drifted pack.
   - Note also: `workpack_binding:<workpack_id>` records live in the **`meta`** table (not a column on `workpacks`), as verified in `src/mimi/workpack/binding.py` and `src/mimi/db/schema.sql`.
   - **Fix:** Implement a dedicated, non-aborting, batched read-only inspection path inside `health.py`:
     - Batched SQL queries (chunked by 500 IDs) across `meta`, `workpacks`, `workpack_items`, and `entries LEFT JOIN translations` (`~15–40ms` total!).
     - Single `os.scandir(results)` + lightweight structural/binding JSON check (`json.loads`, skipping `protocol.decode()`'s redundant re-encode roundtrip) + 100ms retry tolerance for transient `tempfile.mkstemp()` files created mid-write by `protocol.atomic()` (`tolerate_live_writes=True`).
     - Lazy `out/wXX/` packet loading for `inbox/` ZIP verification (0ms when `inbox/` has no `.zip` files).
     - Non-mutating `.worker.lock` probe using `"r+b"` (never `"a+b"`, so absent lock files are never created!) + immediate unlock, combined with recent checkpoint/`_out*.txt` mtime (`<= 300s` with `pending > 0`) so an Agent thinking between `batch` and `step` accurately shows **`Running`** instead of falsely appearing idle.

5. **Console Corruption & `mimi.bat` Exit Hangs:**
   - Default `BaseHTTPRequestHandler.log_message()` writes access logs to `stderr`, which would overwrite the interactive `mimi.bat` terminal menu on every 30s auto-refresh.
   - Keep-alive HTTP/1.1 sockets can stall `shutdown()`.
   - `Ctrl+C` in `run_launcher()` currently raises an unhandled `KeyboardInterrupt`, returning non-zero and triggering `if errorlevel 1 pause` in `mimi.bat`.
   - **Fix:** Override `log_message()` to no-op, keep `protocol_version = "HTTP/1.0"` + explicit `Connection: close`, `daemon_threads = True`, `poll_interval=0.25`, `try ... finally: server.stop()`, and catch `KeyboardInterrupt` cleanly in `run_launcher()` returning `0`.

6. **DOM Collapse & Stale-Run Drift on Live Refresh:**
   - Rebuilding `#workers` on every click collapses `<details>`, clears textarea selections, and jumps scroll position.
   - If the user closes Run A and starts Run B in `mimi.bat` while Run A's tab is still open, `/api/health` returns Run B's data while the page still shows Run A's prompts.
   - **Fix:** Patch batch/segment DOM nodes **in-place** (`textContent` / `className` / `replaceChildren()`), cancel overlapping fetches with `AbortController` + `AbortSignal.any([ctrl.signal, AbortSignal.timeout(15000)])`, pause 30s polling while `document.visibilityState === "hidden"` or after server disconnect, and render a prominent **`Reload Dashboard`** banner whenever `health.run_id && health.run_id !== view.run`.

7. **Smooth Post-Completion Transition (`RECEIVED` / `CLOSED`):**
   - When `wizard.release(cfg)` closes/completes a dispatch, `.mimi.db.ops.json` sets `active: False` while retaining `run_id`.
   - **Fix:** When `pointer.get("active")` is `False` but `pointer.get("run_id")` exists, `inspect_dispatch_health()` still loads that latest run read-only (`active: False`, `status: "RECEIVED" | "CLOSED"`, receipts & review counts) so an open browser tab cleanly flips to **`Collected` / `Closed`** after `Option 2` instead of flashing a "No active dispatch" error.

---

## 3. User Review Required

> [!NOTE]
> **Confirm two small design choices before coding starts (defaults below are recommended):**
> 1. **Clean URL without `?token=...` (Recommended):** Open `http://127.0.0.1:<port>/` with an in-memory `<script id="mimi-live">` token bootstrap instead of putting `?token=...` in the URL bar/history. `/api/health` still strictly requires `X-Mimi-Token` + strict `Host` + `GET`-only + no CORS.
> 2. **Running activity heuristic:** Treat a batch/worker as `running` when **either** `.worker.lock` is actively held **or** `results/` / `_out*.txt` was modified within the last `300s` while `pending > 0` (so an Agent actively translating between `batch` and `step` shows `Running (last activity Xs ago)` rather than appearing idle).

---

## 4. Architecture & Data Flow

```mermaid
flowchart LR
    subgraph Browser["Browser Tab"]
        UI["worker_dashboard.html\n(Live 127.0.0.1 OR Offline file://)"]
    end

    subgraph Server["DashboardHealthServer (127.0.0.1:ephemeral, stdlib)"]
        G1["GET /\nIn-memory render_html()\n+ <script id='mimi-live'> token"]
        G2["GET /api/health[?github=1]\nHost + Sec-Fetch-Site + X-Mimi-Token"]
    end

    subgraph Engine["inspect_dispatch_health(cfg, check_github=False)"]
        F1["Frozen manifest & out/ SHA-256"]
        F2["jobs/bXX|wXX hygiene, inputs,\nresults/ scan, .worker.lock probe"]
        F3["inbox/ ZIP inspect (lazy)"]
        F4["open_workspace_readonly(mimi.db)\nReceipts, flags, batched drift"]
        F5["skill_effects/state.json drift\n+ cross-lane conflict/overlap"]
        F6["Optional GitHub Board.observe()\n(only if check_github=True)"]
    end

    UI -- "F5 / Open (clean URL)" --> G1
    UI -- "Check Batch Health / 30s toggle\nX-Mimi-Token header" --> G2
    G1 --> Engine
    G2 --> Engine
    UI -. "file:// or server stopped" .-> Snap["Embedded <script id='snapshot'>\n+ Copy Serve Command"]
```

---

## 5. Proposed Changes (Module-by-Module)

### Component 1: Read-Only Health Engine & Loopback Server

#### [NEW] `src/mimi/ops/health.py`

Strictly Python 3.12 stdlib + internal `mimi.*` read-only helpers (zero third-party deps, zero DB/disk mutations).

##### A. `inspect_dispatch_health(cfg: MimiConfig, *, check_github: bool = False) -> dict[str, Any]`
1. **Pointer & Run Resolution:**
   - Start timer (`t0 = time.perf_counter()`).
   - Read `pointer = manifest.get_pointer(cfg)` (read-only).
   - If no `pointer.get("run_id")`: return clean inactive payload (`active: False, run_id: None, overall: "idle", ...`).
   - Load `directory, run, manifest_sha, state` via `manifest.load_run(cfg)`. Wrap in `try/except (OSError, ValueError, KeyError)` so tampered `manifest.json` / corrupt `state.json` produces an `overall: "error"` report with `global_issues` instead of a 500 error.
   - `is_active = bool(pointer.get("active")) and state.get("status") != "CLOSED"`.

2. **Read-Only `mimi.db` Snapshot, Receipts, Review & Batched Drift (`_inspect_db_readonly`):**
   - If `not cfg.workspace_db_path.is_file()`: record global error `"Workspace database mimi.db is missing."`.
   - Else open with `open_workspace_readonly(cfg.workspace_db_path)` (never `WorkspaceStore`!):
     - **Snapshot Identity Check:** `inspect_workspace_snapshot_readonly(cfg.workspace_db_path)` -> compare `profile`, `snapshot_id`, `db_sha256`, `glossary_sha256`, `resolved_units_sha256` against `run`. On mismatch, add global error `"Workspace snapshot or glossary changed since dispatch freeze."`.
     - **Receipts (1 SQL query):** `SELECT key, value FROM meta WHERE key LIKE ?` with `f"ops_receipt:v1:{run_id}:%"`. Validate `manifest_sha256`, `binding_sha256`, `worker_id`, `sorted(targets) == pack["target_ids"]`. Record any receipt mismatch on the corresponding pack/worker as `"error"`.
     - **Review Counts & Per-Worker Flag Counts (batched 500-ID chunks):** Query `entries e LEFT JOIN translations t USING(entry_id) WHERE e.entry_id IN (...)` for all receipt targets -> compute global `review` (`drafts`, `hard_flags`, `soft_flags`, `approved`) plus per-worker `hard_flags` / `soft_flags`.
     - **Pending Ordinary Pack DB Drift (batched 500-ID chunks, skipped when `state["status"] == "CLOSED"`):**
       - Only for uncollected ordinary packs (`pid not in receipts` and `packet_type(spec) != "skill_effects"`):
         1. Batch-fetch `workpacks` (`workpack_id, status`) -> verify `status == "OPEN"`.
         2. Batch-fetch `meta` (`key IN ('workpack_binding:' || pid, ...)`) -> parse binding JSON, verify `binding_sha256`, `generation_id`, `include_skill_action_regex is False`, `representative_entry_ids == spec["entry_ids"]`, `linked_entry_count == len(spec["target_ids"])`, and identity fields.
         3. Batch-fetch `workpack_items` (`workpack_id, entry_id, source_sha256, linked_entries_json`) -> verify `compute_binding_sha256(linked) == spec["linked_sha256"]` and collect all target `entry_id`s.
         4. Batch-fetch `entries LEFT JOIN translations` for all linked targets -> check `presence_status == "ACTIVE"`, `source_sha256`, `last_snapshot_id`, `sha256_text(context_json)`, `status == prior_status`, `origin == prior_origin`, `compute_prior_en_sha256(en_text) == prior_en_sha256`, and `not is_protected_translation(...)`.
       - Record every drifted `workpack_id` on its owner `worker_id` (and parent `batch_id` in Hybrid) without aborting remaining checks.
   - **Pending Skill Effects State Drift (read-only):**
     - If uncollected `skill_effects` packs exist and `state["status"] != "CLOSED"`: read `skill_state_path(cfg)` via `load_skill_state()`. Flag missing `state.json` or any pending skill group that is missing, `removed`, or no longer `PENDING`/`STALE`.

3. **Frozen `out/` & Agent Job Folder Inspection (`_inspect_agent_folder`):**
   - For each `bXX` (Hybrid with `agent` lane) or `wXX` (Agent mode):
     - **Frozen `out/<id>/` check:** Verify `ASSIGNMENT.json` against `assignment_sha256`, `helper.py` against `helper_sha256`, `AGENTS.md` against `agents_md_sha256`, and `rules_path` against `rules_sha256`.
     - **Job folder existence:** Check `folder = safe_path(jobs_root, id)`. If missing -> `"error"`, `missing_folder: True`.
     - **Hygiene walk (`_scan_job_hygiene`):** `os.walk(folder, followlinks=False)` checking for symlinks/reparse points and any file with `suffix.lower() in FORBIDDEN_SCRIPT_EXTS` except root-level `_PROTECTED_SCRIPTS` (`worker.py`, `check_bundle.py`, `helper.py`). Collect ALL stray paths (capped at 20) as `"error"`.
     - **Input SHA-256 verification:** Verify `ASSIGNMENT.json`, `rules_path`, `worker.py`, `AGENTS.md` (if frozen), and every `packs/<pid>.workpack.json` against `spec["packet_sha256"]` (from `manifest.json`, avoiding redundant reads of `out/bXX/packs/`). Collect all tampered/missing input files as `"error"`.
     - **Non-mutating `.worker.lock` probe (`_probe_lock_readonly`):** Open existing `.worker.lock` with `"r+b"` only (never `"a+b"`), attempt non-blocking `msvcrt.locking(LK_NBLCK)` / `fcntl.flock(LOCK_EX|LOCK_NB)` and immediately unlock (`LK_UNLCK` / `LOCK_UN`). Never creates or modifies the file.
     - **Activity timestamp:** Track latest `st_mtime` across `results/` entries and `_out*.txt` files -> compute `last_checkpoint_mtime` (ISO-8601 + epoch) and `last_activity_age_seconds`.
     - **Live `results/` scan (tolerant of live writes):**
       - Build expected checkpoint filename map `{checkpoint_name_for(pid, eid): (pid, seg_id, eid, spec)}` directly from `manifest.json`.
       - Scan `results/` via `os.scandir()`. If an unexpected non-`.json` filename appears (e.g., `tempfile.mkstemp()` mid-atomic-replace during live write), sleep `0.1s` and re-scan once before flagging `"Unknown result file(s)"` as `"error"`.
       - For each expected checkpoint file present: read bytes and parse via `json.loads` (retrying once after `0.05s` on `FileNotFoundError`/`OSError`/`ValueError` to tolerate live replacement). Verify `assignment_id`, `workpack_id`, `binding_sha256`, `packet_sha256`, `entry_id`, and presence of valid `"en"` (str) or `"hold"` (non-empty str <= 500 chars).
       - Aggregate per-batch and per-segment (`wXX`) `saved`, `held`, `pending`, `complete_packs`, `corrupt_checkpoints`, and for complete uncollected packs compute `response_digest()` for cross-lane conflict detection!
     - **`.collected_packs.json` validation (Hybrid):** Validate JSON schema if present; report stale sync (`"attention"`) if any pack in `bXX` already has a committed DB receipt yet is missing from `bXX/.collected_packs.json` (only while `bXX` still has remaining work).

4. **`inbox/` ZIP Validity Inspection (`_inspect_inbox_readonly`):**
   - Only when `zip` lane is active (`mode == "zip"` or `"zip" in published_lanes`).
   - Scan `workspace/inbox/` and `workspace/inbox/<run_id>/` within `MAX_INBOX_BYTES`.
   - If `.zip` files exist, lazily load `manifest.frozen_worker()` ONLY for the `worker_id`s referenced in `RETURN.json`, call `zip_bundle.inspect_archive(raw, run_id, workers_map)` inside per-file `try/except`:
     - Valid archive for this run -> record `valid_archives`, `zip_ready_packs` per `worker_id`, and `response_digest(reply)` per pack.
     - Archive for another run -> increment `ignored_other_run`.
     - Broken/tampered archive identifying this run (or inside `inbox/<run_id>/`) -> record `"error"` (attached to `worker_id` if parseable, else `global_issues` + `inbox.broken_archives`).
     - Unidentifiable archive in root `inbox/` -> record `"attention"` diagnostic.

5. **Opt-In GitHub PR Inspection (`check_github=True` only):**
   - Strictly skipped when `check_github=False` (zero network calls by default!).
   - When `check_github=True` and GitHub lane is published (`state.get("publication_sha")`):
     - Call `github.Board(cfg.ops.credential_name).observe(run, state, workers)` inside `try/except (OSError, ValueError)` so credential/network failures populate `github_error` without aborting local health.
     - Merge `pr`, `github_delivery`, `complete_packs`, and pack digests for cross-lane conflict/overlap checks.

6. **Cross-Lane Conflict & Overlap Detection:**
   - **Digest conflict (`"error"`):**
     - Any complete candidate (Agent / ZIP / GitHub) whose `response_digest()` disagrees with a committed receipt's `canonical_sha256` -> `"error"`.
     - Any uncollected pack with complete deliveries in 2+ lanes whose `response_digest()` values disagree -> `"error"`.
   - **Cross-lane overlap (`"attention"` + `overlap: True`):**
     - In Hybrid mode, if segment `wXX` is active or has local Agent progress in `bXX` (`saved > 0` or `bXX` `running`) AND simultaneously has a waiting ZIP return or open/landed GitHub PR (with uncollected packs) -> set `overlap = True` and add clear overlap warning (`"Overlap: active in bXX Agent and also present in ZIP/GitHub"`).
     - If identical complete deliveries exist across 2+ lanes for an uncollected pack -> surface informational overlap note (`"Duplicate identical delivery across lanes"`).

7. **Canonical Health JSON Schema Returned by `inspect_dispatch_health()` & `GET /api/health`:**
   ```json
   {
     "schema_version": 1,
     "active": true,
     "run_id": "20261225T120000Z_abcdef123456",
     "mode": "hybrid",
     "profile": "v4-safe-external-1",
     "status": "PARTIAL",
     "lanes": ["agent", "zip", "github"],
     "checked_at": "2026-12-25T12:34:56+00:00",
     "elapsed_ms": 118,
     "github_checked": false,
     "github_error": null,
     "overall": "running",
     "summary": {
       "healthy": 2,
       "running": 1,
       "attention": 0,
       "error": 0,
       "collected": 1
     },
     "packs": { "received": 250, "total": 1000 },
     "review": { "drafts": 0, "hard_flags": 0, "soft_flags": 0, "approved": 1195 },
     "db": { "ok": true, "snapshot_drift": false, "drifted_packs": [], "skill_drift_groups": [] },
     "inbox": { "valid_archives": 1, "broken_archives": [], "ignored_other_run": 0, "diagnostics": [] },
     "global_issues": [],
     "batches": {
       "b01": {
         "id": "b01",
         "health": "running",
         "status": "312/1195 saved · 0 held · 883 pending · 65/251 packs complete · Running (last activity 14s ago)",
         "running": true,
         "lock_active": false,
         "last_activity_age_seconds": 14,
         "saved": 312,
         "pending": 883,
         "held": [],
         "complete_packs": 65,
         "received": 0,
         "pack_count": 251,
         "hygiene_errors": [],
         "integrity_errors": [],
         "db_drift_packs": [],
         "overlap": false,
         "issues": []
       }
     },
     "workers": {
       "w01": {
         "id": "w01",
         "batch_id": "b01",
         "health": "running",
         "status": "Agent: 250/250 saved · 0 held · 0 pending · ZIP: Awaiting ZIP",
         "running": true,
         "active_in_agent": true,
         "overlap": false,
         "collected_via": "",
         "saved": 250,
         "pending": 0,
         "held": [],
         "complete_packs": 28,
         "received": 0,
         "pack_count": 28,
         "pr": null,
         "issues": []
       }
     }
   }
   ```

##### B. `DashboardHealthServer` (Loopback HTTP Server)
- Subclass `ThreadingHTTPServer`:
  - `allow_reuse_address = False`
  - `daemon_threads = True`
- Bound strictly to `("127.0.0.1", port)` (`port=0` default ephemeral).
- `self._token = secrets.token_urlsafe(32)` (generated per launch; never printed to console or written to disk).
- `self._inspect_lock = threading.Lock()` to serialize concurrent health inspections cleanly.
- Properties: `.host` (`"127.0.0.1"`), `.port` (`int`), `.url` (`f"http://127.0.0.1:{self.port}/"`), `.token` (`str`), `.is_running` (`bool`).
- Context manager (`__enter__` / `__exit__`) + idempotent `start()` / `stop()` (`httpd.shutdown()`, `httpd.server_close()`, `thread.join(timeout=2.0)`).
- Request Handler security & behavior:
  - `protocol_version = "HTTP/1.0"` + `Connection: close` (prevents keep-alive shutdown hangs).
  - `log_message(self, format, *args)` overridden to no-op (zero terminal spam in `mimi.bat`).
  - Only `do_GET` implemented; `do_POST`, `do_PUT`, `do_DELETE`, `do_PATCH`, `do_OPTIONS`, `do_HEAD` all return `405 Method Not Allowed` with `Allow: GET` and JSON `{"error": "method_not_allowed"}`.
  - `_validate_request()` on every request:
    1. `client_address[0] == "127.0.0.1"` else `403`.
    2. `Host` header equals exact `f"127.0.0.1:{bound_port}"` else `403`.
  - Common security headers on every response:
    - `Cache-Control: no-store`
    - `X-Content-Type-Options: nosniff`
    - `Referrer-Policy: no-referrer`
    - `X-Frame-Options: DENY`
    - `Connection: close`
    - **No** `Access-Control-Allow-Origin` header ever emitted.
  - Routes:
    - `GET /` (and `/index.html`, `/worker_dashboard.html`):
      - Sends HTTP `Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self' https://api.github.com; base-uri 'none'; form-action 'none'; frame-ancestors 'none'`.
      - Calls read-only `dashboard.render_live_html(cfg, live_config={"live": True, "apiUrl": "/api/health", "token": token})` -> **never writes `worker_dashboard.html` to disk**.
    - `GET /api/health` (optional `?github=1` / `?github=true`):
      - If `Sec-Fetch-Site` header is present and `!= "same-origin"` -> `403 Forbidden`.
      - Verify `X-Mimi-Token` header via `secrets.compare_digest(provided, token)` -> `401 Unauthorized` if missing/wrong.
      - Call `inspect_dispatch_health(cfg, check_github=check_github)` under `self._inspect_lock`.
      - Return `200 OK` JSON (`Content-Type: application/json; charset=utf-8`).
    - All other paths -> `404 Not Found`.

---

### Component 2: Live-Capable & Offline-Resilient Dashboard UI

#### [MODIFY] `src/mimi/ops/dashboard.py`

1. **Pure Read-Only Rendering Split:**
   - Extract `build_view(cfg, directory, manifest, state, progress, receipts, review, *, stale=False, health_report=None) -> dict` and `render_html(view, *, live_config=None) -> bytes` (zero disk writes!).
   - Keep `render(cfg, directory, manifest, state, progress, receipts, review, *, stale=False, health_report=None) -> Path` calling `build_view()` + `render_html(view, live_config={"live": False})` and writing atomically to `directory / "worker_dashboard.html"` and `root(cfg) / "worker_dashboard.html"` (100% backward compatible with all existing callers!).
   - Add `render_live_html(cfg, *, live_config=None) -> bytes` for `DashboardHealthServer`'s `GET /`:
     - Runs `inspect_dispatch_health(cfg, check_github=False)` read-only.
     - If a run exists, builds full `view` with prompts + fresh `health_report` and returns `render_html(view, live_config=live_config)`.
     - If no run exists at all (fresh workspace before first dispatch), renders a clean minimal "No active dispatch" dashboard page (with live `Check Batch Health` button that triggers reload once a dispatch starts!).

2. **HTML / CSS / Client-Side JS Enhancements:**
   - **CSP update:** `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self' https://api.github.com; base-uri 'none'; form-action 'none'">`.
   - **Live bootstrap placeholder:** `<script id="mimi-live" type="application/json">LIVE_CONFIG</script>` (replaced with `{"live":false}` on disk, and with `{"live":true,"apiUrl":"/api/health","token":"..."}` in-memory by `DashboardHealthServer`).
   - **Health Toolbar in `<header>`:**
     - Mode badge (`#mode-pill`): `Live (127.0.0.1)` vs `Offline Snapshot (file://)` vs `Offline (Server stopped)`.
     - **`Check Batch Health`** button (`#btn-check-health`, `type="button"`, `min-height: 36px`, `:focus-visible` outline).
     - **`Auto-refresh (30s)`** checkbox (`#toggle-autorefresh`, opt-in unchecked by default; disabled in `file://` mode; pauses when `document.visibilityState === "hidden"` or after server disconnects).
     - **`Include GitHub PRs`** checkbox (`#toggle-github`, shown only when GitHub lane is active & enrolled; unchecked by default).
     - **Offline helper action** (shown when offline/server-stopped): one-click **`Copy Serve Command`** (`mimi dashboard --serve --open`).
     - **`#health-banner` (`aria-live="polite"`)** + **`#global-issues`** container (shows DB drift, inbox errors, GitHub errors, or `"Active dispatch changed — Reload Dashboard"` button when `health.run_id !== view.run`).
   - **In-Place Live Patching:**
     - Store per-batch (`batchRefs[bid]`) and per-worker/segment (`workerRefs[wid]`) DOM element handles (`card`, `healthBadge`, `overlapBadge`, `statusEl`, `issuesEl`, `countsEl`).
     - On `/api/health` response: patch `#totals`, `#health-banner`, `#global-issues`, and each batch & worker/segment card **in place** using `textContent`/`className`/`replaceChildren()` (zero `innerHTML`, zero `<details>` collapse, zero scroll jump).
     - Update `filterable` statuses and re-apply current active filter pill.
     - Use `AbortController` + `AbortSignal.any([ctrl.signal, AbortSignal.timeout(15000)])` to cancel superseded requests and enforce a clean 15s timeout.
     - On network failure / `401` / non-JSON error: flip cleanly to `Offline (Server stopped)`, uncheck/disable auto-refresh, and show an actionable message with zero uncaught promise rejections.

---

### Component 3: Launcher & CLI Integration

#### [MODIFY] `src/mimi/ops/wizard.py`
- Update `open_dashboard(path, requested, *, url=None)` to open `url` when supplied (else `path.resolve().as_uri()`), returning `{"browser_opened": bool(opened)}` (plus `"dashboard_url": url` when `url` is set).

#### [MODIFY] `src/mimi/ops/auto_flow.py`
1. **`auto_start(..., dashboard_url: str | None = None)`:**
   - Pass `url=dashboard_url` to `wizard.open_dashboard(dash_path, should_open_browser, url=dashboard_url)`.
2. **`auto_status(cfg, *, open_browser: bool = False, check_github: bool = False, dashboard_url: str | None = None)`:**
   - Call `health.inspect_dispatch_health(cfg, check_github=check_github)`.
   - Render static `worker_dashboard.html` embedding `health_report=report` so offline `file://` snapshots carry full integrity/hygiene/drift/inbox diagnostics.
   - Pass `url=dashboard_url` to `wizard.open_dashboard(dash_path, open_browser, url=dashboard_url)` and include `"health"` summary in the returned dict.
3. **`_print_banner(sync_info, *, dashboard_url: str | None = None)`:**
   - When `dashboard_url` is active, print `Live Dashboard:  http://127.0.0.1:<port>/` right below `Active Job`.
4. **`_handle_active_resume(cfg, active, *, dashboard_url: str | None = None)`:**
   - Open `dashboard_url` (if server running) else `dash.resolve().as_uri()`; print both live URL and static fallback path.
5. **`run_launcher(cfg)`:**
   - Instantiate and start `DashboardHealthServer(cfg)` inside `try:` (falling back cleanly to `server = None` with a `[WARN]` line if bind fails).
   - Wrap the entire `while True:` menu loop in `try: ... except KeyboardInterrupt: print("\nExiting Mimi launcher."); return 0` and `finally: if server is not None: server.stop()`.
   - Pass `dashboard_url=server.url if server else None` into `_print_banner`, `_handle_active_resume`, and `auto_start`.
   - Ensure `0. Exit`, `EOFError`, `KeyboardInterrupt`, and post-reset exit all trigger `server.stop()` immediately and return `0`.

#### [MODIFY] `src/mimi/cli.py`
- Add `dashboard` subparser:
  ```python
  p_dash = sub.add_parser(
      "dashboard",
      help="Inspect dispatch health, refresh static dashboard, or serve live loopback health UI",
  )
  p_dash.add_argument("--serve", action="store_true", help="Run read-only 127.0.0.1 live health server")
  p_dash.add_argument("--open", action="store_true", help="Open dashboard in browser")
  p_dash.add_argument("--port", type=int, default=0, help="Loopback port for --serve (default: 0 ephemeral)")
  p_dash.add_argument("--github", action="store_true", help="Include opt-in GitHub PR check")
  ```
- Execution behavior:
  - Call `assert_workspace_not_aliasing_sources(...)`.
  - Validate `--port` (`0 <= port <= 65535`).
  - **Without `--serve`:** Run `inspect_dispatch_health(cfg, check_github=bool(args.github))`, refresh static `worker_dashboard.html` if a dispatch exists, open via `file://` if `--open`, and emit structured JSON/text output.
  - **With `--serve`:** Start `with DashboardHealthServer(cfg, port=args.port) as server:`, open `server.url` if `--open`, print startup info (never printing `server.token`!), wait via `while server.is_running: time.sleep(0.25)` (for instant `Ctrl+C` responsiveness on Windows!), and stop cleanly on `KeyboardInterrupt`.

---

## 6. Execution Scope Split (Smart Coding Agent vs. Chores Agent)

### Coding Agent Scope (after plan approval)
1. Branch cleanly: `git checkout -b feat/live-batch-health-p7b main` (verify `HEAD == 8aa36926991df204ed14e9267b9cae50c0f913e2`).
2. Implement:
   - `src/mimi/ops/health.py` [NEW]
   - `src/mimi/ops/dashboard.py` [MODIFY]
   - `src/mimi/ops/wizard.py` [MODIFY]
   - `src/mimi/ops/auto_flow.py` [MODIFY]
   - `src/mimi/cli.py` [MODIFY]
3. Run quick syntax verification ONLY:
   ```powershell
   py -3.12 -m py_compile src/mimi/ops/health.py src/mimi/ops/dashboard.py src/mimi/ops/wizard.py src/mimi/ops/auto_flow.py src/mimi/cli.py
   ```
4. Stop after coding & `py_compile`; publish concise handoff report to `ImaterialC/A` at `Mimi/Reports/2026-12-25_MIMI_PR7B_Live_Health_Implementation.md`.

### Verification Plan (Chores Agent Scope)

#### Automated Gates
```powershell
py -3.12 -m ruff check src tests
py -3.12 -m pytest -q
```

#### New Regression Test Suite (`tests/test_pr7b_live_health.py`)
1. **`inspect_dispatch_health()` read-only detection:**
   - Healthy Hybrid multi-batch run (`b01`, `b02` -> `w01..w04`) returns `overall: "healthy"`, accurate counts, `< 500ms`, and **zero byte/mtime changes** to `mimi.db`, `state.json`, `results/`, `inbox/`, and `.worker.lock` (assert `.worker.lock` is NOT created if absent!).
   - Tampered frozen `manifest.json` / `ASSIGNMENT.json` / `packs/*.workpack.json` -> `overall: "error"`, exact `integrity_errors`.
   - Stray `.py` and `.ps1` injected into `b02/` -> `b02` reports `health: "error"`, `hygiene_errors`, while `b01` still reports independently (`"healthy"`).
   - Active `.worker.lock` held by another thread -> `lock_active: True`, `running: True`, `health: "running"` (and recent checkpoint mtime without lock -> `running: True`).
   - Transient `tmpXXXX` file during live write tolerance -> no false error.
   - Corrupt/broken ZIP for current run in `inbox/` -> `health: "error"`, `inbox.broken_archives`; valid ZIP -> `inbox.valid_archives == 1`; cross-lane digest conflict between Agent checkpoint and inbox ZIP -> `health: "error"`; active Agent + ZIP overlap -> `overlap: True`, `health: "attention"`.
   - Read-only `mimi.db` drift (external status mutation on an uncollected pending pack) -> `db.drifted_packs` populated, affected worker/batch marked `"error"`.
   - Opt-in GitHub check: `check_github=False` makes **zero** network/credential calls; `check_github=True` mocks `Board.observe()` and surfaces PR numbers + graceful error handling when board is unreachable.
   - Post-completion (`active: False`, `status: "RECEIVED"`): returns clean completed report instead of error.
2. **`DashboardHealthServer` security & lifecycle:**
   - Binds strictly to `127.0.0.1:<ephemeral>`, `allow_reuse_address is False`.
   - `GET /` returns `200`, `Content-Security-Policy` header with `'self'` and `frame-ancestors 'none'`, `Cache-Control: no-store`, `X-Content-Type-Options: nosniff`, **no** `Access-Control-Allow-Origin`, contains `<script id="mimi-live">` bootstrap token in memory while disk `worker_dashboard.html` contains `"live":false` and **never** contains the token.
   - `GET /api/health` without `X-Mimi-Token` or wrong token -> `401`.
   - `GET /api/health` with wrong `Host` header (e.g. `evil.com:12345` or `localhost:12345`) -> `403`.
   - `GET /api/health` with `Sec-Fetch-Site: cross-site` -> `403`.
   - `POST` / `PUT` / `DELETE` / `OPTIONS` on `/` or `/api/health` -> `405` with `Allow: GET`.
   - `GET /api/health` with valid `Host` + `X-Mimi-Token` -> `200` JSON matching `inspect_dispatch_health()`.
   - `stop()` completes in `< 1s` cleanly (idempotent) and subsequent connections are refused.
3. **Launcher & CLI integration:**
   - `mimi dashboard --json` returns structured health output without mutating DB.
   - `mimi dashboard --serve` starts server and stops cleanly on simulated `KeyboardInterrupt`.
   - `run_launcher()` starts server, passes `dashboard_url` to `auto_start`, and shuts down server cleanly on `0` / `EOFError` / `KeyboardInterrupt`.
4. **Static invariants:**
   - `src/mimi/ops/protocol.py` still has 0 `mimi.*` imports.
   - `config/default_config.json` keeps empty `derived_db_path` and `priconne_tl_root`.

#### Disposable Live-Copy Smoke (Non-Production Copy)
1. Copy live `data/mimi.db` + `data/skill_effects/state.json` into `TemporaryDirectory()`, run `auto-start --mode hybrid`, start `DashboardHealthServer`.
2. Measure `GET /api/health` latency (`< 500ms`) on real multi-batch Hybrid data.
3. Inject dummy `bad.py` into `b02/` -> `GET /api/health` immediately flags `b02` as `"error"` (`hygiene_errors`) -> remove `bad.py` -> flips back to `"healthy"`.
4. Stop server -> confirm graceful offline fallback behavior & zero SHA-256 drift on all live production files.
