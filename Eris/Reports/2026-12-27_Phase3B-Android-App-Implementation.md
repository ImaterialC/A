# Eris Phase 3B · Android app implementation

[HANDOFF: READY FOR TESTING & CHORES]

**Source** · `feat/phase3b-android-app` at [`a29cef4f37930526d85bf96a234366f0f64e7de0`](https://github.com/ImaterialC/Eris/commit/a29cef4f37930526d85bf96a234366f0f64e7de0), verified on origin. The approved updated base was `origin/main` at `f28de1b0618240370bc0910c8f05524e000a6751`. [Plan](https://github.com/ImaterialC/A/blob/d2229eb63f56142696b529bf86210a8fb0b7f24a/Eris/Plans/2026-12-25_Phase3B-Android-App-Plan.md)

## Changes

- Implemented `dev.imaterial.cornelia.eris` with Home, Patcher, Packs and Settings. `PatchingService` handles split inspection, patching, progress and timeout cleanup. Delivery supports Android sessions, Shizuku file descriptors through fixed `cmd package` commands, and APK/XAPK save or share. Signing includes key backup, import and signature preflight.
- Added `ErisDocumentsProvider`, opt-in manifest injection, bridge upgrades, a storage-mode regression case and explicit BouncyCastle provider instances. Internal mode stages a local copy before syncing deltas, so allow extra cache space. The editable default is `ImaterialC/PriconneRe-TL`. Custom HTTPS URLs are supported and bearer tokens stay in memory.
- Used AGP 9 built-in Kotlin, Compose BOM `2026.09.00` and SDK 36. Native checks run in staging tasks. `-PerisIncludeSenbei=false` omits the JNI source directory and requires both pre-unpacked libraries. Added `android-app-apk` and `android-app-agpl-free` with alignment, ELF, bridge DEX and JNI inclusion or exclusion checks. R8 release stays unsigned.

**Static checks passed** · YAML preserved all five existing jobs. TOML and nine XML files parsed. The APK checker passed Python syntax parsing. JNI signatures, AIDL methods, manifest components and keep rules matched. App hygiene and credential-pattern scans returned zero hits. Diff whitespace and scope were clean. Eris main, Archive and Apk were untouched.

## Test Focus

- Check JVM configuration without native artifacts, storage mode off/on/repatch/off, and the minified APK's JNI, AIDL, provider and signing behavior. Verify both Senbei settings, including a reused build directory.
- Exercise merged APK and split XAPK paths, signature conflicts, key restoration, installer cancellation, timeout cleanup and large native inputs. Check media and persisted SAF grants, pack updates, texture removal, custom URLs and interrupted sync.

## Remaining Chores

**UNVERIFIED** · No local builds, tests, lint or hardware runs. PR CI remains pending for JVM, pack contract, Rust, NDK and both APK jobs. Run smoke-327 when applicable. Phase 4 covers real-device unpack time and memory, OEM installation flows and Android 14–17 storage behavior. Lint and source documentation remain for chores.

## Changed files (48)

| Relative to | Files |
| --- | --- |
| Repository root | `.github/workflows/patcher-ci.yml` |
| `patcher/` | `build.gradle.kts`, `game-bridge/src/bridge/java/dev/imaterial/cornelia/eris/bridge/ErisDocumentsProvider.java`, `gradle.properties`, `gradle/libs.versions.toml`, `patcher-core/src/test/kotlin/dev/imaterial/cornelia/eris/core/ApkCoreTest.kt`, `settings.gradle.kts` |
| `patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/` | `apk/ApkSigningService.kt`, `dex/DexInjector.kt`, `manifest/PriconneManifestPatcher.kt`, `pack/GitHubReleaseClient.kt`, `pack/PackManifest.kt`, `pipeline/ErisPatchPipeline.kt` |
| `patcher/app/` | `build.gradle.kts`, `proguard-rules.pro`, `src/main/AndroidManifest.xml`, `src/main/aidl/dev/imaterial/cornelia/eris/installer/IInstallerService.aidl`, `verify_apk.py` |
| `patcher/app/src/main/res/` | `drawable/home.xml`, `drawable/packs.xml`, `drawable/settings.xml`, `drawable/star.xml`, `mipmap-anydpi-v26/ic_launcher.xml`, `mipmap-anydpi/ic_launcher.xml`, `values/strings.xml`, `values/themes.xml`, `xml/file_paths.xml` |
| `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/` | `MainActivity.kt`, `crypto/JksImport.kt`, `crypto/KeystoreManager.kt`, `data/AppPreferences.kt`, `installer/PackageInstallerStatusReceiver.kt`, `installer/SessionPackageInstaller.kt`, `installer/ShizukuCmdService.kt`, `installer/ShizukuInstaller.kt`, `installer/SignaturePreflightCheck.kt`, `installer/XapkExporter.kt`, `service/PatchingService.kt`, `storage/ProviderMirror.kt`, `storage/StorageAccessManager.kt`, `ui/ErisApp.kt`, `ui/ErisAppViewModel.kt`, `ui/screens/HomeScreen.kt`, `ui/screens/PacksScreen.kt`, `ui/screens/PatcherScreen.kt`, `ui/screens/SettingsScreen.kt`, `ui/theme/ErisTheme.kt`, `unpack/SenbeiNative.kt` |
