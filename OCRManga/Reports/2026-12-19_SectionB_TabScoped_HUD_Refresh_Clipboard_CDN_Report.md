# OCRManga — Tab-Scoped Activation, Section B UX, Bottom HUD Refresh & Multi-Shard CDN Walkthrough

## Summary of Changes

### 1. Recommended 3-Layer Activation & Safety Model
- **New shared module [cdn-resolver.ts](file:///d:/OCRManga/ocrmanga-extension/src/shared/cdn-resolver.ts):**
  - **Built-in Non-Manga Ignore List (`DEFAULT_IGNORED_DOMAINS`):** Covers YouTube (`youtube.com`, `ytimg.com`), Discord (`discord.com`, `discordapp.com`, `discordapp.net`), Facebook (`facebook.com`, `fbcdn.net`), Instagram, X/Twitter, Reddit, Twitch, Google, GitHub, and more (plus editable custom domains in Options).
  - **Registrable Site Root (`getSiteRootDomain`):** Properly handles multi-label public suffixes (`.co.uk`, `.co.jp`, `.com.au`, etc.) and shared cloud platforms (`cloudfront.net`, `amazonaws.com`, `github.io`, `pages.dev`, `r2.dev`).
  - **Per-Domain Wildcard Validation & Collapse:** `deriveCdnPermissionPattern()` collapses sharded CDNs (`i2.nhentai.net`, `i3.nhentai.net`, `i4.nhentai.net`, `t3.nhentai.net`) into `https://*.nhentai.net/*`, while `isValidOriginMatchPattern()` strictly rejects `<all_urls>`, `https://*/*`, bare public suffixes, shared multi-tenant wildcards, IPs, and private/loopback/metadata hosts.
  - **Clipboard Image/CDN Parser (`parseClipboardCdnCandidate`):** Extracts non-ignored public image/CDN URLs cleanly (rejecting non-manga CDNs, prose, credentials, and private hosts).
- **Tab-Scoped Binding (`activeTabBindings` in [storage.ts](file:///d:/OCRManga/ocrmanga-extension/src/shared/storage.ts), [session-controller.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/session-controller.ts), [service-worker.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/service-worker.ts)):**
  - Added **"Translate This Tab" / "Stop This Tab"** (`Alt+Shift+T` command in [manifest.json](file:///d:/OCRManga/ocrmanga-extension/public/manifest.json)) bound to `(tabId, siteRoot)` in `chrome.storage.session`.
  - Turning pages on the same site stays active automatically (`nhentai.net/g/4414141/2/` → `/3/` → `/4/`). Navigating that tab to another domain (e.g. `youtube.com`) automatically unbinds and detaches; closing the tab cleans up.
  - Optional **"Always auto-translate this site"** whitelist checkbox for regular manga sites.

### 2. Fixed "Says Done But Needs Manual Refresh" + Bottom HUD Refresh & Hover Peek Pill
- **[overlay-renderer.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/overlay-renderer.ts):**
  - Replaced `requestAnimationFrame`-deferred swaps with **immediate swap** (`applyTranslatedAttrs`) so background tabs never stall before applying translated `blob:` URLs.
  - Saves and strips lazy-loader attributes (`data-src`, `data-lazy-src`, `data-original`, `data-full-url`, `data-url`, `data-img`, `data-srcset`, `<source data-srcset>`) and classes (`lazyload`, `lazyloading`, `lazy`, `lozad`) while translated; restores them cleanly on `restorePanel()`.
  - Added `reapplyStaleTranslations()`, `getAppliedState()`, and `getOriginalSourceUrl()`.
  - Upgraded the bottom-right HUD to an accessible `role="toolbar"` containing: **Refresh (`↻`, Shift+Click force re-translate)**, **Retry** (on errors), **EN/JP** toggle, **Pause/Resume (`⏸`/`▶`)**, and **Hide (`×`)**.
  - Added a **per-panel hover `EN`/`JP` peek pill** inside the closed Shadow DOM overlay for instant single-panel original comparison.
- **[reader.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/reader.ts) & [client.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/client.ts):**
  - Fixed `MutationObserver` to re-apply reverted `img.src` (capped at 5/2s loop guard) and cleanly re-enqueue SPA reused-`<img>` elements when the URL changes to a new page.
  - Added `visibilitychange` flush, HUD `onRefreshPage` + `toggle_pause` port sync, query/hash-safe `pageId` (`pathname + search + hash`), and `blob:` original-URL resolution in `translateSingleImageByUrl()`.

### 3. Section B UX, OFF-State Sugoi Controls, Context Menus & Page/Query Resolution
- **[service-worker.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/service-worker.ts):**
  - Fixed the `forceProbe` vs `includeSugoiProbe` dead-code bug so Popup & Options probe Sugoi via native host cleanly while backend is OFF (no `ERR_CONNECTION_REFUSED` error banner).
  - Registered right-click **"Allow this image's CDN in OCRManga"** (calling `chrome.permissions.request()` synchronously before any `await`) and queued right-click **"Translate this image with OCRManga"** when started from OFF.
  - Added `sendSessionOffToTab()` in [job-coordinator.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/job-coordinator.ts) so stopping one tab leaves other tabs and the backend running.
  - Added toolbar badge `PAUS` state when paused and surfaced hot-toggle errors for `allowOnlineTranslators`.
- **[popup.html](file:///d:/OCRManga/ocrmanga-extension/src/popup/popup.html) / [popup.ts](file:///d:/OCRManga/ocrmanga-extension/src/popup/popup.ts):**
  - Added **Translate This Tab / Stop This Tab**, **Always auto-translate this site**, **Clipboard CDN** 1-click banner (skipped on ignored non-manga sites), **Terminate Sugoi**, and live **Allow online (Google)** toggle.
- **[options.html](file:///d:/OCRManga/ocrmanga-extension/src/options/options.html) / [options.ts](file:///d:/OCRManga/ocrmanga-extension/src/options/options.ts):**
  - Fixed OFF-state Sugoi probing & stale Google Translate text; made **Verify / Probe Now** work while OFF.
  - Auto-loads log tails when expanding `<details>` or switching log file + added **Copy Tail** button.
  - Added **Auto-detect clipboard CDN** checkbox, **Detect from Clipboard** button, wildcard/image-URL manual origin input, and editable **Non-Manga Ignore List**.
- **[panel-detector.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/panel-detector.ts), [site-probe.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/site-probe.ts), [image-fetcher.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/image-fetcher.ts), [trust-validator.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/trust-validator.ts):**
  - Added `#image-container`/`#page-container`/`#reader`/`#viewer` etc., query/hash/direct-image URL recognition, `<link rel="prefetch|preload" as="image">` shard pre-discovery, wildcard recommendation in `assertOriginPermitted()`, and ISO-BMFF **AVIF** header recognition.

### 4. Bug Fix & Test Drift Reconciliation
- **[install_lib.py](file:///d:/OCRManga/native_host/install_lib.py):** Preserved `external_manual` backends in `stop_owned_processes()` with explicit `"left running"` message (fixes `test_emergency_stop_ignores_manual_backend`).
- Reconciled [manifest-and-permissions.test.ts](file:///d:/OCRManga/ocrmanga-extension/tests/manifest-and-permissions.test.ts), [session-controller.test.ts](file:///d:/OCRManga/ocrmanga-extension/tests/session-controller.test.ts), [job-coordinator-off.test.ts](file:///d:/OCRManga/ocrmanga-extension/tests/job-coordinator-off.test.ts), [reliability.test.ts](file:///d:/OCRManga/ocrmanga-extension/tests/reliability.test.ts), and [test_sugoi_provider_recovery.py](file:///d:/OCRManga/manga-image-translator/test/test_sugoi_provider_recovery.py).
- Added [cdn-resolver.test.ts](file:///d:/OCRManga/ocrmanga-extension/tests/cdn-resolver.test.ts) plus new tests in [reader-dom.test.ts](file:///d:/OCRManga/ocrmanga-extension/tests/reader-dom.test.ts) and [trust-and-fetcher.test.ts](file:///d:/OCRManga/ocrmanga-extension/tests/trust-and-fetcher.test.ts).

## Verification Results

| Check | Result |
|---|---|
| `npm --prefix ocrmanga-extension run build` | **PASS** (`tsc --noEmit`, `popup`, `options`, `service-worker.js`, `content/reader.js`) |
| `npm --prefix ocrmanga-extension run test` | **PASS** — 13/13 files, **72/72 tests** |
| `python -m unittest manga-image-translator\test\test_sugoi_provider_recovery.py -v` | **PASS** — **10/10 tests** |
| `python -m unittest discover -s native_host\tests -v` | **PASS** — **8/8 tests** |

## Manual Verification Needed (Windows + Chrome)
1. Reload unpacked `ocrmanga-extension/dist` in `chrome://extensions`.
2. Open YouTube/Discord/Facebook tabs while OCRManga is ON → confirm zero injection and zero clipboard nags.
3. On `https://nhentai.net/g/4414141/2/`, click **Translate This Tab** (or `Alt+Shift+T`) → confirm `https://*.nhentai.net/*` granted once and `/3/` & `/4/` (`i3`/`i4.nhentai.net`) translate automatically.
4. Test bottom HUD **Refresh (`↻`)**, **Pause/Resume**, **`EN`/`JP`**, per-panel **hover `EN`/`JP` pill**, OFF-state Popup/Options **Start & Terminate Sugoi**, live **Allow online (Google)** toggle, and auto-loading **Recent Logs + Copy**.
