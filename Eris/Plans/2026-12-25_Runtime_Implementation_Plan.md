# Implementation Plan — Project Eris Native Android Runtime (`runtime/` → `liberis.so`)

- **Target Repository / Baseline:** `ImaterialC/Eris` (`main` @ `e45b33780f5140e349a31d0d6fa6628d7fa075e9`)
- **Date:** 2026-12-25
- **Governance Alignment:** `docs/architecture/adr-001-core-decisions.md`, `docs/architecture/adoption-roadmap.md`, `docs/research/archive-baseline-audit.md`
- **Target Game:** *Princess Connect! Re:Dive JP* (`jp.co.cygames.princessconnectredive`, verified stock ref `12.9.7` / versionCode `327`, Unity `6000.0.75f1`)
- **Output Artifact:** `liberis.so` (`arm64-v8a` primary, `x86_64` secondary), 16 KB ELF page-aligned, static C++ STL (`c++_static`), serving **Path 1** (pre-patched APK/XAPK export) and **Path 2** (on-device non-root patcher `dev.imaterial.cornelia.eris`), while remaining decoupled for deferred **Path 3** (Zygisk).

---

## 1. Goal Description

Build a clean-sheet, lightweight, Android-first C++17 localization runtime under `runtime/` that compiles to `liberis.so` via CMake + Android NDK in GitHub Actions CI.

Rather than porting `Archive/DaringTact-main/`, Eris replaces its structural defects with deterministic Android engineering:
1. **Zero Windows/desktop baggage:** No DX11, Dear ImGui, MinHook, `dxgi`/`version` proxies, `platform.h` Win32 shims, or no-op `__try`/`__except` macros.
2. **Metadata-first IL2CPP resolution:** Resolve struct field offsets, `List<T>` layouts, and struct array element strides dynamically via IL2CPP metadata at init—eliminating the ~50+ hardcoded offsets, 22 hardcoded `libunity.so` RVAs, positional vtable indices (`methods.size() == 56`), and obfuscated symbols (`BEEMCBAGCAE`, `FOLKHKIMOIO`).
3. **True Android fault & thread safety:** Eliminate the unsafe process-wide `SIGSEGV` / shared `sigjmp_buf` handler in font loading, validate UnityFS headers before calling `AssetBundle.LoadFromFile`, enforce explicit null/bounds/liveness checks, and protect all shared state and log I/O.
4. **Mobile performance & low RAM:** Replace naive hand-rolled JSON scanners with **`yyjson`** (MIT), load static dictionaries asynchronously during Unity boot to avoid ANRs, and switch story timelines from eager parse-all-at-boot to **lazy on-demand loading**.
5. **Honest scope & language-agnostic support:** Ship only verified, implemented subsystems (no unimplemented JSON movie subtitle or native plugin claims) and fix DaringTact's Latin-only heuristic (`hasLatin`) so non-Latin fan translation packs (Cyrillic, Hangul, Thai, Chinese, etc.) receive full typography and font support.

---

## 2. Opinions, Criticisms & Alternative Approaches

### 2.1 `arm64-v8a` vs `x86_64` Reality Check
- **Observation:** Stock Priconne JP `12.9.7` ships **only `arm64-v8a`** native binaries (`libil2cpp.so` is 309.8 MB ELF64 AArch64; there is no `x86_64` config split). Modern Android emulators (MuMu, LDPlayer, BlueStacks) execute Priconne JP via ARM translation (`libndk_translation` / `libhoudini`) inside an `arm64-v8a` process, loading `lib/arm64-v8a/liberis.so`.
- **Recommendation:** Still compile **`x86_64` in NDK CI** as a secondary portability/ABI hygiene check (catches ARM64-only assumptions and prepares for potential Google Play Games / x86_64 builds), but treat `arm64-v8a` as the sole hardware-runtime ABI for Paths 1 & 2 packaging and prioritize ARM64 hooking stability over x86_64 parity if a trade-off arises.

