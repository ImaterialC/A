# Phase 4C Wave 2 — Practical 1-Click Priconne JP (`5372`) Acquisition, Auto-Patch & Pre-Patched XAPK Plan (Final Lean IP)

- **Date:** 2026-12-30 (WIB)
- **Author:** Lead Web AI (streamlined IP replacing sprawling multi-milestone draft; locked to `ImaterialC/Eris` `main@0dc1144dcabcaf716f055936956f0806824e4c17`)
- **Prerequisite / Companion Plan:** Wave 1 (`ImaterialC/A@213ec1dc` — Dual-Bar Progress, Chibi Eris Boot Toast, Zero-Config Complete EN Defaults, Clean Storefront)
- **Target Scope:** `patcher/patcher-core`, `patcher/app`, `scripts/ci/`, and `.github/workflows/game-xapk-ci.yml` (zero edits to `runtime/`, `Archive/`, or `Apk/`).

---

## 1. Locked Owner Decisions (No Re-Opening)

1. **Both Tracks Active:**
   - **Track A (Default for fresh installs):** Eris Android app fetches stock Priconne JP (`5372` / `jp.co.cygames.princessconnectredive`), patches & signs locally with the user's personal `.p12`, installs via Android `PackageInstaller`, and installs the complete EN pack (Core + Full Stories + Textures) in one continuous dual-bar flow.
   - **Track B (CI Pre-Patched `.xapk`):** Automated GitHub Actions workflow fetches stock Priconne JP (`5372`), patches with `eris-patcher-cli.jar` + `eris-senbei-cli` + latest `liberis.so` + latest `eris-bridge.dex`, signs with a **dedicated persistent game keystore** (`ERIS_GAME_KEYSTORE_B64`), and publishes to **`ImaterialC/Eris-Release`** under rolling tag **`game-jp-latest`** (`--prerelease --latest=false`) with manifest **`eris-game.json`**.
2. **Eris = Single Companion App for Both Tracks:** Track B `.xapk` contains ONLY the patched game APKs (not the EN pack); Eris installs/updates the complete EN pack independently for both Track A and Track B users.
3. **Automatic Signer-Aware Routing (`Install / Update All`):**
   - **No game installed:** Start Track A (offer Track B automatically if AGPL-free / Senbei unavailable or local patching fails).
   - **Installed game matches local `.p12` (Track A):** Update via Track A (in-place, preserves Cygames account).
   - **Installed game matches pinned Track B cert:** Update via Track B (`game-jp-latest` `eris-game.json` → download verified `.xapk` → install APKs unchanged via `PackageInstaller`).
   - **Installed game is stock Cygames JP:** Explain account-link/Cygames ID safety before manual uninstall + reinstall.
   - **Unrecognized signer / missing local `.p12`:** Block incompatible overwrite and guide `.p12` restore.
4. **Storefront Clarity:** Keep `eris-app-senbei-*.apk` as the single primary download in `ImaterialC/Eris-Release`. Always fetch `game-jp-latest` via explicit tag (never `/releases/latest`).

---

## 2. Acquisition Strategy (Solving Cloudflare Turnstile Cleanly)

`LeadRDRK/qoopy-ui` (host `qoopy.leadrdrk.com`) wraps `POST /api/v2/app` with Cloudflare Turnstile (automatic loading check in a real browser/WebView with no manual puzzle, but returns HTTP 403 to headless HTTP clients). Therefore:

1. **Primary Acquisition Engine (Headless, Zero-Cloudflare — shared by Track A & Track B):**
   - Query **QooApp Store API directly** (host `api.qoo-app.com`, no Turnstile):
     - Guest token: `POST /v6/users?version_code=316` (`User-Agent: QooApp 8.1.6`, `Device-Id: <random-16-hex>`)
     - App metadata: `GET /v10/apps/jp.co.cygames.princessconnectredive?supported_abis=arm64-v8a&sdk_version=35&version_code=316` (`X-User-Token: <token>`)
     - APK / split downloads: `GET /v6/apps/jp.co.cygames.princessconnectredive/download?...` (plus split URLs returned in metadata).
   - **Pre-implementation gate (5-second live probe):** Verify the exact JSON payload & APK/split download URLs returned by QooApp for `jp.co.cygames.princessconnectredive` (`5372`) before wiring Track B. If QooApp direct API fails or omits `config.arm64_v8a`, fall back to a clean headless source or automated browser step for Track B.
