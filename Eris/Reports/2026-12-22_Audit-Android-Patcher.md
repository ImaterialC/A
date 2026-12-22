# Android Patcher Audit — HachiDroid

- **Source:** `ImaterialC/Eris` `main` at `2c7b2500c81605effb7c713ab72f8ffd67b3ba56` (verified local HEAD; source tree left unchanged).
- **Scope:** `Archive/HachiDroid-main/`; static source/config/docs audit and read-only local tool probes. No Gradle build or tests run.

## Findings

### Dependencies and external surfaces

Direct Android/Gradle dependencies are declared through the version catalog: Android Gradle Plugin 9.4.1; Kotlin/serialization plugin 2.4.21; Compose BOM 2026.09.00, Compose Material 3/UI, AndroidX Core 1.19.1, Activity 1.13.0, Lifecycle 2.11.0, Navigation3 1.2.0, adaptive UI 1.3.+, DataStore 1.2.1, DocumentFile 1.1.0; coroutines and serialization 1.11.0; Gson 2.14.0; libsu 6.0.0; Shizuku 13.1.5; apksig 9.4.1; REAndroid ARSCLib 1.3.1; BouncyCastle 1.86; Zip4j 2.11.6; AboutLibraries 15.3.0. JUnit 4.13.2, AndroidX test core/runner 1.7.0, Espresso 3.7.0 are test dependencies. See `gradle/libs.versions.toml:2-35,38-80` and `app/build.gradle.kts:325-360`. Repositories are Google, Maven Central, Gradle Plugin Portal and JitPack (`settings.gradle.kts:10-23`). The app also includes the separate Rust JNI crate dependencies `jni 0.21`, `memmap2 0.9`, `serde 1`, `serde_json 1`, and two Senbei crates (below; `app/src/main/rust/senbei-jni/Cargo.toml:1-17`). This is the declared direct dependency map, not a full transitive SBOM.

External repositories/services and URLs found in source, workflow and primary English docs:

- `HachiFridge/HachiDroid`: app release/update and configured repository identity (`README.md:9,96,102,117`; `app/build.gradle.kts:25`; `core/GitHubReleases.kt:25-27`; `core/UpdateChecker.kt:16-17`).
- `Tenshou170/UmaPatcher-Edge` (`README.md:21`), `LeadRDRK/UmaPatcher` (`NOTICE:13`), and `kairusds/UmaPatcher-Edge` (`NOTICE:17`; historical attribution), plus `Tenshou170/Senbei` (`README.md:47,136`; `NOTICE:25`; Cargo pins below).
- `REAndroid/ARSCLib` provenance (`patcher/SplitApkMerger.kt:18,21-22`), `topjohnwu/libsu` (`gradle/libs.versions.toml:69`; `config/libraries/libsu.json:8`), and GitLab `ReVanced/revanced-patches`-derived DocumentsProvider provenance (`app/src/main/extensions/dev/hachifridge/hachidroid/documentsprovider/InternalDataDocumentsProvider.java:25`). GitHub/Codeberg mod-release repo slugs are user-configurable rather than hard-coded (`client/ModSource.kt:111-124`).
- GitHub Releases API base `https://api.github.com/repos` (`core/GitHubReleases.kt:25`); Codeberg mirror API `https://codeberg.org/api/v1/repos` (`client/ModSource.kt:111-124`, with configured repo slug); JitPack (`settings.gradle.kts:22`); Shizuku download `https://shizuku.rikka.app/download` (`ui/patcher/PatchingStudioCard.kt:359`); install guide `https://hachimi.noccu.art/docs/hachimi/installing-android` (`README.md:108`); Discord invite `https://discord.gg/YjBgmuqqYr` (`README.md:14,126`); rustup bootstrap `https://sh.rustup.rs` (`.github/workflows/create_release.yml:66`). Gradle wrapper validation/release workflows additionally depend on GitHub Actions repositories (`.github/workflows/gradle-wrapper-validation.yml` and `create_release.yml`; actions include checkout, setup-java, setup-gradle, cache, attest and gh-release).
- Deep-link intent filters accept schemes `umapatcher-edge` and `hachidroid`, host `update-hachimi` (`app/src/main/AndroidManifest.xml:50-57`). MainActivity documents `hachidroid://update-hachimi` and the UPE fallback (`MainActivity.kt:141`).