### 2.2 Hooking Engine: Source-Built Dobby vs ShadowHook
- **Criticism of reference:** `Archive/DaringTact-main` embeds opaque prebuilt `libdobby.a` binaries (`arm64-v8a` / `x86_64`) with unknown upstream commit, build flags, STL, or 16 KB segment alignment.
- **Option A — Pinned Source-Built Dobby via CMake `FetchContent` (Recommended):**
  - Supports both `arm64-v8a` and `x86_64` under one API, proven on Priconne JP IL2CPP, compiled with the exact same NDK r27+ Clang, `c++_static`, and `-Wl,-z,max-page-size=16384` flags.
  - Mitigation for upstream Dobby churn: pin an exact commit SHA and wrap it behind a minimal 1-file interface (`runtime/src/hook/hook_engine.h`) so swapping backends never touches any hook subsystem.
- **Option B — ByteDance ShadowHook (`arm64-v8a`) + Dobby/stub (`x86_64`) (Strong Alternative):**
  - ShadowHook is battle-tested in production Android apps (explicit Android 15/16 16 KB page support, thread-safe inline hooking, actively maintained by ByteDance), but does **not** support `x86_64`.
  - If source-built Dobby exhibits any NDK r27+ compile issues or ARM64 stability defects during Phase 4 hardware testing, our `HookEngine` abstraction lets us swap `arm64-v8a` to ShadowHook cleanly.

### 2.3 JSON Parser: `yyjson` vs `nlohmann/json` vs Hand-Rolled
- **Criticism of reference:** DaringTact uses 4 separate naive `string::find("\"")` loops that silently misparse `\\"`, `\uXXXX` escapes, nested objects, and bloat `translation_mgr.cpp` to 1,874 lines.
- **Alternative rejected (`nlohmann/json` DOM):** Easy to write, but allocates a heap node per JSON value (~5–8× peak RAM; a 30 MB `master.json` spikes ~180–240 MB RAM at mobile startup).
- **Recommended (`yyjson`, MIT, 2 files `yyjson.h` + `yyjson.c`):** ~60 KB compiled, full RFC 8259 + UTF-16 surrogate pair compliance, parses 30 MB in ~40 ms with ~1.5× transient RAM, zero C++ exceptions, and supports clean JSON serialization for `config.json` and optional string dumps.

### 2.4 Empirical Font Compatibility Finding (Why DaringTact Needed `SIGSEGV` Catching)
- **Verified directly against `Apk/` and `PriconneRe-TL`:**
  - Stock Priconne JP `12.9.7` (`assets/bin/Data/data.unity3d`) runs **Unity `6000.0.75f1`** (UnityFS format `8`).
  - `PriconneRe-TL`'s `font_base.unity3d` & `font_nunitoextrabold.unity3d` are **Unity `6000.0.62f1`** (format `8` — same Unity 6.0 LTS stream).
  - `PriconneRe-TL`'s `font_nunitobold.unity3d` is **Unity `2018.4.30f1`** (format `6` — 6 major versions older!).
- **Criticism of reference:** `font_mgr.cpp` installed a process-wide `SIGSEGV` handler with a shared `sigjmp_buf` around `AssetBundle.LoadFromFile`. On Android, ART and Unity depend on `SIGSEGV` signal chaining for managed null checks and GC traps; hijacking `SIGSEGV` globally risks cross-thread corruption and hard crashes.
- **Clean-sheet fix:**
  1. Never touch `SIGSEGV`.
  2. Read the first 64 bytes of each `.unity3d` file in pure C++ (`UnityFsHeaderValidator`) **before** calling Unity—verify `"UnityFS"` magic and log/warn (or skip if configured) on major Unity version mismatches (e.g., Unity 2018 format 6 inside Unity 6000).
  3. Always load font AssetBundles lazily on the **Unity main thread** after UI boot (never during `il2cpp_init` or from a background worker).

