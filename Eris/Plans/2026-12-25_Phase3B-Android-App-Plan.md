# Implementation Plan — Project Eris Phase 3B (Clean-Sheet Priconne-Only Android App & APK CI Gates)

- **Target Repository / Baseline:** `ImaterialC/Eris` (`main` @ `98eeddefe2bc4de9022504d8267b488aedfb2a1a` — Phase 3A + `smoke-327` 5/5 green)
- **Feature Branch:** `feat/phase3b-android-app` (branched cleanly from `origin/main` @ `98eeddef`; never touches `main`, `Archive/`, or `Apk/`)
- **Upstream Blueprint:** Rev 3 Hardened Phase 3 Plan (`ImaterialC/A@bc184126` `Eris/Plans/2026-12-25_Phase3-Patcher-Plan.md`, §1.2, §3.2–3.4, §5.2, §6)
- **Pack Format Contract:** `docs/specs/translation-pack-format.md` (Schema v1)
- **Application ID:** `dev.imaterial.cornelia.eris` (100% Priconne-only; zero Umamusume/Tracen/Hachimi/UPE/libsu code)

---

## Goal Description

Implement **Phase 3B** of Project Eris: the clean-sheet, Priconne-only on-device Android Self-Patcher & Translation Pack Manager app (`patcher/app/`) plus its Android APK CI gates in `.github/workflows/patcher-ci.yml`, directly consuming Phase 3A's merged `:game-bridge`, `:patcher-core`, and `patcher/senbei-bridge` (`libsenbei_jni.so`) as well as Phase 1's `liberis.so`.

This delivers:
1. **Material 3 Jetpack Compose UI** with four focused Priconne-only screens (**Home/Status**, **Patcher Studio**, **Translation Packs Manager**, and **Settings**).
2. **Strict AGPL-3.0 Isolation** via `-PerisIncludeSenbei=true|false`: when `true`, bundles `libsenbei_jni.so` (16 KB aligned, `arm64-v8a`) for 1-tap on-device unpacking; when `false`, strips `libsenbei_jni.so` completely and operates in AGPL-free pre-unpacked `.so` override mode.
3. **Resilient On-Device Installation & Export**: zero-reflection Shizuku `cmd package` `UserService` streaming `ParcelFileDescriptor`s directly into `install-write`, official `PackageInstaller` multi-split session installer with explicit `PendingIntent` and `SignaturePreflightCheck`, plus streaming SAF/FileProvider `XapkExporter`.
4. **Android 14–17 Lifecycle & Storage Resilience**: `PatchingService` (`dataSync` FGS implementing `onTimeout()`), primary `MANAGE_EXTERNAL_STORAGE` access to `Android/media/jp.co.cygames.princessconnectredive/Eris/translations/`, and an opt-in **Internal Storage Mode** escape hatch backed by a strictly jailed `ErisDocumentsProvider` (`<filesDir>/Eris` only).
5. **CI Verification Gates**: `android-app-apk` (`assembleDebug`, `assembleRelease`, `zipalign -c -P 16 -v 4`, `libsenbei_jni.so` STORED + 16 KB + `verify_senbei_elf.py`, bundled `liberis.so` 16 KB check, `eris-bridge.dex` presence, Priconne-only hygiene grep) and `android-app-agpl-free` (`-PerisIncludeSenbei=false` compile + `libsenbei_jni.so` absence gate).

---

## User Review Required

> [!IMPORTANT]
> **Notice on Prompt Tail Remnant:** The final paragraph of your request referenced `MasterDB-Hash-Rotation-Plan.md` and `runtime/` de-obfuscation/matching, which appears to be a copy-paste remnant from a separate MasterDB task. To avoid overwriting or misnaming plans in `ImaterialC/A`, this Phase 3B plan is published to `Eris/Plans/2026-12-25_Phase3B-Android-App-Plan.md`. Please confirm if you want anything else regarding MasterDB handled in a separate conversation.

