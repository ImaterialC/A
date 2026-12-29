# Unified "Check All Updates" & Automated GitHub Release Publishing Plan

- **Date:** 2026-12-29 (WIB)
- **Target Baseline:** `ImaterialC/Eris` `main@10d86af722663c1aa5c00c1478a0e700976f022c` (currently `0` GitHub Releases)
- **Coordination Context:** `ImaterialC/A` — `Eris/Plans/2026-12-28_Phase4-Master-Roadmap-and-Wishlist.md`, `Eris/Plans/2026-12-29_CI-Artifact-Discovery-and-Download-Playbook.md`

## Goal Description

Eliminate manual GitHub Actions artifact downloads and one-by-one file shuffling by pairing **automated GitHub Release publishing** in `ImaterialC/Eris` with a single unified **"Check all updates"** workflow inside the Eris Android app (`dev.imaterial.cornelia.eris`).

In one zero-API-quota check, Eris will inspect and surface actionable upgrades across all three moving parts:
1. **Eris Android App + bundled Senbei JNI (`libsenbei_jni.so`):** Flavor-locked (`Senbei · On-device` vs `AGPL-free`) release discovery, SHA-256 + APK signature verification, and smooth in-place self-updates backed by a persistent CI signing keystore.
2. **Eris Runtime (`liberis.so`):** Exact SHA-256 comparison of the `lib/arm64-v8a/liberis.so` embedded inside the installed Priconne JP APK against both Eris's bundled runtime and the latest remote release, surfacing a **one-tap in-place repatch** directly from the installed game splits (preserving game data and Cygames login).
3. **Translation Packs (`eris-pack.json` + tiered ZIPs):** Automated `Pack CI` publishing with pre-download awareness of **Full Stories (`2,367` Android bundles) vs Lean** and **Textures**, integrated with the existing pack installer and custom repo support.
4. **Automated GitHub Releases:** Rolling `nightly` and tagged `vX.Y.Z` app/runtime releases from `patcher-ci.yml`, plus rolling `pack-en-latest` releases from `pack-ci.yml` — zero GitHub API rate-limit exposure, zero `/releases/latest` collisions, and zero mid-upload race conditions.

```mermaid
flowchart LR
    subgraph CI["GitHub Actions (ImaterialC/Eris)"]
        P["patcher-ci.yml\n(main push & v* tags)\n+ Release Keystore Secrets"]
        K["pack-ci.yml\n(daily smart-skip & dispatch)\nfull_stories=true"]
    end

    subgraph GH["Zero-API-Quota GitHub Release Feeds"]
        S["Stable: releases/latest/download/\neris-release.json (vX.Y.Z)"]
        N["Nightly: releases/download/nightly/\neris-release.json (rolling prerelease)"]
        PK["EN Pack: releases/download/pack-en-latest/\neris-pack.json (rolling, --latest=false)"]
    end

    subgraph APP["Eris Android App (Check All Updates)"]
        UC["UpdateCoordinator\n(parallel HTTPS manifest fetch\n+ local InstalledGame SHA-256)"]
        SU["AppSelfUpdater\n(flavor match + APK cert preflight\n+ Session/Shizuku install)"]
        RP["One-Tap Repatch\n(installed Priconne splits\n+ bundled/verified liberis.so\n+ refreshed bridge DEX)"]
        PI["PackInstaller\n(Full/Lean guard + Textures\n+ atomic extraction)"]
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

## Critical Review of Existing Design & Architecture Opinions

Before locking implementation details, here are seven concrete gaps and design trade-offs found in `main@10d86af7`:

### 1. Ephemeral CI Debug Keys Break In-Place Updates Today
- `patcher/app/build.gradle.kts` currently hardcodes `versionCode = 1`, `versionName = "0.1.0"`, and has **no release signing config**.
- `patcher-ci.yml` uploads `app-debug.apk` (signed with a brand-new random `~/.android/debug.keystore` generated on every ephemeral Ubuntu runner) and `app-release-unsigned.apk` (uninstallable on Android). `android-app-agpl-free` does not build a release APK at all.
- **Consequence:** No two CI builds can currently update each other in-place. Fixing this requires a persistent release keystore in GitHub Secrets, building signed R8 release APKs for **both** flavors (`senbei` and `agpl-free`), and a strictly monotonic `versionCode`.

### 2. GitHub `/releases/latest` Collision & Broken Default Pack Repo
- GitHub has only **one** `/releases/latest` pointer per repository. If `patcher-ci.yml` and `pack-ci.yml` both publish normal releases to `ImaterialC/Eris`, whichever ran last steals `/releases/latest`, breaking the other's URL.
- Meanwhile, `AppPreferences.DEFAULT_REPO` currently points to `"ImaterialC/PriconneRe-TL"` (which has 0 releases and returns HTTP 404), while `pack-ci.yml` runs inside `ImaterialC/Eris`.
- **Fix:** Isolate feeds by release tag and `--latest` policy:
  - **Stable App + Runtime (`vX.Y.Z`):** Only releases ever marked `--latest=true` → `https://github.com/ImaterialC/Eris/releases/latest/download/eris-release.json`.
  - **Nightly App + Runtime (`nightly`):** Rolling prerelease (`--prerelease --latest=false`) → `https://github.com/ImaterialC/Eris/releases/download/nightly/eris-release.json`.
  - **Official EN Pack (`pack-en-latest`):** Rolling non-latest release (`--latest=false`) → `https://github.com/ImaterialC/Eris/releases/download/pack-en-latest/eris-pack.json`, with new shorthand `owner/repo@tag` (`ImaterialC/Eris@pack-en-latest`) supported in `GitHubReleaseClient`.

