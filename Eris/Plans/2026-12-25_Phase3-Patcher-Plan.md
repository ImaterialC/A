# Implementation Plan — Project Eris Phase 3 (Shared Patching Core, Path 1 Private CLI Builder, Path 2 Android App & Patcher CI)

- **Revision:** **Rev 3 (Battle-Hardened Execution Blueprint)** (2026-12-25 — Second-pass red-team hardening over Rev 2 `93ccf3b` & Rev 1 `3c9684d`; resolves 22 empirical blockers across stock `Apk/` `327`, `runtime/`, `compiler/`, `Archive/HachiDroid-main/`, Windows CLI, Android 14–17, Shizuku, GitHub CGNAT, and `ubuntu-latest` CI)
- **Target Repository / Baseline:** `ImaterialC/Eris` (`main` @ `9602ab9173f6daa53f75d0dd164f58bad5df07af` — Phase 1 `runtime/` + Phase 2 `compiler/` & Pack Spec merged and green)
- **Governance & Contracts:**
  - `docs/architecture/adr-001-core-decisions.md` (`dev.imaterial.cornelia.eris`, Path 1 & Path 2 Priority 1, Path 3 Zygisk deferred, clean-sheet Priconne-only)
  - `docs/architecture/runtime-design.md` & `runtime/src/android/entry.cpp` (`ErisBootstrap` zero-race JNI contract, `liberis.so` 16 KB ELF, `Il2CppApi` 6 required / 22 optional symbols)
  - `docs/research/apk-327-inventory.md` (`12.9.7` / `327` split inventory, XAPK with no `manifest.json`, `lib__1b40__.so` stub)
  - `docs/specs/translation-pack-format.md` & `docs/specs/eris-pack.schema.json` (Schema v1 multi-repo pack discovery, tiered SHA-256 verification, `pack-checksums.<tier>.json` stale-file pruning)
- **Frozen Reference (READ-ONLY):** `Archive/HachiDroid-main/` (audited in `ImaterialC/A@4641e4ec` `Eris/Reports/2026-12-22_Audit-Android-Patcher.md`), `Apk/` (`12.9.7` / `327` reference splits & XAPK)

---

## 1. Consolidated Red-Team Audit Ledger (Pass 1 + Pass 2 Blockers Neutralized)

Every item below was verified empirically against stock `Apk/` `327`, `runtime/`, `compiler/`, `Archive/HachiDroid-main/`, or Android/Gradle/Rust platform specs before finalizing Rev 3:

### 1.1 Pass 1 Findings (Rev 1 → Rev 2)

| # | Area | Trap Found | Locked Mitigation |
| :--- | :--- | :--- | :--- |
| **1** | **`ErisApplication` Inheritance** | Rev 1 proposed extending stock `android:name` (`util001.notification.ErrApplication` → `EntryApplication` → `util001.framework.load.<clinit>` → `System.loadLibrary("__1b40__")`), causing an instant `UnsatisfiedLinkError`. | **`ErisApplication` extends `android.app.Application` directly** and reflectively sets `EntryApplication.mContext = this` (`EntryApplication.<clinit>` verified empty). |
| **2** | **`global-metadata.dat` / `senbei-io`** | Stock `327` has **no `global-metadata.dat`** (Umamusume Global-only). | **Drop `senbei-io` & `restore-metadata`** from `senbei-bridge`. Depend solely on pure-Rust `senbei-engine` (`is-protected` + `unpack`), removing 10+ unneeded transitive crates. |
| **3** | **`extractNativeLibs` vs Runtime** | `runtime/src/il2cpp/il2cpp_api.cpp:74` skips ELF `.dynsym`/`.symtab` fallback when `dlpi_name` contains `"!/"` (`extractNativeLibs="false"`). | **Preserve stock `extractNativeLibs="true"`**, write modified `.so`s **`STORED` + 16 KB (`0x4000`) aligned** inside APK (fast ~2–5 s mobile repacking), and **`DEFLATE` the outer `.xapk`** in Path 1 CLI (~140–160 MB wire size). |
| **4** | **`libsenbei_jni.so` 16 KB Crash** | HachiDroid links `libsenbei_jni.so` under NDK without `-Wl,-z,max-page-size=16384`; NDK r27c defaults to 4 KB pages → crash on 16 KB devices. | Pin `.cargo/config.toml` `-C link-arg=-Wl,-z,max-page-size=16384` + mandatory CI 16 KB ELF & `DT_NEEDED` gate on `libsenbei_jni.so`. |
| **5** | **ELF `PT_LOAD` Validator Bug** | HachiDroid's `NativeLibAlignment.kt` checks `maxLoadAlignment >= 16 KB`, missing mixed 4 KB + 16 KB segments. | `Elf16KbValidator` validates **every** `PT_LOAD` (`minLoadAlignment >= 16384`, matching `runtime/scripts/verify_elf_16kb.py`). |
| **6** | **Game Manifest Permission Bloat** | HachiDroid injects 6 permissions (`READ_MEDIA_*`, `MANAGE_EXTERNAL_STORAGE`) into the game and nags on launch. | **Zero added game permissions / zero startup dialogs.** Game owns its own `Android/media/<own_pkg>/` and `<filesDir>/Eris/` natively. |
| **7** | **Android 13–17 Pack Storage** | SAF `DocumentFile` is 10x–50x slower & fragile over 2,000+ pack files. | Primary: `MANAGE_EXTERNAL_STORAGE` on `dev.imaterial.cornelia.eris` → `Android/media/<pkg>/Eris/translations/`. Phase 3B opt-in escape hatch: `"Internal Storage Mode"` + scoped `ErisDocumentsProvider` (`<filesDir>/Eris` only) for Android 16 QPR2+/17 `vold` errors. |
| **8** | **Keystore, API 24 & Extra Splits** | HachiDroid uses legacy `BKS`, leaves `stamp-cert-sha256`, and omits passthrough split signing guidance. | Standard **`PKCS12` (`.p12`)** + `.jks` loading; strict `java.io.File` in `patcher-core` (API 24+ native); strip stale `META-INF/*.{SF,RSA,DSA,EC}`, `MANIFEST.MF`, `stamp-cert-sha256`; re-sign all passthrough splits with the same v2/v3 key. |
| **9** | **Phase 3A → Phase 3B Split** | Single monolithic PR across 4 toolchains delays the real `327` unpack + `.dynsym` + sideload gate. | Split into **Phase 3A** (core + Senbei + CLI + CI + real `327` gate) and **Phase 3B** (`app/` Compose M3 + installers + Pack Manager UI). |

