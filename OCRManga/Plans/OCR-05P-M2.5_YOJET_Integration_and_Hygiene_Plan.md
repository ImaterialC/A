# OCR-05P-M2.5 Implementation Plan (Final: Sugoi-Toolkit-First Architecture)

> [!IMPORTANT]
> **Status:** Finalized for publication per Lead architectural approval and binding amendments.
> **Primary / Default Provider:** **Sugoi-Toolkit (`C:\Tool\Sugoi-Toolkit`, `http://127.0.0.1:14366`)**.
> **Optional Alternative Provider:** **YOJET (`C:\Tool\YOJET`, `http://127.0.0.1:14467`)**.
> **Temporary Migration Rollback:** In-process local CT2 (`models\translators\sugoi\`), non-default and never auto-selected.
> **Out of Scope:** All **M3** features remain strictly out of scope for M2.5.
> **Protection Invariant:** Both external installations (`C:\Tool\Sugoi-Toolkit\`, `C:\Tool\YOJET\`), Translator++, external MTL game dependencies, valid NTFS junctions, and canonical M1/M2 audit reports & regression harnesses are strictly protected from deletion, renaming, quarantine, or modification. Port conflicts are **never** resolved by terminating processes or editing external configurations.

---

## Goal Description

Deliver a focused pre-M3 maintenance milestone (**OCR-05P-M2.5**) that:

1. Reuses the owner's primary **Sugoi-Toolkit** offline translation server (`C:\Tool\Sugoi-Toolkit`, Python/Waitress CT2 server at `http://127.0.0.1:14366`) by default, with **YOJET** (`C:\Tool\YOJET`, `http://127.0.0.1:14467`) as an optional alternative and existing local CT2 inference preserved strictly as a temporary rollback.
2. Protects simultaneous operation of **Sugoi-Toolkit**, **YOJET**, **Translator++**, and **MTL games** without loading a second Sugoi model into GPU VRAM, modifying external configuration files, terminating shared processes, or exposing an unverified `0.0.0.0`-bound service via managed startup.
3. Eliminates fingerprint, provider-switch, and caching races across extension health checks, backend job admission, worker execution, and IndexedDB/retained-result caching while preserving existing-job reconciliation when the current provider is offline or changed.
4. Adds minimal, secure provider controls in the Chrome extension **popup** and **options page** (provider selection, installation directory, endpoint/port, connection/readiness/firewall status, detected model info, **Test Connection**, and idempotent **Start Sugoi** — with **no Stop Sugoi** control) while preserving all M1 security/auth boundaries, M2 canonical config parity, and existing `manifest.json` permissions.
5. Executes an evidence-based, backup-verified **Stage A** cleanup strictly inside **`D:\OCRManga`** only after all backup-restorability and pre-cleanup integration gates pass, while deferring **Stage B** (`models\translators\sugoi\`) until separate approval after an owner soak period.

### Explicit Non-Goals (M3 Out of Scope)

- No M3 features: no multi-language pairs beyond `JPN->ENG` / `auto->ENG`, no online/cloud translators (DeepL, Papago, LLM/API providers), no OCR/detector/inpainting/renderer redesigns, no `manifest.json` permission expansion, and no UI redesign beyond minimal Sugoi provider controls.

---

## 1. Verified External Runtime Findings (Read-Only Inspection)

### 1.1 Primary Installation: `C:\Tool\Sugoi-Toolkit`

Inspected `User-Settings.json`, `Offline-Translator-Server.bat`, `Sugoi-Translator-Offline.bat`, `activateOffline.bat`, `offlineTranslation/activateOfflineTranslationServer.bat`, `offlineTranslation/flaskServer.py`, `main.js`, `offlineModule.js`, `Translator.js`, `inputTextFilter.js`, `translationFilter.js`, `requestTranslation.js`, and `Manga-Batch-Translator/batch_translate.py`.

| Property | Verified Evidence |
|---|---|
| Installation root | `C:\Tool\Sugoi-Toolkit` |
| Bundled Python runtime | `C:\Tool\Sugoi-Toolkit\Code\Power-Source\Python39\python.exe` — Python **3.9.10**, Flask **2.0.2**, Werkzeug **2.0.2**, Waitress WSGI, **CTranslate2 4.2.1**, SentencePiece |
| Bundled CUDA 12 DLLs | `offlineTranslation\{cublas64_12.dll, cublasLt64_12.dll, cudart64_12.dll}` |
| Two-tier server architecture | **Tier 1 (CT2 HTTP Server):** `offlineTranslation\flaskServer.py` on port **`14366`** (`host='0.0.0.0'`, Waitress `serve(app, host=host, port=port)`).<br>**Tier 2 (Stateful Node.js UI/Clipboard Bridge):** `main.js Offline` on HTTP port **`14467`** + WebSocket port **`14367`**. |
| Config file (read-only) | `C:\Tool\Sugoi-Toolkit\Code\User-Settings.json` -> `Sugoi_Japanese_Translator.Offline`: `pythonFlaskServerPortNumber=14366`, `HTTPserverPortNumber=14467`, `websocketServerPortNumber=14367`, `device="cuda"`, `gpu=false` (unused by `flaskServer.py`), `intra_threads=4`, `inter_threads=1`, `beam_size=5`, `repetition_penalty=3`, `disable_unk=true`, `originalLanguage="ja"`, `translationLanguage="en"` |
| GPU configuration | **CUDA active**: `flaskServer.py:37` instantiates `ctranslate2.Translator(modelDir, device=device, ...)` with `device="cuda"` from `User-Settings.json`. |
| Installed CT2 model | `offlineTranslation\models\ct2Model\` (`model.bin` 1,102,425,134 B, `config.json`, `source_vocabulary.json`, `target_vocabulary.json`) + `models\spmModels\spm.{ja,en}.nopretok.model` (byte-identical to OCRManga's local `spm.*.model`: `1bff3529...` / `183aad11...`). |
| Direct entry point & launcher | `C:\Tool\Sugoi-Toolkit\Code\Power-Source\Python39\python.exe -s -E flaskServer.py` with `cwd = C:\Tool\Sugoi-Toolkit\Code\backendServer\Program-Backend\Sugoi-Japanese-Translator\offlineTranslation`. |
| Actual `flaskServer.py` API contract (`14366`) | Single route `@app.route("/", methods=['POST', 'GET'])`:<br>• Request: `POST /` (`Content-Type: application/json`) body `{"message": "translate sentences", "content": ["日本語1", "日本語2"]}` (list -> JSON array of strings; single string -> JSON string).<br>• Response quirk: `flaskServer.py:85` returns raw `json.dumps(finalResult)` with Flask default `Content-Type: text/html; charset=utf-8` (client must parse `json.loads(resp.text)`).<br>• **No `/status` or `/config` route**: `GET /status` and `GET /config` return `404`; `GET /` without JSON returns `400`; `POST /` with unknown `message` returns `500`.<br>• **Forbidden message**: `{"message": "close server"}` — never send. |
| Why `flaskServer.py` (`14366`) is targeted instead of Node `main.js` (`14467`) | 1. **`main.js` (`14467`) is stateful and unsafe for concurrent MTL games**: mutates a single global `currentTranslationText`, broadcasts every translation every `300ms` over WebSocket (`14367`) to game overlays, hooks the clipboard, accepts single strings only, triggers Google Analytics (`googleAnalytics.logSugoiTranslatorEvent()`), and collides with YOJET's port `14467`.<br>2. **`flaskServer.py` (`14366`) avoids Node overlay/clipboard/analytics side effects** and is already the shared backend invoked by `offlineModule.js:34` and `Manga-Batch-Translator/batch_translate.py:108`, allowing OCRManga and MTL games to reuse a single loaded CT2 model instance. Concurrent behavior under Waitress multi-threading + `ctranslate2.Translator(inter_threads=1)` + SentencePiece is **not assumed** to be unconditionally thread-safe or jitter-free; OCRManga serializes its own outbound requests (`Semaphore(1)`, `<=16`-line batches) and validates mixed load via measurable concurrent MTL compatibility tests (Gate P6). |
| **Security Finding: `0.0.0.0:14366` Wildcard Bind & Host Firewall State** | `flaskServer.py` binds `host='0.0.0.0'` on port `14366` (all interfaces, unauthenticated, including `{"message": "close server"}`). Read-only host inspection (`netsh advfirewall`) confirmed: all 3 Windows Firewall profiles (`Domain`, `Private`, `Public`) are `ON` with default `BlockInbound,AllowOutbound`, **BUT** an existing **Enabled** Inbound **Allow** rule (`Rule Name: Python`, `Profiles: Private`, `Protocol: TCP`, `LocalPort: Any`, `LocalIP: Any`, `RemoteIP: Any`, `Action: Allow`) matches `C:\Tool\Sugoi-Toolkit\Code\Power-Source\Python39\python.exe`. Consequently, TCP `14366` is currently exposed to `Private`-network LAN peers unless the owner restricts/blocks it. OCRManga never edits `flaskServer.py` or Windows Firewall rules; instead, managed startup enforces the firewall verification gate in Section 2.2. |

### 1.2 Optional Alternative Installation: `C:\Tool\YOJET`

Inspected `C:\Tool\YOJET\config.json`, `pys\yojetServer.py`, `pys\yojetServerCT2.py`, `server.bat`, and `README.md`.

| Property | Verified Evidence |
|---|---|
| Installation root | `C:\Tool\YOJET` |
| Bundled Python runtime | `C:\Tool\YOJET\Python\python.exe` — Flask **2.1.2**, Werkzeug **2.1.2**, **CTranslate2 2.21.1**, SentencePiece |
| Entry point & launcher | `C:\Tool\YOJET\Python\python.exe pys\yojetServer.py -c default` with `cwd = C:\Tool\YOJET` (dispatches to `yojetServerCT2.py` when `model.engine == "ct2"`). Commonly launched via `yojet-servman.exe`. |
| Config file (read-only) | `C:\Tool\YOJET\config.json`: `host="127.0.0.1"`, `port=14467`, `useGpu=true`, `model="sugoi-ct2-4.0"`, `isCacheEnabled=false`, `startServerOnAppOpen=true` |
| API contract (`14467`) | • `GET /status` -> `200 text/plain` `"READY"`.<br>• `GET /config` -> `200 application/json` (`info` + parsed `model: {name, engine, version, langFrom, langTo}`).<br>• `POST /translate` (`Content-Type: application/json`) body `{"t": ["日本語1", ...]}` -> `200` JSON array (`text/html` header quirk -> parse via `json.loads(resp.text)`). Works on both CT2 and Fairseq engines.<br>• **Landmines**: `POST {"message": "status"}` crashes `yojetServerCT2.py` (line 288 `status` shadowed by line 462 `def status():`); `disable_unk=False` can emit `<unk>` (strip on client); `GET /shutdown` and `POST {"message": "close server"}` are strictly forbidden; if `isCacheEnabled=true`, YOJET uses a single global SQLite cursor (`db = con.cursor()`), so OCRManga serializes outbound calls and never mutates input with `@`. |

---

## 2. Corrected Architecture & Binding Invariants

```mermaid
flowchart LR
    subgraph Ext["Chrome Extension (MV3 — unchanged manifest.json)"]
        Popup["Popup Menu<br/>Provider / Status / Firewall / Test / Start"]
        Options["Options Page<br/>Provider / Dir / Endpoint / Model / Approval / Test / Start"]
        SW["Service Worker<br/>(api-client + job-coordinator)<br/>Sends X-Model-Fingerprint on new jobs;<br/>Reconciles existing jobs offline/post-switch"]
        IDB[("IndexedDB Cache<br/>keyed by verified model_fingerprint")]
    end

    subgraph Backend["OCRManga Backend (127.0.0.1:8000, M1 Auth)"]
        API["FastAPI server/main.py<br/>/health/details, /sugoi/*, /jobs/*, /translate/*"]
        Lock["Atomic admission_config_lock<br/>+ config_epoch"]
        Mgr["SugoiProviderManager<br/>sugoi_providers.py<br/>(Trusted Roots + Firewall Verifier<br/>+ Service-Generation Tracker + Spawn Lock)"]
        LocalCfg[("%LOCALAPPDATA%\\OCRManga\\<br/>sugoi_config.json<br/>sugoi_launch_state.json")]
        Worker["Shared Worker (127.0.0.1:8001)<br/>CTD + MangaOCR + SugoiTranslator<br/>(Per-Job Immutable Binding + Generation Check<br/>+ Explicit Local CT2 Unload)"]
    end

    subgraph Primary["Primary External Provider (Default)"]
        ST["Sugoi-Toolkit flaskServer.py<br/>127.0.0.1:14366 (Waitress, CT2 4.2.1, CUDA)<br/>(Note: binds 0.0.0.0 — firewall-gated managed start)"]
        STGames["MTL Games / Sugoi Node Bridge (14467/14367)<br/>Shares single 14366 model instance"]
    end

    subgraph Optional["Optional Alternative Provider"]
        YJ["YOJET yojetServer.py / CT2<br/>127.0.0.1:14467 (Flask, CT2 2.21.1, CUDA)"]
        TPP["Translator++ / MTL Games"]
    end

    Popup & Options -->|"Trusted runtime.sendMessage"| SW
    SW -->|"X-OCRManga-Token (127.0.0.1:8000 only)"| API
    SW <--> IDB
    API <--> Lock
    Lock <--> Mgr
    Mgr <--> LocalCfg
    API -->|"Immutable sugoi_binding + service_generation"| Worker
    Mgr -->|"Generation Probe / Firewall Check / Gated Start<br/>(trust_env=False, follow_redirects=False)"| ST
    Mgr -.->|"Optional when provider=yojet"| YJ
    Worker -->|"Serialized Semaphore(1), <=16 lines,<br/>absolute deadline"| ST
    Worker -.->|"Serialized Semaphore(1), <=16 lines,<br/>absolute deadline"| YJ
    STGames <-->|"Uninterrupted shared use"| ST
    TPP <-->|"Uninterrupted shared use"| YJ
```

### 2.1 Configuration Precedence (No Startup Batch Override)

Configuration resolution follows one strict, deterministic precedence order for every provider field (`provider`, `location`, `endpoint`):

$$\text{Explicit CLI Flags} > \text{Explicit Environment Variables} > \text{Persisted Settings} > \text{Built-in Defaults}$$

1. **Explicit CLI arguments** (`server/args.py`: `--sugoi-provider`, `--sugoi-endpoint`, `--sugoi-location`) — highest precedence.
2. **Explicit process environment variables** (`OCRMANGA_SUGOI_PROVIDER`, `OCRMANGA_SUGOI_URL`, `OCRMANGA_SUGOI_DIR`) — applied only when explicitly set to a non-empty value by the caller.
3. **Persisted settings** (`%LOCALAPPDATA%\OCRManga\sugoi_config.json`, written atomically via temp file + `os.replace`).
4. **Built-in defaults** (`provider="sugoi_toolkit"`, `location="C:\\Tool\\Sugoi-Toolkit"`, `endpoint="http://127.0.0.1:14366"`).

**Startup Batch Invariant (`D:\OCRManga\start_translator.bat`):**
- `start_translator.bat` **MUST NOT** set `OCRMANGA_SUGOI_PROVIDER`, `OCRMANGA_SUGOI_URL`, or `OCRMANGA_SUGOI_DIR` and **MUST NOT** pass `--sugoi-*` default flags. Built-in defaults already select Sugoi-Toolkit when no CLI flag, env var, or persisted setting is present, while saved user preferences in `sugoi_config.json` (e.g., switching to `yojet` or `local`) survive backend restarts cleanly.
- `start_translator.bat` preserves `HF_HOME`, `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `--host 127.0.0.1 --port 8000 --use-gpu` (and may forward optional `%*` arguments if explicitly passed by the caller).
- **Override Transparency**: `GET /sugoi/status` and `GET /health/details` report `field_sources` (`cli | env | persisted | default`) and `locked_fields`. If `POST /sugoi/config` attempts to modify a field currently overridden by explicit CLI or environment variables, the backend rejects the request with **HTTP `409 Conflict`** (`code="config_overridden_by_cli_or_env"`) instead of silently writing an ignored setting; Options UI clearly marks locked fields as read-only with their active override source.

### 2.2 Wildcard (`0.0.0.0`) Binding & Firewall-Gated Managed Startup

Because `Sugoi-Toolkit`'s `flaskServer.py` binds `host='0.0.0.0'` on port `14366` (and OCRManga never modifies external scripts or Windows Firewall rules):

1. **Read-Only Firewall Verification (`verify_wildcard_port_firewall(port, exe_path, deadline)`)**:
   - Invoked whenever a provider binds a non-loopback address (`sugoi_toolkit` always; `yojet` only if its read-only `config.json` specifies a non-loopback `host` such as `0.0.0.0`, `*`, or `::`).
   - Uses bounded read-only OS inspection (`netsh advfirewall` / Win32 Firewall COM `HNetCfg.FwPolicy2`, `shell=False`, absolute deadline `<= 3.0s`) to verify **both**:
     a. All active Windows Firewall profiles (and `Domain`/`Private`/`Public`) are **Enabled (`ON`)** with default policy **`BlockInbound`**, **AND**
     b. Either an explicit enabled **Inbound Block** rule blocks non-loopback TCP traffic to `port` (or `exe_path`) across active profiles, **OR** zero enabled **Inbound Allow** rules permit non-loopback TCP traffic (`RemoteIP` not strictly loopback) to `port`/`Any` for `exe_path` or `Any` program.
   - Any query error, timeout, missing privilege, or third-party firewall that cannot be conclusively verified yields `firewall_verified = False` (fail-closed).
   - Reports structured status in `/sugoi/status` and `/health/details`: `binds_wildcard`, `firewall_verified`, `firewall_reason`, `firewall_blocking_rules` (e.g., `"Python (Private, TCP Any -> C:\\Tool\\Sugoi-Toolkit\\...\\python.exe)"`), and `wildcard_start_approved`.
2. **Managed Startup Policy (`POST /sugoi/start`)**:
   - If `binds_wildcard == False` (e.g., YOJET with `host="127.0.0.1"`): normal managed startup proceeds.
   - If `binds_wildcard == True` and `firewall_verified == True`: managed startup proceeds.
   - If `binds_wildcard == True` and `firewall_verified == False`:
     - **Default behavior (fail-closed)**: `POST /sugoi/start` refuses to spawn and returns **HTTP `412 Precondition Failed`** (`status="firewall_unverified"`, `ok=false`, actionable details naming the detected exposure/rule and listing the owner's 3 safe choices):
       1. **Manual startup** outside OCRManga (recommended if keeping existing Sugoi-Toolkit firewall rules): OCRManga detects and attaches to the running `127.0.0.1:14366` server without spawning, displaying a non-blocking LAN-exposure warning badge in Popup/Options.
       2. **Owner firewall hardening** (performed manually by owner, never by OCRManga): add an Inbound Block rule for TCP `14366` or restrict/remove the `Python` Private Inbound Allow rule so `firewall_verified` becomes `true`.
       3. **Explicit owner approval**: owner explicitly opts in via local environment `OCRMANGA_ALLOW_UNVERIFIED_WILDCARD_START=1` OR explicit persisted acknowledgment (`allow_unverified_wildcard_start: true` in `sugoi_config.json`, strictly `false` by default, only settable via a dedicated unchecked-by-default warning confirmation in Options and explicit request flag).

### 2.3 Shared-Service Safety, Trusted-Root Security & Duplicate-Launch Prevention

- **Zero External Mutation & Zero Forced Conflict Resolution**: Never writes to `C:\Tool\Sugoi-Toolkit\Code\User-Settings.json`, `C:\Tool\YOJET\config.json`, `C:\Tool\YOJET\db\cache.db`, `flaskServer.py`, or any external file. Never resolves port conflicts by terminating processes or modifying external configs. Never sends `{"message": "close server"}` or `GET /shutdown`, never stops any external process on extension/backend/browser shutdown, and never exposes a **Stop Sugoi** control.
- **No Silent Provider Switching or Auto-Launch**: Offline or errored providers fail explicitly with actionable status — never silently switching to `yojet` or `local`, and never auto-spawning.
- **Trusted Installation Root Validation**:
  - Server enforces a locally controlled trusted-root allowlist: defaults to `{C:\Tool\Sugoi-Toolkit, C:\Tool\YOJET}`, extendable **only** via local environment variable `OCRMANGA_TRUSTED_SUGOI_ROOTS` (never modifiable over HTTP).
  - Configured `location`, launch executable (`python.exe`), and entry script (`flaskServer.py` / `yojetServer.py`) are canonicalized via `os.path.abspath` + `os.path.realpath` and verified to be regular files strictly inside the allowlisted canonical root (rejecting `..`, UNC paths, drive-relative paths, or junction/symlink escapes).
  - Spawning uses `shell=False`, fixed argument lists, `stdin=subprocess.DEVNULL`, `DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP`, `close_fds=True`, `PYTHONIOENCODING=utf-8`, logging to bounded/rotated `%LOCALAPPDATA%\OCRManga\logs\sugoi-<provider>.log` (`<= 5 MiB` rotate/truncate on launch).
- **HTTP Hardening (All External Calls)**:
  - Strict loopback URL validation (`http://127.0.0.1:<port>`, `http://localhost:<port>`, `http://[::1]:<port>`, port `1024..65535`, no userinfo, no path/query/fragment).
  - Single shared `httpx.AsyncClient(follow_redirects=False, trust_env=False, limits=httpx.Limits(max_connections=4, max_keepalive_connections=2))` per provider manager, closed on FastAPI shutdown.
  - Outbound headers strictly `{"Content-Type": "application/json"}` — **never** forwards `X-OCRManga-Token`, `Authorization`, `Cookie`, or `X-Nonce`.
- **5-Scenario Duplicate-Launch Prevention (`Start Sugoi`)**:
  1. **Concurrent requests**: Serialized under an in-process `asyncio.Lock` + coalesced `_active_start_task`.
  2. **Slow startup (3–15s CUDA load)**: Immediately after `Popen`, atomically persists `{provider, pid, create_time_ns, endpoint, location, started_at}` to `%LOCALAPPDATA%\OCRManga\sugoi_launch_state.json`. While that PID/create_time is alive and booting, requests report `state="starting"` and wait instead of respawning.
  3. **Startup timeout**: If the absolute `30.0s` readiness deadline expires while the tracked PID is alive, returns HTTP `202` (`starting=true`) and retains launch state so subsequent clicks wait on the same process.
  4. **Backend restart**: Before spawning, checks (a) TCP listener on `(host, port)`, (b) tracked PID in `sugoi_launch_state.json` verified by PID + `create_time_ns` + command-line match, and (c) OS process table query (`shell=False`) for an existing `flaskServer.py`/`yojetServer.py` inside the canonical root.
  5. **Occupied port**: If TCP connect succeeds, OCRManga **never** spawns and **never** terminates the occupant: if generation/protocol verification succeeds, it reuses the running server (`already_running=true`); if incompatible (e.g., YOJET on `14366`, Sugoi Node `main.js` on `14467`, or unknown listener), it returns **HTTP `409 Conflict`** (`status="occupied_incompatible"`).

### 2.4 Service-Generation Verification & Closing All Fingerprint Races

- **Canonical Config Parity Preserved**: `manga_translator.config.Config` and `CANONICAL_OFFLINE_SUGOI_CONFIG` (1,231 bytes) remain **100% unchanged** (`audit/parity.py` & `defaults-and-hash.test.ts` remain green).
- **Schema Version & Non-Sugoi Base Fingerprint**:
  - Bump `PIPELINE_SCHEMA_VERSION = "ocrmanga-m2.5-sugoi-provider-v1"`.
  - Compute `base_model_fingerprint` from non-Sugoi local models (`detection/*`, `ocr/*`, and MangaOCR snapshot files resolved through the valid junction while skipping `.git/`). Local `models/translators/sugoi/` is excluded for external providers so future Stage B cleanup cannot churn valid external cache keys.
- **Verification Bound Strictly to Running Service Generation + Verified Model Assets**:
  - Verification is **never** cached solely by `(port)` or a blind TTL. Every verified state is keyed by an exact **`service_generation`** tuple combining the live running process identity and verified model/config assets:
    - **`sugoi_toolkit`**:
      - Live TCP listener ownership `(listener_pid, listener_create_time_ns)` resolved via Win32 `GetExtendedTcpTable` (`iphlpapi.dll` via `ctypes`) + `OpenProcess`/`GetProcessTimes` + command-line/executable path check matching canonical trusted `python.exe` + `flaskServer.py` (sub-millisecond, zero shell spawn). If listener PID matches an incompatible process or cannot be verified to belong to the trusted Sugoi-Toolkit server (e.g., elevation mismatch), `verified=False` unless verified live with non-cached generation token.
      - Verified model assets: SHA-256 digest of relevant `Code\User-Settings.json` Offline CT2 fields (`pythonFlaskServerPortNumber`, `device`, `intra_threads`, `inter_threads`, `beam_size`, `repetition_penalty`, `disable_unk`, `originalLanguage`, `translationLanguage`, confirming port == endpoint port and `ja -> en`), SHA-256 of `ct2Model\{config.json, source_vocabulary.json, target_vocabulary.json}`, content SHA-256 of `ct2Model\model.bin` (cached in-process keyed by `(realpath, size, mtime_ns)` so repeat checks cost <1ms while detecting content edits), and SHA-256 of `spmModels\spm.{ja,en}.nopretok.model`.
      - Protocol handshake: `GET /status` + `GET /config` negative check (rejecting YOJET mismatch on same port) followed by a one-time `POST /` `{"message": "translate sentences", "content": ["はい"]}` confirming a 1-element string JSON array. Cached **only** while `service_generation` (`listener_pid`, `listener_create_time_ns`, `user_settings_digest`, `ct2_asset_digest`) is unchanged; any server restart, PID replacement, config edit, or model file change immediately invalidates verification and forces re-handshake.
      - Cache identity: `sugoi:sugoi_toolkit:<endpoint>:gen=<sha256_16(service_generation)>:ct2=<ct2_asset_digest_16>:cfg=<user_settings_digest_16>` (or stable asset+config key paired with `service_generation` verification token: specifically, `sugoi_cache_identity` hashes `provider + endpoint + ct2_asset_digest + user_settings_digest` so routine server restarts with the *identical* verified model/config retain valid IndexedDB cache hits **after** the new process generation passes a fresh live handshake, while `service_generation` tracks `(listener_pid, listener_create_time_ns, ct2_asset_digest, user_settings_digest)` to force re-verification on every process restart or asset change!).
    - **`yojet`**:
      - Live `(listener_pid, listener_create_time_ns)` (when inspectable) + live `GET /status == "READY"` + live `GET /config` confirming `langFrom="ja"`, `langTo="en"`, `info.model`, `model.engine`, `model.version`, `useGpu`, plus read-only model file metadata under `C:\Tool\YOJET\models\<model>\` when configured root matches.
      - Any change in listener generation or live `/config` digest immediately invalidates prior verification.
      - Cache identity: `sugoi:yojet:<endpoint>:model=<info.model>:engine=<model.engine>:ver=<model.version>:pair=ja_en:gpu=<useGpu>:assets=<model_asset_digest_16>`.
    - **`local`**:
      - Verified local `models/translators/sugoi/{big-ja-en, spm.*.model}` asset digest (`config.json`, vocab files, `model.bin` content digest cached by `(realpath, size, mtime_ns)`, `spm.*.model` SHA-256).
      - Cache identity: `sugoi:local:<local_sugoi_asset_digest_16>`.
- **Closing All 5 Fingerprint & Caching Race Windows**:
  1. **Extension `/health/details` -> Backend admission**: Extension sends `X-Model-Fingerprint: <modelFingerprint>` on `POST /translate/*` alongside `X-Idempotency-Key`. On **new** job admission under `admission_config_lock`, backend performs live generation-checked verification and computes authoritative `model_fp`. If `X-Model-Fingerprint` is supplied and differs from authoritative `model_fp`, backend rejects with **HTTP `409 Conflict`** (`code="model_fingerprint_mismatch"`, returning current `X-Model-Fingerprint` header) — zero inference, zero cache poisoning. Extension refreshes `/health/details` at most once on `409 model_fingerprint_mismatch` before retrying (bounded to 1 refresh; never loops).
  2. **Backend admission <-> Provider switching**: Serialized under one shared `admission_config_lock` + monotonic `config_epoch` (Section 2.5).
  3. **Backend admission -> Worker execution**: Every admitted job records immutable `sugoi_binding` (`provider`, `endpoint`, `config_epoch`, `service_generation`, `sugoi_cache_identity`, `model_fingerprint`, `batch_size`, `read_timeout_s`, `page_deadline_monotonic`) on `JobRecord` and passes it via `QueueElement` -> worker RPC (`attr` dict of primitive types; `SAFE_PICKLE_MODULES` untouched).
  4. **Worker pre-call & post-call verification**: Immediately before dispatching external batch requests AND immediately after the final batch returns in `SugoiTranslator._infer()`, worker confirms the live service generation (`listener_pid`, `listener_create_time_ns`, asset/config digest) still matches `sugoi_binding.service_generation`. If the external service restarted, swapped models, or changed config mid-translation, worker fails the job cleanly (`SugoiGenerationMismatchError`, stream error frame `status=2`, non-cacheable) instead of attaching an unverified translation to `model_fingerprint`.
  5. **Backend completion -> Extension IndexedDB cache write**: Backend includes authoritative `X-Model-Fingerprint` on `/translate/*` and `/jobs/{job_id}/result` responses and `model_fingerprint` in `/jobs/{job_id}` and `/jobs/by-key/{key}` JSON. Extension writes to IndexedDB under `idempotencyKey` **only** when the returned `model_fingerprint` matches `entry.modelFingerprint` and is non-empty. Unverified states (`sugoi.verified !== true` or `model_fingerprint == null`) can **never** authorize IndexedDB cache reads or writes for new Sugoi jobs.

### 2.5 Existing-Job Reconciliation, Atomic Admission/Config, Bounded Resources, Absolute Deadlines & No Duplicate Inference

1. **Preserving Existing-Job Reconciliation When Current Provider Is Offline or Changed**:
   - **Backend job endpoints**: `GET /jobs/{job_id}`, `GET /jobs/by-key/{key}`, `GET /jobs/{job_id}/result`, `GET /jobs/{job_id}/stream`, and `POST /jobs/{job_id}/cancel` **never** check or require the current Sugoi provider to be online, verified, or unchanged. Each `JobRecord` retains its own immutable `model_fingerprint`, status, stream, and retained result bytes until normal LRU/TTL expiry.
   - **Backend `POST /translate/*` idempotent reattach**: Inside `admission_config_lock`, **before** checking current provider readiness or current `X-Model-Fingerprint`, check `job_store` for an existing reusable job (`queued`, `running`, or `completed` with retained result) matching `idempotency_key` (verifying `request_fingerprint` against the existing job's own recorded `model_fingerprint`). If found, reattach or return the retained result immediately even if the external provider is currently offline or the user already switched providers.
   - **Extension reconciliation paths**: `reconcilePendingJobs()`, `reconcileSingleEntry()`, `consumeAuthoritativeJobStatus()`, and `reconcile_page` **never** gate on `details.sugoi?.verified === true`. They reconcile directly via `/jobs/{jobId}`, `/jobs/by-key/{key}`, `/jobs/{jobId}/result`, `attachJobStream()`, and (if retained result expired) the job's already-verified `entry.idempotencyKey` in IndexedDB. Only **new** `translate_request` submissions gate on `details.sugoi?.verified === true` before IndexedDB cache lookup or `POST /translate/*`.

2. **Atomic Job Admission & Provider Configuration Changes**:
   - Introduce a single backend `admission_config_lock = asyncio.Lock()` + monotonic `config_epoch: int` shared across `server/request_extraction.py` and `POST /sugoi/config` in `server/main.py`.
   - **New Job Admission (`get_ctx`, `while_streaming`, `get_batch_ctx`)**:
     - *Step 1 (Fast existing-job check under lock)*: If `idempotency_key` already maps to a reusable job in `job_store`, reattach/return retained result without decoding or requiring current provider online (preserving reconciliation and avoiding duplicate inference).
     - *Step 2 (Fast offline preflight before decode)*: For `translator == "sugoi"`, verify live generation readiness before `decode_and_reserve_image()`; if offline/unverified, return HTTP `503` immediately (zero decode work, zero budget slots reserved).
     - *Step 3 (Bounded decode & budget reservation)*: `clean_img, reservation = await decode_and_reserve_image(image)` outside the lock (enforcing `MAX_UPLOAD_BYTES`, `MAX_IMAGE_PIXELS`, `budget_manager` limits).
     - *Step 4 (Atomic commit under `admission_config_lock`)*:
       - Re-check `job_store` by `idempotency_key` (if a concurrent identical POST won the race during Step 3, release `reservation` and attach/return retained — zero duplicate inference).
       - Re-verify `config_epoch`, live generation-verified provider state, and `X-Model-Fingerprint` header match; on any mismatch or offline transition during Step 3, immediately `await budget_manager.release(reservation)` and return `409` or `503` (zero leaked slots).
       - Register `JobRecord` (storing `model_fingerprint` and immutable `sugoi_binding`) in `job_store` and enqueue `QueueElement` into `task_queue` atomically before releasing `admission_config_lock`.
   - **Provider Configuration Change (`POST /sugoi/config` under `admission_config_lock`)**:
     - Reject with `409` if any modified field is CLI/env-locked (`config_overridden_by_cli_or_env`).
     - Atomically check zero active/queued work: `job_store.has_active_jobs() == False` AND `len(task_queue.queue) == 0` AND `budget_manager.active_slots == 0` AND `executor_instances.active_job_id is None`. If busy, return **HTTP `409 Conflict`** immediately.
     - Validate trusted root, loopback endpoint, and firewall/approval fields.
     - If transitioning **away from `local`** to `sugoi_toolkit` or `yojet`, invoke worker `unload_sugoi_local()` RPC while still holding `admission_config_lock` so local CT2 VRAM is released cleanly before any external job can be admitted.
     - Atomically persist `%LOCALAPPDATA%\OCRManga\sugoi_config.json`, increment `config_epoch += 1`, clear generation verification cache, and return fresh status.

3. **Bounded Resources**:
   - All M1 bounds remain enforced (`MAX_UPLOAD_BYTES`, `MAX_CONFIG_BYTES`, `MAX_IMAGE_PIXELS`, `budget_manager` active slots & memory budget, `job_store` retained-result LRU & TTL, bounded subscriber queues).
   - New M2.5 bounds: shared `httpx.AsyncClient` with `httpx.Limits(max_connections=4, max_keepalive_connections=2)`; per-provider outbound concurrency `asyncio.Semaphore(1)`; batch size clamped `1..16` lines; per-batch text cap (`<= 16,384` chars); bounded streaming response read cap (`<= 4 MiB` — prevents OOM from a misbehaving port listener); launch log file capped/rotated at `<= 5 MiB`.

4. **Absolute Monotonic Deadlines**:
   - Every operation computes one monotonic deadline (`deadline = time.monotonic() + budget_s`) at entry and passes remaining time (`max(0.0, deadline - time.monotonic())`) to every nested HTTP/poll/chunk/OS call — never resetting a full timeout per chunk or per poll iteration:

| Layer | Operation | Absolute Budget | Enforcement |
|---|---|---:|---|
| External HTTP client | TCP connect | `3.0s` | Bounded by `min(3.0, remaining)` |
| External HTTP client | Single batch `POST` (`<=16` lines) | `30.0s` | Bounded by `min(30.0, page_remaining)` |
| `SugoiTranslator` | Aggregate page translation budget | `90.0s` | Single monotonic `page_deadline` across all chunks; aborts immediately at `<=0` |
| Backend Worker Watchdog | Full page inference (`--inference-timeout`) | `180.0s` | `90s` headroom for CTD + MangaOCR + rendering + `90s` Sugoi cap |
| Firewall Verifier | Read-only OS firewall inspection | `3.0s` | Single monotonic deadline; timeout -> `firewall_verified=False` |
| Backend `/health/details` & `/sugoi/status` | Passive status & generation probe | `1.5s` | Extension `getHealthDetails`: `5.0s` |
| Backend `/sugoi/test` | Live roundtrip test (`["はい"]` / `["こんにちは"]`) | `10.0s` | Extension `testSugoiConnection`: `15.0s` |
| Backend `/sugoi/start` | Detached spawn + readiness poll | `30.0s` | Single monotonic deadline; Extension `startSugoiService`: `35.0s` |

5. **No Duplicate Inference**:
   - Atomic `job_store` idempotency deduplication under `admission_config_lock`; zero automatic retries on external translation `POST` timeout/5xx; zero silent provider fallback; MV3 SW restart reconciles via `GET /jobs/{job_id}` / `GET /jobs/by-key/{key}` / `attachJobStream` without re-POSTing `/translate/*`.

### 2.6 Local CT2 Resource Release on External Mode Switch

When switching from `local` to `sugoi_toolkit` or `yojet`:
- `SugoiTranslator._unload()` (and `unload()`) explicitly calls `self.model.unload_model()` (when present), deletes `self.model`, clears `self.sp_source` / `self.sp_target` / `self.load_params`, runs `gc.collect()`, and calls `torch.cuda.empty_cache()` (when CUDA is initialized).
- `MangaShare` exposes an authenticated internal worker endpoint (`POST /unload_translator`) invoked by `ExecutorInstance.unload_sugoi_local()` inside `POST /sugoi/config` (under `admission_config_lock`, after drain check passes) whenever leaving `local` mode, and `SugoiTranslator._load()` defensively calls `_unload()` if a local CT2 instance is still resident when entering external mode.
- Verified empirically in Gate P13 via `nvidia-smi` before and after live `local -> sugoi_toolkit` switch without restarting OCRManga.

---

## 3. Provider Compatibility Matrix

| Capability | `sugoi_toolkit` (**Primary / Default**) | `yojet` (**Optional Alternative**) | `local` (**Temporary Rollback**) |
|---|---|---|---|
| Default Install Root | `C:\Tool\Sugoi-Toolkit` | `C:\Tool\YOJET` | `D:\OCRManga\manga-image-translator\models\translators\sugoi` |
| Default Endpoint | `http://127.0.0.1:14366` | `http://127.0.0.1:14467` | In-process (worker) |
| Server Runtime | Python 3.9.10 + Flask 2.0.2 + Waitress + CT2 4.2.1 | Python + Flask 2.1.2 + Werkzeug 2.1.2 + CT2 2.21.1 | `.venv` Python 3.12 + CT2 4.8.2 |
| Listen Bind Host | **`0.0.0.0`** (wildcard — firewall-gated managed start) | `127.0.0.1` (loopback in `config.json`; firewall-gated if changed) | N/A (in-process) |
| GPU Execution | CUDA (`device="cuda"` in `User-Settings.json`) | CUDA (`useGpu=true` in `config.json`) | CUDA (worker process — adds ~1.0–1.5 GiB VRAM) |
| Translation Endpoint | `POST /` `{"message": "translate sentences", "content": [...]}` | `POST /translate` `{"t": [...]}` | Direct `ctranslate2.Translator.translate_batch()` |
| Verification & Generation Binding | Win32 listener PID + `create_time_ns` + `User-Settings.json` & `ct2Model`/`spm` digests + cached per-generation `POST /` `"はい"` handshake (`GET /status`/`/config` mismatch guard) | Live `GET /status` (`"READY"`) + `GET /config` + listener PID/`create_time_ns` (when inspectable) + model metadata | Local `models/translators/sugoi/` asset digest |
| Response `Content-Type` | `text/html` (JSON text body -> `json.loads`, `<=4 MiB` cap) | `text/html` (JSON text body -> `json.loads`, `<=4 MiB` cap) | Python `list[str]` |
| `<unk>` Handling | `disable_unk=true` (still sanitize `<unk>`/`▁`) | `disable_unk=false` (sanitize `<unk>`/`▁` on client) | `disable_unk=True, replace_unknowns=True` |
| Contention Control | Outbound `Semaphore(1)`, `<=16` lines/request, no `@` mutation | Outbound `Semaphore(1)`, `<=16` lines/request, no `@` mutation | Worker single-lease |
| Concurrent MTL Compatibility | Empirically verified in Gate P6 (zero Node `14467`/`14367` side effects; measurable p50/p95 latency, 0 errors, 100% response integrity) | Empirically verified in Gate P6 (optional live/mocked mixed-load test) | Duplicate 1.0–1.5 GiB GPU VRAM allocation |
| Optional Start Sugoi | Firewall-gated detached `Python39\python.exe -s -E flaskServer.py` | Detached `Python\python.exe pys\yojetServer.py -c default` | N/A (`can_start=false`) |
| Stop Sugoi Supported? | **No** (shared service — strictly forbidden) | **No** (shared service — strictly forbidden) | Worker-managed only |
| Cache Namespace Prefix | `sugoi:sugoi_toolkit:...` | `sugoi:yojet:...` | `sugoi:local:...` |
| Language Contract | `JPN->ENG`, `auto->ENG` only | `JPN->ENG`, `auto->ENG` only | `JPN->ENG`, `auto->ENG` only |

---

## 4. Proposed Source Changes

*(No source edits are performed during this planning task. The manifest below defines the exact implementation scope once execution is authorized.)*

### Component A: Backend Provider Layer & Server API (`D:\OCRManga\manga-image-translator`)

#### [NEW] `manga_translator/utils/sugoi_providers.py`
- Configuration loader enforcing exact precedence: explicit CLI > explicit env (`OCRMANGA_SUGOI_PROVIDER`, `OCRMANGA_SUGOI_URL`, `OCRMANGA_SUGOI_DIR`) > persisted `%LOCALAPPDATA%\OCRManga\sugoi_config.json` > built-in defaults (`sugoi_toolkit`, `C:\Tool\Sugoi-Toolkit`, `http://127.0.0.1:14366`), reporting `field_sources` and `locked_fields`.
- Launch-state persistence (`%LOCALAPPDATA%\OCRManga\sugoi_launch_state.json`, atomic temp + `os.replace`) and bounded log rotation (`<= 5 MiB`).
- Strict validators:
  - `validate_loopback_endpoint(raw: str) -> str`
  - `validate_trusted_location(provider: str, raw: str) -> LocationValidation` (canonical `realpath` allowlist against `{C:\Tool\Sugoi-Toolkit, C:\Tool\YOJET}` + `OCRMANGA_TRUSTED_SUGOI_ROOTS`, junction/symlink escape prevention, read-only external config parsing & port-mismatch detection).
  - `verify_wildcard_port_firewall(port: int, exe_path: str, deadline: float) -> FirewallVerificationResult` (fail-closed Windows Firewall profile + Inbound Allow/Block inspection, `shell=False`, `<= 3.0s` deadline).
- Service-generation inspection:
  - Win32 `GetExtendedTcpTable` + `OpenProcess`/`GetProcessTimes` listener lookup (`ctypes`, `shell=False`) returning `(listener_pid, listener_create_time_ns, exe_path)` + verified model/config asset digests (cached by `(realpath, size, mtime_ns)`).
- Concrete adapters (`SugoiToolkitProvider`, `YojetProvider`, `LocalRollbackProvider`) with shared `httpx.AsyncClient(follow_redirects=False, trust_env=False, limits=...)`, per-provider `asyncio.Semaphore(1)`, `<= 4 MiB` response read cap, `<= 16`-line / `<= 16,384`-char chunking, and strict absolute monotonic deadlines.
- `SugoiProviderManager` holding `asyncio.Lock` for spawn coalescing, generation-keyed handshake cache, 5-scenario duplicate-launch prevention, firewall gate enforcement, and `ACTIVE_SUGOI_BINDING: ContextVar[Optional[dict]]`.

#### [MODIFY] `manga_translator/translators/sugoi.py`
- Keep `JparacrawlTranslator` and `JparacrawlBigTranslator` untouched.
- Update `SugoiTranslator`:
  - Preserves `supports_languages()` (`JPN->ENG`, `auto->ENG`) and `_resolve_direction()`.
  - Reads `ACTIVE_SUGOI_BINDING.get()` (falls back to `load_sugoi_config()` for direct CLI/unit usage).
  - External mode (`sugoi_toolkit` / `yojet`): `_check_downloaded()` returns `True` without touching `models/translators/sugoi/`; `_load()` defensively unloads any resident local CT2 model and records external params without loading CT2/SentencePiece; `_infer()` validates live `service_generation` before and after dispatching bounded chunks under the absolute `page_deadline_monotonic`, strips `<unk>`/`▁`, never mutates input with `@`, and raises `SugoiProviderError` / `SugoiGenerationMismatchError` with zero silent retry or fallback.
  - Local mode (`local`): preserves exact M1 CT2 4.8.2 + SentencePiece behavior and enhances `_unload()` / `unload()` to call `unload_model()`, delete `self.model` / SentencePiece handles, run `gc.collect()`, and call `torch.cuda.empty_cache()`.

#### [MODIFY] `manga_translator/mode/share.py`
- In `execute_method` and `simple_execute_method`: pop optional validated primitive `sugoi_binding` dict from `attr`, bind to `ACTIVE_SUGOI_BINDING` for job duration, and reset in `finally` (`SAFE_PICKLE_MODULES` and `Config` untouched).
- Add authenticated internal endpoint `POST /unload_translator` to unload any resident local `SugoiTranslator` CT2 model cleanly and return confirmation + post-unload state.

#### [MODIFY] `server/jobs.py`
- Store immutable `model_fingerprint: str` and `sugoi_binding: Optional[dict]` on `JobRecord`, expose `model_fingerprint` in `to_status_dict()`, add `has_active_jobs() -> bool` (`queued` or `running`), and add `lookup_reusable_by_key(idempotency_key)` helper so `request_extraction.py` can check/reattach existing jobs without requiring the current provider to be online or unchanged.

#### [MODIFY] `server/request_extraction.py`, `server/instance.py`, `server/myqueue.py`, `server/sent_data_internal.py`
- Bump `PIPELINE_SCHEMA_VERSION = "ocrmanga-m2.5-sugoi-provider-v1"`.
- Update `compute_model_asset_fingerprint()` to skip `.git/` subtrees, follow valid `manga-ocr-base` snapshot junction safely, exclude `translators/sugoi/` for external providers, and incorporate the generation-verified `sugoi_cache_identity`.
- Implement shared `admission_config_lock` + monotonic `config_epoch` and the 4-step atomic admission flow in `get_ctx()`, `while_streaming()`, and `get_batch_ctx()`:
  - Existing reusable jobs by `idempotency_key` reattach/return retained results even when the current provider is offline or switched.
  - New Sugoi jobs fail fast (`503`) before `decode_and_reserve_image()` if unverified/offline, validate `X-Model-Fingerprint` (`409 model_fingerprint_mismatch` on drift), release reservations on every error/race path, emit authoritative `X-Model-Fingerprint` response headers, and enqueue immutable `sugoi_binding` through `QueueElement` -> `ExecutorInstance.sent()` / `sent_stream()`.
- Add `ExecutorInstance.unload_sugoi_local()` to call worker `POST /unload_translator`.

#### [MODIFY] `server/main.py` & `server/args.py` (NO override added to `D:\OCRManga\start_translator.bat`)
- Extend `GET /health/details` (backward-compatible) with structured `"sugoi"` block (`provider`, `endpoint`, `location`, `location_valid`, `location_error`, `field_sources`, `locked_fields`, `binds_wildcard`, `firewall_verified`, `firewall_reason`, `firewall_blocking_rules`, `wildcard_start_approved`, `reachable`, `ready`, `verified`, `starting`, `service_generation_id`, `status_code`, `model_info`, `config_port_mismatch`, `can_start`, `ownership="shared_external"`, `cache_identity_verified`, `error`) and live generation-checked `model_fingerprint` (`null` when Sugoi is unverified).
- Keep `GET /jobs/{job_id}`, `GET /jobs/by-key/{key}`, `GET /jobs/{job_id}/result`, `GET /jobs/{job_id}/stream`, and `POST /jobs/{job_id}/cancel` independent of current provider status, and include `X-Model-Fingerprint` on `/jobs/{job_id}/result` + `model_fingerprint` in job status JSON.
- Add authenticated routes (protected by M1 `security_and_cors_middleware`, never in `UNAUTH_PATHS`):
  - `GET /sugoi/status`
  - `POST /sugoi/config` (acquires `admission_config_lock`; enforces CLI/env lock check -> `409`; enforces zero active/queued jobs -> `409`; validates trusted root & loopback endpoint; invokes `unload_sugoi_local()` when switching off `local`; persists config; bumps `config_epoch`; clears verification cache)
  - `POST /sugoi/test` (10s absolute deadline; live roundtrip test + generation verification + latency ms + detected model info)
  - `POST /sugoi/start` (30s absolute deadline; firewall gate -> `412 firewall_unverified` unless firewall verified or explicit owner approval; 5-scenario duplicate-launch prevention; `409 occupied_incompatible` on port conflict; never terminates processes or modifies external configs)
- Add optional CLI flags in `server/args.py`: `--sugoi-provider`, `--sugoi-endpoint`, `--sugoi-location`.
- Leave `D:\OCRManga\start_translator.bat` free of any `OCRMANGA_SUGOI_*` or `--sugoi-*` default overrides (preserving saved settings precedence).

---

### Component B: Chrome Extension Controls (`D:\OCRManga\ocrmanga-extension`)

*(Zero changes to `public/manifest.json` permissions or `CANONICAL_OFFLINE_SUGOI_CONFIG`.)*

#### [MODIFY] `src/shared/types.ts` & `src/shared/defaults.ts`
- Add `SugoiProviderId = "sugoi_toolkit" | "yojet" | "local"`, `SugoiServiceStatus` (including `field_sources`, `locked_fields`, `binds_wildcard`, `firewall_verified`, `firewall_reason`, `firewall_blocking_rules`, `wildcard_start_approved`, `service_generation_id`), `SugoiTestResponse`, `SugoiStartResponse`, and provider presets (`sugoi_toolkit` -> `C:\Tool\Sugoi-Toolkit` & `http://127.0.0.1:14366`; `yojet` -> `C:\Tool\YOJET` & `http://127.0.0.1:14467`).
- Add `normalizeAndValidateSugoiEndpoint(rawUrl: string): string` and extend `TrustedRuntimeRequest` with `save_sugoi_config`, `reset_sugoi_config`, `test_sugoi_connection`, `start_sugoi_service`.

#### [MODIFY] `src/background/api-client.ts`, `src/background/service-worker.ts`, `src/background/job-coordinator.ts`
- `api-client.ts`: add `getSugoiStatus`, `saveSugoiConfig`, `testSugoiConnection` (15s), `startSugoiService` (35s); send `X-Model-Fingerprint` on `POST /translate/*` and capture returned `X-Model-Fingerprint` / `status.model_fingerprint`.
- `service-worker.ts`: handle the 4 new trusted UI messages (rejecting non-extension senders).
- `job-coordinator.ts`:
  - **Existing-job reconciliation preserved**: `reconcilePendingJobs()`, `reconcileSingleEntry()`, `consumeAuthoritativeJobStatus()`, and `reconcile_page` never gate on `details.sugoi?.verified === true`; they reconcile using persisted `entry.jobId` / `entry.idempotencyKey` / `entry.modelFingerprint`.
  - **New translation requests**: require `details.sugoi?.verified === true` and non-empty `model_fingerprint` when `translator === "sugoi"` before IndexedDB lookup or submission; handle `409 model_fingerprint_mismatch` with at most 1 `/health/details` refresh; write completed PNG to IndexedDB **only** when response/status `model_fingerprint` matches `entry.modelFingerprint`.

#### [MODIFY] `src/options/options.html`, `src/options/options.ts`, `src/popup/popup.html`, `src/popup/popup.ts`
- **Options page**: **External Sugoi Service** section with provider selector (`Sugoi-Toolkit` default, `YOJET` optional, `Local CT2` rollback), installation directory & endpoint inputs (showing read-only lock badge when overridden by CLI/env), connection/readiness/generation status, detected model info, trusted-root validation status, **firewall protection / `0.0.0.0` exposure status** with unchecked-by-default explicit owner approval toggle (only when needed), shared-service notice (**no Stop Sugoi**), and **Save / Test Connection / Start Sugoi / Reset Defaults** buttons.
- **Popup menu**: compact **Sugoi Service** section showing provider, endpoint, readiness & firewall warning badge, detected model, and **Test Connection** + idempotent **Start Sugoi** (**no Stop Sugoi**).

---

## 5. Final Cleanup Decisions & Evidence-Based Manifest (`D:\OCRManga` Only)

> [!IMPORTANT]
> **Final Cleanup Scope Decisions:**
> 1. **Stage A is APPROVED** strictly **after** Dual-Repo Backup Restorability Gates (B1–B2) and all Pre-Cleanup Integration Gates (P1–P16) pass.
> 2. **Stage B is DEFERRED** until separate explicit approval after an owner soak period. Stage B **MUST NOT** execute during initial M2.5 delivery.
> 3. **Valid NTFS junctions are PRESERVED**: `models--kha-white--manga-ocr-base\snapshots\76ff0298...` remains untouched as a valid NTFS junction (0 B local), and `models\translators\sugoi\big-ja-en` remains untouched while Stage B is deferred.
> 4. **All external installations are PROTECTED**: `C:\Tool\Sugoi-Toolkit\`, `C:\Tool\YOJET\`, Translator++, and MTL game dependencies are 100% excluded from cleanup or modification.
> 5. **Canonical audit reports & regression harnesses are PRESERVED**: `OCR-05P-M1_VERIFICATION_REPORT.md`, `audit\{OCRManga-M2-Audit.md, changes.diff, config.json, contract.py, parity.py}`, `manga-image-translator\test\*`, and `ocrmanga-extension\tests\*`.

### Stage A — Approved Safe Repository & Generated Artifact Hygiene (`D:\OCRManga`, Post-P1..P16 Only)

| # | Exact Path | Allocated Size | Junction Status | Git Status | Dependency Evidence | Risk | Removal Prerequisites |
|---|---|---:|---|---|---|---|---|
| A1 | `D:\OCRManga\manga-image-translator-chrome-extension\` | **0.50 MiB** (46 files) | Regular dir | Ignored (`.gitignore`) | Retired upstream Chrome extension replaced by `ocrmanga-extension/`; zero code/script references. | Low | Gates B1–B2 & P1–P16 PASS; remove obsolete `/manga-image-translator-chrome-extension/` line from `D:\OCRManga\.gitignore`. |
| A2 | `D:\OCRManga\OCRManga.zip`, `OCRManga-M2-R1.zip`, `ocrmanga-extension.zip` | **4.47 MiB** (3 files) | Regular files | Ignored (`*.zip`) | Ad-hoc snapshot archives superseded by root commit `f457932` + verified baseline backup. | Low | Gates B1–B2 & P1–P16 PASS. |
| A3 | `D:\OCRManga\filesList.txt` | **6.21 MiB** (1 file) | Regular file | Untracked | One-off disk listing generated for planning; zero runtime references. | Low | Gates B1–B2 & P1–P16 PASS. |
| A4 | `D:\OCRManga\m1-v2-server.stdout.log`, `m1-v2-server.stderr.log`, `m1-v2-server2.stdout.log`, `m1-v2-server2.stderr.log` | **0.01 MiB** (4 files) | Regular files | Ignored (`*.log`) | Temporary M1-V2 run logs; final evidence archived in `OCR-05P-M1_VERIFICATION_REPORT.md` & `ImaterialC/A`. | Low | Backend stopped; zero open file handles. |
| A5 | `D:\OCRManga\audit\build.log`, `contract.log`, `green.log`, `red.log`, `types.log` | **0.01 MiB** (5 files) | Regular files | Ignored (`*.log`) | Untracked M2 audit run logs; canonical `audit\OCRManga-M2-Audit.md` + harness (`changes.diff`, `config.json`, `contract.py`, `parity.py`) preserved. | Low | Gates B1–B2 & P1–P16 PASS. |
| A6 | `D:\OCRManga\OCRManga-M2-Audit.md` | **0.01 MiB** (9,934 B) | Regular file | Tracked | Byte-identical duplicate (SHA-256 `f372ff16...`) of canonical tracked `D:\OCRManga\audit\OCRManga-M2-Audit.md`. | Low | Keep canonical `audit\OCRManga-M2-Audit.md`; remove root duplicate cleanly in git. |
| A7 | `D:\OCRManga\manga-image-translator\result\*` | **0.08 MiB** (14 items) | Regular files/dir | Ignored (`result/`) | Generated debug artifacts from prior runs. Preserve empty `result\` directory. | Low | Backend stopped before clearing contents. |

**Stage A allocated disk space reclaimed:** **~11.28 MiB**.

### Stage B — DEFERRED Until Separate Approval After Owner Soak Period (`D:\OCRManga`)

> [!WARNING]
> **DO NOT EXECUTE IN INITIAL M2.5 RUN.** Stage B stays intact throughout M2.5 delivery and the subsequent owner soak period so instant `local` rollback remains available. Execution requires a separate explicit approval after soak completion.

| # | Exact Path | Allocated Size | Junction Status | Git Status | Future Removal Prerequisites (Post-Soak Approval) |
|---|---|---:|---|---|---|
| B1 | `D:\OCRManga\manga-image-translator\models\translators\sugoi\spm.en.nopretok.model` | **0.72 MiB** | Regular file | Ignored (`models/`) | Separate post-soak approval + verified backup copy + Gates S1–S3. |
| B2 | `D:\OCRManga\manga-image-translator\models\translators\sugoi\spm.ja.nopretok.model` | **0.75 MiB** | Regular file | Ignored (`models/`) | Same as B1. |
| B3 | `D:\OCRManga\manga-image-translator\models\translators\sugoi\big-ja-en` | **0 B local** (1,052.5 MiB target in `Sugoi-Toolkit`) | **NTFS Junction** -> `C:\Tool\Sugoi-Toolkit\...\ct2Model` | Ignored (`models/`) | Same as B1; unlink reparse point **only** via `rmdir` (never recursive delete) and verify `C:\Tool\Sugoi-Toolkit\...\ct2Model\model.bin` untouched immediately after. |

### Explicitly Preserved Assets (DO NOT DELETE OR MODIFY)

- `manga-image-translator\models\detection\comictextdetector.pt` + `.pt.onnx` (166.53 MiB)
- `manga-image-translator\models\ocr\ocr_ar_48px.ckpt` + `alphabet-all-v7.txt` (195.01 MiB)
- `manga-image-translator\models\huggingface\hub\models--kha-white--manga-ocr-base\snapshots\76ff0298...` (**Valid NTFS Junction** -> `C:\Tool\Sugoi-Toolkit\...\OCR Model`, 0 B local)
- `manga-image-translator\fonts\*` (85.80 MiB) & `manga-image-translator\.venv\` (5,720.4 MiB)
- `D:\OCRManga\OCR-05P-M1_VERIFICATION_REPORT.md` & `D:\OCRManga\audit\{OCRManga-M2-Audit.md, changes.diff, config.json, contract.py, parity.py}`
- `manga-image-translator\test\*` & `ocrmanga-extension\tests\*`
- `C:\Tool\Sugoi-Toolkit\*`, `C:\Tool\YOJET\*`, Translator++, and external MTL game installations

---

## 6. Dual-Repository Non-Destructive Backup & Restorability Verification

Because `D:\OCRManga` (`main` @ `f457932`, untracked `filesList.txt`) ignores `/manga-image-translator/` and `D:\OCRManga\manga-image-translator` is a separate nested repo (`ocrmanga/sugoi-ja-en-only` @ `d7ede06`, 11 modified tracked files + 4 untracked M1 files), backup and restore verification MUST cover **both repositories completely — including HEAD/refs, staged changes, unstaged changes, and untracked files** — without any destructive Git command (`no git reset --hard`, `no git clean -fd`, `no git checkout -- .`).

### 6.1 Pre-Implementation Backup Snapshot (`%LOCALAPPDATA%\OCRManga\backups\m2.5-baseline-<YYYYMMDD-HHMMSS>\`)

For **both** `root` (`D:\OCRManga`) and `backend` (`D:\OCRManga\manga-image-translator`):

1. Record `git rev-parse HEAD`, current branch (`git symbolic-ref --short HEAD`), and `git status --porcelain=v1 -uall` to `meta.txt`.
2. Create self-contained bundle: `git bundle create repo.bundle --all` (or `HEAD`).
3. Capture **staged** changes: `git diff --cached --binary > staged.patch`.
4. Capture **unstaged** changes: `git diff --binary > unstaged.patch` (for `backend`, verify SHA-256 parity with M1-V2 baseline tracked diff where unchanged).
5. Capture **all untracked non-ignored files**: enumerate via `git ls-files --others --exclude-standard -z` and copy every file preserving relative paths into `untracked/` (covering `filesList.txt` in root; `server/auth.py`, `server/jobs.py`, `test/test_server_lifecycle.py`, `test/test_sugoi.py` in backend; plus any other untracked files present at backup time).
6. Capture Stage A ignored artifacts scheduled for removal (if desired for full undo) + local Sugoi `spm.{en,ja}.nopretok.model` + exact junction targets (`big-ja-en` and `manga-ocr-base`) in `backend/junctions.json`.
7. Generate `manifest.sha256` covering every file in the backup directory, plus `live_state.sha256` covering every tracked, staged, unstaged, and untracked non-ignored file in both live repos.

### 6.2 Mandatory Backup Restorability Drill (Before Any Edit or Cleanup)

Before modifying any source file or removing any Stage A artifact:
1. Create a temporary verification directory `%TEMP%\ocrmanga-backup-verify-<ts>\`.
2. For **each** repository (`root` and `backend`):
   - `git clone <backup>\<repo>\repo.bundle <verify>\<repo>` and checkout the recorded branch/HEAD.
   - Apply staged diff if non-empty: `git apply --index <backup>\<repo>\staged.patch`.
   - Apply unstaged diff if non-empty: `git apply <backup>\<repo>\unstaged.patch`.
   - Copy back every file from `<backup>\<repo>\untracked\*` into `<verify>\<repo>\`.
   - Recompute SHA-256 for every tracked + untracked non-ignored file in `<verify>\<repo>` and diff against `live_state.sha256`, plus verify `git status --porcelain=v1 -uall` matches `meta.txt` identically.
3. Only after **100% exact hash and status parity** is verified for **both** repositories (and `manifest.sha256` passes), remove the temporary `%TEMP%\ocrmanga-backup-verify-<ts>\` directory and mark Gate B2 PASS.

---

## 7. Separated Verification Gates & Measurable Acceptance Criteria

### Phase A — Pre-Implementation Backup & Restorability Gates (Mandatory Before Any Edit)

| Gate | Requirement | Procedure & Measurable Pass Criterion |
|---|---|---|
| **B1** | Dual-repository baseline backup created | Snapshot created in `%LOCALAPPDATA%\OCRManga\backups\m2.5-baseline-<ts>\` capturing `HEAD`, branch, `repo.bundle`, `staged.patch`, `unstaged.patch`, all untracked non-ignored files, `junctions.json`, and `manifest.sha256` for **both** `D:\OCRManga` and `D:\OCRManga\manga-image-translator`. |
| **B2** | Dual-repository backup restorability verified | Dry-run restore of **both** repositories into `%TEMP%\ocrmanga-backup-verify-<ts>\` succeeds with exit code `0`, `0` patch errors, and **100% exact SHA-256 + `git status --porcelain=v1 -uall` parity** (staged, unstaged, and untracked files) against both live repos. |

### Phase B — Pre-Cleanup Integration, Security, Concurrency & VRAM Gates (All Must PASS Before Stage A Cleanup)

| Gate | Verification Gate | Concrete Command / Procedure | Measurable Pass Criterion |
|---|---|---|---|
| **P1** | Accepted M1 backend regression tests | `.venv\Scripts\python.exe -m unittest discover -s test -p "test_sugoi.py" -v` & `test_server_lifecycle.py` | Exit code `0`; all 11 M1 Sugoi tests + 16 M1 lifecycle tests pass without regression. |
| **P2** | Extension TypeScript typecheck, build & canonical config parity | `npm --prefix D:\OCRManga\ocrmanga-extension run typecheck && npm --prefix D:\OCRManga\ocrmanga-extension run build` + `audit/parity.py` | Exit code `0`; zero TS/Vite errors; `dist/manifest.json` permissions unchanged (`127.0.0.1:8000` & `localhost:8000` only); `CANONICAL_OFFLINE_SUGOI_CONFIG` 1,231-byte parity intact. |
| **P3** | Automated backend & extension M2.5 tests | `unittest` (provider, precedence, firewall gate, generation pinning, atomic lock, bounded resources, absolute deadlines, trusted roots, `trust_env=False`, no-token-forwarding) + `npm --prefix D:\OCRManga\ocrmanga-extension test` | Exit code `0`; all 35 M2-R1 tests + all new M2.5 backend & extension tests pass. |
| **P4** | Configuration precedence & no batch override | Test: (a) clean defaults -> `sugoi_toolkit` (`14366`); (b) persist `yojet` in `sugoi_config.json`, restart via `start_translator.bat` -> stays `yojet`; (c) set `OCRMANGA_SUGOI_PROVIDER=sugoi_toolkit` -> overrides persisted `yojet` & `POST /sugoi/config` returns `409 config_overridden_by_cli_or_env`; (d) pass `--sugoi-provider local` -> overrides env var. | Exact precedence `CLI > env > persisted > default` verified; `start_translator.bat` never overrides saved preferences. |
| **P5** | Wildcard `0.0.0.0` firewall gate & safe fallback | Test `POST /sugoi/start` for `sugoi_toolkit`: (a) with detected `Private` `Python` Allow rule (or simulated unverified firewall) -> returns `412 firewall_unverified` and spawns `0` processes; (b) with manually started `flaskServer.py` -> OCRManga attaches cleanly with non-blocking LAN warning; (c) with explicit owner approval OR verified firewall protection -> managed startup succeeds. | Zero unapproved spawns when firewall is unverified; zero modifications to Windows Firewall or external scripts. |
| **P6** | Measurable concurrent MTL compatibility tests | Run continuous MTL-game probe (`1` known-ground-truth JA line every `250–500ms` for `>=30s`) against `127.0.0.1:14366` simultaneously with multi-page/multi-bubble OCRManga translations (and repeat for optional YOJET on `14467`). Record solo vs concurrent metrics. | **0** HTTP 4xx/5xx/timeouts on both game probe and OCRManga; **100%** response integrity (exact line count & expected English mapping, zero cross-request leakage); game-probe p50/p95/max latency recorded with `p95 <= 5,000 ms` and `max <= 15,000 ms`; zero Sugoi Node `14467`/`14367` overlay interference. |
| **P7** | Live Sugoi-Toolkit (`14366`) & optional YOJET (`14467`) compatibility | Live `Test Connection` + translation under `sugoi_toolkit` (`14366`) and optional switch to `yojet` (`14467`) (plus mocked YOJET suite). | HTTP 200, valid non-empty English strings, verified model metadata; YOJET `<unk>` stripped and `POST {"message":"status"}` never sent. |
| **P8** | Existing server PID preservation & non-destructive conflict handling | Record running Sugoi-Toolkit / YOJET PIDs before start, during translation, after **Start Sugoi**, on occupied incompatible port (`409`), and after stopping OCRManga. | Exact same external PIDs remain alive; `0` processes terminated; `0` external configs modified; incompatible occupant yields `409 occupied_incompatible`. |
| **P9** | Duplicate-process prevention (all 5 scenarios) | Automated + live tests: concurrent **Start Sugoi** clicks, slow startup window, `30s` timeout retry, OCRManga backend restart while server booting/running, occupied incompatible port. | Strictly `<=1` server process spawned; occupied incompatible port returns `409` without spawning. |
| **P10** | Service-generation & fingerprint race closure | Test: (a) restart external server (new PID/`create_time`) or alter watched model/config metadata between `/health/details` and `POST /translate/*` -> backend rejects stale `X-Model-Fingerprint` with `409 model_fingerprint_mismatch` (extension refreshes once cleanly); (b) restart external server mid-job -> worker detects generation mismatch and fails cleanly without caching; (c) stop provider -> `verified=false`, `0` IndexedDB cache hits for new jobs. | **0** cross-generation or cross-provider cache contaminations; **0** cache hits when unverified; verification invalidates immediately on PID/create_time or asset change. |
| **P11** | Existing-job reconciliation when provider offline or changed + atomic admission/config | Test: (a) complete/run a job under `sugoi_toolkit`, then stop `sugoi_toolkit` (or switch provider after completion) -> verify `GET /jobs/{job_id}`, `/jobs/by-key/{key}`, `/jobs/{job_id}/result`, `POST /translate/*` idempotent reattach, and extension SW-restart reconciliation still deliver the completed/in-flight job with **0 duplicate inference**; (b) attempt `POST /sugoi/config` concurrently with job admission/active job -> atomic `409 Conflict` with zero leaked budget slots (`active_slots == 0` after drain). | Existing jobs reconcile cleanly offline or post-switch; exact same `job_id`, inference count = `1`; zero admission/config races; zero leaked slots/bytes. |
| **P12** | Offline-provider fast-fail, absolute deadlines & recovery | Stop external provider -> verify new `POST /translate/*` fails fast (`503`) before decode/budget reserve (`active_slots == 0`, `queued_bytes == 0`, no silent fallback); test slow-mock chunk deadline enforcement (multi-chunk total wall time `<= 90s` absolute cap); start provider -> verify clean recovery. | Fast-fail `503` with `0` leaked slots; multi-chunk deadline strictly bounded `<= page_timeout_s`; clean recovery after provider starts. |
| **P13** | Local CT2 resource release & GPU VRAM verification (`nvidia-smi`) | (a) Compare cold-start worker VRAM under `local` vs `sugoi_toolkit`; (b) **Live switch test**: start in `local`, translate 1 page, record worker PID VRAM in `nvidia-smi`, switch via `POST /sugoi/config` to `sugoi_toolkit` (no backend restart), confirm `SugoiTranslator.model is None`, translate 1 page, record worker PID VRAM. | Cold-start worker VRAM is ~1.0–1.5 GiB lower in external mode; live `local -> sugoi_toolkit` switch unloads CT2 model (`model is None`) and demonstrably frees local CT2 VRAM (exact MiB delta recorded). |
| **P14** | Real Japanese end-to-end manga translation | End-to-end translation of a real Japanese manga page via `start_translator.bat` + packaged Chrome extension (`CTD` + `MangaOCR` + external `Sugoi-Toolkit`). | Readable English text rendered into balloons; valid PNG returned and cached under verified `model_fingerprint`. |
| **P15** | Zero external installation changes | Compare SHA-256 & mtime snapshots of `C:\Tool\Sugoi-Toolkit\Code\User-Settings.json`, `C:\Tool\Sugoi-Toolkit\...\ct2Model\model.bin`, `C:\Tool\Sugoi-Toolkit\...\flaskServer.py`, `C:\Tool\YOJET\config.json`, `C:\Tool\YOJET\db\cache.db` before and after Phase B. | 100% identical hashes and mtimes; `0` external files created, modified, renamed, or deleted. |
| **P16** | Zero unexpected remote network traffic | Run with `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `trust_env=False`, inspecting backend/extension logs & network monitor during full translation. | `0` outbound non-loopback requests; `0` `X-OCRManga-Token` headers sent to `14366`/`14467`. |

### Phase C — Post-Cleanup Verification Gates (Stage A Only; Mandatory After Stage A Cleanup)

| Gate | Verification Gate | Procedure & Measurable Pass Criterion |
|---|---|---|
| **C1** | Preserved assets, junctions & Stage B intact | Verify `manga-ocr-base` NTFS junction intact (`ReparsePoint` -> `Sugoi-Toolkit\...\OCR Model`), Stage B files (`models\translators\sugoi\{spm.*.model, big-ja-en}`) untouched, canonical `OCR-05P-M1_VERIFICATION_REPORT.md` + `audit\{OCRManga-M2-Audit.md, changes.diff, config.json, contract.py, parity.py}` + test suites intact, and `result\` directory preserved empty. |
| **C2** | Post-cleanup offline startup & real Japanese translation | Restart `start_translator.bat` (`HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`), verify `/health/details` healthy and run end-to-end real Japanese manga page translation through packaged extension. Exit code `0`, valid rendered PNG, zero missing-file errors. |
| **C3** | Post-cleanup regression suite & parity | Re-run M1 backend tests (`test_sugoi.py`, `test_server_lifecycle.py`), M2.5 backend tests, `audit/parity.py`, and `npm --prefix D:\OCRManga\ocrmanga-extension test`. All exit code `0`. |
| **C4** | Post-cleanup external integrity re-check | Re-verify external installation SHA-256/mtime snapshots (`C:\Tool\Sugoi-Toolkit\*`, `C:\Tool\YOJET\*`) unchanged (`100%` match). |

### Phase D — Deferred Stage B Verification Gates (Future — Requires Separate Post-Soak Approval)

- **S1**: Separate Lead/owner sign-off recorded after owner soak period confirming local CT2 rollback window is closed.
- **S2**: Unlink `big-ja-en` junction strictly via `rmdir` (never recursive delete) and remove `spm.{en,ja}.nopretok.model` only; immediately verify `C:\Tool\Sugoi-Toolkit\...\ct2Model\model.bin` and `spmModels\spm.*.model` SHA-256 hashes are 100% unchanged.
- **S3**: Re-run offline startup + real Japanese translation + `test_sugoi.py` / M2.5 tests confirming external mode remains 100% functional with `models\translators\sugoi\` absent.

---

## 8. Genuine Remaining Blockers & Owner Decisions

### Genuine Technical/Operational Items (Explicitly Tracked)

1. **Host Windows Firewall Private-Network Allow Rule for Sugoi-Toolkit (`0.0.0.0:14366`)**:
   - **Verified Fact**: Read-only host inspection confirmed an enabled Windows Firewall Inbound Allow rule (`Rule Name: Python`, `Profiles: Private`, `Protocol: TCP`, `LocalPort: Any`, `RemoteIP: Any`, `Action: Allow`) for `C:\Tool\Sugoi-Toolkit\Code\Power-Source\Python39\python.exe`.
   - **Impact**: Because `flaskServer.py` binds `0.0.0.0:14366` and OCRManga will not edit external files or Windows Firewall rules, managed startup (`POST /sugoi/start`) will **fail-closed (`412 firewall_unverified`) by default** on this host unless the owner chooses one of the 3 sanctioned paths: (a) harden Windows Firewall for TCP `14366` / `Python` rule, (b) start Sugoi-Toolkit manually outside OCRManga, or (c) enable explicit owner approval (`allow_unverified_wildcard_start`).
2. **Stage B Execution Remains Blocked Pending Post-Soak Approval**:
   - Removal of `models\translators\sugoi\{spm.en.nopretok.model, spm.ja.nopretok.model, big-ja-en}` (~1.47 MiB local) is intentionally deferred until after an owner soak period and separate explicit approval.
3. **Implementation Authorization**:
   - Per current task boundary, this task stops after plan publication to `ImaterialC/A`. Execution of backup, implementation, testing, and Stage A cleanup awaits explicit Go authorization.