### 3. Rolling-Tag Mid-Upload Race Condition
- If CI overwrites a fixed filename like `eris-app-senbei.apk` directly on `nightly` or `eris-pack-en-core.zip` on `pack-en-latest`, a user checking updates during the multi-second upload window can download the old manifest with the new binary (or vice versa), causing spurious SHA-256 failures or 404s.
- **Fix (Two-Phase Atomic Rolling Tag):**
  1. Stamp binary filenames with short SHA/hash (`eris-app-senbei-<sha7>.apk`, `liberis-arm64-v8a-<sha7>.so`, `eris-pack-en-core-<sha8>.zip`).
  2. Upload new binaries **first**, then upload the pointer manifest (`eris-release.json` or `eris-pack.json`) **last** with `--clobber`.
  3. Prune assets older than the **previous 1 build** (1-cycle grace window so in-flight downloads never 404 while keeping release storage clean).
  - Note: `PackManifestParser` (`[A-Za-z0-9._-]+.zip`) and `eris-pack.schema.json` already accept hash-suffixed tier archive names without any breaking schema change.

### 4. Security Trust Boundary: App-Bundled Runtime vs Standalone `liberis.so`
- **Important security critique:** Because `eris-release.json` and raw `.so` assets live on the same GitHub Releases host, SHA-256 checks in `eris-release.json` defend against corruption and rolling-tag races — **not** against a compromised GitHub token/repo.
- By contrast, an **Eris APK update** IS cryptographically anchored to the owner's offline Android Release Keystore: Android (and our preflight verifier) refuses any APK whose signing certificate does not match the installed Eris app.
- Since `patcher-ci.yml` already triggers on `runtime/**` AND `patcher/**` on `main` and bundles `liberis.so` + `eris-bridge.dex` inside the signed Eris APK:
  - **Recommended default flow:** Treat **Signed Eris App Update → One-Tap Repatch (using bundled `liberis.so`)** as the primary trust-anchored update path. This guarantees cryptographic provenance *and* prevents version skew between `liberis.so`, `eris-bridge.dex`, and `RuntimeConfigStore` UI toggles.
  - Still publish standalone `liberis-arm64-v8a.so` as a release asset (for Path 1 CLI, hardware tests, and advanced overrides) and record its SHA-256 in `eris-release.json`. Only offer direct in-app standalone `liberis.so` download if a runtime-only release has no newer Eris app (or behind an explicit advanced action).

### 5. Three Hidden Bugs in `10d86af7` That Would Break Self-Update & One-Tap Repatch
Code inspection uncovered three concrete blockers that must be fixed as part of this design:
1. **`DexInjector.kt:46–56` skips refreshing modern bridge DEXs:** Once `ErisDocumentsProvider` is detected inside an already-injected `classesN.dex`, `DexInjector` returns early without overwriting it. When Phase 4C updates `game-bridge` (e.g. cold-boot toast pill), one-tap repatching an already-patched APK would silently keep the stale `eris-bridge.dex`! We should refresh any standalone Eris bridge DEX (`dex.name != "classes.dex" && dex.length() <= 256 * 1024 && contains(ErisApplication) && contains(ErisBootstrap)`) whenever its bytes differ from `bridgeDexBytes`.
2. **`PatchingService.kt:160` blocks `AGPL-free` one-tap repatch:** `check(overrides.size == 2 || SenbeiJniUnpacker.isAvailable)` rejects patching on `AGPL-free` even when repatching an already-patched Priconne JP APK whose `libil2cpp.so` and `libnative.so` are **already unpacked** (which `ErisPatchPipeline.kt:279` already handles safely via `Elf16KbValidator.requireAarch6416Kb`!).
3. **`SessionPackageInstaller.kt:24` hardcodes `setAppPackageName(GAME)`:** It cannot install self-updates for `dev.imaterial.cornelia.eris` without parameterizing `packageName`.

### 6. Pre-Download Pack Capability Blindness & Weekly Pack Lag
- `eris-pack.json` `counts.bundles` sums movie/lipsync bundles together with `story_bundles/android/*.unity3d`, so Eris currently cannot tell whether a remote pack is **Full Stories (`2,367`)** or **Lean (`0`)** until *after* downloading and extracting it.
- `pack-ci.yml` currently runs only once a week (Monday 04:00 UTC) with `full_stories` unset (`false`), meaning weekly builds omit binary story bundles and translation edits wait up to 7 days.
- **Fix:** Add a backward-compatible top-level `capabilities` block (`android_story_bundles`, `full_stories`, `truth_version`) to `eris-pack.json` (permitted by `"additionalProperties": true` in Schema v1), warn before downgrading a Full Stories install to a Lean pack, and switch `pack-ci.yml` to a **daily 10-second smart-skip check** that compiles & publishes only when `PriconneRe-TL` HEAD, JP `TruthVersion`, or `compiler/` actually changed.