### 1.2 Pass 2 Deep Red-Team Blockers (Rev 2 → Rev 3)

| # | Blocker Discovered | Why It Would Have Broken CI or Devices | Locked Rev 3 Fix |
| :--- | :--- | :--- | :--- |
| **10** | **Windows `\` ZIP Entry Bug** | HachiDroid's `child.canonicalPath.substring(prefixLen)` emits backslash paths (`lib\arm64-v8a\liberis.so`) on Windows, producing uninstallable APKs from Path 1 CLI. | Normalize every ZIP entry name to POSIX `/` (`replace(File.separatorChar, '/')`) in `ApkRebuilder`, `ZipSafeExtractor`, `PackInstaller`, and `ChecksumPruner` + unit test. |
| **11** | **`resources.arsc` & `classes5.dex` `STORED` + 4-Byte Alignment** | Stock `327` targets API 36 with **422 `STORED` entries** (`resources.arsc`, `classes..classes4.dex`, `data.unity3d`, `.usm`, `.acb`, `.awb`). Android 11+ (`targetSdk >= 30`) **hard-rejects** compressed or non-4-byte-aligned `resources.arsc`, and new `classes5.dex` would default to `DEFLATED` if unlisted. | Preserve `Archive.STORED` for all stock `STORED` entries, explicitly force `Archive.STORED` + 4-byte alignment on `resources.arsc` and newly injected `classesN.dex`, force `STORED` + 16 KB alignment on modified `.so`s, and enforce both in `verify-apk`. |
| **12** | **GitHub REST API 60 req/hr CGNAT HTTP 403** | Calling `api.github.com/repos/.../releases/latest` hits the 60 req/hr unauthenticated IP cap constantly on mobile carrier CGNAT. | **Zero-API-quota direct redirect protocol:** fetch `https://github.com/<owner>/<repo>/releases/latest/download/eris-pack.json` directly via `OkHttp`, inspect the 302 redirect chain (`.../releases/download/<tag>/eris-pack.json`) to pin the exact tag base URL for tier ZIPs. Never hit `api.github.com` (optional Bearer token supported for private Phase 4 testing). |
| **13** | **3 `PackInstaller` Corruption Bugs** | (a) Switching from a repo with Textures to one without (or toggling Textures off) leaves ~350 MB of orphaned wrong-language PNGs in `translations/textures/`.<br>(b) Extracting `core.zip`'s embedded `eris-pack.json` overwrites the outer `eris-pack.json` mid-install, losing `tiers` hashes if killed.<br>(c) Truncating active `.unity3d`/`.png` files in-place while the game is running corrupts open mmaps. | (a) Prune all files from `pack-checksums.textures.json` (and remove it) whenever `pack.id` changes, `textures` is disabled, or `tiers.textures == null`.<br>(b) Skip extracting embedded `eris-pack.json` from `core.zip` (validate in memory only); write outer `eris-pack.json` atomically **last** (`*.tmp` → rename) alongside `installed-state.json`.<br>(c) Always extract to `<file>.eris.tmp` → atomic rename, and warn if game should be closed first. |
| **14** | **Shizuku `@hide` Reflection & `com.android.vending` UID Spoofing** | HachiDroid's `InstallerService.java` uses 228 lines of `@hide` reflection (`ServiceManager`, `IPackageInstaller`, `IIntentSender` stubs) and spoofs `installerPackageName="com.android.vending"` from `uid=2000` shell, risking `SecurityException` & API 36/37 signature breaks. | **Zero-reflection Shizuku UserService (~50 LOC):** inside the shell-UID UserService, stream `ParcelFileDescriptor` inputs directly into official `cmd package install-create -r -i com.android.shell` → `cmd package install-write -S <size> <sessionId> <name> -` → `cmd package install-commit <sessionId>` (with `install-abandon` on error). Zero `@hide` stubs, zero temp files in `/data/local/tmp`, zero UID spoofing! |
| **15** | **Gradle 9 / AGP 9 Multi-Module Traps** | (a) Legacy `com.github.johnrengelman.shadow` crashes on Gradle 9.<br>(b) Applying `org.jetbrains.kotlin.android` in `:app` conflicts with AGP 9 built-in Kotlin.<br>(c) Hand-crafting `gradle-wrapper.jar` without local Gradle fails wrapper validation. | (a) Pin **`com.gradleup.shadow` (`9.x`)**.<br>(b) `:app` uses AGP 9 built-in Kotlin (no `kotlin-android`); `:patcher-core`/`:patcher-cli` use `org.jetbrains.kotlin.jvm` pinned to the matching Kotlin version.<br>(c) Commit `gradle/wrapper/gradle-wrapper.properties` (`9.6.0`) and use `gradle/actions/setup-gradle@v4` (`gradle-version: 9.6.0`) in CI (no fake wrapper JAR); enforce Configuration Cache-safe closures. |
| **16** | **Android 14–16 Lifecycle & Signature-Conflict UX** | (a) Implicit `FLAG_MUTABLE` `PendingIntent` throws `IllegalArgumentException` on API 34+; hardcoded `requestCode = 0` collides across sessions.<br>(b) Android 15+ crashes `dataSync` FGS if `onTimeout()` is not implemented.<br>(c) Installing patched Priconne over Play Store Priconne always fails with `INSTALL_FAILED_UPDATE_INCOMPATIBLE` after wasting minutes staging 350 MB. | (a) Explicit `Intent(context, PackageInstallerStatusReceiver::class.java)`, unique `requestCode = sessionId`, session-ID-keyed `CompletableDeferred` map.<br>(b) Implement `PatchingService.onTimeout(startId, fgsType)` to abort/cleanup + `stopSelf()`.<br>(c) **Pre-install certificate check** (`GET_SIGNING_CERTIFICATES` vs Eris keystore cert) warning the user to link Cygames ID & uninstall stock Play Store copy *before* staging! |
| **17** | **Multi-Process `ErisApplication` Log Race** | Stock `327` includes `multiprocess=true` providers & 14 services; any secondary process loading `liberis.so` triggers `OpenWithRotation` (`logger.cpp:44`), clobbering `eris.log` → `eris.prev.log`. | Guard `ErisApplication.attachBaseContext()` with main-process check (`Application.getProcessName()` on API 28+, `/proc/self/cmdline` on API 24–27): only bootstrap `liberis.so` when `processName == base.getPackageName()`. |
| **18** | **Linux CI PKZIP `.z01/.z02/.zip` Reassembly Failure** | Empirically verified `Apk/*.z01` begins with `PK\x07\x08` (multi-disk PKZIP). `unzip` and Ubuntu `p7zip` `7z x` **fail** directly on split PKZIPs! | Use preinstalled Info-ZIP **`zip -s 0 Apk/jp.co.cygames.princessconnectredive-327.zip --out /tmp/stock-327-combined.zip && unzip -o /tmp/stock-327-combined.zip -d /tmp/stock-327`** (reassembles the full stock `.xapk` AND verifies its exact SHA-256 `f3069e8c...` + tests our no-`manifest.json` XAPK detector end-to-end!). |
| **19** | **JVM/Mobile OOM Streaming Invariant** | Calling `readBytes()` on a 310 MB `libil2cpp.so` or 350 MB APK exhausts Android's Dalvik heap (`OutOfMemoryError`). | Mandate pure streaming (`64–256 KB` buffers / `FileInputSource` / `RandomAccessFile` `<= 64 KB` header probe in `Elf16KbValidator`), zero `readBytes()` on binaries/archives, and `android:largeHeap="true"` on `:app`. |
| **20** | **3-Way Cross-Phase CI Contract Parity** | Phase 2 compiler, Phase 3 `PackInstaller`, and Phase 1 C++ `TranslationStore` could silently drift on `pack-checksums` or manifest fields. | Add a real **3-way CI test** in Phase 3A: `python3 -m eris_compiler.contract_fixture` → `eris-patcher-cli.jar install-pack` (install + upgrade/prune + textures-off cleanup) → Phase 1 C++ `test_translation_store`! |
| **21** | **Upstream `Tenshou170/Senbei` Availability Risk** | CI fetches `github.com/Tenshou170/Senbei@899badab` directly; if upstream goes private/DMCA'd, Senbei builds break. | Commit `Cargo.lock` + CI `~/.cargo/git` cache, keep `-PerisIncludeSenbei=false` + `--override-libil2cpp/--override-libnative` continuously CI-tested, and document optional private mirror fork under `ImaterialC`. |
| **22** | **`libsigner.so` / Play Integrity Honest Threat Model** | Stock `327` ships `libsigner.so` (`1.3 MB`) and `integrity.properties`. While HachiDroid leaves `libsigner.so` untouched and re-signs cleanly, stock `12.9.7` runtime acceptance is **not provable in CI**. | Explicitly flag `libsigner.so` / server-side signature checks as `UNVERIFIED` until Phase 4 hardware run; shipping Phase 3A first lets the owner test a real Path 1 `327` build immediately before investing in Phase 3B UI. |