> [!NOTE]
> **Key Technical Findings & Design Choices Verified Before Coding:**
> 1. **AGP 9.4.1 + `compileSdk = 36` + Compose BOM Pin (`2026.09.00`):** Verified directly against Google Maven (`dl.google.com`) that `compose-bom:2026.11.01+` / `2026.12.00` pulls Compose `1.13.x`, which fails `checkDebugAarMetadata` unless `compileSdk = 37.1` (Android 17 preview). Pinning **`agp = "9.4.1"`** (matching Phase 3A's `apksig = "9.4.1"` and Gradle `9.6.0`), **`composeBom = "2026.09.00"`** (Compose `1.12.x`), **`coreKtx = "1.18.0"`**, **`activityCompose = "1.12.4"`**, and **`lifecycleRuntimeCompose = "2.10.0"`** keeps the entire repo cleanly on stable **`compileSdk = 36` / `targetSdk = 36` / `build-tools;36.0.0`** without Android 17 preview churn.
> 2. **Android BouncyCastle `"BC"` Provider Collision Fix (`ApkSigningService.kt`):** On Android, `Security.getProvider("BC")` returns the OS's stripped built-in BC provider rather than `org.bouncycastle.jce.provider.BouncyCastleProvider`. Passing a dedicated `BouncyCastleProvider()` instance directly to `JcaX509CertificateConverter().setProvider(bcProvider)` and `JcaContentSignerBuilder(...).setProvider(bcProvider)` avoids Android TLS/provider interference and fixes on-device `.p12` generation across API 24–36.
> 3. **Staging-then-Mirror for Opt-in Internal Storage Mode:** Rather than duplicating `PackInstaller` for SAF `DocumentFile`, Internal Storage Mode runs pure-JVM `PackInstaller` on a fast local staging dir (`cacheDir/pack_staging/translations/`) and then mirrors only added/changed/deleted files into the user-granted `ErisDocumentsProvider` tree URI, writing `eris-pack.json` and `installed-state.json` last.
> 4. **Zero-Config-Time Native File Throws:** `patcher/settings.gradle.kts` will include `:app`, which Gradle configures during Phase 3A's `jvm-core-and-cli` CI job too. Therefore, `stageSenbeiJni` and `stageErisRuntimeAsset` check native file existence inside task execution (`doFirst`), never at configuration time—preserving 100% compatibility with existing Phase 3A CI jobs.
> 5. **4-Tab Material 3 Navigation Without `navigation-compose` Bloat:** A sealed/enum 4-tab state (`Home`, `Patcher`, `Packs`, `Settings`) with `Scaffold` + `NavigationBar` + `rememberSaveable` avoids string-route indirection and trims transitive dependencies.

---

## Open Questions

1. **Default Pre-Seeded Translation Pack Repository:** Should the Translation Packs Manager pre-seed `ImaterialC/PriconneRe-TL` as the default official English repository slug (user-editable, plus ability to add any other language repo), or a different repo slug (e.g. a dedicated packs repo)? *(Defaulting to `ImaterialC/PriconneRe-TL` unless you prefer another slug.)*
2. **Release APK Signing in CI:** `assembleRelease` in CI will run full R8 minification (`isMinifyEnabled = true`, `isShrinkResources = true`) and produce `app-release-unsigned.apk` gated by `zipalign -c -P 16 -v 4` + ELF/DEX checks (no release signing secrets needed in CI yet). Let me know if you prefer unsigned release CI for now (recommended for Phase 3B) or debug-signed release.

---

## Architecture Overview

```mermaid
flowchart TB
    subgraph UI["patcher/app — Material 3 Compose UI"]
        HOME["HomeScreen<br/>(Game Status, Runtime, Pack, Log Tail)"]
        PATCH["PatcherScreen<br/>(1-Tap Senbei / .so Override, Preflight, Live Log)"]
        PACKS["PacksScreen<br/>(Multi-Repo Zero-Quota GitHub + Local ZIP Import)"]
        SETTINGS["SettingsScreen<br/>(Storage Mode, Shizuku, Keystore, AGPL Notice)"]
    end

    subgraph ANDROID["patcher/app — Android Platform Layer"]
        SVC["PatchingService<br/>(dataSync FGS + onTimeout())"]
        SENBEI["SenbeiNative / SenbeiJniUnpacker<br/>(-PerisIncludeSenbei=true|false)"]
        INST["Installers:<br/>ShizukuCmdService (cmd package)<br/>SessionPackageInstaller + Preflight<br/>XapkExporter"]
        STOR["StorageAccessManager<br/>(Android/media + SAF ErisDocumentsProvider)"]
        KS["KeystoreManager<br/>(Per-Install PKCS12 + KeyStore AES/GCM)"]
    end

    subgraph CORE["Phase 3A Shared Modules (Reused As-Is + Small Phase 3B Hooks)"]
        PC["patcher-core<br/>(ErisPatchPipeline, PackInstaller, GitHubReleaseClient, ApkSigningService)"]
        GB["game-bridge<br/>(ErisApplication, ErisBootstrap, + ErisDocumentsProvider)"]
        SB["senbei-bridge<br/>(libsenbei_jni.so, 16 KB, AGPL-3.0-only)"]
        RT["runtime/<br/>(assets/runtime/arm64-v8a/liberis.so, 16 KB)"]
    end

    PATCH --> SVC
    SVC --> PC
    SVC --> SENBEI
    SVC --> KS
    PATCH --> INST
    PACKS --> STOR
    STOR --> PC
    SETTINGS --> KS
    SETTINGS --> STOR
    SETTINGS --> INST
    SENBEI -.->|"Optional JNI"| SB
    PC --> GB
    SVC -.->|"Streams asset"| RT
```

---

## Proposed Changes

### 1. Workspace Git Preparation (Execution Step 0)
- Fetch `origin/main` in `d:\Eris` and create clean branch `feat/phase3b-android-app` starting at `98eeddefe2bc4de9022504d8267b488aedfb2a1a`.
- Never modify `main`, `Archive/`, or `Apk/`.

---

### 2. Supporting Phase 3B Hooks in `:game-bridge` & `:patcher-core`

#### [NEW] [ErisDocumentsProvider.java](patcher/game-bridge/src/bridge/java/dev/imaterial/cornelia/eris/bridge/ErisDocumentsProvider.java)
- Compiled directly into `eris-bridge.dex` alongside `ErisApplication` and `ErisBootstrap` (API 24+ Java 17, zero external dependencies).
- Extends `android.provider.DocumentsProvider`, **strictly jailed to `<context.getFilesDir()>/Eris`** (`canonicalFile` prefix check on every method; never exposes `/data/data/<pkg>/shared_prefs`, `databases`, or game credentials).
- Implements `queryRoots`, `queryDocument`, `queryChildDocuments`, `openDocument` (read/write/truncate), `createDocument` (files + `MIME_TYPE_DIR` directories), `deleteDocument`, `renameDocument` (supporting atomic `.eris.tmp` replacement), and `isChildDocument`.

#### [MODIFY] [PriconneManifestPatcher.kt](patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/manifest/PriconneManifestPatcher.kt)
- Add optional `enableInternalStorageMode: Boolean = false` parameter to `patchBaseManifest(...)` (100% backward-compatible with Path 1 CLI & existing tests).
- When `true`, idempotently inserts into `<application>`:
  - `<provider android:name="dev.imaterial.cornelia.eris.bridge.ErisDocumentsProvider" android:authorities="<pkg>.eris.documents" android:exported="true" android:grantUriPermissions="true" android:permission="android.permission.MANAGE_DOCUMENTS">`
  - Child `<intent-filter><action android:name="android.content.action.DOCUMENTS_PROVIDER"/></intent-filter>`

#### [MODIFY] [ErisPatchPipeline.kt](patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/pipeline/ErisPatchPipeline.kt)
- Add `val enableInternalStorageMode: Boolean = false` to `PatchOptions`.
- When `true` on Base/Merged split: write `assets/eris_internal_storage` (consumed by `ErisApplication.hasAsset()`) and pass `enableInternalStorageMode = true` to `PriconneManifestPatcher.patchBaseManifest(...)`.

#### [MODIFY] [ApkSigningService.kt](patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/apk/ApkSigningService.kt)
- Use a dedicated `BouncyCastleProvider` instance (`private val bcProvider by lazy { BouncyCastleProvider() }`) passed directly to `JcaX509CertificateConverter().setProvider(bcProvider)` and `JcaContentSignerBuilder("SHA256withRSA").setProvider(bcProvider)` so Android's stripped built-in `"BC"` provider never intercepts on-device `.p12` generation.

#### [MODIFY] [ApkCoreTest.kt](patcher/patcher-core/src/test/kotlin/dev/imaterial/cornelia/eris/core/ApkCoreTest.kt)
- Add unit test verifying `enableInternalStorageMode = true` injects `ErisDocumentsProvider` (`<pkg>.eris.documents`), stays idempotent on re-patch, and writes `assets/eris_internal_storage`.

---

### 3. Gradle 9.6 / AGP 9.4.1 Multi-Module Build Wiring (`patcher/`)

#### [MODIFY] [settings.gradle.kts](patcher/settings.gradle.kts)
- Add `":app"` to `include(...)`.

#### [MODIFY] [libs.versions.toml](patcher/gradle/libs.versions.toml)
- Add verified `compileSdk = 36` compatible pins:
  ```toml
  [versions]
  agp = "9.4.1"
  kotlin = "2.4.21"
  kotlinxSerialization = "1.11.0"
  kotlinxCoroutines = "1.11.0"
  shadow = "9.3.1"
  apksig = "9.4.1"
  arsclib = "1.3.1"
  bouncycastle = "1.86"
  okhttp = "4.12.0"
  junit5 = "5.11.4"
  composeBom = "2026.09.00"
  coreKtx = "1.18.0"
  activityCompose = "1.12.4"
  lifecycleRuntimeCompose = "2.10.0"
  documentfile = "1.1.0"
  shizuku = "13.1.5"
  ```
- Add `[plugins]` entries `android-application` (`com.android.application`) and `kotlin-compose` (`org.jetbrains.kotlin.plugin.compose`, `version.ref = "kotlin"`). **Explicitly omit `org.jetbrains.kotlin.android`** (AGP 9 built-in Kotlin).

#### [MODIFY] [build.gradle.kts](patcher/build.gradle.kts) & [gradle.properties](patcher/gradle.properties)
- Root `build.gradle.kts`: declare `android-application` and `kotlin-compose` with `apply false`.
- `gradle.properties`: add `android.useAndroidX=true` and `android.nonTransitiveRClass=true` (keeping `erisIncludeSenbei=true`).

#### [NEW] [patcher/app/build.gradle.kts](patcher/app/build.gradle.kts) & [patcher/app/proguard-rules.pro](patcher/app/proguard-rules.pro)
- Applies `android-application`, `kotlin-compose`, `kotlin-serialization` (no `kotlin-android`).
- `namespace = "dev.imaterial.cornelia.eris"`, `applicationId = "dev.imaterial.cornelia.eris"`, `compileSdk = 36`, `targetSdk = 36`, `minSdk = 24`.
- `buildFeatures { compose = true; buildConfig = true; aidl = true }`.
- `defaultConfig.ndk.abiFilters += listOf("arm64-v8a")` (matches Priconne JP & `libsenbei_jni.so`).
- **AGPL-3.0 Isolation Switch (`-PerisIncludeSenbei=true|false`):**
  - `buildConfigField("boolean", "INCLUDE_SENBEI", includeSenbei.toString())`
  - `buildConfigField("String", "ERIS_RUNTIME_VERSION", "\"0.1.0\"")`
  - Conditional `stageSenbeiJni` task reading `-PerisSenbeiJniPath` (default `../senbei-bridge/target/aarch64-linux-android/release/libsenbei_jni.so`) into `build/generated/senbeiJniLibs/arm64-v8a/libsenbei_jni.so` — **wired into `jniLibs` ONLY when `includeSenbei == true`**. Missing-file check runs inside `doFirst`, never at configuration time.
  - `stageErisRuntimeAsset` task reading `-PerisRuntimeLibPath` (default `../runtime/build-arm64/liberis.so`) into `build/generated/erisRuntimeAssets/runtime/arm64-v8a/liberis.so` (wired into `assets`, copies when present and logs clear hint if omitted in dev, strictly required when `-PerisRuntimeLibPath` is explicitly passed in CI).
- **16 KB APK Packaging & BouncyCastle Merge Hygiene:**
  - `packaging.jniLibs.useLegacyPackaging = false` (stores `libsenbei_jni.so` uncompressed & 16 KB aligned in APK).
  - `packaging.resources.excludes` strips `META-INF/BC*.{DSA,SF}`, `META-INF/VERSIONS.MF`, `META-INF/DEPENDENCIES`, `META-INF/INDEX.LIST`, `META-INF/LICENSE*`, `META-INF/NOTICE*`.
- **Release R8 Rules (`proguard-rules.pro`):**
  - Keep `dev.imaterial.cornelia.eris.unpack.SenbeiNative` + native methods, `dev.imaterial.cornelia.eris.installer.ShizukuCmdService`, AIDL `IInstallerService`, `PackageInstallerStatusReceiver`, `PatchingService`, `kotlinx.serialization` serializers, `com.reandroid.**`, `com.android.apksig.**`, `org.bouncycastle.**`.
  - `-dontwarn` for JVM-only optional refs (`javax.naming.**`, `java.lang.management.**`, `org.bouncycastle.**`).

---

### 4. Android App Platform & Domain Layer (`patcher/app/src/main/`)

#### [NEW] [AndroidManifest.xml](patcher/app/src/main/AndroidManifest.xml) & Resources (`res/xml/file_paths.xml`, `res/values/strings.xml`, `res/values/themes.xml`, adaptive launcher icon)
- `android:largeHeap="true"` on `<application>` (per Rev 3 §1.2 #19).
- `<queries>` for `jp.co.cygames.princessconnectredive` and `moe.shizuku.privileged.api`.
- Permissions: `INTERNET`, `MANAGE_EXTERNAL_STORAGE`, `WRITE_EXTERNAL_STORAGE`/`READ_EXTERNAL_STORAGE` (`maxSdkVersion="29"`), `REQUEST_INSTALL_PACKAGES`, `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_DATA_SYNC`, `POST_NOTIFICATIONS`.
- Components: `MainActivity`, `PatchingService` (`foregroundServiceType="dataSync"`, `exported="false"`), `PackageInstallerStatusReceiver` (`exported="false"`), `androidx.core.content.FileProvider` (`${applicationId}.fileprovider`). (Shizuku's `ShizukuProvider` is merged automatically by `dev.rikka.shizuku:provider`.)

#### [NEW] [IInstallerService.aidl](patcher/app/src/main/aidl/dev/imaterial/cornelia/eris/installer/IInstallerService.aidl)
- Minimal 2-method AIDL interface:
  - `void destroy() = 16777114;`
  - `String installFromFds(in ParcelFileDescriptor[] fds, in String[] splitNames, in long[] splitSizes) = 1;`

#### [NEW] [SenbeiNative.kt](patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/unpack/SenbeiNative.kt)
- Exact JNI binding matching `patcher/senbei-bridge/src/lib.rs`:
  - `Java_dev_imaterial_cornelia_eris_unpack_SenbeiNative_nativeIsProtectedLibrary`
  - `Java_dev_imaterial_cornelia_eris_unpack_SenbeiNative_nativeUnpackLibrary`
- Exposes `SenbeiJniUnpacker : LibraryUnpacker` honoring `BuildConfig.INCLUDE_SENBEI`: lazily loads `senbei_jni` only when `INCLUDE_SENBEI == true`, parses JSON `UnpackReport`, and falls back cleanly to `isAvailable = false` when disabled.

#### [NEW] [KeystoreManager.kt](patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/crypto/KeystoreManager.kt)
- Generates a persistent per-install `PKCS12` keystore (`filesDir/keystore/eris-signing.p12`) with a `SecureRandom` 32-byte password wrapped by an Android KeyStore `AES/GCM/NoPadding` key (`eris_ks_wrap_key`) in `SharedPreferences` (graceful fallback on ROMs lacking KeyStore).
- Supports viewing active signer SHA-256, importing a custom `.p12`/`.jks` (for Path 1 CLI parity), exporting backup `.p12` via SAF, and regenerating a fresh key.

#### [NEW] Installer Suite (`patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/installer/`)
- `SignaturePreflightCheck.kt`: Inspects installed `jp.co.cygames.princessconnectredive` via `GET_SIGNING_CERTIFICATES` (API 28+; `GET_SIGNATURES` fallback on API 24–27) vs active Eris keystore SHA-256 (`NotInstalled`, `CompatibleErisSignature`, `IncompatibleSignature`).
- `ShizukuCmdService.kt`: Zero-reflection `UserService` (~70 LOC) executing `cmd package install-create -r -i com.android.shell` → `cmd package install-write -S <size> <sessionId> <safeName> -` (streaming each `ParcelFileDescriptor` with 64 KB buffer + concurrent stdout/stderr drain) → `cmd package install-commit <sessionId>` (with `install-abandon` on failure).
- `ShizukuInstaller.kt`: Shizuku binder/permission state helper, `UserServiceArgs` binding, `ParcelFileDescriptor.open(file, MODE_READ_ONLY)` lifecycle cleanup, and clean timeout/error reporting.
- `SessionPackageInstaller.kt` & `PackageInstallerStatusReceiver.kt`: Official Android `PackageInstaller` multi-split session streaming (`256 KB` buffer + `fsync`), explicit `Intent(context, PackageInstallerStatusReceiver::class.java)`, unique `requestCode = sessionId`, session-keyed `CompletableDeferred` registry, `STATUS_PENDING_USER_ACTION` confirmation launch, and clear status code diagnostics.
- `XapkExporter.kt`: Streaming export of patched `.xapk` / split APK to SAF `ACTION_CREATE_DOCUMENT` `Uri` or share intent via `FileProvider`.

#### [NEW] [PatchingService.kt](patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/service/PatchingService.kt)
- `dataSync` foreground service executing `ErisPatchPipeline.run(...)` on `Dispatchers.IO`.
- Extracts bundled `assets/runtime/arm64-v8a/liberis.so` (or uses user-selected custom `liberis.so`), streams SAF-picked input APK(s)/XAPK and optional pre-unpacked `.so` overrides into `cacheDir/patch_work/` (zero `readBytes()` OOM), publishes real-time `StateFlow<PatchJobState>` + progress notification.
- Implements **`override fun onTimeout(startId: Int, fgsType: Int)`** (Android 15+ requirement): cancels coroutine job, cleans `cacheDir/patch_work/`, marks state `TimedOut`, and calls `stopSelf(startId)`.

#### [NEW] [StorageAccessManager.kt](patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/storage/StorageAccessManager.kt) & [AppPreferences.kt](patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/data/AppPreferences.kt)
- **Primary Mode (`ANDROID_MEDIA`):** Checks `Environment.isExternalStorageManager()` (API 30+) / legacy write permission (API 24–29); resolves `/storage/emulated/0/Android/media/jp.co.cygames.princessconnectredive/Eris/translations/` directly for `PackInstaller`.
- **Opt-in Fallback (`INTERNAL_PROVIDER`):** Launches `ACTION_OPEN_DOCUMENT_TREE` pre-pointed to `content://jp.co.cygames.princessconnectredive.eris.documents/root/eris_root`, persists tree URI permission, stages pack installs in fast local `cacheDir/pack_staging/translations/`, and mirrors deltas (new/changed/deleted files, committing `eris-pack.json` + `installed-state.json` last) into the `ErisDocumentsProvider` tree.
- **Local ZIP / Pack Import:** Streams user-picked local pack archive(s) (either a single bundle ZIP containing `eris-pack.json` + tier ZIPs, or multi-selected `eris-pack.json` + `*-core.zip` + optional `*-textures.zip`) into a temp dir and invokes `PackInstaller.installFromLocalDir(...)`.
- **Diagnostics:** Reads the last ~8 KB tail of `Eris/eris.log` for Home/Status inspection.
- `AppPreferences.kt`: Persists multi-repo list (`pack_repos.json` via `kotlinx.serialization`), storage mode, persisted SAF tree URI, installer preference, and textures toggle.

---

### 5. Material 3 Compose UI (`patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/`)

- `theme/ErisTheme.kt`: Clean Material 3 dynamic color (API 31+) with Priconne-inspired warm astral fallback palette (light & dark).
- `MainActivity.kt` & `ErisApp.kt`: Edge-to-edge `ComponentActivity`, 4-tab `NavigationBar` (`Home`, `Patcher`, `Packs`, `Settings`), reactive `ErisAppViewModel` / state holder coordinating `PatchingService`, `StorageAccessManager`, `ShizukuInstaller`, `KeystoreManager`, and `PackInstaller`.
- `screens/HomeScreen.kt`: Priconne JP install/signature status card, Launch Game button, bundled `liberis.so` & Senbei mode badge, active Translation Pack card with Check Update action, Storage & Shizuku status chips, and collapsible `eris.log` tail viewer.
- `screens/PatcherScreen.kt`: Multi-file SAF input picker (APK splits or `.xapk`) with live `InputSplitDetector` inspection summary, 1-tap Senbei JNI vs pre-unpacked `libil2cpp.so`/`libnative.so` & custom `liberis.so` override pickers, `SignaturePreflightCheck` warning banner (with Cygames ID reminder & 1-tap Play Store uninstall intent), Internal Storage Mode opt-in toggle, installer/export selector, and live progress + scrollable log console.
- `screens/PacksScreen.kt`: Multi-repo selector & Add/Remove Custom Repo dialog (`owner/repo`, GitHub URL, or direct `eris-pack.json` URL + optional Bearer token), zero-quota remote manifest preview (name, language, version, author, `credits` modal, `min_runtime_version` check, Core/Textures sizes), Textures tier opt-in switch (with orphan-cleanup note), Install/Update action, and Local ZIP / Pack Import button.
- `screens/SettingsScreen.kt`: Storage Mode toggle (`Android/media/` vs opt-in `Internal Storage Mode` + permission/SAF buttons), Shizuku status & permission request, Keystore card (SHA-256 copy, Import `.p12`/`.jks`, Export `.p12`, Regenerate), and About / AGPL-3.0-only licensing notice.

---

### 6. CI Workflow Expansion (`.github/workflows/patcher-ci.yml`)

#### [MODIFY] [patcher-ci.yml](.github/workflows/patcher-ci.yml)
Keep all 5 existing Phase 3A jobs untouched (`jvm-core-and-cli`, `three-way-pack-contract`, `senbei-bridge-rust`, `build-runtime-arm64`, `smoke-327`) and add 2 new Android APK jobs:

1. **`android-app-apk`** (`needs: [senbei-bridge-rust, build-runtime-arm64]`):
   - Provisions JDK 21, Android SDK `platforms;android-36` + `build-tools;36.0.0`, Gradle `9.6.0`.
   - Downloads `senbei-bridge` (`libsenbei_jni.so`) and `liberis-arm64-v8a` (`liberis-arm64-v8a.so`).
   - Runs `gradle -p patcher :app:assembleDebug :app:assembleRelease -PerisIncludeSenbei=true -PerisSenbeiJniPath=... -PerisRuntimeLibPath=... --stacktrace`.
   - **Gates (on BOTH `app-debug.apk` and `app-release-unsigned.apk`):**
     - `zipalign -c -P 16 -v 4 <apk>`
     - Verify `lib/arm64-v8a/libsenbei_jni.so` is present, **STORED** (uncompressed), and passes `patcher/senbei-bridge/scripts/verify_senbei_elf.py --readelf readelf`
     - Verify `assets/runtime/arm64-v8a/liberis.so` is present and passes `runtime/scripts/verify_elf_16kb.py --abi arm64-v8a --readelf readelf`
     - Verify `dev/imaterial/cornelia/eris/bridge/eris-bridge.dex` is present inside the APK
     - Priconne-only hygiene grep check (`patcher/app/src/` contains zero `umamusume|tracen|hachimi|libsu|hachidroid` tokens)
   - Uploads `eris-android-app-debug` and `eris-android-app-release-unsigned` artifacts.
2. **`android-app-agpl-free`** (`needs: [build-runtime-arm64]`):
   - Provisions JDK 21, Android SDK `platforms;android-36` + `build-tools;36.0.0`, Gradle `9.6.0`.
   - Downloads `liberis-arm64-v8a` only (no Senbei artifact).
   - Runs `gradle -p patcher :app:assembleDebug -PerisIncludeSenbei=false -PerisRuntimeLibPath=... --stacktrace`.
   - **Gates:**
     - `zipalign -c -P 16 -v 4` passes
     - Strict AGPL-3.0 isolation assertion: `libsenbei_jni.so` is **ABSENT** from the built APK
     - `assets/runtime/arm64-v8a/liberis.so` and `dev/imaterial/cornelia/eris/bridge/eris-bridge.dex` are present
   - Uploads `eris-android-app-agpl-free-debug` artifact.

---

## Verification Plan

### Static & Local Sanity Checks (Before Pushing `feat/phase3b-android-app`)
Per your instruction ("Stop after coding and static/config sanity checks — let GitHub Actions run full Gradle/Android/NDK CI via PR"):
1. Verify clean git diff scope (`git status`, `git diff --stat main`): strictly confined to `patcher/` and `.github/workflows/patcher-ci.yml`; zero edits to `main`, `Archive/`, or `Apk/`.
2. Run static hygiene grep across `patcher/app/` confirming zero Umamusume/Tracen/Hachimi/UPE/libsu references and zero hardcoded secrets.
3. Validate YAML syntax of `.github/workflows/patcher-ci.yml` (`python3 -c "import yaml; yaml.safe_load(...)"`) and TOML syntax of `patcher/gradle/libs.versions.toml` (`python3 -c "import tomllib; ..."`).
4. Cross-check exact JNI symbol names (`SenbeiNative.kt` vs `senbei-bridge/src/lib.rs`), AIDL package/signatures (`IInstallerService.aidl` vs `ShizukuCmdService.kt`), and manifest component declarations (`AndroidManifest.xml` vs Kotlin class names & `proguard-rules.pro`).
5. Push `feat/phase3b-android-app` and publish the concise handoff report to `ImaterialC/A` (`Eris/Reports/2026-12-25_Phase3B-Android-App-Implementation.md`).

### Full Automated Verification (GitHub Actions PR CI)
Triggered automatically on PR creation from `feat/phase3b-android-app` → `main`:
- `jvm-core-and-cli` (`:game-bridge:build`, `:patcher-core:test` including new `enableInternalStorageMode` test, `:patcher-cli:shadowJar`)
- `three-way-pack-contract` (Compiler → PackInstaller → C++ Runtime)
- `senbei-bridge-rust` (host CLI + 16 KB `libsenbei_jni.so`)
- `build-runtime-arm64` (16 KB `liberis.so`)
- `android-app-apk` (`assembleDebug` + `assembleRelease`, `zipalign -c -P 16 -v 4`, `libsenbei_jni.so` & `liberis.so` ELF gates, `eris-bridge.dex` check, Priconne-only hygiene check)
- `android-app-agpl-free` (`-PerisIncludeSenbei=false`, `zipalign -c -P 16 -v 4`, `libsenbei_jni.so` absence gate)

### Deferred Until Phase 4 Real-Device Hardware Testing (Explicitly `UNVERIFIED`)
- On-device `libsenbei_jni.so` unpack timing & memory footprint on real 309.8 MB `libil2cpp.so`.
- Zero-reflection Shizuku `cmd package install-*` streaming and Android `PackageInstaller` multi-split UX across OEM ROMs.
- Cross-app `MANAGE_EXTERNAL_STORAGE` writes into `Android/media/jp.co.cygames.princessconnectredive/Eris/translations/` and opt-in `ErisDocumentsProvider` SAF tree reads/writes on Android 14–17 hardware.