### 7. First-Time Debug → Release Migration Data-Loss Guard
- Anyone currently running an older CI `app-debug.apk` (including MuMu `#0 Eris_Test`) has a different signing cert from the new persistent Release Keystore.
- Uninstalling Eris wipes its internal `KeystoreManager` (`eris-signing.p12`). If a user hits `INSTALL_FAILED_UPDATE_INCOMPATIBLE` and uninstalls Eris without exporting `.p12`, they lose in-place update compatibility with their already-patched Priconne JP!
- **Fix:** Verify the downloaded APK's signing certificate against the running Eris app **before** invoking Android's installer. On mismatch, block the install and display a guided migration dialog with an inline **"Export signing key (.p12)"** button as Step 1.

---

## User Review Required & Open Questions

> [!IMPORTANT]
> Please confirm or adjust the five decisions below before implementation begins:

1. **Default Update Channel (Stable vs Nightly):**
   - Since `ImaterialC/Eris` currently has `0` tagged `v*` releases, should the app default to:
     - **(Recommended) `Stable` default, with a clear 1-tap "Switch to Nightly" card when no `v*` tag exists yet** — *and* Nightly APKs default their initial channel preference to `Nightly` (`BuildConfig.APP_CHANNEL == "nightly"`) while Stable APKs default to `Stable`?
     - That way, installing a Nightly APK tracks `nightly` automatically, installing a Stable `vX.Y.Z` APK tracks `stable` automatically, and users can freely toggle channels in Updates/Advanced!
2. **Unified Signing Keystore Across Stable & Nightly:**
   - Confirm using **one persistent Release Keystore** (stored in 4 GitHub Secrets: `ERIS_ANDROID_KEYSTORE_B64`, `ERIS_ANDROID_KEYSTORE_PASSWORD`, `ERIS_ANDROID_KEY_ALIAS`, `ERIS_ANDROID_KEY_PASSWORD`) for both `nightly` and `v*` stable builds under `dev.imaterial.cornelia.eris`.
   - Alternative (`applicationIdSuffix = ".nightly"` + second keystore) is **not recommended** because it isolates Priconne's `.p12` signing key and causes signature conflicts against the installed game.
3. **Pack Hosting Repo, Frequency & Default `full_stories`:**
   - Confirm publishing official EN packs directly to `ImaterialC/Eris` rolling tag `pack-en-latest` (`--latest=false`, zero extra PATs needed) with **`full_stories = true` by default** and a **daily smart-skip cron** (builds only when `PriconneRe-TL`, `TruthVersion`, or `compiler/` changes).
   - Alternative: keep `full_stories = false` as default or publish dual tags (`pack-en-latest` Full + `pack-en-lean-latest` Lean), or push to `ImaterialC/PriconneRe-TL` via a cross-repo PAT.
4. **Standalone `liberis.so` Download Policy:**
   - Confirm **App-bundled primary** (when both a newer Eris app and newer `liberis.so` exist, prompt Step 1: Update Eris → Step 2: One-tap Repatch Priconne JP using the keystore-signed bundled runtime) while still publishing `liberis-arm64-v8a.so` as a release asset for CLI/advanced users and optional runtime-only hotfixes.
5. **Recommended PR Split:**
   - **PR 1 (CI, Release Publishing, Signing & Core Clients):** Gradle signing/versioning/hashes, `eris-release.json` schema + `ErisReleaseClient`, `GitHubReleaseClient` `@tag` support, `DexInjector` bridge refresh fix, `packager.py` `capabilities`, `patcher-ci.yml` (`nightly` + `v*` + runtime host tests), `pack-ci.yml` (daily smart-skip + `pack-en-latest`).
   - **PR 2 (Android App "Check All Updates", Self-Updater & One-Tap Repatch UX):** `InstalledGame` runtime SHA-256, `AppSelfUpdater` + preflight cert check + `.p12` migration guard, `SessionPackageInstaller` parameterization, `PatchingService.repatchInstalled`, unified `UpdateCoordinator` + `UpdatesCard` + `StatusHeader` badge + channel switcher + `TranslationUpdateDialog` Full/Lean guard.

> [!WARNING]
> **Manual Owner Action Required Before First Signed Release:**
> Generating and uploading the 4 release keystore GitHub Secrets (`ERIS_ANDROID_KEYSTORE_B64`, `ERIS_ANDROID_KEYSTORE_PASSWORD`, `ERIS_ANDROID_KEY_ALIAS`, `ERIS_ANDROID_KEY_PASSWORD`) in `ImaterialC/Eris` → *Settings → Secrets and variables → Actions* must be done once by the repository owner (and backed up securely offline). Until those secrets exist, `patcher-ci.yml` on `main` will build & verify unsigned release APKs and skip `publish-release` with a clear warning so PR 1 merges cleanly green; `v*` tags will strictly fail if secrets are missing.

---

## Proposed Changes

### Component 1: Release Feed Schemas (`eris-release.json` & Additive `eris-pack.json`)

