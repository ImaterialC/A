# Implementation Plan — Project Eris Phase 3 (Shared Patching Core, Path 1 Private CLI Builder, Path 2 Android App & Patcher CI)

- **Revision:** **Rev 2** (2026-12-25 — Senior AI critical audit, empirical verification against stock `Apk/` `327` / `runtime/` / `Archive/HachiDroid-main/`, pushbacks, resolved decisions, and Phase 3A / 3B execution blueprint; supersedes Rev 1 `3c9684d`)
- **Target Repository / Baseline:** `ImaterialC/Eris` (`main` @ `9602ab9173f6daa53f75d0dd164f58bad5df07af` — Phase 1 `runtime/` + Phase 2 `compiler/` & Pack Spec merged and green)
- **Governance & Contracts:**
  - `docs/architecture/adr-001-core-decisions.md` (`dev.imaterial.cornelia.eris`, Path 1 & Path 2 Priority 1, Path 3 Zygisk deferred, clean-sheet Priconne-only)
  - `docs/architecture/runtime-design.md` & `runtime/src/android/entry.cpp` (`ErisBootstrap` zero-race JNI contract, `liberis.so` 16 KB ELF, `Il2CppApi` 6 required / 22 optional symbols)
  - `docs/research/apk-327-inventory.md` (`12.9.7` / `327` split inventory, XAPK with no `manifest.json`, `lib__1b40__.so` stub)
  - `docs/specs/translation-pack-format.md` & `docs/specs/eris-pack.schema.json` (Schema v1 multi-repo pack discovery, tiered SHA-256 verification, `pack-checksums.<tier>.json` stale-file pruning)
- **Frozen Reference (READ-ONLY):** `Archive/HachiDroid-main/` (audited in `ImaterialC/A@4641e4ec` `Eris/Reports/2026-12-22_Audit-Android-Patcher.md`), `Apk/` (`12.9.7` / `327` reference splits & XAPK)

---

## 1. Executive Verdict & Key Pushbacks Against Rev 1

Rev 1's overarching direction—shared pure-JVM `patcher-core`, dual unpacker support (built-in Senbei + pre-unpacked `.so` override + `-PerisIncludeSenbei=false`), compiled-from-source `game-bridge` DEX, and zero Umamusume/Tracen/UPE baggage—is sound. However, **direct binary inspection of stock `Apk/` `327`, `runtime/src/il2cpp/il2cpp_api.cpp`, and `Archive/HachiDroid-main/` uncovered several critical traps and cleaner alternatives** that must be locked before writing code:

| # | Area | Rev 1 Assumption / Gap | Empirical Finding & Locked Rev 2 Decision |
| :--- | :--- | :--- | :--- |
| **1** | **`ErisApplication` Inheritance** *(Critical Bug Caught)* | Rev 1 §2.1 claimed `ErisApplication` should extend stock `android:name`. | **WRONG — would cause an instant startup crash (`UnsatisfiedLinkError: lib__1b40__.so`).** Stock `327` declares `android:name="util001.notification.ErrApplication"` (`classes3.dex`), which extends `EntryApplication` (`classes4.dex`), whose `attachBaseContext()` calls `util001.framework.load.entry()` → `<clinit>` → `System.loadLibrary("__1b40__")`. **`ErisApplication` MUST extend `android.app.Application` directly** and reflectively assign `EntryApplication.mContext = this` (safe because `EntryApplication.<clinit>` is empty). |
| **2** | **`global-metadata.dat` & `senbei-io`** *(Unnecessary Scope)* | Rev 1 §2.2 / §3 included `restore-metadata` (`senbei-io`) in `senbei-bridge`. | **Absent in stock `327`.** Stock Base APK (704 entries) and Config APK (15 entries) have **no `global-metadata.dat`**. `restore_metadata` is Umamusume Global-only (`GlbApkPatcher`), not Priconne JP (`AstraeaLibraries`). **Drop `senbei-io` and `restore-metadata`** from `senbei-bridge`; depend solely on `senbei-engine` (`is-protected` + `unpack`). |
| **3** | **`extractNativeLibs="true"` vs `STORED` 16 KB** *(Runtime Catch)* | Rev 1 §4 Q3 asked whether to keep `DEFLATED` or switch to `STORED`. | **`runtime/src/il2cpp/il2cpp_api.cpp:74` skips its ELF `.dynsym`/`.symtab` fallback whenever `dlpi_name` contains `"!/"` (`extractNativeLibs="false"`).** Stock `327` already sets `extractNativeLibs="true"` on both splits, and all 10 stock `.so`s already have `PT_LOAD p_align >= 0x4000`. **Keep `extractNativeLibs="true"` untouched**, write modified `.so`s (`libil2cpp.so`, `libnative.so`, `liberis.so`) as **`STORED` + 16 KB (`0x4000`) ZIP-aligned** (fast ~2–5 s mobile repacking, unconditionally `zipalign -c -P 16` valid), and **DEFLATE the outer `.xapk` container** in Path 1 CLI export (~140–160 MB download without compromising inner APK 16 KB alignment). |
| **4** | **`libsenbei_jni.so` 16 KB Crash Bug** *(Inherited HachiDroid Bug)* | Rev 1 did not specify linker flags for Rust + NDK r27c. | HachiDroid's Gradle script links `libsenbei_jni.so` without `-Wl,-z,max-page-size=16384`. On **NDK r27c** (matching `runtime-ci.yml`), default ELF page alignment is 4 KB, which crashes `dev.imaterial.cornelia.eris` on 16 KB Android 15/16 kernels! **Mandate `-C link-arg=-Wl,-z,max-page-size=16384`** in `senbei-bridge` and gate `libsenbei_jni.so` with an ELF 16 KB verifier in CI. |
| **5** | **ELF Alignment Validator Bug** *(Inherited HachiDroid Bug)* | HachiDroid's `NativeLibAlignment.kt` checks `maxLoadAlignment >= 16 KB`. | Checking `max` instead of `min` misses mixed `4 KB` + `16 KB` `PT_LOAD` segments. `patcher-core`'s `Elf16KbValidator` MUST verify **every** `PT_LOAD` segment has `p_align >= 0x4000` (matching `runtime/scripts/verify_elf_16kb.py`). |
| **6** | **Patched Game Manifest Permissions** *(UX Cleanup)* | HachiDroid injects 6 permissions (`READ_MEDIA_*`, `MANAGE_EXTERNAL_STORAGE`) and nags on launch. | **Do NOT port HachiDroid's game-side permission nags or `READ_MEDIA_*` / `MANAGE_EXTERNAL_STORAGE` injections.** Stock `327` already has `READ/WRITE_EXTERNAL_STORAGE`, and Android grants an app unconditional read/write to its own `Android/media/<own_pkg>/` with zero runtime permissions. Only `dev.imaterial.cornelia.eris` needs `MANAGE_EXTERNAL_STORAGE`. |
| **7** | **Storage Strategy (Android 13–17)** | Rev 1 left storage strategy open. | **Primary (Default):** `MANAGE_EXTERNAL_STORAGE` on `dev.imaterial.cornelia.eris` writing directly via POSIX `File` I/O to `/storage/emulated/0/Android/media/jp.co.cygames.princessconnectredive/Eris/translations/` (10x–50x faster than SAF over 2,000+ story/texture files; zero Play Store restriction for private/GitHub distribution). **Phase 3B Opt-In Escape Hatch (Android 16 QPR2+/17 `vold` "error 2"):** `"Internal Storage Mode"` (`assets/eris_internal_storage` marker + clean-sheet `ErisDocumentsProvider` scoped **strictly** to `<filesDir>/Eris`, never full `/data/data`). |
| **8** | **Keystore, API 24 & Passthrough Splits** | Rev 1 left keystore format (`BKS` vs `PKCS12`), API 24 NIO limits, and extra splits unspecified. | Use standard **`PKCS12` (`.p12`)** (plus `.jks` import), avoid `java.nio.file.Path` in `patcher-core` (use `java.io.File` for native Android API 24+ compatibility without desugaring), strip stale `META-INF/*.{SF,RSA,DSA,EC}`, `MANIFEST.MF`, and `stamp-cert-sha256`, and **re-sign all passthrough splits** (e.g., `config.ja.apk`) with the same v2/v3 key. |
| **9** | **Toolchain Pins & CI `Apk/` Reassembly** | Rev 1 suggested AGP `8.7–8.9` (outdated in late 2026) and missed that `Apk/` `327` config split is stored as multi-part `.zip/.z01/.z02` in Git. | Pin **JDK 21 + Gradle 9.6.0 + AGP 9.5.3 (or 9.4.1) + `compileSdk/targetSdk 36` + `minSdk 24` + `build-tools 36.0.0` + NDK `r27c` + Rust `>= 1.85`** (explicitly provisioned via `sdkmanager` on `ubuntu-latest`; avoids `android-37` preview churn). Reassemble `Apk/*.{zip,z01,z02}` in `patcher-ci.yml`'s `workflow_dispatch` `smoke-327` job. |
| **10** | **Execution Split (Phase 3A + Phase 3B)** | Rev 1 asked whether to ship 1 monolithic PR or 2 milestones. | **Strongly split into Phase 3A (Core + Senbei + CLI + CI + real `327` gate) and Phase 3B (`app/` Compose UI + Installers + Pack Manager).** Shipping Phase 3A first proves real `327` unpacking, validates all 28 `Il2CppApi` symbols on `libil2cpp.so`, and yields a sideloadable Path 1 XAPK for hardware validation before building Compose UI. |

