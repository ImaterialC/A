# Implementation Plan — Project Eris Phase 3 (Shared Patching Core, Path 1 Private CLI Builder, Path 2 Android App & Patcher CI)

- **Revision:** Rev 1 (2026-12-25 — Lead-authored baseline IP combining Paths 1 & 2 over one shared JVM patching core and dual unpacker support [integrated Senbei + external `.so` override]; open for Senior AI critique, expansion, and pushback before implementation)
- **Target Repository / Baseline:** `ImaterialC/Eris` (`main` @ `9602ab9173f6daa53f75d0dd164f58bad5df07af` — Phase 1 `runtime/` + Phase 2 `compiler/` & Pack Spec merged and green)
- **Governance & Contracts:**
  - `docs/architecture/adr-001-core-decisions.md` (`dev.imaterial.cornelia.eris`, Path 1 & Path 2 Priority 1, Path 3 Zygisk deferred, clean-sheet Priconne-only)
  - `docs/architecture/runtime-design.md` (`ErisBootstrap` zero-race JNI contract, `liberis.so` 16 KB ELF, Phase 3 `llvm-readelf --dyn-syms` pre-device gate)
  - `docs/research/apk-327-inventory.md` (`12.9.7` / `327` split inventory, XAPK with NO `manifest.json`, `lib__1b40__.so` stub, `DEFLATED` stock `.so` -> `STORED` 16 KB aligned rebuild)
  - `docs/specs/translation-pack-format.md` & `docs/specs/eris-pack.schema.json` (Schema v1 multi-repo pack discovery, tiered SHA-256 verification, `pack-checksums.<tier>.json` stale-file pruning)
- **Frozen Reference (READ-ONLY):** `Archive/HachiDroid-main/` (audited in `ImaterialC/A@4641e4ec` `Eris/Reports/2026-12-22_Audit-Android-Patcher.md`), `Apk/` (`12.9.7` / `327` reference splits & XAPK)

---

## 1. Goal & Scope

Build **Phase 3 of Project Eris** under `patcher/` and `.github/workflows/patcher-ci.yml`, serving **both Priority 1 Android delivery paths** from a single shared, clean-sheet, Priconne-only codebase (zero Umamusume/Tracen/Hachimi/UPE baggage):

1. **Shared Patching Core (`patcher/patcher-core/` + `patcher/game-bridge/`):** Pure-JVM Kotlin patching library + compiled-from-source `ErisApplication` / `ErisBootstrap` DEX that ingests stock Priconne JP APK splits or XAPK (with or without `manifest.json`), unpacks or accepts pre-unpacked `libil2cpp.so` & `libnative.so`, strips `lib__<hash>__.so` packer stubs, injects `ErisApplication` + `liberis.so`, aligns stored `.so` entries to **16 KB (`0x4000`)**, and signs with APK Signature Scheme v2/v3.
2. **Dual Unpacker Strategy (`patcher/senbei-bridge/` — Option A + Option B Combined):**
   - **Primary (1-Tap Built-In — Option A):** Clean-sheet Rust crate pinning `Tenshou170/Senbei` (`899badab75fd35a1d88602650bcf3c6ef4ba3460`), producing both Android `libsenbei_jni.so` (`arm64-v8a`, `x86_64`, 16 KB ELF aligned) for Path 2 and desktop/CI `eris-senbei-cli` for Path 1.
   - **Override / Fallback (Option B):** Both Path 1 CLI and Path 2 Android app accept optional user-supplied pre-unpacked `libil2cpp.so` / `libnative.so` overrides AND support conditional no-Senbei builds (`-PerisIncludeSenbei=false`) for AGPL-free variants or packer-update emergencies.
3. **Path 1 — Reproducible Private Patched APK/XAPK Builder (`patcher/patcher-cli/`):** Desktop/CI CLI using `patcher-core` + `eris-senbei-cli` + owner-supplied signing keystore to produce ready-to-install patched split APKs / XAPK for private distribution outside `ImaterialC/Eris` (plus an automated `llvm-readelf --dyn-syms` audit gate against unpacked `libil2cpp.so`).
4. **Path 2 — Clean-Sheet Priconne-Only Android App (`patcher/app/` → `dev.imaterial.cornelia.eris`):** Material 3 Jetpack Compose app combining:
   - **On-Device Game Patcher:** Select stock APK splits or XAPK -> 1-tap Senbei unpack (or optional pre-unpacked `.so` override) -> inject `ErisApplication` + `liberis.so` -> 16 KB align & v2/v3 sign -> install via **Shizuku**, **Android PackageInstaller**, or **Export Patched XAPK**.
   - **Multi-Repo Translation Pack Manager:** Configurable GitHub repository URL (`https://github.com/<owner>/<repo>`) implementing `docs/specs/translation-pack-format.md` §5 (`eris-pack.json` fetch -> `min_runtime_version` check -> independent `core` + optional `textures` tier SHA-256 download -> safe extraction into `<ErisDir>/translations/` -> stale-file pruning via `pack-checksums.<tier>.json` -> atomic manifest commit), **plus local ZIP/pack import** so Phase 4 can immediately test private CI pack artifacts before public release.