#### [NEW] `docs/specs/eris-release.schema.json`
Defines the zero-API-quota App + Runtime release descriptor published to `nightly` and `vX.Y.Z` releases:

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

- **Strict validation rules in `ErisReleaseManifestParser`:**
  - `schema_version == 1`
  - Every `asset` filename matches `^[A-Za-z0-9._-]+$` (rejects `/`, `\`, `..`)
  - Every `sha256` matches `^[0-9a-f]{64}$`
  - `size_bytes > 0`
  - `release_url` (if present) must be HTTPS under `github.com/ImaterialC/Eris/`

#### [MODIFY] `compiler/eris_compiler/packager.py` & `docs/specs/eris-pack.schema.json`
- Add optional, backward-compatible top-level `capabilities` object to `eris-pack.json` (preserving `schema_version: 1` and `counts.additionalProperties: false`):
  ```json
  "capabilities": {
    "android_story_bundles": 2367,
    "full_stories": true,
    "truth_version": "10085600"
  }
  ```
- Optional CLI flag `--archive-suffix <str>` (or `--stamp-archives`) in `eris-compile build` so CI can emit SHA-stamped tier ZIP names (`eris-pack-en-core-<sha8>.zip`, `eris-pack-en-textures-<sha8>.zip`) referenced cleanly by `tiers.{core,textures}.archive`, eliminating rolling-tag upload races while keeping local dev builds using plain `eris-pack-en-core.zip`.

---

### Component 2: Android Build Versioning, Signing & Automated CI Publishing

#### [MODIFY] `patcher/app/build.gradle.kts`
- **Monotonic `versionCode` formula:**
  - Accept `-PerisVersionCode`, `-PerisVersionName`, `-PerisAppChannel` (`stable` | `nightly` | `local`), and `-PerisGitSha` Gradle properties (defaulting cleanly to `1`, `"0.1.0"`, `"local"`, `"local"` for offline local builds).
  - In CI (with `fetch-depth: 0`):
    - `commit_count = $(git rev-list --count HEAD)` (currently `43` at `10d86af7`)
    - `nightly` (`main` push): `versionCode = commit_count * 10` (e.g., `440`), `versionName = "0.1.0-nightly.<sha7>"`
    - `stable` (`vX.Y.Z` tag): `versionCode = commit_count * 10 + 1` (e.g., `441`), `versionName = "<tag without leading v>"`
    - **Guarantee:** Users can upgrade in-place from `nightly` (commit N, `10N`) → `stable` (same commit N, `10N+1`) → next `nightly` (commit N+1, `10(N+1)`) → next `stable` (`10M+1`) without ever hitting `INSTALL_FAILED_VERSION_DOWNGRADE`!
- **Embed exact native asset SHA-256s into `BuildConfig`:**
  - Compute SHA-256 of staged `liberis.so` and `libsenbei_jni.so` (if included) during configuration/task execution and expose:
    - `BuildConfig.APP_CHANNEL` (`"stable"`, `"nightly"`, `"local"`)
    - `BuildConfig.GIT_SHA` (40-char or `"local"`)
    - `BuildConfig.BUNDLED_RUNTIME_SHA256` (64-hex or `""` if unstaged)
    - `BuildConfig.BUNDLED_SENBEI_SHA256` (64-hex or `""` if `AGPL-free`)
    - Read `ERIS_RUNTIME_VERSION` from `../../runtime/CMakeLists.txt` (`project(eris VERSION X.Y.Z ...)`) with `"0.1.0"` fallback so Gradle and CMake can never drift!
- **Conditional Release Signing Config (PR-safe):**
  - Read `ERIS_ANDROID_KEYSTORE_FILE`, `ERIS_ANDROID_KEYSTORE_PASSWORD`, `ERIS_ANDROID_KEY_ALIAS`, `ERIS_ANDROID_KEY_PASSWORD` from Gradle properties or env vars.
  - Only attach `signingConfig = signingConfigs.getByName("release")` to `buildTypes.named("release")` when the keystore file exists; otherwise emit `app-release-unsigned.apk` cleanly for PRs and forks.

#### [MODIFY] `patcher/app/verify_apk.py`
- Add optional `--verify-signature` flag (runs `apksigner verify --verbose --min-sdk-version 24` and prints the normalized v2/v3 signing certificate SHA-256) so CI verifies alignment **after** signing and captures `signer_sha256` directly from the verified APK for `eris-release.json`.

#### [MODIFY] `.github/workflows/patcher-ci.yml`
1. **Triggers:** Add `push: tags: ["v*"]` and `workflow_dispatch` input `publish_channel` (`none` / `nightly`).
2. **Add `runtime-host-tests` job:** Build & run `ctest` for `eris_core` (fast ~25s safety gate so `main`/`v*` releases never ship a broken `liberis.so`).
3. **Update `android-app-apk` & `android-app-agpl-free`:**
   - Checkout with `fetch-depth: 0` (to compute deterministic `versionCode`).
   - Build `:app:assembleRelease` for **both** Senbei and AGPL-free flavors (plus `:app:assembleDebug` and `:app:testDebugUnitTest`).
   - When `github.event_name != 'pull_request'` and `secrets.ERIS_ANDROID_KEYSTORE_B64 != ''`: decode keystore to `$RUNNER_TEMP/eris-release.keystore` (never inside repo, `chmod 600`, deleted in `if: always()`), sign both release APKs, verify with `zipalign -c -P 16` + `apksigner verify` + `verify_apk.py`, and upload signed release artifacts.
4. **Add `publish-release` job:**
   - `needs: [jvm-core-and-cli, three-way-pack-contract, runtime-host-tests, senbei-bridge-rust, build-runtime-arm64, android-app-apk, android-app-agpl-free]`
   - `if: (github.event_name == 'push' && (github.ref == 'refs/heads/main' || startsWith(github.ref, 'refs/tags/v'))) || (github.event_name == 'workflow_dispatch' && inputs.publish_channel == 'nightly')`
   - `permissions: contents: write`
   - Generates `eris-release.json` using a small checked-in Python script (`scripts/ci/build_release_manifest.py`) validated against `docs/specs/eris-release.schema.json`.
   - Publishes via `gh release`:
     - `v*` tag → immutable release (`--latest=true`, or `--prerelease` if tag contains `-`), fails loudly if signing secrets missing.
     - `main` push → rolling `nightly` prerelease (`--prerelease --latest=false`): uploads SHA-stamped assets first, uploads `eris-release.json` last with `--clobber`, prunes assets older than the previous 1 build.

#### [MODIFY] `.github/workflows/pack-ci.yml`
1. **Triggers:**
   - Change `schedule` from weekly (`0 4 * * 1`) to **daily** (`0 4 * * *`).
   - Default `workflow_dispatch` inputs: `full_stories: true`, `publish_release: false` (so manual testing doesn't overwrite `pack-en-latest` unless opted in; scheduled runs auto-publish).
2. **Add fast `check-pack-inputs` pre-check job (~10s):**
   - Resolves current `ImaterialC/PriconneRe-TL` HEAD commit (`git ls-remote`), current JP `TruthVersion`, and current `ImaterialC/Eris` compiler tree SHA.
   - Fetches existing `https://github.com/ImaterialC/Eris/releases/download/pack-en-latest/eris-pack.json` (if present) and compares `upstream_commit` + `capabilities.truth_version` + `compiler_sha` (stored in `capabilities`).
   - On `schedule`, skips `build-en-pack` entirely if nothing changed!
3. **Update `build-en-pack`:**
   - On `schedule`, always compile with `full_stories=true` (and textures enabled).
   - Stamp tier ZIP archives with short content hash (`--stamp-archives`) before `eris-compile validate-pack`.
   - Update inline verification script to read `tiers["core"]["archive"]` from `eris-pack.json` instead of hardcoding `eris-pack-en-core.zip`.
4. **Add `publish-pack-release` job (`permissions: contents: write`):**
   - Runs on `schedule` or `workflow_dispatch` with `inputs.publish_release == true` (and `skip_textures != true`).
   - Publishes/updates rolling tag `pack-en-latest` with `--latest=false` (never stealing `/releases/latest` from stable `v*` app releases!): uploads hash-stamped ZIPs first, `eris-pack.json` last (`--clobber`), prunes ZIPs older than 1 previous build.

#### [MODIFY] `runtime/CMakeLists.txt` & `runtime/src/platform/android/entry.cpp` *(small observability enhancement)*
- Add optional `-DERIS_GIT_SHA=<sha7>` cache variable (defaults to `"local"`), logged in `[Boot] liberis.so constructor (v0.1.0+<sha7>)` and included in `eris_get_status_json()`, while keeping `ERIS_RUNTIME_VERSION` strict semver (`"0.1.0"`) so `min_runtime_version` compatibility checks remain untouched.

---

### Component 3: Shared Core (`patcher/patcher-core`)

#### [NEW] `patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/release/ErisReleaseManifest.kt`
- `@Serializable` data classes for `ErisReleaseManifest`, `AppReleaseInfo`, `AppFlavorArtifact`, `RuntimeReleaseInfo`, `ReleaseAsset` + strict `ErisReleaseManifestParser.parse(rawJson)` validator.

#### [NEW] `patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/release/ErisReleaseClient.kt`
- Zero-API-quota client pinned to `ImaterialC/Eris`:
  - `UpdateChannel.STABLE` → `https://github.com/ImaterialC/Eris/releases/latest/download/eris-release.json`
  - `UpdateChannel.NIGHTLY` → `https://github.com/ImaterialC/Eris/releases/download/nightly/eris-release.json`
- Captures resolved tag base URL from redirect chain (exact same pattern as `GitHubReleaseClient`), distinguishes HTTP `404` as a typed `NoReleasePublishedException` (so Stable before `v0.2.0` renders a friendly message instead of a raw IO error), and reuses `TierDownloader`-style streaming download + exact `sizeBytes` + `sha256` verification.

#### [MODIFY] `patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/pack/GitHubReleaseClient.kt`
- Extend `resolveManifestUrl(input)` to support **`owner/repo@tag`** shorthand:
  - `ImaterialC/Eris@pack-en-latest` → `https://github.com/ImaterialC/Eris/releases/download/pack-en-latest/eris-pack.json`
  - Preserve full backward compatibility for `owner/repo` → `/releases/latest/download/eris-pack.json` and direct HTTPS `/eris-pack.json` URLs.
- Harden cross-origin redirect token handling in `TierDownloader` (do not forward `Authorization` header to `objects.githubusercontent.com` / `release-assets.githubusercontent.com`).

#### [MODIFY] `patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/pack/PackManifest.kt`
- Add optional `capabilities: PackManifestCapabilities? = null` (`androidStoryBundles: Int?`, `fullStories: Boolean?`, `truthVersion: String?`) to `PackManifest`.

#### [MODIFY] `patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/dex/DexInjector.kt`
- Fix bridge refresh on repatch: whenever an existing non-`classes.dex` standalone Eris bridge DEX (`length <= 256 KB`, contains both `ErisApplication` and `ErisBootstrap`) differs byte-for-byte from `bridgeDexBytes`, overwrite it in-place with the newer `bridgeDexBytes` (and return `alreadyPresent = true, refreshed = true`).

---

### Component 4: Android Runtime Inspection, Self-Updater & One-Tap Repatch (`patcher/app`)

#### [MODIFY] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/installer/InstalledGame.kt`
- Expand `InstalledGame` to capture in a single cached pass (keyed by `info.lastUpdateTime`):
  - `runtimeSha256: String?` (exact SHA-256 of `lib/arm64-v8a/liberis.so` inside the installed Priconne JP base or split APK)
  - `sourceApkPaths: List<String>` (`listOf(app.sourceDir) + app.splitSourceDirs.orEmpty()`)
  - `versionName: String?` & `versionCode: Long` (useful for displaying `Priconne JP 12.10.0 (330)` in the Updates & Patcher UI)
  - Retain `storyModuleDetected: Boolean?` in the exact same streaming read loop (zero extra I/O!).

#### [MODIFY] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/installer/SessionPackageInstaller.kt`
- Add `targetPackage: String = GAME` parameter to `install(context, files, targetPackage = GAME)` so both Priconne JP installs and Eris self-updates share the exact same `PackageInstaller.Session` pipeline and `PackageInstallerStatusReceiver` confirmation flow.

#### [NEW] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/installer/AppSelfUpdater.kt`
- Handles end-to-end verified self-update for `dev.imaterial.cornelia.eris`:
  1. Selects flavor artifact from `ErisReleaseManifest` strictly matching `BuildConfig.INCLUDE_SENBEI` (`senbei` vs `agpl_free`).
  2. Streams APK to `cacheDir/updates/<asset>.part` with progress callbacks, verifies exact `size_bytes` and `sha256`, atomically renames to `cacheDir/updates/<asset>`.
  3. **Preflight APK Identity & Signature Verification** (using `apksig` `ApkVerifier` + `PackageManager`):
     - Confirms APK signature is cryptographically valid (v2/v3).
     - Confirms `packageName == context.packageName` (`dev.imaterial.cornelia.eris`).
     - Confirms `longVersionCode >= currentVersionCode` (prevents downgrade errors).
     - Confirms Senbei JNI presence inside APK matches `BuildConfig.INCLUDE_SENBEI`.
     - Compares downloaded APK signing cert SHA-256 against `currentAppSignerSha256`:
       - **Match:** proceeds to `SessionPackageInstaller.install(context, listOf(apk), targetPackage = context.packageName)` (or `ShizukuInstaller` if selected & ready).
       - **Mismatch:** returns `SelfUpdatePreflight.SignatureMismatch(currentSha, incomingSha, downloadedApk)` so UI shows the **Keystore Backup Migration Dialog** (Step 1: Export `.p12`, Step 2: Uninstall current Eris, Step 3: Save/Share downloaded APK or install it).

#### [MODIFY] `patcher/app/src/main/res/xml/file_paths.xml`
- Add `<cache-path name="updates" path="updates/"/>` so downloaded update APKs can be safely exported/shared during a guided signature-migration fallback.

#### [MODIFY] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/service/PatchingService.kt`
- Add `PatchingService.repatchInstalled(context, delivery, internalStorageMode, runtimeOverrideFile?)`:
  - Reads `app.sourceDir` + `app.splitSourceDirs` directly from the installed Priconne JP package (no SAF document picker needed!).
  - Verifies `InstalledGame` is already Eris-patched (`game.mode != null`) and `SignaturePreflightCheck == CompatibleErisSignature` before starting.
  - Copies splits into `patch_work`, runs `ErisPatchPipeline` with Eris's bundled `assets/runtime/arm64-v8a/liberis.so` (or verified downloaded `liberis.so` if passed), skips the `overrides.size == 2` guard when `repatchingInstalledPatchedGame == true` (relying on `ErisPatchPipeline`'s 16 KB ELF check on the already-unpacked `libil2cpp.so`/`libnative.so` so **both Senbei and AGPL-free** support 1-tap repatch!), refreshes `eris-bridge.dex`, re-signs with the user's `KeystoreManager` key, and delivers via `SessionPackageInstaller` or `ShizukuInstaller`.

