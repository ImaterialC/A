# OCRManga 0.3.1 — Implementation Plan (Rev 3: Comfort, Queue Control & Live Telemetry)

## Goal Description

OCRManga **0.3.1** turns the 0.3.0 Native Messaging engine into a comfortable, transparent, zero-frustration daily manga reader while fixing a live Windows runtime bug:

1. **Critical Bug Fix — Stuck `"Port 8000 is occupied by another program (PID ...)"` (Root Cause Verified Live):**
   - On Windows Python 3.12 venvs, `.venv\Scripts\python.exe` is a `venvlauncher.exe` stub (observed PID `19180`) that spawns the real base interpreter (`...\Python312\python.exe`, observed PID `26420` on `:8000` → worker stub `35336` → real worker `11680` on `:8001`).
   - `ocrmanga_host.py` compared `psutil.Process(pid).exe()` strictly to `.venv\Scripts\python.exe`, misidentifying **OCRManga's own backend** as a foreign app, failing auth, and leaving orphaned processes until killed in Task Manager.
2. **Explicit `Turn ON` and `Terminate` Buttons (No Blind Toggle):**
   - Dedicated **`Turn ON`** (idempotent start) and **`Terminate`** (always-available clean teardown of verified OCRManga `:8000`/`:8001` process trees + DOM restore) buttons in both Drawer and Options. If a genuinely foreign app holds port `8000`, display its exact program name, PID, and executable path.
3. **Comfortable Popup Drawer on Toolbar Icon Click:**
   - Restores `action.default_popup` (`popup/popup.html`) with plain, friendly controls, live auto-refresh while open, zero manual token copy, and zero manual setup friction.
4. **Sugoi-Toolkit Primary, NOT YOJET:**
   - Reverts defaults, reset actions, diagnostics, and copy to **Sugoi-Toolkit** (`C:\Tool\Sugoi-Toolkit`, `http://127.0.0.1:14366`), removes v1→YOJET auto-migration, and keeps YOJET strictly optional secondary.
5. **Complete Sugoi Configuration & Live Model/Runtime Readout:**
   - Restores full Sugoi config (`batch_size`, `read_timeout_s`, `page_timeout_s`, firewall/bind policy, config precedence & locked fields, `allow_unverified_wildcard_start`) and displays active translator, provider, model name/engine, `ja->en`, device (`cuda`/`cpu`), verified PID, OCR (`mocr`), and detector (`ctd`) in **both** Drawer and Options.
6. **Console Visibility Toggle (Default OFF):**
   - `showConsole` toggle (default `false` → hidden `CREATE_NO_WINDOW` + rotating `backend.log`; `true` → visible shared console window via allowlisted `show_console` Native Messaging flag).
7. **Auto-Detect Site & CDN Resolver + Manual Entry Preserved:**
   - Uses `activeTab` + `optional_host_permissions` to auto-detect manga reader sites and all chapter image CDN origins (including runtime redirect CDNs) with 1-click user-gesture authorization, while keeping full manual origin Add/Revoke controls in Options.
8. **Whole-Chapter Auto-Translate + Configurable Queue Size (`1–8`, default `3`):**
   - Auto-detects and translates the **entire chapter** in reading order (including lazy-loaded off-screen panels, with viewport-first scroll promotion), controlled by a user-configurable **Queue Concurrency (`queueConcurrency`, 1–8, default 3)** setting in both Drawer and Options.
9. **Calm, Informative Live Activity Indicators (Page + Icon + Drawer + Options):**
   - Maps real backend streaming stages (`detection` → `Detecting`, `ocr`/`textline_merge` → `Reading OCR`, `translating` → `Translating`, `mask-generation`/`inpainting`/`rendering` → `Redrawing`) to:
     - **Toolbar icon badge & tooltip** (compact progress e.g. `8/24` + full live stage on hover),
     - **Non-intrusive floating pill on each active image** (auto-vanishes when that page completes; never alters page layout),
     - **Concise 1-line bottom-right HUD bar** (`● OCRManga · 24 detected · 3 queued · 8 done · Translating…` → dims gently when complete),
     - **Mirrored live in both Popup Drawer and full Options** (with per-tab breakdown & backend queue capacity).
