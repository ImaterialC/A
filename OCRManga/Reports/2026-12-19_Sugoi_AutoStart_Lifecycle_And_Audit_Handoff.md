# OCRManga — Sugoi Auto-Start, Lifecycle Controls & Audit Handoff

Date: 2026-12-19
Plan: https://github.com/ImaterialC/A/blob/main/OCRManga/Plans/2026-12-19_Sugoi_AutoStart_Lifecycle_And_Extension_Audit_Plan.md

## Changes
- **Backend (`manga-image-translator/manga_translator/utils/sugoi_providers.py`, `manga-image-translator/server/main.py`):**
  - `verify_wildcard_port_firewall()` skips UWP/AppContainer rules (omitting `Program`/`LocalPort` in `netsh` output) that produced 23 false positives on this machine; added 60s TTL firewall cache (`_get_cached_firewall` / `_peek_cached_firewall`).
  - Replaced `OCRMANGA_ALLOW_EXTERNAL_START_FOR_TEST` opt-in gate with `is_external_lifecycle_enabled()` (default enabled unless `OCRMANGA_DISABLE_EXTERNAL_LIFECYCLE=1`).
  - Added `launched_by_ocrmanga` persistence in `sugoi_launch_state.json`, `allow_wildcard_advisory=True` on `start_service()`, and `stop_service(only_if_owned=...)` using strict verified PID + `create_time_ns` + `exe_path` termination (never calls Waitress-incompatible HTTP `"close server"`, refuses unverified port occupants with `409`).
  - Updated `GET /health/details` to use `include_firewall=False`; enabled `POST /sugoi/start`; added `POST /sugoi/stop` (409 active-job guard unless `force`/`only_if_owned`); added `POST /config/online-translators`.
- **Native host (`native_host/ocrmanga_host.py`):**
  - Added allowlisted `get_sugoi_status`, `start_sugoi`, `stop_sugoi`, and `get_recent_logs` (bounded redacted tail) plus optional `stop_sugoi_if_owned` in `handle_terminate_session()`.
- **Extension shared & background (`manifest.json`, `types.ts`, `defaults.ts`, `storage.ts`, `api-client.ts`, `native-host-client.ts`, `session-controller.ts`, `job-coordinator.ts`, `service-worker.ts`):**
  - Added `"contextMenus"`, `SugoiStopResponse`, `autoStartSugoi` (default `true`), `autoStopSugoiOnTerminate` (default `true`), `paused` (default `false`), `WorkerHealthSnapshot.alive`, and `start_sugoi`/`stop_sugoi`/`get_sugoi_status`/`get_recent_logs`/`set_paused` + `origins_updated`/`reader_paused` messages.
  - `SessionController`: auto-starts Sugoi once per session generation when `translator === "sugoi"` and `autoStartSugoi` is enabled, surfaces exact startup errors in `notice`, adds `triggerProviderRecheck()`, and adds `1s→3s→6s` native-host disconnect reconnect inside the 15s grace reaper window.
  - `JobCoordinator`: added 3s `getHealthDetails()` cache, `broadcastOriginsUpdated()`, and `broadcastReaderPaused()`.
  - `service-worker.ts`: awaited `ensureLoaded()` in `chrome.tabs.onUpdated` and removed pre-`ensureLoaded()` `session_off` disconnect in `onConnect` (B1); skipped `/health` polling when `OFF` (B6); triggered immediate provider recheck on config/Sugoi actions (B7); added standalone native-host fallback for Sugoi start/stop/status when backend is OFF; added hot-toggle online translators and `"Translate this image with OCRManga"` context menu.
- **Reader & UI (`client.ts`, `overlay-renderer.ts`, `reader.ts`, `options.html`, `options.ts`, `popup.html`, `popup.ts`, `OCRMANGA_QUICKSTART.md`):**
  - Reader: clears `failedSources` on `origins_updated` (B4); 150ms debounced `MutationObserver` ignoring self-translated attribute mutations (B8); JP↔EN peek (`Alt+O`, `Alt+Click`, HUD `EN`/`JP` toggle); clickable `"Failed ↻"` badges + HUD `Retry` + context menu single-image trigger; warm Pause/Resume.
  - Options: **Start Sugoi**, **Terminate Sugoi**, **Auto-start Sugoi**, **Also terminate OCRManga-launched Sugoi on Session Terminate**, **Pause/Resume**, redacted **View Recent Logs** panel, diffed `siteAccess`/`discoveredMissingOrigins` rendering (B5), 2s polling.
  - Popup: contextual **Start Sugoi** and **Pause/Resume**, Sugoi PID readout, `document.activeElement` input guards (B5), 2s polling.
  - Updated `OCRMANGA_QUICKSTART.md` to 0.3.1.

## Checks Performed
- `manga-image-translator/.venv/Scripts/python.exe -m py_compile manga-image-translator/manga_translator/utils/sugoi_providers.py manga-image-translator/server/main.py native_host/ocrmanga_host.py` — PASS (exit 0)
- `npm --prefix ocrmanga-extension run build` (`tsc --noEmit && vite build && vite build --config vite.content.config.ts`) — PASS (exit 0; built `popup`, `options`, `service-worker.js`, `content/reader.js`)

## Test Focus
- Sugoi auto-start on Turn ON (offline → STARTING → ON, slow 202 startup, occupied port 409 error surfacing, no duplicate spawn per generation).
- Options **Start Sugoi** / **Terminate Sugoi** both when backend is OFF (native host path) and ON (HTTP `/sugoi/start`, `/sugoi/stop`).
- `terminate_session(stop_sugoi_if_owned=true)`: stops OCRManga-launched Sugoi, leaves externally started Sugoi untouched.
- `verify_wildcard_port_firewall()`: ignores UWP AppContainer rules and caches 60s TTL; `/health/details` does not spawn `netsh`.
- MV3 SW cold-wake `ensureLoaded()` in `onConnect` and `tabs.onUpdated`, native disconnect reconnect inside 15s grace period.
- `origins_updated` clears `failedSources` and retries blocked panels; `Alt+O` / `Alt+Click` JP↔EN peek; clickable failed badge retry; right-click translate image; Pause/Resume.

## Remaining Chores
- Unverified: Python unit tests (`test_sugoi*.py`, `test_session_auth_and_shutdown.py`, `test_yojet_discovery.py`) were not run; tests expecting default `OCRMANGA_ALLOW_EXTERNAL_START_FOR_TEST` → `403 external_lifecycle_disabled` will need updating or `OCRMANGA_DISABLE_EXTERNAL_LIFECYCLE=1`.
- Unverified: Native host unit tests (`native_host/tests/test_native_host.py`) and new command coverage (`get_sugoi_status`, `start_sugoi`, `stop_sugoi`, `get_recent_logs`).
- Unverified: Extension Vitest suite (`ocrmanga-extension/tests/*.test.ts`) was not run; fixtures/settings mocks may need `autoStartSugoi`, `autoStopSugoiOnTerminate`, `paused`.
- Unverified: Live Windows + Chrome manual verification (reload `ocrmanga-extension/dist`, end-to-end Turn ON/Terminate, standalone Sugoi controls, log tail viewer, `netsh` latency check).
