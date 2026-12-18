# OCRManga 0.3.1 — Implementation Plan

## Goal Description

OCRManga 0.3.0 delivered one-click Native Messaging lifecycle automation, session-scoped auth, and automatic RawKuma translation, but introduced four UX/policy regressions based on owner feedback:

1. Clicking the toolbar icon became a blind direct ON/OFF toggle instead of opening the quick-options drawer menu (popup).
2. Defaults, auto-migration, and UX copy shifted to **YOJET** instead of **Sugoi-Toolkit** (the owner's primary, up-to-date translator).
3. The Options page dropped key Sugoi configuration fields (`allow_unverified_wildcard_start`, batch/timeout visibility, firewall/bind policy) and lacked a prominent live readout of the active model/engine/device/PID/OCR/detector stack.
4. There is no user toggle to show the managed backend/worker console window for live log inspection (must default to **OFF** / hidden).
5. The owner asked about additional translation options — specifically **Google Translate (GT)** — which is currently commented out and backed by a broken/missing `googletrans` dependency.

OCRManga **0.3.1** fixes all four regressions while **keeping** the 0.3.0 Native Messaging one-click engine (`native_host/ocrmanga_host.py`, `SessionController`, `JobCoordinator`, `RawKumaAdapter`, minimal permissions, zero manual token copy, zero extension-side domain permission forms), and provides a concrete, safe plan for opt-in **Google Translate (GT)** and other translators.

---

## Architecture & Flow

```mermaid
flowchart LR
    Icon["Toolbar Icon Click"] --> Drawer["Popup Drawer (popup.html / popup.ts)"]
    Drawer -->|"ON / OFF / Cancel / Retry"| SW["Service Worker (SessionController)"]
    Drawer -->|"Quick Toggle: showConsole (default OFF)"| Storage["chrome.storage.local"]
    Drawer -->|"Quick Translator Selector"| Storage
    Drawer -->|"Open Settings"| Options["Full Options Page (options.html / options.ts)"]
    Options -->|"Save Sugoi Config / Verify / Reset"| API["Local Backend :8000 (/sugoi/config, /health/details)"]
    SW -->|"open_session { show_console: bool }"| Host["Native Host (ocrmanga_host.py)"]
    Host -->|"show_console=false: CREATE_NO_WINDOW + backend.log"| Backend["server.main :8000"]
    Host -->|"show_console=true: CREATE_NEW_CONSOLE + --show-console"| Backend
    Backend -->|"inherits console when --show-console"| Worker["manga_translator shared :8001"]
    Backend -->|"Primary default: sugoi_toolkit"| Toolkit["Sugoi-Toolkit 127.0.0.1:14366"]
    Backend -->|"Optional secondary: yojet"| YOJET["YOJET (optional)"]
    Backend -->|"Opt-in online only: google (httpx)"| GT["translate.googleapis.com"]
```

---

## User Review Required

> [!IMPORTANT]
> **External Process Policy (`Start Sugoi` button):**
> In 0.3.0, `Start Sugoi` was intentionally disabled behind `OCRMANGA_ALLOW_EXTERNAL_START_FOR_TEST=1` (returning HTTP 403 `external_lifecycle_disabled` in `server/main.py:413-420`). This plan keeps **manual Sugoi-Toolkit startup** as the default policy and displays the exact policy status + `allow_unverified_wildcard_start` toggle in Options, **without** silently re-enabling external process spawning. See Open Question 1 if you want an explicit opt-in button.

> [!WARNING]
> **Google Translate (GT) Privacy & Dependency Findings:**
> Verified in `D:\OCRManga\manga-image-translator\.venv`:
> - `manga_translator/translators/__init__.py` lines 8 & 64 comment out `GoogleTranslator`.
> - `manga_translator/config.py` `Translator` enum (lines 110–141) does **not** include `google`.
> - `manga_translator/translators/google.py` imports the abandoned `googletrans` package (**not installed** in `.venv`), requires `h2` (**not installed**), and applies the brittle `setattr(httpcore, 'SyncHTTPTransport', any)` monkeypatch (line 17). `deep_translator` is also **not installed**.
> - `httpx`, `httpcore`, `requests`, and `aiohttp` **are** already installed in `.venv`.
> - When an online translator is enabled, the **Python backend** makes outbound HTTPS calls (not the Chrome extension), so **no new Chrome `host_permissions`** are needed. However, OCR'd Japanese manga text leaves the machine to Google's endpoint, so GT must stay strictly gated behind an explicit opt-in toggle (`allowOnlineTranslators`, default `false`).

> [!NOTE]
> **Existing User Config Preserved:**
> `%LOCALAPPDATA%\OCRManga\sugoi_config.json` is already set to `provider="sugoi_toolkit"`, `location="C:\\Tool\\Sugoi-Toolkit"`, `endpoint="http://127.0.0.1:14366"`, `schema_version=2`, `selection_mode="explicit"`, `allow_unverified_wildcard_start=false`. Nothing in 0.3.1 overwrites it, and the v1→YOJET auto-migration is removed.

---

## Open Questions

> [!IMPORTANT]
> Please confirm these 3 decisions before implementation begins:
>
> 1. **External `Start Sugoi` button in Options:** Keep **disabled/read-only** (manual Sugoi-Toolkit start only, matching 0.3.0), or expose it strictly as an explicit owner opt-in? *(Recommended: Keep disabled/read-only with clear status note, while restoring `allow_unverified_wildcard_start` visibility & editing.)*
> 2. **Google Translate (GT) timing & implementation:** Include a clean, zero-new-dependency `httpx`-based `GoogleTranslator` (`translate.googleapis.com/translate_a/single?client=gtx`) behind an explicit `allowOnlineTranslators` toggle (default `false`) **inside 0.3.1**, or defer GT to **0.3.2**? *(Recommended: Include in 0.3.1 behind default-OFF opt-in so you can test it immediately, OR defer if you prefer the smallest 0.3.1 diff.)*
> 3. **Console toggle scope when ON:** Show **one shared console window** for both backend (`:8000`) and worker (`:8001`) logs (recommended — cleaner, one window), or separate windows?

---

## Proposed Changes

### 1. Popup Drawer Restoration & Manifest / Build Config (`ocrmanga-extension`)

#### [MODIFY] [manifest.json](file:///D:/OCRManga/ocrmanga-extension/public/manifest.json)
- Bump `version` to `"0.3.1"`.
- Update `description` to remove YOJET-primary framing:
  `"One-click Japanese-to-English manga translation on RawKuma (Sugoi-Toolkit primary, optional YOJET/Local CT2)."`
- Restore `action.default_popup`: `"popup/popup.html"`.
- Update `action.default_title`: `"OCRManga — OFF (Click to open menu)"`.
- Keep minimal `permissions` (`storage`, `scripting`, `alarms`, `tabs`, `nativeMessaging`), minimal `host_permissions` (`http://127.0.0.1:8000/*`, `http://localhost:8000/*`, `https://rawkuma.net/*`, `https://cdn.rawkuma.com/*`), and NO `optional_host_permissions`.

#### [MODIFY] [vite.config.ts](file:///D:/OCRManga/ocrmanga-extension/vite.config.ts)
- Restore popup entry inside `rollupOptions.input`:
  ```ts
  input: {
    "service-worker": fromRoot("./src/background/service-worker.ts"),
    "popup/popup": fromRoot("./src/popup/popup.html"),
    "options/options": fromRoot("./src/options/options.html"),
  },
  ```

#### [MODIFY] [package.json](file:///D:/OCRManga/ocrmanga-extension/package.json)
- Bump `version` to `"0.3.1"`.

#### [NEW] `ocrmanga-extension/src/popup/popup.html`
Compact 380px drawer inspired by v0.2.1 (verified from `m3-baseline-20261219-042903/ocrmanga_extension_src.tar.gz`) using existing `../shared/ui.css`, with **zero** legacy pairing/token-copy forms, **zero** manual origin permission forms, and **zero** manual picker button:
1. **Header**: Title (`OCRManga Translator 0.3.1`) + **Refresh** button + live status banner.
2. **Primary Session Control card**:
   - Single dynamic primary button (`Turn ON` / `Cancel Startup` / `Turn OFF` / `Retry OFF`) wired to `{ type: "toggle_session" }`.
   - Phase badge (`OFF` / `STARTING` / `WAITING` / `ON` / `STOPPING` / `ERROR`), ownership tag (`session` / `external` / `-`), and active panel job count.
3. **Active Engine & Model card** (live readout):
   - Translator & Provider (e.g. `sugoi (Sugoi-Toolkit)` / `google (Online)` / `none` / `original`)
   - Model & Engine (e.g. `ct2Model (ctranslate2-4.2.1)`)
   - Lang Pair & Device (e.g. `ja->en · cuda` or `cpu`)
   - Listener PID & Verification (`Verified · PID 3540` / `Offline` / `Unverified`)
   - Pipeline (`OCR: mocr · Det: ctd · Mode: Offline` / `Online`)
4. **Quick Controls card**:
   - Quick Translator `<select>` (`sugoi`, `none`, `original`; plus `google` when online translators enabled or selectable with warning).
   - **Show backend console** checkbox (default `OFF`; displays `"Applies on next start"` when backend is already active).
   - Action row: **Verify Translator** (`test_sugoi_connection`), **Open Full Settings** (`chrome.runtime.openOptionsPage()`).

#### [NEW] `ocrmanga-extension/src/popup/popup.ts`
- Uses `chrome.runtime.sendMessage` with existing `TrustedRuntimeRequest` messages (`get_status`, `toggle_session`, `save_config`, `save_runtime_prefs`, `test_sugoi_connection`).
- Short live polling (e.g., 1s while drawer is open and phase is `STARTING`/`STOPPING`/`WAITING`) so the drawer stays responsive without opening a persistent connection. Cleans up timer on `unload`/`pagehide`.
- Disables `Verify Translator` when session has no active token or when translator is not `sugoi` (unless GT probe is added).

#### [MODIFY] [service-worker.ts](file:///D:/OCRManga/ocrmanga-extension/src/background/service-worker.ts)
- Remove `chrome.action.onClicked.addListener(...)` (lines 353–355) so icon clicks strictly open `popup/popup.html`.
- Update `reset_sugoi_config` handler (lines 301–307) to reset to `provider: "sugoi_toolkit"`, `location: "C:\\Tool\\Sugoi-Toolkit"`, `endpoint: "http://127.0.0.1:14366"`, `reset_defaults: true`.
- Add `save_runtime_prefs` handler to persist `{ showConsole?: boolean; allowOnlineTranslators?: boolean }` safely in `chrome.storage.local` (returning updated `get_status`).
- Update error text `"YOJET/Sugoi check failed."` (line 325) → `"Sugoi-Toolkit / translator check failed."`.
- Replace `YOJET_WAIT_ALARM_NAME` reference with `PROVIDER_WAIT_ALARM_NAME` (keep exported alias if needed for clean diff).

---

### 2. Revert Primary Default to Sugoi-Toolkit (`manga-image-translator` + `ocrmanga-extension` + root scripts)

#### [MODIFY] [sugoi_providers.py](file:///D:/OCRManga/manga-image-translator/manga_translator/utils/sugoi_providers.py)
- **Remove auto-migration to YOJET** in `_migrate_legacy_v1_config_if_needed()` (lines 306–334):
  - Instead of flipping legacy v1 `sugoi_toolkit` configs to `auto_yojet`, return `persisted` unchanged (keeping `provider="sugoi_toolkit"`).
  - Never overwrite `sugoi_config.json` with `yojet`.
- **Flip defaults back to Sugoi-Toolkit** in `load_sugoi_config()` (lines 336–377):
  - Change docstring precedence text from `"Automatic YOJET Default"` → `"Sugoi-Toolkit Default"`.
  - Change `selection_mode != "auto_yojet"` guard to treat `default_sugoi_toolkit` / missing provider as `"sugoi_toolkit"`.
  - Change fallback `raw_provider = "sugoi_toolkit"` (line 367) and invalid-provider safe fallback `provider = "sugoi_toolkit"` (line 375).
- **Expose batch/timeout & external-start policy fields** in `probe_status()` return dict (lines 1847–1875):
  ```python
  "batch_size": cfg.batch_size,
  "read_timeout_s": cfg.read_timeout_s,
  "page_timeout_s": cfg.page_timeout_s,
  "external_start_enabled": external_start_enabled,
  ```
- Also include those fields in the early-return dicts (`local` mode around line 1734, invalid-location around line 1776) so Options always receives a consistent schema.

#### [MODIFY] [main.py](file:///D:/OCRManga/manga-image-translator/server/main.py)
- Import `DEFAULT_SUGOI_TOOLKIT_DIR`, `DEFAULT_SUGOI_TOOLKIT_URL` instead of `DEFAULT_YOJET_DIR`.
- Extend `SugoiConfigUpdateRequest` (lines 101–107):
  ```python
  class SugoiConfigUpdateRequest(BaseModel):
      provider: Optional[str] = None
      location: Optional[str] = None
      endpoint: Optional[str] = None
      batch_size: Optional[int] = None
      read_timeout_s: Optional[float] = None
      page_timeout_s: Optional[float] = None
      allow_unverified_wildcard_start: Optional[bool] = None
      reset_defaults: bool = False
  ```
- In `sugoi_config_update()` (lines 286–386):
  - Change `reset_defaults` branch to:
    ```python
    next_provider = normalize_provider_id("sugoi_toolkit")
    next_location = DEFAULT_SUGOI_TOOLKIT_DIR
    next_endpoint = DEFAULT_SUGOI_TOOLKIT_URL
    next_batch_size = MAX_BATCH_LINES
    next_read_timeout_s = DEFAULT_READ_TIMEOUT_S
    next_page_timeout_s = DEFAULT_PAGE_TIMEOUT_S
    next_allow_wildcard = False
    next_selection_mode = "explicit"
    ```
  - Validate & clamp optional `batch_size` (`1..16`), `read_timeout_s` (`1.0..60.0`), `page_timeout_s` (`5.0..150.0`), and persist them.
- Update line 418 message to:
  `"OCRManga does not start, stop, or modify Sugoi-Toolkit or optional YOJET. Start your selected provider yourself."`

#### [MODIFY] [defaults.ts](file:///D:/OCRManga/ocrmanga-extension/src/shared/defaults.ts)
- Reorder `SUGOI_PROVIDER_PRESETS` so `sugoi_toolkit` is primary:
  ```ts
  export const SUGOI_PROVIDER_PRESETS: Record<
    SugoiProviderId,
    { label: string; location: string; endpoint: string }
  > = {
    sugoi_toolkit: {
      label: "Sugoi-Toolkit (Primary — 127.0.0.1:14366)",
      location: "C:\\Tool\\Sugoi-Toolkit",
      endpoint: "http://127.0.0.1:14366",
    },
    yojet: {
      label: "YOJET (Optional Legacy — config.json)",
      location: "C:\\Tool\\YOJET",
      endpoint: "",
    },
    local: {
      label: "Local CT2 (Temporary Rollback)",
      location: "",
      endpoint: "",
    },
  };
  ```
- Add `showConsole: false` and `allowOnlineTranslators: false` to `createDefaultSettings()`.
- Extend `validateOfflineSugoiConfig()` with an optional `{ allowOnlineTranslators?: boolean }` parameter (default `false` — preserves strict offline guarantee by default; see Section 5).

#### [MODIFY] [session-controller.ts](file:///D:/OCRManga/ocrmanga-extension/src/background/session-controller.ts)
- Rename `YOJET_WAIT_ALARM_NAME` → `PROVIDER_WAIT_ALARM_NAME = "ocrmanga-provider-wait"` (and export `YOJET_WAIT_ALARM_NAME` only if needed for backwards compatibility; update tests directly).
- Rename `recheckYojetAndActivate` → `recheckProviderAndActivate` and `scheduleYojetRetry` → `scheduleProviderRetry`.
- Replace hardcoded `"YOJET"` notices/titles with dynamic provider label (`Sugoi-Toolkit`, `YOJET`, `Local CT2`) or neutral `"translator"` wording when provider is not yet loaded.
- **Bug fix for non-Sugoi translators**: in `recheckProviderAndActivate()`, only require `sugoi?.verified && sugoi.cache_identity_verified` when `settings.config.translator.translator === "sugoi"` (matching `job-coordinator.ts:514`).
- In `runStartSequence()`, pass `showConsole: Boolean(settings.showConsole)` to `nativeClient.openSession(...)`.
- Update `renderActionUi()` titles to say `"Click to open menu"` instead of `"Click to start"` / `"Click to stop"`.

#### [MODIFY] [ocrmanga_check.py](file:///D:/OCRManga/ocrmanga_check.py)
- Read and report **Sugoi-Toolkit** (`C:\Tool\Sugoi-Toolkit\Code\User-Settings.json`) primarily (port, device, beam_size, language pair, listener status).
- Report **YOJET** (`C:\Tool\YOJET\config.json`) strictly as an optional secondary entry if present.
- Report active `%LOCALAPPDATA%\OCRManga\sugoi_config.json` summary (`provider`, `endpoint`, `batch_size`, `read_timeout_s`, `page_timeout_s`).

#### [MODIFY] [OCRMANGA_QUICKSTART.md](file:///D:/OCRManga/OCRMANGA_QUICKSTART.md)
- Update for **0.3.1**: drawer-menu workflow, Sugoi-Toolkit primary (YOJET optional secondary), console visibility toggle (default OFF, rotating logs in `%LOCALAPPDATA%\OCRManga\logs\backend.log`), and online translator opt-in note.

---

### 3. Complete Sugoi Configuration & Live Model/Runtime Readout in Options (`ocrmanga-extension`)

#### [MODIFY] [types.ts](file:///D:/OCRManga/ocrmanga-extension/src/shared/types.ts)
- Extend `SugoiServiceStatus`:
  ```ts
  batch_size?: number;
  read_timeout_s?: number;
  page_timeout_s?: number;
  external_start_enabled?: boolean;
  ```
- Extend `SugoiConfigUpdatePayload`:
  ```ts
  batch_size?: number;
  read_timeout_s?: number;
  page_timeout_s?: number;
  ```
- Extend `ExtensionSettings`:
  ```ts
  showConsole: boolean;
  allowOnlineTranslators: boolean;
  ```
- Extend `TrustedRuntimeRequest`:
  ```ts
  | {
      type: "save_runtime_prefs";
      showConsole?: boolean;
      allowOnlineTranslators?: boolean;
    }
  ```

#### [MODIFY] [storage.ts](file:///D:/OCRManga/ocrmanga-extension/src/shared/storage.ts)
- Persist and normalize `showConsole` (default `false`) and `allowOnlineTranslators` (default `false`) inside `loadSettings()` and `saveSettings()`.

#### [MODIFY] [options.html](file:///D:/OCRManga/ocrmanga-extension/src/options/options.html) & [options.ts](file:///D:/OCRManga/ocrmanga-extension/src/options/options.ts)
Restore complete, honest configuration + live runtime readout:
1. **Section 1 — Session, Console & Native Host**:
   - Session phase, backend ownership, backend PID / worker PID, extension origin.
   - **Show backend console window** toggle (default `OFF`; shows `"Applies on next session start"` if backend is running; notes rotating logs at `%LOCALAPPDATA%\OCRManga\logs\backend.log`).
   - Buttons: **Turn ON / OFF**, **Refresh Status**.
2. **Section 2 — Live Active Model & Runtime Info** (prominent card):
   - Active Translator & Provider (e.g. `sugoi · Sugoi-Toolkit`)
   - Model Name & Engine/Version (e.g. `ct2Model · ctranslate2-4.2.1`, or YOJET `name`/`engine`/`version` when YOJET is selected)
   - Language Pair (`ja->en`) & Compute Device (`cuda` / `cpu`)
   - Verification & Listener PID (`Verified · PID 3540`, or reason if offline/unverified)
   - Active OCR (`mocr` / `48px`) & Detector (`ctd` / `none`) + Mode (`Offline` vs `Online Opt-In`)
   - Model Fingerprint & Installed Models inventory
3. **Section 3 — Sugoi Provider Configuration (Complete)**:
   - Provider selector: `Sugoi-Toolkit (Primary)` / `YOJET (Optional Legacy)` / `Local CT2 (Rollback)`
   - Installation Directory (`location`)
   - Endpoint URL (`endpoint`; blank auto-reads YOJET `config.json` only when `provider === "yojet"`)
   - Batch Size (`1–16`), Read Timeout (`1–60 s`), Page Timeout (`5–150 s`)
   - Firewall / Bind Policy readout (`binds_wildcard`, `firewall_verified`, `firewall_reason`, `firewall_blocking_rules`)
   - Config Precedence & Locked Fields readout (`field_sources`, `locked_fields`)
   - `allow_unverified_wildcard_start` checkbox (explicit owner override, clearly explaining manual startup policy)
   - External Start Policy status line (read-only indicator of `external_start_enabled`)
   - Buttons: **Save Settings**, **Verify Now**, **Reset Defaults** (resets to Sugoi-Toolkit `C:\Tool\Sugoi-Toolkit` + `http://127.0.0.1:14366`).
4. **Section 4 — Pipeline & Translator Settings**:
   - Detector (`ctd`/`none`), Detection Size, OCR (`mocr`/`48px`), Translator (`sugoi`/`none`/`original` + `google` if enabled), Alignment, RTL.
   - **Allow online translators (e.g., Google Translate)** opt-in checkbox (default `OFF`, explicit privacy warning that OCR'd text leaves the PC from the local backend).
5. **Section 5 — Site Access Status (Read-Only)** (unchanged 0.3.0 minimal manifest readout).
6. **Section 6 — IndexedDB Cache & Session Job Ledger** (unchanged).

---

### 4. Console Visibility Toggle (Default OFF, Native Messaging Allowlisted Flag)

#### [MODIFY] [native-host-client.ts](file:///D:/OCRManga/ocrmanga-extension/src/background/native-host-client.ts)
- Extend `openSession`:
  ```ts
  openSession(
    params: {
      sessionId: string;
      extensionOrigin: string;
      generation: number;
      showConsole?: boolean;
    },
    signal?: AbortSignal
  ): Promise<OpenSessionResponse> {
    return this.sendCommand<OpenSessionResponse>(
      {
        cmd: "open_session",
        session_id: params.sessionId,
        extension_origin: params.extensionOrigin,
        generation: params.generation,
        show_console: Boolean(params.showConsole),
      },
      45_000,
      signal
    );
  }
  ```

#### [MODIFY] [ocrmanga_host.py](file:///D:/OCRManga/native_host/ocrmanga_host.py)
- In `handle_open_session(msg)`:
  - Strictly validate `show_console`:
    ```python
    raw_show_console = msg.get("show_console", False)
    if not isinstance(raw_show_console, bool):
        return {"ok": False, "error_kind": "INVALID_REQUEST", "error": "show_console must be a boolean."}
    show_console = raw_show_console
    ```
  - Pass `show_console=show_console` to `_spawn_managed_backend(control_nonce, port=BACKEND_PORT, show_console=show_console)`.
  - Return `"show_console": show_console` in `open_session` response (and persist `"show_console"` in `session_state.json` when newly spawned so status readouts can report whether the *running* backend was launched visible or hidden).
- In `_spawn_managed_backend(...)`:
  - **When `show_console=False` (default)**: unchanged — `CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP`, `stdin=DEVNULL`, `stdout/stderr` appended to rotating `%LOCALAPPDATA%\OCRManga\logs\backend.log`.
  - **When `show_console=True`**:
    - On Windows: `CREATE_NEW_CONSOLE | CREATE_NEW_PROCESS_GROUP` (never shares Native Host stdio, keeping Chrome's binary JSON framing completely isolated!).
    - Pass `--show-console` flag to `server.main`.
    - Do **not** redirect `stdout`/`stderr` to `backend.log` (`stdin=None`, `stdout=None`, `stderr=None`, `close_fds=True`) so live logs render directly in the visible console window.

#### [MODIFY] [args.py](file:///D:/OCRManga/manga-image-translator/server/args.py)
- Add `--show-console` boolean flag:
  ```python
  parser.add_argument('--show-console', action='store_true',
                      help='Allow managed session backend and worker to share a visible console window')
  ```

#### [MODIFY] [main.py](file:///D:/OCRManga/manga-image-translator/server/main.py)
- In `_spawn_worker_process()` (lines 950–953):
  ```python
  if os.name == 'nt' and getattr(params, 'managed_session', False) and not getattr(params, 'show_console', False):
      popen_kwargs['creationflags'] = getattr(subprocess, 'CREATE_NO_WINDOW', 0x08000000)
      popen_kwargs['stdin'] = subprocess.DEVNULL
      popen_kwargs['close_fds'] = True
  ```
  When `--show-console` is passed, the worker inherits the backend's console window cleanly (one visible window showing both API and OCR/translation logs).

---

### 5. Additional Translation Options (Evaluating Google Translate / GT & Others)

#### Repository Translator Inventory (Verified)

| Category | Translators in `manga_translator/translators/` | Network / Key | Status in Current `.venv` |
|---|---|---|---|
| **Offline / Local (Primary)** | `sugoi` (Sugoi-Toolkit primary / YOJET optional / Local CT2), `none`, `original` | None | **Ready & verified** |
| **Offline / Local (Extra models)** | `jparacrawl`, `jparacrawl_big`, `nllb`, `nllb_big`, `m2m100*`, `mbart50`, `qwen2*`, `sakura` | None at runtime (large downloads needed) | Not cached locally; out of scope for 0.3.1 |
| **Free Online (No API key)** | `google` (GT) | Outbound HTTPS from backend; no key | **Commented out**; missing `googletrans`/`h2`; needs clean `httpx` rewrite |
| **API-Key Online** | `deepl`, `chatgpt`, `chatgpt_2stage`, `gemini`, `gemini_2stage`, `deepseek`, `groq`, `custom_openai`, `youdao`, `baidu`, `papago`, `caiyun`, `atlascloud`, `api_route` | Outbound HTTPS + API key | Present in repo; out of scope for 0.3.1 UI (future phase) |

#### Recommended GT (`google`) Integration Design (Default-OFF Opt-In)

If approved in Open Question 2:

1. **Backend — [MODIFY] [config.py](file:///D:/OCRManga/manga-image-translator/manga_translator/config.py)**
   - Add `google = "google"` to `Translator` enum.
2. **Backend — [NEW or REPLACE] `manga-image-translator/manga_translator/translators/google.py`** (or add `google_gtx.py` to avoid touching legacy code)
   - Implement `GoogleTranslator(CommonTranslator)` using already-installed **`httpx.AsyncClient`** (HTTP/1.1, no `h2`, no `googletrans`, no `httpcore` monkeypatch).
   - Call `https://translate.googleapis.com/translate_a/single` (`client=gtx`, `sl`, `tl`, `dt=t`, `q`) with proper URL encoding, 15s timeout, retry with short async backoff (`asyncio.sleep`, NOT blocking `time.sleep`), and chunked batching with line-count preservation (fall back to per-line requests if a newline-joined batch drifts in line count).
   - Map `JPN→ja`, `ENG→en`, etc., reusing `_LANGUAGE_CODE_MAP`.
3. **Backend — [MODIFY] [`__init__.py`](file:///D:/OCRManga/manga-image-translator/manga_translator/translators/__init__.py)**
   - Register `Translator.google: GoogleTranslator` in `TRANSLATORS` (outside `OFFLINE_TRANSLATORS`).
4. **Backend — [MODIFY] [request_extraction.py](file:///D:/OCRManga/manga-image-translator/server/request_extraction.py)**
   - Keep `validate_offline_config()` strictly rejecting `google` when `is_offline_mode(offline_only)` is true **unless** explicitly permitted by `OCRMANGA_ALLOW_ONLINE_TRANSLATORS=1` (and when `--offline-only` CLI flag is passed, always block online translators for strict offline enforcement!).
   - Report `"online_translators": ["google"]` (only when allowed by server policy) and `"online_translators_enabled": bool` in `/health/details` so the extension never guesses.
   - Ensure `job-coordinator.ts` skips the Sugoi identity check when `translator === "google"`.
5. **Extension — [MODIFY] [defaults.ts](file:///D:/OCRManga/ocrmanga-extension/src/shared/defaults.ts) & UI**
   - In `validateOfflineSugoiConfig(config, inventory, { allowOnlineTranslators })`, allow `"google"` only when `allowOnlineTranslators === true` AND (when inventory is loaded) server reports it enabled.
   - Display a clear **`ONLINE · Google Translate`** warning badge in Drawer and Options when active.

---

## Verification Plan

### Automated Tests

1. **Extension TypeScript, Vitest & Build** (run in `D:\OCRManga\ocrmanga-extension`):
   ```powershell
   npm run typecheck
   npm test
   npm run build
   ```
   Test updates/additions:
   - [MODIFY] `tests/manifest-and-permissions.test.ts`: assert `action.default_popup === "popup/popup.html"`, `version === "0.3.1"`, minimal `host_permissions`, no `optional_host_permissions`, no `chrome.action.onClicked` in `service-worker.ts`, and no `opt-perm-form` / `permissions.request` in Options.
   - [NEW] `tests/popup-drawer.test.ts`: render drawer markup, verify ON/OFF/Cancel/Retry buttons, active model/provider/device/PID readout, quick console toggle (default OFF), quick translator select, Open Settings action, and zero token/permission forms.
   - [MODIFY] `tests/session-controller.test.ts`: update alarm/copy assertions to Sugoi-Toolkit / `PROVIDER_WAIT_ALARM_NAME`; verify `showConsole` passes through to `openSession`; verify non-Sugoi translator (`none`/`original`/`google`) does NOT block in `WAITING` for Sugoi-Toolkit.
   - [MODIFY] `tests/defaults-and-hash.test.ts`: verify `SUGOI_PROVIDER_PRESETS` primary default is `sugoi_toolkit`, `showConsole: false`, `allowOnlineTranslators: false`, and GT validation guard.
   - [MODIFY] `tests/job-coordinator-off.test.ts`: verify Sugoi-Toolkit default fixture and non-Sugoi bypass behavior.

2. **Python Backend & Native Host Tests** (run with `D:\OCRManga\manga-image-translator\.venv\Scripts\python.exe`):
   ```powershell
   D:\OCRManga\manga-image-translator\.venv\Scripts\python.exe -m unittest discover -s D:\OCRManga\manga-image-translator\test -p "test_*.py"
   D:\OCRManga\manga-image-translator\.venv\Scripts\python.exe -m unittest discover -s D:\OCRManga\native_host\tests -p "test_*.py"
   ```
   Test updates/additions:
   - [MODIFY] `test/test_yojet_discovery.py`: invert legacy v1 test so legacy v1 `sugoi_toolkit` stays `sugoi_toolkit` (never auto-migrates to `yojet`); keep YOJET optional discovery & handshake tests green.
   - [NEW] `test/test_sugoi_config_fields.py`: verify `batch_size`, `read_timeout_s`, `page_timeout_s`, `reset_defaults` → `sugoi_toolkit`, and clamping/validation in `/sugoi/config` & `/health/details`.
   - [MODIFY] `native_host/tests/test_native_host.py`: verify `show_console` strict boolean validation, `CREATE_NO_WINDOW` + log file when `False`, and `CREATE_NEW_CONSOLE` + `--show-console` when `True`.
   - [NEW] *(if GT included)* `test/test_google_translator.py`: mocked `httpx` test for batching, JA→EN parsing, line-count mismatch fallback, and `--offline-only` rejection.

3. **Packaging & Diagnostics**:
   - Update `package_ocrmanga.py` version / file list for 0.3.1, build release zip + SHA-256 checksum.
   - Run `python D:\OCRManga\ocrmanga_check.py` (read-only check; confirm Sugoi-Toolkit primary readout).

### Manual End-to-End Verification Checklist

1. **Drawer on Icon Click**: Reload `ocrmanga-extension/dist` in `chrome://extensions`; click the toolbar icon → drawer opens (does NOT blindly toggle).
2. **One-Click ON/OFF via Drawer**: With Sugoi-Toolkit running on `127.0.0.1:14366`, click **Turn ON** in drawer → transitions `…` → `ON`, RawKuma chapter translates in place. Click **Turn OFF** → original images restore, backend/worker stop cleanly, Sugoi-Toolkit stays running.
3. **Sugoi-Toolkit Primary Readout**: Verify BOTH Drawer and Options display `Sugoi-Toolkit`, `ct2Model`, `ctranslate2-4.2.1`, `ja->en`, device (`cuda`/`cpu`), verified PID, OCR (`mocr`), and Detector (`ctd`). Confirm `sugoi_config.json` remains `sugoi_toolkit`.
4. **Full Options Config**: Verify `batch_size`, `read_timeout_s`, `page_timeout_s`, firewall/bind policy, config precedence, locked fields, and `allow_unverified_wildcard_start` render accurately; test Save / Verify Now / Reset Defaults (resets to Sugoi-Toolkit).
5. **Console Visibility Toggle**:
   - Default `OFF` → start session → no console window pops up; logs write to `%LOCALAPPDATA%\OCRManga\logs\backend.log`.
   - Toggle `ON` → stop & start session → single console window opens displaying live backend + worker logs; stopping session closes it cleanly.
6. **Optional GT** *(if included in 0.3.1)*:
   - With `allowOnlineTranslators=OFF`, verify `google` cannot be selected/submitted.
   - With `allowOnlineTranslators=ON`, select `google`, open RawKuma chapter, verify JA→EN translation works with `ONLINE · Google Translate` badge shown.