### Tracen vs Astraea and Eris rebranding boundary

`Client.kt:35-59` defines Tracen for Umamusume profiles/packages, Hachimi runtime and plugins, and Astraea for only `jp.co.cygames.princessconnectredive`, DaringTact and its library set. `ClientPatcher.kt:81-83` dispatches shell-protected APK patching to `patcher/astraea/AstraeaApkPatcher.kt` or Tracen's `patcher/tracen/GlbApkPatcher.kt`. For a Priconne-only build:

- **Astraea-required core:** `client/Client.kt` Astraea profile; Astraea entries in `ClientProfile.kt`, `ClientLibraries.kt:593-602`, `ModSource.kt`, and plugin definitions; `patcher/ClientPatcher.kt`, `patcher/astraea/AstraeaApkPatcher.kt`, `ApplicationRedirect.kt`, `client/ShellLibraryUnpacker.kt`, `extensions/PriconneApplication.java`, and shared split/APK/XML/signing/install utilities. Retain Senbei only if on-device protected-library restoration is wanted.
- **Tracen/UPE-removable implementation:** `client/tracen/TracenLibrarySafeguard.kt`; `patcher/tracen/{GlbApkPatcher.kt,HachimiExtensionsPatcher.kt,TracenUninstallPatcher.kt}`; Tracen/Hachimi plugins, regional client profiles/library tables, and `core/UpeMigration.kt`. Also remove Tracen package visibility and UPE scheme compatibility only after confirming no external migration/launcher contract is needed (`AndroidManifest.xml:10-22,50-57`). Shared files contain client branches and need pruning rather than blanket deletion.
- **Shared UI/branding work:** Compose navigation/theme, common patching studio, libraries/settings and About flows are reusable, but `PatchingStudioCard.kt`, `HomeViewModel.kt`, `SettingsScreen.kt`, `AboutScreen.kt`, `GameHeroCard.kt`, `ClientTiles.kt`, and `res/values/strings.xml` include HachiDroid/Tracen/Hachimi labels, profile selection, release-source state, settings, art or links. In particular the home view model uses client-owned mod sources/plugins (`HomeViewModel.kt:47-48,107-110,550-587`); settings exposes internal-files/DocumentsProvider options and key export (`SettingsScreen.kt:41-48,122-130`); About links the configured upstream (`AboutScreen.kt:58`). Rename package/namespace/application ID `dev.hachifridge.hachidroid` and app label `HachiDroid` (`app/build.gradle.kts:13,17,25`; `AndroidManifest.xml:32,36`; `strings.xml:2`), theme `Theme.HachiDroid` (`AndroidManifest.xml:36,42`), app icon/mascot assets and any user-visible HachiDroid defaults. Signing CN is currently `HachiDroid` (`patcher/ClientPatcher.kt:675`; `patcher/ApkSigner.kt:49`).

**Translation packs:** Astraea offers DaringTact runtime `.so` release/local import and management, not translation-pack download/management. The shared `ModSource` stores/downloads a mod runtime library (`client/ModSource.kt:27-32,111-124`); Astraea's patch flow writes native libraries into the config split (README.md:69; `client/ClientLibraries.kt:593-602`). There is no pack catalogue, text/asset translation-pack model, or pack lifecycle in Astraea. The upstream README's “translation assets” phrasing describes the runtime's effect, not an Astraea pack manager (`README.md:21`).

### Storage / DocumentsProvider

`HachimiExtensionsPatcher.kt` and the generated `InternalDataDocumentsProvider` are Tracen/Hachimi-specific (`patcher/tracen/HachimiExtensionsPatcher.kt:7-18`; provider source under `app/src/main/extensions/...`). `ClientPatcher.kt:744-746` explicitly guards internal-files marker and provider insertion with `client == Client.TRACEN`; Astraea therefore does not get this provider. Astraea's `ApplicationRedirect.kt:34-40,56-83` adds legacy external read/write plus Android 13 media image/video/audio and manage-external-storage permission declarations to the patched game's base split; this is manifest insertion, not a runtime permission grant. No Astraea Android 13–17 `/data/data` export provider path is present. The Android 16 QPR2+/17 internal-files error workaround text and export-provider setting are explicitly Hachimi-Edge-oriented (`strings.xml:217-218`; SettingsScreen above). Android 13–17 runtime behavior beyond these declarations/docs is **UNVERIFIED**; no device/runtime tests were run.

