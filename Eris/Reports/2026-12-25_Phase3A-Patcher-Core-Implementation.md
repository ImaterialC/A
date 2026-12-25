# Phase 3A Implementation Report — Shared Patcher Core, Game Bridge, Senbei Bridge, Path 1 CLI & Patcher CI

- **Date:** 2026-12-25
- **Plan Executed:** `Eris/Plans/2026-12-25_Phase3-Patcher-Plan.md` (Rev 3 @ `bc1841269bee682912890cbb6a778ac969dd6809`)
- **Repository / Branch:** `ImaterialC/Eris` (`feat/phase3a-patcher-core` @ `df3ab515af58d446d662ebc27034504ba009c59c`, based on `origin/main` `9602ab9173f6daa53f75d0dd164f58bad5df07af`)
- **Status:** Core Phase 3A implementation complete locally; Gradle/Cargo/NDK compilation and CI tests are **UNVERIFIED locally** (host workstation lacks JDK 21, Android SDK/NDK, and Rust/Cargo — ready to push & verify on `ubuntu-latest` GitHub Actions).

---

## [HANDOFF: READY FOR TESTING & CHORES]

### Changes
- **Gradle Multi-Module Root (`patcher/`):** `settings.gradle.kts`, `build.gradle.kts`, `gradle.properties`, `gradle/libs.versions.toml` (Kotlin `2.4.21`, `kotlinx-serialization 1.11.0`, `com.gradleup.shadow 9.3.1`, `ARSCLib 1.3.1`, `apksig 9.4.1`, `BouncyCastle 1.86`, `OkHttp 4.12.0`, `JUnit 5.11.4`), `gradle/wrapper/gradle-wrapper.properties` (`Gradle 9.6.0`), `.gitignore`.
- **Game Bridge DEX (`patcher/game-bridge/`):**
  - `ErisBootstrap.java` (`sPrimaryDir`, `sFallbackDir`, `nativeConfigurePaths`).
  - `ErisApplication.java` (extends `android.app.Application` directly — avoids deleted `lib__1b40__.so` crash; reflects `EntryApplication.mContext`; main-process guard via `Application.getProcessName()` / `/proc/self/cmdline`; zero-race path population before `System.loadLibrary("eris")`; `assets/eris_internal_storage` toggle; zero game-side `READ_MEDIA_*` permission prompts).
  - `build.gradle.kts` (Configuration-Cache-safe `javac` + `d8` against `android-36` / `build-tools;36.0.0`, stages `eris-bridge.dex` as classpath resource).
- **Isolated Rust Senbei Bridge (`patcher/senbei-bridge/`):**
  - `Cargo.toml` (`AGPL-3.0-only`, pins `Tenshou170/Senbei@899badab` `senbei-engine` only — dropped unused `senbei-io`; builds both `libsenbei_jni.so` `cdylib` and host `eris-senbei-cli` binary), `.cargo/config.toml` (`-C link-arg=-Wl,-z,max-page-size=16384`), `LICENSE`, `NOTICE`.
  - `src/unpack.rs`, `src/lib.rs` (Android JNI exports for `dev.imaterial.cornelia.eris.unpack.SenbeiNative`), `src/main.rs` (`is-protected`, `unpack` JSON CLI).
  - `scripts/verify_senbei_elf.py` (ELF64 AArch64, all `PT_LOAD >= 0x4000`, `DT_NEEDED` whitelist, exact 2 JNI exports gate).