### 2.5 Dropping Fragile / Dead / Unneeded Reference Mechanisms
| Reference Mechanism | Verdict in Eris | Engineering Rationale |
| :--- | :--- | :--- |
| `ObscuredString` 6-hook group (`db_hook.cpp`, `methods.size()==56`, `FOLKHKIMOIO`, `+0x18`) | **Drop** | `Sqlite3Plugin.Query::GetText` already translates strings *before* they are wrapped into `ObscuredString`. The 6 hooks only existed for Windows ImGui live toggle, caused unbounded `s_obscuredCells` map growth, and are the #1 update-breakage risk. |
| `etext_ids.inl` (1,044 lines / 10,376 ints) | **Drop** | Dead code—never `#include`d anywhere in `DaringTact-main`. |
| `BEEMCBAGCAE` / `JNMONIALJPG` story title lookup (`story_hook.cpp`) | **Drop** | Obfuscated names used only to title dumped story files; clean non-obfuscated `Elements.StoryUtility::GetStoryChaptionTitle` + script `title` command already cover this. |
| 22 hardcoded `libunity.so` RVAs + `.text` ARM64 byte sig (`il2cpp_api.cpp`) | **Drop** | Unpacked `libil2cpp.so` (Paths 1 & 2) exports `il2cpp_*` directly via `dlsym`. Replace brittle Unity-version RVAs with a clean ELF symbol-table fallback on `libil2cpp.so` itself. |
| Eager parsing of all `translations/stories/**/*.json` at boot | **Replace with Lazy Load** | Parsing thousands of story JSONs synchronously during `il2cpp_init` risks Android ANR and wastes tens of MB of RAM. Index filenames (or `stories/index.json`) at startup and parse only the active `storyId` on `StartStory`. |
| `hasLatin` heuristic in `ui_hook.cpp` | **Replace with Script/Origin Check** | Breaks non-Latin target languages (Russian, Korean, Thai, Chinese). Track Eris-translated outputs + `!ContainsJapanese(text)` so any language pack gets custom font and `text_settings.json` layout rules. |
| Unimplemented claims (JSON movie subtitle overlay, `liberis_*.so` native plugin loader) | **Explicitly Omit from Phase 1** | Document clearly that Phase 1 provides binary `.usm`/`.acb`/`.awb` redirection only and is self-contained (no native plugin loader). |
| Hardcoded-only `master_tables.inl` | **Keep Baseline + Extensible JSON** | Compile the 1,000 known `v1_<sha256>` mappings as built-in baseline, AND load optional supplemental `translations/master_tables.json` so future game updates adding new MasterDB tables can be fixed via pack update without rebuilding `liberis.so`. |

---

## 3. User Review Required & Open Questions

Please confirm these five design decisions before Phase 1 execution:

1. **Q1 — Hooking Backend:**
   - **(Recommended)** Build pinned **Dobby** from source via CMake `FetchContent` for both `arm64-v8a` and `x86_64`, isolated behind `HookEngine`.
   - *Alternative:* Use **ByteDance ShadowHook** for `arm64-v8a` and Dobby (or stub) for `x86_64`.
2. **Q2 — Runtime Dumpers (`dump_missing_strings` & `dump_textures`):**
   - **(Recommended)** Keep lightweight `dump_missing_strings` (runtime `config.json` toggle, default `false`), and **omit heavy GPU `dump_textures`** from the default Android runtime (or gate behind `-DERIS_ENABLE_TEXTURE_DUMPER=OFF`).
   - *Alternative:* Include `dump_textures` in Phase 1 behind a runtime `false` flag.
3. **Q3 — Movie Subtitle JSON Playback (`movies/movie_<id>.json`):**
   - **(Recommended)** Explicitly defer JSON subtitle overlay rendering to a post-MVP Phase 1.5/2 spec; keep Phase 1 cleanly scoped to **binary `.usm` / `.acb` / `.awb` / AssetBundle redirection**.
   - *Alternative:* Design a native NGUI subtitle overlay widget directly in Phase 1.
