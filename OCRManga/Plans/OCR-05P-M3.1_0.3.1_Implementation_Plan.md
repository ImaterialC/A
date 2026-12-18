# OCRManga 0.3.1 — Tempered Implementation Plan (Rev 2)

## Goal Description

OCRManga 0.3.0 delivered Native Messaging lifecycle automation and session-scoped auth, but live testing uncovered **one critical Windows runtime bug** plus **seven UX/capability requirements** for **0.3.1**:

1. **Critical Bug — Stuck `"Port 8000 is occupied by another program (PID ...)"` (Root Cause Verified Live):**
   - On Windows Python 3.12 venvs, `D:\OCRManga\manga-image-translator\.venv\Scripts\python.exe` is `venvlauncher.exe` (a stub process).
   - When `ocrmanga_host.py` spawns `.venv\Scripts\python.exe`, `proc.pid` (observed live: `19180`) is the stub, which spawns the **real** Python 3.12 process (`C:\Users\...\Python312\python.exe`, observed live: `26420`) that actually binds port `8000` and spawns the worker stub (`35336`) → real worker (`11680`) on port `8001`.
   - `inspect_backend_listener()` compared `psutil.Process(pid).exe()` strictly against `.venv\Scripts\python.exe`, so it **always misidentified OCRManga's own backend as a foreign program**, failed at line 693 with `PORT_CONFLICT`, failed to clean up the child tree, and left both Python processes orphaned on ports `8000`/`8001` until killed manually in Task Manager.
2. **Separate `ON` and `Terminate` Buttons (Replacing Single ON/OFF Toggle):**
   - Provide explicit **`Turn ON`** and **`Terminate`** buttons so users can always force a clean-slate teardown of OCRManga's backend/worker (including orphaned/stale OCRManga processes on ports `8000`/`8001`) without opening Task Manager, and display the occupying program name/path if a genuinely foreign app holds port `8000`.
3. **Restore Popup Drawer on Toolbar Icon Click:**
   - Clicking the toolbar icon opens the popup drawer menu (`action.default_popup`) instead of blindly toggling ON/OFF.
4. **Sugoi-Toolkit Primary, NOT YOJET:**
   - Revert defaults, reset behavior, diagnostics, and copy back to **Sugoi-Toolkit** (`C:\Tool\Sugoi-Toolkit`, `http://127.0.0.1:14366`). Keep YOJET strictly as an optional secondary provider and remove the v1→YOJET auto-migration.
5. **Complete Sugoi Configuration & Live Active Model/Runtime Info:**
   - Restore full Sugoi settings in Options (`batch_size`, `read_timeout_s`, `page_timeout_s`, firewall/bind policy, config precedence/locked fields, `allow_unverified_wildcard_start`) and prominently display active translator, provider, model name, engine/version, `ja->en`, device (`cuda`/`cpu`), verified PID, OCR (`mocr`), and detector (`ctd`) in **both** Drawer and Options.
6. **Console Visibility Toggle (Default OFF):**
   - Add a `showConsole` toggle (default `false` → `CREATE_NO_WINDOW` + rotating `backend.log`; when `true` → visible shared console window for backend + worker via allowlisted `show_console` Native Messaging flag).
7. **Auto-Detect Site & CDN Resolver + Keep Manual Entry:**
   - Auto-detect manga reader sites and all chapter image CDN origins (including runtime redirect CDNs) with 1-click user-gesture authorization (`activeTab` + `optional_host_permissions`), while retaining full manual origin add/revoke controls in Options.
8. **Whole-Chapter Auto-Detect & Translate (Default Mode):**
   - Auto-detect and queue the **entire chapter** in reading order (including lazy-loaded off-screen panels, with viewport-first priority promotion and live `translated / total` progress) instead of translating panels one-by-one only after scrolling to them.
9. **Additional Translation Options (Google Translate / GT):**
   - Scope a clean, zero-new-dependency `httpx`-based `GoogleTranslator` behind an explicit default-OFF `allowOnlineTranslators` toggle.

---

## Architecture & Flow

```mermaid
flowchart TD
    Icon["Toolbar Icon Click"] --> Drawer["Popup Drawer (popup.html / popup.ts)"]
    Drawer -->|"Turn ON (start_session)"| SW["Service Worker (SessionController)"]
    Drawer -->|"Terminate (terminate_session)"| SW
    Drawer -->|"Auto-Detect Site & CDNs (activeTab)"| Probe["site-probe.ts (DOM + IMG/SRCSET/DATA-SRC Origins)"]
    Probe -->|"1-Click chrome.permissions.request"| Perms["Granted Site + CDN Origins (+ Manual Entry in Options)"]
    SW -->|"open_session { show_console } / terminate_session"| Host["Native Host (ocrmanga_host.py)"]
    Host -->|"Verifies venv stub + pyvenv.cfg base python + cwd/VIRTUAL_ENV"| Backend["server.main :8000"]
    Host -->|"Terminate: graceful + verified tree kill (:8000 & :8001)"| Backend
    Backend -->|"WorkerSupervisor (tree-safe shutdown)"| Worker["manga_translator shared :8001"]
    SW -->|"Injects reader.js on enabled sites"| Reader["InPlaceReaderController (Whole-Chapter Priority Queue)"]
    Reader -->|"Viewport first, full chapter pre-translated"| SW
    Backend -->|"Primary: sugoi_toolkit"| Toolkit["Sugoi-Toolkit :14366"]
    Backend -->|"Optional: yojet"| YOJET["YOJET (optional)"]
    Backend -->|"Opt-in online only: google (httpx)"| GT["translate.googleapis.com"]
```

