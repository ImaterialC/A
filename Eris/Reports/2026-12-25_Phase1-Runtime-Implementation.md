# Phase 1 Implementation Handoff — Eris Native Android Runtime (`runtime/` → `liberis.so`)

- **Repository:** `ImaterialC/Eris`
- **Branch:** `feat/phase1-runtime` (branched from `main` @ `a8aa8e3283abcdf71d4221cf249040a6780025e9`; `main` untouched)
- **Head SHA:** `3f8dd128b41cecc9fec75dd9a8f728509cd5c2a5`
- **Date:** 2026-12-25
- **Spec:** `docs/architecture/runtime-design.md` · **Plan Rev 2:** [2026-12-25_Runtime_Implementation_Plan.md](https://github.com/ImaterialC/A/blob/0c6a959541ae3b32e2ce8bbd7787701453463534/Eris/Plans/2026-12-25_Runtime_Implementation_Plan.md)
- **Untouched Directories:** `Archive/` and `Apk/` (zero modifications)

---

## Changes

Implemented the complete clean-sheet Android C++17 runtime (`51` files added, zero TODO stubs):

- **Build & CI:**
  - `runtime/CMakeLists.txt` — builds `eris_core` (static, host + Android) and `eris` → `liberis.so` (Android `arm64-v8a` / `x86_64`, `c++_static`, `-Wl,-z,max-page-size=16384`, `-Wl,-z,common-page-size=16384`, `-Wl,--gc-sections`, `-Wl,--exclude-libs,ALL`, version script).
  - `runtime/cmake/liberis.map` — exports only `JNI_OnLoad`, `eris_configure_paths`, `eris_get_version`, `eris_get_status_json`.
  - `runtime/third_party/yyjson/{yyjson.h,yyjson.c,LICENSE}` — vendored official MIT `yyjson 0.13.0` (SHA-256 recorded in `runtime/third_party/README.md`).
  - `runtime/scripts/verify_elf_16kb.py` — ELF64 machine, `PT_LOAD >= 16 KB`, `DT_NEEDED` whitelist, and strict dynamic export whitelist gate.
  - `.github/workflows/runtime-ci.yml` — host ASan/UBSan CTest job + Android NDK `r27c` (`android-24`, `c++_static`, `Release`) matrix for `arm64-v8a` & `x86_64` with strip + `verify_elf_16kb.py` + artifact manifest upload.
- **Core & Data (`runtime/src/core/`, `runtime/src/data/`):**
  - `logger.{h,cpp}` — mutex-protected `eris.log` (rotated to `eris.prev.log`) + Android logcat tag `Eris`, pre-bootstrap logcat-only mode, configurable severity.
  - `config.{h,cpp}` — Android-only storage resolver (JNI/C-injected → `/sdcard/Android/media/jp.co.cygames.princessconnectredive/Eris` → `Android/data/...` → `/data/data/...`) and `yyjson`-backed `config.json`.
  - `utf.{h,cpp}` — strict UTF-8 ↔ UTF-16 codec, `ContainsJapanese()`, 64-bit FNV-1a hash.
  - `text_utils.{h,cpp}` — ruby/BBCode stripper, literal escape normalizer (`{playername}` → `{0}`), color tag inheritance/strip, continuation-`PRINT` chunk splitter, hierarchy node normalizer, and pure-C++ `UnityFS` header inspector (used strictly by `FontManager`).
  - `pack_manifest.{h,cpp}` — parses `eris-pack.json` and checks semver `min_runtime_version`.
  - `text_settings.{h,cpp}` — `yyjson`-backed `text_settings.json` with `global`/`*`, exact paths, and segment wildcard matching.
  - `bundle_index.{h,cpp}` — `std::filesystem` recursive indexer for `bundles/`, `movies/`, `audio/` with `a/`, `b/`, `m/`, `s/` prefixes (no `UnityFS` version filtering).
  - `translation_store.{h,cpp}` — async-loaded `std::shared_mutex` store for MasterDB (+ extensible `master_tables.json`), ConstText (6 `CHARACTER_KANA_*` excluded), UIPaths, fallback `story.json`, lazy per-story timeline index & single-story cache, bounded 131,072-entry FNV-1a provenance set (CJK-safe), and optional background `dump_missing_strings` writer.
- **IL2CPP, Hook Facade & Android Entry (`runtime/src/il2cpp/`, `runtime/src/hook/`, `runtime/src/android/`):**
  - `il2cpp_api.{h,cpp}` — declarative required/optional `il2cpp_*` table (`dlsym` + ELF64 `.dynsym`/`.symtab` fallback on `libil2cpp.so` itself, zero `libunity.so` RVAs), per-symbol diagnostics, clean abort if required core exports are missing, `MethodInfo::methodPointer` fallback.
  - `metadata_resolver.{h,cpp}` — walk-up-inheritance field/method resolver producing typed `GameLayout` + live `List<T>` / `StoryCommandData` stride resolution (zero raw hardcoded fallback offsets).
  - `master_tables.inl` — 1,000-entry `v1_<sha256>` baseline (extensible via `translations/master_tables.json`).
  - `hook_engine.h`, `hook_engine_dobby.cpp` — swappable facade over pinned source-built Dobby (`5dfc8546954ce3b3198132ab13fddb89ee92cdd7`), runtime `dobby_set_near_trampoline(false)` on `arm64-v8a`.
  - `entry.cpp` — zero-race 3-phase bootstrap (`constructor` starts `WaitThread` only; `JNI_OnLoad` reads `ErisBootstrap.sPrimaryDir`/`sFallbackDir` or registers `nativeConfigurePaths` with `250 ms` timeout; `50 ms` pure-`dlopen` Zygisk grace window; `std::call_once` storage bootstrap; exported `eris_*` C API).
- **Unity Managers & 6 Hook Subsystems (`runtime/src/unity/`, `runtime/src/hooks/`):**
  - `font_manager.{h,cpp}` — `UnityFS` major-version guard (skips Unity 2018 legacy fonts on Unity 6000 unless `allow_legacy_font_bundles = true`), main-thread lazy loading, `HideFlags.HideAndDontSave` + `DontDestroyOnLoad` + GC pin, `HasCharacter(0x3042)` check, zero `SIGSEGV` hacks.
  - `texture_manager.{h,cpp}` & `texture_hook.{h,cpp}` — `UIAtlas` (PNG + `yyjson` UV overrides via metadata-resolved `UISpriteData`) & `Texture2D` swaps, recursion guard, no GPU texture dumper.
  - `db_hook.{h,cpp}` — `Sqlite3Plugin.Query`/`PreparedQuery`/`Connection` hooks, direct `GetInt` calls (never hooked), `unit_data` col `2` skip, provenance recording, zero `ObscuredString` hooks.
  - `ui_hook.{h,cpp}` — `ConstText::Name/Format` (with pre-check provenance for formatted CJK strings), `UILabel`/`CustomUILabel`/`UnityEngine.UI.Text`, `UIFont::get_dynamicFont`, `UIPanel::LateUpdate`, optional `PartsEquipmentDetail` anti-flicker, strict AAPCS64 HFA `Vector3` by-value signatures, pure provenance styling.
  - `story_hook.{h,cpp}` — lazy per-story pre-translation, continuation chunking, choice & backlog translation, GC handle cleanup on `ExitStory`, `AllTextLogDictionary` rebuild, non-obfuscated `StoryUtility::GetStoryChaptionTitle`.
  - `bundle_hook.{h,cpp}` — `Cute.AssetManager::BuildAssetLocalCachePath` & `AssetFileExists`, **both** `UnityEngine.AssetBundle::LoadFromFile_Internal` **and** `LoadFromFileAsync_Internal` (`crc = 0` bypass, zero `UnityFS` version filtering so `2018.4.36f1`/`0.0.0` data bundles swap cleanly), `CriManaMovieMaterial::set_moviePath`, `CriMana.Player::SetFile`.
  - `graphics_hook.{h,cpp}` — direct `Application::targetFrameRate` icalls (never hooked), `ViewManager::ChangeView -> VIEW_BATTLE (29)` detection keeping 4x battle timing native, 500 ms monotonic-clock rate-limited menu FPS maintenance.
- **Lean Host Unit Tests (`runtime/tests/`):**
  - `test_utf_and_text.cpp`, `test_config_and_manifest.cpp`, `test_translation_store.cpp` (includes CJK/Cyrillic/Korean/Latin provenance & `BundleIndex` prefix assertions).

---

## Notable Upstream Dobby Pin Nuances Flagged for CI Review

Inspected directly at pinned commit `5dfc8546954ce3b3198132ab13fddb89ee92cdd7`:
1. **`OSMemory::PageSize()`** queries `sysconf(_SC_PAGESIZE)` dynamically (safe for 16 KB pages).
2. **`NearBranch` must remain `ON` at compile time** because Dobby's `InterceptRouting.h` references `GenerateNearTrampolineBuffer()` unconditionally via mutable `g_enable_near_trampoline`. `HookEngine::Init()` forces `dobby_set_near_trampoline(false)` at runtime on `arm64-v8a` for full 64-bit jumps across the 309.8 MB `libil2cpp.so`.
3. **Upstream `CMakeLists.txt` typo:** passes `"COMPILE_DEFINITIONS ..."` as a literal macro name to `dobby_static`, omitting `BUILD_WITH_TRAMPOLINE_ASM` and `DOBBY_LOGGING_DISABLE`. `runtime/CMakeLists.txt` explicitly defines both on `dobby_static` and scopes `-Wno-everything` to Dobby only.
4. **Dobby's `compiler_and_linker.cmake` flags** (`-fno-exceptions`, `-fno-rtti`, `-O3`) apply within Dobby's `FetchContent` subdirectory scope; verify in CI that `eris` and `eris_core` compile/link cleanly alongside `dobby_static` under NDK `r27c` Clang.

---

## Test Focus

- **Host CTest (ASan/UBSan):** UTF-8/16 surrogate pairs, ruby/color/continuation helpers, `UnityFS` 6000 vs 2018 header compatibility, `config.json` clamping & round-trip, `eris-pack.json` semver check, MasterDB + `master_tables.json` overlay, kana collation exclusion, lazy story indexing/load/clear, CJK/Cyrillic/Korean provenance tracking, `text_settings.json` wildcard overlay, `BundleIndex` `a/`/`m/` prefixes.
- **Android NDK r27 (`arm64-v8a` & `x86_64`):** FetchContent Dobby build & link under `r27c`, `verify_elf_16kb.py` (`PT_LOAD p_align >= 0x4000`, no `libc++_shared.so`, exact 4-symbol export whitelist).
- **Pre-device (Phase 3) & hardware (Phase 4):** `llvm-readelf --dyn-syms` audit on unpacked `libil2cpp.so`, zero-race bootstrap logs, Unity 6 deserialization of `2018.4.36f1`/`0.0.0` data AssetBundles (`storydata_*`, `storydata_movie_*`, `lipsync_*`), CJK/EN rendering, 4x battle speed timing.

---

## Remaining Chores / Remaining Verification

- **UNVERIFIED locally (per task constraints — no local NDK/CTest run):**
  - Only `py_compile` on `verify_elf_16kb.py`, static include/header checks, and clean-tree grep sanity check were executed locally.
  - Open a PR from `feat/phase1-runtime` -> `main` (or trigger `workflow_dispatch`) to execute GitHub Actions **Runtime CI (liberis.so)** for host ASan/UBSan CTest, NDK `r27c` cross-builds (`arm64-v8a` & `x86_64`), and `verify_elf_16kb.py`.
  - Note: Dobby's `CMakeLists.txt` sets `ANDROID_ARM_MODE arm` only for 32-bit ARM and omits `log` link on `dobby_static` (handled by `eris` linking `log`). If NDK `r27c` Clang flags any C++ header/flag mismatch in Dobby's pinned `5dfc8546`, a minimal CI fixup commit on `feat/phase1-runtime` can resolve it.