---

## 2. Empirical Stock `12.9.7` (`327`) & Runtime Inventory

Verified directly from `Apk/jp.co.cygames.princessconnectredive-327-*.apk` and `runtime/src/`:

### 2.1 Stock Base Split (`42,191,036` B, 704 entries, 422 `STORED`)
- **Manifest:** `package="jp.co.cygames.princessconnectredive"`, `versionCode="327"`, `versionName="12.9.7"`, `minSdkVersion="24"`, `targetSdkVersion="36"`, `compileSdkVersion="36"`, `requiredSplitTypes="base__abi"`, `<application android:name="util001.notification.ErrApplication" android:extractNativeLibs="true" android:allowBackup="false" android:requestLegacyExternalStorage="true" android:appComponentFactory="androidx.core.app.CoreComponentFactory">`.
- **DEX Chain:**
  ```text
  android.app.Application
    └── jp.co.cygames.princessconnectredive.EntryApplication   (classes4.dex; public static Context mContext; empty <clinit>)
          └── attachBaseContext() -> util001.framework.load.entry() -> <clinit> -> System.loadLibrary("__1b40__")
          └── util001.notification.ErrApplication              (classes3.dex; stock android:name)
  ```
- **Entries:** `classes.dex..classes4.dex` (`STORED`), `resources.arsc` (`STORED`, 520 KB), `assets/bin/Data/data.unity3d` (`STORED`, Unity `6000.0.75f1`), `assets/1b40/data1.dat` (`STORED`, inert once shell bypassed), `stamp-cert-sha256` (strip before re-signing). **No `global-metadata.dat`, no `lib/`.**

