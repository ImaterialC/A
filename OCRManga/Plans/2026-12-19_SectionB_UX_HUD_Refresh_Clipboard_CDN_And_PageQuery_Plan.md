# OCRManga — Tab-Scoped Activation, Section B UX, Bottom HUD Refresh, Clipboard CDN & Multi-Shard Page/Query Resolution Plan

## Goal Description

This plan delivers the recommended architecture and fixes for OCRManga `0.3.1`:

1. **Recommended 3-Layer Activation & Safety Model ("This Tab Only" First):**
   - **Default = `"This Tab Only"`** (ephemeral `(tabId, siteRoot)` binding in `chrome.storage.session`): YouTube, Discord, Facebook, and all other tabs are **100% untouched** unless you explicitly activate the tab (via **Translate This Tab** in Popup or `Alt+Shift+T`). Turning pages in that tab (`nhentai.net/g/4414141/2/` → `/3/` → `/4/`) stays active automatically; navigating that tab to another domain (e.g., `youtube.com`) auto-detaches; closing the tab cleans up automatically.
   - **Optional Site Whitelist ("Always on this site"):** Explicitly opt-in only for your favorite regular manga sites (e.g., `rawkuma.net`), removable anytime.
   - **Built-in Non-Manga Guardrail Ignore List (Secondary Safety Net):** Automatically ignores non-manga apps and their CDNs (`youtube.com`, `ytimg.com`, `discord.com`, `discordapp.com`, `discordapp.net`, `facebook.com`, `fbcdn.net`, `instagram.com`, `cdninstagram.com`, `x.com`, `twitter.com`, `twimg.com`, `reddit.com`, `redd.it`, `twitch.tv`, `google.com`, `gstatic.com`, `github.com`, etc.) so clipboard CDN detection and site auto-detect never nag or grab links from social/chat/video tabs.
   - **Strict Per-Domain Wildcard CDNs (No Blanket `https://*/*`):** Sharded CDN links like `i2.nhentai.net`, `i3.nhentai.net`, `i4.nhentai.net` collapse once into `https://*.nhentai.net/*` (covering `i1`–`i9` & `t1`–`t9` in a single least-privilege grant).