10. **Additional Translators (Opt-In Google Translate / GT):**
    - Clean, zero-new-dependency `httpx`-based `GoogleTranslator` behind default-OFF `allowOnlineTranslators`.

---

## Architecture & Live Telemetry Flow

```mermaid
flowchart TD
    Icon["Toolbar Icon (Badge: 8/24 · Hover: Live Stage)"] --> Drawer["Popup Drawer (Turn ON · Terminate · Quick Controls · Live Telemetry)"]
    Drawer -->|"Turn ON / Terminate"| SW["Service Worker (SessionController + Tab Telemetry Store)"]
    Drawer -->|"Auto-Detect Site & CDNs (activeTab)"| Probe["site-probe.ts"]
    Probe -->|"1-Click chrome.permissions.request"| Perms["Granted Site + CDN Origins (+ Manual Form in Options)"]
    SW -->|"open_session { show_console } / terminate_session"| Host["Native Host (pyvenv.cfg + Tree-Safe Cleanup)"]
    Host --> Backend["server.main :8000 (Streams real stage frames)"]
    Backend --> Worker["manga_translator shared :8001"]
    Backend -->|"Primary"| Toolkit["Sugoi-Toolkit :14366"]
    Backend -->|"Optional"| YOJET["YOJET"]
    Backend -->|"Opt-in Online"| GT["Google Translate (httpx)"]
    SW -->|"Job Status + Stage Frames"| Reader["InPlaceReaderController (Whole Chapter · Queue 1–8)"]
    Reader -->|"Per-Image Stage Pill + 1-Line Bottom-Right HUD"| Page["Manga Reader Page (Shadow DOM Overlay)"]
    Reader -->|"chapter_progress snapshots"| SW
    SW -->|"get_status (Live Progress + Stages + Queue Budget)"| Options["Full Options Page & Drawer"]
```

---

## UX Design Review & Improvisations (Comfort & Practicality)

| Proposed Idea | Assessment | 0.3.1 Ergonomic Design |
|---|---|---|
| **Queue size option** | **Essential** — lets users tune speed vs RAM/GPU load. | **`Simultaneous pages in queue` (`1–8`, default `3`)** in Drawer & Options (live-applied without restart). Keeps 1 page on GPU + 2 prefetched so the worker never stalls, safely below backend's `max_queue_depth=32` / `128 MB` cap. |
| **Indicator under extension icon** | **Practical with Chrome MV3 limit** (badge holds ~4 chars). | Show compact `8/24` (when `total ≤ 99`) or `65%` (when `total ≥ 100`) on the badge while actively translating, returning to green `ON` when done; put the full status (`OCRManga ON · Translating · 8/24 done, 3 queued`) in the hover tooltip. |
| **Stage indicator next to each image** | **Practical & comfortable** if it never shifts layout or lingers on finished art. | Render lightweight `pointer-events: none` frosted pills inside a **single closed Shadow DOM overlay** anchored to the top-right corner (`8px` inset) of **only currently queued/active/failed** panels via `getBoundingClientRect()` (`rAF`-throttled on scroll/resize). Shows real stage (`Queued`, `Loading…`, `Detecting…`, `Reading OCR…`, `Translating…`, `Redrawing…`) and **vanishes immediately** once translated. Toggleable (`showImageBadges`, default `true`). |
| **Concise 1-line bottom-right summary** | **Best overall reading-comfort pattern!** | Fixed 1-line translucent dark pill at `bottom: 12px; right: 12px` inside Shadow DOM: `● 24 detected · 3 queued · 8 done · Translating…` (with a tiny `×` dismiss button for the current chapter). Transitions to `✓ 24/24 complete` and softly dims (`opacity: 0.45`, full opacity on hover) after 4s so it never distracts. Toggleable (`showStatusHud`, default `true`). |
| **All info available in Options** | **Fully supported** via Service Worker telemetry store. | Service Worker aggregates live per-tab chapter counts, active stage(s), discovered missing CDNs, backend queue slots/bytes, and model/provider status, returning everything in `get_status` with smooth 1s auto-refresh while Options or Drawer is open. |

