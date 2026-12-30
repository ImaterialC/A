# Phase 4C Wave 2 — Practical 1-Click Priconne JP Auto-Acquisition, Auto-Patch & Pre-Patched XAPK Plan (Final Lean IP · Rev 2)

- **Date:** 2026-12-30 (WIB)
- **Author:** Lead Web AI (updated with live empirical endpoint verification; locked to `ImaterialC/Eris` `main@0dc1144dcabcaf716f055936956f0806824e4c17`)
- **Prerequisite / Companion Plan:** Wave 1 (`ImaterialC/A@213ec1dc` — Dual-Bar Progress, Chibi Eris Boot Toast, Zero-Config Complete EN Defaults, Clean Storefront)
- **Target Scope:** `patcher/patcher-core`, `patcher/app`, `scripts/ci/`, and `.github/workflows/game-xapk-ci.yml` (zero edits to `runtime/`, `Archive/`, or `Apk/`).

---

## 1. Live Empirical Endpoint Verification (2026-12-30)

Tested directly from PowerShell without browser/CAPTCHA:
- **PROVEN WORKING — APKPure App API (`tapi.pureapk.com`):**
  - Endpoint: `GET /v3/get_app_his_version?package_name=jp.co.cygames.princessconnectredive&hl=en`
  - Required headers:
    - `User-Agent`: `Dalvik/2.1.0 (Linux; U; Android 15; Pixel 4a (5G) Build/BP1A.250505.005); APKPure/3.20.53 (Aegon)`
    - `Ual-Access-Businessid`: `projecta`
    - `Ual-Access-ProjectA`: `{"device_info":{"abis":["arm64-v8a"],"language":"en-US","os_ver":"35"}}`
  - Live response (`200 OK`, zero Cloudflare challenge):
    - `12.10.0` (`version_code: 330`, `asset.type: XAPK`, `156.1 MB`, CDN host `data.winudf.com`)
    - `12.9.7` (`version_code: 327`, `asset.type: XAPK`, `156.2 MB`)
    - `12.9.6` (`version_code: 326`, `asset.type: XAPK`, `156.2 MB`)
- **REJECTED — Direct QooApp API:**
  - Guest registration (`/v6/users`) returned `400 Bad Request`.
  - Direct `/v6/apps/.../download` returned `302` redirecting to `com.qooapp.qoohelper-*.apk` (installer stub, not Priconne JP).
- **REJECTED for headless CI — Qoopy web API (`qoopy.leadrdrk.com`):**
  - Requires Cloudflare Turnstile (`403` headless), though automatic loading works inside an interactive browser/WebView.

---

## 2. Locked Owner Decisions (No Re-Opening)

1. **Both Tracks Active:**
   - **Track A (Default for fresh installs):** Eris Android app fetches stock Priconne JP (`jp.co.cygames.princessconnectredive`) directly via the verified **APKPure App API** (`tapi.pureapk.com`, single `.xapk` download), verifies stock Cygames JP integrity, patches & signs locally with the user's personal `.p12`, installs via Android `PackageInstaller`, and installs the complete EN pack (Core + Full Stories + Textures) in one continuous dual-bar flow.
   - **Track B (CI Pre-Patched `.xapk`):** Automated GitHub Actions workflow (`game-xapk-ci.yml`) fetches stock Priconne JP via the same **APKPure App API**, verifies stock Cygames JP signature, patches via `eris-patcher-cli.jar` + `eris-senbei-cli` + latest `liberis.so` + latest `eris-bridge.dex`, signs with a **dedicated persistent game keystore** (`ERIS_GAME_KEYSTORE_B64`), and publishes to **`ImaterialC/Eris-Release`** under rolling tag **`game-jp-latest`** (`--prerelease --latest=false`) with manifest **`eris-game.json`**.
2. **Eris = Single Companion App for Both Tracks:** Track B `.xapk` contains ONLY the patched game APKs; Eris installs/updates the complete EN pack independently for both Track A and Track B users.
3. **Automatic Signer-Aware Routing (`Install / Update All`):**
   - **No game installed:** Start Track A (offer Track B automatically if AGPL-free / Senbei unavailable or local patching fails; offer manual `Choose original XAPK` picker if download fails).
   - **Installed game matches local `.p12` (Track A):** Update via Track A (in-place, preserves Cygames account).
   - **Installed game matches pinned Track B cert:** Update via Track B (`game-jp-latest` `eris-game.json` → download verified `.xapk` → install APKs unchanged via `PackageInstaller`).
   - **Installed game is stock Cygames JP:** Explain Cygames ID account protection before any manual uninstall + reinstall.
   - **Unrecognized signer / missing local `.p12`:** Block incompatible overwrite and guide `.p12` restore.
4. **Storefront Clarity:** Keep `eris-app-senbei-*.apk` as the single primary download in `ImaterialC/Eris-Release`. Always fetch `game-jp-latest` via explicit tag (never `/releases/latest`).

---

## 3. Concrete Architecture & File Scope (Single Clean PR)