#### [MODIFY] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/data/AppPreferences.kt`
- Change `DEFAULT_REPO` to `"ImaterialC/Eris@pack-en-latest"`.
- Add lightweight one-time migration: if `repositories == listOf("ImaterialC/PriconneRe-TL")` and `selected == "ImaterialC/PriconneRe-TL"` (untouched legacy default), add `"ImaterialC/Eris@pack-en-latest"` and select it while preserving `"ImaterialC/PriconneRe-TL"` in the list if the user customized anything.
- Add `updateChannel: UpdateChannel` (`STABLE` / `NIGHTLY`, defaulting to `NIGHTLY` if `BuildConfig.APP_CHANNEL == "nightly"`, else `STABLE`).
- Add `lastUpdateCheckMs: Long` (to throttle automatic on-open checks, e.g., 30-minute cooldown, while manual taps always run immediately).

---

### Component 5: Unified "Check All Updates" UI & State (`patcher/app/src/main/kotlin/.../ui/`)

#### [NEW] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/UpdateState.kt`
Pure, unit-testable state model and comparison logic (`UpdateEvaluator`) covering all three tracks:

| Track | Up to Date | Actionable States |
| :--- | :--- | :--- |
| **Eris App** (`Senbei · On-device` / `AGPL-free`) | Same `commit_sha` (or `remote.versionCode <= local.versionCode` and same `runtime`/`senbei` hashes) | `UpdateAvailable(remote, flavor)` → **Download & update**; `ChannelEmpty` (Stable before first `v*` tag) → **Switch to Nightly**; `SignatureMismatch` → **Export `.p12` & migrate** |
| **Priconne Runtime (`liberis.so`)** | `installedGame.runtimeSha256 == remote.runtime.sha256` and `== bundledRuntimeSha256` | `RepatchWithBundled` (`bundled != installed` and `game.patched && keyMatches`) → **1-Tap Repatch Priconne JP**; `UpdateAppFirst` (`remote != bundled && appUpdateAvailable`) → **Update Eris first**; `DownloadRuntimeAndRepatch` (`remote != bundled && !appUpdateAvailable`) → **Download `liberis.so` & Repatch**; `NeedsInitialPatch` (`!game.patched` or `keyConflict`) → **Open Patcher** |
| **Translation Pack** | `installed.packId == remote.id && installed.coreSha256 == remote.tiers.core.sha256` (and matching textures hash if `texturesEnabled`) | `UpdateAvailable(remote, downgradeToLeanWarning, requiresNewerRuntime)` → **Update pack** (opens `TranslationUpdateDialog`) |