---

## User Review Required

> [!CAUTION]
> **Live Root Cause Confirmed (`Port 8000 is occupied by another program`):**
> Verified on this machine: `.venv\Scripts\python.exe` (PID `19180`) is `venvlauncher.exe`, which spawns real Python 3.12 (`C:\Users\Cornelia\AppData\Local\Programs\Python\Python312\python.exe`, PID `26420` on `:8000` → worker stub `35336` → real worker `11680` on `:8001`).
> - `ocrmanga_host.py` will verify both `.venv\Scripts\python.exe` and `pyvenv.cfg`'s exact base interpreter gated strictly by `cmdline` + `cwd`/`VIRTUAL_ENV`/parent-stub ownership proof.
> - **`Terminate` safety guarantee:** Only terminates verified OCRManga `server.main` (`:8000`) and `manga_translator shared` (`:8001`) process trees. Never touches Sugoi-Toolkit, YOJET, XUnity, or unrelated programs; if a genuinely foreign app holds port `8000`, displays its name, PID, and path clearly.

> [!IMPORTANT]
> **Minimal-Default Permissions with Auto-Detect + Manual Entry:**
> `manifest.json` keeps minimal default `host_permissions` (`127.0.0.1:8000`, `localhost:8000`, `rawkuma.net`, `cdn.rawkuma.com`), adds `"activeTab"` in `permissions`, and restores `"optional_host_permissions": ["https://*/*", "http://*/*"]` so any manga site + its detected CDN(s) can be authorized in **1 click** inside the Drawer while preserving manual Add/Revoke in Options.

> [!WARNING]
> **Google Translate (GT) Dependency & Privacy Note:**
> `googletrans`, `h2`, and `deep_translator` are **not installed** in `.venv`; `httpx` **is** installed. GT uses `httpx.AsyncClient` directly from the local Python backend (no extra Chrome `host_permissions`), gated strictly behind default-OFF `allowOnlineTranslators`.

---

## Open Questions

> [!IMPORTANT]
> Please confirm these 3 choices so we can start implementation right away (all other Rev 3 requirements are locked in):
>
> 1. **External `Start Sugoi` button in Options:** Keep disabled/read-only (manual Sugoi-Toolkit startup only, while restoring `allow_unverified_wildcard_start`), or expose as an explicit opt-in? *(Recommended: keep disabled/read-only.)*
> 2. **Google Translate (GT):** Include the zero-new-dependency `httpx`-based GT translator (default-OFF behind `allowOnlineTranslators`) **in 0.3.1**, or defer to **0.3.2**? *(Recommended: include in 0.3.1.)*
> 3. **Console window when `Show Console` is ON:** Share **one console window** for both backend (`:8000`) and worker (`:8001`) logs *(recommended)*, or separate windows?

---

## Proposed Changes

### 1. Fix Windows Venv Verification, Tree-Safe `Terminate`, & Console Flag (`native_host` + `server`)

#### [MODIFY] [ocrmanga_host.py](file:///D:/OCRManga/native_host/ocrmanga_host.py)
- **`expected_backend_pythons()` & `_is_verified_ocrmanga_process(pid, role)`**:
  - Parse `BACKEND_DIR / ".venv" / "pyvenv.cfg"` (`executable` / `home`) so both `.venv\Scripts\python.exe` and the base Python 3.12 interpreter are accepted ONLY when `cmdline` matches `server.main` (`:8000`) or `manga_translator shared` (`:8001`) AND ownership is proven via `cwd == BACKEND_DIR`, `VIRTUAL_ENV == BACKEND_DIR\.venv`, or parent stub exe == `.venv\Scripts\python.exe`.
- **Rich Foreign Conflict Diagnostics (`inspect_port_listener(port, role)`)**:
  - Return `pid`, `process_name`, `exe_path`, and human-readable `error` (`"Port 8000 is occupied by <name> (PID <pid>: <exe_path>)."`).