---

## 2. Empirical Stock `12.9.7` (`327`) & Runtime Audit Findings

All facts below were directly verified by parsing `Apk/jp.co.cygames.princessconnectredive-327-42191036-1795783569.apk`, `Apk/jp.co.cygames.princessconnectredive-327-config.arm64_v8a-121603163-1795783569.apk`, `runtime/src/android/entry.cpp`, `runtime/src/core/config.cpp`, and `runtime/src/il2cpp/il2cpp_api.cpp`.

### 2.1 Base Split APK (`42,191,036` bytes, 704 entries)
- **Manifest:**
  - `package="jp.co.cygames.princessconnectredive"`, `versionCode="327"`, `versionName="12.9.7"`, `requiredSplitTypes="base__abi"`
  - `minSdkVersion="24"`, `targetSdkVersion="36"`, `compileSdkVersion="36"`
  - `<application android:name="util001.notification.ErrApplication" android:extractNativeLibs="true" android:allowBackup="false" android:requestLegacyExternalStorage="true" android:appComponentFactory="androidx.core.app.CoreComponentFactory" ...>`
  - Declares `READ_EXTERNAL_STORAGE`, `WRITE_EXTERNAL_STORAGE`, `INTERNET`, `POST_NOTIFICATIONS`, etc. Does **not** declare `READ_MEDIA_*` or `MANAGE_EXTERNAL_STORAGE`.
- **DEX Class Hierarchy (Verified from `classes3.dex` & `classes4.dex`):**
  ```text
  android.app.Application
    └── jp.co.cygames.princessconnectredive.EntryApplication   (classes4.dex)
          ├── public static Context mContext;
          ├── <clinit>() {}                                    // EMPTY — safe to reflect!
          └── attachBaseContext(Context)
                ├── super.attachBaseContext(base)
                ├── EntryApplication.mContext = this
                ├── util001.framework.load.entry(...)          // <clinit> -> System.loadLibrary("__1b40__")!
                └── ErrReport.start(...) / xinitx0_0_00()
          └── util001.notification.ErrApplication              (classes3.dex; manifest android:name)
                └── attachBaseContext(Context) -> super + ErrReport.start(...)
  ```
- **Other Notable Entries:**
  - `classes.dex` .. `classes4.dex` (next free slot is `classes5.dex`).
  - `assets/1b40/data1.dat` (181,676 B, `STORED` — packer data payload; inert once `ErrApplication`/`EntryApplication` never execute).
  - `stamp-cert-sha256` (32 B — Play Store source stamp; must be stripped before re-signing).
  - **No `assets/bin/Data/Managed/Metadata/global-metadata.dat` exists.**
  - **No `lib/` directory exists.**

### 2.2 ARM64 Config Split APK (`121,603,163` bytes, 15 entries)
- **Manifest:** `package="jp.co.cygames.princessconnectredive"`, `split="config.arm64_v8a"`, `splitTypes="base__abi"`, `<application android:hasCode="false" android:extractNativeLibs="true">`.
- **Native Libraries (`lib/arm64-v8a/`):** All 10 entries are `DEFLATED`, ELF64 AArch64, and **already 16 KB `PT_LOAD`-aligned**:
  - `libil2cpp.so` (309.8 MB, `PT_LOAD` `0x4000` x4) — **packer-protected; unpack via Senbei or override**
  - `libnative.so` (4.7 MB, `PT_LOAD` `0x4000` x3) — **packer-protected; unpack via Senbei or override**
  - `lib__1b40__.so` (1.67 MB, `PT_LOAD` `0x10000` x2) — **packer stub (`lib__<hex>__.so`); DELETE**
  - Untouched stock `.so`s: `libunity.so`, `libmain.so`, `libsigner.so`, `libcri_ware_unity.so`, `libFirebaseCppApp-12_10_1.so`, `libFirebaseCppAuth.so`, `libFirebaseCppMessaging.so` (all `PT_LOAD` `0x4000`).
  - **No `x86_64` or `armeabi-v7a` splits exist.**

### 2.3 Exact Priconne JP Mutation Matrix

