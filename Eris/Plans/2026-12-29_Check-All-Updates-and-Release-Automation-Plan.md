# Unified "Check All Updates" & Automated GitHub Release Publishing Plan (Rev 2)

- **Date:** 2026-12-29 (WIB)
- **Revision:** Rev 2 (resolves audit `ImaterialC/A@5ef06ea1002f73cd8cdeeeaad9b9a6a180c842af` of Rev 1 `6115eeab`)
- **Target Baseline:** `ImaterialC/Eris` `main@10d86af722663c1aa5c00c1478a0e700976f022c` (currently `0` GitHub Releases; PR #20 open at `14541f76`)
- **Coordination Context:** `ImaterialC/A` — `Eris/Plans/2026-12-28_Phase4-Master-Roadmap-and-Wishlist.md`, `Eris/Plans/2026-12-29_CI-Artifact-Discovery-and-Download-Playbook.md`, `Eris/Reviews/2026-12-29_Check-All-Updates-Plan-Audit.md`

---

## Revision 2 Audit Resolution Summary

| Audit Item (`5ef06ea1`) | Disposition | Rev 2 Decision |
| :--- | :--- | :--- |
| **1. Auto-check default & resume cooldown** | **Clarified** | Recommend defaulting `autoCheckUpdates` to **`true`** (silent, zero-quota, header badge only, zero modal pop-up/error snackbars; preserves any explicit `false` saved by users) and replacing one-shot `checkOnLaunch` with **foreground-resume 30-min cooldown** (+ 5-min in-memory retry backoff when offline). Flagged for owner sign-off if strict manual-first (`false`) is preferred. |
| **2A. `DexInjector.kt` descriptor & overwrite safety** | **Fixed & Hardened** | Corrected citation (`BRIDGE_DESCRIPTOR = ErisApplication;`, inner guard skipped overwrite when `ErisDocumentsProvider;` was present). Replaced raw byte-substring overwrite check with a **pure-Kotlin DEX `class_defs` ownership check** verifying every defined class in the non-primary small DEX belongs to `Ldev/imaterial/cornelia/eris/bridge/`. |
| **2B. `repatchInstalled()` disk overhead & `storageMode`** | **Accepted** | Read `app.sourceDir` + `app.splitSourceDirs` **directly as read-only inputs** into `ErisPatchPipeline` (saving ~200–400 MB peak disk I/O), with an isolated `patch_work/<uuid>` workspace so `finally` never touches `/data/app/`. Always preserve `installedGame.mode` during routine runtime repatch instead of silently switching to `prefs.mode`. |
| **2C. Out-of-order rolling publish & `compiler_sha` drift** | **Accepted** | Added job-level `concurrency` (`cancel-in-progress: false`) + **monotonicity guards** (`incoming.version_code >= existing.version_code` on `nightly`; `generated_at`/`upstream_commit` guard on `pack-en-latest`). Aligned `capabilities.compiler_sha` in schema & `pack-ci.yml` using `git ls-tree -r HEAD -- compiler/ docs/specs/` hash. Kept workflow-level `permissions: contents: read`. |
| **2D. Gradle hash timing & cross-channel `versionCode`** | **Simplified & Fixed** | **Dropped** `BuildConfig.BUNDLED_RUNTIME_SHA256` and `BUNDLED_SENBEI_SHA256` altogether — compute `bundledRuntimeSha256` directly once on `Dispatchers.IO` from `assets/runtime/arm64-v8a/liberis.so` (~8 ms, zero Gradle config-time risk, always exact). Fixed `UpdateEvaluator` to compare **`versionCode` first**, adding explicit `InstalledNewerThanChannel` state when `nightly (440) > stable (411)`. |
| **2E. Self-update lifecycle, delivery & pack size** | **Accepted + Simplified** | Clean stale `cacheDir/updates/*.apk` & `*.part` on app startup (never rely on post-commit `finally`). **Pushback / Simplification:** Always use **`SessionPackageInstaller`** (`targetPackage = context.packageName`) for Eris self-updates regardless of Priconne's `SAVE`/`SHARE`/`SHIZUKU` delivery mode — avoids `ShizukuCmdService` self-kill races during package replacement and enables native Android 12+ unattended self-updates after first install. Display exact MB sizes for Core & Textures directly on the Updates card and dialog. |
| **2F. PR #20 overlap & minor guards** | **Accepted** | **Deferred** optional `ERIS_GIT_SHA` edit in `runtime/CMakeLists.txt` & `runtime/src/platform/android/entry.cpp` out of PR 1 → **zero file overlap with PR #20 (`14541f76`)**! Added explicit cross-host `Authorization` header stripping interceptor + test in `TierDownloader`, and offline Release Keystore backup checklist. |

---

## Goal Description

Eliminate manual GitHub Actions artifact downloads and one-by-one file shuffling by pairing **automated GitHub Release publishing** in `ImaterialC/Eris` with a single unified **"Check all updates"** workflow inside the Eris Android app (`dev.imaterial.cornelia.eris`).

In one zero-API-quota check, Eris inspects and surfaces actionable upgrades across all three moving parts:
1. **Eris Android App + bundled Senbei JNI (`libsenbei_jni.so`):** Flavor-locked (`Senbei · On-device` vs `AGPL-free`) release discovery, SHA-256 + APK signature verification, and smooth in-place self-updates backed by a persistent CI signing keystore.
2. **Eris Runtime (`liberis.so`):** Exact SHA-256 comparison of the `lib/arm64-v8a/liberis.so` embedded inside the installed Priconne JP APK against both Eris's bundled runtime and the latest remote release, surfacing a **one-tap in-place repatch** reading the installed game splits directly (preserving game data, Cygames login, and the game's active storage mode).
3. **Translation Packs (`eris-pack.json` + tiered ZIPs):** Automated `Pack CI` publishing with pre-download awareness of **Full Stories (`2,367` Android bundles) vs Lean**, exact MB sizes, and **Textures**, integrated with the existing pack installer and custom repo support.
4. **Automated GitHub Releases:** Rolling `nightly` and tagged `vX.Y.Z` app/runtime releases from `patcher-ci.yml`, plus rolling `pack-en-latest` releases from `pack-ci.yml` — zero GitHub API rate-limit exposure, zero `/releases/latest` collisions, and zero rolling-tag race conditions.