- **Track Stub + Real PIDs & Cleanup on Failed Spawn**:
  - Persist `backend_launcher_pid`, `backend_pid` (actual port `8000` listener), `worker_launcher_pid`, `worker_pid` (actual port `8001` listener), and `show_console` in `session_state.json`.
  - Wrap post-spawn startup checks so any failure cleans up the spawned process tree immediately (zero orphans).
- **New Allowlisted `terminate_session` Command**:
  - Revokes session token, attempts graceful `/internal/control/shutdown`, terminates verified recorded stub + child trees (`_terminate_verified_tree`), then re-scans ports `8000` & `8001` to clean up any remaining **verified OCRManga** orphans (while refusing to touch any non-OCRManga app and reporting `PORT_CONFLICT` with app name/path if a foreign app holds port `8000`).
- **Allowlisted `show_console` Boolean in `open_session`**:
  - Strictly validates `isinstance(raw, bool)` (default `False`).
  - `False`: `CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP` + rotating `%LOCALAPPDATA%\OCRManga\logs\backend.log`.
  - `True`: `CREATE_NEW_CONSOLE | CREATE_NEW_PROCESS_GROUP` + `--show-console` flag (isolated from Native Host stdio; live visible console).

#### [MODIFY] [instance.py](file:///D:/OCRManga/manga-image-translator/server/instance.py), [args.py](file:///D:/OCRManga/manga-image-translator/server/args.py), [main.py](file:///D:/OCRManga/manga-image-translator/server/main.py), [install_lib.py](file:///D:/OCRManga/native_host/install_lib.py)
- `WorkerSupervisor` (`server/instance.py`): report real child worker PID under `venvlauncher.exe` and terminate the verified child tree cleanly in `shutdown_worker()` / `_confirm_terminated()`.
- `server/args.py` + `server/main.py`: add `--show-console` flag; omit `CREATE_NO_WINDOW` on worker spawn when `--show-console` is set so backend and worker share one clean console window.
- `native_host/install_lib.py`: update `stop_owned_processes` (`stop_ocrmanga.bat`) to use the same verified OCRManga cleanup.

---

### 2. Sugoi-Toolkit Primary Defaults, Complete Config API & Optional GT (`manga-image-translator`)

#### [MODIFY] [sugoi_providers.py](file:///D:/OCRManga/manga-image-translator/manga_translator/utils/sugoi_providers.py) & [main.py](file:///D:/OCRManga/manga-image-translator/server/main.py)
- Remove v1→YOJET auto-migration (`_migrate_legacy_v1_config_if_needed()` leaves `sugoi_toolkit` intact).
- Revert default provider & `reset_defaults` to **Sugoi-Toolkit** (`C:\Tool\Sugoi-Toolkit`, `http://127.0.0.1:14366`, `selection_mode="explicit"`).
- Expose `batch_size`, `read_timeout_s`, `page_timeout_s`, and `external_start_enabled` in `probe_status()`; accept and clamp optional `batch_size` (`1..16`), `read_timeout_s` (`1.0..60.0`), `page_timeout_s` (`5.0..150.0`) in `POST /sugoi/config`.
- Replace YOJET-centric error/policy messages with Sugoi-Toolkit-primary wording.

#### Optional (Subject to Open Question 2): Clean `httpx` Google Translate (`manga-image-translator`)
- [MODIFY] `manga_translator/config.py`: add `google = "google"` to `Translator` enum.
- [MODIFY] `manga_translator/translators/google.py` + `__init__.py`: implement clean `httpx.AsyncClient` GT (`translate.googleapis.com/translate_a/single?client=gtx`, async backoff, batch + line-mismatch per-line fallback, zero new dependencies) and register outside `OFFLINE_TRANSLATORS`.
- [MODIFY] `server/request_extraction.py`: gate behind `OCRMANGA_ALLOW_ONLINE_TRANSLATORS=1` (always blocked when `--offline-only` is set), report `online_translators` in `/health/details`.

---

### 3. Shared Settings, Telemetry Types & Manifest (`ocrmanga-extension`)

