# Eris Phase 4B — Android UI Overhaul, Rebrand & Module Config Plan

- **Date:** 2026-12-28
- **Status:** Draft Plan (ready for owner input on §7 Open Questions before implementation)
- **Target Repo / Baseline:** `ImaterialC/Eris` (`main` @ `53433f508a29478b8635e51a9522b0ac50b341d6`, advancing to post-4A-1 HEAD when 4A-1 merges)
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

Transform the Phase 3B functional skeleton (`patcher/app/`) into **Eris: Priconne Re:TL Localify Android** — a polished, **purple-dominant, Dark-Mode-default** Material 3 Compose app inspired by `chinosk6/gakuen-imas-localify` (`v3.5.0`), wired cleanly to the live `<ErisDir>/config.json` runtime settings (including Phase 4A-2's `modules.mod_story_instant_auto` block) while preserving **100%** of Phase 3B's patching, signing, Shizuku, PackageInstaller, XAPK export, Internal Storage Mode (`ErisDocumentsProvider`), and AGPL-3.0-only Senbei build isolation (`-PerisIncludeSenbei=true|false`).

### In Scope
1. Rebrand visible app name, launcher icon (`fav_push_notif_129001.png`), and opening splash screen (`Potrait.png`).
2. Replace generic Material 3 / dynamic-first colors with a cohesive **Eris Astral Purple Dark** theme (default Dark Mode, optional Light Mode & Dynamic Color toggles).
3. Reorganize navigation and cards around the Gakumas Localify layout: **About** (landing with Disclaimer, GitHub, Sponsor button, Project Contribution & Contributors), **Home** (Version header, collapsible gradient-header cards for Basic, Resource/Packs + Update diff modal, Runtime Modules, and Graphics/FPS), **Advanced** (MasterDB/Story/Bundle/Texture/Font/Debug switches, Clear/Export/Dump toggles, `eris.log` viewer, Storage/Shizuku/Keystore), and **Patcher** (full Phase 3B Patcher Studio), plus a persistent **Launch Game FAB (`>`)**.
4. Add a schema-safe **`ConfigManager`** reading/merging/writing `<ErisDir>/config.json` across both `ANDROID_MEDIA` and `INTERNAL_PROVIDER` (`ErisDocumentsProvider`) storage modes without clobbering unknown keys or future platform-neutral fields.
5. Tidy root-level design/reference images in `ImaterialC/Eris` (`Potrait.png`, `fav_push_notif_129001.png`, `still_unit_129031.*`, `thumb_chara_story_top_129031.png`, `Screenshot_2026-12-28-*.webp`) into `docs/design/` (confirm move vs. keep in §7).

### Out of Scope
- Changing `applicationId` (`dev.imaterial.cornelia.eris`), `ErisDocumentsProvider` authority (`<pkg>.eris.documents`), or `patcher-core` APK/XAPK binary formats.
- Modifying `runtime/` C++ hook behavior or `compiler/` pack schemas (Phase 4A-2 / 4C own those).
- License text finalization (deferred — owner replied "no comment" on 2026-12-28; keep license notice neutral/configurable until decided).
- Windows / iOS GUI implementations (Phase 5 / 6; only preserve shared `config.json` JSON key parity here).

---

## 2. Verified Design Assets & Current App Baseline (`53433f50`)

### Source Assets Already in `ImaterialC/Eris` Root
| Asset File | Intended Role | Packaging Note |
| :--- | :--- | :--- |
| `fav_push_notif_129001.png` | Adaptive launcher icon foreground/legacy icon | Process into mipmap densities (`mdpi`–`xxxhdpi`) + adaptive icon inset so rounded masks don't clip eyes/roses. |
| `Potrait.png` | Opening splash screen hero artwork (exact repo spelling) | Convert/scale to compressed WebP (e.g., `res/drawable-nodpi/splash_eris.webp`, ~1080p height, quality ~85) to keep APK size lean while staying sharp. |
| `still_unit_129031.png`, `still_unit_129031.psd`, `thumb_chara_story_top_129031.png` | Optional banner/card artwork & source PSD | Keep `.psd` strictly under `docs/design/` (never bundle into APK). Optionally use compressed crop of `thumb_chara_story_top_129031.png` as compact hero accent if helpful. |
| `Screenshot_2026-12-28-16-04-03-296_*.webp` | Reference: About / Warning / GitHub / Project Contribution | Reference only (`docs/design/ref_gakumas/`). |
| `Screenshot_2026-12-28-16-04-05-381_*.webp` | Reference: Contributors avatars | Reference only. |
| `Screenshot_2026-12-28-16-04-12-414_*.webp` | Reference: Home (Basic, Resource + Check, Graphic, Launch FAB) | Reference only. |
| `Screenshot_2026-12-28-16-04-17-930_*.webp` | Reference: Advanced (Debug, MasterDB, Clear/Export/Dump) | Reference only. |
| `Screenshot_2026-12-28-15-51-32-990_*.webp` | Reference: Translation Update confirmation modal | Reference only. |

### Existing `patcher/app/` Files to Evolve
- `MainActivity.kt` — `enableEdgeToEdge()`, hosts `ErisTheme { ErisApp() }`; add brief splash overlay state.
- `res/values/strings.xml`, `res/values/themes.xml`, `res/mipmap-anydpi-v26/ic_launcher.xml`, `res/mipmap-anydpi/ic_launcher.xml` — rebrand string (`Eris: Priconne Re:TL Localify Android`), dark window background (`#120E1D`), new Eris icon.
- `data/AppPreferences.kt` — add `themeMode` (`DARK` default, `LIGHT`, `SYSTEM`), `useDynamicColor` (`false` default so purple brand leads), `showSplashIntro` (`true` default), `autoCheckPackUpdates` (`false` default), and `firstRunTab` (`ABOUT` vs `HOME`).
- `storage/StorageAccessManager.kt` & `storage/ProviderMirror.kt` — add `readConfigJson()` and atomic `writeConfigJson(content)` (`.eris.tmp` rename) for `<ErisDir>/config.json` in both `ANDROID_MEDIA` and `INTERNAL_PROVIDER` modes.
- `ui/theme/ErisTheme.kt`, `ui/ErisApp.kt`, `ui/ErisAppViewModel.kt`, `ui/screens/{HomeScreen,PacksScreen,PatcherScreen,SettingsScreen}.kt` — redesign into the Gakumas-inspired purple dark layout with zero loss of Phase 3B features.
- Keep `patcher/app/build.gradle.kts` on verified `AGP 9.4.1`, `Compose BOM 2026.03.00`, `compileSdk = 36`, `targetSdk = 36`, `minSdk = 24`, and `proguard-rules.pro` rules intact.

---

## 3. Visual Theme & Brand System (Purple Dominant, Dark Default)

Replace the current warm gold/plum fallback and default-on dynamic color in `ErisTheme.kt` with a dedicated **Eris Astral Purple** palette derived from `Potrait.png` and `fav_push_notif_129001.png`:

- **Dark Mode (Default):**
  - `background` / `surface`: `#120E1D` (deep twilight violet)
  - `surfaceContainerLow`: `#181327` · `surfaceContainer`: `#201A34` · `surfaceContainerHigh`: `#2A2244`
  - `primary`: `#C084FC` (vibrant astral purple) · `onPrimary`: `#24083F`
  - `primaryContainer`: `#4C2A78` · `onPrimaryContainer`: `#F3E8FF`
  - `secondary`: `#F472B6` (Eris magenta-rose hair accent) · `onSecondary`: `#3B0722`
  - `secondaryContainer`: `#5A2444` · `onSecondaryContainer`: `#FCE7F3`
  - `outline`: `#4A3F6B` · `error`: `#FB7185`
  - **Collapsible Card Header Gradient (Gakumas-style):** Horizontal violet-to-orchid gradient (`#7C3AED` → `#A855F7` → `#C084FC` with soft translucent sparkle/diamond corner accent, dark-safe white text).
- **Light Mode (Optional):** Soft lavender surface (`#F7F3FF`), card `#FFFFFF`, `primary` `#7C3AED`, gradient header `#7C3AED` → `#C084FC`.
- **Dynamic Color:** Off by default (`useDynamicColor = false`) so the purple Eris identity is consistent across Android 12–17; user may toggle on in `Advanced`.
- **Typography:** Preserve clean sans-serif hierarchy; tabular numerals for versions, sizes, FPS, and millisecond sliders.

---

## 4. Navigation & Screen Architecture (Gakumas-Inspired + Full Phase 3B Parity)

### Splash Screen (Opening)
- Uses compressed `splash_eris.webp` (from `Potrait.png`) with soft bottom purple-to-`#120E1D` scrim, app title `Eris: Priconne Re:TL Localify Android`, runtime/app version badge, and subtle loading progress indicator.
- Runs non-blocking (~1.0–1.2 s max or exits immediately when tap-to-skip / initial `vm.refresh()` completes). Never stalls cold app open on slow storage queries or network requests.
- Controlled by `showSplashIntro` preference (default `true`). Note: avoid bundling uncompressed multi-MB PNGs; verify APK delta stays compact.

### Persistent Top Header & Bottom Navigation
- **Top Status Header (compact, shared across tabs):**
  - Line 1: **`Eris: Priconne Re:TL Localify Android`** + app version (`v0.1.0 (1)`)
  - Line 2: `Pack / Assets version: <version or Not installed>` · `Textures: <Enabled (N) / Core only / Unknown>`
  - Compact status pills: Game signature match, Runtime (`liberis.so`), Storage access, Senbei mode (`On-device` vs `AGPL-free`).
- **Bottom Navigation Bar (4 concise tabs — keeps Patcher easily reachable without burying it inside Advanced):**
  1. **`About`** *(default landing tab on first launch, matching user's request for GitHub/Contribution/Sponsor front-and-center; switches to remembering last tab or configurable `Start on Home`)*
  2. **`Home`** *(Gakumas-style collapsible gradient-header settings cards)*
  3. **`Patcher`** *(Phase 3B Patcher Studio — splits/XAPK picker, Senbei/overrides, signature preflight, Shizuku/Session/Save/Share, live log console)*
  4. **`Advanced`** *(Debug/Expert toggles, Storage/Shizuku/Keystore, `eris.log` viewer, Theme options)*
- **Persistent Floating Action Button (`>`):** Purple gradient circular FAB anchored bottom-right (above `NavigationBar`), launching `jp.co.cygames.princessconnectredive` immediately when installed (disabled + tooltip snackbar if not installed). Matches Gakumas Localify's iconic `>` launcher button.

### Detailed Tab Layouts

#### Tab 1 — `About` (Landing / Credits / Sponsor)
- **Hero Card:** Compact Eris avatar (`fav_push_notif_129001.png` circular crop) + title + subtitle (`Princess Connect! Re:Dive JP Localization Patcher & Runtime`).
- **WARNING Card:** Clear disclaimer that this is an unofficial fan tool; modifying the game client may violate game ToS — proceed at your own risk; remind users to link **Cygames ID** before replacing Play Store installs.
- **Primary CTA Row (full-width purple gradient buttons):**
  - **`GitHub`** → opens `https://github.com/ImaterialC/Eris`
  - **`Sponsor`** → opens owner-configured sponsor URL (placeholder guarded until confirmed in §7; hides or shows disabled tooltip if unset — never ship a fake link)
- **About This Tool Card:** Concise summary of Eris (Android non-root + shared Schema v1 packs targeting future Windows/iOS parity) and build flavor badge (`Senbei On-Device` vs `Pre-Unpacked / AGPL-Free`).
- **Project Contribution Card:** Pill-button rows (matching Gakumas reference) for core roles + links (exact list pending §7 confirmation; e.g., Eris maintainer, PriconneRe-TL team, Dobby / Senbei / ARSCLib / Shizuku acknowledgments).
- **Contributors Section:** Clean avatar/chip strip (avoid hardcoding unauthenticated live GitHub API calls that hit 60/hr rate limits; ship static curated list or optional manual refresh button using zero-quota metadata).

#### Tab 2 — `Home` (Collapsible Gradient-Header Cards)
Reusable `CollapsibleGradientCard(title, expanded, onToggle)` component:
1. **Basic Settings:**
   - Master enable/disable toggles synced to `config.json`: UI translation, MasterDB translation, Story translation, Texture replacement, Custom font, Text settings.
   - Quick note: *"Changes to `config.json` apply on next game restart."* + subtle `Save` / auto-save status chip.
2. **Resource / Translation Pack Settings:**
   - Repository selector chip list (`ImaterialC/PriconneRe-TL` default, editable + custom HTTPS URL + in-memory bearer token dialog preserved from Phase 3B).
   - **`Check`** purple pill button → zero-quota `GitHubReleaseClient.fetchLatestManifest(...)`.
   - When an update or fresh pack is available, open the **Gakumas-style Translation Update Modal** showing `current -> latest` version, `author`, `language`, `credits` viewer, `min_runtime_version` compatibility check, Core/Textures download sizes, `Include textures` switch, and **`Cancel` / `OK`** buttons.
   - Installed version readout + **`Import local pack`** button (bundle ZIP or multi-file `eris-pack.json` + tier ZIPs, preserving Phase 3B behavior).
   - Opt-in `Check updates on app open` toggle (off by default to respect zero-surprise networking).
3. **Story & Runtime Modules *(synced with Phase 4A-2 `config.json` schema)*:**
   - **`mod_story_instant_auto` card:**
     - `Enable Story Instant & Auto Module` switch (`enabled`, default `false` matching Rev 2)
     - `Instant Text Reveal (No VN Typewriter)` switch (`instant_text_reveal`)
     - Sliders / numeric inputs with exact ms readout & validation matching C++ bounds:
       - `Base wait (ms)` (`auto_base_wait_ms`, default `450`)
       - `Wait per visible char (ms)` (`auto_ms_per_char`, default `40`, e.g., 10–200)
       - `Min wait (ms)` (`auto_min_wait_ms`, default `1000`)
       - `Max wait (ms)` (`auto_max_wait_ms`, default `12000`)
       - `Post-voice pad (ms)` (`auto_post_voice_pad_ms`, default `300`)
       - `Voice watchdog timeout (ms)` (`auto_voice_timeout_ms`, default `60000`)
     - Live preview line: *"50-char silent line ≈ 2,450 ms"* (computed directly from the same clamp formula so users immediately feel the slider effect).
   - Future modules slot (read-only placeholder note or hidden until Phase 4C adds them; no fake dead switches).
4. **Graphic Settings:**
   - `Unlock FPS (menus/stories)` toggle (`fps_unlock`)
   - `Target FPS` input/segmented preset (`30` / `60`, clamped `[30, 60]` matching `runtime/src/core/config.cpp` — keep note that battle stays native 30/60 safe).

#### Tab 3 — `Patcher` (Full Phase 3B Parity)
Preserves every existing `PatcherScreen.kt` capability restyled with `CollapsibleGradientCard`:
- **Game Files** (merged APK / split APKs / `.xapk` picker + `InputSplitDetector` inspection).
- **ARM64 Libraries** (Senbei on-device status vs pre-unpacked `libil2cpp.so` / `libnative.so` / custom `liberis.so` overrides).
- **Signature Conflict Banner** (Cygames ID warning + uninstall prompt).
- **Patch Options** (`Internal Storage Mode` toggle, delivery chips: `Android installer`, `Shizuku`, `Save to file`, `Share`, full-width purple `Patch` button, live `Patch log` console & `Continue Android installation` button).

#### Tab 4 — `Advanced` (Debug, System & Diagnostics)
1. **Debug & Logging Settings (`config.json`):**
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
   - `Theme` (`Dark` default / `Light` / `System`), `Use Material You dynamic color` (`false` default), `Show splash screen`, `Start tab` (`About` / `Home`).

---

## 5. Safe `<ErisDir>/config.json` Synchronization (`ConfigManager`)

Create `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/data/RuntimeConfigStore.kt` using `kotlinx.serialization.json.JsonObject` merge semantics (NOT full-object overwrite from a narrow Kotlin data class):

1. **Non-destructive read-modify-write:** Parse existing `<ErisDir>/config.json` into a `MutableMap<String, JsonElement>` (creating defaults if absent); update **only** keys edited by the user, preserving unknown top-level keys, future Windows/iOS keys, and unknown blocks inside `"modules": { ... }`.
2. **Validation parity with C++ (`core/config.cpp` + Phase 4A Rev 2 §6):**
   - Clamp `target_fps` to `30..60`.
   - Reject/clamp `mod_story_instant_auto` durations: strictly positive `auto_ms_per_char`, `auto_min_wait_ms`, `auto_max_wait_ms`, `auto_voice_timeout_ms`; non-negative `auto_base_wait_ms`, `auto_post_voice_pad_ms`; enforce `auto_min_wait_ms <= auto_max_wait_ms`.
3. **Cross-storage atomic writes:**
   - `ANDROID_MEDIA`: write `config.json.eris.tmp` → flush → atomic rename to `config.json`.
   - `INTERNAL_PROVIDER`: write `config.json.eris.tmp` via `ErisDocumentsProvider` → `renameDocument` (reusing the provider's atomic `.eris.tmp` replacement support).
4. **Parse error safety:** If an existing `config.json` on disk is malformed JSON, **refuse to silently wipe it**; surface a clear warning banner with a `"Reset config.json"` confirmation action.

*(Schema reference for `enable_story_bundle_swap` and `modules.mod_story_instant_auto` matches Phase 4A-1 handoff `7c8508fa` and Phase 4A Rev 2 §6 `1f9f5159`.)*

---

## 6. Clean Modular File Layout (`patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/`)

- `data/RuntimeConfigStore.kt` **[NEW]** — non-destructive `config.json` parser/merger/validator (unit-testable pure JVM helpers where practical).
- `data/AppPreferences.kt` **[MODIFY]** — theme, dynamic color, splash, start tab, auto-check prefs.
- `storage/StorageAccessManager.kt` **[MODIFY]** — expose `readRuntimeConfigText()` / `writeRuntimeConfigAtomic(text)` for both storage modes.
- `ui/theme/ErisTheme.kt` **[MODIFY]** — Astral Purple Dark default + Light + opt-in Dynamic Color.
- `ui/components/ErisCards.kt` **[NEW]** — `CollapsibleGradientCard`, `GradientPillButton`, `TranslationUpdateDialog`, `LaunchGameFab`, `SplashOverlay`.
- `ui/screens/AboutScreen.kt` **[NEW]** — Disclaimer, GitHub, Sponsor, Project Contribution, Contributors.
- `ui/screens/HomeScreen.kt` **[MODIFY]** — Basic, Resource/Pack, Modules (`mod_story_instant_auto`), Graphic cards.
- `ui/screens/PatcherScreen.kt` **[MODIFY]** — Phase 3B parity with updated visual components.
- `ui/screens/AdvancedScreen.kt` **[NEW]** *(replaces/absorbs `SettingsScreen.kt` cleanly)* — Debug/Log/Storage/Shizuku/Keystore/Appearance.
- `ui/ErisApp.kt` & `ui/ErisAppViewModel.kt` **[MODIFY]** — 4-tab bar (`About`, `Home`, `Patcher`, `Advanced`), top version header, Launch FAB, Update modal, `RuntimeConfigStore` state sync.
- `res/` — `drawable-nodpi/splash_eris.webp`, `mipmap-*/ic_launcher*.png`, updated `values/strings.xml`, `values/themes.xml`.
- `docs/design/` **[MOVE — confirm §7]** — tidy root-level source PNG/PSD/WebP references.

---

## 7. Open Questions (Confirm Before Coding Phase 4B)

1. **Sponsor URL(s):** Exact link(s) to bind to the **`Sponsor`** button on `About` (e.g., GitHub Sponsors, Ko-fi, Trakteer, Saweria, Patreon)?
2. **Project Contribution & Contributors List:** Exact names, roles, and links to feature (e.g., `ImaterialC / Cornelia`, `PriconneRe-TL` team, upstream inspirations/libraries)?
3. **Root Asset Housekeeping:** OK to move root-level `Potrait.png`, `fav_push_notif_129001.png`, `still_unit_129031.*`, `thumb_chara_story_top_129031.png`, and `Screenshot_2026-12-28-*.webp` into `docs/design/` inside the Phase 4B PR (keeping originals lossless while shipping compressed Android assets in `patcher/app/src/main/res/`)?
4. **Default Landing Tab:** Confirm starting on **`About`** on first launch (with option in `Advanced` to switch start tab to `Home`), or always `About`?
5. **License Text in `About`:** Currently deferred ("no comment"). Keep the About build-flavor line factual & neutral without locking a repo-wide license statement until you decide?

---

## 8. Verification Plan

### Automated CI (`patcher-ci.yml` — runs on PR)
- All Phase 3A/3B gates stay green: `jvm-core-and-cli`, `three-way-pack-contract`, `senbei-bridge-rust`, `build-runtime-arm64`, `android-app-apk` (`assembleDebug` + unsigned R8 `assembleRelease` + `zipalign -c -P 16 -v 4` + `verify_apk.py --senbei true` + Priconne-only hygiene grep), `android-app-agpl-free` (`-PerisIncludeSenbei=false` + `verify_apk.py --senbei false`).
- Check R8 keep rules for any new `kotlinx.serialization` / `JsonObject` models in `RuntimeConfigStore`.
- Confirm APK size impact of compressed `splash_eris.webp` + icon mipmaps stays reasonable (~+0.5–1.5 MB).

### Static / Host Sanity (before push)
- Clean unit check on `RuntimeConfigStore` JSON merge/validation (preserving unknown keys, clamping ms ranges, refusing to overwrite malformed JSON).
- Verify all external URLs are HTTPS with zero placeholders/fake sponsor links, zero secrets, and zero `umamusume|tracen|hachimi|libsu|hachidroid` tokens in `patcher/app/src/`.

### Device / Emulator Smoke (MuMu Android 15 + Physical ARM64 Phone)
- Cold-launch splash renders cleanly on portrait/tablet aspect ratios without clipping or ANR.
- Icon displays cleanly on Android adaptive icon masks (circle, squircle, rounded square).
- `About` buttons (`GitHub`, `Sponsor`, contributor links) open external browser; `Launch Game FAB (>)` launches Priconne JP.
- Editing `mod_story_instant_auto` sliders + `enable_story_bundle_swap` writes valid `<ErisDir>/config.json` in **both** `ANDROID_MEDIA` and `INTERNAL_PROVIDER` modes without dropping unknown keys; Priconne cold-boot reads the updated values in `eris.log`.
- Full Phase 3B regression: 1-tap Senbei patch, Shizuku/SessionInstaller, local pack import, Update modal `Cancel`/`OK`, Keystore export/import.