### 2.2 Stock ARM64 Config Split (`121,603,163` B, 15 entries)
- **Manifest:** `split="config.arm64_v8a"`, `splitTypes="base__abi"`, `<application android:hasCode="false" android:extractNativeLibs="true">`.
- **Native Libs (`lib/arm64-v8a/`, all `DEFLATED`, ELF64 AArch64, all `PT_LOAD >= 0x4000`):**
  - Unpack/replace: `libil2cpp.so` (309.8 MB, `0x4000` x4), `libnative.so` (4.7 MB, `0x4000` x3).
  - Delete stub: `lib__1b40__.so` (1.67 MB, `0x10000` x2).
  - Inject: `liberis.so` (`arm64-v8a`, `0x4000` CI-gated).
  - Leave untouched: `libunity.so`, `libmain.so`, `libsigner.so`, `libcri_ware_unity.so`, `libFirebaseCppApp-12_10_1.so`, `libFirebaseCppAuth.so`, `libFirebaseCppMessaging.so`.
  - Strip before re-signing: `stamp-cert-sha256`, `META-INF/BNDLTOOL.{SF,RSA}`, `META-INF/MANIFEST.MF`.
  - **No `x86_64` or `armeabi-v7a` splits exist.**

### 2.3 Exact Priconne JP Mutation Matrix