4. **Q4 — `ErisApplication` ↔ `liberis.so` JNI Path-Injection Bridge:**
   - **(Recommended)** Export an optional JNI bootstrap method (`dev.imaterial.cornelia.eris.bridge.ErisBootstrap.nativeConfigurePaths(primaryDir, fallbackDir)`) + C symbol `eris_configure_paths(...)` so Path 1 & Path 2's `ErisApplication` can pass Android's authoritative `getExternalMediaDirs()` / `getExternalFilesDir()` / `getFilesDir()`, while automatically falling back to `/sdcard/Android/media/jp.co.cygames.princessconnectredive/Eris/` → `Android/data/...` → `/data/data/...` when loaded without Java (e.g., future Zygisk).
   - *Alternative:* Hardcode the POSIX path probe list only, with no JNI bridge.
5. **Q5 — Android NDK & API Baseline in CI:**
   - **(Recommended)** `ANDROID_PLATFORM=android-24` and **NDK r27 LTS (`27.2.12479018`)** in GitHub Actions (`ubuntu-latest`), which natively supports 16 KB ELF page alignment (`-Wl,-z,max-page-size=16384`).
   - *Alternative:* Raise `minSdk` to `android-26` or pin NDK r28.

---

## 4. Architecture Overview

### 4.1 Layered Module Architecture

```mermaid
flowchart TD
    subgraph Entry["Android Entry & Path 1/2/3 Bridge (android/)"]
        JNI["JNI_OnLoad + Optional ErisBootstrap JNI"]
        CTOR["__attribute__((constructor)) (Zygisk-ready)"]
        BOOT["Bootstrap Worker (Async Pack Load + Bounded libil2cpp Wait)"]
    end

    subgraph Core["Pure C++17 Core — Host-Testable (core/ & data/)"]
        CFG["Config + Storage Resolver (config.json, eris-pack.json)"]
        LOG["Thread-Safe Logger (eris.log + logcat 'Eris')"]
        JSON["yyjson Wrapper"]
        TEXT["UTF Codec, Ruby/BBCode Stripper, Story Chunk Splitter, UnityFS Validator"]
        STORE["TranslationStore (MasterDB, ConstText, UIPaths, Lazy Story Index, TextSettings, BundleIndex)"]
    end

    subgraph Runtime["IL2CPP & Hook Infrastructure (il2cpp/ & hook/)"]
        API["Il2CppApi (dlsym + ELF symtab fallback)"]
        META["MetadataResolver (Dynamic Field Offsets & Struct Strides)"]
        HENG["HookEngine Interface (Source-Built Dobby Backend)"]
    end

    subgraph Hooks["6 Priconne Hook Subsystems (hooks/)"]
        H_DB["DBHook (Sqlite3Plugin.Query + Extensible v1_hash Map)"]
        H_UI["UIHook (ConstText, UILabel/CustomUILabel, AAPCS64 Vector3, UIFont)"]
        H_ST["StoryHook (Lazy Pre-Translate, Continuations, Choices, Backlog)"]
        H_TX["TextureHook + TextureManager (UIAtlas + Texture2D + HideFlags)"]
        H_BN["BundleHook (Cute.AssetManager, CRC=0, CRIWARE .usm/.acb/.awb)"]
        H_GR["GraphicsHook (ViewManager::ChangeView -> VIEW_BATTLE, Native 4x Safety)"]
    end

    JNI --> BOOT
    CTOR --> BOOT
    BOOT --> CFG
    BOOT --> LOG
    BOOT --> STORE
    BOOT --> API
    API --> META
    META --> Hooks
    HENG --> Hooks
    STORE --> Hooks
    JSON --> CFG
    JSON --> STORE
    TEXT --> STORE
    TEXT --> H_ST
    TEXT --> H_UI
```

### 4.2 Boot & Async Initialization Sequence