| Split Type | Required Mutations | Explicitly Untouched |
| :--- | :--- | :--- |
| **Base Split** (`classes.dex` present, no `split` attr) | 1. Verify `package == "jp.co.cygames.princessconnectredive"` (unless test override).<br>2. Rewrite `AndroidManifest.xml` `<application android:name>` → `dev.imaterial.cornelia.eris.bridge.ErisApplication`.<br>3. Inject `eris-bridge.dex` as next free `classesN.dex` (`classes5.dex` on `327`) with idempotency guard.<br>4. Delete any `lib/**/lib__[0-9a-fA-F]+__.so` stubs (for merged APK inputs) and prune empty `lib/` dirs.<br>5. *(Phase 3B opt-in Internal Storage Mode only)* Write empty `assets/eris_internal_storage` + add scoped `ErisDocumentsProvider` `<provider>`.<br>6. Strip stale `META-INF/*.{SF,RSA,DSA,EC}`, `META-INF/MANIFEST.MF`, and `stamp-cert-sha256`.<br>7. Rebuild ZIP + sign with APK Signature Scheme v2 + v3. | `extractNativeLibs="true"`, `appComponentFactory`, existing permissions, `assets/1b40/data1.dat`, `assets/bin/Data/*`, `resources.arsc`, `classes.dex..classes4.dex`. |
| **ARM64 Config Split** (`lib/arm64-v8a/` present) | 1. Delete all `lib/arm64-v8a/lib__[0-9a-fA-F]+__.so` stubs.<br>2. For `libil2cpp.so` & `libnative.so`: if pre-unpacked override supplied, use it; else probe via `LibraryUnpacker.isProtected()` and unpack via Senbei (if already unpacked, accept as-is).<br>3. Inject `lib/arm64-v8a/liberis.so`.<br>4. Run `Elf16KbValidator` on all 3 written `.so`s (ELF64 AArch64 + **all** `PT_LOAD` `p_align >= 0x4000`).<br>5. Strip stale `META-INF/` signature files.<br>6. Rebuild APK with modified `.so`s **`STORED` + 16 KB (`0x4000`) ZIP-aligned** (untouched entries keep original compression).<br>7. Sign with the **exact same v2/v3 key** as Base Split. | `extractNativeLibs="true"`, `libunity.so`, `libmain.so`, `libsigner.so`, `libcri_ware_unity.so`, Firebase `.so`s. |
| **Merged / Universal APK** (both `classes.dex` & `lib/arm64-v8a/`) | Apply both Base Split and ARM64 Config Split mutations in one pass, rebuild with written `.so`s `STORED` + 16 KB aligned, and sign v2/v3. | Same as above. |
| **Passthrough Extra Splits** (e.g., `config.ja.apk`, `config.xxhdpi.apk`) | Strip stale `META-INF/` signature files + `stamp-cert-sha256` and **re-sign with the exact same v2/v3 key** so `PackageInstaller` does not reject the split set for mismatched certificates. | All split payload entries. |

---

## 3. Locked Technical Decisions (Resolving All 5 Rev 1 Open Questions)

### 3.1 Zero-Race `ErisApplication` ↔ `liberis.so` Bridge (`patcher/game-bridge/`)
Verified against `runtime/src/android/entry.cpp` (`kBootstrapClassName = "dev/imaterial/cornelia/eris/bridge/ErisBootstrap"`, static fields `sPrimaryDir` and `sFallbackDir`, `nativeConfigurePaths(String, String)`):

```java
// patcher/game-bridge/src/main/java/dev/imaterial/cornelia/eris/bridge/ErisBootstrap.java
package dev.imaterial.cornelia.eris.bridge;

public final class ErisBootstrap {
    public static volatile String sPrimaryDir = "";
    public static volatile String sFallbackDir = "";

    private ErisBootstrap() {}

    public static native void nativeConfigurePaths(String primaryDir, String fallbackDir);
}
```

```java
// patcher/game-bridge/src/main/java/dev/imaterial/cornelia/eris/bridge/ErisApplication.java
package dev.imaterial.cornelia.eris.bridge;

import android.app.Application;
import android.content.Context;
import android.util.Log;
import java.io.File;
import java.io.InputStream;
import java.lang.reflect.Field;

public class ErisApplication extends Application {
    private static final String TAG = "ErisApplication";
    private static final String INTERNAL_MODE_ASSET = "eris_internal_storage";

    @Override
    protected void attachBaseContext(Context base) {
        super.attachBaseContext(base);

        // 1. Preserve EntryApplication.mContext without triggering EntryApplication.attachBaseContext()
        //    (which loads the deleted lib__<hash>__.so packer stub).
        try {
            Class<?> entryCls = Class.forName("jp.co.cygames.princessconnectredive.EntryApplication");
            Field mContext = entryCls.getField("mContext");
            mContext.set(null, this);
        } catch (Throwable t) {
            Log.w(TAG, "EntryApplication.mContext reflection skipped: " + t.getMessage());
        }

        // 2. Populate ErisBootstrap paths BEFORE System.loadLibrary("eris") (zero-race JNI_OnLoad).
        String mediaDir = resolveExternalMediaErisDir(base);
        String internalDir = new File(base.getFilesDir(), "Eris").getAbsolutePath();
        boolean preferInternal = hasAsset(base, INTERNAL_MODE_ASSET);

        if (preferInternal) {
            ErisBootstrap.sPrimaryDir = internalDir;
            ErisBootstrap.sFallbackDir = mediaDir;
        } else {
            ErisBootstrap.sPrimaryDir = mediaDir.isEmpty() ? internalDir : mediaDir;
            ErisBootstrap.sFallbackDir = internalDir;
        }

        // 3. Load liberis.so synchronously; JNI_OnLoad reads sPrimaryDir / sFallbackDir immediately.
        try {
            System.loadLibrary("eris");
            Log.i(TAG, "liberis.so loaded (primary=" + ErisBootstrap.sPrimaryDir + ")");
        } catch (Throwable t) {
            Log.e(TAG, "Failed to load liberis.so", t);
        }
    }

    @SuppressWarnings("deprecation")
    private static String resolveExternalMediaErisDir(Context base) {
        try {
            File[] dirs = base.getExternalMediaDirs();
            if (dirs != null) {
                for (File d : dirs) {
                    if (d != null) return new File(d, "Eris").getAbsolutePath();
                }
            }
        } catch (Throwable t) {
            Log.w(TAG, "getExternalMediaDirs failed: " + t.getMessage());
        }
        return "";
    }

    private static boolean hasAsset(Context base, String assetName) {
        try (InputStream ignored = base.getAssets().open(assetName)) {
            return true;
        } catch (Throwable ignored) {
            return false;
        }
    }
}
```

- **Zero runtime permission popups on game startup:** Patched Priconne JP owns `Android/media/jp.co.cygames.princessconnectredive/` and `<filesDir>/Eris/` natively on Android 7–17 without requesting `READ_MEDIA_*` or `MANAGE_EXTERNAL_STORAGE`.
- **Zero C++ changes needed for Internal Storage Mode:** `runtime/src/core/config.cpp` already honors `g_preferredPrimary` → `g_preferredFallback` verbatim.