| Input Split | Mutations Applied | Compression / Alignment |
| :--- | :--- | :--- |
| **Base Split** (`classes.dex`, no `split`) | Verify `package == jp.co.cygames.princessconnectredive` (unless test override); set `android:name` → `dev.imaterial.cornelia.eris.bridge.ErisApplication`; inject `eris-bridge.dex` as next `classesN.dex` (`classes5.dex` on `327`, idempotent); delete any `lib/**/lib__<hex>__.so` stubs; *(Phase 3B opt-in Internal Mode only)* add `assets/eris_internal_storage` + scoped `ErisDocumentsProvider`; strip `stamp-cert-sha256` & stale `META-INF/*.{SF,RSA,DSA,EC,MANIFEST.MF}`; sign v2+v3. | Preserve all stock `STORED` entries; force `STORED` + 4-byte alignment on `resources.arsc` & injected `classesN.dex`. |
| **ARM64 Config Split** (`lib/arm64-v8a/`) | Delete all `lib__[0-9a-fA-F]+__.so`; restore `libil2cpp.so` & `libnative.so` via override or `LibraryUnpacker` (accept already-unpacked as-is); inject `liberis.so`; run `Elf16KbValidator` on all 3 written `.so`s; strip `stamp-cert-sha256` & stale `META-INF/`; sign with **identical** v2+v3 key. | Preserve `extractNativeLibs="true"`; force modified `.so`s `STORED` + **16 KB (`16384`)** ZIP-aligned; keep untouched `.so`s as-is. |
| **Merged / Universal APK** | Run Base + ARM64 mutations in one pass; sign v2+v3. | Same rules combined. |
| **Passthrough Extra Splits** (`config.ja.apk`, etc.) | Strip `stamp-cert-sha256` & stale `META-INF/`; re-sign with **identical** v2+v3 key. | Preserve original entry methods & alignments. |

---

## 3. Locked Technical Designs

### 3.1 Zero-Race Main-Process `ErisApplication` (`patcher/game-bridge/`)
```java
package dev.imaterial.cornelia.eris.bridge;

import android.app.Application;
import android.content.Context;
import android.os.Build;
import android.util.Log;
import java.io.File;
import java.io.FileInputStream;
import java.io.InputStream;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;

public class ErisApplication extends Application {
    private static final String TAG = "ErisApplication";
    private static final String INTERNAL_MODE_ASSET = "eris_internal_storage";

    @Override
    protected void attachBaseContext(Context base) {
        super.attachBaseContext(base);

        // 1. Preserve EntryApplication.mContext safely (EntryApplication.<clinit> is empty;
        //    never invoke EntryApplication.attachBaseContext() which loads lib__<hash>__.so).
        try {
            Class<?> entryCls = Class.forName("jp.co.cygames.princessconnectredive.EntryApplication");
            Field mContext = entryCls.getField("mContext");
            mContext.set(null, this);
        } catch (Throwable t) {
            Log.w(TAG, "EntryApplication.mContext reflection skipped: " + t.getMessage());
        }

        // 2. Main-process guard: never load liberis.so or rotate eris.log in helper processes.
        if (!isMainProcess(base)) {
            Log.i(TAG, "Skipping liberis.so in secondary process");
            return;
        }

        // 3. Populate ErisBootstrap paths BEFORE System.loadLibrary("eris") (zero-race JNI_OnLoad).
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

        try {
            System.loadLibrary("eris");
            Log.i(TAG, "liberis.so loaded (primary=" + ErisBootstrap.sPrimaryDir + ")");
        } catch (Throwable t) {
            Log.e(TAG, "Failed to load liberis.so", t);
        }
    }

    private static boolean isMainProcess(Context base) {
        String pkg = base.getPackageName();
        String proc = null;
        if (Build.VERSION.SDK_INT >= 28) {
            proc = Application.getProcessName();
        } else {
            try (FileInputStream fis = new FileInputStream("/proc/self/cmdline")) {
                byte[] buf = new byte[256];
                int n = fis.read(buf);
                if (n > 0) {
                    int end = 0;
                    while (end < n && buf[end] != 0) end++;
                    proc = new String(buf, 0, end, StandardCharsets.UTF_8);
                }
            } catch (Throwable ignored) {}
        }
        return proc == null || proc.isEmpty() || proc.equals(pkg);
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

### 3.2 Zero-API-Quota Multi-Repo Pack Discovery & Atomic Installer (`patcher-core/pack/`)
- **Discovery (zero `api.github.com` rate-limit risk):**
  1. Normalize repo URL (`https://github.com/<owner>/<repo>` or `<owner>/<repo>`) → `https://github.com/<owner>/<repo>/releases/latest/download/eris-pack.json`.
  2. Fetch via `OkHttp` following redirects; capture the resolved tag URL from `response.priorResponse` chain (e.g., `https://github.com/<owner>/<repo>/releases/download/<tag>/`) so tier archives (`tiers.core.archive`, `tiers.textures.archive`) resolve deterministically against the exact release tag even if a new release lands mid-download!
  3. Support optional Bearer token (for private Phase 4 repos) and direct `eris-pack.json` URLs.