```mermaid
flowchart LR
    subgraph CI["GitHub Actions (ImaterialC/Eris)"]
        P["patcher-ci.yml\n(main push & v* tags)\nSerialized publish + Release Keystore"]
        K["pack-ci.yml\n(daily smart-skip & dispatch)\nfull_stories=true + serialized publish"]
    end

    subgraph GH["Zero-API-Quota GitHub Release Feeds"]
        S["Stable: releases/latest/download/\neris-release.json (vX.Y.Z, --latest=true)"]
        N["Nightly: releases/download/nightly/\neris-release.json (--prerelease --latest=false)"]
        PK["EN Pack: releases/download/pack-en-latest/\neris-pack.json (--latest=false)"]
    end

    subgraph APP["Eris Android App (Check All Updates)"]
        UC["UpdateCoordinator\n(parallel HTTPS manifest fetch\n+ local InstalledGame & asset SHA-256)"]
        SU["AppSelfUpdater\n(flavor match + APK cert preflight\n+ SessionPackageInstaller)"]
        RP["One-Tap Repatch\n(read-only installed Priconne splits\n+ bundled liberis.so + refreshed bridge DEX\n+ preserved game.mode)"]
        PI["PackInstaller\n(Full/Lean guard + MB sizes + Textures\n+ atomic extraction)"]
    end

    P -->|"v* tag"| S
    P -->|"main push"| N
    K -->|"changed inputs"| PK

    S --> UC
    N --> UC
    PK --> UC

    UC --> SU
    UC --> RP
    UC --> PI
```

---

## Critical Review of Existing Design & Architecture Rationale