#### [MODIFY] [manifest.json](file:///D:/OCRManga/ocrmanga-extension/public/manifest.json), [vite.config.ts](file:///D:/OCRManga/ocrmanga-extension/vite.config.ts), [package.json](file:///D:/OCRManga/ocrmanga-extension/package.json)
- Bump version to `0.3.1`; restore `action.default_popup: "popup/popup.html"`, `popup/popup` Vite entry, `"activeTab"` permission, and `"optional_host_permissions": ["https://*/*", "http://*/*"]`. Keep default `host_permissions` minimal (`127.0.0.1:8000`, `localhost:8000`, `rawkuma.net`, `cdn.rawkuma.com`).

#### [MODIFY] [types.ts](file:///D:/OCRManga/ocrmanga-extension/src/shared/types.ts), [defaults.ts](file:///D:/OCRManga/ocrmanga-extension/src/shared/defaults.ts), [storage.ts](file:///D:/OCRManga/ocrmanga-extension/src/shared/storage.ts)
- Reorder `SUGOI_PROVIDER_PRESETS` (`sugoi_toolkit` primary, `yojet` optional legacy, `local` rollback).
- Add user comfort settings to `ExtensionSettings`:
  ```ts
  showConsole: boolean;                      // default false
  translationMode: "chapter" | "viewport";   // default "chapter"
  queueConcurrency: number;                  // 1..8, default 3
  showImageBadges: boolean;                  // default true
  showStatusHud: boolean;                    // default true
  enabledSiteOrigins: string[];              // default ["https://rawkuma.net/*"]
  allowOnlineTranslators: boolean;           // default false
  ```
- Add live telemetry types (`ChapterTabTelemetry`, `PanelStageLabel`, `SiteProbeResult`) and `formatStageLabel(rawStage)` helper mapping backend stream stages (`detection` → `"Detecting…"`, `ocr`/`textline_merge` → `"Reading OCR…"`, `translating`/`after-translating` → `"Translating…"`, `mask-generation`/`inpainting`/`rendering`/`downscaling` → `"Redrawing…"`).
- Add Port messages (`chapter_progress` client→SW, `reader_settings_update` SW→client) so changing `queueConcurrency`, `translationMode`, `showImageBadges`, or `showStatusHud` updates open tabs immediately!

---

### 4. Auto-Detect Site & CDN Resolver + Whole-Chapter Reader + Live HUD/Pills (`ocrmanga-extension`)

#### [NEW] `ocrmanga-extension/src/content/site-probe.ts`
- Lightweight read-only DOM probe (runs via `activeTab` or granted origin) returning `{ pageOriginPattern, isLikelyMangaChapter, adapterId, panelCount, detectedCdnPatterns }`.

#### [MODIFY] [panel-detector.ts](file:///D:/OCRManga/ocrmanga-extension/src/content/panel-detector.ts)
- Keep `RAWKUMA_ADAPTER` + add `GENERIC_MANGA_ADAPTER` for standard manga CMS/reader containers.
- Expand `resolveImageSourceUrl()` to handle `currentSrc`, `src`, `data-src`, `data-lazy-src`, `data-original`, `data-url`, `data-img`, `srcset`, and `<picture><source>`.
- Add `isQualifyingChapterPanel(img, { allowUnloadedLazy })` so off-screen lazy panels with valid remote image URLs can be queued immediately across the entire chapter while skipping chrome/ads/tiny icons.

#### [MODIFY] [image-fetcher.ts](file:///D:/OCRManga/ocrmanga-extension/src/background/image-fetcher.ts) & [trust-validator.ts](file:///D:/OCRManga/ocrmanga-extension/src/background/trust-validator.ts)
- Attach `missingOriginPattern` on `PERMISSION` errors (initial fetch AND redirect hops) for 1-click CDN discovery.
- Add optional `minPanelEdge: 260` check on un-measured lazy panels so small decorative images are skipped cleanly before OCR.