### Senbei and licensing boundary

The app's `LICENSE` is GPL-3.0 (`NOTICE:1-5`). `senbei-jni` is marked AGPL-3.0-only and derivative (`Cargo.toml:8-11`, crate `README.md:30-36`); it pins both `senbei-engine` and `senbei-io` from `https://github.com/Tenshou170/Senbei` at rev `899badab75fd35a1d88602650bcf3c6ef4ba3460` (`Cargo.toml:16-17`; also locked in `Cargo.lock`). JNI exports are `Java_dev_hachifridge_hachidroid_core_senbei_SenbeiNative_nativeIsProtectedLibrary`, `...nativeUnpackLibrary`, and `...nativeRestoreMetadata` (`rust/senbei-jni/src/lib.rs:77,93,109`). NOTICE states the packaged bridge is AGPL-covered and constrains restoration inputs to user-extracted game libraries (`NOTICE:25-35`).

Keeping/bundling `libsenbei_jni.so` means distributing the GPL app plus the AGPL Senbei-derived bridge; include the corresponding source and applicable license/notice materials for that artifact. The build task is conditional on Cargo and NDK (`app/build.gradle.kts:246-260`), and README says no-toolchain builds omit it and use user-supplied libraries (`README.md:136`). Replacing/removing the bridge removes this Senbei-derived component and on-device unpack feature, while the app remains GPL-3.0; making it optional yields artifacts with different features and license/source contents, so track compliance per distributed artifact. This records repository declarations, not a legal opinion.

### Branding/signing identifiers

- App namespace/application ID: `dev.hachifridge.hachidroid` (`app/build.gradle.kts:13,17`); HachiDroid repository configured as `HachiFridge/HachiDroid` (`:25`).
- Game package IDs in manifest: Umamusume regional IDs and Priconne JP `jp.co.cygames.princessconnectredive` (`AndroidManifest.xml:10-22`). UPE migration visibility includes `dev.LeadRDRK.UmaPatcherEdge`, `com.leadrdrk.umapatcher.edge`, `com.leadrdrk.umapatcher` (`AndroidManifest.xml:20-22`).
- APK keystore defaults in `patcher/ApkSigner.kt:28-31,49` are password `H@ch1m13697`, alias `hachidroid`, certificate subject `CN=HachiDroid` (callers at `ClientPatcher.kt:675,1075`). Separate Gradle debug signing uses store password `android`, alias `androiddebugkey` (`app/build.gradle.kts:30-48`); release values are environment-provided there.

### Local toolchain probes (read-only)

- `java -version` returned Java `1.8.0_251` (Oracle 64-bit; executable under `C:\Program Files (x86)\Common Files\Oracle\Java\javapath\java.exe`), exit 0. Required/pinned JDK 21 is unavailable on PATH; `gradle/gradle-daemon-jvm.properties:12` pins 21.
- `ANDROID_HOME`, `ANDROID_SDK_ROOT`, `ANDROID_NDK_ROOT`, and `ANDROID_NDK_HOME` were empty. Conventional `C:\Users\Cornelia\AppData\Local\Android\Sdk` was absent. Therefore platform `android-37`, build-tools `37.0.0`, and an NDK are **UNVERIFIED/not found at the probed location**; no Gradle/SDK discovery build was run. App requests compile/target SDK 37 (`app/build.gradle.kts:14,19`).
- `rustc`, `cargo`, and `rustup` were not found on PATH. `rustup target list --installed` could not run; `aarch64-linux-android` availability is **UNVERIFIED**.

## Handoff

[HANDOFF: READY FOR TESTING & CHORES]
- Changes: Read-only audit of `Archive/HachiDroid-main`; this report is the only file written to A.
- Test Focus: No tests/builds run; Android 13–17 runtime storage behavior and toolchain components not found at the probed paths remain unverified.
- Remaining Chores: Rebranding and any Priconne-only extraction are implementation work; review per-artifact Senbei licensing if shipping the bridge.
- Report: `Eris/Reports/2026-12-22_Audit-Android-Patcher.md`