5. **Automated GitHub Actions Patcher CI (`.github/workflows/patcher-ci.yml`):** Pure-JVM unit tests, Rust `senbei-bridge` cross-build + 16 KB ELF check, Gradle APK + CLI JAR build, and an opt-in private `workflow_dispatch` Path 1 smoke check against stock `Apk/` `327` (verifying Senbei unpacking + `libil2cpp.so` `.dynsym` coverage for all 6 required `Il2CppApi` symbols without committing any game binary).

---

## 2. Verified Contracts & Critical Invariants

### 2.1 Zero-Race `ErisApplication` ↔ `liberis.so` Bridge (`runtime/src/android/entry.cpp`)
Verified directly in `runtime/src/android/entry.cpp`:
- `liberis.so`'s `JNI_OnLoad` looks up exact class `dev/imaterial/cornelia/eris/bridge/ErisBootstrap`, registers `nativeConfigurePaths(Ljava/lang/String;Ljava/lang/String;)V`, and synchronously reads two static `String` fields:
  - `ErisBootstrap.sPrimaryDir`
  - `ErisBootstrap.sFallbackDir`
- **Zero-race requirement:** `ErisApplication.attachBaseContext(Context base)` MUST compute the authoritative directories (`<externalMediaDir>/Eris` via `getExternalMediaDirs()` as `sPrimaryDir`, and `<externalFilesDir>/Eris` or `<filesDir>/Eris` as `sFallbackDir`), populate `ErisBootstrap.sPrimaryDir` and `ErisBootstrap.sFallbackDir` **BEFORE** calling `System.loadLibrary("eris")`.
- **Application inheritance:** `ErisApplication` must extend whatever stock `android:name` `Application` class Priconne JP declares (must be verified directly from `Apk/jp.co.cygames.princessconnectredive-327-42191036-1795783569.apk` `AndroidManifest.xml` during planning!).
- **Compiled from source (no opaque DEX blobs):** `patcher/game-bridge/` compiles Java sources (`ErisBootstrap.java`, `ErisApplication.java`, plus optional `ErisDocumentsProvider.java` if adopted) via `javac` + `d8` during Gradle build into `eris-bridge.dex` embedded as a resource in `patcher-core`.