1. **Ephemeral CI Debug Keys & Unsigned Release APKs:** `patcher/app/build.gradle.kts` hardcodes `versionCode = 1`, `versionName = "0.1.0"`, and has no release signing config; `patcher-ci.yml` uploads per-runner random-key `app-debug.apk` and uninstallable `app-release-unsigned.apk`, and skips release builds for `agpl-free`. Fixing this requires persistent Release Keystore secrets, signed R8 release APKs for both flavors, and a deterministic monotonic `versionCode`.
2. **GitHub `/releases/latest` Collision & Default Pack Repo:** Only `vX.Y.Z` app/runtime releases are ever marked `--latest=true`. Both `nightly` and `pack-en-latest` use `--latest=false` and deterministic fixed-tag URLs (`/releases/download/<tag>/...`). `AppPreferences.DEFAULT_REPO` migrates cleanly from 404-returning `ImaterialC/PriconneRe-TL` to `ImaterialC/Eris@pack-en-latest`.
3. **Rolling-Tag Races & Out-of-Order Publishes:** Solved by combining **(a)** SHA-stamped asset names uploaded *before* `--clobber`-updating the pointer manifest (`eris-release.json` / `eris-pack.json`) with a 1-previous-build retention grace window, **(b)** job-level `concurrency` groups (`publish-nightly-release`, `publish-pack-en-latest`), and **(c)** strict monotonicity guards (`incoming.version_code >= existing.version_code` on `nightly`; newer `generated_at`/`upstream_commit` on `pack-en-latest`) so delayed CI runs never roll a rolling tag backward.
4. **Security Trust Boundary (App-Bundled Runtime Primary):** Android's APK signature check cryptographically anchors Eris APK updates to the owner's offline Release Keystore, whereas a raw `.so` on GitHub Releases has no independent signature. Because `patcher-ci.yml` builds both Eris and `liberis.so` on every `main` `patcher/**` or `runtime/**` commit, making **Signed Eris App Update → One-Tap Repatch (bundled `liberis.so`)** the primary flow preserves cryptographic provenance *and* prevents version skew across `liberis.so`, `eris-bridge.dex`, and `RuntimeConfigStore`. Standalone `liberis-arm64-v8a.so` is still published for Path 1 CLI, hardware testing, and pure runtime hotfixes.
5. **Why `SessionPackageInstaller`-Only for Self-Updates (Pushback on Shizuku Self-Update):** Unlike Priconne JP's multi-split XAPK, Eris is a single APK. Updating Eris through `ShizukuCmdService` risks killing the process and its own Shizuku user-service code path mid-Binder-reply (`cmd package install-commit` with `-i com.android.shell`), whereas Android's native `PackageInstaller.Session` (`targetPackage = context.packageName`) is rock-solid, independent of Priconne's `SAVE`/`SHARE`/`SHIZUKU` delivery mode, and on Android 12+ (`API 31+`) allows native zero-tap unattended updates (`USER_ACTION_NOT_REQUIRED`) once Eris is its own installer of record.
6. **Three Hidden Codebase Blockers Fixed:**
   - `DexInjector.kt` (`BRIDGE_DESCRIPTOR = ErisApplication;`): currently skips overwriting any bridge DEX that already contains `ErisDocumentsProvider;` → upgraded to a strict DEX `class_defs` ownership check so future `game-bridge` updates (e.g., Phase 4C boot toast) always refresh cleanly without risking unrelated DEXs.
   - `PatchingService.kt:160`: currently rejects `AGPL-free` patching unless `overrides.size == 2`, blocking 1-tap repatch of already-unpacked games → relaxed strictly for `repatchInstalled()` (still enforced by `ErisPatchPipeline`'s 16 KB ELF validator).
   - `SessionPackageInstaller.kt:24`: currently hardcodes `setAppPackageName(GAME)` → parameterized with `targetPackage: String = GAME`.
7. **First-Time Debug → Release Keystore Backup Guard:** Because uninstalling an old debug-signed Eris wipes its internal `KeystoreManager` (`eris-signing.p12`), preflight APK certificate verification MUST run *before* invoking `PackageInstaller` and present an inline **"Export signing key (.p12)"** CTA on mismatch.

---

## User Review Required & Open Questions

> [!IMPORTANT]
> Only one UX default remains open for owner confirmation (all other architectural points from Rev 1 + audit `5ef06ea1` are locked into Rev 2):
>
> - **Auto-check default on fresh installs (`autoCheckUpdates`):**
>   - **Option A (Recommended):** Default to **`true`** — silent, zero-API-quota check on app launch and foreground resume after a **30-minute cooldown**, updating only the `StatusHeader` pill badge (zero modal dialogs, zero error snackbars, zero auto-downloads). Any user who previously toggled it off keeps `false`.
>   - **Option B (Manual-first):** Keep default **`false`** — users must tap **Check all updates** manually until they opt into automatic checks.

> [!WARNING]
> **Owner Operational Checklist (One-Time Setup Before First Signed Release):**
> 1. Generate a dedicated Android Release Keystore (PKCS12 `.p12` / `.jks`, 2048/4096-bit RSA or EC, 25+ year validity) for `dev.imaterial.cornelia.eris`.
> 2. **Back up the keystore file and both passwords securely offline** (e.g., encrypted password manager / offline drive). Losing this keystore permanently breaks in-place self-updates for all installed users (`INSTALL_FAILED_UPDATE_INCOMPATIBLE`).
> 3. Add the 4 repository secrets in `ImaterialC/Eris` → *Settings → Secrets and variables → Actions*:
>    - `ERIS_ANDROID_KEYSTORE_B64`
>    - `ERIS_ANDROID_KEYSTORE_PASSWORD`
>    - `ERIS_ANDROID_KEY_ALIAS`
>    - `ERIS_ANDROID_KEY_PASSWORD`
> 4. Until these 4 secrets are populated, `patcher-ci.yml` on `main` builds & verifies unsigned release APKs and skips `publish-release` with a clear `::warning::` (so PR 1 merges cleanly green); pushing a `v*` tag strictly fails if secrets are missing.

---

## Proposed Changes

Execution is split into **2 clean PRs** with **zero file overlap with open PR #20 (`14541f76`)**:
- **PR 1 (CI Publishing, Signing, Schemas & Core Clients):** Components 1, 2, and 3 (`docs/specs/`, `compiler/eris_compiler/packager.py`, `compiler/eris_compiler/cli.py`, `patcher/app/build.gradle.kts`, `patcher/app/verify_apk.py`, `patcher/patcher-core/`, `.github/workflows/patcher-ci.yml`, `.github/workflows/pack-ci.yml`, `scripts/ci/`). Touches **zero** files under `runtime/` or PR #20's `builders/master.py` / `xunity_parser.py`.
- **PR 2 (Android "Check All Updates", Self-Updater & One-Tap Repatch UX):** Components 4 and 5 (`patcher/app/src/`).

---

### Component 1: Release Feed Schemas (`eris-release.json` & Additive `eris-pack.json`) — *PR 1*

#### [NEW] `docs/specs/eris-release.schema.json`
Schema v1 for the zero-API-quota App + Runtime release descriptor published to `nightly` and `vX.Y.Z`:

```json
{
  "schema_version": 1,
  "channel": "nightly",
  "tag": "nightly",
  "commit_sha": "10d86af722663c1aa5c00c1478a0e700976f022c",
  "published_at": "2026-12-29T14:00:00Z",
  "release_url": "https://github.com/ImaterialC/Eris/releases/tag/nightly",
  "notes": "Short release summary or recent commit titles",
  "app": {
    "version_name": "0.1.0-nightly.10d86af",
    "version_code": 430,
    "signer_sha256": "<64-hex lowercase APK signing cert SHA-256>",
    "flavors": {
      "senbei": {
        "asset": "eris-app-senbei-10d86af.apk",
        "size_bytes": 12345678,
        "sha256": "<64-hex>",
        "senbei_jni_sha256": "<64-hex>"
      },
      "agpl_free": {
        "asset": "eris-app-agpl-free-10d86af.apk",
        "size_bytes": 10234567,
        "sha256": "<64-hex>"
      }
    }
  },
  "runtime": {
    "version": "0.1.0",
    "commit_sha": "10d86af722663c1aa5c00c1478a0e700976f022c",
    "arm64_v8a": {
      "asset": "liberis-arm64-v8a-10d86af.so",
      "size_bytes": 1456789,
      "sha256": "<64-hex>"
    }
  },
  "cli": {
    "asset": "eris-patcher-cli-10d86af.jar",
    "size_bytes": 23456789,
    "sha256": "<64-hex>"
  }
}
```

Validation invariants enforced in `ErisReleaseManifestParser`:
- `schema_version == 1`, `app.version_code >= 1`, `size_bytes > 0`
- Every `asset` filename matches `^[A-Za-z0-9._-]+$` (rejects `/`, `\`, `..`)
- Every `sha256` / `signer_sha256` matches `^[0-9a-f]{64}$`
- `release_url` (if present) must be HTTPS under `https://github.com/ImaterialC/Eris/`

#### [MODIFY] `compiler/eris_compiler/packager.py`, `compiler/eris_compiler/cli.py`, `compiler/eris_compiler/config.py`, `docs/specs/eris-pack.schema.json`
- Emit an optional, backward-compatible top-level `capabilities` block in outer `eris-pack.json` (preserving `schema_version: 1` and `counts.additionalProperties: false`):
  ```json
  "capabilities": {
    "android_story_bundles": 2367,
    "full_stories": true,
    "truth_version": "10085600",
    "compiler_sha": "<16-hex hash of compiler/ + docs/specs/ tree>"
  }
  ```
- Accept optional `--compiler-sha <hex>` and `--stamp-archives` flags on `eris-compile build`:
  - `--stamp-archives` stamps `eris-pack-<lang>-core-<sha8>.zip` and `eris-pack-<lang>-textures-<sha8>.zip` (computed from archive SHA-256 prefix) and writes those exact filenames into `tiers.{core,textures}.archive`, making rolling-tag uploads race-free while local builds continue emitting plain `eris-pack-en-core.zip`.

---

### Component 2: Android Build Versioning, Signing & Automated CI Publishing — *PR 1*

#### [MODIFY] `patcher/app/build.gradle.kts`
- **Monotonic `versionCode` & channel metadata (zero configuration-time native hashing):**
  - Read optional Gradle properties `-PerisVersionCode`, `-PerisVersionName`, `-PerisAppChannel` (`stable` | `nightly` | `local`), `-PerisGitSha` (local defaults: `1`, `"0.1.0"`, `"local"`, `"local"`).
  - Read `ERIS_RUNTIME_VERSION` from `../../runtime/CMakeLists.txt` (`project(eris VERSION X.Y.Z ...)`, fallback `"0.1.0"`) so Gradle and CMake stay synchronized.
  - Expose `BuildConfig.APP_CHANNEL` and `BuildConfig.GIT_SHA` (no `BUNDLED_RUNTIME_SHA256` in `BuildConfig` — computed at runtime directly from `assets/runtime/arm64-v8a/liberis.so`).
  - CI formula (with `fetch-depth: 0`):
    - `commit_count = $(git rev-list --count HEAD)` (currently `43` at `10d86af7`)
    - `nightly` (`main` push): `versionCode = commit_count * 10` (e.g., `440`), `versionName = "0.1.0-nightly.<sha7>"`
    - `stable` (`vX.Y.Z` tag): `versionCode = commit_count * 10 + 1` (e.g., `441`), `versionName = "<tag without leading v>"`
- **Conditional Release Signing Config (PR-safe):**
  - Read `ERIS_ANDROID_KEYSTORE_FILE`, `ERIS_ANDROID_KEYSTORE_PASSWORD`, `ERIS_ANDROID_KEY_ALIAS`, `ERIS_ANDROID_KEY_PASSWORD` from Gradle properties / env vars.
  - Only attach `signingConfigs["release"]` to `buildTypes["release"]` when the keystore file exists; otherwise produce `app-release-unsigned.apk` cleanly on PRs and forks.

#### [MODIFY] `patcher/app/verify_apk.py`
- Add `--verify-signature` option running `apksigner verify --verbose --min-sdk-version 24` and printing the v2/v3 signing cert SHA-256 so CI validates alignment *after* signing and records the exact verified `signer_sha256` into `eris-release.json`.

#### [NEW] `scripts/ci/build_release_manifest.py` & `scripts/ci/prune_rolling_assets.py`
- Checked-in, unit-testable Python helpers (avoiding fragile inline YAML heredocs) for:
  1. Generating and schema-validating `eris-release.json` from built APKs, `liberis-arm64-v8a.so`, `libsenbei_jni.so`, and `eris-patcher-cli.jar`.
  2. Comparing `incoming` vs existing rolling release (`version_code` monotonicity for `nightly`; `generated_at`/`upstream_commit` freshness for `pack-en-latest`).
  3. Pruning old SHA-stamped assets on rolling tags while keeping the **previous 1 build's assets** as an in-flight download grace window.

#### [MODIFY] `.github/workflows/patcher-ci.yml`
- **Top-level `permissions: contents: read`** (least privilege; `contents: write` granted ONLY on `publish-release`).
- **Triggers:** Add `push: tags: ["v*"]` and `workflow_dispatch` input `publish_channel` (`none` / `nightly`).
- **Add `runtime-host-tests` job:** Fast (~25s) CMake + `ctest` gate for `eris_core` so `main`/`v*` releases never ship a broken `liberis.so`.
- **Update `android-app-apk` & `android-app-agpl-free`:**
  - Checkout with `fetch-depth: 0` for `git rev-list --count HEAD`.
  - Build `:app:assembleRelease` for **both** Senbei and AGPL-free flavors (retaining `:app:assembleDebug` and `:app:testDebugUnitTest`).
  - When `github.event_name != 'pull_request'` and `secrets.ERIS_ANDROID_KEYSTORE_B64 != ''`: decode keystore to `$RUNNER_TEMP/eris-release.keystore` (`chmod 600`, deleted in `if: always()`), sign both release APKs, verify `zipalign -c -P 16` + `apksigner verify` + `verify_apk.py --verify-signature`, and upload signed artifacts.
- **Add `publish-release` job:**
  - `needs: [jvm-core-and-cli, three-way-pack-contract, runtime-host-tests, senbei-bridge-rust, build-runtime-arm64, android-app-apk, android-app-agpl-free]`
  - `concurrency: { group: publish-eris-release-${{ startsWith(github.ref, 'refs/tags/v') && github.ref_name || 'nightly' }}, cancel-in-progress: false }`
  - `permissions: contents: write`
  - `v*` tags: fail loudly if signing secrets missing; publish immutable release (`--latest=true`, or `--prerelease --latest=false` if tag contains `-`).
  - `main` push: if signing secrets missing, warn & skip cleanly; otherwise verify `incoming.version_code >= existing.version_code` against current `nightly/eris-release.json`, upload SHA-stamped assets first, upload `eris-release.json` last with `--clobber`, and prune assets older than 1 previous build.

#### [MODIFY] `.github/workflows/pack-ci.yml`
- **Top-level `permissions: contents: read`** (`contents: write` ONLY on `publish-pack-release`).
- **Triggers:** Daily `schedule` (`0 4 * * *`); `workflow_dispatch` defaults `full_stories: true`, `publish_release: false` (so ad-hoc tests don't clobber `pack-en-latest` unless opted in).
- **Add fast `check-pack-inputs` job (~10s):**
  - Resolves `PriconneRe-TL` HEAD (`git ls-remote`), JP `TruthVersion` (existing dual-source resolver), and `compiler_sha` (`git ls-tree -r HEAD -- compiler/ docs/specs/ | sha256sum | cut -c1-16`).
  - Fetches existing `https://github.com/ImaterialC/Eris/releases/download/pack-en-latest/eris-pack.json` (if any) and skips `build-en-pack` on `schedule` when `upstream_commit`, `capabilities.truth_version`, `capabilities.compiler_sha`, and `capabilities.full_stories == true` all match!
- **Update `build-en-pack`:**
  - On `schedule`, always builds with `full_stories=true`, textures enabled, `--compiler-sha "$COMPILER_SHA"`, and `--stamp-archives`.
  - Update verification script to read `tiers["core"]["archive"]` from `eris-pack.json` instead of hardcoding `eris-pack-en-core.zip`.
- **Add `publish-pack-release` job:**
  - `concurrency: { group: publish-pack-en-latest, cancel-in-progress: false }`
  - `permissions: contents: write`
  - Runs on `schedule` (when `check-pack-inputs` detected changes) or `workflow_dispatch` with `inputs.publish_release == true` and `inputs.skip_textures != true`.
  - Checks freshness against existing `pack-en-latest/eris-pack.json`, uploads hash-stamped ZIPs first, uploads `eris-pack.json` last with `--clobber` (`--latest=false` so `/releases/latest` stays exclusively on `v*` app releases), and prunes ZIPs older than 1 previous build.

---

### Component 3: Shared Core (`patcher/patcher-core`) — *PR 1*

#### [NEW] `patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/release/ErisReleaseManifest.kt`
- `@Serializable` models for `ErisReleaseManifest`, `AppReleaseInfo`, `AppFlavorArtifact`, `RuntimeReleaseInfo`, `ReleaseAsset` + strict `ErisReleaseManifestParser.parse(rawJson)`.

#### [NEW] `patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/release/ErisReleaseClient.kt`
- Zero-API-quota client pinned to `ImaterialC/Eris`:
  - `UpdateChannel.STABLE` → `https://github.com/ImaterialC/Eris/releases/latest/download/eris-release.json`
  - `UpdateChannel.NIGHTLY` → `https://github.com/ImaterialC/Eris/releases/download/nightly/eris-release.json`
- Captures resolved tag base URL from redirect chain, surfaces HTTP `404` as typed `NoReleasePublishedException`, and streams verified binary downloads (`size_bytes` + `sha256` to `.part` → atomic rename).

#### [MODIFY] `patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/pack/GitHubReleaseClient.kt` & `TierDownloader.kt`
- Extend `GitHubReleaseClient.resolveManifestUrl(input)` to support **`owner/repo@tag`** shorthand (`ImaterialC/Eris@pack-en-latest` → `https://github.com/ImaterialC/Eris/releases/download/pack-en-latest/eris-pack.json`) while keeping full backward compatibility with `owner/repo` and direct HTTPS `/eris-pack.json` URLs.
- Add explicit OkHttp network-redirect guard in `TierDownloader` / `GitHubReleaseClient` ensuring `Authorization` headers are strictly stripped if a redirect crosses to a different origin (e.g., `objects.githubusercontent.com` / `release-assets.githubusercontent.com`), verified by unit test.

#### [MODIFY] `patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/pack/PackManifest.kt`
- Add optional `capabilities: PackManifestCapabilities? = null` (`androidStoryBundles: Int?`, `fullStories: Boolean?`, `truthVersion: String?`, `compilerSha: String?`).

#### [MODIFY] `patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/dex/DexInjector.kt`
- Add a lightweight pure-Kotlin DEX `class_defs` inspector (~40 lines reading header `string_ids`, `type_ids`, `class_defs`) so when an existing `classesN.dex` matches `BRIDGE_DESCRIPTOR`:
  - If `dex.readBytes().contentEquals(bridgeDexBytes)` → return `InjectResult(dex.name, alreadyPresent = true, refreshed = false)`.
  - Otherwise require: `dex.name != "classes.dex"`, `dex.length() <= 256 * 1024`, AND **every** class defined in `class_defs` starts with `"Ldev/imaterial/cornelia/eris/bridge/"` (and includes `ErisApplication` + `ErisBootstrap`). Overwrite in-place and return `InjectResult(dex.name, alreadyPresent = true, refreshed = true)`.
  - If any non-Eris class is defined in that DEX → throw `IllegalArgumentException("Cannot safely replace a merged bridge DEX. Patch a clean game package.")`.

---

### Component 4: Android Runtime Inspection, Self-Updater & One-Tap Repatch (`patcher/app`) — *PR 2*

#### [MODIFY] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/installer/InstalledGame.kt`
- In the existing single-pass cached scan (keyed by `info.lastUpdateTime`), also compute and store:
  - `runtimeSha256: String?` (exact SHA-256 of `lib/arm64-v8a/liberis.so` inside base or split APK)
  - `sourceApkPaths: List<String>` (`listOf(app.sourceDir) + app.splitSourceDirs.orEmpty()`)
  - `versionName: String?` and `versionCode: Long`
  - Keep `storyModuleDetected: Boolean?` in the exact same read loop (zero extra I/O).

#### [MODIFY] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/installer/SessionPackageInstaller.kt`
- Parameterize `install(context: Context, files: List<File>, targetPackage: String = GAME)` so Eris self-updates pass `targetPackage = context.packageName`.
- On Android 12+ (`API 31+`) when `targetPackage == context.packageName`, call `params.setRequireUserAction(PackageInstaller.SessionParams.USER_ACTION_NOT_REQUIRED)` (Android automatically honors unattended update once Eris is its own installer of record, and falls back smoothly to `STATUS_PENDING_USER_ACTION` on the first self-update).

#### [NEW] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/installer/AppSelfUpdater.kt`
- Always installs via **`SessionPackageInstaller`** (`targetPackage = context.packageName`), independent of Priconne JP's `Delivery` preference (`SESSION`/`SHIZUKU`/`SAVE`/`SHARE`).
- Workflow:
  1. `cleanupStaleUpdates(context)`: called once on app startup on `Dispatchers.IO` to prune leftover `cacheDir/updates/*.apk` and `*.part` files (since Android terminates Eris during an in-place self-update, post-commit `finally` blocks cannot be relied upon).
  2. Picks the flavor artifact matching `BuildConfig.INCLUDE_SENBEI` (`senbei` vs `agpl_free`).
  3. Streams APK to `cacheDir/updates/<asset>.part` with byte progress, verifies exact `size_bytes` + `sha256`, atomically renames to `cacheDir/updates/<asset>`.
  4. **Preflight APK Verification** (via `apksig` `ApkVerifier` + `PackageManager`):
     - Valid APK Signature Scheme v2/v3
     - `packageName == context.packageName` (`dev.imaterial.cornelia.eris`)
     - `longVersionCode >= currentVersionCode`
     - `lib/arm64-v8a/libsenbei_jni.so` presence matches `BuildConfig.INCLUDE_SENBEI`
     - `incomingSignerSha256 == currentAppSignerSha256` (also cross-checked against `manifest.app.signerSha256` if present):
       - **Match:** commits `SessionPackageInstaller.install(context, listOf(apk), targetPackage = context.packageName)`.
       - **Mismatch:** returns `SelfUpdatePreflight.SignatureMismatch(currentSha, incomingSha, apk)` so UI opens the **Keystore Backup Migration Dialog** (Step 1: inline **`Export signing key (.p12)`**, Step 2: uninstall old Eris, Step 3: install saved/shared APK, Step 4: import `.p12`).

#### [MODIFY] `patcher/app/src/main/res/xml/file_paths.xml`
- Add `<cache-path name="updates" path="updates/"/>` to support exporting/sharing the downloaded APK during guided signature-migration fallback.

#### [MODIFY] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/service/PatchingService.kt`
- Add `PatchingService.repatchInstalled(context, delivery, preserveInternalStorageMode, runtimeOverrideFile?)`:
  - Validates `InstalledGame` is Eris-patched (`game.mode != null`), `SignaturePreflightCheck == CompatibleErisSignature`, and all `sourceApkPaths` exist & `.canRead()`.
  - Passes `sourceApkPaths.map(::File)` **directly as read-only inputs** to `ErisPatchPipeline` while allocating a dedicated `workspace = File(work, UUID.randomUUID().toString())` (avoiding ~200–400 MB of duplicate split copies and ensuring `finally` only deletes `workspace`).
  - Always passes `enableInternalStorageMode = preserveInternalStorageMode` (from `installedGame.mode`, NEVER silently flipping to `prefs.mode`).
  - Bypasses the `overrides.size == 2 || SenbeiJniUnpacker.isAvailable` gate strictly in `repatchInstalled` mode (since installed patched splits already contain unpacked 16 KB `libil2cpp.so` & `libnative.so`, validated by `ErisPatchPipeline`), enabling 1-tap runtime repatch on **both Senbei and AGPL-free** builds!

#### [MODIFY] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/data/AppPreferences.kt`
- Update `DEFAULT_REPO` to `"ImaterialC/Eris@pack-en-latest"`; migrate untouched legacy `listOf("ImaterialC/PriconneRe-TL")` cleanly on first read.
- Add `updateChannel: UpdateChannel` (defaults to `NIGHTLY` if `BuildConfig.APP_CHANNEL == "nightly"`, else `STABLE`).
- Add `lastUpdateCheckMs: Long` (30-minute foreground-resume cooldown).
- Clarify `autoCheckPackUpdates` → `autoCheckUpdates` (same `"autoCheck"` SharedPreferences key; default `true` per Option A unless owner prefers `false`).

---

### Component 5: Unified "Check All Updates" UI & ViewModel (`patcher/app/src/main/kotlin/.../ui/`) — *PR 2*

#### [NEW] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/UpdateState.kt`
Pure, unit-testable `UpdateEvaluator` with explicit cross-channel `versionCode` precedence:

- **App track evaluation (`evaluateApp`):**
  1. No release on channel (HTTP 404) → `ChannelEmpty` (offers 1-tap `"Switch to Nightly"` when on Stable).
  2. `remote.app.versionCode > localVersionCode` → `UpdateAvailable` (handles normal upgrades, same-commit `nightly 440 → stable 441`, and `stable 431 → nightly 440`).
  3. `remote.app.versionCode < localVersionCode` → `InstalledNewerThanChannel` (`"Installed Nightly (440) is newer than Stable v0.2.0 (411). Android blocks downgrades."`).
  4. `remote.app.versionCode == localVersionCode`:
     - If `remote.commitSha != localGitSha` or (`bundledRuntimeSha != null && remote.runtime.arm64V8a.sha256 != bundledRuntimeSha`) → `UpdateAvailable` (same-`versionCode` rebuild; Android permits same-signer reinstall).
     - Else → `UpToDate`.
- **Runtime track evaluation (`evaluateRuntime`):**
  - Compares `installedGame.runtimeSha256`, `bundledRuntimeSha256`, and `remote.runtime.arm64V8a.sha256`:
    - Game missing / unpatched / `IncompatibleSignature` → `NeedsInitialPatch` (`Open Patcher`).
    - `installed == remote && installed == bundled` → `UpToDate`.
    - `bundled != installed` (and `game.patched && keyMatches`) → `RepatchWithBundled` (**1-Tap Repatch Priconne JP**, zero download, preserves `game.mode`).
    - `remote != bundled && appStatus is UpdateAvailable` → `UpdateAppFirst` (guides Step 1: Update Eris → Step 2: Repatch).
    - `remote != bundled && appStatus !is UpdateAvailable` → `DownloadRuntimeAndRepatch` (pure runtime hotfix: downloads verified `liberis-arm64-v8a.so`, runs `Elf16KbValidator.requireAarch6416Kb`, triggers `repatchInstalled`).
- **Pack track evaluation (`evaluatePack`):**
  - Compares `installed.packId`, `installed.coreSha256`, and (if `textures` enabled) `installed.texturesSha256` against remote `tiers`.
  - Flags `downgradeToLeanWarning = (installedAndroidStoryBundles > 0 && remote.capabilities?.fullStories == false)`.
  - Flags `requiresNewerRuntime` against both bundled runtime and installed game runtime status.
  - Exposes formatted Core & Textures MB sizes right on the status model.

#### [MODIFY] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/ErisAppViewModel.kt`
- In `init`: run `AppSelfUpdater.cleanupStaleUpdates(app)` and compute cached `bundledRuntimeSha256` from `app.assets.open(PatchingService.RUNTIME)` on `Dispatchers.IO`.
- In `refresh()`: replace one-shot `checkOnLaunch` with cooldown-gated automatic check (`autoCheck && !busy && !PatchingService.state.value.busy && !autoCheckInFlight && (now - prefs.lastUpdateCheckMs >= 30.minutes)` with 5-minute in-memory retry backoff on network failure).
- Add `checkAllUpdates(automatic: Boolean = false)` running `ErisReleaseClient.fetch(updateChannel)` and `GitHubReleaseClient.fetchLatestManifest(selected, token)` in parallel (partial-failure tolerant: one failing track never hides results from the other tracks).
- Add `startAppSelfUpdate()`, `repatchInstalledGame(useDownloadedRuntime: Boolean = false)`, and `chooseUpdateChannel(channel)`.

#### [NEW] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/components/UpdatesCard.kt`
- Astral Purple `CollapsibleGradientCard("Updates", reveal = links.reveal(Section.UPDATES))`:
  - Channel chips (`Stable` / `Nightly`), **"Check all updates"** `GradientPillButton`, last-checked timestamp, and `"Check updates automatically"` toggle.
  - 3 crisp status rows:
    1. **Eris App** (`Senbei · On-device` or `AGPL-free`, `vName (vCode)`, APK MB size, CTA: `Update Eris` / `Allow installs from Eris` / `Switch to Nightly` / `✓ Up to date`).
    2. **Priconne Runtime (`liberis.so`)** (short SHA comparison, storage-mode preservation note if `mismatchedMode != null`, CTA: `Repatch Priconne JP` / `Update Eris first` / `Open Patcher` / `✓ Up to date`).
    3. **Translation Pack** (`Full Stories (2,367)` vs `Lean`, **Core XX MB · Textures YY MB** shown upfront, CTA: `Update pack` / `✓ Up to date`).
  - Inline **Signature Mismatch Migration Dialog** with Step 1 **`Export signing key (.p12)`** (reusing `vm.exportUri`), Step 2 Uninstall old Eris, Step 3 Save/Share downloaded APK, Step 4 Import `.p12`.

#### [MODIFY] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/ErisApp.kt`, `HomeScreen.kt`, `PacksScreen.kt`, `AboutScreen.kt`, `TranslationUpdateDialog.kt`
- **`StatusHeader` (`ErisApp.kt`):** Clickable compact update pill (`1 update` / `2 updates` / `Repatch ready`) jumping to `Section.UPDATES`.
- **`HomeScreen.kt`:** Render `UpdatesCard` directly above `PacksScreen`.
- **`PacksScreen.kt`:** Keep custom repo management (`Add`/`Edit`/`Remove`), `PackPills`, `Include textures`, and `Import local pack`; remove duplicate auto-check toggle (centralized in `UpdatesCard` or kept in sync).
- **`TranslationUpdateDialog.kt`:** Show pre-download `Full Stories (2,367)` vs `Lean Stories (JSON)` badge + exact Core/Textures MB sizes; warn explicitly if downgrading Full Stories → Lean while `enable_story_bundle_swap` is ON.
- **`AboutScreen.kt`:** Display active channel, `BuildConfig.GIT_SHA.take(7)`, bundled `liberis.so` short hash, and a quick `"Check all updates"` button jumping to `Section.UPDATES`.

---

## Verification Plan

### Automated Tests
1. **Patcher Core (`gradle -p patcher :patcher-core:test`):**
   - `ErisReleaseClientTest`: valid `eris-release.json` parsing, path-traversal/bad-SHA rejection, `stable`/`nightly` URL resolution, HTTP 404 → `NoReleasePublishedException`.
   - `PackManagerTest`: `owner/repo@tag` resolution (`ImaterialC/Eris@pack-en-latest`), hash-stamped archive names, `capabilities` parsing, **and cross-host redirect `Authorization` header stripping test**.
   - `DexInjectorTest`: refreshes standalone Eris bridge DEX when bytes differ; no-op when byte-identical; rejects any DEX containing non-Eris `class_defs` or `classes.dex`.
2. **Android App (`gradle -p patcher :app:testDebugUnitTest`):**
   - `UpdateEvaluatorTest`: full matrix covering flavor lock (`Senbei` vs `AGPL-free`), `versionCode` precedence (`nightly 440 → stable 441`, `nightly 440` vs older `stable 411` → `InstalledNewerThanChannel`, same-`versionCode` rebuild), 3-way runtime hash states, Lean-downgrade warning, and 30-min resume cooldown logic.
3. **Compiler & CI Scripts (`pytest compiler/tests -v`):**
   - Verify `capabilities` (`android_story_bundles`, `full_stories`, `truth_version`, `compiler_sha`) emitted and passes `eris-compile validate-pack --schema docs/specs/eris-pack.schema.json`.
   - Verify `--stamp-archives` produces valid hash-stamped ZIPs.
   - Unit-test `scripts/ci/build_release_manifest.py` and `scripts/ci/prune_rolling_assets.py` (including out-of-order `version_code` rejection and 1-build retention grace window).
4. **CI Gates:**
   - PR build (no secrets): both Senbei & AGPL-free debug + unsigned release APKs build, pass `zipalign -c -P 16` + `verify_apk.py`, plus `:patcher-core:test`, `:app:testDebugUnitTest`, `ctest`, and 3-way pack contract.
   - `main` push (with secrets): both flavors assemble **signed** R8 release APKs, pass `apksigner verify --verbose --min-sdk-version 24`, publish to `nightly` cleanly, and `https://github.com/ImaterialC/Eris/releases/download/nightly/eris-release.json` returns HTTP 200.
   - `pack-ci.yml` dispatch (`publish_release=true`, `full_stories=true`): publishes to `pack-en-latest` with `--latest=false`, verified not to change `/releases/latest`.

### Manual / Emulator Verification (MuMu `#0 Eris_Test`, Android 15)
1. **Debug → Signed Release Migration Guard:** Install an older debug-signed Eris APK, run **Check all updates** on `Nightly`, tap **Update Eris**, confirm preflight blocks incompatible install *before* Android PackageInstaller and shows the `.p12` Export Migration dialog.
2. **In-Place Self-Update & Startup Cache Cleanup:** Install Signed Nightly #1 (`versionCode = 10N`), update to Signed Nightly #2 (`10(N+1)`) via `SessionPackageInstaller` (even while Priconne delivery is set to `SAVE` or `SHIZUKU`), confirm zero signature mismatch, preserved `KeystoreManager` fingerprint & `AppPreferences`, and `cacheDir/updates/` cleaned automatically on next launch.
3. **Flavor Lock:** On an `AGPL-free` signed install, confirm **Check all updates** selects `eris-app-agpl-free-*.apk` (never `senbei`).
4. **Zero-Copy One-Tap Runtime Repatch & Storage Mode Preservation:** With Priconne JP patched using an older `liberis.so` in `Android/media` (and `prefs.mode` temporarily toggled to `INTERNAL_PROVIDER` to test mismatch), confirm `UpdatesCard` detects `installedSha != bundledSha`, runs **Repatch Priconne JP** directly from `/data/app/` splits without copying inputs, preserves `Android/media` mode, keeps Cygames login intact, refreshes `eris-bridge.dex`, and immediately flips to `✓ Up to date`.
5. **Pack Update from `pack-en-latest`:** Confirm pre-download `Full Stories (2,367)` + exact MB sizes render on `UpdatesCard` and `TranslationUpdateDialog`, install updates `PackPills` immediately, and Priconne JP launches with EN translations & story swap active.
