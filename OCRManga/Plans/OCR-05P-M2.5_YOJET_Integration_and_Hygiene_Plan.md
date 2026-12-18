# OCR-05P-M2.5 Maintenance Plan: External Sugoi/YOJET Integration & Repository Hygiene

## Goal Description

Design and execute a focused pre-M3 maintenance milestone (**M2.5**) that achieves two objectives in strict sequence:

1. **External Sugoi/YOJET Service Integration**: Refactor OCRManga's `sugoi` translator to reuse the owner's existing local YOJET server (`http://127.0.0.1:14467`, `sugoi-ct2-4.0`, CUDA, JA->EN) without disrupting simultaneous MTL game or Translator++ sessions. Expose configurable Sugoi installation location, endpoint URL, live connection status, connection testing, and an optional, strictly idempotent **Start Sugoi** control in both the Chrome extension **Settings** (`options`) and **Menu** (`popup`), proxied through OCRManga's authenticated local backend (`http://127.0.0.1:8000`).
2. **Evidence-Based Cleanup & Deduplication (Post-Migration Only)**: Materialize the active MangaOCR snapshot that is currently NTFS-junctioned into `C:\Tool\Sugoi-Toolkit`, then execute an ordered, rollback-safe cleanup manifest reclaiming **~9.15 GiB** of obsolete software, duplicate models, retired extension files, and temporary generated artifacts while preserving every active OCR, detection, rendering, and M1/M2 verification invariant.

### Verified Environment & Baseline Evidence

| Component | Verified State |
|---|---|
| Root checkout (`D:\OCRManga`) | Branch `main` at `f457932d4a7f9b6662627875fec4332dd777b38b` (accepted M2-R1 extension reference) |
| Backend checkout (`D:\OCRManga\manga-image-translator`) | Separate nested `.git` on `ocrmanga/sugoi-ja-en-only` (HEAD `d7ede06`, 11 modified + 4 untracked M1 files; ignored by root `.gitignore`) |
| Backend Python `.venv` | `httpx 0.28.1` already installed (no new pip installs required); `ctranslate2 4.8.2`, `fastapi 0.143.0`, `pydantic 2.14.0`, `manga-ocr 0.1.16` |
| Existing YOJET (`C:\Tool\YOJET`) | Live at `http://127.0.0.1:14467` via `yojet-servman.exe` -> `Python\python.exe pys\yojetServer.py -c default` (Flask 2.1.2, Werkzeug 2.1.2, CTranslate2 2.21.1) |
| YOJET `config.json` | `{"host":"127.0.0.1","port":14467,"useGpu":true,"model":"sugoi-ct2-4.0","isCacheEnabled":false,"startServerOnAppOpen":true}` |
| Hidden NTFS Junction #1 (**CRITICAL**) | `models\huggingface\hub\models--kha-white--manga-ocr-base\snapshots\76ff029880873495a36b6742577ba9ffb3fe64a5` -> `C:\Tool\Sugoi-Toolkit\Code\backendServer\Modules\OCR-Server\OCR Model` (423.67 MiB runtime files + 423.63 MiB duplicate `.git/lfs` blob) |
| Hidden NTFS Junction #2 | `models\translators\sugoi\big-ja-en` -> `C:\Tool\Sugoi-Toolkit\Code\backendServer\Program-Backend\Sugoi-Japanese-Translator\offlineTranslation\models\ct2Model` (1,052.5 MiB) |
| Sugoi model parity | `spm.ja.nopretok.model` (`1bff3529...`) and `spm.en.nopretok.model` (`183aad11...`) are byte-for-byte identical between OCRManga and YOJET; `model.bin` differs only by CT2 4.x vs CT2 2.21.1 binary header (58 bytes) and JSON vs TXT vocab format |

---

## User Review Required

> [!IMPORTANT]
> **Shared-Service Safety Policy (No "Stop Sugoi" Control):**
> Because YOJET at `http://127.0.0.1:14467` is shared with your MTL games and Translator++, OCRManga will **never** expose a "Stop Sugoi" button, **never** call YOJET's `/shutdown` or `{"message": "close server"}` endpoints, **never** modify `C:\Tool\YOJET\config.json` or `db\cache.db`, and **never** terminate YOJET when OCRManga shuts down or restarts. Even if you launch YOJET via OCRManga's optional **Start Sugoi** button, it spawns detached so any game/Translator++ session started afterwards continues uninterrupted.

> [!WARNING]
> **Critical Pre-Cleanup Dependency (`MangaOCR` Junction):**
> `D:\OCRManga\manga-image-translator\models\huggingface\hub\models--kha-white--manga-ocr-base\snapshots\76ff029880873495a36b6742577ba9ffb3fe64a5` is currently an NTFS Junction into `C:\Tool\Sugoi-Toolkit`. Deleting `C:\Tool\Sugoi-Toolkit` before materializing the 7 runtime files (423.67 MiB, excluding the duplicate 423.63 MiB `.git/` folder) will break `mocr` offline OCR. Phase 2 enforces materialization + SHA-256 + offline load verification as a hard gate before any `Sugoi-Toolkit` removal.

> [!CAUTION]
> **Preserved Models That Must NOT Be Deleted:**
> Direct source inspection confirmed two non-obvious active dependencies inside `D:\OCRManga\manga-image-translator\models`:
> 1. `models\ocr\ocr_ar_48px.ckpt` (194.83 MiB) and `alphabet-all-v7.txt` (0.18 MiB) are **actively loaded by `ModelMangaOCR`** (`manga_translator/ocr/model_manga_ocr.py:111-116`) for text foreground/background color and confidence scoring alongside `MangaOcr()`.
> 2. `models\detection\comictextdetector.pt.onnx` (90.28 MiB) is checked alongside `comictextdetector.pt` (76.25 MiB) by `ComicTextDetector._MODEL_MAPPING` (`ModelWrapper._check_downloaded()`) during `prepare_detection('ctd')`. Deleting `.onnx` would trigger an offline download failure.

