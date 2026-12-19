# OCRManga — Reader Injection & Translation Fix Execution Report

- **Date:** 2026-12-19
- **Plan:** https://github.com/ImaterialC/A/blob/main/OCRManga/Plans/2026-12-19-reader-injection-translation-fix-plan.md
- **Source Repo:** `ImaterialC/OCRManga` (base `d7e30bf`, local working tree changes)

## Changes
- `ocrmanga-extension/src/background/service-worker.ts`: pass `extra?.translateImageUrl ?? null` in `chrome.scripting.executeScript({ args })` (fixes MV3 unserializable `undefined` aborting reader injection), log unexpected injection failures via `console.warn`, and await `sessionController.ensureLoaded()` in `activate_granted_tabs` and `enable_site_origin`.
- `ocrmanga-extension/src/background/session-controller.ts`: sync `JobCoordinator` immediately in `ensureLoaded()` when persisted state is `desiredOn && phase === "ON" && sessionId` and a session token exists.
- `ocrmanga-extension/src/background/job-coordinator.ts`: pass `{ allowOnlineTranslators, serverOnlineTranslators }` to `validateOfflineSugoiConfig` inside the `409 model_fingerprint_mismatch` retry path.
- `ocrmanga-extension/src/content/panel-detector.ts`: align `RAWKUMA_ADAPTER.getReaderContainers()` selectors with `site-probe.ts`.
- `ocrmanga-extension/src/popup/popup.ts`: return values from `refreshStatus()`/`scanActiveTab()`, and call `activate_granted_tabs` when `phase === "ON"` on Refresh, Scan, and initial open if a permitted chapter tab has no telemetry yet.
- `manga-image-translator/manga_translator/utils/sugoi_providers.py`: add `encoding="utf-8", errors="replace"` to both `netsh` `subprocess.run` calls.
- Added regression tests in `ocrmanga-extension/tests/session-controller.test.ts`, `ocrmanga-extension/tests/reader-dom.test.ts`, and `manga-image-translator/test/test_sugoi_provider_recovery.py`.

## Verification Results
- `npm --prefix ocrmanga-extension run build`: **PASS** (`dist/service-worker.js` verified to contain `extra?.translateImageUrl ?? null` at line 3595; `dist/content/reader.js` 64.41 kB).
- `py_compile manga-image-translator/manga_translator/utils/sugoi_providers.py`: **PASS**.
- Extension Vitest run (`npm --prefix ocrmanga-extension run test`): **56 passed, 9 failed** (8/12 test files passed). All new regression tests passed (`reader-dom.test.ts` 5/5; cold-wake `ensureLoaded()` test passed).
- Python `test_sugoi_provider_recovery.py`: **9 passed, 1 failed**. New `test_netsh_subprocess_uses_utf8_replace` passed.
- Live backend probe (`127.0.0.1:8000/health` & `/health/details`): **PASS** (`worker.alive: true`, `sugoi_provider: "sugoi_toolkit"`, `sugoi_verified: true`, `cache_identity_verified: true`, `PID 44148`).

## Pre-Existing Test Failures (Phase 1–3 Drift, Out of Scope Here)
- `tests/session-controller.test.ts` (4 failed): mock uses `closeSession` instead of `terminateSession`.
- `tests/manifest-and-permissions.test.ts` (2 failed): asserts pre-0.3.1 manifest/Options rules (`default_popup`, `optional_host_permissions`, `opt-perm-form`, `Start Sugoi`).
- `tests/reliability.test.ts` (2 failed): 3s `getHealthDetailsCached()` TTL serves cached health details across immediate in-test fingerprint/provider changes.
- `tests/job-coordinator-off.test.ts` (1 failed): `1x1` test fixture filtered by `minPanelEdge: 260`.
- `test_sugoi_provider_recovery.py::test_unverified_firewall_still_blocks_wildcard_start`: expected `412`, got `503`.

## Remaining / Manual Verification
- Reload unpacked `ocrmanga-extension/dist` in `chrome://extensions` and verify live translation, toast, panel badges, bottom-right HUD, popup `Chapter Progress`, and `Alt+O` toggle on `rawkuma.net`.
- Restart backend (`Terminate -> Turn ON`) so the live process picks up the `sugoi_providers.py` `netsh` UTF-8 fix.
- Reconcile the pre-existing Phase 1–3 test drift listed above.