2. **Android-Only Fallback (Automatic Cloudflare Turnstile in WebView + Local Picker):**
   - If direct API fails on Android, Track A falls back to an in-app **Android `WebView`** loading `qoopy.leadrdrk.com` (code `5372`, where Cloudflare's automatic loading check completes on its own without manual puzzle) or the existing **Choose original XAPK** picker—feeding the resulting verified APK/splits straight back into the same setup flow.
3. **Mandatory Stock Input Integrity Check (Both Tracks):**
   - Before patching any downloaded APK/splits, verify via `InputSplitDetector` + `ApkSigningService.verifyApk`:
     - `packageName == "jp.co.cygames.princessconnectredive"`
     - All splits share the same `versionCode`, contain base + `arm64-v8a`, and pass V2/V3 signature verification against the **pinned official Cygames JP certificate SHA-256** (reject tampered/corrupt downloads before touching the user's device or Track B release).

---

## 3. Concrete Architecture & File Scope (Single Clean PR After Live Probe)

### A. Shared Stock Acquisition & Game Feed (`patcher-core`)
- `patcher/patcher-core/.../source/StockGameClient.kt`:
  - Headless QooApp client (`fetchLatestMetadata()`, `downloadVerifiedSplits(..., onProgress)`) returning verified stock `base` + `config.arm64_v8a` splits + Cygames JP signer verification.
- `patcher/patcher-core/.../release/ErisGameRelease.kt`:
  - Parses & validates `eris-game.json` from `ImaterialC/Eris-Release@game-jp-latest`:
    - `schema_version: 1`, `package_name`, `game_version_name`, `game_version_code`, `build_revision`, `runtime_version`, `runtime_sha256`, `bridge_dex_sha256`, `signer_sha256`, `storage_mode` (`"android_media"`), `xapk: { asset, size_bytes, sha256 }`.
  - Pins the expected Track B signing certificate SHA-256 in app config (`BuildConfig.TRACK_B_SIGNER_SHA256`) so clients never trust an arbitrary signer from a remote JSON.

### B. Track A + Track B Unified 1-Click UX (`patcher/app`)
- `SignaturePreflightCheck.kt`: Expand from 3 states to signer-aware classification (`NotInstalled`, `TrackAMatch`, `TrackBMatch`, `StockCygamesJp`, `IncompatibleOther`) without triggering `KeystoreManager.material()` key generation prematurely.
- `ErisAppViewModel.kt` + `PatchingService.kt` + `HomeScreen.kt` / `UpdatesCard.kt`:
  - Single primary **"Install / Update All"** flow reusing Wave 1's **`DualProgressCard`**:
    - Checks installed game signer → routes automatically to Track A (download JP → patch → install → install complete EN pack) or Track B (download verified `eris-game.json` XAPK → verify pinned Track B cert → install splits unchanged via `SessionPackageInstaller` → install complete EN pack).
    - Keeps explicit failure reason + recovery actions (`Choose original XAPK`, `Use pre-patched game`, `Resume English setup`) without forcing log parsing.

### C. Track B Automated Workflow (`.github/workflows/game-xapk-ci.yml` + `scripts/ci/`)
- `scripts/ci/fetch_priconne_jp.py`: Fetches stock JP `5372` via the verified headless API, checks `versionCode` + current `liberis.so` SHA against live `ImaterialC/Eris-Release@game-jp-latest` (`eris-game.json`, smart-skip if unchanged!), and validates Cygames JP signer.
- `.github/workflows/game-xapk-ci.yml` (`schedule` daily + `workflow_dispatch`):
  - Downloads latest verified `eris-patcher-cli.jar`, `eris-senbei-cli`, and `liberis-arm64-v8a.so` from `nightly` (or builds from `main`).
  - Runs `eris-patcher-cli.jar patch` signed with dedicated secrets **`ERIS_GAME_KEYSTORE_B64`**, **`ERIS_GAME_KEYSTORE_PASSWORD`**, **`ERIS_GAME_KEY_ALIAS`**, **`ERIS_GAME_KEY_PASSWORD`** (hard-fail if missing—NEVER fall back to ephemeral key or Eris app key).
  - Runs `verify-apk` + `zipalign -c -P 16 4` + `apksigner verify` on every split inside the `.xapk`.
  - Publishes stamped `eris-priconne-jp-<ver>-r<rev>.xapk` + `eris-game.json` to `ImaterialC/Eris-Release` tag `game-jp-latest` (`--prerelease --latest=false`, 1-build grace-window pruning via `prune_rolling_assets.py`).

---

## 4. Verification Gates (Batched in 1 Chores Run)

1. **Pre-Coding Probe (0 Agent quota):** Verify direct QooApp API response for `jp.co.cygames.princessconnectredive` (`5372`) returns live version + downloadable splits without Cloudflare challenge.
2. **CI Gate:** `:patcher-core:test`, `:app:assembleRelease` (Senbei & AGPL-free), and manual `workflow_dispatch` of `game-xapk-ci.yml` producing a verified Track B `.xapk`.
3. **MuMu `#0` Live QA (combined with PR #27 Gate B/C + Wave 1):** Verify signer-aware routing, Track A 1-click flow, Track B XAPK verification/install, and complete EN pack + Chibi Eris boot toast.