- **Atomic Install & Prune State Machine:**
  1. Validate `schema_version == 1`, `min_runtime_version <= activeRuntimeVersion`, and `target_game.package`.
  2. Read local `installed-state.json` (if present). Compare `pack.id`, `tiers.core.sha256`, and `tiers.textures.sha256`.
  3. Download changed tiers to `<workDir>/<archive>.part` verifying streaming byte count and SHA-256 against outer `eris-pack.json`.
  4. **Orphan Texture Cleanup:** If `pack.id` changed, OR user disabled Textures, OR `tiers.textures == null` while a prior `pack-checksums.textures.json` exists → delete every tracked path in `pack-checksums.textures.json` (with ZIP-Slip canonical-path guard) and remove `pack-checksums.textures.json`.
  5. **Per-Tier Extraction:** Validate every ZIP entry path against ZIP Slip; validate `pack-checksums.<tier>.json` inside the ZIP (and verify embedded `eris-pack.json` in `core.zip` **in memory without overwriting outer `eris-pack.json` on disk**); extract each file to `<dest>.eris.tmp` → atomic rename; verify extracted SHA-256 against new `pack-checksums.<tier>.json`; prune files present in old `pack-checksums.<tier>.json` but absent in new; atomically replace `pack-checksums.<tier>.json`.
  6. **Atomic Commit Marker:** Write outer `eris-pack.json.tmp` → rename to `eris-pack.json`, then atomically write `installed-state.json`.

### 3.3 Zero-Reflection Shizuku Installer (`patcher/app/`, Phase 3B)
Inside Shizuku's `UserService` (`uid = 2000` shell, bound via AIDL `IInstallerService.installFromFds(List<ParcelFileDescriptor> fds, List<String> names, long[] sizes)`):
1. `cmd package install-create -r -i com.android.shell` → parse `sessionId` (`Success: created install session [<id>]`).
2. For each split `(pfd, name, size)`: spawn `cmd package install-write -S <size> <sessionId> <safeName> -`, stream `ParcelFileDescriptor.AutoCloseInputStream(pfd)` directly into `process.outputStream` with a 64 KB buffer, wait for exit code `0`.
3. `cmd package install-commit <sessionId>` (timeout 300 s); on any error, run `cmd package install-abandon <sessionId>` and return stderr/stdout message verbatim.
- Eliminates 228 lines of `@hide` reflection (`ServiceManager`, `IPackageInstaller`, `IIntentSender` stubs) and eliminates `com.android.vending` UID spoofing `SecurityException` on Android 15/16.

### 3.4 Toolchain Pins & CI (`ubuntu-latest`)

