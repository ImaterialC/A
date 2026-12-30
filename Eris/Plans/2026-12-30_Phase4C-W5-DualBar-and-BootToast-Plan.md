# Phase 4C W5 & Practical 1-Click Eris — Implementation Plan (Rev 2)

- **Date:** 2026-12-30 (WIB)
- **Author:** Lead Web AI (updated with Owner Decisions on `ImaterialC/Eris` `main@0dc1144dcabcaf716f055936956f0806824e4c17`)
- **Roadmap Anchor:** `ImaterialC/A@903661dd9de8e1e32ed0b9106ce3eab3bd6029ae` (`Eris/Plans/2026-12-28_Phase4-Master-Roadmap-and-Wishlist.md`, Section 3 W5)
- **Owner Decisions Locked (2026-12-30):**
  1. **Boot Toast Icon:** Use **Chibi Eris** (`docs/design/fav_push_notif_129001.png` downscaled & embedded cleanly inside `ErisBootToast.java` in `game-bridge`).
  2. **Practical, Zero-Config Defaults (No Forced Modular Micromanagement):** Modular toggles stay available in Settings for power users, but fresh installs default to **complete ready-to-play EN** (`Include textures = true`, `enable_story_bundle_swap = true`) with a **1-click Install / Update All** UX and clean `ImaterialC/Eris-Release` storefront (1 unmistakable primary Android APK link at top, technical assets tucked away).
  3. **Both Priconne JP `5372` (`qoopy.leadrdrk.com`) Automation Tracks:**
     - **Track A (In-App 1-Click Auto-Fetch + Patch):** Eris app fetches Priconne JP (`5372`) from `qoopy.leadrdrk.com`, patches/signs/installs on-device, and installs the full EN pack in one flow.
     - **Track B (GitHub Actions Auto-Build Pre-Patched `.xapk`):** Automated CI workflow fetches JP `5372` from `qoopy.leadrdrk.com`, patches via `eris-patcher-cli.jar` + `eris-senbei-cli` + latest `liberis.so`, signs with a persistent game signing keystore, and publishes a ready-to-install `.xapk`.
  4. **Quota Discipline:** Batch Chores/MuMu QA after waves accumulate rather than burning a Chores run per small PR.

---

## Execution Split (2 Clean Waves — Zero Hallucinated Endpoints)

Because `patcher/` W5 + zero-config defaults are **100% verified against `main@0dc1144`**, while `https://qoopy.leadrdrk.com/` (`5372`) live HTTP/API endpoints, XAPK structure, CI runner reachability, and Track B signing-key continuity are **`UNVERIFIED`**, execution splits cleanly into **Wave 1 (ready to code now)** and **Wave 2 (read-only `/plan` first to verify `qoopy.leadrdrk.com` live)**:

| Wave | Scope | Status |
| :--- | :--- | :--- |
| **Wave 1** (`feat/phase4c-w5-practical-ux`) | 1. Localify-style **Dual-Bar Progress** (`patcher-core` + `patcher/app`)<br>2. **Chibi Eris Cold-Boot Toast Pill** (`patcher/game-bridge`)<br>3. **Zero-Config Practical Defaults** (`Include textures = true`, `enable_story_bundle_swap = true`, 1-tap complete setup/update)<br>4. **Clean `Eris-Release` Storefront** (unmistakable single primary APK download link in `patcher-ci.yml` notes & `Eris-Release/README.md`) | **READY TO CODE NOW** (off `main@0dc1144`) |
| **Wave 2** (`feat/phase4c-qoopy-5372-autopatch`) | 1. Verify live `https://qoopy.leadrdrk.com/` (`5372`) API/download behavior & CI reachability<br>2. Design & implement **Track A** (in-app 1-click JP `5372` fetch → patch → install → full EN pack)<br>3. Design & implement **Track B** (GitHub Actions scheduled/dispatch pre-patched `.xapk` pipeline + signing-key continuity & safe distribution target) | **REQUIRES `/plan` FIRST** (inspect `qoopy.leadrdrk.com` before coding) |

---

## Wave 1 Details — Practical UX, Dual-Bar Progress & Chibi Eris Boot Toast

### 1. Localify-Style Dual-Bar Progress (`patcher-core` + `patcher/app`)
- **`PackProgress.kt` (`patcher-core`):** Pure JVM contract (`title`, `stageIndex`, `stageTotal`, `stageLabel`, `detailCurrent`, `detailTotal`, `detailUnit = BYTES|FILES|NONE`, `detailText`).
- **`PackInstaller.kt`:** Backward-compatible optional `onProgress: (PackProgress) -> Unit = {}` on `installFromRemote` & `installFromLocalDir`. Computes dynamic `stageTotal` from changed tiers, forwards throttled `TierDownloader` byte progress (`>= 256 KB` or `>= 75 ms` or completion), and emits per-file extraction/verification progress (`extractedCount / totalEntries`).
- **`ProviderMirror.kt` & `StorageAccessManager.kt`:** Add progress callbacks to `snapshot` (indeterminate count) and `commit` (determinate changed+deleted file count) and offset stages cleanly for local imports and `INTERNAL_PROVIDER` syncs.
- **`DualProgressCard.kt`, `ErisAppViewModel.kt`, `AppSelfUpdater.kt`, `ErisApp.kt`:**
  - Astral Purple `DualProgressCard`: Top bar (`Stage X / Y`, smoothly blended with active step) + Bottom bar (`18.4 / 42.8 MB · 43%` or `1,240 / 2,380 files`, indeterminate only when total unknown).
  - Wired to pack install/update, App Self-Update (`1/3 Download` → `2/3 Verify` → `3/3 Installer`), and remote `liberis.so` download.

