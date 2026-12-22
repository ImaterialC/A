# Eris Project — Lead Baseline Audit (Archive & Initial Repository State)

- **Project:** Eris (`https://github.com/ImaterialC/Eris`)
- **Type:** Baseline Audit Report
- **Author / Role:** Lead Web AI
- **Date (UTC):** 2026-12-22
- **Source Repo / Branch / Commit:** `ImaterialC/Eris` @ `main` (`2c7b2500c81605effb7c713ab72f8ffd67b3ba56`)
- **Reference Translation Repo:** `ImaterialC/PriconneRe-TL`

---

## 1. Executive Summary

`ImaterialC/Eris` currently contains a single initial commit (`2c7b2500c81605effb7c713ab72f8ffd67b3ba56`) holding one APK artifact (`Apk/`) and three archived reference codebases (`Archive/`) that together form a working end-to-end Android (and PC) localization pipeline for **Princess Connect! Re:Dive JP** (`jp.co.cygames.princessconnectredive`):

1. **`Archive/DaringTact-main/`** — Native C++ IL2CPP hook & localization runtime (`dxgi.dll` for Windows PC, `libdaringtact.so` for Android `arm64-v8a` / `x86_64`).
2. **`Archive/DaringTact-Tools-main/`** — Python offline asset/database dumper and `ImaterialC/PriconneRe-TL` translation matcher that builds native JSON/texture/subtitle packs for the runtime.
3. **`Archive/HachiDroid-main/`** — Kotlin/Jetpack Compose Android patcher & mod manager with an embedded Rust JNI bridge (`senbei-jni`) to unpack Priconne's encrypted native libraries on-device, remove the packer shell, inject the mod library, re-sign, and install/export.

No Eris-branded code, CI workflow, or root README exists yet.

---

## 2. Verified Architecture & Current Progress in `Archive/`

### A. Native Runtime (`Archive/DaringTact-main`) — MIT License
- **Android Build & Hooking:** Targets `arm64-v8a` and `x86_64` (`android-24`, C++17, `-Wl,-z,max-page-size=16384` for Android 15+/16 KB pages) using **Dobby** (`libdobby.a`). Entry points: `JNI_OnLoad` and `__attribute__((constructor))` spawning a worker that detects `libil2cpp.so` via `dlopen(..., RTLD_NOLOAD)` and hooks `il2cpp_init`.
- **Implemented Hook Subsystems (`src/hooks/`):**
  - `db_hook.cpp`: Maps 1,000 hashed SQLite tables (`v1_<sha256>` via `master_tables.inl`) and hooks `Sqlite3Plugin.Query` + `ObscuredString` for live hot-reload.
  - `ui_hook.cpp`: Hooks `Elements.ConstText::Name/Format` (17,406 `eTextId` mappings in `etext_ids.inl`), `UILabel`/`CustomUILabel` hierarchy path lookup (`ui_paths.json`), `UIFont` dynamic font sync, and `text_settings.json` layout overrides. Includes ARM64 AAPCS64 HFA `Vector3` ABI guards.
  - `story_hook.cpp`: Hooks `StoryManager`/`TutorialStoryManager::StartStory`, `StoryCommandPrint`, `StoryChoiceController`, and `StoryLogContainer::SetupLogData` (backlog). Supports in-memory script pre-translation, continuation merging, `{0}` player-name preservation, and BBCode/ruby/color tag handling.
  - `texture_hook.cpp` & `texture_mgr.cpp`: Replaces NGUI `UIAtlas` (PNG + UV JSON) and standalone `Texture2D`, with `HideFlags.HideAndDontSave` lifecycle protection and GPU-blit auto-dumping.
  - `bundle_hook.cpp` & `bundle_mgr.cpp`: Redirects `Cute.AssetManager`, bypasses Unity AssetBundle CRC32 (`crc = 0`), and redirects CRIWARE `.usm` movies / `.acb`/`.awb` audio.
  - `graphics_hook.cpp`: Unlocks 60 FPS in menus/stories while detecting `ViewManager::ChangeView -> VIEW_BATTLE (29)` to keep combat timing 100% native (explicitly avoids inline-hooking `set_targetFrameRate` on Android to prevent 4x battle speed desync).
- **Android Data Directories (`src/config.cpp`):**
  1. `/sdcard/Android/media/jp.co.cygames.princessconnectredive/DaringTact` (primary)
  2. `/sdcard/Android/data/jp.co.cygames.princessconnectredive/files/DaringTact` (fallback)
  3. `/data/data/jp.co.cygames.princessconnectredive/files/DaringTact` (internal fallback)
- **Verified Code Defect / Risk Observed:**
  - `CMakeLists.txt` omits `src/hooks/graphics_hook.cpp` from `SOURCES`, whereas `jni/Android.mk` includes it and `src/hooks/hooks.h` calls `GraphicsHook::Install()`. CMake Android builds will fail linking unless fixed.
  - `src/hooks/story_hook.cpp` and `src/hooks/db_hook.cpp` rely on obfuscated class/method names (`BEEMCBAGCAE` / `JNMONIALJPG`, `FOLKHKIMOIO`, etc.) and raw struct field offsets (`0x198`, `0x304`, `0x1A0`, etc.) that are sensitive to game client updates.
  - `tools/convert_bepinex.py` explicitly strips `PriconneRe-TL` team credits (`"Priconne TL Team"`, `"Cornelia"`, `"Shinkirou"`, `"Nonstopmop"`, `"Re:TL"`).