| Tool / Library | Pin | Notes |
| :--- | :--- | :--- |
| **JDK** | **21 LTS (Temurin)** | `actions/setup-java@v4` |
| **Gradle** | **`9.6.0`** | `gradle/wrapper/gradle-wrapper.properties` + `gradle/actions/setup-gradle@v4` (`gradle-version: 9.6.0`) |
| **AGP (Phase 3B)** | **`9.5.3`** *(or `9.4.1`)* | Built-in Kotlin in `:app` (do NOT apply `org.jetbrains.kotlin.android`); `:patcher-core`/`:patcher-cli` use `org.jetbrains.kotlin.jvm` |
| **Shadow Plugin** | **`com.gradleup.shadow` (`9.x`)** | Replaces Gradle-9-incompatible `johnrengelman.shadow` |
| **Android SDK** | **`compileSdk = 36`**, **`targetSdk = 36`**, **`minSdk = 24`**, **`build-tools;36.0.0`** | Provisioned explicitly via `sdkmanager` in CI; avoids `android-37` preview churn |
| **NDK** | **`r27c`** (`nttld/setup-ndk@v1`) | Matches `runtime-ci.yml` |
| **Rust (`senbei-bridge`)** | **Rust stable (`>= 1.85`)** + `aarch64-linux-android` + **`-C link-arg=-Wl,-z,max-page-size=16384`** | Pure-Rust `senbei-engine` only; NDK r27c `aarch64-linux-android24-clang` linker |
| **Core JVM Libs** | `io.github.reandroid:ARSCLib:1.3.1`, `com.android.tools.build:apksig` (matching AGP), `org.bouncycastle:{bcprov,bcpkix}-jdk18on`, `kotlinx-serialization-json`, `OkHttp 4.12.x`, `JUnit 5` | Pure streaming `java.io.File` (API 24+ native, no `Gson` R8 reflection pitfalls, no `zip4j` needed) |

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
│   ├── libs.versions.toml
│   └── wrapper/gradle-wrapper.properties
├── game-bridge/                      # [Phase 3A] Java -> javac + d8 (android-36 / 36.0.0) -> eris-bridge.dex
│   └── src/main/java/dev/imaterial/cornelia/eris/bridge/
│       ├── ErisBootstrap.java
│       ├── ErisApplication.java      # Main-process guard, EntryApplication.mContext reflection, zero-race loadLibrary("eris")
│       └── ErisDocumentsProvider.java # [Phase 3B] Scoped strictly to <filesDir>/Eris
├── senbei-bridge/                    # [Phase 3A] Isolated Rust crate (AGPL-3.0-only LICENSE + NOTICE)
│   ├── Cargo.toml / Cargo.lock       # Pins Tenshou170/Senbei@899badab (`senbei-engine` ONLY)
│   ├── .cargo/config.toml            # aarch64-linux-android: -C link-arg=-Wl,-z,max-page-size=16384
│   ├── LICENSE / NOTICE
│   └── src/{unpack.rs,lib.rs,main.rs}
├── patcher-core/                     # [Phase 3A] Pure-JVM Kotlin (java.io.File streaming only)
│   └── src/main/kotlin/dev/imaterial/cornelia/eris/core/
│       ├── apk/{InputSplitDetector,Elf16KbValidator,ZipSafeExtractor,ApkRebuilder,ApkSigningService}.kt
│       ├── manifest/PriconneManifestPatcher.kt
│       ├── dex/DexInjector.kt
│       ├── unpack/{LibraryUnpacker,ProcessSenbeiUnpacker,PreUnpackedOverrideUnpacker}.kt
│       ├── pipeline/ErisPatchPipeline.kt
│       └── pack/{PackManifest,GitHubReleaseClient,TierDownloader,ChecksumPruner,PackInstaller}.kt
├── patcher-cli/                      # [Phase 3A] Path 1 CLI shadow JAR (com.gradleup.shadow 9.x)
│   └── src/main/kotlin/dev/imaterial/cornelia/eris/cli/{Main,Il2CppSymbolAuditor}.kt
└── app/                              # [Phase 3B] Path 2 Android App (dev.imaterial.cornelia.eris, largeHeap=true)
    ├── build.gradle.kts              # -PerisIncludeSenbei=true|false, bundles liberis.so asset
    └── src/main/
        ├── AndroidManifest.xml       # Priconne <queries>, MANAGE_EXTERNAL_STORAGE, REQUEST_INSTALL_PACKAGES, ShizukuProvider, FileProvider, dataSync FGS
        ├── aidl/dev/imaterial/cornelia/eris/installer/IInstallerService.aidl
        └── kotlin/dev/imaterial/cornelia/eris/
            ├── unpack/SenbeiNative.kt
            ├── installer/{ShizukuInstaller,ShizukuCmdService,SessionPackageInstaller,PackageInstallerStatusReceiver,SignaturePreflightCheck,XapkExporter}.kt
            ├── service/PatchingService.kt      # Implements onTimeout() for Android 15+ dataSync FGS
            ├── storage/StorageAccessManager.kt # MANAGE_EXTERNAL_STORAGE Android/media + opt-in SAF Internal Mode + local ZIP import
            └── ui/...                          # Material 3 Compose: Home, Patcher Studio, Translation Packs, Settings
