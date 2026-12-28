# Eris Phase 4B — Android UI Overhaul, Rebrand & Module Config Plan (Rev 2 — READY)

- **Date:** 2026-12-28
- **Status:** **READY** (All 5 owner decisions locked in §7; ready to branch & execute once Phase 4A-1 merges)
- **Target Repo / Baseline:** `ImaterialC/Eris` (`main` @ `53433f508a29478b8635e51a9522b0ac50b341d6`, advancing to post-PR #11 `main` HEAD when Phase 4A-1 merges)
- **Feature Branch (when executed):** `feat/phase4b-ui-overhaul`
- **Upstream Blueprints:**
  - Phase 4 Master Roadmap & Wishlist: `ImaterialC/A@2e366fc04d7b4e691f83e5dd08ffaea1011951f2` (`Eris/Plans/2026-12-28_Phase4-Master-Roadmap-and-Wishlist.md`)
  - Phase 4A Plan (Rev 2): `ImaterialC/A@1f9f5159a99735999cb74c7f4e846450fb02301b` (`Eris/Plans/2026-12-28_Phase4A-StorySwap-and-Modular-Runtime-Plan.md`)
  - Phase 4A-1 Implementation Handoff: `ImaterialC/A@7c8508fadfa18fa8932b1ce3d4b5f9e8785085cc` (`Eris/Reports/2026-12-28_Phase4A-1-Implementation-Handoff.md`)
  - Prior Phase 3B Android App Plan: `ImaterialC/A@d2229eb63f56142696b529bf86210a8fb0b7f24a` (`Eris/Plans/2026-12-25_Phase3B-Android-App-Plan.md`)
- **Application ID (unchanged for upgrade/signing continuity):** `dev.imaterial.cornelia.eris`
- **Display Name (new):** `Eris: Priconne Re:TL Localify Android`

---

## 1. Goal & Scope Boundaries

Transform the Phase 3B functional skeleton (`patcher/app/`) into **Eris: Priconne Re:TL Localify Android** — a polished, **purple-dominant, Dark-Mode-default** Material 3 Compose app inspired by `chinosk6/gakuen-imas-localify` (`v3.5.0`), wired cleanly to the live `<ErisDir>/config.json` runtime settings (including Phase 4A-1's `enable_story_bundle_swap` and Phase 4A-2's `modules.mod_story_instant_auto` block) while preserving **100%** of Phase 3B's patching, signing, Shizuku, PackageInstaller, XAPK export, Internal Storage Mode (`ErisDocumentsProvider`), and AGPL-3.0-only Senbei build isolation (`-PerisIncludeSenbei=true|false`).

### In Scope
1. Rebrand visible app name, launcher icon (`fav_push_notif_129001.png`), and opening splash screen (`Potrait.png`).
2. Replace generic Material 3 / dynamic-first colors with a cohesive **Eris Astral Purple Dark** theme (default Dark Mode, optional Light Mode & Dynamic Color toggles).
3. Reorganize navigation and cards around the Gakumas Localify layout: **About** (Disclaimer, GitHub, Sponsor dialog with Ko-fi / Patreon / PayPal from owner's `FUNDING.yml`, Project Contribution & automatic `ImaterialC/PriconneRe-TL` Contributors with disk cache), **Home** (Version header, collapsible gradient-header cards for Basic, Resource/Packs + Update diff modal, Runtime Modules, and Graphics/FPS), **Patcher** (full Phase 3B Patcher Studio), and **Advanced** (MasterDB/Story/Bundle/Texture/Font/Debug switches, `enable_story_bundle_swap`, `eris.log` viewer, Storage/Shizuku/Keystore, Appearance), plus a persistent **Launch Game FAB (`>`)**.
4. Add a schema-safe **`RuntimeConfigStore`** reading/merging/writing `<ErisDir>/config.json` across both `ANDROID_MEDIA` and `INTERNAL_PROVIDER` (`ErisDocumentsProvider`) storage modes without clobbering unknown keys or future platform-neutral fields.
5. Move root-level design/reference images in `ImaterialC/Eris` (`Potrait.png`, `fav_push_notif_129001.png`, `still_unit_129031.*`, `thumb_chara_story_top_129031.png`, `Screenshot_2026-12-28-*.webp`) into `docs/design/` (approved by owner).

### Out of Scope
- Changing `applicationId` (`dev.imaterial.cornelia.eris`), `ErisDocumentsProvider` authority (`<pkg>.eris.documents`), or `patcher-core` APK/XAPK binary formats.
- Modifying `runtime/` C++ hook behavior or `compiler/` pack schemas (Phase 4A-1 / 4A-2 / 4C own those).
- Locking a repository-wide license declaration (deferred; keep About flavor notice factual/neutral).
- Windows / iOS GUI implementations (Phase 5 / 6; only preserve shared `config.json` JSON key parity here).

---

## 2. Verified Design Assets & Current App Baseline (`53433f50`)

### Source Assets Already in `ImaterialC/Eris` Root (Move to `docs/design/`)
| Asset File | Destination & Intended Role | Packaging Note |
| :--- | :--- | :--- |
| `fav_push_notif_129001.png` | `docs/design/fav_push_notif_129001.png` -> Adaptive launcher icon foreground + legacy mipmaps | Process into mipmap densities (`mdpi`–`xxxhdpi`) + safe adaptive inset so circular/squircle masks do not clip eyes/roses. |
| `Potrait.png` | `docs/design/Potrait.png` -> Opening splash screen hero artwork (exact repo spelling) | Convert/scale to compressed WebP (`res/drawable-nodpi/splash_eris.webp`, ~1080p height, quality ~85) to keep APK lean & sharp. |
| `still_unit_129031.png`, `still_unit_129031.psd`, `thumb_chara_story_top_129031.png` | `docs/design/` -> Source artwork archive | Keep `.psd` strictly under `docs/design/` (never bundle into APK). |
| `Screenshot_2026-12-28-*.webp` (5 files) | `docs/design/ref_gakumas/` -> UI layout reference only | Never bundle into APK. |

### Existing `patcher/app/` Files to Evolve
- `MainActivity.kt` — `enableEdgeToEdge()`, hosts `ErisTheme { ErisApp() }`; add brief non-blocking splash overlay.
- `res/values/strings.xml`, `res/values/themes.xml`, `res/mipmap-*/ic_launcher*` — rebrand string (`Eris: Priconne Re:TL Localify Android`), dark window background (`#120E1D`), new Eris icon.
- `data/AppPreferences.kt` — add `themeMode` (`DARK` default, `LIGHT`, `SYSTEM`), `useDynamicColor` (`false` default), `showSplashIntro` (`true` default), `autoCheckPackUpdates` (`false` default), `seenAboutLanding` (`false` default), and `startTab` (`HOME` default after first launch, user-switchable to `ABOUT`).
- `storage/StorageAccessManager.kt` & `storage/ProviderMirror.kt` — add `readRuntimeConfigText()` and atomic `writeRuntimeConfigAtomic(text)` (`.eris.tmp` rename) for `<ErisDir>/config.json` in both `ANDROID_MEDIA` and `INTERNAL_PROVIDER` modes.
- `ui/theme/ErisTheme.kt`, `ui/ErisApp.kt`, `ui/ErisAppViewModel.kt`, `ui/screens/*` — redesign into the Gakumas-inspired purple dark layout with zero loss of Phase 3B features.
- Keep `patcher/app/build.gradle.kts` on verified `AGP 9.4.1`, `Compose BOM 2026.03.00`, `compileSdk = 36`, `targetSdk = 36`, `minSdk = 24`, and `proguard-rules.pro` rules intact.

---

## 3. Visual Theme & Brand System (Purple Dominant, Dark Default)

Replace the warm gold/plum fallback and default-on dynamic color in `ErisTheme.kt` with a dedicated **Eris Astral Purple** palette derived from `Potrait.png` and `fav_push_notif_129001.png`:

- **Dark Mode (Default):**
  - `background` / `surface`: `#120E1D` (deep twilight violet)
  - `surfaceContainerLow`: `#181327` · `surfaceContainer`: `#201A34` · `surfaceContainerHigh`: `#2A2244`
  - `primary`: `#C084FC` (vibrant astral purple) · `onPrimary`: `#24083F`
  - `primaryContainer`: `#4C2A78` · `onPrimaryContainer`: `#F3E8FF`
  - `secondary`: `#F472B6` (Eris magenta-rose hair accent) · `onSecondary`: `#3B0722`
  - `secondaryContainer`: `#5A2444` · `onSecondaryContainer`: `#FCE7F3`
  - `outline`: `#4A3F6B` · `error`: `#FB7185`
  - **Collapsible Card Header Gradient (Gakumas-style):** Horizontal violet-to-orchid gradient (`#7C3AED` → `#A855F7` → `#C084FC` with soft translucent sparkle/diamond corner accent and crisp white text).
- **Light Mode (Optional):** Soft lavender surface (`#F7F3FF`), card `#FFFFFF`, `primary` `#7C3AED`, gradient header `#7C3AED` → `#C084FC`.
- **Dynamic Color:** Off by default (`useDynamicColor = false`) so the purple Eris identity stays consistent across Android 12–17; user may toggle on in `Advanced`.

---

## 4. Navigation & Screen Architecture (Gakumas-Inspired + Full Phase 3B Parity)

### Opening Splash Screen
- Uses compressed `splash_eris.webp` (from `Potrait.png`) with soft bottom purple-to-`#120E1D` scrim, title `Eris: Priconne Re:TL Localify Android`, app/runtime version badge, and subtle loading indicator.
- Runs non-blocking (~1.0–1.2 s max or exits immediately on tap-to-skip / initial `vm.refresh()` completion). Controlled by `showSplashIntro` preference (default `true`).

### Persistent Top Header, 4-Tab Bottom Bar & Launch FAB
- **Top Status Header (compact, shared across tabs):**
  - Line 1: **`Eris: Priconne Re:TL Localify Android`** + app version (`v0.1.0 (1)`)
  - Line 2: `Assets / Pack: <version or Not installed>` · `Textures: <Enabled / Core only / Unknown>`
  - Compact status pills: Game signature match, Runtime (`liberis.so`), Storage access, Senbei mode (`On-device` vs `AGPL-free`).
- **Bottom Navigation Bar (4 concise tabs):**
  1. **`About`** *(shown automatically on first launch so users immediately see the Disclaimer, Cygames ID reminder, GitHub/Sponsor buttons, and Contributors; subsequent launches open on `Home` for fast daily use, with a `Start tab` (`Home` / `About`) setting in `Advanced`)*
  2. **`Home`** *(Gakumas-style collapsible gradient-header settings cards)*
  3. **`Patcher`** *(Full Phase 3B Patcher Studio)*
  4. **`Advanced`** *(Debug/Expert toggles, Storage/Shizuku/Keystore, `eris.log` viewer, Appearance)*
- **Persistent Launch Game FAB (`>`):** Purple gradient circular FAB anchored bottom-right above `NavigationBar`, launching `jp.co.cygames.princessconnectredive` when installed (disabled + snackbar hint if not installed).

### Detailed Tab Layouts

#### Tab 1 — `About` (Landing / Credits / Sponsor)
- **Hero Card:** Circular Eris avatar (`fav_push_notif_129001.png` drawable) + title + subtitle (`Princess Connect! Re:Dive JP Localization Patcher & Runtime`).
- **WARNING Card:** Unofficial fan tool disclaimer; modifying the client may violate game ToS — proceed at your own risk; reminder to link **Cygames ID** before replacing Play Store installs.
- **Primary CTA Row (purple gradient pill buttons):**
  - **`GitHub`** → opens GitHub repository `ImaterialC/Eris`
  - **`Sponsor`** → opens a clean **Support / Sponsor** modal sheet featuring all 3 verified owner links from `FUNDING.yml`:
    - **Ko-fi:** handle `imaterial` (HTTPS Ko-fi page)
    - **Patreon:** handle `imaterial` (HTTPS Patreon page)
    - **PayPal:** handle `CorneliaCrimson` (HTTPS PayPal.me page)
- **About This Tool Card:** Concise factual summary of Eris + neutral build-flavor line (`This build includes Senbei on-device unpacking` vs `This build excludes Senbei and requires pre-unpacked libraries`, without locking a repo-wide license statement until finalized).
- **Project Contribution & Automatic Contributors (`ImaterialC/PriconneRe-TL`):**
  - Core links: **`ImaterialC / Cornelia`** (GitHub profile `ImaterialC`), **`PriconneRe-TL Repository`** (`ImaterialC/PriconneRe-TL`), **`All Translators & Contributors`** (`ImaterialC/PriconneRe-TL` contributors graph page).
  - **Automatic Contributors Grid (`ContributorsClient.kt`):**
    - Fetches the GitHub REST contributors endpoint for `ImaterialC/PriconneRe-TL` (`per_page=30`, filtering out `[bot]` accounts) via existing `OkHttpClient`, caches the JSON list locally in `filesDir/contributors_cache.json` with a **24-hour TTL** plus `ETag` / `If-None-Match` so 304 responses consume zero rate-limit quota and offline launches display the cached list instantly.
    - Renders contributor avatars (lightweight OkHttp + `BitmapFactory` disk-cached thumbnails in `cacheDir/avatars/`, avoiding heavy image-loader dependency bloat) and clickable chips opening each contributor's GitHub profile, with a graceful fallback button to the `ImaterialC/PriconneRe-TL` contributors graph if offline or rate-limited.

#### Tab 2 — `Home` (Collapsible Gradient-Header Cards)
Reusable `CollapsibleGradientCard(title, expanded, onToggle)` component:
1. **Basic Settings:**
   - Toggles synced to `config.json`: UI translation, MasterDB translation, Story translation, Texture replacement, Custom font, Text settings.
   - Note: *"Changes to `config.json` apply on next game restart."*
2. **Resource / Translation Pack Settings:**
   - Editable repository selector (`ImaterialC/PriconneRe-TL` default, custom HTTPS URL, in-memory bearer token dialog preserved from Phase 3B).
   - **`Check`** purple pill button → zero-quota `GitHubReleaseClient.fetchLatestManifest(...)`.
   - **Gakumas-style Translation Update Modal** showing `installed -> latest` version, `author`, `language`, `credits` viewer, `min_runtime_version` check, Core/Textures sizes, `Include textures` switch, and **`Cancel` / `OK`** buttons.
   - Installed version readout + **`Import local pack`** button (bundle ZIP or multi-file `eris-pack.json` + tier ZIPs).
   - Opt-in `Check updates on app open` toggle (default `false`).
3. **Story & Runtime Modules *(synced with Phase 4A-2 `config.json` schema)*:**
   - **`mod_story_instant_auto` card:**
     - `Enable Story Instant & Auto Module` (`enabled`, default `false`)
     - `Instant Text Reveal (No VN Typewriter)` (`instant_text_reveal`, default `true`)
     - Validated sliders / inputs matching C++ bounds:
       - `Base wait (ms)` (`auto_base_wait_ms`, default `450`, range `0..5000`)
       - `Wait per visible char (ms)` (`auto_ms_per_char`, default `40`, range `10..200`)
       - `Min wait (ms)` (`auto_min_wait_ms`, default `1000`, range `200..10000`)
       - `Max wait (ms)` (`auto_max_wait_ms`, default `12000`, range `1000..60000`, enforced `>= min`)
       - `Post-voice pad (ms)` (`auto_post_voice_pad_ms`, default `300`, range `0..5000`)
       - `Voice watchdog timeout (ms)` (`auto_voice_timeout_ms`, default `60000`, range `5000..180000`)
     - Live preview: *"50-char silent line ≈ 2,450 ms"*.
4. **Graphic Settings:**
   - `Unlock FPS (menus/stories)` (`fps_unlock`)
   - `Target FPS` segmented preset (`30` / `60`, clamped `[30, 60]` matching `runtime/src/core/config.cpp`).

#### Tab 3 — `Patcher` (Full Phase 3B Parity)
Preserves every existing `PatcherScreen.kt` capability restyled with `CollapsibleGradientCard`:
- **Game Files** (merged APK / split APKs / `.xapk` picker + `InputSplitDetector` inspection).
- **ARM64 Libraries** (Senbei on-device status vs pre-unpacked `libil2cpp.so` / `libnative.so` / custom `liberis.so` overrides).
- **Signature Conflict Banner** (Cygames ID warning + uninstall prompt).
- **Patch Options** (`Internal Storage Mode`, delivery chips: `Android installer`, `Shizuku`, `Save to file`, `Share`, full-width purple `Patch` button, live `Patch log` console & `Continue Android installation` button).

#### Tab 4 — `Advanced` (Debug, System & Diagnostics)
1. **Debug & Runtime Settings (`config.json`):**
   - `Enable Story Bundle Swap` (`enable_story_bundle_swap` — aligned with Phase 4A-1!)
   - `Enable Bundle Redirection` (`enable_bundle_redirection`)
   - `Dump Missing Strings` (`dump_missing_strings`)
   - `Allow Legacy Font Bundles (Risky)` (`allow_legacy_font_bundles`)
   - `Log Level` selector (`debug` / `info` / `warn` / `error`)
   - **`Show eris.log`** expandable monospace viewer + Refresh/Copy.
2. **Storage & Installation Setup:**
   - `Storage Mode` (`Android/media` vs opt-in `Internal Storage Mode` + permission / SAF `Select Eris folder` buttons).
   - `Unknown app sources` & `POST_NOTIFICATIONS` permission buttons.
   - `Shizuku` status & permission grant.
3. **Signing Key (`KeystoreManager`):**
   - SHA-256 fingerprint copy, Export `.p12`, Import `.p12` / `.jks`, Regenerate key (with destructive warning dialog).
4. **Appearance & App:**
   - `Theme` (`Dark` default / `Light` / `System`), `Use Material You dynamic color` (`false` default), `Show splash screen` (`true` default), `Start tab` (`Home` default after first launch / `About`).

---

## 5. Safe `<ErisDir>/config.json` Synchronization (`RuntimeConfigStore`)

Create `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/data/RuntimeConfigStore.kt` using `kotlinx.serialization.json.JsonObject` merge semantics:

1. **Non-destructive read-modify-write:** Parse existing `<ErisDir>/config.json` into a `MutableMap<String, JsonElement>` (creating defaults if absent); update **only** keys edited by the user, preserving unknown top-level keys, future Windows/iOS keys, and unknown blocks inside `"modules": { ... }`.
2. **Validation parity with C++ (`core/config.cpp` + Phase 4A Rev 2 §6):**
   - Clamp `target_fps` to `30..60`.
   - Enforce `mod_story_instant_auto` bounds: strictly positive `auto_ms_per_char`, `auto_min_wait_ms`, `auto_max_wait_ms`, `auto_voice_timeout_ms`; non-negative `auto_base_wait_ms`, `auto_post_voice_pad_ms`; `auto_min_wait_ms <= auto_max_wait_ms`.
3. **Cross-storage atomic writes:**
   - `ANDROID_MEDIA`: write `config.json.eris.tmp` → flush → atomic rename to `config.json`.
   - `INTERNAL_PROVIDER`: write `config.json.eris.tmp` via `ErisDocumentsProvider` → `renameDocument`.
4. **Parse error safety:** If an existing `config.json` on disk is malformed JSON, **refuse to silently wipe it**; display a clear warning banner with a `"Reset config.json"` confirmation action.

---

## 6. Clean Modular File Layout

- `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/`
  - `data/RuntimeConfigStore.kt` **[NEW]** — non-destructive `config.json` parser/merger/validator.
  - `data/ContributorsClient.kt` **[NEW]** — cached (`24h` TTL + `ETag`) GitHub contributors fetcher for `ImaterialC/PriconneRe-TL` + lightweight avatar disk cache.
  - `data/AppPreferences.kt` **[MODIFY]** — theme, dynamic color, splash, first-launch `seenAboutLanding`, start tab, auto-check prefs.
  - `storage/StorageAccessManager.kt` **[MODIFY]** — `readRuntimeConfigText()` / `writeRuntimeConfigAtomic(text)` for both storage modes.
  - `ui/theme/ErisTheme.kt` **[MODIFY]** — Astral Purple Dark default + Light + opt-in Dynamic Color.
  - `ui/components/ErisCards.kt` **[NEW]** — `CollapsibleGradientCard`, `GradientPillButton`, `TranslationUpdateDialog`, `SponsorDialog`, `LaunchGameFab`, `SplashOverlay`.
  - `ui/screens/AboutScreen.kt` **[NEW]** — Disclaimer, GitHub, Sponsor (`Ko-fi`/`Patreon`/`PayPal`), Project Contribution, automatic `PriconneRe-TL` Contributors.
  - `ui/screens/HomeScreen.kt` **[MODIFY]** — Basic, Resource/Pack, Modules (`mod_story_instant_auto`), Graphic cards.
  - `ui/screens/PatcherScreen.kt` **[MODIFY]** — Phase 3B parity with updated visual components.
  - `ui/screens/AdvancedScreen.kt` **[NEW]** *(replaces `SettingsScreen.kt`)* — Debug/Log/Storage/Shizuku/Keystore/Appearance.
  - `ui/ErisApp.kt` & `ui/ErisAppViewModel.kt` **[MODIFY]** — 4-tab bar (`About`, `Home`, `Patcher`, `Advanced`), top version header, Launch FAB, Update & Sponsor modals, `RuntimeConfigStore` & `ContributorsClient` state sync.
- `patcher/app/src/main/res/` — `drawable-nodpi/splash_eris.webp`, `drawable-nodpi/avatar_eris.webp`, `mipmap-*/ic_launcher*.png`, updated `values/strings.xml`, `values/themes.xml`.
- `docs/design/` **[MOVE]** — move root-level `Potrait.png`, `fav_push_notif_129001.png`, `still_unit_129031.*`, `thumb_chara_story_top_129031.png`, and `Screenshot_2026-12-28-*.webp` (reference screenshots into `docs/design/ref_gakumas/`).

---

## 7. Locked Owner Decisions (2026-12-28)

1. **Sponsor Links (verbatim from owner's `FUNDING.yml`):**
   - `ko_fi: imaterial`
   - `patreon: imaterial`
   - `custom: ["paypal.me/CorneliaCrimson"]`
2. **Project Contribution & Contributors:** Automatically synced from `ImaterialC/PriconneRe-TL` contributors (cached 24h + `ETag` + offline fallback to `ImaterialC/PriconneRe-TL` contributors graph), alongside `ImaterialC/Eris` repository link.
3. **Root Asset Housekeeping:** Confirmed — move root PNG/PSD/WebP files into `docs/design/` (lossless originals preserved in Git; compressed WebP/mipmap derivatives bundled in `patcher/app/src/main/res/`).
4. **Default Landing Tab:** Recommended hybrid — **First launch opens on `About`** (so new users see the Disclaimer, Cygames ID warning, GitHub/Sponsor, and Contributors once), **subsequent launches open on `Home`** for quick daily access, with a `Start tab` (`Home` / `About`) toggle in `Advanced`.
5. **License Text:** Confirmed neutral/factual build-flavor wording in `About` until a repository-wide license is selected.

---

## 8. Verification Plan

### Automated CI (`patcher-ci.yml` — runs on PR)
- All Phase 3A/3B gates stay green: `jvm-core-and-cli`, `three-way-pack-contract`, `senbei-bridge-rust`, `build-runtime-arm64`, `android-app-apk` (`assembleDebug` + unsigned R8 `assembleRelease` + `zipalign -c -P 16 -v 4` + `verify_apk.py --senbei true` + Priconne-only hygiene grep), `android-app-agpl-free` (`-PerisIncludeSenbei=false` + `verify_apk.py --senbei false`).
- Verify R8 keep rules for `RuntimeConfigStore` & `ContributorsClient` (`kotlinx.serialization` models).
- Confirm APK size impact of compressed `splash_eris.webp` + icon mipmaps stays compact (~+0.5–1.5 MB).

### Static / Host Sanity (before push)
- Lean unit checks on `RuntimeConfigStore` JSON merge/validation (preserving unknown keys, clamping ms ranges, refusing to overwrite malformed JSON).
- Verify all external URLs are HTTPS matching `FUNDING.yml` & `ImaterialC/{Eris,PriconneRe-TL}`, zero secrets, and zero `umamusume|tracen|hachimi|libsu|hachidroid` tokens in `patcher/app/src/`.

### Device / Emulator Smoke (MuMu Android 15 + Physical ARM64 Phone)
- Cold-launch splash renders cleanly without clipping or ANR; adaptive icon renders cleanly across masks.
- First launch lands on `About`, second launch lands on `Home`; `Sponsor` modal opens Ko-fi/Patreon/PayPal; Contributors grid loads & caches `ImaterialC/PriconneRe-TL` contributors and falls back cleanly offline.
- Editing `mod_story_instant_auto` sliders + `enable_story_bundle_swap` writes valid `<ErisDir>/config.json` in **both** `ANDROID_MEDIA` and `INTERNAL_PROVIDER` modes without dropping unknown keys; Priconne cold-boot reads updated values in `eris.log`.
- Full Phase 3B regression: 1-tap Senbei patch, Shizuku/SessionInstaller, local pack import, Update modal `Cancel`/`OK`, Keystore export/import, Launch FAB (`>`).
