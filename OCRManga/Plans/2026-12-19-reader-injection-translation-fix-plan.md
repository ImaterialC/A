# OCRManga — Fix Missing Reader Info & Zero Translated Content (Plan)

- **Date:** 2026-12-19
- **Source Repo:** `ImaterialC/OCRManga` (base commit `d7e30bf`, with local Phase 1–3 working tree changes)
- **Status:** Proposed Plan (source project untouched; awaiting approval)

## Goal

Restore in-page translation, chapter HUD, per-panel status badges, and popup progress telemetry when OCRManga is `ON` (observed on `rawkuma.net`, where Backend/Worker/Sugoi are verified and `Site & CDN Auto-Detect` reports 27 panels, yet zero HUD/badges appear and zero `/translate` requests reach the backend).

## Root-Cause Analysis

1. **Primary Blocker — Unserializable `undefined` in `chrome.scripting.executeScript({ args })` + Silent `catch {}`**
   - File: `ocrmanga-extension/src/background/service-worker.ts` (`injectReaderIntoTab`, L113–162).
   - Phase 3b added `extra?.translateImageUrl` to `args: [init, extra?.translateImageUrl]`.
   - On every normal activation (`activateReadersInOpenTabs`, `tabs.onUpdated`, `enable_site_origin`, `activate_granted_tabs`), `extra` is omitted, so `args[1]` is `undefined`.
   - Chrome MV3 `chrome.scripting.executeScript` rejects `undefined` as unserializable (`Error at property 'args': Error at index 1: Value is unserializable`).
   - The exception aborts before `executeScript({ files: ["content/reader.js"] })` executes, and the bare `catch {}` swallows it silently. Consequently, `content/reader.js` is never injected.
   - Confirmed by live evidence: `backend.log` shows `POST /sugoi/start` (`200 OK`), `POST /sugoi/test` (`200 OK`), zero `/translate` requests; `Site & CDN Auto-Detect` (which calls `executeScript` with no `args`) detects 27 panels; popup `Chapter Progress` card is hidden (`chapterTelemetry` empty).

2. **Secondary Bug — Cold-Wake `JobCoordinator` Sync Race**
   - Files: `ocrmanga-extension/src/background/session-controller.ts` (`ensureLoaded`, L135–141), `ocrmanga-extension/src/background/service-worker.ts` (L977–995), `ocrmanga-extension/src/background/job-coordinator.ts` (L372–383).
   - After an MV3 service-worker cold wake, `ensureLoaded()` loads `phase: "ON"` from session storage without syncing `JobCoordinator` (`sessionActive` remains `false` until `reconcileOnWake()` finishes Native Host + `/health/details`).
   - Any `translate_request` arriving during that window is rejected with `CANCELLED: "OCRManga is OFF"`, leaving panels marked failed with cleared badges.

3. **Remaining Synchronous `getState()` Calls & Popup Re-Inject Recovery**
   - `service-worker.ts` L366 (`activate_granted_tabs`) and L595 (`enable_site_origin`) still call synchronous `sessionController.getState()` instead of `await sessionController.ensureLoaded()`.
   - `popup.ts` never invokes `activate_granted_tabs` on Refresh/Scan or when an already-open permitted manga tab lacks telemetry while `phase === "ON"`.

4. **Panel Selector Parity & Fingerprint Retry Validation**
   - `panel-detector.ts` (`RAWKUMA_ADAPTER.getReaderContainers`) checks 8 selectors vs. 12 in `site-probe.ts` (missing `.container-chapter-reader`, `.page-break`, `[class*="reader"]`, `[class*="chapter"]`).
   - `job-coordinator.ts` L956 omits `{ allowOnlineTranslators, serverOnlineTranslators }` when validating config during a `409 model_fingerprint_mismatch` retry.

5. **Backend `netsh` `UnicodeDecodeError`**
   - Live `backend.log` recorded `UnicodeDecodeError` in `subprocess._readerthread` from `sugoi_providers.py` L1100–1136 (`subprocess.run(["netsh", ...], text=True)` without `errors="replace"` under `PYTHONUTF8=1`).

## Proposed Changes

1. `ocrmanga-extension/src/background/service-worker.ts`
   - Pass `extra?.translateImageUrl ?? null` in `injectReaderIntoTab` `executeScript({ args })` and type the injected `func` parameter as `string | null`.
   - Log unexpected injection errors via `console.warn` instead of silently swallowing them.
   - Use `await sessionController.ensureLoaded()` in `activate_granted_tabs` and `enable_site_origin`.
2. `ocrmanga-extension/src/background/session-controller.ts`
   - In `ensureLoaded()`, when persisted state has `desiredOn && phase === "ON" && sessionId`, load the session token and immediately call `onSyncCoordinator({ active: true, ... })` before returning.
3. `ocrmanga-extension/src/background/job-coordinator.ts`
   - Pass `{ allowOnlineTranslators, serverOnlineTranslators }` to `validateOfflineSugoiConfig` inside the 409 fingerprint-mismatch retry branch.
4. `ocrmanga-extension/src/content/panel-detector.ts`
   - Align `RAWKUMA_ADAPTER.getReaderContainers()` selectors with `site-probe.ts`.
5. `ocrmanga-extension/src/popup/popup.ts`
   - Trigger `activate_granted_tabs` when `phase === "ON"` on Refresh/Scan and on initial popup open if a permitted manga chapter tab has no active telemetry yet.
6. `manga-image-translator/manga_translator/utils/sugoi_providers.py`
   - Pass `encoding="utf-8", errors="replace"` to both `netsh` `subprocess.run` calls in `verify_wildcard_port_firewall()`.

## Verification Plan

- Build/syntax checks:
  - `npm --prefix ocrmanga-extension run build`
  - `python -m py_compile manga-image-translator/manga_translator/utils/sugoi_providers.py`
- Pending / follow-up tests (separate testing pass unless `[ALLOW_FULL]`):
  - Regression unit tests for `injectReaderIntoTab` serializable `args` and cold-wake `ensureLoaded()` coordinator sync.
  - `npm --prefix ocrmanga-extension run test`
  - `python -m unittest manga-image-translator/test/test_sugoi_provider_recovery.py -v`
- Manual Chrome verification:
  - Reload unpacked `ocrmanga-extension/dist`, open a `rawkuma.net` chapter with OCRManga `ON`, confirm toast + panel badges + bottom-right HUD + popup `Chapter Progress` + `/translate` traffic in `backend.log` + translated panels + `Alt+O` JP/EN toggle.
