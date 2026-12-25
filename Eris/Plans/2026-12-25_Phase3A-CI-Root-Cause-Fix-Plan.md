# Implementation Plan — Phase 3A Patcher CI Root-Cause Fix & Pre-`smoke-327` Hardening

- **Date:** 2026-12-25
- **Target Repo / Branch:** `ImaterialC/Eris` — PR #5 (`feat/phase3a-patcher-core`)
- **Baseline Commit:** `a6c755f` (Run `#8` / `51806804094`)

## Goal Description

Bring PR #5 (`feat/phase3a-patcher-core`) to **100% green** across all Patcher CI jobs (including `3-Way Pack Contract`) and eliminate every latent bug found during a full end-to-end audit of `patcher/` before triggering the `smoke-327` hardware/symbol gate.

### Current Verified State (`a6c755f`, Run `#8` / `51806804094`)

| Job | Status | Verified Result |
| :--- | :--- | :--- |
| `JVM Core, Game Bridge & Path 1 CLI` | **PASS** (`2m 33s`) | `:game-bridge:build`, 9/9 `:patcher-core:test`, `:patcher-cli:shadowJar` all passed (`eris-patcher-cli` 14.5 MB uploaded). |
| `Rust Senbei Bridge (Host CLI + Android arm64-v8a 16 KB)` | **PASS** (`1m 51s`) | Host tests, `eris-senbei-cli`, and 16 KB `libsenbei_jni.so` verified (`senbei-bridge` 855 KB uploaded). |
| `Build liberis.so (arm64-v8a, NDK r27c)` | **PASS** (`1m 44s`) | 16 KB `liberis-arm64-v8a.so` verified (`442 KB` uploaded). |
| `3-Way Pack Contract (Compiler -> PackInstaller -> C++ Runtime)` | **FAIL** (`24s`) | Failed at Step 7 (`Install fixture pack via Path 1 CLI PackInstaller`): `[ERROR] Missing eris-pack.json in /tmp/eris-contract-pack`. |
| `Real Stock 327 Unpack, Patch, 16 KB & Il2CppApi Symbol Gate` (`smoke-327`) | `skipped` | `workflow_dispatch`-only gate; audited end-to-end below. |

### Full Root-Cause Diagnosis

1. **Primary CI Failure (`patcher-ci.yml:87`):** `compiler/eris_compiler/contract_fixture.py` emits the compiled pack into `<out>/pack/` (`eris-pack.json`, `eris-pack-en-core.zip`, `eris-pack-en-textures.zip`, `build-report.json`) and an unpacked mirror into `<out>/unpacked/`. `.github/workflows/patcher-ci.yml` passed `--local-dir /tmp/eris-contract-pack` instead of `--local-dir /tmp/eris-contract-pack/pack`.
2. **Audit Findings (Latent Risks & Cleanliness):**
   - **`ErisPatchPipeline.kt:190-195` (Temp-dir leak):** `finally` skips `signedDir.deleteRecursively()` when `options.outputTarget.isDirectory`, even though `exportResult()` always copies the signed APKs out of `signedDir`.
   - **`Il2CppSymbolAuditor.kt:103-113` (Symbol visibility check):** Parses `readelf --dyn-syms -W` checking `bind` and `ndx`, without checking `vis == "DEFAULT"` (`parts[5]`).
   - **`ApkCoreTest.kt` (Post-signing 16 KB alignment assertion):** Does not assert that `lib/arm64-v8a/liberis.so` remains 16 KB (`16384`-byte) data-offset aligned inside `signed.apk` after `ApkSigningService.signApk()`.
   - **`PackInstaller.kt` (8 Kotlin 2.4 compiler warnings):** Unnecessary safe calls and always-true smart-cast checks.
   - **`.github/workflows/patcher-ci.yml` (Duplicate PR runs & deprecated action):** Every PR commit currently triggers two duplicate runs (`push` + `pull_request`), and `actions/setup-java@v4` emits deprecation annotations.

### Stock `327` Pre-`smoke-327` Binary Verification (Read-Only)

- `Apk/jp.co.cygames.princessconnectredive-327.zip` contains `jp.co.cygames.princessconnectredive-327.xapk`.
- Base APK `AndroidManifest.xml` verified: `package="jp.co.cygames.princessconnectredive"`, `versionName="12.9.7"`, `versionCode=327`, `minSdkVersion=24`, `targetSdkVersion=36`, `android:name="util001.notification.ErrApplication"`, `extractNativeLibs=true`, `appComponentFactory="androidx.core.app.CoreComponentFactory"`.
- Every stock `.so` inside `config.arm64_v8a` (`libil2cpp.so`, `libnative.so`, `libunity.so`, etc.) already has `PT_LOAD p_align = 0x4000` (16 KB).

---

## Proposed Changes

1. **`.github/workflows/patcher-ci.yml`**:
   - Fix `--local-dir /tmp/eris-contract-pack` → `--local-dir /tmp/eris-contract-pack/pack`.
   - Restrict `push` trigger to `branches: [main]` + add `concurrency` group to prevent duplicate PR runs.
   - Upgrade `actions/setup-java@v4` → `actions/setup-java@v5`.
2. **`patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/pipeline/ErisPatchPipeline.kt`**:
   - Always call `signedDir.deleteRecursively()` in `finally`.
3. **`patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/pack/PackInstaller.kt`**:
   - Clean up all 8 Kotlin 2.4 smart-cast compiler warnings (no behavioral change).
4. **`patcher/patcher-core/src/test/kotlin/dev/imaterial/cornelia/eris/core/ApkCoreTest.kt`**:
   - Assert 16 KB (`16384`-byte) LFH data-offset alignment of `lib/arm64-v8a/liberis.so` inside `signed.apk` after signing.
5. **`patcher/patcher-cli/src/main/kotlin/dev/imaterial/cornelia/eris/cli/Il2CppSymbolAuditor.kt`**:
   - Enforce `vis == "DEFAULT"` (`parts[5]`) in `parseExportedDynamicSymbols`.

## Out-of-Scope Follow-Up (Dedicated Next PR)

- Fix `compiler/` `master_jp.db` Git LFS pointer resolution (`media.githubusercontent.com` / SQLite magic validation) + plain-table SQLite schema support (`SELECT name FROM sqlite_master`, compatible with `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`) in a clean follow-up PR after PR #5 merges.

## Verification Plan

1. Push commit to `feat/phase3a-patcher-core` and confirm all 4 PR jobs in `Patcher CI` pass with 0 Kotlin compiler warnings.
2. Trigger `workflow_dispatch` on `feat/phase3a-patcher-core` to run `smoke-327` (`verify-apk`, `zipalign -c -P 16 -v 4`, `apksigner verify`, and `il2cpp-symbol-audit.json`).