.github/workflows/patcher-ci.yml      # [Phase 3A -> expanded in 3B]
```

---

## 5. Two-Milestone Execution Plan & CI Gates

### 5.1 Phase 3A — Core Engine, Senbei Bridge, Path 1 CLI & Real `327` Gate
- **Scope:** `patcher/game-bridge/`, `patcher/senbei-bridge/`, `patcher/patcher-core/` (patching + Pack Manager), `patcher/patcher-cli/`, `.github/workflows/patcher-ci.yml`.
- **CI Jobs on every PR (`patcher-ci.yml`):**
  1. `jvm-core-and-cli`: JDK 21 + Gradle 9.6.0 + `sdkmanager` (`platforms;android-36`, `build-tools;36.0.0`) → `:game-bridge:build`, `:patcher-core:test` (including synthetic APK/XAPK-without-`manifest.json`, Windows `\` normalization, `resources.arsc`/`classes5.dex` `STORED`+4-byte alignment, ELF 4 KB/16 KB mixed-segment rejection, ZIP Slip rejection, orphan texture cleanup, embedded-vs-outer `eris-pack.json` atomicity), `:patcher-cli:shadowJar`.
  2. `three-way-pack-contract`: Runs Phase 2 `python3 -m eris_compiler.contract_fixture` → Phase 3A `eris-patcher-cli.jar install-pack` (install + upgrade/prune + textures-off cleanup) → Phase 1 C++ `test_translation_store` (`ERIS_CONTRACT_FIXTURE_DIR=...`), proving Compiler → Patcher → Runtime parity in CI.
  3. `senbei-bridge-rust`: Rust stable + `aarch64-linux-android` + NDK r27c → `cargo test` → host `eris-senbei-cli` + Android `libsenbei_jni.so` → ELF 16 KB `PT_LOAD` (`>= 0x4000`) & `DT_NEEDED` whitelist gate (`{libc.so, libdl.so, libm.so, liblog.so}`).
  4. `build-runtime-arm64`: Builds `arm64-v8a` `liberis.so` (NDK r27c + `verify_elf_16kb.py`).
- **Private `workflow_dispatch` Real `327` Gate (`smoke-327`):**
  - Reassembles full stock XAPK via `zip -s 0 Apk/jp.co.cygames.princessconnectredive-327.zip --out /tmp/stock-327-combined.zip && unzip -o /tmp/stock-327-combined.zip -d /tmp/stock-327` and verifies exact SHA-256 `f3069e8c3c680cf7ba10b0c0e941182612677c343c7bb11ebabbc3d2e19b63cc`.
  - Runs `eris-patcher-cli.jar patch` (exercising real XAPK-without-`manifest.json` detection + Senbei unpack of `libil2cpp.so` & `libnative.so` + `liberis.so` injection + 16 KB alignment + v2/v3 signing).
  - Runs `eris-patcher-cli.jar verify-apk` + Android SDK `zipalign -c -P 16 -v 4` + `apksigner verify --verbose`.
  - Runs `eris-patcher-cli.jar audit-il2cpp-syms` on unpacked `libil2cpp.so`: hard-fails if any of the **6 required** `Il2CppApi` symbols (`il2cpp_domain_get`, `il2cpp_domain_assembly_open`, `il2cpp_assembly_get_image`, `il2cpp_class_from_name`, `il2cpp_class_get_method_from_name`, `il2cpp_string_new_utf16`) is missing; logs `il2cpp_init` + all **22 optional** symbols (`N/28` JSON artifact).
  - Optionally uploads private patched `.xapk` artifact (3-day retention, `upload_patched_xapk=true` input only) for immediate owner hardware validation!

### 5.2 Phase 3B — Path 2 Android App (`dev.imaterial.cornelia.eris`)
- **Scope:** `patcher/app/` (`dev.imaterial.cornelia.eris`, Material 3 Compose: Home/Status, Patcher Studio, Translation Packs Manager + local ZIP import, Settings), `SenbeiNative` JNI (`-PerisIncludeSenbei=true|false`), zero-reflection Shizuku `cmd package` UserService, `SessionPackageInstaller` + `SignaturePreflightCheck`, `XapkExporter`, `PatchingService` (`onTimeout()`), `StorageAccessManager` (`MANAGE_EXTERNAL_STORAGE` `Android/media/` + opt-in scoped `ErisDocumentsProvider`), and Android APK CI jobs (`assembleDebug`, `assembleRelease`, `-PerisIncludeSenbei=false` compile gate, `zipalign -c -P 16 -v 4`, `libsenbei_jni.so` 16 KB APK check).

---

## 6. Licensing, Security & Phase 4 Hardware Risk Matrix

- **Licensing:** `patcher/senbei-bridge/` is strictly isolated (`AGPL-3.0-only` `LICENSE` + `NOTICE`); `-PerisIncludeSenbei=false` produces an AGPL-free build. Zero HachiDroid code copied.
- **Secrets:** Path 1 CLI reads keystore passwords via env vars (`--ks-pass-env`, `--key-pass-env`), never CLI argv; Path 2 generates a per-install random password for its internal `.p12` keystore.
- **Explicitly `UNVERIFIED` Until Phase 4 Real-Device Testing:**
  1. Patched `327` cold boot (`ErisApplication` → `liberis.so` → `il2cpp_init`) and whether `libsigner.so` / Cygames servers enforce any new signature or Play Integrity checks on `12.9.7`.
  2. Cross-app `MANAGE_EXTERNAL_STORAGE` writes by `dev.imaterial.cornelia.eris` into `Android/media/jp.co.cygames.princessconnectredive/Eris/translations/` followed by game reads (including pre-first-launch creation and Android 15/16/17 devices).
  3. Zero-reflection Shizuku `cmd package install-*` streaming and Android `PackageInstaller` multi-split install/upgrade UX across OEM ROMs.

---

## 7. Owner Sign-Off Checklist (Before Starting Phase 3A Implementation)

1. **Approve Phase 3A → Phase 3B two-milestone execution** (with Phase 3A unlocking immediate real `327` unpack, 28-symbol `Il2CppApi` audit, 3-way pack contract test, and sideloadable Path 1 XAPK).
2. **Confirm dropping `senbei-io` / `restore-metadata`** (empirically absent in stock `327` Priconne JP).
3. **Confirm locked technical choices:** `MANAGE_EXTERNAL_STORAGE` → `Android/media/` primary (+ Phase 3B opt-in scoped `ErisDocumentsProvider`), direct `releases/latest/download/eris-pack.json` (zero `api.github.com` quota), zero-reflection Shizuku `cmd package` streaming, `extractNativeLibs="true"` + modified `.so` `STORED` 16 KB + CLI `DEFLATED` outer `.xapk`.
