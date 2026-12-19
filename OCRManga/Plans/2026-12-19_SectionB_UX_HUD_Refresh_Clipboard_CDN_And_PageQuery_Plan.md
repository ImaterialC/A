# OCRManga — Complete Section B UX, Bottom HUD Refresh, Clipboard CDN Auto-Detect & Multi-Shard CDN / Page-Query Resolution Plan

## Goal Description

This plan addresses four user-reported gaps in OCRManga `0.3.1`:

1. **Finish & fix all Section B UX features** from the previous audit plan ([implementation_plan.md](file:///c:/Users/Cornelia/.gemini/antigravity/brain/638d2f3b-2690-4fa3-b56c-88ee26b7bb30/implementation_plan.md#L71-L89)) that are either still missing or silently broken in real use.
2. **Fix why translations don't show up until manual refresh AND add a Refresh (`↻`) button to the bottom-right HUD** so translations appear immediately and can be re-applied/re-scanned in 1 click without reloading the browser tab.
3. **Auto-detect CDN origins from the clipboard** so when the user right-clicks an image and clicks **"Copy image address"**, OCRManga assumes it is a CDN image link and stages/grants its CDN origin cleanly (plus a direct 1-click **"Allow this image's CDN"** image context menu).
4. **Upgrade CDN & page/query resolution** so sharded CDNs like `https://i2.nhentai.net/galleries/4414141/2.webp`, `https://i3.nhentai.net/galleries/4414141/3.webp`, and `https://i4.nhentai.net/galleries/4414141/4.webp` resolve once via safe subdomain wildcard patterns (`https://*.nhentai.net/*`), and single-page / query-string / hash-paginated / direct-image manga readers are reliably detected and translated.

---

## Root-Cause Investigation Summary

### 1. Why Section B Felt Unfinished or Broken in Practice

Auditing the live codebase (`ocrmanga-extension/src`, `native_host/ocrmanga_host.py`, `manga-image-translator/server/main.py`) against every item in Section B revealed concrete bugs and unbuilt pieces:

| Section B Item | Current State | Verified Gap / Bug |
|---|---|---|
| **B.1 — Sugoi controls work when backend is OFF** | Native host `get_sugoi_status` / `start_sugoi` / `stop_sugoi` exist. | **Dead-code bug in [service-worker.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/service-worker.ts#L638-L681):** [popup.ts](file:///d:/OCRManga/ocrmanga-extension/src/popup/popup.ts#L260) and [options.ts](file:///d:/OCRManga/ocrmanga-extension/src/options/options.ts#L504) send `{ forceProbe: true, includeSugoiProbe: true }` on open and Refresh. Because `forceProbe: true` forces `shouldProbeBackend = true`, the `if (shouldProbeBackend)` branch runs (`fetch 127.0.0.1:8000/health` → `ERR_CONNECTION_REFUSED`), and `else if (req.includeSugoiProbe)` **never executes**. While OFF, Sugoi status stays blank (`"Click Refresh Status to probe Sugoi"`) and Popup shows an error banner. Also, Popup lacks **Terminate Sugoi**, and Options disables **Verify Now** when OFF. |
| **B.2 — Instant Original ↔ Translated Peek** | `Alt+O`, `Alt+Click`, and HUD `EN`/`JP` exist. | **Missing per-panel hover toggle pill** promised in B.2 (`Alt+Click` is invisible/undiscoverable). |
| **B.3 — Pause / Resume Warm Standby** | Exists in Popup & Options only. | Not reachable from the in-page bottom HUD; Popup banner & toolbar badge do not clearly display `PAUSED` state while `phase === "ON"`. |
| **B.4 — Retry Failed & Right-Click Translate Image** | Exists in [service-worker.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/service-worker.ts#L874-L890) & [reader.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/reader.ts#L184-L210). | 1) If session is OFF, right-click calls `startSession()` and **drops `info.srcUrl`** instead of translating once ready.<br>2) `injectReaderIntoTab` silently aborts if the page origin isn't pre-granted even though `contextMenus.onClicked` grants temporary `activeTab` access.<br>3) Right-clicking an already-translated `blob:` image cannot resolve back to its original URL. |
| **B.5 — Hot-Toggle Online Translators** | `POST /config/online-translators` exists. | [options.ts](file:///d:/OCRManga/ocrmanga-extension/src/options/options.ts#L250) still displays stale `"Restart backend via Terminate → Turn ON"`; Popup has no quick toggle to enable Google Translate without navigating to Options. |
| **B.6 — Contextual Sugoi Controls in Popup** | `Start Sugoi` button exists. | Broken while OFF due to B.1's `forceProbe` bug; no **Terminate Sugoi** button in Popup when Sugoi is running. |
| **B.7 — In-Options Recent Logs Viewer** | `<details id="opt-logs-details">` exists. | Doesn't auto-load on expand or dropdown change; has no **Copy** button. |

---

### 2. Why It Says "Done" But You Need Manual Refresh to See Translation

Tracing [reader.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/reader.ts) and [overlay-renderer.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/overlay-renderer.ts) uncovered **four stacked causes**:

```mermaid
flowchart TD
    A["Translation finishes (bytes received)"] --> B["status = 'translated' · HUD shows ✓ complete"]
    A --> C["OverlayRenderer.applyTranslation()"]
    C --> D["Bug 1: Uses requestAnimationFrame (frozen in background tabs!)"]
    C --> E["Bug 2: Leaves data-src / data-lazy-src / class=lazyload intact"]
    E --> F["User scrolls -> site lazy-loader overwrites img.src back to JP original"]
    F --> G["Bug 3: MutationObserver skips ALL attr changes when dataset.ocrmangaTranslated is set!"]
    H["SPA / paginated next-page reuses same img element"] --> G
    G --> I["Panel shows JP original while HUD says ✓ complete until user hits F5"]
```

1. **Lazy-loader overwrite:** In whole-chapter mode, off-screen images translate before scrolling. `applyTranslation()` sets `img.src = blob:...` but leaves `data-src`, `data-lazy-src`, `data-original`, `data-srcset`, `<source data-srcset>`, and `class="lazyload"` intact. Scrolling triggers the site's lazy-loader, overwriting `img.src` back to the Japanese original.
2. **Broken `MutationObserver` guard:** [reader.ts:L261](file:///d:/OCRManga/ocrmanga-extension/src/content/reader.ts#L260-L262) blindly returns `false` whenever `img.dataset.ocrmangaTranslated` is set. So when site JS overwrites `img.src` back to Japanese—OR when a paginated/SPA reader reuses the same `<img>` element for page 2—OCRManga ignores it completely.
3. **Background-tab `rAF` stall:** [overlay-renderer.ts:L502](file:///d:/OCRManga/ocrmanga-extension/src/content/overlay-renderer.ts#L502-L515) defers `img.src = objectUrl` into `requestAnimationFrame`, which Chrome throttles/pauses in background tabs even while HUD telemetry marks the chapter complete.
4. **No bottom HUD Refresh button:** [overlay-renderer.ts:L180](file:///d:/OCRManga/ocrmanga-extension/src/content/overlay-renderer.ts#L180) only renders `dot, text, retryBtn, toggleBtn, closeBtn`—there is no in-page Refresh (`↻`) button to re-apply swapped blobs or re-scan newly loaded images without reloading the entire browser tab.

---

### 3. Why `i2/i3/i4.nhentai.net` & Paginated / Query URLs Fail Today

1. **Exact-host-only regex rejects wildcards:** Five separate checks (`service-worker.ts` ×2, `popup.ts`, `trust-validator.ts`, `options.ts`) enforce `/^https?:\/\/[^/*]+\/\*$/`, rejecting `https://*.nhentai.net/*`. Every new shard (`i2`, `i3`, `i4`, `i5`, `i7`) triggers a fresh `"Blocked CDN"` error.
2. **Single-page & query-URL detection gaps:**
   - [site-probe.ts:L180-L181](file:///d:/OCRManga/ocrmanga-extension/src/content/site-probe.ts#L176-L182) only checks `pathname` (ignoring query strings like `?page=2`, `?ch=10`), does not include `#image-container` / `#page-container` / `#img` in container selectors, and requires `panelCount >= 2` when no explicit container matched—so 1-panel-per-page readers like `nhentai.net/g/4414141/2/` or direct `.webp` image tabs report `isLikelyMangaChapter: false`.
   - [reader.ts:L454](file:///d:/OCRManga/ocrmanga-extension/src/content/reader.ts#L454) and [reader.ts:L586](file:///d:/OCRManga/ocrmanga-extension/src/content/reader.ts#L586) set `pageId` from `location.pathname` only, dropping `location.search` and `location.hash` and causing collisions on query/hash-paginated readers.
   - [image-fetcher.ts:L52-L171](file:///d:/OCRManga/ocrmanga-extension/src/background/image-fetcher.ts#L52-L171) does not recognize AVIF (`ftypavif`/`ftypavis`) image headers.

---

## User Review Required & Open Questions

> [!IMPORTANT]
> Chrome Manifest V3 enforces a strict security boundary: **`chrome.permissions.request()` can ONLY run inside a direct user gesture (click)** — no extension can silently grant itself new host permissions in the background on a clipboard copy without at least one click.
>
> Please confirm your preference on these two points before implementation:
>
> 1. **Clipboard CDN Approval Flow:**
>    - **Option A (Recommended — Zero-Nag + Least-Privilege Wildcards):**
>      - Add `"clipboardRead"` permission so opening the **Popup** or **Options** silently reads any copied image URL from your clipboard (e.g. `https://i2.nhentai.net/galleries/4414141/2.webp`), automatically collapses sharded hosts to `https://*.nhentai.net/*`, stages it as a highlighted **Clipboard CDN** item, and grants it in **1 click** (also included in **"Allow Site & CDNs"**).
>      - **PLUS** add a right-click image menu **"Allow this image's CDN in OCRManga"** so you can right-click an image and grant `https://*.nhentai.net/*` in **1 single click** without even copying or opening the Popup!
>    - **Option B (Optional "Allow All Manga CDNs" Switch):**
>      - Same as Option A, **plus** an optional opt-in button in Options (**"Allow all HTTPS image CDNs"** → requests `https://*/*` once) so once enabled, any future CDN (including copied clipboard links) works with zero extra prompts.
>
> 2. **Pre-Existing Test Drift Cleanup:**
>    - **Option A (Recommended):** Also reconcile the 9 pre-existing Vitest failures (`manifest-and-permissions.test.ts`, `session-controller.test.ts`, `reliability.test.ts`, `job-coordinator-off.test.ts`) and 1 Python test (`test_unverified_firewall_still_blocks_wildcard_start`) so the full test suite passes cleanly alongside our new regression tests.
>    - **Option B:** Add new tests for this plan only and leave pre-existing test drift untouched.

---

## Proposed Changes

### Component 1 — Shared CDN, Wildcard Pattern & Clipboard URL Resolver

#### [NEW] [cdn-resolver.ts](file:///d:/OCRManga/ocrmanga-extension/src/shared/cdn-resolver.ts)
Create a pure, well-tested module used by background, popup, options, and content scripts:
- `isValidOriginMatchPattern(pattern: string): boolean`
  - Accepts exact origins (`https://example.com/*`) and safe single-label subdomain wildcards (`https://*.nhentai.net/*`).
  - Strictly rejects `*://*/*`, `https://*/*`, `http://*/*`, bare TLDs/public suffixes (`https://*.com/*`, `https://*.co.uk/*`, `https://*.amazonaws.com/*`, `https://*.cloudfront.net/*`, `https://*.github.io/*`, `https://*.pages.dev/*`, `https://*.r2.dev/*`, `https://*.b-cdn.net/*`, etc.), IP literals, and private/loopback/metadata hosts (reusing `isPrivateOrReservedHost`).
- `deriveCdnPermissionPattern(rawUrlOrUrl: string | URL): { exactPattern: string; recommendedPattern: string; isWildcard: boolean }`
  - For sharded/CDN subdomains under a non-shared registrable domain (e.g., `i2.nhentai.net`, `i3.nhentai.net`, `i4.nhentai.net`, `s1.mangadex.org`, `cdn2.rawkuma.com`, `img4.site.net`, `uploads.mangadex.org`, `t3.nhentai.net`), returns:
    - `exactPattern`: `"https://i2.nhentai.net/*"`
    - `recommendedPattern`: `"https://*.nhentai.net/*"`
    - `isWildcard`: `true`
  - For shared multi-tenant hosts (e.g., `d1234.cloudfront.net`, `foo.github.io`, `bucket.s3.amazonaws.com`), keeps `recommendedPattern === exactPattern` (`isWildcard: false`).
- `parseClipboardCdnCandidate(rawText: string): { sourceUrl: string; exactPattern: string; recommendedPattern: string; host: string; previewPath: string } | null`
  - Validates trimmed text (single line, ≤ 2048 chars, valid public `http:`/`https:` URL with no credentials or private host).
  - Recognizes image/CDN links by:
    - Image extension in pathname or common image-proxy query params (`.webp`, `.jpg`, `.jpeg`, `.png`, `.gif`, `.avif`, `.bmp`, `.jfif`, `?format=webp`, `?ext=jpg`, etc.), OR
    - Manga/CDN path segments (`/galleries/`, `/gallery/`, `/chapters/`, `/manga/`, `/uploads/`, `/media/`, `/images/`, `/img/`, `/data/`, `/cdn/`), OR
    - Sharded image subdomain prefix (`i1.`, `i2.`, `cdn.`, `img.`, `s1.`, etc.).
- `originPatternMatchesUrl(pattern: string, url: URL): boolean`
  - Matches both exact patterns (`https://rawkuma.net/*`) and wildcard subdomain patterns (`https://*.nhentai.net/*` matches `nhentai.net`, `www.nhentai.net`, `i2.nhentai.net`, `i3.nhentai.net`, `i4.nhentai.net`).

---

### Component 2 — Manifest, Trust Validator, Image Fetcher & Service Worker

#### [MODIFY] [manifest.json](file:///d:/OCRManga/ocrmanga-extension/public/manifest.json)
- Add `"clipboardRead"` to `"permissions"` so Popup & Options can read copied image links silently without browser prompts.

#### [MODIFY] [trust-validator.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/trust-validator.ts)
- Update `assertOriginPermitted()`:
  - Keep checking `checker.contains([exactPattern])` (Chrome automatically returns `true` when a matching wildcard like `https://*.nhentai.net/*` is granted).
  - When missing, populate `missingOriginPattern` with `deriveCdnPermissionPattern(url).recommendedPattern` (e.g., `https://*.nhentai.net/*`) so granting once covers all shards (`i1`–`i9`).

#### [MODIFY] [image-fetcher.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/image-fetcher.ts)
- Extend `inspectImageHeader()` to recognize ISO-BMFF **AVIF** (`ftypavif` / `ftypavis` / `ftypmif1`) containers so modern manga CDNs serving AVIF decode cleanly via `createImageBitmap` without failing header validation.

#### [MODIFY] [session-controller.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/session-controller.ts)
- Update `isSupportedReaderUrl()` to use `originPatternMatchesUrl()` so wildcard patterns (e.g. `https://*.nhentai.net/*`) automatically match reader pages cleanly.
- Reflect `paused` state in `renderActionUi()` (badge `"PAUS"`, muted amber/slate `#64748b`, title `"OCRManga PAUSED — Backend warm (Click to resume)"`).
- On transition into `phase === "ON"`, invoke an `onSessionReady` hook so any pending right-click `"Translate this image"` request queued while OFF executes immediately.

#### [MODIFY] [service-worker.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/service-worker.ts)
1. **Fix B.1 `forceProbe` vs `includeSugoiProbe` dead-code bug:**
   - Only probe backend `/health` when `sessionState.phase !== "OFF" || sessionState.desiredOn` (or explicit `forceBackendProbe`).
   - Whenever backend is OFF (or `/health` fails while `includeSugoiProbe` is true), probe Sugoi via `nativeHostClient.getSugoiStatus(true)` and return `sugoiStatusStandalone` cleanly with `ok: true` (no false red error banner when OFF!).
2. **Support wildcard patterns everywhere:**
   - Replace `/^https?:\/\/[^/*]+\/\*$/` with `isValidOriginMatchPattern()` in `onMissingOrigin`, `enable_site_origin`, and `remove_site_origin`.
   - When `enable_site_origin` grants a wildcard like `https://*.nhentai.net/*`, prune any narrower `discoveredMissingOrigins` entries covered by that wildcard (e.g., `https://i2.nhentai.net/*`).
3. **Fix B.4 right-click context menus + add 1-click CDN allow:**
   - Register two `"image"` context menu items in `ensureContextMenu()`:
     - `ocrmanga-translate-image`: **"Translate this image with OCRManga"**
     - `ocrmanga-allow-image-cdn`: **"Allow this image's CDN in OCRManga"**
   - In `chrome.contextMenus.onClicked`:
     - For `ocrmanga-allow-image-cdn`: synchronously validate `info.srcUrl`, derive `recommendedPattern` (`https://*.nhentai.net/*`), and call `chrome.permissions.request({ origins: [recommendedPattern] })` **before any `await`** (preserving the user gesture per MV3 rules!), then register via `enable_site_origin`, broadcast `origins_updated`, and inject a brief confirmation toast into the tab!
     - For `ocrmanga-translate-image`: if `phase !== "ON"`, store `{ tabId, tabUrl, srcUrl }` in `chrome.storage.session`, call `sessionController.startSession()`, and trigger injection automatically as soon as `phase === "ON"`. When `force: true`, do not silently skip injection if the site isn't in `enabledSiteOrigins` (rely on `activeTab` gesture permission when available, and surface a clear toast if CDN permission is missing).
4. **Broadcast `paused` change to toolbar badge & return `ok` status on hot-toggle online translators:**
   - In `save_runtime_prefs` for `allowOnlineTranslators`, surface any backend error cleanly instead of swallowing it silently, and refresh `healthDetails`.

---

### Component 3 — Content Reader, Self-Healing Overlay, Hover Peek Pill & Bottom HUD Refresh

#### [MODIFY] [panel-detector.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/panel-detector.ts) & [site-probe.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/site-probe.ts)
- **Synchronized expanded container selectors:** Add `#image-container`, `#page-container`, `#img`, `#reader`, `#viewer`, `#chapter-reader`, `#manga-reader`, `.reader-area`, `.reader-content`, `.viewer-cnt`, `.comic-page`, `.manga-page`, `[id*="image-container"]`, `[class*="page-image"]`, `[data-page]`.
- **Query-string, hash, single-page, and direct-image recognition:**
  - `isChapterUrl(url)` checks:
    - Path patterns: `/(?:chapter|chap|ch[-_/]|episode|ep[-_/]|read|viewer|gallery|galleries|comic|doujin)/`, `/\/g\/\d+\/\d+\/?$/` (nhentai), `/\/s\/[0-9a-f]+\/\d+-\d+\/?$/` (E-Hentai), trailing `/\d+(?:[.-]\d+)?\/?$`
    - Query params: `[?&](?:page|p|pg|chapter|ch|chap|ep|episode|img|image|gallery|gid)=\w+`
    - Direct image URLs ending in `.webp`/`.jpg`/`.jpeg`/`.png`/`.avif`/`.gif`
  - In `probeMangaTabDom()`:
    - Support `document.contentType.startsWith("image/")` as an explicit direct-image chapter (`panelCount >= 1`).
    - Recognize single-page readers (`panelCount >= 1` when `hasExplicitContainer` OR `(pathOrQueryLooksChapter && hasLargePanel)` where large panel is `naturalWidth >= 400 && naturalHeight >= 400`).
    - Collapse detected CDN origins via the same sharded-CDN wildcard logic (`i2.nhentai.net` → `https://*.nhentai.net/*`) AND also inspect `<link rel="prefetch|preload" as="image">` and lazy `data-src`/`data-srcset` attributes to pre-discover upcoming shard CDNs!
- **Additional lazy-load image attributes in `resolveImageSourceUrl()`:** Also check `data-full-url`, `data-srcset`, `data-lazy-srcset`.

#### [MODIFY] [overlay-renderer.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/overlay-renderer.ts)
1. **Fix lazy-loader overwrites & background-tab `rAF` stall:**
   - In `AppliedPanelState`, also save and restore `originalDataLazySrc`, `originalDataOriginal`, `originalDataUrl`, `originalDataImg`, `originalDataSrcset`, `removedLazyClasses`, and `<source data-srcset>`.
   - In `applyTranslation()`:
     - Strip lazy attributes (`data-src`, `data-lazy-src`, `data-original`, `data-url`, `data-img`, `data-srcset`) and lazy classes (`lazyload`, `lazyloading`, `lazy`, `lozad`) while translated so site lazy-loaders never overwrite `img.src` back to the Japanese original on scroll.
     - Apply the DOM swap immediately when `document.hidden` is true (or directly inside a safe synchronous/microtask helper without waiting on throttled background `requestAnimationFrame`), so when a chapter finishes in a background tab the translated `blob:` URL is ALREADY applied!
   - Add `reapplyStaleTranslations(): number`: checks every tracked translated `<img>` (that is NOT intentionally in `showingOriginal` mode); if `img.src !== state.appliedObjectUrl` or `img.hasAttribute("srcset")`, re-applies `state.appliedObjectUrl` and returns the count re-applied.
   - Add `getAppliedState(img)` / `getOriginalSourceUrl(img)` helpers so `reader.ts` can distinguish: (a) our own blob swap, (b) site JS reverting `img.src` to original, vs (c) SPA changing `img.src` to a brand-new page!
2. **Add Bottom-Right HUD Refresh Button + Pause/Resume + Accessible Toolbar Semantics:**
   - Add `onRefreshPage?: () => void` and `onTogglePaused?: () => void` to `OverlayCallbacks`.
   - Structure the bottom-right HUD with `role="toolbar"` and `aria-label="OCRManga chapter controls"`, keeping the status readout in a `role="status"` span and giving each button a `min-height: 24px`, `title`, `aria-label`, and `aria-pressed` for toggles (`EN`/`JP` and `Pause`/`Resume`) following Modern Web Guidance:
     - Status dot + text (`✓ 12/12 complete`, `Paused · 4/12`, etc.)
     - **`↻` Refresh button** (always visible whenever HUD is displayed—including when complete!—re-applies translated blobs + re-scans DOM + retries failed panels; Shift+Click force-retranslates).
     - **`Retry` button** (when `failed > 0`).
     - **`EN` / `JP` toggle button** (when `completed > 0`, `aria-pressed`).
     - **`⏸` / `▶` Pause/Resume button** (`aria-pressed`).
     - **`×` Hide button** (dismisses HUD for current page).
3. **Add Per-Panel Hover Toggle Pill (`EN / JP`) for Translated Panels (Section B.2):**
   - Track pointer hover over translated `<img>` elements (delegated `pointermove`/`mouseover` + `mouseleave` with small hysteresis so moving the cursor onto the pill keeps it open).
   - Render a sleek, compact floating pill (`EN` / `JP`, `pointer-events: auto`, `aria-pressed`) in the top-right corner of the currently hovered translated panel inside the Shadow DOM overlay; clicking flips that single panel between Translated EN and Original JP instantly!

#### [MODIFY] [reader.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/reader.ts)
- **Self-healing `MutationObserver` & SPA image-reuse handling:**
  - Replace the broken `if (rec.target.dataset.ocrmangaTranslated) return false;` check:
    - If a mutated `<img>` is applied and `img.src === applied.appliedObjectUrl`, skip (our own mutation).
    - If `img` is applied, not in `showingOriginal`, and site JS reverted `img.src` back to `applied.sourceUrlKey` / `applied.originalSrc` (or restored `srcset`), immediately re-apply `applied.appliedObjectUrl` (with per-element loop guard: max 5 re-applies per 2s).
    - If `img.src` changed to a **new** remote URL (different from `applied.sourceUrlKey` and not `blob:`), restore/clear old tracking on that `<img>` and immediately enqueue the new page URL!
- **Background-tab visibility flush:** Listen for `document.addEventListener("visibilitychange", ...)` — when tab becomes visible, call `this.renderer.reapplyStaleTranslations()` and `this.scanDocument()`.
- **Wire HUD `onRefreshPage` (`refreshPageTranslations(forceRetranslate = false)`):**
  - Re-applies any drifted translated blobs (`reapplyStaleTranslations()`), clears `failedSources`, resets failed panels, re-runs `scanDocument()` + `drainQueue()`, and shows a concise toast confirming how many panels were re-applied / queued.
- **Wire HUD `onTogglePaused`:** Send pause toggle request (or add a lightweight `toggle_pause` Port message to `JobCoordinator` → `service-worker.ts` so the HUD Pause button persists `settings.paused` across Popup, Options, and all tabs!).
- **Fix query-string & hash `pageId`:** Use `${location.pathname}${location.search}${location.hash}` in `requestTranslation()` and `sendChapterProgress()`.
- **Fix `translateSingleImageByUrl()` for translated `blob:` images:** If `targetUrl` starts with `blob:`, find the `<img>` with `img.src === targetUrl`, look up its original `sourceUrlKey` via `renderer.getOriginalSourceUrl(img)`, and re-translate that original URL cleanly!

---

### Component 4 — Popup & Options UI (Clipboard CDN Auto-Detect, Standalone Sugoi, Live Online Toggle & Logs Polish)

#### [MODIFY] [types.ts](file:///d:/OCRManga/ocrmanga-extension/src/shared/types.ts), [defaults.ts](file:///d:/OCRManga/ocrmanga-extension/src/shared/defaults.ts), [storage.ts](file:///d:/OCRManga/ocrmanga-extension/src/shared/storage.ts)
- Add `autoDetectClipboardCdn: boolean` (default `true`) to `ExtensionSettings` and `save_runtime_prefs`.
- Add `toggle_pause` to `PortClientMessage` so the in-page HUD Pause/Resume button syncs cleanly with background settings.
- Update `TrustedRuntimeRequest` `get_status` with optional `forceBackendProbe?: boolean` (distinct from `includeSugoiProbe?: boolean`).

#### [MODIFY] [popup.html](file:///d:/OCRManga/ocrmanga-extension/src/popup/popup.html) & [popup.ts](file:///d:/OCRManga/ocrmanga-extension/src/popup/popup.ts)
1. **Fix OFF-state Sugoi status & add `Terminate Sugoi` button:**
   - Pass `{ type: "get_status", forceBackendProbe: false, includeSugoiProbe: true }` on open and Refresh so OFF state probes Sugoi cleanly via native host without triggering `ERR_CONNECTION_REFUSED`.
   - Add `<button id="stop-sugoi-btn" type="button" class="danger" hidden>Terminate Sugoi</button>` next to `Start Sugoi` — shown whenever Sugoi is running/verified/starting (works both ON and OFF!).
   - Display `"PAUSED · Backend & GPU warm (click Resume to continue)"` in the status banner when `phase === "ON" && settings.paused`.
2. **Auto-detect Clipboard CDN on Popup open & Scan/Refresh:**
   - When `settings.autoDetectClipboardCdn !== false`, call `navigator.clipboard.readText()` on open and Scan/Refresh, pass through `parseClipboardCdnCandidate()`.
   - If the clipboard holds an ungranted image/CDN URL (e.g., `https://i2.nhentai.net/galleries/4414141/2.webp`), show a highlighted **Clipboard CDN** callout inside **Site & CDN Auto-Detect** (`Clipboard CDN: https://*.nhentai.net/* (from i2.nhentai.net/…/2.webp)`) with 1-click **Allow Clipboard CDN** (and auto-merge into **Allow Site & CDNs** when other origins are also missing) + **Ignore** button.
   - Update `grantOriginsFromButton()` to validate with `isValidOriginMatchPattern()` (allowing `https://*.nhentai.net/*`).
3. **Quick Online Translator Enable in Popup:**
   - Add a compact `"Allow online (Google)"` checkbox in Quick Controls (calling `save_runtime_prefs` which hot-toggles the running backend live without needing Terminate → Turn ON!).

#### [MODIFY] [options.html](file:///d:/OCRManga/ocrmanga-extension/src/options/options.html) & [options.ts](file:///d:/OCRManga/ocrmanga-extension/src/options/options.ts)
1. **Fix OFF-state Sugoi probe:** Pass `forceBackendProbe: false, includeSugoiProbe: !fromPoll` so Sugoi status, PID, Start Sugoi, Terminate Sugoi, and **Verify / Probe Now** work cleanly when OCRManga backend is OFF.
2. **Fix stale B.5 Google Translate status text:** Replace `"Client ON · Restart backend via Terminate → Turn ON"` with live `"Enabled on client & backend (live)"` / `"Enabled (applies automatically when ON)"`.
3. **Polish Section 1 Recent Logs Viewer (B.7):** Auto-load the selected log tail when `<details id="opt-logs-details">` opens or when the dropdown changes, and add a **Copy Tail** button with `role="status"` feedback.
4. **Upgrade Section 6 Site & CDN Access:**
   - Add **"Auto-detect image CDN links from clipboard"** checkbox (`id="opt-clipboard-cdn"`, default checked).
   - Auto-detect clipboard image URL on Options open / window focus and display it in **Discovered Ungranted CDNs / Sites** tagged `(from clipboard)` with a 1-click **Allow** button, plus a **"Detect from Clipboard"** button next to the manual origin form.
   - Allow wildcard subdomain input (`https://*.nhentai.net/*`) in `opt-origin-input` (and auto-suggest the wildcard pattern if the user pastes a full sharded image URL like `https://i2.nhentai.net/galleries/4414141/2.webp`!).

---

## Verification Plan

### Automated Tests
1. **Extension Build & Typecheck:**
   - `npm --prefix ocrmanga-extension run build` (`tsc --noEmit && vite build && vite build --config vite.content.config.ts`)
2. **Extension Vitest Suite (`npm --prefix ocrmanga-extension run test`):**
   - **New `tests/cdn-resolver.test.ts`:**
     - `i2.nhentai.net`, `i3.nhentai.net`, `i4.nhentai.net` → `https://*.nhentai.net/*`
     - Public suffix & shared cloud safety (`cloudfront.net`, `amazonaws.com`, `github.io`, `co.uk` never over-broadened)
     - Clipboard URL extraction (`.webp`, `.jpg?w=1200`, `/galleries/...`, non-image text rejected, private/loopback/credentials rejected)
     - `isValidOriginMatchPattern()` & `originPatternMatchesUrl()`
   - **Expanded `tests/reader-dom.test.ts`:**
     - Lazy-loader neutralization (`data-src`, `class="lazyload"`) + restoration on `restoreAll()`
     - Self-healing re-apply when site JS reverts `img.src` back to original JP URL (with loop cap)
     - SPA reused-`<img>` next-page URL change triggers fresh translation
     - Background tab (`document.hidden = true`) applies `img.src = objectUrl` immediately without waiting for `rAF`
     - Bottom HUD Refresh button re-applies drifted images and re-scans DOM
     - Per-panel hover `EN / JP` pill flips single panel
     - Single-panel nhentai `#image-container` & query-string `?page=2` detection + query-safe `pageId`
   - **Expanded `tests/trust-and-fetcher.test.ts`:**
     - `assertOriginPermitted` recommends `https://*.nhentai.net/*` when `i2.nhentai.net` is missing
     - AVIF header recognition
   - **Reconcile pre-existing Vitest drift** (if Option A approved): update `manifest-and-permissions.test.ts`, `session-controller.test.ts`, `reliability.test.ts`, `job-coordinator-off.test.ts` so all suites pass 100%.
3. **Python Backend & Native Host Tests (if Option A approved / touched):**
   - `.\manga-image-translator\.venv\Scripts\python.exe -m unittest discover -s manga-image-translator\test -p "test_sugoi*.py" -v`
   - `.\manga-image-translator\.venv\Scripts\python.exe -m unittest discover -s native_host\tests -v`

### Manual End-to-End Verification (Windows + Chrome)
1. Reload unpacked `ocrmanga-extension/dist` in `chrome://extensions`.
2. **OFF-state Sugoi controls (B.1/B.6):** With OCRManga OFF, open Popup & Options → confirm zero red fetch error, Sugoi status loads automatically, **Start Sugoi** and **Terminate Sugoi** both work while OFF.
3. **Bottom HUD Refresh & Instant Display:** Open a multi-panel lazy-loaded chapter (e.g. `rawkuma.net`), scroll down (and test translating in a background tab) → verify translations appear immediately without F5, verify bottom HUD **Refresh (`↻`)**, **Pause/Resume (`⏸`/`▶`)**, **`EN`/`JP`**, and per-panel **hover `EN/JP` pill** all work cleanly.
4. **Clipboard CDN & Multi-Shard Resolution (`nhentai.net`):**
   - Right-click an image (`https://i2.nhentai.net/galleries/4414141/2.webp`) → **Copy image address** → open Popup → confirm `https://*.nhentai.net/*` is auto-detected from clipboard and granted in 1 click.
   - Navigate to page 3 (`i3.nhentai.net/.../3.webp`) and page 4 (`i4.nhentai.net/.../4.webp`) → confirm zero additional `"Blocked CDN"` prompts and automatic single-page translation!
   - Also test right-click image → **"Allow this image's CDN in OCRManga"** and **"Translate this image with OCRManga"** (both when ON and starting from OFF).
5. **Online Translator Hot-Toggle & Logs:** Toggle `"Allow online (Google)"` while backend is ON → verify instant switch without Terminate → Turn ON; expand `"View Recent Logs"` in Options → verify auto-load & Copy button.