#### [MODIFY] [reader.ts](file:///D:/OCRManga/ocrmanga-extension/src/content/reader.ts) & [overlay-renderer.ts](file:///D:/OCRManga/ocrmanga-extension/src/content/overlay-renderer.ts)
- **Whole-Chapter Auto-Queue (`translationMode: "chapter"`, default) with Dynamic Queue Concurrency (`queueConcurrency`, 1–8, default 3):**
  - Enqueues all chapter panels in reading order (`1..N`), prioritizing panels currently in/near the viewport first and promoting newly scrolled-into-view queued panels to the front of `pendingQueue`.
  - Wires `ContentJobCallbacks.onStatus` to capture real-time `progressStage` + `queuePosition` for every active panel!
  - Sends throttled (`~300ms`) `chapter_progress` snapshots (`detected`, `queued`, `active`, `completed`, `failed`, `currentStage`, `activeItems[]`) over the Port to the Service Worker.
- **Shadow DOM Live Visual Indicators (`OverlayRenderer`):**
  1. **Per-Image Floating Stage Pills** (when `showImageBadges` is ON):
     - Single closed Shadow DOM fixed overlay host (`pointer-events: none`), positioning compact rounded frosted pills at the top-right corner (`8px` inset) of **only queued/active/failed** panels (`Queued`, `Loading…`, `Detecting…`, `Reading OCR…`, `Translating…`, `Redrawing…`), updated via `rAF` on scroll/resize.
     - Automatically removed the instant a panel completes (zero clutter over finished pages, zero site DOM layout mutation).
  2. **Concise 1-Line Bottom-Right Summary HUD** (when `showStatusHud` is ON):
     - Fixed pill (`bottom: 12px; right: 12px`, single line, `white-space: nowrap`, subtle dismiss `×`):
       - Active: `● 24 detected · 3 queued · 8 done · Translating…`
       - Done: `✓ 24/24 complete` (softly dims after 4s; hover restores full opacity)
       - Missing CDN: `⚠ New CDN detected — open OCRManga menu to allow`
  3. **Lazy-Load Safe Restore**: saves and restores original `src`, `srcset`, `sizes`, `<picture><source>`, `loading`, and `data-src` cleanly on `Terminate` or chapter navigation.

---

### 5. Service Worker, Session Controller, Popup Drawer & Full Options (`ocrmanga-extension`)

#### [MODIFY] [session-controller.ts](file:///D:/OCRManga/ocrmanga-extension/src/background/session-controller.ts) & [service-worker.ts](file:///D:/OCRManga/ocrmanga-extension/src/background/service-worker.ts)
- Remove `chrome.action.onClicked`; add explicit `startSession()` + `terminateSession()` (always available even from `OFF`/`ERROR`/`PORT_CONFLICT`).
- Update `renderActionUi()` to display compact live progress on the toolbar icon badge (`8/24` when actively translating, `ON` when idle/done, `WAIT`, `…`, `!`, `OFF`) and full live stage + counts in the hover tooltip.
- Maintain live `chapterTelemetryByTab` map (cleaned up on tab close / `Terminate`) and `discoveredMissingOrigins` set, exposed via `get_status`.
- Broadcast `reader_settings_update` to connected reader ports whenever `queueConcurrency`, `translationMode`, `showImageBadges`, or `showStatusHud` changes.
- Rename `YOJET_WAIT_ALARM_NAME` → `PROVIDER_WAIT_ALARM_NAME`; use dynamic provider label (`Sugoi-Toolkit` primary); skip Sugoi readiness wait when translator is not `"sugoi"`.

#### [NEW] `ocrmanga-extension/src/popup/popup.html` & `ocrmanga-extension/src/popup/popup.ts`
Clean, comfortable 380px Drawer with automatic 1s live refresh while open:
1. **Header + Status Banner**: `OCRManga 0.3.1` + Refresh + clear status/error banner (including foreign port-conflict app name/path if any).
2. **Primary Actions Card**: side-by-side **`Turn ON`** (primary) and **`Terminate`** (danger, always enabled) buttons + compact live status (`Phase`, `Backend/Worker PIDs`).
3. **Live Chapter Activity Card** (shown when on a chapter tab or when active):
   - 1-line summary: `24 detected · 3 queued · 8 done` + progress bar + live stage pill (`Translating…`).
4. **Site & CDN Auto-Detector Card**:
   - Displays current tab's auto-detected site + CDN origin(s) + permission status; 1-click **`Allow Site & CDNs`** button when ungranted (also triggered seamlessly on `Turn ON` if needed).