## Open Questions

> [!IMPORTANT]
> Please confirm these four decisions before execution begins:
> 1. **Start Sugoi Launch Mode (Recommended: Direct Headless Detached Runtime):** Should clicking **Start Sugoi** spawn `<sugoi_location>\Python\python.exe pys\yojetServer.py -c default` directly as a detached process (matching your prompt's runtime pointer, zero console pop-up, logs to `%LOCALAPPDATA%\OCRManga\logs\yojet-launch.log`), or launch `<sugoi_location>\yojet-servman.exe` (systray UI)?
> 2. **Other `C:\Tool\Sugoi-Toolkit` Sub-Tools:** Do you still rely on any standalone utility inside `C:\Tool\Sugoi-Toolkit` (such as `Textractor`, `Japanese-Dictionary`, `Visual-Novel-OCR`, or `Sugoi-Audio-Video-Translator`)? Regardless, Stage C uses a reversible quarantine rename (`C:\Tool\_QUARANTINE_Sugoi-Toolkit`) before permanent deletion.
> 3. **M1 Backend Git Baseline Snapshot:** `D:\OCRManga\manga-image-translator` currently has 11 modified and 4 untracked M1 files uncommitted on `ocrmanga/sugoi-ja-en-only`. Should we create a local baseline commit on `ocrmanga/sugoi-ja-en-only` (without pushing) before applying M2.5 changes so rollback is a clean `git reset`?
> 4. **Audit Directory Disposition:** `D:\OCRManga\OCRManga-M2-Audit.md` is a byte-identical duplicate of `D:\OCRManga\audit\OCRManga-M2-Audit.md`. Should we delete only the root duplicate and untracked `audit/*.log` files (keeping tracked `audit/` harness files), or also archive `audit/` to `ImaterialC/A`?

---

## Architecture & Technical Design

### 1. Verified YOJET Wire Contract & Landmines

Inspected directly from `C:\Tool\YOJET\pys\yojetServer.py`, `C:\Tool\YOJET\pys\yojetServerCT2.py`, `C:\Tool\YOJET\config.json`, and live probe against `http://127.0.0.1:14467`:

- **Entry-Point Dispatch**: Running `Python\python.exe pys\yojetServer.py -c default` with `cwd=C:\Tool\YOJET` switches cwd to `pys/`, loads `../config.json`, inspects `parseModelId(config['model'])["engine"] == "ct2"`, and executes `yojetServerCT2.py`.
- **Supported Safe Endpoints**:
  - `GET /status` -> `200 text/plain` body `"READY"`.
  - `GET /config` -> `200 application/json`:
    ```json
    {
      "configPath": "../config.json",
      "info": {
        "host": "127.0.0.1",
        "port": 14467,
        "useGpu": true,
        "model": "sugoi-ct2-4.0",
        "isCacheEnabled": false
      },
      "model": {
        "name": "sugoi",
        "engine": "ct2",
        "version": "4.0",
        "langFrom": "ja",
        "langTo": "en"
      }
    }
    ```
  - `POST /translate` with JSON body `{"t": ["日本語1", "日本語2"]}` -> `200` JSON array `["English 1", "English 2"]`. Confirmed compatible with **both** `yojetServerCT2.py` (`sendSugoi()` lines 537–544) and `yojetServer.py` Fairseq (`processTranslation()` lines 385–395).
- **Verified YOJET Landmines Handled by Design**:
  1. **Broken `POST {"message": "status"}`**: In `yojetServerCT2.py`, global `status = "ready"` (line 288) is shadowed by `def status():` (line 462), causing `json.dumps(status)` to crash with `TypeError`. OCRManga uses `GET /status` and `GET /config` exclusively.
  2. **Non-JSON `Content-Type` header on `/translate`**: `yojetServerCT2.py:544` returns raw `json.dumps(finalResult)` (Flask default `text/html`). OCRManga's `httpx` client parses `json.loads(resp.text)` and strictly validates `isinstance(parsed, list) and len(parsed) == len(batch)` with string elements.
  3. **`<unk>` emission**: `yojetServerCT2.py` runs `disable_unk=False` by default. OCRManga sanitizes output lines (`replace("<unk>", "").replace("▁", " ").strip()`).
  4. **Shared SQLite cursor & `inter_threads=1` queue**: `yojetServerCT2.py` runs Flask threaded with a single `ctranslate2.Translator(..., inter_threads=1)` and (if the user ever enables `isCacheEnabled`) a single global SQLite cursor `db`. OCRManga protects simultaneous MTL game / Translator++ use by:
     - Relying on M1's global single-inference worker lease (max 1 manga page in flight).
     - Sending **clean Japanese text** (no `@` period substitution that could pollute YOJET's SQLite cache if enabled) split into small bounded batches (default `batch_size = 16` lines per `POST /translate`) so real-time MTL game lines interleave with minimal queue wait.
     - Using a short connect timeout (`3.0s`), generous read timeout (`60.0s`) so bulk Translator++ jobs don't cause false timeouts, and **zero aggressive retry storms** (at most fail cleanly with actionable error if YOJET is busy/unreachable).
     - Freeing ~1.1–1.5 GiB of RTX 3080 VRAM in the `manga-image-translator` worker by not loading a second local CT2 Sugoi model.
  5. **Destructive Endpoints Forbidden**: `GET /shutdown` and `POST {"message": "close server"}` are strictly forbidden in OCRManga code.

### 2. Data & Control Flow

```mermaid
flowchart LR
    subgraph ChromeExt["Chrome Extension (MV3)"]
        Popup["Menu (popup.html)<br/>Status / Test / Start"]
        Options["Settings (options.html)<br/>Endpoint / Location / Test / Start"]
        SW["Service Worker<br/>(api-client + job-coordinator)"]
        IDB[("IndexedDB Cache<br/>keyed by model_fingerprint")]
    end

    subgraph OCRBackend["OCRManga Backend (127.0.0.1:8000)"]
        API["FastAPI server/main.py<br/>/health/details, /sugoi/*"]
        Cfg[("%LOCALAPPDATA%\\OCRManga\\<br/>sugoi_config.json")]
        Worker["Worker Process (127.0.0.1:8001)<br/>CTD + MangaOCR + SugoiTranslator"]
    end

    subgraph SharedYOJET["Owner-Owned Shared YOJET (127.0.0.1:14467)"]
        YojetHTTP["yojetServerCT2.py<br/>GET /status, /config<br/>POST /translate"]
        MTL["MTL Games / Translator++"]
    end

    Popup & Options -->|"chrome.runtime.sendMessage"| SW
    SW -->|"X-OCRManga-Token (127.0.0.1:8000 only)"| API
    SW <--> IDB
    API <--> Cfg
    Worker -.->|"mtime-cached read"| Cfg
    API -->|"GET /status, /config<br/>POST /translate (test)<br/>Optional detached spawn"| YojetHTTP
    Worker -->|"POST /translate {t:[...]}<br/>chunked <=16 lines"| YojetHTTP
    MTL <-->|"Unaffected shared use"| YojetHTTP
```

### 3. Shared-Service Ownership, Security & Configuration Boundary

- **Zero New Extension Permissions**: `ocrmanga-extension/public/manifest.json` keeps its existing `host_permissions` (`http://127.0.0.1:8000/*`, `http://localhost:8000/*`) unchanged. All Sugoi status/config/test/start calls go through authenticated backend endpoints protected by M1's `security_and_cors_middleware` (`X-OCRManga-Token` + paired `chrome-extension://` origin + loopback `Host` check).
- **Local Settings Persistence (`%LOCALAPPDATA%\OCRManga\sugoi_config.json`)**:
  - Stored beside `api_token` and `allowed_origins.json` (never committed to git, never inside `C:\Tool\YOJET`).
  - Atomic writes via temp file + `os.replace`.
  - Schema:
    ```json
    {
      "mode": "external",
      "endpoint": "http://127.0.0.1:14467",
      "location": "C:\\Tool\\YOJET",
      "batch_size": 16,
      "timeout_s": 60.0
    }
    ```
  - Environment overrides (highest precedence when set): `OCRMANGA_SUGOI_CONFIG_FILE`, `OCRMANGA_SUGOI_MODE` (`external` | `local`), `OCRMANGA_SUGOI_URL`, `OCRMANGA_SUGOI_DIR`, `OCRMANGA_SUGOI_BATCH_SIZE`, `OCRMANGA_SUGOI_TIMEOUT_S`.
  - **Live Hot-Reload in Worker Process**: `SugoiTranslator` checks `sugoi_config.json`'s `mtime_ns` before each translation call, so saving a new endpoint in Extension Settings takes effect immediately without restarting `start_translator.bat`.
- **Strict Validation (Anti-SSRF & Anti-Arbitrary-Exec)**:
  - `endpoint`: Must be `http://` with loopback host (`127.0.0.1`, `localhost`, or `[::1]`), port `1024..65535`, no credentials, no path/query/fragment. Normalized to `http://<host>:<port>`.
  - `location`: Must resolve to an existing local directory containing all three YOJET signature files:
    1. `<location>\Python\python.exe`
    2. `<location>\pys\yojetServer.py`
    3. `<location>\config.json` (valid JSON)
  - **Optional Start Sugoi Execution**:
    - Serialized by an `asyncio.Lock` to prevent double-spawn races.
    - First probes `GET <endpoint>/status`; if `200 READY`, returns `{started: false, already_running: true, status: ...}` immediately without spawning.
    - Also checks `<location>\config.json` host/port against configured `endpoint`; if mismatched, refuses spawn with `409 Conflict` and an actionable message instead of launching a service on the wrong port.
    - Launches with `shell=False` and fixed argv `[str(python_exe), str(entry_script), "-c", "default"]`, `cwd=str(location)`, Windows `creationflags = DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP`, `stdin=DEVNULL`, stdout/stderr appended to `%LOCALAPPDATA%\OCRManga\logs\yojet-launch.log`, `PYTHONIOENCODING=utf-8`.
    - Polls `GET <endpoint>/status` (and checks child `poll()` for early exit) up to `30s` and returns live status + model info.

### 4. Cache Identity & Backend Compatibility

- **100% Canonical Config Parity Preserved**: `manga_translator.config.Config` and `ocrmanga-extension`'s `CANONICAL_OFFLINE_SUGOI_CONFIG` (1,231 bytes) are **unchanged**, preserving M1/M2 `audit/parity.py` and `defaults-and-hash.test.ts` byte-for-byte.
- **Deterministic External Sugoi Cache Identity**:
  - Bump `PIPELINE_SCHEMA_VERSION` in `server/request_extraction.py` from `"ocrmanga-m1-v1"` to `"ocrmanga-m2-sugoi-ext-v1"`.
  - Local model asset walk (`compute_model_asset_fingerprint`):
    - Excludes `models/translators/sugoi/` when `sugoi_config.mode == "external"` (so removing local Sugoi files in Phase 3 does **not** churn the cache fingerprint!).
    - Hashes materialized `models--kha-white--manga-ocr-base` files directly (excluding any `.git/` directory).
  - Effective fingerprint folds in a stable `sugoi_identity` token:
    - `external` mode:
      - Preferred source: live `GET <endpoint>/config` -> `sugoi:external:<endpoint>:model=<info.model>:engine=<model.engine>:ver=<model.version>:pair=<langFrom>_<langTo>` (e.g., `sugoi:external:http://127.0.0.1:14467:model=sugoi-ct2-4.0:engine=ct2:ver=4.0:pair=ja_en`). Ephemeral flags (`debugMode`, `hideConsole`, `startServerOnAppOpen`) are intentionally excluded.
      - Offline fallback (when YOJET is stopped): reads `<location>/config.json` (read-only) to derive the exact same identity token so **existing IndexedDB cache hits still resolve cleanly while YOJET is off**!
      - If neither live `/config` nor local `config.json` is readable: `sugoi:external:<endpoint>:unverified`.
    - `local` rollback mode: `sugoi:local:<sha256_of_local_sugoi_files>`.
  - `GET /health/details` dynamically refreshes the effective `model_fingerprint` (using a short 3s cached YOJET status/config probe, immediately invalidated on `/sugoi/config`, `/sugoi/test`, or `/sugoi/start`). Because M2-R1 `JobCoordinator` refreshes `/health/details` before every cache lookup (F06), switching YOJET's model or endpoint automatically busts stale IndexedDB & backend retained results.
- **Fast-Fail on Uncached Submission When YOJET Is Down**:
  - `get_installed_models_inventory()` includes `"sugoi"` in `translators` when `mode == "external"` (and endpoint is valid) so extension config validation works even before clicking **Start Sugoi**.
  - When a **cache-miss** translation request arrives at `POST /translate/*` with `translator == "sugoi"` in `external` mode (after retained-result / in-flight check), the backend probes YOJET liveness (`GET /status`) BEFORE running CTD+MangaOCR; if YOJET is unreachable, it fails fast with HTTP `503` (`"External Sugoi service at http://127.0.0.1:14467 is not reachable. Start Sugoi in extension settings or launch YOJET."`) rather than wasting GPU OCR work.

---

## Proposed Changes

Implementation is structured in **3 strictly ordered phases**. Phase 3 cleanup **must not start** until Phases 1 and 2 pass all automated and live verification gates.

---

### Phase 1: External Sugoi/YOJET Backend & Extension Integration

#### Component A: Shared Sugoi Configuration & YOJET Client (`D:\OCRManga\manga-image-translator`)

##### [NEW] `manga_translator/utils/sugoi_service.py`
Shared module importable by both `server/*` (port 8000) and `manga_translator/translators/sugoi.py` (worker port 8001):
- `SugoiServiceConfig` dataclass (`mode`, `endpoint`, `location`, `batch_size`, `timeout_s`).
- `validate_sugoi_endpoint(raw: str) -> str`: strict loopback HTTP URL normalization (ports 1024–65535, no creds/query/fragment).
- `validate_sugoi_location(raw: str) -> dict`: validates directory existence, `Python\python.exe`, `pys\yojetServer.py`, `config.json` readability, and extracts `yojet_config` (`host`, `port`, `model`, `useGpu`, `isCacheEnabled`) without writing anything to `C:\Tool\YOJET`.
- `load_sugoi_config()` / `save_sugoi_config()` with `mtime_ns` cache and atomic write to `%LOCALAPPDATA%\OCRManga\sugoi_config.json` (respecting `OCRMANGA_SUGOI_*` env overrides).
- `probe_yojet_status(endpoint, timeout_s=2.0) -> dict`: calls `GET /status` and `GET /config` via `httpx.AsyncClient`; verifies `status == "READY"` and parses `model` metadata (never calls `POST {"message":"status"}` or `/shutdown`).
- `test_yojet_connection(cfg) -> dict`: runs `probe_yojet_status`, checks `langFrom == "ja"` and `langTo == "en"`, and executes a non-destructive 1-phrase `POST /translate` (`{"t": ["こんにちは"]}`) measuring latency in ms and returning `{ok, reachable, ready, latency_ms, endpoint, model_info, sample_translation, config_mismatch, error}`.
- `translate_via_yojet(queries, cfg) -> list[str]`:
  - Short-circuits empty list.
  - Chunks queries into slices of `cfg.batch_size` (default 16) sequentially.
  - Sends `POST <endpoint>/translate` with `{"t": batch}`, connect timeout `3.0s`, read timeout `cfg.timeout_s` (`60.0s`).
  - Parses `json.loads(resp.text)` (tolerating Flask's `text/html` header), verifies list length matches `len(batch)`, strips `<unk>` and stray `▁`.
  - Raises descriptive `SugoiServiceError` on connection refusal, timeout, HTTP error, or malformed response (zero retry storms).
- `start_yojet_service(cfg, startup_timeout_s=30.0) -> dict`:
  - Under an `asyncio.Lock`: checks `probe_yojet_status` first -> if ready, returns `{ok: True, already_running: True, started: False, ...}`.
  - Validates `location` and verifies `<location>\config.json` host/port matches `cfg.endpoint` (or warns/blocks with `409` on mismatch).
  - Spawns detached `subprocess.Popen([python_exe, entry_script, "-c", "default"], cwd=location, shell=False, stdin=DEVNULL, stdout=log_fp, stderr=STDOUT, creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP, close_fds=True)`.
  - Polls `GET /status` every `0.5s` until ready or timeout (failing fast if child exits early).

##### [MODIFY] `manga_translator/translators/sugoi.py`
- Keep `JparacrawlTranslator` and `JparacrawlBigTranslator` untouched.
- Update `SugoiTranslator`:
  - Read active mode via `load_sugoi_config().mode` (`"external"` default; `"local"` rollback).
  - Preserve `supports_languages()` (`('JPN', 'ENG')`, `('auto', 'ENG')` only) and `_resolve_direction()` identically in both modes.
  - In `external` mode:
    - `_check_downloaded()` returns `True` (never attempts model download or checks `models/translators/sugoi/`).
    - `_load()` records `load_params = {'from_lang': 'ja', 'to_lang': 'en', 'device': 'external'}` without importing/initializing `ctranslate2.Translator` or `SentencePieceProcessor` (zero GPU VRAM overhead).
    - `_unload()` clears `load_params` only (never calls YOJET `/shutdown`).
    - `_infer()` reads the latest `load_sugoi_config()` (picking up endpoint edits live) and calls `await translate_via_yojet(queries, cfg)` with sentence-chunk splitting for long blocks (without `@` period mutation) and `<unk>` cleanup.
  - In `local` mode (`OCRMANGA_SUGOI_MODE=local`): preserves existing local CT2/SentencePiece path verbatim for immediate rollback and keeps existing `test/test_sugoi.py` unit coverage passing (explicitly setting `local` mode in legacy local-CT2 test cases + adding full `external` mode test suite).

##### [MODIFY] `server/request_extraction.py`
- Bump `PIPELINE_SCHEMA_VERSION = "ocrmanga-m2-sugoi-ext-v1"`.
- Update `get_installed_models_inventory(models_root, *, sugoi_config=None)`:
  - In `external` mode: includes `"sugoi"` in `translators` when `sugoi_config.endpoint` is valid.
  - In `local` mode: retains existing `big-ja-en` + `spm.*.model` filesystem check.
- Update `compute_model_asset_fingerprint(models_root, *, sugoi_identity=None, exclude_local_sugoi=False)`:
  - Skips `.git/` subtrees and (in `external` mode) `translators/sugoi/` so Phase 3 cleanup does not churn cache keys.
  - Appends `sugoi_identity` token when provided.
- Add `async def resolve_sugoi_runtime_state(app)` helper (short 3s TTL cache, invalidated on `/sugoi/*` mutations) returning `{sugoi_status_dict, sugoi_identity, effective_model_fingerprint}`.
- In `get_ctx()` and `while_streaming()`:
  - Resolve fresh `effective_model_fingerprint` before computing `req_fp`.
  - After checking for a retained/in-flight hit, if `config.translator.translator == Translator.sugoi` and `sugoi_config.mode == "external"`, verify YOJET liveness (`GET /status`) before enqueueing a new GPU job; raise HTTP `503` if unreachable.

##### [MODIFY] `server/main.py`
- Extend `GET /health/details` (backward-compatible) to refresh `model_fingerprint` and include a `"sugoi"` object:
  ```json
  "sugoi": {
    "mode": "external",
    "endpoint": "http://127.0.0.1:14467",
    "location": "C:\\Tool\\YOJET",
    "location_valid": true,
    "location_error": null,
    "reachable": true,
    "ready": true,
    "model": "sugoi-ct2-4.0",
    "engine": "ct2",
    "version": "4.0",
    "lang_from": "ja",
    "lang_to": "en",
    "use_gpu": true,
    "yojet_cache_enabled": false,
    "config_mismatch": false,
    "can_start": false,
    "ownership": "shared_external",
    "error": null
  }
  ```
- Add authenticated routes (all automatically gated by `security_and_cors_middleware`, never in `UNAUTH_PATHS`):
  - `GET /sugoi/status`: returns fresh Sugoi config + live YOJET probe + install validation + updated `model_fingerprint`.
  - `POST /sugoi/config`: validates and persists `{endpoint, location}` (optional `reset: true`), invalidates status cache, updates `app.state.model_fingerprint`, returns updated status.
  - `POST /sugoi/test`: runs `test_yojet_connection()` (live `/status` + `/config` + `"こんにちは"` translation roundtrip + latency ms).
  - `POST /sugoi/start`: idempotently starts detached YOJET via `start_yojet_service()`, updates `app.state.model_fingerprint`, returns `{ok, started, already_running, status}`.
- Update `POST /auth/pair` to return the effective `model_fingerprint`.

##### [MODIFY] `server/args.py` & `D:\OCRManga\start_translator.bat`
- Add optional CLI overrides in `server/args.py`: `--sugoi-mode` (`external`|`local`), `--sugoi-endpoint`, `--sugoi-location` (propagated via environment to worker subprocess in `_spawn_worker_process()`).
- In `D:\OCRManga\start_translator.bat`, keep `HF_HOME`, `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, and `--use-gpu`; set `OCRMANGA_SUGOI_MODE=external` only if not already overridden in the caller's environment (`if not defined OCRMANGA_SUGOI_MODE set "OCRMANGA_SUGOI_MODE=external"`).

---

#### Component B: Chrome Extension Settings & Menu (`D:\OCRManga\ocrmanga-extension`)

##### [MODIFY] `src/shared/types.ts`
- Add `SugoiServiceStatus`, `SugoiConfigUpdate`, `SugoiTestResponse`, `SugoiStartResponse` interfaces.
- Add optional `sugoi?: SugoiServiceStatus` to `BackendHealthDetails`.
- Extend `TrustedRuntimeRequest` union with:
  - `{ type: "save_sugoi_config"; endpoint: string; location: string }`
  - `{ type: "reset_sugoi_config" }`
  - `{ type: "test_sugoi_connection" }`
  - `{ type: "start_sugoi_service" }`

##### [MODIFY] `src/shared/defaults.ts`
- Add `DEFAULT_SUGOI_ENDPOINT = "http://127.0.0.1:14467"` and `DEFAULT_SUGOI_LOCATION = "C:\\Tool\\YOJET"`.
- Add `normalizeAndValidateSugoiEndpoint(rawUrl: string): string` (loopback HTTP, port 1024–65535, no creds/query/fragment) for immediate client-side form validation.
- Keep `CANONICAL_OFFLINE_SUGOI_CONFIG` **completely unchanged**.

##### [MODIFY] `src/background/api-client.ts`
- Add authenticated methods using existing `fetchWithError` (`redirect: "error"`, `credentials: "omit"`, `X-OCRManga-Token`):
  - `getSugoiStatus(backendUrl, token)` -> `GET /sugoi/status`
  - `saveSugoiConfig(backendUrl, token, payload)` -> `POST /sugoi/config`
  - `testSugoiConnection(backendUrl, token)` -> `POST /sugoi/test` (15s timeout)
  - `startSugoiService(backendUrl, token)` -> `POST /sugoi/start` (35s timeout)

##### [MODIFY] `src/background/service-worker.ts`
- Handle `save_sugoi_config`, `reset_sugoi_config`, `test_sugoi_connection`, and `start_sugoi_service` inside `handleTrustedRequest()` (strictly restricted to trusted extension UI senders).
- Refresh `lastModelFingerprint` whenever Sugoi config/start changes it.

##### [MODIFY] `src/options/options.html` & `src/options/options.ts`
- Add a dedicated **External Sugoi / YOJET Service** card (Section 2):
  - Status summary KV grid: **State** (`Ready` / `Offline` / `Config Mismatch` / `Local Mode`), **Active Model** (`sugoi-ct2-4.0 · ct2 · JA->EN · GPU`), **Install Check** (`Valid YOJET directory` or exact missing file), **Service Ownership** (`Shared external service — never stopped by OCRManga`).
  - Editable form fields:
    - **Sugoi Endpoint URL** (`#opt-sugoi-endpoint`, default `http://127.0.0.1:14467`)
    - **Sugoi Installation Folder** (`#opt-sugoi-location`, default `C:\Tool\YOJET`)
  - Action buttons:
    - **Save Sugoi Settings**
    - **Test Connection** (displays status, active model, latency ms, and `"こんにちは"` -> translated text)
    - **Start Sugoi** (optional; disabled with `"Already Running (Shared)"` hint when YOJET is live, disabled if `location_valid` is false or backend unpaired)
    - **Reset Defaults**
- Update translator dropdown label in Offline Config section to `sugoi (External YOJET JA -> ENG)`.

##### [MODIFY] `src/popup/popup.html` & `src/popup/popup.ts`
- Add compact **External Sugoi (YOJET)** status rows + quick controls in the popup menu:
  - KV rows: **Sugoi Status** (`Ready (sugoi-ct2-4.0)` / `Offline` / `Unpaired`) and **Sugoi Endpoint** (`http://127.0.0.1:14467`).
  - Quick buttons: **Test Sugoi** and optional **Start Sugoi** (disabled when already running, unpaired, or location invalid; never shows a Stop control).

---

### Phase 2: Asset Dependency Decoupling (MangaOCR Materialization)

**Hard prerequisite before any Phase 3 deletion:**

1. Verify current junction target and record pre-copy SHA-256 of `C:\Tool\Sugoi-Toolkit\Code\backendServer\Modules\OCR-Server\OCR Model\pytorch_model.bin`.
2. Copy ONLY the 7 runtime files (**423.67 MiB**, **excluding `.git/`**) into a staging folder `D:\OCRManga\manga-image-translator\models\huggingface\hub\models--kha-white--manga-ocr-base\snapshots\76ff029880873495a36b6742577ba9ffb3fe64a5.staging\`:
   - `config.json` (79,710 B)
   - `preprocessor_config.json` (245 B)
   - `pytorch_model.bin` (444,135,475 B)
   - `special_tokens_map.json` (112 B)
   - `tokenizer_config.json` (486 B)
   - `vocab.txt` (30,216 B)
   - `README.md` (783 B)
3. Verify byte-for-byte SHA-256 match of all 7 files against source.
4. Remove ONLY the NTFS junction reparse point (`rmdir` on the junction — does **not** touch the target in `Sugoi-Toolkit`) and atomically rename `.staging` -> `76ff029880873495a36b6742577ba9ffb3fe64a5`.
5. Run reparse-point audit confirming zero remaining junctions into `C:\Tool\Sugoi-Toolkit` inside `models\huggingface\`.
6. Run live offline MangaOCR + CTD + External YOJET translation verification with `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1`.

---

### Phase 3: Ordered Candidate Cleanup & Deduplication Manifest (Post-Migration Only)

> [!WARNING]
> Every stage below is gated behind successful completion of Phases 1 & 2 and explicit live verification.

#### Stage A — Low-Risk Repository & Generated Artifact Hygiene (`D:\OCRManga`)

| # | Path | Size | Git Status | Reason / Evidence | Pre-Deletion Gate |
|---|---|---:|---|---|---|
| A1 | `D:\OCRManga\manga-image-translator-chrome-extension\` | 0.50 MiB (46 files) | Ignored (`.gitignore`) | Retired upstream extension replaced by `ocrmanga-extension/` | Confirm zero imports/scripts reference path; also remove obsolete `/manga-image-translator-chrome-extension/` line from `.gitignore` |
| A2 | `D:\OCRManga\OCRManga.zip`, `OCRManga-M2-R1.zip`, `ocrmanga-extension.zip` | 4.47 MiB (3 files) | Ignored (`*.zip`) | Ad-hoc snapshot archives superseded by git commits (`f457932`) | Verify `git log` contains accepted M2-R1 commit `f457932` |
| A3 | `D:\OCRManga\filesList.txt` | 6.21 MiB (1 file) | Untracked | Temporary disk inventory scan | Plan finalized and archived to `ImaterialC/A` |
| A4 | `D:\OCRManga\m1-v2-server*.log` (4 files) | 0.01 MiB | Ignored (`*.log`) | Temporary M1 verification logs (results archived in `ImaterialC/A`) | Confirm M1-V2 report exists in `ImaterialC/A` (already verified) |
| A5 | `D:\OCRManga\OCRManga-M2-Audit.md` | 0.01 MiB | Tracked | Byte-identical duplicate (`f372ff16...`) of `audit/OCRManga-M2-Audit.md` | Keep canonical `audit/OCRManga-M2-Audit.md` (and optionally archive to `ImaterialC/A`) |
| A6 | `D:\OCRManga\audit\*.log` (5 files: `build/contract/green/red/types.log`) | 0.01 MiB | Ignored (`*.log`) | Untracked M2 audit run logs | Archive summary if needed; keep tracked `audit/{OCRManga-M2-Audit.md,changes.diff,config.json,contract.py,parity.py}` |
| A7 | `D:\OCRManga\manga-image-translator\result\*` | 0.08 MiB (14 items) | Ignored | Old debug runs & timestamped worker logs | Backend stopped before clearing; preserve empty `result/` dir |

#### Stage B — Local Duplicate Sugoi Translator Assets (`D:\OCRManga\manga-image-translator`)

| # | Path | Size | Git Status | Reason / Evidence | Pre-Deletion Gate |
|---|---|---:|---|---|---|
| B1 | `D:\OCRManga\manga-image-translator\models\translators\sugoi\big-ja-en` (NTFS junction) | 0 B local (points to 1,052.5 MiB) | Untracked/Ignored | Obsolete local CT2 4.x Sugoi model after YOJET migration | Phase 1 live GPU + Chrome extension + simultaneous-YOJET tests PASS; rollback soak complete |
| B2 | `D:\OCRManga\manga-image-translator\models\translators\sugoi\spm.{en,ja}.nopretok.model` | 1.47 MiB (2 files) | Untracked/Ignored | Byte-identical duplicates of `C:\Tool\YOJET\models\sugoi-ct2-4.0\sp_model\spm.*.nopretok.model` | Same gate as B1; remove empty `models\translators\sugoi\` dir |

#### Stage C — Obsolete External Program (`C:\Tool\Sugoi-Toolkit`, Two-Step Quarantine)

| # | Path | Size | Reason / Evidence | Pre-Deletion Gate |
|---|---|---:|---|---|
| C1 | Rename `C:\Tool\Sugoi-Toolkit` -> `C:\Tool\_QUARANTINE_Sugoi-Toolkit` | 9,359.83 MiB (~9.14 GiB, 48,918 files) | Replaced by YOJET (Sugoi translation) + materialized local MangaOCR (`models--kha-white--manga-ocr-base`) | 1) Phase 2 MangaOCR materialization verified; 2) Zero junctions remain pointing into `C:\Tool\Sugoi-Toolkit`; 3) Owner confirms no standalone `Sugoi-Toolkit` sub-tool (`Textractor`, `Japanese-Dictionary`, `VN-OCR`, etc.) is still needed |
| C2 | Delete `C:\Tool\_QUARANTINE_Sugoi-Toolkit` | Reclaims **~9.14 GiB** (net **~8.72 GiB** after +423.67 MiB MangaOCR materialization) | Permanent removal after soak test | Run full offline OCRManga translation + MTL game / Translator++ check while quarantined, then delete only with owner's explicit final go-ahead |

#### Explicitly Protected / Out-of-Scope Assets (DO NOT DELETE)

| Path | Size | Reason Protected |
|---|---:|---|
| `C:\Tool\YOJET\*` (all files including `config.json`, `Python/`, `pys/`, `models/sugoi-ct2-4.0/`, `db/`, `yojet-servman.exe`) | ~8.19 GiB | Owner's active shared translation service for MTL games, Translator++, and OCRManga |
| `C:\Tool\YOJET\models\sugoi-fairseq-4.0\` | 1,050.81 MiB | **Owner-only decision (out of OCRManga scope)**: inactive Fairseq model inside YOJET; never touched by OCRManga cleanup |
| `D:\OCRManga\manga-image-translator\models\detection\comictextdetector.pt` + `.pt.onnx` | 166.53 MiB | Active CTD detector weights (both checked by `ModelWrapper._check_downloaded()`) |
| `D:\OCRManga\manga-image-translator\models\ocr\ocr_ar_48px.ckpt` + `alphabet-all-v7.txt` | 195.01 MiB | Actively required by `ModelMangaOCR` for fg/bg color & confidence scoring |
| `D:\OCRManga\manga-image-translator\models\huggingface\hub\models--kha-white--manga-ocr-base\` | 423.67 MiB (materialized) | Active MangaOCR offline model |
| `D:\OCRManga\manga-image-translator\fonts\*` | 85.80 MiB | Active manga text rendering fonts |
| `D:\OCRManga\manga-image-translator\.venv\` | 5,720.4 MiB | Python 3.12 + PyTorch CUDA runtime |
| Upstream `manga-image-translator/{front,MangaStudio_Data,training,examples}` | ~1.3 MiB | Negligible size; tracked in upstream repo history — preserving avoids git noise |

---

## Rollback Strategy

1. **Before Phase 1 Edits**: Create a clean local git commit/checkpoint of the accepted M1 baseline on `D:\OCRManga\manga-image-translator` (`ocrmanga/sugoi-ja-en-only`), and keep `D:\OCRManga` root anchored to `f457932d4a7f9b6662627875fec4332dd777b38b`.
2. **Instant Runtime Rollback (Prior to Stage B Cleanup)**:
   - Set `OCRMANGA_SUGOI_MODE=local` (or edit `%LOCALAPPDATA%\OCRManga\sugoi_config.json` `"mode": "local"`) and restart `start_translator.bat`.
   - `SugoiTranslator` immediately reverts to local CT2 4.8.2 inference using the untouched `models\translators\sugoi\` files, and `model_fingerprint` reverts to the `local` namespace so IndexedDB cache remains cleanly separated.
3. **Code Rollback**:
   - Backend: `git -C D:\OCRManga\manga-image-translator checkout -- .` (to the M1 baseline checkpoint).
   - Extension: `git -C D:\OCRManga checkout f457932 -- ocrmanga-extension/` and rebuild `npm run build`.
4. **Phase 2 Materialization Rollback**:
   - Source files remain untouched in `C:\Tool\Sugoi-Toolkit` throughout Phase 2; reverting requires only removing the local snapshot folder and recreating the junction with `mklink /J`.
5. **Phase 3 Stage C Quarantine Rollback**:
   - Because `C:\Tool\Sugoi-Toolkit` is renamed to `C:\Tool\_QUARANTINE_Sugoi-Toolkit` first, restoring it before permanent deletion is a 1-second folder rename with zero data loss.

---

## Verification Plan

### Automated Tests

1. **Backend Sugoi & YOJET Unit Tests (`D:\OCRManga\manga-image-translator`)**:
   ```powershell
   D:\OCRManga\manga-image-translator\.venv\Scripts\python.exe -m unittest discover -s test -p "test_sugoi.py" -v
   ```
   - Covers:
     - External YOJET mode: `POST /translate` (`{"t": [...]}`), batch chunking (`batch_size=16`), `<unk>`/whitespace cleanup, tolerant `text/html` JSON response parsing, length-mismatch rejection, `supports_languages` enforcement, `is_downloaded() == True` without local Sugoi files, zero CT2/SentencePiece load in `external` mode, and `unload()` never calling `/shutdown`.
     - Config validation: loopback-only endpoint validation, YOJET directory layout validation, atomic JSON save/load, worker mtime hot-reload, and `config.json` host:port mismatch detection.
     - Start Sugoi idempotency: returns `already_running` when `GET /status == READY`; spawns detached with `shell=False` and fixed args when offline; lock prevents concurrent duplicate spawns.
     - Legacy `local` rollback mode tests continue passing 100%.

2. **Backend Lifecycle, Auth, Cache Identity & Sugoi Route Tests**:
   ```powershell
   D:\OCRManga\manga-image-translator\.venv\Scripts\python.exe -m unittest discover -s test -p "test_server_lifecycle.py" -v
   ```
   - Existing 16 M1 lifecycle tests continue passing.
   - New tests for:
     - `/sugoi/status`, `/sugoi/config`, `/sugoi/test`, `/sugoi/start` rejecting unauthenticated/unpaired callers (`401`/`403`) and invalid non-loopback endpoints (`422`).
     - Dynamic `model_fingerprint` changing when YOJET `/config` model or endpoint changes, staying stable across YOJET offline fallback when `config.json` matches, and excluding `models/translators/sugoi/` in `external` mode.
     - Fast-fail HTTP `503` on uncached `POST /translate/...` when external YOJET is offline (before enqueueing worker inference).

3. **Extension Typecheck, Build & Vitest Suite (`D:\OCRManga\ocrmanga-extension`)**:
   ```powershell
   npm --prefix D:\OCRManga\ocrmanga-extension run typecheck
   npm --prefix D:\OCRManga\ocrmanga-extension run build
   npm --prefix D:\OCRManga\ocrmanga-extension test
   ```
   - Preserves all 35 existing M2-R1 tests (including canonical 1,231-byte config parity!).
   - Adds tests for `normalizeAndValidateSugoiEndpoint`, `BackendApiClient` `/sugoi/*` calls (`redirect: "error"`, `credentials: "omit"`), trusted-sender gating of `save_sugoi_config`/`test_sugoi_connection`/`start_sugoi_service`, and fingerprint refresh after Sugoi config update.

### Live Integration & Pre-Cleanup Gate Verification

1. **Live YOJET Reuse & Non-Disruption Check**:
   - Confirm owner's running YOJET (`yojet-servman.exe` / PID on `127.0.0.1:14467`) stays the exact same PID before, during, and after starting OCRManga, translating manga pages, clicking **Start Sugoi** (must report `already_running`, zero second process), and stopping OCRManga.
   - Confirm `C:\Tool\YOJET\config.json` mtime/hash and `C:\Tool\YOJET\db\cache.db` are completely untouched.
   - Run a simulated concurrent MTL game probe (continuous single-line `POST /translate` calls to `127.0.0.1:14467`) while OCRManga translates a multi-bubble Japanese manga page; verify both succeed without errors or timeouts.
   - Verify RTX 3080 VRAM footprint of OCRManga worker drops (no local Sugoi CT2 model loaded).
2. **Optional Start Sugoi Verification (Controlled Offline Window)**:
   - Temporarily stop YOJET (only with owner consent when no game is running), confirm extension popup & options show `Offline`, click **Start Sugoi**, verify YOJET boots cleanly on `127.0.0.1:14467`, run **Test Connection** (latency + `"こんにちは"` translation), then stop OCRManga and verify YOJET remains alive (`GET /status == 200 READY`).
3. **Cache Identity Invalidation Check**:
   - Translate a synthetic page (cache miss -> IndexedDB write), repeat same page (cache hit, zero backend POST), then verify via unit/mocked config change that changing YOJET model produces a distinct `model_fingerprint` and triggers a fresh translation rather than serving stale cache.
4. **Post-Materialization Offline Gate (Before Stage B & C Cleanup)**:
   - After Phase 2 materializes MangaOCR and Stage C1 quarantines `C:\Tool\Sugoi-Toolkit` -> `C:\Tool\_QUARANTINE_Sugoi-Toolkit`:
     - Verify zero reparse points inside `D:\OCRManga\manga-image-translator\models`.
     - Restart `start_translator.bat` (`HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `--use-gpu`).
     - Translate a real Japanese manga page end-to-end through the packaged Chrome extension -> verify CTD detection, MangaOCR recognition, external YOJET translation, and rendered English PNG output all succeed with zero network calls.