### 3.2 `extractNativeLibs="true"` + 16 KB ZIP Alignment + Distribution Size Policy
- **Keep stock `extractNativeLibs="true"` intact:** Flipping it to `"false"` would (a) cause `dl_iterate_phdr` to report `"!/"` paths, disabling `liberis.so`'s `ScanIl2CppElfSymbols()` fallback (`runtime/src/il2cpp/il2cpp_api.cpp:74`), and (b) require re-storing all 7 untouched stock `.so`s.
- **Write modified `.so` entries (`libil2cpp.so`, `libnative.so`, `liberis.so`) as `STORED` + 16 KB (`0x4000`) ZIP-aligned** inside `config.arm64_v8a.apk`:
  - Avoids 30–90 s single-threaded mobile zlib compression of 210–310 MB `libil2cpp.so` on Path 2 (finishes in ~2–5 s).
  - Unconditionally satisfies `zipalign -c -P 16 -v 4` on Android 15/16/17 regardless of ROM or installer quirks.
- **Solve Path 1 distribution size (~350 MB → ~140–160 MB) at the `.xapk` outer container level:**
  - Path 1 `patcher-cli` defaults to **`DEFLATED` outer `.xapk` output** when exporting `.xapk` (compressing the inner `STORED` `.so` payload back down to ~140–160 MB over the wire while preserving exact 16 KB ZIP alignment inside the inner APK!).
  - Path 2 on-device `PackageInstaller` / `ShizukuInstaller` stages the inner splits directly with zero double compression.
  - Optional `--compress-so` CLI flag (explicit opt-in only, guarded by asserting `extractNativeLibs="true"` in both manifests) for users distributing bare split `.apk` files without an `.xapk` wrapper.

### 3.3 Non-Root Android 13–17 Storage Write Strategy (`dev.imaterial.cornelia.eris`)
1. **Primary Mode (Default — Android 11–16 non-root):**
   - `dev.imaterial.cornelia.eris` declares `<uses-permission android:name="android.permission.MANAGE_EXTERNAL_STORAGE" />` and guides the user once to `ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION` (with fallback to legacy `WRITE_EXTERNAL_STORAGE` on Android 7–10).
   - Writes packs directly via `java.io.File` to `/storage/emulated/0/Android/media/jp.co.cygames.princessconnectredive/Eris/translations/`.
   - **Why not SAF as primary?** Extracting 2,000+ story JSONs and optional 350 MB textures over SAF `DocumentFile` Binder IPC is 10x–50x slower and brittle across OEMs. Since Eris is distributed privately / via GitHub Releases (not Google Play), `MANAGE_EXTERNAL_STORAGE` is the fastest, cleanest, zero-corruption path.