### 2. Chibi Eris Cold-Boot Toast Pill (`patcher/game-bridge`)
- **`ErisBootToast.java`** (pure Java 17 against `android.jar`, strictly inside `dev.imaterial.cornelia.eris.bridge`, keeping `eris-bridge.dex` well under `DexInjector`'s 256 KB ceiling):
  - Embed a small downscaled PNG byte array (~48×48 or 64×64, ~4–8 KB) derived from `docs/design/fav_push_notif_129001.png` (Chibi Eris) decoded with `BitmapFactory.decodeByteArray` (clipped circular/rounded via `Outline` / `Canvas`).
  - Triggered once per cold launch in `ErisApplication.onCreate()` (main process only) via one-shot `Application.ActivityLifecycleCallbacks`.
  - Reads optional `"version"` from `<primaryDir>/translations/installed-state.json` on a short daemon thread (bounded <= 4 KB, never blocking Unity startup).
  - Attaches a non-focusable, non-clickable, touch-passthrough Astral Purple dark pill (`#E61E1833`, `24dp` radius, Chibi Eris icon + `"liberis.so loaded · <version>"` or red error pill if `liberis.so` failed) to the first resumed Activity's `decorView` (bottom-center + system inset margin), fades in 220 ms → holds 2.8 s → fades out 300 ms → removes cleanly and unregisters callbacks (zero Activity leak).
  - Fully guarded by `try/catch (Throwable)` with safe fallback to `Toast.makeText` / log-only so it can never crash Priconne JP.

### 3. Zero-Config Practical Defaults & 1-Tap Complete Setup (`patcher/app` + `runtime/src/core/config.h`)
- **Textures ON by default:** Change `AppPreferences.textures` default from `false` → `true` for fresh installs (respecting explicit user preference if already saved).
- **Story Bundle Swap ON by default:** Enable `enable_story_bundle_swap = true` in `RuntimeConfigStore.defaults` (and check `runtime/src/core/config.h` default parity so a freshly generated `config.json` automatically uses the Full Stories pack without asking users to dig into Advanced → Debug!).
- **1-Tap Complete Pack Install / Update:** When the user taps the primary pack install/update action in `UpdatesCard` or `SetupReadiness` / `PacksScreen`, install the complete bundle (Core + Full Stories + Textures) in one tap without requiring separate manual toggling (still allowing advanced users to toggle Textures off in Packs or customize modules in Settings).

### 4. Clean `ImaterialC/Eris-Release` Storefront (`patcher-ci.yml` + `Eris-Release/README.md`)
- Update `patcher-ci.yml` public release body generator (both `nightly` and `v*` stable) so the top of every GitHub Release displays a single unmistakable **Download Eris (Android)** link pointing straight to `eris-app-senbei-<stamp>.apk` (and short 3-step install note), while listing AGPL-free, `liberis.so`, CLI `.jar`, and manifest files clearly under a collapsed `<details><summary>Developer & alternative builds</summary>` section.
- Update `ImaterialC/Eris-Release/README.md` (Tier 1 autonomous edit) with the same single-click primary download link so visitors are never confused by the raw asset list.

---

## Wave 2 Preview — `qoopy.leadrdrk.com` (`5372`) Track A + Track B (Requires `/plan` First)

Open engineering questions to verify in Wave 2's read-only `/plan` before coding:
1. **Live `qoopy.leadrdrk.com` (`5372`) Contract:** Inspect actual endpoints, metadata/version JSON, direct APK vs split XAPK download URLs, headers/Cloudflare behavior from both Android `OkHttp` and GitHub Actions `ubuntu-latest`, and integrity verification (SHA-256 / package name `jp.co.cygames.princessconnectredive` / versionCode validation).
2. **Signing-Key Continuity (Critical UX Invariant):**
   - Pre-patched `.xapk` built in GitHub Actions (Track B) must be signed with a **consistent persistent keystore** (e.g., dedicated secret `ERIS_GAME_KEYSTORE_B64` or documented choice) so future Track B `.xapk` releases update each other in-place without losing Cygames data.
   - Define clean interaction between Track B (CI-signed `.xapk`) and Track A (device-signed via Eris app's `.p12`) so users switching or running both never hit a confusing `Signature conflict` wall.
3. **Distribution & DMCA Safety for Track B `.xapk`:** Decide whether Track B publishes `.xapk` to a dedicated/external mirror, GitHub Actions artifact/release, or separate channel, and how the Eris Discord announcer posts it.
4. **End-to-End 1-Tap Flow for Track A:** Combine `Fetch JP 5372 from qoopy` → `Senbei Unpack & Patch` → `Install Priconne JP` → `Install Complete EN Pack` into one smooth dual-bar flow inside Eris App.

---

## Verification & Quota Batching Plan

- **Wave 1 CI (Free GitHub Actions):** `:game-bridge:build`, `:patcher-core:test` (new `PackProgress` + `DexInjector` size/descriptor checks), `:app:assembleRelease` + `:app:testDebugUnitTest` + `verify_apk.py` on both Senbei and AGPL-free.
- **Batched Chores / MuMu `#0` QA:** Defer live MuMu QA until Wave 1 (and optionally Wave 2) are built in CI, then verify PR #27 Gate B/C + Wave 1 Dual-Bar + Chibi Eris Boot Toast + Zero-Config Defaults (+ Wave 2 `qoopy` `5372`) in **one** consolidated Chores run.