2. **Complete & Fix All Section B UX Features** from [the previous plan](file:///c:/Users/Cornelia/.gemini/antigravity/brain/638d2f3b-2690-4fa3-b56c-88ee26b7bb30/implementation_plan.md#L71-L89) (OFF-state Sugoi probe dead-code bug, Popup `Terminate Sugoi`, per-panel hover `EN/JP` toggle pill, in-HUD `Pause/Resume`, right-click translate/allow fixes, live online translator toggle, auto-loading Recent Logs + Copy button).
3. **Fix "Says Done But Needs Manual Refresh" + Add Bottom HUD Refresh (`↻`) Button:** Neutralize lazy-loader overwrites, fix the broken `MutationObserver` guard (for both lazy-loader reverts and SPA reused-`<img>` page turns), fix background-tab `rAF` stall, and add an accessible **Refresh (`↻`)** button right in the bottom-right HUD.
4. **Clipboard CDN Auto-Detect & Page/Query Resolution:** Silently detect copied image links from non-ignored domains when Popup/Options opens, add 1-click right-click **"Allow this image's CDN"**, and resolve single-page (`#image-container`), query-string (`?page=2`), hash-paginated (`#3`), direct-image (`.webp`), and AVIF manga panels cleanly.

---

## Architecture Overview: How the 3-Layer Scope Model Works

```mermaid
flowchart TD
    A["Any Browser Tab (YouTube, Discord, Facebook, nhentai, RawKuma)"] --> B{"Is tab in activeTabBindings (tabId + baseDomain) OR in user's Site Whitelist?"}
    B -- "No (Default)" --> C["DO NOTHING · Zero injection · Zero DOM observers · Zero GPU"]
    B -- "Yes (Activated Tab or Whitelisted Site)" --> D["Inject In-Place Reader (reader.js)"]
    D --> E["Detect panels (#image-container, #readerarea, query/single-page, direct image)"]
    E --> F{"Image CDN origin permitted?"}
    F -- "Yes (e.g. https://*.nhentai.net/*)" --> G["Fetch -> OCR -> Sugoi -> Immediate Swap + Self-Healing Guard"]
    F -- "No" --> H["Recommend wildcard CDN (https://*.nhentai.net/*) in Popup / HUD / Right-click"]
    I["User copies image link (Clipboard)"] --> J{"Non-Manga Ignore List? (ytimg, discordapp, fbcdn...)"}
    J -- "Ignored" --> K["Silently ignore (zero nag)"]
    J -- "Valid Manga/Image CDN & not yet granted" --> L["Stage 1-click 'Allow Clipboard CDN' in Popup / Options"]
```

---

## User Review Required

> [!IMPORTANT]
> This plan adopts my recommended defaults:
> - **Reader Scope:** **"This Tab Only"** by default (`Translate This Tab` button in Popup + `Alt+Shift+T` shortcut, bound to `(tabId, baseDomain)` so next-page turns work automatically and navigating away to YouTube/Discord detaches immediately) + optional **"Always on this site"** whitelist checkbox per domain.
> - **Clipboard & Auto-Detect Safety:** Built-in **Non-Manga Ignore List** (`youtube.com`, `ytimg.com`, `discord.com`, `discordapp.com`, `facebook.com`, `fbcdn.net`, `instagram.com`, `x.com`, `twimg.com`, `reddit.com`, `twitch.tv`, `google.com`, `github.com`, etc., user-editable in Options) prevents false clipboard/site prompts. Clipboard auto-detect only runs when Popup/Options opens on a non-ignored tab (or on manual click in Options).
> - **CDN Permissions:** Strict **Per-Domain Wildcards** (`https://*.nhentai.net/*`, never blanket `https://*/*`) + 1-click right-click **"Allow this image's CDN in OCRManga"**.
> - **Test Hygiene:** Reconcile the 9 pre-existing Vitest drift failures and 1 Python test failure alongside new regression tests so the full test suite passes 100%.
>
> Confirm or click **Proceed** to start implementation (or let me know if you want any tweak, such as adding an optional `https://*/*` power-user toggle in Settings).

---

## Proposed Changes

### Component 1 — Shared CDN Resolver, Non-Manga Ignore List & Tab-Binding Helpers

#### [NEW] [cdn-resolver.ts](file:///d:/OCRManga/ocrmanga-extension/src/shared/cdn-resolver.ts)
Pure module shared across service worker, popup, options, and content scripts:
- **Built-in Non-Manga Ignore List (`DEFAULT_IGNORED_DOMAINS`):**
  - Covers `youtube.com`, `youtu.be`, `ytimg.com`, `ggpht.com`, `discord.com`, `discordapp.com`, `discordapp.net`, `facebook.com`, `fbcdn.net`, `messenger.com`, `instagram.com`, `cdninstagram.com`, `x.com`, `twitter.com`, `twimg.com`, `reddit.com`, `redd.it`, `redditmedia.com`, `twitch.tv`, `jtvnw.net`, `tiktok.com`, `google.com`, `gstatic.com`, `googleusercontent.com`, `github.com`, `githubusercontent.com`, `linkedin.com`, `whatsapp.com`, `telegram.org`, `netflix.com`, `spotify.com`, `amazon.com`, `microsoft.com`, `live.com`, `office.com`, `notion.so`, `slack.com`, `figma.com`.
  - Helper `isIgnoredNonMangaHost(hostname: string, extraIgnored?: readonly string[]): boolean` matches exact domain or subdomain (`*.discordapp.com`, `i.ytimg.com`, `scontent-sin6-2.xx.fbcdn.net`, etc.).
- **Registrable Site Root (`getSiteRootDomain(hostname: string): string`):**
  - Computes the effective site root (respecting multi-label public suffixes like `.co.uk`, `.co.jp`, `.ne.jp`, `.com.au`, `.com.br`, `.com.tw`, `.github.io`, `.pages.dev`, `.cloudfront.net`, `.amazonaws.com`, `.r2.dev`, `.b-cdn.net`).
  - Used both for **tab-scope binding** (`nhentai.net` stays bound across `nhentai.net/g/4414141/2/` → `/3/` → `/4/` and detaches if that tab navigates to `youtube.com`) AND for safe wildcard derivation.
- **Wildcard Pattern Validation & Derivation:**
  - `isValidOriginMatchPattern(pattern: string): boolean` — accepts exact (`https://example.com/*`) and safe single-label wildcard subdomain (`https://*.nhentai.net/*`), rejecting `*://*/*`, `https://*/*`, bare public suffixes (`https://*.com/*`, `https://*.co.uk/*`, `https://*.amazonaws.com/*`, `https://*.cloudfront.net/*`), IP literals, and private/loopback/metadata hosts.
  - `deriveCdnPermissionPattern(rawUrlOrUrl: string | URL): { exactPattern: string; recommendedPattern: string; isWildcard: boolean }` — collapses sharded/CDN subdomains (`i2.nhentai.net`, `i3.nhentai.net`, `i4.nhentai.net`, `t3.nhentai.net`, `s1.mangadex.org`, `cdn2.rawkuma.com`, `img4.site.net`, `uploads.mangadex.org`) to `https://*.<siteRoot>/*` while keeping shared multi-tenant hosts (`cloudfront.net`, `amazonaws.com`, `github.io`, etc.) exact.
  - `originPatternMatchesUrl(pattern: string, url: URL): boolean` — matches exact patterns and wildcard subdomain patterns (`https://*.nhentai.net/*` matches `nhentai.net`, `www.nhentai.net`, `i2.nhentai.net`, `i3.nhentai.net`, `i4.nhentai.net`).
- **Clipboard Image/CDN Candidate Parser:**
  - `parseClipboardCdnCandidate(rawText: string, extraIgnored?: readonly string[])`: validates single-line public `http(s)` URL (≤ 2048 chars, no credentials, not private/loopback), rejects any host matching `isIgnoredNonMangaHost()`, recognizes image extensions (`.webp`, `.jpg`, `.jpeg`, `.png`, `.gif`, `.avif`, `.bmp`, `.jfif`, including query params like `?format=webp`) or manga/CDN paths (`/galleries/`, `/gallery/`, `/chapters/`, `/manga/`, `/uploads/`, `/media/`, `/images/`, `/img/`, `/data/`, `/cdn/`) or sharded subdomains (`i1.`, `i2.`, `cdn.`, `img.`, `s1.`), and returns `{ sourceUrl, exactPattern, recommendedPattern, host, previewPath }`.

---

### Component 2 — Manifest, Storage, Trust Validator, Image Fetcher & Service Worker

#### [MODIFY] [manifest.json](file:///d:/OCRManga/ocrmanga-extension/public/manifest.json)
- Add `"clipboardRead"` to `"permissions"` (for zero-prompt clipboard CDN detection inside Popup & Options).
- Add `"commands"` keyboard shortcut:
  - `"toggle-active-tab"` (`suggested_key: { default: "Alt+Shift+T" }`, `"Translate or stop translating the current tab only"`).

#### [MODIFY] [types.ts](file:///d:/OCRManga/ocrmanga-extension/src/shared/types.ts), [defaults.ts](file:///d:/OCRManga/ocrmanga-extension/src/shared/defaults.ts), [storage.ts](file:///d:/OCRManga/ocrmanga-extension/src/shared/storage.ts)
- Add `ActiveTabBinding { tabId: number; siteRoot: string; originPattern: string; activatedAt: number }` persisted in `chrome.storage.session` (`loadActiveTabBindings`, `saveActiveTabBindings`, `bindActiveTab`, `unbindActiveTab`, `clearAllActiveTabBindings`).
- Add `PendingContextMenuTranslate { tabId: number; tabUrl: string; srcUrl: string; createdAt: number }` in `chrome.storage.session` so right-clicking an image while OFF starts the session and translates it once `ON`.
- Extend `ExtensionSettings`:
  - `autoDetectClipboardCdn: boolean` (default `true`)
  - `ignoredNonMangaDomains: string[]` (optional user additions on top of `DEFAULT_IGNORED_DOMAINS`)
- In [storage.ts](file:///d:/OCRManga/ocrmanga-extension/src/shared/storage.ts#L161-L199):
  - Replace `/^https?:\/\/[^/*]+\/\*$/` with `isValidOriginMatchPattern()` so wildcard patterns (`https://*.nhentai.net/*`) persist cleanly.
  - Allow `enabledSiteOrigins` to be empty (`[]`) if the user removes all always-on sites (only populate `DEFAULT_ENABLED_SITE_ORIGINS` when the field is `undefined`).
- Add `TrustedRuntimeRequest` variants:
  - `{ type: "activate_tab"; tabId: number; tabUrl: string }` ("This Tab Only" ON)
  - `{ type: "deactivate_tab"; tabId: number }` ("This Tab Only" OFF + restore panels on that tab)
  - `{ type: "get_status"; forceBackendProbe?: boolean; includeSugoiProbe?: boolean }`
- Add `PortClientMessage` variant: `{ type: "toggle_pause"; pageId: string; epoch: number }` (for the in-page HUD Pause/Resume button).
- Include `activeTabBindings?: Record<number, ActiveTabBinding>` in `TrustedStatusResponse`.

#### [MODIFY] [trust-validator.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/trust-validator.ts)
- In `assertOriginPermitted()`, keep `checker.contains([exactPattern])` (Chrome natively matches `https://*.nhentai.net/*`), and when missing, set `missingOriginPattern = deriveCdnPermissionPattern(url).recommendedPattern` (`https://*.nhentai.net/*`).

#### [MODIFY] [image-fetcher.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/image-fetcher.ts)
- Recognize ISO-BMFF **AVIF** (`ftypavif` / `ftypavis` / `ftypmif1`) headers in `inspectImageHeader()` (resolving dimensions via `createImageBitmap` in `validateAcquiredImageBytes`) so modern WebP/AVIF manga CDNs never fail validation.

#### [MODIFY] [session-controller.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/session-controller.ts)
- Update `isSupportedReaderUrl(rawUrl, enabledSiteOrigins)` to match via `originPatternMatchesUrl()` (supporting wildcards like `https://*.nhentai.net/*`).
- Add `isTabReaderActive(tabId, rawUrl, bindings, enabledSiteOrigins)`:
  - Returns `true` if `rawUrl` matches an explicitly whitelisted `enabledSiteOrigins` entry **OR** `bindings[tabId]` exists and `getSiteRootDomain(url.hostname) === bindings[tabId].siteRoot`.
  - Returns `false` for all other tabs (YouTube, Discord, Facebook, unactivated tabs).
- Update `renderActionUi()` to show paused state (`badge = "PAUS"`, muted slate/amber, `"OCRManga PAUSED — Backend warm"`) when `phase === "ON" && settings.paused`.
- Invoke `hooks.onSessionReady` on entering `phase === "ON"` to flush any pending right-click single-image translation queued while OFF.

#### [MODIFY] [job-coordinator.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/job-coordinator.ts)
- Support `sendSessionOffToTab(tabId, generation, reason)` so clicking **"Stop This Tab"** detaches and restores original images on **that tab only** without stopping the backend or other active tabs!
- Handle `toggle_pause` port message via an injected callback (`onTogglePause`) to persist `settings.paused` and broadcast `reader_paused`.

#### [MODIFY] [service-worker.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/service-worker.ts)
1. **Tab-Scoped Activation Lifecycle (`activate_tab`, `deactivate_tab`, `chrome.tabs.onUpdated`, `chrome.tabs.onRemoved`, `chrome.commands.onCommand`):**
   - `activate_tab`: binds `(tabId, siteRoot)` in `chrome.storage.session` and injects `reader.js` into **that tab only** (if session is `ON`).
   - `deactivate_tab`: removes `tabId` from `activeTabBindings`, cancels only that tab's pending jobs, and sends `session_off` to **that tab only** (restoring original panels cleanly).
   - `chrome.tabs.onUpdated`: checks `isTabReaderActive(tabId, targetUrl, bindings, settings.enabledSiteOrigins)`.
     - If `bindings[tabId]` exists and `targetUrl` navigated to a **different `siteRoot`** (e.g., user typed `youtube.com` in an activated `nhentai.net` tab), **automatically unbinds `tabId` and detaches**!
     - If still on the same `siteRoot` (e.g., `/2/` → `/3/` → `/4/`), re-injects `reader.js` seamlessly.
   - `chrome.tabs.onRemoved`: deletes `bindings[tabId]` alongside `chapterTelemetryByTab.delete(tabId)`.
   - `chrome.commands.onCommand` (`"toggle-active-tab"` / `Alt+Shift+T`): toggles `"This Tab Only"` on the active tab (if session is OFF, starts session and activates that tab once ready).
   - `activateReadersInOpenTabs()` only injects into tabs that are either in `activeTabBindings` OR match `enabledSiteOrigins` — **never** arbitrary open tabs!
2. **Fix Section B.1 OFF-State Sugoi Probe Bug:**
   - Only fetch `/health` when `Boolean(req.forceBackendProbe) || sessionState.phase !== "OFF" || sessionState.desiredOn`.
   - When backend is OFF (or unreachable while `includeSugoiProbe` is true), probe Sugoi via `nativeHostClient.getSugoiStatus(true)` and return `ok: true` with `sugoiStatusStandalone` (zero false `Failed to fetch` errors).
3. **Wildcard Pattern Support & Pruning:**
   - Use `isValidOriginMatchPattern()` everywhere (`onMissingOrigin`, `enable_site_origin`, `remove_site_origin`).
   - When `enable_site_origin` grants `https://*.nhentai.net/*`, prune covered narrower entries (like `https://i2.nhentai.net/*`) from `discoveredMissingOrigins`.
   - In `probeActiveTab()`, skip nagging / mark `isIgnoredSite: true` when the active tab matches `isIgnoredNonMangaHost()`.
4. **Fix Section B.4 Right-Click Context Menus + Add 1-Click CDN Allow:**
   - Register two `"image"` context menu items:
     - `ocrmanga-translate-image`: **"Translate this image with OCRManga"**
     - `ocrmanga-allow-image-cdn`: **"Allow this image's CDN in OCRManga"**
   - `ocrmanga-allow-image-cdn`: synchronously validate `info.srcUrl`, derive `recommendedPattern`, and call `chrome.permissions.request({ origins: [recommendedPattern] })` as the **very first call (no `await` beforehand)** to preserve the MV3 user gesture! On grant, persist via `enable_site_origin` (`enableReader: false`), broadcast `origins_updated`, and show a confirmation toast in the tab.
   - `ocrmanga-translate-image`: if `phase !== "ON"`, save `PendingContextMenuTranslate` to `chrome.storage.session` and call `sessionController.startSession()` (flushed automatically when `phase === "ON"`). When `force: true`, attempt injection using `activeTab` even if the site isn't in `enabledSiteOrigins`, and show a clear toast if CDN permission is still required.
5. **Online Translator Hot-Toggle Error Surfacing (B.5):**
   - Return any backend error cleanly from `save_runtime_prefs` when toggling `allowOnlineTranslators` and refresh `healthDetails`.

---

### Component 3 — Content Reader, Self-Healing Overlay, Hover Peek Pill & Bottom HUD Refresh

#### [MODIFY] [panel-detector.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/panel-detector.ts) & [site-probe.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/site-probe.ts)
- **Synchronized expanded container selectors:** Add `#image-container`, `#page-container`, `#img`, `#reader`, `#viewer`, `#chapter-reader`, `#manga-reader`, `.reader-area`, `.reader-content`, `.viewer-cnt`, `.comic-page`, `.manga-page`, `[id*="image-container"]`, `[class*="page-image"]`, `[data-page]`.
- **Expanded query, hash, single-page & direct-image detection:**
  - `isChapterUrl(url)` inspects `pathname`, `search` (`[?&](?:page|p|pg|chapter|ch|chap|ep|episode|img|image|gallery|gid)=\w+`), nhentai `/g/\d+/\d+`, E-Hentai `/s/[0-9a-f]+/\d+-\d+`, and direct image extensions (`.webp`, `.jpg`, `.jpeg`, `.png`, `.avif`, `.gif`).
  - `probeMangaTabDom()`:
    - Detects direct image documents (`document.contentType.startsWith("image/")`).
    - Recognizes single-page readers (`panelCount >= 1` when `hasExplicitContainer`, OR `pathOrQueryLooksChapter && hasLargePanel` where `naturalWidth >= 400 && naturalHeight >= 400`).
    - Collapses sharded CDN origins (e.g. `i2.nhentai.net` → `https://*.nhentai.net/*`) and scans `<link rel="prefetch|preload" as="image">` + lazy `data-src`/`data-srcset` attributes to pre-discover upcoming shard CDNs.
- Check additional lazy attributes (`data-full-url`, `data-srcset`, `data-lazy-srcset`) in `resolveImageSourceUrl()`.

#### [MODIFY] [overlay-renderer.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/overlay-renderer.ts)
1. **Root-cause fixes for "says done but needs manual refresh":**
   - Save and temporarily strip lazy-loader attributes (`data-src`, `data-lazy-src`, `data-original`, `data-url`, `data-img`, `data-srcset`, `<source data-srcset>`) and lazy classes (`lazyload`, `lazyloading`, `lazy`, `lozad`) during `applyTranslation()`, restoring them cleanly in `restorePanel()`.
   - Apply `img.src = objectUrl` immediately (never stalled inside a background-tab-paused `requestAnimationFrame`).
   - Add `reapplyStaleTranslations(): number`, `getAppliedState(img)`, and `getOriginalSourceUrl(img)`.
2. **Accessible Bottom-Right HUD (`role="toolbar"`) with Refresh (`↻`) & Pause/Resume (`⏸`/`▶`):**
   - Controls in HUD: status dot + `role="status"` text + **`↻` Refresh** (always visible when HUD is shown, including after `"✓ x/y complete"` — re-applies stale blobs, clears failed sources, re-scans DOM; Shift+Click force-retranslates) + **`Retry`** (when `failed > 0`) + **`EN`/`JP`** toggle (`aria-pressed`, when `completed > 0`) + **`⏸`/`▶`** Pause/Resume toggle (`aria-pressed`) + **`×`** Hide.
3. **Per-Panel Hover `EN / JP` Peek Pill (Section B.2):**
   - Delegated hover tracking on translated `<img>` elements renders a compact floating `EN` / `JP` toggle pill (`aria-pressed`, `pointer-events: auto`) in the top-right corner of the hovered translated panel inside the closed Shadow DOM overlay, letting users peek original Japanese on any single panel in 1 click without knowing `Alt+Click`.

#### [MODIFY] [reader.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/reader.ts) & [client.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/client.ts)
- **Self-healing `MutationObserver` & SPA reused-`<img>` support:**
  - Replace the blanket `if (rec.target.dataset.ocrmangaTranslated) return false;` skip:
    - If `img.src === applied.appliedObjectUrl` → ignore our own swap.
    - If site JS reverted `img.src` back to `applied.sourceUrlKey` / `applied.originalSrc` (or re-added `srcset`) while NOT in `showingOriginal` → immediately re-apply `applied.appliedObjectUrl` (capped at 5 re-applies per 2s per element).
    - If `img.src` changed to a **different** remote URL (SPA paginated next page reusing the same `<img>`!) → restore/clear tracking on that `<img>` and immediately enqueue the new page URL.
- **Tab visibility flush:** On `visibilitychange` (when `!document.hidden`), call `renderer.reapplyStaleTranslations()` and `scanDocument()`.
- **Query-safe `pageId`:** Use `${location.pathname}${location.search}${location.hash}` in `requestTranslation()` and `sendChapterProgress()`.
- **Wire HUD Refresh & Pause callbacks:** Implement `refreshPageTranslations(forceRetranslate)` and `sendTogglePause()` over `ContentPortClient`.
- **Blob-URL recovery in `translateSingleImageByUrl()`:** Resolve `blob:` URLs back to their original `sourceUrlKey` via `renderer.getOriginalSourceUrl(img)`.

---

### Component 4 — Popup & Options UI

#### [MODIFY] [popup.html](file:///d:/OCRManga/ocrmanga-extension/src/popup/popup.html) & [popup.ts](file:///d:/OCRManga/ocrmanga-extension/src/popup/popup.ts)
1. **"This Tab Only" Primary Control (in Site & Tab card):**
   - Clearly shows active tab status:
     - If active tab is on the **Non-Manga Ignore List** (e.g., `youtube.com`, `discord.com`, `facebook.com`): shows calm status `"Non-manga site (ignored — OCRManga stays inactive here)"` and hides nagging allow/clipboard prompts (still letting the user manually override if they ever want).
     - Otherwise shows primary **"Translate This Tab"** / **"Stop This Tab"** button (1-click requests needed site + wildcard CDN permissions and binds **this tab only**; if session is OFF, can also turn ON!) + secondary checkbox **"Always auto-translate this site"** (whitelist opt-in).
2. **Clipboard CDN Auto-Detect:**
   - When `settings.autoDetectClipboardCdn !== false` and the active tab is NOT on the Non-Manga Ignore List, reads clipboard on Popup open & Scan/Refresh via `navigator.clipboard.readText()`.
   - If clipboard contains a non-ignored, ungranted image/CDN URL (e.g. `https://i2.nhentai.net/galleries/4414141/2.webp`), shows a highlighted **Clipboard CDN** banner (`https://*.nhentai.net/*` from `i2.nhentai.net/…/2.webp`) with 1-click **"Allow Clipboard CDN"** + **"Ignore"** (and merges into **"Translate This Tab"** / **"Allow Site & CDNs"**).
3. **Fix OFF-State Sugoi Status + Add `Terminate Sugoi` + Quick Online Toggle:**
   - Send `{ type: "get_status", forceBackendProbe: false, includeSugoiProbe: true }` on open/Refresh so Sugoi status loads cleanly when OFF with zero error banner.
   - Add `<button id="stop-sugoi-btn" type="button" class="danger" hidden>Terminate Sugoi</button>` next to `Start Sugoi`.
   - Show `"PAUSED · Backend warm"` in banner when `phase === "ON" && settings.paused`.
   - Add compact `"Allow online (Google)"` checkbox in Quick Controls (live hot-toggle without restart).

#### [MODIFY] [options.html](file:///d:/OCRManga/ocrmanga-extension/src/options/options.html) & [options.ts](file:///d:/OCRManga/ocrmanga-extension/src/options/options.ts)
1. **Fix OFF-state Sugoi probe:** Pass `forceBackendProbe: false, includeSugoiProbe: !fromPoll`.
2. **Fix stale B.5 Google Translate status text** (remove `"Restart backend via Terminate → Turn ON"`).
3. **Polish Section 1 Recent Logs Viewer (B.7):** Auto-load on `<details>` `toggle` open and log `<select>` change, plus add a **Copy Tail** button with `role="status"` confirmation.
4. **Upgrade Section 6 Site, Whitelist, Ignore List & Clipboard CDN:**
   - Add **"Auto-detect image CDN links from clipboard"** checkbox (`id="opt-clipboard-cdn"`, default checked) + **"Detect from Clipboard"** button + auto-detect on open/focus.
   - Allow wildcard patterns (`https://*.nhentai.net/*`) and full image URLs (auto-extracting recommended wildcard CDN) in manual origin input.
   - Clearly distinguish **Always-On Site Whitelist** vs **Allowed Image CDNs** vs **Ignored Non-Manga Sites** (showing built-in defaults + editable custom ignored domains).

---

### Component 5 — Pre-Existing Test Drift Reconciliation & New Regression Tests

#### [MODIFY] Existing Tests (Reconcile Phase 1–3 Drift)
- [manifest-and-permissions.test.ts](file:///d:/OCRManga/ocrmanga-extension/tests/manifest-and-permissions.test.ts): Update to assert current `0.3.1` manifest invariants (`default_popup`, `optional_host_permissions`, `contextMenus`, `clipboardRead`, `commands`, strict `host_permissions` without `<all_urls>`).
- [session-controller.test.ts](file:///d:/OCRManga/ocrmanga-extension/tests/session-controller.test.ts): Update mock native client to support `terminateSession` alongside `closeSession`.
- [reliability.test.ts](file:///d:/OCRManga/ocrmanga-extension/tests/reliability.test.ts): Invalidate or bypass 3s `getHealthDetailsCached()` TTL in immediate in-test provider/fingerprint swap assertions.
- [job-coordinator-off.test.ts](file:///d:/OCRManga/ocrmanga-extension/tests/job-coordinator-off.test.ts): Use a qualifying fixture image size (`>= 260px`) or pass `minPanelEdge` appropriate to the test.
- [test_sugoi_provider_recovery.py](file:///d:/OCRManga/manga-image-translator/test/test_sugoi_provider_recovery.py): Reconcile `test_unverified_firewall_still_blocks_wildcard_start` with the new advisory/override firewall policy.

#### [NEW] [cdn-resolver.test.ts](file:///d:/OCRManga/ocrmanga-extension/tests/cdn-resolver.test.ts) & Expanded [reader-dom.test.ts](file:///d:/OCRManga/ocrmanga-extension/tests/reader-dom.test.ts) & [trust-and-fetcher.test.ts](file:///d:/OCRManga/ocrmanga-extension/tests/trust-and-fetcher.test.ts)
- Test `i2/i3/i4.nhentai.net` → `https://*.nhentai.net/*` wildcard collapse and `originPatternMatchesUrl()`.
- Test public suffix & shared cloud safety (`cloudfront.net`, `amazonaws.com`, `github.io`, `co.uk`).
- Test Non-Manga Ignore List blocking `youtube.com`, `i.ytimg.com`, `cdn.discordapp.com`, `scontent.xx.fbcdn.net` in clipboard & site probe.
- Test `"This Tab Only"` binding (`isTabReaderActive`: same-site `/2/` → `/3/` stays active, cross-site `nhentai.net` → `youtube.com` detaches, other tabs stay inactive).
- Test lazy-loader neutralization, self-healing re-apply on site revert, SPA reused-`<img>` next-page enqueue, background-tab immediate swap, bottom HUD Refresh button, per-panel hover `EN/JP` pill, single-page `#image-container`, query-string `?page=2` + query-safe `pageId`, and AVIF header recognition.

---

## Verification Plan

### Automated Tests
1. `npm --prefix ocrmanga-extension run build` (`tsc --noEmit && vite build && vite build --config vite.content.config.ts`)
2. `npm --prefix ocrmanga-extension run test` (target: **100% pass across all Vitest files**)
3. `.\manga-image-translator\.venv\Scripts\python.exe -m unittest discover -s manga-image-translator\test -p "test_sugoi*.py" -v`
4. `.\manga-image-translator\.venv\Scripts\python.exe -m unittest discover -s native_host\tests -v`

### Manual End-to-End Verification (Windows + Chrome)
1. Reload unpacked `ocrmanga-extension/dist` in `chrome://extensions`.
2. **Non-Manga Safety Check:** Open YouTube, Discord, and Facebook tabs while OCRManga is ON → verify zero injection, zero HUD, zero badges, and copying a YouTube/Discord/Facebook image link does NOT trigger a clipboard CDN prompt.
3. **"This Tab Only" & Multi-Shard CDN (`nhentai.net`):**
   - Open `https://nhentai.net/g/4414141/2/` → click **Translate This Tab** (or press `Alt+Shift+T`) → verify `https://*.nhentai.net/*` is requested once, panel translates immediately, and turning to `/3/` (`i3.nhentai.net/.../3.webp`) and `/4/` (`i4.nhentai.net/.../4.webp`) translates automatically with zero extra CDN prompts.
   - Open another tab on a non-whitelisted site → verify it stays untouched. Navigate the activated tab to `youtube.com` → verify OCRManga detaches automatically.
4. **Clipboard CDN & Right-Click Menu:** Copy an ungranted manga CDN image link → open Popup on a non-ignored tab → verify 1-click **"Allow Clipboard CDN"** works. Also test right-click image → **"Allow this image's CDN in OCRManga"** and **"Translate this image with OCRManga"** (both when ON and starting from OFF).
5. **Bottom HUD Refresh & Section B UX:** On a lazy-loaded chapter (`rawkuma.net`), verify translations appear immediately without F5 (including when translating in a background tab), verify bottom HUD **Refresh (`↻`)**, **Pause/Resume (`⏸`/`▶`)**, **`EN`/`JP`**, per-panel **hover `EN/JP` pill**, OFF-state Popup/Options **Start & Terminate Sugoi**, live **Allow online (Google)** toggle, and auto-loading **Recent Logs** + **Copy**.
