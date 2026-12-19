# OCRManga — Sugoi Auto-Start, Lifecycle Controls & Full Extension Audit Plan

## Goal Description

1. **Fix Sugoi-Toolkit not starting on Switch-ON:** Eliminate the indefinite `Waiting for Sugoi-Toolkit. Open menu to Terminate.` loop when turning OCRManga ON.
2. **Add Start & Terminate controls for Sugoi in Options** (plus contextual controls in the Popup) that work reliably—even when the main OCRManga backend is OFF—using strict process-identity verification.
3. **Fix verified bugs & architectural gaps** discovered across the MV3 service worker, native host, backend, and content reader.
4. **Propose high-impact UX upgrades** that make daily manga reading noticeably smoother.

---

## Root-Cause Investigation: Why Sugoi Doesn't Start on Switch-ON

Tracing the entire switch-ON path (`Popup/Options → service-worker.ts → session-controller.ts → ocrmanga_host.py → server/main.py → sugoi_providers.py → flaskServer.py`) revealed **four stacked blockers**:

```mermaid
flowchart TD
    A["User clicks Turn ON"] --> B["SessionController.runStartSequence()"]
    B --> C["NativeHost open_session: spawns backend :8000 & worker :8001 ONLY"]
    C --> D["recheckProviderAndActivate() polls GET /health/details"]
    D --> E{"sugoi.verified == true?"}
    E -- "No (Sugoi not running)" --> F["Sets phase=WAITING: 'Waiting for Sugoi-Toolkit. Open menu to Terminate.'"]
    F -. "Backoff 2s→4s→8s→15s→30s (NEVER calls /sugoi/start!)" .-> D

    X["Even if POST /sugoi/start were called"] --> Y["Blocker 2: server/main.py returns 403 external_lifecycle_disabled"]
    Y --> Z["Blocker 3: verify_wildcard_port_firewall() fails closed (412) on 23 UWP false-positives + existing Python rule"]
    Z --> W["Blocker 4: No /sugoi/stop endpoint; flaskServer.py uses Waitress so HTTP 'close server' crashes"]
```