2. **Escape Hatch (Phase 3B Opt-In — Android 16 QPR2+ / Android 17 `vold` "error 2"):**
   - Patched with `"Internal Storage Mode"` (`assets/eris_internal_storage` + clean-sheet `ErisDocumentsProvider` registered under authority `jp.co.cygames.princessconnectredive.eris.documents`, restricted **strictly** to `<filesDir>/Eris` — never exposing the game's account tokens or `shared_prefs` in `/data/data`).
   - `dev.imaterial.cornelia.eris` detects Internal Storage Mode and writes via persisted SAF `ACTION_OPEN_DOCUMENT_TREE` URI to that provider root.
3. **Hardware Risk Status:** Cross-app write into `Android/media/jp.co.cygames.princessconnectredive/Eris/` (including creating the directory prior to first game launch) and Android 16 QPR2+/17 behavior remain **`UNVERIFIED`** until Phase 4 hardware testing.

### 3.4 Stable Toolchain Pins & CI Architecture (`ubuntu-latest`)
Note: As verified in the prior audit (`2026-12-22_Audit-Android-Patcher.md`), the local Windows workstation lacks JDK 21, Android SDK/NDK, and Rust/Cargo—**GitHub Actions (`ubuntu-latest`) is the primary reproducible build and verification engine.**

| Component | Locked Pin | Rationale |
| :--- | :--- | :--- |
| **Java / JDK** | **JDK 21 LTS (Temurin)** | Matches `actions/setup-java@v4` & Gradle 9 daemon requirement. |
| **Gradle / AGP** | **Gradle `9.6.0`** + **AGP `9.5.3`** *(or `9.4.1`)* | Current late-2026 stable AGP 9 line (built-in Kotlin support). Phase 3A pure-JVM modules do not require AGP; Phase 3B adds `com.android.application`. |
| **Android SDK** | **`compileSdk = 36`**, **`targetSdk = 36`**, **`minSdk = 24`**, **`build-tools;36.0.0`** | Matches stock Priconne `327` (`targetSdk 36`); avoids `android-37` preview churn. Provisioned explicitly via `sdkmanager` in CI so runner image pruning never breaks builds. |
| **NDK** | **NDK `r27c`** (`nttld/setup-ndk@v1`) | Exact match to `.github/workflows/runtime-ci.yml`. |
| **Rust (`senbei-bridge`)** | **Rust stable (`>= 1.85`)** + target `aarch64-linux-android` + **`-C link-arg=-Wl,-z,max-page-size=16384`** | Matches `senbei-engine`'s MSRV `1.85` & `Cargo.lock` v4; explicit `max-page-size=16384` prevents 4 KB ELF crash on 16 KB devices under NDK r27c. |
| **Kotlin & JVM Libs** | Kotlin `2.3.x`/`2.4.x`, `kotlinx-serialization-json`, `io.github.reandroid:ARSCLib:1.3.1`, `com.android.tools.build:apksig` (matching AGP), `org.bouncycastle:{bcprov,bcpkix}-jdk18on`, `OkHttp 4.12.x`, `JUnit 5` / `JUnit 4` | Pure Java/Kotlin (no `Gson` R8 reflection issues; no `zip4j` needed — use `java.util.zip` + `ARSCLib` `ZipAligner`; use `java.io.File` in `patcher-core` for native API 24 compatibility). |
| **`liberis.so` in CI** | Dedicated inline `build-runtime-arm64` job inside `patcher-ci.yml` (~45 s with Ninja + NDK r27c) | Tests the exact commit's `liberis.so` on every PR with zero cross-workflow artifact token hacks and zero changes to green `runtime-ci.yml`. |
| **Stock `327` in `smoke-327`** | Reassemble `Apk/jp.co.cygames.princessconnectredive-327-config.arm64_v8a-121603163-1795783569.{zip,z01,z02}` via `7z x` (or `zip -s 0 ... --out`) | Stock >100 MB `.apk`/`.xapk` files are `.gitignore`d; Git stores them as multi-part `.zip/.z01/.z02`. |

### 3.5 Two-Milestone Execution Split (Phase 3A → Phase 3B)
A single monolithic PR spanning Rust JNI/CLI, Java/D8 DEX compilation, pure-JVM APK/manifest/signing/pack core, CLI fat JAR, Compose M3 Android UI, Shizuku AIDL, PackageInstaller, and CI would exceed ~4,000–6,000 LOC across 4 toolchains and delay the highest-value de-risking gate. **Execute Phase 3 as two crisp PR milestones:**

- **Milestone Phase 3A — Core Patcher Engine, Senbei Bridge, Path 1 CLI & Real `327` Gate:**
  - Deliverables: `patcher/game-bridge/`, `patcher/senbei-bridge/`, `patcher/patcher-core/` (including pure-JVM `pack/` manager), `patcher/patcher-cli/`, `.github/workflows/patcher-ci.yml` (with `workflow_dispatch` `smoke-327` gate).
  - **Immediate Payoff:** As soon as Phase 3A merges, running `smoke-327` in private CI proves (1) Senbei unpacks real `327` `libil2cpp.so` & `libnative.so`, (2) all **6 required** (plus N/28 total) `Il2CppApi` symbols exist in real unpacked `libil2cpp.so`, (3) patched `config.arm64_v8a.apk` passes `zipalign -c -P 16 -v 4` and `apksigner verify`, and (4) produces a private sideloadable Path 1 XAPK ready for immediate device smoke testing!
- **Milestone Phase 3B — Path 2 Android App (`dev.imaterial.cornelia.eris`), Installers & Pack Manager UI:**
  - Deliverables: `patcher/app/` (Material 3 Compose UI, `SenbeiJniUnpacker`, `-PerisIncludeSenbei=false` build switch, pre-unpacked `.so` override picker, `ShizukuInstaller`, `SessionPackageInstaller`, `XapkExporter`, `StorageAccessManager` + local pack ZIP import + opt-in `ErisDocumentsProvider`), and Android APK jobs in `patcher-ci.yml`.

---

## 4. Architecture & Modular Directory Layout

```mermaid
flowchart LR
    GB["patcher/game-bridge<br/>(Java + D8 -> eris-bridge.dex)"] --> CORE["patcher/patcher-core<br/>(Pure-JVM Kotlin: APK/Manifest/DEX/16KB/Sign + Pack Manager)"]
    SB_CLI["patcher/senbei-bridge<br/>(eris-senbei-cli)"] -.->|"LibraryUnpacker<br/>(Process / Override)"| CLI["patcher/patcher-cli<br/>(Path 1: Private CLI Builder)"]
    SB_JNI["patcher/senbei-bridge<br/>(libsenbei_jni.so, 16 KB)"] -.->|"LibraryUnpacker<br/>(JNI / Optional / Override)"| APP["patcher/app<br/>(Path 2: dev.imaterial.cornelia.eris)"]
    CORE --> CLI
    CORE --> APP
    RT["runtime/ -> liberis.so<br/>(arm64-v8a, 16 KB)"] --> CLI
    RT --> APP
```

```text
patcher/
├── settings.gradle.kts               # Phase 3A: game-bridge, patcher-core, patcher-cli (+ Phase 3B: app)
├── build.gradle.kts
├── gradle.properties                 # org.gradle.caching=true, erisIncludeSenbei=true
├── gradle/
│   ├── libs.versions.toml            # Centralized version catalog (AGP 9.5.3, Kotlin, ARSCLib, apksig, BC, OkHttp, Serialization)
│   └── wrapper/                      # Gradle 9.6.0 wrapper
├── game-bridge/                      # [Phase 3A] Java -> javac + d8 -> eris-bridge.dex resource
│   ├── build.gradle.kts
│   └── src/main/java/dev/imaterial/cornelia/eris/bridge/
│       ├── ErisBootstrap.java        # sPrimaryDir, sFallbackDir, nativeConfigurePaths
│       ├── ErisApplication.java      # Extends android.app.Application; EntryApplication.mContext reflection; zero-race loadLibrary("eris")
│       └── ErisDocumentsProvider.java # [Phase 3B] Clean-sheet DocumentsProvider scoped strictly to <filesDir>/Eris
├── senbei-bridge/                    # [Phase 3A] Isolated Rust crate (AGPL-3.0-only LICENSE + NOTICE)
│   ├── Cargo.toml                    # Pins Tenshou170/Senbei@899badab (`senbei-engine` ONLY; no `senbei-io`)
│   ├── Cargo.lock                    # Builds BOTH cdylib (`libsenbei_jni.so`) AND bin (`eris-senbei-cli`)
│   ├── .cargo/config.toml            # aarch64-linux-android: -C link-arg=-Wl,-z,max-page-size=16384
│   ├── LICENSE                       # AGPL-3.0-only
│   ├── NOTICE                        # Provenance & scope notice
│   └── src/
│       ├── unpack.rs                 # Shared probe() + unpack() logic (catch_unwind, TMPDIR isolation, ELF64 AArch64 check)
│       ├── lib.rs                    # JNI exports for dev.imaterial.cornelia.eris.unpack.SenbeiNative (arm64-v8a)
│       └── main.rs                   # Host CLI: `is-protected <so>`, `unpack <in> <out> --work-dir <dir>` (JSON stdout)
├── patcher-core/                     # [Phase 3A] Pure-JVM Kotlin (java.io.File only for API 24+ compatibility)
│   ├── build.gradle.kts              # Embeds eris-bridge.dex from :game-bridge
│   └── src/
│       ├── main/kotlin/dev/imaterial/cornelia/eris/core/
│       │   ├── apk/
│       │   │   ├── InputSplitDetector.kt   # Detects XAPK (no manifest.json needed), APKS, split APKs, merged APK; classifies via ARSCLib
│       │   │   ├── Elf16KbValidator.kt     # Pure-JVM ELF64 AArch64 + ALL PT_LOAD p_align >= 0x4000 check
│       │   │   ├── ZipSafeExtractor.kt     # ZIP Slip canonical-path guard + streaming copy
│       │   │   ├── ApkRebuilder.kt         # ARSCLib ZipEntryMap + ZipAligner (modified .so STORED + 16 KB, strip stale META-INF & stamp-cert-sha256)
│       │   │   └── ApkSigningService.kt    # apksig v2+v3 signer, PKCS12 (.p12) generation + .p12/.jks loading, CN=Project Eris
│       │   ├── manifest/
│       │   │   └── PriconneManifestPatcher.kt # ARSCLib: package check, android:name -> ErisApplication, optional Phase 3B provider
│       │   ├── dex/
│       │   │   └── DexInjector.kt          # Next classesN.dex injection + duplicate-bridge idempotency guard
│       │   ├── unpack/
│       │   │   ├── LibraryUnpacker.kt      # Clean interface + UnpackReport + PreUnpackedOverrideUnpacker
│       │   │   └── ProcessSenbeiUnpacker.kt # Invokes eris-senbei-cli (JSON stdout parsing)
│       │   ├── pipeline/
│       │   │   └── ErisPatchPipeline.kt    # Free-space pre-flight (>=1.2 GB), per-split sequential patching, stub removal, XAPK export
│       │   └── pack/
│       │       ├── PackManifest.kt         # kotlinx.serialization Schema v1 models + SemVer min_runtime_version check
│       │       ├── GitHubReleaseClient.kt  # OkHttp GitHub Releases API (latest release -> eris-pack.json + tier URLs)
│       │       ├── TierDownloader.kt       # Streaming SHA-256 + byte-size verified download
│       │       ├── ChecksumPruner.kt       # pack-checksums.<tier>.json diffing + safe stale-file pruning
│       │       └── PackInstaller.kt        # ZIP Slip-safe extraction + atomic outer eris-pack.json commit + local ZIP import
│       └── test/kotlin/...                 # Comprehensive JVM unit tests (synthetic APKs, XAPK w/o manifest.json, ELF 4K/16K, pack lifecycle)
├── patcher-cli/                      # [Phase 3A] Path 1: Reproducible desktop/CI CLI (fat/shadow JAR)
│   └── src/main/kotlin/dev/imaterial/cornelia/eris/cli/
│       ├── Main.kt                   # Subcommands: `patch`, `verify-apk`, `audit-il2cpp-syms`, `install-pack`
│       └── Il2CppSymbolAuditor.kt    # Parses llvm-readelf --dyn-syms against exact 6 required + 1 bootstrap + 22 optional Il2CppApi list
└── app/                              # [Phase 3B] Path 2: Clean-sheet Priconne-only Android App (dev.imaterial.cornelia.eris)
    ├── build.gradle.kts              # Conditional Cargo/NDK libsenbei_jni.so (-PerisIncludeSenbei=true/false), bundles liberis.so asset
    └── src/main/
        ├── AndroidManifest.xml       # Priconne JP <queries>, MANAGE_EXTERNAL_STORAGE, REQUEST_INSTALL_PACKAGES, ShizukuProvider, FileProvider, ForegroundService
        ├── aidl/dev/imaterial/cornelia/eris/installer/IInstallerService.aidl
        └── kotlin/dev/imaterial/cornelia/eris/
            ├── ErisApp.kt / MainActivity.kt
            ├── unpack/SenbeiNative.kt        # JNI binding + graceful unavailable state when built without Senbei
            ├── installer/                    # ShizukuInstaller, InstallerService, SessionPackageInstaller, PackageInstallerReceiver, XapkExporter
            ├── storage/                      # StorageAccessManager (MANAGE_EXTERNAL_STORAGE Android/media + SAF Internal Mode + local pack import)
            └── ui/                           # Material 3 Compose: Home/Status, Patcher Studio, Translation Packs, Settings
.github/workflows/patcher-ci.yml      # [Phase 3A -> expanded in 3B] JVM tests, Rust + 16 KB gate, runtime-arm64, CLI, workflow_dispatch smoke-327
```

---

## 5. Phase 3A Detailed Specification (Core Engine, Senbei Bridge, Path 1 CLI & Real `327` Gate)

### 5.1 `patcher/game-bridge/`
- Compiles `ErisBootstrap.java` and `ErisApplication.java` against `android-36/android.jar` (`--release 11` or Java 21 + `d8 --release --min-api 24`) into `eris-bridge.dex`.
- Build task resolves `ANDROID_HOME`/`ANDROID_SDK_ROOT` (and `local.properties`), locates `platforms/android-36/android.jar` and `build-tools/36.0.0/lib/d8.jar`, and publishes `eris-bridge.dex` as a classpath resource consumed by `:patcher-core`.
- **Unit verification:** Verify `eris-bridge.dex` has valid DEX magic (`dex\n035\0`..`041\0`) and contains both `Ldev/imaterial/cornelia/eris/bridge/ErisBootstrap;` and `Ldev/imaterial/cornelia/eris/bridge/ErisApplication;`.

### 5.2 `patcher/senbei-bridge/`
- Isolated Rust crate with explicit `AGPL-3.0-only` `LICENSE` and `NOTICE` (referencing `Tenshou170/Senbei@899badab75fd35a1d88602650bcf3c6ef4ba3460`).
- Dependencies: `senbei-engine` (pinned rev `899badab`), `memmap2`, `serde`, `serde_json`, plus optional target/feature-gated `jni` (`cfg(target_os = "android")` or `jni` feature so host `eris-senbei-cli` doesn't even drag in JNI glue).
- Shared `unpack.rs` module:
  - `probe(path) -> bool`: mmap read-only, check ELF64 + `EM_AARCH64` (`0xb7`), call `senbei_engine::android::is_protected_libil2cpp(&bytes)`.
  - `unpack(input, output, work_dir) -> Result<UnpackFacts, String>`: creates `work_dir/tmp` and sets `TMPDIR`/`TMP`/`TEMP` once via `std::sync::Once` (avoiding nonexistent `/tmp` on Android), runs `extract_stage2` + `restore_libil2cpp`, cleans `work_dir/stage2` on success (retains on error for diagnosis), returns JSON facts (`ok`, `output_bytes`, `elapsed_ms`, `sections`, `segments`, `dynamic_symbols`, `dynamic_relocations`, `private_payload_section`).
  - Wraps FFI entry points in `std::panic::catch_unwind`.
- `.cargo/config.toml` sets `[target.aarch64-linux-android] rustflags = ["-C", "link-arg=-Wl,-z,max-page-size=16384"]`.
- **Verification:** `cargo test` on host; cross-build `libsenbei_jni.so` for `aarch64-linux-android` with NDK r27c and run a Python/readelf ELF 16 KB check (`PT_LOAD >= 0x4000`, machine `AArch64`, `DT_NEEDED` whitelist).

### 5.3 `patcher/patcher-core/`
Pure-JVM Kotlin library (strictly `java.io.File`, zero Android framework imports, zero `java.nio.file` APIs so Android API 24+ runs natively):
1. **`InputSplitDetector`:**
   - Accepts `.xapk`/`.apks`/`.apkm` (ZIP containing nested `.apk` entries — **no `manifest.json` required**), multi-file split `.apk` lists, or single merged `.apk`.
   - Classifies each APK via `ARSCLib` `AndroidManifestBlock` (`packageName`, `versionName`, `versionCode`, `split`, `extractNativeLibs`) + entry scan (`classes.dex`, `lib/arm64-v8a/`, `lib__*.so`).
   - Validates: exactly one Base split, at least one `arm64-v8a` config split (or merged APK), matching `packageName == "jp.co.cygames.princessconnectredive"`, and consistent `versionCode` across splits.
2. **`PriconneManifestPatcher` + `DexInjector`:**
   - Rewrites `<application android:name>` to `dev.imaterial.cornelia.eris.bridge.ErisApplication`, preserving all other attributes (`extractNativeLibs="true"`, `appComponentFactory`, etc.).
   - Scans existing `classes*.dex` for `Ldev/imaterial/cornelia/eris/bridge/ErisApplication;` to prevent duplicate DEX injection on re-patch; otherwise writes `eris-bridge.dex` as `classes<max+1>.dex`.
3. **`Elf16KbValidator`:**
   - Parses ELF64 little-endian header + all `PT_LOAD` program headers (bounded `phnum <= 512`).
   - Requires `e_machine == 183 (AArch64)`, `loadCount > 0`, and **`minLoadAlignment >= 16384`** (every `PT_LOAD` segment `>= 0x4000`).
4. **`ApkRebuilder` + `ApkSigningService`:**
   - Strips old `META-INF/*.{SF,RSA,DSA,EC}`, `META-INF/MANIFEST.MF`, and `stamp-cert-sha256`.
   - Rebuilds APK via `ARSCLib` `ZipEntryMap` + `ApkModule` + `ZipAligner` with `.so` alignment `16384` and modified `.so` entries forced to `Archive.STORED` (untouched entries preserve original method).
   - Signs via `com.android.apksig.ApkSigner` (`v1=false`, `v2=true`, `v3=true`, `v4=false`, `createdBy="Project Eris"`).
   - Keystore support: generates standard **`PKCS12` (`.p12`)** (`RSA 2048`, `SHA256withRSA`, `CN=Project Eris`, 30-year validity via BouncyCastle `bcpkix`); loads user-supplied `.p12`/`.pfx` or `.jks` keystores.
5. **`ErisPatchPipeline`:**
   - Pre-flight free-space check (`>= 1.2 GB` on workDir volume, configurable).
   - Sequential per-split execution (extract → patch → rebuild → sign → delete temp extract dir before next split) to bound mobile peak disk usage.
   - Re-signs any passthrough splits (`config.ja.apk`, etc.) with the same key.
   - Supports optional pre-unpacked `.so` overrides (`Map<String, File>` for `libil2cpp.so`, `libnative.so`), taking precedence over `LibraryUnpacker`.
   - Exports either split APK directory, compressed `.xapk` (`DEFLATED` outer ZIP — default for Path 1 CLI), or uncompressed `.xapk` (`STORED` outer ZIP — fast local export).
6. **Pure-JVM Pack Manager (`pack/`):**
   - Full implementation of `docs/specs/translation-pack-format.md` §5: `PackManifest` (Schema v1 + SemVer `min_runtime_version` check), `GitHubReleaseClient` (configurable `https://github.com/<owner>/<repo>`), `TierDownloader` (streaming byte-size + SHA-256 check), `ChecksumPruner` (diffs previous vs new `pack-checksums.<tier>.json` with path-traversal rejection), `PackInstaller` (ZIP Slip-safe extraction into `<ErisDir>/translations/`, atomic outer `eris-pack.json` commit last, plus direct local `.zip` + `eris-pack.json` import for Phase 4 pre-release testing).

### 5.4 `patcher/patcher-cli/` (Path 1 CLI)
Single shadow/fat JAR (`eris-patcher-cli.jar`) with 4 subcommands:
- `patch`: `--input <xapk-or-apk...> --liberis <liberis-arm64.so> --out <patched.xapk-or-dir> [--senbei-cli <path>] [--override-libil2cpp <so>] [--override-libnative <so>] [--keystore <p12/jks> --ks-pass-env <VAR> --ks-alias <alias> --key-pass-env <VAR>] [--uncompressed-xapk | --compress-so]`
- `verify-apk`: Verifies APK/XAPK integrity: `apksig` `ApkVerifier` v2/v3 signature valid, all splits share identical signer cert SHA-256, `AndroidManifest.xml` has `ErisApplication` + `extractNativeLibs="true"`, zero `lib__*.so` stubs remain, `liberis.so` present, all `.so`s pass `Elf16KbValidator`, and all `STORED` `.so` entries are 16 KB ZIP-offset aligned!
- `audit-il2cpp-syms`: Runs `llvm-readelf --dyn-syms -W` on unpacked `libil2cpp.so` and validates against the exact symbol table from `runtime/src/il2cpp/il2cpp_api.cpp`:
  - **6 REQUIRED (hard fail if any missing):** `il2cpp_domain_get`, `il2cpp_domain_assembly_open`, `il2cpp_assembly_get_image`, `il2cpp_class_from_name`, `il2cpp_class_get_method_from_name`, `il2cpp_string_new_utf16`
  - **1 Bootstrap (warn if missing):** `il2cpp_init`
  - **22 OPTIONAL (report `resolved/28` JSON summary):** `il2cpp_class_get_methods`, `il2cpp_class_get_fields`, `il2cpp_class_get_field_from_name`, `il2cpp_field_get_name`, `il2cpp_field_get_offset`, `il2cpp_class_get_parent`, `il2cpp_class_get_element_class`, `il2cpp_object_get_class`, `il2cpp_class_array_element_size`, `il2cpp_class_value_size`, `il2cpp_class_instance_size`, `il2cpp_resolve_icall`, `il2cpp_string_new`, `il2cpp_thread_attach`, `il2cpp_method_get_pointer`, `il2cpp_method_get_name`, `il2cpp_method_get_param_count`, `il2cpp_method_get_param_name`, `il2cpp_gchandle_new`, `il2cpp_gchandle_free`, `il2cpp_array_new`, `il2cpp_object_new`
- `install-pack`: Dry-run/local CLI harness exercising `PackInstaller` against a directory or local ZIP (for CI contract testing against Phase 2 `eris-compiler` fixtures).

### 5.5 `.github/workflows/patcher-ci.yml` (Phase 3A Jobs)
Triggered on `push`/`pull_request` touching `patcher/**` or `.github/workflows/patcher-ci.yml`, plus `workflow_dispatch`:
1. **`jvm-core-and-cli`:** Setup JDK 21 + Android SDK (`platforms;android-36`, `build-tools;36.0.0`) via `sdkmanager` → `./gradlew :game-bridge:build :patcher-core:test :patcher-cli:shadowJar`.
2. **`senbei-bridge-rust`:** Setup Rust stable + `aarch64-linux-android` + NDK r27c → `cargo test` → build host `eris-senbei-cli` + cross-build `libsenbei_jni.so` → verify `libsenbei_jni.so` 16 KB `PT_LOAD` alignment & `DT_NEEDED` whitelist → upload both artifacts.
3. **`build-runtime-arm64`:** Build `liberis.so` (`arm64-v8a`, NDK r27c, `verify_elf_16kb.py`) so downstream smoke tests use the exact commit's runtime.
4. **`smoke-327` (`workflow_dispatch` only — private repo):**
   - Needs `jvm-core-and-cli`, `senbei-bridge-rust`, `build-runtime-arm64`.
   - Reassembles stock `Apk/jp.co.cygames.princessconnectredive-327-config.arm64_v8a-121603163-1795783569.{zip,z01,z02}` via `7z x`.
   - Runs `eris-patcher-cli.jar patch` against Base APK + reassembled `config.arm64_v8a.apk` + `liberis.so` + `eris-senbei-cli` (ephemeral CI keystore).
   - Runs `eris-patcher-cli.jar verify-apk` + `zipalign -c -P 16 -v 4` on patched splits.
   - Runs `eris-patcher-cli.jar audit-il2cpp-syms` on unpacked `libil2cpp.so` (hard gate on all 6 required `Il2CppApi` symbols + logs full `N/28` report!).
   - Uploads `il2cpp-symbol-audit.json` (and optionally private test `.xapk` artifact with 3-day retention when `upload_patched_xapk=true` input is enabled, never committed to Git).

---

## 6. Phase 3B Detailed Specification (Path 2 Android App `dev.imaterial.cornelia.eris`)

Built on top of Phase 3A's merged `patcher-core`, `game-bridge`, and `senbei-bridge`:

1. **App Identity & Build (`patcher/app/`):**
   - `applicationId = "dev.imaterial.cornelia.eris"`, `namespace = "dev.imaterial.cornelia.eris"`, `compileSdk = 36`, `targetSdk = 36`, `minSdk = 24`.
   - Conditional Rust/NDK task controlled by `-PerisIncludeSenbei=true|false` (default `true` when Cargo + NDK are present; clean AGPL-free build when `false`, surfacing pre-unpacked `.so` file pickers instead of on-device unpack).
   - Bundles `liberis.so` (`arm64-v8a`) as an app asset (with local `.so` override option for rapid Phase 4 testing).
   - Zero Umamusume/Tracen/Hachimi/UPE references, zero `libsu` root dependency (Path 3 deferred per ADR-001).
2. **Material 3 Jetpack Compose UI (4 Focused Screens):**
   - **Home / Status:** Installed `jp.co.cygames.princessconnectredive` version & signature state (`<queries>`), active `liberis.so` version, active translation pack (`name`, `language`, `version`, `author`, `credits` from `eris-pack.json`), storage status badge, and quick launch button.
   - **Patcher Studio:** Pick stock XAPK or split APKs → auto-detect version & packer status → 1-tap Senbei unpack (or optional pre-unpacked `libil2cpp.so`/`libnative.so` file picker) → install mode (**Shizuku**, **System PackageInstaller**, or **Export Patched XAPK**) → foreground `PatchingService` with live stage log & cancellation.
   - **Translation Packs Manager:** Configurable GitHub repository URL (`https://github.com/<owner>/<repo>`, default `ImaterialC` EN pack), check for updates (`eris-pack.json`), `min_runtime_version` compatibility badge, independent **Core** (required) + **Textures** (opt-in size preview) tier download/prune progress, **Import Local Pack ZIP** (for Phase 4 private CI packs), and full upstream translator credits display.
   - **Settings:** Storage mode (Default `Android/media/` with `MANAGE_EXTERNAL_STORAGE` guide vs opt-in Internal Storage Mode + `ErisDocumentsProvider` SAF setup), Signing Keystore export/import (`.p12`/`.jks` so users never lose update continuity across reinstalls), custom `liberis.so` override, and Open Source Licenses / `AGPL-3.0-only` Senbei disclosure.
3. **Installers & Storage:**
   - `ShizukuInstaller` (`dev.rikka.shizuku:{api,provider}:13.1.5` + AIDL `IInstallerService` staging split FDs cleanly).
   - `SessionPackageInstaller` (multi-split `PackageInstaller.Session` + `PackageInstallerStatusReceiver` handling `STATUS_PENDING_USER_ACTION` and descriptive failure codes like `INSTALL_FAILED_UPDATE_INCOMPATIBLE`).
   - `XapkExporter` (SAF `ACTION_CREATE_DOCUMENT`).
   - `StorageAccessManager`: Default POSIX `File` target `/storage/emulated/0/Android/media/jp.co.cygames.princessconnectredive/Eris/translations/` + opt-in Phase 3B SAF target via `ErisDocumentsProvider` (`<filesDir>/Eris`).
4. **CI Expansion (`.github/workflows/patcher-ci.yml`):**
   - Add `android-app-build` job: builds `assembleDebug`, `assembleRelease` (with R8 minification), verifies `-PerisIncludeSenbei=false` compiles cleanly, runs `zipalign -c -P 16 -v 4` on the built app APK, and verifies `libsenbei_jni.so` inside the APK passes 16 KB alignment.

---

## 7. Security, Licensing & Hygiene Invariants

- **AGPL-3.0-only Boundary:** `patcher/senbei-bridge/` carries its own `LICENSE` (`AGPL-3.0-only`) and `NOTICE`. Core (`patcher-core`, `game-bridge`, `patcher-cli`, `app`) talks to Senbei strictly through `LibraryUnpacker`. Any release binary shipping `libsenbei_jni.so` or `eris-senbei-cli` must comply with AGPL-3.0-only source/notice obligations; `-PerisIncludeSenbei=false` yields an AGPL-free build.
- **Zero Secrets in Code or CLI `argv`:** Path 1 CLI reads keystore passwords from environment variables (`--ks-pass-env`, `--key-pass-env`); Path 2 generates a per-install random password for its private `.p12` keystore stored in app-private storage (prompting user for a passphrase only when exporting).
- **ZIP Slip & Path Traversal Guard:** Every archive extraction (APK, XAPK, core/textures pack ZIPs) and `pack-checksums.<tier>.json` prune operation must validate `target.canonicalFile.path.startsWith(destRoot.canonicalPath + File.separator)`.
- **No Unverified Hardware Claims (Phase 4 Deferred Matrix):** The following require real non-rooted Android device testing in Phase 4 and must NOT be claimed verified by CI alone:
  - Patched `327` cold-boot through `ErisApplication` → `liberis.so` → `il2cpp_init` → in-game rendering.
  - Cross-app `MANAGE_EXTERNAL_STORAGE` write by `dev.imaterial.cornelia.eris` into `Android/media/jp.co.cygames.princessconnectredive/Eris/translations/` followed by game read (including pre-first-launch creation and Android 15/16/17 devices).
  - Shizuku & Android `PackageInstaller` multi-split install UX and upgrade-over-previous-version continuity.

---

## 8. Owner Sign-Off Checklist (Before Starting Phase 3A Implementation)

1. **Approve Phase 3A / Phase 3B two-milestone split** (Phase 3A delivers shared `patcher-core` + `game-bridge` + `senbei-bridge` + Path 1 `patcher-cli` + `patcher-ci.yml` + real `327` unpack/`libil2cpp.so` `.dynsym` smoke gate first; Phase 3B delivers Path 2 Compose Android app `dev.imaterial.cornelia.eris`).
2. **Confirm dropping `senbei-io` / `restore-metadata`** (empirically absent in stock `327` Priconne JP).
3. **Confirm default storage & alignment policies:** `MANAGE_EXTERNAL_STORAGE` → `Android/media/` primary (+ Phase 3B opt-in scoped `ErisDocumentsProvider` escape hatch), `extractNativeLibs="true"` preserved, modified `.so`s `STORED` + 16 KB aligned inside APK, outer `.xapk` `DEFLATED` in Path 1 CLI.