5. **Active Model & Runtime Card**:
   - Translator & Provider (`sugoi · Sugoi-Toolkit`), Model & Engine (`ct2Model · ctranslate2-4.2.1`), `ja->en · cuda`, Verification & PID (`Verified · PID 3540`), OCR & Detector (`mocr · ctd`).
6. **Quick Comfort Controls**:
   - Translator `<select>`, Scope (`Whole Chapter` / `Visible Only`), **Queue Size (`1–8`)** stepper/select, **Show Console** checkbox (default `OFF`), plus **Verify Translator** & **Open Full Settings** buttons.

#### [MODIFY] [options.html](file:///D:/OCRManga/ocrmanga-extension/src/options/options.html) & [options.ts](file:///D:/OCRManga/ocrmanga-extension/src/options/options.ts)
Full comfortable dashboard with 1s auto-refresh while active:
1. **Session, Console & Native Host**: **`Turn ON`** + **`Terminate`** buttons, **Show Console** toggle (default OFF + `"Applies on next Turn ON"` note), Backend/Worker PIDs, ownership, foreign port-conflict details.
2. **Live Activity, Chapter Progress & Queue Monitor**:
   - Mirrors **all** live indicator info: aggregate + per-tab chapter table (`Site / Tab`, `Detected`, `Queued`, `Active`, `Completed`, `Failed`, `Current Stage`), plus backend queue budget (`active_slots / max_queue_depth`, `queued_bytes / max_queued_bytes`).
3. **Live Active Model & Runtime Info**:
   - Prominent card with active translator, provider, model name, engine/version, `ja->en`, compute device, verified PID, OCR (`mocr`), detector (`ctd`), mode (`Offline` vs `Online Opt-In`), model fingerprint, installed models.
4. **Complete Sugoi Provider Configuration**:
   - Provider (`Sugoi-Toolkit` primary / `YOJET` optional / `Local CT2`), Installation Directory, Endpoint URL, Batch Size (`1–16`), Read Timeout (`1–60s`), Page Timeout (`5–150s`), Firewall/Bind Policy readout, Config Precedence & Locked Fields, `allow_unverified_wildcard_start`, external start policy line, **Save / Verify Now / Reset Defaults (Sugoi-Toolkit)**.
5. **Reading Comfort, Queue & Pipeline Settings**:
   - **Queue Concurrency (`1–8`, default `3`)**, **Translation Scope (`Whole Chapter` / `Visible Only`)**, **Show per-image stage badges** (default ON), **Show 1-line bottom-right HUD** (default ON), Detector, Detection Size, OCR, Translator, Alignment, RTL, and `Allow online translators` opt-in toggle (default OFF).
6. **Site & CDN Access (Auto-Detected + Manual)**:
   - Default origins, auto-detected/granted site & CDN list with **Revoke**, discovered-ungranted CDNs with 1-click **Allow**, and **Manual Origin Entry form** preserved.
7. **IndexedDB Cache & Session Job Ledger**.

#### [MODIFY] [ocrmanga_check.py](file:///D:/OCRManga/ocrmanga_check.py), [OCRMANGA_QUICKSTART.md](file:///D:/OCRManga/OCRMANGA_QUICKSTART.md), [package_ocrmanga.py](file:///D:/OCRManga/package_ocrmanga.py)
- Sugoi-Toolkit primary readout + optional YOJET secondary + accurate venv child PID inspection + 0.3.1 quickstart & release zip packaging.

---

## Verification Plan

### Automated Tests