```mermaid
sequenceDiagram
    participant App as ErisApplication (Path 1/2) / Zygisk
    participant Lib as liberis.so (JNI_OnLoad / ctor)
    participant PackThread as Pack Loader Thread
    participant WaitThread as IL2CPP Wait Thread
    participant Unity as UnityPlayer / libil2cpp.so

    App->>Lib: System.loadLibrary("eris") [+ optional nativeConfigurePaths()]
    Lib->>Lib: Resolve storage dir + open eris.log + load config.json
    Lib-->>PackThread: Spawn async pack loader (master, const_text, ui_paths, story, text_settings, indexes)
    Lib-->>WaitThread: Spawn bounded libil2cpp.so poller (5ms->20ms backoff, 60s cap)
    Unity->>Unity: dlopen("libil2cpp.so")
    WaitThread->>Unity: dlopen("libil2cpp.so", RTLD_NOLOAD) succeeds
    WaitThread->>Unity: dlsym("il2cpp_init") -> HookEngine::Install(il2cpp_init)
    Unity->>Lib: Hook_il2cpp_init(domain_name)
    Lib->>Unity: Call original il2cpp_init(domain_name)
    Lib->>Lib: Il2CppApi::Init() + MetadataResolver::ResolveAll()
    Lib->>Unity: Install 6 Hook Subsystems (DB, UI, Story, Texture, Bundle, Graphics)
    Note over PackThread,Unity: Zero ANR: PackThread finishes in parallel; hooks read shared_mutex snapshots once ready
```

---

## 5. Proposed Changes

All new files live under `runtime/` and `.github/workflows/` (zero modifications to `Archive/` or `Apk/`).

### 5.1 Build System & Third-Party Dependencies
- `[NEW] runtime/CMakeLists.txt`: Splits pure C++17 `eris_core` (`STATIC`, host + Android) and Android `eris` (`SHARED` → `liberis.so`). Builds pinned Dobby via `FetchContent` (`DOBBY_GENERATE_SHARED=OFF`), links `log`/`dl`/`z` + `c++_static`, enforces `-fvisibility=hidden`, `-Wl,-z,max-page-size=16384`, `-Wl,-z,common-page-size=16384`, `-Wl,--exclude-libs,ALL`, and `runtime/cmake/liberis.map` symbol export whitelist.
- `[NEW] runtime/cmake/liberis.map`: Exports only `JNI_OnLoad`, `eris_configure_paths`, `eris_get_version`, `eris_get_status_json`.
- `[NEW] runtime/third_party/yyjson/`: Vendored official MIT `yyjson.h` + `yyjson.c` + `LICENSE`.

### 5.2 Pure C++17 Core Layer (`runtime/src/core/` & `runtime/src/data/`)
- `[NEW] runtime/src/core/logger.{h,cpp}`: Mutex-protected persistent `FILE*` (`eris.log`, previous session preserved as `eris.prev.log`) + Android logcat tag `Eris`, severity levels (`debug`/`info`/`warn`/`error`).
- `[NEW] runtime/src/core/config.{h,cpp}`: Android-only storage directory search order (JNI-injected paths → `/sdcard/Android/media/jp.co.cygames.princessconnectredive/Eris` → `Android/data/...` → `/data/data/...`) and `yyjson`-backed `config.json`.
- `[NEW] runtime/src/core/utf.{h,cpp}`: Strict UTF-8 ↔ UTF-16 codec + `ContainsJapanese()`.
- `[NEW] runtime/src/core/text_utils.{h,cpp}`: Ruby/BBCode stripper, newline normalizer, `{playername}` → `{0}` preservation, color tag inheritance, continuation-`PRINT` chunk splitter, hierarchy node normalizer, and pure-C++ 64-byte `UnityFS` header validator.
- `[NEW] runtime/src/data/pack_manifest.{h,cpp}`: Parses optional `eris-pack.json`, logs pack metadata, verifies `min_runtime_version`.
- `[NEW] runtime/src/data/translation_store.{h,cpp}`: Async-loaded, `std::shared_mutex`-protected MasterDB (with `master_tables.json` extension), ConstText (with 6 `CHARACTER_KANA_*` collation exclusions), UIPaths, fallback `story.json`, **lazy single-story timeline loader**, non-Latin-safe translated-output tracker, and optional background `dump_missing_strings` writer.
- `[NEW] runtime/src/data/text_settings.{h,cpp}`: `yyjson`-backed `text_settings.json` parser with `global`/`*`, story tags, exact paths, and wildcard segment patterns.
- `[NEW] runtime/src/data/bundle_index.{h,cpp}`: `std::filesystem` recursive indexer for `bundles/`, `movies/`, `audio/` with Cygames logical prefixes (`a/`, `b/`, `m/`, `s/`).