#### [MODIFY] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/ErisAppViewModel.kt`
- Add `updateChannel`, `updateCheckState` (`Idle`, `Checking`, `Result(appStatus, runtimeStatus, packStatus, checkedAt, errors)`), and `selfUpdateMismatch`.
- Add `checkAllUpdates(automatic: Boolean = false)`:
  - Runs `ErisReleaseClient.fetch(updateChannel)` and `GitHubReleaseClient.fetchLatestManifest(selected, token)` **in parallel** on `Dispatchers.IO`, plus refreshes `InstalledGame` runtime SHA-256 and bundled `assets/runtime/arm64-v8a/liberis.so` SHA-256.
  - Partial-failure tolerant: if the custom pack repo fails (e.g. offline/404), App & Runtime results still render cleanly (and vice versa)!
  - On `automatic = true`: respects 30-minute cooldown, suppresses transient network error snackbars, and populates the `StatusHeader` update badge if any of the 3 tracks has an actionable update (instead of interrupting the user with a modal dialog on every launch).
- Add `startAppSelfUpdate()`, `repatchInstalledGame(useDownloadedRuntime: Boolean = false)`, and `chooseUpdateChannel(channel)`.

#### [NEW] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/components/UpdatesCard.kt`
- Fits seamlessly into the existing Astral Purple `CollapsibleGradientCard` design language (`Section.UPDATES`):
  - Channel selector chips (`Stable` / `Nightly`) + **"Check all updates"** `GradientPillButton` + last-checked timestamp.
  - 3 compact status rows (App + Flavor pill, Priconne Runtime `liberis.so` + short hash diff, Translation Pack + `Full Stories` / `Textures` pills), each with its single clear primary CTA (`Update Eris`, `Repatch Priconne JP`, `Update pack`, or `✓ Up to date`).
  - Inline **Signature Mismatch Migration Dialog** with Step 1 **`Export signing key (.p12)`** (reusing `vm.exportUri` SAF launcher!), Step 2 Uninstall Eris, Step 3 Install saved APK, Step 4 Import `.p12`.