1. **Extension TypeScript, Vitest & Build** (`D:\OCRManga\ocrmanga-extension`):
   ```powershell
   npm run typecheck
   npm test
   npm run build
   ```
   - `tests/manifest-and-permissions.test.ts`: `version === "0.3.1"`, `default_popup`, `activeTab`, `optional_host_permissions`, minimal `host_permissions`, no `chrome.action.onClicked`, manual origin form & `Turn ON`/`Terminate` buttons present.
   - `tests/popup-drawer.test.ts`: **Turn ON** + **Terminate** buttons, live chapter progress + stage readout, site & CDN auto-detect card + 1-click Allow, queue concurrency (`1–8`) control, console toggle (default OFF), active model/provider/PID readout, zero token forms.
   - `tests/session-controller.test.ts`: `startSession()` + `terminateSession()` (including clean reset from `ERROR`/`PORT_CONFLICT`/`OFF`), toolbar badge progress (`8/24`) & stage tooltip, `showConsole`, Sugoi-Toolkit primary copy, dynamic `enabledSiteOrigins`, non-Sugoi bypass.
   - `tests/reader-dom.test.ts`: `GENERIC_MANGA_ADAPTER`, CDN origin extraction, whole-chapter auto-queueing respecting `queueConcurrency` (1–8), viewport-first scroll promotion, real stage label mapping (`Detecting…`, `Reading OCR…`, `Translating…`, `Redrawing…`), per-image floating pill creation & auto-removal on complete, 1-line bottom-right HUD updates & dim-on-complete, and lazy-load safe DOM restore.
   - `tests/trust-and-fetcher.test.ts`: `missingOriginPattern` on initial & redirect `PERMISSION` errors, `minPanelEdge` filtering for lazy icons.
   - `tests/defaults-and-hash.test.ts`: Sugoi-Toolkit primary defaults, `queueConcurrency: 3`, `translationMode: "chapter"`, `showImageBadges: true`, `showStatusHud: true`, `showConsole: false`, `allowOnlineTranslators: false`.

2. **Python Backend & Native Host Tests** (`D:\OCRManga\manga-image-translator\.venv\Scripts\python.exe`):
   ```powershell
   D:\OCRManga\manga-image-translator\.venv\Scripts\python.exe -m unittest discover -s D:\OCRManga\manga-image-translator\test -p "test_*.py"
   D:\OCRManga\manga-image-translator\.venv\Scripts\python.exe -m unittest discover -s D:\OCRManga\native_host\tests -p "test_*.py"
   ```
   - `native_host/tests/test_native_host.py`: `pyvenv.cfg` base interpreter + `cwd`/`VIRTUAL_ENV` verification (reproduces & fixes PID `47052`/`26420` bug), foreign conflict diagnostics (`conflict_name`, `conflict_exe`, `conflict_pid`), `terminate_session` cleaning verified stub + child trees on `:8000`/`:8001`, and `show_console` boolean handling.
   - `test/test_yojet_discovery.py`, `test/test_sugoi_config_fields.py`, and *(if GT included)* `test/test_google_translator.py`.

### Manual End-to-End Verification Checklist

1. **Port 8000 Recovery & `Turn ON` / `Terminate`**: Open Drawer → click **Terminate** (clears any stale OCRManga backend/worker processes on `:8000`/`:8001`, leaving Sugoi-Toolkit `:14366` untouched) → click **Turn ON** → clean `ON` with zero false port conflict → **Terminate** cleanly closes `:8000`/`:8001` and restores original images.
2. **Whole-Chapter + Queue Size + Live Indicators**: Open a RawKuma chapter → set queue size (e.g. `3` or `5`) → click **Turn ON** → confirm:
   - Visible pages translate first, full chapter queues & completes automatically without scrolling;
   - Active panels show real stage pills (`Queued` → `Detecting…` → `Reading OCR…` → `Translating…` → `Redrawing…`) that vanish cleanly when done;
   - Bottom-right 1-line HUD shows `detected · queued · done · stage` and dims gently on completion;
   - Toolbar icon badge shows `done/total` and tooltip shows current stage;
   - Both **Drawer** and **Options** show the exact same live counts, active stage, per-tab progress, and backend queue usage in real time.
3. **Auto-Detect Site & CDN + Manual Entry**: Open a non-RawKuma manga site → Drawer auto-detects site + CDN(s) → 1-click Allow → whole chapter translates; confirm manual Add/Revoke in Options still works.
4. **Sugoi-Toolkit Primary, Full Options & Console Toggle**: Confirm Sugoi-Toolkit defaults, full Sugoi config + live model/PID readout in Drawer & Options, and `Show Console` (OFF by default, visible shared console window when toggled ON + restarted).