### 5.3 IL2CPP & Hooking Layer (`runtime/src/il2cpp/` & `runtime/src/hook/`)
- `[NEW] runtime/src/il2cpp/il2cpp_api.{h,cpp}`: Direct `dlsym` on unpacked `libil2cpp.so` + clean ELF dynamic/section symbol fallback via `dl_iterate_phdr`. Zero `libunity.so` RVAs or ARM64 byte signatures. Resolves `il2cpp_class_array_element_size` / `il2cpp_class_instance_size`.
- `[NEW] runtime/src/il2cpp/metadata_resolver.{h,cpp}`: Walk-up-inheritance field/method resolver producing a single typed `GameLayout` struct at init (`UILabel`, `UIWidget`, `UIFont`, `CustomUILabel`, `PartsEquipmentDetail`, `StoryManager`, `StoryScene`, `StoryCommandPrint`, `StoryCommandData` stride & fields, `StoryLogInfo`, `UISprite`, `UIAtlas`, `UISpriteData`, `List<T>`, `UnityEngine.Object::m_CachedPtr`). Graceful per-feature degradation with structured `[WARN]` logs if any non-critical field is missing.
- `[NEW] runtime/src/il2cpp/master_tables.inl`: Compiled-in 1,000-table `v1_<sha256>` baseline (extensible via `translations/master_tables.json`).
- `[NEW] runtime/src/hook/hook_engine.{h,cpp}` & `hook_engine_dobby.cpp`: Minimal swappable inline-hook facade backed by source-built Dobby.

### 5.4 Android Hook Subsystems (`runtime/src/hooks/` & `runtime/src/unity/`)
- `[NEW] runtime/src/unity/font_manager.{h,cpp}`: UnityFS header pre-validation (protects Unity 6000 against Unity 2018 legacy bundles without touching `SIGSEGV`), main-thread lazy `AssetBundle.LoadFromFile`, `HideFlags.HideAndDontSave` + `DontDestroyOnLoad` + pinned GC handle, `HasCharacter('あ')` Japanese-support guard.
- `[NEW] runtime/src/unity/texture_manager.{h,cpp}`: `UIAtlas` (PNG + `yyjson` UV overrides via metadata-resolved `UISpriteData` fields) & standalone `Texture2D` replacement with `HideFlags` + GC handle lifecycle safety.
- `[NEW] runtime/src/hooks/db_hook.{h,cpp}`: `Sqlite3Plugin.Query` / `PreparedQuery` / `Connection` hooks; never inline-hooks `GetInt`; skips `unit_data` col `2` kana sort key; zero `ObscuredString` hooks.
- `[NEW] runtime/src/hooks/ui_hook.{h,cpp}`: `ConstText::Name/Format`, `UILabel`/`CustomUILabel`/`UnityEngine.UI.Text`, `UIFont::get_dynamicFont`, `UIPanel::LateUpdate` (rate-limited FPS check), `PartsEquipmentDetail` anti-flicker; strict ARM64 AAPCS64 HFA `Vector3` register signatures; language-agnostic translated-text styling; bounded per-label cache evicted on `OnDisable`.
- `[NEW] runtime/src/hooks/story_hook.{h,cpp}`: `StoryManager`/`TutorialStoryManager`, `StoryCommandPrint`, `StoryChoiceController`, `StoryLogContainer::SetupLogData`; lazy per-story JSON parse, in-memory `storyCommandList` pre-translation, GC handle cleanup on `ExitStory`, `AllTextLogDictionary` rebuild, non-obfuscated `StoryUtility::GetStoryChaptionTitle`.
- `[NEW] runtime/src/hooks/texture_hook.{h,cpp}`: `UISprite`, `UITexture`, `Material` hooks with recursion guard and liveness checks.
- `[NEW] runtime/src/hooks/bundle_hook.{h,cpp}`: `Cute.AssetManager`, `AssetBundle.LoadFromFile_Internal` (`crc = 0`), `CriManaMovieMaterial::set_moviePath`, `CriMana.Player::SetFile` (binary `.usm`/`.acb`/`.awb`/bundle redirection only).
- `[NEW] runtime/src/hooks/graphics_hook.{h,cpp}`: Direct `Application::set_targetFrameRate`/`get_targetFrameRate` icalls (never inline-hooked), `ViewManager::ChangeView -> VIEW_BATTLE (29)` detection preserving 100% native 4x battle timing, monotonic-clock rate-limited menu FPS maintenance.