### 2.2 Stock APK/XAPK Patching Invariants (`docs/research/apk-327-inventory.md`)
- **XAPK without `manifest.json`:** Verified stock `Apk/jp.co.cygames.princessconnectredive-327.xapk` has **no `manifest.json`**. Input detector must inspect nested `.apk` ZIP entries (parsing each APK's binary `AndroidManifest.xml` via `ARSCLib` to classify base split vs `config.arm64_v8a` split vs optional extra splits). Support `.xapk`, `.apks`, `.apkm`, and multi-file split `.apk` selection uniformly.
- **Packer stub removal & protected library restoration:**
  - Identify packer stubs matching `lib/<abi>/lib__[0-9a-fA-F]+__.so` (verified `lib__1b40__.so` in stock `327`) and remove them.
  - Detect protected libraries (`libil2cpp.so`, `libnative.so`) via `Senbei` (`is_protected_library`), restore via `Senbei` (or substitute user-provided pre-unpacked `.so` files), and verify ELF64 AArch64 headers before packaging.
  - Check whether `global-metadata.dat` exists or needs `restore_metadata` on Priconne JP `12.9.7` (verify directly against stock `Apk/` `327` during planning!).
- **16 KB ZIP Alignment & Signing:**
  - Inject `lib/arm64-v8a/liberis.so` (and `lib/x86_64/liberis.so` only if an `x86_64` config split exists).
  - Store all newly written/modified `.so` entries uncompressed (`STORED`) aligned to **16,384 bytes (`0x4000`)** inside the ZIP (note: stock `config.arm64_v8a` uses `DEFLATED` + `extractNativeLibs="true"`; verify whether keeping `extractNativeLibs="true"` or switching `.so` entries to `STORED` 16 KB-aligned works cleanly on Android 10–16 without bloating APK excessively or breaking Play/PackageInstaller verification!).
  - Re-sign all splits in the install set with the **same** v2/v3 signing key (`apksig`), using a clean Eris CN (`CN=Project Eris`) for generated local keys and supporting user/owner custom `.jks`/`.p12` keystores (essential for Path 1 private distribution so updates install smoothly over prior versions!).

### 2.3 Android 13–17 Storage & Pack Manager Contract (`docs/specs/translation-pack-format.md`)
- **Shared Storage Path:** Default active directory is `/sdcard/Android/media/jp.co.cygames.princessconnectredive/Eris/` (`translations/` inside). On Android 11–17, `Android/media/<pkg>/` is significantly friendlier than `Android/data/<pkg>/`, yet Android 13+ scoped storage still restricts cross-app writes from `dev.imaterial.cornelia.eris` into another app's `Android/media/jp.co.cygames.princessconnectredive/` directory unless handled properly!
- **Critical Architectural Risk to Evaluate in Review:** How should `dev.imaterial.cornelia.eris` reliably write extracted translation packs (`~15 MB` core + optional `~350 MB` textures) into Priconne JP's readable `Eris/translations/` directory on **non-rooted Android 13–17**?
  - Candidate mechanisms to compare critically:
    1. `MANAGE_EXTERNAL_STORAGE` (All Files Access) on `dev.imaterial.cornelia.eris` (simplest UX for a sideloaded GitHub app, directly writes `/sdcard/Android/media/jp.co.cygames.princessconnectredive/Eris/translations/`; check Android 13–17 restrictions on `Android/media/` vs `Android/data/`!).
    2. SAF `ACTION_OPEN_DOCUMENT_TREE` fallback + optional injected `ErisDocumentsProvider` inside the patched game (if `Android/media/` is ever restricted or internal files mode is chosen).
    3. Verify what permissions/flags the patched game (`jp.co.cygames.princessconnectredive`) itself needs to read `/sdcard/Android/media/jp.co.cygames.princessconnectredive/Eris/` (Android grants an app full read/write to its **own** `Android/media/<own_package>/` directory with zero runtime storage permissions!).

### 2.4 Licensing Hygiene (AGPL-3.0-only vs Clean-Sheet Core)
- `patcher/patcher-core/`, `patcher/patcher-cli/`, `patcher/game-bridge/`, and `patcher/app/` are 100% clean-sheet Eris code (zero copied HachiDroid code).
- `patcher/senbei-bridge/` depends on `Tenshou170/Senbei` (`AGPL-3.0-only`). Keep `senbei-bridge/` strictly isolated behind a clean `LibraryUnpacker` interface in `patcher-core` with explicit `LICENSE`/`NOTICE` provenance, and keep `-PerisIncludeSenbei=false` working so any distributed artifact's license obligations are crystal-clear.

---

## 3. Proposed Modular Structure (`patcher/`)

```text
patcher/
├── settings.gradle.kts               # Multi-module Gradle (JDK 21, AGP 8.7+ / 9.x stable, Kotlin 2.x)
├── build.gradle.kts
├── gradle/libs.versions.toml         # Clean dependency catalog (ARSCLib, apksig, Compose M3, Shizuku, OkHttp/HttpURLConnection, kotlinx.serialization)
├── game-bridge/                      # Pure Java sources compiled via javac + d8 -> eris-bridge.dex
│   └── src/main/java/dev/imaterial/cornelia/eris/bridge/
│       ├── ErisBootstrap.java        # sPrimaryDir, sFallbackDir, nativeConfigurePaths
│       └── ErisApplication.java      # Extends stock Application, populates dirs, System.loadLibrary("eris")
├── senbei-bridge/                    # Isolated Rust crate (AGPL-3.0-only NOTICE; pins Tenshou170/Senbei@899badab)
│   ├── Cargo.toml                    # Builds BOTH cdylib (`libsenbei_jni.so`) AND bin (`eris-senbei-cli`)
│   ├── Cargo.lock
│   └── src/
│       ├── lib.rs                    # JNI exports for dev.imaterial.cornelia.eris.unpack.SenbeiNative
│       └── main.rs                   # Host CLI: `is-protected`, `unpack`, `restore-metadata`
├── patcher-core/                     # Pure-JVM Kotlin library (shared 100% by Path 1 CLI & Path 2 Android App)
│   └── src/main/kotlin/dev/imaterial/cornelia/eris/core/
│       ├── apk/                      # InputSplitDetector (XAPK without manifest.json / APKS / splits), Zip16KbAligner, ApkSignerWrapper
│       ├── manifest/                 # Binary AndroidManifest.xml rewriter (ARSCLib: Application redirect, permissions, optional provider)
│       ├── dex/                      # DexMerger / next-classesN.dex injector for eris-bridge.dex
│       ├── unpack/                   # LibraryUnpacker interface (SenbeiProcessUnpacker, SenbeiJniUnpacker, PreUnpackedOverride)
│       ├── pipeline/                 # ErisPatchPipeline (orchestrates unpack -> strip stub -> inject liberis + DEX -> 16 KB align -> v2/v3 sign -> XAPK/splits)
│       └── pack/                     # Pure-JVM PackManifest (v1), GitHubReleaseClient, TierDownloader, ChecksumPruner, PackInstaller
├── patcher-cli/                      # Path 1: Reproducible desktop/CI CLI (shadow/fat JAR)
│   └── src/main/kotlin/dev/imaterial/cornelia/eris/cli/
│       └── Main.kt                   # `patch`, `verify-apk`, `audit-il2cpp-syms`
└── app/                              # Path 2: Clean-sheet Priconne-only Android App (dev.imaterial.cornelia.eris)
    ├── build.gradle.kts              # Conditional Cargo/NDK task for libsenbei_jni.so, bundles liberis.so asset
    └── src/main/
        ├── AndroidManifest.xml       # Priconne JP <queries>, Shizuku provider, FileProvider, storage perms
        └── kotlin/dev/imaterial/cornelia/eris/
            ├── MainActivity.kt
            ├── ui/                   # Material 3 Compose: Home/Status, Patcher screen, Translation Packs screen, Settings screen
            ├── installer/            # ShizukuInstaller, SessionPackageInstaller, XapkExporter
            └── storage/              # StorageAccessManager (Android/media + SAF fallback + local ZIP import)
.github/workflows/patcher-ci.yml      # JVM tests + Rust senbei-bridge + Android APK/CLI build + private Path 1 327 smoke gate
```

---

## 4. Open Technical Questions Specifically Inviting Senior AI Critique & Pushback

Before Phase 3 execution begins, please critically inspect `Apk/` (`327`), `Archive/HachiDroid-main/`, and `runtime/` to evaluate, refine, or push back on these points:

1. **Stock `12.9.7` (`327`) Base APK Inspection:**
   - What exact `android:name` `Application` class does stock `Apk/jp.co.cygames.princessconnectredive-327-42191036-1795783569.apk` declare (so `ErisApplication` extends the exact right superclass or handles missing/default `Application` cleanly)?
   - Does stock `327` have `assets/bin/Data/Managed/Metadata/global-metadata.dat` or is it embedded/handled differently by `Senbei` (`restore_metadata`)?
   - What exact APK/manifest mutations does `AstraeaApkPatcher.kt` perform that are genuinely required for Priconne JP (e.g., `extractNativeLibs`, `classesN.dex` vs `Application` redirect, `lib__*.so` removal, split signature consistency)?
2. **Android 13–17 Pack Installation Storage Path:**
   - Verify the cleanest, least-friction storage strategy for `dev.imaterial.cornelia.eris` to write `translations/` so patched `jp.co.cygames.princessconnectredive` reads it reliably on non-rooted Android 13–16/17 (`MANAGE_EXTERNAL_STORAGE` writing to `/sdcard/Android/media/jp.co.cygames.princessconnectredive/Eris/translations/` vs SAF vs injected `DocumentsProvider`).
3. **16 KB ZIP Alignment vs `extractNativeLibs="true"` Trade-Off:**
   - Stock `config.arm64_v8a` stores 309.8 MB `libil2cpp.so` `DEFLATED` (~121 MB APK). Switching `libil2cpp.so` to `STORED` (uncompressed, 16 KB aligned) grows the config split from ~121 MB to ~350 MB, whereas keeping `extractNativeLibs="true"` lets Android extract `.so` files onto disk (where `liberis.so`'s ELF `PT_LOAD` 16 KB alignment still satisfies Android 15+/16+!). Weigh whether `libil2cpp.so` should stay `DEFLATED` (with `extractNativeLibs="true"`) or be `STORED` 16 KB-aligned—verify how Android 15/16 enforces 16 KB ZIP alignment when `extractNativeLibs="true"` vs `"false"`!
4. **Gradle/AGP/Rust Toolchain Pinning in GitHub Actions (`ubuntu-latest`):**
   - Recommend stable, CI-reliable versions (avoiding bleeding-edge AGP `9.4.1` / SDK `37` preview flakiness from `HachiDroid`—e.g., AGP `8.7`–`8.9` + `compileSdk 35/36` + JDK `21` + NDK `r27c` + `cargo-ndk` or direct `rustc` linker config) and check whether `patcher-ci.yml` should build `liberis.so` inline or share a reusable workflow / artifact.
5. **Phase 3 Execution Split (Scope Discipline):**
   - Because Phase 3 spans Rust (`senbei-bridge`), shared JVM core + Path 1 CLI (`patcher-core`, `patcher-cli`, `game-bridge`), and Path 2 Compose Android app (`app/`), advise whether to execute Phase 3 as **one clean PR** or **two crisp milestones** (e.g., **Phase 3A:** `game-bridge` + `senbei-bridge` + `patcher-core` + `patcher-cli` + `patcher-ci.yml` + real `327` unpack & `libil2cpp.so` `.dynsym` verification gate; **Phase 3B:** `app/` Compose Android UI + Shizuku/PackageInstaller + Multi-Repo Pack Manager).
