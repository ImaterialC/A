# OCRManga — Tempered Implementation Plan (One-Click ON/OFF, Verified YOJET, RawKuma In-Place Reader)

> **Target:** Immediately usable Windows + Chrome MV3 product delivering 1-click ON → in-place RawKuma translation → 1-click OFF → ON, backed by a passive verified user-run YOJET service, automatic session-scoped authentication, clean process ownership, installer/repair/recovery, and full U01–U09 verification.  
> **Grounded Baseline:** `D:\OCRManga` (`main` @ `d7e30bf`, version `0.2.1`) + nested `D:\OCRManga\manga-image-translator` (`ocrmanga/sugoi-ja-en-only` @ `d7ede06` + M1/M2.5 working tree).

---

## Goal Description & Tempering Delta vs. Draft IP

This plan tempers [ocrmanga_implementation_plan_english.md](file:///d:/Temp/ocrmanga_implementation_plan_english.md) against the actual `D:\OCRManga` and `manga-image-translator` source trees, Chrome MV3 / Windows Native Messaging mechanics, and live environment inspection on this machine.

### Critical Discrepancies & Hidden Traps Caught During Tempering

| # | Area | Draft IP / Existing 0.2.1 Assumption | Actual Ground Truth Verified on Disk & Live Host | Tempered Design Fix |
|---|---|---|---|---|
| **T1** | **YOJET Port** | Assumed YOJET uses `14467` and treated `14366` as Toolkit-only. `sugoi_providers.py` hardcodes `DEFAULT_YOJET_URL = "http://127.0.0.1:14467"`. | `C:\Tool\YOJET\config.json` configures `"host": "127.0.0.1"`, `"port": 14366`, `"model": "sugoi-ct2-4.0"`. Right now on this machine, `14366` is occupied by Sugoi-Toolkit (`flaskServer.py`) AND `14467` is occupied by two `SugoiOfflineTranslatorServer.py` processes! | Dynamically resolve YOJET's endpoint from `<yojet_root>\config.json` when no explicit CLI/env/custom endpoint is set (normalizing `0.0.0.0` → `127.0.0.1`). Re-read on each wait probe so user port edits take effect without backend restart. |
| **T2** | **YOJET Server Script** | `sugoi_providers.py` hardcodes `script = root_path / "pys" / "yojetServer.py"` ONLY. | `C:\Tool\YOJET\pys\` ships both `yojetServer.py` (fairseq) and `yojetServerCT2.py` (CTranslate2, default port `14366`, used for `sugoi-ct2-4.0`). Ownership check would reject the real CT2 YOJET process! | Validate and allow trusted YOJET scripts inside `<yojet_root>\pys\` (`yojetServerCT2.py` and `yojetServer.py`, matched against `_is_within_root` and model engine). |
| **T3** | **YOJET Verification Handshake** | `_verify_yojet_generation()` only checks `GET /status` and `GET /config`; no once-per-generation `POST /translate` check. | Contract #2 + §3B require verifying process owner, config, model, `/status == READY`, `/config` `ja->en`, and one brief `POST /translate` (`{"t": ["はい"]}`) per generation. | Add generation-cached once-per-generation `POST /translate` handshake to `_verify_yojet_generation()` with strict JSON-list validation & `<unk>`/`▁` sanitization; never send credentials or text to unverified listeners. |
| **T4** | **No External Service Control** | 0.2.1 still exposes `POST /sugoi/start`, `_spawn_detached()`, and `Start Sugoi` buttons in Popup/Options. | Contract #2 strictly forbids starting, stopping, restarting, or modifying YOJET, Toolkit, firewall, or models. | Remove all `Start Sugoi` UI controls and disable external spawning (`POST /sugoi/start` returns `403 external_lifecycle_disabled` by default). OCRManga is strictly passive-observer + client for YOJET. |
| **T5** | **Legacy Config Migration** | `%LOCALAPPDATA%\OCRManga\sugoi_config.json` on this host has v1 Toolkit defaults (`provider=sugoi_toolkit`, `location=C:\Tool\Sugoi-Toolkit`, `endpoint=http://127.0.0.1:14366`) with no `schema_version`. | Without reversible migration, the user would stay stuck on `sugoi_toolkit` instead of automatic YOJET detection. | Add `schema_version: 2` & `selection_mode: "auto_yojet" | "explicit"`. Migrate exact legacy v1 Toolkit defaults once (backing up to `sugoi_config.v1.bak.json`) to `auto_yojet`; preserve any custom/explicit settings untouched. |
| **T6** | **Extension ID Stability & Upgrade** | Draft warned not to guess IDs; adding a new `"key"` to `manifest.json` would change the existing ID and break 0.2.1 upgrade continuity. | Verified exact Chrome Windows unpacked ID formula: `SHA-256(UTF-16LE realpath)` of `D:\OCRManga\ocrmanga-extension\dist` === `lkonejkpegcikebbmfeeepepbgfkdakl` (matches `%LOCALAPPDATA%\OCRManga\allowed_origins.json`). | Installer computes the exact deterministic unpacked ID from canonical path, cross-checks Chrome `Preferences` (read-only), accepts `-ExtensionId` override, and writes strict `allowed_origins` in HKCU manifest — works for upgrades AND moved/spaced paths (U09). |
| **T7** | **Session-Scoped Auth (No Master Token in Extension)** | 0.2.1 stores the raw master `api_token` in `chrome.storage.local` via manual copy/paste. | Contract #1/#3 require zero token copying, keeping auth enabled, and keeping the master token out of bundles/logs/pages/artifacts. | Add in-memory, revocable, origin-bound **session tokens** (`POST /auth/mint-session`, `POST /auth/revoke-session`) to `server/auth.py`. Native Host authenticates locally with `%LOCALAPPDATA%\OCRManga\api_token` only after proving backend identity, mints an ephemeral session token, and returns ONLY that token to SW (`chrome.storage.session`, wiped on OFF/browser close). |
| **T8** | **Windows Native Messaging & Clean Shutdown** | `uvicorn.run()` + `SIGTERM` on Windows `CREATE_NO_WINDOW` processes drops `finally:` cleanup and orphans worker `8001`; `ocrmanga_host.py` text-mode stdout corrupts 4-byte length headers; inherited stdio pipes hang Chrome; `WorkerSupervisor` respawns change worker PID. | Proven Windows pitfalls that break U04/U06/U08/U09. | Set `msvcrt.setmode(O_BINARY)` on host stdin/stdout; spawn backend with `CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP` + `close_fds=True` + redirected rotating logs; switch `server/main.py` to `uvicorn.Server` + private control endpoints (`GET /internal/control/status`, `POST /internal/control/shutdown`) reporting live replacement worker PID + `create_time_ns`; bounded 15s disconnect grace period in host watchdog so MV3 SW restarts survive while Chrome crashes clean up cleanly. |
| **T9** | **MV3 Alarms & Idle Overhead When OFF** | `service-worker.ts` currently creates `ocrmanga-reconcile` alarm unconditionally on `onInstalled` and `onStartup`, running every minute even when idle/OFF. | Violates §1 ("OFF: No OCR, page monitoring, periodic checks, image downloads, or automatic startup"). | Create alarms **only** while `desiredOn === true`; clear all alarms immediately on `OFF` and on `onStartup` (new Chrome session starts `OFF`). |
| **T10** | **DOM Replacement & `<picture>`/`srcset` Restoration** | Swapping `img.src` without clearing `srcset`/`<picture><source>` fails to display translated PNG; naive restoration clobbers chapter/lazy-load changes. | RawKuma/modern readers frequently use lazy `data-src`, `srcset`, and reused DOM nodes. | Save original `src`/`srcset`/`sizes` + `<picture><source>` attributes in a `WeakMap` keyed by element alongside `appliedObjectUrl`. Only restore attributes if current `img.src === appliedObjectUrl`. Revoke every `blob:` URL on OFF, navigation, or `src` change. Batch DOM updates in `requestAnimationFrame`. |

---

## User Review Required

> [!IMPORTANT]
> **1. Site Allowlist Scope (`rawkuma.net` vs. "any online site"):**  
> Your opening sentence mentions reading *"any online site for example: RawKuma chapters"*, while Contract #3 specifies: *"Translate visible panels on `rawkuma.net` directly in place... Known CDN is `cdn.rawkuma.com`. Remove extension-made permission forms and prompts. Use minimal access in the manifest... Do not open all sites."*  
> **Planned approach:** To strictly honor Contract #3 (minimal manifest, zero `<all_urls>`, zero extension-made permission prompts/forms), `manifest.json` will declare ONLY `https://rawkuma.net/*`, `https://cdn.rawkuma.com/*`, and loopback backend origins (`http://127.0.0.1:8000/*`, `http://localhost:8000/*`), removing `optional_host_permissions`. The content reader will be architected with a generic panel detector + site adapter registry so adding more domains later is a minimal manifest/adapter update.  
> **Question:** Should v1 `host_permissions` stay strictly `rawkuma.net` + `cdn.rawkuma.com` (recommended), or are there 1–2 other specific manga site + CDN domains you want included now?

> [!WARNING]
> **2. Live Machine Port Coexistence During Acceptance Tests (U02–U04):**  
> Live read-only inspection confirmed that right now `C:\Tool\YOJET\config.json` is set to `"port": 14366`, while `C:\Tool\Sugoi-Toolkit` is actively listening on `0.0.0.0:14366` (and XUnity's `SugoiOfflineTranslatorServer.py` is on `127.0.0.1:14467`).  
> Per Contract #2, OCRManga will **never** stop, restart, or modify Toolkit or YOJET, and will accurately enter `WAIT` with a clear port-conflict notice while Toolkit occupies YOJET's configured port. When we reach live end-to-end verification (U02/U03/U04), you will start YOJET yourself (either after closing Toolkit, or on a free loopback port in `C:\Tool\YOJET\config.json`).

> [!NOTE]
> **3. Disabling Legacy `Start Sugoi` Path:**  
> Under Contract #2 (*"Do not start, stop, restart, or modify YOJET, Toolkit, firewall, or models"*), we will remove all `Start Sugoi` controls from the extension UI and disable `POST /sugoi/start` by default (`403 external_lifecycle_disabled`). Existing M2.5 unit tests that test managed start guards will be updated or gated behind an explicit test-only flag so production code can never spawn an external Sugoi service.

---

## Architecture & State Flow

### Extension Session State Machine (`chrome.storage.session`)

```mermaid
stateDiagram-v2
    [*] --> OFF: New Chrome session (storage.session empty)
    OFF --> STARTING: Icon click (desiredOn=true, gen++)
    STARTING --> WAITING: Backend+Worker ready, YOJET offline/mismatched
    STARTING --> ON: Backend+Worker+YOJET verified
    STARTING --> STOPPING: Icon click during startup (cancel)
    STARTING --> ERROR: Host missing / Port conflict / Auth rejected
    WAITING --> ON: Backoff probe verifies YOJET ready
    WAITING --> STOPPING: Icon click (desiredOn=false, gen++)
    ON --> WAITING: YOJET goes offline or identity changes
    ON --> STOPPING: Icon click (desiredOn=false, gen++)
    STOPPING --> OFF: Session jobs cancelled & owned procs exited
    STOPPING --> ERROR: Owned backend/worker failed to stop (STOP_FAILED)
    ERROR --> STOPPING: Icon click when errorKind==STOP_FAILED (retry OFF)
    ERROR --> STARTING: Icon click for other errors (retry ON)
```

### Component Interaction (One-Click ON → Translate → OFF)

```mermaid
sequenceDiagram
    participant U as User / RawKuma Tab
    participant SW as MV3 Service Worker
    participant NH as Native Host (ocrmanga_host.py)
    participant BE as Backend (127.0.0.1:8000)
    participant WK as OCR Worker (127.0.0.1:8001)
    participant YJ as User-Run YOJET (config.json port)

    U->>SW: Click extension icon (OFF -> STARTING, gen=1)
    SW->>NH: connectNative + open_session(extOrigin, sessionId, gen)
    NH->>NH: Acquire Windows session.lock
    alt Verified OCRManga backend already running
        NH->>BE: Verify PID/exe/server.main -> ownership=external_manual
    else Port 8000 closed
        NH->>BE: Spawn detached (CREATE_NO_WINDOW) + control_nonce
        BE->>WK: Spawn worker (8001)
    else Foreign process on 8000
        NH-->>SW: Error PORT_CONFLICT (no credentials sent)
    end
    NH->>BE: POST /auth/mint-session (local master api_token)
    BE-->>NH: ephemeral session_token (origin-bound)
    NH-->>SW: { ok, session_token, ownership, backend_pid, worker_pid }
    SW->>BE: GET /health/details (X-OCRManga-Token: session_token)
    BE->>YJ: Verify PID/exe/yojetServer[CT2].py + /status + /config + 1x /translate
    alt YOJET verified
        SW->>U: Inject content/reader.js (active + open rawkuma.net tabs)
        U->>SW: Port translate_request (visible panels prioritized)
        SW->>BE: POST /translate/with-form/image/stream (session_token)
        BE->>WK: OCR + CTD -> YJ translate -> render PNG
        SW->>U: Chunked PNG -> in-place swap (zero CLS)
    else YOJET not ready / wrong service on port
        SW->>SW: Enter WAITING (badge WAIT, backoff 2s..30s)
    end
    U->>SW: Click extension icon (ON -> STOPPING, gen=2)
    SW->>U: Broadcast session_off -> restore original DOM immediately
    SW->>BE: Cancel session jobs (force=false, preserve other clients)
    SW->>NH: close_session(sessionId)
    NH->>BE: POST /auth/revoke-session
    alt ownership == ocrmanga_session AND no other clients
        NH->>BE: POST /internal/control/shutdown (wait <=10s, verify exit)
        BE->>WK: Terminate tracked supervisor worker & exit
    end
    NH-->>SW: { stopped: true, ownership }
    SW->>SW: Clear alarms, wipe session_token -> OFF
```

---

## Proposed Changes

### Phase 0: Baseline Freeze, Inventory & Reversible Backup (Before Any Code Edits)

1. Verify current Git status, diffs, untracked files, and SHA-256 hashes of both `D:\OCRManga` (`main` @ `d7e30bf`) and `D:\OCRManga\manga-image-translator` (`ocrmanga/sugoi-ja-en-only` @ `d7ede06` + M1/M2.5 modifications), confirming `OCRManga-0.2.1-Patch.zip` matches SHA-256 `75d06e2ca192cce49edefaee0c1712e8a6a1aa2c620ba3afcc99bc084dddac1e`.
2. Create a timestamped pre-M3 baseline backup under `%LOCALAPPDATA%\OCRManga\backups\m3-baseline-<timestamp>\` capturing:
   - Root repo bundle + untracked + patches
   - Nested shallow `manga-image-translator` `.git` archive + patches + untracked files
   - NTFS junction metadata (`big-ja-en`, `manga-ocr-base`) without copying model weights
   - Current `%LOCALAPPDATA%\OCRManga\{sugoi_config.json,allowed_origins.json}` (never copying or logging `api_token` contents into artifacts)
   - Current HKCU Native Messaging registry state (if any)
3. Dry-run verify the restore script into `%TEMP%` before touching any source file, then clean up `%TEMP%`.
4. Confirm we **only** edit `D:\OCRManga\ocrmanga-extension\` (built to `dist/`) and `D:\OCRManga\manga-image-translator\`, never touching the legacy `manga-image-translator-chrome-extension/` folder.

---

### Component 1: Windows Native Messaging Host, Session Ownership & Installer/Recovery

Provides zero-terminal, zero-console local lifecycle control, deterministic extension ID verification, and clean recovery.

#### [NEW] [native_host/ocrmanga_host.py](file:///d:/OCRManga/native_host/ocrmanga_host.py)
- **Protocol:** Strict Chrome Native Messaging 4-byte little-endian unsigned length prefix + UTF-8 JSON on binary-mode `stdin`/`stdout` (`msvcrt.setmode(fd, os.O_BINARY)` on Windows). Never writes logs to `stdout`; writes redacted rotating logs to `%LOCALAPPDATA%\OCRManga\logs\native-host.log` (max 5 MB, 1 rotation, strict token redaction filter).
- **Fixed Allowlisted Commands Only** (rejects arbitrary paths, shell strings, URLs, or PIDs from caller):
  - `open_session { session_id, extension_origin, generation }`
  - `reconcile_session { session_id, extension_origin }`
  - `get_status { session_id }`
  - `heartbeat { session_id }`
  - `close_session { session_id }`
- **Cross-Process Startup Lock:** Acquires a Windows named mutex (`Local\OCRMangaSessionLock`) / file lock (`%LOCALAPPDATA%\OCRManga\runtime\session.lock`) around startup and shutdown transitions so concurrent native host instances or rapid toggles cannot spawn duplicate backends.
- **Backend Identity Verification & Reuse:**
  - Checks `127.0.0.1:8000` listener via `psutil.net_connections(kind="tcp")` + Win32 `GetProcessTimes` `create_time_ns` + `exe` realpath (`<install_dir>\manga-image-translator\.venv\Scripts\python.exe`) + `server.main` in cmdline.
  - If port `8000` is listening by an **unverified/foreign process**: return `{ ok: false, error_kind: "PORT_CONFLICT", error: "Port 8000 is occupied by another program." }` immediately — never send credentials or kill it.
  - If port `8000` is listening by a **verified OCRManga backend**: check `session_state.json`. If it matches an active `ocrmanga_session` owned by us, reuse as `ocrmanga_session`; otherwise treat as `external_manual` (never stop on OFF).
  - If port `8000` is closed: launch `server.main` with exact offline & GPU environment from `start_translator.bat` (`HF_HOME`, `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `PYTHONUTF8=1`, `VIRTUAL_ENV`, `PATH` including `torch\lib`), passing `--host 127.0.0.1 --port 8000 --use-gpu --managed-session` and private `OCRMANGA_CONTROL_NONCE` env var. Launch with `CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP`, `stdin=DEVNULL`, `stdout/stderr` to rotating `%LOCALAPPDATA%\OCRManga\logs\backend.log`, `close_fds=True`. Wait up to 30s (checking cancellation / `stdin` EOF) for `/health` + `/internal/control/status` worker readiness.
- **Automatic Session-Scoped Authentication:**
  - Reads `%LOCALAPPDATA%\OCRManga\api_token` locally (creates 0600 file if first run, matching `server/auth.py`).
  - Calls `POST http://127.0.0.1:8000/auth/mint-session` with master token + `{ extension_origin, session_id }` (strict `follow_redirects=False`, loopback only, ONLY after backend identity is verified).
  - Returns `{ session_token, ownership, backend_pid, worker_pid, worker_ready }` to the trusted Service Worker. If backend rejects token (`401`), returns `{ ok: false, error_kind: "AUTH_REJECTED" }`.
- **Verified Graceful Shutdown (`close_session`):**
  - Calls `POST /auth/revoke-session` (best-effort).
  - If `ownership == "external_manual"`: clears our session metadata and returns `{ ok: true, stopped: true, ownership: "external_manual", message: "OFF · external backend remains running" }`.
  - If `ownership == "ocrmanga_session"`:
    1. Queries `GET /internal/control/status` to get the **current** `(backend_pid, backend_create_time_ns)` and `(worker_pid, worker_create_time_ns)` (catching any respawned replacement worker!).
    2. Checks `active_external_clients == 0`; if another client is actively using the backend, revokes only our session and reports `"OFF · backend kept alive for another client"`.
    3. Calls `POST /internal/control/shutdown` and waits up to **10 seconds** polling process exit via verified `(pid, create_time_ns)`.
    4. If still alive after 10s, verifies `(pid, create_time_ns, exe_path)` still matches our recorded session-owned processes and terminates worker first, then backend; verifies exit.
    5. If either verified session-owned process STILL refuses to exit, returns `{ ok: false, stopped: false, error_kind: "STOP_FAILED", error: "Session backend/worker did not stop" }` — never claims fake OFF.
- **Disconnect Grace Period (Chrome Crash / Extension Disable vs. MV3 SW Restart):**
  - When `stdin` reaches EOF without `close_session` and `ownership == "ocrmanga_session"`: records `disconnected_at` in `session_state.json` and spawns/runs a detached bounded grace check (`OCRMANGA_DISCONNECT_GRACE_S`, default `15`s).
  - If a restarted SW calls `reconcile_session` or `open_session` within 15s, the grace epoch advances and the grace reaper exits without touching the backend.
  - If no reconnect occurs within 15s and no other clients are active, the reaper runs the exact verified graceful shutdown above so zero orphan processes remain after Chrome crash/close/disable.

#### [NEW] [native_host/ocrmanga_host.cmd](file:///d:/OCRManga/native_host/ocrmanga_host.cmd)
- `@echo off` quiet wrapper using `"%~dp0..\manga-image-translator\.venv\Scripts\python.exe" -u "%~dp0ocrmanga_host.py" %*` with full quoting for paths containing spaces (U09).

#### [NEW] [native_host/install_lib.py](file:///d:/OCRManga/native_host/install_lib.py)
- Deterministic Chrome unpacked extension ID computation (`compute_chrome_unpacked_extension_id(dist_path)` using `SHA-256(UTF-16LE realpath)` verified against `lkonejkpegcikebbmfeeepepbgfkdakl`).
- Read-only Chrome `Preferences` scanner to cross-check installed extension ID across Chrome profiles.
- HKCU Native Messaging registration (`HKCU\Software\Google\Chrome\NativeMessagingHosts\com.ocrmanga.host`) with backup of any previous registry value to `%LOCALAPPDATA%\OCRManga\backups\registry_backup.json` so reinstall/uninstall cleanly restores prior state.
- Generates `%LOCALAPPDATA%\OCRManga\native_host\com.ocrmanga.host.json` pointing to quoted/resolved `ocrmanga_host.cmd` with strict `allowed_origins: ["chrome-extension://<id>/"]`.
- Emergency stop routine (`stop_owned_processes()`) reading `%LOCALAPPDATA%\OCRManga\runtime\session_state.json`, verifying `(pid, create_time_ns, exe_path)` + `owner == "ocrmanga_session"`, and cleanly stopping ONLY app-owned backend/worker processes (never YOJET, Toolkit, or manual backends).

#### [NEW] Root Per-User Scripts:
- `install_ocrmanga.bat` / `install_ocrmanga.ps1` — locates repo root & `.venv`, verifies `dist/manifest.json`, registers HKCU native host for the verified extension ID, saves restorer snapshot, runs non-destructive self-check (no elevated admin rights, no Windows service, no startup task).
- `repair_ocrmanga.bat` — single-action install/registration repair (recomputes ID if folder moved, repairs HKCU manifest & `allowed_origins`, verifies `.venv` & `dist`).
- `uninstall_ocrmanga.bat` — stops any session-owned processes, removes OCRManga's HKCU registration (restoring previous value if one existed), preserves user data/models/backups.
- `stop_ocrmanga.bat` — emergency one-click stopper for app-owned processes only if Chrome is unresponsive.

---

### Component 2: Backend Lifecycle, Session-Scoped Auth & Graceful Shutdown

#### [MODIFY] [manga-image-translator/server/auth.py](file:///d:/OCRManga/manga-image-translator/server/auth.py)
- Add in-memory revocable session tokens:
  - `SessionTokenRecord(token, origin, session_id, created_at, expires_at, revoked)`
  - `mint_session_token(origin: str, session_id: str, ttl_s: float = 12 * 3600) -> str` (validates `is_valid_extension_origin(origin)`, pairs origin automatically, returns `ocrm_sess_<64hex>`).
  - `revoke_session_token(session_id: str) -> bool`
  - `verify_session_token(token: str, origin: Optional[str]) -> Optional[SessionTokenRecord]` (requires matching `Origin` header when called from an extension, prevents cross-origin token replay!).
  - `active_session_count(exclude_session_id: Optional[str] = None) -> int` (used by shutdown check to avoid killing a backend shared with another active client/profile).
- Update `is_authenticated(request)` to accept: (1) valid master header token, (2) valid non-revoked origin-bound session token, or (3) valid UI session cookie. Keep all Host/Origin/query-secret checks intact.

#### [MODIFY] [manga-image-translator/server/instance.py](file:///d:/OCRManga/manga-image-translator/server/instance.py)
- Enhance `WorkerSupervisor`:
  - Track `shutdown_requested: bool = False`.
  - Track `current_worker_identity() -> dict` returning `{ pid, create_time_ns, exe_path, alive }` for the **currently active** `self.proc` (automatically reflects replacement workers after crash recovery!).
  - In `terminate_and_recover()`: immediately return `False` without respawning if `self.shutdown_requested` is `True`.
  - Add `async def shutdown_worker(timeout_s: float = 5.0) -> bool` that sets `shutdown_requested = True`, terminates `self.proc`, waits up to `timeout_s`, escalates to `kill()` if still alive, and returns `True` only if confirmed exited.

#### [MODIFY] [manga-image-translator/server/main.py](file:///d:/OCRManga/manga-image-translator/server/main.py) & [server/args.py](file:///d:/OCRManga/manga-image-translator/server/args.py)
- Add `--managed-session` CLI flag (in `args.py`) and read optional `OCRMANGA_CONTROL_NONCE` env var (never logged, never exposed on public endpoints).
- Track `app.state.draining = False` and `app.state.uvicorn_server = None` (switch `__main__` from `uvicorn.run()` to `uvicorn.Server(uvicorn.Config(...))` so clean Windows shutdown works via `server.should_exit = True`).
- Reject new translation submissions with `503` when `app.state.draining` is `True`.
- Add loopback-only authenticated routes:
  - `POST /auth/mint-session` — requires valid **master** API token (never accepts a session token) + loopback client IP; pairs `extension_origin` and returns ephemeral `session_token`.
  - `POST /auth/revoke-session` — accepts master token or matching session token; revokes `session_id` immediately.
  - `GET /internal/control/status` — requires loopback IP + valid `X-OCRManga-Control-Nonce` (constant-time digest check); returns backend `(pid, create_time_ns, exe_path)`, live supervisor worker `(pid, create_time_ns, exe_path, alive)`, `active_jobs`, `active_other_sessions`, `draining`.
  - `POST /internal/control/shutdown` — requires loopback IP + valid `X-OCRManga-Control-Nonce`; refuses (`409 in_use_by_other_clients`) if other non-session clients have active jobs or active sessions; otherwise sets `draining = True`, cancels session-only queued/active jobs, calls `supervisor.shutdown_worker()`, and sets `uvicorn_server.should_exit = True`.
- Disable `POST /sugoi/start` by default (`403` with `{"code": "external_lifecycle_disabled", "message": "OCRManga does not start or modify external Sugoi/YOJET services. Start YOJET yourself."}` unless explicit test-only env `OCRMANGA_ALLOW_EXTERNAL_START_FOR_TEST=1` is set).
- Pass `CREATE_NO_WINDOW` to `_spawn_worker_process()` when running in `--managed-session` mode on Windows so the OCR worker never pops up a console window.

#### [MODIFY] [ocrmanga_check.py](file:///d:/OCRManga/ocrmanga_check.py)
- Update diagnostics to check actual YOJET configuration (`C:\Tool\YOJET\config.json`), report whether YOJET is verified (never assuming port `14366` == Toolkit or YOJET), check HKCU Native Messaging registration, and check session state without ever displaying tokens or starting services.

---

### Component 3: Passive Verified YOJET Discovery & Reversible Config Migration

#### [MODIFY] [manga-image-translator/manga_translator/utils/sugoi_providers.py](file:///d:/OCRManga/manga-image-translator/manga_translator/utils/sugoi_providers.py)
- **Precedence & Reversible Migration:**
  - Preserve strict precedence: `CLI (--sugoi-*) > Env (OCRMANGA_SUGOI_*) > Explicit Persisted Config > Automatic Default (YOJET)`.
  - Add `schema_version: 2` and `selection_mode: "auto_yojet" | "explicit"`.
  - Add `_is_legacy_v1_toolkit_default(persisted: dict) -> bool`: returns `True` ONLY when `schema_version` is absent, `provider == "sugoi_toolkit"`, `location` normalizes to `C:\Tool\Sugoi-Toolkit`, and `endpoint == "http://127.0.0.1:14366"`.
  - When `_is_legacy_v1_toolkit_default()` is `True`: copy existing file once to `sugoi_config.v1.bak.json` (if not already backed up) and migrate persisted config cleanly to `{ "schema_version": 2, "selection_mode": "auto_yojet", "provider": "yojet", "location": "C:\\Tool\\YOJET", "endpoint": "" }` (empty endpoint means derive dynamically from `C:\Tool\YOJET\config.json`!). Never overwrite custom configs or silently switch engines when `selection_mode == "explicit"`.
- **Dynamic YOJET Endpoint Resolution:**
  - Add `resolve_yojet_config_endpoint(location: str) -> Optional[str]` reading `<location>\config.json` (`host`, `port`), validating loopback or normalizing wildcard `0.0.0.0` → `127.0.0.1`, returning `f"http://127.0.0.1:{port}"`.
  - When `provider == "yojet"` and `endpoint` is not overridden by CLI/env/explicit config: derive endpoint dynamically from `C:\Tool\YOJET\config.json` (fallback `http://127.0.0.1:14366` if config missing).
- **Trusted YOJET Script Allowlist (`yojetServerCT2.py` + `yojetServer.py`):**
  - Update `LocationValidation` to add `allowed_scripts: tuple[str, ...] = ()` (keeping `script_path` populated for backward compatibility).
  - For YOJET: accept `root_path / "pys" / "yojetServerCT2.py"` and `root_path / "pys" / "yojetServer.py"` (both verified `_is_within_root`), selecting the expected primary script based on `config.json` model (`-ct2-` → `yojetServerCT2.py`, else `yojetServer.py`) while rejecting any foreign script (e.g., `flaskServer.py`, `SugoiOfflineTranslatorServer.py`, clipboard bridges, or scripts outside `C:\Tool\YOJET\pys\`).
  - Update `inspect_listener_ownership()` to accept single `expected_script` OR `expected_scripts: tuple[str, ...]`.
- **Once-Per-Generation YOJET `POST /translate` Handshake:**
  - In `_verify_yojet_generation()`:
    1. Check `owner.reachable`, `owner.ownership_verified` (PID + `create_time_ns` + `C:\Tool\YOJET\Python\python.exe` + trusted YOJET script), `not loc.config_port_mismatch`, `loc.max_asset_mtime_ns <= owner.create_time_ns`, intra-generation asset baseline unchanged.
    2. `GET /status` == `200` and body stripped == `"READY"` (bounded timeout).
    3. `GET /config` == `200`, valid JSON object, `model.langFrom == "ja"` and `model.langTo == "en"`.
    4. Compute `gen_id` and `cache_id` (isolating caches by PID, `create_time_ns`, on-disk asset digest, and live model/device config).
    5. If `not force_handshake and gen_id in self._verified_generations`: return verified immediately (zero extra translation calls!).
    6. Otherwise, run ONE minimal `POST /translate` with `{"t": ["はい"]}` (bounded timeout, `follow_redirects=False`, no images, no credentials). Verify HTTP `200`, JSON `list` of length `1` containing a non-empty sanitized string. Store in `self._verified_generations[gen_id]` with `sample`.
- **Explicit Passive Mode (No Starting/Stopping/Modifying External Providers):**
  - Set `can_start: False` in `probe_status()` whenever managed external start is disabled (default).
  - Never modify YOJET/Toolkit configs, firewall rules, or model files.

---

### Component 4: Extension One-Click ON/OFF State Machine, Native Client & Explicit Session Cancellation

#### [MODIFY] [ocrmanga-extension/public/manifest.json](file:///d:/OCRManga/ocrmanga-extension/public/manifest.json)
- Bump version to `0.3.0`.
- **Remove** `"default_popup"` from `"action"` so `chrome.action.onClicked` fires on every icon click.
- Set `"action.default_title": "OCRManga — OFF (Click to start)"` and default gray/off icon (`icons/icon-off-{16,48,128}.png`).
- **Permissions:** `["storage", "scripting", "alarms", "tabs", "nativeMessaging"]`.
- **Host Permissions (strictly minimal per Contract #3):**
  ```json
  "host_permissions": [
    "http://127.0.0.1:8000/*",
    "http://localhost:8000/*",
    "https://rawkuma.net/*",
    "https://cdn.rawkuma.com/*"
  ]
  ```
- **Remove** `"optional_host_permissions"` entirely (`https://*/*`, `http://*/*`).
- Keep `"options_page": "options/options.html"`.

#### [NEW] Grayscale OFF Icons (`public/icons/icon-off-{16,48,128}.png`)
- Generated cleanly at exact pixel dimensions (16×16, 48×48, 128×128) from existing `icon-{16,48,128}.png` so OFF visually shows a muted gray icon and ON shows the full-color icon.

#### [NEW] [ocrmanga-extension/src/background/native-host-client.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/native-host-client.ts)
- Wraps `chrome.runtime.connectNative("com.ocrmanga.host")`.
- Request/response correlation by `req_id` with bounded timeouts (`open_session`: 35s, `close_session`: 15s, `get_status`/`reconcile_session`/`heartbeat`: 5s).
- Distinguishes explicit disconnect vs. unexpected host death (`chrome.runtime.lastError` mapping: `"Specified native messaging host not found"` → `HOST_MISSING`, `"Access to the specified native messaging host is forbidden"` → `HOST_DENIED`).
- Maintains periodic heartbeat (`heartbeat` every 10s while connected) and emits `onUnexpectedDisconnect` so `SessionController` can reconcile without spawning duplicates.

#### [NEW] [ocrmanga-extension/src/background/session-controller.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/session-controller.ts)
- Implements the serialized, lock-free-over-network state machine backed by `chrome.storage.session`:
  - `desiredOn`, `phase` (`OFF | STARTING | WAITING | ON | STOPPING | ERROR`), `generation`, `sessionId`, `sessionToken`, `backendOwnership`, `activeJobCount`, `errorKind`, `lastError`, `notice`.
- **Click handler (`handleActionClick()`):**
  - If `phase === "ERROR" && errorKind === "STOP_FAILED"`: sets `desiredOn = false`, `generation++` (retries OFF!).
  - Otherwise toggles `desiredOn = !desiredOn`, `generation++`.
  - Triggers non-reentrant `reconcileDesiredState()` loop (last decision always wins; stale generation results are discarded).
- **Startup Cancellation:** If user clicks during `STARTING`, aborts the active `AbortController` immediately, sends `close_session` to Native Host to clean up any partially started session-owned backend/worker, and settles cleanly to `OFF`.
- **YOJET Waiting with Progressive Backoff:**
  - When backend + worker are healthy but `healthDetails.sugoi.verified !== true`: transitions to `WAITING` (badge `WAIT`, tooltip `"Waiting for YOJET. Click to stop."` or concise mismatch cause like `"Port occupied by another service. Waiting for YOJET."`).
  - Backoff schedule: `2s → 4s → 8s → 15s → 30s` (capped at `30s`), backed by a `chrome.alarms` safety wake (`ocrmanga-yojet-wait`) so SW hibernation never stalls recovery.
  - The instant YOJET verifies, automatically transitions `WAITING → ON`, injects into all open `rawkuma.net` tabs, and starts translating with zero Refresh needed!
- **Explicit OFF:**
  1. Cancels all pending/waiting timers and clears all `chrome.alarms` (`ocrmanga-reconcile`, `ocrmanga-yojet-wait`).
  2. Broadcasts `{ type: "session_off", generation }` to all connected content ports and closes them (restoring original images immediately before backend teardown completes!).
  3. Calls `coordinator.cancelAllSessionJobs(sessionId)` (stops accepting jobs, aborts fetches/streams, releases all extension subscribers, calls `POST /jobs/{id}/cancel?force=false` for jobs with 0 extension subscribers so other external clients' shared jobs stay alive).
  4. Calls `nativeClient.closeSession(sessionId)` and waits for confirmation.
  5. If `stopped === false`: sets `phase = "ERROR"`, `errorKind = "STOP_FAILED"`, badge `!`, tooltip `"Not stopped yet — click to retry OFF"`. NEVER displays fake `OFF`.
  6. If `stopped === true`: wipes `sessionToken` from `chrome.storage.session`, sets `phase = "OFF"`, sets gray icon + badge `OFF` + tooltip (including `"OFF · external backend remains running"` when `external_manual`).
- **SW Restart Reconciliation (`reconcileOnWake()`):**
  - On `chrome.runtime.onStartup`: explicitly resets session state to `OFF` and clears alarms (new Chrome session always starts OFF).
  - On SW wake mid-session (when `chrome.storage.session` has `desiredOn === true` or `phase === "STOPPING"`): reconnects to Native Host via `reconcile_session`, resumes `ON`/`WAITING` or finishes `STOPPING` without spawning duplicate processes.
- **Badge & Tooltip Renderer (`renderActionUi()`):** Updates `chrome.action.setIcon`, `setBadgeText`, `setBadgeBackgroundColor`, and `setTitle` atomically from current `SessionControlState`.

#### [MODIFY] [ocrmanga-extension/src/background/job-coordinator.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/job-coordinator.ts)
- Add session gating: `setSessionContext(ctx: { active: boolean; generation: number; sessionId: string | null; token: string | null })`.
  - Reject any `translate_request` or `reconcile_page` when `!active` (returning `CANCELLED` / disconnecting old ports).
  - Ignore any late stream/cache/fetch result whose captured `generation !== currentGeneration` (strictly satisfies Contract #4 "Ignore late results").
- Add **tab-aware priority scheduling & bounded queue** (`maxPending = 12`, max 1 active backend inference):
  - `translate_request` carries optional `priority` (`visible` > `near` > `queued`) and `isActiveTab` (queried via `chrome.tabs.get(tabId)`).
  - When a tab closes (`chrome.tabs.onRemoved`) or its content port disconnects (`handlePortDisconnect`), release ONLY that tab's subscribers (preserving shared jobs needed by another open tab — satisfies U05!).
- Add `async cancelAllSessionJobs(): Promise<void>`:
  - Immediately marks session inactive, clears pending queue, aborts all `AbortController`s (both image fetches AND backend streams!), detaches all extension subscribers in ledger, and calls `POST /jobs/{jobId}/cancel` with `X-Subscriber-Id` & `force=false` for every active/queued job owned by this session.
- Pass `AbortSignal` into `acquireImageFromRequest` / `fetchValidatedImageUrl` so OFF during CDN image download cancels immediately (U04!).
- Keep `loadApiToken` fallback compatible with session token in `chrome.storage.session` (primary) so zero manual pairing is required.
- Add callback `onActiveCountChange(count: number)` so `SessionController` updates the `ON` tooltip with live processing panel count.

#### [MODIFY] [ocrmanga-extension/src/background/service-worker.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/service-worker.ts)
- Register all MV3 listeners synchronously at top level:
  - `chrome.action.onClicked` → `sessionController.handleActionClick(tab)`
  - `chrome.runtime.onInstalled` → clean up legacy scripts, initialize `OFF` badge, clear stale alarms
  - `chrome.runtime.onStartup` → reset to `OFF`, clear alarms
  - `chrome.tabs.onUpdated` → when `phase === "ON"` and tab URL matches supported reader (`https://rawkuma.net/*`) and status complete/URL changed, inject `content/reader.js` (top frame only)
  - `chrome.tabs.onActivated` → notify coordinator of active tab for queue prioritization
  - `chrome.tabs.onRemoved` → release that tab's subscribers cleanly
  - `chrome.alarms.onAlarm` → handle `ocrmanga-reconcile` and `ocrmanga-yojet-wait` ONLY when `desiredOn === true`
  - `chrome.runtime.onConnect` → reject immediately when `phase !== "ON"`; otherwise validate sender (`validatePortSender`) and register port
  - `chrome.runtime.onMessage` → trusted Options diagnostics/settings only (remove `start_sugoi_service` and manual permission-grant helpers)

---

### Component 5: RawKuma In-Place Reader Automation & Cleanup of Popup/Permission Forms

#### [NEW] [ocrmanga-extension/src/content/panel-detector.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/panel-detector.ts)
- Site adapter interface (`SiteReaderAdapter`) with `RawKumaAdapter` (`hostname === "rawkuma.net"`, chapter/reader container matching `#readerarea`, `.rdminimal`, `.chapter-content`, `[class*="reader"]`, fallback to large main-flow manga images on chapter URLs).
- Strict panel qualification:
  - Rejects elements inside `<header>`, `<nav>`, `<footer>`, `<aside>`, `.ads`, `.banner`, `.avatar`, `.logo`, `.thumb`, `.related`, `.comments`, `.sidebar`.
  - Requires `img.complete && img.naturalWidth >= 300 && img.naturalHeight >= 300` (and rejects extreme banner aspect ratios like `width / height > 4` when `height < 200`).
  - Resolves real image URL via `currentSrc || src` (ignoring `data:image/svg+xml` / blank lazy placeholders until real source loads).
  - Detects unsupported `<canvas>` or `<iframe>` chapter readers when reader container has large `<canvas>`/`<iframe>` and 0 qualifying `<img>` panels, reporting a specific non-repeating limitation notice.

#### [NEW] [ocrmanga-extension/src/content/overlay-renderer.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/overlay-renderer.ts)
- Manages in-place translated PNG rendering using `URL.createObjectURL(new Blob([pngBytes], { type: "image/png" }))` without shifting layout:
  - `WeakMap<HTMLImageElement, AppliedPanelState>` storing `{ originalSrc, originalSrcset, originalSizes, pictureSources: Array<{ el, srcset }>, appliedObjectUrl, sourceUrlKey }`.
  - Batches DOM writes inside `requestAnimationFrame` (per MV3 content script best practices).
  - On `restorePanel(img)` / `restoreAll()`: ONLY restores `originalSrc`/`srcset`/`pictureSources` if `img.src === state.appliedObjectUrl` (guarantees newer reader updates are NEVER overwritten!). Always revokes `appliedObjectUrl`.
  - Lightweight closed-Shadow-DOM status toast (top-right, non-blocking, auto-dismissing) for concise messages (e.g., `"OCRManga: Active"`, `"Canvas/iframe reader not supported"`, `"Chrome blocked access to cdn.rawkuma.com"` — shown once, never spammed).

#### [NEW] [ocrmanga-extension/src/content/reader.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/reader.ts)
- Single-instance per document guard (`globalThis.__ocrmangaReaderInstance`).
- Connects via `ContentPortClient` (reusing existing chunked Port transfer, epoch isolation, and SW-restart reconnect logic!).
- Uses `IntersectionObserver` (`rootMargin: "300px 0px"`, threshold `[0, 0.1]`) + `MutationObserver` (childList + `src`/`srcset`/`data-src` attributes) + `load` listeners + SPA `popstate`/`hashchange`/URL check for chapter navigation.
- Tracks per-image state (`idle | queued | translating | translated | failed`) keyed by `(element, resolvedSourceUrl)`.
  - If `img` source changes (reused DOM element or chapter switch): advances/cancels stale job, revokes old blob URL, re-queues new source.
  - If CDN fails for one panel: leaves original image intact, marks that panel failed (no unbounded retry loop), and continues translating remaining panels.
- On `{ type: "session_off" }` or unexpected permanent teardown:
  - Immediately detaches `IntersectionObserver`, `MutationObserver`, scroll/load/navigation listeners.
  - Restores every translated image cleanly and revokes all `blob:` URLs.
  - Removes Shadow DOM status toast and clears `globalThis.__ocrmangaReaderInstance`.

#### [MODIFY] [ocrmanga-extension/vite.config.ts](file:///d:/OCRManga/ocrmanga-extension/vite.config.ts) & [vite.content.config.ts](file:///d:/OCRManga/ocrmanga-extension/vite.content.config.ts)
- Update `vite.content.config.ts` to build `src/content/reader.ts` → `dist/content/reader.js` (IIFE, `inlineDynamicImports: true`).
- Remove `popup/popup` entry from `vite.config.ts` (and remove obsolete `public/content/client.js` placeholder, `src/popup/*`, and `src/content/picker.ts` if no longer referenced, or delete cleanly so no dead popup/picker UI remains in `dist/`).

#### [MODIFY] [ocrmanga-extension/src/options/options.html](file:///d:/OCRManga/ocrmanga-extension/src/options/options.html) & [options.ts](file:///d:/OCRManga/ocrmanga-extension/src/options/options.ts)
- Convert Options into a clean **Diagnostics & Advanced Settings** page:
  - **REMOVE** Section 4 ("Granted Site / CDN Host Permissions" domain input form, `chrome.permissions.request()`, Grant/Revoke buttons). Replace with a concise **read-only** Site Access Status view (showing whether Chrome currently permits `rawkuma.net` and `cdn.rawkuma.com`, explaining Chrome's site-access controls if revoked, with zero permission prompt triggers).
  - **REMOVE** `Start Sugoi` button and wildcard-start checkbox. Keep read-only YOJET/Sugoi status, verified model/PID/config info, and optional explicit override settings for advanced users.
  - **REMOVE** mandatory manual token entry workflow (keep read-only session/native-host status + one-line repair hint `repair_ocrmanga.bat`, plus cache stats/clear and offline CTD/MangaOCR config).

---

### Component 6: Packaging, Checksums & One-Page User Guide

- Build clean release package script (`package_ocrmanga.py`) that produces a clean distributable archive + `SHA256SUMS.txt` containing:
  - Updated root scripts (`install_ocrmanga.bat/.ps1`, `repair_ocrmanga.bat`, `uninstall_ocrmanga.bat`, `stop_ocrmanga.bat`, `ocrmanga_check.py`, `start_translator.bat`, `native_host/`)
  - Updated `ocrmanga-extension/` source + freshly built `ocrmanga-extension/dist/`
  - Updated `manga-image-translator/` modified/added source & test files
  - Concise one-page `OCRMANGA_QUICKSTART.md` (install, start YOJET yourself, click ON on RawKuma, click OFF, emergency stop, repair/uninstall)
- **Strictly excludes:** `.venv/`, `node_modules/`, `models/`, `api_token`, private logs, `.git/`, and NTFS junction targets. Never deletes or cleans up old installations.

---

## Verification Plan

### 1. Automated Unit & Integration Tests (All Must Pass)

**Extension (`D:\OCRManga\ocrmanga-extension`):**
```powershell
npm run typecheck
npm test
npm run build
```
- Inspect built `dist/manifest.json` (confirm no `default_popup`, no `optional_host_permissions`, minimal `host_permissions`, `nativeMessaging` present, valid icon paths) and confirm `dist/content/reader.js` and `dist/service-worker.js` exist with zero secrets.
- **New Vitest suites to add:**
  - `tests/session-controller.test.ts` — OFF→STARTING→ON→OFF, cancel during STARTING, rapid ON→OFF→ON generation fencing, WAITING backoff & auto-resume, STOP_FAILED retry-OFF behavior, SW restart reconciliation, new Chrome session starts OFF, alarm cleanup when OFF.
  - `tests/native-host-client.test.ts` — message correlation, timeout handling, `HOST_MISSING`/`HOST_DENIED` mapping, disconnect signaling.
  - `tests/job-coordinator-off.test.ts` — explicit `cancelAllSessionJobs()`, aborting in-flight image fetches & streams, ignoring late results after OFF, multi-tab shared job preservation when 1 tab closes vs. OFF cancelling session subscribers with `force=false` (preserving external clients).
  - `tests/reader-dom.test.ts` — `RawKumaAdapter` panel filtering (skips ads/avatars/logos/thumbnails/unready), lazy loading & `srcset`/`<picture>` handling, `<canvas>`/`<iframe>` unsupported notice, zero-shift in-place swap & exact DOM restore without overwriting newer reader `src` changes, object URL revocation.
  - `tests/manifest-and-permissions.test.ts` — verifies minimal manifest permissions, zero permission prompts when Chrome revokes site/CDN access, unknown domain ignored cleanly.

**Backend & Windows Native Host (`D:\OCRManga\manga-image-translator` + `D:\OCRManga\native_host`):**
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s test -p "test_server_lifecycle.py" -v
.\.venv\Scripts\python.exe -m unittest discover -s test -p "test_sugoi*.py" -v
.\.venv\Scripts\python.exe -m unittest discover -s ..\native_host\tests -p "test_*.py" -v
```
- **New Python test suites to add:**
  - `test/test_yojet_discovery.py` — dynamic port resolution from `YOJET\config.json`, `yojetServerCT2.py` + `yojetServer.py` ownership verification, rejecting Toolkit `flaskServer.py` on `14366` and foreign process on `14467`, once-per-generation `POST /translate` handshake, reversible v1 Toolkit → v2 `auto_yojet` migration while preserving custom explicit configs, `POST /sugoi/start` disabled (`403`).
  - `test/test_session_auth_and_shutdown.py` — `POST /auth/mint-session` + origin-bound session token verification + `POST /auth/revoke-session`, `GET /internal/control/status` reporting respawned replacement worker PID, `POST /internal/control/shutdown` refusing when other clients active (`409`) and cleanly shutting down worker + server when idle.
  - `native_host/tests/test_native_host.py` — binary length-prefixed framing, cross-process lock, port 8000 foreign-process conflict (no credentials sent!), manual backend detection & preservation on OFF, session-owned backend/worker startup + verified graceful shutdown + STOP_FAILED reporting, 15s disconnect grace period (abbreviated via env var in test) verifying both SW reconnect survival and Chrome-crash cleanup, emergency `stop_owned_processes()`, path-with-spaces & Chrome unpacked extension ID derivation + HKCU backup/restore simulation.
- Re-run canonical config parity check (`audit/parity.py` adapted for active tree).

### 2. Mandatory Acceptance Matrix (U01–U09 — Real vs. Simulated Explicitly Separated)

Every row will be reported with `PASS`, `FAIL`, or `NOT TESTED` and redacted evidence (never leaking tokens or private paths):

| ID | Scenario | Exact Verification Method & Evidence |
|---|---|---|
| **U01** | Clean Chrome profile & upgrade from 0.2.1 | Install via `install_ocrmanga.bat`, load `dist/`, click icon once. Confirm zero token/domain entry, zero extension permission forms/prompts, zero terminal/Refresh/Test/Select steps. Record any native Chrome dialogs separately. |
| **U02** | Backend OFF, YOJET active, RawKuma chapter open | Open a real `rawkuma.net` chapter with backend stopped and user-run YOJET active. Click icon once. Verify 1 backend (`8000`) + 1 worker (`8001`), real translated panels appear in place without page reload, record click-to-first-panel latency. |
| **U03** | YOJET started later OR port occupied by Toolkit/foreign service | Start ON while Toolkit occupies `14366` (or YOJET is stopped): confirm badge `WAIT`, zero text/credentials sent to wrong service, zero silent fallback. Start valid YOJET: confirm automatic resume to `ON` and real translation without Refresh. |
| **U04** | OFF during startup, image download, inference, and after results | Click OFF in each phase. Verify original images return immediately, zero late results applied, zero polling/alarms remain, verified session-owned backend/worker exit cleanly (record stop time), and YOJET PID/uptime remain untouched. |
| **U05** | Manual backend (`start_translator.bat`) + 2 tabs sharing images | Start manual backend; open 2 tabs with shared images. Close 1 tab: verify other tab completes. Click OFF: verify both tabs restore originals, manual backend & external clients remain running, tooltip shows `"OFF · external backend remains running"`. |
| **U06** | Rapid ON→OFF→ON, MV3 SW restart, Chrome crash/close, disable | Test rapid toggling (final intent consistent, 0 duplicate processes), force SW stop in `chrome://serviceworker-internals` (reconciles cleanly via grace window), simulate Chrome crash/close & disable (grace reaper stops owned procs), verify new Chrome session starts `OFF`. |
| **U07** | Long scroll, chapter change, CDN failure/revocation, unknown domain | Scroll long chapter + switch chapters on RawKuma (correct visible-first panels, no duplicates, zero CLS, clean DOM restore). Test CDN failure/revoked access (original preserved, single concise notice, no repeated prompts) and non-RawKuma tab (ignored, no access expansion). |
| **U08** | Missing host, wrong ID registration, auth rejected, worker fails to stop | Test each fault injection: confirm accurate `!` badge + brief cause + recovery hint, zero false `OFF`/`ON`, zero secrets in logs, and `STOP_FAILED` keeps OFF retryable. |
| **U09** | Reinstall, path with spaces, and full recovery | Test install/repair/uninstall in a directory containing spaces (`D:\Temp\OCR Manga Space Test\`), verify extension ID computation & HKCU registration backup/restore, verify emergency `stop_ocrmanga.bat`, and confirm original files & user changes stay intact. |

> **Completion Rule:** We will NOT mark the product ready for daily use until automated tests pass AND live ON → real RawKuma + YOJET translation → OFF → ON verification is executed and evidenced on Windows/Chrome (with any step blocked by user-controlled YOJET launch clearly coordinated with you).