### 5.5 Android Entry Point & Path 1/2 Bridge (`runtime/src/android/`)
- `[NEW] runtime/src/android/entry.cpp`: `JNI_OnLoad` (optional `ErisBootstrap.nativeConfigurePaths` registration) + idempotent `__attribute__((constructor))` + exported C symbols (`eris_configure_paths`, `eris_get_version`, `eris_get_status_json`) + bounded `libil2cpp.so` waiter + `il2cpp_init` hook.

### 5.6 Unit Tests & GitHub Actions NDK CI
- `[NEW] runtime/tests/{test_utf_and_text,test_config_and_manifest,test_translation_store}.cpp`: Pure C++17 CTest suite executed under ASan + UBSan on `ubuntu-latest`.
- `[NEW] runtime/scripts/verify_elf_16kb.py`: Automated ELF64 verification (machine type, every `PT_LOAD` `p_align >= 0x4000`, `DT_NEEDED` whitelist with zero `libc++_shared.so`, exported symbol whitelist).
- `[NEW] .github/workflows/runtime-ci.yml`: Runs host CTest (ASan/UBSan) + Android NDK r27 matrix (`arm64-v8a`, `x86_64`) + `verify_elf_16kb.py` + publishes stripped `liberis-<abi>.so`, unstripped `liberis-<abi>.sym.so`, and `eris-runtime-manifest.json` artifacts.

---

## 6. Verification Plan

### Automated Tests (GitHub Actions CI)
1. **Host CTest (ASan + UBSan):**
   ```bash
   cmake -S runtime -B build-host -DERIS_BUILD_TESTS=ON -DCMAKE_CXX_FLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer"
   cmake --build build-host --parallel
   ctest --test-dir build-host --output-on-failure
   ```
2. **Android NDK Cross-Build + 16 KB ELF Gate (`arm64-v8a` and `x86_64`):**
   ```bash
   cmake -S runtime -B build-arm64 \
     -DCMAKE_TOOLCHAIN_FILE="$ANDROID_NDK_HOME/build/cmake/android.toolchain.cmake" \
     -DANDROID_ABI=arm64-v8a \
     -DANDROID_PLATFORM=android-24 \
     -DANDROID_STL=c++_static \
     -DCMAKE_BUILD_TYPE=Release
   cmake --build build-arm64 --parallel
   python3 runtime/scripts/verify_elf_16kb.py --abi arm64-v8a build-arm64/liberis.so
   ```

### Manual Verification (Phase 4 Hardware Validation)
1. Package `liberis-arm64-v8a.so` via Paths 1 & 2 onto a physical non-rooted `arm64-v8a` device.
2. Verify `adb logcat -s Eris` and `eris.log`: clean boot, `eris-pack.json` detection, async pack load without ANR, zero fatal unresolved metadata fields.
3. Verify menus (`ConstText` + `ui_paths`), MasterDB (`master.json`), story playback + choices + backlog (lazy load), `UIAtlas`/`Texture2D` swaps, Unity `6000.0.x` custom font bundle, `text_settings.json` layout, and 4x battle native timing (`ViewManager::ChangeView -> VIEW_BATTLE`).