- **Shared Pure-JVM Core (`patcher/patcher-core/`):**
  - APK/Manifest/DEX/Signing/Unpack: `ZipSafeExtractor.kt` (ZIP Slip guard + POSIX `/` normalization), `Elf16KbValidator.kt` (header-only `RandomAccessFile`, checks **all** `PT_LOAD >= 0x4000`), `InputSplitDetector.kt` (XAPK without `manifest.json`, splits, merged APK, stub regex), `PriconneManifestPatcher.kt` (`ARSCLib`), `DexInjector.kt` (idempotent next `classesN.dex`), `ApkRebuilder.kt` (strips stale `META-INF/*.{SF,RSA,DSA,EC,MANIFEST.MF}` & `stamp-cert-sha256`, preserves stock `STORED`, forces `resources.arsc`/`classesN.dex` `STORED` 4B & modified `.so` `STORED` 16 KB, Windows-safe POSIX paths), `ApkSigningService.kt` (`apksig` v2+v3, `PKCS12` + `.jks`), `LibraryUnpacker.kt` (`ProcessSenbeiUnpacker` + `UnavailableUnpacker`), `ErisPatchPipeline.kt` (`>= 1.2 GB` headroom check, sequential per-split cleanup, passthrough split re-signing, `DEFLATED` outer `.xapk`).
  - Schema v1 Multi-Repo Pack Manager (`pack/`): `PackManifest.kt`, `GitHubReleaseClient.kt` (zero-`api.github.com`-quota direct `releases/latest/download/eris-pack.json` redirect resolution), `TierDownloader.kt` (streaming size + SHA-256 verification), `ChecksumPruner.kt`, `PackInstaller.kt` (orphan texture cleanup on repo switch / textures-off, in-memory validation of embedded `eris-pack.json`, atomic `.eris.tmp` rename, outer `eris-pack.json` + `installed-state.json` committed last, local dir import).
  - Unit tests: `ApkCoreTest.kt`, `PackManagerTest.kt`.
- **Path 1 CLI (`patcher/patcher-cli/`):** `Main.kt` (`patch`, `verify-apk` with pure-JVM ZIP LFH data-offset alignment verifier, `audit-il2cpp-syms`, `install-pack`), `Il2CppSymbolAuditor.kt` (exact 6 required + 1 bootstrap + 22 optional `Il2CppApi` symbols from `runtime/src/il2cpp/il2cpp_api.cpp`).
- **CI Workflow (`.github/workflows/patcher-ci.yml`):** `jvm-core-and-cli`, `three-way-pack-contract` (Phase 2 `eris_compiler.contract_fixture` → Phase 3A `install-pack` → Phase 1 C++ `test_translation_store`), `senbei-bridge-rust` (+ 16 KB ELF gate), `build-runtime-arm64`, and `workflow_dispatch` `smoke-327` (`zip -s 0` stock `327` XAPK reassembly + SHA-256 check → real patch → `verify-apk` + `zipalign -c -P 16 -v 4` + `apksigner verify` + `audit-il2cpp-syms`).

### Verification Performed (Local Host)
- Verified Python bytecode syntax on `patcher/senbei-bridge/scripts/verify_senbei_elf.py`.
- Verified TOML parsing on `patcher/gradle/libs.versions.toml`, `patcher/senbei-bridge/Cargo.toml`, and `patcher/senbei-bridge/.cargo/config.toml`.
- Verified YAML parsing on `.github/workflows/patcher-ci.yml`.
- **Unverified locally (requires CI):** Gradle 9.6.0 / Kotlin / D8 compilation, JUnit 5 suite, Rust `cargo test` + `aarch64-linux-android` cross-build, 3-way contract test, and `workflow_dispatch` `smoke-327`.

### Test Focus
1. Push `feat/phase3a-patcher-core` and open PR to trigger `patcher-ci.yml` (`jvm-core-and-cli`, `three-way-pack-contract`, `senbei-bridge-rust`, `build-runtime-arm64`).
2. Check Gradle 9.6.0 + `ARSCLib 1.3.1` + `apksig 9.4.1` + `com.gradleup.shadow 9.3.1` compilation and `ApkCoreTest` / `PackManagerTest` pass.
3. Verify `libsenbei_jni.so` passes `verify_senbei_elf.py` (`PT_LOAD >= 0x4000`, `DT_NEEDED` whitelist, 2 JNI exports).
4. Run `workflow_dispatch` `smoke-327` (optionally with `upload_patched_xapk=true`) to validate real stock `327` Senbei unpack, `zipalign -c -P 16 -v 4`, `apksigner verify`, and all 6 required + N/28 `Il2CppApi` dynamic symbols on real unpacked `libil2cpp.so`.

### Remaining Chores
- Push `feat/phase3a-patcher-core`, run CI + `smoke-327`, fix any CI toolchain/API nits if surfaced, and commit `patcher/senbei-bridge/Cargo.lock` once generated by Cargo in CI.
- Hardware smoke test of Path 1 patched `327` XAPK (Phase 4 preview) and then proceed to **Phase 3B** (`patcher/app/` Compose Android app `dev.imaterial.cornelia.eris`).