---

## User Review Required

> [!CAUTION]
> **Root Cause Confirmed on Live Machine (`Port 8000 is occupied by another program`):**
> Live inspection of `D:\OCRManga\manga-image-translator\.venv\pyvenv.cfg` and running listeners confirmed:
> - `venvlauncher.exe` stub PID `19180` (`D:\OCRManga\manga-image-translator\.venv\Scripts\python.exe`) spawned real backend PID `26420` (`C:\Users\Cornelia\AppData\Local\Programs\Python\Python312\python.exe -u -m server.main --host 127.0.0.1 --port 8000 --use-gpu --managed-session`), which spawned worker stub PID `35336` → real worker PID `11680` on `:8001`.
> - Because `ocrmanga_host.py` compared `psutil.Process(pid).exe()` strictly to `.venv\Scripts\python.exe`, **every managed launch failed self-verification** and left orphaned Python processes behind.
> - **Safety guarantee for `Terminate`:** `terminate_session` will ONLY terminate processes verified as OCRManga's own `server.main` (`:8000`) or `manga_translator shared` (`:8001`) matching `pyvenv.cfg` + `D:\OCRManga\manga-image-translator` (`cwd` / `VIRTUAL_ENV` / parent stub). It will **never** terminate Sugoi-Toolkit, YOJET, XUnity, or unrelated programs; if a genuinely foreign app holds port `8000`, it displays that app's name, PID, and executable path clearly.