#### [MODIFY] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/ErisApp.kt`, `HomeScreen.kt`, `PacksScreen.kt`, `AboutScreen.kt`, `AdvancedScreen.kt`, `TranslationUpdateDialog.kt`
- **`StatusHeader` (`ErisApp.kt`):** Show a clickable compact pill (`1 update` / `2 updates` / `Repatch ready`) when `updateCheckState` has pending actions; tapping navigates straight to `Section.UPDATES`.
- **`HomeScreen.kt`:** Place `UpdatesCard` prominently (right above or combined cleanly with `PacksScreen`) with `reveal = links.reveal(Section.UPDATES)`.
- **`PacksScreen.kt`:** Keep custom repo management, `PackPills`, `Include textures`, and `Import local pack`; change `"Check updates on app open"` label/description to cover all updates (App, Runtime, Packs) and wire `Check` cleanly.
- **`TranslationUpdateDialog.kt`:** Display pre-download `Full Stories (2,367)` vs `Lean Stories (JSON)` badge from `pack.capabilities`, warn loudly if downgrading from installed Full Stories to Lean while `enable_story_bundle_swap` is ON, and check `minRuntimeVersion` against *both* bundled runtime and installed game status.
- **`AboutScreen.kt`:** Display app channel (`Stable`/`Nightly`), commit SHA (`<sha7>`), bundled `liberis.so` short hash, and a quick `"Check all updates"` button that jumps to `Section.UPDATES`.