### 1. Switch-ON path never invokes Sugoi startup
- In [session-controller.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/session-controller.ts#L463-L603), `runStartSequence()` calls `nativeClient.openSession()` which launches **only** `server.main` (port `8000`) and the OCR worker (port `8001`).
- It then calls `recheckProviderAndActivate()`, which **only polls `GET /health/details`** and loops in `phase = "WAITING"` forever until the user launches Sugoi externally.
- `apiClient.startSugoiService()` in [api-client.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/api-client.ts#L252-L261) is **completely unused** anywhere in the extension, and [service-worker.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/service-worker.ts) has no `start_sugoi` or `stop_sugoi` handler.

### 2. Backend `POST /sugoi/start` is hard-blocked in normal operation
- In [main.py](file:///d:/OCRManga/manga-image-translator/server/main.py#L153-L154) and [main.py](file:///d:/OCRManga/manga-image-translator/server/main.py#L440-L449), `POST /sugoi/start` checks `OCRMANGA_ALLOW_EXTERNAL_START_FOR_TEST == "1"` and otherwise returns **`HTTP 403 external_lifecycle_disabled`**.
- There is **no `POST /sugoi/stop`** (or terminate) endpoint in `server/main.py`, and no `stop_service()` method in `SugoiProviderManager`.

### 3. Windows Firewall check (`verify_wildcard_port_firewall`) ALSO blocks Sugoi-Toolkit on this machine (`HTTP 412`)
Running a read-only check against the real `C:\Tool\Sugoi-Toolkit` installation confirmed two things:
- `C:\Tool\Sugoi-Toolkit\Code\...\flaskServer.py` hardcodes `host = '0.0.0.0'` (`binds_wildcard = True`).
- `verify_wildcard_port_firewall(14366, ...)` returned `firewall_verified = False` with **24 rules**:
  - **23 false positives** from built-in Windows Store / UWP AppContainer rules (Microsoft Store, Camera, Xbox, StartMenuExperienceHost, etc.) because `netsh advfirewall` prints `Program: Any` for UWP rules that are actually scoped by `Application Package`, which `_parse_netsh_rules` / `verify_wildcard_port_firewall` ignores.
  - **1 real Private-profile rule** for `C:\Tool\Sugoi-Toolkit\Code\Power-Source\Python39\python.exe` (created automatically by Windows Firewall when Sugoi-Toolkit was previously allowed).
- Because `%LOCALAPPDATA%\OCRManga\sugoi_config.json` has `"allow_unverified_wildcard_start": false`, `start_service()` fails closed with `412 firewall_unverified` even after enabling `/sugoi/start`.

### 4. Sugoi-Toolkit termination caveat (Waitress vs Werkzeug)
- Inspecting `C:\Tool\Sugoi-Toolkit\...\flaskServer.py` showed it serves via `waitress.serve(app, host=host, port=port)`. Its `{"message": "close server"}` handler calls `request.environ.get('werkzeug.server.shutdown')`, which raises `RuntimeError('Not running with the Werkzeug Server')`.
- Therefore, **Terminate Sugoi MUST terminate the verified OS process** via `psutil` (strictly matched by `exe_path` inside the trusted root + `flaskServer.py` / `yojetServer*.py` cmdline + `create_time_ns`), never via HTTP `"close server"`.

---

## Full Audit: Bugs, Gaps & Impractical Design in the Extension

### A. Verified Bugs (High / Medium Severity)

| # | Area | Finding & Evidence | Impact |
|---|---|---|---|
| **B1** | **MV3 Service Worker** | [service-worker.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/service-worker.ts#L637-L672) checks synchronous `sessionController.getState()` without `await sessionController.ensureLoaded()` inside `chrome.tabs.onUpdated` and at the top of `chrome.runtime.onConnect`. | After Chrome suspends the idle SW (~30s), navigating to the next chapter **never injects the reader**, and a reconnecting content script is immediately sent `session_off`—**wiping all translated panels back to Japanese**. |
| **B2** | **Backend Performance (`netsh` Storm)** | [main.py](file:///d:/OCRManga/manga-image-translator/server/main.py#L257) calls `probe_status(include_firewall=True)` on every `GET /health/details`. Popup ([popup.ts](file:///d:/OCRManga/ocrmanga-extension/src/popup/popup.ts#L396)) and Options ([options.ts](file:///d:/OCRManga/ocrmanga-extension/src/options/options.ts#L733)) poll it **every 1 second**, and [job-coordinator.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/job-coordinator.ts#L563) calls it **before every panel**. | Spawns two `netsh.exe` processes every second and before every panel; causes multi-second latency spikes and eats the `1.5s` probe deadline. |
| **B3** | **Native Host Disconnect & 15s Reaper** | [session-controller.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/session-controller.ts#L708-L714) sets `phase = "WAITING"` on unexpected disconnect and **never reconnects**. Meanwhile [ocrmanga_host.py](file:///d:/OCRManga/native_host/ocrmanga_host.py#L1436-L1448) starts a **15s** grace reaper, while `RECONCILE_ALARM_NAME` runs every **60s** and doesn't call `reconcileSession()`. | Any native pipe drop or SW idle while no tab is actively streaming silently kills the backend 15s later and leaves the UI stuck in `WAITING`. |
| **B4** | **Permanent `failedSources` Blacklist** | [reader.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/reader.ts#L351) adds every failed URL (including `"Blocked CDN"` permission errors and transient Sugoi hiccups) to `this.failedSources`, and **never clears it** even after the user clicks **"Allow Site & CDNs"**. | "Allow Site & CDNs in 1 click" doesn't actually recover already-seen panels—the user must manually reload the tab. |
| **B5** | **1s Polling Breaks Inputs & Clicks** | [popup.ts](file:///d:/OCRManga/ocrmanga-extension/src/popup/popup.ts#L219-L222) overwrites `quickQueue` / selects every 1s with no dirty guard. [options.ts](file:///d:/OCRManga/ocrmanga-extension/src/options/options.ts#L355-L415) calls `replaceChildren()` on `permsListEl` and `discoveredList` every 1s. | Typing in Queue Size gets reset mid-edit; clicking Allow/Revoke/Enable Reader buttons in Options can drop clicks or lose focus every second. |
| **B6** | **OFF-State Fetch Spam** | [service-worker.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/service-worker.ts#L431-L444) calls `fetch("http://127.0.0.1:8000/health")` on every 1s `get_status` poll even when `sessionState.phase === "OFF"`. | Floods DevTools with `ERR_CONNECTION_REFUSED` errors every second while Popup or Options is open. |
| **B7** | **Stale `WAITING` After Config Change** | [service-worker.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/service-worker.ts#L506-L598) never wakes `SessionController` when the user switches translator (`sugoi → google/none`), switches provider (`sugoi_toolkit → local`), or starts/verifies Sugoi. | Session stays stuck in `WAITING` for up to 30 seconds until the next backoff tick. |
| **B8** | **Unthrottled `MutationObserver`** | [reader.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/reader.ts#L122-L134) calls `scanDocument()` synchronously on every DOM/attribute mutation—including mutations made by `OverlayRenderer` itself. | Unnecessary CPU/DOM churn on dynamic manga sites and every time a translated image swaps in. |
| **B9** | **Type & Doc Drift** | `WorkerHealthSnapshot` in [types.ts](file:///d:/OCRManga/ocrmanga-extension/src/shared/types.ts#L98-L106) declares `available?: boolean` instead of `alive?: boolean`; [OCRMANGA_QUICKSTART.md](file:///d:/OCRManga/OCRMANGA_QUICKSTART.md) still describes 0.3.0 (YOJET primary, no popup drawer). | Misleading docs and weak type checking on worker health. |

---

### B. Impracticalities & Creative UX Ideas (My Opinions)

1. **Sugoi Controls Disabled When Backend Is OFF (Impractical):**
   Currently Section 4 of Options disables Sugoi controls whenever the OCRManga backend isn't running (`!res.hasToken`). Since `native_host/ocrmanga_host.py` already runs inside `manga-image-translator/.venv`, adding `get_sugoi_status` / `start_sugoi` / `stop_sugoi` commands to the native host means **Start Sugoi, Terminate Sugoi, and Sugoi Status work at any time—whether the OCRManga backend is ON or OFF!**
2. **No Instant Original ↔ Translated Peek (Most Requested Manga-Reader Feature):**
   Right now, if OCR misreads a kanji or SFX redraw looks weird, you have to **Terminate the entire session** just to see the original Japanese panel. Since `OverlayRenderer` already stores both `originalSrc` and `appliedObjectUrl`, we can add:
   - **Hold `Alt` + click (or hover toggle pill)** on any translated panel to flip JP ↔ EN instantly.
   - **`Alt+O` keyboard shortcut** (and a small `EN / JP` toggle button inside the bottom-right HUD) to toggle the whole chapter between Translated and Original without cancelling anything.
3. **No Pause / Warm Standby Without Cold-Restarting PyTorch/CUDA:**
   Turning OFF via **Terminate** destroys the Python backend and OCR worker processes, costing 10–30s of GPU model reload time when turning back ON. Adding a **Pause / Resume** toggle (keeps backend + Sugoi warm, simply stops translating new panels/tabs until resumed) is vastly more practical when browsing between manga chapters.
4. **No Retry on Failed Panels & No Manual Single-Image Fallback:**
   Failed panels sit dead with a red `"Failed"` badge. Making failed badges clickable (plus a `"Retry failed"` button on the HUD) and adding a right-click context menu **"Translate this image with OCRManga"** solves edge-case panels that heuristics missed.
5. **Enabling Google Translate Requires Manual Terminate → Turn ON:**
   Today, toggling `"Allow online translators"` tells the user to manually Terminate and Turn ON because `OCRMANGA_ALLOW_ONLINE_TRANSLATORS` is only read from process env at spawn. Adding an authenticated runtime toggle on the backend makes switching `Sugoi ↔ Google Translate` instant.
6. **Contextual "Start Sugoi" Right in the Popup:**
   In addition to **Start Sugoi** and **Terminate Sugoi** in Options, showing a quick **Start Sugoi** button directly in the Popup whenever Sugoi is offline (plus showing Sugoi's PID alongside Backend/Worker PIDs) saves an extra trip to Full Settings.
7. **In-Options Error Log Peek (Redacted Tail):**
   When startup fails, telling the user to manually navigate to `%LOCALAPPDATA%\OCRManga\logs\sugoi-sugoi_toolkit.log` is clunky. A collapsible **"View Recent Logs"** button in Options (returning the last ~30 redacted lines from `backend.log` / `sugoi-*.log`) makes troubleshooting 1-click.

---

## User Review Required & Open Questions

> [!IMPORTANT]
> Please confirm your preferences on these three design decisions before I begin implementation:
>
> 1. **When you click the main OCRManga "Terminate" button, what should happen to Sugoi?**
>    - **Option A (Recommended):** Add a checkbox in Options — *"Also terminate Sugoi when turning OCRManga OFF"* (default **ON** when OCRManga itself launched Sugoi, **OFF** if you started Sugoi manually outside OCRManga).
>    - **Option B:** Always keep Sugoi running on main Terminate (only stop Sugoi via the dedicated **Terminate Sugoi** button in Options).
>    - **Option C:** Always terminate Sugoi on main Terminate.
>
> 2. **Wildcard `0.0.0.0` Firewall Policy for Sugoi-Toolkit:**
>    - Sugoi-Toolkit's `flaskServer.py` hardcodes `host = '0.0.0.0'`, and this PC has an existing Windows Firewall Private-profile allow rule for Sugoi's `python.exe` (plus 23 UWP false-positives we will fix).
>    - **Option A (Recommended):** Fix the UWP false-positive parser bug AND allow user-initiated **Start Sugoi** / **Auto-start on Turn ON** to launch Sugoi-Toolkit cleanly while displaying a non-blocking informational Firewall notice in Options (still enforcing trusted root, executable/script identity, and port conflict fail-closed checks).
>    - **Option B:** Keep strict fail-closed `412` blocking until the user explicitly ticks *"Allow wildcard 0.0.0.0 start"* in Options (and surface a clear 1-click prompt when blocked).
>
> 3. **Which phases do you want me to implement?**
>    - **Phase 1:** Sugoi Auto-Start on Switch-ON + Options **Start / Terminate Sugoi** (working both ON & OFF) + Popup quick Start + Firewall parser & `netsh` caching fixes.
>    - **Phase 2:** All Critical/Medium Extension Bug Fixes (**B1–B9** above: MV3 cold-wake fix, native reconnect fix, CDN recovery/`failedSources` fix, polling/DOM flicker fix, OFF-state fetch spam fix, immediate `WAITING` wakeup, debounced `MutationObserver`).
>    - **Phase 3 (Creative UX — pick any or all):**
>      - `3a`: Instant **Original ↔ Translated** toggle (`Alt+O` / HUD button / `Alt+Click` panel)
>      - `3b`: **Clickable Retry** on failed panels + HUD Retry + Right-click *"Translate this image"* context menu
>      - `3c`: **Pause / Resume** (warm standby without killing backend/GPU)
>      - `3d`: **Hot-toggle Online Translators** (no Terminate → Turn ON needed)
>      - `3e`: **Recent Logs viewer** in Options + refreshed `OCRMANGA_QUICKSTART.md`

---

## Proposed Changes

### Phase 1 — Sugoi Auto-Start on Switch-ON & Start/Terminate Lifecycle Controls

#### 1. Backend Sugoi Manager & Routes (`manga-image-translator`)

##### [MODIFY] [sugoi_providers.py](file:///d:/OCRManga/manga-image-translator/manga_translator/utils/sugoi_providers.py)
- **Fix UWP Firewall false positives & cache firewall checks:**
  - In `verify_wildcard_port_firewall()`, skip rules that have an `Application Package` / `Package Family Name` (AppContainer/UWP rules) or non-matching `Service` when `Program=Any`.
  - Add a 60-second in-memory TTL cache for firewall verification keyed by `(port, exe_path)`, invalidated on config change or explicit `test_connection()` / `start_service()`.
  - Default `include_firewall=False` in fast `/health/details` calls (returning the cached firewall state or deferred status) while running a fresh check in `/sugoi/status`, `/sugoi/test`, and `/sugoi/start`.
- **Enable managed start policy cleanly:**
  - Replace the test-only `OCRMANGA_ALLOW_EXTERNAL_START_FOR_TEST` gate with a real lifecycle policy (default enabled for authenticated loopback/extension requests, still overridable to disabled via `OCRMANGA_DISABLE_EXTERNAL_LIFECYCLE=1` if desired, and keeping existing unit tests updated cleanly).
  - Support `allow_wildcard_override` / user-approved explicit start so `Sugoi-Toolkit`'s `0.0.0.0` bind works seamlessly per user choice in Open Question #2.
  - Record `"launched_by_ocrmanga": True` in `sugoi_launch_state.json` (retained until the process exits, rather than deleting the ownership marker immediately upon `verified`, so we know whether OCRManga spawned this Sugoi PID!).
- **Add `stop_service(*, models_root, force=False)`:**
  - Rejects `provider == "local"` with clear 422 message.
  - Validates trusted location (`validate_trusted_location`).
  - Finds running process strictly via `inspect_listener_ownership()` (verified `exe_path` + `flaskServer.py` / `yojetServer*.py` cmdline + `create_time_ns`) OR booting PID via `_is_tracked_process_alive()`.
  - **Fail-closed safety:** If the port is occupied by an unverified/unrelated process (`reachable and not ownership_verified`), refuse with `409 occupied_incompatible` and never touch it.
  - Terminates verified process via `psutil.Process(pid).terminate()` (plus verified children if any), waits up to `4.0s`, escalates to `.kill()` only if identity still matches, waits for port release, clears `_verified_generations` and launch state, and returns `{ ok, stopped, already_stopped, terminated_pid, status }`.

##### [MODIFY] [main.py](file:///d:/OCRManga/manga-image-translator/server/main.py)
- Update `GET /health/details` to call `sugoi_manager.probe_status(models_root=models_root_path, include_firewall=False)` (using cached firewall info so 1s polling & per-panel checks never spawn `netsh`).
- Enable `POST /sugoi/start` for authenticated extension/loopback callers (honoring `OCRMANGA_DISABLE_EXTERNAL_LIFECYCLE=1` opt-out if set).
- Add `POST /sugoi/stop` (authenticated) calling `sugoi_manager.stop_service(models_root=models_root_path, force=body.force)`:
  - Returns `409` if active/queued translation jobs exist and `force` is false.
  - Recomputes `model_fingerprint` and returns `{ ok, stopped, already_stopped, terminated_pid, status, model_fingerprint }`.

---

#### 2. Native Host Sugoi Bridge (`native_host`)

##### [MODIFY] [ocrmanga_host.py](file:///d:/OCRManga/native_host/ocrmanga_host.py)
- Add three allowlisted commands (zero arbitrary shell/path execution — reuses `sugoi_providers.sugoi_manager` directly from `BACKEND_DIR`):
  - `get_sugoi_status`: probes current Sugoi provider status even when backend port `8000` is stopped.
  - `start_sugoi`: starts the configured trusted Sugoi provider (`sugoi_manager.start_service()`).
  - `stop_sugoi`: terminates the verified Sugoi provider process (`sugoi_manager.stop_service()`).
- Optionally accept `stop_sugoi_if_owned: bool` on `terminate_session` (depending on Open Question #1) so main Terminate can cleanly stop OCRManga-launched Sugoi in one step.

---

#### 3. Extension Background & Session Controller (`ocrmanga-extension/src/background` & `shared`)

##### [MODIFY] [types.ts](file:///d:/OCRManga/ocrmanga-extension/src/shared/types.ts) & [defaults.ts](file:///d:/OCRManga/ocrmanga-extension/src/shared/defaults.ts) & [storage.ts](file:///d:/OCRManga/ocrmanga-extension/src/shared/storage.ts)
- Add `SugoiStopResponse` interface and extend `ExtensionSettings` with `autoStartSugoi: boolean` (default `true`) and `autoStopSugoiOnTerminate: boolean` (default per Open Question #1).
- Add `TrustedRuntimeRequest` variants:
  - `{ type: "start_sugoi" }`
  - `{ type: "stop_sugoi"; force?: boolean }`
  - `{ type: "get_sugoi_status" }`
- Extend `save_runtime_prefs` to persist `autoStartSugoi` and `autoStopSugoiOnTerminate`.
- Fix `WorkerHealthSnapshot` to include `alive?: boolean`.

##### [MODIFY] [api-client.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/api-client.ts) & [native-host-client.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/native-host-client.ts)
- Add `stopSugoiService(backendUrl, token, force?)` to `BackendApiClient` (`POST /sugoi/stop`).
- Add `startSugoi()`, `stopSugoi()`, and `getSugoiStatus()` methods to `NativeHostClient` (used seamlessly when backend is OFF).

##### [MODIFY] [session-controller.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/session-controller.ts)
- **Auto-start Sugoi on Switch-ON:**
  - Inside `runStartSequence()` / `recheckProviderAndActivate()`: when `settings.config.translator.translator === "sugoi"` and `settings.autoStartSugoi` is `true` and `sugoi.provider !== "local"` and `!sugoi.verified` and `!sugoi.starting` and `!sugoi.reachable` (and we haven't already attempted auto-start for this session generation `gen`):
    - Mark auto-start attempted for `gen`.
    - Update notice to `"Starting Sugoi-Toolkit…"` (`phase: "STARTING"`).
    - Call `apiClient.startSugoiService(settings.backendUrl, token)`.
    - If `startSugoiService` succeeds (`res.ok`), re-run `recheckProviderAndActivate(gen)` immediately → transitions straight to `ON`!
    - If `res.starting` (`202`), enter `WAITING` with `"Starting Sugoi-Toolkit (loading model)…"` and short polling (`2s`).
    - If it fails (e.g., `409 occupied_incompatible`, `412 firewall_unverified`, `503 startup_exited`), store the **specific actionable error** in `notice` (e.g., `"Could not start Sugoi-Toolkit: <exact reason>"`) instead of the generic `"Waiting for Sugoi-Toolkit"`.
- Add public `triggerProviderRecheck()` so `service-worker.ts` can wake `WAITING` → `ON` (or `ON` → `WAITING`) immediately after `start_sugoi`, `stop_sugoi`, `save_config`, `save_sugoi_config`, or `test_sugoi_connection`.

##### [MODIFY] [service-worker.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/service-worker.ts)
- Implement `start_sugoi` and `stop_sugoi` handlers:
  - When backend is running (`token` present & backend reachable), call `apiClient.startSugoiService` / `apiClient.stopSugoiService`.
  - When backend is OFF, fall back cleanly to `nativeHostClient.startSugoi()` / `nativeHostClient.stopSugoi()`!
  - Immediately invoke `sessionController.triggerProviderRecheck()` after starting or stopping Sugoi.
- When backend is OFF in `get_status`, fetch lightweight Sugoi status via native host (when requested / on initial open / explicit refresh) so Options can still show whether Sugoi-Toolkit is Running or Offline and enable **Start Sugoi** / **Terminate Sugoi** accurately!

---

#### 4. Options & Popup UI (`ocrmanga-extension/src/options` & `popup`)

##### [MODIFY] [options.html](file:///d:/OCRManga/ocrmanga-extension/src/options/options.html) & [options.ts](file:///d:/OCRManga/ocrmanga-extension/src/options/options.ts)
- In **Section 4 — Sugoi Provider Configuration**:
  - Add **Start Sugoi** (`id="opt-sugoi-start-btn"`, primary/secondary button) and **Terminate Sugoi** (`id="opt-sugoi-stop-btn"`, `class="danger"`) buttons in a dedicated Sugoi Service Control bar (above or alongside the config form, clearly distinct from Save/Reset).
  - Add **Auto-start Sugoi when turning OCRManga ON** checkbox (`id="sugoi-auto-start"`, default checked) and (if approved) **Also terminate OCRManga-started Sugoi on Session Terminate** checkbox (`id="sugoi-auto-stop"`).
  - Update help copy and `External Start Policy` readout (remove outdated `"Manual startup only (OCRManga never starts/stops Sugoi-Toolkit)"`).
  - Disable Start when `provider === "local"` or already `verified` or `starting`; disable Terminate when `provider === "local"` or neither `reachable` nor `starting`; show live spinner text (`"Starting Sugoi…"` / `"Terminating Sugoi…"`).

##### [MODIFY] [popup.html](file:///d:/OCRManga/ocrmanga-extension/src/popup/popup.html) & [popup.ts](file:///d:/OCRManga/ocrmanga-extension/src/popup/popup.ts)
- Show a contextual **Start Sugoi** button when `translator === "sugoi"` and Sugoi is offline (`WAITING` or `OFF`), and show Sugoi PID in the status summary when running.

---

### Phase 2 — Critical Extension Bug Fixes (B1–B9)

1. **[service-worker.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/service-worker.ts)**
   - **B1:** Make `chrome.tabs.onUpdated` `await sessionController.ensureLoaded()` before checking `phase === "ON"`. Remove the synchronous pre-`ensureLoaded()` `session_off` disconnect in `chrome.runtime.onConnect` (let the async `ensureLoaded()` check at line 731 be the single authoritative gate).
   - **B6:** Skip `apiClient.checkHealth()` in `get_status` polling when `sessionState.phase === "OFF"` (unless explicitly triggered by the user clicking Refresh) to eliminate 1s `ERR_CONNECTION_REFUSED` console spam.
   - **B7:** Call `void sessionController.triggerProviderRecheck()` after `save_config`, `save_sugoi_config`, `reset_sugoi_config`, `test_sugoi_connection`, `start_sugoi`, and `stop_sugoi`.
   - **B4:** Broadcast `{ type: "origins_updated", grantedOrigins }` to connected reader ports inside `enable_site_origin`.
2. **[session-controller.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/session-controller.ts)**
   - **B3:** In `handleHostUnexpectedDisconnect()`, actively retry `nativeClient.reconcileSession()` at `1s`, `3s`, `6s` (well inside the 15s grace reaper window!) and restore `ON`/`WAITING` seamlessly. Also have `RECONCILE_ALARM_NAME` reconnect the native host if disconnected.
3. **[reader.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/reader.ts)**
   - **B4:** Clear `failedSources` (and re-queue `failed` panels) when `origins_updated` arrives or when `bootstrapReader()` re-scans after a permission grant.
   - **B8:** Debounce `MutationObserver` callbacks (150ms) and skip self-triggered mutations on `img[data-ocrmanga-translated="1"]`.
4. **[popup.ts](file:///d:/OCRManga/ocrmanga-extension/src/popup/popup.ts) & [options.ts](file:///d:/OCRManga/ocrmanga-extension/src/options/options.ts)**
   - **B5:** Add `document.activeElement` / dirty guards to `popup.ts` quick controls; diff `siteAccess` & `discoveredMissingOrigins` before calling `replaceChildren()` in `options.ts`; switch to `chrome.storage.onChanged`-driven updates with slower fallback polling (`2.5s` when active, paused/idle when `OFF`).
5. **[job-coordinator.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/job-coordinator.ts)**
   - Cache `getHealthDetails` for a short window (`3s`, invalidated on error or session change) so translating a 40-panel chapter doesn't hammer `/health/details` 40 extra times.

---

### Phase 3 — Creative UX Enhancements (Modular / Opt-In)

- **3a. Original ↔ Translated Instant Peek (`overlay-renderer.ts`, `reader.ts`):**
  - Track `showingOriginal` state per panel and per chapter; `Alt+Click` any panel or press `Alt+O` (or click the `EN / JP` toggle in the chapter HUD) to toggle instantly using the already-stored `originalSrc` and `appliedObjectUrl`.
- **3b. Failed-Panel Retry & Right-Click Context Menu (`overlay-renderer.ts`, `reader.ts`, `service-worker.ts`, `manifest.json`):**
  - Make `"Failed"` badges clickable (`pointer-events: auto`) to re-submit that panel; add a `"Retry"` link in the HUD when `failed > 0`; add `"contextMenus"` permission + `"Translate this image with OCRManga"` for single images.
- **3c. Pause / Resume Warm Standby (`popup.html`, `popup.ts`, `service-worker.ts`, `reader.ts`):**
  - Add a **Pause** toggle when `phase === "ON"` that pauses new auto-translations while keeping the GPU backend, worker, and Sugoi warm.
- **3d. Hot-Toggle Online Translators (`server/main.py`, `service-worker.ts`, `options.ts`):**
  - Add authenticated `POST /config/online-translators` on backend to toggle online translator allowance without restarting the backend.
- **3e. Recent Logs Viewer & Updated Docs (`ocrmanga_host.py`, `options.html`, `options.ts`, `OCRMANGA_QUICKSTART.md`):**
  - Read-only redacted tail (last 30 lines) of `backend.log` & `sugoi-*.log` via native host, shown in an expandable `<details>` box in Options; update `OCRMANGA_QUICKSTART.md` to match 0.3.x behavior.

---

## Verification Plan

### Automated Tests
1. **Python Backend Tests (`manga-image-translator`):**
   - `.\manga-image-translator\.venv\Scripts\python.exe -m unittest discover -s manga-image-translator\test -p "test_sugoi*.py" -v`
   - `.\manga-image-translator\.venv\Scripts\python.exe -m unittest manga-image-translator\test\test_session_auth_and_shutdown.py -v`
   - Add unit tests covering:
     - `SugoiProviderManager.stop_service()` (verified process kill, unverified port-occupant refusal `409`, already-stopped no-op, local provider rejection `422`).
     - `verify_wildcard_port_firewall()` ignoring UWP `Application Package` rules and caching TTL.
     - `POST /sugoi/start` & `POST /sugoi/stop` route authorization, active-job 409 guard, and model fingerprint refresh.
2. **Native Host Tests (`native_host`):**
   - `.\manga-image-translator\.venv\Scripts\python.exe -m unittest discover -s native_host\tests -v`
   - Add tests for `start_sugoi`, `stop_sugoi`, `get_sugoi_status` commands.
3. **Extension Typecheck, Build & Unit Tests (`ocrmanga-extension`):**
   - `npm --prefix ocrmanga-extension run test`
   - `npm --prefix ocrmanga-extension run build`
   - Add Vitest coverage for:
     - `SessionController` auto-starting Sugoi on switch-ON (success, slow `202` startup, failure notice surfacing, no duplicate start calls per generation).
     - `SessionController` unexpected native-host disconnect triggering active reconnect.
     - `service-worker` cold-wake `ensureLoaded()` before `onConnect` / `tabs.onUpdated`.
     - `reader` clearing `failedSources` on `origins_updated`.

### Manual End-to-End Verification (Windows + Chrome)
1. Ensure Sugoi-Toolkit (`14366`) and OCRManga backend (`8000`/`8001`) are both stopped.
2. Open **Options** while OCRManga is OFF → verify Sugoi shows `Offline`, click **Start Sugoi** → verify Sugoi launches, reaches `Verified & Ready (PID ...)`, then click **Terminate Sugoi** → verify port `14366` closes cleanly.
3. Click **Turn ON** in the Popup with Sugoi OFF → verify OCRManga starts backend + worker AND automatically starts Sugoi-Toolkit, transitioning `STARTING → ON` without getting stuck in `WAITING`.
4. Open a manga chapter on `rawkuma.net` → verify panels translate cleanly; verify no `netsh` latency spikes and no `ERR_CONNECTION_REFUSED` spam in DevTools when OFF.
5. Click **Terminate** → verify clean teardown per the selected Sugoi stop policy.