### A. Shared Stock Acquisition & Game Release Feed (`patcher-core`)
- **`patcher/patcher-core/.../source/ApkPureClient.kt`:**
  - Queries `tapi.pureapk.com/v3/get_app_his_version` for `jp.co.cygames.princessconnectredive` (`arm64-v8a`), selects the highest valid `version_code` entry with an `XAPK`/`APK` `asset.url` and `asset.size`, and streams download with progress callback `(downloadedBytes, totalBytes)`.
  - Verifies downloaded `.xapk`/`.apk` via `InputSplitDetector` + `ApkSigningService.verifyApk`:
    - `packageName == "jp.co.cygames.princessconnectredive"`
    - All splits share the same `versionCode`, include `base` + `arm64-v8a`, and pass V2/V3 verification with a single consistent signer matching the **pinned official Cygames JP certificate SHA-256** (extracted from verified stock `Apk/jp.co.cygames.princessconnectredive-327.zip` in repo during implementation—never guess or trust mirror MD5 alone).
- **`patcher/patcher-core/.../release/ErisGameRelease.kt`:**
  - Fetches & validates `eris-game.json` from `ImaterialC/Eris-Release` tag `game-jp-latest`:
    - `schema_version: 1`, `package_name`, `game_version_name`, `game_version_code`, `build_revision`, `runtime_version`, `runtime_sha256`, `bridge_dex_sha256`, `signer_sha256`, `storage_mode` (`"android_media"`), `xapk: { asset, size_bytes, sha256 }`.
  - Validates downloaded Track B `.xapk` against `size_bytes`, `sha256`, and the pinned Track B signer certificate SHA-256 (`BuildConfig.TRACK_B_SIGNER_SHA256`, optional/blank until configured so Track B stays safely disabled until a real persistent keystore is pinned).

### B. Track A + Track B Unified 1-Click UX (`patcher/app`)
- **`SignaturePreflightCheck.kt`:** Expand to signer-aware classification (`NotInstalled`, `TrackAMatch`, `TrackBMatch`, `StockCygamesJp`, `IncompatibleOther`) without prematurely generating a new `.p12` via `KeystoreManager.material()`.
- **`PatchingService.kt`, `ErisAppViewModel.kt`, `HomeScreen.kt`, `UpdatesCard.kt`:**
  - Single primary **"Install / Update All"** flow reusing Wave 1's **`DualProgressCard`**:
    - Routes automatically by detected signer (Track A: download stock XAPK from APKPure → Senbei patch & personal sign → Android `PackageInstaller` → complete EN pack; Track B: download verified `eris-game.json` XAPK → verify pinned Track B cert → Android `PackageInstaller` unchanged → complete EN pack).
    - Clear step-specific recovery actions (`Choose original XAPK`, `Use pre-patched game`, `Resume English setup`) on failure.

### C. Track B Automated Workflow (`.github/workflows/game-xapk-ci.yml` + `scripts/ci/`)
- **`scripts/ci/fetch_priconne_jp.py`:**
  - Calls `tapi.pureapk.com/v3/get_app_his_version`, compares latest `(version_code, liberis_sha256, bridge_dex_sha256)` against live `ImaterialC/Eris-Release` `game-jp-latest/eris-game.json` (smart-skip if unchanged!), downloads the stock `.xapk`, and verifies the pinned official Cygames JP signer before patching.
- **`scripts/ci/build_game_manifest.py`:** Generates & validates `eris-game.json` (and reuses `prune_rolling_assets.py` for 1-build grace-window pruning on `game-jp-latest`).
- **`.github/workflows/game-xapk-ci.yml`** (`schedule` daily + `workflow_dispatch`):
  - Resolves latest verified `eris-patcher-cli.jar`, `eris-senbei-cli`, and `liberis-arm64-v8a.so` from `main` (or builds cleanly).
  - Signs ONLY with dedicated persistent secrets **`ERIS_GAME_KEYSTORE_B64`**, **`ERIS_GAME_KEYSTORE_PASSWORD`**, **`ERIS_GAME_KEY_ALIAS`**, **`ERIS_GAME_KEY_PASSWORD`** (skips publish with clear warning on schedule / hard-fails on explicit publish if missing—NEVER falls back to an ephemeral key or the Eris app keystore).
  - Runs `eris-patcher-cli.jar verify-apk`, `zipalign -c -P 16 4`, and `apksigner verify` on every split inside the `.xapk`.
  - Publishes stamped `eris-priconne-jp-<ver>-r<rev>.xapk` + `eris-game.json` to `ImaterialC/Eris-Release` tag `game-jp-latest` (`--prerelease --latest=false`).

---

## 4. Verification Gates (Batched in 1 Chores Run)

1. **CI Gate (`Patcher CI` + manual `game-xapk-ci.yml` dry-run):** `:patcher-core:test`, `:app:assembleRelease` (Senbei & AGPL-free), and `fetch_priconne_jp.py` verifying live APKPure reachability + Cygames JP signer match from GitHub-hosted `ubuntu-latest`.
2. **Batched MuMu `#0` Live QA:** Verify PR #27 Gate B/C + Wave 1 (Dual-Bar, Chibi Eris Boot Toast, Zero-Config Defaults) + Wave 2 (Track A 1-click download/patch/install + Track B manifest/signer routing) in **one** consolidated Chores run.