---

## Verification Plan

### Automated Tests (Unit & CI Gates)
1. **Patcher Core (`gradle -p patcher :patcher-core:test`):**
   - `ErisReleaseClientTest`: parses valid `eris-release.json`, rejects malformed filenames/paths/SHA-256, resolves `stable` (`/releases/latest/download/eris-release.json`) and `nightly` (`/releases/download/nightly/eris-release.json`), handles HTTP 404 as `NoReleasePublishedException`.
   - `PackManagerTest`: verifies `owner/repo@tag` URL resolution (`ImaterialC/Eris@pack-en-latest`), SHA-stamped tier archive names, and optional `capabilities` parsing.
   - `ApkCoreTest` / `DexInjectorTest`: verifies `DexInjector` refreshes an existing Phase 3B/4B standalone bridge DEX when `bridgeDexBytes` changes, while refusing to touch `classes.dex` or oversized unknown DEXs.
2. **Android App (`gradle -p patcher :app:testDebugUnitTest`):**
   - `UpdateEvaluatorTest`: matrix tests covering:
     - Flavor lock (`Senbei` vs `AGPL-free`)
     - `versionCode` comparison (`nightly` 430 → `stable` 431 → `nightly` 440)
     - 3-way runtime hash comparison (`installed`, `bundled`, `remote`) across unpatched, up-to-date, bundled-newer, remote-newer-with-app, and remote-only states
     - Pack update comparison (same version/different `coreSha256`, textures toggle change, Lean downgrade warning)
     - Signature mismatch preflight decision
3. **Compiler (`pytest compiler/tests -v`):**
   - Verify `capabilities` (`android_story_bundles`, `full_stories`, `truth_version`) emitted in `eris-pack.json`, passes `eris-compile validate-pack --schema docs/specs/eris-pack.schema.json`, and `--stamp-archives` produces valid hash-stamped ZIPs.
4. **CI Artifact & Signing Verification:**
   - PR build (no secrets): both `Senbei` and `AGPL-free` debug + unsigned release APKs build, pass `zipalign -c -P 16` + `verify_apk.py`, and `:app:testDebugUnitTest` + `ctest` + 3-way pack contract pass.
   - `main` push (with secrets configured): both flavors assemble **signed** R8 release APKs, pass `apksigner verify --verbose --min-sdk-version 24`, publish to `nightly` with valid `eris-release.json`, and `curl -fsSL https://github.com/ImaterialC/Eris/releases/download/nightly/eris-release.json` returns HTTP 200.
   - `pack-ci.yml` dispatch (`publish_release=true`, `full_stories=true`): publishes to `pack-en-latest` without hijacking `/releases/latest`, and `curl -fsSL https://github.com/ImaterialC/Eris/releases/download/pack-en-latest/eris-pack.json` returns HTTP 200 with `capabilities.full_stories == true`.

### Manual / Emulator Verification (MuMu `#0 Eris_Test`, Android 15)
1. **Debug → Signed Release Migration Guard:** Install an older debug-signed Eris APK, tap **Check all updates** on `Nightly`, tap **Update Eris**, and verify Eris blocks the incompatible install **before** Android's PackageInstaller and presents the `.p12` Export Migration dialog.
2. **Seamless In-Place Self-Update:** Install Signed Nightly #1 (`versionCode = 10N`), publish Nightly #2 (`versionCode = 10(N+1)`), tap **Check all updates** → **Download & update**, confirm Android updates in-place with **zero signature error**, and verify `KeystoreManager` fingerprint, `AppPreferences`, and storage access remain intact.
3. **Flavor Lock Verification:** On an `AGPL-free` signed install, verify **Check all updates** selects `eris-app-agpl-free-*.apk` (never `senbei`).
4. **One-Tap Runtime Repatch:** With Priconne JP patched using an older `liberis.so`, update Eris (bringing a newer bundled `liberis.so`), tap **Check all updates**, confirm Eris detects `installedSha != bundledSha`, tap **Repatch Priconne JP**, confirm in-place reinstall preserves Cygames login & game data, and verify `InstalledGame.runtimeSha256 == BuildConfig.BUNDLED_RUNTIME_SHA256` immediately afterward (`✓ Up to date`).
5. **Pack Update from `pack-en-latest`:** Tap **Check all updates**, confirm pre-download `Full Stories (2,367)` + `Textures` pills render before downloading, install via `TranslationUpdateDialog`, and confirm `PackPills` updates immediately and Priconne JP boots with EN translations + story swap active.
