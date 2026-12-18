# OCRManga 0.3.1 — Core Implementation Report

- **Plan:** https://github.com/ImaterialC/A/blob/main/OCRManga/Plans/OCR-05P-M3.1_0.3.1_Implementation_Plan.md
- **Date:** 2026-12-19
- **Status:** Core implementation complete and built (`ocrmanga-extension/dist`); ready for testing & chores.

## Changes

### Native Host & Process Lifecycle (Windows Venv Bug Fix + Terminate + Console Toggle)
- [ocrmanga_host.py](file:///D:/OCRManga/native_host/ocrmanga_host.py):
  - Fixed `"Port 8000 is occupied by another program"` root cause: added `expected_backend_pythons()` (reads `.venv/pyvenv.cfg` base interpreter alongside `.venv/Scripts/python.exe`) and `_has_venv_ownership_proof()` (`cwd`, `VIRTUAL_ENV`, or parent stub exe) inside `_is_verified_ocrmanga_identity()` and `inspect_port_listener(port, role)`.
  - Added rich conflict diagnostics (`pid`, `process_name`, `exe_path`) when a genuinely foreign app occupies port `8000`.
  - Tracked both launcher stub and real listening PIDs (`backend_launcher_pid`, `backend_pid`, `worker_launcher_pid`, `worker_pid`) and added `_cleanup_failed_spawn()` so failed startups leave zero orphaned Python processes.
  - Added `_terminate_verified_tree()` and allowlisted `terminate_session` command (terminates session-owned + any verified OCRManga orphan on ports `8000`/`8001` without ever touching non-OCRManga apps).
  - Added strictly validated boolean `show_console` (`False` default → `CREATE_NO_WINDOW` + rotating `backend.log`; `True` → `CREATE_NEW_CONSOLE` + `--show-console`) and `allow_online_translators` (`OCRMANGA_ALLOW_ONLINE_TRANSLATORS=1`) to `open_session`.
- [install_lib.py](file:///D:/OCRManga/native_host/install_lib.py): delegated `stop_owned_processes()` to `ocrmanga_host.handle_terminate_session({})`.
- [instance.py](file:///D:/OCRManga/manga-image-translator/server/instance.py): updated `WorkerSupervisor.current_worker_identity()` to resolve real Python child under `venvlauncher.exe`, and updated `shutdown_worker()` / `_confirm_terminated()` to terminate verified child process trees cleanly.
- [args.py](file:///D:/OCRManga/manga-image-translator/server/args.py): added `--show-console` flag.

### Backend Defaults, Config API, & Opt-In Google Translate (GT)
- [sugoi_providers.py](file:///D:/OCRManga/manga-image-translator/manga_translator/utils/sugoi_providers.py): removed v1→YOJET auto-migration, reverted default/fallback provider to `sugoi_toolkit`, and exposed `batch_size`, `read_timeout_s`, `page_timeout_s`, and `external_start_enabled` in all `probe_status()` return paths.
- [main.py](file:///D:/OCRManga/manga-image-translator/server/main.py): reverted `reset_defaults` to `sugoi_toolkit` (`C:\Tool\Sugoi-Toolkit`, `http://127.0.0.1:14366`); extended `SugoiConfigUpdateRequest` with clamped `batch_size` (`1..16`), `read_timeout_s` (`1..60`), `page_timeout_s` (`5..150`); exposed `online_translators_enabled` / `online_translators` in `/health/details`; passed shared console through to worker when `--show-console` is set; updated policy message.
- [request_extraction.py](file:///D:/OCRManga/manga-image-translator/server/request_extraction.py): added `is_online_translators_allowed()` / `get_online_translators()` (always blocked when `--offline-only` is set) and updated `validate_offline_config()`.
- [config.py](file:///D:/OCRManga/manga-image-translator/manga_translator/config.py), [`__init__.py`](file:///D:/OCRManga/manga-image-translator/manga_translator/translators/__init__.py), [google.py](file:///D:/OCRManga/manga-image-translator/manga_translator/translators/google.py): added `Translator.google`, replaced legacy `googletrans`/`h2`/`httpcore`-monkeypatch implementation with clean async `httpx` GTX implementation (batching + line-count mismatch fallback + async retry backoff; zero new pip dependencies).
- [ocrmanga_check.py](file:///D:/OCRManga/ocrmanga_check.py): reports Sugoi-Toolkit (`User-Settings.json`) primarily, YOJET optionally, and active `sugoi_config.json`.

### Extension Manifest, Shared Settings, Auto-Detect Site/CDN, Whole-Chapter Reader, & Live HUD
- [manifest.json](file:///D:/OCRManga/ocrmanga-extension/public/manifest.json), [package.json](file:///D:/OCRManga/ocrmanga-extension/package.json), [vite.config.ts](file:///D:/OCRManga/ocrmanga-extension/vite.config.ts): bumped to `0.3.1`, restored `action.default_popup` (`popup/popup.html`) and `popup/popup` Vite entry, added `activeTab` + `optional_host_permissions` (`https://*/*`, `http://*/*`) while keeping default `host_permissions` minimal.
- [types.ts](file:///D:/OCRManga/ocrmanga-extension/src/shared/types.ts), [defaults.ts](file:///D:/OCRManga/ocrmanga-extension/src/shared/defaults.ts), [storage.ts](file:///D:/OCRManga/ocrmanga-extension/src/shared/storage.ts), [ui.css](file:///D:/OCRManga/ocrmanga-extension/src/shared/ui.css): reordered `SUGOI_PROVIDER_PRESETS` (`sugoi_toolkit` primary), added `showConsole` (`false`), `translationMode` (`"chapter"`), `queueConcurrency` (`3`, clamped `1..8`), `showImageBadges` (`true`), `showStatusHud` (`true`), `enabledSiteOrigins` (`["https://rawkuma.net/*"]`), `allowOnlineTranslators` (`false`), `formatStageLabel()`, `getProviderDisplayLabel()`, telemetry types, and `missingOriginPattern` on `StructuredError`.
- [site-probe.ts](file:///D:/OCRManga/ocrmanga-extension/src/content/site-probe.ts) *(new)*: self-contained `probeMangaTabDom()` injected via `chrome.scripting.executeScript({ func })` for zero-upfront-access site & CDN auto-detection.
- [panel-detector.ts](file:///D:/OCRManga/ocrmanga-extension/src/content/panel-detector.ts): added `GENERIC_MANGA_ADAPTER`, expanded lazy-load URL resolution (`data-url`, `data-img`, `srcset`, `<picture><source>`), and added `isQualifyingChapterPanel(img, { allowUnloadedLazy })`.
- [trust-validator.ts](file:///D:/OCRManga/ocrmanga-extension/src/background/trust-validator.ts) & [image-fetcher.ts](file:///D:/OCRManga/ocrmanga-extension/src/background/image-fetcher.ts): surface `missingOriginPattern` on initial & redirect `PERMISSION` errors and added optional `minPanelEdge` filtering for lazy-loaded non-panel icons.
- [client.ts](file:///D:/OCRManga/ocrmanga-extension/src/content/client.ts), [overlay-renderer.ts](file:///D:/OCRManga/ocrmanga-extension/src/content/overlay-renderer.ts), [reader.ts](file:///D:/OCRManga/ocrmanga-extension/src/content/reader.ts):
  - Whole-chapter auto-queueing (default) with live configurable `queueConcurrency` (`1–8`) and viewport-first scroll promotion.
  - Real backend stage tracking (`onStatus` → `Queued`, `Loading…`, `Detecting…`, `Reading OCR…`, `Translating…`, `Redrawing…`).
  - Single closed Shadow DOM fixed overlay hosting non-intrusive per-image floating stage pills (auto-removed when complete) and concise 1-line bottom-right HUD (`detected · queued · done · stage`, dismiss `×`, softly dims when complete).
  - Lazy-load safe attribute save/restore (`loading`, `data-src`, `srcset`, `sizes`, `<picture><source>`).
- [native-host-client.ts](file:///D:/OCRManga/ocrmanga-extension/src/background/native-host-client.ts), [job-coordinator.ts](file:///D:/OCRManga/ocrmanga-extension/src/background/job-coordinator.ts), [session-controller.ts](file:///D:/OCRManga/ocrmanga-extension/src/background/session-controller.ts), [service-worker.ts](file:///D:/OCRManga/ocrmanga-extension/src/background/service-worker.ts):
  - Removed `chrome.action.onClicked`; added explicit `startSession()` + `terminateSession()` (always available).
  - Added toolbar icon progress badge (`8/24` / `%` while active, `ON` when idle/done) + live stage tooltip.
  - Wired `chapterTelemetryByTab`, `discoveredMissingOrigins`, `reader_settings_update` live broadcast, dynamic provider wait labels (`Sugoi-Toolkit` primary), and non-Sugoi readiness bypass.
- [popup.html](file:///D:/OCRManga/ocrmanga-extension/src/popup/popup.html) & [popup.ts](file:///D:/OCRManga/ocrmanga-extension/src/popup/popup.ts) *(new)*: compact 380px drawer with `Turn ON` + `Terminate`, live chapter progress/stage card, auto-detect site & CDN card with 1-click Allow, active model/provider/device/PID readout, quick translator/scope/queue-size/console controls, and 1s live polling.
- [options.html](file:///D:/OCRManga/ocrmanga-extension/src/options/options.html) & [options.ts](file:///D:/OCRManga/ocrmanga-extension/src/options/options.ts): full 7-section dashboard mirroring all live chapter/tab/queue telemetry, complete Sugoi configuration (`batch_size`, timeouts, firewall/bind policy, precedence/locked fields, `allow_unverified_wildcard_start`), comfort toggles, opt-in online translator gate, auto-detected + manual site/CDN origin management, and cache/ledger monitor.

## Verification Status
- **Completed (syntax/build only):**
  - `npm run build` in `D:\OCRManga\ocrmanga-extension` (`tsc --noEmit && vite build && vite build --config vite.content.config.ts`) — **exit 0** (`popup/popup.{html,js}`, `options/options.{html,js}`, `service-worker.js`, `content/reader.js` built).
  - `py_compile` across all 11 modified Python files — **exit 0**.
- **Unverified:**
  - Automated test suites (Vitest & Python unittest) were not updated or executed.
  - Live end-to-end Chrome + Native Host + Sugoi-Toolkit (`:14366`) + RawKuma / secondary manga site testing was not run.
  - Release zip packaging (`package_ocrmanga.py`) and `OCRMANGA_QUICKSTART.md` were not updated yet.

## Test Focus
- Windows venv PID verification & `terminate_session` cleaning real Python312 child trees on ports `8000`/`8001` without killing foreign programs or Sugoi-Toolkit.
- Foreign port `8000` conflict reporting exact process name, PID, and exe path.
- `show_console=False` (`CREATE_NO_WINDOW` + `backend.log`) vs `show_console=True` (`CREATE_NEW_CONSOLE` + `--show-console`).
- Legacy v1 `sugoi_toolkit` config staying `sugoi_toolkit` (never auto-migrating to `yojet`), and `/sugoi/config` clamping `batch_size`, `read_timeout_s`, `page_timeout_s`.
- Opt-in `GoogleTranslator` (`httpx` GTX) batching, line-mismatch fallback, and strict blocking under `--offline-only` / default `allowOnlineTranslators=false`.
- Drawer opening on icon click, `Turn ON` + `Terminate` buttons, auto-detect site & CDN 1-click grant + manual Options form, whole-chapter auto-queueing with `queueConcurrency` (`1–8`), viewport-first promotion, per-image floating stage pills auto-removal, 1-line bottom-right HUD dim-on-complete, and live mirrored telemetry in Options.

## Remaining Chores
- Update & run Vitest suite (`manifest-and-permissions.test.ts`, `session-controller.test.ts`, `reader-dom.test.ts`, `trust-and-fetcher.test.ts`, `defaults-and-hash.test.ts`, new `popup-drawer.test.ts`).
- Update & run Python unittest suites (`test_native_host.py`, `test_yojet_discovery.py`, new `test_sugoi_config_fields.py`, new `test_google_translator.py`).
- Update `OCRMANGA_QUICKSTART.md` and `package_ocrmanga.py` for `0.3.1` and rebuild release zip + `SHA256SUMS.txt`.
- Run live manual smoke test in Chrome after clicking Reload on `ocrmanga-extension\dist`.