> [!IMPORTANT]
> **Chrome MV3 Permission Model for Auto-Detect Site & CDN Resolver:**
> To support auto-detecting **any** manga site and its CDN domains without granting `<all_urls>` by default, `manifest.json` adds:
> - `"activeTab"` in `permissions` (lets the Drawer inspect the current tab's DOM on click with zero upfront site access), and
> - `"optional_host_permissions": ["https://*/*", "http://*/*"]` (lets the Drawer request all detected site + CDN origins in **one** Chrome prompt inside the click gesture, AND keeps manual origin Add/Revoke in Options).
> - Default `host_permissions` remain minimal (`127.0.0.1:8000`, `localhost:8000`, `rawkuma.net`, `cdn.rawkuma.com`).

> [!WARNING]
> **Google Translate (GT) Dependency & Privacy Note:**
> In `manga-image-translator/.venv`, `googletrans`, `h2`, and `deep_translator` are **not installed**, and legacy `google.py` monkeypatches `httpcore.SyncHTTPTransport`. `httpx` **is** installed. Any GT support uses `httpx.AsyncClient` directly from the local Python backend (zero extra Chrome `host_permissions`), gated behind default-OFF `allowOnlineTranslators`.

---

## Open Questions

> [!IMPORTANT]
> Please confirm these 3 choices before we start implementation (all other tempered requirements are locked in):
>
> 1. **External `Start Sugoi` button in Options:** Keep disabled/read-only (manual Sugoi-Toolkit start only, matching 0.3.0) while restoring `allow_unverified_wildcard_start`, or expose an explicit owner opt-in? *(Recommended: keep disabled/read-only.)*
> 2. **Google Translate (GT) timing:** Include the zero-new-dependency `httpx`-based GT translator (default-OFF behind `allowOnlineTranslators`) **in 0.3.1**, or defer GT to **0.3.2**? *(Recommended: include in 0.3.1 behind default-OFF opt-in.)*
> 3. **Console window when `Show Console` is ON:** Share **one console window** for both backend (`:8000`) and worker (`:8001`) logs *(recommended)*, or open separate windows?

---

## Proposed Changes

### 1. Fix Windows Venv PID/Exe Verification & Add Clean `Terminate` (`native_host` + `server`)

#### [MODIFY] [ocrmanga_host.py](file:///D:/OCRManga/native_host/ocrmanga_host.py)
- **Fix venv identity matching (`expected_backend_pythons()`):**
  - Read `BACKEND_DIR / ".venv" / "pyvenv.cfg"` to collect both `.venv\Scripts\python.exe` (launcher stub) AND the resolved base interpreter (`executable` or `<home>\python.exe`, e.g. `...\Python312\python.exe`).
  - Add `_is_verified_ocrmanga_process(pid, *, role: Literal["backend", "worker"]) -> Optional[dict]`:
    1. `exe_path` must be in `expected_backend_pythons()`.
    2. `cmdline` must match `server.main` (for `role="backend"`) or `manga_translator` + `shared` (for `role="worker"`).
    3. **Directory/venv ownership proof** (prevents ever matching another Python project using the same base Python 3.12):
       - `realpath(proc.cwd()) == realpath(BACKEND_DIR)`, **OR**
       - `realpath(proc.environ().get("VIRTUAL_ENV", "")) == realpath(BACKEND_DIR / ".venv")`, **OR**
       - parent process `exe()` equals `realpath(BACKEND_DIR / ".venv" / "Scripts" / "python.exe")`.
- **Rich listener diagnostics (`inspect_port_listener(port, role)`):**
  - When a listener is NOT verified as OCRManga, return structured conflict details:
    ```python
    {
        "listening": True,
        "verified": False,
        "pid": ident["pid"],
        "process_name": ident["name"],
        "exe_path": ident["exe_path"],
        "error": f"Port {port} is occupied by {ident['name']} (PID {ident['pid']}: {ident['exe_path']}).",
    }
    ```
  - Never leave the user guessing with a bare PID!
- **Track launcher + real child PIDs & prevent orphans on startup error:**
  - Record `backend_launcher_pid` / `backend_launcher_create_time_ns` (from `Popen`) AND resolve `backend_pid` / `backend_create_time_ns` / `backend_exe_path` from the actual verified port `8000` listener (and `worker_launcher_pid` / `worker_pid` from `/internal/control/status` + port `8001` listener).
  - Wrap `_spawn_managed_backend` follow-up checks in a cleanup guard: if `/health`, listener re-check, or `/auth/mint-session` fails after spawning a new backend, immediately call `_shutdown_session_owned_backend(...)` + unlink `session_state.json` before returning the error.
- **Tree-safe verified termination (`_terminate_verified_tree(...)`):**
  - When terminating a verified launcher stub or backend/worker PID, collect all verified descendant processes (`proc.children(recursive=True)` filtered to `expected_backend_pythons()` or `conhost.exe` attached to that tree) and terminate children + parent gracefully, escalating to `kill()` only for verified matching identities.
- **New allowlisted `terminate_session` command (`handle_terminate_session(msg)`):**
  - Works from **any** state (active session, failed startup, `PORT_CONFLICT`, stale `session_state.json`, or orphaned manual/previous OCRManga run):
    1. Best-effort `/auth/revoke-session` and graceful `/internal/control/shutdown` (if `control_nonce` exists).
    2. Terminate verified recorded `backend_pid`, `backend_launcher_pid`, `worker_pid`, `worker_launcher_pid`.
    3. Re-inspect ports `8000` and `8001`:
       - If either port is STILL held by a **verified OCRManga** process (e.g., stale orphan from crash or `start_translator.bat`), terminate its verified process tree.
       - If port `8000` is held by a **non-OCRManga** process, do NOT kill it — return `{ ok: false, stopped: false, error_kind: "PORT_CONFLICT", conflict_pid, conflict_name, conflict_exe, error: "..." }`.
    4. Wait up to `SHUTDOWN_WAIT_S` confirming neither port `8000` nor `8001` has an OCRManga listener; unlink `session_state.json`; return `{ ok: true, stopped: true, terminated_pids: [...], message: "Terminated cleanly" }`.
- **Console visibility flag in `open_session`:**
  - Validate `show_console` strictly as `bool` (default `False`).
  - `show_console=False` (default): `CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP`, `stdin=DEVNULL`, `stdout/stderr` → rotating `%LOCALAPPDATA%\OCRManga\logs\backend.log`.
  - `show_console=True`: `CREATE_NEW_CONSOLE | CREATE_NEW_PROCESS_GROUP`, pass `--show-console` to `server.main`, `stdin=None, stdout=None, stderr=None, close_fds=True` (isolated from Native Host stdio, visible live console window).
  - Persist `show_console` in `session_state.json` and return it in `open_session` / `get_status`.

#### [MODIFY] [instance.py](file:///D:/OCRManga/manga-image-translator/server/instance.py) & [args.py](file:///D:/OCRManga/manga-image-translator/server/args.py) & [main.py](file:///D:/OCRManga/manga-image-translator/server/main.py)
- In `server/instance.py` (`WorkerSupervisor`):
  - Update `current_worker_identity()` to inspect child process under Windows `venvlauncher.exe` so it reports both `launcher_pid` and the actual running worker `pid` (`11680`), `create_time_ns`, and `exe_path`.
  - Update `shutdown_worker()` and `_confirm_terminated()` to terminate both the `venvlauncher.exe` stub AND its child real Python worker process (using `psutil.Process(proc.pid).children(recursive=True)` when available, falling back to `proc.terminate()`/`proc.kill()`), eliminating orphaned port `8001` workers on Windows!
- In `server/args.py`: add `--show-console` flag.
- In `server/main.py` `_spawn_worker_process()`: apply `CREATE_NO_WINDOW` only when `managed_session and not show_console` (so when `show_console=True`, backend and worker share one clean console window).
- In `native_host/install_lib.py` (`stop_owned_processes`): delegate to the same verified OCRManga cleanup helper so `stop_ocrmanga.bat` also cleans up Windows venv child trees cleanly.

---

### 2. Separate `ON` & `Terminate` Controls + Popup Drawer Restoration (`ocrmanga-extension`)

#### [MODIFY] [manifest.json](file:///D:/OCRManga/ocrmanga-extension/public/manifest.json)
- Bump `version` to `"0.3.1"`.
- Update `description`: `"One-click Japanese-to-English manga translation with auto site/CDN detection and whole-chapter translation (Sugoi-Toolkit primary)."`
- Restore `action.default_popup`: `"popup/popup.html"`, `action.default_title`: `"OCRManga — OFF (Click to open menu)"`.
- Add `"activeTab"` to `permissions`.
- Add `"optional_host_permissions": ["https://*/*", "http://*/*"]` (keeps default `host_permissions` strictly minimal: `127.0.0.1:8000`, `localhost:8000`, `rawkuma.net`, `cdn.rawkuma.com`).

#### [MODIFY] [vite.config.ts](file:///D:/OCRManga/ocrmanga-extension/vite.config.ts) & [package.json](file:///D:/OCRManga/ocrmanga-extension/package.json)
- Restore `"popup/popup": fromRoot("./src/popup/popup.html")` in `vite.config.ts` `rollupOptions.input`.
- Bump `package.json` version to `"0.3.1"`.

#### [MODIFY] [native-host-client.ts](file:///D:/OCRManga/ocrmanga-extension/src/background/native-host-client.ts)
- Add `showConsole?: boolean` to `openSession()`.
- Add `terminateSession(sessionId?: string | null): Promise<TerminateSessionResponse>` sending `{ cmd: "terminate_session", session_id }`.
- Include optional `conflict_pid`, `conflict_name`, `conflict_exe`, `terminated_pids`, `show_console` fields on response types.

#### [MODIFY] [session-controller.ts](file:///D:/OCRManga/ocrmanga-extension/src/background/session-controller.ts)
- Replace toggle-only action with explicit methods:
  - `startSession(): Promise<SessionControlState>` — idempotent ON (transitions `OFF`/`ERROR` → `STARTING` → `WAITING`/`ON`; passes `showConsole` from settings to `openSession`).
  - `terminateSession(): Promise<SessionControlState>` — always-available clean teardown (cancels startup abort, clears timers/alarms, deactivates readers & restores original images, cancels coordinator jobs, invokes `nativeClient.terminateSession()`, clears session token, resets state to `OFF` — or surfaces foreign `PORT_CONFLICT` program info if a non-OCRManga app holds port `8000`).
  - Keep `handleActionClick()` only as a thin compatibility helper if any test calls it (or migrate all callers/tests to `startSession()` / `terminateSession()`).
- Rename `YOJET_WAIT_ALARM_NAME` → `PROVIDER_WAIT_ALARM_NAME` (`"ocrmanga-provider-wait"`), `recheckYojetAndActivate` → `recheckProviderAndActivate`, `scheduleYojetRetry` → `scheduleProviderRetry`.
- Replace hardcoded `"YOJET"` notices with dynamic active provider label (`Sugoi-Toolkit` / `YOJET` / `Local CT2`).
- Only require `sugoi.verified && sugoi.cache_identity_verified` when `settings.config.translator.translator === "sugoi"`.
- Update `isSupportedReaderUrl(rawUrl, enabledSiteOrigins)` to match both built-in `rawkuma.net` AND user/auto-detected enabled site origins.

#### [NEW] `ocrmanga-extension/src/popup/popup.html` & `ocrmanga-extension/src/popup/popup.ts`
Compact 380px drawer menu (reusing `src/shared/ui.css`, zero manual token/pairing forms):
1. **Header + Status Banner**: `OCRManga 0.3.1` + Refresh button + status banner (clearly displaying foreign port-conflict app name/PID/path if applicable).
2. **Session Controls Card**:
   - Two explicit buttons side-by-side:
     - **`Turn ON`** (primary; calls `{ type: "start_session" }`; if active tab has auto-detected ungranted site/CDN origins, requests them in one Chrome prompt inside the click gesture first!).
     - **`Terminate`** (danger; **always enabled**; calls `{ type: "terminate_session" }` to cleanly stop & kill any verified OCRManga backend/worker processes and restore images).
   - Compact status line: Phase (`OFF`/`STARTING`/`WAITING`/`ON`/`STOPPING`/`ERROR`), Ownership, Backend/Worker PIDs, Active Jobs / Chapter Progress (`e.g. 12 / 24 panels`).
3. **Current Site & CDN Auto-Detector Card**:
   - Runs read-only probe on active tab when drawer opens.
   - Displays detected site origin + detected image CDN origin(s) + permission status (`Allowed` / `Needs access`) + detected panel count.
   - If any detected site or CDN origin (including redirect-discovered CDNs) lacks permission, shows 1-click **`Allow Site & CDNs`** button (calls `chrome.permissions.request({ origins: missing })` + saves site to `enabledSiteOrigins` + injects reader if `ON`).
4. **Active Model & Runtime Card**:
   - Translator & Provider (e.g. `sugoi · Sugoi-Toolkit`)
   - Model & Engine (`ct2Model · ctranslate2-4.2.1`)
   - Lang Pair & Device (`ja->en · cuda`)
   - Verification & PID (`Verified · PID 3540`)
   - OCR & Detector (`mocr · ctd · Offline`)
5. **Quick Controls Card**:
   - **Translator** `<select>` (`sugoi`, `none`, `original`, plus `google` when online translators opted-in).
   - **Translation Scope** `<select>`: `Whole Chapter (Auto)` (default) vs `Visible Panels Only`.
   - **Show Console** checkbox (default `OFF`; shows `"Applies on next Turn ON"` when backend is running).
   - Footer actions: **Verify Translator**, **Open Full Settings**.

#### [MODIFY] [service-worker.ts](file:///D:/OCRManga/ocrmanga-extension/src/background/service-worker.ts)
- Remove `chrome.action.onClicked.addListener(...)`.
- Add `start_session`, `terminate_session`, `save_runtime_prefs`, `enable_site_origin`, `remove_site_origin`, `probe_active_tab`, and `report_chapter_progress` trusted message handlers.
- Update `injectReaderIntoTab()` and `activateReadersInOpenTabs()` to use `settings.enabledSiteOrigins` (default `["https://rawkuma.net/*"]`) and pass `translationMode` (`"chapter"` | `"viewport"`) cleanly to the reader.
- Track `discoveredMissingOrigins` (from redirect/fetch `PERMISSION` errors) so Drawer and Options can surface a 1-click **Allow Discovered CDN** button.

---

### 3. Auto-Detect Site & CDN Resolver + Manual Origin Management (`ocrmanga-extension`)

#### [NEW] `ocrmanga-extension/src/content/site-probe.ts`
- Lightweight, read-only, side-effect-free probe script injected on demand via `chrome.scripting.executeScript` (using `activeTab` or granted host permission) when Drawer opens or user clicks **Detect Site & CDNs**:
  - Evaluates known adapters (`RAWKUMA_ADAPTER`) and `GENERIC_MANGA_ADAPTER`.
  - Scans chapter candidate `<img>` elements (including `<picture><source>`, `src`, `currentSrc`, `data-src`, `data-lazy-src`, `data-original`, `data-url`, `data-img`, `srcset`).
  - Returns `{ pageOriginPattern, isLikelyMangaChapter, adapterId, panelCount, detectedCdnPatterns: string[] }` (all candidate URLs validated with SSRF-safe host checks; excludes private/loopback/data/blob URLs and excluded UI/ad containers).

#### [MODIFY] [panel-detector.ts](file:///D:/OCRManga/ocrmanga-extension/src/content/panel-detector.ts)
- Keep `RAWKUMA_ADAPTER` for RawKuma-specific selectors.
- Add **`GENERIC_MANGA_ADAPTER`** as fallback for any enabled/detected manga site:
  - Matches any `http:` / `https:` URL (when the reader is injected into a granted/enabled site).
  - Detects chapter containers using broad manga CMS/reader selectors (`#readerarea`, `.reading-content`, `.chapter-content`, `.chapter-images`, `.rdminimal`, `.container-chapter-reader`, `.page-break`, `[data-reader]`, `[class*="reader"]`, `[class*="chapter"]`, `main`, `article`, fallback `document.body`).
  - Expand `resolveImageSourceUrl(img)` to check `currentSrc`, `src`, `data-src`, `data-lazy-src`, `data-original`, `data-url`, `data-img`, and first valid URL from `srcset` / parent `<picture><source srcset>`.
  - Add `isQualifyingChapterPanel(img, { allowUnloadedLazy })`:
    - Always rejects excluded ancestors (`header`, `nav`, `footer`, `aside`, `.ads`, `.comments`, `.sidebar`, etc.) and excluded tokens (`logo`, `avatar`, `icon`, `banner`, `advert`, etc.).
    - If `img.complete && img.naturalWidth > 0`: requires `w >= 260 && h >= 260` and rejects thin wide banners (`w / h > 4.0 && h < 220`).
    - If `allowUnloadedLazy === true` and `(!img.complete || img.naturalWidth === 0)`: allows the panel if it has a valid remote HTTP(S) `resolveImageSourceUrl(img)` AND either sits inside an explicit reader container OR has explicit `width`/`height` attributes ≥ 260 (or none, leaving exact pixel check to `image-fetcher.ts`!).

#### [MODIFY] [image-fetcher.ts](file:///D:/OCRManga/ocrmanga-extension/src/background/image-fetcher.ts) & [trust-validator.ts](file:///D:/OCRManga/ocrmanga-extension/src/background/trust-validator.ts)
- Include `missingOriginPattern?: string` on `StructuredError` whenever `assertOriginPermitted()` rejects either an initial image URL OR a redirect hop destination!
- Support optional `minPanelEdge?: number` (e.g. `260`) on `acquireImageFromRequest` so off-screen lazy-loaded `<img>` elements whose actual downloaded image turns out to be a small icon/spacer (`< 260px`) are skipped cleanly BEFORE hitting the OCR/translation backend!

#### [MODIFY] [options.html](file:///D:/OCRManga/ocrmanga-extension/src/options/options.html) & [options.ts](file:///D:/OCRManga/ocrmanga-extension/src/options/options.ts)
- **Section 5 — Site & CDN Access (Auto-Detected + Manual):**
  - Lists all **Manifest-Default** origins (`rawkuma.net`, `cdn.rawkuma.com`).
  - Lists all **Auto-Detected / User-Granted** site & CDN origins (from `chrome.permissions.getAll()`) with per-origin **Revoke** buttons and toggle for whether a site is in `enabledSiteOrigins`.
  - Shows any **Discovered Ungranted CDNs** (from redirects or active tab probe) with a 1-click **Grant** button.
  - **Retains Manual Origin Entry Form**: text input (`https://example.com` or `https://cdn.example.com`) + checkbox `"Also enable auto-translate reader on this site"` + **Grant Origin** button (`chrome.permissions.request`).

---

### 4. Whole-Chapter Auto-Detect & Translate (`ocrmanga-extension`)

#### [MODIFY] [reader.ts](file:///D:/OCRManga/ocrmanga-extension/src/content/reader.ts) & [overlay-renderer.ts](file:///D:/OCRManga/ocrmanga-extension/src/content/overlay-renderer.ts)
- Support `translationMode: "chapter" | "viewport"` (default **`"chapter"`**, loaded from `chrome.storage.local` or passed via init message).
- **Whole-Chapter Mode (`"chapter"`, default):**
  1. `scanDocument()` collects **all** qualifying chapter panels in top-to-bottom DOM reading order (using `isQualifyingChapterPanel(img, { allowUnloadedLazy: true })`).
  2. Immediately enqueues **every** detected panel in the chapter (not just viewport panels!):
     - Panels currently in or near the viewport (`±300px`) are inserted at the **front** of `pendingQueue` (`visible: true`) so the user sees immediate translations where they are reading.
     - All remaining panels in the chapter are queued right behind them in reading order (`1..N`) and translated continuously in the background.
  3. **Dynamic Scroll Promotion**: when `IntersectionObserver` sees a queued panel enter the viewport while earlier off-screen panels are still queued, it promotes that panel to the front of `pendingQueue`.
  4. **Pipelined Concurrency**: keep `maxConcurrentInFlight = 2` (keeps the GPU worker 100% busy with zero idle gap between pages while staying well within backend queue/memory caps).
  5. **Live Chapter Progress**:
     - Computes `{ total, translated, translating, queued, failed }` across all tracked panels in the current chapter.
     - Updates the Shadow DOM status pill (e.g., `OCRManga ON · Chapter: 6 / 24 translated` → `Chapter complete (24 / 24)`) and reports progress snapshots to the service worker so the Drawer shows live chapter progress too!
  6. **Smart Permission-Missing Notice**: if a panel fails with `PERMISSION` + `missingOriginPattern`, records it and shows an actionable toast (`"New CDN detected (${pattern}). Open OCRManga menu to allow in 1 click."`) without spamming per panel.
- **Lazy-Load Safe Swap in `OverlayRenderer`**:
  - Save original `loading` and `data-src` attributes alongside `src`/`srcset`/`sizes` when swapping a previously lazy-loaded panel to a translated blob URL, and restore all of them faithfully on `Terminate` or chapter navigation.

---

### 5. Sugoi-Toolkit Primary, Complete Options, Live Model Info & Optional GT

#### [MODIFY] [sugoi_providers.py](file:///D:/OCRManga/manga-image-translator/manga_translator/utils/sugoi_providers.py) & [main.py](file:///D:/OCRManga/manga-image-translator/server/main.py)
- Remove v1→YOJET auto-migration (`_migrate_legacy_v1_config_if_needed()` returns persisted config unchanged).
- Revert default provider & `reset_defaults` back to **Sugoi-Toolkit** (`C:\Tool\Sugoi-Toolkit`, `http://127.0.0.1:14366`, `selection_mode="explicit"`).
- Expose `batch_size`, `read_timeout_s`, `page_timeout_s`, and `external_start_enabled` in `probe_status()`, and accept/validate/clamp optional `batch_size` (`1..16`), `read_timeout_s` (`1.0..60.0`), `page_timeout_s` (`5.0..150.0`) in `POST /sugoi/config`.
- Update all YOJET-centric error/policy messages to neutral Sugoi-Toolkit-primary wording.

#### [MODIFY] [defaults.ts](file:///D:/OCRManga/ocrmanga-extension/src/shared/defaults.ts), [types.ts](file:///D:/OCRManga/ocrmanga-extension/src/shared/types.ts), [storage.ts](file:///D:/OCRManga/ocrmanga-extension/src/shared/storage.ts), [options.html](file:///D:/OCRManga/ocrmanga-extension/src/options/options.html), [options.ts](file:///D:/OCRManga/ocrmanga-extension/src/options/options.ts)
- Reorder `SUGOI_PROVIDER_PRESETS` (`sugoi_toolkit` primary, `yojet` optional legacy, `local` rollback).
- Add persistent settings in `ExtensionSettings`:
  - `showConsole: boolean` (default `false`)
  - `translationMode: "chapter" | "viewport"` (default `"chapter"`)
  - `enabledSiteOrigins: string[]` (default `["https://rawkuma.net/*"]`)
  - `allowOnlineTranslators: boolean` (default `false`)
- Restore full Options layout:
  1. **Session, Console & Native Host**: **Turn ON** + **Terminate** buttons, **Show backend console** toggle (default OFF), live backend/worker PIDs, foreign port conflict details if any.
  2. **Live Active Model & Runtime Info**: prominent readout of active translator, provider, model name, engine/version, `ja->en`, compute device (`cuda`/`cpu`), verified PID, active OCR (`mocr`) & detector (`ctd`), mode (`Offline` vs `Online Opt-In`), model fingerprint & installed models.
  3. **Complete Sugoi Provider Configuration**: Provider (`Sugoi-Toolkit` primary / `YOJET` optional / `Local CT2`), Installation Directory, Endpoint URL, Batch Size (`1–16`), Read Timeout (`1–60s`), Page Timeout (`5–150s`), Firewall/Bind Policy readout, Config Precedence & Locked Fields readout, `allow_unverified_wildcard_start` checkbox, external start policy line, **Save Settings / Verify Now / Reset Defaults (Sugoi-Toolkit)**.
  4. **Pipeline & Translator Settings**: Detector, Detection Size, OCR, Translator, Translation Scope (`Whole Chapter` / `Visible Only`), Alignment, RTL, plus `Allow online translators` opt-in toggle (default OFF).
  5. **Site & CDN Access (Auto-Detected + Manual)**: default origins, auto-detected/granted origins with Revoke, discovered-ungranted CDNs with 1-click Allow, and **manual origin add form**.
  6. **IndexedDB Cache & Session Job Ledger**.

#### [MODIFY] [ocrmanga_check.py](file:///D:/OCRManga/ocrmanga_check.py), [OCRMANGA_QUICKSTART.md](file:///D:/OCRManga/OCRMANGA_QUICKSTART.md), [package_ocrmanga.py](file:///D:/OCRManga/package_ocrmanga.py)
- Report Sugoi-Toolkit (`User-Settings.json`) primarily and YOJET (`config.json`) as optional secondary; inspect port `8000`/`8001` listener process identity accurately (including Windows venv child PIDs).
- Update quickstart & release packager for **0.3.1**.

#### Optional (Subject to Open Question 2): Google Translate (GT) Opt-In (`manga-image-translator`)
- Add `google = "google"` to `Translator` enum in `manga_translator/config.py`.
- Replace legacy `googletrans`-dependent `manga_translator/translators/google.py` with a clean `httpx.AsyncClient` implementation (`translate.googleapis.com/translate_a/single?client=gtx`, async backoff, batching with per-line fallback on line-count mismatch, zero new pip packages).
- Register `Translator.google: GoogleTranslator` in `manga_translator/translators/__init__.py` (outside `OFFLINE_TRANSLATORS`).
- Gate strictly in `server/request_extraction.py` behind `OCRMANGA_ALLOW_ONLINE_TRANSLATORS=1` (always blocked under `--offline-only`), expose `online_translators` in `/health/details`, and gate in extension behind default-OFF `allowOnlineTranslators`.

---

## Verification Plan

### Automated Tests

1. **Extension TypeScript, Vitest & Build** (`D:\OCRManga\ocrmanga-extension`):
   ```powershell
   npm run typecheck
   npm test
   npm run build
   ```
   - [MODIFY] `tests/manifest-and-permissions.test.ts`: verify `version === "0.3.1"`, `action.default_popup === "popup/popup.html"`, `permissions` includes `activeTab` + `nativeMessaging`, `optional_host_permissions` present, minimal `host_permissions`, no `chrome.action.onClicked` in `service-worker.ts`, and manual origin form + ON/Terminate buttons present in Options.
   - [NEW] `tests/popup-drawer.test.ts`: verify separate **Turn ON** & **Terminate** buttons, active model/provider/device/PID readout, site & CDN auto-detect card + 1-click Allow, whole-chapter scope selector, console toggle (default OFF), and zero token/pairing forms.
   - [MODIFY] `tests/session-controller.test.ts`: verify `startSession()` + `terminateSession()` (including clean reset from `ERROR`/`PORT_CONFLICT`/`OFF`), `showConsole` forwarding, Sugoi-Toolkit primary copy, dynamic `enabledSiteOrigins`, and non-Sugoi bypass.
   - [MODIFY] `tests/reader-dom.test.ts`: verify `GENERIC_MANGA_ADAPTER`, CDN origin extraction (`src`, `data-src`, `srcset`, `<picture>`), **whole-chapter auto-queueing** (including lazy off-screen panels), viewport-first priority promotion, and lazy-load safe DOM restoration.
   - [MODIFY] `tests/trust-and-fetcher.test.ts`: verify `missingOriginPattern` surfaced on initial & redirect `PERMISSION` errors, and `minPanelEdge` skipping tiny lazy-loaded icons before OCR.
   - [MODIFY] `tests/defaults-and-hash.test.ts`: verify Sugoi-Toolkit primary defaults, `showConsole: false`, `translationMode: "chapter"`, `allowOnlineTranslators: false`, and GT guard.

2. **Python Backend & Native Host Tests** (`D:\OCRManga\manga-image-translator\.venv\Scripts\python.exe`):
   ```powershell
   D:\OCRManga\manga-image-translator\.venv\Scripts\python.exe -m unittest discover -s D:\OCRManga\manga-image-translator\test -p "test_*.py"
   D:\OCRManga\manga-image-translator\.venv\Scripts\python.exe -m unittest discover -s D:\OCRManga\native_host\tests -p "test_*.py"
   ```
   - [MODIFY] `native_host/tests/test_native_host.py`:
     - Verify Windows `pyvenv.cfg` base interpreter + `cwd`/`VIRTUAL_ENV` listener verification recognizes `.venv` child Python process (reproduces & prevents the PID `47052`/`26420` bug!).
     - Verify foreign Python process in another directory is STILL rejected with full `conflict_name` / `conflict_exe` / `conflict_pid` diagnostics and NEVER killed.
     - Verify `terminate_session` cleans up verified stub + child trees on ports `8000`/`8001` even when `session_state.json` is stale/missing.
     - Verify `show_console=False` (`CREATE_NO_WINDOW` + `backend.log`) vs `show_console=True` (`CREATE_NEW_CONSOLE` + `--show-console`).
   - [MODIFY] `test/test_yojet_discovery.py`: invert v1 auto-migration test so `sugoi_toolkit` stays `sugoi_toolkit`; keep optional YOJET discovery tests green.
   - [NEW] `test/test_sugoi_config_fields.py`: verify `batch_size`, `read_timeout_s`, `page_timeout_s`, and `reset_defaults` → `sugoi_toolkit`.
   - [NEW] *(if GT included)* `test/test_google_translator.py`: mocked `httpx` tests for JA→EN translation, batch fallback, and `--offline-only` rejection.

### Manual End-to-End Verification Checklist

1. **Port 8000 Recovery & `ON` / `Terminate`**:
   - Click icon → drawer opens → click **Terminate** (verify any stale OCRManga backend/worker processes on `8000`/`8001` exit cleanly; Sugoi-Toolkit on `14366` untouched).
   - Click **Turn ON** → transitions `STARTING` → `ON` with zero false `Port 8000 is occupied` errors.
   - Click **Terminate** → original images restore immediately, ports `8000` & `8001` close completely (verified via `check_ocrmanga.bat` — no Task Manager needed!).
2. **Whole-Chapter Auto-Translate**:
   - Open a multi-page manga chapter on `rawkuma.net` → click **Turn ON** → confirm visible pages translate first AND off-screen pages across the entire chapter continue translating automatically without manual scrolling; live progress counter reaches `N / N`.
3. **Auto-Detect Site & CDN + Manual Entry**:
   - Open a second manga site (not `rawkuma.net`) → open Drawer → confirm site + image CDN origin(s) are auto-detected → click **Allow Site & CDNs** / **Turn ON** → single Chrome prompt grants access → whole chapter translates.
   - Open Options → verify manual origin entry still adds/revokes origins cleanly.
4. **Sugoi-Toolkit Primary, Full Options & Console Toggle**:
   - Verify Drawer & Options display `Sugoi-Toolkit`, `ct2Model`, `ctranslate2-4.2.1`, `ja->en`, device (`cuda`), verified PID, OCR (`mocr`), Detector (`ctd`), and full Sugoi config (`batch_size`, timeouts, firewall/bind policy, precedence, `allow_unverified_wildcard_start`).
   - Verify **Show Console** defaults to `OFF` (hidden, logs in `backend.log`); toggle `ON` → **Terminate** → **Turn ON** → single visible console window appears with live logs and closes cleanly on **Terminate**.
