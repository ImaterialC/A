# Execution Handoff — Unified "Check All Updates" & Automated GitHub Release Publishing

- **Date:** 2026-12-29 (WIB)
- **Plan Baseline:** `ImaterialC/A@e684484e08768561f0369c107374ad8a1cdfb09d` (`Eris/Plans/2026-12-29_Check-All-Updates-and-Release-Automation-Plan.md`, Rev 2) + user override (simple once-per-app-open auto-check, default `true`, badge only)
- **Target Repo & Worktree:** `ImaterialC/Eris` (`main@10d86af722663c1aa5c00c1478a0e700976f022c`), clean sibling worktree at `D:\Eris-CheckUpdates`
- **Local Commits (not pushed to `ImaterialC/Eris`):**
  - **PR 1 (`feat/release-automation-core` @ `b515f9e`):** CI release automation, Gradle signing/versioning, `eris-release.json` + `ErisReleaseClient`, compiler `capabilities`/`--stamp-archives`, and `DexInjector` `class_defs` refresh (zero file overlap with PR #20 `14541f76`).
  - **PR 2 (`feat/check-all-updates` @ `07cb735`, stacked on `b515f9e`):** Android `Check All Updates` UI, `InstalledGame` runtime SHA-256 inspection, verified `AppSelfUpdater` + `.p12` migration guard, and zero-copy `PatchingService.repatchInstalled`.

---

## Changes

### PR 1 (`feat/release-automation-core` @ `b515f9e`)
- **Schemas & Compiler:**
  - `docs/specs/eris-release.schema.json` [NEW]: Schema v1 for `eris-release.json` (`stable`/`nightly` app flavors, `signer_sha256`, `runtime.arm64_v8a`, `cli`).
  - `docs/specs/eris-pack.schema.json`: Additive optional top-level `capabilities` (`android_story_bundles`, `full_stories`, `truth_version`, `compiler_sha`).
  - `compiler/eris_compiler/{config.py,cli.py,packager.py}`: Emit `capabilities` in `eris-pack.json` and `build-report.json`; add `--compiler-sha` and `--stamp-archives` (8-char SHA-256 suffix on tier ZIPs for race-free rolling releases).
- **CI Helpers & Workflows:**
  - `scripts/ci/build_release_manifest.py` [NEW]: Deterministic `eris-release.json` generator + validator.
  - `scripts/ci/prune_rolling_assets.py` [NEW]: `check-monotonic` (prevents out-of-order `version_code`/freshness rollback) and `list-stale` (1-previous-build grace-window pruning).
  - `patcher/app/verify_apk.py`: Added `--verify-signature`, `--apksigner`, and `--write-signer-sha`.
  - `.github/workflows/patcher-ci.yml`: Top-level `contents: read`; `v*` tag trigger; `runtime-host-tests` CTest gate; deterministic `versionCode` (`commit_count * 10` nightly / `* 10 + 1` stable); signed R8 release APKs for both Senbei & AGPL-free when secrets exist (PR-safe unsigned fallback); serialized `publish-release` (`contents: write`) for `nightly` (atomic two-phase rolling prerelease, warns/skips if secrets missing) and `v*` (`--latest=true`, fails if secrets missing).
  - `.github/workflows/pack-ci.yml`: Top-level `contents: read`; daily smart-skip `check-pack-inputs` (`compiler_sha` via `git ls-tree -r HEAD -- compiler/ docs/specs/`); `full_stories=true` default on schedule & dispatch; serialized `publish-pack-release` (`contents: write`, `--latest=false`) to `pack-en-latest` with two-phase upload and 1-build grace prune.
- **Gradle Build & `patcher-core`:**
  - `patcher/app/build.gradle.kts`: Dynamic `ERIS_RUNTIME_VERSION` read from `runtime/CMakeLists.txt`; `-PerisVersionCode`, `-PerisVersionName`, `-PerisAppChannel`, `-PerisGitSha` (`BuildConfig.APP_CHANNEL`, `BuildConfig.GIT_SHA`); conditional `signingConfigs["release"]` from Gradle props / env vars.
  - `patcher/patcher-core/.../core/release/{ErisReleaseManifest.kt,ErisReleaseClient.kt}` [NEW]: Zero-API-quota `ImaterialC/Eris` release client (`stable`/`nightly`, `NoReleasePublishedException` on HTTP 404, verified streaming asset downloads).
  - `patcher/patcher-core/.../core/pack/{GitHubReleaseClient.kt,TierDownloader.kt,PackManifest.kt}`: Added `owner/repo@tag` shorthand (`ImaterialC/Eris@pack-en-latest`), cross-origin redirect `Authorization`-stripping network interceptor (`TokenOrigin`), shared `downloadVerifiedFile`, and `PackManifestCapabilities`.
  - `patcher/patcher-core/.../core/dex/DexInjector.kt` & `ErisPatchPipeline.kt`: Added pure-Kotlin DEX `class_defs` ownership parser (`readDexClassDescriptors`) to safely refresh standalone Eris bridge DEXs in-place while rejecting merged/unrecognized DEXs.

### PR 2 (`feat/check-all-updates` @ `07cb735`)
- **Runtime Inspection, Self-Updater & One-Tap Repatch:**
  - `patcher/app/.../installer/InstalledGame.kt`: Single-pass cached scan adding `runtimeSha256`, `sourceApkPaths`, `versionName`, `versionCode`, plus `computeBundledRuntimeSha256(context)` reading `assets/runtime/arm64-v8a/liberis.so` once on IO.
  - `patcher/app/.../installer/SessionPackageInstaller.kt`: Parameterized `targetPackage: String = GAME`; sets `USER_ACTION_NOT_REQUIRED` on Android 12+ self-updates.
  - `patcher/app/.../installer/AppSelfUpdater.kt` [NEW] & `res/xml/file_paths.xml`: `SessionPackageInstaller`-only self-update with startup stale-APK cleanup (`cleanupStaleUpdates`), flavor match (`libsenbei_jni.so` iff `INCLUDE_SENBEI`), `ApkSigningService.verifyApk` + `signer_sha256` + `packageName` + `versionCode` preflight, and `SignatureMismatch` return for guided `.p12` backup migration.
  - `patcher/app/.../service/PatchingService.kt`: Added `repatchInstalled(...)` reading `/data/app/` `sourceApkPaths` directly (read-only) with an isolated `patch_work/<uuid>` workspace, preserving `installedGame.mode`, and supporting both Senbei & AGPL-free builds.
  - `patcher/app/.../data/AppPreferences.kt`: Default pack repo migrated cleanly to `ImaterialC/Eris@pack-en-latest`; added `updateChannel` (defaults to APK's `APP_CHANNEL`); `autoCheckPackUpdates` defaults to `true`.
- **Unified "Check All Updates" UI:**
  - `patcher/app/.../ui/UpdateState.kt` [NEW]: Pure `UpdateEvaluator` with `versionCode`-first app comparison (`InstalledNewerThanChannel`, `ChannelEmpty`, same-versionCode rebuild), 3-way runtime hash comparison (`RepatchWithBundled`, `UpdateAppFirst`, `DownloadAndRepatch`), and pack `Full Stories`/Lean downgrade + MB size evaluation.
  - `patcher/app/.../ui/ErisAppViewModel.kt`: Startup cache cleanup + cached `bundledRuntimeSha`; simple once-per-app-open silent auto-check (badge only, non-blocking `checkingUpdates`, no modal/error snackbars); parallel `checkAllUpdates()`, `startAppSelfUpdate()`, and `repatchInstalledGame()`.
  - `patcher/app/.../ui/components/UpdatesCard.kt` [NEW]: Channel selector, single **"Check all updates"** button, 3-track status rows with upfront MB sizes & 1-tap actions, and inline **Signature Mismatch Migration Dialog** with Step 1 `.p12` export.
  - `patcher/app/.../ui/{ErisApp.kt,screens/HomeScreen.kt,screens/PacksScreen.kt,screens/AboutScreen.kt,screens/PatcherScreen.kt,components/TranslationUpdateDialog.kt}`: Clickable `StatusHeader` update badge (`Section.UPDATES`), top-level `SessionPackageInstaller.confirmation` banner, `Full Stories`/Lean pre-download badge & downgrade warning in `TranslationUpdateDialog`, and `AboutScreen` build/runtime hash info.

---

## Verification & Unverified State

- **Verified locally:**
  - `python -m py_compile` passed on all 6 modified/new Python files (`cli.py`, `config.py`, `packager.py`, `build_release_manifest.py`, `prune_rolling_assets.py`, `verify_apk.py`).
  - Both JSON schemas (`eris-release.schema.json`, `eris-pack.schema.json`) and both GitHub Actions YAML workflows (`patcher-ci.yml`, `pack-ci.yml`) parsed cleanly.
  - Priconne-only grep check on `patcher/app/src` passed (`0` matches).
- **Unverified (blocked on local host environment / per handoff rules):**
  - Kotlin/Android compilation (`gradle` is not installed on host PATH) — `:patcher-core:compileKotlin`, `:app:compileDebugKotlin`, `:app:assembleRelease`, and unit test suites have NOT been executed yet.
  - Live CI runs (`patcher-ci.yml` / `pack-ci.yml`), signing secret injection, and Android 15 emulator/device verification on MuMu `#0 Eris_Test`.

---

## Test Focus

1. **Patcher Core (`:patcher-core:test`):**
   - `ErisReleaseManifestParser` & `ErisReleaseClient` (valid schema v1, path-traversal/bad-SHA rejection, `stable`/`nightly` URL resolution, HTTP 404 → `NoReleasePublishedException`).
   - `GitHubReleaseClient` `owner/repo@tag` resolution and `TokenOrigin` cross-host redirect `Authorization` header stripping.
   - `DexInjector` `readDexClassDescriptors`: byte-identical no-op, standalone Eris bridge refresh, rejection of `classes.dex` and any DEX defining a non-Eris class.
2. **Android App (`:app:testDebugUnitTest`):**
   - `UpdateEvaluator` matrix: flavor lock (`Senbei` vs `AGPL-free`), `versionCode` precedence (`nightly 440 → stable 441`, `nightly 440` vs `stable 411` → `InstalledNewerThanChannel`, same-versionCode rebuild), 3-way runtime hash states (`RepatchWithBundled`, `UpdateAppFirst`, `DownloadAndRepatch`), Lean downgrade warning, and `InstalledGame` runtime SHA-256 scan.
3. **Compiler & CI Scripts (`pytest compiler/tests`):**
   - `capabilities` emission (`android_story_bundles`, `full_stories`, `truth_version`, `compiler_sha`), `--stamp-archives` validation against `eris-pack.schema.json`, and `build_release_manifest.py` + `prune_rolling_assets.py` (out-of-order `version_code` rejection + 1-build grace retention).
4. **Live Android 15 QA (MuMu `#0 Eris_Test`):**
   - Debug → signed release `SignatureMismatch` preflight + inline `.p12` export migration flow.
   - Signed Nightly #1 → Nightly #2 in-place self-update via `SessionPackageInstaller` (even while Priconne delivery is `SAVE`/`SHIZUKU`) and startup cleanup of `cacheDir/updates/`.
   - Zero-copy one-tap `repatchInstalled` preserving `Android/media` mode even when `prefs.mode` is mismatched, keeping Cygames login intact, and flipping to `✓ Up to date`.
   - `pack-en-latest` Full Stories pack update displaying upfront MB sizes and `Full Stories (2,367)`.

---

## Remaining Chores

- Author & run unit tests for `ErisReleaseClient`, `GitHubReleaseClient` `@tag`/redirect token stripping, `DexInjector` `class_defs` refresh, `UpdateEvaluator`, compiler `capabilities`/`--stamp-archives`, and `scripts/ci/*`.
- Run full CI verification by pushing `feat/release-automation-core` (PR 1) first, followed by `feat/check-all-updates` (PR 2).
- Owner one-time setup: generate persistent Android Release Keystore, back it up offline, and add the 4 `ERIS_ANDROID_KEYSTORE_*` GitHub Actions secrets in `ImaterialC/Eris` before merging PR 1 to `main` / tagging `v*`.
- Run live MuMu `#0 Eris_Test` Android 15 verification once the first signed `nightly` and `pack-en-latest` releases publish.