### B. Asset Dumper & Offline Matcher (`Archive/DaringTact-Tools-main`) — MIT License
- Extracts `master_jp.db` (auto-downloaded from `Expugn/priconne-database`), `consttext_consttext.unity3d`, story bytecode, `UIAtlas`, `Texture2D`, and movie subtitle bundles.
- `translators/retl_matcher.py` (3,813 lines, 171 KB) compiles `ImaterialC/PriconneRe-TL` dictionaries, regex rules (`r:`/`sr:`), and `RedirectedResources/storydata_*.unity3d` offline into native DaringTact translation packs (`master.json`, `const_text.json`, `stories/`, `movies/`, `ui_paths.json`, `text_settings.json`, `version.json`).
- Includes `--push-tl-repo` targeting an external `DaringTact-tl` repository.

### C. Android Patcher App (`Archive/HachiDroid-main`) — GPL-3.0 + AGPL-3.0 (`senbei-jni`)
- Multi-game Android app supporting **Tracen** (Umamusume / Hachimi-Edge) and **Astraea** (Priconne JP / DaringTact).
- **Why Priconne Needs Split Patching:** `jp.co.cygames.princessconnectredive` ships behind a native packer (`lib__<hash>__.so`) encrypting `libil2cpp.so` and `libnative.so` and owning `Application`.
- **Astraea Patch Flow (`AstraeaApkPatcher.kt` + `ApplicationRedirect.kt` + `PriconneApplication.java` + `ShellLibraryUnpacker.kt`):**
  1. Unpacks `libil2cpp.so` and `libnative.so` on-device (arm64) via `app/src/main/rust/senbei-jni` (linked directly to `github.com/Tenshou170/Senbei` @ `899badab75fd35a1d88602650bcf3c6ef4ba3460`).
  2. Base split: injects `extensions.dex` (`dev.hachifridge.PriconneApplication`), redirects manifest `android:name`, adds Android 13+ storage permissions, removes `lib__*.so`. `PriconneApplication` reflects `EntryApplication.mContext` and calls `System.loadLibrary("daringtact")`.
  3. Config split (`arm64-v8a`): removes `lib__*.so`, writes restored `libil2cpp.so`, `libnative.so`, `libdaringtact.so`, and optional `libdaringtact_*.so` plugins, stored uncompressed with 16 KB alignment.
  4. Re-signs with `ApkSigner` (`CN=HachiDroid`, hardcoded BKS password) and installs via Shizuku, PackageInstaller, or exports split APKs / XAPK.
- **Third-Party Dependencies & License Implications Identified:**
  - `HachiFridge/HachiDroid` (self-updater), `HachiFridge/DaringTact` (runtime download), `Tenshou170/Hachimi-Edge`, `Tenshou170/Senbei` (**AGPL-3.0-only** Rust dependency; carries copyleft + source-offer obligations if bundled), `HachiDroid` itself is **GPL-3.0**.
  - `ClientPatcher.kt` currently gates `InternalDataDocumentsProvider` injection to `Client.TRACEN` only; Android 16/17 data access behavior for Priconne needs verification.

---

## 3. Unverified Areas Assigned to Parallel Read-Only Chores Audits

GitHub MCP commit patches omit oversized files (`retl_matcher.py` 171 KB, binary APK, full HachiDroid UI/strings) and cannot inspect local build toolchains. Three parallel read-only Chores tracks are defined to close all evidence gaps:

1. **Track 1 (`Eris/Reports/2026-12-22_Audit-Tools-and-APK.md`):** Deep audit of `DaringTact-Tools-main/translators/retl_matcher.py`, external repo URLs, credit-stripping rules, `PriconneRe-TL` compatibility, and binary inspection of `Apk/jp.co.cygames.princessconnectredive-327-42191036-1795783569.apk`.
2. **Track 2 (`Eris/Reports/2026-12-22_Audit-Runtime-Core.md`):** Deep audit of `DaringTact-main` branding/path surface, Android vs Windows parity (e.g., `CMakeLists.txt` vs `Android.mk`, Android logger filename mismatch `daringtact.log` vs `daring_tact.log`, movie subtitle playback support in runtime, fragile offsets/obfuscated symbols), and local NDK/CMake/Python availability.
3. **Track 3 (`Eris/Reports/2026-12-22_Audit-Android-Patcher.md`):** Deep audit of `HachiDroid-main` external endpoints, Tracen/UPE deadweight vs Astraea-only core, `DocumentsProvider` / storage permissions for Priconne, `senbei-jni` licensing/dependency boundary, and local JDK 21 / Android SDK 37 / Rust toolchain availability.
